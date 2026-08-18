#!/usr/bin/env python3
"""
Four-week-ahead probabilistic forecast of REPORTED laboratory-confirmed cases and
confirmed deaths, 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda).

forecast_date 2026-08-18.  Writes forecasts/numbers/2026-08-18_full.csv.

Design (see reasoning/2026-08-18_numbers-forecast-full.md for the full justification):

  * DRC: damped log-linear (branching-process-style) weekly growth of the organic
    notification rate,  lambda_{w+1} = lambda_w * exp(r_w * w),  r_{w+1} = phi^w * r_w,
    with lognormal process noise; plus two one-sided reporting processes
      - retrospective harmonisation "lumps" (upward only),
      - responder-strike / non-reporting suppression (downward, partly recovered next).
    Deaths = kappa * (0.65 * cases_w + 0.35 * cases_{w-1}) + death share of any lump.
    The damping constant phi < 1 encodes the sub-exponential growth that the
    generalized-growth model finds in the data (p = 0.33-0.72 across windows; the
    West African Ebola district mean was p = 0.59, Viboud, Simonsen & Chowell,
    Epidemics 15:27-37, 2016, https://doi.org/10.1016/j.epidem.2016.01.002).
    Monte-Carlo structure and percentile prediction intervals follow
    Worden L, Wannier R, Hoff NA, et al., PLoS Negl Trop Dis 13(8):e0007512, 2019,
    https://doi.org/10.1371/journal.pntd.0007512

  * Uganda: closed chain (outbreak declared over 28 July 2026).  Median 0 at every
    horizon; upside from a per-week re-importation hazard with a geometric cluster size.

All outbreak figures come from in-repo files; see the reasoning note for provenance.
"""
import csv, math, os, random, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT  = os.path.join(ROOT, "forecasts/numbers/2026-08-18_full.csv")
D    = lambda s: dt.date.fromisoformat(s)

FORECAST_DATE = D("2026-08-18")
NDRAW = 200_000
random.seed(20260818)

# ============================================================ anchors (in-repo)
# DRC: data/processed/DRC_numerical_data_daily.csv row 2026-08-15 (4945 cases,
# 2325 in the deaths column), corroborated by data/spread-summaries/spread_summary.json:
# "INSP's situation report N093 for the reporting day of 15 August 2026 ... 4 945
# cumulative confirmed cases and 2 325 confirmed deaths (case fatality 47.0%)".
# metadata insp_fallback also carries the same triplet for data day 2026-08-15
# (post https://insp.cd/sitrep-n093-mvebdb-15-08-2026/).
DRC_ANCHOR_DATE = D("2026-08-15")
DRC_C0, DRC_D0  = 4945, 2325

# Uganda: data/processed/uganda/numerical_data_uganda_numerical_values.csv row 2026-07-28
# (confirmed basis; WHO's 21/3 includes one probable case and death).
UG_ANCHOR_DATE = D("2026-07-28")
UG_C0, UG_D0   = 20, 2

# ============================================================ horizons
# Week-endings are Sundays.  Verified two ways from in-repo material: WHO's weekly
# external situation reports carry "data as of" 5/12/19/26 July and 2 August 2026, all
# Sundays; and other_findings_summary.json records WHO's weekly total for the week to
# Sunday 9 August as 579 cases and 304 deaths, which equals the reconciled INSP daily
# cumulative difference 4381-3802 = 579 and 2011-1707 = 304 exactly.
HORIZ = []
d = FORECAST_DATE
while d.weekday() != 6:
    d += dt.timedelta(days=1)
for i in range(4):
    HORIZ.append((f"+{i+1}", d))
    d += dt.timedelta(days=7)

def blocks(anchor):
    """(tag, horizon_date, days_from_anchor, block_length_days)"""
    out, prev = [], anchor
    for tag, hd in HORIZ:
        out.append((tag, hd, (hd - anchor).days, (hd - prev).days))
        prev = hd
    return out

DRC_BLOCKS = blocks(DRC_ANCHOR_DATE)   # 8, 7, 7, 7 days
UG_BLOCKS  = blocks(UG_ANCHOR_DATE)    # 26, 7, 7, 7 days

