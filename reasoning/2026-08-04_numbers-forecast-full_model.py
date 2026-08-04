#!/usr/bin/env python3
"""
Four-week-ahead probabilistic forecast of REPORTED confirmed cases and confirmed deaths
for the 2026 Bundibugyo virus disease outbreak: DR Congo and Uganda.

forecast_date 2026-08-04.  Writes forecasts/numbers/2026-08-04_full.csv.

DATA (all in-repo):
  data/processed/DRC_numerical_data_daily.csv                 DRC anchor + trend
  data/processed/uganda/numerical_data_uganda_numerical_values.csv   Uganda anchor
  data/processed/uganda/numerical_data_uganda_cases.csv              Uganda case series
  data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/
      cross_border__poe_passengers__static.csv                Uganda re-importation hazard scale

METHOD (see reasoning/2026-08-04_numbers-forecast-full.md for the full write-up and
sources).  Damped log-linear ("branching-process style") weekly growth of the notified
(organic) confirmed-case rate, Monte-Carlo'd with (a) multiplicative weekly process noise
calibrated to the observed week-on-week scatter, (b) a one-sided retrospective
data-harmonisation lump process, and (c) a reporting-suppression process for
strike/laboratory-throughput interruptions.  Deaths are a lag-blended multiple of cases
using a data-estimated marginal deaths-per-case ratio, plus the death share of lumps.
Intervals are empirical percentiles of the simulated paths (5/25/50/75/95).

Ensemble/uncertainty design follows the real-time DRC-2018-20 practice of combining a
stochastic branching-type simulation with an autoregressive growth term and reporting
percentile prediction intervals (Kelly et al., PLOS Negl Trop Dis 2019,
doi:10.1371/journal.pntd.0007512).

Run:  python3 reasoning/2026-08-04_numbers-forecast-full_model.py
"""
import csv, datetime as dt, math, os, random

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "forecasts", "numbers", "2026-08-04_full.csv")

FORECAST_DATE = dt.date(2026, 8, 4)
HORIZON_DATES = [dt.date(2026, 8, 9), dt.date(2026, 8, 16),
                 dt.date(2026, 8, 23), dt.date(2026, 8, 30)]

NDRAW = 200_000
SEED = 20260804

# ----------------------------------------------------------------------------
# Anchors (read from the repo, not hard-coded)
# ----------------------------------------------------------------------------


def drc_anchor():
    path = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
    rows = []
    with open(path) as fh:
        for r in csv.DictReader(fh):
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            if c and k:
                rows.append((dt.date.fromisoformat(r["date"]), int(c), int(k)))
    rows.sort()
    return rows[-1]


def uganda_anchor():
    path = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_numerical_values.csv")
    rows = list(csv.DictReader(open(path)))
    rows.sort(key=lambda r: r["date"])
    last = rows[-1]
    return (dt.date.fromisoformat(last["date"]),
            int(last["cumulative_confirmed_cases"]), int(last["cumulative_deaths"]))


def poe_weekly_passengers():
    path = os.path.join(REPO, "data", "raw", "bdbv2026_mobility_data", "data",
                        "cross-border-movements", "processed",
                        "cross_border__poe_passengers__static.csv")
    tot = 0
    for r in csv.DictReader(open(path)):
        tot += int(r["mean_weekly_passengers"])
    return tot


# ----------------------------------------------------------------------------
# DRC parameters, all justified in the reasoning file from the fit script output
# ----------------------------------------------------------------------------
# Organic (notification-based, backlog-removed) weekly new confirmed cases, weeks
# ending 2026-07-05 .. 2026-08-02:  320, 339, 460, 567, 540.
# Count-weighted log-linear fits of the daily notified series at the anchor gave
# level/week 430 (7 d), 439 (10 d), 538 (14 d), 610 (21 d), 635 (28 d) and weekly
# growth factors 0.60, 0.65, 0.94, 1.10, 1.15 respectively.
L0_MED, L0_LSD = 505.0, 0.14        # organic weekly new confirmed cases at anchor
R1_MU, R1_SD = -0.045, 0.16         # weekly log-growth at anchor (exp = 0.956)
R1_LO, R1_HI = -0.50, 0.32
PHI_MU, PHI_SD = 0.90, 0.16         # weekly damping of the growth rate
PHI_LO, PHI_HI = 0.50, 1.10
PROC_LSD = 0.134                    # sd of log week-on-week organic case ratios (8 wk)

