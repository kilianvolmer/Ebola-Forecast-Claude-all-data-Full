#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Self-check for the 2026-12-01 reporting-delay / backfill deliverable.

Re-derives the frame independently of the frame builder (straight from the processed CSV),
validates the CSV schema, ranges, ordering, coherence identities and monotonicity, re-runs the
model's coherence assertions on fresh draws, re-checks the NumPy replacements for SciPy against
closed-form values, and asserts every frame fact quoted in the reasoning note - including the
ex-post tests of the 2026-11-24 vintage.

Run: /usr/bin/python3 -I reasoning/code/2026-12-01_late-reporting-check.py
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
M = __import__("2026-12-01_late-reporting-model")

STEM = "2026-12-01_late-reporting"
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-01_full.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-24_full.csv")
FRAME = json.load(open(os.path.join(HERE, STEM + "-frame.json"), encoding="utf-8"))
DIAG = json.load(open(os.path.join(HERE, STEM + "-diagnostics.json"), encoding="utf-8"))
HAND = json.load(open(os.path.join(HERE, STEM + "-handcheck.json"), encoding="utf-8"))
SENS = json.load(open(os.path.join(HERE, STEM + "-sensitivity.json"), encoding="utf-8"))
IC = json.load(open(os.path.join(HERE, STEM + "-implied-counts.json"), encoding="utf-8"))

N = 0
FAIL = []


def ck(cond, msg):
    global N
    N += 1
    if not cond:
        FAIL.append(msg)


# ---------------------------------------------------------- 1. independent frame re-derivation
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

FD = date(2026, 12, 1)
cwe = FD
while cwe.weekday() != 6:
    cwe -= timedelta(days=1)
ck(cwe == date(2026, 11, 29), "current_week_ending recomputed != 2026-11-29")
ck(cwe.weekday() == 6, "current_week_ending is not a Sunday")
mon = cwe - timedelta(days=6)
ck(mon == date(2026, 11, 23), "cohort Monday recomputed != 2026-11-23")
ck(cwe.isocalendar()[1] == 48, "cohort week is not ISO week 48")
ck(FRAME["frame"]["iso_week"] == "2026-W48", "frame ISO week != 2026-W48")
ck(FRAME["frame"]["current_week_ending"] == "2026-11-29", "frame current_week_ending wrong")
ck(FRAME["frame"]["cohort_monday"] == "2026-11-23", "frame cohort Monday wrong")

anchor = max(d for d in ORDER if d <= "2026-12-01"
             and (SER[d]["cases"] is not None or SER[d]["deaths"] is not None))
ck(anchor == "2026-11-29", "anchor recomputed != 2026-11-29 (got %s)" % anchor)
ck(date.fromisoformat(anchor).weekday() == 6, "the anchor is not a Sunday")
ck(SER[anchor]["cases"] == 12366, "anchor cases != 12366")
ck(SER[anchor]["deaths"] == 6082, "anchor deaths != 6082")
ck(FRAME["frame"]["anchor"]["cases"] == 12366 and FRAME["frame"]["anchor"]["deaths"] == 6082,
   "frame anchor disagrees with the CSV")
anchor_off = (date.fromisoformat(anchor) - mon).days
ck(anchor_off == 6, "anchor offset recomputed != 6")
ck(FRAME["frame"]["anchor_offset_days"] == anchor_off, "frame anchor offset disagrees")
ck(FRAME["frame"]["anchor_date"] == FRAME["frame"]["current_week_ending"],
   "the anchor is not the cohort Sunday; this vintage's framing is wrong")

# ---- the cut: publication reading, now OBSERVED on both sides -------------------------------
ck(FRAME["frame"]["cut0_offset_days"] == 5, "frame cut_0 != 5")
ck(M.PARAMS["cut0_offset_days"]["value"] == 5, "model cut_0 != 5")
ck(FRAME["frame"]["cut0_data_day"] == "2026-11-28", "cut_0 data day != 2026-11-28")
ck(FRAME["frame"]["cut0_data_day_observed_in_series"] is True,
   "the cut data day is not observed in the series")
ck(FRAME["insp_publication_lag"]["cut0_data_day_published"] == "2026-11-29",
   "the cut data day's SitRep was not published on 2026-11-29")
ck(FRAME["insp_publication_lag"]["cut0_published_on_or_before_week_end"] is True,
   "the cut data day's SitRep was not published on or before the week end")
