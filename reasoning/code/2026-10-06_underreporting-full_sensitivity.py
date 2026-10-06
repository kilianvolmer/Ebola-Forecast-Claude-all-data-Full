#!/usr/bin/env python3
"""
Sensitivity of the 2026-10-06 underreporting nowcast to the two external likelihoods and to
the temper exponent EXT_D_TEMPER that discounts the epiforecasts-implied death factor.

Reuses the model module's priors and draws by importing it is not possible (it writes the CSV),
so the Monte Carlo is re-run here with the identical seed and identical prior specification.
Prints rho_C and rho_D medians and 90% bounds for a grid of temper values, so the reasoning
file can state exactly how much of the death movement the new external signal is responsible
for.
"""
import math
import random

SEED = 20261006
N = 300_000
Z95 = 1.6448536269514722
rng = random.Random(SEED)

# CFR_adj values come from the model script's STEP 1 (printed and stored in
# reasoning/code/2026-10-06_underreporting-full_cfr.json); they are constants here.
CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI = 0.5044012424518929, 0.4970, 0.5245

PRIORS = {
    "f": (0.672, 0.585, 0.755),
    "rho_etc": (0.957, 0.900, 0.991),
    "rho_out": (0.630, 0.455, 0.785),
    "resid": (0.905, 0.820, 0.975),
    "pre_D": (0.979, 0.951, 0.994),
    "pre_C": (0.984, 0.960, 0.996),
    "c_true": (0.365, 0.270, 0.500),
}
EXT_C = (2.80, 1.70, 4.70)
EXT_D = (2.20, 1.25, 3.85)


def logit(p):
    return math.log(p / (1 - p))


def expit(x):
    return 1 / (1 + math.exp(-x)) if x >= 0 else math.exp(x) / (1 + math.exp(x))


def split_normal_draw(med, lo, hi):
    s_lo, s_hi = (med - lo) / Z95, (hi - med) / Z95
    z = abs(rng.gauss(0.0, 1.0))
    return med - z * s_lo if rng.random() < 0.5 else med + z * s_hi


def prior_p(med, lo, hi, n):
    m, a, b = logit(med), logit(lo), logit(hi)
    return [expit(split_normal_draw(m, a, b)) for _ in range(n)]


def prior_pos(med, lo, hi, n):
    m, a, b = math.log(med), math.log(lo), math.log(hi)
    return [math.exp(split_normal_draw(m, a, b)) for _ in range(n)]


def sl_logpdf(x, med, lo, hi):
    m, a, b = math.log(med), math.log(lo), math.log(hi)
    s_lo, s_hi = (m - a) / Z95, (b - m) / Z95
    y = math.log(max(x, 1e-12))
    s = s_lo if y < m else s_hi
    return -0.5 * ((y - m) / s) ** 2 - math.log(s) - y


def wq(x, w, qs):
    order = sorted(range(len(x)), key=lambda i: x[i])
    xs = [x[i] for i in order]
    ws = [w[i] for i in order]
    c, run = [], 0.0
    for wi in ws:
        run += wi
        c.append(run)
    tot = c[-1]
    p = [(c[i] - 0.5 * ws[i]) / tot for i in range(len(xs))]
    out = []
    for q in qs:
        if q <= p[0]:
            out.append(xs[0])
            continue
        if q >= p[-1]:
            out.append(xs[-1])
            continue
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


# NOTE: the draw ORDER must match the model script exactly for the seed to reproduce it.
f = prior_p(*PRIORS["f"], N)
rho_etc = prior_p(*PRIORS["rho_etc"], N)
rho_out = prior_p(*PRIORS["rho_out"], N)
resid = prior_p(*PRIORS["resid"], N)
pre_D = prior_p(*PRIORS["pre_D"], N)
pre_C = prior_p(*PRIORS["pre_C"], N)
CFR_adj = prior_pos(CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, N)
c_true = prior_p(*PRIORS["c_true"], N)

rho_D, rho_C = [0.0] * N, [0.0] * N
for i in range(N):
    rd = ((1 - f[i]) * rho_etc[i] + f[i] * rho_out[i]) * resid[i] * pre_D[i]
    rc = (c_true[i] / CFR_adj[i]) * rd * (pre_C[i] / pre_D[i])
    rho_D[i] = min(max(rd, 1e-4), 1.0)
    rho_C[i] = min(max(rc, 1e-4), 1.0)

lc = [sl_logpdf(1 / rho_C[i], *EXT_C) for i in range(N)]
ld = [sl_logpdf(1 / rho_D[i], *EXT_D) for i in range(N)]
QS = [0.05, 0.50, 0.95]

print("%-34s %-28s %-28s" % ("configuration", "rho_C  5% / 50% / 95%", "rho_D  5% / 50% / 95%"))
print("-" * 92)


def show(name, logw):
    if logw is None:
        w = [1.0] * N
    else:
        mx = max(logw)
        w = [math.exp(v - mx) for v in logw]
    qc = wq(rho_C, w, QS)
    qd = wq(rho_D, w, QS)
    print("%-34s %6.3f %6.3f %6.3f (x%.2f)  %6.3f %6.3f %6.3f (x%.2f)"
          % (name, qc[0], qc[1], qc[2], 1 / qc[1], qd[0], qd[1], qd[2], 1 / qd[1]))


show("no external likelihood", None)
show("case likelihood only", lc)
for tmp in (0.0, 0.15, 0.30, 0.50, 0.75, 1.00):
    show("case + death lik, temper=%.2f" % tmp, [lc[i] + tmp * ld[i] for i in range(N)])
show("death likelihood only (temper 1)", ld)
