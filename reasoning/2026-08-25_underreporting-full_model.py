#!/usr/bin/env python3
"""
Underreporting (ascertainment) nowcast for the 2026 Bundibugyo virus disease outbreak.
Present-state estimate keyed to anchor_date; NOT a +1..+4-week forecast.

Estimand per country x metric:
    reporting_rate rho = reported confirmed count at the anchor / true cumulative total.

DRC route  -- mechanistic death decomposition + CFR deconvolution coherence identity,
              reweighted by an external stated-detection likelihood.
Uganda route -- component accounting (the CFR route is uninformative at n = 20).

All outbreak figures trace to files under data/. Methods and benchmarks brought from
the web are cited in reasoning/2026-08-25_underreporting-full.md section 3.
"""
import json
import math
import os

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20260825
N = 800_000
rng = np.random.default_rng(SEED)

FORECAST_DATE = "2026-08-25"
ANCHOR_DRC = "2026-08-22"
ANCHOR_UGA = "2026-07-28"

# ---------------------------------------------------------------------------
# split ("two-piece") normal sampler on a transformed scale, so that the elicited
# median and BOTH stated 90% bounds are reproduced exactly.
# ---------------------------------------------------------------------------
Z95 = 1.6448536269514722


def _split_normal(med, lo, hi, n, fwd, inv):
    m, l, h = fwd(med), fwd(lo), fwd(hi)
    s_lo = (m - l) / Z95
    s_hi = (h - m) / Z95
    left = rng.random(n) < 0.5
    z = np.abs(rng.standard_normal(n))
    x = np.where(left, m - z * s_lo, m + z * s_hi)
    return inv(x)


