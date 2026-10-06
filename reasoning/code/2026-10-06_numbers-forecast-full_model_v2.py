"""
Four-week-ahead forecast of REPORTED confirmed cases and confirmed deaths, DR Congo,
2026 Bundibugyo virus disease outbreak.  forecast_date 2026-10-06.

Method: a damped-rate sub-epidemic mixture over five provincial components, simulated
by Monte Carlo; deaths derived on each path from that path's case rates through a
lagged, province-weighted reporting ratio kappa.  Reporting artefacts are carried as
named, probability-weighted processes that shape the bands.  Every number written to
the CSV is an order statistic of the simulated integer paths; nothing is typed in.

All current-outbreak counts come from in-repo files:
  data/processed/DRC_numerical_data_daily.csv        (national confirmed cases/deaths)
  data/spread-summaries/spread_summary.json          (provincial daily splits, CFRs)
  reasoning/2026-09-29_numbers-forecast-full.md      (previous block provincial split)
"""
import csv, json, re, math, os, datetime as dt, collections
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FORECAST_DATE = dt.date(2026, 10, 6)
CUTOFF        = dt.date(2026, 10, 6)          # issue time 2026-10-06T01:00Z
HORIZONS      = [dt.date(2026, 10, 11), dt.date(2026, 10, 18),
                 dt.date(2026, 10, 25), dt.date(2026, 11, 1)]
N_PATHS = 400_000
SEED    = 20261006

# ==================================================================== 1. the data
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
cases, deaths = {}, {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF:
        continue
    if r["national_cumulative_confirmed_cases"]:
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])

ANCHOR_DATE   = max(set(cases) | set(deaths))
ANCHOR_CASES  = cases[ANCHOR_DATE]
ANCHOR_DEATHS = deaths[ANCHOR_DATE]

def daily(cum):
    ds = sorted(cum); out = {}
    for a, b in zip(ds, ds[1:]):
        gap = (b - a).days; inc = cum[b] - cum[a]
        for k in range(gap):
            out[a + dt.timedelta(days=k + 1)] = inc / gap
    return out
dc, dd = daily(cases), daily(deaths)
def blk(s, end, n=7):
    return sum(s.get(end - dt.timedelta(days=i), 0.0) for i in range(n))

CW = [blk(dc, ANCHOR_DATE - dt.timedelta(days=7 * k)) for k in range(8, -1, -1)]  # 9 weekly blocks
DW = [blk(dd, ANCHOR_DATE - dt.timedelta(days=7 * k)) for k in range(8, -1, -1)]

def loglin(y):
    n = len(y); xb = (n - 1) / 2
    ly = [math.log(v) for v in y]; yb = sum(ly) / n
    s = sum((i - xb) * (ly[i] - yb) for i in range(n)) / sum((i - xb) ** 2 for i in range(n))
    return s, math.exp(yb + (n - 1 - xb) * s)      # slope, fitted level at the last block

SLOPE6, FIT6 = loglin(CW[-6:])
SLOPE8, FIT8 = loglin(CW[-8:])

# ------------------------------------------------- provincial split, anchor block
MON = {"August": 8, "September": 9, "October": 10}
prov = collections.defaultdict(dict)
for e in json.load(open(os.path.join(ROOT, "data/spread-summaries/spread_summary.json"))):
    txt = ""
    for k in e:
        if k.endswith("description"):
            txt = e[k]
    for m in re.finditer(r"for the reporting day of (\d{1,2}) (August|September|October) 2026 records "
                         r"([\d,]+) new confirmed cases[^.]{0,250}? in "
                         r"([A-ZÉ][A-Za-zé\- ]+?) Province", txt):
        prov[dt.date(2026, MON[m.group(2)], int(m.group(1)))][m.group(4).strip()] = \
            int(m.group(3).replace(",", ""))

NAMES = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]
KEY   = {"Ituri": "Ituri", "North Kivu": "North Kivu", "Haut-Uélé": "Haut-Uele",
         "Tshopo": "Tshopo"}
