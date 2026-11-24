#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Self-check for the 2026-11-24 reporting-delay / backfill deliverable.

Re-derives the frame independently of the frame builder (straight from the processed CSV),
validates the CSV schema, ranges, ordering, coherence identities and monotonicity, re-runs the
model's coherence assertions on fresh draws, re-checks the NumPy replacements for SciPy against
closed-form values, and asserts every frame fact quoted in the reasoning note.

Run: /usr/bin/python3 -I reasoning/code/2026-11-24_future-underreporting-full_check.py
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
M = __import__("2026-11-24_future-underreporting-full_model")

STEM = "2026-11-24_future-underreporting-full"
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-24_full.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-17_full.csv")
FRAME = json.load(open(os.path.join(HERE, STEM + "_frame.json"), encoding="utf-8"))
DIAG = json.load(open(os.path.join(HERE, STEM + "_diagnostics.json"), encoding="utf-8"))
HAND = json.load(open(os.path.join(HERE, STEM + "_handcheck.json"), encoding="utf-8"))
SENS = json.load(open(os.path.join(HERE, STEM + "_sensitivity.json"), encoding="utf-8"))
IC = json.load(open(os.path.join(HERE, STEM + "_implied_counts.json"), encoding="utf-8"))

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

FD = date(2026, 11, 24)
cwe = FD
while cwe.weekday() != 6:
    cwe -= timedelta(days=1)
ck(cwe == date(2026, 11, 22), "current_week_ending recomputed != 2026-11-22")
ck(cwe.weekday() == 6, "current_week_ending is not a Sunday")
mon = cwe - timedelta(days=6)
ck(mon == date(2026, 11, 16), "cohort Monday recomputed != 2026-11-16")
ck(cwe.isocalendar()[1] == 47, "cohort week is not ISO week 47")
ck(FRAME["frame"]["iso_week"] == "2026-W47", "frame ISO week != 2026-W47")

anchor = max(d for d in ORDER if d <= "2026-11-24"
             and (SER[d]["cases"] is not None or SER[d]["deaths"] is not None))
ck(anchor == "2026-11-20", "anchor recomputed != 2026-11-20 (got %s)" % anchor)
ck(date.fromisoformat(anchor).weekday() == 4, "the anchor is not a Friday")
ck(SER[anchor]["cases"] == 11762, "anchor cases != 11762")
ck(SER[anchor]["deaths"] == 5775, "anchor deaths != 5775")
ck(FRAME["frame"]["anchor"]["cases"] == 11762 and FRAME["frame"]["anchor"]["deaths"] == 5775,
   "frame anchor disagrees with the CSV")
anchor_off = (date.fromisoformat(anchor) - mon).days
ck(anchor_off == 4, "anchor offset recomputed != 4")
ck(FRAME["frame"]["anchor_offset_days"] == anchor_off, "frame anchor offset disagrees")

# the cut is the PUBLICATION reading: data day Saturday 2026-11-21, published Sunday 2026-11-22
ck(FRAME["frame"]["cut0_offset_days"] == 5, "frame cut_0 != 5")
ck(M.PARAMS["cut0_offset_days"]["value"] == 5, "model cut_0 != 5")
ck(FRAME["frame"]["cut0_data_day"] == "2026-11-21", "cut_0 data day != 2026-11-21")
ck(FRAME["frame"]["cut0_data_day_is_anchor"] is False,
   "cut_0 data day is the anchor; the two readings have NOT diverged and the mixture is wrong")
ck(FRAME["frame"]["cut0_anchor_literal_offset_days"] == 4,
   "the anchor-literal cut is not 4")
ck(0.0 < M.PARAMS["cut0_minus1_prob"]["value"] < 0.5,
   "the cut mixture probability is not a small positive weight")
ck(abs(DIAG["cut0_mixture"]["minus1_prob_realised"]
       - M.PARAMS["cut0_minus1_prob"]["value"]) < 0.005,
   "the realised cut mixture weight does not match its target")

# cohort window: five Mon-Fri days present, the Saturday and Sunday absent
for i in range(5):
    d = (mon + timedelta(days=i)).isoformat()
    ck(d in SER and SER[d]["cases"] is not None, "cohort data day %s missing from the series" % d)
for d in ("2026-11-21", "2026-11-22"):
    ck(d not in SER, "a row for %s unexpectedly exists" % d)
