#!/usr/bin/env python3
"""
2026-09-15 four-week-ahead numbers forecast - Monte-Carlo model.

Damped-rate sub-epidemic mixture for DRC (Ituri / North Kivu / Haut-Uele / other),
province-weighted marginal deaths-per-notified-case for deaths, and a
re-importation hazard model for Uganda.

Method references (all consulted on the web this run, cited in the reasoning note):
  * Chowell G, Tariq A, Hyman JM. A novel sub-epidemic modeling framework for
    short-term forecasting epidemic waves. BMC Medicine 2019;17:164.
    https://doi.org/10.1186/s12916-019-1406-6
  * Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. Multi-model forecasts of the
    ongoing Ebola epidemic in the DRC, March-October 2019.
    J R Soc Interface 2020;17(169):20200447. https://doi.org/10.1098/rsif.2020.0447
    -> 95% PI coverage by phase: incline 68.8-100%, oscillating I 37.5-65.0%,
       oscillating II 0.0-100%, decline 55.6-80.6%.  Oscillating phases are where
       coverage collapses; this outbreak is in one.  Hence wide bands.
  * Worden L, Wannier R, Hoff NA, et al. PLoS Negl Trop Dis 2019;13(8):e0007512
    (Monte-Carlo percentile prediction intervals).
  * Chowell G. Fitting dynamic models to epidemic outbreaks with quantified
    uncertainty. Infect Dis Model 2017;2(3):379-398 (ensemble parameter uncertainty).
  * WHO Ebola Response Team. NEJM 2014;371(16):1481-95 - mean serial interval
    15.3 +/- 9.3 d = mean generation time; mean incubation 11.4 d.
  * Bah EI, et al. NEJM 2014 - median onset-to-death 8 d (IQR 7-11) in confirmed EVD.
  * Hoenen T. npj Viruses 2026;4:28 - BDBV incubation 6-7 d; average BDBV CFR ~33%.
  * Kratz T, Roddy P, Tshomba Oloma A, et al. PLoS ONE 2015;10(6):e0129333 -
    2012 Isiro (DRC) BDBV: overall CFR 53.8% (52 cases), ETC-confirmed 50.0% (9/18).

Outbreak figures come only from the in-repo frame written by
reasoning/2026-09-15_numbers-forecast-full_fit.py.

Writes: forecasts/numbers/2026-09-15_full.csv
"""
import csv
import json
import math
import os
import random
import datetime as dt

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(REPO, "reasoning/2026-09-15_numbers-forecast-full_frame.json")
OUTCSV = os.path.join(REPO, "forecasts/numbers/2026-09-15_full.csv")

SEED = 20260915
N = 200_000
random.seed(SEED)

fr = json.load(open(FRAME))
FORECAST_DATE = dt.date.fromisoformat(fr["forecast_date"])
HORIZONS = [dt.date.fromisoformat(x) for x in fr["horizons"]]

DRC_ANCHOR = dt.date.fromisoformat(fr["drc"]["anchor_date"])
DRC_C0 = fr["drc"]["anchor_cases"]
DRC_D0 = fr["drc"]["anchor_deaths"]
UG_ANCHOR = dt.date.fromisoformat(fr["uganda"]["anchor_date"])
UG_C0 = fr["uganda"]["anchor_cases"]
UG_D0 = fr["uganda"]["anchor_deaths"]

# block lengths in weeks: the anchor is a Saturday, so +1 spans 8 days
DELTA = [(HORIZONS[0] - DRC_ANCHOR).days / 7.0] + [1.0, 1.0, 1.0]
print(f"forecast_date {FORECAST_DATE}  DRC anchor {DRC_ANCHOR} "
      f"({DRC_C0} cases / {DRC_D0} deaths, cum CFR {DRC_D0/DRC_C0:.4%})")
print("horizons: " + ", ".join(
    f"+{i+1} {HORIZONS[i]} ({(HORIZONS[i]-DRC_ANCHOR).days} d, block {DELTA[i]*7:.0f} d)"
    for i in range(4)))