anchor_split = dict.fromkeys(NAMES, 0.0)
for i in range(7):
    for k, v in prov.get(ANCHOR_DATE - dt.timedelta(days=i), {}).items():
        if KEY.get(k) in anchor_split:
            anchor_split[KEY[k]] += v
anchor_split["Other"] = CW[-1] - sum(anchor_split[n] for n in NAMES[:-1])   # residual

# Previous 7-day block (2026-09-19..25).  Derived in-repo:  the 2026-09-29 run
# (reasoning/2026-09-29_numbers-forecast-full.md, section 5.2) publishes the
# 20-26 Sep provincial block (Ituri 242, North Kivu 121, Haut-Uele 24, Tshopo 4,
# other 4 = 395).  Shift it one day: subtract the parsed 26 Sep day and add the
# parsed 19 Sep day, both from spread_summary.json.
PREV_BLOCK = {"Ituri": 242 - 57 + 38, "North Kivu": 121 - 17 + 14, "Haut-Uele": 24 - 3 + 5,
              "Tshopo": 4 - 0 + 0, "Other": 4 - 1 + 1}
assert abs(sum(PREV_BLOCK.values()) - CW[-2]) < 1e-6, (PREV_BLOCK, CW[-2])

# ============================================= 2. named judgement-call parameters
# --- level -------------------------------------------------------------------
# The anchor week (453) rebounded 1.208x after a dip week (375).  The level used
# to launch the forecast is shrunk part of the way toward the log-linear fitted
# level at the anchor, so that a single rebound week is not extrapolated whole.
ANCHOR_SHRINK_W = 0.40                       # weight on the trend-fitted level
FITTED_LEVEL    = 0.5 * (FIT6 + FIT8)
LEVEL0 = math.exp((1 - ANCHOR_SHRINK_W) * math.log(CW[-1])
                  + ANCHOR_SHRINK_W * math.log(FITTED_LEVEL))
SHRINK = LEVEL0 / CW[-1]

# --- component weekly log growth rates --------------------------------------
P = {   # r_central, r_sd, r_lo, r_hi, phi, phi_sd, level_logsd, proc_logsd, kappa_logsd
    "Ituri":      dict(r=-0.075, rsd=0.100, lo=-0.45, hi=+0.25, phi=0.92, phisd=0.07,
                       lsd=0.050, psd=0.055, ksd=0.10),
    "North Kivu": dict(r=-0.030, rsd=0.190, lo=-0.60, hi=+0.55, phi=0.90, phisd=0.10,
                       lsd=0.085, psd=0.095, ksd=0.14),
    "Haut-Uele":  dict(r=-0.030, rsd=0.185, lo=-0.70, hi=+0.60, phi=0.90, phisd=0.14,
                       lsd=0.150, psd=0.160, ksd=0.26),
    "Tshopo":     dict(r=+0.020, rsd=0.300, lo=-0.85, hi=+0.85, phi=0.88, phisd=0.16,
                       lsd=0.270, psd=0.250, ksd=0.33),
    "Other":      dict(r=+0.080, rsd=0.350, lo=-0.95, hi=+0.95, phi=0.90, phisd=0.16,
                       lsd=0.300, psd=0.260, ksd=0.33),
}
SIGMA_COMMON_R   = 0.075     # persistent national rate shock, shared by all components
COMMON_LEVEL_SD  = 0.045     # persistent national level shock
PROC_COMMON_SD   = 0.085     # per-block common process noise, per sqrt(week)

# --- deaths ------------------------------------------------------------------
LAG_W = 0.72                 # weight on the current block's case rate
# provincial reported-CFR ratios (relative ascertainment weights, NOT severity)
CFR_P = {"Ituri": 46.1, "North Kivu": 59.3, "Haut-Uele": 40.4, "Tshopo": 48.33, "Other": 48.33}
CFR_NAT = 100.0 * ANCHOR_DEATHS / ANCHOR_CASES
KAPPA_LOGDRIFT     = -0.010  # residual national log-drift of kappa per week
KAPPA_DRIFT_SD     = 0.015
KAPPA_DRIFT_DAMP   = 0.90
KAPPA_COMMON_SD    = 0.070
KAPPA_RW_SD        = 0.045
KAPPA_BOUNDS       = (0.33, 0.66)

