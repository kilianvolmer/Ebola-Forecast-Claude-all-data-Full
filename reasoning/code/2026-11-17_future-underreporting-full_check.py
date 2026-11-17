#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Self-check for the 2026-11-17 reporting-delay / backfill deliverable.

Re-derives the frame independently of the frame builder (straight from the processed CSV),
validates the CSV schema, ranges, ordering, coherence identities and monotonicity, re-runs the
model's coherence assertions on fresh draws, re-checks the NumPy replacements for SciPy against
closed-form values, and asserts the frame facts quoted in the reasoning note.

Run: /usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_check.py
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
M = __import__("2026-11-17_future-underreporting-full_model")

STEM = "2026-11-17_future-underreporting-full"
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-17_full.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-10_full.csv")
FRAME = json.load(open(os.path.join(HERE, STEM + "_frame.json"), encoding="utf-8"))
DIAG = json.load(open(os.path.join(HERE, STEM + "_diagnostics.json"), encoding="utf-8"))
HAND = json.load(open(os.path.join(HERE, STEM + "_handcheck.json"), encoding="utf-8"))
SENS = json.load(open(os.path.join(HERE, STEM + "_sensitivity.json"), encoding="utf-8"))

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

FD = date(2026, 11, 17)
cwe = FD
while cwe.weekday() != 6:
    cwe -= timedelta(days=1)
ck(cwe == date(2026, 11, 15), "current_week_ending recomputed != 2026-11-15")
ck(cwe.weekday() == 6, "current_week_ending is not a Sunday")
mon = cwe - timedelta(days=6)
ck(mon == date(2026, 11, 9), "cohort Monday recomputed != 2026-11-09")
ck(cwe.isocalendar()[1] == 46, "cohort week is not ISO week 46")

anchor = max(d for d in ORDER if d <= "2026-11-17"
             and (SER[d]["cases"] is not None or SER[d]["deaths"] is not None))
ck(anchor == "2026-11-14", "anchor recomputed != 2026-11-14 (got %s)" % anchor)
ck(SER[anchor]["cases"] == 11376, "anchor cases != 11376")
ck(SER[anchor]["deaths"] == 5568, "anchor deaths != 5568")
ck(FRAME["frame"]["anchor"]["cases"] == 11376 and FRAME["frame"]["anchor"]["deaths"] == 5568,
   "frame anchor disagrees with the CSV")
cut0 = (date.fromisoformat(anchor) - mon).days
ck(cut0 == 5, "cut_0 recomputed != 5")
ck(FRAME["frame"]["cut0_offset_days"] == cut0, "frame cut_0 disagrees")
ck(M.PARAMS["cut0_offset_days"]["value"] == cut0, "model cut_0 disagrees")
ck(FRAME["frame"]["cut0_data_day_is_anchor"], "cut_0 data day is not the anchor")

# cohort window: six Mon-Sat days present, the Sunday absent
for i in range(6):
    d = (mon + timedelta(days=i)).isoformat()
    ck(d in SER and SER[d]["cases"] is not None, "cohort data day %s missing from the series" % d)
ck("2026-11-15" not in SER, "a row for 2026-11-15 unexpectedly exists")
ck(FRAME["right_truncation"]["cohort_report_days_missing"] == ["2026-11-15"],
   "cohort report days missing are not exactly the Sunday")
ck(FRAME["right_truncation"]["cohort_sitrep_missing"] == ["2026-11-15"],
   "cohort SitRep days missing are not exactly the Sunday")
ck("2026-11-09" in FRAME["insp_daily_line"]["cohort_week"],
   "no SitRep parsed for the cohort Monday")

# cohort totals and like-for-like previous week
ck(SER[anchor]["cases"] - SER["2026-11-08"]["cases"] == 386, "cohort Mon-Sat cases != 386")
ck(SER[anchor]["deaths"] - SER["2026-11-08"]["deaths"] == 214, "cohort Mon-Sat deaths != 214")
ck(FRAME["cohort_week_observed"] == {"cases": 386, "deaths": 214},
   "frame cohort-week observed disagrees")