ck(FRAME["frame"]["cut0_dataday_reading_offset_days"] == 6,
   "the data-day cut reading is not 6")
ck(FRAME["frame"]["cut0_dataday_reading_published"] == "2026-11-30",
   "the anchor's own SitRep was not published on 2026-11-30")
ck(FRAME["insp_publication_lag"]["anchor_published_on_or_before_week_end"] is False,
   "the anchor SitRep IS published by the week end; the two readings would coincide")
ck(0.0 < M.PARAMS["cut0_plus1_prob"]["value"] < 0.5,
   "the cut mixture probability is not a small positive weight")
ck(abs(DIAG["cut0_mixture"]["plus1_prob_realised"]
       - M.PARAMS["cut0_plus1_prob"]["value"]) < 0.005,
   "the realised cut mixture weight does not match its target")
ck("cut0_minus1_prob" not in M.PARAMS,
   "last vintage's disproved downward cut mixture is still in the parameter set")

# ---- the cohort week is COMPLETE -------------------------------------------------------------
for i in range(7):
    d = (mon + timedelta(days=i)).isoformat()
    ck(d in SER and SER[d]["cases"] is not None, "cohort data day %s missing from the series" % d)
    ck(d in FRAME["insp_daily_line"]["cohort_week"], "no SitRep line parsed for %s" % d)
ck(FRAME["right_truncation"]["cohort_report_days_missing"] == [],
   "a cohort report day is missing from the series")
ck(FRAME["right_truncation"]["cohort_sitrep_missing"] == [],
   "a cohort SitRep day is missing")
ck(len(FRAME["frame"]["horizons"]) == 5, "five horizon rows not produced")
ck(sorted(r["sitrep"] for r in FRAME["insp_daily_line"]["cohort_week"].values())
   == [193, 194, 195, 196, 197, 198, 199],
   "the cohort week's SitRep numbers are not 193-199")

# ---- cohort totals and like-for-like previous week (COMPLETE weeks on both sides) ------------
ck(SER[anchor]["cases"] - SER["2026-11-22"]["cases"] == 480, "cohort week cases != 480")
ck(SER[anchor]["deaths"] - SER["2026-11-22"]["deaths"] == 250, "cohort week deaths != 250")
ck(FRAME["cohort_week_observed"] == {"cases": 480, "deaths": 250},
   "frame cohort-week observed disagrees")
ck(SER["2026-11-22"]["cases"] - SER["2026-11-15"]["cases"] == 454, "W47 complete cases != 454")
ck(SER["2026-11-22"]["deaths"] - SER["2026-11-15"]["deaths"] == 239, "W47 complete deaths != 239")
ck(FRAME["previous_week_like_for_like"] == {"cases": 454, "deaths": 239},
   "frame like-for-like previous week disagrees")
ck(SER["2026-11-15"]["cases"] - SER["2026-11-08"]["cases"] == 442, "W46 complete cases != 442")
ck(SER["2026-11-15"]["deaths"] - SER["2026-11-08"]["deaths"] == 239, "W46 complete deaths != 239")

# ---- series integrity -------------------------------------------------------------------------
prev_c = None
for d in ORDER:
    c = SER[d]["cases"]
    if c is None:
        continue
    ck(prev_c is None or c >= prev_c, "series not monotone in cases at %s" % d)
    prev_c = c
ck(FRAME["series_integrity"]["last_date"] == "2026-11-29", "series last date != 2026-11-29")
ck(FRAME["series_integrity"]["rows_with_one_metric_missing"] == [],
   "a row carries only one of the two metrics")
# nothing the 2026-11-24 vintage quoted has been restated
for d, c, dd in (("2026-11-14", 11376, 5568), ("2026-11-16", 11504, 5630),
                 ("2026-11-17", 11613, 5678), ("2026-11-18", 11680, 5715),
                 ("2026-11-19", 11723, 5752), ("2026-11-20", 11762, 5775),
                 ("2026-10-30", None, 5058), ("2026-10-31", 10467, 5103)):
    if c is not None:
        ck(SER[d]["cases"] == c, "series cases at %s restated" % d)
    ck(SER[d]["deaths"] == dd, "series deaths at %s restated" % d)
ck(FRAME["expost"]["w47_restatement_check"]["unchanged"] is True,
   "a week-47 data day quoted by the previous vintage has been restated")

