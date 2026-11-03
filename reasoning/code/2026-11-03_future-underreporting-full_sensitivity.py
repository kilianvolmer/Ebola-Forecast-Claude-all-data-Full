#!/usr/bin/env python3
"""Scenario re-runs of the 2026-11-03 backfill nowcast.

Each scenario changes ONE named judgement call (or, for `ALL_as_prev`, every
one of them, including the cut) and re-runs the same machine.  120,000 draws
per scenario.  Output: ..._sensitivity.json.
"""
import importlib.util
import json
import os

import numpy as np

CODE = os.path.dirname(os.path.abspath(__file__))
TAG = "2026-11-03_future-underreporting-full"
spec = importlib.util.spec_from_file_location("model", os.path.join(CODE, f"{TAG}_model.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

BASE = {k: v.get("value") for k, v in M.PARAMS.items()}
PREV = {k: v.get("prev_vintage") for k, v in M.PARAMS.items()}
N = 120_000


def cuts_for(c0):
    return {k: c0 + 7 * k for k in range(5)}


SCEN = {
    "base": ({}, None),
    # --- cut convention -------------------------------------------------
    "cut0_6": ({}, 6),          # spec-literal "state of the data at the end of Sunday"
    "cut0_4": ({}, 4),          # a notional day less
    # --- case routine delay ---------------------------------------------
    "fast_cases": ({"case_onset_to_specimen_median_logmean": float(np.log(4.4 * 0.75))}, None),
    "slow_cases": ({"case_onset_to_specimen_median_logmean": float(np.log(4.4 * 1.25))}, None),
    "slow_aggregation": ({"case_specimen_to_count_median": [0.80, 2.40]}, None),
    # --- harmonisation channel ------------------------------------------
    "no_batch": ({"q_cases_mean": 0.0, "q_deaths_mean": 0.0}, None),
    "big_batch": ({"q_cases_mean": 0.310, "q_deaths_mean": 0.430}, None),
    "q_deaths_at_harmonisation_rate": ({"q_deaths_mean": 0.084}, None),
    # --- occurrence tilt --------------------------------------------------
    "flat_growth": ({"occurrence_tilt_r_mean": 0.0, "occurrence_tilt_r_sd": 1e-9}, None),
    # --- each judgement call back at its 2026-10-27 value -----------------
    "regime_as_prev": ({"regime_log_mean": PREV["regime_log_mean"]}, None),
    "w_pm_as_prev": ({"w_pm_mean": PREV["w_pm_mean"]}, None),
    "w_cte_as_prev": ({"w_cte_mean": PREV["w_cte_mean"], "w_cte_conc": PREV["w_cte_conc"]}, None),
    "q_as_prev": ({"q_cases_mean": PREV["q_cases_mean"], "q_deaths_mean": PREV["q_deaths_mean"],
                   "q_deaths_conc": PREV["q_deaths_conc"]}, None),
    "H_as_prev": ({"H_cases": PREV["H_cases"], "H_deaths": PREV["H_deaths"]}, None),
    "death_pm_as_prev": ({"death_to_pm_result_median": PREV["death_to_pm_result_median"],
                          "death_to_pm_result_sdlog": PREV["death_to_pm_result_sdlog"]}, None),
    "tilt_as_prev": ({"occurrence_tilt_r_mean": PREV["occurrence_tilt_r_mean"],
                      "occurrence_tilt_r_sd": PREV["occurrence_tilt_r_sd"]}, None),
    "ALL_as_prev": ({k: v for k, v in PREV.items() if v is not None and k != "cut0_offset_days"},
                    PREV["cut0_offset_days"]),
    # --- delay SHAPE: this outbreak's own early-phase onset->report gamma --
    "ebengo_shape": ("EBENGO", None),
}

out = {}
for name, (over, c0) in SCEN.items():
    P = dict(BASE)
    cuts = cuts_for(c0) if c0 is not None else None
    if over == "EBENGO":
        # Replace the whole case routine channel with Gamma(5.335, rate 0.620),
        # matched by a lognormal on its mean and variance, w_pm set to 0 so the
        # single component carries the whole case delay.
        g = M.GammaDist(5.335, scale=1.0 / 0.620)
        mean, sd = g.mean(), g.std()
        s2 = np.log1p((sd / mean) ** 2)
        med = float(np.exp(np.log(mean) - 0.5 * s2))
        P.update({"w_pm_mean": 1e-6, "w_pm_conc": 1e6,
                  "case_onset_to_specimen_median_logmean": float(np.log(med)),
                  "case_onset_to_specimen_median_logsd": 1e-6,
                  "case_onset_to_specimen_median_clip": [med * 0.999, med * 1.001],
                  "case_onset_to_specimen_sdlog": [float(np.sqrt(s2)), float(np.sqrt(s2)) + 1e-9],
                  "case_specimen_to_count_median": [1e-6, 2e-6],
                  "case_specimen_to_count_sdlog": [1e-3, 1.1e-3],
                  "regime_log_mean": 0.0, "regime_log_sd": 1e-9})
    else:
        P.update(over)
    Pm, _ = M.run(n_draws=N, seed=M.SEED + 7, P=P, cuts=cuts)
    res = M.deliverables(Pm)
    out[name] = {m: {"unreported_this_week": round(float(np.median(res[m]["unreported_this_week"])), 4),
                     "still_plus4": round(float(np.median(res[m]["still"][:, 3])), 4),
                     "late_plus1": round(float(np.median(res[m]["late"][:, 0])), 4)}
                 for m in res}
    print(f"{name:32s} cases {out[name]['cases']['unreported_this_week']:.3f} / "
          f"{out[name]['cases']['still_plus4']:.3f}   deaths "
          f"{out[name]['deaths']['unreported_this_week']:.3f} / "
          f"{out[name]['deaths']['still_plus4']:.3f}")

out["_prev_vintage_published_2026_10_27"] = {
    "cases": {"unreported_this_week": 0.901, "still_plus4": 0.058},
    "deaths": {"unreported_this_week": 0.585, "still_plus4": 0.048},
}
json.dump(out, open(os.path.join(CODE, f"{TAG}_sensitivity.json"), "w"), indent=1)
print("wrote", os.path.join(CODE, f"{TAG}_sensitivity.json"))