ck(FRAME["right_truncation"]["cohort_report_days_missing"] == ["2026-11-21", "2026-11-22"],
   "cohort report days missing are not exactly the Saturday and Sunday")
ck(FRAME["right_truncation"]["cohort_sitrep_missing"] == ["2026-11-21", "2026-11-22"],
   "cohort SitRep days missing are not exactly the Saturday and Sunday")
ck("2026-11-16" in FRAME["insp_daily_line"]["cohort_week"],
   "no SitRep parsed for the cohort Monday")
ck(len(FRAME["frame"]["horizons"]) == 5, "five horizon rows not produced")

# cohort totals and like-for-like previous week (Mon-Fri on both)
ck(SER[anchor]["cases"] - SER["2026-11-15"]["cases"] == 330, "cohort Mon-Fri cases != 330")
ck(SER[anchor]["deaths"] - SER["2026-11-15"]["deaths"] == 182, "cohort Mon-Fri deaths != 182")
ck(FRAME["cohort_week_observed"] == {"cases": 330, "deaths": 182},
   "frame cohort-week observed disagrees")
ck(SER["2026-11-13"]["cases"] - SER["2026-11-08"]["cases"] == 326, "prev-week Mon-Fri cases != 326")
ck(SER["2026-11-13"]["deaths"] - SER["2026-11-08"]["deaths"] == 178, "prev-week Mon-Fri deaths != 178")
ck(FRAME["previous_week_like_for_like"] == {"cases": 326, "deaths": 178},
   "frame like-for-like previous week disagrees")
ck(SER["2026-11-15"]["cases"] - SER["2026-11-08"]["cases"] == 442, "W46 complete cases != 442")
ck(SER["2026-11-15"]["deaths"] - SER["2026-11-08"]["deaths"] == 239, "W46 complete deaths != 239")
ck(SER["2026-11-08"]["cases"] - SER["2026-11-01"]["cases"] == 458, "W45 complete cases != 458")
ck(SER["2026-11-08"]["deaths"] - SER["2026-11-01"]["deaths"] == 228, "W45 complete deaths != 228")

# WHO's independent week-46 total reproduces the series exactly
W = FRAME["expost"]["who_week46_cross_check"]
ck(W.get("agrees_with_series") is True, "WHO's week-46 total does not agree with the series")
ck((W.get("cases"), W.get("deaths")) == (442, 239), "WHO week-46 total != 442 / 239")

# occurrence tilt readings
T = FRAME["occurrence_tilt_readings"]
ck(abs(T["cases_per_day"] - math.log(330 / 326) / 7) < 1e-9, "cases tilt reading wrong")
ck(abs(T["deaths_per_day"] - math.log(182 / 178) / 7) < 1e-9, "deaths tilt reading wrong")
ck(T["cases_per_day"] > 0 and T["deaths_per_day"] > 0,
   "the partial-week tilt readings are not both positive")
ck(T["complete_week_W46_vs_W45_cases_per_day"] < 0
   < T["complete_week_W46_vs_W45_deaths_per_day"],
   "the complete-week readings do not straddle zero")
ck(max(abs(T["cases_per_day"]), abs(T["deaths_per_day"]),
       abs(T["complete_week_W46_vs_W45_cases_per_day"]),
       abs(T["complete_week_W46_vs_W45_deaths_per_day"])) < 0.007,
   "a tilt reading is further than 0.007/day from zero")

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
               ("2026-11-01", (10532, 5126)), ("2026-11-07", (10920, 5323)),
               ("2026-11-14", (11376, 5568))):
    ck((SER[d]["cases"], SER[d]["deaths"]) == exp, "past data day %s has been restated" % d)
ck(SER["2026-10-30"]["deaths"] == 5058, "2026-10-30 deaths != 5058 (pre-harmonisation path)")
ck(FRAME["series_integrity"]["rows_with_one_metric_missing"] == [],
   "a row carries one metric only")
ck(FRAME["series_integrity"]["last_date"] == "2026-11-20", "series last date != 2026-11-20")