# ---- occurrence tilt --------------------------------------------------------------------------
T = FRAME["occurrence_tilt_readings"]
ck(abs(T["cases_per_day"] - math.log(480 / 454) / 7) < 1e-9, "cases tilt reading wrong")
ck(abs(T["deaths_per_day"] - math.log(250 / 239) / 7) < 1e-9, "deaths tilt reading wrong")
ck(abs(T["complete_week_W47_vs_W46_cases_per_day"] - math.log(454 / 442) / 7) < 1e-9,
   "W47-vs-W46 case tilt reading wrong")
ck(abs(T["complete_week_W47_vs_W46_deaths_per_day"]) < 1e-12,
   "W47-vs-W46 death tilt reading is not exactly zero")
for key in ("cases_per_day", "deaths_per_day", "complete_week_W47_vs_W46_cases_per_day",
            "complete_week_W47_vs_W46_deaths_per_day"):
    ck(T[key] >= -1e-12, "a complete-week tilt reading is negative (%s)" % key)
    ck(T[key] < 0.009, "a tilt reading exceeds +0.009/day (%s)" % key)
ck(0.0 < M.PARAMS["occurrence_tilt_r_mean"]["value"] < T["four_reading_mean_per_day"],
   "the occurrence tilt is not between zero and the mean of the four readings")

# ---- reconciliation: laboratory identity, death split, stated cumulative ----------------------
coh_lab = [r for r in FRAME["lab_identity_check"] if r["date"] >= "2026-11-23"]
ck(len(coh_lab) == 7, "the laboratory identity was not evaluated on all seven cohort days")
ck(all(r["identity_holds"] for r in coh_lab), "the laboratory identity fails on a cohort day")
ck([r["positives"] for r in coh_lab] == [69, 66, 68, 87, 78, 64, 48],
   "cohort-week positives are not 69, 66, 68, 87, 78, 64, 48")
DS = FRAME["death_split_check"]
ck(sum(1 for r in DS if r["closes"]) == len(DS) == 14,
   "the community / treatment-centre split does not close on all 14 published days")
ck(sum(1 for r in DS if r["matches_series"]) == 13,
   "the stated day total matches the series on a number of days other than 13")
ck(all(r["matches_series"] for r in DS if r["date"] >= "2026-11-23"),
   "a cohort day's stated death total does not match the series increment")
ck(all(r["case_gap"] == 0 and r["death_gap"] == 0 for r in FRAME["cum_stated_vs_series"]),
   "the stated cumulative does not reconcile to the series on every cohort day")

# ---- backlog-dump screen and health zones -----------------------------------------------------
ck(FRAME["backlog_dump_screen"]["cases"]["exceedances"] == [],
   "a cohort-week case increment trips the backlog-dump screen")
ck(FRAME["backlog_dump_screen"]["deaths"]["exceedances"] == [],
   "a cohort-week death increment trips the backlog-dump screen")
ZE = FRAME["health_zone_events"]
counts = [(z["date"], z["health_zones"], z["health_areas"]) for z in ZE if z["kind"] == "counts"]
ck(len(counts) == 7 and all(c[1] == 69 and c[2] == 249 for c in counts),
   "the affected health-zone / health-area counts are not 69 / 249 on all seven cohort days")
ck(not any(z["kind"] in ("new_zone", "reactivation") for z in ZE),
   "a health-zone entry or reactivation appears inside the cohort week")

# ---- composition ------------------------------------------------------------------------------
C = FRAME["composition"]
ck(C["W48_cohort_complete"]["pm"] == 157 and C["W48_cohort_complete"]["cases"] == 480,
   "cohort-week community post-mortem / case totals != 157 / 480")
ck(C["W48_cohort_complete"]["cte"] == 93 and C["W48_cohort_complete"]["deaths"] == 250,
   "cohort-week treatment-centre / death totals != 93 / 250")
