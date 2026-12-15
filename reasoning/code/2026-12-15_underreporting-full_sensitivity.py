#!/usr/bin/env python3
# =========================================================================================
# POSTERIOR SENSITIVITY for the 2026-12-15 underreporting nowcast.
# Re-runs the FULL posterior (120,000 draws, same priors, same two tempered external
# likelihoods) under single-parameter variants.  The BASE row must reproduce the published
# medians and 90% bounds.  Writes 2026-12-15_underreporting-full_sensitivity.json.
# =========================================================================================
import json
import math
import os
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(REPO, "reasoning", "code")
DIAG = json.load(open(os.path.join(CODE, "2026-12-15_underreporting-full_diagnostics.json")))
OUT = os.path.join(CODE, "2026-12-15_underreporting-full_sensitivity.json")

N = 120_000
SEED = 20261215
Z95 = 1.6448536269514722
P = DIAG["priors"]
C_T, D_T = DIAG["anchor_cases"], DIAG["anchor_deaths"]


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


def wq(x, w, qs):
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


QS = [0.05, 0.50, 0.95]


def run(**kw):
    """One full posterior re-run.  kw overrides any (med, lo, hi) triple or temper."""
    pr = {k: list(v) if isinstance(v, list) else v for k, v in P.items()}
    for k, v in kw.items():
        pr[k] = v
    rng = random.Random(SEED)

    def sn(med, lo, hi):
        s_lo, s_hi = (med - lo) / Z95, (hi - med) / Z95
        z = abs(rng.gauss(0.0, 1.0))
        return med - z * s_lo if rng.random() < 0.5 else med + z * s_hi

    def draw_p(t):
        m, a, b = logit(t[0]), logit(t[1]), logit(t[2])
        return [expit(sn(m, a, b)) for _ in range(N)]

    def draw_pos(t):
        m, a, b = math.log(t[0]), math.log(t[1]), math.log(t[2])
        return [math.exp(sn(m, a, b)) for _ in range(N)]

    f = draw_p(pr["f"])
    etc = draw_p(pr["rho_etc"])
    out = draw_p(pr["rho_out"])
    res = draw_p(pr["resid"])
    hm = draw_p(pr["harm_D"])
    pd = draw_p(pr["pre_D"])
    pc = draw_p(pr["pre_C"])
    ca = draw_pos(pr["CFR_adj_series"])
    ct = draw_p(pr["c_true"])
    rC, rD, rDs = [0.0] * N, [0.0] * N, [0.0] * N
    for i in range(N):
        rd = ((1 - f[i]) * etc[i] + f[i] * out[i]) * res[i] * pd[i]
        rc = (ct[i] / (ca[i] / hm[i])) * rd * (pc[i] / pd[i])
        rD[i] = min(max(rd, 1e-4), 1.0)
        rC[i] = min(max(rc, 1e-4), 1.0)
        rDs[i] = min(max(rd * hm[i], 1e-4), 1.0)
    ec, ed = pr["external_case_factor"], pr["external_death_factor"]
    tc, td = pr["external_case_temper"], pr["external_death_temper"]
    lw = [0.0] * N
    for i in range(N):
        v = 0.0
        if tc > 0:
            v += tc * split_lognormal_logpdf(1.0 / rC[i], ec[0], ec[1], ec[2])
        if td > 0:
            v += td * split_lognormal_logpdf(1.0 / rDs[i], ed[0], ed[1], ed[2])
        lw[i] = v
    mx = max(lw)
    w = [math.exp(v - mx) for v in lw]
    qC, qD = wq(rC, w, QS), wq(rD, w, QS)
    qH = wq(hm, w, QS)
    cases = C_T / qC[1]
    deaths = (D_T / qH[1]) / qD[1]
    return {"case_factor": 1 / qC[1], "case_factor_90": [1 / qC[2], 1 / qC[0]],
            "death_factor": 1 / qD[1], "death_factor_90": [1 / qD[2], 1 / qD[0]],
            "rho_C": qC[1], "rho_D": qD[1],
            "implied_true_cfr": deaths / cases,
            "implied_cases": cases, "implied_deaths": deaths}


