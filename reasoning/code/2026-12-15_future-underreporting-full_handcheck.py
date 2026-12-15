#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent hand-check of every p_k in the 2026-12-15 backfill nowcast.

Reproduces the ten cumulative reported shares from three quantities only - the TABULATED marginal
delay CDF in the diagnostics, the cut, and q / H - using log-linear interpolation on the tabulated
CDF rather than the model's own lognormal evaluation, i.e. by a different numerical route.  The
residual against the model's medians is a Jensen gap (the model's median of a non-linear function
of the draws vs the function evaluated at the mean CDF), so a small positive bias is expected.

Because cut_0 is a MIXTURE, the comparison is made against the model's PURE cut_0 = 5 re-run
(diagnostics.pure_cut_runs.cut0_5): the median of a mixture is not the mixture of medians, so
comparing the hand-check against the mixture median would conflate two different things.  The
data-day reading cut_0 = 6, which carries the other 0.15 of the mixture this vintage, is
hand-checked against pure_cut_runs.cut0_6 in the same way.

Also computes the structural floor on unreported_this_week: at cut_0 = 5 the cohort Sunday has
negative delay available and so cannot be reported at horizon 0 under ANY delay shape, which
alone bounds unreported_this_week from below; at cut_0 = 6 no occurrence day is excluded and the
floor is zero.

Run: /usr/bin/python3 -I reasoning/code/2026-12-15_future-underreporting-full_handcheck.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
DIAG = json.load(open(os.path.join(HERE, "2026-12-15_future-underreporting-full_diagnostics.json"),
                      encoding="utf-8"))
FRAME = json.load(open(os.path.join(HERE, "2026-12-15_future-underreporting-full_frame.json"),
                       encoding="utf-8"))
OUT = os.path.join(HERE, "2026-12-15_future-underreporting-full_handcheck.json")

P = {k: v["value"] for k, v in DIAG["params"].items()}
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

res = {"occurrence_weights": w_u, "rows": {}, "p_k_handcheck": {},
       "model_pure_cut_p_k_medians": {}, "max_abs_residual": 0.0,
       "cut0_base": P["cut0_offset_days"], "cut0_dataday": P["cut0_offset_days"] + 1}

for cut0 in (P["cut0_offset_days"], P["cut0_offset_days"] + 1):
    tag = "cut0_%d" % cut0
    res["rows"][tag] = {}
    res["p_k_handcheck"][tag] = {}
    res["model_pure_cut_p_k_medians"][tag] = {}
    for metric, Fkey, qkey, Hkey in (("cases", "cases", "q_cases_mean", "H_cases"),
                                     ("deaths", "deaths", "q_deaths_mean", "H_deaths")):
        F = DIAG["marginal_delay_cdf"][Fkey]
        q = P[qkey]
        H = P[Hkey]
        Hcum = [sum(H[:i + 1]) for i in range(4)]
        ps, detail = [], []
        for k in range(5):
            cut = cut0 + 7 * k
            terms, acc = [], 0.0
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
        res["rows"][tag][metric] = detail
        res["p_k_handcheck"][tag][metric] = [round(x, 4) for x in ps]
        model = DIAG["pure_cut_runs"][tag][metric]["p_k_medians"]
        res["model_pure_cut_p_k_medians"][tag][metric] = [round(x, 4) for x in model]
        for k in range(5):
            res["max_abs_residual"] = max(res["max_abs_residual"], abs(ps[k] - model[k]))

# structural ceilings: occurrence days with non-positive delay available contribute nothing at
# horizon 0 under ANY delay shape
res["structural_floor_on_unreported_this_week"] = {
    "cut0_%d" % P["cut0_offset_days"]: sum(
        w_u[u] for u in range(7) if P["cut0_offset_days"] - u + 0.5 <= 0),
    "cut0_%d" % (P["cut0_offset_days"] + 1): sum(
        w_u[u] for u in range(7) if P["cut0_offset_days"] + 1 - u + 0.5 <= 0),
}
res["frame_structural_floor"] = FRAME["right_truncation"]["structural_floor_unreported_uniform_weights"]

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(res, fh, indent=1, ensure_ascii=False)

print("handcheck ->", os.path.relpath(OUT, REPO))
for tag in res["p_k_handcheck"]:
    for m in ("cases", "deaths"):
        print(tag, m, "handcheck p_k", res["p_k_handcheck"][tag][m])
        print(tag, m, "model     p_k", res["model_pure_cut_p_k_medians"][tag][m])
print("max |residual| = %.4f" % res["max_abs_residual"])
print("structural floors on unreported_this_week:", res["structural_floor_on_unreported_this_week"])
assert res["max_abs_residual"] < 0.02, "hand-check residual too large"
