#!/usr/bin/env python3
"""FULL POSTERIOR re-runs of the 2026-12-08 underreporting nowcast under parameter variants.

Same sampler, likelihoods and weights as 2026-12-08_underreporting-full_model.py, at 120,000
draws instead of 300,000.  The BASE row must reproduce the published CSV medians and 90%
bounds to the printed precision.  Writes 2026-12-08_underreporting-full_sensitivity.json.
"""
import json
import math
import os
import random

CODE = os.path.dirname(os.path.abspath(__file__))
DIAG = json.load(open(os.path.join(CODE, "2026-12-08_underreporting-full_diagnostics.json")))
OUT = os.path.join(CODE, "2026-12-08_underreporting-full_sensitivity.json")

P = DIAG["priors"]
N = 120_000
Z95 = 1.6448536269514722
QS = [0.05, 0.50, 0.95]

CFR_ADJ = P["CFR_adj_series"]
EPI = DIAG["epiforecasts_build"]
_cfr_med = math.sqrt(EPI["cfr_60CrI"][0] * EPI["cfr_60CrI"][1])


def logit(p):
    return math.log(p / (1 - p))


def expit(x):
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def split_lognormal_logpdf(x, med, lo, hi):
    m, a, b = math.log(med), math.log(lo), math.log(hi)
    s_lo, s_hi = (m - a) / Z95, (b - m) / Z95
    y = math.log(max(x, 1e-12))
    s = s_lo if y < m else s_hi
    return -0.5 * ((y - m) / s) ** 2 - math.log(s) - y


def wquantiles(x, w, qs):
    order = sorted(range(len(x)), key=lambda i: x[i])
    xs = [x[i] for i in order]
    ws = [w[i] for i in order]
    c, run = [], 0.0
    for wi in ws:
        run += wi
        c.append(run)
    p = [(c[i] - 0.5 * ws[i]) / c[-1] for i in range(len(xs))]
    out = []
    for q in qs:
        lo_i, hi_i = 0, len(p) - 1
        while hi_i - lo_i > 1:
            mid = (lo_i + hi_i) // 2
            if p[mid] <= q:
                lo_i = mid
            else:
                hi_i = mid
        t = (q - p[lo_i]) / (p[hi_i] - p[lo_i])
        out.append(xs[lo_i] + t * (xs[hi_i] - xs[lo_i]))
    return out


def run(label, **kw):
    rng = random.Random(20261208)

    def sn(med, lo, hi):
        s_lo, s_hi = (med - lo) / Z95, (hi - med) / Z95
        z = abs(rng.gauss(0.0, 1.0))
        return med - z * s_lo if rng.random() < 0.5 else med + z * s_hi

    def pr_p(t):
        m, a, b = logit(t[0]), logit(t[1]), logit(t[2])
        return [expit(sn(m, a, b)) for _ in range(N)]

    def pr_pos(t):
        m, a, b = math.log(t[0]), math.log(t[1]), math.log(t[2])
        return [math.exp(sn(m, a, b)) for _ in range(N)]

    def g(name, default):
        return kw.get(name, default)

    f = pr_p(g("f", P["f"]))
    rho_etc = pr_p(g("rho_etc", P["rho_etc"]))
    rho_out = pr_p(g("rho_out", P["rho_out"]))
    resid = pr_p(g("resid", P["resid"]))
    harm = pr_p(g("harm_D", P["harm_D"]))
    pre_D = pr_p(P["pre_D"])
    pre_C = pr_p(P["pre_C"])
    cfr = pr_pos(g("CFR_adj_series", CFR_ADJ))
    ct = pr_p(g("c_true", P["c_true"]))
    exC = g("external_case_factor", P["external_case_factor"])
    exD = g("external_death_factor", P["external_death_factor"])
    tC = g("external_case_temper", P["external_case_temper"])
    tD = g("external_death_temper", P["external_death_temper"])

    rC, rD, rDs, lw = [0.0] * N, [0.0] * N, [0.0] * N, [0.0] * N
    for i in range(N):
        rd = ((1 - f[i]) * rho_etc[i] + f[i] * rho_out[i]) * resid[i] * pre_D[i]
        rc = (ct[i] / (cfr[i] / harm[i])) * rd * (pre_C[i] / pre_D[i])
        rD[i] = min(max(rd, 1e-4), 1.0)
        rC[i] = min(max(rc, 1e-4), 1.0)
        rDs[i] = min(max(rd * harm[i], 1e-4), 1.0)
    for i in range(N):
        v = 0.0
        if tC > 0:
            v += tC * split_lognormal_logpdf(1.0 / rC[i], *exC)
        if tD > 0:
            v += tD * split_lognormal_logpdf(1.0 / rDs[i], *exD)
        lw[i] = v
    mx = max(lw)
    w = [math.exp(v - mx) for v in lw]
    qC = wquantiles(rC, w, QS)
    qD = wquantiles(rD, w, QS)
    qH = wquantiles(harm, w, QS)
    implied_cfr = (CFR_ADJ[0] / qH[1]) * qC[1] / qD[1]
    row = {
        "variant": label,
        "case_factor": round(1 / round(qC[1], 3), 2),
        "case_factor_90": [round(1 / round(qC[2], 3), 2), round(1 / round(qC[0], 3), 2)],
        "death_factor": round(1 / round(qD[1], 3), 2),
        "death_factor_90": [round(1 / round(qD[2], 3), 2), round(1 / round(qD[0], 3), 2)],
        "rho_C_median": round(qC[1], 3), "rho_D_median": round(qD[1], 3),
        "implied_true_cfr": round(implied_cfr, 3),
    }
    print("  %-62s cases x%.2f [%.2f, %.2f]   deaths x%.2f [%.2f, %.2f]   true CFR %.3f"
          % (label, row["case_factor"], row["case_factor_90"][0], row["case_factor_90"][1],
             row["death_factor"], row["death_factor_90"][0], row["death_factor_90"][1],
             implied_cfr))
    return row