VARIANTS = [
    ("BASE", {}),
    # --- count harmonisation -----------------------------------------------------------
    ("harm_D = 0.9998 (the +314 Ituri block wholly spurious)",
     {"harm_D": [0.9998, 0.9990, 0.99995]}),
    ("harm_D = 0.997 (last round's value)", {"harm_D": [0.997, 0.965, 0.9998]}),
    ("harm_D = 0.955 (the block wholly real)", {"harm_D": [0.955, 0.940, 0.970]}),
    # --- rho_out -----------------------------------------------------------------------
    ("rho_out at last round's 0.628 (hold)", {"rho_out": [0.628, 0.432, 0.800]}),
    ("rho_out at the undamped weighted target 0.610", {"rho_out": [0.610, 0.432, 0.800]}),
    ("rho_out at family A alone, swab per NEW alert 0.633",
     {"rho_out": [0.633, 0.432, 0.800]}),
    ("rho_out at family D alone, burials per NEW alert 0.612",
     {"rho_out": [0.612, 0.432, 0.800]}),
    ("rho_out at family E alone, zone-service gap 0.565",
     {"rho_out": [0.565, 0.432, 0.800]}),
    ("rho_out at the AS-PROCESSED screen pool 0.478 (backlog taken at face value)",
     {"rho_out": [0.478, 0.432, 0.800]}),
    ("rho_out at the Reuters/Bunia national-scaled bound 0.485",
     {"rho_out": [0.485, 0.432, 0.800]}),
    ("rho_out at the Mongbwalu record review 0.559", {"rho_out": [0.559, 0.432, 0.800]}),
    ("rho_out at WHO week-46 burial completion 0.904", {"rho_out": [0.904, 0.800, 0.960]}),
    ("rho_out at its floor 0.432", {"rho_out": [0.432, 0.350, 0.600]}),
    # --- resid --------------------------------------------------------------------------
    ("resid at last round's 0.901 (hold)", {"resid": [0.901, 0.795, 0.970]}),
    ("resid at the undamped calibration 0.886", {"resid": [0.886, 0.795, 0.970]}),
    ("resid at the test-coverage leg alone 0.902", {"resid": [0.902, 0.795, 0.970]}),
    ("resid at the contact-follow-up leg alone 0.898", {"resid": [0.898, 0.795, 0.970]}),
    ("resid at the investigation-completeness leg alone 0.852",
     {"resid": [0.852, 0.795, 0.970]}),
    ("resid with the investigation gap at FACE VALUE (alpha 1.0) -> 0.874",
     {"resid": [0.874, 0.795, 0.970]}),
    ("resid at its lower bound 0.795", {"resid": [0.795, 0.700, 0.880]}),
    # --- f ------------------------------------------------------------------------------
    ("f at last round's 0.666", {"f": [0.666, 0.577, 0.750]}),
    ("f at 0.700 (the WHO deck's ~70% community-death share)", {"f": [0.700, 0.600, 0.780]}),
    # --- c_true -------------------------------------------------------------------------
    ("c_true at the pooled BDBV 0.328", {"c_true": [0.328, 0.258, 0.402]}),
    ("c_true at the EID under-ascertainment-adjusted 0.314", {"c_true": [0.314, 0.218, 0.428]}),
    ("c_true at the epiforecasts structural 0.512", {"c_true": [0.512, 0.410, 0.620]}),
    # --- external likelihoods ------------------------------------------------------------
    ("external CASE likelihood off", {"external_case_temper": 0.0}),
    ("external case median 2.44 (last round's)",
     {"external_case_factor": [2.44, 1.60, 4.20]}),
    ("external case median 2.94 (Imperial PATCH fit alone, 34%)",
     {"external_case_factor": [2.94, 1.60, 4.20]}),
    ("external case median 2.50 (Imperial SINGLE fit alone, 40%)",
     {"external_case_factor": [2.50, 1.60, 4.20]}),
    ("external case median 2.11 (epiforecasts alone)",
     {"external_case_factor": [2.11, 1.60, 4.20]}),
    ("external case median 2.41 (live anchors only, no stale blend)",
     {"external_case_factor": [2.41, 1.60, 4.20]}),
    ("external DEATH likelihood off (temper 0)", {"external_death_temper": 0.0}),
    ("external death likelihood at full weight", {"external_death_temper": 1.0}),
    ("both external likelihoods off",
     {"external_case_temper": 0.0, "external_death_temper": 0.0}),
]

res = {}
print("%-62s %8s %8s %8s" % ("variant", "case x", "death x", "CFR_true"))
for name, kw in VARIANTS:
    r = run(**kw)
    res[name] = r
    print("%-62s   x%.2f    x%.2f    %.3f"
          % (name, r["case_factor"], r["death_factor"], r["implied_true_cfr"]))
b = res["BASE"]
print("\nBASE 90%% intervals: cases x%.2f [%.2f, %.2f]   deaths x%.2f [%.2f, %.2f]"
      % (b["case_factor"], b["case_factor_90"][0], b["case_factor_90"][1],
         b["death_factor"], b["death_factor_90"][0], b["death_factor_90"][1]))
print("BASE implied corrected totals: cases %.0f   deaths %.0f"
      % (b["implied_cases"], b["implied_deaths"]))
with open(OUT, "w") as fh:
    json.dump(res, fh, indent=1)
print("wrote %s" % OUT)
