#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Self-check for the 2026-12-22 reporting-delay / backfill deliverable.

Re-derives the frame INDEPENDENTLY of the frame builder (straight from the processed CSV and the
summary JSONs), validates the CSV schema, ranges, ordering, coherence identities and
monotonicity, re-runs the model's per-draw coherence assertions on fresh draws, re-checks the
NumPy replacements for SciPy against closed-form values, and asserts every frame fact quoted in
the reasoning note.

Run: /usr/bin/python3 -I reasoning/code/2026-12-22_future-underreporting-full_check.py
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
M = __import__("2026-12-22_future-underreporting-full_model")

STEM = "2026-12-22_future-underreporting-full"
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-22_full.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-15_full.csv")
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


# =============================================================== 1. independent frame re-derivation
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

FD = date(2026, 12, 22)
cwe = FD - timedelta(days=(FD.weekday() + 1) % 7)
ck(cwe == date(2026, 12, 20), "current_week_ending is not 2026-12-20")
ck(cwe.weekday() == 6, "current_week_ending is not a Sunday")
ck(cwe.isocalendar()[1] == 51, "the cohort week is not ISO week 51")
mon = cwe - timedelta(days=6)
ck(mon == date(2026, 12, 14), "cohort Monday is not 2026-12-14")
cohort_days = [(mon + timedelta(days=i)).isoformat() for i in range(7)]

anchor = max(d for d in SER if SER[d]["cases"] is not None or SER[d]["deaths"] is not None)
ck(anchor == "2026-12-18", "anchor_date re-derives to %s, not 2026-12-18" % anchor)
ck(SER[anchor]["cases"] == 13566 and SER[anchor]["deaths"] == 6800,
   "anchor values are not 13 566 / 6 800")
ck(FRAME["frame"]["anchor_date"] == anchor and FRAME["frame"]["anchor"]["cases"] == 13566
   and FRAME["frame"]["anchor"]["deaths"] == 6800, "frame anchor disagrees")
ck((date.fromisoformat(anchor) - mon).days == 4, "the anchor is not the cohort Friday")
ck(ORDER[-1] == "2026-12-19", "the series' last row is not 2026-12-19")
ck(SER["2026-12-19"]["cases"] is None and SER["2026-12-19"]["deaths"] is None,
   "the 2026-12-19 row now carries cumulative cases/deaths; cut0_minus1_prob must go to zero")
ck([d for d in SER if SER[d]["cases"] is None] == ["2026-10-07", "2026-10-08", "2026-12-19"],
   "the set of blank-count series rows changed")

for i in range(1, len(ORDER)):
    a, b = ORDER[i - 1], ORDER[i]
    for m in ("cases", "deaths"):
        ck(SER[a][m] is None or SER[b][m] is None or SER[b][m] >= SER[a][m],
           "series not monotone in %s at %s" % (m, b))
ck(all((SER[d]["cases"] is None) == (SER[d]["deaths"] is None) for d in SER),
   "a series row carries one metric only")

# no restatement of any data day the 2026-12-15 vintage quoted
for d, (c, dd) in {"2026-12-12": (13210, 6598), "2026-12-11": (13158, 6575),
                   "2026-12-09": (13037, 6495), "2026-12-05": (12758, 6332),
                   "2026-12-04": (12668, 6289), "2026-11-30": (12426, 6122),
                   "2026-11-29": (12366, 6082), "2026-11-22": (11886, 5832),
                   "2026-10-31": (10467, 5103), "2026-10-30": (10414, 5058)}.items():
    ck(SER[d]["cases"] == c and SER[d]["deaths"] == dd,
       "data day %s has been restated: %s vs (%d, %d)" % (d, SER[d], c, dd))


def inc(d, m):
    prev = max([x for x in ORDER if x < d], default=None)
    if prev is None or SER[d][m] is None or SER[prev][m] is None:
        return None
    return SER[d][m] - SER[prev][m]