VAR = [
    ("BASE", {}),
    ("harm_D = 0.9998 (29 Oct Ituri block spurious)", {"harm_D": [0.9998, 0.99, 0.99999]}),
    ("harm_D = 0.996 (last round's value)", {"harm_D": [0.996, 0.960, 0.9998]}),
    ("harm_D = %.3f (block wholly real)" % DIAG["harm_ratio_if_block_real"],
     {"harm_D": [round(DIAG["harm_ratio_if_block_real"], 3), 0.930, 0.980]}),
    ("rho_out = %.3f (FULL pooled swab/alert this window)"
     % DIAG["pooled_swab_per_alert_full"],
     {"rho_out": [round(DIAG["pooled_swab_per_alert_full"], 3), 0.480, 0.830]}),
    ("rho_out = %.3f (SCREEN-CONSISTENT pooled, cross-round comparable)"
     % DIAG["pooled_swab_per_alert_screen_consistent"],
     {"rho_out": [round(DIAG["pooled_swab_per_alert_screen_consistent"], 3), 0.540, 0.880]}),
    ("rho_out = %.3f (UNDAMPED family-A target)" % DIAG["rho_out_family_A_target"],
     {"rho_out": [round(DIAG["rho_out_family_A_target"], 3), 0.460, 0.820]}),
    ("rho_out = 0.615 (last round's value / family B hold)",
     {"rho_out": [0.615, 0.432, 0.788]}),
    ("rho_out = 0.591 (Reuters/Bunia national-scaled bound)",
     {"rho_out": [0.591, 0.410, 0.770]}),
    ("rho_out = 0.559 (Mongbwalu record review)", {"rho_out": [0.559, 0.390, 0.740]}),
    ("rho_out = 0.904 (WHO week-46 burial completion)",
     {"rho_out": [0.904, 0.780, 0.970]}),
    ("rho_out at its widened floor 0.432", {"rho_out": [0.432, 0.330, 0.560]}),
    ("resid = 0.898 (last round's value)", {"resid": [0.898, 0.795, 0.970]}),
    ("resid = %.3f (undamped calibration)" % DIAG["resid_calibrated"],
     {"resid": [round(DIAG["resid_calibrated"], 3), 0.800, 0.972]}),
    ("resid = %.3f (test-coverage leg alone)" % DIAG["resid_test_leg"],
     {"resid": [round(DIAG["resid_test_leg"], 3), 0.795, 0.970]}),
    ("resid = %.3f (contact-follow-up leg alone)" % DIAG["resid_follow_leg"],
     {"resid": [round(DIAG["resid_follow_leg"], 3), 0.805, 0.975]}),
    ("resid at its lower bound 0.795", {"resid": [0.795, 0.700, 0.880]}),
    ("f = 0.665 (last round's value)", {"f": [0.665, 0.577, 0.750]}),
    ("f = 0.700 (outside-network share pushed up by displacement)",
     {"f": [0.700, 0.610, 0.780]}),
    ("c_true = 0.328 (pooled BDBV meta-analysis)", {"c_true": [0.328, 0.258, 0.402]}),
    ("c_true = 0.314 (EID 2026 pre-intervention, adjusted)",
     {"c_true": [0.314, 0.218, 0.428]}),
    ("c_true = %.3f (epiforecasts structural infection CFR)" % _cfr_med,
     {"c_true": [round(_cfr_med, 3), 0.410, 0.620]}),
    ("external case likelihood OFF", {"external_case_temper": 0.0}),
    ("external case median 2.40 (last round's value)",
     {"external_case_factor": [2.40, 1.60, 4.20]}),
    ("external case median 2.17 (Imperial/INRB only)",
     {"external_case_factor": [2.17, 2.08, 2.22]}),
    ("external case median 2.11 (epiforecasts only)",
     {"external_case_factor": [2.11, 1.50, 3.00]}),
    ("external death likelihood OFF", {"external_death_temper": 0.0}),
    ("external death likelihood at full weight", {"external_death_temper": 1.0}),
    ("external death temper 0.33 (last round's value)", {"external_death_temper": 0.33}),
    ("both external likelihoods OFF",
     {"external_case_temper": 0.0, "external_death_temper": 0.0}),
]

print("FULL-POSTERIOR sensitivity, %d draws per variant" % N)
rows = [run(label, **kw) for label, kw in VAR]
json.dump({"n_draws": N, "variants": rows}, open(OUT, "w"), indent=1)
print("\nwrote %s" % OUT)