# --- reporting artefacts -----------------------------------------------------
A1_P, A1_LO, A1_HI = 0.25, 0.80, 0.95     # transient reporting suppression (one block)
A2_P, A2_LO, A2_HI, A2_DEATH = 0.05, 60.0, 320.0, 0.55   # backlog/harmonisation lump
A3_P, A3_LO, A3_HI = 0.18, 1.03, 1.15     # persistent ascertainment catch-up

RECENTRE = True              # shift the ensemble median onto the deterministic path

# ============================================================ 3. derived kappa
def lag_measure(cur, prev):
    return LAG_W * cur + (1 - LAG_W) * prev

KAPPA_BASE = sum(DW[-4:]) / sum(lag_measure(CW[-4:][i], CW[-5:-1][i]) for i in range(4))
lagged_p = {n: lag_measure(anchor_split[n], PREV_BLOCK[n]) for n in NAMES}
ratio_p  = {n: CFR_P[n] / CFR_NAT for n in NAMES}
mix      = sum(lagged_p[n] * ratio_p[n] for n in NAMES) / sum(lagged_p.values())
KAPPA_P  = {n: KAPPA_BASE * ratio_p[n] / mix for n in NAMES}

# ========================================================= 4. deterministic path
DELTAS = [(HORIZONS[0] - ANCHOR_DATE).days / 7.0] + [1.0, 1.0, 1.0]
DAYS   = [(h - ANCHOR_DATE).days for h in HORIZONS]

def anchor_rate(level, r):
    """Back out the instantaneous weekly rate at the anchor from an observed week."""
    return level / ((1 - math.exp(-r)) / r) if abs(r) > 1e-9 else level

def run_deterministic():
    lam = {n: anchor_rate(LEVEL0 * anchor_split[n] / CW[-1], P[n]["r"]) for n in NAMES}
    r   = {n: P[n]["r"] for n in NAMES}
    prev_rate = {n: LEVEL0 * PREV_BLOCK[n] / CW[-2] for n in NAMES}   # weekly-equivalent
    cur_rate  = {n: LEVEL0 * anchor_split[n] / CW[-1] for n in NAMES}
    out = []
    kdrift = KAPPA_LOGDRIFT
    cum_w = 0.0
    prev = dict(cur_rate)                      # block before +1 IS the anchor week
    for b, D in enumerate(DELTAS):
        inc, m = {}, {}
        for n in NAMES:
            f = (math.exp(r[n] * D) - 1) / r[n] if abs(r[n]) > 1e-9 else D
            inc[n] = lam[n] * f
            m[n]   = inc[n] / D
            lam[n] = lam[n] * math.exp(r[n] * D)
            r[n]   = r[n] * (P[n]["phi"] ** D)
        cum_w += D
        kmult = math.exp(kdrift * cum_w)
        lagged = {n: lag_measure(m[n], prev[n]) for n in NAMES}
        kmix = sum(KAPPA_P[n] * lagged[n] for n in NAMES) / sum(lagged.values())
        kmix = min(max(kmix * kmult, KAPPA_BOUNDS[0]), KAPPA_BOUNDS[1])
        dth = kmix * sum(lagged.values()) * D
        prev = dict(m)
        kdrift *= KAPPA_DRIFT_DAMP ** D
        out.append((dict(inc), sum(inc.values()), dth))
    return out

DET = run_deterministic()

# ================================================================ 5. Monte Carlo
rng = np.random.default_rng(SEED)
N = N_PATHS

eps   = rng.normal(0, SIGMA_COMMON_R, N)
lvl_c = rng.normal(0, COMMON_LEVEL_SD, N)
a3    = np.where(rng.random(N) < A3_P, rng.uniform(A3_LO, A3_HI, N), 1.0)
kap_c = rng.normal(0, KAPPA_COMMON_SD, N)
kdr   = rng.normal(KAPPA_LOGDRIFT, KAPPA_DRIFT_SD, N)

