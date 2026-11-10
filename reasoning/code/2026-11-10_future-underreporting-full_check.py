#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Self-check for the 2026-11-10 reporting-delay / backfill deliverable.

Re-derives the frame independently of the frame builder (straight from the processed CSV),
validates the CSV schema, ranges, ordering, coherence identities and monotonicity, re-runs the
model's coherence assertions on fresh draws, re-checks the NumPy replacements for SciPy against
closed-form values, and asserts the frame facts quoted in the reasoning note.

Run: /usr/bin/python3.13 -I reasoning/code/2026-11-10_future-underreporting-full_check.py
"""
import csv
import json
import math
import os
import sys
from datetime import date, timedelta

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
M = __import__("2026-11-10_future-underreporting-full_model")

CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-10_full.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-03_full.csv")
FRAME = json.load(open(os.path.join(HERE, "2026-11-10_future-underreporting-full_frame.json"),
                       encoding="utf-8"))
DIAG = json.load(open(os.path.join(HERE, "2026-11-10_future-underreporting-full_diagnostics.json"),
                      encoding="utf-8"))
HAND = json.load(open(os.path.join(HERE, "2026-11-10_future-underreporting-full_handcheck.json"),
                      encoding="utf-8"))
SENS = json.load(open(os.path.join(HERE, "2026-11-10_future-underreporting-full_sensitivity.json"),
                      encoding="utf-8"))

N = 0
FAIL = []


def ck(cond, msg):
    global N
    N += 1
    if not cond:
        FAIL.append(msg)


# ---------------------------------------------------------------- 1. independent frame re-derivation
SER, ORDER = {}, []
with open(os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv"),
          newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        SER[r["date"]] = {
            "cases": int(r["national_cumulative_confirmed_cases"]) if r["national_cumulative_confirmed_cases"] else None,
            "deaths": int(r["national_cumulative_confirmed_deaths"]) if r["national_cumulative_confirmed_deaths"] else None}
        ORDER.append(r["date"])

FD = date(2026, 11, 10)
cwe = FD
while cwe.weekday() != 6:
    cwe -= timedelta(days=1)
ck(cwe == date(2026, 11, 8), "current_week_ending recomputed != 2026-11-08")
ck(cwe.weekday() == 6, "current_week_ending is not a Sunday")
mon = cwe - timedelta(days=6)
ck(mon == date(2026, 11, 2), "cohort Monday recomputed != 2026-11-02")

anchor = max(d for d in ORDER if d <= "2026-11-10"
             and (SER[d]["cases"] is not None or SER[d]["deaths"] is not None))
ck(anchor == "2026-11-07", "anchor recomputed != 2026-11-07 (got %s)" % anchor)
ck(SER[anchor]["cases"] == 10920, "anchor cases != 10920")
ck(SER[anchor]["deaths"] == 5323, "anchor deaths != 5323")
ck(FRAME["frame"]["anchor"]["cases"] == 10920 and FRAME["frame"]["anchor"]["deaths"] == 5323,
   "frame anchor disagrees with the CSV")
cut0 = (date.fromisoformat(anchor) - mon).days
ck(cut0 == 5, "cut_0 recomputed != 5")
ck(FRAME["frame"]["cut0_offset_days"] == cut0, "frame cut_0 disagrees")
ck(M.PARAMS["cut0_offset_days"]["value"] == cut0, "model cut_0 disagrees")

# the known series gap
ck("2026-11-02" not in SER, "2026-11-02 unexpectedly present in the series")
ck(FRAME["publication_gap_2026_11_02"]["series_row_missing"] is True, "frame missed the 11-02 gap")
ck(FRAME["publication_gap_2026_11_02"]["sitrep_missing"] is True, "frame missed the 11-02 SitRep gap")
ck(FRAME["publication_gap_2026_11_02"]["implied_1102_cases"] == 74, "11-02 implied cases != 74")
ck(FRAME["publication_gap_2026_11_02"]["implied_1102_deaths"] == 38, "11-02 implied deaths != 38")
ck(SER["2026-11-03"]["cases"] - SER["2026-11-01"]["cases"] == 136, "11-02+11-03 case span != 136")
ck(SER["2026-11-03"]["deaths"] - SER["2026-11-01"]["deaths"] == 72, "11-02+11-03 death span != 72")

# cohort window and like-for-like previous week
ck(SER[anchor]["cases"] - SER["2026-11-01"]["cases"] == 388, "cohort Mon-Sat cases != 388")
ck(SER[anchor]["deaths"] - SER["2026-11-01"]["deaths"] == 197, "cohort Mon-Sat deaths != 197")
ck(SER["2026-10-31"]["cases"] - SER["2026-10-25"]["cases"] == 407, "prev-week Mon-Sat cases != 407")
ck(SER["2026-10-31"]["deaths"] - SER["2026-10-25"]["deaths"] == 216, "prev-week Mon-Sat deaths != 216")
ck(SER["2026-11-01"]["cases"] - SER["2026-10-25"]["cases"] == 472, "W44 complete cases != 472")
ck(SER["2026-11-01"]["deaths"] - SER["2026-10-25"]["deaths"] == 239, "W44 complete deaths != 239")
ck(SER["2026-10-25"]["cases"] - SER["2026-10-18"]["cases"] == 508, "W43 complete cases != 508")

# monotonicity / no backward revision
prev = None
for d in ORDER:
    v = SER[d]["cases"]
    if v is None:
        continue
    ck(prev is None or v >= prev, "cases not monotone at %s" % d)
    prev = v
for d, exp in (("2026-10-31", (10467, 5103)), ("2026-10-24", (9964, 4841)),
               ("2026-10-18", (9552, 4602)), ("2026-10-11", (9066, 4381))):
    ck((SER[d]["cases"], SER[d]["deaths"]) == exp, "past data day %s has been restated" % d)

# the 2026-10-30 death cell, blank at the previous vintage, now carries the PRE-harmonisation value
ck(SER["2026-10-30"]["deaths"] == 5058, "2026-10-30 deaths != 5058")
ck(SER["2026-10-30"]["deaths"] - SER["2026-10-29"]["deaths"] == 32, "10-30 death increment != 32")
ck(SER["2026-10-31"]["deaths"] - SER["2026-10-30"]["deaths"] == 45, "10-31 death increment != 45")
ck(FRAME["harmonisation_followup"]["sitrep169_stated_cum_deaths"] == 5372,
   "SitRep N169 stated cumulative deaths != 5372")
ck(FRAME["harmonisation_followup"]["reapplied_in_week45"] is False,
   "a harmonisation-sized jump appears in the cohort week")
ck(FRAME["harmonisation_followup"]["days_since_withdrawal_at_anchor"] == 7,
   "days since withdrawal != 7")

# publication lag
PUB = FRAME["insp_publication_lag"]
ck(PUB["anchor_published"] == "2026-11-08", "anchor SitRep publication date != 2026-11-08")
ck(PUB["anchor_published_on_or_before_week_end"], "anchor SitRep published after the week end")
ck(PUB["cohort_sunday_published"] is None, "a report for data day 2026-11-08 exists")
ck(PUB["lag_1_count"] == PUB["n"] - 1 and len(PUB["exceptions"]) == 1,
   "publication lag is not 1 day on all but one report")
ck(PUB["exceptions"][0]["data_day"] == "2026-10-11", "the lag exception is not 2026-10-11")
ck(PUB["cohort_data_days_without_report"] == ["2026-11-02", "2026-11-08"],
   "cohort days without a report are not exactly 11-02 and 11-08")

# narrative reconciliation
ck(all(r["closes"] for r in FRAME["death_split_check"]),
   "the community / intra-CTE death split does not close on every published day")
lab = {r["date"]: r for r in FRAME["lab_identity_check"]}
ck(lab["2026-11-04"]["identity_holds"] and lab["2026-11-05"]["identity_holds"],
   "laboratory identity fails on 11-04/11-05")
ck(lab["2026-11-06"]["series_increment"] - lab["2026-11-06"]["positives_stated"] == -1,
   "11-06 identity break != -1")
ck(lab["2026-11-07"]["series_increment"] - lab["2026-11-07"]["positives_stated"] == +1,
   "11-07 identity break != +1")
gaps = [r["case_gap"] for r in FRAME["cum_stated_vs_series"] if r["case_gap"] is not None]
ck(sum(gaps) == -1 and gaps.count(0) == 4, "stated-vs-series case gaps are not a single -1")
ck(all(r["death_gap"] == 0 for r in FRAME["cum_stated_vs_series"]),
   "stated-vs-series death gaps are not all zero")

# backlog-dump screen
for m in ("cases", "deaths"):
    ck(FRAME["backlog_dump_screen"][m]["exceedances"] == [],
       "%s: a cohort-week increment exceeds the backlog-dump screen" % m)

# composition
C = FRAME["composition"]
ck(abs(C["W44_complete"]["w_pm"] - 0.3305) < 5e-4, "W44 complete w_pm != 0.3305")
ck(abs(C["W44_complete"]["w_cte"] - 0.3515) < 5e-4, "W44 complete w_cte != 0.3515")
ck(abs(C["W45_observed"]["w_pm"] - 0.3089) < 5e-4, "cohort-week w_pm != 0.3089")
ck(abs(C["W45_observed"]["w_cte"] - 0.3899) < 5e-4, "cohort-week w_cte != 0.3899")
ck(all(v < 0 for v in C["sunday_correction_w_cte"].values()),
   "not all measured w_cte partial-week corrections are negative")
ck(abs(C["sunday_correction_w_cte"]["W44_from_TueSat"] + 0.0371) < 5e-4,
   "matched Tue-Sat w_cte correction != -0.0371")
ck(abs(C["sunday_correction_w_pm"]["W44_from_TueSat"]) < 0.005,
   "matched Tue-Sat w_pm correction is not near zero")

# testing
T = FRAME["testing"]
ck(T["like_for_like_TueSat"]["samples_per_day_change_pct"] > 0,
   "like-for-like testing throughput did not rise")
ck(T["like_for_like_TueSat"]["positivity_change_pts"] < 0,
   "like-for-like positivity did not fall")

# ---------------------------------------------------------------- 2. CSV schema and values
with open(CSV_PATH, newline="", encoding="utf-8") as fh:
    rdr = csv.reader(fh)
    head = next(rdr)
    rows = list(rdr)
ck(head == M.HEADER, "CSV header does not match the required schema exactly")
ck(len(rows) == 18, "CSV does not have 18 rows (%d)" % len(rows))

with open(PREV_CSV, newline="", encoding="utf-8") as fh:
    prdr = csv.reader(fh)
    phead = next(prdr)
    prows = list(prdr)
ck(phead == head, "header differs from the previous vintage's file")
ck([r[4:7] for r in rows] == [r[4:7] for r in prows],
   "row ordering differs from the previous vintage's file")

QCOL = {c: i for i, c in enumerate(head)}
want = set()
for m in ("cases", "deaths"):
    want.add((m, "unreported_this_week", "0"))
    for k in range(1, 5):
        want.add((m, "late_report_fraction", "+%d" % k))
        want.add((m, "still_unreported_fraction", "+%d" % k))
got = set()
vals = {}
for r in rows:
    ck(r[QCOL["forecast_date"]] == "2026-11-10", "forecast_date wrong")
    ck(r[QCOL["anchor_date"]] == "2026-11-07", "anchor_date wrong")
    ck(r[QCOL["current_week_ending"]] == "2026-11-08", "current_week_ending wrong")
    ck(r[QCOL["country"]] == "DRC", "country is not DRC")
    key = (r[4], r[5], r[6])
    ck(key not in got, "duplicate row %s" % (key,))
    got.add(key)
    vals[key] = [float(x) for x in r[8:]]
    k = 0 if r[6] == "0" else int(r[6][1:])
    ck(r[5] == "unreported_this_week" if r[6] == "0" else r[5] != "unreported_this_week",
       "horizon 0 used for the wrong quantity")
    exp_hwe = (date(2026, 11, 8) + timedelta(days=7 * k)).isoformat()
    ck(r[QCOL["horizon_week_ending"]] == exp_hwe, "horizon_week_ending wrong at %s" % (key,))
    if k > 0:
        ck((date.fromisoformat(exp_hwe) - date(2026, 11, 7)).days == 8 + 7 * (k - 1),
           "days_from_anchor wrong at %s" % (key,))
    q = vals[key]
    for x in q:
        ck(0.0 <= x <= 1.0, "value out of [0,1] at %s" % (key,))
    for i in range(len(q) - 1):
        ck(q[i] <= q[i + 1] + 1e-12, "quantiles not ascending at %s" % (key,))
    for x in r[8:]:
        ck(len(x.split(".")[1]) == 3, "value not written to 3 decimals at %s" % (key,))
ck(got == want, "the set of (metric, quantity, horizon) keys is wrong")

# coherence on the medians, and the monotonicity constraints at EVERY quantile level
MED = QCOL["median"] - 8
for m in ("cases", "deaths"):
    u = vals[(m, "unreported_this_week", "0")][MED]
    s = sum(vals[(m, "late_report_fraction", "+%d" % k)][MED] for k in range(1, 5))
    s += vals[(m, "still_unreported_fraction", "+4")][MED]
    ck(abs(s - u) <= 0.035, "%s: median identity residual %.3f too large" % (m, s - u))
    for lvl in range(19):
        uu = vals[(m, "unreported_this_week", "0")][lvl]
        prev_still = None
        for k in range(1, 5):
            st = vals[(m, "still_unreported_fraction", "+%d" % k)][lvl]
            ck(st <= uu + 1e-12, "%s: still_+%d > unreported at level %d" % (m, k, lvl))
            if prev_still is not None:
                ck(st <= prev_still + 1e-12,
                   "%s: still_unreported not non-increasing at level %d" % (m, lvl))
            prev_still = st

# the published medians match the diagnostics
for m in ("cases", "deaths"):
    ck(abs(vals[(m, "unreported_this_week", "0")][MED]
           - DIAG["headline"][m]["unreported_this_week_median"]) < 1e-3,
       "%s headline median disagrees with the diagnostics" % m)
    ck(abs(vals[(m, "still_unreported_fraction", "+4")][MED]
           - DIAG["headline"][m]["still_plus4_median"]) < 1e-3,
       "%s still_+4 median disagrees with the diagnostics" % m)

# ---------------------------------------------------------------- 3. model internals
P_mat, _ = M.run(n_draws=40_000, seed=M.SEED + 999, keep_diag=False)
res = M.deliverables(P_mat)           # its own assertions are the per-draw coherence proof
for m in res:
    ck(np.all(res[m]["late"] >= -1e-12), "%s: a per-draw late fraction is negative" % m)
    ck(np.all(np.diff(res[m]["p"], axis=1) >= -1e-12), "%s: p_k not non-decreasing" % m)
    ck(np.all(res[m]["still"] <= res[m]["unreported_this_week"][:, None] + 1e-12),
       "%s: still > unreported on some draw" % m)

# NumPy replacements for SciPy, against closed-form values
for x, want_v in ((-3.0, 0.00134989803163), (-1.0, 0.15865525393146),
                  (0.0, 0.5), (0.5, 0.69146246127401),
                  (1.959963984540054, 0.975), (4.0, 0.99996832875817)):
    ck(abs(float(M.ncdf(np.array([x]))[0]) - want_v) < 1e-10, "ncdf wrong at %s" % x)
# P(1, x) = 1 - exp(-x);  P(0.5, x) = erf(sqrt(x))
for x in (0.3, 1.0, 2.5, 7.0):
    ck(abs(float(M.gammainc_lower(np.array([1.0]), np.array([x]))[0]) - (1 - math.exp(-x))) < 2e-9,
       "gammainc_lower(1,%s) wrong" % x)
    ck(abs(float(M.gammainc_lower(np.array([0.5]), np.array([x]))[0]) - math.erf(math.sqrt(x))) < 2e-9,
       "gammainc_lower(0.5,%s) wrong" % x)

# hand-check
ck(HAND["max_abs_residual"] < 0.02, "hand-check residual too large")
for m in ("cases", "deaths"):
    for k in range(5):
        ck(abs(HAND["p_k_handcheck"][m][k] - DIAG["p_k_medians"][m][k]) < 0.02,
           "hand-check p_%d disagrees for %s" % (k, m))
for m in ("cases", "deaths"):
    ck(vals[(m, "unreported_this_week", "0")][MED]
       >= HAND["structural_floor_on_unreported_this_week"] - 1e-9,
       "%s headline is below the structural floor" % m)

# architecture check: every parameter and the cut reset to the 2026-11-03 vintage
AP = SENS["scenarios"]["ALL_as_prev"]
ck(abs(AP["cases"]["unreported_this_week"] - 0.902) < 0.006,
   "architecture check: cases headline does not reproduce 2026-11-03")
ck(abs(AP["cases"]["still_unreported_+4"] - 0.066) < 0.006,
   "architecture check: cases still_+4 does not reproduce 2026-11-03")
ck(abs(AP["deaths"]["unreported_this_week"] - 0.620) < 0.006,
   "architecture check: deaths headline does not reproduce 2026-11-03")
ck(abs(AP["deaths"]["still_unreported_+4"] - 0.071) < 0.006,
   "architecture check: deaths still_+4 does not reproduce 2026-11-03")

# every parameter carries a justification and its previous value
for k, v in M.PARAMS.items():
    ck("why" in v and len(v["why"]) > 20, "parameter %s has no justification" % k)
    ck("prev_vintage" in v, "parameter %s does not carry its 2026-11-03 value" % k)
sc = M.PARAMS["regime_log_mean"]["scorecard"]
ck(abs(sum(sc.values()) - M.PARAMS["regime_log_mean"]["value"]) < 1e-12,
   "the regime scorecard does not sum to regime_log_mean")

# calibration anchors
CAL = DIAG["calibration"]
ck(3.0 <= CAL["living_channel_onset_to_specimen_median_days"] <= 7.8,
   "living-channel onset-to-specimen median outside the NEJM credible interval")
ck(abs(CAL["case_marginal_delay_median_days"] - 8.07) < 1.0,
   "case marginal delay median is far from this outbreak's own onset-to-report measurement")
ck(4.0 <= CAL["case_marginal_delay_median_days"] <= 11.9,
   "case marginal delay median outside the external DRC-EVD range")

# mobility staleness and no prior_forecasts mount
ck(FRAME["mobility"]["weeks_stale_vs_cohort_monday"] is not None
   and FRAME["mobility"]["weeks_stale_vs_cohort_monday"] > 10,
   "mobility staleness not established")
ck(not any(FRAME["prior_forecasts_mount"].values()), "a prior_forecasts mount exists but was not used")

# ---------------------------------------------------------------- report
print("checks run: %d" % N)
if FAIL:
    print("FAILURES (%d):" % len(FAIL))
    for f in FAIL:
        print("  -", f)
    raise SystemExit(1)
print("PASSED (0 failures)")
for m in ("cases", "deaths"):
    u = vals[(m, "unreported_this_week", "0")]
    s4 = vals[(m, "still_unreported_fraction", "+4")]
    print("  %-6s unreported_this_week %.3f (90%% %.3f-%.3f)  still_+4 %.3f (90%% %.3f-%.3f)"
          % (m, u[MED], u[0], u[18], s4[MED], s4[0], s4[18]))
    tot = sum(vals[(m, "late_report_fraction", "+%d" % k)][MED] for k in range(1, 5)) + s4[MED]
    print("         median identity residual %+.3f" % (tot - u[MED]))
