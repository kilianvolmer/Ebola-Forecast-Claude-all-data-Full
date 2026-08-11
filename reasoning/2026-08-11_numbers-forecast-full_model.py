#!/usr/bin/env python3
"""
Four-week-ahead probabilistic forecast of REPORTED laboratory-confirmed cases and
confirmed deaths, 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda).

forecast_date 2026-08-11.  Writes forecasts/numbers/2026-08-11_full.csv.

Design (see reasoning/2026-08-11_numbers-forecast-full.md for the full justification):

  * DRC: damped log-linear (branching-process-style) weekly growth of the organic
    notification rate,  lambda_{w+1} = lambda_w * exp(r_w),  r_{w+1} = phi * r_w,
    with lognormal process noise; plus two one-sided reporting processes
      - retrospective harmonisation "lumps" (upward only),
      - responder-strike / reporting suppression (downward, partly recovered next week).
    Deaths = kappa * (0.65 * cases_w + 0.35 * cases_{w-1}) + death share of lumps.
    Structure and percentile intervals follow Kelly et al. 2019 (PLOS NTD)
    https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0007512

  * Uganda: closed chain (outbreak declared over 28 July 2026).  Median 0 at every
    horizon; upside from a per-week re-importation hazard with a geometric cluster size.

All outbreak figures come from in-repo files; see the reasoning note for provenance.
"""
import csv, json, math, os, random, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT  = os.path.join(ROOT, "forecasts/numbers/2026-08-11_full.csv")
D    = lambda s: dt.date.fromisoformat(s)

FORECAST_DATE = D("2026-08-11")
NDRAW = 200_000
random.seed(20260811)

# ============================================================ anchors (in-repo)
# DRC: data/processed/DRC_numerical_data_daily.csv, reconciled with the INSP sitreps
# quoted in data/spread-summaries/spread_summary.json.  The CSV row labelled
# 2026-08-08 (4,209 / 1,916 / 828 recovered) is INSP sitrep n085, whose reporting
# day is 2026-08-07 (report_history: date_report 2026-08-08, file 2026-08-07_INSP_report.pdf;
# Africa CDC brief 82 "for the reporting date of 7 August 2026" gives the same triplet).
DRC_ANCHOR_DATE = D("2026-08-07")
DRC_C0, DRC_D0  = 4209, 1916

# Uganda: data/processed/uganda/numerical_data_uganda_numerical_values.csv row 2026-07-28
# (confirmed basis; WHO's 21/3 includes one probable case and death).
UG_ANCHOR_DATE = D("2026-07-28")
UG_C0, UG_D0   = 20, 2

# ============================================================ horizons
# Week-endings are Sundays (WHO weekly external situation reports carry data as of
# 5/12/19/26 July and 2 August 2026, all Sundays; INSP's notification-week curve runs
# to ISO week 31 ending Sunday 2 August).  Next four Sundays on/after forecast_date.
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

DRC_BLOCKS = blocks(DRC_ANCHOR_DATE)   # 9, 7, 7, 7 days
UG_BLOCKS  = blocks(UG_ANCHOR_DATE)    # 19, 7, 7, 7 days

# ============================================================ DRC parameters
# --- level: organic (lump-free) confirmed cases per week at the anchor.
#     Last non-overlapping 7-day block (1-7 Aug) = 535; 7-day rolling totals over the
#     last week 514-548; count-weighted log-linear fitted levels 515 (14 d), 565 (21 d),
#     567 (10 d), 630 (28 d), 602 (7 d).  Centre a little below the observed 535 because
#     the observed figure already carries the small routine retrospective attachments
#     that the lump process below adds separately.
LAM0_MED, LAM0_LSD = 545.0, 0.13

# --- growth: the five fitted windows straddle flat (-0.121, -0.005, +0.065, +0.093,
#     +0.249 per week).  Centre a whisper below flat; the band covers every window.
R1_MEAN, R1_SD, R1_LO, R1_HI = -0.015, 0.17, -0.45, 0.35
PHI_MEAN, PHI_SD, PHI_LO, PHI_HI = 0.88, 0.16, 0.50, 1.10

# --- process noise: sd of log week-on-week organic case ratios over 6 weeks = 0.133.
PROC_LSD = 0.135

# --- retrospective harmonisation lumps (upward only, recurring).
LUMP_P, LUMP_MED, LUMP_LSD = 0.20, 110.0, 0.90
LUMP_DSHARE = (0.45, 0.75)                 # 22 July lump was 174/272 = 0.64
DLUMP_P, DLUMP_MED, DLUMP_LSD = 0.18, 11.0, 0.80   # death-only harmonisations

