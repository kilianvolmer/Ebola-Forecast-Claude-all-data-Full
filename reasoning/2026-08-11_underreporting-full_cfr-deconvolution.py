#!/usr/bin/env python3
"""
Delay-adjusted (deconvolved) case-fatality ratio for the 2026 Bundibugyo outbreak in DR Congo.

Method: Nishiura et al. (2009) PLoS ONE 4(8):e6852, as implemented in the Epiverse-TRACE
`cfr` R package (`cfr::cfr_static`, `cfr::estimate_ascertainment`);
see https://cran.r-project.org/web/packages/cfr/vignettes/cfr.html

    u_T      = sum_i c_i * F(T - i) / sum_i c_i          # known-outcome fraction
    CFR_adj  = D_T / (C_T * u_T)

F = CDF of the report-to-death delay (gamma).  The DRC series is dated by
confirmation/report, not symptom onset, so the delay used is confirmation-to-death,
which is shorter than onset-to-death.

Data: data/processed/DRC_numerical_data_daily.csv (INSP SitRep series, in-repo).
Two treatments of the 22 Jul 2026 database harmonisation (+369 cases / +236 deaths in
one day, footnoted by INSP as data integration, not 24-hour notifications):
  * "as reported"   - series left untouched
  * "de-harmonised" - the 22 Jul excess above a local baseline is redistributed
                      proportionally over all earlier days
"""
import csv, datetime as dt, math, sys
from statistics import mean

CSV = "/home/user/Ebola-Forecast-Claude-all-data-Full/data/processed/DRC_numerical_data_daily.csv"
ANCHOR = dt.date(2026, 8, 8)         # latest reliable INSP sitrep row (n=4209 / 1916)
HARM = dt.date(2026, 7, 22)          # documented INSP harmonisation date


def load():
    """Load the cumulative confirmed case/death series.

    Two rows of the refreshed series are unusable and are dropped:
      * 2026-08-05 - cases/deaths blank (only the under-investigation column parsed)
      * 2026-08-06 - a parse artefact: the extractor captured the sitrep's *daily
        increments* (5 cases, 53 deaths, 3 recovered) into the cumulative columns,
        which breaks monotonicity against 3973/1801 on 2026-08-04.
    The filter is generic (drop blanks, then drop any non-monotone row).
    """
    rows = list(csv.DictReader(open(CSV)))
    pts = []
    for r in rows:
        c, d = r["national_cumulative_confirmed_cases"], r["national_cumulative_confirmed_deaths"]
        if not c or not d:
            continue
        pts.append((dt.date.fromisoformat(r["date"]), int(c), int(d)))
    clean, cmax, dmax = [], -1, -1
    for p in pts:
        if p[1] < cmax or p[2] < dmax:
            print(f"  [dropped non-monotone row {p[0]}: cases {p[1]}, deaths {p[2]}]")
            continue
        cmax, dmax = p[1], p[2]
        clean.append(p)
    pts = [p for p in clean if p[0] <= ANCHOR]
    # linear interpolation onto a daily grid (gaps of 1-3 days in the sitrep series)
    d0, d1 = pts[0][0], pts[-1][0]
    grid, i = [], 0
    day = d0
    while day <= d1:
        while i + 1 < len(pts) and pts[i + 1][0] < day:
            i += 1
        if pts[i][0] == day:
            grid.append((day, float(pts[i][1]), float(pts[i][2])))
        else:
            a, b = pts[i], pts[i + 1]
            w = (day - a[0]).days / (b[0] - a[0]).days
            grid.append((day, a[1] + w * (b[1] - a[1]), a[2] + w * (b[2] - a[2])))
        day += dt.timedelta(days=1)
    return grid


def incident(grid):
    """daily new confirmed cases and deaths"""
    c, d = [], []
    for k in range(1, len(grid)):
        c.append((grid[k][0], grid[k][1] - grid[k - 1][1]))
        d.append((grid[k][0], grid[k][2] - grid[k - 1][2]))
    return c, d


