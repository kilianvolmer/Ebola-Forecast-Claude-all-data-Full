#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Self-check for the 2026-12-15 reporting-delay / backfill deliverable.

Re-derives the frame INDEPENDENTLY of the frame builder (straight from the processed CSV and the
summary JSONs), validates the CSV schema, ranges, ordering, coherence identities and
monotonicity, re-runs the model's per-draw coherence assertions on fresh draws, re-checks the
NumPy replacements for SciPy against closed-form values, and asserts every frame fact quoted in
the reasoning note.

Run: /usr/bin/python3 -I reasoning/code/2026-12-15_future-underreporting-full_check.py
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
M = __import__("2026-12-15_future-underreporting-full_model")

STEM = "2026-12-15_future-underreporting-full"
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-15_full.csv")
PREV_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-08_full.csv")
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

FD = date(2026, 12, 15)
cwe = FD - timedelta(days=(FD.weekday() + 1) % 7)
ck(cwe == date(2026, 12, 13), "current_week_ending is not 2026-12-13")
ck(cwe.weekday() == 6, "current_week_ending is not a Sunday")
ck(cwe.isocalendar()[1] == 50, "the cohort week is not ISO week 50")
mon = cwe - timedelta(days=6)
ck(mon == date(2026, 12, 7), "cohort Monday is not 2026-12-07")
cohort_days = [(mon + timedelta(days=i)).isoformat() for i in range(7)]

anchor = max(d for d in SER if SER[d]["cases"] is not None or SER[d]["deaths"] is not None)
ck(anchor == "2026-12-12", "anchor_date re-derives to %s, not 2026-12-12" % anchor)
ck(SER[anchor]["cases"] == 13210 and SER[anchor]["deaths"] == 6598,
   "anchor values are not 13 210 / 6 598")
ck(FRAME["frame"]["anchor_date"] == anchor and FRAME["frame"]["anchor"]["cases"] == 13210
   and FRAME["frame"]["anchor"]["deaths"] == 6598, "frame anchor disagrees")
ck((date.fromisoformat(anchor) - mon).days == 5, "the anchor is not the cohort Saturday")
ck([d for d in cohort_days if d not in SER] == ["2026-12-13"],
   "the set of missing cohort data days is not exactly the cohort Sunday")

# monotone, no half-populated row
for i in range(1, len(ORDER)):
    a, b = ORDER[i - 1], ORDER[i]
    for m in ("cases", "deaths"):
        ck(SER[a][m] is None or SER[b][m] is None or SER[b][m] >= SER[a][m],
           "series not monotone in %s at %s" % (m, b))
ck(all((SER[d]["cases"] is None) == (SER[d]["deaths"] is None) for d in SER),
   "a series row carries one metric only")

# no restatement of any data day the 2026-12-08 vintage quoted
for d, (c, dd) in {"2026-12-05": (12758, 6332), "2026-12-04": (12668, 6289),
                   "2026-12-03": (12617, 6258), "2026-11-30": (12426, 6122),
                   "2026-11-29": (12366, 6082), "2026-11-22": (11886, 5832),
                   "2026-10-31": (10467, 5103), "2026-10-30": (10414, 5058)}.items():
    ck(SER[d]["cases"] == c and SER[d]["deaths"] == dd,
       "data day %s has been restated: %s vs (%d, %d)" % (d, SER[d], c, dd))


def inc(d, m):
    prev = max([x for x in ORDER if x < d], default=None)
    return None if prev is None else SER[d][m] - SER[prev][m]


# cohort Mon-Sat totals, re-derived
c_ms = sum(inc(d, "cases") for d in cohort_days[:6])
d_ms = sum(inc(d, "deaths") for d in cohort_days[:6])
ck(c_ms == 370 and d_ms == 214, "cohort Mon-Sat totals are not 370 / 214 (%d / %d)" % (c_ms, d_ms))
ck(FRAME["series_mon_sat"]["W50"]["cases"] == 370
   and FRAME["series_mon_sat"]["W50"]["deaths"] == 214, "frame Mon-Sat W50 disagrees")
ck(FRAME["series_weeks"]["W49"]["cases"] == 474 and FRAME["series_weeks"]["W49"]["deaths"] == 302,
   "frame complete W49 is not 474 / 302")
ck(FRAME["series_mon_sat"]["W49"]["cases"] == 392
   and FRAME["series_mon_sat"]["W49"]["deaths"] == 250, "frame Mon-Sat W49 disagrees")