# Retrospective harmonisation lumps (one-sided upward; reported >= notified).
LUMP_P = 0.22                       # per week
LUMP_MED, LUMP_LSD = 120.0, 0.95    # extra reported cases when a lump lands
LUMP_DSHARE = (0.45, 0.75)          # deaths per lumped case (22 Jul: 174/272 = 0.64)
# Death-only harmonisation beyond the routine level already embedded in kappa
# (kappa is fitted on the reported death series, which already carries the small
# retrospective attachments of 27 Jul (+11 NK) and 2 Aug (+9 NK, +4 Haut-Uele)).
DLUMP_P = 0.15
DLUMP_MED, DLUMP_LSD = 10.0, 0.80

# Reporting suppression (responder strikes, laboratory throughput, insecurity).
SUPP_P = 0.25
SUPP_LO, SUPP_HI = 0.50, 0.85
SUPP_CARRY = 0.5                    # share of suppressed notifications recovered next week

# Deaths: marginal deaths per notified case. Fit gave 0.511 (14 d), 0.519 (21 d),
# 0.531 (28 d), 0.518 (35 d).  Band bounded below by historical BDBV confirmed-case
# CFR (0.34 Isiro 2012, 0.40 Uganda 2007 acute-specimen cases) and above by further
# deterioration of living-case ascertainment.
KAPPA_MED, KAPPA_LSD = 0.50, 0.10
KAPPA_LO, KAPPA_HI = 0.34, 0.72
DEATH_LAGW = (0.60, 0.40)           # weight on this week's / last week's cases
DEATH_LSD = 0.20

# ----------------------------------------------------------------------------
# Uganda parameters
# ----------------------------------------------------------------------------
# Outbreak declared over by the Ministry of Health on 2026-07-28; 0 active contacts,
# 821 of 831 listed contacts completed 21-day follow-up, no confirmed case since
# 2026-06-21 in the repo series.  The only route to a new REPORTED confirmed case is a
# fresh importation from DRC across a border carrying ~30k passenger-crossings a week.
UG_P_WEEK = 0.06                    # prob. of >=1 newly confirmed case in Uganda, per week
UG_CLUST_P = 0.55                   # geometric continuation prob. for cluster size
UG_CFR = 0.35                       # deaths per confirmed case in a fresh Uganda cluster


def trunc_norm(rng, mu, sd, lo, hi):
    for _ in range(64):
        x = rng.gauss(mu, sd)
        if lo <= x <= hi:
            return x
    return min(max(mu, lo), hi)


def simulate_drc(rng, n_weeks=4):
    """One path. Returns (reported_new_cases[4], reported_new_deaths[4])."""
    lam = L0_MED * math.exp(rng.gauss(0.0, L0_LSD))
    r = trunc_norm(rng, R1_MU, R1_SD, R1_LO, R1_HI)
    phi = trunc_norm(rng, PHI_MU, PHI_SD, PHI_LO, PHI_HI)
    kappa = min(max(KAPPA_MED * math.exp(rng.gauss(0.0, KAPPA_LSD)), KAPPA_LO), KAPPA_HI)

    prev_cases = 540.0                  # organic week ending 2026-08-02
    carry = 0.0
    nc, nd = [], []
    for _ in range(n_weeks):
        lam *= math.exp(r)              # damped log-linear growth
        r *= phi
        organic = lam * math.exp(rng.gauss(0.0, PROC_LSD))

        # reporting suppression, with partial recovery the following week
        organic += carry
        carry = 0.0
        if rng.random() < SUPP_P:
            m = rng.uniform(SUPP_LO, SUPP_HI)
            lost = organic * (1.0 - m)
            organic *= m
            carry = SUPP_CARRY * lost

        # deaths from a lag-blend of this and last week's notified cases
        blend = DEATH_LAGW[0] * organic + DEATH_LAGW[1] * prev_cases
        deaths = kappa * blend * math.exp(rng.gauss(0.0, DEATH_LSD))
        prev_cases = organic

        # one-sided retrospective harmonisation lumps
        rep_c, rep_d = organic, deaths
        if rng.random() < LUMP_P:
            lc = LUMP_MED * math.exp(rng.gauss(0.0, LUMP_LSD))
            rep_c += lc
            rep_d += lc * rng.uniform(*LUMP_DSHARE)
        if rng.random() < DLUMP_P:
            rep_d += DLUMP_MED * math.exp(rng.gauss(0.0, DLUMP_LSD))

        nc.append(max(0.0, rep_c))
        nd.append(max(0.0, rep_d))
    return nc, nd


def simulate_uganda(rng, n_weeks=4):
    nc, nd = [], []
    for _ in range(n_weeks):
        c = 0
        if rng.random() < UG_P_WEEK:
            c = 1
            while rng.random() < UG_CLUST_P:
                c += 1
        d = sum(1 for _ in range(c) if rng.random() < UG_CFR)
        nc.append(float(c))
        nd.append(float(d))
    return nc, nd


