#!/usr/bin/env python3
"""Scenario re-runs of the 2026-10-06 backfill nowcast.

Each scenario changes ONE named judgement call of the model's PARAMS (or the cut
convention) and reports the medians of unreported_this_week and
still_unreported_+4.  Nothing here is written to the deliverable CSV.
"""
import copy, json, os
import numpy as np

import importlib.util
CODE = "/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/code"
spec = importlib.util.spec_from_file_location(
    "m", os.path.join(CODE, "2026-10-06_future-underreporting-full_model.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

BASE = copy.deepcopy(M.PARAMS)
N = 120_000


def run(label, mutate=None, cuts=None):
    M.PARAMS = copy.deepcopy(BASE)
    if mutate:
        mutate(M.PARAMS)
    M.CUTS = cuts or {k: M.PARAMS["cut0_offset_days"]["value"] + 7 * k for k in range(5)}
    rng = np.random.default_rng(M.SEED)
    out, _ = M.draw_chunk(rng, N)
    res = {}
    for m, p in out.items():
        p = np.maximum.accumulate(np.clip(p, 0, 1), axis=1)
        res[m] = {"unreported_this_week": round(float(np.median(1 - p[:, 0])), 3),
                  "still_unreported_+4": round(float(np.median(1 - p[:, 4])), 3),
                  "late_+1": round(float(np.median(np.diff(p, axis=1)[:, 0])), 3)}
    return label, res


SC = [
    run("base"),
    run("cut0_6  Sunday 2026-10-04 data day also inside the week", cuts={k: 6 + 7 * k for k in range(5)}),
    run("cut0_4  only the anchor data day Fri 2026-10-02 counted", cuts={k: 4 + 7 * k for k in range(5)}),
    run("fast_cases  onset->specimen anchor 25% lower",
        lambda P: P.__setitem__("case_onset_to_specimen_median_logmean",
                                {**P["case_onset_to_specimen_median_logmean"],
                                 "value": np.log(4.6 * 0.75)})),
    run("slow_cases  onset->specimen anchor 25% higher",
        lambda P: P.__setitem__("case_onset_to_specimen_median_logmean",
                                {**P["case_onset_to_specimen_median_logmean"],
                                 "value": np.log(4.6 * 1.25)})),
    run("no_batch  harmonisation channel off (q = 0)",
        lambda P: [P.__setitem__("q_cases_mean", {**P["q_cases_mean"], "value": 1e-6}),
                   P.__setitem__("q_deaths_mean", {**P["q_deaths_mean"], "value": 1e-6})]),
    run("big_batch  harmonisation channel doubled",
        lambda P: [P.__setitem__("q_cases_mean", {**P["q_cases_mean"], "value": 0.30}),
                   P.__setitem__("q_deaths_mean", {**P["q_deaths_mean"], "value": 0.35})]),
    run("flat_growth  no occurrence tilt",
        lambda P: P.__setitem__("occurrence_tilt_r_mean",
                                {**P["occurrence_tilt_r_mean"], "value": 0.0})),
    run("w_cte_as_prev  intra-CTE share back at the 2026-09-29 value 0.36",
        lambda P: P.__setitem__("w_cte_mean", {**P["w_cte_mean"], "value": 0.36})),
    run("q_as_prev  q back at the 2026-09-29 values (0.110 / 0.155)",
        lambda P: [P.__setitem__("q_cases_mean", {**P["q_cases_mean"], "value": 0.110}),
                   P.__setitem__("q_deaths_mean", {**P["q_deaths_mean"], "value": 0.155})]),
    # --- architecture check: every judgement call reset to the 2026-09-29 vintage.
    # Run on THIS week's cut convention (which is the same, cut_0 = 5), it should
    # reproduce that vintage's published medians (cases 0.894, deaths 0.530).
    run("ALL_as_prev  every parameter at its 2026-09-29 value",
        lambda P: [P.__setitem__("w_pm_mean", {**P["w_pm_mean"], "value": 0.305}),
                   P.__setitem__("w_cte_mean", {**P["w_cte_mean"], "value": 0.36}),
                   P.__setitem__("q_cases_mean", {**P["q_cases_mean"], "value": 0.110}),
                   P.__setitem__("q_deaths_mean", {**P["q_deaths_mean"], "value": 0.155}),
                   P.__setitem__("q_cases_conc", {**P["q_cases_conc"], "value": 28}),
                   P.__setitem__("q_deaths_conc", {**P["q_deaths_conc"], "value": 25}),
                   P.__setitem__("H_cases", {**P["H_cases"],
                                             "value": [0.26, 0.25, 0.17, 0.12, 0.20], "scale": 14}),
                   P.__setitem__("H_deaths", {**P["H_deaths"],
                                              "value": [0.22, 0.23, 0.18, 0.13, 0.24], "scale": 13}),
                   P.__setitem__("occurrence_tilt_r_mean",
                                 {**P["occurrence_tilt_r_mean"], "value": -0.010}),
                   P.__setitem__("occurrence_tilt_r_sd",
                                 {**P["occurrence_tilt_r_sd"], "value": 0.020}),
                   P.__setitem__("regime_log_mean", {**P["regime_log_mean"], "value": 0.0}),
                   P.__setitem__("regime_log_sd", {**P["regime_log_sd"], "value": 0.14}),
                   P.__setitem__("regime_clip", {**P["regime_clip"], "value": [0.70, 1.45]}),
                   P.__setitem__("death_to_pm_result_median",
                                 {**P["death_to_pm_result_median"], "value": [1.5, 3.4]})]),
]

OUT = os.path.join(CODE, "2026-10-06_future-underreporting-full_sensitivity.json")
json.dump({"n_draws_per_scenario": N, "scenarios": dict(SC)}, open(OUT, "w"), indent=1)
print("wrote", OUT)
print(f"{'scenario':62s} {'cases u0/s4':>16s}  {'deaths u0/s4':>16s}")
for label, r in SC:
    print(f"{label:62s} {r['cases']['unreported_this_week']:.3f}/"
          f"{r['cases']['still_unreported_+4']:.3f}      "
          f"{r['deaths']['unreported_this_week']:.3f}/{r['deaths']['still_unreported_+4']:.3f}")