ck(abs(C["W48_cohort_complete"]["w_pm"] - 0.3271) < 5e-4, "cohort w_pm != 0.3271")
ck(abs(C["W48_cohort_complete"]["w_cte"] - 0.3720) < 5e-4, "cohort w_cte != 0.3720")
ck(abs(C["W47_complete"]["w_pm"] - 0.3480) < 5e-4, "W47 w_pm != 0.3480")
ck(abs(C["W47_complete"]["w_cte"] - 0.3444) < 5e-4, "W47 w_cte != 0.3444")
ck(abs(C["pooled_W47complete_plus_W48"]["w_pm"] - 0.3373) < 5e-4, "pooled w_pm != 0.3373")
ck(abs(C["pooled_W47complete_plus_W48"]["w_cte"] - 0.3585) < 5e-4, "pooled w_cte != 0.3585")
for key, pname in (("w_pm", "w_pm_mean"), ("w_cte", "w_cte_mean")):
    lo = min(C["W48_cohort_complete"][key], C["pooled_W47complete_plus_W48"][key])
    hi = max(C["W48_cohort_complete"][key], C["pooled_W47complete_plus_W48"][key])
    ck(lo - 1e-9 <= M.PARAMS[pname]["value"] <= hi + 1e-9,
       "%s is not between the cohort and pooled complete-week readings" % pname)
ck(abs(C["monfri_vs_complete_W48"]["w_pm"]) < 0.01
   and abs(C["monfri_vs_complete_W48"]["w_cte"]) < 0.01,
   "the Mon-Fri reference correction on this complete week is larger than 0.01")
# WHO's independent week-46 total still reproduces the series exactly
W = FRAME["expost"]["who_weekly_cross_check"].get("week_46", {})
ck(W.get("agrees_with_series") is True, "WHO's week-46 total no longer agrees with the series")
WS = FRAME["expost"]["who_community_facility_split"]
ck(abs(WS["w46_w_cte"] - C["W46_complete"]["w_cte"]) < 1e-6,
   "WHO's week-46 split no longer reproduces INSP's")
ck(abs(WS["w45_w_cte"] - C["W45_complete"]["w_cte"]) > 0.02,
   "the week-45 WHO / INSP w_cte disagreement has gone away unnoticed")

# ---- testing ------------------------------------------------------------------------------------
TT = FRAME["testing"]
ck(TT["W48_full"]["n_days"] == 7 and TT["W47_full"]["n_days"] == 7,
   "the testing comparison is not seven days against seven days")
ck(TT["W48_full"]["samples"] == 3669 and TT["W48_full"]["positives"] == 480,
   "cohort-week testing totals != 3669 / 480")
ck(TT["W47_full"]["samples"] == 4239 and TT["W47_full"]["positives"] == 454,
   "previous-week testing totals != 4239 / 454")
ck(abs(TT["like_for_like_full_week"]["samples_per_day_change_pct"] + 13.45) < 0.05,
   "like-for-like throughput change != -13.45%")
ck(abs(TT["like_for_like_full_week"]["positivity_change_pts"] - 2.373) < 0.02,
   "like-for-like positivity change != +2.37 pt")
ck(TT["W48_full"]["positives"] == sum(r["positives"] for r in coh_lab),
   "the testing positives and the laboratory identity disagree")

# ---- the burial channel --------------------------------------------------------------------------
IQ = FRAME["burial_queue_summary"]["ituri_only"]
ck(abs(IQ["cohort_mean_depth"] - 1.7462) < 1e-3, "Ituri cohort mean queue depth != 1.746")
ck(abs(IQ["cohort_pooled_depth"] - 0.8046) < 1e-3, "Ituri cohort pooled queue depth != 0.805")
ck(abs(IQ["previous_mean_depth"] - 0.9193) < 1e-3, "Ituri previous mean queue depth != 0.919")
ck(abs(IQ["previous_pooled_depth"] - 0.3895) < 1e-3, "Ituri previous pooled queue depth != 0.390")
ck(IQ["cohort_mean_depth"] > IQ["previous_mean_depth"]
   and IQ["cohort_pooled_depth"] > IQ["previous_pooled_depth"],
   "the two Ituri queue readings do NOT agree in direction; the level move is unsupported")
ck(len(IQ["cohort_depths"]) == 4 and len(IQ["previous_depths"]) == 4,
   "the Ituri queue is not measured on four days in each week")
S = FRAME["swab_throughput_summary"]
ck(abs(S["cohort_week_mean_per_day"] - 47.5) < 0.1, "cohort-week swab throughput != 47.5/day")
ck(abs(S["previous_week_mean_per_day"] - 62.71) < 0.1, "previous-week swab throughput != 62.7/day")
ck(abs(S["change_pct"] + 24.26) < 0.1, "swab throughput change != -24.3%")
ck(abs(S["matched_change_pct"] + 25.39) < 0.1, "matched-day swab throughput change != -25.4%")
# the burial median was slowed by the POOLED ABSOLUTE queue increase, not by the ratio
prev_mid = sum(M.PARAMS["death_to_pm_result_median"]["prev_vintage"]) / 2.0
now_mid = sum(M.PARAMS["death_to_pm_result_median"]["value"]) / 2.0
ck(now_mid > prev_mid, "the burial channel was not slowed")
ck(abs((now_mid - prev_mid) - (IQ["cohort_pooled_depth"] - IQ["previous_pooled_depth"])) < 0.02,
   "the burial median move is not the pooled absolute queue increase")
