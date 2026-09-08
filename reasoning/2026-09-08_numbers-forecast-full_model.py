#!/usr/bin/env python3
"""
2026-09-08 four-week-ahead numbers forecast - Monte-Carlo model.

DRC: two-plus-two sub-epidemic decomposition (Ituri / North Kivu / Haut-Uele /
rest) with damped growth rates, a common national rate shock, component and
national process noise, and one-sided reporting-artefact processes.
Method template:
  Chowell G, Tariq A, Hyman JM. BMC Medicine 2019;17:164 (sub-epidemic waves)
  Roosa K et al. J R Soc Interface 2020;17(169):20200447 (damped, not saturating)
  Worden L et al. PLoS Negl Trop Dis 2019;13(8):e0007512 (MC percentile PIs)
  Chowell G. Infect Dis Model 2017;2(3):379-398 (parameter uncertainty propagation)

Uganda: closed chain; re-importation hazard process only.

Reads  reasoning/2026-09-08_numbers-forecast-full_frame.json
Writes forecasts/numbers/2026-09-08_full.csv
"""
import csv
import json
import math
import os
import datetime as dt
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(REPO, "reasoning/2026-09-08_numbers-forecast-full_frame.json")
OUTCSV = os.path.join(REPO, "forecasts/numbers/2026-09-08_full.csv")

SEED = 20260908
NDRAW = 200000
rng = random.Random(SEED)

frame = json.load(open(FRAME))
FORECAST_DATE = dt.date.fromisoformat(frame["forecast_date"])
HORIZONS = [dt.date.fromisoformat(x) for x in frame["horizons"]]

# ---------------------------------------------------------------- DRC frame
DRC_ANCHOR = dt.date.fromisoformat(frame["drc"]["anchor_date"])
DRC_C0 = frame["drc"]["anchor_cases"]
DRC_D0 = frame["drc"]["anchor_deaths"]

# block lengths in weeks, measured from the anchor
edges = [DRC_ANCHOR] + HORIZONS
DELTA = [(edges[i + 1] - edges[i]).days / 7.0 for i in range(4)]

# ---- anchor component weekly rates: INSP provincial narration, 7 days to anchor
# (2026-08-29 -> 2026-09-05): Ituri 354, North Kivu 172, Haut-Uele 33,
# Tshopo 3, Bas Uele 1, South Kivu 0.  Sum 563 = anchor trailing-7 organic total.
LAM0 = {"ituri": 354.0, "nk": 172.0, "hu": 33.0, "other": 4.0}
LAMSD = {"ituri": 0.085, "nk": 0.15, "hu": 0.24, "other": 0.35}

# ---- central damped growth rates per week and damping factors
R0 = {"ituri": -0.07, "nk": +0.13, "hu": -0.08, "other": 0.00}
RSD = {"ituri": 0.105, "nk": 0.220, "hu": 0.260, "other": 0.300}
RLO = {"ituri": -0.55, "nk": -0.50, "hu": -0.80, "other": -0.90}
RHI = {"ituri": +0.30, "nk": +0.70, "hu": +0.70, "other": +0.90}
PHI0 = {"ituri": 0.94, "nk": 0.72, "hu": 0.90, "other": 0.90}
PHISD = {"ituri": 0.10, "nk": 0.16, "hu": 0.16, "other": 0.0}
PHILO = {"ituri": 0.60, "nk": 0.30, "hu": 0.50, "other": 0.90}
PHIHI = {"ituri": 1.12, "nk": 1.05, "hu": 1.12, "other": 0.90}

EPS_SD = 0.125          # common national rate shock, per week
NOISE_NAT = 0.090       # common national multiplicative process noise per block
NOISE = {"ituri": 0.08, "nk": 0.16, "hu": 0.26, "other": 0.30}

