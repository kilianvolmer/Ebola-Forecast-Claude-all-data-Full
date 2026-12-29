#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scenario re-runs of the 2026-12-29 backfill nowcast.

Each scenario changes ONE named judgement call (or, for `ALL_as_prev`, every one of them) and
re-runs the same machine.  `ALL_as_prev` is the architecture check: with the 2026-12-22 parameter
set it should reproduce that vintage's published medians to Monte-Carlo noise
(cases 0.905 / 0.080, deaths 0.631 / 0.092).

Run: /usr/bin/python3 -I reasoning/code/2026-12-29_future-underreporting-full_sensitivity.py
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
M = __import__("2026-12-29_future-underreporting-full_model")
FRAME = json.load(open(os.path.join(HERE, "2026-12-29_future-underreporting-full_frame.json"),
                       encoding="utf-8"))

OUT = os.path.join(HERE, "2026-12-29_future-underreporting-full_sensitivity.json")
N = 120_000

BASE = {k: v.get("value") for k, v in M.PARAMS.items()}
PREV = {k: v.get("prev_vintage", v.get("value")) for k, v in M.PARAMS.items()}


def ols_slope(vals):
    """log-linear OLS slope per day of the cohort's seven-day daily line (a REPORT-date slope)."""
    y = [math.log(v) for v in vals]
    n = len(y)
    xb = (n - 1) / 2.0
    yb = sum(y) / n
    sxx = sum((i - xb) ** 2 for i in range(n))
    sxy = sum((i - xb) * (y[i] - yb) for i in range(n))
    return sxy / sxx


COH = {d: FRAME["daily_national_line"][d] for d in FRAME["meta"]["cohort_days"]}
days = sorted(COH)
SLOPE_CASES = ols_slope([COH[d]["new_cases"] for d in days])
SLOPE_DEATHS = ols_slope([COH[d]["day_deaths"] for d in days])
T = FRAME["occurrence_tilt"]
Q = FRAME["burial_queue"]["three_readings_of_the_week_over_week_change_days"]
PREV_CENTRE = sum(PREV["death_to_pm_result_median"]) / 2.0
HALF = (PREV["death_to_pm_result_median"][1] - PREV["death_to_pm_result_median"][0]) / 2.0


def pm_range(delta):
    c = PREV_CENTRE + delta
    return [round(c - HALF, 3), round(c + HALF, 3)]


COMPD = FRAME["composition"]["derivation"]
ANCHOR = FRAME["anchor"]
DB = FRAME["delivered_batch"]
W52 = FRAME["weeks"]["W52_cohort"]
SC = M.PARAMS["regime_log_mean"]["scorecard"]