# cohort Mon-Fri from the series; the cohort Saturday from the INSP narrative
c_mf = sum(inc(d, "cases") for d in cohort_days[:5])
d_mf = sum(inc(d, "deaths") for d in cohort_days[:5])
ck(c_mf == 288 and d_mf == 165, "cohort Mon-Fri series totals are not 288 / 165 (%d / %d)" % (c_mf, d_mf))
cut = FRAME["cut_day_row"]
ck(cut["narrative_new_cases"] == 71 and cut["narrative_day_deaths"] == 43,
   "the cut day's narrative increments are not 71 / 43")
ck(cut["narrative_cum_cases"] == 13637 and cut["narrative_cum_deaths"] == 6843,
   "the cut day's narrative cumulative is not 13 637 / 6 843")
ck(cut["narrative_cum_equals_anchor_plus_day"],
   "the cut day's narrative cumulative does not equal anchor + day")
ck(FRAME["series_mon_sat"]["W51"]["cases"] == 288 + 71
   and FRAME["series_mon_sat"]["W51"]["deaths"] == 165 + 43,
   "frame Mon-Sat W51 is not 359 / 208")
ck(FRAME["series_weeks"]["W50"]["cases"] == 438 and FRAME["series_weeks"]["W50"]["deaths"] == 251,
   "frame complete W50 is not 438 / 251")
ck(FRAME["series_mon_sat"]["W50"]["cases"] == 370
   and FRAME["series_mon_sat"]["W50"]["deaths"] == 214, "frame Mon-Sat W50 disagrees")
ck(FRAME["series_weeks"]["W49"]["cases"] == 474 and FRAME["series_weeks"]["W49"]["deaths"] == 302,
   "frame complete W49 is not 474 / 302")
# the previous cohort week is now complete: its Sunday added 68 cases and 37 deaths
ck(inc("2026-12-13", "cases") == 68 and inc("2026-12-13", "deaths") == 37,
   "the previous cohort Sunday did not add 68 / 37")

# =============================================================== 2. the cut
pub = FRAME["insp_publication_lag"]
ck(pub["cut0_data_day"] == "2026-12-19", "the cut data day is wrong")
ck(pub["cut0_published_on_or_before_week_end"],
   "the cut data day's SitRep was not published on or before current_week_ending")
ck(pub["cut0_data_day_in_narrative"], "the cut data day has no INSP daily line in the corpus")
ck(not pub["cut0_data_day_in_series_with_counts"], "the cut data day's counts ARE in the series")
ck(not pub["anchor_equals_cut0_data_day"], "the anchor and the cut data day coincide after all")
ck(pub["corpus_boundary_equals_week_end"],
   "the last ingested INSP report was not published on current_week_ending")
ck(not pub["dataday_reading_row_observed"], "the cohort Sunday row IS observed")
ck(pub["n_at_lag_1"] == pub["n_data_days_since_2026_09_20"] - 1,
   "the publication lag is not 1 day on all but one data day since 2026-09-20")
ck(list(pub["exceptions"]) == ["2026-10-11"], "the publication-lag exception set changed")
ck(pub["n_data_days_since_2026_09_20"] == 88,
   "the publication-lag tally is not 88 data days (%d)" % pub["n_data_days_since_2026_09_20"])
ck(FRAME["publication_convention_pharma"]["n_matching"] == 6,
   "INSP's own 'reported D+1' wording is not present on all six cohort days")
ck(all(LAG == 1 for LAG in [pub["cohort_day_lags"][d] for d in cohort_days[:6]]),
   "a cohort data day was not published at a one-day lag")

# the three cut readings and their structural floors
ck(FRAME["frame"]["cut0_offset_days"] == 5, "the publication cut is not 5 days after the Monday")
ck(FRAME["frame"]["cut0_series_reading_offset_days"] == 4, "the series cut is not 4")
ck(FRAME["frame"]["cut0_dataday_reading_offset_days"] == 6, "the data-day cut is not 6")
fl = HAND["structural_floor_on_unreported_this_week"]
ck(0.139 < fl["cut0_5"] < 0.143, "the structural floor at cut_0 = 5 is not about 0.141")
ck(0.278 < fl["cut0_4"] < 0.287, "the structural floor at cut_0 = 4 is not about 0.282")
ck(fl["cut0_6"] == 0, "an occurrence day is excluded even at cut_0 = 6")
for m in ("cases", "deaths"):
    for tag, key in (("cut0_5_pure", "cut0_5"), ("cut0_4_pure", "cut0_4")):
        ck(SENS["scenarios"][tag][m]["unreported_this_week"] > fl[key],
           "the pure %s headline for %s sits below its own structural floor" % (tag, m))
