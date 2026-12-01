#!/usr/bin/env python3
# =========================================================================================
# POSTERIOR SENSITIVITY for the 2026-12-01 underreporting nowcast.
# Re-runs the full Monte-Carlo combine (same priors, same likelihoods) under named variants,
# so the effect of each judgment call is read on the POSTERIOR the CSV is built from, not only
# on the deterministic medians the model script prints.  Reads CFR_adj from the model's own
# cfr JSON so nothing is re-typed.  Writes 2026-12-01_underreporting-full_sensitivity.json.
# Population-level surveillance quantities only; no operational biological detail is used.
# =========================================================================================
import json
import math
import os
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(REPO, "reasoning", "code")
CFR_JSON = os.path.join(CODE, "2026-12-01_underreporting-full_cfr.json")
OUT = os.path.join(CODE, "2026-12-01_underreporting-full_sensitivity.json")

cfr = json.load(open(CFR_JSON))
CFR_ADJ_MED = cfr["central_cfr_adj_series"]
CFR_ADJ_LO = cfr["cfr_adj_lo"]
CFR_ADJ_HI = cfr["cfr_adj_hi"]
C_T, D_T = cfr["C_T"], cfr["D_T"]

N = 120_000
Z95 = 1.6448536269514722
QS = [0.05, 0.25, 0.50, 0.75, 0.95]

# baseline priors -- identical to the model script
BASE = {
    "f": (0.665, 0.577, 0.750),
    "rho_etc": (0.950, 0.888, 0.988),
    "rho_out": (0.615, 0.432, 0.788),
    "resid": (0.898, 0.795, 0.970),
    "harm_D": (0.996, 0.960, 0.9998),
    "pre_D": (0.985, 0.965, 0.996),
    "pre_C": (0.989, 0.971, 0.997),
    "c_true": (0.365, 0.265, 0.500),
    "CFR_adj": (CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI),
    "ext_c": (2.40, 1.55, 4.20),
    "ext_d": (2.11, 1.17, 3.84),
    "temper": 0.33,
}


def logit(p):
    return math.log(p / (1.0 - p))


def expit(x):
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    z = math.exp(x)
    return z / (1.0 + z)


def split_normal(rng, med, lo, hi):
    s_lo, s_hi = (med - lo) / Z95, (hi - med) / Z95
    z = abs(rng.gauss(0.0, 1.0))
    return med - z * s_lo if rng.random() < 0.5 else med + z * s_hi


def prior_p(rng, t, n):
    m, a, b = logit(t[0]), logit(t[1]), logit(t[2])
    return [expit(split_normal(rng, m, a, b)) for _ in range(n)]


def prior_pos(rng, t, n):
    m, a, b = math.log(t[0]), math.log(t[1]), math.log(t[2])
    return [math.exp(split_normal(rng, m, a, b)) for _ in range(n)]


def lnpdf(x, t):
    m, a, b = math.log(t[0]), math.log(t[1]), math.log(t[2])
    s_lo, s_hi = (m - a) / Z95, (b - m) / Z95
    y = math.log(max(x, 1e-12))
    s = s_lo if y < m else s_hi
    return -0.5 * ((y - m) / s) ** 2 - math.log(s) - y


def wq(x, w, qs):
    o = sorted(range(len(x)), key=lambda i: x[i])
    xs = [x[i] for i in o]
    ws = [w[i] for i in o]
    c, run = [], 0.0
    for v in ws:
        run += v
        c.append(run)
    p = [(c[i] - 0.5 * ws[i]) / c[-1] for i in range(len(xs))]
    out = []
    for q in qs:
        if q <= p[0]:
            out.append(xs[0])
            continue
        if q >= p[-1]:
            out.append(xs[-1])
            continue
        lo, hi = 0, len(p) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if p[mid] <= q:
                lo = mid
            else:
                hi = mid
        t = (q - p[lo]) / (p[hi] - p[lo])
        out.append(xs[lo] + t * (xs[hi] - xs[lo]))
    return out


