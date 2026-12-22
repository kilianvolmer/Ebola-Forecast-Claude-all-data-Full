#!/usr/bin/env python3
"""Step-4 cross-deliverable arithmetic quoted in reasoning/2026-12-22_all-forecast-full.md.

Reads only the frame, the externals and the three diagnostic JSONs written by the other
scripts; computes nothing from the web and nothing by hand.
"""
import json, math, os
ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-22_all-forecast-full"
FR   = json.load(open(os.path.join(CODE, TAG + "_frame.json")))
SIM  = json.load(open(os.path.join(CODE, TAG + "_sim.json")))
UND  = json.load(open(os.path.join(CODE, TAG + "_underreporting.json")))
SPR  = json.load(open(os.path.join(CODE, TAG + "_spread.json")))
EXT  = json.load(open(os.path.join(CODE, TAG + "_externals.json")))

A_C, A_D = FR["anchor_cases"], FR["anchor_deaths"]
rC = UND["reporting_rate_quantiles"]["cases"][9]
rD = UND["reporting_rate_quantiles"]["deaths"][9]
TG = 15.3

out = {}

# ---- 1. Numbers <-> underreporting -------------------------------------------------
cum = {m: [SIM["numbers"]["%s|cumulative|+%d" % (m, k + 1)][9] for k in range(4)]
       for m in ("cases", "deaths")}
out["reported_cumulative_cfr"] = {
    "anchor": round(A_D / A_C, 4),
    "by_horizon": [round(cum["deaths"][k] / cum["cases"][k], 4) for k in range(4)]}
out["implied_true_cumulative_stable_ascertainment"] = {
    "anchor": {"cases": round(A_C / rC), "deaths": round(A_D / rD),
               "cfr": round((A_D / rD) / (A_C / rC), 4)},
    "plus4": {"cases": round(cum["cases"][3] / rC), "deaths": round(cum["deaths"][3] / rD),
              "cfr": round((cum["deaths"][3] / rD) / (cum["cases"][3] / rC), 4)}}

# the CURRENT-week ascertainment gap implied by the forecast's reported death:case
rep_ratio = SIM["medians"]["reported_death_case"]
cfr_true = UND["posterior"]["cfr_true_median"]
g_wk = SIM["growth"]["g_central_log_wk"]
lag_wk = 12.0 / 7.0                       # central death lag, the midpoint of the 8-16 d grid
lag_adj = math.exp(-g_wk * lag_wk)        # deaths(t)/cases(t) = CFR * cases(t-lag)/cases(t)
out["current_week_ascertainment_gap"] = {
    "forecast_reported_death_case_plus1": round(rep_ratio[0], 4),
    "cfr_true_median": round(cfr_true, 4),
    "lag_adjustment": round(lag_adj, 4),
    "implied_current_rD_over_rC": round(rep_ratio[0] / (cfr_true * lag_adj), 4),
    "cumulative_rD_over_rC": round(rD / rC, 4)}

# ---- 2. implied TRUE weekly incidence, as a cross-check on 3.4 ----------------------
wk_c = SIM["medians"]["cases_weekly_equiv"]
wk_d = SIM["medians"]["deaths_weekly_equiv"]
out["implied_true_weekly"] = {
    "reported_weekly_cases_plus1": round(wk_c[0], 1),
    "true_weekly_cases_plus1": round(wk_c[0] / rC),
    "reported_weekly_deaths_plus1": round(wk_d[0], 1),
    "true_weekly_deaths_plus1": round(wk_d[0] / rD),
    "cfr_true_x_true_cases": round(cfr_true * wk_c[0] / rC),
    "note": "in a steady state the reported weekly flow equals true x reporting rate whatever "
            "the delay distribution, so 3.1 and 3.4 pin a true weekly incidence directly"}

# ---- 3. Late reporting <-> underreporting ------------------------------------------
out["cohort_bridge"] = {
    m: {"reporting_rate_median": round(UND["reporting_rate_quantiles"][m][9], 3),
        "still_unreported_median": [round(x, 3) for x in UND["late_medians"][m]["still"]],
        "share_of_TRUE_cohort_reported_by_k":
            [round(UND["reporting_rate_quantiles"][m][9] * (1 - UND["late_medians"][m]["still"][k]), 3)
             for k in range(4)],
        "share_of_the_eventual_total_in_by_+4":
            round(1 - UND["late_medians"][m]["still"][3], 3)}
    for m in ("cases", "deaths")}

# ---- 4. Late reporting <-> numbers --------------------------------------------------
# How much of the +1 window's reported cases is backfill of the 2026-12-14..12-20 cohort?
# The cohort's eventually-reported total is (true cohort x r); its share arriving in the week
# ending 2026-12-27 is late_report_+1.  Under the steady-state identity above, the cohort's
# eventual reported total equals one week of reported flow.
lr1_c = UND["late_medians"]["cases"]["late"][0]
lr1_d = UND["deaths"] if False else UND["late_medians"]["deaths"]["late"][0]
out["backfill_share_of_plus1"] = {
    "weekly_reported_flow_cases": round(wk_c[0], 1),
    "cohort_backfill_arriving_in_week_ending_2026-12-27_cases": round(wk_c[0] * lr1_c),
    "as_share_of_the_+1_window_cases": round(wk_c[0] * lr1_c / (SIM["numbers"]["cases|new|+1"][9]), 3),
    "weekly_reported_flow_deaths": round(wk_d[0], 1),
    "cohort_backfill_arriving_in_week_ending_2026-12-27_deaths": round(wk_d[0] * lr1_d),
    "as_share_of_the_+1_window_deaths": round(wk_d[0] * lr1_d / (SIM["numbers"]["deaths|new|+1"][9]), 3)}

# ---- 5. Spillover <-> the rest ------------------------------------------------------
out["spillover_links"] = {
    "anchor_week_cases_used": SPR["base"]["anchor_week_cases"],
    "frame_anchor_week_cases": FR["weeks"][-1]["cases"],
    "province_split_source": "identical blended split used for rho_bar and for border pressure",
    "numbers_rho_mix": SIM["ratio"]["rho_mix_implied"],
    "externals_rho_mix": EXT["mix_implied_death_case_ratio"],
    "share_of_kappa": SPR["allocation"]["share_of_kappa"],
    "kappa_per_week": SPR["base"]["kappa"],
    "expected_imports_by_+4": round(SPR["base"]["kappa"] * SPR["base"]["hazard_weeks_by_horizon"][3], 4),
}

# ---- 6. interval widening --------------------------------------------------------
out["interval_widths"] = SIM["width90_over_median"]
out["window_exposure_days"] = {"cases": FR["exposure_windows_cases"],
                               "deaths": FR["exposure_windows_deaths"]}

json.dump(out, open(os.path.join(CODE, TAG + "_coherence.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