# the Ituri harmonisation has still not been re-applied
H = FRAME["harmonisation_followup"]
ck(H["sitrep169_stated_cum_deaths"] == 5372, "SitRep N169 stated cumulative deaths != 5372")
ck(H["sitrep170_stated_cum_deaths"] == 5103, "SitRep N170 stated cumulative deaths != 5103")
ck(H["days_since_withdrawal_at_anchor"] == 20, "days since withdrawal != 20")
ck(H["reapplied_in_cohort_week"] is False,
   "a harmonisation-sized jump appears in the cohort week")
ck(H["series_deaths_at_anchor"] == 5775, "series deaths at anchor != 5775")

# publication lag, convention, and the ex-post ingestion test
PUB = FRAME["insp_publication_lag"]
ck(PUB["anchor_published"] == "2026-11-21", "anchor SitRep publication date != 2026-11-21")
ck(PUB["anchor_published_on_or_before_week_end"], "anchor SitRep published after the week end")
ck(PUB["lag_1_count"] == PUB["n"] - 1 and len(PUB["exceptions"]) == 1,
   "publication lag is not 1 day on all but one report")
ck(PUB["exceptions"][0]["data_day"] == "2026-10-11", "the lag exception is not 2026-10-11")
ck(PUB["latest_data_day_with_report"] == "2026-11-20",
   "the newest INSP report in the corpus is not for data day 2026-11-20")
ck(PUB["cohort_data_days_without_report"] == ["2026-11-21", "2026-11-22"],
   "cohort days without a report are not exactly the Saturday and Sunday")
ck(PUB["cut0_data_day_observed"] is False,
   "the cut_0 data day is observed; it should be one day beyond the anchor")
pc = {p["data_day"]: p["reported"] for p in FRAME["publication_convention_pharma"]}
ck(pc.get("2026-11-20") == "2026-11-21",
   "the pharma summary does not confirm 'for 20 November (reported 21 November)'")
EX = FRAME["expost"]["ingestion_vs_publication"]
ck(EX["verdict"] == "ingestion lag, not publication pause",
   "the ex-post ingestion test did not resolve")
ck(EX["publication_dates_now_known"]["2026-11-15"] == "2026-11-16",
   "data day 2026-11-15 was not published on 2026-11-16")
ck(EX["now_in_series"]["2026-11-15"]["cases"] == 11432,
   "data day 2026-11-15 is not in the series at 11432 cases")

# narrative reconciliation
DS = FRAME["death_split_check"]
ck(all(r["closes"] for r in DS),
   "the community / intra-CTE death split does not close on every published day")
ck(len(DS) == 12, "death split not checked on 12 days")
ck(sum(1 for r in DS if r["matches_series"]) == 11,
   "the stated day total does not match the series on exactly 11 of 12 days")
ck([r["date"] for r in DS if not r["matches_series"]] == ["2026-11-16"],
   "the stated-vs-series death mismatch is not on 2026-11-16")
lab = {r["date"]: r for r in FRAME["lab_identity_check"]}
coh_lab = [lab[(mon + timedelta(days=i)).isoformat()] for i in range(5)]
ck(all(r["identity_holds"] for r in coh_lab),
   "the laboratory identity fails on a cohort day")
ck([r["positives"] for r in coh_lab] == [72, 109, 67, 43, 39],
   "cohort-week positives are not 72/109/67/43/39")
ck(all(r["case_gap"] == 0 for r in FRAME["cum_stated_vs_series"]),
   "stated-vs-series case gaps are not all zero in the cohort week")
ck(all(r["death_gap"] == 0 for r in FRAME["cum_stated_vs_series"]),
   "stated-vs-series death gaps are not all zero in the cohort week")
ck(len(FRAME["cum_stated_vs_series"]) == 5, "stated cumulative not checked on five days")

# backlog-dump screen: the case screen is tripped once, and the laboratory identity closes it
DUMP = FRAME["backlog_dump_screen"]
ck(DUMP["cases"]["exceedances"] == ["2026-11-17"],
   "the case dump screen exceedance is not exactly 2026-11-17")
ck(DUMP["deaths"]["exceedances"] == [],
   "deaths: a cohort-week increment exceeds the backlog-dump screen")
ck(lab["2026-11-17"]["identity_holds"] and lab["2026-11-17"]["positives"] == 109,
   "the 17 November exceedance is not closed by the laboratory identity")
ck(abs(DUMP["deaths"]["mean_plus_2sd"] - 56.2) < 0.5,
   "death dump screen threshold moved unexpectedly")

