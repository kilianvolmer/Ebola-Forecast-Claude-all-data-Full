#!/usr/bin/env python3
"""Scenario re-runs for the 2026-10-27 reporting-delay nowcast.

Each scenario changes ONE named judgement call (or, for `ALL_as_prev`, all of
them together with the cut) and re-runs the same machine.  `ALL_as_prev` is the
architecture check: it must reproduce the 2026-10-20 vintage's published medians
(cases 0.842 / 0.048, deaths 0.462 / 0.039) to Monte-Carlo noise, which proves
that this week's movement comes from the parameter updates and not from a code
change.
"""
import importlib.util
import json
import os

import numpy as np
from scipy.stats import gamma as gamma_dist, norm

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-27_future-underreporting-full"

spec = importlib.util.spec_from_file_location("model", os.path.join(CODE, f"{TAG}_model.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

N = 120_000
BASE = {k: v.get("value") for k, v in M.PARAMS.items()}
PREV = {k: v.get("prev_vintage", v.get("value")) for k, v in M.PARAMS.items()}


def cuts_from(c0):
    return {k: c0 + 7 * k for k in range(5)}


def med(P, cuts=None, seed=M.SEED):
    Pm, _ = M.run(n_draws=N, seed=seed, P=P, cuts=cuts or cuts_from(P["cut0_offset_days"]))
    r = M.deliverables(Pm)
    return {m: {"unreported_this_week": round(float(np.median(r[m]["unreported_this_week"])), 3),
                "still_plus4": round(float(np.median(r[m]["still"][:, 3])), 3),
                "late_plus1": round(float(np.median(r[m]["late"][:, 0])), 3)}
            for m in r}


def mod(**kw):
    P = dict(BASE)
    P.update(kw)
    return P


SCEN = {
    "base": BASE,
    "cut0_6": mod(cut0_offset_days=6),
    "cut0_4": mod(cut0_offset_days=4),
    "fast_cases": mod(case_onset_to_specimen_median_logmean=float(np.log(4.4 * 0.75))),
    "slow_cases": mod(case_onset_to_specimen_median_logmean=float(np.log(4.4 * 1.25))),
    "lab_lag": mod(case_specimen_to_count_median=[0.80, 2.30]),
    "no_batch": mod(q_cases_mean=0.0, q_deaths_mean=0.0),
    "big_batch": mod(q_cases_mean=min(2 * BASE["q_cases_mean"], 0.95),
                     q_deaths_mean=min(2 * BASE["q_deaths_mean"], 0.95)),
    "flat_growth": mod(occurrence_tilt_r_mean=0.0),
    "regime_as_prev": mod(regime_log_mean=PREV["regime_log_mean"]),
    "w_pm_as_prev": mod(w_pm_mean=PREV["w_pm_mean"], w_pm_conc=PREV["w_pm_conc"]),
    "w_cte_as_prev": mod(w_cte_mean=PREV["w_cte_mean"], w_cte_conc=PREV["w_cte_conc"]),
    "q_as_prev": mod(q_cases_mean=PREV["q_cases_mean"], q_deaths_mean=PREV["q_deaths_mean"]),
    "H_as_prev": mod(H_cases=PREV["H_cases"], H_deaths=PREV["H_deaths"]),
    "death_pm_as_prev": mod(death_to_pm_result_median=PREV["death_to_pm_result_median"],
                            death_to_pm_result_sdlog=PREV["death_to_pm_result_sdlog"]),
    "tilt_as_prev": mod(occurrence_tilt_r_mean=PREV["occurrence_tilt_r_mean"],
                        occurrence_tilt_r_sd=PREV["occurrence_tilt_r_sd"]),
    "ALL_as_prev": PREV,
}

out = {}
for name, P in SCEN.items():
    out[name] = med(P)
    print(f"{name:18s} cases {out[name]['cases']['unreported_this_week']:.3f} / "
          f"{out[name]['cases']['still_plus4']:.3f}   deaths "
          f"{out[name]['deaths']['unreported_this_week']:.3f} / "
          f"{out[name]['deaths']['still_plus4']:.3f}")


# ---- ebengo_shape: replace the whole CASE routine delay by this outbreak's own
#      early-phase onset -> first result gamma, keeping the cut, the tilt and the
#      batch channel.  Cases only.
def ebengo_scenario(n=N, seed=M.SEED):
    rng = np.random.default_rng(seed)
    cuts = cuts_from(BASE["cut0_offset_days"])
    G = gamma_dist(5.335, scale=1.0 / 0.620)
    r = rng.normal(BASE["occurrence_tilt_r_mean"], BASE["occurrence_tilt_r_sd"], n)[:, None]
    u = np.arange(7)[None, :]
    w_u = np.exp(r * u)
    w_u = w_u / w_u.sum(axis=1, keepdims=True)
    g = np.clip(np.exp(rng.normal(BASE["regime_log_mean"], BASE["regime_log_sd"], n)),
                *BASE["regime_clip"])
    q = M.beta_from_mean_conc(rng, BASE["q_cases_mean"], BASE["q_cases_conc"], n)
    H = rng.dirichlet(np.array(BASE["H_cases"]) * M.PARAMS["H_cases"]["scale"], n)
    Hcum = np.cumsum(H[:, :4], axis=1)
    p = np.zeros((n, 5))
    for k in range(5):
        acc = np.zeros(n)
        for j in range(7):
            t = cuts[k] - j + 0.5
            acc += w_u[:, j] * (G.cdf(np.maximum(t, 1e-9) / g) if t > 0 else 0.0)
        p[:, k] = (1 - q) * acc + q * (0.0 if k == 0 else Hcum[:, k - 1])
    p = np.maximum.accumulate(np.clip(p, 0, 1), axis=1)
    return {"unreported_this_week": round(float(np.median(1 - p[:, 0])), 3),
            "still_plus4": round(float(np.median(1 - p[:, 4])), 3),
            "late_plus1": round(float(np.median(p[:, 1] - p[:, 0])), 3)}


out["ebengo_shape"] = {"cases": ebengo_scenario(), "deaths": None}
print("ebengo_shape      cases", out["ebengo_shape"]["cases"])

out["_note"] = {
    "n_draws_per_scenario": N,
    "ALL_as_prev_target_2026_10_20_published": {"cases": [0.842, 0.048], "deaths": [0.462, 0.039]},
    "prev_vintage_cut0_5_counterfactual": {"cases": [0.892, 0.051], "deaths": [0.567, 0.040]},
}
json.dump(out, open(os.path.join(CODE, f"{TAG}_sensitivity.json"), "w"), indent=1)
print("wrote", os.path.join(CODE, f"{TAG}_sensitivity.json"))