def deharmonise(series, when, baseline_window=7):
    """Redistribute the excess of `when` over the trailing median proportionally
    over all strictly earlier days (a retrospective-reallocation model)."""
    idx = next(k for k, (day, _) in enumerate(series) if day == when)
    prior = sorted(v for _, v in series[max(0, idx - baseline_window):idx])
    base = prior[len(prior) // 2] if prior else 0.0
    excess = series[idx][1] - base
    if excess <= 0:
        return list(series)
    out = [[day, v] for day, v in series]
    out[idx][1] = base
    tot = sum(v for _, v in series[:idx])
    if tot > 0:
        for k in range(idx):
            out[k][1] += excess * series[k][1] / tot
    return [(day, v) for day, v in out]


def gamma_cdf(x, shape, scale):
    if x <= 0:
        return 0.0
    # regularised lower incomplete gamma P(shape, x/scale), series/CF switch
    a, z = shape, x / scale
    if z < a + 1:
        term, s, n = 1.0 / a, 1.0 / a, 0
        while True:
            n += 1
            term *= z / (a + n)
            s += term
            if abs(term) < abs(s) * 1e-14 or n > 10000:
                break
        return s * math.exp(-z + a * math.log(z) - math.lgamma(a))
    # Lentz continued fraction for Q(a,z)
    tiny = 1e-300
    b, c, dd = z - a + 1.0, 1.0 / tiny, 1.0 / (z - a + 1.0)
    h = dd
    for i in range(1, 10000):
        an = -i * (i - a)
        b += 2.0
        dd = an * dd + b
        if abs(dd) < tiny:
            dd = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        dd = 1.0 / dd
        delta = dd * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    q = math.exp(-z + a * math.log(z) - math.lgamma(a)) * h
    return 1.0 - q


def cfr_adj(cases, deaths, mean_delay, sd_delay):
    shape = (mean_delay / sd_delay) ** 2
    scale = sd_delay ** 2 / mean_delay
    T = cases[-1][0]
    num = sum(v * gamma_cdf((T - day).days, shape, scale) for day, v in cases)
    den = sum(v for _, v in cases)
    u = num / den
    C = den
    D = sum(v for _, v in deaths)
    return D / (C * u), u, C, D


if __name__ == "__main__":
    grid = load()
    cases, deaths = incident(grid)
    C_T, D_T = grid[-1][1], grid[-1][2]
    R_T = 828.0                                  # recovered, same INSP sitrep 2026-08-08
    print(f"anchor {ANCHOR}  confirmed cases {C_T:.0f}  confirmed deaths {D_T:.0f}  recovered {R_T:.0f}")
    print(f"crude CFR            = {D_T/C_T:.4f}")
    print(f"resolved-case CFR    = {D_T/(D_T+R_T):.4f}")
    print(f"outcome-known share  = {(D_T+R_T)/C_T:.4f}\n")

    variants = {"as-reported": (cases, deaths),
                "de-harmonised": (deharmonise(cases, HARM), deharmonise(deaths, HARM))}
    delays = [(3, 2.5), (4, 3.0), (5, 4.0), (6, 4.5), (8, 6.0), (10, 7.0)]
    print(f"{'delay mean (sd)':>16} | {'u_T asrep':>10} {'CFR asrep':>10} | {'u_T deharm':>11} {'CFR deharm':>11}")
    central = []
    allv = []
    for m, s in delays:
        row = []
        for name in ("as-reported", "de-harmonised"):
            cc, dd = variants[name]
            v, u, _, _ = cfr_adj(cc, dd, m, s)
            row.append((u, v))
            allv.append(v)
        print(f"{m:9d} ({s:4.1f}) | {row[0][0]:10.4f} {row[0][1]:10.4f} | {row[1][0]:11.4f} {row[1][1]:11.4f}")
        if m == 5:
            central = [row[0][1], row[1][1]]
    print(f"\ncentral CFR_adj (5 d, mean of both treatments) = {mean(central):.4f}")
    print(f"full range over 3-10 d and both treatments     = {min(allv):.4f} - {max(allv):.4f}")