ck(now_mid / prev_mid - 1.0 < (IQ["cohort_mean_depth"] / IQ["previous_mean_depth"] - 1.0),
   "the burial median was moved by at least the full mean-of-ratios queue reading")

# ---- direct specimen-side right-truncation measurements --------------------------------------
LP = {(r["date"], r["what"]): r for r in FRAME["lab_pending_counts"]}
it27 = LP[("2026-11-27", "Ituri under analysis")]
ck(it27["pending"] == 65 and it27["denominator"] == 231,
   "Ituri on 27 November is not 65 of 231 samples under analysis")
ck(abs(it27["pending"] / it27["denominator"] - 0.281) < 0.002,
   "Ituri 27 November pending share != 28.1%")
nk27 = LP[("2026-11-27", "North Kivu in process")]
ck((nk27["pending"], nk27["denominator"]) == (3, 336),
   "North Kivu on 27 November is not 3 of 336 in process")
ck(LP[("2026-11-26", "Ituri none in process")]["pending"] == 0,
   "Ituri's clean day (26 November) is not recorded as zero pending")
ck(("2026-11-25", "Bas-Uele under analysis") in LP, "Bas-Uele's 25 November pending count missing")
ck(("2026-11-26", "Nord-Ubangi under analysis") in LP, "Nord-Ubangi's pending count missing")
LF = {(r["date"], r["province"]): r for r in FRAME["laboratory_functionality"]}
ck((LF[("2026-11-24", "Ituri")]["working"], LF[("2026-11-24", "Ituri")]["total"]) == (14, 15),
   "Ituri laboratories on 24 November != 14 of 15")
ck((LF[("2026-11-25", "Ituri")]["working"], LF[("2026-11-25", "Ituri")]["total"]) == (13, 15),
   "Ituri laboratories on 25 November != 13 of 15")
ck((LF[("2026-11-28", "Ituri")]["working"], LF[("2026-11-28", "Ituri")]["total"]) == (15, 15),
   "Ituri laboratories on 28 November != 15 of 15 (the outage was not transient)")
ck(all(LF[k]["working"] == 3 and LF[k]["total"] == 13
       for k in LF if k[1] == "Haut-Uele"), "Haut-Uele is not at three of 13 laboratories")

# ---- contact follow-up ---------------------------------------------------------------------------
CF = FRAME["contact_followup_series"]
ck(len(CF["cohort_days"]) == 7, "the contact-follow-up rate was not parsed on all seven cohort days")
ck(abs(CF["cohort_mean_rate"] - 79.11) < 0.05, "cohort contact-follow-up mean != 79.1%")
ck(abs(CF["previous_mean_rate"] - 80.84) < 0.05, "previous-week contact-follow-up mean != 80.8%")
ck(CF["cohort_mean_rate"] < CF["previous_mean_rate"], "contact follow-up did not deteriorate")
seq = [CF["cohort_days"][d] for d in sorted(CF["cohort_days"])]
ck(seq[1] > seq[2] > seq[3] > seq[4] > seq[5],
   "the four consecutive days of decline (24-28 November) are not present")
ck(all(x < 95.0 for x in seq), "a cohort day met the 95% contact-follow-up target")

# ---- publication lag -------------------------------------------------------------------------------
PB = FRAME["insp_publication_lag"]
ck(PB["n"] == 68 and PB["lag_1_count"] == 67,
   "publication lag is not 1 day on 67 of 68 data days since 2026-09-20")
ck([e["data_day"] for e in PB["exceptions"]] == ["2026-10-11"],
   "the publication-lag exception is not exactly data day 2026-10-11")
ck(PB["corpus_shortfall_data_days"] == ["2026-11-30"],
   "the corpus shortfall is not exactly the single day after the anchor")

# ---- EX-POST tests of the 2026-11-24 vintage ------------------------------------------------------
CT = FRAME["expost"]["cut_test"]
ck(CT["publication_dates_now_known"]["2026-11-21"] == "2026-11-22",
   "data day 2026-11-21 was not published on 2026-11-22; the previous cut is NOT vindicated")
