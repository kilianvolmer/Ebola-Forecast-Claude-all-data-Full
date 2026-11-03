#!/usr/bin/env python3
"""Independent hand-check of every p_k.

Reproduces the ten cumulative reported shares p_k from three quantities only -
the TABULATED marginal routine delay CDF written into the diagnostics, the cut,
and q/H - using LOG-LINEAR INTERPOLATION of the tabulated CDF rather than the
model's own lognormal evaluation, i.e. by a different numerical route.  The
agreement is not exact: the model takes the median of a nonlinear function of
the draws while this takes the function of the mean CDF (a Jensen gap), so the
tolerance is 0.02.
"""
import json
import math
import os

CODE = os.path.dirname(os.path.abspath(__file__))
TAG = "2026-11-03_future-underreporting-full"
diag = json.load(open(os.path.join(CODE, f"{TAG}_diagnostics.json")))
P = diag["params"]

CUT0 = P["cut0_offset_days"]["value"]
r = P["occurrence_tilt_r_mean"]["value"]
w = [math.exp(r * u) for u in range(7)]
w = [x / sum(w) for x in w]

Q = {"cases": P["q_cases_mean"]["value"], "deaths": P["q_deaths_mean"]["value"]}
H = {"cases": P["H_cases"]["value"], "deaths": P["H_deaths"]["value"]}
Hcum = {m: [sum(H[m][:k]) for k in range(1, 5)] for m in H}

TAB = {m: {float(k): v for k, v in diag["marginal_routine_delay"][m]["cdf"].items()}
       for m in ("cases", "deaths")}


def F(m, t):
    """Log-linear interpolation of the tabulated marginal delay CDF."""
    if t <= 0:
        return 0.0
    xs = sorted(TAB[m])
    if t <= xs[0]:
        return TAB[m][xs[0]] * (t / xs[0]) ** 2       # smooth decay to 0 below the first knot
    if t >= xs[-1]:
        return TAB[m][xs[-1]]
    for a, b in zip(xs, xs[1:]):
        if a <= t <= b:
            wa = (math.log(b) - math.log(t)) / (math.log(b) - math.log(a))
            return wa * TAB[m][a] + (1 - wa) * TAB[m][b]
    raise AssertionError


out = {"cut0": CUT0, "occurrence_weights": [round(x, 4) for x in w], "rows": {}, "p_k": {},
       "max_abs_diff": 0.0}
for m in ("cases", "deaths"):
    rows = []
    pk = []
    for k in range(5):
        acc = 0.0
        row = []
        for u in range(7):
            t = CUT0 + 7 * k - u + 0.5
            f = F(m, t)
            row.append({"u": u, "delay_available": t, "F": round(f, 4), "w": round(w[u], 4)})
            acc += w[u] * f
        hc = 0.0 if k == 0 else Hcum[m][k - 1]
        p = (1 - Q[m]) * acc + Q[m] * hc
        pk.append(round(p, 4))
        rows.append({"k": k, "routine_weighted_F": round(acc, 4), "Hcum": round(hc, 4),
                     "p_k_handcheck": round(p, 4), "p_k_model": diag["p_k_median"][m][k],
                     "diff": round(p - diag["p_k_median"][m][k], 4),
                     "per_day": row if k == 0 else None})
        out["max_abs_diff"] = max(out["max_abs_diff"], abs(p - diag["p_k_median"][m][k]))
    out["rows"][m] = rows
    out["p_k"][m] = pk

# structural ceiling on p_0: the cohort Sunday has -0.5 days of delay available,
# so its occurrences cannot be reported at horizon 0 under ANY delay shape.
out["structural_ceiling_on_p0"] = round(1.0 - w[6], 4)
out["structural_floor_on_unreported_this_week"] = round(w[6], 4)

json.dump(out, open(os.path.join(CODE, f"{TAG}_handcheck.json"), "w"), indent=1)
print(json.dumps({k: out[k] for k in ("cut0", "occurrence_weights", "p_k", "max_abs_diff",
                                      "structural_ceiling_on_p0")}, indent=1))
print()
for m in ("cases", "deaths"):
    for row in out["rows"][m]:
        print(f"{m:7s} k={row['k']}  handcheck {row['p_k_handcheck']:.4f}  "
              f"model {row['p_k_model']:.4f}  diff {row['diff']:+.4f}")
print()
print("cut_0 per-day table, cases:")
for d in out["rows"]["cases"][0]["per_day"]:
    print(f"  u={d['u']}  delay {d['delay_available']:+.1f} d  F={d['F']:.4f}  w={d['w']:.4f}")
assert out["max_abs_diff"] < 0.02, out["max_abs_diff"]
print("\nHANDCHECK PASSED (max |diff| = %.4f)" % out["max_abs_diff"])