# ============================================================ DRC parameters
# --- level: organic (lump-free) confirmed cases per week at the anchor.
#     Last non-overlapping 7-day block (9-15 Aug) = 651, the outbreak's highest.
#     Day-of-week-ADJUSTED count-weighted log-linear fitted levels at the anchor:
#     668 (10 d), 665 (14 d), 628 (21 d), 619 (28 d), 612 (7 d).  The anchor is a
#     Saturday, the highest day-of-week multiplier (1.180), so the unadjusted fits
#     (730-738) are flattered and are not used to set the level.
LAM0_MED, LAM0_LSD = 660.0, 0.13

# --- growth.  Day-of-week-adjusted fits: +0.123/wk (10 d), +0.110 (14 d),
#     +0.041 (21 d), +0.022 (28 d), -0.153 (7 d, only 7 points).  The generalized-growth
#     model with p = 0.6 implies p * I / C = 0.6 * 93 / 4945 = +0.079/week at the anchor.
#     Centre at +0.08.  sd 0.16 is set so that the full spread of window estimates
#     (-0.153 to +0.239) sits inside +/-1.5 sd, and so that a sustained undamped
#     -0.15/week turn stays inside the 90% band at every horizon (audit below).
R1_MEAN, R1_SD, R1_LO, R1_HI = 0.08, 0.16, -0.42, 0.48
PHI_MEAN, PHI_SD, PHI_LO, PHI_HI = 0.86, 0.15, 0.50, 1.10

# --- process noise: sd of log week-on-week organic case ratios over 7 weekly ratios
#     = 0.124.  Set a little above it: the regime moved from plateau to growth inside
#     the last fortnight and the two preceding runs both under-shot.
PROC_LSD = 0.145

# --- retrospective harmonisation lumps (upward only, recurring).  No batch integration
#     this week; only routine attachments (Haut-Uele cumulative harmonised 12 Aug; a
#     Makiso-Kisangani case omitted from n092 and added on 15 Aug; 8 Aug cumulative
#     advanced 44 against 29 notified).
LUMP_P, LUMP_MED, LUMP_LSD = 0.18, 100.0, 0.85
LUMP_DSHARE = (0.45, 0.75)                 # 22 July lump was 174/272 = 0.64
DLUMP_P, DLUMP_MED, DLUMP_LSD = 0.20, 13.0, 0.80   # death-only harmonisations

# --- suppression (responder strikes / non-reporting), partly recovered next block.
#     Escalated this week: decontamination-worker strike in Ituri 13-15 Aug, Kasenyi
#     ETC not reporting 12 Aug, a point-of-control providers' strike depriving six
#     Haut-Uele control points of reporting on 15 Aug, Bas-Uele and Tshopo alert data
#     unavailable.  Milder than a from-scratch estimate because strikes are already
#     inside the observed 651/week baseline.
SUP_P, SUP_LO, SUP_HI, SUP_RECOVER = 0.22, 0.62, 0.90, 0.55

# --- deaths per notified case (contemporaneous marginal ratio).
#     Trailing organic kappa: 0.561 (7 d), 0.558 (14 d), 0.527 (21 d), 0.524 (28 d),
#     0.527 (35 d); block kappas 0.537, 0.545, 0.515, 0.460, 0.555, 0.561.
KAPPA_MED, KAPPA_LSD, KAPPA_LO, KAPPA_HI = 0.545, 0.10, 0.38, 0.72
W_NOW, W_PREV = 0.65, 0.35                 # death-lag weights
LAM_PREV = 651.0                           # organic cases in the week before the anchor

# ============================================================ Uganda parameters
UG_HAZ_WK   = 0.07     # P(>=1 newly confirmed case) per week (0.06 last run, scaled by
                       # the DRC weekly incidence 546 -> 651)
UG_GEOM_P   = 0.55     # geometric continuation -> mean cluster 1/(1-p) = 2.22
UG_CFR_NEW  = 0.35     # deaths per confirmed case in a fresh cluster

# ============================================================ helpers
def tnorm(mu, sd, lo, hi):
    while True:
        x = random.gauss(mu, sd)
        if lo <= x <= hi:
            return x

def tlnorm(med, lsd, lo, hi):
    while True:
        x = med * math.exp(random.gauss(0.0, lsd))
        if lo <= x <= hi:
            return x