# ---- reporting-artefact processes (all one-sided, see reasoning section 4)
P_LUMP = 0.11           # per week: provincial-database harmonisation batch
LUMP_MED, LUMP_SD = 80.0, 0.85
LUMP_LO, LUMP_HI = 10.0, 700.0
LUMP_DSHARE = (0.45, 0.75)
P_DLUMP = 0.16          # per week: death-only harmonisation
DLUMP_MED, DLUMP_SD = 12.0, 0.80
P_SUPP = 0.20           # per week: reporting suppression
SUPP_MULT = (0.72, 0.94)
SUPP_RECOVER = 0.55
P_CAPREL = 0.15         # per block: North Kivu capacity-release detection uplift
CAPREL_MULT = (1.03, 1.15)
P_NKCATCH = 0.30        # anchor-week North Kivu first-detection catch-up that
NKCATCH_MULT = (0.80, 0.97)   # will not repeat (newly affected zones)

# ---- deaths: province-weighted marginal deaths per notified case.
# Levels are pinned to the anchor week (264 deaths on 563 cases = 0.469) with
# the between-province ratio set by INSP's provincial confirmed-case fatality
# on 3-4 September 2026 (North Kivu 66.4%/65.8% vs Ituri 45.1%, national 48.1%).
KAP_P = {"ituri": 0.411, "nk": 0.604, "hu": 0.390, "other": 0.440}
KAP_PSD = {"ituri": 0.11, "nk": 0.15, "hu": 0.28, "other": 0.35}
KAP_NATSD = 0.075       # common national factor on all provincial kappas
KAPPA_LO, KAPPA_HI = 0.33, 0.68    # truncation on the resulting mixture kappa
KAPPA_DRIFT = 0.040     # per-block random walk on the mixture kappa
W_NOW, W_LAG = 0.65, 0.35
C_PREV0 = frame["drc"]["trailing7_cases_organic"]   # 563 weekly-equivalent
DNOISE = 0.10

LEVEL_CAL = 1.0         # filled in after calibration pass


def tnorm(mu, sd, lo, hi):
    if sd <= 0:
        return mu
    for _ in range(60):
        x = rng.gauss(mu, sd)
        if lo <= x <= hi:
            return x
    return min(max(mu, lo), hi)


def block_integral(lam, r, d):
    """cases accumulated over d weeks with rate lam growing at r per week"""
    if abs(r) < 1e-9:
        return lam * d
    return lam * (math.exp(r * d) - 1.0) / r


