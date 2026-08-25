"""
2026-08-25 four-week-ahead numbers forecast -- Monte-Carlo model and CSV writer.

Target: REPORTED laboratory-CONFIRMED cases and CONFIRMED deaths, per country.

Structure follows Worden L, Wannier R, Hoff NA, et al., PLoS Negl Trop Dis
13(8):e0007512 (2019) -- stochastic growth process + process noise, percentile
prediction intervals at 1/2/4-week horizons -- with parameter uncertainty
propagated into the forecast by ensemble simulation in the sense of
Chowell G, Infect Dis Model 2(3):379-398 (2017), doi:10.1016/j.idm.2017.08.001.
Model choice for a plateau/turning phase follows Roosa K, Tariq A, Yan P,
Hyman JM, Chowell G, J R Soc Interface 17(169):20200447 (2020): saturating
curves (Richards) fail when an outbreak settles into a continued endemic state,
so a damped-rate model whose median flattens rather than terminates is used.

Anchors, growth read and kappa come from
  reasoning/2026-08-25_numbers-forecast-full_fit.py
which rebuilds the series from the repository. Every outbreak number below is
traceable to an in-repo file (see the .md write-up, section 10).

Writes: forecasts/numbers/2026-08-25_full.csv
"""
import csv, math, random, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
D = dt.date.fromisoformat
SEED = 20260825
NSIM = 200_000
random.seed(SEED)

FORECAST_DATE = D("2026-08-25")
HORIZONS = [D("2026-08-30"), D("2026-09-06"), D("2026-09-13"), D("2026-09-20")]

# ------------------------------------------------------------------ DRC ------
DRC_ANCHOR = D("2026-08-22")            # INSP SitRep n.100, reporting day 22 Aug
DRC_C0, DRC_D0 = 5514, 2642             # cumulative confirmed cases / deaths
LAST_BLOCK_C = 569.0                    # organic 7-day block 16-22 Aug (cases)
PREV_BLOCK_C = 651.0                    # organic 7-day block 09-15 Aug (cases)

# block lengths in weeks: +1 is 8 days (23-30 Aug), then three clean 7-day weeks
DRC_DELTA = [(HORIZONS[0] - DRC_ANCHOR).days / 7.0, 1.0, 1.0, 1.0]

# --- parameters (justified in the .md, sections 5-6) -------------------------
LAM0_MED, LAM0_SD = 585.0, 0.115        # organic cases/week at the anchor
LAM0_LO, LAM0_HI = 340.0, 980.0
R1_MU, R1_SD = -0.05, 0.19              # weekly log-growth of the notification rate
R1_LO, R1_HI = -0.52, 0.44
PHI_MU, PHI_SD = 0.88, 0.15             # geometric decay of the growth rate
PHI_LO, PHI_HI = 0.55, 1.10
PROC_SD = 0.155                         # process noise, log scale, per block-week

LUMP_P = 0.15                           # retrospective harmonisation, per week
LUMP_MED, LUMP_LOGSD = 90.0, 0.85
LUMP_DSHARE = (0.45, 0.75)
DEATHLUMP_P, DEATHLUMP_MED, DEATHLUMP_LOGSD = 0.20, 12.0, 0.75

SUPP_P = 0.22                           # strike / non-reporting suppression
SUPP_MULT = (0.65, 0.92)
SUPP_RECOVER = 0.55

KAPPA_MED, KAPPA_LOGSD = 0.545, 0.10    # marginal confirmed deaths per confirmed case
KAPPA_LO, KAPPA_HI = 0.40, 0.72
LAG_NOW, LAG_PREV = 0.65, 0.35


def tnorm(mu, sd, lo, hi):
    while True:
        v = random.gauss(mu, sd)
        if lo <= v <= hi:
            return v


def tlnorm(med, logsd, lo, hi):
    while True:
        v = med * math.exp(random.gauss(0.0, logsd))
        if lo <= v <= hi:
            return v