def logit(p):
    return np.log(p / (1 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def prob_prior(med, lo, hi, n=N):
    """probability in (0,1), split-normal on the logit scale"""
    return _split_normal(med, lo, hi, n, logit, expit)


def pos_prior(med, lo, hi, n=N):
    """positive quantity, split-normal on the log scale (split-lognormal)"""
    return _split_normal(med, lo, hi, n, np.log, np.exp)


# ---------------------------------------------------------------------------
# 1. anchors (in-repo)
# ---------------------------------------------------------------------------
C_DRC, D_DRC, R_DRC = 5514.0, 2642.0, 1200.0     # INSP SitRep N-0100, 22 Aug 2026
C_UGA, D_UGA = 20.0, 2.0                          # MoH dashboard as of 28 Jul 2026

with open(os.path.join(REPO, "reasoning",
                       "2026-08-25_underreporting-full_cfr.json")) as fh:
    CFRJ = json.load(fh)
CFR_ADJ_MED = CFRJ["central_cfr_adj"]             # 0.5219
CFR_ADJ_LO = 0.500
CFR_ADJ_HI = 0.578

# ---------------------------------------------------------------------------
# 2. DRC priors  (values, evidence and arithmetic documented in the .md)
# ---------------------------------------------------------------------------
PRIORS_DRC = {
    # true share of deaths occurring OUTSIDE the designated ETC/transit network.
    # INSP daily community share of confirmed deaths pooled 16-22 Aug = 185/317 = 0.584;
    # WHO (16 Aug) six-week average ~162 community vs 98 facility deaths/week = 0.623;
    # cumulative observed share ~0.57. Observed share is a LOWER bound on true f.
    "f":      (0.640, 0.550, 0.730),
    # capture of deaths inside the treatment/transit network
    "rho_etc": (0.955, 0.895, 0.990),
    # capture of deaths outside the network (post-mortem swab / SDB / alert channel)
    "rho_out": (0.610, 0.450, 0.780),
    # residual national reporting loss (pillars and provinces not transmitting)
    "resid":  (0.922, 0.845, 0.985),
    # pre-declaration block never captured, deaths / cases
    "pre_D":  (0.972, 0.935, 0.993),
    "pre_C":  (0.977, 0.945, 0.995),
    # true (eventual) CFR among all symptomatic BDBV cases
    "c_true": (0.380, 0.280, 0.500),
}

# external stated-detection likelihood on the CASE factor 1/rho_C.
# Africa CDC (Yap Boum, 21 Aug 2026): 30-40% of cases detected, "could be three
# times the currently known size"; WHO (22-25 Jul 2026): "two to four times".
# An official's stated range is not a credible interval, so the 90% band is widened
# beyond the two statements' union rather than taken from either verbatim.
EXT_FACTOR = (2.85, 1.85, 4.60)


def drc():
    p = {k: prob_prior(*v) if k != "c_true" else prob_prior(*v)
         for k, v in PRIORS_DRC.items()}
    cfr_adj = pos_prior(CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI)

    rho_D = ((1 - p["f"]) * p["rho_etc"] + p["f"] * p["rho_out"]) \
        * p["resid"] * p["pre_D"]
    rho_D = np.clip(rho_D, 1e-4, 1.0)

    # coherence identity:  c_true = CFR_adj * rho_C / rho_D  =>
    #                      rho_C  = (c_true / CFR_adj) * rho_D
    rho_C = (p["c_true"] / cfr_adj) * rho_D * (p["pre_C"] / p["pre_D"])
    rho_C = np.clip(rho_C, 1e-4, 1.0)

    # importance weight by the external stated-detection likelihood on 1/rho_C
    fmed, flo, fhi = EXT_FACTOR
    m, l, h = math.log(fmed), math.log(flo), math.log(fhi)
    s_lo, s_hi = (m - l) / Z95, (h - m) / Z95
    x = np.log(1.0 / rho_C)
    s = np.where(x < m, s_lo, s_hi)
    w = np.exp(-0.5 * ((x - m) / s) ** 2)
    w = w / w.sum()

    return rho_C, rho_D, w, p, cfr_adj


# ---------------------------------------------------------------------------
# 3. Uganda priors -- component accounting
#      T_C = 20 + p_prob + U_C ;   T_D = 2 + p_prob + U_C * cfr_u
# ---------------------------------------------------------------------------
def uganda():
    # WHO SR12 (data to 2 Aug 2026) carries 20 confirmed + 1 PROBABLE case and
    # 2 confirmed + 1 probable death; the MoH dashboard and Africa CDC carry only
    # the confirmed 20/2. p_prob = P(that probable event is a true BDBV case-and-death).
    p_prob = prob_prior(0.70, 0.30, 0.96)
    # symptomatic BDBV infections in Uganda never captured by any channel
    U_C = pos_prior(2.40, 0.30, 7.50)
    # CFR among the never-captured pool (enriched in survivors: nationwide swabbing
    # of non-trauma deaths ran throughout, so a death there would probably have
    # been caught)
    cfr_u = prob_prior(0.15, 0.04, 0.35)

    T_C = C_UGA + p_prob + U_C
    T_D = D_UGA + p_prob + U_C * cfr_u
    rho_C = np.clip(C_UGA / T_C, 1e-4, 1.0)
    rho_D = np.clip(D_UGA / T_D, 1e-4, 1.0)
    return rho_C, rho_D, {"p_prob": p_prob, "U_C": U_C, "cfr_u": cfr_u,
                          "T_C": T_C, "T_D": T_D}


# ---------------------------------------------------------------------------
# 4. weighted quantiles
# ---------------------------------------------------------------------------
def wq(x, q, w=None):
    idx = np.argsort(x)
    xs = x[idx]
    if w is None:
        cw = (np.arange(len(xs)) + 0.5) / len(xs)
    else:
        ws = w[idx]
        cw = np.cumsum(ws) - 0.5 * ws
        cw /= ws.sum()
    return np.interp(q, cw, xs)


QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def summarise(rho, w=None):
    lo90, lo50, med, hi50, hi90 = wq(rho, QS, w)
    return dict(median=med, lo50=lo50, hi50=hi50, lo90=lo90, hi90=hi90)


def main():
    rC, rD, w, p, cfr_adj = drc()
    uC, uD, up = uganda()

    res = {
        ("DRC", "cases"): summarise(rC, w),
        ("DRC", "deaths"): summarise(rD, w),
        ("Uganda", "cases"): summarise(uC),
        ("Uganda", "deaths"): summarise(uD),
    }

    print("=== DRC deterministic arithmetic at the medians ===")
    f, re_, ro = PRIORS_DRC["f"][0], PRIORS_DRC["rho_etc"][0], PRIORS_DRC["rho_out"][0]
    base = (1 - f) * re_ + f * ro
    print(f"  (1-f)*rho_etc + f*rho_out = {(1-f)*re_:.4f} + {f*ro:.4f} = {base:.4f}")
    step = base * PRIORS_DRC["resid"][0]
    print(f"  x resid {PRIORS_DRC['resid'][0]}          = {step:.4f}")
    rhoD_det = step * PRIORS_DRC["pre_D"][0]
    print(f"  x pre_D {PRIORS_DRC['pre_D'][0]}          = {rhoD_det:.4f}   (rho_D det.)")
    rhoC_det = (PRIORS_DRC["c_true"][0] / CFR_ADJ_MED) * rhoD_det \
        * (PRIORS_DRC["pre_C"][0] / PRIORS_DRC["pre_D"][0])
    print(f"  rho_C = (c_true/CFR_adj)*rho_D*(pre_C/pre_D) "
          f"= ({PRIORS_DRC['c_true'][0]}/{CFR_ADJ_MED:.4f})*{rhoD_det:.4f}*"
          f"{PRIORS_DRC['pre_C'][0]/PRIORS_DRC['pre_D'][0]:.4f} = {rhoC_det:.4f}")
    print(f"  MC unweighted medians: rho_C={np.median(rC):.4f}  rho_D={np.median(rD):.4f}")
    print()

    for (ctry, metric), s in res.items():
        print(f"{ctry:7s} {metric:6s}  rho={s['median']:.3f} "
              f"[50% {s['lo50']:.3f}-{s['hi50']:.3f}] "
              f"[90% {s['lo90']:.3f}-{s['hi90']:.3f}]  "
              f"factor={1/s['median']:.2f} "
              f"(90% {1/s['hi90']:.2f}-{1/s['lo90']:.2f})")

    print()
    print("=== implied corrected totals (context only) ===")
    for ctry, C, D in [("DRC", C_DRC, D_DRC), ("Uganda", C_UGA, D_UGA)]:
        sc, sd = res[(ctry, "cases")], res[(ctry, "deaths")]
        print(f"  {ctry}: cases {C/sc['median']:,.0f} "
              f"(90% {C/sc['hi90']:,.0f}-{C/sc['lo90']:,.0f});  "
              f"deaths {D/sd['median']:,.0f} "
              f"(90% {D/sd['hi90']:,.0f}-{D/sd['lo90']:,.0f})")
    sc, sd = res[("DRC", "cases")], res[("DRC", "deaths")]
    print(f"  DRC implied eventual true CFR = CFR_adj*rho_C/rho_D = "
          f"{CFR_ADJ_MED*sc['median']/sd['median']:.3f}")
    print(f"  DRC deaths-to-date / cases-to-date implied = "
          f"{(D_DRC/sd['median'])/(C_DRC/sc['median']):.3f} (right-censored, must be lower)")
    ucs, uds = res[("Uganda", "cases")], res[("Uganda", "deaths")]
    print(f"  Uganda implied true CFR = "
          f"{(D_UGA/uds['median'])/(C_UGA/ucs['median']):.3f} "
          f"(reported 0.100; WHO incl. probable 0.143)")

    # ------------------------------------------------------------------ CSV --
    outdir = os.path.join(REPO, "forecasts", "underreporting")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f"{FORECAST_DATE}_full.csv")
    hdr = ("forecast_date,anchor_date,country,metric,quantity,"
           "median,lo50,hi50,lo90,hi90\n")
    lines = [hdr]
    order = [("DRC", "cases"), ("DRC", "deaths"),
             ("Uganda", "cases"), ("Uganda", "deaths")]
    for ctry, metric in order:
        anchor = ANCHOR_DRC if ctry == "DRC" else ANCHOR_UGA
        s = res[(ctry, metric)]
        # round reporting_rate FIRST, derive the two monotone transforms from the
        # ROUNDED values, so the three rows are exactly coherent in the file.
        rr = {k: round(v, 3) for k, v in s.items()}
        lines.append(f"{FORECAST_DATE},{anchor},{ctry},{metric},reporting_rate,"
                     f"{rr['median']:.3f},{rr['lo50']:.3f},{rr['hi50']:.3f},"
                     f"{rr['lo90']:.3f},{rr['hi90']:.3f}\n")
        # tail flip: upper tail of rho is the LOWER tail of the other two
        lines.append(f"{FORECAST_DATE},{anchor},{ctry},{metric},underreporting_rate,"
                     f"{1-rr['median']:.3f},{1-rr['hi50']:.3f},{1-rr['lo50']:.3f},"
                     f"{1-rr['hi90']:.3f},{1-rr['lo90']:.3f}\n")
        lines.append(f"{FORECAST_DATE},{anchor},{ctry},{metric},underreporting_factor,"
                     f"{1/rr['median']:.2f},{1/rr['hi50']:.2f},{1/rr['lo50']:.2f},"
                     f"{1/rr['hi90']:.2f},{1/rr['lo90']:.2f}\n")
    with open(path, "w") as fh:
        fh.writelines(lines)
    print(f"\nwrote {path}  ({len(lines)-1} rows)")

    # ------------------------------------------------- sensitivity (one-at-a-time)
    print("\n=== sensitivity on the deterministic median arithmetic ===")

    def det(**kw):
        v = {k: PRIORS_DRC[k][0] for k in PRIORS_DRC}
        cadj = CFR_ADJ_MED
        for k, val in kw.items():
            if k == "cfr_adj":
                cadj = val
            elif k == "pre":
                v["pre_D"] = v["pre_C"] = val
            else:
                v[k] = val
        rD = ((1 - v["f"]) * v["rho_etc"] + v["f"] * v["rho_out"]) \
            * v["resid"] * v["pre_D"]
        rC = (v["c_true"] / cadj) * rD * (v["pre_C"] / v["pre_D"])
        return rC, rD

    scen = [("BASE", {}),
            ("c_true 0.28 (benchmark floor)", {"c_true": 0.28}),
            ("c_true 0.50 (benchmark ceiling)", {"c_true": 0.50}),
            ("CFR_adj 0.504 (3-day delay)", {"cfr_adj": 0.5041}),
            ("CFR_adj 0.572 (10-day delay)", {"cfr_adj": 0.5722}),
            ("f 0.55 (outside-network low)", {"f": 0.55}),
            ("f 0.73 (outside-network high)", {"f": 0.73}),
            ("rho_out 0.45 (swab floor)", {"rho_out": 0.45}),
            ("rho_out 0.78 (all alerts swabbed)", {"rho_out": 0.78}),
            ("no pre-declaration block", {"pre": 1.0}),
            ("resid 1.0 (no residual loss)", {"resid": 1.0})]
    print(f"{'scenario':38s} {'rho_C':>7} {'fac_C':>7} {'rho_D':>7} {'fac_D':>7}")
    for name, kw in scen:
        rC_, rD_ = det(**kw)
        print(f"{name:38s} {rC_:7.3f} {1/rC_:7.2f} {rD_:7.3f} {1/rD_:7.2f}")
    rCu, rDu = np.median(rC), np.median(rD)
    print(f"{'external likelihood dropped (MC med.)':38s} "
          f"{rCu:7.3f} {1/rCu:7.2f} {rDu:7.3f} {1/rDu:7.2f}")

    # Uganda sensitivity on the single dominant lever
    print("\n=== Uganda: p_prob sensitivity (deterministic, U_C=2.40, cfr_u=0.15) ===")
    for pp in (0.30, 0.70, 0.96):
        tC = 20 + pp + 2.40
        tD = 2 + pp + 2.40 * 0.15
        print(f"  p_prob={pp:.2f}  rho_C={20/tC:.3f} (fac {tC/20:.2f})  "
              f"rho_D={2/tD:.3f} (fac {tD/2:.2f})")

    # prior calibration check
    print("\n=== prior calibration (median / 5th / 95th reproduced?) ===")
    for k, (m, l, h) in PRIORS_DRC.items():
        s = p[k]
        q = np.quantile(s, [0.05, 0.5, 0.95])
        print(f"  {k:8s} target {m:.3f}/{l:.3f}/{h:.3f}  "
              f"got {q[1]:.3f}/{q[0]:.3f}/{q[2]:.3f}  "
              f"maxdev {max(abs(q[1]-m), abs(q[0]-l), abs(q[2]-h)):.4f}")
    q = np.quantile(cfr_adj, [0.05, 0.5, 0.95])
    print(f"  {'CFR_adj':8s} target {CFR_ADJ_MED:.3f}/{CFR_ADJ_LO:.3f}/{CFR_ADJ_HI:.3f}  "
          f"got {q[1]:.3f}/{q[0]:.3f}/{q[2]:.3f}")
    for k, tgt in [("p_prob", (0.70, 0.30, 0.96)), ("U_C", (2.40, 0.30, 7.50)),
                   ("cfr_u", (0.15, 0.04, 0.35))]:
        q = np.quantile(up[k], [0.05, 0.5, 0.95])
        print(f"  {k:8s} target {tgt[0]:.3f}/{tgt[1]:.3f}/{tgt[2]:.3f}  "
              f"got {q[1]:.3f}/{q[0]:.3f}/{q[2]:.3f}")


if __name__ == "__main__":
    main()