def simulate_drc(ndraw, cal=1.0, collect=True):
    keys = list(LAM0)
    new_c = [[] for _ in range(4)]
    new_d = [[] for _ in range(4)]
    cum_c = [[] for _ in range(4)]
    cum_d = [[] for _ in range(4)]
    cfr = [[] for _ in range(4)]
    for _ in range(ndraw):
        lam = {k: LAM0[k] * cal * math.exp(rng.gauss(0, LAMSD[k])) for k in keys}
        eps = rng.gauss(0, EPS_SD)
        r = {k: min(max(R0[k] + eps + rng.gauss(0, RSD[k]), RLO[k]), RHI[k]) for k in keys}
        phi = {k: tnorm(PHI0[k], PHISD[k], PHILO[k], PHIHI[k]) for k in keys}
        knat = math.exp(rng.gauss(0, KAP_NATSD))
        kp = {k: KAP_P[k] * knat * math.exp(rng.gauss(0, KAP_PSD[k])) for k in keys}
        kdrift = 1.0
        if rng.random() < P_NKCATCH:
            lam["nk"] *= rng.uniform(*NKCATCH_MULT)

        carry = 0.0            # suppressed cases owed to the next block
        carry_d = 0.0
        c_prev_rate = C_PREV0  # weekly-equivalent organic case rate of block b-1
        cc, dd = DRC_C0, DRC_D0
        for b in range(4):
            d = DELTA[b]
            # ---- organic notifications by component
            org = {}
            for k in keys:
                v = block_integral(lam[k], r[k], d)
                v *= math.exp(rng.gauss(0, NOISE[k]))
                org[k] = v
                lam[k] = lam[k] * math.exp(r[k] * d)
                r[k] = r[k] * (phi[k] ** d)
            # North Kivu capacity-release detection uplift
            if rng.random() < P_CAPREL:
                org["nk"] *= rng.uniform(*CAPREL_MULT)
            natshock = math.exp(rng.gauss(0, NOISE_NAT))
            organic = sum(org.values()) * natshock
            c_rate = organic / d          # weekly-equivalent organic rate

            # ---- province-weighted marginal deaths per case for this block
            kmix = sum(kp[k] * org[k] for k in keys) / max(sum(org.values()), 1e-9)
            kdrift *= math.exp(rng.gauss(0, KAPPA_DRIFT))
            kap = min(max(kmix * kdrift, KAPPA_LO), KAPPA_HI)

            # ---- deaths from the organic case flow (deaths lag cases a little)
            deaths = kap * d * (W_NOW * c_rate + W_LAG * c_prev_rate)
            deaths *= math.exp(rng.gauss(0, DNOISE))
            c_prev_rate = c_rate

            rep_c, rep_d = organic, deaths

            # ---- harmonisation batch (one-sided, upward)
            if rng.random() < 1 - math.exp(-P_LUMP * d):
                size = min(max(LUMP_MED * math.exp(rng.gauss(0, LUMP_SD)),
                               LUMP_LO), LUMP_HI)
                rep_c += size
                rep_d += size * rng.uniform(*LUMP_DSHARE)
            if rng.random() < 1 - math.exp(-P_DLUMP * d):
                rep_d += DLUMP_MED * math.exp(rng.gauss(0, DLUMP_SD))

            # ---- suppression, with partial recovery in the following block
            rep_c += carry
            rep_d += carry_d
            carry = carry_d = 0.0
            if rng.random() < 1 - math.exp(-P_SUPP * d):
                m = rng.uniform(*SUPP_MULT)
                lost_c = rep_c * (1 - m)
                lost_d = rep_d * (1 - m)
                rep_c -= lost_c
                rep_d -= lost_d
                carry = lost_c * SUPP_RECOVER
                carry_d = lost_d * SUPP_RECOVER

            rep_c = max(rep_c, 0.0)
            rep_d = max(rep_d, 0.0)
            cc += rep_c
            dd += rep_d
            if collect:
                new_c[b].append(rep_c)
                new_d[b].append(rep_d)
                cum_c[b].append(cc)
                cum_d[b].append(dd)
                cfr[b].append(dd / cc)
    return new_c, new_d, cum_c, cum_d, cfr