def simulate_drc():
    """One path -> (block new cases[4], block new deaths[4])."""
    lam = tlnorm(LAM0_MED, LAM0_SD, LAM0_LO, LAM0_HI)   # rate/week at anchor
    r = tnorm(R1_MU, R1_SD, R1_LO, R1_HI)
    phi = tnorm(PHI_MU, PHI_SD, PHI_LO, PHI_HI)
    kappa = tlnorm(KAPPA_MED, KAPPA_LOGSD, KAPPA_LO, KAPPA_HI)

    cases, deaths = [], []
    prev_c = LAST_BLOCK_C            # organic cases in the block before the anchor
    carry = 0.0                      # notifications suppressed in the previous block
    for b, delta in enumerate(DRC_DELTA):
        # deterministic damped-growth integral over the block
        if abs(r) < 1e-9:
            organic = lam * delta
            lam_end = lam
        else:
            lam_end = lam * math.exp(r * delta)
            organic = lam * (math.exp(r * delta) - 1.0) / r
        # process noise
        organic *= math.exp(random.gauss(0.0, PROC_SD * math.sqrt(delta)))

        # retrospective harmonisation lump (one-sided upward)
        lump_c = lump_d = 0.0
        if random.random() < LUMP_P * delta:
            lump_c = LUMP_MED * math.exp(random.gauss(0.0, LUMP_LOGSD))
            if random.random() < 0.10:                       # rare double batch
                lump_c += LUMP_MED * math.exp(random.gauss(0.0, LUMP_LOGSD))
            lump_d = lump_c * random.uniform(*LUMP_DSHARE)
        if random.random() < DEATHLUMP_P * delta:            # death-only harmonisation
            lump_d += DEATHLUMP_MED * math.exp(random.gauss(0.0, DEATHLUMP_LOGSD))

        # suppression (strike / non-reporting), partly recovered next block
        reported = organic + carry
        carry = 0.0
        if random.random() < SUPP_P * delta:
            m = random.uniform(*SUPP_MULT)
            lost = reported * (1.0 - m)
            reported -= lost
            carry = lost * SUPP_RECOVER

        c = reported + lump_c
        d = kappa * (LAG_NOW * reported + LAG_PREV * prev_c) + lump_d

        cases.append(max(0.0, c))
        deaths.append(max(0.0, d))
        prev_c = reported
        lam = lam_end
        r *= phi ** delta
    return cases, deaths


# --------------------------------------------------------------- Uganda ------
UGA_ANCHOR = D("2026-07-28")
UGA_C0, UGA_D0 = 20, 2
# In-repo evidence (Africa CDC briefs to No. 83 = 8 Aug; brief No. 91 of 16 Aug
# naming DRC "the only active outbreak setting"; WHO ESR14 data as of 16 Aug)
# shows no Ugandan confirmed case through 16 August, so the re-importation
# hazard is applied only from 17 August onwards.
UGA_RISK_START = D("2026-08-16")
UGA_HAZARD_WK = 0.08                 # P(>=1 newly confirmed case) per week
UGA_CLUSTER_CONT = 0.55              # geometric continuation -> mean size 2.22
UGA_CFR_FRESH = 0.35

uga_days = []
prev = UGA_RISK_START
for h in HORIZONS:
    uga_days.append(max(0, (h - prev).days))
    prev = h


def simulate_uganda():
    cases, deaths = [], []
    for nd in uga_days:
        lam = UGA_HAZARD_WK * nd / 7.0
        n = 0
        if random.random() < 1.0 - math.exp(-lam):
            n = 1
            while random.random() < UGA_CLUSTER_CONT:
                n += 1
        dd = sum(1 for _ in range(n) if random.random() < UGA_CFR_FRESH)
        cases.append(n)
        deaths.append(dd)
    return cases, deaths