def pct(sorted_v, q):
    if not sorted_v:
        return 0
    i = q * (len(sorted_v) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return sorted_v[lo] + (i - lo) * (sorted_v[hi] - sorted_v[lo])

# ============================================================ DRC simulation
drc_new_c  = [[] for _ in DRC_BLOCKS]
drc_new_d  = [[] for _ in DRC_BLOCKS]
drc_cum_c  = [[] for _ in DRC_BLOCKS]
drc_cum_d  = [[] for _ in DRC_BLOCKS]
drc_cfr    = [[] for _ in DRC_BLOCKS]
drc_kappa  = [[] for _ in DRC_BLOCKS]

for _ in range(NDRAW):
    lam   = tlnorm(LAM0_MED, LAM0_LSD, 280.0, 1500.0)      # organic cases / week
    r     = tnorm(R1_MEAN, R1_SD, R1_LO, R1_HI)
    phi   = tnorm(PHI_MEAN, PHI_SD, PHI_LO, PHI_HI)
    kappa = tlnorm(KAPPA_MED, KAPPA_LSD, KAPPA_LO, KAPPA_HI)

    prev_org  = LAM_PREV        # organic cases in the previous block, week-equivalent
    carryover = 0.0             # suppressed notifications recovered next block
    cc, dd    = DRC_C0, DRC_D0

    for bi, (_tag, _hd, _dfa, bdays) in enumerate(DRC_BLOCKS):
        w = bdays / 7.0                                   # block length in weeks
        lam = lam * math.exp(r * w)                       # damped growth
        r  *= phi ** w
        org_wk = lam * math.exp(random.gauss(0.0, PROC_LSD * math.sqrt(w)))
        org    = org_wk * w                               # organic cases in the block

        # suppression, with part of the shortfall recovered in the next block
        org += carryover
        carryover = 0.0
        if random.random() < 1.0 - (1.0 - SUP_P) ** w:
            m = random.uniform(SUP_LO, SUP_HI)
            lost = org * (1.0 - m)
            org -= lost
            carryover = lost * SUP_RECOVER

        # retrospective harmonisation lumps (upward only)
        lump_c = lump_d = 0.0
        n_lump = 0
        p_lump = 1.0 - (1.0 - LUMP_P) ** w
        if random.random() < p_lump:
            n_lump = 1
            if random.random() < p_lump * 0.35:           # occasional double lump
                n_lump = 2
        for _k in range(n_lump):
            sz = LUMP_MED * math.exp(random.gauss(0.0, LUMP_LSD))
            lump_c += sz
            lump_d += sz * random.uniform(*LUMP_DSHARE)
        if random.random() < 1.0 - (1.0 - DLUMP_P) ** w:
            lump_d += DLUMP_MED * math.exp(random.gauss(0.0, DLUMP_LSD))

        new_c = org + lump_c

        # deaths: lagged mapping on the organic notification stream + lump death share
        org_wkeq = org / w
        new_d = kappa * (W_NOW * org_wkeq + W_PREV * prev_org) * w + lump_d
        prev_org = org_wkeq

        new_c = max(0.0, new_c)
        new_d = max(0.0, min(new_d, new_c + 0.6 * cc))     # deaths cannot exceed cases+backlog
        cc += new_c
        dd += new_d

        drc_new_c[bi].append(new_c)
        drc_new_d[bi].append(new_d)
        drc_cum_c[bi].append(cc)
        drc_cum_d[bi].append(dd)
        drc_cfr[bi].append(dd / cc)
        drc_kappa[bi].append(new_d / new_c if new_c > 0 else float("nan"))

# ============================================================ Uganda simulation
ug_new_c = [[] for _ in UG_BLOCKS]
ug_new_d = [[] for _ in UG_BLOCKS]
ug_cum_c = [[] for _ in UG_BLOCKS]
ug_cum_d = [[] for _ in UG_BLOCKS]

for _ in range(NDRAW):
    cc, dd = UG_C0, UG_D0
    for bi, (_tag, _hd, _dfa, bdays) in enumerate(UG_BLOCKS):
        w = bdays / 7.0
        nc = nd = 0
        if random.random() < 1.0 - (1.0 - UG_HAZ_WK) ** w:
            size = 1
            while random.random() < UG_GEOM_P:
                size += 1
                if size > 40:
                    break
            nc = size
            nd = sum(1 for _ in range(size) if random.random() < UG_CFR_NEW)
        cc += nc; dd += nd
        ug_new_c[bi].append(nc); ug_new_d[bi].append(nd)
        ug_cum_c[bi].append(cc); ug_cum_d[bi].append(dd)

# ============================================================ quantiles
QS = [0.05, 0.25, 0.50, 0.75, 0.95]

def summarise(sample_lists):
    out = []
    for s in sample_lists:
        s = sorted(s)
        out.append([pct(s, q) for q in QS])
    return out

def enforce(row):
    """lo90 <= lo50 <= median <= hi50 <= hi90, integers, >= 0"""
    lo90, lo50, med, hi50, hi90 = row
    lo50 = min(lo50, med); lo90 = min(lo90, lo50)
    hi50 = max(hi50, med); hi90 = max(hi90, hi50)
    return [max(0, int(round(x))) for x in (lo90, lo50, med, hi50, hi90)]

def floor_upside(row, floor):
    """never let a near-zero median collapse the upper bound below `floor`"""
    lo90, lo50, med, hi50, hi90 = row
    return [lo90, lo50, med, max(hi50, med), max(hi90, med + floor)]

rows = []
def emit(country, metric, typ, bl, q5, q25, q50, q75, q95, upside_floor=None):
    r = enforce([q5, q25, q50, q75, q95])
    if upside_floor is not None:
        r = enforce(floor_upside(r, upside_floor))
    tag, hd, dfa, _ = bl
    rows.append(dict(forecast_date=FORECAST_DATE, anchor_date=(DRC_ANCHOR_DATE if
                country == "DRC" else UG_ANCHOR_DATE), days_from_anchor=dfa,
                country=country, metric=metric, type=typ, horizon=tag,
                horizon_date=hd, median=r[2], lo50=r[1], hi50=r[3], lo90=r[0], hi90=r[4]))

# ---- DRC: medians of the new-count blocks define the cumulative medians exactly
new_c_q = summarise(drc_new_c); new_d_q = summarise(drc_new_d)
cum_c_q = summarise(drc_cum_c); cum_d_q = summarise(drc_cum_d)

med_new_c = [int(round(q[2])) for q in new_c_q]
med_new_d = [int(round(q[2])) for q in new_d_q]
cum_med_c, cum_med_d, a, b = [], [], DRC_C0, DRC_D0
for i in range(4):
    a += med_new_c[i]; b += med_new_d[i]
    cum_med_c.append(a); cum_med_d.append(b)

for i, bl in enumerate(DRC_BLOCKS):
    q = new_c_q[i]; emit("DRC", "cases",  "new", bl, q[0], q[1], med_new_c[i], q[3], q[4])
for i, bl in enumerate(DRC_BLOCKS):
    q = cum_c_q[i]
    emit("DRC", "cases", "cumulative", bl, max(q[0], DRC_C0), max(q[1], DRC_C0),
         cum_med_c[i], q[3], q[4])
for i, bl in enumerate(DRC_BLOCKS):
    q = new_d_q[i]; emit("DRC", "deaths", "new", bl, q[0], q[1], med_new_d[i], q[3], q[4])
for i, bl in enumerate(DRC_BLOCKS):
    q = cum_d_q[i]
    emit("DRC", "deaths", "cumulative", bl, max(q[0], DRC_D0), max(q[1], DRC_D0),
         cum_med_d[i], q[3], q[4])

# ---- Uganda (discrete near-zero process; documented upside floor of median + 1)
un_c = summarise(ug_new_c); un_d = summarise(ug_new_d)
uc_c = summarise(ug_cum_c); uc_d = summarise(ug_cum_d)
for i, bl in enumerate(UG_BLOCKS):
    q = un_c[i]; emit("Uganda", "cases", "new", bl, *q, upside_floor=1)
for i, bl in enumerate(UG_BLOCKS):
    q = uc_c[i]; emit("Uganda", "cases", "cumulative", bl, *q, upside_floor=1)
for i, bl in enumerate(UG_BLOCKS):
    q = un_d[i]; emit("Uganda", "deaths", "new", bl, *q, upside_floor=1)
for i, bl in enumerate(UG_BLOCKS):
    q = uc_d[i]; emit("Uganda", "deaths", "cumulative", bl, *q, upside_floor=1)

# --------- monotonicity constraint: 90% (and 50%) intervals must not narrow with the
# horizon.  Raw simulated quantiles already satisfy this for DRC.  For Uganda's discrete
# near-zero process the first block is 26 days long (its anchor is 18 days older), so its
# raw upper bound legitimately exceeds that of the following 7-day blocks; the constraint
# carries that width forward rather than letting the band narrow.  Documented in the
# reasoning note (Uganda section) as an enforced bound, not a simulated percentile.
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            sel = [r for r in rows if r["country"] == country and r["metric"] == metric
                   and r["type"] == typ]
            for j in range(1, len(sel)):
                w_prev = sel[j - 1]["hi90"] - sel[j - 1]["lo90"]
                if sel[j]["hi90"] - sel[j]["lo90"] < w_prev:      # would narrow: widen up
                    sel[j]["hi90"] = sel[j]["lo90"] + w_prev
                w50_prev = sel[j - 1]["hi50"] - sel[j - 1]["lo50"]
                if sel[j]["hi50"] - sel[j]["lo50"] < w50_prev:
                    sel[j]["hi50"] = min(sel[j]["lo50"] + w50_prev, sel[j]["hi90"])

# ============================================================ write CSV
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(HEADER)
    for r in rows:
        w.writerow([r["forecast_date"], r["anchor_date"], r["days_from_anchor"],
                    r["country"], r["metric"], r["type"], r["horizon"],
                    r["horizon_date"], r["median"], r["lo50"], r["hi50"],
                    r["lo90"], r["hi90"]])
print("wrote", OUT, f"({len(rows)} rows)")

# ============================================================ diagnostics
print("\nDRC blocks:", [(t, str(h), d, b) for t, h, d, b in DRC_BLOCKS])
print("Uganda blocks:", [(t, str(h), d, b) for t, h, d, b in UG_BLOCKS])
print("\nDRC median weekly-equivalent organic rate implied by the median new-case path:")
for i, bl in enumerate(DRC_BLOCKS):
    print(f"  {bl[0]} {bl[1]}  new={med_new_c[i]:5d} over {bl[3]} d "
          f"= {med_new_c[i]*7/bl[3]:6.1f}/week      cum={cum_med_c[i]}")
print("\nDRC median weekly-equivalent deaths:")
for i, bl in enumerate(DRC_BLOCKS):
    print(f"  {bl[0]} {bl[1]}  new={med_new_d[i]:5d} over {bl[3]} d "
          f"= {med_new_d[i]*7/bl[3]:6.1f}/week      cum={cum_med_d[i]}")
print("\nDRC implied path-consistent cumulative CFR (percentiles over paths):")
for i, bl in enumerate(DRC_BLOCKS):
    s = sorted(drc_cfr[i])
    print(f"  {bl[0]}  5%={pct(s,0.05):.1%}  25%={pct(s,0.25):.1%}  50%={pct(s,0.50):.1%}  "
          f"75%={pct(s,0.75):.1%}  95%={pct(s,0.95):.1%}")
print("\nDRC implied marginal deaths per case in the block:")
for i, bl in enumerate(DRC_BLOCKS):
    s = sorted(x for x in drc_kappa[i] if x == x)
    print(f"  {bl[0]}  5%={pct(s,0.05):.3f}  50%={pct(s,0.50):.3f}  95%={pct(s,0.95):.3f}")
print("\nUganda cumulative P(at least one new confirmed case / death) by horizon:")
for i, bl in enumerate(UG_BLOCKS):
    pc = sum(1 for x in ug_cum_c[i] if x > UG_C0) / NDRAW
    pd = sum(1 for x in ug_cum_d[i] if x > UG_D0) / NDRAW
    print(f"  {bl[0]}  P(case)={pc:.3f}  P(death)={pd:.3f}")

# ---- scenario coverage audit of the DRC cumulative-case band
print("\nScenario coverage of the DRC cumulative-case band:")
def where(v, i):
    r = [x for x in rows if x["country"] == "DRC" and x["metric"] == "cases"
         and x["type"] == "cumulative"][i]
    if r["lo50"] <= v <= r["hi50"]:
        return "in 50%"
    if r["lo90"] <= v <= r["hi90"]:
        return "in 90%"
    return "OUTSIDE"

SCEN = [("flat at the last observed 651/wk", 651.0, 0.0),
        ("DOW-adj 14-day fit (665/wk, +0.110/wk)", 665.0, 0.110),
        ("DOW-adj 21-day fit (628/wk, +0.041/wk)", 628.0, 0.041),
        ("DOW-adj 28-day fit (619/wk, +0.022/wk)", 619.0, 0.022),
        ("raw 14-day fit (730/wk, +0.201/wk)", 730.0, 0.201),
        ("raw 7-day fit (733/wk, +0.230/wk)", 733.0, 0.230),
        ("DOW-adj 7-day fit (612/wk, -0.153/wk)", 612.0, -0.153),
        ("moderate turn (651/wk, -0.15/wk)", 651.0, -0.15),
        ("decisive turn (651/wk, -0.30/wk)", 651.0, -0.30)]
for name, l0, rr in SCEN:
    cum, lam, t = DRC_C0, l0, 0.0
    out = []
    for _tag, _hd, _dfa, bdays in DRC_BLOCKS:
        w = bdays / 7.0
        lam = lam * math.exp(rr * w)          # undamped scenario, deliberately
        cum += lam * w
        out.append(cum)
    print(f"  {name:42s} " + "  ".join(f"{int(round(v)):5d} {where(v, i):8s}"
                                       for i, v in enumerate(out)))

# ---- GGM cross-check path (dC/dt = r C^p, p = 0.6, fitted r at the anchor)
p_ = 0.60
I0 = LAM_PREV / 7.0
r_ = I0 / DRC_C0 ** p_
print(f"\nGGM cross-check (p={p_}, r={r_:.4f}): cumulative at +1..+4 =", end=" ")
ggm = []
for _tag, hd, dfa, _b in DRC_BLOCKS:
    C = (DRC_C0 ** (1 - p_) + (1 - p_) * r_ * dfa) ** (1 / (1 - p_))
    ggm.append(int(round(C)))
print(ggm, " ->", [where(v, i) for i, v in enumerate(ggm)])

# ============================================================ self-check
ok = True
def chk(cond, msg):
    global ok
    if not cond:
        ok = False; print("FAIL:", msg)

chk(len(rows) == 32, "row count != 32")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r["country"] == c) == 16, f"{c} != 16 rows")
seen = set()
for r in rows:
    k = (r["country"], r["metric"], r["type"], r["horizon"])
    chk(k not in seen, f"duplicate key {k}"); seen.add(k)
    chk(r["lo90"] <= r["lo50"] <= r["median"] <= r["hi50"] <= r["hi90"],
        f"ordering {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}")
    chk(min(r["lo90"], r["median"]) >= 0, "negative value")
    chk(all(isinstance(r[k2], int) for k2 in ("median", "lo50", "hi50", "lo90", "hi90")),
        "non-integer")
    chk(r["horizon_date"].weekday() == 6 and r["horizon_date"] >= FORECAST_DATE,
        "horizon_date not a Sunday on/after forecast_date")
    chk((r["horizon_date"] - r["anchor_date"]).days == r["days_from_anchor"],
        "days_from_anchor mismatch")
