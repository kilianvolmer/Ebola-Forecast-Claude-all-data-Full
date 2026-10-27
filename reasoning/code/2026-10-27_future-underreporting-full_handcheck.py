#!/usr/bin/env python3
"""
INDEPENDENT hand-check of the 2026-10-27 reporting-delay nowcast.

Written at verification time, after the model had already produced the CSV, to
answer one question: can the published headline be reproduced from three
quantities alone, with pencil-and-paper arithmetic, without re-running the
Monte Carlo?

Those three quantities are
  (a) the MARGINAL routine delay CDF of the fitted model, as tabulated on a
      fixed grid in `_diagnostics.json` (`marginal_routine_delay`),
  (b) the cut offset cut_k = 5 + 7k days after the cohort Monday, and
  (c) the harmonisation share q and its weekly timing H.

        p_k  =  (1 - q) * sum_u w_u * F(cut_k - u + 0.5)  +  q * Hcum_k

with u = 0 (Mon 2026-10-19) .. 6 (Sun 2026-10-25) and w_u ∝ exp(r u).  F is
read off the diagnostics grid and interpolated LOG-LINEARLY in t, which is a
different numerical route from the model's own lognormal evaluation, so the two
agree only if the construction is right.

The reproduction is approximate by design: the model publishes the MEDIAN of
p_k over the joint parameter draw, whereas this script evaluates p_k once at the
posterior-mean CDF and the mean q.  Jensen gaps of a few thousandths are
expected and the tolerance is set accordingly (0.02).  Nothing here feeds the
CSV; it is a verification artefact only.

Writes reasoning/code/2026-10-27_future-underreporting-full_handcheck.json
"""
import json
import math
import os

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-27_future-underreporting-full"
OUT = os.path.join(CODE, f"{TAG}_handcheck.json")

TOL = 0.02

frame = json.load(open(os.path.join(CODE, f"{TAG}_frame.json")))
diag = json.load(open(os.path.join(CODE, f"{TAG}_diagnostics.json")))

cut0 = diag["cuts_days_after_cohort_monday"]["0"]
assert cut0 == frame["contract"]["cut_offsets_from_cohort_monday"]["0"] == 5
r = diag["params"]["occurrence_tilt_r_mean"]["value"]
q = {"cases": diag["params"]["q_cases_mean"]["value"],
     "deaths": diag["params"]["q_deaths_mean"]["value"]}
H = {"cases": diag["params"]["H_cases"]["value"],
     "deaths": diag["params"]["H_deaths"]["value"]}

# occurrence-day weights, Monday .. Sunday
w = [math.exp(r * u) for u in range(7)]
w = [x / sum(w) for x in w]


def cdf_table(metric):
    """The model's marginal routine delay CDF, as a sorted (t, F) table."""
    d = diag["marginal_routine_delay"][metric]["cdf"]
    return sorted((float(t), float(v)) for t, v in d.items())


def F(metric, t):
    """Log-linear interpolation of that table; 0 at or below zero delay."""
    tab = cdf_table(metric)
    if t <= 0:
        return 0.0
    if t <= tab[0][0]:                       # below the grid: linear to the origin
        return tab[0][1] * t / tab[0][0]
    if t >= tab[-1][0]:
        return tab[-1][1]
    for (t0, f0), (t1, f1) in zip(tab, tab[1:]):
        if t0 <= t <= t1:
            a = (math.log(t) - math.log(t0)) / (math.log(t1) - math.log(t0))
            return f0 + a * (f1 - f0)
    raise AssertionError


out = {"inputs": {"cut0_days_after_cohort_monday": cut0, "occurrence_tilt_r_per_day": r,
                  "occurrence_day_weights_Mon_to_Sun": [round(x, 5) for x in w],
                  "q_mean": q, "H_mean": H,
                  "note": ("F is the posterior-MEAN marginal routine delay CDF from "
                           "_diagnostics.json; the model publishes the MEDIAN of p_k over the "
                           "joint draw, so a Jensen gap of a few thousandths is expected.")},
       "metrics": {}, "tolerance": TOL, "all_within_tolerance": True}

for metric in ("cases", "deaths"):
    Hcum = [sum(H[metric][:i + 1]) for i in range(4)]
    rows = []
    for k in range(5):
        cut = cut0 + 7 * k
        terms = []
        for u in range(7):
            t = cut - u + 0.5
            terms.append({"occurrence_day_u": u, "delay_available_days": t,
                          "F": round(F(metric, t), 4), "weight": round(w[u], 5),
                          "contribution": round(w[u] * F(metric, t), 5)})
        routine = sum(x["contribution"] for x in terms)
        batch = 0.0 if k == 0 else q[metric] * Hcum[k - 1]
        p_hand = (1 - q[metric]) * routine + batch
        p_model = diag["p_k_median"][metric][k]
        rows.append({"k": k, "cut_days_after_cohort_monday": cut,
                     "routine_weighted_F": round(routine, 5),
                     "times_1_minus_q": round((1 - q[metric]) * routine, 5),
                     "batch_term": round(batch, 5),
                     "p_hand": round(p_hand, 4), "p_model_median": round(p_model, 4),
                     "difference": round(p_hand - p_model, 4),
                     "within_tolerance": abs(p_hand - p_model) <= TOL,
                     "terms": terms if k == 0 else None})
        if abs(p_hand - p_model) > TOL:
            out["all_within_tolerance"] = False
    out["metrics"][metric] = {
        "p_k": rows,
        "unreported_this_week_hand": round(1 - rows[0]["p_hand"], 3),
        "unreported_this_week_model": round(1 - diag["p_k_median"][metric][0], 3),
        "still_plus4_hand": round(1 - rows[4]["p_hand"], 3),
        "still_plus4_model": round(1 - diag["p_k_median"][metric][4], 3),
        "late_plus1_hand": round(rows[1]["p_hand"] - rows[0]["p_hand"], 3),
        "late_plus1_model": round(diag["p_k_median"][metric][1]
                                  - diag["p_k_median"][metric][0], 3),
    }

# the structural ceiling on p_0: the cohort Sunday has NEGATIVE delay available
# at cut_0, so its mass cannot be reported at horizon 0 under any delay shape
out["structural_ceiling_on_p0"] = {
    "cohort_days_with_zero_delay_available": [u for u in range(7) if cut0 - u + 0.5 <= 0],
    "max_possible_p0_even_with_instant_reporting":
        round(sum(w[u] for u in range(7) if cut0 - u + 0.5 > 0), 4),
    "comment": ("Sunday 2026-10-25 occurrences have -0.5 days of delay available at cut_0 "
                "(its SitRep is published 2026-10-26, after current_week_ending), so "
                "unreported_this_week cannot fall below that day's occurrence weight "
                "whatever the delay distribution."),
}

json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps({"all_within_tolerance": out["all_within_tolerance"],
                  "structural_ceiling_on_p0": out["structural_ceiling_on_p0"],
                  "cases": {k: v for k, v in out["metrics"]["cases"].items() if k != "p_k"},
                  "deaths": {k: v for k, v in out["metrics"]["deaths"].items() if k != "p_k"}},
                 indent=1))
for m in ("cases", "deaths"):
    for row in out["metrics"][m]["p_k"]:
        print(f"{m:7s} k={row['k']} cut={row['cut_days_after_cohort_monday']:2d} "
              f"p_hand {row['p_hand']:.4f}  p_model {row['p_model_median']:.4f}  "
              f"diff {row['difference']:+.4f}  {'ok' if row['within_tolerance'] else 'OUT OF TOL'}")
print("wrote", OUT)
assert out["all_within_tolerance"], "hand-check outside tolerance"