ck(abs(DIAG["cut0_mixture"]["minus1_prob_realised"] - 0.10) < 0.005,
   "the realised cut_0 = 4 share is not about 0.10")
ck(abs(DIAG["cut0_mixture"]["plus1_prob_realised"] - 0.15) < 0.005,
   "the realised cut_0 = 6 share is not about 0.15")

# =============================================================== 3. the reconciliations
rec = FRAME["series_vs_narrative"]
ck(all(rec[d].get("cum_gap_cases") == 0 and rec[d].get("cum_gap_deaths") == 0
       for d in cohort_days[:5]),
   "INSP's stated cumulative does not reconcile to the series on every cohort series day")
ck(all(rec[d].get("day_total_equals_series_inc") for d in cohort_days[:5]),
   "a cohort day's stated day total no longer equals the series increment")
ck(FRAME["expost"]["narrative_vs_series_day_total_mismatch_days"] == ["2026-12-13"],
   "the narrative/series day-total mismatch set is not exactly the previous cohort Sunday")
comp = FRAME["composition"]
ck(comp["cohort_mon_sat"]["split_closes"],
   "the community / treatment-centre split does not close against the stated day total")
ck(not FRAME["provincial_testing"]["national_positivity_line_present_anywhere_after_2026_12_05"],
   "the national positives line is back; scorecard line (f) and the note must be revised")

# =============================================================== 4. composition
cd_ = comp["derivation"]
ck(abs(cd_["cohort_raw"]["w_pm"] - 129.0 / 359.0) < 1e-9, "w_pm cohort raw is not 129/359")
ck(abs(cd_["cohort_raw"]["w_cte"] - 79.0 / 208.0) < 1e-9, "w_cte cohort raw is not 79/208")
ck(abs(cd_["shrink"] - 0.60) < 1e-12, "the partial-window correction shrink is not 0.60")
xp = cd_["expost"]
ck(xp["sign_agrees_w_pm"] and xp["sign_agrees_w_cte"],
   "the partial-window correction did NOT agree in sign this week; the note's ex-post claim fails")
ck(abs(xp["realised_w_pm_on_W50"] - 0.01622) < 5e-4,
   "the realised W50 Mon-Sat w_pm correction is not about +0.0162")
ck(abs(xp["realised_w_cte_on_W50"] + 0.03458) < 5e-4,
   "the realised W50 Mon-Sat w_cte correction is not about -0.0346")
ck(abs(M.PARAMS["w_pm_mean"]["value"] - cd_["implied_w_pm_mean"]) < 0.002,
   "w_pm_mean does not equal the frame's 70/30 derivation")
ck(abs(M.PARAMS["w_cte_mean"]["value"] - cd_["implied_w_cte_mean"]) < 0.002,
   "w_cte_mean does not equal the frame's 70/30 derivation")
ck(M.PARAMS["w_cte_mean"]["value"] < M.PARAMS["w_cte_mean"]["prev_vintage"],
   "w_cte did not fall, although the cohort reading did")
ck(M.PARAMS["w_pm_conc"]["value"] == M.PARAMS["w_pm_conc"]["prev_vintage"]
   and M.PARAMS["w_cte_conc"]["value"] == M.PARAMS["w_cte_conc"]["prev_vintage"],
   "a composition concentration moved although the note says both are held")

# =============================================================== 5. testing, pending, queue, swabs
pt = FRAME["provincial_testing"]
ck(abs(pt["change"]["pct_change_received_per_day"] - 11.26) < 0.5,
   "the two-province sample-receipt change moved from about +11.3%")
ck(abs(pt["change"]["positivity_change_pt"] + 1.72) < 0.1,
   "the positivity-proxy change moved from about -1.72 pt")
ck(abs(pt["change"]["received_per_day_prev"] - 506.75) < 0.01,
   "the previous week's two-province receipts per day moved from 506.75")