ck(CT["sitrep_lines_now_present"]["2026-11-21"] == 191,
   "SitRep N°191 for data day 2026-11-21 is not in the record")
ck(CT["now_in_series"]["2026-11-21"] == {"cases": 11821, "deaths": 5810},
   "data day 2026-11-21 is not in the series at 11821 / 5810")
ck(CT["mixture_weight_on_cut0_4_was_unnecessary"] is True,
   "the ex-post cut test did not vindicate the publication convention")
WC = FRAME["expost"]["w47_completion"]
ck(WC["complete_week_from_series"]["cases"] == 454
   and WC["complete_week_from_series"]["deaths"] == 239,
   "realised complete week 47 != 454 / 239")
ck(WC["prev_cut0_Sat_2026-11-21"]["cases_since_week_start"] == 389,
   "the previous vintage's cut day held 389 of week 47's cases")
ck(abs(WC["realised_MonSat_share_of_complete_week"]["cases"] - 0.8568) < 5e-4,
   "realised W47 Mon-Sat case share wrong")
ck(abs(WC["realised_MonFri_share_of_complete_week"]["cases"] - 0.7269) < 5e-4,
   "realised W47 Mon-Fri case share wrong")
E = IC["expost_w47_announced_projection"]
ck(abs(E["error_pct_by_rule"]["two_week_share"]["cases"] + 2.65) < 0.02,
   "previous vintage's week-47 case projection error != -2.65%")
ck(abs(E["error_pct_by_rule"]["two_week_share"]["deaths"] - 0.46) < 0.02,
   "previous vintage's week-47 death projection error != +0.46%")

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
    ck(r[QCOL["forecast_date"]] == "2026-12-01", "forecast_date wrong")
    ck(r[QCOL["anchor_date"]] == "2026-11-29", "anchor_date wrong")
    ck(r[QCOL["current_week_ending"]] == "2026-11-29", "current_week_ending wrong")
    ck(r[QCOL["country"]] == "DRC", "country is not DRC")
    key = (r[4], r[5], r[6])
    ck(key not in got, "duplicate row %s" % (key,))
    got.add(key)
    vals[key] = [float(x) for x in r[8:]]
    k = 0 if r[6] == "0" else int(r[6][1:])
    ck((r[5] == "unreported_this_week") == (r[6] == "0"),
       "horizon 0 used for the wrong quantity")
    exp_hwe = (date(2026, 11, 29) + timedelta(days=7 * k)).isoformat()
    ck(r[QCOL["horizon_week_ending"]] == exp_hwe, "horizon_week_ending wrong at %s" % (key,))
    if k > 0:
        ck(exp_hwe in ("2026-12-06", "2026-12-13", "2026-12-20", "2026-12-27"),
           "horizon_week_ending is not one of the four run-parameter Sundays")
        ck(date.fromisoformat(exp_hwe).weekday() == 6, "a horizon week ending is not a Sunday")
    q = vals[key]
    for x in q:
        ck(0.0 <= x <= 1.0, "value out of [0,1] at %s" % (key,))
    for i in range(len(q) - 1):
        ck(q[i] <= q[i + 1] + 1e-12, "quantiles not ascending at %s" % (key,))
    for x in r[8:]:
        ck(len(x.split(".")[1]) == 3, "value not written to 3 decimals at %s" % (key,))
ck(got == want, "the set of (metric, quantity, horizon) keys is wrong")

MED = QCOL["median"] - 8
for m in ("cases", "deaths"):
    u = vals[(m, "unreported_this_week", "0")][MED]
    s = sum(vals[(m, "late_report_fraction", "+%d" % k)][MED] for k in range(1, 5))
    s += vals[(m, "still_unreported_fraction", "+4")][MED]
    ck(abs(s - u) <= 0.035, "%s: median identity residual %.3f too large" % (m, s - u))
    ck(s - u <= 0.0, "%s: median identity residual has the wrong sign" % m)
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
for tag in ("cut0_5", "cut0_6"):
    for m in ("cases", "deaths"):
        for k in range(5):
            ck(abs(HAND["p_k_handcheck"][tag][m][k]
                   - DIAG["pure_cut_runs"][tag][m]["p_k_medians"][k]) < 0.02,
               "hand-check p_%d disagrees for %s at %s" % (k, m, tag))
