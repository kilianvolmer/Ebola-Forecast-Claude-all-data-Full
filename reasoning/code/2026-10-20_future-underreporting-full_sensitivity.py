#!/usr/bin/env python3
"""
Sensitivity / scenario re-runs for the 2026-10-20 reporting-delay nowcast.

Each scenario changes exactly one named judgement call (or, for ALL_as_prev,
every one of them at once) and re-runs the same estimator.  Results are medians
of `unreported_this_week` and `still_unreported_+4`.

`ALL_as_prev` is the ARCHITECTURE CHECK: with every parameter - including the cut
convention - reset to its 2026-10-13 value, the model must reproduce that
vintage's published medians (cases 0.894 / 0.049, deaths 0.572 / 0.040) to
Monte-Carlo noise, which shows that this week's movement comes from the named
parameter updates and not from a code change.

`cut0_5` is the VINTAGE-COMPARABLE number: it applies the "last SitRep PUBLISHED
on or before current_week_ending" convention (data day Sat 2026-10-17) instead of
"as of the anchor" (data day Sun 2026-10-18).
"""
import json
import os

import numpy as np
from scipy.stats import gamma as gamma_dist

import importlib.util

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-20_future-underreporting-full"
OUT = os.path.join(CODE, f"{TAG}_sensitivity.json")

spec = importlib.util.spec_from_file_location("mdl", os.path.join(CODE, f"{TAG}_model.py"))
mdl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mdl)

N = 120_000
BASE = {k: v.get("value") for k, v in mdl.PARAMS.items()}
PREV = {k: v.get("prev_vintage", v.get("value")) for k, v in mdl.PARAMS.items()}


def cuts_from(off):
    return {k: off + 7 * k for k in range(5)}


def summarise(P, cuts, seed):
    pm, _ = mdl.run(n_draws=N, seed=seed, P=P, cuts=cuts)
    res = mdl.deliverables(pm)
    return {m: {"unreported_this_week": round(float(np.median(res[m]["unreported_this_week"])), 4),
                "still_plus4": round(float(np.median(res[m]["still"][:, 3])), 4),
                "late": [round(float(np.median(res[m]["late"][:, k])), 4) for k in range(4)]}
            for m in res}


def scen(**over):
    P = dict(BASE)
    P.update(over)
    return P


SCENARIOS = {
    "base": (BASE, cuts_from(BASE["cut0_offset_days"])),

    # ---- the cut convention, the largest arithmetic lever
    "cut0_5_publication_convention": (BASE, cuts_from(5)),
    "cut0_7_notional_extra_day": (BASE, cuts_from(7)),

    # ---- case delay level
    "fast_cases": (scen(case_onset_to_specimen_median_logmean=float(np.log(4.4 * 0.75))),
                   cuts_from(6)),
    "slow_cases": (scen(case_onset_to_specimen_median_logmean=float(np.log(4.4 * 1.25))),
                   cuts_from(6)),

    # ---- harmonisation channel
    "no_batch": (scen(q_cases_mean=0.0, q_deaths_mean=0.0), cuts_from(6)),
    "big_batch": (scen(q_cases_mean=0.28, q_deaths_mean=0.33), cuts_from(6)),

    # ---- occurrence tilt
    "flat_growth": (scen(occurrence_tilt_r_mean=0.0, occurrence_tilt_r_sd=0.0), cuts_from(6)),

    # ---- each judgement call back at its 2026-10-13 value, one at a time
    "w_pm_as_prev": (scen(w_pm_mean=PREV["w_pm_mean"], w_pm_conc=PREV["w_pm_conc"]), cuts_from(6)),
    "w_cte_as_prev": (scen(w_cte_mean=PREV["w_cte_mean"]), cuts_from(6)),
    "q_as_prev": (scen(q_cases_mean=PREV["q_cases_mean"], q_deaths_mean=PREV["q_deaths_mean"]),
                  cuts_from(6)),
    "H_as_prev": (scen(H_cases=PREV["H_cases"], H_deaths=PREV["H_deaths"]), cuts_from(6)),
    "tilt_as_prev": (scen(occurrence_tilt_r_mean=PREV["occurrence_tilt_r_mean"]), cuts_from(6)),

    # ---- architecture check
    "ALL_as_prev": (PREV, cuts_from(PREV["cut0_offset_days"])),
}


def main():
    out = {}
    for i, (name, (P, cuts)) in enumerate(SCENARIOS.items()):
        out[name] = summarise(P, cuts, seed=mdl.SEED + 1000 + i)
        print(f"{name:34s} cases {out[name]['cases']['unreported_this_week']:.3f} / "
              f"{out[name]['cases']['still_plus4']:.3f}   "
              f"deaths {out[name]['deaths']['unreported_this_week']:.3f} / "
              f"{out[name]['deaths']['still_plus4']:.3f}")

    # ---- shape risk: replace the case routine delay by this outbreak's own
    #      early-phase onset -> first result gamma, taken literally.
    eb = gamma_dist(5.335, scale=1.0 / 0.620)
    rng = np.random.default_rng(mdl.SEED + 99)
    n = N
    q = mdl.beta_from_mean_conc(rng, BASE["q_cases_mean"], BASE["q_cases_conc"], n)
    Hc = rng.dirichlet(np.array(BASE["H_cases"]) * mdl.PARAMS["H_cases"]["scale"], n)
    Hcum = np.cumsum(Hc[:, :4], axis=1)
    r = rng.normal(BASE["occurrence_tilt_r_mean"], BASE["occurrence_tilt_r_sd"], n)[:, None]
    u = np.arange(7)[None, :]
    w_u = np.exp(r * u)
    w_u = w_u / w_u.sum(axis=1, keepdims=True)
    cuts = cuts_from(BASE["cut0_offset_days"])
    p = np.zeros((n, 5))
    for k in range(5):
        acc = np.zeros(n)
        for j in range(7):
            t = cuts[k] - j + 0.5
            acc += w_u[:, j] * (eb.cdf(t) if t > 0 else 0.0)
        p[:, k] = (1 - q) * acc + q * (np.zeros(n) if k == 0 else Hcum[:, k - 1])
    res = mdl.deliverables({"cases": p})
    out["ebengo_shape_cases_only"] = {
        "cases": {"unreported_this_week":
                  round(float(np.median(res["cases"]["unreported_this_week"])), 4),
                  "still_plus4": round(float(np.median(res["cases"]["still"][:, 3])), 4),
                  "late": [round(float(np.median(res["cases"]["late"][:, k])), 4)
                           for k in range(4)]}}
    print(f"{'ebengo_shape (cases only)':34s} cases "
          f"{out['ebengo_shape_cases_only']['cases']['unreported_this_week']:.3f} / "
          f"{out['ebengo_shape_cases_only']['cases']['still_plus4']:.3f}")

    out["_notes"] = {
        "n_draws_per_scenario": N,
        "ALL_as_prev_target_2026_10_13_published":
            {"cases": [0.894, 0.049], "deaths": [0.572, 0.040]},
        "cut0_5_is_the_vintage_comparable_number": True,
    }
    json.dump(out, open(OUT, "w"), indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