# the previous cohort week is now complete: its Sunday added 82 cases and 52 deaths
ck(inc("2026-12-06", "cases") == 82 and inc("2026-12-06", "deaths") == 52,
   "the previous cohort Sunday did not add 82 / 52")

# =============================================================== 2. the cut
pub = FRAME["insp_publication_lag"]
ck(pub["cut0_data_day"] == "2026-12-12" and pub["cut0_published"] == "2026-12-13",
   "the cut data day / publication date is wrong")
ck(pub["cut0_data_day_observed_in_series"], "the cut data day is not in the series")
ck(pub["anchor_equals_cut0_data_day"], "anchor and cut data day differ")
ck(pub["corpus_boundary_equals_week_end"],
   "the last ingested INSP report was not published on current_week_ending")
ck(not pub["dataday_reading_row_observed"], "the cohort Sunday row IS observed")
ck(pub["n_with_one_day_lag"] == 80 and pub["n_data_days_since_2026_09_20"] == 81,
   "the publication-lag tally changed")
ck(list(pub["exceptions"]) == ["2026-10-11"], "the publication-lag exception set changed")
ck(all(p["lag_days"] == 1 for p in FRAME["publication_convention_pharma"])
   and len(FRAME["publication_convention_pharma"]) == 6,
   "INSP's own 'reported D+1' wording is not present on all six cohort days")
ck(pub["published_reports_not_yet_ingested_at_cutoff"] == ["2026-12-13", "2026-12-14"],
   "the ingestion gap is not the two reports named in the note")

# structural floor on unreported_this_week at cut_0 = 5
rt = FRAME["right_truncation"]
ck(rt["days_with_non_positive_delay_cut0_5"] == ["2026-12-13"],
   "the cohort Sunday is not the only occurrence day excluded at cut_0 = 5")
ck(rt["days_with_non_positive_delay_cut0_6"] == [],
   "an occurrence day is excluded even at cut_0 = 6")
floor5 = HAND["structural_floor_on_unreported_this_week"]["cut0_5"]
ck(0.14 < floor5 < 0.15, "the structural floor at cut_0 = 5 is not about 0.143")
for m in ("cases", "deaths"):
    ck(SENS["scenarios"]["cut0_5_pure"][m]["unreported_this_week"] > floor5,
       "the pure cut_0 = 5 headline for %s sits below its own structural floor" % m)

# =============================================================== 3. the three reconciliations
lab = FRAME["lab_identity_check"]
coh_lab = [lab[d] for d in cohort_days if d in lab]
# THIS VINTAGE the national "of N samples analysed, M (x%) were positive" line is not published
# for any cohort day, so the identity cannot be evaluated.  It must be ABSENT, never present and
# broken; and it must still hold on the last days where it WAS published.
ck(len(coh_lab) == 0,
   "the national positives line is back for the cohort week; the note's evidence section and the "
   "regime scorecard line (f) must be revised")
ck(all(x["match"] for x in coh_lab), "the laboratory identity broke in the cohort week")
prev_lab = [lab[d]["positives"] for d in sorted(lab) if "2026-11-30" <= d <= "2026-12-05"]
ck(prev_lab == [60, 58, 66, 67, 51, 90],
   "the previous week's published positives are not 60, 58, 66, 67, 51, 90")
ck(all(lab[d]["match"] for d in lab if "2026-11-30" <= d <= "2026-12-05"),
   "the laboratory identity no longer holds on the previous week's six days")
ds = FRAME["death_split_check"]
coh_ds = [ds[d] for d in cohort_days if d in ds]
ck(len(coh_ds) == 6 and all(x["split_eq_stated"] and x["stated_eq_series"] for x in coh_ds),
   "the death split does not close 6/6 in the cohort week")
ck(all(v["gap_cases"] == 0 and v["gap_deaths"] == 0
       for d, v in FRAME["cum_stated_vs_series"].items() if d in cohort_days),
   "INSP's stated cumulative does not reconcile to the series on every cohort day")

# =============================================================== 4. composition
cd_ = FRAME["composition"]["derivation"]
ck(abs(cd_["cohort_raw"]["w_pm"] - 121.0 / 370.0) < 1e-9, "w_pm cohort raw is not 121/370")
ck(abs(cd_["cohort_raw"]["w_cte"] - 93.0 / 214.0) < 1e-9, "w_cte cohort raw is not 93/214")
# the EX-POST test: the correction the previous vintage applied had the wrong sign on both shares
ck(abs(cd_["monsat_vs_complete_correction_W49_measured"]["w_pm"] - 0.00622) < 2e-4,
   "the realised W49 Mon-Sat w_pm correction is not about +0.0062")