tilt = M.PARAMS["occurrence_tilt_r_mean"]["value"]
w_sun = math.exp(tilt * 6) / sum(math.exp(tilt * u) for u in range(7))
ck(abs(HAND["structural_floor_on_unreported_this_week"]["cut0_5"] - w_sun) < 1e-6,
   "structural floor at cut_0 = 5 is not the cohort Sunday's occurrence weight")
ck(HAND["structural_floor_on_unreported_this_week"]["cut0_6"] == 0,
   "structural floor at cut_0 = 6 is not zero")
for m in ("cases", "deaths"):
    ck(vals[(m, "unreported_this_week", "0")][MED] >= w_sun * (1 - M.PARAMS["cut0_plus1_prob"]["value"]),
       "%s headline is below the mixture-weighted structural floor" % m)

# the published base case sits between the two pure-cut readings
for m in ("cases", "deaths"):
    lo = DIAG["pure_cut_runs"]["cut0_6"][m]["unreported_this_week_median"]
    hi = DIAG["pure_cut_runs"]["cut0_5"][m]["unreported_this_week_median"]
    ck(lo - 1e-6 <= vals[(m, "unreported_this_week", "0")][MED] <= hi + 1e-6,
       "%s base-case headline is not between the cut0_6 and cut0_5 readings" % m)

# architecture check: every parameter reset to the 2026-11-24 vintage, at its pure cut_0 = 5
AP = SENS["scenarios"]["ALL_as_prev"]
for metric, field, target in (("cases", "unreported_this_week", 0.898),
                              ("cases", "still_unreported_+4", 0.072),
                              ("deaths", "unreported_this_week", 0.617),
                              ("deaths", "still_unreported_+4", 0.085)):
    ck(abs(AP[metric][field] - target) < 0.006,
       "architecture check: %s %s does not reproduce the 2026-11-24 cut0_5_pure value"
       % (metric, field))

# every parameter carries a justification and its previous value
for k, v in M.PARAMS.items():
    ck("why" in v and len(v["why"]) > 20, "parameter %s has no justification" % k)
    ck("prev_vintage" in v, "parameter %s does not carry its 2026-11-24 value" % k)
sc = M.PARAMS["regime_log_mean"]["scorecard"]
ck(abs(sum(sc.values()) - M.PARAMS["regime_log_mean"]["value"]) < 1e-12,
   "the regime scorecard does not sum to regime_log_mean")
ck(sc["testing_throughput_and_positivity"] > 0, "the testing charge is not positive this week")
ck(sc["measured_specimen_pending_at_the_cut"] > 0, "the pending charge is not positive this week")
ck(sc["publication_and_ingestion"] == 0.0, "the publication charge is not zero")
ck(sc["security_and_stoppage"] > 0, "the security charge is not positive")
ck(all(v >= 0 for v in sc.values()), "a scorecard line is negative in a week with no improvement")
ck(M.PARAMS["regime_log_mean"]["value"] > M.PARAMS["regime_log_mean"]["prev_vintage"],
   "the regime was not slowed relative to the previous vintage")
ck(M.PARAMS["regime_log_mean"]["value"] < M.PARAMS["regime_log_sd"]["value"] * 0.5,
   "the regime central move exceeds half of its own standard deviation")

# calibration anchors
CAL = DIAG["calibration"]
ck(3.0 <= CAL["living_channel_onset_to_specimen_median_days"] <= 7.8,
   "living-channel onset-to-specimen median outside the NEJM credible interval")
ck(abs(CAL["case_marginal_delay_median_days"] - 8.074) < 1.0,
   "case marginal delay median is far from this outbreak's own onset-to-report measurement")
ck(4.0 <= CAL["case_marginal_delay_median_days"] <= 11.9,
   "case marginal delay median outside the external DRC-EVD range")
ck(CAL["case_marginal_delay_median_days"] > 8.074,
   "the case delay is not slower than the early-phase onset-to-report measurement, "
   "although every indicator deteriorated")

# mobility staleness and no prior_forecasts mount
ck(FRAME["mobility"]["weeks_stale_vs_cohort_monday"] is not None
   and FRAME["mobility"]["weeks_stale_vs_cohort_monday"] > 10,
   "mobility staleness not established")
ck(not any(FRAME["prior_forecasts_mount"].values()),
   "a prior_forecasts mount exists but was not used")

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
