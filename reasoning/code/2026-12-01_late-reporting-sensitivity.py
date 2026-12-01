#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scenario re-runs of the 2026-12-01 backfill nowcast.

Each scenario changes ONE named judgement call (or, for `ALL_as_prev`, every one of them including
the cut mixture) and re-runs the same machine.  `ALL_as_prev` is the architecture check: it should
reproduce the 2026-11-24 published medians to Monte-Carlo noise.

Run: /usr/bin/python3 -I reasoning/code/2026-12-01_late-reporting-sensitivity.py
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
M = __import__("2026-12-01_late-reporting-model")

OUT = os.path.join(HERE, "2026-12-01_late-reporting-sensitivity.json")
N = 120_000

BASE = {k: v.get("value") for k, v in M.PARAMS.items()}
PREV = {k: v.get("prev_vintage", v.get("value")) for k, v in M.PARAMS.items()}
# `cut0_plus1_prob` is new this vintage and its prev_vintage entry is 0.0, which is exactly the
# previous vintage's convention once its own (now-disproved) cut0_minus1_prob mixture is removed.
# ALL_as_prev therefore runs the 2026-11-24 parameter set at a pure cut_0 = 5, which is what that
# vintage published as `cut0_5_pure` (cases 0.898 / 0.072, deaths 0.617 / 0.085).

SCEN = {
    "base": {},
    # ---- cut convention: still the vintage's dominant judgement call -------------------------
    "cut0_5_pure": {"cut0_plus1_prob": 0.0},
    "cut0_6_pure": {"cut0_plus1_prob": 1.0},
    "cut0_4_pure": {"cut0_offset_days": 4, "cut0_plus1_prob": 0.0},
    "cut0_plus1_prob_half": {"cut0_plus1_prob": 0.50},
    # ---- case delay shape / level -------------------------------------------------------------
    "fast_cases": {"case_onset_to_specimen_median_logmean": float(np.log(4.4 * 0.75))},
    "slow_cases": {"case_onset_to_specimen_median_logmean": float(np.log(4.4 * 1.25))},
    "slow_aggregation": {"case_specimen_to_count_median": [0.80, 2.40]},
    # ---- batch channel -------------------------------------------------------------------------
    "no_batch": {"q_cases_mean": 0.0, "q_deaths_mean": 0.0},
    "big_batch": {"q_cases_mean": 0.300, "q_deaths_mean": 0.400},
    "q_deaths_at_harmonisation_rate": {"q_deaths_mean": 0.084},
    "q_deaths_at_who_upper_anchor": {"q_deaths_mean": 0.370},
    # ---- occurrence profile ----------------------------------------------------------------------
    "flat_growth": {"occurrence_tilt_r_mean": 0.0, "occurrence_tilt_r_sd": 0.0},
    "tilt_W48_vs_W47_cases": {"occurrence_tilt_r_mean": 0.00796},
    "tilt_W48_vs_W47_deaths": {"occurrence_tilt_r_mean": 0.00643},
    "tilt_W47_vs_W46_cases": {"occurrence_tilt_r_mean": 0.00383},
    "tilt_epiforecasts_latest": {"occurrence_tilt_r_mean": -0.0015},
    # OLS log-linear slope of the cohort's OWN daily confirmation line (69, 66, 68, 87, 78,
    # 64, 48) = -0.03618/day; a result-date slope, not an occurrence slope, hence a scenario
    "tilt_intraweek_reported_line": {"occurrence_tilt_r_mean": -0.03618},
    "tilt_intraweek_reported_deaths": {"occurrence_tilt_r_mean": -0.03782},
    # ---- single-parameter unwinds to the 2026-11-24 vintage -------------------------------------
    "regime_as_prev": {"regime_log_mean": PREV["regime_log_mean"]},
    "w_pm_as_prev": {"w_pm_mean": PREV["w_pm_mean"]},
    "w_cte_as_prev": {"w_cte_mean": PREV["w_cte_mean"]},
    "q_as_prev": {"q_cases_mean": PREV["q_cases_mean"], "q_deaths_mean": PREV["q_deaths_mean"]},
    "H_as_prev": {"H_deaths": PREV["H_deaths"], "H_cases": PREV["H_cases"]},
    "death_pm_as_prev": {"death_to_pm_result_median": PREV["death_to_pm_result_median"],
                         "death_to_pm_result_sdlog": PREV["death_to_pm_result_sdlog"]},
    "conc_as_prev": {"w_pm_conc": PREV["w_pm_conc"], "w_cte_conc": PREV["w_cte_conc"]},
    "ALL_as_prev": dict(PREV),
    # ---- alternative readings of this week's own measurements ------------------------------------
    # the Ituri-only queue, taken as a RATIO move instead of an absolute one: mean of ratios
    # 0.919 -> 1.746 is +90%, pooled 0.390 -> 0.805 is +106%
    "death_pm_queue_ratio_meanratio": {"death_to_pm_result_median": [3.90, 10.07]},
    "death_pm_queue_ratio_pooled": {"death_to_pm_result_median": [4.22, 10.91]},
    "death_pm_no_queue_move": {"death_to_pm_result_median": [2.05, 5.30]},
    "w_pm_at_cohort_reading": {"w_pm_mean": 0.3271},
    "w_pm_at_pooled_reading": {"w_pm_mean": 0.3373},
    "w_cte_at_cohort_reading": {"w_cte_mean": 0.3720},
    "w_cte_at_pooled_reading": {"w_cte_mean": 0.3585},
    "w_cte_at_who_two_thirds": {"w_cte_mean": 0.333},
    # the regime scorecard, unwound: what the headline would be with no regime move at all
    "regime_at_zero": {"regime_log_mean": 0.0},
    "regime_lab_lines_only": {"regime_log_mean": 0.026},
    # the alternative delay SHAPE: this outbreak's own direct onset->report measurement,
    # Ebengo et al. Gamma(shape 5.335, rate 0.620), taken literally for the case channel
    "ebengo_shape": {"__ebengo__": True},
}


def ebengo_run(n, seed, cut0, plus1):
    """Replace the case routine delay by Gamma(5.335, 0.620) and keep everything else."""
    rng = np.random.default_rng(seed)
    c0 = np.where(rng.random(n) < plus1, cut0 + 1.0, float(cut0))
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
            t = c0 + 7 * k - j + 0.5
            F = np.zeros(n)
            pos = t > 0
            if np.any(pos):
                F[pos] = M.gammainc_lower(np.array([5.335]), 0.620 * t[pos])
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
            p = ebengo_run(N, M.SEED + 77, BASE["cut0_offset_days"], BASE["cut0_plus1_prob"])
            out[name] = {"cases": summarise(p), "deaths": None,
                         "note": ("case routine delay replaced by this outbreak's own direct "
                                  "onset->report gamma; the regime factor is bypassed, so no "
                                  "death row is produced")}
            continue
        P = dict(BASE)
        P.update({k: v for k, v in over.items() if not k.startswith("__")})
        P_mat, _ = M.run(n_draws=N, seed=M.SEED + 11, P=P, keep_diag=False)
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
