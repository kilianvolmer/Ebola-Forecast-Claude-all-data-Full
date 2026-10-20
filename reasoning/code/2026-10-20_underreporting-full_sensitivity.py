#!/usr/bin/env python3
"""
Sensitivity of the 2026-10-20 underreporting nowcast to the two EXTERNAL likelihoods, to the
death-likelihood temper, and to alternative case likelihoods.  Re-runs the full Monte Carlo
from the same priors and seed as the model script, changing only the weighting.

Run:  /usr/bin/python3 -I <this file>
"""
import importlib.util
import math
import os
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
MODEL = os.path.join(REPO, "reasoning", "code", "2026-10-20_underreporting-full_model.py")

# load the model module WITHOUT re-emitting the CSV: import its helpers by exec of the prior
# block only would be fragile, so instead re-implement the (tiny) sampling here with the same
# seed and the same prior triples, which are copied verbatim from the model script.
SEED = 20261020
N = 300_000
Z95 = 1.6448536269514722
rng = random.Random(SEED)

# priors -- verbatim from 2026-10-20_underreporting-full_model.py
F = (0.662, 0.575, 0.748)
E = (0.953, 0.895, 0.989)
O = (0.645, 0.455, 0.795)
R = (0.910, 0.815, 0.977)
PD = (0.980, 0.952, 0.994)
PC = (0.985, 0.961, 0.996)
CT = (0.365, 0.265, 0.500)
# CFR_adj is computed by the model script from the series; its three values are reproduced
# here from reasoning/code/2026-10-20_underreporting-full_cfr.json
CA = (0.501875357434823, 0.494585031176658, 0.5210933489109664)

EXT_C = (2.70, 1.65, 4.70)
EXT_D = (2.20, 1.25, 3.85)

QS = [0.05, 0.50, 0.95]


def logit(p):
    return math.log(p / (1.0 - p))


def expit(x):
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def split_normal_draw(med, lo, hi):
    s_lo = (med - lo) / Z95
    s_hi = (hi - med) / Z95
    z = abs(rng.gauss(0.0, 1.0))
    return med - z * s_lo if rng.random() < 0.5 else med + z * s_hi


def prior_p(t, n):
    m, a, b = logit(t[0]), logit(t[1]), logit(t[2])
    return [expit(split_normal_draw(m, a, b)) for _ in range(n)]


def prior_pos(t, n):
    m, a, b = math.log(t[0]), math.log(t[1]), math.log(t[2])
    return [math.exp(split_normal_draw(m, a, b)) for _ in range(n)]


def split_lognormal_logpdf(x, t):
    m, a, b = math.log(t[0]), math.log(t[1]), math.log(t[2])
    s_lo, s_hi = (m - a) / Z95, (b - m) / Z95
    y = math.log(max(x, 1e-12))
    s = s_lo if y < m else s_hi
    return -0.5 * ((y - m) / s) ** 2 - math.log(s) - y


def wquantiles(x, w, qs):
    order = sorted(range(len(x)), key=lambda i: x[i])
    xs = [x[i] for i in order]
    ws = [w[i] for i in order]
    c = []
    run = 0.0
    for wi in ws:
        run += wi
        c.append(run)
    p = [(c[i] - 0.5 * ws[i]) / c[-1] for i in range(len(xs))]
    out = []
    for q in qs:
        lo_i, hi_i = 0, len(p) - 1
        if q <= p[0]:
            out.append(xs[0]); continue
        if q >= p[-1]:
            out.append(xs[-1]); continue
        while hi_i - lo_i > 1:
            mid = (lo_i + hi_i) // 2
            if p[mid] <= q:
                lo_i = mid
            else:
                hi_i = mid
        t = (q - p[lo_i]) / (p[hi_i] - p[lo_i])
        out.append(xs[lo_i] + t * (xs[hi_i] - xs[lo_i]))
    return out


f = prior_p(F, N)
rho_etc = prior_p(E, N)
rho_out = prior_p(O, N)
resid = prior_p(R, N)
pre_D = prior_p(PD, N)
pre_C = prior_p(PC, N)
cfr_adj = prior_pos(CA, N)
c_true = prior_p(CT, N)

rho_D = [0.0] * N
rho_C = [0.0] * N
for i in range(N):
    rd = ((1 - f[i]) * rho_etc[i] + f[i] * rho_out[i]) * resid[i] * pre_D[i]
    rc = (c_true[i] / cfr_adj[i]) * rd * (pre_C[i] / pre_D[i])
    rho_D[i] = min(max(rd, 1e-4), 1.0)
    rho_C[i] = min(max(rc, 1e-4), 1.0)