def run(**over):
    P = dict(BASE)
    P.update(over)
    rng = random.Random(20261201)
    f = prior_p(rng, P["f"], N)
    e = prior_p(rng, P["rho_etc"], N)
    o = prior_p(rng, P["rho_out"], N)
    r = prior_p(rng, P["resid"], N)
    h = prior_p(rng, P["harm_D"], N)
    pd = prior_p(rng, P["pre_D"], N)
    pc = prior_p(rng, P["pre_C"], N)
    ct = prior_p(rng, P["c_true"], N)
    ca = prior_pos(rng, P["CFR_adj"], N)
    rC, rD, rDs, w = [0.0] * N, [0.0] * N, [0.0] * N, [0.0] * N
    for i in range(N):
        rd = ((1 - f[i]) * e[i] + f[i] * o[i]) * r[i] * pd[i]
        rc = (ct[i] / (ca[i] / h[i])) * rd * (pc[i] / pd[i])
        rD[i] = min(max(rd, 1e-4), 1.0)
        rC[i] = min(max(rc, 1e-4), 1.0)
        rDs[i] = min(max(rd * h[i], 1e-4), 1.0)
    for i in range(N):
        lw = lnpdf(1.0 / rC[i], P["ext_c"]) + P["temper"] * lnpdf(1.0 / rDs[i], P["ext_d"])
        w[i] = lw
    mx = max(w)
    w = [math.exp(v - mx) for v in w]
    qc = wq(rC, w, QS)
    qd = wq(rD, w, QS)
    qh = wq(h, w, QS)
    return {
        "rho_C": [round(v, 4) for v in qc],
        "rho_D": [round(v, 4) for v in qd],
        "case_factor_median": round(1 / qc[2], 2),
        "case_factor_90": [round(1 / qc[4], 2), round(1 / qc[0], 2)],
        "death_factor_median": round(1 / qd[2], 2),
        "death_factor_90": [round(1 / qd[4], 2), round(1 / qd[0], 2)],
        "implied_true_cases": round(C_T / qc[2]),
        "implied_true_deaths_ever_reported_base": round((D_T / qh[2]) / qd[2]),
        "implied_true_cfr": round((CFR_ADJ_MED / qh[2]) * qc[2] / qd[2], 4),
    }


VARIANTS = [
    ("BASE", {}),
    ("harm_D = 1.000 (29 Oct Ituri block spurious; the series is right)",
     {"harm_D": (0.9999, 0.9995, 0.99999)}),
    ("harm_D = 0.994 (last round's value)", {"harm_D": (0.994, 0.955, 0.9997)}),
    ("harm_D = 0.951 (29 Oct Ituri block wholly real)",
     {"harm_D": (0.95090, 0.9480, 0.9540)}),
    ("rho_out at the FULL four-province pooled swab/alert 0.430",
     {"rho_out": (0.430, 0.300, 0.590)}),
    ("rho_out at the national-test ROBUST pooled 0.498",
     {"rho_out": (0.498, 0.350, 0.670)}),
    ("rho_out at the SCREEN-CONSISTENT pooled 0.692 (cross-round comparable)",
     {"rho_out": (0.692, 0.500, 0.845)}),
    ("rho_out at last round's 0.622", {"rho_out": (0.622, 0.440, 0.795)}),
    ("rho_out at the Reuters/Bunia national-scaled 0.591",
     {"rho_out": (0.591, 0.420, 0.760)}),
    ("rho_out at the WHO week-46 burial COMPLETION 0.904 (carried forward)",
     {"rho_out": (0.904, 0.730, 0.975)}),
    ("rho_out at the Mongbwalu record review 0.559", {"rho_out": (0.559, 0.400, 0.720)}),
    ("resid at last round's 0.911", {"resid": (0.911, 0.812, 0.975)}),
    ("resid at the test-coverage calibration 0.902", {"resid": (0.902, 0.800, 0.972)}),
    ("resid at the contact-follow-up calibration 0.893", {"resid": (0.893, 0.790, 0.968)}),
    ("resid at the lower bound 0.795", {"resid": (0.795, 0.750, 0.850)}),
    ("f at last round's 0.664", {"f": (0.664, 0.577, 0.750)}),
    ("c_true at the pooled BDBV meta-analysis 0.328", {"c_true": (0.328, 0.258, 0.402)}),
    ("c_true at the EID ascertainment-adjusted 0.314", {"c_true": (0.314, 0.218, 0.428)}),
    ("external case likelihood OFF (flat)", {"ext_c": (2.40, 0.30, 22.0)}),
    ("external death likelihood OFF (temper 0)", {"temper": 0.0}),
    ("external death likelihood at full weight (temper 1)", {"temper": 1.0}),
    ("external death likelihood at last round's temper 0.25", {"temper": 0.25}),
    ("external case median at 2.17 (Imperial/INRB 46% detected only)",
     {"ext_c": (2.17, 2.08, 2.22)}),
    ("external case median at 2.04 (epiforecasts 27 Nov build only)",
     {"ext_c": (2.04, 1.43, 3.00)}),
]

res = {}
for name, kw in VARIANTS:
    res[name] = run(**kw)
    v = res[name]
    print("%-62s cases x%.2f [%.2f, %.2f]   deaths x%.2f [%.2f, %.2f]   true CFR %.3f"
          % (name, v["case_factor_median"], v["case_factor_90"][0], v["case_factor_90"][1],
             v["death_factor_median"], v["death_factor_90"][0], v["death_factor_90"][1],
             v["implied_true_cfr"]))

with open(OUT, "w") as fh:
    json.dump({"n_draws": N, "quantiles": QS, "variants": res}, fh, indent=1)
print("\nwrote %s" % OUT)