ck(abs(cd_["monsat_vs_complete_correction_W49_measured"]["w_cte"] + 0.01038) < 2e-4,
   "the realised W49 Mon-Sat w_cte correction is not about -0.0104")
xp = cd_["expost_correction_test"]
ck(xp["prev_vintage_measured_correction_on_W48"]["w_pm"] < 0
   < xp["realised_correction_on_W49"]["w_pm"],
   "the w_pm correction did NOT reverse sign; the recalibration argument is wrong")
ck(xp["prev_vintage_measured_correction_on_W48"]["w_cte"] > 0
   > xp["realised_correction_on_W49"]["w_cte"],
   "the w_cte correction did NOT reverse sign; the recalibration argument is wrong")
ck(abs(cd_["partial_window_correction_shrink"] - 0.5) < 1e-12,
   "the partial-window correction is not halved")
ck(abs(M.PARAMS["w_pm_mean"]["value"] - cd_["implied_w_pm_mean"]) < 0.002,
   "w_pm_mean does not equal the frame's 70/30 derivation")
ck(abs(M.PARAMS["w_cte_mean"]["value"] - cd_["implied_w_cte_mean"]) < 0.002,
   "w_cte_mean does not equal the frame's 70/30 derivation")
ck(M.PARAMS["w_pm_mean"]["value"] < M.PARAMS["w_pm_mean"]["prev_vintage"],
   "w_pm did not fall, although the cohort reading did")
ck(M.PARAMS["w_cte_mean"]["value"] > M.PARAMS["w_cte_mean"]["prev_vintage"],
   "w_cte did not rise, although the cohort reading did")
ck(abs(M.PARAMS["w_cte_mean"]["value"] - 0.40) < 0.005,
   "w_cte_mean is no longer at WHO's own 9 December 'six in ten outside treatment centres'")

# =============================================================== 5. testing, pending, queue, swabs
t = FRAME["testing"]["matched_mon_sat_change"]
ck(t["national_line_days_in_cohort"] == [],
   "the national samples-analysed line IS published for a cohort day after all")
pt = FRAME["provincial_testing"]["change"]
ck(abs(pt["pct_change_received_per_day"] - 1.55) < 0.1,
   "the two-province sample-receipt change moved from about +1.6%")
ck(abs(pt["positivity_change_pt"] + 0.64) < 0.05,
   "the positivity-proxy change moved from about -0.64 pt")
cut_pend = {p["province"]: p for p in FRAME["lab_pending_counts"] if p["day"] == "2026-12-12"}
ck(cut_pend["North Kivu"]["pending"] == 6 and cut_pend["North Kivu"]["received"] == 306,
   "North Kivu's pending at the cut is not 6 of 306")
ck("Ituri" not in cut_pend,
   "Ituri DID publish a laboratory line on the cut day; scorecard line (b) must be revised")
ck(FRAME["provincial_testing"]["provinces_missing_a_published_lab_line_in_cohort"]["2026-12-10"]
   == ["Ituri"], "Ituri's 10 December laboratory line is no longer missing")
midweek = {p["day"]: p["pending"] for p in FRAME["lab_pending_counts"]
           if p["province"] == "North Kivu"}
ck(midweek.get("2026-12-11") == 34, "the North Kivu 11 December pending bulge changed")
ck(midweek.get("2026-12-02") == 86 and midweek.get("2026-12-03") == 102,
   "the previous week's North Kivu pending bulge changed")

q = FRAME["burial_queue_summary"]
ck(abs(q["ituri"]["W49"]["ratio_of_sums"] - 57.0 / 308.0) < 1e-9,
   "the Ituri previous-week queue reading is not 57/308")
ck(abs(q["ituri"]["W50"]["ratio_of_sums"] - 65.0 / 286.0) < 1e-9,
   "the Ituri cohort queue reading is not 65/286")
ck(abs(q["north_kivu"]["W50"]["ratio_of_sums"] - 507.0 / 345.0) < 1e-9,
   "the North Kivu cohort queue reading is not 507/345")
ck(q["two_province_cohort_ratio_of_sums"] > q["two_province_prev_ratio_of_sums"],
   "the two-province burial queue did not deepen")
