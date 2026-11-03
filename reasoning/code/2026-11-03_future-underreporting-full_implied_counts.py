#!/usr/bin/env python3
"""Implied late case/death counts for the 2026-W44 cohort - CONTEXT ONLY.

The deliverable is fractions; nothing in the CSV depends on anything here.

The volume ANNOUNCED in a reporting week draws on several occurrence weeks, so
with a weekly cohort C growing at log rate rho per week and the conditional
weekly delay PMF f_j (the >+4 mass placed at 5.5 weeks),

    announced_W = C_W * sum_j f_j * exp(-rho * j)   =>   C_W = announced_W / S

The cohort REPORT week is six of seven days, so the announced volume is first
scaled to a 7-day equivalent.  The completion rule is the TWO-WEEK Mon-Sat
share, which is the rule the 2026-10-27 vintage adopted and which has now been
tested once: it predicted 511.7 cases and 294.8 deaths for the complete W43
against the realised 508 and 285 (-0.7% and +3.4%).
"""
import json
import math
import os

CODE = os.path.dirname(os.path.abspath(__file__))
TAG = "2026-11-03_future-underreporting-full"
frame = json.load(open(os.path.join(CODE, f"{TAG}_frame.json")))
diag = json.load(open(os.path.join(CODE, f"{TAG}_diagnostics.json")))

obs = frame["cohort_week_partial_from_series"]
wk = frame["weekly_totals_from_series"]
prev_mon_sat = frame["previous_week_mon_sat_from_series"]

# realised Mon-Sat shares of the complete week
shares = {
    "W42": {"cases": 389 / wk["2026-10-18"]["cases"], "deaths": 180 / wk["2026-10-18"]["deaths"]},
    "W43": {"cases": prev_mon_sat["cases"] / wk["2026-10-25"]["cases"],
            "deaths": prev_mon_sat["deaths"] / wk["2026-10-25"]["deaths"]},
}
two_week = {
    "cases": (389 + prev_mon_sat["cases"]) / (wk["2026-10-18"]["cases"] + wk["2026-10-25"]["cases"]),
    "deaths": (180 + prev_mon_sat["deaths"]) / (wk["2026-10-18"]["deaths"] + wk["2026-10-25"]["deaths"]),
}
six_week = {"cases": 0.8552, "deaths": 0.8463}   # the rule the 10-13 vintage used; kept for contrast

rules = {"two_week_share_central": two_week,
         "six_week_share": six_week,
         "flat_sunday_7_over_6": {"cases": 6 / 7, "deaths": 6 / 7}}
announced = {r: {m: round(obs[m] / s[m], 1) for m in ("cases", "deaths")} for r, s in rules.items()}

pmf = diag["conditional_weekly_delay_pmf_median"]
F = {m: [pmf[m]["lag0"], pmf[m]["+1"], pmf[m]["+2"], pmf[m]["+3"], pmf[m]["+4"], pmf[m][">+4"]]
     for m in ("cases", "deaths")}
LAGS = [0, 1, 2, 3, 4, 5.5]

RHO = {
    "model_tilt_central": {"cases": -0.005 * 7, "deaths": -0.005 * 7},
    "mon_sat_week_on_week": {
        "cases": math.log(obs["cases"] / prev_mon_sat["cases"]),
        "deaths": math.log(obs["deaths"] / prev_mon_sat["deaths"])},
    "flat": {"cases": 0.0, "deaths": 0.0},
}

out = {"realised_mon_sat_shares": shares, "two_week_share": two_week,
       "announced_7day_equivalent": announced,
       "prev_vintage_W43_projection_test": {
           "predicted_cases": 511.7, "realised_cases": wk["2026-10-25"]["cases"],
           "predicted_deaths": 294.8, "realised_deaths": wk["2026-10-25"]["deaths"],
           "case_error_pct": round(100 * (511.7 / wk["2026-10-25"]["cases"] - 1), 1),
           "death_error_pct": round(100 * (294.8 / wk["2026-10-25"]["deaths"] - 1), 1)},
       "delay_pmf_used": F, "scenarios": {}}

for rname, rho in RHO.items():
    row = {}
    for m in ("cases", "deaths"):
        S = sum(f * math.exp(-rho[m] * j) for f, j in zip(F[m], LAGS))
        C = announced["two_week_share_central"][m] / S
        row[m] = {"rho_per_week": round(rho[m], 4), "S": round(S, 4), "cohort": round(C, 1),
                  "on_time": round(C * F[m][0], 1),
                  "late_plus1": round(C * F[m][1], 1), "late_plus2": round(C * F[m][2], 1),
                  "late_plus3": round(C * F[m][3], 1), "late_plus4": round(C * F[m][4], 1),
                  "after_plus4": round(C * F[m][5], 1)}
        row[m]["late_total_plus1_to_plus4"] = round(
            sum(row[m][f"late_plus{k}"] for k in range(1, 5)), 1)
    out["scenarios"][rname] = row

central = out["scenarios"]["model_tilt_central"]
bq = frame["burial_queue"]
csd = frame["case_side_deferral"]
out["cross_checks"] = {
    "expected_confirmed_deaths_in_burial_queue_at_cut": bq["expected_confirmed_deaths_in_queue_at_cut"],
    "as_share_of_expected_late_deaths_plus1_to_plus4": round(
        bq["expected_confirmed_deaths_in_queue_at_cut"] / central["deaths"]["late_total_plus1_to_plus4"], 4),
    "expected_deferred_confirmations_observed_days": csd["expected_deferred_confirmations_those_days"],
    "scaled_to_six_days": round(csd["expected_deferred_confirmations_those_days"] * 6 / 3, 1),
    "as_share_of_expected_late_cases_plus1_to_plus4": round(
        csd["expected_deferred_confirmations_those_days"] * 2 / central["cases"]["late_total_plus1_to_plus4"], 4),
    "ituri_harmonisation_added_deaths": frame["harmonisation"]["added_deaths"],
    "harmonisation_as_multiple_of_one_week_after_plus4_deaths": round(
        frame["harmonisation"]["added_deaths"] / central["deaths"]["after_plus4"], 1),
    "note": ("the harmonisation is cumulative over months of the epidemic, so the multiple is a "
             "rough indication of how many weeks of >+4 death backfill one such exercise "
             "represents, not a per-week rate"),
}
json.dump(out, open(os.path.join(CODE, f"{TAG}_implied_counts.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