# composition
C = FRAME["composition"]
ck(abs(C["W46_complete"]["w_pm"] - 0.3213) < 5e-4, "W46 complete w_pm != 0.3213")
ck(abs(C["W46_complete"]["w_cte"] - 0.4059) < 5e-4, "W46 complete w_cte != 0.4059")
ck(abs(C["W47_MonFri"]["w_pm"] - 0.3545) < 5e-4, "cohort-week w_pm != 0.3545")
ck(abs(C["W47_MonFri"]["w_cte"] - 0.3641) < 5e-4, "cohort-week w_cte != 0.3641")
ck(C["W47_MonFri"]["pm"] == 117 and C["W47_MonFri"]["cases"] == 330,
   "cohort-week post-mortem confirmations / cases are not 117 / 330")
ck(C["W47_MonFri"]["cte"] == 67 and C["W47_MonFri"]["deaths"] == 184,
   "cohort-week intra-CTE deaths / day-total deaths are not 67 / 184")
ck(C["W46_complete"]["cases"] == 442 and C["W46_complete"]["deaths"] == 239,
   "the W46 daily line does not sum to the series week total")
WS = FRAME["expost"]["who_community_facility_split"]
ck(abs(WS["w46_w_cte"] - C["W46_complete"]["w_cte"]) < 5e-4,
   "WHO's week-46 facility share does not reproduce INSP's own daily split")
ck(abs(WS["w45_w_cte"] - C["W45_complete"]["w_cte"]) > 0.02,
   "the week-45 WHO / INSP w_cte disagreement has gone away unnoticed")
ck(abs(C["monfri_correction_mean"]["w_pm"] + 0.0076) < 1e-3,
   "mean Mon-Fri w_pm correction != -0.0076")
ck(abs(C["monfri_correction_mean"]["w_cte"] - 0.0038) < 1e-3,
   "mean Mon-Fri w_cte correction != +0.0038")
ck(C["monfri_correction_w_cte"]["W45"] * C["monfri_correction_w_cte"]["W46"] < 0,
   "the two measured w_cte corrections no longer change sign")
# the two composition parameters sit between their corrected-cohort and pooled readings
for key, pname in (("w_pm", "w_pm_mean"), ("w_cte", "w_cte_mean")):
    lo = min(C["corrected_cohort"][key], C["pooled_W46complete_plus_W47obs"][key])
    hi = max(C["corrected_cohort"][key], C["pooled_W46complete_plus_W47obs"][key])
    ck(lo - 1e-9 <= M.PARAMS[pname]["value"] <= hi + 1e-9,
       "%s is not between the corrected-cohort and pooled readings" % pname)

# testing
TT = FRAME["testing"]
ck(TT["W47_MonFri"]["samples"] == 3177 and TT["W47_MonFri"]["positives"] == 330,
   "cohort-week Mon-Fri testing totals != 3177 / 330")
ck(TT["W46_MonFri"]["samples"] == 2894 and TT["W46_MonFri"]["positives"] == 326,
   "previous-week Mon-Fri testing totals != 2894 / 326")
ck(abs(TT["like_for_like_MonFri"]["samples_per_day_change_pct"] - 9.78) < 0.05,
   "like-for-like throughput change != +9.78%")
ck(abs(TT["like_for_like_MonFri"]["positivity_change_pts"] + 0.878) < 0.02,
   "like-for-like positivity change != -0.88 pt")
ck(TT["W47_MonFri"]["positives"] == sum(r["positives"] for r in coh_lab),
   "the testing positives and the laboratory identity disagree")

# the burial channel: the same parser reproduces the previous vintage's three depths
Q = FRAME["burial_queue_summary"]
for d, v in (("2026-11-11", 0.662), ("2026-11-12", 0.316), ("2026-11-13", 0.431)):
    ck(abs(Q["previous_week_depths"][d] - v) < 1e-3,
       "previous-week queue depth on %s does not reproduce %.3f" % (d, v))
ck(abs(Q["previous_week_mean_depth"] - 0.4693) < 1e-3, "previous-week mean queue depth != 0.469")
ck(abs(Q["cohort_week_mean_depth"] - 1.103) < 2e-3, "cohort-week mean queue depth != 1.103")
ck(abs(Q["cohort_week_pooled_depth"] - 0.3810) < 1e-3, "cohort-week pooled queue depth != 0.381")
ck(abs(Q["previous_week_pooled_depth"] - 0.4483) < 1e-3, "previous-week pooled queue depth != 0.448")
ck(Q["cohort_week_mean_depth"] > Q["previous_week_mean_depth"]
   and Q["cohort_week_pooled_depth"] < Q["previous_week_pooled_depth"],
   "the two queue readings no longer disagree in direction")
