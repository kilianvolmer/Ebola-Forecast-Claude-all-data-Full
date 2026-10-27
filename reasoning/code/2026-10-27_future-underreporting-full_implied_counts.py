#!/usr/bin/env python3
"""
Implied late case / death counts for the week-43 cohort.  CONTEXT ONLY - the
deliverable is fractions, and none of the CSV values depends on anything here.

The volume ANNOUNCED in a reporting week draws on several occurrence weeks.  With
a weekly cohort C growing at log rate rho per week and the conditional weekly
delay PMF f_j from the model,

    announced_W = C_W * sum_j f_j * exp(-rho * j)      =>   C_W = announced_W / S

with the >+4 mass placed at 5.5 weeks.  Two things here are uncertain and are
therefore shown as bands, not points:

  * the 7-day-equivalent ANNOUNCED volume, because the cohort report week has
    only six of seven days observed (Sunday 2026-10-25 is not in the series).
    Three completion rules are shown.  The 2026-10-20 vintage found that this
    step had under-projected in three consecutive vintages, always because the
    Sunday carried more than the six-week mean share, so the TWO-WEEK share is
    taken as the central rule here;
  * rho, the week-on-week growth of the occurrence cohort.
"""
import json
import math
import os
import statistics as stats

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-27_future-underreporting-full"
OUT = os.path.join(CODE, f"{TAG}_implied_counts.json")

frame = json.load(open(os.path.join(CODE, f"{TAG}_frame.json")))
diag = json.load(open(os.path.join(CODE, f"{TAG}_diagnostics.json")))

partial = frame["cohort_week_partial_from_series"]          # 412 cases / 239 deaths, Mon-Sat
pmf = diag["conditional_weekly_delay_pmf_median"]
lags = [0.0, 1.0, 2.0, 3.0, 4.0, 5.5]

# ---- 7-day-equivalent announced volume: three completion rules
shares = frame["mon_sat_share_history"]
by_metric = {m: [r["share"] for r in shares if r["metric"] == m] for m in ("cases", "deaths")}
rules = {
    "two_week_share_CENTRAL": {m: round(stats.mean(v[-2:]), 4) for m, v in by_metric.items()},
    "six_week_share": {m: round(stats.mean(v), 4) for m, v in by_metric.items()},
    "flat_sunday_7_over_6": {m: 6.0 / 7.0 for m in by_metric},
}
announced_variants = {label: {m: round(partial[m] / s[m], 1) for m in ("cases", "deaths")}
                      for label, s in rules.items()}

weekly = frame["weekly_totals_from_series"]
suns = sorted(weekly)
rho_report_complete = {m: round(math.log(weekly[suns[-1]][m] / weekly[suns[-2]][m]), 4)
                       for m in ("cases", "deaths")}
prev_monsat = frame["previous_week_mon_sat_from_series"]
rho_monsat = {m: round(math.log(partial[m] / prev_monsat[m]), 4) for m in ("cases", "deaths")}
rho_model = round(7 * diag["params"]["occurrence_tilt_r_mean"]["value"], 4)

out = {
    "cohort_week_partial_from_series_mon_sat": partial,
    "cohort_report_days_missing": frame["right_truncation"]["cohort_report_days_missing"],
    "mon_sat_completion_rules": rules,
    "announced_7day_equivalent_variants": announced_variants,
    "weekly_report_date_totals": weekly,
    "rho_candidates": {"model_tilt_per_week": rho_model,
                       "complete_week_on_week": rho_report_complete,
                       "mon_sat_week_on_week": rho_monsat,
                       "flat": 0.0},
    "scenarios": {},
}

announced = announced_variants["two_week_share_CENTRAL"]
for label, rho in [("model_tilt", {m: rho_model for m in ("cases", "deaths")}),
                   ("mon_sat_growth", rho_monsat),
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

# cross-checks against directly measured quantities in the frame
bq = frame["burial_queue"]
cd = frame["case_side_deferral"]
central = out["scenarios"]["model_tilt"]
out["cross_checks"] = {
    "burial_queue_at_cut_expected_confirmed_deaths": bq["expected_confirmed_deaths_in_queue"],
    "share_of_model_late_deaths_plus1_to_plus4":
        round(bq["expected_confirmed_deaths_in_queue"] / central["deaths"]["late_total_+1_to_+4"], 3),
    "uninvestigated_suspect_deferral_expected_confirmations":
        cd["expected_deferred_confirmations"],
    "share_of_model_late_cases_plus1_to_plus4":
        round(cd["expected_deferred_confirmations"] / central["cases"]["late_total_+1_to_+4"], 3),
    "model_on_time_deaths_vs_announced":
        round(central["deaths"]["on_time"] / announced["deaths"], 3),
    "note": ("The deliverable CSV contains fractions only and does not depend on any number in "
             "this file, on the completion rule, or on rho."),
}

json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(out, indent=1))
print("wrote", OUT)
