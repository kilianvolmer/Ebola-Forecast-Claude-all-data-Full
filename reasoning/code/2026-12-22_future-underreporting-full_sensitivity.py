#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scenario re-runs of the 2026-12-22 backfill nowcast.

Each scenario changes ONE named judgement call (or, for `ALL_as_prev`, every one of them) and
re-runs the same machine.  `ALL_as_prev` is the architecture check: with the 2026-12-15 parameter
set it should reproduce that vintage's published medians to Monte-Carlo noise
(cases 0.902 / 0.078, deaths 0.623 / 0.088) - note that `prev_vintage` for cut0_minus1_prob is
0.00, so ALL_as_prev also restores that vintage's two-point cut mixture.

Run: /usr/bin/python3 -I reasoning/code/2026-12-22_future-underreporting-full_sensitivity.py
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
M = __import__("2026-12-22_future-underreporting-full_model")
FRAME = json.load(open(os.path.join(HERE, "2026-12-22_future-underreporting-full_frame.json"),
                       encoding="utf-8"))

OUT = os.path.join(HERE, "2026-12-22_future-underreporting-full_sensitivity.json")
N = 120_000

BASE = {k: v.get("value") for k, v in M.PARAMS.items()}
PREV = {k: v.get("prev_vintage", v.get("value")) for k, v in M.PARAMS.items()}


def ols_slope(vals):
    """log-linear OLS slope per day of the cohort's six-day daily line (a REPORT-date slope)."""
    y = [math.log(v) for v in vals]
    n = len(y)
    xb = (n - 1) / 2.0
    yb = sum(y) / n
    sxx = sum((i - xb) ** 2 for i in range(n))
    sxy = sum((i - xb) * (y[i] - yb) for i in range(n))
    return sxy / sxx


COH = {d: FRAME["daily_line"][d] for d in FRAME["frame"]["cohort_days"] if d in FRAME["daily_line"]}
days = sorted(COH)
SLOPE_CASES = ols_slope([COH[d]["new_cases"] for d in days])
SLOPE_DEATHS = ols_slope([COH[d]["day_deaths"] for d in days])
T = FRAME["occurrence_tilt_readings"]
Q = FRAME["burial_queue"]["three_readings_of_the_week_over_week_change_days"]
PREV_CENTRE = sum(PREV["death_to_pm_result_median"]) / 2.0
HALF = (PREV["death_to_pm_result_median"][1] - PREV["death_to_pm_result_median"][0]) / 2.0


def pm_range(delta):
    c = PREV_CENTRE + delta
    return [round(c - HALF, 3), round(c + HALF, 3)]


COMPD = FRAME["composition"]["derivation"]
ANCHOR = FRAME["frame"]["anchor"]