# --- suppression (responder strikes / non-reporting), partly recovered next week.
#     The multiplier represents *additional* disruption beyond the level already baked
#     into the observed 535/week (strikes have been recurring since mid-July), so it is
#     deliberately milder than a from-scratch estimate would be.
SUP_P, SUP_LO, SUP_HI, SUP_RECOVER = 0.20, 0.60, 0.90, 0.50

# --- deaths per notified case (contemporaneous marginal ratio).
KAPPA_MED, KAPPA_LSD, KAPPA_LO, KAPPA_HI = 0.51, 0.10, 0.35, 0.72
W_NOW, W_PREV = 0.65, 0.35                 # death-lag weights
LAM_PREV = 535.0                           # organic cases in the week before the anchor

# ============================================================ Uganda parameters
UG_HAZ_WK   = 0.06     # P(>=1 newly confirmed case) per week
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
    lam   = tlnorm(LAM0_MED, LAM0_LSD, 150.0, 1600.0)      # organic cases / week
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

def ints(v):
    return [int(round(x)) for x in v]

def enforce(row):
    """lo90 <= lo50 <= median <= hi50 <= hi90, integers, >= 0"""
    lo90, lo50, med, hi50, hi90 = row
    lo50 = min(lo50, med); lo90 = min(lo90, lo50)
    hi50 = max(hi50, med); hi90 = max(hi90, hi50)
    return [max(0, int(round(x))) for x in (lo90, lo50, med, hi50, hi90)]

def floor_upside(row, floor):
    """never let a near-zero median collapse the upper bound below `floor`"""
    lo90, lo50, med, hi50, hi90 = row
    hi90 = max(hi90, med + floor)
    hi50 = max(hi50, med)
    return [lo90, lo50, med, hi50, min(hi90, hi90)]

rows = []
def emit(country, metric, typ, bl, q5, q25, q50, q75, q95, upside_floor=None):
    r = enforce([q5, q25, q50, q75, q95])
    if upside_floor is not None:
        r = floor_upside(r, upside_floor)
        r = enforce([r[0], r[1], r[2], r[3], r[4]])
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
# near-zero process the first block is 19 days long (its anchor is 10 days older), so its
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
print("\nDRC implied path-consistent cumulative CFR (percentiles over paths):")
for i, bl in enumerate(DRC_BLOCKS):
    s = sorted(drc_cfr[i])
    print(f"  {bl[0]}  5%={pct(s,0.05):.1%}  25%={pct(s,0.25):.1%}  50%={pct(s,0.50):.1%}  "
          f"75%={pct(s,0.75):.1%}  95%={pct(s,0.95):.1%}")
print("\nDRC implied marginal deaths per case in the block (median):")
for i, bl in enumerate(DRC_BLOCKS):
    s = sorted(x for x in drc_kappa[i] if x == x)
    print(f"  {bl[0]}  5%={pct(s,0.05):.3f}  50%={pct(s,0.50):.3f}  95%={pct(s,0.95):.3f}")
print("\nUganda cumulative P(at least one new confirmed case / death) by horizon:")
for i, bl in enumerate(UG_BLOCKS):
    pc = sum(1 for x in ug_cum_c[i] if x > UG_C0) / NDRAW
    pd = sum(1 for x in ug_cum_d[i] if x > UG_D0) / NDRAW
    print(f"  {bl[0]}  P(case)={pc:.3f}  P(death)={pd:.3f}")

# ============================================================ self-check
ok = True
def chk(cond, msg):
    global ok
    if not cond:
        ok = False; print("FAIL:", msg)

chk(len(rows) == 32, "row count != 32")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r["country"] == c) == 16, f"{c} != 16 rows")
for r in rows:
    chk(r["lo90"] <= r["lo50"] <= r["median"] <= r["hi50"] <= r["hi90"],
        f"ordering {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}")
    chk(min(r["lo90"], r["median"]) >= 0, "negative value")
    chk(all(isinstance(r[k], int) for k in ("median", "lo50", "hi50", "lo90", "hi90")),
        "non-integer")
# intervals widen (non-decreasing 90% width) with the horizon
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for t in ("new", "cumulative"):
            sel = [r for r in rows if r["country"] == c and r["metric"] == m and r["type"] == t]
            wd = [r["hi90"] - r["lo90"] for r in sel]
            chk(all(wd[i] <= wd[i + 1] for i in range(len(wd) - 1)),
                f"90% width not non-decreasing: {c}/{m}/{t} {wd}")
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
# implied CFR band
for i in range(4):
    s = sorted(drc_cfr[i])
    chk(0.34 <= pct(s, 0.05) and pct(s, 0.95) <= 0.60, f"CFR band out of range at +{i+1}")
print("\nself-check:", "PASS" if ok else "FAIL")
