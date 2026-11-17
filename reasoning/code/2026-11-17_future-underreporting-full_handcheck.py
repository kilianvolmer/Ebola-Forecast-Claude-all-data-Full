#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent hand-check of every p_k in the 2026-11-17 backfill nowcast.

Reproduces the ten cumulative reported shares from three quantities only - the TABULATED marginal
delay CDF in the diagnostics, the cut, and q / H - using log-linear interpolation on the tabulated
CDF rather than the model's own lognormal evaluation, i.e. by a different numerical route.  The
residual against the model's medians is a Jensen gap (the model's median of a non-linear function
of the draws vs the function evaluated at the mean CDF), so a small positive bias is expected.

Also computes the structural ceiling on p_0: the cohort Sunday has negative delay available at the
cut, so its occurrences cannot be reported at horizon 0 under ANY delay shape.

Run: /usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_handcheck.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
DIAG = json.load(open(os.path.join(HERE, "2026-11-17_future-underreporting-full_diagnostics.json"),
                      encoding="utf-8"))
FRAME = json.load(open(os.path.join(HERE, "2026-11-17_future-underreporting-full_frame.json"),
                       encoding="utf-8"))
OUT = os.path.join(HERE, "2026-11-17_future-underreporting-full_handcheck.json")

P = {k: v["value"] for k, v in DIAG["params"].items()}
CUT0 = P["cut0_offset_days"]
GRID = DIAG["marginal_delay_cdf"]["t_days"]


def F_interp(t, F):
    """log-linear interpolation of the tabulated CDF; 0 at or below 0, flat beyond the grid."""
    if t <= 0:
        return 0.0
    if t <= GRID[0]:
        return F[0] * t / GRID[0]
    if t >= GRID[-1]:
        return F[-1]
    for i in range(1, len(GRID)):
        if t <= GRID[i]:
            t0, t1 = GRID[i - 1], GRID[i]
            f0, f1 = F[i - 1], F[i]
            if f0 <= 0 or f1 <= 0:
                w = (t - t0) / (t1 - t0)
                return f0 + w * (f1 - f0)
            w = (math.log(t) - math.log(t0)) / (math.log(t1) - math.log(t0))
            return math.exp(math.log(f0) + w * (math.log(f1) - math.log(f0)))
    return F[-1]


r = P["occurrence_tilt_r_mean"]
w_u = [math.exp(r * u) for u in range(7)]
s = sum(w_u)
w_u = [x / s for x in w_u]

res = {"occurrence_weights": w_u, "cut0": CUT0, "rows": {}, "p_k_handcheck": {},
       "model_p_k_medians": DIAG["p_k_medians"], "max_abs_residual": 0.0}

for metric, Fkey, qkey, Hkey in (("cases", "cases", "q_cases_mean", "H_cases"),
                                 ("deaths", "deaths", "q_deaths_mean", "H_deaths")):
    F = DIAG["marginal_delay_cdf"][Fkey]
    q = P[qkey]
    H = P[Hkey]
    Hcum = [sum(H[:i + 1]) for i in range(4)]
    ps = []
    detail = []
    for k in range(5):
        cut = CUT0 + 7 * k
        terms = []
        acc = 0.0
        for u in range(7):
            t = cut - u + 0.5
            f = F_interp(t, F)
            terms.append({"u": u, "delay_available_days": t, "F": round(f, 4),
                          "weight": round(w_u[u], 4)})
            acc += w_u[u] * f
        p = (1 - q) * acc + q * (0.0 if k == 0 else Hcum[k - 1])
        ps.append(p)
        detail.append({"k": k, "cut_days": cut, "weighted_F": round(acc, 4),
                       "q": q, "Hcum": (0.0 if k == 0 else Hcum[k - 1]), "p_k": round(p, 4),
                       "terms": terms if k == 0 else None})
    res["rows"][metric] = detail
    res["p_k_handcheck"][metric] = [round(x, 4) for x in ps]
    for k in range(5):
        d = abs(ps[k] - DIAG["p_k_medians"][metric][k])
        res["max_abs_residual"] = max(res["max_abs_residual"], d)

# structural ceiling on p_0: the Sunday contributes nothing at horizon 0 under any delay shape
res["structural_ceiling_on_p0"] = 1.0 - w_u[6]
res["structural_floor_on_unreported_this_week"] = w_u[6]

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(res, fh, indent=1, ensure_ascii=False)

print("handcheck ->", os.path.relpath(OUT, REPO))
for m in ("cases", "deaths"):
    print(m, "handcheck p_k", res["p_k_handcheck"][m])
    print(m, "model     p_k", [round(x, 4) for x in DIAG["p_k_medians"][m]])
print("max |residual| = %.4f" % res["max_abs_residual"])
print("structural floor on unreported_this_week = %.4f" % res["structural_floor_on_unreported_this_week"])
assert res["max_abs_residual"] < 0.02, "hand-check residual too large"
