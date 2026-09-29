#!/usr/bin/env python3
"""
Context arithmetic for the 2026-09-29 DRC backfill nowcast (the deliverable is
fractions; these counts are illustrative only).

1. 7-day-equivalent announced volume of the cohort week, from the observed
   Mon-Sat totals and the mean Sunday share of the five full weeks ending
   2026-08-16 .. 2026-09-20.
2. The implied size of the EVENTUALLY-REPORTED week-39 cohort, obtained by
   deconvolving the announced volume with the estimated weekly delay PMF under a
   constant weekly growth rate:
        announced_W = sum_j  C_{W-j} f_j = C_W * sum_j f_j e^{-rho j}
   so   C_W = announced_W / sum_j f_j e^{-rho j}.
3. The implied on-time and late counts per horizon.
4. Sensitivity of the headline to the cut convention (cut_0 = 5 vs 6 days after
   the cohort Monday).
"""
import json
import math
import os

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
TAG = "2026-09-29_future-underreporting-full"
FRAME = os.path.join(ROOT, "reasoning", "code", TAG + "_frame.json")
DIAG = os.path.join(ROOT, "reasoning", "code", TAG + "_diagnostics.json")
OUT = os.path.join(ROOT, "reasoning", "code", TAG + "_implied_counts.json")

frame = json.load(open(FRAME))
diag = json.load(open(DIAG))

obs = frame["cohort_week_observed"]
prev = None
for w in frame["weekly_reported"]:
    if w["week_ending"] == "2026-09-20":
        prev = w
assert prev is not None

res = {"note": "Counts are context only; the deliverable is fractions of the "
               "eventually-reported cohort.",
       "cohort_week": frame["iso_week"],
       "observed_mon_sat": {"cases": obs["new_cases"], "deaths": obs["new_deaths"],
                            "days": obs["days_observed"]},
       "previous_full_week_W38": {"cases": prev["new_cases"], "deaths": prev["new_deaths"]}}

for metric in ("cases", "deaths"):
    share = frame["sunday_share"][metric]["mean"]
    mon_sat = obs["new_cases"] if metric == "cases" else obs["new_deaths"]
    eq7 = mon_sat / (1.0 - share)
    prev_tot = prev["new_cases"] if metric == "cases" else prev["new_deaths"]
    rho = math.log(eq7 / prev_tot)                       # weekly log-growth, reported
    pmf = diag["weekly_delay_pmf_median"][metric]
    f = [pmf["lag0"], pmf["+1"], pmf["+2"], pmf["+3"], pmf["+4"], pmf[">+4"]]
    f = [x / sum(f) for x in f]
    lags = [0, 1, 2, 3, 4, 5.5]                          # >+4 mass placed at 5.5 weeks
    denom = sum(fi * math.exp(-rho * l) for fi, l in zip(f, lags))
    cohort = eq7 / denom
    res[metric] = {
        "sunday_share_used": round(share, 5),
        "seven_day_equivalent_announced": round(eq7, 1),
        "week_on_week_change_vs_W38_pct": round(100 * (eq7 / prev_tot - 1), 1),
        "weekly_log_growth_rho": round(rho, 4),
        "deconvolution_denominator": round(denom, 4),
        "implied_eventually_reported_cohort": round(cohort, 1),
        "implied_counts": {
            "reported_by_2026-09-27": round(cohort * f[0], 1),
            "late_+1_2026-10-04": round(cohort * f[1], 1),
            "late_+2_2026-10-11": round(cohort * f[2], 1),
            "late_+3_2026-10-18": round(cohort * f[3], 1),
            "late_+4_2026-10-25": round(cohort * f[4], 1),
            "arriving_after_+4": round(cohort * f[5], 1),
        },
        "recoverable_over_+1.._+4": round(cohort * sum(f[1:5]), 1),
    }
    # the deconvolution deflator is very sensitive to the assumed weekly growth;
    # report the model's own central occurrence tilt (r_mean = -0.010/day) as well
    rho_mild = 7 * -0.010
    den_mild = sum(fi * math.exp(-rho_mild * l) for fi, l in zip(f, lags))
    res[metric]["alt_mild_decline"] = {
        "weekly_log_growth_rho": round(rho_mild, 4),
        "deconvolution_denominator": round(den_mild, 4),
        "implied_eventually_reported_cohort": round(eq7 / den_mild, 1),
        "reported_by_2026-09-27": round(eq7 / den_mild * f[0], 1),
        "recoverable_over_+1.._+4": round(eq7 / den_mild * sum(f[1:5]), 1),
    }

json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps(res, indent=1))
print("wrote", OUT)