lam, rr, phi, kap, cur_rate, prev_rate = {}, {}, {}, {}, {}, {}
for n in NAMES:
    p = P[n]
    rr[n]  = np.clip(p["r"] + eps + rng.normal(0, p["rsd"], N), p["lo"], p["hi"])
    phi[n] = np.clip(p["phi"] + rng.normal(0, p["phisd"], N), 0.55, 1.00)
    L      = LEVEL0 * anchor_split[n] / CW[-1] * np.exp(lvl_c + rng.normal(0, p["lsd"], N))
    lam[n] = L / ((1 - np.exp(-rr[n])) / rr[n])
    kap[n] = KAPPA_P[n] * np.exp(kap_c + rng.normal(0, p["ksd"], N))
    cur_rate[n]  = L
    prev_rate[n] = L                      # block before +1 IS the anchor week

new_c = np.zeros((4, N)); new_d = np.zeros((4, N))
cum_w = 0.0
for b, D in enumerate(DELTAS):
    shock_c = np.exp(rng.normal(0, PROC_COMMON_SD * math.sqrt(D), N))
    tot_c = np.zeros(N); lagged = {}
    m = {}
    for n in NAMES:
        f = (np.exp(rr[n] * D) - 1) / rr[n]
        shock_p = np.exp(rng.normal(0, P[n]["psd"] * math.sqrt(D), N))
        inc = lam[n] * f * shock_c * shock_p
        m[n] = inc / D
        lam[n] = lam[n] * np.exp(rr[n] * D)
        rr[n]  = rr[n] * (phi[n] ** D)
        tot_c += inc
        lagged[n] = LAG_W * m[n] + (1 - LAG_W) * prev_rate[n]
    cum_w += D
    kmult = np.exp(kdr * cum_w) * np.exp(rng.normal(0, KAPPA_RW_SD * math.sqrt(D), N))
    lag_tot = np.zeros(N); num = np.zeros(N)
    for n in NAMES:
        lag_tot += lagged[n]; num += kap[n] * lagged[n]
    kmix = np.clip(num / lag_tot * kmult, KAPPA_BOUNDS[0], KAPPA_BOUNDS[1])
    tot_d = kmix * lag_tot * D
    kdr = kdr * (KAPPA_DRIFT_DAMP ** D)
    prev_rate = {n: m[n] for n in NAMES}

    # ---- artefacts -------------------------------------------------------
    a1 = np.where(rng.random(N) < A1_P, rng.uniform(A1_LO, A1_HI, N), 1.0)
    tot_c *= a1 * a3; tot_d *= a1 * a3
    lump = np.where(rng.random(N) < A2_P, rng.uniform(A2_LO, A2_HI, N), 0.0)
    tot_c += lump; tot_d += A2_DEATH * lump

    new_c[b] = np.maximum(tot_c, 0.0); new_d[b] = np.maximum(tot_d, 0.0)

# ---- median re-centring onto the deterministic central path ---------------
FACT_C, FACT_D = [], []
for b in range(4):
    fc = DET[b][1] / np.median(new_c[b]); fd = DET[b][2] / np.median(new_d[b])
    if RECENTRE:
        new_c[b] *= fc; new_d[b] *= fd
    FACT_C.append(fc); FACT_D.append(fd)

new_c = rng.poisson(np.maximum(new_c, 1e-9)).astype(np.int64)
new_d = rng.poisson(np.maximum(new_d, 1e-9)).astype(np.int64)
cum_c = ANCHOR_CASES + np.cumsum(new_c, axis=0)
cum_d = ANCHOR_DEATHS + np.cumsum(new_d, axis=0)

# ======================================================== 6. quantiles and CSV
QS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
COLS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
        "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
HDR = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
       + ",".join(COLS))

def q(a):
    v = np.percentile(a, QS, method="nearest").astype(np.int64)
    return list(np.maximum.accumulate(v))

out = [HDR]
for metric, typ, arr in (("cases", "new", new_c), ("cases", "cumulative", cum_c),
                         ("deaths", "new", new_d), ("deaths", "cumulative", cum_d)):
    for b in range(4):
        out.append(",".join([str(FORECAST_DATE), str(ANCHOR_DATE), str(DAYS[b]), "DRC",
                             metric, typ, f"+{b+1}", str(HORIZONS[b])]
                            + [str(int(x)) for x in q(arr[b])]))