lc_base = [split_lognormal_logpdf(1.0 / rho_C[i], EXT_C) for i in range(N)]
ld_base = [split_lognormal_logpdf(1.0 / rho_D[i], EXT_D) for i in range(N)]


def run(label, case_t=None, temper=0.0):
    if case_t is None:
        lc = [0.0] * N
    elif case_t == EXT_C:
        lc = lc_base
    else:
        lc = [split_lognormal_logpdf(1.0 / rho_C[i], case_t) for i in range(N)]
    lw = [lc[i] + temper * ld_base[i] for i in range(N)]
    mx = max(lw)
    w = [math.exp(v - mx) for v in lw]
    qc = wquantiles(rho_C, w, QS)
    qd = wquantiles(rho_D, w, QS)
    print("  %-58s rho_C %.3f / %.3f / %.3f    rho_D %.3f / %.3f / %.3f"
          % (label, qc[0], qc[1], qc[2], qd[0], qd[1], qd[2]))


print("sensitivity to the external likelihoods (5 / 50 / 95 percentiles)")
run("none (structural model only)", None, 0.0)
run("case only", EXT_C, 0.0)
run("case + death, temper 0.15", EXT_C, 0.15)
run("case + death, temper 0.25  <- USED", EXT_C, 0.25)
run("case + death, temper 0.30 (last round's temper)", EXT_C, 0.30)
run("case + death, temper 0.50", EXT_C, 0.50)
run("case + death, temper 1.00 (no discount)", EXT_C, 1.00)
print()
print("alternative CASE likelihoods (death likelihood at the used temper 0.25)")
run("last round's case likelihood 2.70 [1.70, 4.60]", (2.70, 1.70, 4.60), 0.25)
run("WHO '3 to 4 times larger' alone, 3.50 [2.80, 4.30]", (3.50, 2.80, 4.30), 0.25)
run("Africa CDC 'three times' alone, 3.00 [2.50, 3.60]", (3.00, 2.50, 3.60), 0.25)
run("model-based only (epiforecasts + IDM), 2.00 [1.50, 3.10]", (2.00, 1.50, 3.10), 0.25)
run("much wider, 2.70 [1.40, 5.50]", (2.70, 1.40, 5.50), 0.25)


# -----------------------------------------------------------------------------------------
# Counterfactual asked for in section 8.5 of the reasoning file: what does the FULL posterior
# look like if rho_out is held at the PREVIOUS round's prior (0.635 [0.450, 0.790]) instead of
# this round's 0.645 [0.455, 0.795]?  Everything else, including the seed, is unchanged.
# -----------------------------------------------------------------------------------------
def full_posterior(o_triple):
    global rng
    rng = random.Random(SEED)
    f_ = prior_p(F, N)
    e_ = prior_p(E, N)
    o_ = prior_p(o_triple, N)
    r_ = prior_p(R, N)
    pd_ = prior_p(PD, N)
    pc_ = prior_p(PC, N)
    ca_ = prior_pos(CA, N)
    ct_ = prior_p(CT, N)
    rd = [0.0] * N
    rc = [0.0] * N
    for i in range(N):
        a = ((1 - f_[i]) * e_[i] + f_[i] * o_[i]) * r_[i] * pd_[i]
        b = (ct_[i] / ca_[i]) * a * (pc_[i] / pd_[i])
        rd[i] = min(max(a, 1e-4), 1.0)
        rc[i] = min(max(b, 1e-4), 1.0)
    lw = [split_lognormal_logpdf(1.0 / rc[i], EXT_C)
          + 0.25 * split_lognormal_logpdf(1.0 / rd[i], EXT_D) for i in range(N)]
    mx = max(lw)
    w = [math.exp(v - mx) for v in lw]
    return wquantiles(rc, w, [0.5])[0], wquantiles(rd, w, [0.5])[0]


print()
print("rho_out counterfactual on the FULL posterior (same seed, everything else unchanged)")
for lbl, trip in [("rho_out 0.645 [0.455, 0.795]  <- USED", O),
                  ("rho_out 0.635 [0.450, 0.790]  (last round's prior)", (0.635, 0.450, 0.790))]:
    c, dd = full_posterior(trip)
    print("  %-52s rho_C %.4f (x%.2f)   rho_D %.4f (x%.2f)" % (lbl, c, 1 / c, dd, 1 / dd))