# intervals widen (non-decreasing 90% and 50% width) with the horizon
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for t in ("new", "cumulative"):
            sel = [r for r in rows if r["country"] == c and r["metric"] == m and r["type"] == t]
            for key in (("hi90", "lo90"), ("hi50", "lo50")):
                wd = [r[key[0]] - r[key[1]] for r in sel]
                chk(all(wd[i] <= wd[i + 1] for i in range(len(wd) - 1)),
                    f"{key[0]} width not non-decreasing: {c}/{m}/{t} {wd}")
# cumulative >= anchor and = anchor + running sum of the new medians
for c, c0, d0 in (("DRC", DRC_C0, DRC_D0), ("Uganda", UG_C0, UG_D0)):
    for m, base in (("cases", c0), ("deaths", d0)):
        nw = [r["median"] for r in rows if r["country"] == c and r["metric"] == m and r["type"] == "new"]
        cu = [r for r in rows if r["country"] == c and r["metric"] == m and r["type"] == "cumulative"]
        run = base
        for i, r in enumerate(cu):
            run += nw[i]
            chk(r["median"] == run, f"cum median != anchor+sum(new): {c}/{m}/{r['horizon']} "
                                    f"{r['median']} vs {run}")
            chk(r["lo90"] >= base, f"cum lo90 < anchor: {c}/{m}/{r['horizon']}")
# implied CFR band inside a data-supported range
for i in range(4):
    s = sorted(drc_cfr[i])
    chk(0.36 <= pct(s, 0.05) and pct(s, 0.95) <= 0.60, f"CFR band out of range at +{i+1}")
print("\nself-check:", "PASS" if ok else "FAIL")