SCEN = {
    "base": {},
    # ---- cut convention ------------------------------------------------------------------------
    "cut0_5_pure": {"cut0_plus1_prob": 0.0, "cut0_minus1_prob": 0.0},
    "cut0_6_pure": {"cut0_plus1_prob": 1.0, "cut0_minus1_prob": 0.0},
    "cut0_4_pure": {"cut0_plus1_prob": 0.0, "cut0_minus1_prob": 1.0},
    "cut0_two_point_as_prev": {"cut0_minus1_prob": 0.0},
    "cut0_minus1_prob_double": {"cut0_minus1_prob": 0.20},
    "cut0_minus1_prob_half": {"cut0_minus1_prob": 0.05},
    "cut0_plus1_prob_half": {"cut0_plus1_prob": 0.075},
    "cut0_plus1_prob_double": {"cut0_plus1_prob": 0.30},
    # ---- case delay shape / level ----------------------------------------------------------------
    "fast_cases": {"case_onset_to_specimen_median_logmean": float(np.log(4.4 * 0.75))},
    "slow_cases": {"case_onset_to_specimen_median_logmean": float(np.log(4.4 * 1.25))},
    "slow_aggregation": {"case_specimen_to_count_median": [0.80, 2.40]},
    "narrow_aggregation_sdlog": {"case_specimen_to_count_sdlog": [0.55, 1.05]},
    # ---- batch channel ----------------------------------------------------------------------------
    "no_batch": {"q_cases_mean": 0.0, "q_deaths_mean": 0.0},
    "big_batch": {"q_cases_mean": 0.300, "q_deaths_mean": 0.400},
    "q_deaths_at_observed_harmonisation_share": {"q_deaths_mean": 314.0 / 5372.0},
    "q_deaths_at_unattributed_ituri_share": {"q_deaths_mean": 493.0 / ANCHOR["deaths"]},
    "q_deaths_at_who_upper_anchor": {"q_deaths_mean": 0.370},
    "q_cases_at_who_upper_anchor": {"q_cases_mean": 0.324},
    # ---- occurrence profile ------------------------------------------------------------------------
    "flat_growth": {"occurrence_tilt_r_mean": 0.0, "occurrence_tilt_r_sd": 0.0},
    "tilt_W51_vs_W50_cases": {"occurrence_tilt_r_mean": T["W51_vs_W50_mon_sat_cases"]},
    "tilt_W51_vs_W50_deaths": {"occurrence_tilt_r_mean": T["W51_vs_W50_mon_sat_deaths"]},
    "tilt_W50_vs_W49_cases": {"occurrence_tilt_r_mean": T["W50_vs_W49_complete_cases"]},
    "tilt_W50_vs_W49_deaths": {"occurrence_tilt_r_mean": T["W50_vs_W49_complete_deaths"]},
    "tilt_mean_of_four_readings": {"occurrence_tilt_r_mean": T["mean_of_four_report_date_readings"]},
    "tilt_epiforecasts_latest": {"occurrence_tilt_r_mean": T["epiforecasts_midpoint_30pct"]},
    # OLS log-linear slope of the cohort's OWN daily line; a REPORT-date slope, not an occurrence
    # slope, hence a scenario rather than the base case
    "tilt_intraweek_reported_cases": {"occurrence_tilt_r_mean": SLOPE_CASES},
    "tilt_intraweek_reported_deaths": {"occurrence_tilt_r_mean": SLOPE_DEATHS},
    # ---- single-parameter unwinds to the 2026-12-15 vintage ---------------------------------------
    "regime_as_prev": {"regime_log_mean": PREV["regime_log_mean"]},
    "w_pm_as_prev": {"w_pm_mean": PREV["w_pm_mean"]},
    "w_cte_as_prev": {"w_cte_mean": PREV["w_cte_mean"]},
    "q_as_prev": {"q_cases_mean": PREV["q_cases_mean"], "q_deaths_mean": PREV["q_deaths_mean"]},
    "H_as_prev": {"H_deaths": PREV["H_deaths"], "H_cases": PREV["H_cases"]},
    "death_pm_as_prev": {"death_to_pm_result_median": PREV["death_to_pm_result_median"]},
    "regime_sd_as_prev": {"regime_log_sd": PREV["regime_log_sd"]},
    "tilt_as_prev": {"occurrence_tilt_r_mean": PREV["occurrence_tilt_r_mean"]},
    "ALL_as_prev": dict(PREV),
    # ---- the three readings of this week's own burial-queue measurement -----------------------------
    "death_pm_queue_ituri_only":
        {"death_to_pm_result_median": pm_range(Q["ituri_only_augmented_both_weeks"])},
    "death_pm_queue_two_province_strict":
        {"death_to_pm_result_median": pm_range(Q["two_province_strict_both_weeks"])},
    "death_pm_queue_excl_deepest_row":
        {"death_to_pm_result_median":
            pm_range(FRAME["burial_queue"]["two_province_cohort_excl_deepest_row"]["change_days"])},
    "death_pm_queue_unchanged_from_prev": {"death_to_pm_result_median": pm_range(0.0)},
    # ---- the alternative readings of this week's composition ----------------------------------------
    "w_pm_at_cohort_corrected": {"w_pm_mean": COMPD["cohort_corrected"]["w_pm"]},
    "w_pm_at_cohort_raw": {"w_pm_mean": COMPD["cohort_raw"]["w_pm"]},
    "w_pm_at_pooled": {"w_pm_mean": COMPD["pooled_cohort_plus_complete_prev_week"]["w_pm"]},
    "w_pm_at_complete_prev_week": {"w_pm_mean": FRAME["composition"]["W50_complete"]["w_pm"]},
    "w_cte_at_cohort_corrected": {"w_cte_mean": COMPD["cohort_corrected"]["w_cte"]},
    "w_cte_at_cohort_raw": {"w_cte_mean": COMPD["cohort_raw"]["w_cte"]},
    "w_cte_at_pooled": {"w_cte_mean": COMPD["pooled_cohort_plus_complete_prev_week"]["w_cte"]},
    "w_cte_at_complete_prev_week": {"w_cte_mean": FRAME["composition"]["W50_complete"]["w_cte"]},
    "w_cte_at_who_six_in_ten": {"w_cte_mean": 0.400},
    "composition_full_correction": {
        "w_pm_mean": COMPD["cohort_raw"]["w_pm"] + COMPD["mean_correction_over_W48_W49_W50"]["w_pm"],
        "w_cte_mean": COMPD["cohort_raw"]["w_cte"] + COMPD["mean_correction_over_W48_W49_W50"]["w_cte"]},
    "composition_no_correction": {"w_pm_mean": COMPD["cohort_raw"]["w_pm"],
                                  "w_cte_mean": COMPD["cohort_raw"]["w_cte"]},
    # ---- the regime scorecard, unwound line by line --------------------------------------------------
    "regime_at_zero": {"regime_log_mean": 0.0},
    "regime_laboratory_lines_only": {"regime_log_mean": -0.005 - 0.001 + 0.005},
    "regime_security_line_only": {"regime_log_mean": 0.014},
    "regime_without_contact_line": {"regime_log_mean": 0.027 - 0.008},
    "regime_without_observability_line": {"regime_log_mean": 0.027 - 0.005},
    # ---- the alternative delay SHAPE: this outbreak's own direct onset->report measurement ----------
    "ebengo_shape": {"__ebengo__": True},
}