def pct(sorted_vals, q):
    if not sorted_vals:
        return 0.0
    i = q * (len(sorted_vals) - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (i - lo) * (sorted_vals[hi] - sorted_vals[lo])


QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def summarise(paths, anchor):
    """paths = list of per-draw lists of weekly-new values.
    Returns (new_rows, cum_rows) where each row is (median, lo50, hi50, lo90, hi90)."""
    H = len(paths[0])
    new_q, cum_q = [], []
    for h in range(H):
        col = sorted(p[h] for p in paths)
        new_q.append([pct(col, q) for q in QS])
        ccol = sorted(sum(p[:h + 1]) for p in paths)
        cum_q.append([pct(ccol, q) for q in QS])

    # integer new rows
    new_rows = []
    for q in new_q:
        lo90, lo50, med, hi50, hi90 = (int(round(v)) for v in q)
        vals = sorted([lo90, lo50, med, hi50, hi90])
        new_rows.append((vals[2], vals[1], vals[3], vals[0], vals[4]))

    # cumulative medians must equal anchor + running sum of the new medians
    cum_rows, run = [], 0
    for h, q in enumerate(cum_q):
        run += new_rows[h][0]
        target = anchor + run
        shift = target - q[2]
        lo90, lo50, med, hi50, hi90 = (int(round(v + shift)) for v in q)
        med = target
        vals = sorted([lo90, lo50, med, hi50, hi90])
        lo90, lo50, med2, hi50, hi90 = vals
        # keep the enforced median in place, re-sort the rest around it
        lo90 = min(lo90, target); lo50 = min(max(lo50, lo90), target)
        hi50 = max(min(hi50, hi90), target); hi90 = max(hi90, hi50)
        cum_rows.append((target, max(anchor, lo50), hi50, max(anchor, lo90), hi90))

    # monotone: cumulative bounds and interval widths never shrink with the horizon
    fixed = []
    for h, (med, lo50, hi50, lo90, hi90) in enumerate(cum_rows):
        if h:
            p = fixed[-1]
            lo50 = max(lo50, p[1]) if lo50 >= p[1] else p[1]
            lo90 = max(lo90, p[3]) if lo90 >= p[3] else p[3]
            hi50 = max(hi50, p[2])
            hi90 = max(hi90, p[4])
            lo50 = min(lo50, med)
            lo90 = min(lo90, lo50)
        fixed.append((med, lo50, hi50, lo90, hi90))
    return new_rows, fixed


def floor_upside(rows, k=1):
    """Guarantee a non-zero 90% upper bound where the median is zero but the hazard of
    a reported case/death is real (Uganda).  Documented in the reasoning file."""
    out = []
    for med, lo50, hi50, lo90, hi90 in rows:
        hi90 = max(hi90, med + k)
        hi50 = max(hi50, med)
        out.append((med, lo50, hi50, lo90, hi90))
    return out


def main():
    rng = random.Random(SEED)
    d_date, d_cases, d_deaths = drc_anchor()
    u_date, u_cases, u_deaths = uganda_anchor()
    print(f"DRC anchor    {d_date}: {d_cases} confirmed cases, {d_deaths} confirmed deaths "
          f"(cum CFR {d_deaths/d_cases*100:.1f}%)")
    print(f"Uganda anchor {u_date}: {u_cases} confirmed cases, {u_deaths} confirmed deaths")
    print(f"Uganda-DRC PoE crossings into Uganda: {poe_weekly_passengers():,}/week "
          f"(static, retrieved 2026-05-18)")

    dc, dd, uc, ud = [], [], [], []
    for _ in range(NDRAW):
        a, b = simulate_drc(rng)
        dc.append(a); dd.append(b)
        a, b = simulate_uganda(rng)
        uc.append(a); ud.append(b)

    # joint (path-consistent) cumulative-CFR band, DRC
    print("\njoint cumulative CFR percentiles (paths, DRC):")
    for h in range(4):
        cf = sorted((d_deaths + sum(k[:h + 1])) / (d_cases + sum(c[:h + 1]))
                    for c, k in zip(dc, dd))
        print(f"  +{h+1}: 5% {pct(cf,0.05)*100:5.1f}%  25% {pct(cf,0.25)*100:5.1f}%  "
              f"50% {pct(cf,0.50)*100:5.1f}%  75% {pct(cf,0.75)*100:5.1f}%  "
              f"95% {pct(cf,0.95)*100:5.1f}%")

    drc_c_new, drc_c_cum = summarise(dc, d_cases)
    drc_d_new, drc_d_cum = summarise(dd, d_deaths)
    ug_c_new, ug_c_cum = summarise(uc, u_cases)
    ug_d_new, ug_d_cum = summarise(ud, u_deaths)
    ug_c_new = floor_upside(ug_c_new)
    ug_d_new = floor_upside(ug_d_new)
    # Uganda cumulative upper bounds stay hazard-derived (the simulated 95th percentile),
    # with the same documented +1 floor so a small-but-real hazard is never shown as zero
    # upside.  They are non-decreasing in the horizon but are NOT forced to widen by a
    # unit per week, which the re-importation hazard does not support for deaths.
    ug_c_cum = floor_upside(ug_c_cum)
    ug_d_cum = floor_upside(ug_d_cum)

    hdr = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
           "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
    out_rows = []
    blocks = [
        ("DRC", d_date, "cases", "new", drc_c_new),
        ("DRC", d_date, "cases", "cumulative", drc_c_cum),
        ("DRC", d_date, "deaths", "new", drc_d_new),
        ("DRC", d_date, "deaths", "cumulative", drc_d_cum),
        ("Uganda", u_date, "cases", "new", ug_c_new),
        ("Uganda", u_date, "cases", "cumulative", ug_c_cum),
        ("Uganda", u_date, "deaths", "new", ug_d_new),
        ("Uganda", u_date, "deaths", "cumulative", ug_d_cum),
    ]
    for country, adate, metric, typ, rows in blocks:
        for h, (med, lo50, hi50, lo90, hi90) in enumerate(rows):
            hd = HORIZON_DATES[h]
            out_rows.append([FORECAST_DATE.isoformat(), adate.isoformat(), (hd - adate).days,
                             country, metric, typ, f"+{h+1}", hd.isoformat(),
                             med, lo50, hi50, lo90, hi90])

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(hdr)
        w.writerows(out_rows)
    print(f"\nwrote {OUT}  ({len(out_rows)} rows)")

    # ---- console summary + implied CFR ------------------------------------
    print("\nDRC weekly-new cases   ", [r[0] for r in drc_c_new])
    print("DRC weekly-new deaths  ", [r[0] for r in drc_d_new])
    print("DRC cumulative cases   ", [r[0] for r in drc_c_cum])
    print("DRC cumulative deaths  ", [r[0] for r in drc_d_cum])
    for h in range(4):
        print(f"  +{h+1} implied cumulative CFR {drc_d_cum[h][0]/drc_c_cum[h][0]*100:5.1f}% "
              f"| marginal deaths/case {drc_d_new[h][0]/drc_c_new[h][0]:5.3f} "
              f"| lo90-hi90 cum CFR {drc_d_cum[h][3]/drc_c_cum[h][4]*100:4.1f}%-"
              f"{drc_d_cum[h][4]/drc_c_cum[h][3]*100:4.1f}%")
    print("\nUganda cumulative cases", [r for r in ug_c_cum])
    print("Uganda cumulative deaths", [r for r in ug_d_cum])

    # ---- self-checks ------------------------------------------------------
    errs = []
    by = {}
    for r in out_rows:
        by.setdefault((r[3], r[4], r[5]), []).append(r)
    for key, rows in by.items():
        if len(rows) != 4:
            errs.append(f"{key}: {len(rows)} horizons")
        prev_w = -1
        for r in rows:
            med, lo50, hi50, lo90, hi90 = r[8:]
            if not (lo90 <= lo50 <= med <= hi50 <= hi90):
                errs.append(f"{key} {r[6]}: ordering {lo90},{lo50},{med},{hi50},{hi90}")
            if min(r[8:]) < 0:
                errs.append(f"{key} {r[6]}: negative")
            w = hi90 - lo90
            if w < prev_w:
                errs.append(f"{key} {r[6]}: 90% width narrows {prev_w}->{w}")
            prev_w = w
    for country, anchor, rows_new, rows_cum in (
            ("DRC", d_cases, drc_c_new, drc_c_cum), ("DRC", d_deaths, drc_d_new, drc_d_cum),
            ("Uganda", u_cases, ug_c_new, ug_c_cum), ("Uganda", u_deaths, ug_d_new, ug_d_cum)):
        run = anchor
        for h in range(4):
            run += rows_new[h][0]
            if rows_cum[h][0] != run:
                errs.append(f"{country} +{h+1}: cum median {rows_cum[h][0]} != anchor+sum {run}")
            if rows_cum[h][3] < anchor:
                errs.append(f"{country} +{h+1}: cum lo90 {rows_cum[h][3]} < anchor {anchor}")
    n_per_country = {}
    for r in out_rows:
        n_per_country[r[3]] = n_per_country.get(r[3], 0) + 1
    for c, n in n_per_country.items():
        if n != 16:
            errs.append(f"{c}: {n} rows (expected 16)")
    print("\nself-check:", "PASS" if not errs else "FAIL")
    for e in errs:
        print("  !", e)


if __name__ == "__main__":
    main()
