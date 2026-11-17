#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scenario re-runs of the 2026-11-17 backfill nowcast.

Each scenario changes ONE named judgement call (or, for `ALL_as_prev`, every one of them including
the cut) and re-runs the same machine.  `ALL_as_prev` is the architecture check: it should
reproduce the 2026-11-10 published medians to Monte-Carlo noise.

Run: /usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_sensitivity.py
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
M = __import__("2026-11-17_future-underreporting-full_model")

OUT = os.path.join(HERE, "2026-11-17_future-underreporting-full_sensitivity.json")
N = 120_000

BASE = {k: v.get("value") for k, v in M.PARAMS.items()}
PREV = {k: v.get("prev_vintage", v.get("value")) for k, v in M.PARAMS.items()}

SCEN = {
    "base": {},
    # cut convention
    "cut0_6": {"cut0_offset_days": 6},
    "cut0_4": {"cut0_offset_days": 4},
    # case delay shape / level
    "fast_cases": {"case_onset_to_specimen_median_logmean": float(np.log(4.4 * 0.75))},
    "slow_cases": {"case_onset_to_specimen_median_logmean": float(np.log(4.4 * 1.25))},
    "slow_aggregation": {"case_specimen_to_count_median": [0.80, 2.40]},
    # batch channel
    "no_batch": {"q_cases_mean": 0.0, "q_deaths_mean": 0.0},
    "big_batch": {"q_cases_mean": 0.300, "q_deaths_mean": 0.400},
    "q_deaths_at_harmonisation_rate": {"q_deaths_mean": 0.084},
    "q_deaths_at_who_upper_anchor": {"q_deaths_mean": 0.370},
    # occurrence profile
    "flat_growth": {"occurrence_tilt_r_mean": 0.0, "occurrence_tilt_r_sd": 0.0},
    "tilt_cases_only": {"occurrence_tilt_r_mean": -0.00074},
    "tilt_deaths_only": {"occurrence_tilt_r_mean": 0.01182},
    "tilt_complete_week": {"occurrence_tilt_r_mean": -0.00552},
    # single-parameter unwinds to last vintage
    "regime_as_prev": {"regime_log_mean": PREV["regime_log_mean"]},
    "w_pm_as_prev": {"w_pm_mean": PREV["w_pm_mean"]},
    "w_cte_as_prev": {"w_cte_mean": PREV["w_cte_mean"]},
    "q_as_prev": {"q_cases_mean": PREV["q_cases_mean"], "q_deaths_mean": PREV["q_deaths_mean"]},
    "H_as_prev": {"H_deaths": PREV["H_deaths"], "H_cases": PREV["H_cases"]},
    "death_pm_as_prev": {"death_to_pm_result_median": PREV["death_to_pm_result_median"]},
    "death_pm_full_queue_move": {"death_to_pm_result_median": [2.12, 5.30]},
    "w_cte_at_cohort_reading": {"w_cte_mean": 0.4206},
    "w_cte_at_africacdc_share": {"w_cte_mean": 0.350},
    "spec_to_count_sd_as_prev": {"case_specimen_to_count_sdlog": PREV["case_specimen_to_count_sdlog"]},
    "tilt_as_prev": {"occurrence_tilt_r_mean": PREV["occurrence_tilt_r_mean"],
                     "occurrence_tilt_r_sd": PREV["occurrence_tilt_r_sd"]},
    "ALL_as_prev": dict(PREV),
    # the alternative delay SHAPE: this outbreak's own direct onset->report measurement,
    # Ebengo et al. Gamma(shape 5.335, rate 0.620), taken literally for the case channel
    "ebengo_shape": {"__ebengo__": True},
}


def ebengo_run(n, seed, cut0):
    """Replace the case routine delay by Gamma(5.335, 0.620) and keep everything else."""
    rng = np.random.default_rng(seed)
    cuts = {k: cut0 + 7 * k for k in range(5)}
    r = rng.normal(BASE["occurrence_tilt_r_mean"], BASE["occurrence_tilt_r_sd"], n)[:, None]
    u = np.arange(7)[None, :]
    w_u = np.exp(r * u)
    w_u /= w_u.sum(axis=1, keepdims=True)
    q = M.beta_from_mean_conc(rng, BASE["q_cases_mean"], BASE["q_cases_conc"], n)
    Hc = rng.dirichlet(np.array(BASE["H_cases"]) * M.PARAMS["H_cases"]["scale"], n)
    Hcum = np.cumsum(Hc[:, :4], axis=1)
    p = np.zeros((n, 5))
    for k in range(5):
        acc = np.zeros(n)
        for j in range(7):
            t = cuts[k] - j + 0.5
            F = (0.0 if t <= 0 else
                 float(M.gammainc_lower(np.array([5.335]), np.array([0.620 * t]))[0]))
            acc += w_u[:, j] * F
        p[:, k] = (1 - q) * acc + q * (0.0 if k == 0 else Hcum[:, k - 1])
    return p


def summarise(p):
    p = np.maximum.accumulate(np.clip(p, 0, 1), axis=1)
    unrep = 1 - p[:, 0]
    still4 = 1 - p[:, 4]
    return {"unreported_this_week": float(np.median(unrep)),
            "still_unreported_+4": float(np.median(still4)),
            "unreported_90pct": [float(np.percentile(unrep, 5)), float(np.percentile(unrep, 95))]}


def main():
    out = {}
    for name, over in SCEN.items():
        if over.get("__ebengo__"):
            p = ebengo_run(N, M.SEED + 77, BASE["cut0_offset_days"])
            out[name] = {"cases": summarise(p), "deaths": None,
                         "note": ("case routine delay replaced by this outbreak's own direct "
                                  "onset->report gamma; the regime factor is bypassed, so no "
                                  "death row is produced")}
            continue
        P = dict(BASE)
        P.update({k: v for k, v in over.items() if not k.startswith("__")})
        cut0 = P["cut0_offset_days"]
        cuts = {k: cut0 + 7 * k for k in range(5)}
        P_mat, _ = M.run(n_draws=N, seed=M.SEED + 11, P=P, cuts=cuts, keep_diag=False)
        out[name] = {m: summarise(P_mat[m]) for m in ("cases", "deaths")}
        out[name]["changed"] = {k: v for k, v in over.items() if not k.startswith("__")} or "none"
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump({"n_draws": N, "scenarios": out}, fh, indent=1, ensure_ascii=False)
    print("sensitivity ->", os.path.relpath(OUT, os.path.join(HERE, "..", "..")))
    for k, v in out.items():
        c = v.get("cases") or {}
        d = v.get("deaths") or {}
        print("%-32s cases %s / %s   deaths %s / %s" % (
            k,
            ("%.3f" % c["unreported_this_week"]) if c else "   - ",
            ("%.3f" % c["still_unreported_+4"]) if c else "   - ",
            ("%.3f" % d["unreported_this_week"]) if d else "   - ",
            ("%.3f" % d["still_unreported_+4"]) if d else "   - "))


if __name__ == "__main__":
    main()
