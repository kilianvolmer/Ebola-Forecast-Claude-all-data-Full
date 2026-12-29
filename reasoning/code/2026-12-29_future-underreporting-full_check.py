#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Self-check for the 2026-12-29 reporting-delay / backfill deliverable.

Re-derives the frame INDEPENDENTLY of the frame builder (straight from the processed CSV and the
summary JSONs), validates the CSV schema, ranges, ordering, coherence identities and
monotonicity, re-runs the model's per-draw coherence assertions on fresh draws, re-checks the
NumPy replacements for SciPy against closed-form values, and asserts every frame fact quoted in
the reasoning note.

Run: /usr/bin/python3 -I reasoning/code/2026-12-29_future-underreporting-full_check.py
"""
import csv
import json
import math
import os
import re
import sys
from datetime import date, timedelta

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
M = __import__("2026-12-29_future-underreporting-full_model")

STEM = "2026-12-29_future-underreporting-full"
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-29_full.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-22_full.csv")
FRAME = json.load(open(os.path.join(HERE, STEM + "_frame.json"), encoding="utf-8"))
DIAG = json.load(open(os.path.join(HERE, STEM + "_diagnostics.json"), encoding="utf-8"))
HAND = json.load(open(os.path.join(HERE, STEM + "_handcheck.json"), encoding="utf-8"))
SENS = json.load(open(os.path.join(HERE, STEM + "_sensitivity.json"), encoding="utf-8"))
IC = json.load(open(os.path.join(HERE, STEM + "_implied-counts.json"), encoding="utf-8"))

N = 0
FAIL = []


def ck(cond, msg):
    global N
    N += 1
    if not cond:
        FAIL.append(msg)


# ======================================================== 1. independent frame re-derivation
SER, ORDER = {}, []
with open(os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv"),
          newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        SER[r["date"]] = {
            "cases": int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_cases"] else None,
            "deaths": int(r["national_cumulative_confirmed_deaths"])
            if r["national_cumulative_confirmed_deaths"] else None}
        ORDER.append(r["date"])

FD = date(2026, 12, 29)
cwe = FD - timedelta(days=(FD.weekday() + 1) % 7)
ck(cwe == date(2026, 12, 27), "current_week_ending is not 2026-12-27")
ck(cwe.weekday() == 6, "current_week_ending is not a Sunday")
ck(cwe.isocalendar()[1] == 52, "the cohort week is not ISO week 52")
mon = cwe - timedelta(days=6)
ck(mon == date(2026, 12, 21), "cohort Monday is not 2026-12-21")
cohort_days = [(mon + timedelta(days=i)).isoformat() for i in range(7)]

anchor = max(d for d in SER if SER[d]["cases"] is not None or SER[d]["deaths"] is not None)
ck(anchor == "2026-12-25", "anchor_date re-derives to %s, not 2026-12-25" % anchor)
ck(SER[anchor]["cases"] == 14001 and SER[anchor]["deaths"] == 7066,
   "the anchor values are not 14 001 / 7 066")
ck(FRAME["anchor"]["anchor_date"] == anchor and FRAME["anchor"]["cases"] == 14001
   and FRAME["anchor"]["deaths"] == 7066, "the frame's anchor disagrees with the CSV")
ck((date.fromisoformat(anchor) - mon).days == 4, "the anchor is not the cohort Friday")
ck(ORDER[-1] == "2026-12-27", "the series' last row is not 2026-12-27")
ck(SER["2026-12-26"]["cases"] is None and SER["2026-12-27"]["cases"] is None,
   "the 2026-12-26 / 2026-12-27 rows are no longer blank in confirmed counts")
ck([d for d in SER if SER[d]["cases"] is None]
   == ["2026-10-07", "2026-10-08", "2026-12-26", "2026-12-27"],
   "the set of blank-count rows changed")
# THE ex-post test of the previous vintage: the 2026-12-19 ingestion gap has healed
ck(SER["2026-12-19"]["cases"] == 13637 and SER["2026-12-19"]["deaths"] == 6843,
   "the 2026-12-19 row, blank at the previous vintage, did not fill to 13 637 / 6 843")
ck(FRAME["revision_check"]["2026-12-19"]["ingestion_gap_self_healed"],
   "the frame does not record the 2026-12-19 ingestion gap as healed")
ck(M.PARAMS["cut0_minus1_prob"]["value"] < M.PARAMS["cut0_minus1_prob"]["prev_vintage"],
   "cut0_minus1_prob was not lowered although the ingestion gap healed")

# monotone, and both metrics blank together
prev = None
for d in ORDER:
    for m in ("cases", "deaths"):
        if prev is not None:
            a, b = SER[prev][m], SER[d][m]
            ck(a is None or b is None or b >= a, "series not monotone at %s (%s)" % (d, m))
    prev = d
ck(all((SER[d]["cases"] is None) == (SER[d]["deaths"] is None) for d in SER),
   "a row carries one metric but not the other")

# no restatement of anything the previous vintage quoted
for d, v in FRAME["revision_check"].items():
    ck(v["unchanged"], "data day %s has been restated" % d)

# ======================================================== 2. the cohort week, from the corpus
DL = FRAME["daily_national_line"]
ck(all(d in DL for d in cohort_days), "a cohort data day is missing from the frame")
ck(FRAME["cohort_narrative_complete_7_of_7"],
   "the cohort week is not complete in the narrative")
ck([DL[d]["sitrep"] for d in cohort_days] == [221, 222, 223, 224, 225, 226, 227],
   "the cohort SitRep numbers are not N°221-N°227")
ck([DL[d]["new_cases"] for d in cohort_days] == [50, 69, 47, 71, 55, 47, 59],
   "the cohort daily case line changed")
ck([DL[d]["day_deaths"] for d in cohort_days] == [38, 38, 19, 43, 45, 34, 26],
   "the cohort daily death line changed")
ck(sum(DL[d]["new_cases"] for d in cohort_days) == 398, "cohort announced cases are not 398")
ck(sum(DL[d]["day_deaths"] for d in cohort_days) == 243, "cohort announced deaths are not 243")
ck(all(DL[d]["community_deaths"] + DL[d]["cte_deaths"] == DL[d]["day_deaths"]
       for d in cohort_days), "the community / treatment-centre split does not close 7/7")
ck(DL["2026-12-27"]["stated_cum_cases"] == 14141
   and DL["2026-12-27"]["stated_cum_deaths"] == 7139,
   "the cohort Sunday's stated cumulative totals changed")
# the series carries Mon-Fri and agrees with the narrative there
ck(SER["2026-12-25"]["cases"] - SER["2026-12-20"]["cases"] == 292,
   "cohort Mon-Fri series case total is not 292")
ck(SER["2026-12-25"]["deaths"] - SER["2026-12-20"]["deaths"] == 187,
   "cohort Mon-Fri series death total is not 187")
for d in cohort_days[:5]:
    ck(SER[d]["cases"] == DL[d]["stated_cum_cases"]
       and SER[d]["deaths"] == DL[d]["stated_cum_deaths"],
       "series and narrative cumulative disagree at %s" % d)

# complete previous weeks
W = FRAME["weeks"]
ck(W["W51"]["cases"] == 431 and W["W51"]["deaths"] == 244, "complete W51 is not 431 / 244")
ck(W["W50"]["cases"] == 438 and W["W50"]["deaths"] == 251, "complete W50 is not 438 / 251")
ck(W["W49"]["cases"] == 474 and W["W49"]["deaths"] == 302, "complete W49 is not 474 / 302")
ck(W["W48"]["cases"] == 480 and W["W48"]["deaths"] == 250, "complete W48 is not 480 / 250")
ck(W["W52_cohort"]["cases_cumulative_delta"] == 432
   and W["W52_cohort"]["deaths_cumulative_delta"] == 260,
   "the cohort week's cumulative delta is not 432 / 260")

# ======================================================== 3. the batch channel, observed
BS = FRAME["batch_screen_silent_restatements"]
ck(BS["nonzero_days"].get("2026-12-26") == {"gap_cases": 34, "gap_deaths": 14},
   "the 26 December cumulative gap is not +34 cases / +14 deaths")
ck(set(BS["nonzero_days"]) == {"2026-12-13", "2026-12-24", "2026-12-26", "2026-12-27"},
   "the set of days with a silent cumulative gap changed")
ck(BS["total_gap_cases"] == 35 and BS["total_gap_deaths"] == 18,
   "the total silent gap over the observed window changed")
DB = FRAME["delivered_batch"]
ck(DB["cases_added"] == 33 and DB["deaths_added"] == 14,
   "the Kayna / Alimbongo harmonisation is not +33 cases / +14 deaths")
ck(DB["cases_added"] <= BS["nonzero_days"]["2026-12-26"]["gap_cases"],
   "the harmonisation claims more cases than the observed cumulative gap")
ck(DB["deaths_added"] == BS["nonzero_days"]["2026-12-26"]["gap_deaths"],
   "the harmonisation death count does not match the observed gap")
# the announced Ituri/Tshopo exercise has gone silent
ck(not FRAME["harmonisation_493_record"]["mentioned_on_any_cohort_day"],
   "the 493 unattributed Ituri deaths ARE mentioned on a cohort day after all")
ck(FRAME["harmonisation_493_record"]["last_day_mentioned"] == "2026-12-19",
   "the last day the 493 record is mentioned is not 2026-12-19")
ck(M.PARAMS["q_deaths_mean"]["value"] > M.PARAMS["q_deaths_mean"]["prev_vintage"],
   "q_deaths was not raised although the Kisanga block is explicitly not in the figures")
ck(M.PARAMS["q_cases_mean"]["value"] == M.PARAMS["q_cases_mean"]["prev_vintage"],
   "q_cases moved although the note says it is held")
ck(M.PARAMS["H_cases"]["value"][4] < M.PARAMS["H_cases"]["prev_vintage"][4],
   "the >+4 case batch mass did not fall although a delivery was observed")
ck(M.PARAMS["H_deaths"]["value"] == M.PARAMS["H_deaths"]["prev_vintage"],
   "H_deaths moved although the note says it is held")
for hname in ("H_cases", "H_deaths"):
    ck(abs(sum(M.PARAMS[hname]["value"]) - 1.0) < 1e-12, "%s does not sum to 1" % hname)

# ======================================================== 4. cut, publication lag, truncation
pub = FRAME["insp_publication_lag"]
ck(pub["n_with_lag_1"] == pub["n_data_days"] - 2,
   "the publication lag is not 1 day on all but two data days since 2026-09-20")
ck(sorted(pub["exceptions"]) == ["2026-10-01", "2026-10-11"],
   "the publication-lag exception set changed")
ck(pub["n_data_days"] == 96, "the data-day count since 2026-09-20 is not 96")
ck(pub["last_data_day_in_corpus"] == "2026-12-27"
   and pub["last_data_day_published"] == "2026-12-28",
   "the corpus boundary is not data day 2026-12-27 published 2026-12-28")
ck(FRAME["publication_convention_pharma"]["days_confirmed"] == 7,
   "INSP's 'reported D+1' wording is not present on all seven cohort days")
CUT = FRAME["cut"]
ck(CUT["publication_reading_offset_days"] == 5, "the publication cut is not 5")
ck(CUT["series_reading_offset_days"] == 4, "the series cut is not 4")
ck(CUT["dataday_reading_offset_days"] == 6, "the data-day cut is not 6")
ck(CUT["publication_reading_data_day"] == "2026-12-26", "the cut data day is not 2026-12-26")
ck(CUT["dataday_reading_row_observed_in_narrative"],
   "the cohort Sunday row is NOT observed; the cut-6 branch is counterfactual again")
fl = DIAG["structural_floor_unreported_this_week"]
ck(0.139 < fl["cut0_5"] < 0.143, "the structural floor at cut_0 = 5 is not about 0.141")
ck(0.278 < fl["cut0_4"] < 0.287, "the structural floor at cut_0 = 4 is not about 0.282")
ck(fl["cut0_6"] == 0, "an occurrence day is excluded even at cut_0 = 6")
for tag, key in (("cut0_4_pure", "cut0_4"), ("cut0_5_pure", "cut0_5")):
    for m in ("cases", "deaths"):
        ck(SENS["scenarios"][tag][m]["unreported_this_week"] > fl[key],
           "%s %s sits below its own structural floor" % (tag, m))
ck(abs(DIAG["cut0_mixture"]["minus1_prob_realised"] - 0.06) < 0.005,
   "the realised cut-4 branch weight is not 0.06")
ck(abs(DIAG["cut0_mixture"]["plus1_prob_realised"] - 0.15) < 0.005,
   "the realised cut-6 branch weight is not 0.15")

# ======================================================== 5. evidence the parameters rest on
PT = FRAME["provincial_testing"]
ck(PT["cohort_mon_sat"]["province_days_published"] == 10
   and PT["prev_week_mon_sat"]["province_days_published"] == 12,
   "the province-day publication counts are not 10 of 12 against 12 of 12")
ck(not PT["pending_at_cut_day_pct"]["ituri_published"],
   "Ituri DID publish a laboratory line at the cut day")
ck(abs(PT["matched_change"]["pct_change_received_per_day"] + 0.189) < 0.05,
   "the matched-weekday receipts change moved from about -0.19%")
ck(PT["matched_change"]["positivity_change_pt"] > 0,
   "the positivity proxy did not rise; the testing scorecard line would flip sign")
ck(PT["cohort_mon_sat"]["pooled"]["by_province"]["North Kivu"]["pending_pct"]
   > PT["prev_week_mon_sat"]["pooled"]["by_province"]["North Kivu"]["pending_pct"],
   "North Kivu's pooled pending did not worsen")
ck(PT["cohort_mon_sat"]["pooled"]["pending_pct"]
   < PT["prev_week_mon_sat"]["pooled"]["pending_pct"],
   "the two-province pooled pending did not improve")
ck(M.PARAMS["case_specimen_to_count_sdlog"]["value"][1]
   > M.PARAMS["case_specimen_to_count_sdlog"]["prev_vintage"][1],
   "the aggregation log-sd was not widened although observability fell to 10 of 12")

BQ = FRAME["burial_queue"]
R3 = BQ["three_readings_of_the_week_over_week_change_days"]
ck(R3["ituri_only_augmented_both_weeks"] > 0,
   "the Ituri-only queue reading is no longer the one that worsened")
ck(R3["two_province_strict_both_weeks"] < 0 and R3["two_province_augmented_both_weeks"] < 0,
   "the two two-province queue readings are no longer negative")
ck(abs(BQ["median_reading_days"] + 0.107) < 0.005,
   "the median queue reading moved from -0.107 d")
prev_c = sum(M.PARAMS["death_to_pm_result_median"]["prev_vintage"]) / 2.0
now_c = sum(M.PARAMS["death_to_pm_result_median"]["value"]) / 2.0
ck(abs((now_c - prev_c) - BQ["median_reading_days"]) < 0.02,
   "the death_to_pm move does not equal the median queue reading")
ck(abs((M.PARAMS["death_to_pm_result_median"]["value"][1]
        - M.PARAMS["death_to_pm_result_median"]["value"][0]) / 2.0 - 2.00) < 1e-9,
   "the death_to_pm half-width is no longer 2.00 d")
SW = FRAME["swab_throughput"]
ck(SW["pct_change_per_day"]["Ituri"] < 0 < SW["pct_change_per_day"]["North Kivu"],
   "the two provinces' swab throughput no longer move in opposite directions")

CD = FRAME["composition"]["derivation"]
ck(abs(CD["cohort_complete"]["w_pm"] - 146.0 / 398.0) < 1e-9, "w_pm cohort is not 146/398")
ck(abs(CD["cohort_complete"]["w_cte"] - 97.0 / 243.0) < 1e-9, "w_cte cohort is not 97/243")
ck(abs(M.PARAMS["w_pm_mean"]["value"] - CD["implied_w_pm_mean"]) < 0.002,
   "w_pm_mean does not equal the frame's 70/30 derivation")
ck(abs(M.PARAMS["w_cte_mean"]["value"] - CD["implied_w_cte_mean"]) < 0.002,
   "w_cte_mean does not equal the frame's 70/30 derivation")
ck(M.PARAMS["w_cte_mean"]["value"] > M.PARAMS["w_cte_mean"]["prev_vintage"],
   "w_cte did not rise although the complete week shows 0.399")
ck(abs(M.PARAMS["w_cte_mean"]["value"] - 0.400) < 0.01,
   "w_cte is no longer essentially at WHO's 'six in ten outside treatment centres'")

CF = FRAME["contact_follow_up"]
ck(CF["rate_change_pt"] > 0, "contact follow-up did not improve on the previous week")
ck(CF["mean_rate_comparable_cohort_days"] < CF["two_weeks_ago_mean_rate"],
   "contact follow-up has fully recovered; the scorecard debit would be unjustified")
ck(CF["by_day"]["2026-12-27"]["rate_pct"] == 71.2, "the cohort Sunday rate is not 71.2%")
AT = FRAME["alert_table"]
ck(AT["mean_investigated_pct_mon_sat"] < AT["prev_week_mean_investigated_pct_from_2026_12_22_frame"],
   "the investigated share did not fall")
ck(AT["mean_transferred_pct_mon_sat"] < AT["prev_week_mean_transferred_pct_from_2026_12_22_frame"],
   "the transferred share did not fall")
ck(AT["n_cohort_mon_sat_days_with_seven_provinces"] == 5,
   "the number of Mon-Sat days with seven provinces is not 5")

DS = FRAME["backlog_dump_screen"]
ck(not DS["cases"]["any_cohort_day_flagged"] and not DS["deaths"]["any_cohort_day_flagged"],
   "a cohort day is flagged by the backlog-dump screen")
ck(DS["cases"]["cohort_max"] == 71 and DS["deaths"]["cohort_max"] == 45,
   "the cohort maxima are not 71 cases / 45 deaths")
ck(FRAME["no_new_health_zone_n_cohort_days"] == 7,
   "'no new health zone was affected' is not stated on all seven cohort days")

T = FRAME["occurrence_tilt"]
ck(T["epiforecasts"]["reproduces_series_at_2026_12_18"],
   "epiforecasts' 13 566 no longer reproduces the series at data day 2026-12-18")
ck(T["epiforecasts"]["midpoint_30pct"] == M.PARAMS["occurrence_tilt_r_mean"]["value"],
   "the chosen tilt is no longer the epiforecasts 30% midpoint")
ck(T["mean_cases_three_readings"] < 0, "the in-repo case tilt mean is not negative")
ck(T["mean_deaths_excluding_harmonisation_contaminated_reading"] < 0,
   "the uncontaminated in-repo death tilt mean is not negative")

sc = M.PARAMS["regime_log_mean"]["scorecard"]
ck(abs(sum(sc.values()) - M.PARAMS["regime_log_mean"]["value"]) < 1e-12,
   "the regime scorecard does not sum to regime_log_mean")
ck(M.PARAMS["regime_log_mean"]["value"] > M.PARAMS["regime_log_mean"]["prev_vintage"],
   "the regime did not slow although the scorecard says it did")
ck(sc["a_testing_volume_and_yield"] > 0,
   "the testing line is still a credit although receipts are flat at a higher positivity")
ck(sc["g_security_and_stoppage"] < 0.014,
   "the security line did not fall although the week had no arson, strike or ville morte")
ck(FRAME["verified_quotations"]["n_failed"] == 0,
   "a quoted INSP fragment is not present verbatim in the corpus")
ck(FRAME["verified_quotations"]["n"] >= 50,
   "fewer than 50 INSP fragments were verified against the corpus")

# ======================================================== 6. CSV schema and values
HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
raw = open(CSV_PATH, encoding="utf-8").read().rstrip("\n").split("\n")
ck(raw[0] == HEADER, "CSV header does not match exactly")
ck(len(raw) == 19, "CSV does not have 18 data rows (%d)" % (len(raw) - 1))
prev_header = open(PREV_CSV, encoding="utf-8").read().split("\n")[0]
ck(raw[0] == prev_header, "the header differs from the previous vintage's")
rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HWE = {"0": "2026-12-27", "+1": "2027-01-03", "+2": "2027-01-10", "+3": "2027-01-17",
       "+4": "2027-01-24"}
seen = set()
V = {}
for r in rows:
    ck(r["forecast_date"] == "2026-12-29", "forecast_date wrong")
    ck(r["anchor_date"] == "2026-12-25", "anchor_date wrong")
    ck(r["current_week_ending"] == "2026-12-27", "current_week_ending wrong")
    ck(r["country"] == "DRC", "country wrong")
    ck(r["metric"] in ("cases", "deaths"), "metric wrong")
    ck(r["quantity"] in ("unreported_this_week", "late_report_fraction",
                         "still_unreported_fraction"), "quantity wrong")
    ck((r["horizon"] == "0") == (r["quantity"] == "unreported_this_week"),
       "horizon 0 is not exactly the unreported_this_week rows")
    ck(r["horizon_week_ending"] == HWE[r["horizon"]], "horizon_week_ending wrong")
    key = (r["metric"], r["quantity"], r["horizon"])
    ck(key not in seen, "duplicate row %s" % (key,))
    seen.add(key)
    vals = []
    for c in QCOLS:
        s = r[c]
        ck(re.fullmatch(r"\d\.\d{3}", s) is not None, "value %s in %s is not 3dp" % (s, key))
        v = float(s)
        ck(0.0 <= v <= 1.0, "value out of [0,1] in %s" % (key,))
        vals.append(v)
    for i in range(1, len(vals)):
        ck(vals[i] >= vals[i - 1] - 1e-12, "quantile ordering violated in %s" % (key,))
    V[key] = dict(zip(QCOLS, vals))
ck(len(seen) == 18, "the 18 metric x quantity x horizon combinations are not all present")

for m in ("cases", "deaths"):
    u = V[(m, "unreported_this_week", "0")]
    for c in QCOLS:
        prev_v = None
        for k in range(1, 5):
            s = V[(m, "still_unreported_fraction", "+%d" % k)][c]
            ck(s <= u[c] + 1e-12,
               "still_unreported > unreported_this_week at %s %s +%d" % (m, c, k))
            if prev_v is not None:
                ck(s <= prev_v + 1e-12,
                   "still_unreported not non-increasing at %s %s +%d" % (m, c, k))
            prev_v = s
    lo = sum(V[(m, "late_report_fraction", "+%d" % k)]["median"] for k in range(1, 5))
    resid = lo + V[(m, "still_unreported_fraction", "+4")]["median"] - u["median"]
    ck(abs(resid) < 0.05, "median coherence residual too large for %s (%.3f)" % (m, resid))

# ======================================================== 7. model internals
P_mat, _ = M.run(n_draws=40_000, seed=M.SEED + 999, keep_diag=False)
res = M.deliverables(P_mat)       # its own assertions ARE the per-draw coherence proof
for m in ("cases", "deaths"):
    u = res[m]["unreported_this_week"]
    late = res[m]["late"]
    still = res[m]["still"]
    ck(np.allclose(u, late.sum(axis=1) + still[:, 3], atol=1e-9),
       "per-draw identity broken for %s" % m)
    ck(bool(np.all(np.diff(still, axis=1) <= 1e-9)),
       "still not non-increasing per draw (%s)" % m)
    ck(bool(np.all((u >= 0) & (u <= 1))), "unreported out of range per draw (%s)" % m)
    med = float(np.median(u))
    pub_med = V[(m, "unreported_this_week", "0")]["median"]
    ck(abs(med - pub_med) < 0.01,
       "a fresh re-run moves the %s headline by more than 0.01 (%.3f vs %.3f)"
       % (m, med, pub_med))

# NumPy replacements for SciPy, against closed forms
ck(abs(float(M.ncdf(np.array([0.0]))[0]) - 0.5) < 1e-12, "ncdf(0) != 0.5")
ck(abs(float(M.ncdf(np.array([1.959963985]))[0]) - 0.975) < 1e-9, "ncdf(1.96) != 0.975")
ck(abs(float(M.ncdf(np.array([-3.0]))[0]) - 0.001349898) < 1e-8, "ncdf(-3) wrong")
for x in (0.3, 1.0, 4.0):
    ck(abs(float(M.gammainc_lower(np.array([1.0]), np.array([x]))[0])
           - (1 - math.exp(-x))) < 1e-10, "gammainc_lower(1, %s) wrong" % x)
for x in (0.5, 2.0, 6.0):
    ck(abs(float(M.gammainc_lower(np.array([2.0]), np.array([x]))[0])
           - (1 - (1 + x) * math.exp(-x))) < 1e-10, "gammainc_lower(2, %s) wrong" % x)

# hand-check and architecture check
ck(HAND["max_abs_residual"] < 0.02, "hand-check residual too large")
ap = SENS["scenarios"]["ALL_as_prev"]
prev_rows = {(r["metric"], r["quantity"], r["horizon"]): r
             for r in csv.DictReader(open(PREV_CSV, encoding="utf-8"))}
for m in ("cases", "deaths"):
    pub_prev = float(prev_rows[(m, "unreported_this_week", "0")]["median"])
    ck(abs(ap[m]["unreported_this_week"] - pub_prev) < 0.004,
       "ALL_as_prev does not reproduce the 2026-12-22 %s headline (%.3f vs %.3f)"
       % (m, ap[m]["unreported_this_week"], pub_prev))
    pub_prev4 = float(prev_rows[(m, "still_unreported_fraction", "+4")]["median"])
    ck(abs(ap[m]["still_unreported_+4"] - pub_prev4) < 0.004,
       "ALL_as_prev does not reproduce the 2026-12-22 %s still_+4" % m)

# calibration anchors quoted in the note
cal = DIAG["calibration"]
ck(abs(cal["case_marginal_delay_median_days"] - 8.55) < 0.06,
   "the case marginal delay median moved from 8.55 d")
ck(abs(cal["death_marginal_delay_median_days"] - 1.81) < 0.06,
   "the death marginal delay median moved from 1.81 d")
ck(cal["case_marginal_delay_median_days"] > 5.335 / 0.620 - 1.0,
   "the model is more than a day faster than Ebengo's mean")
ck(cal["case_marginal_delay_median_days"] > cal["ebengo_gamma_median_days"],
   "the model is faster than the Ebengo median")
ck(3.0 <= cal["living_channel_onset_to_specimen_median_days"] <= 7.8,
   "the living-channel onset->specimen median left the NEJM credible interval")

# implied counts are context only, but must be internally consistent
for name in IC["splits"]:
    for m in ("cases", "deaths"):
        s = IC["splits"][name][m]
        tot = s["in_week"] + s["+1"] + s["+2"] + s["+3"] + s["+4"] + s["after_+4"]
        ck(abs(tot - s["cohort"]) < 1e-6, "implied-count split does not sum to the cohort")
ck(IC["announced"]["announced_new"] == {"cases": 398, "deaths": 243},
   "the announced-new volume is not 398 / 243")
ck(IC["announced"]["cumulative_delta"] == {"cases": 432, "deaths": 260},
   "the cumulative-delta volume is not 432 / 260")
ck(abs(IC["queue_cross_check"]["expected_confirmed_deaths_in_the_visible_queue"] - 20.7) < 1.5,
   "the queue cross-check moved from about 21 deaths")
ck(IC["queue_cross_check"]["as_share_of_the_week_s_announced_deaths"]
   < V[("deaths", "unreported_this_week", "0")]["median"],
   "the visible-queue floor exceeds the published death headline")

# ======================================================== report
print("checks run: %d" % N)
if FAIL:
    print("FAILURES (%d):" % len(FAIL))
    for f in FAIL:
        print("  -", f)
    raise SystemExit(1)
print("PASSED (0 failures)")