S = FRAME["swab_throughput_summary"]
ck(abs(S["cohort_week_mean_per_day"] - 75.4) < 0.1, "cohort-week swab throughput != 75.4/day")
ck(abs(S["previous_week_mean_per_day"] - 79.4) < 0.1, "previous-week swab throughput != 79.4/day")
ck(abs(S["change_pct"] + 5.04) < 0.1, "swab throughput change != -5.0%")
ck(S["cohort_week_min_day"] == 12 and S["previous_week_min_day"] == 65,
   "the cohort-week swab minimum / previous-week minimum are not 12 / 65")
# the death channel was slowed, but by less than the mean-of-ratios queue reading alone implies
prev_mid = sum(M.PARAMS["death_to_pm_result_median"]["prev_vintage"]) / 2.0
now_mid = sum(M.PARAMS["death_to_pm_result_median"]["value"]) / 2.0
ck(now_mid > prev_mid, "the burial channel was not slowed")
ck(now_mid / prev_mid - 1.0 < (Q["cohort_week_mean_depth"] / Q["previous_week_mean_depth"] - 1.0),
   "the burial median was moved by at least the full mean-of-ratios queue reading")

# the direct specimen-side right-truncation measurements
LP = {(r["date"], r["what"]): r for r in FRAME["lab_pending_counts"]}
ck(LP[("2026-11-14", "Nord-Ubangi blocked")]["pending"] == 51,
   "Yakoma blocked samples on 14 November != 51")
nk14 = LP[("2026-11-14", "North Kivu in process")]
nk16 = LP[("2026-11-16", "North Kivu in process")]
ck((nk14["pending"], nk14["denominator"]) == (118, 250), "North Kivu 14 Nov in-process != 118 of 250")
ck((nk16["pending"], nk16["denominator"]) == (1, 165), "North Kivu 16 Nov in-process != 1 of 165")
ck(abs(nk14["pending"] / nk14["denominator"] - 0.472) < 0.002,
   "North Kivu 14 Nov in-process share != 47.2%")
ck(abs(nk16["pending"] / nk16["denominator"] - 0.006) < 0.002,
   "North Kivu 16 Nov in-process share != 0.6%")
it20 = LP[("2026-11-20", "Ituri none in progress")]
ck((it20["pending"], it20["denominator"]) == (0, 320),
   "Ituri on the anchor day is not 0 of 320 samples in progress")
ck(LP[("2026-11-15", "Ituri in process")]["pending"] == 60,
   "Ituri 15 November in-process != 60")
ck(("2026-11-19", "Bas-Uele awaiting") in LP and ("2026-11-19", "Nord-Ubangi under analysis") in LP,
   "the peripheral-province pending counts of 19 November are missing")

# no new / reactivated health zone inside the cohort week
ZE = FRAME["health_zone_events"]
counts = [(z["date"], z["health_zones"], z["health_areas"]) for z in ZE if z["kind"] == "counts"]
ck(len(counts) == 5 and all(c[1] == 68 and c[2] == 248 for c in counts),
   "the affected health-zone / health-area counts are not 68 / 248 on all five cohort days")
ck(not any(z["kind"] == "reactivation" for z in ZE),
   "a health-zone reactivation appears inside the cohort week")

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
    ck(r[QCOL["forecast_date"]] == "2026-11-24", "forecast_date wrong")
    ck(r[QCOL["anchor_date"]] == "2026-11-20", "anchor_date wrong")
    ck(r[QCOL["current_week_ending"]] == "2026-11-22", "current_week_ending wrong")
    ck(r[QCOL["country"]] == "DRC", "country is not DRC")
    key = (r[4], r[5], r[6])
    ck(key not in got, "duplicate row %s" % (key,))
    got.add(key)
    vals[key] = [float(x) for x in r[8:]]
    k = 0 if r[6] == "0" else int(r[6][1:])
    ck((r[5] == "unreported_this_week") == (r[6] == "0"),
       "horizon 0 used for the wrong quantity")
    exp_hwe = (date(2026, 11, 22) + timedelta(days=7 * k)).isoformat()
    ck(r[QCOL["horizon_week_ending"]] == exp_hwe, "horizon_week_ending wrong at %s" % (key,))
    if k > 0:
        ck(exp_hwe in ("2026-11-29", "2026-12-06", "2026-12-13", "2026-12-20"),
           "horizon_week_ending is not one of the four run-parameter Sundays")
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