ver = os.environ.get("VER", "")
path = os.path.join(ROOT, f"forecasts/numbers/{FORECAST_DATE}_full{ver}.csv")
os.makedirs(os.path.dirname(path), exist_ok=True)
open(path, "w").write("\n".join(out) + "\n")

# ======================================================== 7. everything printed
print("anchor_date", ANCHOR_DATE, "cases", ANCHOR_CASES, "deaths", ANCHOR_DEATHS)
print("weekly case blocks ", [round(x) for x in CW])
print("weekly death blocks", [round(x) for x in DW])
print(f"log-linear slope/level: 6-block {SLOPE6:+.4f} -> {FIT6:.1f};  8-block {SLOPE8:+.4f} -> {FIT8:.1f}")
print(f"ANCHOR_SHRINK_W={ANCHOR_SHRINK_W}: raw {CW[-1]:.0f}, fitted {FITTED_LEVEL:.1f}"
      f" -> LEVEL0 {LEVEL0:.1f} (x{SHRINK:.4f})")
print("anchor-week provincial split:", {k: round(v) for k, v in anchor_split.items()})
print("previous-week provincial split:", PREV_BLOCK)
wr = sum(anchor_split[n] * P[n]["r"] for n in NAMES) / CW[-1]
print(f"case-share-weighted central national rate: {wr:+.5f}/week"
      f"  -> implied Rt at Tg=15.3d: {math.exp(wr*15.3/7):.3f}")
print(f"KAPPA_BASE (28d lag-adjusted, w={LAG_W}) = {KAPPA_BASE:.4f}; national CFR {CFR_NAT:.2f}%")
print("kappa by component:", {k: round(v, 4) for k, v in KAPPA_P.items()})
print("\ndeterministic central path:")
print(f"{'h':>3} {'days':>5} {'wks':>6} " + " ".join(f"{n:>11}" for n in NAMES)
      + f" {'cases':>8} {'wk-equiv':>9} {'deaths':>8} {'impl.kappa':>11}")
for b in range(4):
    inc, tot, dth = DET[b]
    print(f"+{b+1:<2} {DAYS[b]:5d} {DELTAS[b]:6.3f} "
          + " ".join(f"{inc[n]:11.1f}" for n in NAMES)
          + f" {tot:8.1f} {tot/DELTAS[b]:9.1f} {dth:8.1f} {dth/tot:11.4f}")
print("median re-centring factors  cases:", [round(f, 4) for f in FACT_C],
      " deaths:", [round(f, 4) for f in FACT_D])

print("\nrealised 90%/50% bands as a multiple of the median, and effective log-sd:")
for b in range(4):
    mc = np.median(new_c[b]); md = np.median(new_d[b])
    lo, hi = np.percentile(new_c[b], [5, 95])
    l5, h5 = np.percentile(new_c[b], [25, 75])
    ld, hd = np.percentile(new_d[b], [5, 95])
    print(f"  +{b+1}: cases 90% x{lo/mc:.3f}-x{hi/mc:.3f}  50% x{l5/mc:.3f}-x{h5/mc:.3f}"
          f"  logsd {(math.log(hi/lo))/(2*1.6449):.3f} | deaths 90% x{ld/md:.3f}-x{hd/md:.3f}"
          f"  logsd {(math.log(hd/ld))/(2*1.6449):.3f}")

lc = np.log(np.maximum(new_c, 1)); ld_ = np.log(np.maximum(new_d, 1))
print("\ncorrelation of log new cases across horizons:")
print(np.round(np.corrcoef(lc), 2))
print("correlation log new cases vs log new deaths, same block:",
      [round(float(np.corrcoef(lc[b], ld_[b])[0, 1]), 2) for b in range(4)])

print("\nimplied cumulative CFR on each path (percentiles within paths):")
for b in range(4):
    cf = 100.0 * cum_d[b] / cum_c[b]
    print(f"  +{b+1}: p5 {np.percentile(cf,5):.2f}%  median {np.percentile(cf,50):.2f}%"
          f"  p95 {np.percentile(cf,95):.2f}%")
print("\nwrote", path)