ck(abs(q["median_reading_days"] - 0.2712) < 2e-3,
   "the median of the three queue readings moved from about +0.271 d")
ck(q["two_province_change_excl_NK_8Dec"] > 0,
   "the queue deterioration does not survive removing North Kivu's 8 December row")
nk8 = [r for r in q["north_kivu"]["W50"]["rows"] if r["day"] == "2026-12-08"]
ck(nk8 and nk8[0]["swabbed"] == 2 and nk8[0]["postponed"] == 89,
   "the North Kivu 8 December reading (89 postponed, two bodies swabbed) changed")
prev_c = sum(M.PARAMS["death_to_pm_result_median"]["prev_vintage"]) / 2.0
now_c = sum(M.PARAMS["death_to_pm_result_median"]["value"]) / 2.0
ck(abs((now_c - prev_c) - q["median_reading_days"]) < 0.02,
   "the burial-channel move is not the median of the three readings")
ck(abs(now_c - 4.121) < 2e-3, "the death->post-mortem-result central anchor is not 4.121 d")
sw = FRAME["swab_throughput_matched_mon_sat"]
ck(abs(sw["pct_change"] - 21.35) < 0.5,
   "the matched Mon-Sat swab-throughput change moved from about +21%")
ck(sw["prev_week_mon_sat"]["n_days"] == 6 and sw["cohort_mon_sat"]["n_days"] == 6,
   "the swab-throughput comparison is no longer matched Mon-Sat on six days each")

# =============================================================== 6. the regime scorecard
sc = M.PARAMS["regime_log_mean"]["scorecard"]
ck(abs(sum(sc.values()) - M.PARAMS["regime_log_mean"]["value"]) < 1e-12,
   "the regime scorecard does not sum to regime_log_mean")
ck(abs(M.PARAMS["regime_log_mean"]["value"] - 0.021) < 1e-12, "regime_log_mean is not +0.021")
ck(sc["measured_specimen_pending_at_the_cut"] < 0 and sc["testing_throughput_and_positivity"] < 0,
   "the two laboratory credits are not negative")
ck(sc["security_and_stoppage"] == max(sc.values()), "security is not the largest scorecard line")
ck(abs(DIAG["regime_multiplier"]["median"] - math.exp(0.021)) < 0.003,
   "the realised regime multiplier does not match exp(regime_log_mean)")

# contact follow-up and the alert table
cf = FRAME["contact_followup_series"]
coh_cf = [cf[d]["rate_pct"] for d in cohort_days if d in cf]
ck(len(coh_cf) == 6 and abs(sum(coh_cf) / 6 - 81.90) < 0.1,
   "the cohort-week contact-follow-up mean is not about 81.9%")
ck(cf["2026-12-01"]["under_followup"] == 39496 and cf["2026-12-05"]["under_followup"] == 28319,
   "the previous week's contact-denominator collapse changed")
ck(cf["2026-12-12"]["under_followup"] == 31353 and cf["2026-12-07"]["under_followup"] == 31581,
   "the contact denominator did not recover to about 31 000 in the cohort week")
ck(min(cf[d]["under_followup"] for d in cohort_days if d in cf) > 28319,
   "the contact denominator did not stop falling")
al = FRAME["alert_table"]
ck(len([d for d in cohort_days if d in al]) == 6
   and all(al[d]["n_provinces_transmitting"] == 7 for d in cohort_days if d in al),
   "the alert table does not cover seven provinces on all six cohort days")
tr = [al[d]["transfer_share"] for d in cohort_days if d in al and "transfer_share" in al[d]]
ck(len(tr) == 2 and abs(tr[0] - 262.0 / 499.0) < 1e-9 and abs(tr[1] - 385.0 / 566.0) < 1e-9,
   "the cohort transfer shares are not 262/499 and 385/566")
ck(min(tr) > 0.453,
   "the transfer share did not improve on the previous week's 45.3% low")

# health zones and the dump screen
hz = FRAME["health_zone_events"]
ck(all(hz[d]["no_new_health_zone"] for d in hz) and len(hz) == 6,
   "a new health zone entered the table during the cohort week")
ck(all(hz[d]["health_zones"] == [69, 178] for d in hz), "the health-zone count moved")
ck(not FRAME["backlog_dump_screen"]["cases"]["flagged_days"]
   and not FRAME["backlog_dump_screen"]["deaths"]["flagged_days"],
   "a cohort day exceeded the backlog-dump screen")