ck(abs(pt["change"]["received_per_day_cohort"] - 563.83) < 0.5,
   "the cohort week's two-province receipts per day moved from about 563.8")
ck(pt["province_days_with_a_published_lab_line_in_cohort"] == 12,
   "both epicentre provinces no longer publish a laboratory line on all six cohort days")
ck(abs(pt["pending_at_the_cut"]["North Kivu"]["pending_pct"] - 6.109) < 0.01,
   "North Kivu's pending share at the cut is not 6.11%")
ck(pt["pending_at_the_cut"]["Ituri"]["pending_pct"] == 0.0,
   "Ituri's pending share at the cut is not zero")
ck(abs(pt["pending_total_cohort"]["North Kivu"]["pending_pct"] - 4.374) < 0.01,
   "North Kivu's cohort-week pending share moved from 4.37%")

q = FRAME["burial_queue"]
ck(abs(q["ituri_augmented"]["prev"]["ratio_of_sums_days"] - 65.0 / 286.0) < 1e-9,
   "the Ituri previous-week queue reading is not 65/286")
ck(abs(q["ituri_augmented"]["cohort"]["ratio_of_sums_days"] - 54.0 / 362.0) < 1e-9,
   "the Ituri cohort queue reading is not 54/362")
ck(abs(q["north_kivu_augmented"]["prev"]["ratio_of_sums_days"] - 507.0 / 345.0) < 1e-9,
   "the North Kivu previous-week queue reading is not 507/345")
ck(abs(q["north_kivu_augmented"]["cohort"]["ratio_of_sums_days"] - 415.0 / 296.0) < 1e-9,
   "the North Kivu cohort queue reading is not 415/296")
ck(q["two_province_augmented"]["cohort"]["ratio_of_sums_days"]
   < q["two_province_augmented"]["prev"]["ratio_of_sums_days"],
   "the two-province burial queue did not improve")
ck(abs(q["median_reading_days"] + 0.1937) < 2e-3,
   "the median of the three queue readings moved from about -0.194 d")
ck(q["two_province_cohort_excl_deepest_row"]["change_days"] < 0,
   "the queue improvement does not survive removing the deepest cohort row")
ck(all(v < 0 for v in q["three_readings_of_the_week_over_week_change_days"].values()),
   "not all three queue readings point the same way")
prev_c = sum(M.PARAMS["death_to_pm_result_median"]["prev_vintage"]) / 2.0
now_c = sum(M.PARAMS["death_to_pm_result_median"]["value"]) / 2.0
ck(abs((now_c - prev_c) - q["median_reading_days"]) < 0.02,
   "the burial-channel move is not the median of the three readings")
ck(abs(now_c - 3.93) < 0.01, "the death->post-mortem-result central anchor is not about 3.93 d")
ck(abs((M.PARAMS["death_to_pm_result_median"]["value"][1]
        - M.PARAMS["death_to_pm_result_median"]["value"][0]) / 2.0 - 2.00) < 1e-9,
   "the death->post-mortem-result half-width is not 2.00 d")
sw = FRAME["swab_throughput_matched_mon_sat"]
ck(sw["pct_change_per_day"]["Ituri"] > 0 and sw["pct_change_per_day"]["North Kivu"] > 0,
   "swab throughput did not rise in both provinces")
ck(abs(sw["pct_change_per_day"]["North Kivu"] - 28.70) < 0.5,
   "the North Kivu swab-throughput change moved from about +28.7%")

# =============================================================== 6. the regime scorecard
sc = M.PARAMS["regime_log_mean"]["scorecard"]
ck(abs(sum(sc.values()) - M.PARAMS["regime_log_mean"]["value"]) < 1e-12,
   "the regime scorecard does not sum to regime_log_mean")
ck(abs(M.PARAMS["regime_log_mean"]["value"] - 0.027) < 1e-12, "regime_log_mean is not +0.027")
ck(sc["measured_specimen_pending_at_the_cut"] < 0 and sc["testing_throughput_and_positivity"] < 0,
   "the two laboratory credits are not negative")