# ==========================================================================
# 1. DRC component parameters
# ==========================================================================
pb = fr["drc"]["prov_blocks"][-1][1]
LAM = {"Ituri": pb["Ituri"], "NK": pb["North Kivu"], "HU": pb["Haut-Uélé"],
       "OTH": pb["Tshopo"] + pb["Bas Uélé"] + pb["South Kivu"] + pb["Sud Ubangi"]}
ANCHOR_WEEK_C = fr["drc"]["trailing7_cases_organic"]
ANCHOR_WEEK_D = fr["drc"]["trailing7_deaths_organic"]
PREV_WEEK_C = fr["drc"]["anchor_blocks"][-2][1]
assert abs(sum(LAM.values()) - ANCHOR_WEEK_C) < 0.51, (LAM, ANCHOR_WEEK_C)

PAR = {
    # component: (level log-sd, central r/week, r sd, r_lo, r_hi, phi, phi sd, proc sd)
    "Ituri": (0.070, -0.105, 0.118, -0.58, 0.28, 0.93, 0.10, 0.065),
    "NK":    (0.110, +0.215, 0.200, -0.45, 0.62, 0.79, 0.12, 0.120),
    "HU":    (0.220, -0.090, 0.270, -0.80, 0.70, 0.90, 0.16, 0.220),
    "OTH":   (0.320, +0.040, 0.310, -0.90, 0.90, 0.90, 0.00, 0.280),
}
EPS_SD = 0.112        # common national rate shock, per week, added to every component
NAT_PROC_SD = 0.080   # common national process noise, per block

# --- province-weighted marginal deaths per notified case -------------------
# Relative provincial lethality weights.  These are relative ASCERTAINMENT weights,
# not a claim about clinical severity (context_summary.json records WHO's own caution
# that the provincial gap may reflect health-care access, timeliness of detection,
# insecurity and surveillance sensitivity rather than biology).
# Source: context_summary.json, North Kivu health-system record - INSP confirmed-case
# fatality 63.7% on 9 September 2026 and 63.1% on 10 September, against 45.4-45.6%
# in Ituri and 48.2-48.4% nationally.  Ratio 63.4 / 45.5 = 1.393.
KREL = {"Ituri": 1.000, "NK": 63.4 / 45.5, "HU": 0.950, "OTH": 1.070}
_den = sum(LAM[p] * KREL[p] for p in LAM)
KX = ANCHOR_WEEK_D / _den
KAPPA = {p: KX * KREL[p] for p in LAM}
print("\nProvince-weighted marginal kappa pinned to the anchor week "
      f"({ANCHOR_WEEK_D:.0f} deaths / {ANCHOR_WEEK_C:.0f} cases = "
      f"{ANCHOR_WEEK_D/ANCHOR_WEEK_C:.4f}):")
for p in ("Ituri", "NK", "HU", "OTH"):
    print(f"  {p:5s} lambda0 {LAM[p]:7.1f}/wk   kappa {KAPPA[p]:.4f}")
print(f"  mixture at anchor = {sum(LAM[p]*KAPPA[p] for p in LAM)/ANCHOR_WEEK_C:.5f}")
K_NAT_SD = 0.075
K_COMP_SD = {"Ituri": 0.11, "NK": 0.15, "HU": 0.28, "OTH": 0.35}
K_RW_SD = 0.042
K_LO, K_HI = 0.34, 0.70
W_NOW, W_PREV = 0.65, 0.35   # weekly-equivalent case rates feeding deaths

# --- reporting-artefact processes -----------------------------------------
P_LUMP = 0.13            # harmonisation batch, per week (8 weeks since 22 Jul)
LUMP_MED, LUMP_LSD = 85.0, 0.85
LUMP_DSHARE = (0.45, 0.75)
P_DLUMP = 0.16           # death-only harmonisation, per week
DLUMP_MED, DLUMP_LSD = 12.0, 0.80
P_SUPPRESS = 0.26        # pay strikes / suspended zones / reporting gaps
SUPPRESS_MULT = (0.74, 0.95)
SUPPRESS_RECOVER = (0.25, 0.75)   # fraction of a suppressed block recovered next block
P_NK_RELEASE = 0.22      # North Kivu ascertainment-capacity release, upside only
NK_RELEASE_MULT = (1.04, 1.18)


