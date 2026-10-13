#!/usr/bin/env python3
"""
Sensitivity analysis for the 2026-10-13 DRC late-reporting (backfill) nowcast.

Re-runs the model of 2026-10-13_future-underreporting-full_model.py under named
single-change scenarios, plus:

  * ALL_as_prev   - every judgement call reset to its 2026-10-06 value.  The
                    architecture is unchanged between the two vintages, so this
                    must reproduce the 2026-10-06 published medians; any
                    difference is Monte-Carlo noise, not a code change.
  * ebengo_shape  - the case routine delay replaced wholesale by the only DIRECT
                    onset-to-report measurement for this outbreak, Ebengo et al.
                    2026's Gamma(shape 5.335, rate 0.620) (mean 8.6 d, n = 313,
                    onsets 5-25 May 2026), scaled by the same regime factor.
                    This bounds the shape risk the lognormal mixture carries.

Writes 2026-10-13_future-underreporting-full_sensitivity.json.
"""
import json
import os

import numpy as np
from scipy.stats import gamma as gamma_dist

import importlib.util

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-13_future-underreporting-full"
OUT = os.path.join(CODE, f"{TAG}_sensitivity.json")

spec = importlib.util.spec_from_file_location("m", os.path.join(CODE, f"{TAG}_model.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

N = 120_000
SEED = 20261013


def base_params():
    return {k: v.get("value") for k, v in M.PARAMS.items()}


def prev_params():
    """Every judgement call at its 2026-10-06 value."""
    return {k: v.get("prev_vintage", v.get("value")) for k, v in M.PARAMS.items()}


def summarise(P_mat):
    res = M.deliverables(P_mat)
    out = {}
    for m in res:
        u, s4 = res[m]["unreported_this_week"], res[m]["still"][:, 3]
        out[m] = {
            "unreported_this_week_median": round(float(np.median(u)), 4),
            "unreported_this_week_90pct": [round(float(np.percentile(u, 5)), 4),
                                           round(float(np.percentile(u, 95)), 4)],
            "still_plus4_median": round(float(np.median(s4)), 4),
            "late_medians": [round(float(np.median(res[m]["late"][:, k])), 4) for k in range(4)],
            "p0_median": round(float(np.median(res[m]["p"][:, 0])), 4),
        }
    return out


def run_scenario(P, cuts=None):
    mat, _ = M.run(n_draws=N, seed=SEED, P=P, cuts=cuts or M.CUTS)
    return summarise(mat)


# ------------------------------------------------------------------ ebengo_shape
def run_ebengo_shape(P):
    """Cases only: routine delay = Gamma(5.335, rate 0.620) scaled by the regime
    factor; the harmonisation channel and the occurrence tilt are unchanged."""
    rng = np.random.default_rng(SEED)
    g = np.clip(np.exp(rng.normal(P["regime_log_mean"], P["regime_log_sd"], N)),
                P["regime_clip"][0], P["regime_clip"][1])
    r = rng.normal(P["occurrence_tilt_r_mean"], P["occurrence_tilt_r_sd"], N)[:, None]
    w_u = np.exp(r * np.arange(7)[None, :])
    w_u = w_u / w_u.sum(axis=1, keepdims=True)
    q = M.beta_from_mean_conc(rng, P["q_cases_mean"], P["q_cases_conc"], N)
    Hc = rng.dirichlet(np.array(P["H_cases"]) * M.PARAMS["H_cases"]["scale"], N)
    Hcum = np.cumsum(Hc[:, :4], axis=1)
    gd = gamma_dist(5.335, scale=1.0 / 0.620)

    p = np.zeros((N, 5))
    for k in range(5):
        acc = np.zeros(N)
        for j in range(7):
            t = M.CUTS[k] - j + 0.5
            acc += w_u[:, j] * (gd.cdf(t / g) if t > 0 else 0.0)
        p[:, k] = (1.0 - q) * acc + q * (np.zeros(N) if k == 0 else Hcum[:, k - 1])
    return summarise({"cases": p, "deaths": p})["cases"]


def main():
    scen = {}

    P = base_params()
    scen["base"] = run_scenario(P)

    # ---- cut convention
    scen["cut0_6"] = run_scenario(base_params(),
                                  cuts={k: 6 + 7 * k for k in range(5)})
    scen["cut0_4"] = run_scenario(base_params(),
                                  cuts={k: 4 + 7 * k for k in range(5)})

    # ---- case delay level
    for name, f in (("fast_cases", 0.75), ("slow_cases", 1.25)):
        P = base_params()
        P["case_onset_to_specimen_median_logmean"] = float(
            np.log(np.exp(P["case_onset_to_specimen_median_logmean"]) * f))
        P["case_onset_to_specimen_median_clip"] = [c * f for c in
                                                   P["case_onset_to_specimen_median_clip"]]
        scen[name] = run_scenario(P)

    # ---- harmonisation channel
    P = base_params(); P["q_cases_mean"] = 0.0; P["q_deaths_mean"] = 0.0
    scen["no_batch"] = run_scenario(P)
    P = base_params(); P["q_cases_mean"] = 0.270; P["q_deaths_mean"] = 0.330
    scen["big_batch"] = run_scenario(P)

    # ---- occurrence tilt
    P = base_params(); P["occurrence_tilt_r_mean"] = 0.0
    scen["flat_growth"] = run_scenario(P)

    # ---- single parameters back at their 2026-10-06 value
    for name, keys in (("w_cte_as_prev", ["w_cte_mean", "w_cte_conc"]),
                       ("q_as_prev", ["q_cases_mean", "q_deaths_mean"]),
                       ("pm_delay_as_prev", ["death_to_pm_result_median",
                                             "death_to_pm_result_sdlog"]),
                       ("regime_as_prev", ["regime_log_mean", "regime_log_sd"]),
                       ("onset_specimen_as_prev", ["case_onset_to_specimen_median_logmean"])):
        P = base_params()
        pv = prev_params()
        for k in keys:
            P[k] = pv[k]
        scen[name] = run_scenario(P)

    # ---- architecture check
    scen["ALL_as_prev"] = run_scenario(prev_params())

    # ---- shape risk against the direct onset-to-report anchor
    scen["ebengo_shape"] = {"cases": run_ebengo_shape(base_params()),
                            "deaths": None}

    out = {"tag": TAG, "n_draws_per_scenario": N, "seed": SEED,
           "published_2026_10_06_medians": {
               "cases": {"unreported_this_week": 0.908, "still_plus4": 0.053},
               "deaths": {"unreported_this_week": 0.573, "still_plus4": 0.039}},
           "scenarios": scen}
    json.dump(out, open(OUT, "w"), indent=1, default=float)
    print("wrote", OUT)
    print(f"{'scenario':26s} {'cases u0':>9s} {'cases s+4':>10s} "
          f"{'deaths u0':>10s} {'deaths s+4':>11s}")
    for k, v in scen.items():
        c = v.get("cases"); d = v.get("deaths")
        print(f"{k:26s} "
              f"{(c['unreported_this_week_median'] if c else float('nan')):9.3f} "
              f"{(c['still_plus4_median'] if c else float('nan')):10.3f} "
              f"{(d['unreported_this_week_median'] if d else float('nan')):10.3f} "
              f"{(d['still_plus4_median'] if d else float('nan')):11.3f}")


if __name__ == "__main__":
    main()