SCEN = {
    "base": {},
    # ---- cut convention --------------------------------------------------------------------
    "cut0_5_pure": {"cut0_plus1_prob": 0.0, "cut0_minus1_prob": 0.0},
    "cut0_6_pure": {"cut0_plus1_prob": 1.0, "cut0_minus1_prob": 0.0},
    "cut0_4_pure": {"cut0_plus1_prob": 0.0, "cut0_minus1_prob": 1.0},
    "cut0_mixture_as_prev": {"cut0_minus1_prob": PREV["cut0_minus1_prob"]},
    "cut0_minus1_prob_zero": {"cut0_minus1_prob": 0.0},
    "cut0_minus1_prob_double": {"cut0_minus1_prob": 0.12},
    "cut0_plus1_prob_half": {"cut0_plus1_prob": 0.075},
    "cut0_plus1_prob_double": {"cut0_plus1_prob": 0.30},
    # ---- case delay shape / level ------------------------------------------------------------
    "fast_cases": {"case_onset_to_specimen_median_logmean": float(np.log(4.4 * 0.75))},
    "slow_cases": {"case_onset_to_specimen_median_logmean": float(np.log(4.4 * 1.25))},
    "slow_aggregation": {"case_specimen_to_count_median": [0.80, 2.40]},
    "aggregation_sdlog_as_prev": {"case_specimen_to_count_sdlog":
                                  PREV["case_specimen_to_count_sdlog"]},
    "aggregation_sdlog_wider": {"case_specimen_to_count_sdlog": [0.55, 1.30]},
    # ---- batch channel ------------------------------------------------------------------------
    "no_batch": {"q_cases_mean": 0.0, "q_deaths_mean": 0.0},
    "big_batch": {"q_cases_mean": 0.300, "q_deaths_mean": 0.400},
    # the batch channel measured DIRECTLY from the cumulative-vs-daily-line gap over the 46
    # observed day-pairs: 35 cases and 18 deaths in all, i.e. a weekly rate against this week's
    # cohort.  A strict LOWER bound on q, because late routine confirmations are folded into the
    # published "new confirmed cases" line and never appear as a gap.
    "q_at_observed_silent_gap_rate": {
        "q_cases_mean": FRAME["batch_screen_silent_restatements"]["implied_batch_cases_per_week"]
        / (W52["cases_announced_new"]
           + FRAME["batch_screen_silent_restatements"]["implied_batch_cases_per_week"]),
        "q_deaths_mean": FRAME["batch_screen_silent_restatements"]["implied_batch_deaths_per_week"]
        / (W52["deaths_announced_new"]
           + FRAME["batch_screen_silent_restatements"]["implied_batch_deaths_per_week"])},
    # the ONE observed delivery, taken as if it were the steady weekly rate
    "q_at_delivered_kayna_alimbongo_rate": {
        "q_cases_mean": DB["cases_added"] / (W52["cases_announced_new"] + DB["cases_added"]),
        "q_deaths_mean": DB["deaths_added"] / (W52["deaths_announced_new"] + DB["deaths_added"])},
    "q_deaths_at_unattributed_ituri_share": {"q_deaths_mean": 493.0 / ANCHOR["deaths"]},
    "q_deaths_at_who_upper_anchor": {"q_deaths_mean": 0.370},
    "q_cases_at_who_upper_anchor": {"q_cases_mean": 0.324},
    "q_deaths_as_prev": {"q_deaths_mean": PREV["q_deaths_mean"]},
    # ---- occurrence profile --------------------------------------------------------------------
    "flat_growth": {"occurrence_tilt_r_mean": 0.0, "occurrence_tilt_r_sd": 0.0},
    "tilt_W52_vs_W51_announced_cases":
        {"occurrence_tilt_r_mean": T["W52_vs_W51_announced_new_cases"]},
    "tilt_W52_vs_W51_announced_deaths":
        {"occurrence_tilt_r_mean": T["W52_vs_W51_announced_new_deaths"]},
    "tilt_W52_vs_W51_cumulative_cases":
        {"occurrence_tilt_r_mean": T["W52_vs_W51_cumulative_delta_cases"]},
    "tilt_W52_vs_W51_cumulative_deaths":
        {"occurrence_tilt_r_mean": T["W52_vs_W51_cumulative_delta_deaths"]},
    "tilt_W51_vs_W50_cases": {"occurrence_tilt_r_mean": T["W51_vs_W50_complete_cases"]},
    "tilt_W51_vs_W50_deaths": {"occurrence_tilt_r_mean": T["W51_vs_W50_complete_deaths"]},
    "tilt_mean_cases_three_readings": {"occurrence_tilt_r_mean": T["mean_cases_three_readings"]},
    "tilt_mean_deaths_uncontaminated":
        {"occurrence_tilt_r_mean": T["mean_deaths_excluding_harmonisation_contaminated_reading"]},
    "tilt_epiforecasts_latest": {"occurrence_tilt_r_mean": T["epiforecasts"]["midpoint_30pct"]},
    "tilt_epiforecasts_lower": {"occurrence_tilt_r_mean": T["epiforecasts"]["latest_growth_30pct"][0]},
    "tilt_epiforecasts_upper": {"occurrence_tilt_r_mean": T["epiforecasts"]["latest_growth_30pct"][1]},
    # OLS log-linear slope of the cohort's OWN daily line; a REPORT-date slope, not an occurrence
    # slope, hence a scenario rather than the base case
    "tilt_intraweek_reported_cases": {"occurrence_tilt_r_mean": SLOPE_CASES},
    "tilt_intraweek_reported_deaths": {"occurrence_tilt_r_mean": SLOPE_DEATHS},
    # ---- single-parameter unwinds to the 2026-12-22 vintage -------------------------------------
    "regime_as_prev": {"regime_log_mean": PREV["regime_log_mean"]},
    "w_pm_as_prev": {"w_pm_mean": PREV["w_pm_mean"]},
    "w_cte_as_prev": {"w_cte_mean": PREV["w_cte_mean"]},
    "conc_as_prev": {"w_pm_conc": PREV["w_pm_conc"], "w_cte_conc": PREV["w_cte_conc"]},
    "H_as_prev": {"H_deaths": PREV["H_deaths"], "H_cases": PREV["H_cases"]},
    "death_pm_as_prev": {"death_to_pm_result_median": PREV["death_to_pm_result_median"]},
    "tilt_as_prev": {"occurrence_tilt_r_mean": PREV["occurrence_tilt_r_mean"]},
    "ALL_as_prev": dict(PREV),
    # ---- the three readings of this week's own burial-queue measurement --------------------------
    "death_pm_queue_ituri_only":
        {"death_to_pm_result_median": pm_range(Q["ituri_only_augmented_both_weeks"])},
    "death_pm_queue_two_province_augmented":
        {"death_to_pm_result_median": pm_range(Q["two_province_augmented_both_weeks"])},
    "death_pm_queue_excl_deepest_row":
        {"death_to_pm_result_median":
            pm_range(FRAME["burial_queue"]["two_province_cohort_excl_deepest_row"]["change_days"])},
    "death_pm_queue_unchanged_from_prev": {"death_to_pm_result_median": pm_range(0.0)},
    # ---- the alternative readings of this week's composition --------------------------------------
    "w_pm_at_cohort_complete": {"w_pm_mean": COMPD["cohort_complete"]["w_pm"]},
    "w_pm_at_pooled": {"w_pm_mean": COMPD["pooled_cohort_plus_W51_complete"]["w_pm"]},
    "w_pm_at_complete_prev_week": {"w_pm_mean": FRAME["composition"]["W51_complete"]["w_pm"]},
    "w_cte_at_cohort_complete": {"w_cte_mean": COMPD["cohort_complete"]["w_cte"]},
    "w_cte_at_pooled": {"w_cte_mean": COMPD["pooled_cohort_plus_W51_complete"]["w_cte"]},
    "w_cte_at_complete_prev_week": {"w_cte_mean": FRAME["composition"]["W51_complete"]["w_cte"]},
    "w_cte_at_who_six_in_ten": {"w_cte_mean": 0.400},
    "composition_cohort_only": {"w_pm_mean": COMPD["cohort_complete"]["w_pm"],
                                "w_cte_mean": COMPD["cohort_complete"]["w_cte"]},
    # ---- the regime scorecard, unwound line by line -------------------------------------------------
    "regime_at_zero": {"regime_log_mean": 0.0},
    "regime_without_security_line":
        {"regime_log_mean": BASE["regime_log_mean"] - SC["g_security_and_stoppage"]},
    "regime_without_alert_line":
        {"regime_log_mean": BASE["regime_log_mean"] - SC["d_alert_table_and_investigation"]},
    "regime_without_peripheral_lab_line":
        {"regime_log_mean": BASE["regime_log_mean"]
         - SC["c_peripheral_laboratory_and_sampling_network"]},
    "regime_laboratory_lines_only":
        {"regime_log_mean": SC["a_testing_volume_and_yield"] + SC["b_measured_specimen_pending"]
         + SC["c_peripheral_laboratory_and_sampling_network"]},
    "regime_sd_narrow": {"regime_log_sd": 0.140},
    "regime_sd_wide": {"regime_log_sd": 0.190},
    # ---- the alternative delay SHAPE: this outbreak's own direct onset->report measurement ---------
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
            "unreported_90pct": [float(np.percentile(unrep, 5)),
                                 float(np.percentile(unrep, 95))]}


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
            "published_2026_12_22": {"cases": [0.905, 0.080], "deaths": [0.631, 0.092]}}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump({"meta": meta, "scenarios": out}, fh, indent=1, ensure_ascii=False)
    print("sensitivity ->", os.path.relpath(OUT, REPO), "(%d scenarios)" % len(out))
    print("intraweek reported-line OLS slopes: cases %+.5f/day, deaths %+.5f/day"
          % (SLOPE_CASES, SLOPE_DEATHS))
    for k, v in out.items():
        c = v.get("cases") or {}
        d = v.get("deaths") or {}
        print("%-44s cases %s / %s   deaths %s / %s" % (
            k,
            ("%.3f" % c["unreported_this_week"]) if c else "   - ",
            ("%.3f" % c["still_unreported_+4"]) if c else "   - ",
            ("%.3f" % d["unreported_this_week"]) if d else "   - ",
            ("%.3f" % d["still_unreported_+4"]) if d else "   - "))


if __name__ == "__main__":
    main()