def ebengo_run(n, seed):
    """Replace the case routine delay by Gamma(5.335, 0.620) and keep everything else."""
    rng = np.random.default_rng(seed)
    u_ = rng.random(n)
    base = float(BASE["cut0_offset_days"])
    c0 = np.where(u_ < BASE["cut0_minus1_prob"], base - 1.0,
                  np.where(u_ < BASE["cut0_minus1_prob"] + BASE["cut0_plus1_prob"],
                           base + 1.0, base))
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
    late1 = p[:, 1] - p[:, 0]
    return {"unreported_this_week": float(np.median(unrep)),
            "still_unreported_+4": float(np.median(still4)),
            "late_report_+1": float(np.median(late1)),
            "unreported_90pct": [float(np.percentile(unrep, 5)), float(np.percentile(unrep, 95))]}


def main():
    out = {}
    for name, over in SCEN.items():
        if over.get("__ebengo__"):
            p = ebengo_run(N, M.SEED + 77)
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
    meta = {"n_draws": N,
            "intraweek_reported_slopes_per_day": {"cases": SLOPE_CASES, "deaths": SLOPE_DEATHS},
            "burial_queue_readings_days": Q,
            "death_to_pm_centre_prev": PREV_CENTRE,
            "death_to_pm_centre_base": sum(BASE["death_to_pm_result_median"]) / 2.0,
            "published_2026_12_15": {"cases": [0.902, 0.078], "deaths": [0.623, 0.088]}}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump({"meta": meta, "scenarios": out}, fh, indent=1, ensure_ascii=False)
    print("sensitivity ->", os.path.relpath(OUT, REPO))
    print("intraweek reported-line OLS slopes: cases %+.5f/day, deaths %+.5f/day"
          % (SLOPE_CASES, SLOPE_DEATHS))
    for k, v in out.items():
        c = v.get("cases") or {}
        d = v.get("deaths") or {}
        print("%-42s cases %s / %s   deaths %s / %s" % (
            k,
            ("%.3f" % c["unreported_this_week"]) if c else "   - ",
            ("%.3f" % c["still_unreported_+4"]) if c else "   - ",
            ("%.3f" % d["unreported_this_week"]) if d else "   - ",
            ("%.3f" % d["still_unreported_+4"]) if d else "   - "))


if __name__ == "__main__":
    main()