def clip(x, lo, hi):
    return lo if x < lo else (hi if x > hi else x)


def simulate_drc(n=N, artefacts=True, override=None):
    """Returns per-draw lists of 4 block new-case and new-death totals."""
    outC = [[0.0] * 4 for _ in range(n)]
    outD = [[0.0] * 4 for _ in range(n)]
    for i in range(n):
        lam, r, phi = {}, {}, {}
        for p, (lsd, rc, rsd, rlo, rhi, ph, phsd, _) in PAR.items():
            lam[p] = LAM[p] * math.exp(random.gauss(0.0, lsd))
            if override is not None:
                r[p] = override.get(p, rc)
                phi[p] = override.get("phi", ph)
            else:
                r[p] = clip(random.gauss(rc, rsd), rlo, rhi)
                phi[p] = clip(random.gauss(ph, phsd), 0.45, 1.05) if phsd else ph
        eps = random.gauss(0.0, EPS_SD) if override is None else 0.0
        nk_released = False
        carry = 0.0
        prev_rate = PREV_WEEK_C     # weekly-equivalent case rate of the block before
        kf_nat = math.exp(random.gauss(0.0, K_NAT_SD)) if override is None else 1.0
        kf = {p: KAPPA[p] * kf_nat *
              (math.exp(random.gauss(0.0, K_COMP_SD[p])) if override is None else 1.0)
              for p in KAPPA}
        for b in range(4):
            d = DELTA[b]
            blockC = 0.0
            wmix = {}
            for p in PAR:
                rr = r[p] + eps
                if abs(rr) < 1e-9:
                    inc = lam[p] * d
                else:
                    inc = lam[p] * (math.exp(rr * d) - 1.0) / rr
                blockC += inc
                wmix[p] = inc
                lam[p] = lam[p] * math.exp(rr * d)
                r[p] = r[p] * (phi[p] ** d)
            # weekly-equivalent rate implied by this block, before artefacts
            rate = blockC / d
            if artefacts and override is None:
                # component process noise (applied to the block, not the level)
                nf = math.exp(random.gauss(0.0, NAT_PROC_SD * math.sqrt(d)))
                blockC *= nf
                for p in PAR:
                    wmix[p] *= nf * math.exp(
                        random.gauss(0.0, PAR[p][7] * math.sqrt(d)))
                blockC = sum(wmix.values())
                # North Kivu ascertainment-capacity release (one-sided, permanent)
                if not nk_released and random.random() < 1 - (1 - P_NK_RELEASE) ** d:
                    m = random.uniform(*NK_RELEASE_MULT)
                    wmix["NK"] *= m
                    lam["NK"] *= m
                    nk_released = True
                    blockC = sum(wmix.values())
                # suppression (recovered 55% in the following block)
                sup = 0.0
                if random.random() < 1 - (1 - P_SUPPRESS) ** d:
                    m = random.uniform(*SUPPRESS_MULT)
                    sup = blockC * (1 - m)
                    for p in wmix:
                        wmix[p] *= m
                    blockC = sum(wmix.values())
                blockC += carry
                if carry:
                    tot = sum(wmix.values())
                    for p in wmix:
                        wmix[p] += carry * (wmix[p] / tot if tot else 0.25)
                carry = sup * random.uniform(*SUPPRESS_RECOVER)
                rate = blockC / d
            # deaths: province-weighted kappa on (0.65*now + 0.35*prev) weekly rates
            dd = 0.0
            tot = sum(wmix.values())
            for p in wmix:
                share = wmix[p] / tot if tot else 0.25
                kk = kf[p]
                dd += kk * d * (W_NOW * (rate * share) + W_PREV * (prev_rate * share))
            if override is None:
                dd *= math.exp(random.gauss(0.0, K_RW_SD * math.sqrt(d)))
                mix = dd / (blockC if blockC > 0 else 1.0)
                if mix < K_LO:
                    dd = K_LO * blockC
                elif mix > K_HI:
                    dd = K_HI * blockC
            # harmonisation lumps (strictly one-sided upward)
            if artefacts and override is None:
                if random.random() < 1 - (1 - P_LUMP) ** d:
                    L = LUMP_MED * math.exp(random.gauss(0.0, LUMP_LSD))
                    blockC += L
                    dd += L * random.uniform(*LUMP_DSHARE)
                if random.random() < 1 - (1 - P_DLUMP) ** d:
                    dd += DLUMP_MED * math.exp(random.gauss(0.0, DLUMP_LSD))
            prev_rate = rate
            outC[i][b] = max(0.0, blockC)
            outD[i][b] = max(0.0, dd)
            for p in KAPPA:
                kf[p] *= math.exp(random.gauss(0.0, K_RW_SD * math.sqrt(d)))
    return outC, outD


