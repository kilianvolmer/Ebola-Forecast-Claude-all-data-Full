#!/usr/bin/env python3
# =========================================================================================
# SENSITIVITY of the 2026-10-27 underreporting nowcast to the two external likelihoods, to the
# temper on the death likelihood, and to the single parameter moves of this round.
#
# Re-runs the FULL posterior (same priors, same seed, same 300,000 draws as the model script)
# under alternative settings, so the numbers are directly comparable with the published CSV.
#   run:  /usr/bin/python3 -I reasoning/code/2026-10-27_underreporting-full_sensitivity.py
# =========================================================================================
import json
import math
import os
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
DIAG = os.path.join(REPO, "reasoning", "code",
                    "2026-10-27_underreporting-full_diagnostics.json")
OUT = os.path.join(REPO, "reasoning", "code",
                   "2026-10-27_underreporting-full_sensitivity.json")

D = json.load(open(DIAG))
P = D["priors"]
N, SEED = D["n_draws"], D["seed"]
Z95 = 1.6448536269514722
QS = [0.05, 0.50, 0.95]


def logit(p):
    return math.log(p / (1.0 - p))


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
        if q <= p[0]:
            out.append(xs[0]); continue
        if q >= p[-1]:
            out.append(xs[-1]); continue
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


def draw_all(override=None):
    """Regenerate the exact joint draw of the model script (same seed, same order)."""
    pr = {k: list(v) for k, v in P.items() if isinstance(v, list)}
    if override:
        pr.update({k: list(v) for k, v in override.items()})
    rng = random.Random(SEED)

    def sn(med, lo, hi):
        s_lo, s_hi = (med - lo) / Z95, (hi - med) / Z95
        z = abs(rng.gauss(0.0, 1.0))
        return med - z * s_lo if rng.random() < 0.5 else med + z * s_hi

    def pp(spec):
        m, a, b = logit(spec[0]), logit(spec[1]), logit(spec[2])
        return [expit(sn(m, a, b)) for _ in range(N)]

    def ppos(spec):
        m, a, b = math.log(spec[0]), math.log(spec[1]), math.log(spec[2])
        return [math.exp(sn(m, a, b)) for _ in range(N)]

    f = pp(pr["f"])
    etc = pp(pr["rho_etc"])
    out = pp(pr["rho_out"])
    res = pp(pr["resid"])
    pd_ = pp(pr["pre_D"])
    pc_ = pp(pr["pre_C"])
    ca = ppos(pr["CFR_adj"])
    ct = pp(pr["c_true"])
    rD, rC = [0.0] * N, [0.0] * N
    for i in range(N):
        rd = ((1 - f[i]) * etc[i] + f[i] * out[i]) * res[i] * pd_[i]
        rc = (ct[i] / ca[i]) * rd * (pc_[i] / pd_[i])
        rD[i] = min(max(rd, 1e-4), 1.0)
        rC[i] = min(max(rc, 1e-4), 1.0)
    return rC, rD


def posterior(rC, rD, case_lik, death_lik, temper):
    lw = [0.0] * N
    for i in range(N):
        v = 0.0
        if case_lik:
            v += split_lognormal_logpdf(1.0 / rC[i], *case_lik)
        if death_lik and temper > 0:
            v += temper * split_lognormal_logpdf(1.0 / rD[i], *death_lik)
        lw[i] = v
    mx = max(lw)
    w = [math.exp(v - mx) for v in lw]
    return wquantiles(rC, w, QS), wquantiles(rD, w, QS)


BASE_C = tuple(P["external_case_factor"])
BASE_D = tuple(P["external_death_factor"])
BASE_T = P["external_death_temper"]

rC, rD = draw_all()
rows = []


def add(name, qc, qd):
    rows.append({"scenario": name,
                 "rho_C": [round(v, 4) for v in qc],
                 "rho_D": [round(v, 4) for v in qd],
                 "case_factor_median": round(1 / qc[1], 2),
                 "death_factor_median": round(1 / qd[1], 2)})
    print("  %-62s rho_C %.3f/%.3f/%.3f   rho_D %.3f/%.3f/%.3f"
          % (name, qc[0], qc[1], qc[2], qd[0], qd[1], qd[2]))


print("posterior under alternative external likelihoods (5 / 50 / 95%):")
add("none (structural model only)", *posterior(rC, rD, None, None, 0.0))
add("case likelihood only", *posterior(rC, rD, BASE_C, None, 0.0))
for t in (0.15, 0.25, 0.40, 0.60, 1.00):
    tag = "case + death, temper %.2f%s" % (t, "  <-- PUBLISHED" if abs(t - BASE_T) < 1e-9
                                           else "")
    add(tag, *posterior(rC, rD, BASE_C, BASE_D, t))
print("\nalternative CASE likelihoods (death likelihood at the published temper):")
for name, spec in [
        ("last round's case likelihood 2.70 [1.65, 4.70]", (2.70, 1.65, 4.70)),
        ("WHO IHR EC 3-4x alone (3.50 [2.80, 4.30])", (3.50, 2.80, 4.30)),
        ("Africa CDC 3x alone (3.00 [2.50, 3.60])", (3.00, 2.50, 3.60)),
        ("epiforecasts 23 Oct infections alone (2.25 [1.55, 3.40])", (2.25, 1.55, 3.40)),
        ("much wider (2.65 [1.40, 5.50])", (2.65, 1.40, 5.50))]:
    add(name, *posterior(rC, rD, spec, BASE_D, BASE_T))

print("\nalternative DEATH likelihoods (case likelihood at the published value):")
for name, spec in [
        ("last round's stale epiforecasts 2.20 [1.25, 3.85]", (2.20, 1.25, 3.85)),
        ("refreshed, narrow 60%% CrI envelope (2.28 [1.45, 3.35])", (2.28, 1.45, 3.35))]:
    add(name, *posterior(rC, rD, BASE_C, spec, BASE_T))

print("\nsingle-parameter re-runs of the FULL posterior (this round's moves, one at a time):")
for name, ov in [
        ("rho_out held at last round's 0.645 [0.455, 0.795]",
         {"rho_out": [0.645, 0.455, 0.795]}),
        ("resid held at last round's 0.910 [0.815, 0.977]",
         {"resid": [0.910, 0.815, 0.977]}),
        ("f held at last round's 0.662 [0.575, 0.748]", {"f": [0.662, 0.575, 0.748]}),
        ("rho_etc held at last round's 0.953 [0.895, 0.989]",
         {"rho_etc": [0.953, 0.895, 0.989]}),
        ("ALL of last round's priors, this round's CFR_adj and likelihoods",
         {"rho_out": [0.645, 0.455, 0.795], "resid": [0.910, 0.815, 0.977],
          "f": [0.662, 0.575, 0.748], "rho_etc": [0.953, 0.895, 0.989],
          "pre_D": [0.980, 0.952, 0.994], "pre_C": [0.985, 0.961, 0.996]})]:
    a, b = draw_all(ov)
    add(name, *posterior(a, b, BASE_C, BASE_D, BASE_T))

with open(OUT, "w") as fh:
    json.dump({"published": {"rho_C_median": D["rho_C_quantiles"]["0.5"],
                             "rho_D_median": D["rho_D_quantiles"]["0.5"]},
               "scenarios": rows}, fh, indent=1)
print("\nwrote %s" % OUT)
