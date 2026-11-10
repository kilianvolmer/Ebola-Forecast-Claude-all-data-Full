#!/usr/bin/env python3
"""
2026-11-10 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 4: SENSITIVITY.

Re-runs the model's deterministic central path and (where it matters) the full
simulation under each alternative judgement, so the reasoning file can state how far the
published numbers move when a judgement call is made differently.  Nothing here changes
the published CSV.

Run: /usr/bin/python3 -I reasoning/code/2026-11-10_numbers-forecast-full_sensitivity.py
"""
import json, math, os, copy
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
MODEL = os.path.join(ROOT, "reasoning/code/2026-11-10_numbers-forecast-full_model.py")
KCHK  = os.path.join(ROOT, "reasoning/code/2026-11-10_numbers-forecast-full_kappacheck.json")
OUT   = os.path.join(ROOT, "reasoning/code/2026-11-10_numbers-forecast-full_sensitivity.json")

SRC_FULL = open(MODEL).read()
HEAD = SRC_FULL.split("# ---------------------------------------------------------------- width calibration")[0]
N_SENS = 120_000


def load(overrides=None):
    """Exec the model's head (constants, frame, rates, levels, central path, simulate())
    with `overrides` injected AFTER the constant block but BEFORE the derived quantities,
    by re-running the derivation section."""
    g = {"__name__": "sens"}
    exec(compile(HEAD, "model_head", "exec"), g)
    if not overrides:
        return g
    # split the head at the start of section 1 and re-run the derivation with the
    # overridden constants in place
    marker = "# 1. Component rates and levels, from the frame"
    cut = HEAD.index(marker)
    consts, derive = HEAD[:cut], HEAD[cut:]
    g = {"__name__": "sens"}
    exec(compile(consts, "model_consts", "exec"), g)
    g.update(overrides)
    exec(compile(derive, "model_derive", "exec"), g)
    return g


def central_of(g):
    return [round(x, 1) for x in g["central"]]


def deaths_central_of(g):
    kb = g["KAPPA_BASE"]; bd = g["BLOCK_DAYS"]; c = g["central"]
    we = [c[h] * 7.0 / bd[h] for h in range(len(bd))]
    out, prev = [], float(g["anchor_week_cases"])
    for h in range(len(bd)):
        out.append(kb * (g["LAG_W_CURRENT"] * we[h] + g["LAG_W_PREV"] * prev) * bd[h] / 7.0)
        prev = we[h]
    return [round(x, 1) for x in out]


BASE = load()
base_c, base_d = central_of(BASE), deaths_central_of(BASE)
K = json.load(open(KCHK))

SCEN = [
    ("BASE (published)", {}),
    ("DETREND_WITH='r' (the 2026-10-13..11-03 convention)", {"DETREND_WITH": "r"}),
    ("SHRINK[Ituri]=0.55 (last round's value)",
     {"SHRINK": dict(BASE["SHRINK"], **{"Ituri": 0.55})}),
    ("SHRINK[Ituri]=0.30 (believe Ituri's fall less)",
     {"SHRINK": dict(BASE["SHRINK"], **{"Ituri": 0.30})}),
    ("SHRINK[Ituri]=0.75 (take Ituri's fall nearly at face value)",
     {"SHRINK": dict(BASE["SHRINK"], **{"Ituri": 0.75})}),
    ("SHRINK[North Kivu]=0.80 (take NK's mixed signal at face value)",
     {"SHRINK": dict(BASE["SHRINK"], **{"North Kivu": 0.80})}),
    ("TREND_WEIGHTS=(0,0,0,1) -- anchor block only",
     {"TREND_WEIGHTS": (0.0, 0.0, 0.0, 1.0)}),
    ("TREND_WEIGHTS=(0.15,0.20,0.27,0.38) -- flatter EWMA",
     {"TREND_WEIGHTS": (0.15, 0.20, 0.27, 0.38)}),
    ("PHI all 1.00 (no damping of the growth rate)",
     {"PHI": {k: 1.00 for k in BASE["PHI"]}}),
    ("PHI all 0.75 (hard damping)",
     {"PHI": {k: 0.75 for k in BASE["PHI"]}}),
    ("DOW_ADJUST_ON=False (no day-of-week term on the 8-day +1 block)",
     {"DOW_ADJUST_ON": False}),
    ("DOW_ADJUST_SHRINK=1.0 (raw day-of-week factors)", {"DOW_ADJUST_SHRINK": 1.0}),
    ("HALFWEEK_CALIBRATION=False", {"HALFWEEK_CALIBRATION": False}),
]
for est in ("last", "mean3", "mean4", "published_hedge", "pooled6", "all"):
    SCEN.append(("KAPPA_ESTIMATOR='%s' (%.4f vs mean6 %.4f)"
                 % (est, K["estimators"][est]["value_now"],
                    K["estimators"]["mean6"]["value_now"]),
                 {"KAPPA_ESTIMATOR": est}))