ck(SER["2026-11-07"]["cases"] - SER["2026-11-01"]["cases"] == 388, "prev-week Mon-Sat cases != 388")
ck(SER["2026-11-07"]["deaths"] - SER["2026-11-01"]["deaths"] == 197, "prev-week Mon-Sat deaths != 197")
ck(FRAME["previous_week_like_for_like"] == {"cases": 388, "deaths": 197},
   "frame like-for-like previous week disagrees")
ck(SER["2026-11-08"]["cases"] - SER["2026-11-01"]["cases"] == 458, "W45 complete cases != 458")
ck(SER["2026-11-08"]["deaths"] - SER["2026-11-01"]["deaths"] == 228, "W45 complete deaths != 228")
ck(SER["2026-11-01"]["cases"] - SER["2026-10-25"]["cases"] == 472, "W44 complete cases != 472")
ck(SER["2026-11-01"]["deaths"] - SER["2026-10-25"]["deaths"] == 239, "W44 complete deaths != 239")

# occurrence tilt readings
T = FRAME["occurrence_tilt_readings"]
ck(abs(T["cases_per_day"] - math.log(386 / 388) / 7) < 1e-9, "cases tilt reading wrong")
ck(abs(T["deaths_per_day"] - math.log(214 / 197) / 7) < 1e-9, "deaths tilt reading wrong")
ck(T["cases_per_day"] < 0 < T["deaths_per_day"], "the two tilt readings do not straddle zero")
ck(T["complete_week_W45_vs_W44_cases_per_day"] < 0
   and T["complete_week_W45_vs_W44_deaths_per_day"] < 0,
   "the complete-week comparison is not negative on both metrics")

# monotonicity / no backward revision
prev = None
for d in ORDER:
    v = SER[d]["cases"]
    if v is None:
        continue
    ck(prev is None or v >= prev, "cases not monotone at %s" % d)
    prev = v
for d, exp in (("2026-10-11", (9066, 4381)), ("2026-10-18", (9552, 4602)),
               ("2026-10-24", (9964, 4841)), ("2026-10-31", (10467, 5103)),
               ("2026-11-01", (10532, 5126)), ("2026-11-07", (10920, 5323))):
    ck((SER[d]["cases"], SER[d]["deaths"]) == exp, "past data day %s has been restated" % d)
ck(SER["2026-10-30"]["deaths"] == 5058, "2026-10-30 deaths != 5058 (pre-harmonisation path)")
ck(FRAME["series_integrity"]["rows_with_one_metric_missing"] == [],
   "a row carries one metric only")

# the Ituri harmonisation has still not been re-applied
H = FRAME["harmonisation_followup"]
ck(H["sitrep169_stated_cum_deaths"] == 5372, "SitRep N169 stated cumulative deaths != 5372")
ck(H["sitrep170_stated_cum_deaths"] == 5103, "SitRep N170 stated cumulative deaths != 5103")
ck(H["days_since_withdrawal_at_anchor"] == 14, "days since withdrawal != 14")
ck(H["reapplied_in_cohort_week"] is False,
   "a harmonisation-sized jump appears in the cohort week")
ck(H["series_deaths_at_anchor"] == 5568, "series deaths at anchor != 5568")

# publication lag and convention
PUB = FRAME["insp_publication_lag"]
ck(PUB["anchor_published"] == "2026-11-15", "anchor SitRep publication date != 2026-11-15")
ck(PUB["anchor_published_on_or_before_week_end"], "anchor SitRep published after the week end")
ck(PUB["cohort_sunday_published"] is None, "a report for data day 2026-11-15 exists")
ck(PUB["lag_1_count"] == PUB["n"] - 1 and len(PUB["exceptions"]) == 1,
   "publication lag is not 1 day on all but one report")
ck(PUB["exceptions"][0]["data_day"] == "2026-10-11", "the lag exception is not 2026-10-11")
ck(PUB["cohort_data_days_without_report"] == ["2026-11-15"],
   "cohort days without a report are not exactly the Sunday")
pc = {p["data_day"]: p["reported"] for p in FRAME["publication_convention_pharma"]}
ck(pc.get("2026-11-14") == "2026-11-15",
   "the pharma summary does not confirm 'for 14 November (reported 15 November)'")

# narrative reconciliation
ck(all(r["closes"] for r in FRAME["death_split_check"]),
   "the community / intra-CTE death split does not close on every published day")
