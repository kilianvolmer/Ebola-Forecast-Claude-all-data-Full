#!/usr/bin/env python3
"""
Implied late case / death counts for the week-41 cohort - CONTEXT ONLY.
The deliverable is fractions; nothing here feeds the CSV.

The volume ANNOUNCED in a reporting week draws on several occurrence weeks, so
with a weekly cohort C growing at log rate rho per week and the conditional
weekly delay PMF f_j (the >+4 mass placed at 5.5 weeks),

    announced_W = C_W * sum_j f_j * exp(-rho * j)   =>   C_W = announced_W / S

The deflator S is very sensitive to rho, so three values are shown.  The CSV
fractions do not depend on rho at all.
"""
import json
import math
import os

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-13_future-underreporting-full"
OUT = os.path.join(CODE, f"{TAG}_implied_counts.json")

frame = json.load(open(os.path.join(CODE, f"{TAG}_frame.json")))
diag = json.load(open(os.path.join(CODE, f"{TAG}_diagnostics.json")))

trunc = frame["right_truncation"]
announced = {"cases": trunc["seven_day_equivalent_cases"],
             "deaths": trunc["seven_day_equivalent_deaths"]}
prev = {"cases": trunc["prev_week_cases"], "deaths": trunc["prev_week_deaths"]}

pmf = diag["conditional_weekly_delay_pmf_median"]
LAGS = {"lag0": 0.0, "+1": 1.0, "+2": 2.0, "+3": 3.0, "+4": 4.0, ">+4": 5.5}

r_day = diag["params"]["occurrence_tilt_r_mean"]["value"]
RHOS = {
    "model_tilt": {m: r_day * 7 for m in announced},
    "report_date_growth": {m: math.log(announced[m] / prev[m]) for m in announced},
    "flat": {m: 0.0 for m in announced},
}

rows = {}
for name, rho in RHOS.items():
    rows[name] = {}
    for m in ("cases", "deaths"):
        f = pmf[m]
        S = sum(f[k] * math.exp(-rho[m] * LAGS[k]) for k in LAGS)
        C = announced[m] / S
        rows[name][m] = {
            "rho_per_week": round(rho[m], 4),
            "deflator_S": round(S, 4),
            "cohort": round(C, 1),
            "on_time": round(C * f["lag0"], 1),
            "late_+1": round(C * f["+1"], 1),
            "late_+2": round(C * f["+2"], 1),
            "late_+3": round(C * f["+3"], 1),
            "late_+4": round(C * f["+4"], 1),
            "after_+4": round(C * f[">+4"], 1),
            "late_total_+1_to_+4": round(C * (f["+1"] + f["+2"] + f["+3"] + f["+4"]), 1),
        }

out = {"tag": TAG, "note": "context only; the CSV deliverable is fractions",
       "observed_cohort_week_mon_sat": {
           "cases": frame["observed_cohort_volume"]["cases"],
           "deaths": frame["observed_cohort_volume"]["deaths"]},
       "seven_day_equivalent_announced": announced,
       "previous_full_week": prev,
       "conditional_weekly_delay_pmf_median": pmf,
       "scenarios": rows}
json.dump(out, open(OUT, "w"), indent=1)
print("wrote", OUT)
print(json.dumps(out, indent=1))
