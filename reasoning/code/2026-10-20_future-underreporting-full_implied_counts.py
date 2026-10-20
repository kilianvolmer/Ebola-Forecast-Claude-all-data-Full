#!/usr/bin/env python3
"""
Implied late case / death counts for the week-42 cohort.  CONTEXT ONLY - the
deliverable is fractions, and none of the CSV values depends on anything here.

The volume ANNOUNCED in a reporting week draws on several occurrence weeks.  With
a weekly cohort C growing at log rate rho per week and the conditional weekly
delay PMF f_j from the model,

    announced_W = C_W * sum_j f_j * exp(-rho * j)      =>   C_W = announced_W / S

with the >+4 mass placed at 5.5 weeks.  The deflator S is sensitive to rho, so
three values of rho are shown.  Unlike every previous vintage, the announced
volume needs NO 7-day-equivalent scaling: the cohort report week is complete.
"""
import json
import os

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-20_future-underreporting-full"
OUT = os.path.join(CODE, f"{TAG}_implied_counts.json")

frame = json.load(open(os.path.join(CODE, f"{TAG}_frame.json")))
diag = json.load(open(os.path.join(CODE, f"{TAG}_diagnostics.json")))

announced = frame["cohort_week_total"]                      # 486 cases / 221 deaths, 7 of 7 days
pmf = diag["conditional_weekly_delay_pmf_median"]
lags = [0.0, 1.0, 2.0, 3.0, 4.0, 5.5]

import math

weekly = frame["weekly_totals_from_series"]
suns = sorted(weekly)
rho_report = {m: round(math.log(weekly[suns[-1]][m] / weekly[suns[-2]][m]), 4)
              for m in ("cases", "deaths")}
rho_model = round(7 * diag["params"]["occurrence_tilt_r_mean"]["value"], 4)

out = {"announced_cohort_week": announced,
       "announced_needs_no_scaling": frame["contract"]["cohort_week_fully_observed"],
       "weekly_report_date_totals": weekly,
       "rho_candidates": {"model_tilt_per_week": rho_model,
                          "report_date_week_on_week": rho_report,
                          "flat": 0.0},
       "scenarios": {}}

for label, rho in [("model_tilt", {m: rho_model for m in ("cases", "deaths")}),
                   ("report_date_growth", rho_report),
                   ("flat", {m: 0.0 for m in ("cases", "deaths")})]:
    row = {}
    for m in ("cases", "deaths"):
        f = [pmf[m]["lag0"], pmf[m]["+1"], pmf[m]["+2"], pmf[m]["+3"], pmf[m]["+4"], pmf[m][">+4"]]
        tot = sum(f)
        f = [x / tot for x in f]                       # medians do not sum to 1 exactly
        S = sum(fi * math.exp(-rho[m] * j) for fi, j in zip(f, lags))
        C = announced[m] / S
        row[m] = {"rho_per_week": rho[m], "deflator_S": round(S, 4),
                  "implied_cohort": round(C, 1),
                  "on_time": round(C * f[0], 1),
                  "late_+1": round(C * f[1], 1), "late_+2": round(C * f[2], 1),
                  "late_+3": round(C * f[3], 1), "late_+4": round(C * f[4], 1),
                  "after_+4": round(C * f[5], 1),
                  "late_total_+1_to_+4": round(C * sum(f[1:5]), 1)}
    out["scenarios"][label] = row

# two cross-checks against directly measured quantities in the frame
bq = frame["burial_queue"]
cd = frame["case_side_deferral"]
central = out["scenarios"]["model_tilt"]
out["cross_checks"] = {
    "burial_queue_at_cut_expected_confirmed_deaths": bq["expected_confirmed_deaths_in_queue_at_cut"],
    "share_of_model_late_deaths_plus1_to_plus4":
        round(bq["expected_confirmed_deaths_in_queue_at_cut"]
              / central["deaths"]["late_total_+1_to_+4"], 3),
    "uninvestigated_suspect_deferral_expected_confirmations":
        cd["expected_confirmations_deferred"],
    "share_of_model_late_cases_plus1_to_plus4":
        round(cd["expected_confirmations_deferred"]
              / central["cases"]["late_total_+1_to_+4"], 3),
    "model_on_time_deaths_vs_announced":
        round(central["deaths"]["on_time"] / announced["deaths"], 3),
}

json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(out, indent=1))
print("wrote", OUT)
