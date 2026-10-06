"""Sensitivity of the deterministic central path to each named judgement call.
Re-runs only the deterministic mixture (no Monte Carlo), so it isolates the median."""
import math, importlib.util, os, sys, io, contextlib

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
DEL  = [9 / 7, 1.0, 1.0, 1.0]
ANCHOR_C, ANCHOR_D = 8442, 4080
SPLIT = {"Ituri": 272.0, "North Kivu": 151.0, "Haut-Uele": 24.0, "Tshopo": 4.0, "Other": 2.0}
PREV  = {"Ituri": 223.0, "North Kivu": 118.0, "Haut-Uele": 26.0, "Tshopo": 4.0, "Other": 4.0}
WEEK, PREVWEEK = 453.0, 375.0
FITTED = 430.3
BASE_R = {"Ituri": -0.075, "North Kivu": -0.030, "Haut-Uele": -0.030, "Tshopo": 0.020, "Other": 0.080}
BASE   = dict(shrink=0.40, phi=0.92, kappa=0.4840, lagw=0.72, kdrift=-0.010, rshift=0.0)
CFR = {"Ituri": 46.1, "North Kivu": 59.3, "Haut-Uele": 40.4, "Tshopo": 48.33, "Other": 48.33}
NAT = 100.0 * ANCHOR_D / ANCHOR_C

def run(shrink, phi, kappa, lagw, kdrift, rshift):
    L0 = math.exp((1 - shrink) * math.log(WEEK) + shrink * math.log(FITTED))
    r  = {n: (BASE_R[n] + rshift) or 1e-9 for n in SPLIT}
    cur = {n: L0 * SPLIT[n] / WEEK for n in SPLIT}
    prv = {n: L0 * PREV[n] / PREVWEEK for n in SPLIT}
    lagp = {n: lagw * cur[n] + (1 - lagw) * prv[n] for n in SPLIT}
    ratio = {n: CFR[n] / NAT for n in SPLIT}
    mix = sum(lagp[n] * ratio[n] for n in SPLIT) / sum(lagp.values())
    kp  = {n: kappa * ratio[n] / mix for n in SPLIT}
    lam = {n: cur[n] / ((1 - math.exp(-r[n])) / r[n]) for n in SPLIT}
    prev, cc, cd, cases, dths = dict(cur), ANCHOR_C, ANCHOR_D, [], []
    kd, cw = kdrift, 0.0
    for D in DEL:
        m, tot = {}, 0.0
        for n in SPLIT:
            f = (math.exp(r[n] * D) - 1) / r[n]
            inc = lam[n] * f; m[n] = inc / D; tot += inc
            lam[n] *= math.exp(r[n] * D); r[n] *= phi ** D
        cw += D
        lag = {n: lagw * m[n] + (1 - lagw) * prev[n] for n in SPLIT}
        km = sum(kp[n] * lag[n] for n in SPLIT) / sum(lag.values()) * math.exp(kd * cw)
        d = km * sum(lag.values()) * D
        prev = dict(m); kd *= 0.90 ** D
        cc += tot; cd += d; cases.append(tot); dths.append(d)
    return cases, dths, cc, cd

b_c, b_d, b_cc, b_cd = run(**BASE)
print(f"{'variant':52s} {'new +1':>8} {'new +4':>8} {'sum new':>8} {'cum C+4':>9} {'cum D+4':>9}  (change in SUM of new cases / deaths)")
def show(label, kw):
    p = dict(BASE); p.update(kw)
    c, d, cc, cd = run(**p)
    print(f"{label:52s} {c[0]:8.0f} {c[3]:8.0f} {sum(c):8.0f} {cc:9.0f} {cd:9.0f}"
          f"   ({100*(sum(c)/sum(b_c)-1):+.1f}% / {100*(sum(d)/sum(b_d)-1):+.1f}%)")
show("BASE", {})
for v in (0.0, 0.2, 0.6, 1.0):
    show(f"ANCHOR_SHRINK_W = {v:.2f}  (base 0.40)", dict(shrink=v))
for v in (0.80, 0.86, 0.96, 1.00):
    show(f"damping phi = {v:.2f}  (base 0.92)", dict(phi=v))
for v in (-0.04, -0.02, +0.02, +0.04):
    show(f"all component rates shifted {v:+.3f}/wk", dict(rshift=v))
for v in (0.455, 0.470, 0.500, 0.515):
    show(f"KAPPA_BASE = {v:.3f}  (base 0.484)", dict(kappa=v))
for v in (0.60, 0.80):
    show(f"LAG_W = {v:.2f}  (base 0.72)", dict(lagw=v))
for v in (-0.025, 0.0):
    show(f"KAPPA_LOGDRIFT = {v:+.3f}/wk  (base -0.010)", dict(kdrift=v))