ck(sc["security_and_stoppage"] == max(sc.values()), "security is not the largest scorecard line")
ck(sc["contact_followup"] == sorted(sc.values())[-2],
   "contact follow-up is not the second largest scorecard line")
ck(abs(DIAG["regime_multiplier"]["median"] - math.exp(0.027)) < 0.004,
   "the realised regime multiplier does not match exp(regime_log_mean)")
ck(M.PARAMS["regime_log_sd"]["value"] > M.PARAMS["regime_log_sd"]["prev_vintage"],
   "regime_log_sd did not widen")

cf = FRAME["contact_followup"]
ck(abs(cf["cohort_mean_rate"] - 75.57) < 0.05,
   "the cohort-week contact-follow-up mean is not about 75.6%")
ck(abs(cf["prev_mean_rate"] - 81.90) < 0.05,
   "the previous week's contact-follow-up mean is not about 81.9%")
ck(cf["rate_change_pt"] < -5.0, "the contact-follow-up rate did not fall by more than 5 points")
ck(cf["denominator_pct_change"] < -5.0, "the contact denominator did not fall by more than 5%")
ck(cf["cohort"]["2026-12-17"][0] < cf["cohort"]["2026-12-18"][0] < cf["cohort"]["2026-12-19"][0],
   "contact follow-up did not recover over the last three cohort days")

al = FRAME["alert_table"]
ck(al["n_days_with_seven_provinces"] == 6,
   "the alert table does not cover seven provinces on all six cohort days")
ck(abs(al["mean_investigated_pct"] - 82.27) < 0.2,
   "the mean investigated share is not about 82.3%")
ck(abs(al["mean_transferred_pct_of_investigated"] - 66.54) < 0.2,
   "the mean transfer share of investigated suspects is not about 66.5%")
ck(al["mean_alerts_per_day"] > al["prev_week_mean_alerts_per_day_from_2026_12_15_frame"],
   "daily alert volume did not rise")

hz = FRAME["health_zone_events"]
ck(hz["no_new_zone_days"] == 6, "a new health zone entered the table during the cohort week")
ck(hz["national_count_sentence_present"], "the 69/178 health-zone sentence is gone")
ck(not FRAME["backlog_dump_screen"]["cases"]["cohort_flagged_days"]
   and not FRAME["backlog_dump_screen"]["deaths"]["cohort_flagged_days"],
   "a cohort day exceeded the backlog-dump screen")
ck(FRAME["backlog_dump_screen"]["cases"]["cohort_max"] == 73
   and FRAME["backlog_dump_screen"]["cases"]["threshold_mean_plus_2sd"] > 73,
   "the case dump screen no longer clears the cohort maximum of 73")
ck(FRAME["backlog_dump_screen"]["deaths"]["cohort_max"] == 43
   and FRAME["backlog_dump_screen"]["deaths"]["threshold_mean_plus_2sd"] > 43,
   "the death dump screen no longer clears the cohort maximum of 43")

hm = FRAME["data_harmonisation_exercise"]
ck(hm["n_cohort_days_mentioned"] == 6,
   "the Ituri/Tshopo reconciliation is not recorded on every cohort data day")
ck(hm["unattributed_ituri_deaths"] == 493,
   "the count of Ituri deaths on the 'to be allocated' line is not 493")
ck(hm["last_two_cohort_days_drop_the_validation_meeting"],
   "the validation-meeting language has NOT dropped out; the H move is unjustified")
ck(hm["days_announced_without_delivery"] == 14,
   "the reconciliation has not been announced for 14 days")
ck(FRAME["revision_check"]["2026-10-30_deaths"]["unchanged"],
   "the 29 October Ituri harmonisation has been applied after all")
ck(FRAME["revision_check"]["2026-10-30_deaths"]["days_since_29_oct_exercise"] == 51,
   "the days-since-29-October tally is not 51")
ck(M.PARAMS["q_cases_mean"]["value"] == M.PARAMS["q_cases_mean"]["prev_vintage"]
   and M.PARAMS["q_deaths_mean"]["value"] == M.PARAMS["q_deaths_mean"]["prev_vintage"],
   "a batch weight moved although the note says both are held")