def deterministic():
    """Central (no-noise, no-artefact) mixture path; returns block totals."""
    lam = dict(LAM)
    r = {p: PAR[p][1] for p in PAR}
    phi = {p: PAR[p][5] for p in PAR}
    out = []
    prev_rate = PREV_WEEK_C
    for b in range(4):
        d = DELTA[b]
        tot, comp = 0.0, {}
        for p in PAR:
            rr = r[p]
            inc = lam[p] * d if abs(rr) < 1e-9 else lam[p] * (math.exp(rr * d) - 1.0) / rr
            tot += inc
            comp[p] = inc
            lam[p] = lam[p] * math.exp(rr * d)
            r[p] = r[p] * (phi[p] ** d)
        rate = tot / d
        dd = sum(KAPPA[p] * d * (W_NOW * rate * comp[p] / tot
                                 + W_PREV * prev_rate * comp[p] / tot) for p in comp)
        out.append((tot, dd, rate, {p: comp[p] / d for p in comp}))
        prev_rate = rate
    return out


det = deterministic()
print("\nDeterministic central mixture (block totals / weekly-equivalent rates):")
for b, (c, dd, rate, comp) in enumerate(det):
    print(f"  +{b+1} {HORIZONS[b]}  cases {c:6.0f} (wk-eq {rate:6.0f})  deaths {dd:6.0f}"
          f"   Ituri {comp['Ituri']:5.0f}  NK {comp['NK']:5.0f}  HU {comp['HU']:4.0f}"
          f"  OTH {comp['OTH']:4.0f}   kappa {dd/c:.4f}")

print(f"\nSimulating DRC, {N:,} draws, seed {SEED} ...")
simC, simD = simulate_drc()