def pct(sorted_v, q):
    n = len(sorted_v)
    i = q * (n - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    if lo == hi:
        return sorted_v[lo]
    return sorted_v[lo] + (sorted_v[hi] - sorted_v[lo]) * (i - lo)


# ------------------------------------------------------------ deterministic path
def deterministic():
    """central path with the mean NK catch-up discount applied"""
    lam = dict(LAM0)
    lam["nk"] *= 1 - P_NKCATCH * (1 - sum(NKCATCH_MULT) / 2)
    r = dict(R0)
    out = []
    cprev = C_PREV0
    for b in range(4):
        d = DELTA[b]
        tot = 0.0
        parts = {}
        for k in lam:
            v = block_integral(lam[k], r[k], d)
            parts[k] = v
            tot += v
            lam[k] = lam[k] * math.exp(r[k] * d)
            r[k] = r[k] * (PHI0[k] ** d)
        kmix = sum(KAP_P[k] * parts[k] for k in parts) / tot
        deaths = kmix * d * (W_NOW * (tot / d) + W_LAG * cprev)
        cprev = tot / d
        out.append((tot, tot / d, parts, kmix, deaths))
    return out


det = deterministic()
print("Deterministic sub-epidemic mixture (no artefacts, no noise):")
print(" blk  days   block cases   wk-equiv    Ituri     NK     HU   other  kappa_mix  deaths")
cc_, dd_ = DRC_C0, DRC_D0
for b, (tot, wk, parts, kmix, deaths) in enumerate(det):
    cc_ += tot
    dd_ += deaths
    print(f"  +{b+1}  {DELTA[b]*7:4.0f}   {tot:10.1f}  {wk:9.1f}  "
          f"{parts['ituri']:7.1f} {parts['nk']:6.1f} {parts['hu']:6.1f} {parts['other']:6.1f}"
          f"   {kmix:.4f}  {deaths:7.1f}   cum {cc_:.0f}/{dd_:.0f} CFR {dd_/cc_*100:.2f}%")
print(f"  anchor-week mixture kappa = "
      f"{sum(KAP_P[k]*LAM0[k] for k in LAM0)/sum(LAM0.values()):.4f} "
      f"(observed 264/563 = {264/563:.4f})")

# ------------------------------------------------------------ level calibration
print("\nCalibrating the level so the median reported +1 block reproduces the "
      "deterministic mixture (artefact processes are net negative in the median)...")
rng.seed(SEED)
nc, _, _, _, _ = simulate_drc(40000, cal=1.0)
med1 = pct(sorted(nc[0]), 0.5)
LEVEL_CAL = det[0][0] / med1
print(f"  uncalibrated median +1 block = {med1:.1f}; target = {det[0][0]:.1f}; "
      f"LEVEL_CAL = {LEVEL_CAL:.4f}")

rng.seed(SEED)
new_c, new_d, cum_c, cum_d, cfr = simulate_drc(NDRAW, cal=LEVEL_CAL)

Q = [0.05, 0.25, 0.5, 0.75, 0.95]
drc = {}
for name, series in (("cases_new", new_c), ("deaths_new", new_d),
                     ("cases_cum", cum_c), ("deaths_cum", cum_d)):
    drc[name] = []
    for b in range(4):
        s = sorted(series[b])
        drc[name].append([pct(s, q) for q in Q])

print("\nDRC simulated quantiles (raw, before integer rounding):")
for name in ("cases_new", "cases_cum", "deaths_new", "deaths_cum"):
    print(f" {name}")
    for b in range(4):
        v = drc[name][b]
        print(f"   +{b+1} {HORIZONS[b]}  5%={v[0]:8.1f} 25%={v[1]:8.1f} "
              f"50%={v[2]:8.1f} 75%={v[3]:8.1f} 95%={v[4]:8.1f}")

print("\nPath-consistent implied cumulative CFR:")
for b in range(4):
    s = sorted(cfr[b])
    print(f"   +{b+1} {HORIZONS[b]}  " +
          "  ".join(f"{q*100:.0f}%={pct(s,q)*100:.2f}%" for q in Q))

# ------------------------------------------------------------ scenario audit
print("\nScenario coverage audit of the DRC cumulative-case band "
      "(undamped constant-rate scenarios):")
scen = [
    ("flat at the observed anchor block (563/wk)", 563.0, 0.0),
    ("1-week block ratio, undamped (+0.066/wk)", 563.0, +0.0661),
    ("2-week mean block ratio, undamped (-0.005/wk)", 563.0, -0.0053),
    ("3-week mean block ratio, undamped (-0.048/wk)", 563.0, -0.0484),
    ("DOW-adj 10-day fit (583/wk, +0.071)", 583.0, +0.071),
    ("DOW-adj 14-day fit (584/wk, +0.084)", 584.0, +0.084),
    ("DOW-adj 21-day fit (539/wk, -0.012)", 539.0, -0.012),
    ("DOW-adj 28-day fit (519/wk, -0.047)", 519.0, -0.047),
    ("7-week mean level, flat (570/wk)", 569.7, 0.0),
    ("prior run's central path (479/wk, -0.05/wk)", 479.0, -0.05),
    ("WHO IHR EC case-based Rt 1.24 (+0.098/wk)", 563.0, +0.098),
    ("WHO IHR EC mortality-based Rt 1.55 (+0.199/wk)", 563.0, +0.199),
    ("sustained undamped decline -0.25/wk", 563.0, -0.25),
    ("sustained undamped decline -0.40/wk", 563.0, -0.40),
    ("renewed undamped growth +0.30/wk", 563.0, +0.30),
]
prov = [
    ("province mixture, NK repeats +0.41/wk undamped",
     {"ituri": (354.0, -0.031), "nk": (172.0, +0.409),
      "hu": (33.0, -0.265), "other": (4.0, 0.0)}),
    ("province mixture, NK flat, Ituri -3%/wk",
     {"ituri": (354.0, -0.031), "nk": (172.0, 0.0),
      "hu": (33.0, -0.265), "other": (4.0, 0.0)}),
    ("province mixture, all three decline at last week's Ituri rate",
     {"ituri": (354.0, -0.031), "nk": (172.0, -0.031),
      "hu": (33.0, -0.031), "other": (4.0, 0.0)}),
]


def band_label(v, b):
    lo90, lo50, _, hi50, hi90 = drc["cases_cum"][b]
    if lo50 <= v <= hi50:
        return "50%"
    if lo90 <= v <= hi90:
        return "90%"
    return "OUT"


for label, lam0, r0 in scen:
    row, cum = [], DRC_C0
    for b in range(4):
        inc = block_integral(lam0, r0, DELTA[b])
        lam0 = lam0 * math.exp(r0 * DELTA[b])
        cum += inc
        row.append(f"{cum:7.0f} {band_label(cum, b):>4}")
    print(f"  {label:52s} " + " | ".join(row))
for label, comp in prov:
    row, cum = [], DRC_C0
    st = {k: list(v) for k, v in comp.items()}
    for b in range(4):
        inc = 0.0
        for k, (lm, rr) in st.items():
            inc += block_integral(lm, rr, DELTA[b])
            st[k][0] = lm * math.exp(rr * DELTA[b])
        cum += inc
        row.append(f"{cum:7.0f} {band_label(cum, b):>4}")
    print(f"  {label:52s} " + " | ".join(row))

# ------------------------------------------------------------ Uganda
UG_ANCHOR = dt.date.fromisoformat(frame["uganda"]["anchor_date"])
UG_C0 = frame["uganda"]["anchor_cases"]
UG_D0 = frame["uganda"]["anchor_deaths"]

# In-repo evidence rules out a Ugandan confirmed case through 31 August 2026
# (WHO ESR 15 data as of 23 Aug: 38 days with no case; Africa CDC executive
# brief No.105 for 31 Aug: DRC the only active outbreak setting).  The hazard
# therefore runs only from 1 September 2026.
UG_HAZ_START = dt.date(2026, 9, 1)
UG_WINDOWS = []
prev = UG_HAZ_START - dt.timedelta(days=1)
for h in HORIZONS:
    UG_WINDOWS.append((h - prev).days)
    prev = h
# rising hazard: North Kivu (Mpondwe/Mutwanga corridor) surging, and detection
# of an importation lags further the longer the dashboard stays dormant
UG_HAZ = [0.085, 0.093, 0.102, 0.110]      # per week
UG_CONT = [0.55, 0.58, 0.61, 0.64]         # geometric continuation of cluster size
UG_PDEATH = 0.35

rng.seed(SEED + 1)
ug_new_c = [[] for _ in range(4)]
ug_new_d = [[] for _ in range(4)]
ug_cum_c = [[] for _ in range(4)]
ug_cum_d = [[] for _ in range(4)]
p_any_c = [0] * 4
p_any_d = [0] * 4
for _ in range(NDRAW):
    cc, dd = UG_C0, UG_D0
    anyc = anyd = False
    for b in range(4):
        lam = UG_HAZ[b] * UG_WINDOWS[b] / 7.0
        n_imp = 0
        # Poisson number of independent importations in the block
        L, k, p = math.exp(-lam), 0, rng.random()
        cdf = L
        while p > cdf and k < 8:
            k += 1
            L *= lam / k
            cdf += L
        n_imp = k
        nc_b = nd_b = 0
        for _i in range(n_imp):
            size = 1
            while rng.random() < UG_CONT[b] and size < 25:
                size += 1
            nc_b += size
            nd_b += sum(1 for _j in range(size) if rng.random() < UG_PDEATH)
        cc += nc_b
        dd += nd_b
        if nc_b:
            anyc = True
        if nd_b:
            anyd = True
        ug_new_c[b].append(nc_b)
        ug_new_d[b].append(nd_b)
        ug_cum_c[b].append(cc)
        ug_cum_d[b].append(dd)
        p_any_c[b] += 1 if anyc else 0
        p_any_d[b] += 1 if anyd else 0

print("\nUganda re-importation model:")
print(f"  hazard window start {UG_HAZ_START}; at-risk days per block {UG_WINDOWS}")
print("  P(>=1 new confirmed case by horizon):  " +
      "  ".join(f"+{b+1} {p_any_c[b]/NDRAW*100:.1f}%" for b in range(4)))
print("  P(>=1 new confirmed death by horizon): " +
      "  ".join(f"+{b+1} {p_any_d[b]/NDRAW*100:.1f}%" for b in range(4)))

uga = {}
for name, series in (("cases_new", ug_new_c), ("deaths_new", ug_new_d),
                     ("cases_cum", ug_cum_c), ("deaths_cum", ug_cum_d)):
    uga[name] = []
    for b in range(4):
        s = sorted(series[b])
        uga[name].append([pct(s, q) for q in Q])
print("\nUganda simulated quantiles (raw):")
for name in ("cases_new", "cases_cum", "deaths_new", "deaths_cum"):
    print(f" {name}: " + " | ".join(
        f"+{b+1} " + "/".join(f"{v:.0f}" for v in uga[name][b]) for b in range(4)))

# floors so a live hazard is never displayed with zero upside (documented)
UG_FLOOR_NEWC_HI90 = 2
UG_FLOOR_NEWD_HI90 = 1

# ------------------------------------------------------------ assemble the CSV
def order_fix(v):
    """v = [lo90, lo50, median, hi50, hi90] -> non-negative integers, ascending"""
    x = [max(0, int(round(t))) for t in v]
    for i in range(1, 5):
        if x[i] < x[i - 1]:
            x[i] = x[i - 1]
    return x


rows = []


def emit(country, anchor_date, metric, typ, quints):
    for b in range(4):
        lo90, lo50, med, hi50, hi90 = quints[b]
        rows.append({
            "forecast_date": FORECAST_DATE.isoformat(),
            "anchor_date": anchor_date.isoformat(),
            "days_from_anchor": (HORIZONS[b] - anchor_date).days,
            "country": country,
            "metric": metric,
            "type": typ,
            "horizon": f"+{b+1}",
            "horizon_date": HORIZONS[b].isoformat(),
            "median": med, "lo50": lo50, "hi50": hi50, "lo90": lo90, "hi90": hi90,
        })


# ---- DRC: new medians first, then cumulative medians = anchor + running sum
drc_out = {}
for metric, key in (("cases", "cases_new"), ("deaths", "deaths_new")):
    drc_out[key] = [order_fix(drc[key][b]) for b in range(4)]
for metric, key in (("cases", "cases_cum"), ("deaths", "deaths_cum")):
    drc_out[key] = [order_fix(drc[key][b]) for b in range(4)]

# enforce cumulative median = anchor + running sum of the new medians
for metric, nk_, ck_, anchor in (("cases", "cases_new", "cases_cum", DRC_C0),
                                 ("deaths", "deaths_new", "deaths_cum", DRC_D0)):
    run = anchor
    for b in range(4):
        run += drc_out[nk_][b][2]
        q = drc_out[ck_][b]
        q[2] = run
        # keep ordering and keep the anchor as a hard floor on every bound
        q[0] = max(anchor, min(q[0], q[2]))
        q[1] = max(q[0], min(q[1], q[2]))
        q[3] = max(q[3], q[2])
        q[4] = max(q[4], q[3])

emit("DRC", DRC_ANCHOR, "cases", "new", drc_out["cases_new"])
emit("DRC", DRC_ANCHOR, "cases", "cumulative", drc_out["cases_cum"])
emit("DRC", DRC_ANCHOR, "deaths", "new", drc_out["deaths_new"])
emit("DRC", DRC_ANCHOR, "deaths", "cumulative", drc_out["deaths_cum"])

# ---- Uganda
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
# cumulative upper bounds must be non-decreasing across horizons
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

# ------------------------------------------------------------ self-check
ok = True


def check(cond, msg):
    global ok
    if not cond:
        ok = False
        print("  FAIL:", msg)


for r in rows:
    v = [r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"]]
    check(all(isinstance(x, int) and x >= 0 for x in v),
          f"non-negative integers {r['country']} {r['metric']} {r['type']} {r['horizon']}")
    check(v == sorted(v),
          f"ordering {r['country']} {r['metric']} {r['type']} {r['horizon']} {v}")

for country in ("DRC", "Uganda"):
    sub = [r for r in rows if r["country"] == country]
    check(len(sub) == 16, f"{country} has {len(sub)} rows, expected 16")
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            g = sorted([r for r in sub if r["metric"] == metric and r["type"] == typ],
                       key=lambda r: r["horizon"])
            w50 = [r["hi50"] - r["lo50"] for r in g]
            w90 = [r["hi90"] - r["lo90"] for r in g]
            check(all(w50[i] <= w50[i + 1] for i in range(3)),
                  f"{country} {metric} {typ} 50% widths not non-decreasing {w50}")
            check(all(w90[i] <= w90[i + 1] for i in range(3)),
                  f"{country} {metric} {typ} 90% widths not non-decreasing {w90}")

for country, anchor_c, anchor_d in (("DRC", DRC_C0, DRC_D0), ("Uganda", UG_C0, UG_D0)):
    for metric, anchor in (("cases", anchor_c), ("deaths", anchor_d)):
        nw = sorted([r for r in rows if r["country"] == country and r["metric"] == metric
                     and r["type"] == "new"], key=lambda r: r["horizon"])
        cu = sorted([r for r in rows if r["country"] == country and r["metric"] == metric
                     and r["type"] == "cumulative"], key=lambda r: r["horizon"])
        run = anchor
        for i in range(4):
            run += nw[i]["median"]
            check(cu[i]["median"] == run,
                  f"{country} {metric} cumulative median != anchor+sum(new) at +{i+1}")
            check(cu[i]["lo90"] >= anchor,
                  f"{country} {metric} cumulative lo90 below anchor at +{i+1}")

# implied CFR on the median path
print("\n  implied cumulative CFR on the DRC median path:")
cc = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
             and r["type"] == "cumulative"], key=lambda r: r["horizon"])
dd = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
             and r["type"] == "cumulative"], key=lambda r: r["horizon"])
for i in range(4):
    f = dd[i]["median"] / cc[i]["median"]
    print(f"    +{i+1} {cc[i]['horizon_date']}  {f*100:.2f}%")
    check(0.44 <= f <= 0.56, f"implied CFR out of the 44-56% band at +{i+1}")
nc_ = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
              and r["type"] == "new"], key=lambda r: r["horizon"])
nd_ = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
              and r["type"] == "new"], key=lambda r: r["horizon"])
print("  implied marginal deaths per notified case (median path):")
for i in range(4):
    m = nd_[i]["median"] / nc_[i]["median"]
    print(f"    +{i+1}  {m:.3f}")
    check(0.38 <= m <= 0.70, f"marginal deaths/case out of band at +{i+1}")

print("\nself-check: " + ("PASS" if ok else "FAIL"))