ck(len(FRAME["death_split_check"]) == 12, "death split not checked on 12 days")
lab = {r["date"]: r for r in FRAME["lab_identity_check"]}
coh_lab = [lab[(mon + timedelta(days=i)).isoformat()] for i in range(6)]
ck(all(r["identity_holds"] for r in coh_lab),
   "the laboratory identity fails on a cohort day")
ck([r["positives"] for r in coh_lab] == [52, 72, 83, 57, 62, 60],
   "cohort-week positives are not 52/72/83/57/62/60")
ck(all(r["case_gap"] == 0 for r in FRAME["cum_stated_vs_series"]),
   "stated-vs-series case gaps are not all zero in the cohort week")
ck(all(r["death_gap"] == 0 for r in FRAME["cum_stated_vs_series"]),
   "stated-vs-series death gaps are not all zero in the cohort week")

# backlog-dump screen
for m in ("cases", "deaths"):
    ck(FRAME["backlog_dump_screen"][m]["exceedances"] == [],
       "%s: a cohort-week increment exceeds the backlog-dump screen" % m)
ck(abs(FRAME["backlog_dump_screen"]["deaths"]["mean_plus_2sd"] - 56.44) < 0.5,
   "death dump screen threshold moved unexpectedly")

# composition
C = FRAME["composition"]
ck(abs(C["W45_complete"]["w_pm"] - 0.3099) < 5e-4, "W45 complete w_pm != 0.3099")
ck(abs(C["W45_complete"]["w_cte"] - 0.3737) < 5e-4, "W45 complete w_cte != 0.3737")
ck(abs(C["W46_MonSat"]["w_pm"] - 0.3212) < 5e-4, "cohort-week w_pm != 0.3212")
ck(abs(C["W46_MonSat"]["w_cte"] - 0.4206) < 5e-4, "cohort-week w_cte != 0.4206")
ck(C["W46_MonSat"]["pm"] == 124 and C["W46_MonSat"]["cases"] == 386,
   "cohort-week post-mortem confirmations / cases are not 124 / 386")
ck(C["W46_MonSat"]["cte"] == 90 and C["W46_MonSat"]["deaths"] == 214,
   "cohort-week intra-CTE deaths / deaths are not 90 / 214")
ck(all(v < 0 for v in C["sunday_correction_w_cte"].values()),
   "not all measured w_cte partial-week corrections are negative")
ck(abs(C["sunday_correction_w_cte"]["W45_from_TueSat"] + 0.0163) < 5e-4,
   "matched Tue-Sat w_cte correction for W45 != -0.0163")
for k in ("W44_from_TueSat", "W45_from_TueSat"):
    ck(abs(C["sunday_correction_w_pm"][k]) < 0.005,
       "matched w_pm correction %s is not near zero" % k)
_mean_cte_corr = sum(C["sunday_correction_w_cte"].values()) / len(C["sunday_correction_w_cte"])
ck(abs(_mean_cte_corr + 0.0301) < 1e-3, "mean w_cte correction != -0.0301")
ck(abs(M.PARAMS["w_cte_mean"]["value"]
       - 0.5 * ((C["W46_MonSat"]["w_cte"] + _mean_cte_corr) + C["W45_complete"]["w_cte"])) < 0.003,
   "w_cte_mean is not the midpoint of the corrected cohort reading and complete W45")

# testing
TT = FRAME["testing"]
ck(TT["W46_TueSat"]["samples"] == 2971 and TT["W46_TueSat"]["positives"] == 334,
   "cohort-week Tue-Sat testing totals != 2971 / 334")
ck(TT["W45_TueSat"]["samples"] == 2300 and TT["W45_TueSat"]["positives"] == 314,
   "previous-week Tue-Sat testing totals != 2300 / 314")
ck(abs(TT["like_for_like_TueSat"]["samples_per_day_change_pct"] - 29.17) < 0.1,
   "like-for-like throughput change != +29.2%")
ck(abs(TT["like_for_like_TueSat"]["positivity_change_pts"] + 2.41) < 0.02,
   "like-for-like positivity change != -2.41 pt")

# the burial channel slowed
Q = FRAME["burial_queue_summary"]
ck(abs(Q["previous_week_depths"]["2026-11-03"] - 0.227) < 5e-4,
   "previous-week queue depth on 11-03 does not reproduce 0.227")