ck(M.PARAMS["H_deaths"]["value"][4] > M.PARAMS["H_deaths"]["prev_vintage"][4]
   and M.PARAMS["H_cases"]["value"][4] > M.PARAMS["H_cases"]["prev_vintage"][4],
   "the >+4 batch mass did not rise although the reconciliation keeps slipping")
for hname in ("H_cases", "H_deaths"):
    ck(abs(sum(M.PARAMS[hname]["value"]) - 1.0) < 1e-12, "%s does not sum to 1" % hname)

# the occurrence tilt
T = FRAME["occurrence_tilt_readings"]
ck(all(T[k] < 0 for k in ("W51_vs_W50_mon_sat_cases", "W51_vs_W50_mon_sat_deaths",
                          "W50_vs_W49_complete_cases", "W50_vs_W49_complete_deaths")),
   "not all four report-date tilt readings are negative")
ck(abs(T["mean_of_four_report_date_readings"] + 0.01152) < 2e-4,
   "the mean of the four tilt readings moved from about -0.0115/day")
ck(T["epiforecasts_reproduces_series_at_2026_12_12"],
   "epiforecasts' 13 210 no longer reproduces the series at data day 2026-12-12")
ck(T["epiforecasts_midpoint_30pct"] > M.PARAMS["occurrence_tilt_r_mean"]["value"]
   > T["mean_of_four_report_date_readings"],
   "the chosen tilt does not sit between the in-repo mean and the external anchor")

# =============================================================== 7. CSV schema and values
HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
raw = open(CSV_PATH, encoding="utf-8").read().rstrip("\n").split("\n")
ck(raw[0] == HEADER, "CSV header does not match exactly")
ck(len(raw) == 19, "CSV does not have 18 data rows (%d)" % (len(raw) - 1))
rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HWE = {"0": "2026-12-20", "+1": "2026-12-27", "+2": "2027-01-03", "+3": "2027-01-10",
       "+4": "2027-01-17"}
seen = set()
V = {}
for r in rows:
    ck(r["forecast_date"] == "2026-12-22", "forecast_date wrong")
    ck(r["anchor_date"] == "2026-12-18", "anchor_date wrong")
    ck(r["current_week_ending"] == "2026-12-20", "current_week_ending wrong")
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
            ck(s <= u[c] + 1e-12, "still_unreported > unreported_this_week at %s %s +%d" % (m, c, k))
            if prev_v is not None:
                ck(s <= prev_v + 1e-12, "still_unreported not non-increasing at %s %s +%d" % (m, c, k))
            prev_v = s
    lo = sum(V[(m, "late_report_fraction", "+%d" % k)]["median"] for k in range(1, 5))
    resid = lo + V[(m, "still_unreported_fraction", "+4")]["median"] - u["median"]
    ck(abs(resid) < 0.05, "median coherence residual too large for %s (%.3f)" % (m, resid))

# =============================================================== 8. model internals
P_mat, _ = M.run(n_draws=40_000, seed=M.SEED + 999, keep_diag=False)
res = M.deliverables(P_mat)       # its own assertions ARE the per-draw coherence proof
for m in ("cases", "deaths"):
    u = res[m]["unreported_this_week"]
    late = res[m]["late"]
    still = res[m]["still"]
    ck(np.allclose(u, late.sum(axis=1) + still[:, 3], atol=1e-9),
       "per-draw identity broken for %s" % m)
    ck(bool(np.all(np.diff(still, axis=1) <= 1e-9)), "still not non-increasing per draw (%s)" % m)
    ck(bool(np.all((u >= 0) & (u <= 1))), "unreported out of range per draw (%s)" % m)
    med = float(np.median(u))
    pub_med = V[(m, "unreported_this_week", "0")]["median"]
    ck(abs(med - pub_med) < 0.01,
       "a fresh re-run moves the %s headline by more than 0.01 (%.3f vs %.3f)" % (m, med, pub_med))