ck(FRAME["backlog_dump_screen"]["cases"]["cohort_max"] == 81
   and FRAME["backlog_dump_screen"]["cases"]["threshold_mean_plus_2sd"] > 81,
   "the case dump screen no longer clears the 9 December value of 81")
ck(FRAME["backlog_dump_screen"]["deaths"]["cohort_max"] == 50
   and FRAME["backlog_dump_screen"]["deaths"]["threshold_mean_plus_2sd"] > 50,
   "the death dump screen no longer clears the cohort maximum of 50")

# the batch channel INSP has itself announced
hm = FRAME["data_harmonisation_exercise"]
ck(hm["stated_on_every_cohort_data_day"],
   "the Ituri/Tshopo reconciliation is not stated on every cohort data day")
ck(hm["first_day_stated"] == "2026-12-06", "the reconciliation did not start on 6 December")
ck(hm["unattributed_ituri_deaths"] == 493,
   "the count of Ituri deaths on the 'to be allocated' line is not 493")
ck(hm["may_still_be_revised"],
   "INSP no longer says the published Ituri/Tshopo figures may be revised")
ck(M.PARAMS["q_cases_mean"]["value"] > M.PARAMS["q_cases_mean"]["prev_vintage"]
   and M.PARAMS["q_deaths_mean"]["value"] > M.PARAMS["q_deaths_mean"]["prev_vintage"],
   "the batch weights did not rise although a reconciliation has been announced")
ck(M.PARAMS["H_deaths"]["value"][4] < M.PARAMS["H_deaths"]["prev_vintage"][4]
   and M.PARAMS["H_cases"]["value"][4] < M.PARAMS["H_cases"]["prev_vintage"][4],
   "the >+4 batch mass did not fall although a reconciliation has been announced")
for hname in ("H_cases", "H_deaths"):
    ck(abs(sum(M.PARAMS[hname]["value"]) - 1.0) < 1e-12, "%s does not sum to 1" % hname)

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
HWE = {"0": "2026-12-13", "+1": "2026-12-20", "+2": "2026-12-27", "+3": "2027-01-03",
       "+4": "2027-01-10"}
seen = set()
V = {}
for r in rows:
    ck(r["forecast_date"] == "2026-12-15", "forecast_date wrong")
    ck(r["anchor_date"] == "2026-12-12", "anchor_date wrong")
    ck(r["current_week_ending"] == "2026-12-13", "current_week_ending wrong")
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
    # median identity, approximate (quantiles do not add)
    lo = sum(V[(m, "late_report_fraction", "+%d" % k)]["median"] for k in range(1, 5))
    resid = lo + V[(m, "still_unreported_fraction", "+4")]["median"] - u["median"]
    ck(abs(resid) < 0.05, "median coherence residual too large for %s (%.3f)" % (m, resid))
    ck(resid <= 0.001, "median residual has the wrong sign for %s (%.3f)" % (m, resid))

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
# gammainc_lower(1, x) = 1 - exp(-x)
for x in (0.3, 1.0, 4.0):
    ck(abs(float(M.gammainc_lower(np.array([1.0]), np.array([x]))[0]) - (1 - math.exp(-x))) < 1e-10,
       "gammainc_lower(1, %s) wrong" % x)
# gammainc_lower(2, x) = 1 - (1+x) exp(-x)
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
       "ALL_as_prev does not reproduce the 2026-12-08 %s headline (%.3f vs %.3f)"
       % (m, ap[m]["unreported_this_week"], pub_prev))
    pub_prev4 = float(prev_rows[(m, "still_unreported_fraction", "+4")]["median"])
    ck(abs(ap[m]["still_unreported_+4"] - pub_prev4) < 0.004,
       "ALL_as_prev does not reproduce the 2026-12-08 %s still_+4" % m)

# calibration anchors quoted in the note
cal = DIAG["calibration"]
ck(abs(cal["case_marginal_delay_median_days"] - 8.46) < 0.05,
   "the case marginal delay median moved from 8.46 d")
ck(abs(cal["death_marginal_delay_median_days"] - 1.86) < 0.05,
   "the death marginal delay median moved from 1.86 d")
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

# =============================================================== report
print("checks run: %d" % N)
if FAIL:
    print("FAILURES (%d):" % len(FAIL))
    for f in FAIL:
        print("  -", f)
    raise SystemExit(1)
print("PASSED (0 failures)")