ck(abs(Q["previous_week_depths"]["2026-11-04"] - 0.347) < 5e-4,
   "previous-week queue depth on 11-04 does not reproduce 0.347")
ck(abs(Q["cohort_week_mean_depth"] - 0.4693) < 1e-3, "cohort-week mean queue depth != 0.469")
ck(abs(Q["previous_week_mean_depth"] - 0.2870) < 1e-3, "previous-week mean queue depth != 0.287")
ck(Q["cohort_week_mean_depth"] > Q["previous_week_mean_depth"], "the queue did not lengthen")
ck(abs(100.0 * (Q["cohort_week_mean_depth"] / Q["previous_week_mean_depth"] - 1) - 63.5) < 1.0,
   "queue lengthening is not about +63.5%")
S = FRAME["swab_throughput_summary"]
ck(abs(S["cohort_week_mean_per_day"] - 93.33) < 0.1, "cohort-week swab throughput != 93.3/day")
ck(abs(S["previous_week_mean_per_day"] - 133.0) < 0.1, "previous-week swab throughput != 133.0/day")
ck(abs(S["change_pct"] + 29.8) < 0.2, "swab throughput change != -29.8%")

# the direct specimen-side right-truncation measurements
LP = {(r["date"], r["what"]): r for r in FRAME["lab_pending_counts"]}
ck(LP[("2026-11-14", "Nord-Ubangi blocked")]["pending"] == 51,
   "Yakoma pending samples on the anchor day != 51")
ck(LP[("2026-11-12", "Nord-Ubangi pending")]["pending"] == 18,
   "Yakoma pending samples on 12 November != 18")
nk12 = LP[("2026-11-12", "North Kivu in process")]
nk14 = LP[("2026-11-14", "North Kivu in process")]
ck((nk12["pending"], nk12["denominator"]) == (3, 309), "North Kivu 12 Nov in-process != 3 of 309")
ck((nk14["pending"], nk14["denominator"]) == (118, 250), "North Kivu 14 Nov in-process != 118 of 250")
ck(abs(nk14["pending"] / nk14["denominator"] - 0.472) < 0.002,
   "North Kivu anchor-day in-process share != 47.2%")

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
got, vals = set(), {}
for r in rows:
    ck(r[QCOL["forecast_date"]] == "2026-11-17", "forecast_date wrong")
    ck(r[QCOL["anchor_date"]] == "2026-11-14", "anchor_date wrong")
    ck(r[QCOL["current_week_ending"]] == "2026-11-15", "current_week_ending wrong")
    ck(r[QCOL["country"]] == "DRC", "country is not DRC")
    key = (r[4], r[5], r[6])
    ck(key not in got, "duplicate row %s" % (key,))
    got.add(key)
    vals[key] = [float(x) for x in r[8:]]
    k = 0 if r[6] == "0" else int(r[6][1:])
    ck((r[5] == "unreported_this_week") == (r[6] == "0"),
       "horizon 0 used for the wrong quantity")
    exp_hwe = (date(2026, 11, 15) + timedelta(days=7 * k)).isoformat()
    ck(r[QCOL["horizon_week_ending"]] == exp_hwe, "horizon_week_ending wrong at %s" % (key,))
    if k > 0:
        ck((date.fromisoformat(exp_hwe) - date(2026, 11, 14)).days == 8 + 7 * (k - 1),
           "days_from_anchor wrong at %s" % (key,))
    q = vals[key]
    for x in q:
        ck(0.0 <= x <= 1.0, "value out of [0,1] at %s" % (key,))
    for i in range(len(q) - 1):
        ck(q[i] <= q[i + 1] + 1e-12, "quantiles not ascending at %s" % (key,))
    for x in r[8:]:
        ck(len(x.split(".")[1]) == 3, "value not written to 3 decimals at %s" % (key,))
ck(got == want, "the set of (metric, quantity, horizon) keys is wrong")

# coherence on the medians, and the constraints at EVERY quantile level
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

for x, want_v in ((-3.0, 0.00134989803163), (-1.0, 0.15865525393146),
                  (0.0, 0.5), (0.5, 0.69146246127401),
                  (1.959963984540054, 0.975), (4.0, 0.99996832875817)):
    ck(abs(float(M.ncdf(np.array([x]))[0]) - want_v) < 1e-10, "ncdf wrong at %s" % x)
