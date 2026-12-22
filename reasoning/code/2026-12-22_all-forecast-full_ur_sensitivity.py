#!/usr/bin/env python3
"""One-at-a-time sensitivity for Deliverables 3.4 and 3.5 (2026-12-22 round).

Re-runs the posterior of _underreporting.py in-process with a single named judgment call
changed, and reports the median reporting rate for each metric, plus the late-reporting
medians under variants of the delay mixture.  Writes _ur_sensitivity.json.
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-22_all-forecast-full"
BASE = json.load(open(os.path.join(CODE, TAG + "_underreporting.json")))
U0 = BASE["params_underreporting"]
LR0 = BASE["params_late"]
FRAME = json.load(open(os.path.join(CODE, TAG + "_frame.json")))
A_C, A_D = FRAME["anchor_cases"], FRAME["anchor_deaths"]
ANCHOR = dt.date.fromisoformat(FRAME["anchor_date"])
N = 300_000
SEED = 20261222

rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
cum_c = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_confirmed_cases"])
         for r in rows if r["national_cumulative_confirmed_cases"]}


def posterior(U):
    rng = np.random.default_rng(SEED)

    def tnorm(m, s, lo, hi, n):
        x = rng.normal(m, s, n)
        bad = (x < lo) | (x > hi)
        while bad.any():
            x[bad] = rng.normal(m, s, bad.sum())
            bad = (x < lo) | (x > hi)
        return x

    ff = tnorm(U["FF_MEAN"], U["FF_SD"], U["FF_LO"], U["FF_HI"], N)
    qf = np.clip(rng.normal(U["QF_MEAN"], U["QF_SD"], N), 0.50, 0.999)
    qc = tnorm(U["QC_MEAN"], U["QC_SD"], U["QC_LO"], U["QC_HI"], N)
    r_D = ff * qf + (1 - ff) * qc
    comm = (1 - ff) * qc / r_D
    lags = list(range(U["LAG_LO"], U["LAG_HI"] + 1))
    grid = []
    for L in lags:
        d = ANCHOR - dt.timedelta(days=L)
        while d not in cum_c:
            d -= dt.timedelta(days=1)
        grid.append(A_D / cum_c[d])
    cfr_rep = np.array(grid)[rng.integers(0, len(grid), N)]
    cfr_true = tnorm(U["CFR_TRUE_MEAN"], U["CFR_TRUE_SD"], U["CFR_TRUE_LO"], U["CFR_TRUE_HI"], N)
    r_C = np.clip(r_D * cfr_true / cfr_rep, 1e-4, 1.0)

    def soft_box(x, lo, hi, soft):
        return np.where(x < lo, np.exp(-0.5 * ((lo - x) / soft) ** 2),
                        np.where(x > hi, np.exp(-0.5 * ((x - hi) / soft) ** 2), 1.0))

    lw = -0.5 * ((comm - U["COMM_SHARE_DATUM"]) / U["COMM_SHARE_SD"]) ** 2
    lw += -0.5 * ((r_C - U["STMT_A_MEAN"]) / U["STMT_A_SD"]) ** 2
    for key, wk in (("BOX_B", "BOX_B_W"), ("BOX_C", "BOX_C_W"),
                    ("BOX_D", "BOX_D_W"), ("BOX_E", "BOX_E_W")):
        lw += U[wk] * np.log(np.maximum(soft_box(r_C, *U[key], U[key + "_SOFT"]), 1e-300))
    lw += U["BOX_RD_W"] * np.log(np.maximum(soft_box(r_D, *U["BOX_RD"], U["BOX_RD_SOFT"]), 1e-300))
    w = np.exp(lw - lw.max()); w /= w.sum()

    def wq(x, ps):
        o = np.argsort(x)
        xs, ws = x[o], w[o]
        cw = np.cumsum(ws) - 0.5 * ws
        cw /= ws.sum()
        return np.interp([p / 100.0 for p in ps], cw, xs)

    return {"r_C": [float(v) for v in wq(r_C, [5, 50, 95])],
            "r_D": [float(v) for v in wq(r_D, [5, 50, 95])],
            "qc": float(wq(qc, [50])[0]), "ff": float(wq(ff, [50])[0])}


VAR = {
    "BASE": {},
    "FF_PREV_0.200":       dict(FF_MEAN=0.200),
    "FF_LOWER_0.170":      dict(FF_MEAN=0.170),
    "QC_PREV_0.375":       dict(QC_MEAN=0.375),
    "QC_UP_0.430":         dict(QC_MEAN=0.430),
    "QC_DOWN_0.340":       dict(QC_MEAN=0.340),
    "QC_SD_PREV_0.150":    dict(QC_SD=0.150),
    "COMM_PREV_0.590":     dict(COMM_SHARE_DATUM=0.590),
    "COMM_AFRICACDC_0.65": dict(COMM_SHARE_DATUM=0.650),
    "COMM_AP_0.333":       dict(COMM_SHARE_DATUM=0.333),
    "NO_BOX_E":            dict(BOX_E_W=0.0),
    "BOX_E_STRONG":        dict(BOX_E_W=0.50),
    "BOX_C_PREV_0.42":     dict(BOX_C_W=0.42),
    "NO_BOX_C":            dict(BOX_C_W=0.0),
    "BOX_D_PREV_0.22":     dict(BOX_D_W=0.22),
    "NO_BOX_D":            dict(BOX_D_W=0.0),
    "NO_STMT_A":           dict(STMT_A_SD=10.0),
    "CFR_TRUE_LOW_0.328":  dict(CFR_TRUE_MEAN=0.328),
    "CFR_TRUE_HIGH_0.46":  dict(CFR_TRUE_MEAN=0.460),
    "NO_BOX_RD":           dict(BOX_RD_W=0.0),
    "LAG_SHORT":           dict(LAG_LO=5, LAG_HI=10),
    "LAG_LONG":            dict(LAG_LO=14, LAG_HI=21),
}
out = {}
for name, over in VAR.items():
    U = dict(U0)
    U.update(over)
    U["BOX_B"] = tuple(U["BOX_B"]); U["BOX_C"] = tuple(U["BOX_C"])
    U["BOX_D"] = tuple(U["BOX_D"]); U["BOX_E"] = tuple(U["BOX_E"]); U["BOX_RD"] = tuple(U["BOX_RD"])
    out[name] = posterior(U)

json.dump(out, open(os.path.join(CODE, TAG + "_ur_sensitivity.json"), "w"), indent=1)
print("%-22s %-28s %-28s %6s %6s" % ("variant", "reporting_rate cases (5/50/95)",
                                     "reporting_rate deaths", "q_c", "f_f"))
for k, v in out.items():
    print("%-22s %-28s %-28s %6.3f %6.3f"
          % (k, " ".join("%.3f" % x for x in v["r_C"]),
             " ".join("%.3f" % x for x in v["r_D"]), v["qc"], v["ff"]))