def _median(vals):
    s = sorted(vals)
    n = len(s)
    return 0.5 * (s[n // 2 - 1] + s[n // 2]) if n % 2 == 0 else s[n // 2]


# --- median re-centring ---------------------------------------------------
# Block incidence is a convex function of the growth rate, and the damping factor
# phi enters convexly too, so the ENSEMBLE median of a mixture of components with
# independent rate draws sits above the mixture evaluated at the median rates.
# Left alone that would make the reported median express the convexity of the
# parameterisation rather than the central epidemiological judgement (and would
# produce an *accelerating* median under a damped structure).  The ensemble is
# therefore re-centred by one multiplicative factor per block and per metric, so
# that its median reproduces the deterministic central mixture exactly.  This is a
# location shift only: relative band widths, and the implied kappa on the median
# path, are unchanged.
fC = [det[b][0] / _median([row[b] for row in simC]) for b in range(4)]
fD = [det[b][1] / _median([row[b] for row in simD]) for b in range(4)]
print("  median re-centring factors  cases: "
      + " ".join(f"+{b+1} {fC[b]:.4f}" for b in range(4))
      + " | deaths: " + " ".join(f"+{b+1} {fD[b]:.4f}" for b in range(4)))
for row in simC:
    for b in range(4):
        row[b] *= fC[b]
for row in simD:
    for b in range(4):
        row[b] *= fD[b]


def pct(sorted_vals, q):
    k = q * (len(sorted_vals) - 1)
    lo = int(math.floor(k))
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def quints(vals):
    s = sorted(vals)
    return [pct(s, 0.05), pct(s, 0.25), pct(s, 0.50), pct(s, 0.75), pct(s, 0.95)]


drc = {"cases_new": [], "deaths_new": [], "cases_cum": [], "deaths_cum": []}
for b in range(4):
    drc["cases_new"].append(quints([row[b] for row in simC]))
    drc["deaths_new"].append(quints([row[b] for row in simD]))
    drc["cases_cum"].append(quints([DRC_C0 + sum(row[:b + 1]) for row in simC]))
    drc["deaths_cum"].append(quints([DRC_D0 + sum(row[:b + 1]) for row in simD]))

print("\nDRC simulated quantiles (lo90 / lo50 / median / hi50 / hi90):")
for key in ("cases_new", "cases_cum", "deaths_new", "deaths_cum"):
    print(f"  {key:11s}: " + " | ".join(
        f"+{b+1} " + "/".join(f"{v:.0f}" for v in drc[key][b]) for b in range(4)))

# path-consistent implied CFR (joint percentiles within each simulated path)
print("\nPath-consistent implied cumulative CFR:")
for b in range(4):
    v = sorted((DRC_D0 + sum(rd[:b + 1])) / (DRC_C0 + sum(rc[:b + 1]))
               for rc, rd in zip(simC, simD))
    print(f"  +{b+1} {HORIZONS[b]}   5% {pct(v,0.05):.2%}  25% {pct(v,0.25):.2%}  "
          f"50% {pct(v,0.50):.2%}  75% {pct(v,0.75):.2%}  95% {pct(v,0.95):.2%}")
print("\nPath-consistent implied marginal deaths per notified case:")
for b in range(4):
    v = sorted(rd[b] / rc[b] for rc, rd in zip(simC, simD) if rc[b] > 0)
    print(f"  +{b+1} {HORIZONS[b]}   5% {pct(v,0.05):.3f}  50% {pct(v,0.50):.3f}  "
          f"95% {pct(v,0.95):.3f}")

# ==========================================================================
# 2. Scenario coverage audit of the DRC cumulative-case band
#    (calibration check, not extra forecasts; scenarios run UNDAMPED)
# ==========================================================================
def scenario_cum(level_wk, r_wk, comp=None, comp_r=None):
    cum, out = DRC_C0, []
    if comp is None:
        lam = level_wk
        for b in range(4):
            d = DELTA[b]
            inc = lam * d if abs(r_wk) < 1e-9 else lam * (math.exp(r_wk * d) - 1) / r_wk
            cum += inc
            lam *= math.exp(r_wk * d)
            out.append(cum)
    else:
        lam = dict(comp)
        for b in range(4):
            d = DELTA[b]
            tot = 0.0
            for p in lam:
                rr = comp_r[p]
                tot += lam[p] * d if abs(rr) < 1e-9 else lam[p] * (math.exp(rr * d) - 1) / rr
                lam[p] *= math.exp(rr * d)
            cum += tot
            out.append(cum)
    return out


def where(v, b):
    lo90, lo50, _, hi50, hi90 = drc["cases_cum"][b]
    if lo50 <= v <= hi50:
        return "50%"
    if lo90 <= v <= hi90:
        return "90%"
    return "OUTSIDE"


f = fr["drc"]["fits"]
SCEN = [
    ("Flat at the observed anchor block (596/wk)", scenario_cum(596.0, 0.0)),
    ("8-week mean level, flat (573/wk)", scenario_cum(573.0, 0.0)),
    ("1-week block ratio, undamped (+0.057/wk)", scenario_cum(596.0, fr["drc"]["log_ratio_1wk"])),
    ("2-week mean block ratio, undamped (+0.062/wk)", scenario_cum(596.0, fr["drc"]["log_ratio_2wk"])),
    ("3-week mean block ratio, undamped (+0.016/wk)", scenario_cum(596.0, fr["drc"]["log_ratio_3wk"])),
    (f"DOW-adj 10-day fit ({f['10']['level_cases']:.0f}/wk, {f['10']['cases_adj']:+.3f})",
     scenario_cum(f["10"]["level_cases"], f["10"]["cases_adj"])),
    (f"DOW-adj 14-day fit ({f['14']['level_cases']:.0f}/wk, {f['14']['cases_adj']:+.3f})",
     scenario_cum(f["14"]["level_cases"], f["14"]["cases_adj"])),
    (f"DOW-adj 21-day fit ({f['21']['level_cases']:.0f}/wk, {f['21']['cases_adj']:+.3f})",
     scenario_cum(f["21"]["level_cases"], f["21"]["cases_adj"])),
    (f"DOW-adj 28-day fit ({f['28']['level_cases']:.0f}/wk, {f['28']['cases_adj']:+.3f})",
     scenario_cum(f["28"]["level_cases"], f["28"]["cases_adj"])),
    ("Province mixture, NK repeats +0.417/wk undamped, Ituri -0.172",
     scenario_cum(None, None, {"Ituri": LAM["Ituri"], "NK": LAM["NK"], "HU": LAM["HU"], "OTH": LAM["OTH"]},
                  {"Ituri": -0.1715, "NK": +0.4174, "HU": -0.1396, "OTH": 0.0})),
    ("Province mixture, NK flat, Ituri -0.105",
     scenario_cum(None, None, dict(LAM), {"Ituri": -0.105, "NK": 0.0, "HU": -0.09, "OTH": 0.0})),
    ("Province mixture, all components at Ituri's last rate (-0.172)",
     scenario_cum(None, None, dict(LAM), {p: -0.1715 for p in LAM})),
    ("WHO IHR EC case-based Rt 1.24 (+0.098/wk)", scenario_cum(596.0, 0.098)),
    ("WHO IHR EC mortality-based Rt 1.55 (+0.199/wk)", scenario_cum(596.0, 0.199)),
    ("Prior run's central path (563/wk continuation)", scenario_cum(563.0, -0.008)),
    ("Official 'peak passed' claim: sustained undamped -0.15/wk", scenario_cum(596.0, -0.15)),
    ("Sustained undamped decline -0.25/wk", scenario_cum(596.0, -0.25)),
    ("Sustained undamped decline -0.40/wk", scenario_cum(596.0, -0.40)),
    ("Renewed undamped growth +0.30/wk", scenario_cum(596.0, 0.30)),
]
print("\nScenario coverage audit of the DRC cumulative-case band:")
for name, path in SCEN:
    print(f"  {name:62s} " + "  ".join(
        f"+{b+1} {path[b]:7.0f} {where(path[b], b):>7s}" for b in range(4)))

# ==========================================================================
# 3. Uganda - re-importation hazard
# ==========================================================================
# In-repo evidence rules out a Ugandan confirmed case through 6 September 2026
# (WHO weekly external situation report 17, data as of 6 September: status ended,
# no new confirmed case and no new confirmed death in the last seven days,
# cumulative unchanged at 20/2).  The hazard therefore starts on 7 September.
UG_CLEAN_TO = dt.date(2026, 9, 6)
UG_HAZ = [0.085, 0.093, 0.101, 0.109]     # per week, rising
UG_GEOM = [0.55, 0.58, 0.61, 0.64]        # geometric continuation -> mean cluster 2.2-2.8
UG_DEATH_PER_CASE = 0.35

ug_days = []
start = UG_CLEAN_TO + dt.timedelta(days=1)
for b in range(4):
    end = HORIZONS[b]
    ug_days.append(max(0, (end - max(start, HORIZONS[b - 1] if b else start)).days
                       + (1 if b == 0 else 0)))
# explicit, readable at-risk windows
ug_days = [(HORIZONS[0] - UG_CLEAN_TO).days, 7, 7, 7]
print(f"\nUganda: anchor {UG_ANCHOR} {UG_C0}/{UG_D0}; clean through {UG_CLEAN_TO} "
      f"(WHO ESR 17); at-risk windows (days): {ug_days}")

ugC = [[0] * 4 for _ in range(N)]
ugD = [[0] * 4 for _ in range(N)]
for i in range(N):
    for b in range(4):
        p = 1 - (1 - UG_HAZ[b]) ** (ug_days[b] / 7.0)
        if random.random() < p:
            k, g = 1, UG_GEOM[b]
            while random.random() < g:
                k += 1
            ugC[i][b] = k
            ugD[i][b] = sum(1 for _ in range(k) if random.random() < UG_DEATH_PER_CASE)

uga = {}
for key, sim, anchor in (("cases_new", ugC, None), ("deaths_new", ugD, None)):
    uga[key] = [quints([row[b] for row in sim]) for b in range(4)]
uga["cases_cum"] = [quints([UG_C0 + sum(row[:b + 1]) for row in ugC]) for b in range(4)]
uga["deaths_cum"] = [quints([UG_D0 + sum(row[:b + 1]) for row in ugD]) for b in range(4)]
for b in range(4):
    pc = sum(1 for row in ugC if sum(row[:b + 1]) > 0) / N
    pd_ = sum(1 for row in ugD if sum(row[:b + 1]) > 0) / N
    print(f"  +{b+1} {HORIZONS[b]}  P(>=1 new confirmed case) {pc:.1%}   "
          f"P(>=1 new confirmed death) {pd_:.1%}")

# floors so a live hazard is never displayed with zero upside (documented)
UG_FLOOR_NEWC_HI90 = 2
UG_FLOOR_NEWD_HI90 = 1

# ==========================================================================
# 4. Assemble the CSV
# ==========================================================================
def order_fix(v):
    x = [max(0, int(round(t))) for t in v]
    for i in range(1, 5):
        if x[i] < x[i - 1]:
            x[i] = x[i - 1]
    return x


rows = []


def emit(country, anchor_date, metric, typ, q):
    for b in range(4):
        lo90, lo50, med, hi50, hi90 = q[b]
        rows.append({
            "forecast_date": FORECAST_DATE.isoformat(),
            "anchor_date": anchor_date.isoformat(),
            "days_from_anchor": (HORIZONS[b] - anchor_date).days,
            "country": country, "metric": metric, "type": typ,
            "horizon": f"+{b+1}", "horizon_date": HORIZONS[b].isoformat(),
            "median": med, "lo50": lo50, "hi50": hi50, "lo90": lo90, "hi90": hi90,
        })


drc_out = {k: [order_fix(drc[k][b]) for b in range(4)] for k in drc}
for nk_, ck_, anchor in (("cases_new", "cases_cum", DRC_C0),
                         ("deaths_new", "deaths_cum", DRC_D0)):
    run = anchor
    for b in range(4):
        run += drc_out[nk_][b][2]
        q = drc_out[ck_][b]
        q[2] = run
        q[0] = max(anchor, min(q[0], q[2]))
        q[1] = max(q[0], min(q[1], q[2]))
        q[3] = max(q[3], q[2])
        q[4] = max(q[4], q[3])

emit("DRC", DRC_ANCHOR, "cases", "new", drc_out["cases_new"])
emit("DRC", DRC_ANCHOR, "cases", "cumulative", drc_out["cases_cum"])
emit("DRC", DRC_ANCHOR, "deaths", "new", drc_out["deaths_new"])
emit("DRC", DRC_ANCHOR, "deaths", "cumulative", drc_out["deaths_cum"])

ug_out = {k: [order_fix(uga[k][b]) for b in range(4)] for k in uga}
for b in range(4):
    ug_out["cases_new"][b][4] = max(ug_out["cases_new"][b][4], UG_FLOOR_NEWC_HI90)
    ug_out["deaths_new"][b][4] = max(ug_out["deaths_new"][b][4], UG_FLOOR_NEWD_HI90)
run_c, run_d = UG_C0, UG_D0
for b in range(4):
    run_c += ug_out["cases_new"][b][2]
    run_d += ug_out["deaths_new"][b][2]
    for key, run, anchor in (("cases_cum", run_c, UG_C0), ("deaths_cum", run_d, UG_D0)):
        q = ug_out[key][b]
        q[2] = run
        q[0] = max(anchor, min(q[0], q[2]))
        q[1] = max(q[0], min(q[1], q[2]))
        q[3] = max(q[3], q[2])
        q[4] = max(q[4], q[3])
for key in ("cases_cum", "deaths_cum"):
    for b in range(1, 4):
        for i in (3, 4):
            ug_out[key][b][i] = max(ug_out[key][b][i], ug_out[key][b - 1][i])

emit("Uganda", UG_ANCHOR, "cases", "new", ug_out["cases_new"])
emit("Uganda", UG_ANCHOR, "cases", "cumulative", ug_out["cases_cum"])
emit("Uganda", UG_ANCHOR, "deaths", "new", ug_out["deaths_new"])
emit("Uganda", UG_ANCHOR, "deaths", "cumulative", ug_out["deaths_cum"])

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
os.makedirs(os.path.dirname(OUTCSV), exist_ok=True)
with open(OUTCSV, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=HEADER)
    w.writeheader()
    for r in rows:
        w.writerow(r)
print(f"\nwrote {OUTCSV}  ({len(rows)} rows)")

# ==========================================================================
# 5. Self-check
# ==========================================================================
ok = True


def check(cond, msg):
    global ok
    if not cond:
        ok = False
        print("  FAIL: " + msg)


check(len(rows) == 32, "row count != 32")
for c in ("DRC", "Uganda"):
    check(sum(1 for r in rows if r["country"] == c) == 16, f"{c} != 16 rows")
for r in rows:
    v = [r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"]]
    check(all(isinstance(x, int) and x >= 0 for x in v),
          f"non-integer/negative in {r['country']} {r['metric']} {r['type']} {r['horizon']}")
    check(v == sorted(v),
          f"ordering in {r['country']} {r['metric']} {r['type']} {r['horizon']}")
    check((dt.date.fromisoformat(r["horizon_date"])
           - dt.date.fromisoformat(r["anchor_date"])).days == r["days_from_anchor"],
          f"days_from_anchor mismatch {r['country']} {r['horizon']}")

for country, anchor_c, anchor_d in (("DRC", DRC_C0, DRC_D0), ("Uganda", UG_C0, UG_D0)):
    for metric, anchor in (("cases", anchor_c), ("deaths", anchor_d)):
        nw = [r for r in rows if r["country"] == country and r["metric"] == metric
              and r["type"] == "new"]
        cu = [r for r in rows if r["country"] == country and r["metric"] == metric
              and r["type"] == "cumulative"]
        nw.sort(key=lambda r: r["horizon"])
        cu.sort(key=lambda r: r["horizon"])
        run = anchor
        prev_w50 = prev_w90 = -1
        for i in range(4):
            run += nw[i]["median"]
            check(cu[i]["median"] == run,
                  f"{country} {metric} cumulative median != anchor+sum(new) at +{i+1}")
            check(cu[i]["lo90"] >= anchor, f"{country} {metric} cumulative lo90 < anchor at +{i+1}")
            w50 = cu[i]["hi50"] - cu[i]["lo50"]
            w90 = cu[i]["hi90"] - cu[i]["lo90"]
            check(w50 >= prev_w50, f"{country} {metric} cumulative 50% band narrows at +{i+1}")
            check(w90 >= prev_w90, f"{country} {metric} cumulative 90% band narrows at +{i+1}")
            prev_w50, prev_w90 = w50, w90

print("\n  implied cumulative CFR on the DRC median path:")
cc = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
             and r["type"] == "cumulative"], key=lambda r: r["horizon"])
dd = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
             and r["type"] == "cumulative"], key=lambda r: r["horizon"])
for i in range(4):
    frac = dd[i]["median"] / cc[i]["median"]
    print(f"    +{i+1} {cc[i]['horizon_date']}  {dd[i]['median']}/{cc[i]['median']} = {frac:.2%}")
    check(0.40 <= frac <= 0.55, f"implied cumulative CFR out of the data-supported band at +{i+1}")
nc_ = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
              and r["type"] == "new"], key=lambda r: r["horizon"])
nd_ = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
              and r["type"] == "new"], key=lambda r: r["horizon"])
print("  implied marginal deaths per notified case (median path):")
for i in range(4):
    m = nd_[i]["median"] / nc_[i]["median"]
    print(f"    +{i+1} {nd_[i]['median']}/{nc_[i]['median']} = {m:.3f}")
    check(0.38 <= m <= 0.62, f"marginal kappa out of band at +{i+1}")
    print(f"       weekly-equivalent new cases {nc_[i]['median']/DELTA[i]:.0f}")

print("\nself-check: " + ("PASS" if ok else "FAIL"))