# NumPy replacements for SciPy, against closed forms
ck(abs(float(M.ncdf(np.array([0.0]))[0]) - 0.5) < 1e-12, "ncdf(0) != 0.5")
ck(abs(float(M.ncdf(np.array([1.959963985]))[0]) - 0.975) < 1e-9, "ncdf(1.96) != 0.975")
ck(abs(float(M.ncdf(np.array([-3.0]))[0]) - 0.001349898) < 1e-8, "ncdf(-3) wrong")
for x in (0.3, 1.0, 4.0):
    ck(abs(float(M.gammainc_lower(np.array([1.0]), np.array([x]))[0]) - (1 - math.exp(-x))) < 1e-10,
       "gammainc_lower(1, %s) wrong" % x)
for x in (0.5, 2.0, 6.0):
    ck(abs(float(M.gammainc_lower(np.array([2.0]), np.array([x]))[0]) - (1 - (1 + x) * math.exp(-x))) < 1e-10,
       "gammainc_lower(2, %s) wrong" % x)

# hand-check and architecture check
ck(HAND["max_abs_residual"] < 0.02, "hand-check residual too large")
ap = SENS["scenarios"]["ALL_as_prev"]
prev_rows = {(r["metric"], r["quantity"], r["horizon"]): r
             for r in csv.DictReader(open(PREV_CSV, encoding="utf-8"))}
for m in ("cases", "deaths"):
    pub_prev = float(prev_rows[(m, "unreported_this_week", "0")]["median"])
    ck(abs(ap[m]["unreported_this_week"] - pub_prev) < 0.004,
       "ALL_as_prev does not reproduce the 2026-12-15 %s headline (%.3f vs %.3f)"
       % (m, ap[m]["unreported_this_week"], pub_prev))
    pub_prev4 = float(prev_rows[(m, "still_unreported_fraction", "+4")]["median"])
    ck(abs(ap[m]["still_unreported_+4"] - pub_prev4) < 0.004,
       "ALL_as_prev does not reproduce the 2026-12-15 %s still_+4" % m)

# calibration anchors quoted in the note
cal = DIAG["calibration"]
ck(abs(cal["case_marginal_delay_median_days"] - 8.45) < 0.05,
   "the case marginal delay median moved from 8.45 d")
ck(abs(cal["death_marginal_delay_median_days"] - 1.91) < 0.05,
   "the death marginal delay median moved from 1.91 d")
ck(cal["case_marginal_delay_median_days"] > 5.335 / 0.620 - 1.0,
   "the model is more than a day faster than Ebengo's mean")
ck(3.0 <= cal["living_channel_onset_to_specimen_median_days"] <= 7.8,
   "the living-channel onset->specimen median left the NEJM credible interval")

# implied counts are context only, but must be internally consistent
for name in IC["splits"]:
    for m in ("cases", "deaths"):
        s = IC["splits"][name][m]
        tot = s["in_week"] + s["+1"] + s["+2"] + s["+3"] + s["+4"] + s["after_+4"]
        ck(abs(tot - s["cohort"]) < 1e-6, "implied-count split does not sum to the cohort")
ck(abs(IC["announced_7day_completed"]["cases"] - 418.8) < 1.0,
   "the completed 7-day case volume moved from about 419")
ck(abs(IC["announced_7day_completed"]["deaths"] - 242.2) < 1.0,
   "the completed 7-day death volume moved from about 242")
# the 2026-12-15 vintage's own completion rule, scored ex post
xc = FRAME["expost"]["2026_12_15_vintage_implied_count_rule"]
ck(abs(xc["predicted_complete_W50_cases"] - xc["actual_complete_W50_cases"]) < 15,
   "the previous vintage's completion rule missed complete W50 cases by more than 15")
ck(abs(xc["predicted_complete_W50_deaths"] - xc["actual_complete_W50_deaths"]) < 10,
   "the previous vintage's completion rule missed complete W50 deaths by more than 10")

# every quoted INSP fragment was found verbatim in the corpus
ck(all(v["found"] for v in FRAME["verified_quotations"].values()),
   "a quoted INSP fragment is not present in the corpus")
ck(len(FRAME["verified_quotations"]) >= 30,
   "fewer than 30 INSP fragments were verified against the corpus")

# =============================================================== report
print("checks run: %d" % N)
if FAIL:
    print("FAILURES (%d):" % len(FAIL))
    for f in FAIL:
        print("  -", f)
    raise SystemExit(1)
print("PASSED (0 failures)")