SCEN.append(("LAG_W_CURRENT/PREV = 1.00/0.00 (no case->death lag at all)",
             {"LAG_W_CURRENT": 1.00, "LAG_W_PREV": 0.00}))
SCEN.append(("LAG_W_CURRENT/PREV = 0.60/0.40 (a longer lag)",
             {"LAG_W_CURRENT": 0.60, "LAG_W_PREV": 0.40}))
# What this round WOULD have published under the previous round's four conventions, so
# the reasoning file can separate "I changed the model" from "the data changed".
SCEN.append(("ALL of the 2026-11-03 round's conventions together",
             {"DETREND_WITH": "r", "SHRINK": dict(BASE["SHRINK"], **{"Ituri": 0.55}),
              "KAPPA_ESTIMATOR": "published_hedge",
              "LAG_W_CURRENT": 0.80, "LAG_W_PREV": 0.20}))

res = []
for name, ov in SCEN:
    g = load(ov) if ov else BASE
    c, d = central_of(g), deaths_central_of(g)
    res.append({"scenario": name,
                "central_new_cases": c, "central_new_deaths": d,
                "cum_cases_plus4": round(g["ANCHOR_CASES"] + sum(c), 0),
                "cum_deaths_plus4": round(g["ANCHOR_DEATH"] + sum(d), 0),
                "pct_vs_base_cases": [round(100 * (x / y - 1), 1) for x, y in zip(c, base_c)],
                "pct_vs_base_deaths": [round(100 * (x / y - 1), 1) for x, y in zip(d, base_d)]})

# --- scenarios that only move the SPREAD: run the simulation ----------------------
def spread_of(overrides, rate_scale, noise_scale):
    g = load(overrides)
    nc, nd, rc, _ = g["simulate"](N_SENS, 20261110, rate_scale, noise_scale)
    q = lambda a, p: [int(round(x)) for x in np.percentile(a, p, axis=0)]
    return {"cases_lo90": q(nc, 5), "cases_median": q(nc, 50), "cases_hi90": q(nc, 95),
            "deaths_lo90": q(nd, 5), "deaths_median": q(nd, 50), "deaths_hi90": q(nd, 95)}

S = json.load(open(os.path.join(ROOT, "reasoning/code/2026-11-10_numbers-forecast-full_sim.json")))
RS = S["width_calibration"]["rate_scale"]; NS = S["width_calibration"]["noise_scale"]
spread = {
    "published (rate_scale=%.4f, noise_scale=%.4f)" % (RS, NS): spread_of({}, RS, NS),
    "A8 OFF (no control-degradation upside)": spread_of({"A8_P": 0.0}, RS, NS),
    "A8 doubled (A8_P=0.50)": spread_of({"A8_P": 0.50}, RS, NS),
    "A6 OFF (no Ituri strike suppression)": spread_of({"A6_P": 0.0}, RS, NS),
    "uncalibrated widths (rate_scale=noise_scale=1)": spread_of({}, 1.0, 1.0),
    "widths 20% wider than the scored record": spread_of({}, RS * 1.2, NS * 1.2),
}

json.dump({"generated_by": os.path.basename(__file__),
           "base_central_new_cases": base_c, "base_central_new_deaths": base_d,
           "central_path_scenarios": res, "spread_scenarios": spread},
          open(OUT, "w"), indent=1)

print("%-62s %-28s %6s  %-28s %6s" % ("scenario", "central new cases", "+4cum",
                                      "central new deaths", "+4cum"))
for r in res:
    print("%-62s %-28s %6d  %-28s %6d"
          % (r["scenario"][:62], str(r["central_new_cases"]), r["cum_cases_plus4"],
             str(r["central_new_deaths"]), r["cum_deaths_plus4"]))
print("\n%-56s %s" % ("spread scenario", "cases lo90 / median / hi90 by horizon"))
for k, v in spread.items():
    print("%-56s %s" % (k[:56], " | ".join("%d-%d-%d" % (a, b, c)
                                           for a, b, c in zip(v["cases_lo90"],
                                                              v["cases_median"],
                                                              v["cases_hi90"]))))
print("\nwrote", OUT)
