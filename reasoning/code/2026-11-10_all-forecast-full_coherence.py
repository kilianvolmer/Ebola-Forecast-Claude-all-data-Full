#!/usr/bin/env python3
"""
2026-11-10 combined forecast -- the Step-4 reconciliation arithmetic, computed
from the five written CSVs and the model JSONs, so every cross-deliverable claim
in the write-up has a number behind it.

Writes reasoning/code/2026-11-10_all-forecast-full_coherence.json
"""
import csv, json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
C    = f"{ROOT}/reasoning/code"
FD   = "2026-11-10"
draws = json.load(open(f"{C}/2026-11-10_all-forecast-full_draws.json"))
und   = json.load(open(f"{C}/2026-11-10_all-forecast-full_underreporting.json"))
spr   = json.load(open(f"{C}/2026-11-10_all-forecast-full_spread.json"))
fit   = json.load(open(f"{C}/2026-11-10_all-forecast-full_fit.json"))
F = draws["frame"]
HOR = ["+1", "+2", "+3", "+4"]
out = {"frame": F}


def read(sub):
    return list(csv.DictReader(open(f"{ROOT}/forecasts/all/{sub}/{FD}_full.csv")))


num = {(r["metric"], r["type"], r["horizon"]): r for r in read("numbers")}
tp  = {(r["metric"], r["event"], r["horizon"]): float(r["probability"]) for r in read("turning_points")}
spd = {(r["neighbour_country"], r["event"], r["horizon"]): float(r["probability"]) for r in read("spread")}
ur  = {(r["metric"], r["quantity"]): [float(r[q]) for q in
       ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
        "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]] for r in read("underreporting")}
lr  = {(r["metric"], r["quantity"], r["horizon"]): [float(r[q]) for q in
       ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
        "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]] for r in read("future_underreporting")}

# ---------------------------------------------------------------------------
# 1. Numbers <-> turning points: same draws, same W_now, same exposure.
# ---------------------------------------------------------------------------
lvl = draws["level"]
A = {"cases": F["anchor_cases"], "deaths": F["anchor_deaths"]}
sec1 = {"W_now_cases_per_week": lvl["W_now_cases"], "W_now_deaths_per_week": lvl["W_now_deaths"],
        "observed_week_to_anchor_cases": fit["weekly_cases"][-1][1],
        "observed_week_to_anchor_deaths": fit["weekly_deaths"][-1][1],
        "regime_centre_cases_pct_wk": 100 * draws["growth"]["gC_bma_per_week"],
        "per_horizon": []}
for k, h in enumerate(HOR):
    row = {"horizon": h}
    for m in ("cases", "deaths"):
        expo = draws["level"]["exposure_" + m][k]
        med = int(num[(m, "new", h)]["median"])
        row[m + "_median_new"] = med
        row[m + "_median_weekly_equivalent"] = med * 7.0 / expo
        row[m + "_median_rate_vs_Wnow"] = (med * 7.0 / expo) / (lvl["W_now_" + m])
        row[m + "_P_above_Wnow"] = draws["turning_points"][m][str(k)]["P_above_Wnow"]
        row[m + "_band_b"] = draws["turning_points"][m][str(k)]["band_b"]
        row[m + "_mu"] = draws["turning_points"][m][str(k)]["mu"]
        row[m + "_continued"] = tp[(m, "continued_trend", h)]
        row[m + "_any"] = tp[(m, "any_substantial_change", h)]
    sec1["per_horizon"].append(row)
out["numbers_vs_turning_points"] = sec1

# ---------------------------------------------------------------------------
# 2. Numbers <-> underreporting: ascertainment is assumed STABLE, so the
#    reported death:case relationship must stay consistent with the DIFFERENT
#    reporting rates of the two metrics.
# ---------------------------------------------------------------------------
rC = ur[("cases", "reporting_rate")][9]
rD = ur[("deaths", "reporting_rate")][9]
sec2 = {"reporting_rate_cases_median": rC, "reporting_rate_deaths_median": rD,
        "ascertainment_drift_mean_per_day": draws["params"]["ASCERT_DRIFT_MEAN_DAY"],
        "ascertainment_drift_sd_per_day": draws["params"]["ASCERT_DRIFT_SD_DAY"],
        "per_horizon": []}
for k, h in enumerate(HOR):
    nc = int(num[("cases", "new", h)]["median"]); nd = int(num[("deaths", "new", h)]["median"])
    cc = int(num[("cases", "cumulative", h)]["median"]); cd = int(num[("deaths", "cumulative", h)]["median"])
    sec2["per_horizon"].append({
        "horizon": h, "reported_new_dc_ratio": nd / nc,
        "reported_cumulative_cfr": cd / cc,
        "implied_true_new_cfr": (nd / rD) / (nc / rC),
        "implied_true_cumulative_cfr": (cd / rD) / (cc / rC)})
sec2["anchor_reported_cumulative_cfr"] = A["deaths"] / A["cases"]
sec2["anchor_implied_true_cfr"] = (A["deaths"] / rD) / (A["cases"] / rC)
sec2["observed_weekly_dc_ratio_last5"] = [v for _, v in fit["weekly_dc_ratio"][-5:]]
sec2["dc_ratio_longrun_geomean"] = fit["dc_ratio_longrun_geomean"]
out["numbers_vs_underreporting"] = sec2

# ---------------------------------------------------------------------------
# 3. Late reporting <-> underreporting: they PARTITION the missing reports.
#    share of the cohort's TRUE events reported by +k = rr x (1 - still_+k)
# ---------------------------------------------------------------------------
sec3 = {}
for m in ("cases", "deaths"):
    rr = ur[(m, "reporting_rate")][9]
    u0 = lr[(m, "unreported_this_week", "0")][9]
    sec3[m] = {
        "reporting_rate_median": rr,
        "unreported_this_week_median": u0,
        "share_of_true_cohort_reported_at_week_end": rr * (1 - u0),
        "share_of_true_cohort_reported_by_plus_k":
            [rr * (1 - lr[(m, "still_unreported_fraction", h)][9]) for h in HOR],
        "never_reported_share_of_true_cohort": 1 - rr,
        "still_pending_share_of_true_cohort_at_plus4":
            rr * lr[(m, "still_unreported_fraction", "+4")][9],
        "partition_check_sums_to_one":
            (1 - rr) + rr * (1 - lr[(m, "still_unreported_fraction", "+4")][9])
            + rr * lr[(m, "still_unreported_fraction", "+4")][9],
    }
out["late_reporting_vs_underreporting"] = sec3

# ---------------------------------------------------------------------------
# 4. Late reporting <-> numbers: what the delay distribution implies for the
#    counts REPORTED inside each horizon window, in a stationary-delay regime.
#    In steady state the weekly reported count equals the weekly eventually
#    reported cohort, so the delay distribution does not shift the LEVEL; it is
#    the DEPARTURES from stationarity (strike suppression, backlog release) that
#    the Numbers model prices, and they are listed here.
# ---------------------------------------------------------------------------
sec4 = {"mean_weekly_reporting_multiplier": draws["diag"]["mean_weekly_mult"],
        "P_dip_suppression": draws["params"]["P_DIP_SUPPRESSION"],
        "dip_supp_mean": draws["params"]["DIP_SUPP_MEAN"],
        "dip_level_share": draws["params"]["DIP_LEVEL_SHARE"],
        "P_dip_persist_w1": draws["params"]["P_DIP_PERSIST_W1"],
        "dip_catchup_share": draws["params"]["DIP_CATCHUP"],
        "P_strike_new_later": draws["params"]["P_STRIKE_NEW_LATER"],
        "strike_loss_mean": draws["params"]["STRIKE_LOSS_MEAN"],
        "strike_catchup_share": draws["params"]["STRIKE_CATCHUP"],
        "P_backlog": draws["params"]["P_BACKLOG"],
        "backlog_mean": draws["params"]["BACKLOG_MEAN"],
        "median_mean_delay_days": {m: und["late_reporting"][m]["median_mean_delay_days"]
                                   for m in ("cases", "deaths")},
        "late_report_fraction_medians": {m: [lr[(m, "late_report_fraction", h)][9] for h in HOR]
                                         for m in ("cases", "deaths")}}
# Two publication gaps, both released as longer intervals rather than as
# surges, so neither is a dip in events:
#   * 2026-10-07/08 carry rows with BLANK values; the 10-09 row cleared them as
#     a 3-day increment of 186 cases and 110 deaths (62.0 and 36.7 per day, in
#     line with 10-06's 63 cases and 10-10's 64);
#   * 2026-11-02 carries NO ROW AT ALL; the 11-03 row is therefore a 2-day
#     increment of 136 cases and 72 deaths (68.0 and 36.0 per day, in line with
#     11-01's 65 cases and 11-04's 73).  INSP's own SitRep N(173) for 3 November
#     reports 62 new confirmed cases and 34 confirmed deaths on that day alone,
#     which implies 74 cases and 38 deaths for 2 November -- recorded here as a
#     cross-check only; the forecast uses the in-repo series and treats
#     11-01 -> 11-03 as a single 2-day exposure interval.
sec4["null_row_release_2026_10_09"] = {"days": 3, "cases": 186, "deaths": 110,
                                       "per_day_cases": 62.0, "per_day_deaths": 36.7}
sec4["missing_row_release_2026_11_03"] = {"days": 2, "cases": 136, "deaths": 72,
                                          "per_day_cases": 68.0, "per_day_deaths": 36.0,
                                          "sitrep_implied_2026_11_02_cases": 74,
                                          "sitrep_implied_2026_11_02_deaths": 38}
# The anchor week's own fall, which IS the object the dip model prices.
sec4["anchor_week_fall"] = {
    "cases_prev_week": 503, "cases_anchor_week": 453, "cases_pct": -9.94,
    "deaths_prev_week": 262, "deaths_anchor_week": 220, "deaths_pct": -16.03,
    # INSP daily laboratory line, data/spread-summaries/spread_summary.json.
    # Anchor week = the six reported days 1,3,4,5,6,7 Nov (no SitRep for 2 Nov):
    #   samples 464+441+526+454+456+423 = 2764 -> 460.7/day; positives
    #   65+62+73+62+76+41 = 379 -> pooled positivity 13.71%.
    # Previous week = 25-31 Oct: samples 479+383+474+488+430+439+421 = 3114 ->
    #   444.9/day; positives 96+81+52+78+77+63+53 = 500 -> 16.06%.
    "samples_per_day_anchor_week": 460.7, "samples_per_day_prev_week": 444.9,
    "positivity_anchor_week": 0.1371, "positivity_prev_week": 0.1606,
    "contact_followup_31oct": 0.866, "contact_followup_6nov": 0.754,
    "contact_followup_7nov_ecdc": 0.698}
out["late_reporting_vs_numbers"] = sec4

# ---------------------------------------------------------------------------
# 5. Spillover <-> the rest: the border pressure entering each neighbour's
#    hazard is a fixed share of the SAME weekly case count the Numbers model
#    starts from, so a rising DRC trajectory raises the neighbour hazards.
# ---------------------------------------------------------------------------
wk0 = spr["weekly_cases_anchor"]
sec5 = {"weekly_cases_used_by_spread": wk0,
        "numbers_median_weekly_cases_by_horizon":
            [int(num[("cases", "new", h)]["median"]) * 7.0 / draws["level"]["exposure_cases"][k]
             for k, h in enumerate(HOR)],
        "kappa_weekly_any": spr["kappa_weekly_any"],
        "border_pressure_mean": dict(zip(spr["neighbours"], spr["pressure_mean"])),
        "lambda_weekly_mean": dict(zip(spr["neighbours"], spr["lambda_weekly_mean"])),
        "implied_hazard_scaling_if_cases_follow_numbers_median":
            [(int(num[("cases", "new", h)]["median"]) * 7.0
              / draws["level"]["exposure_cases"][k] / wk0) ** spr["params"]["ALPHA_PRESSURE"]
             for k, h in enumerate(HOR)],
        "ANY_imported": [spd[("ANY_NEIGHBOUR", "imported_case", h)] for h in HOR],
        "ANY_local": [spd[("ANY_NEIGHBOUR", "local_transmission", h)] for h in HOR],
        "ANY_bounds_max": [max(spd[(n, "imported_case", h)] for n in spr["neighbours"])
                           for h in HOR],
        "ANY_bounds_sum": [min(1.0, sum(spd[(n, "imported_case", h)] for n in spr["neighbours"]))
                           for h in HOR]}
out["spillover_vs_rest"] = sec5

json.dump(out, open(f"{C}/2026-11-10_all-forecast-full_coherence.json", "w"), indent=1)

print("=== 1. Numbers <-> turning points ===")
print(f"  W_now cases {sec1['W_now_cases_per_week']:.1f}/wk (observed week to anchor "
      f"{sec1['observed_week_to_anchor_cases']}), deaths {sec1['W_now_deaths_per_week']:.1f}/wk "
      f"(observed {sec1['observed_week_to_anchor_deaths']})")
print(f"  regime centre for cases {sec1['regime_centre_cases_pct_wk']:+.2f} %/wk")
for r in sec1["per_horizon"]:
    print(f"   {r['horizon']}  cases med {r['cases_median_new']:>4} "
          f"(= {r['cases_median_weekly_equivalent']:.0f}/wk, x{r['cases_median_rate_vs_Wnow']:.3f} W_now, "
          f"P>W_now {r['cases_P_above_Wnow']:.2f}, cont {r['cases_continued']:.2f}) | "
          f"deaths med {r['deaths_median_new']:>4} (= {r['deaths_median_weekly_equivalent']:.0f}/wk, "
          f"x{r['deaths_median_rate_vs_Wnow']:.3f}, P>W_now {r['deaths_P_above_Wnow']:.2f}, "
          f"cont {r['deaths_continued']:.2f})")

print("\n=== 2. Numbers <-> underreporting (ascertainment assumed stable) ===")
print(f"  reporting rates: cases {rC:.3f}, deaths {rD:.3f}  -> deaths are reported "
      f"{rD/rC:.2f}x as completely as cases")
print(f"  anchor reported cumulative CFR {sec2['anchor_reported_cumulative_cfr']:.3f}"
      f"  -> implied TRUE cumulative CFR {sec2['anchor_implied_true_cfr']:.3f}")
for r in sec2["per_horizon"]:
    print(f"   {r['horizon']}  reported new d:c {r['reported_new_dc_ratio']:.3f} | "
          f"reported cum CFR {r['reported_cumulative_cfr']:.3f} | "
          f"implied TRUE cum CFR {r['implied_true_cumulative_cfr']:.3f}")
print(f"  observed weekly d:c, last 5 anchor-aligned weeks {sec2['observed_weekly_dc_ratio_last5']}"
      f" (13-week geomean {sec2['dc_ratio_longrun_geomean']:.4f})")

print("\n=== 3. Late reporting <-> underreporting (they partition the missing reports) ===")
for m in ("cases", "deaths"):
    s = sec3[m]
    print(f"  {m}: never reported {s['never_reported_share_of_true_cohort']:.3f} of the cohort; "
          f"reported by week end {s['share_of_true_cohort_reported_at_week_end']:.3f}; "
          f"by +1..+4 " + " ".join(f"{v:.3f}" for v in s["share_of_true_cohort_reported_by_plus_k"])
          + f"; still pending at +4 {s['still_pending_share_of_true_cohort_at_plus4']:.3f} "
          f"(partition sums to {s['partition_check_sums_to_one']:.6f})")

print("\n=== 4. Late reporting <-> numbers ===")
print(f"  mean weekly reporting multiplier priced into the Numbers windows: "
      + " ".join(f"{v:.4f}" for v in sec4["mean_weekly_reporting_multiplier"]))
print(f"  median mean delay: cases {sec4['median_mean_delay_days']['cases']:.2f} d, "
      f"deaths {sec4['median_mean_delay_days']['deaths']:.2f} d")
print(f"  publication gaps are released as LONGER INTERVALS, not surges: 2026-10-07/08 "
      f"cleared on 10-09 as a 3-day increment of 186 cases / 110 deaths (62.0 and 36.7 per "
      f"day) and the missing 2026-11-02 row cleared on 11-03 as a 2-day increment of 136 "
      f"cases / 72 deaths (68.0 and 36.0 per day) -- both in line with the surrounding days")
aw = sec4["anchor_week_fall"]
print(f"  the ANCHOR-WEEK FALL is a different object and is what the dip model prices: "
      f"cases {aw['cases_prev_week']} -> {aw['cases_anchor_week']} ({aw['cases_pct']:+.1f}%), "
      f"deaths {aw['deaths_prev_week']} -> {aw['deaths_anchor_week']} ({aw['deaths_pct']:+.1f}%), "
      f"with samples/day {aw['samples_per_day_prev_week']:.1f} -> "
      f"{aw['samples_per_day_anchor_week']:.1f} at positivity "
      f"{aw['positivity_prev_week']:.3f} -> {aw['positivity_anchor_week']:.3f} and contact "
      f"follow-up {aw['contact_followup_31oct']:.3f} -> {aw['contact_followup_7nov_ecdc']:.3f}")
print(f"  priced as: P(dip) {sec4['P_dip_suppression']}, loss {sec4['dip_supp_mean']:.3f} "
      f"(level share {sec4['dip_level_share']}), persisting into +1 with probability "
      f"{sec4['P_dip_persist_w1']}, {sec4['dip_catchup_share']:.0%} of the suppressed "
      f"notifications recovered when it ends")

print("\n=== 5. Spillover <-> the rest ===")
print(f"  spread uses the anchor week's {wk0} confirmed cases; the Numbers medians imply "
      + " ".join(f"{v:.0f}" for v in sec5["numbers_median_weekly_cases_by_horizon"])
      + " over +1..+4,")
print(f"  i.e. the border pressure term would scale by "
      + " ".join(f"x{v:.3f}" for v in sec5["implied_hazard_scaling_if_cases_follow_numbers_median"])
      + f" (alpha = {spr['params']['ALPHA_PRESSURE']})")
print(f"  ANY imported {sec5['ANY_imported']} within bounds max {sec5['ANY_bounds_max']} "
      f"and sum {sec5['ANY_bounds_sum']}")
print("\nwrote", f"{C}/2026-11-10_all-forecast-full_coherence.json")
