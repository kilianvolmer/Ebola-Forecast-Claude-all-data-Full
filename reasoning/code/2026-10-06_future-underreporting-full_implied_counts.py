#!/usr/bin/env python3
"""Implied late case/death counts for the week-40 cohort — CONTEXT ONLY.

The deliverable is fractions; these counts translate them into numbers so a
reader can sanity-check them, and they are highly sensitive to the assumed
occurrence growth rate, which the CSV fractions are not.

Method: the volume ANNOUNCED in a reporting week draws on several occurrence
weeks.  With a weekly occurrence cohort C growing at log rate rho per week and a
weekly delay PMF f_j (j = 0, +1, .., +4, >+4 placed at 5.5 weeks),

    announced_W = sum_j C_{W-j} f_j = C_W * sum_j f_j exp(-rho j)

so  C_W = announced_W / S,  S = sum_j f_j exp(-rho j).
"""
import json, os
import numpy as np

CODE = "/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/code"
FRAME = json.load(open(os.path.join(CODE, "2026-10-06_future-underreporting-full_frame.json")))
DIAG = json.load(open(os.path.join(CODE, "2026-10-06_future-underreporting-full_diagnostics.json")))
OUT = os.path.join(CODE, "2026-10-06_future-underreporting-full_implied_counts.json")

LAGS = np.array([0.0, 1.0, 2.0, 3.0, 4.0, 5.5])   # >+4 mass placed at 5.5 weeks

res = {"note": "context only; the CSV fractions do not depend on rho",
       "announced_observed_mon_to_fri": {
           "cases": FRAME["observed_cohort_part"]["cases"],
           "deaths": FRAME["observed_cohort_part"]["deaths"]},
       "seven_day_equivalent_announced": {
           "cases": FRAME["truncation"]["seven_day_equivalent_cases"],
           "deaths": FRAME["truncation"]["seven_day_equivalent_deaths"]},
       "scenarios": {}}

RHOS = {
    "report_date_growth": {   # the 7-day-equivalent week-on-week growth actually observed
        "cases": float(np.log1p(FRAME["truncation"]["growth_vs_prev_cases"])),
        "deaths": float(np.log1p(FRAME["truncation"]["growth_vs_prev_deaths"]))},
    "model_occurrence_tilt": {  # the model's own central tilt, +0.008/day
        "cases": 0.008 * 7, "deaths": 0.008 * 7},
    "flat": {"cases": 0.0, "deaths": 0.0},
}

for name, rho in RHOS.items():
    sc = {}
    for m in ("cases", "deaths"):
        pmf = DIAG["conditional_weekly_delay_pmf_median"][m]
        f = np.array([pmf["lag0"], pmf["+1"], pmf["+2"], pmf["+3"], pmf["+4"], pmf[">+4"]])
        f = f / f.sum()                      # medians do not sum to 1 exactly
        S = float((f * np.exp(-rho[m] * LAGS)).sum())
        ann = res["seven_day_equivalent_announced"][m]
        C = ann / S
        sc[m] = {
            "rho_per_week": round(rho[m], 4),
            "S_divisor": round(S, 4),
            "implied_eventually_reported_cohort": round(C),
            "reported_by_current_week_ending": round(C * f[0]),
            "late_at_+1": round(C * f[1]), "late_at_+2": round(C * f[2]),
            "late_at_+3": round(C * f[3]), "late_at_+4": round(C * f[4]),
            "recoverable_over_+1_to_+4": round(C * f[1:5].sum()),
            "arriving_after_+4": round(C * f[5]),
            "normalised_pmf": [round(float(x), 4) for x in f],
        }
    res["scenarios"][name] = sc

# sanity check: share of the deaths ANNOUNCED Mon-Fri that occurred in the same week
pmf = DIAG["conditional_weekly_delay_pmf_median"]["deaths"]
res["sanity_same_week_death_share"] = {
    "model_lag0_share_of_a_cohort": pmf["lag0"],
    "comment": ("With a median death-reporting delay of "
                f"{DIAG['marginal_routine_delay']['deaths']['median_days']} d against a six-day "
                "window, roughly half of the deaths announced in a week are deaths that occurred "
                "in that same week.")}

json.dump(res, open(OUT, "w"), indent=1)
print("wrote", OUT)
for name, sc in res["scenarios"].items():
    print(f"\n--- rho scenario: {name}")
    for m, v in sc.items():
        print(f"  {m:7s} rho={v['rho_per_week']:+.4f}/wk  S={v['S_divisor']:.4f}  "
              f"cohort={v['implied_eventually_reported_cohort']:4d}  "
              f"on-time={v['reported_by_current_week_ending']:3d}  "
              f"late +1..+4 = {v['late_at_+1']}/{v['late_at_+2']}/{v['late_at_+3']}/{v['late_at_+4']}"
              f"  after+4={v['arriving_after_+4']}")