# hand-check, by a different numerical route, against the PURE cut re-runs
ck(HAND["max_abs_residual"] < 0.02, "hand-check residual too large")
for tag in ("cut0_5", "cut0_4"):
    for m in ("cases", "deaths"):
        for k in range(5):
            ck(abs(HAND["p_k_handcheck"][tag][m][k]
                   - DIAG["pure_cut_runs"][tag][m]["p_k_medians"][k]) < 0.02,
               "hand-check p_%d disagrees for %s at %s" % (k, m, tag))
ck(abs(HAND["structural_floor_on_unreported_this_week"]["cut0_5"] - 1.0 / 7.0) < 1e-6,
   "structural floor at cut_0 = 5 != 1/7 under a flat occurrence tilt")
ck(abs(HAND["structural_floor_on_unreported_this_week"]["cut0_4"] - 2.0 / 7.0) < 1e-6,
   "structural floor at cut_0 = 4 != 2/7 under a flat occurrence tilt")
for m in ("cases", "deaths"):
    ck(vals[(m, "unreported_this_week", "0")][MED]
       >= HAND["structural_floor_on_unreported_this_week"]["cut0_5"] - 1e-9,
       "%s headline is below the structural floor" % m)

# the published base case sits between the two pure-cut readings
for m in ("cases", "deaths"):
    lo = DIAG["pure_cut_runs"]["cut0_5"][m]["unreported_this_week_median"]
    hi = DIAG["pure_cut_runs"]["cut0_4"][m]["unreported_this_week_median"]
    ck(lo - 1e-6 <= vals[(m, "unreported_this_week", "0")][MED] <= hi + 1e-6,
       "%s base-case headline is not between the cut0_5 and cut0_4 readings" % m)

# architecture check: every parameter and the cut reset to the 2026-11-17 vintage
AP = SENS["scenarios"]["ALL_as_prev"]
for metric, field, target in (("cases", "unreported_this_week", 0.898),
                              ("cases", "still_unreported_+4", 0.066),
                              ("deaths", "unreported_this_week", 0.610),
                              ("deaths", "still_unreported_+4", 0.083)):
    ck(abs(AP[metric][field] - target) < 0.006,
       "architecture check: %s %s does not reproduce the 2026-11-17 published value" % (metric, field))

# every parameter carries a justification and its previous value
for k, v in M.PARAMS.items():
    ck("why" in v and len(v["why"]) > 20, "parameter %s has no justification" % k)
    ck("prev_vintage" in v, "parameter %s does not carry its 2026-11-17 value" % k)
sc = M.PARAMS["regime_log_mean"]["scorecard"]
ck(abs(sum(sc.values()) - M.PARAMS["regime_log_mean"]["value"]) < 1e-12,
   "the regime scorecard does not sum to regime_log_mean")
ck(sc["testing_throughput_and_positivity"] < 0, "the testing charge is not negative")
ck(sc["measured_specimen_pending_at_the_cut"] < 0, "the pending charge is not negative")
ck(sc["security_and_stoppage"] > 0, "the security charge is not positive")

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

# ex-post score of the previous vintage's 7-day-equivalent projection for week 46
E = IC["expost_w46_announced_projection"]
ck(abs(E["error_pct_two_week_rule"]["cases"] - 2.16) < 0.02,
   "previous vintage's week-46 case projection error != +2.16%")
ck(abs(E["error_pct_two_week_rule"]["deaths"] - 1.25) < 0.02,
   "previous vintage's week-46 death projection error != +1.25%")
ck(abs(FRAME["expost"]["w46_completion"]["realised_MonSat_share"]["cases"] - 0.8733) < 5e-4,
   "realised W46 Mon-Sat case share wrong")
ck(abs(FRAME["expost"]["w46_completion"]["realised_MonSat_share"]["deaths"] - 0.8954) < 5e-4,
   "realised W46 Mon-Sat death share wrong")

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