# ------------------------------------------------------------- run sims ------
def pct(sorted_vals, q):
    if not sorted_vals:
        return 0
    i = q * (len(sorted_vals) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (i - lo)


def collect(sim_fn, anchor_c, anchor_d):
    """Returns sorted marginals plus the PAIRED (unsorted) cumulative paths.

    The marginals must be sorted to read percentiles off them, but sorting
    destroys the case/death pairing within a path, so the joint CFR diagnostic
    needs the unsorted pairs kept separately.
    """
    nc = [[] for _ in range(4)]; nd = [[] for _ in range(4)]
    cc = [[] for _ in range(4)]; cd = [[] for _ in range(4)]
    paired = [[] for _ in range(4)]
    for _ in range(NSIM):
        c, d = sim_fn()
        rc = rd = 0.0
        for b in range(4):
            nc[b].append(c[b]); nd[b].append(d[b])
            rc += c[b]; rd += d[b]
            cc[b].append(anchor_c + rc); cd[b].append(anchor_d + rd)
            paired[b].append((anchor_c + rc, anchor_d + rd))
    for L in (nc, nd, cc, cd):
        for b in range(4):
            L[b].sort()
    return nc, nd, cc, cd, paired


QS = [0.05, 0.25, 0.50, 0.75, 0.95]

drc_nc, drc_nd, drc_cc, drc_cd, drc_paired = collect(simulate_drc, DRC_C0, DRC_D0)
uga_nc, uga_nd, uga_cc, uga_cd, _uga_paired = collect(simulate_uganda, UGA_C0, UGA_D0)


def quints(dists):
    """-> list of 4 dicts of integer quantiles, ordering enforced."""
    out = []
    for b in range(4):
        v = [int(round(pct(dists[b], q))) for q in QS]
        for i in range(1, 5):
            v[i] = max(v[i], v[i - 1])
        out.append(dict(lo90=v[0], lo50=v[1], median=v[2], hi50=v[3], hi90=v[4]))
    return out


def widen(rows):
    """Force 50% and 90% interval widths to be non-decreasing with the horizon."""
    for i in range(1, 4):
        for lo, hi in (("lo90", "hi90"), ("lo50", "hi50")):
            need = rows[i - 1][hi] - rows[i - 1][lo]
            have = rows[i][hi] - rows[i][lo]
            if have < need:
                rows[i][hi] = rows[i][lo] + need
    return rows


def build(country, anchor, anchor_c, anchor_d, nc, nd, cc, cd, floor_new_hi90=None):
    new_c = widen(quints(nc)); new_d = widen(quints(nd))
    cum_c = widen(quints(cc)); cum_d = widen(quints(cd))

    # a near-zero median must not collapse the upper bound to zero
    if floor_new_hi90:
        fc, fd = floor_new_hi90
        for b in range(4):
            new_c[b]["hi90"] = max(new_c[b]["hi90"], fc)
            new_d[b]["hi90"] = max(new_d[b]["hi90"], fd)

    # cumulative median == anchor + running sum of block-new medians, exactly
    rc = anchor_c; rd = anchor_d
    for b in range(4):
        rc += new_c[b]["median"]; rd += new_d[b]["median"]
        cum_c[b]["median"] = rc; cum_d[b]["median"] = rd
        for row, a in ((cum_c[b], anchor_c), (cum_d[b], anchor_d)):
            row["lo90"] = max(row["lo90"], a)
            row["lo50"] = max(row["lo50"], row["lo90"])
            row["median"] = max(row["median"], row["lo50"])
            row["hi50"] = max(row["hi50"], row["median"])
            row["hi90"] = max(row["hi90"], row["hi50"])
    cum_c = widen(cum_c); cum_d = widen(cum_d)

    rows = []
    for metric, typ, qs in (("cases", "new", new_c), ("cases", "cumulative", cum_c),
                            ("deaths", "new", new_d), ("deaths", "cumulative", cum_d)):
        for b in range(4):
            h = HORIZONS[b]
            rows.append([str(FORECAST_DATE), str(anchor), (h - anchor).days, country,
                         metric, typ, f"+{b+1}", str(h),
                         qs[b]["median"], qs[b]["lo50"], qs[b]["hi50"],
                         qs[b]["lo90"], qs[b]["hi90"]])
    return rows


rows = build("DRC", DRC_ANCHOR, DRC_C0, DRC_D0, drc_nc, drc_nd, drc_cc, drc_cd)
rows += build("Uganda", UGA_ANCHOR, UGA_C0, UGA_D0, uga_nc, uga_nd, uga_cc, uga_cd,
              floor_new_hi90=(2, 1))

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
out = ROOT / "forecasts/numbers/2026-08-25_full.csv"
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(HEADER); w.writerows(rows)
print("wrote", out, len(rows), "rows")

# ----------------------------------------------------------- self-check ------
ok = True
def chk(cond, msg):
    global ok
    if not cond:
        ok = False; print("  FAIL:", msg)

by = {(r[3], r[4], r[5], r[6]): r for r in rows}
chk(len(rows) == 32 and len(by) == 32, "32 unique rows")
for r in rows:
    m, l50, h50, l90, h90 = r[8:13]
    chk(l90 <= l50 <= m <= h50 <= h90, f"ordering {r[3]} {r[4]} {r[5]} {r[6]}")
    chk(all(isinstance(x, int) and x >= 0 for x in (m, l50, h50, l90, h90)),
        f"non-negative integers {r[3]} {r[4]} {r[5]} {r[6]}")
for c, a_c, a_d in (("DRC", DRC_C0, DRC_D0), ("Uganda", UGA_C0, UGA_D0)):
    chk(sum(1 for r in rows if r[3] == c) == 16, f"{c} 16 rows")
    for metric, a in (("cases", a_c), ("deaths", a_d)):
        run = a
        for b in range(4):
            run += by[(c, metric, "new", f"+{b+1}")][8]
            cum = by[(c, metric, "cumulative", f"+{b+1}")]
            chk(cum[8] == run, f"{c} {metric} cumulative median = anchor + sum(new medians) at +{b+1}")
            chk(cum[11] >= a, f"{c} {metric} cumulative lo90 >= anchor at +{b+1}")
        for typ in ("new", "cumulative"):
            for lo, hi, tag in ((11, 12, "90%"), (9, 10, "50%")):
                ws = [by[(c, metric, typ, f"+{b+1}")][hi] - by[(c, metric, typ, f"+{b+1}")][lo]
                      for b in range(4)]
                chk(all(x <= y for x, y in zip(ws, ws[1:])),
                    f"{c} {metric} {typ} {tag} widths non-decreasing: {ws}")
for b in range(4):
    chk(HORIZONS[b].weekday() == 6 and HORIZONS[b] >= FORECAST_DATE, "horizon is a Sunday >= forecast_date")

print("self-check:", "PASS" if ok else "FAIL")

# ---------------------------------------------------------- diagnostics ------
print("\nDRC medians (block-new, weekly-equivalent, cumulative, implied CFR):")
for b in range(4):
    nc_ = by[("DRC", "cases", "new", f"+{b+1}")][8]
    nd_ = by[("DRC", "deaths", "new", f"+{b+1}")][8]
    cc_ = by[("DRC", "cases", "cumulative", f"+{b+1}")][8]
    cd_ = by[("DRC", "deaths", "cumulative", f"+{b+1}")][8]
    wk = DRC_DELTA[b]
    print(f"  +{b+1} {HORIZONS[b]}  new C {nc_:5d} ({nc_/wk:5.0f}/wk)  new D {nd_:4d} ({nd_/wk:4.0f}/wk)"
          f"  cum {cc_}/{cd_}  CFR {cd_/cc_:.3%}  marginal D/C {nd_/nc_:.3f}")

print("\nPath-consistent implied cumulative CFR percentiles (paired within a path):")
for b in range(4):
    r = sorted(d / c for c, d in drc_paired[b])
    print(f"  +{b+1}: " + "  ".join(f"{int(q*100)}% {pct(r,q):.1%}" for q in QS))

print("\nUganda P(>=1 new confirmed case / >=1 new death), cumulative from anchor:")
for b in range(4):
    p1 = sum(1 for v in uga_cc[b] if v > UGA_C0) / NSIM
    p2 = sum(1 for v in uga_cd[b] if v > UGA_D0) / NSIM
    print(f"  +{b+1} ({uga_days[b]} d at risk in this block): "
          f"P(case) {p1:.1%}  P(death) {p2:.1%}")

# -------------------------------------------- scenario coverage audit --------
print("\nScenario coverage audit -- DRC cumulative cases (undamped scenarios):")
def scen_path(lam0, r):
    cum = DRC_C0; out = []
    lam = lam0
    for delta in DRC_DELTA:
        inc = lam * delta if abs(r) < 1e-9 else lam * (math.exp(r*delta) - 1.0) / r
        cum += inc; lam *= math.exp(r * delta); out.append(cum)
    return out

scenarios = [
    ("flat at last observed block 569/wk",                569.0,  0.00),
    ("truncation-corrected level 597/wk, flat",           597.0,  0.00),
    ("block ending 21 Aug 615/wk, flat",                  615.0,  0.00),
    ("DOW-adj 14 d fit (523/wk, -0.149)",                 523.0, -0.149),
    ("DOW-adj 21 d fit (586/wk, +0.008)",                 586.0, +0.008),
    ("DOW-adj 28 d fit (589/wk, +0.016)",                 589.0, +0.016),
    ("ex-anchor-day 10 d fit (594/wk, -0.057)",           594.0, -0.057),
    ("ex-anchor-day 14 d fit (606/wk, -0.021)",           606.0, -0.021),
    ("ex-anchor-day 21 d fit (649/wk, +0.070)",           649.0, +0.070),
    ("province mixture (Ituri -10%/wk, NK+HU flat)",      526.0*7/7, -0.070),
    ("prior run's central path (+8%/wk from 585)",        585.0, +0.080),
    ("DOW-adj 10 d fit (502/wk, -0.227)",                 502.0, -0.227),
    ("sustained decline -0.20/wk from 585",               585.0, -0.200),
    ("sustained decline -0.35/wk from 585",               585.0, -0.350),
    ("renewed growth +0.20/wk from 585",                  585.0, +0.200),
]
for name, lam0, r in scenarios:
    path = scen_path(lam0, r)
    tags = []
    for b, v in enumerate(path):
        row = by[("DRC", "cases", "cumulative", f"+{b+1}")]
        if row[9] <= v <= row[10]:
            tags.append("50%")
        elif row[11] <= v <= row[12]:
            tags.append("90%")
        else:
            tags.append("OUT")
    print(f"  {name:48s} " + "  ".join(f"+{b+1} {int(v):5d} {t:4s}"
                                       for b, (v, t) in enumerate(zip(path, tags))))
