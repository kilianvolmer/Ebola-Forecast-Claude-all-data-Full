#!/usr/bin/env python3
"""
Context arithmetic for the 2026-10-06 DRC backfill nowcast.  THE DELIVERABLE IS
FRACTIONS; these counts are illustrative only and none of them enters the CSV.

1. 7-day-equivalent announced volume of the cohort week (ISO 2026-W40, Mon
   2026-09-28 -> Sun 2026-10-04), from the five OBSERVED Mon-Fri data days and
   the mean Mon-Fri share of a full week over the complete weeks in the frame.
   (A week ago six days were observed and only the Sunday had to be completed;
   this vintage's corpus stops at data day Friday 2026-10-02, so two days are
   completed and the step is correspondingly less precise.)
2. The implied size of the EVENTUALLY-REPORTED W40 cohort, by deconvolving the
   announced volume with the estimated weekly delay PMF under a constant weekly
   growth rate:
        announced_W = sum_j C_{W-j} f_j = C_W * sum_j f_j e^{-rho j}
   so   C_W = announced_W / sum_j f_j e^{-rho j}.
3. The implied on-time and late counts per horizon.
4. The same under the model's own central occurrence tilt, since the deflator is
   very sensitive to the assumed growth.
"""
import json
import math
import os

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
TAG = "2026-10-06_future-underreporting-full"
FRAME = os.path.join(ROOT, "reasoning", "code", TAG + "_frame.json")
DIAG = os.path.join(ROOT, "reasoning", "code", TAG + "_diagnostics.json")
OUT = os.path.join(ROOT, "reasoning", "code", TAG + "_implied_counts.json")

frame = json.load(open(FRAME))
diag = json.load(open(DIAG))

obs = frame["cohort_observed"]
prev = None
for w in frame["weeks"]:
    if w["week_ending"] == "2026-09-27":          # W39, the last complete week
        prev = w
assert prev is not None, "W39 not found in the frame's weekly table"

res = {
    "note": ("Counts are context only; the deliverable is fractions of the "
             "eventually-reported cohort.  The cohort week is observed only "
             "Mon-Fri at the cutoff."),
    "cohort_week": frame["iso_week"],
    "cohort_window": [frame["cohort_week_start"], frame["current_week_ending"]],
    "observed_mon_fri": {"cases": obs["cases_to_anchor"], "deaths": obs["deaths_to_anchor"],
                         "through": frame["anchor_date"]},
    "previous_full_week_W39": {"cases": prev["cases"], "deaths": prev["deaths"]},
}

for metric in ("cases", "deaths"):
    share = frame["tail_shares"]["mon_fri_%s" % metric]["mean"]
    mon_fri = obs["cases_to_anchor"] if metric == "cases" else obs["deaths_to_anchor"]
    eq7 = mon_fri / share
    prev_tot = prev["cases"] if metric == "cases" else prev["deaths"]
    rho = math.log(eq7 / prev_tot)                       # weekly log-growth, report-date
    pmf = diag["weekly_delay_pmf_median"][metric]
    f = [pmf["lag0"], pmf["+1"], pmf["+2"], pmf["+3"], pmf["+4"], pmf[">+4"]]
    f = [x / sum(f) for x in f]
    lags = [0, 1, 2, 3, 4, 5.5]                          # >+4 mass placed at 5.5 weeks
    denom = sum(fi * math.exp(-rho * l) for fi, l in zip(f, lags))
    cohort = eq7 / denom
    hwe = frame["horizon_week_endings"]
    res[metric] = {
        "mon_fri_share_used": round(share, 5),
        "seven_day_equivalent_announced": round(eq7, 1),
        "week_on_week_change_vs_W39_pct": round(100 * (eq7 / prev_tot - 1), 1),
        "weekly_log_growth_rho": round(rho, 4),
        "deconvolution_denominator": round(denom, 4),
        "implied_eventually_reported_cohort": round(cohort, 1),
        "implied_counts": {
            "reported_by_%s" % hwe[0]: round(cohort * f[0], 1),
            "late_+1_%s" % hwe[1]: round(cohort * f[1], 1),
            "late_+2_%s" % hwe[2]: round(cohort * f[2], 1),
            "late_+3_%s" % hwe[3]: round(cohort * f[3], 1),
            "late_+4_%s" % hwe[4]: round(cohort * f[4], 1),
            "arriving_after_+4": round(cohort * f[5], 1),
        },
        "recoverable_over_+1.._+4": round(cohort * sum(f[1:5]), 1),
    }
    # the deflator is very sensitive to the assumed weekly growth; also report it
    # under the model's own central occurrence tilt r_mean
    r_mean = diag["parameters"]["r_mean"]["value"]
    rho_alt = 7 * r_mean
    den_alt = sum(fi * math.exp(-rho_alt * l) for fi, l in zip(f, lags))
    res[metric]["alt_model_tilt"] = {
        "weekly_log_growth_rho": round(rho_alt, 4),
        "deconvolution_denominator": round(den_alt, 4),
        "implied_eventually_reported_cohort": round(eq7 / den_alt, 1),
        "reported_by_%s" % hwe[0]: round(eq7 / den_alt * f[0], 1),
        "recoverable_over_+1.._+4": round(eq7 / den_alt * sum(f[1:5]), 1),
    }

json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps(res, indent=1))
print("wrote", OUT)