for x in (0.3, 1.0, 2.5, 7.0):
    ck(abs(float(M.gammainc_lower(np.array([1.0]), np.array([x]))[0]) - (1 - math.exp(-x))) < 2e-9,
       "gammainc_lower(1,%s) wrong" % x)
    ck(abs(float(M.gammainc_lower(np.array([0.5]), np.array([x]))[0]) - math.erf(math.sqrt(x))) < 2e-9,
       "gammainc_lower(0.5,%s) wrong" % x)

# hand-check, by a different numerical route
ck(HAND["max_abs_residual"] < 0.02, "hand-check residual too large")
for m in ("cases", "deaths"):
    for k in range(5):
        ck(abs(HAND["p_k_handcheck"][m][k] - DIAG["p_k_medians"][m][k]) < 0.02,
           "hand-check p_%d disagrees for %s" % (k, m))
ck(abs(HAND["structural_floor_on_unreported_this_week"] - 1.0 / 7.0) < 1e-6,
   "structural floor != 1/7 at a flat occurrence tilt")
for m in ("cases", "deaths"):
    ck(vals[(m, "unreported_this_week", "0")][MED]
       >= HAND["structural_floor_on_unreported_this_week"] - 1e-9,
       "%s headline is below the structural floor" % m)

# architecture check: every parameter and the cut reset to the 2026-11-10 vintage
AP = SENS["scenarios"]["ALL_as_prev"]
for metric, field, target in (("cases", "unreported_this_week", 0.896),
                              ("cases", "still_unreported_+4", 0.062),
                              ("deaths", "unreported_this_week", 0.601),
                              ("deaths", "still_unreported_+4", 0.071)):
    ck(abs(AP[metric][field] - target) < 0.006,
       "architecture check: %s %s does not reproduce the 2026-11-10 published value" % (metric, field))

# every parameter carries a justification and its previous value
for k, v in M.PARAMS.items():
    ck("why" in v and len(v["why"]) > 20, "parameter %s has no justification" % k)
    ck("prev_vintage" in v, "parameter %s does not carry its 2026-11-10 value" % k)
sc = M.PARAMS["regime_log_mean"]["scorecard"]
ck(abs(sum(sc.values()) - M.PARAMS["regime_log_mean"]["value"]) < 1e-12,
   "the regime scorecard does not sum to regime_log_mean")
ck(sc["publication_outage"] == 0.0, "the publication-outage charge is not zero this week")
ck(sc["testing_throughput_and_positivity"] < 0, "the testing charge is not negative")

# calibration anchors
CAL = DIAG["calibration"]
ck(3.0 <= CAL["living_channel_onset_to_specimen_median_days"] <= 7.8,
   "living-channel onset-to-specimen median outside the NEJM credible interval")
ck(abs(CAL["case_marginal_delay_median_days"] - 8.074) < 1.0,
   "case marginal delay median is far from this outbreak's own onset-to-report measurement")
ck(4.0 <= CAL["case_marginal_delay_median_days"] <= 11.9,
   "case marginal delay median outside the external DRC-EVD range")

# mobility staleness and no prior_forecasts mount
ck(FRAME["mobility"]["weeks_stale_vs_cohort_monday"] is not None
   and FRAME["mobility"]["weeks_stale_vs_cohort_monday"] > 10,
   "mobility staleness not established")
ck(not any(FRAME["prior_forecasts_mount"].values()),
   "a prior_forecasts mount exists but was not used")

# ex-post score of the previous vintage's completion rule
CE = FRAME["completion_rule_expost"]
ck(abs(CE["prev_projection_error_pct"]["cases"] - 1.376) < 0.01,
   "previous completion-rule case error != +1.38%")
ck(abs(CE["prev_projection_error_pct"]["deaths"] + 0.482) < 0.01,
   "previous completion-rule death error != -0.48%")
ck(abs(CE["realised_MonSat_share_cases"] - 0.8472) < 5e-4, "realised W45 Mon-Sat case share wrong")
ck(abs(CE["realised_MonSat_share_deaths"] - 0.8640) < 5e-4, "realised W45 Mon-Sat death share wrong")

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
