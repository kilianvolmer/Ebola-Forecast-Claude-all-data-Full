"""
Diagnostics for the 2026 BDBV (Bundibugyo) outbreak forecast, forecast_date 2026-07-28.

Source of ALL outbreak numbers:
  data/processed/DRC_numerical_data_daily.csv           (INSP sitreps via INRB-UMIE/BDBV2026-Data)
  data/processed/uganda/numerical_data_uganda_cases.csv (Uganda MoH dashboard)
  data/processed/uganda/numerical_data_uganda_numerical_values.csv

Purpose: characterise reported growth, doubling time, an Rt proxy, the
case-fatality path, and the size of the 22-July harmonisation artefact.
No numbers are introduced from outside the repository.
"""
import csv, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")

def load_drc():
    rows = list(csv.DictReader(open(ROOT/"data/processed/DRC_numerical_data_daily.csv")))
    s = [(dt.date.fromisoformat(r["date"]),
          int(r["national_cumulative_confirmed_cases"]),
          int(r["national_cumulative_confirmed_deaths"])) for r in rows]
    s.sort()
    return s

def daily_increments(series):
    """Return list of (date, dcases, ddeaths, ndays_covered) for each reported step."""
    out = []
    for i in range(1, len(series)):
        d0, c0, k0 = series[i-1]
        d1, c1, k1 = series[i]
        n = (d1-d0).days
        out.append((d1, c1-c0, k1-k0, n))
    return out

def spread_over_gaps(inc):
    """Allocate multi-day increments evenly across the days they cover -> daily grid."""
    grid = {}
    for d1, dc, dk, n in inc:
        for j in range(n):
            day = d1 - dt.timedelta(days=j)
            grid[day] = (dc/n, dk/n)
    return dict(sorted(grid.items()))

def loglin_fit(days, y):
    """Weighted least squares of log(y+0.5) on day index -> daily growth rate r.
    Poisson-weighted (weight = y) to approximate a log-link Poisson GLM."""
    x = [(d - days[0]).days for d in days]
    w = [max(v, 0.5) for v in y]
    sw = sum(w); sx = sum(wi*xi for wi, xi in zip(w, x)); sy = sum(wi*math.log(vi+0.5) for wi, vi in zip(w, y))
    mx, my = sx/sw, sy/sw
    sxx = sum(wi*(xi-mx)**2 for wi, xi in zip(w, x))
    sxy = sum(wi*(xi-mx)*(math.log(vi+0.5)-my) for wi, xi, vi in zip(w, x, y))
    b = sxy/sxx
    a = my - b*mx
    # residual variance -> SE of slope
    resid = [math.log(vi+0.5) - (a + b*xi) for xi, vi in zip(x, y)]
    dof = max(len(x)-2, 1)
    s2 = sum(wi*ri*ri for wi, ri in zip(w, resid))/ (sw*dof/len(x))
    se = math.sqrt(s2/sxx) if sxx > 0 else float("nan")
    return a, b, se

def main():
    s = load_drc()
    inc = daily_increments(s)
    print("=== DRC reported daily increments (cumulative confirmed) ===")
    for d1, dc, dk, n in inc[-20:]:
        print(f"  {d1}  +{dc:5.0f} cases  +{dk:4.0f} deaths   (covers {n} d)")

    # ---- harmonisation artefact, 22 July 2026 -------------------------------
    # INSP notified 97 new confirmed cases and 62 confirmed deaths on 22 July;
    # cumulative rose 2536->2905 (+369) and 1033->1269 (+236). The excess is the
    # integration of the harmonised Ituri + North Kivu provincial databases.
    # (data/spread-summaries/spread_summary.json, DRC country record; and
    #  data/context-summaries/context_summary.json, surveillance_data_quality.)
    NOTIFIED = {dt.date(2026,7,20): (50,32), dt.date(2026,7,21): (63,34),
                dt.date(2026,7,22): (97,62), dt.date(2026,7,23): (68,40),
                dt.date(2026,7,24): (102,45), dt.date(2026,7,25): (125,51)}
    harm_c = 369-97; harm_d = 236-62
    print(f"\n22-Jul harmonisation excess: {harm_c} cases, {harm_d} deaths "
          f"(reported cumulative jump minus same-day notifications)")

    # ---- weekly (Sunday) reported series -----------------------------------
    def cum_at(day):
        best = None
        for x in s:
            if x[0] <= day: best = x
        return best
    sundays = []
    d = dt.date(2026,5,17)
    while d <= dt.date(2026,7,26):
        sundays.append(d); d += dt.timedelta(days=7)
    print("\n=== DRC weekly reported (Sunday week-endings) ===")
    print(f"{'wk_end':12s}{'as_of':12s}{'cumC':>7s}{'cumD':>7s}{'newC':>7s}{'newD':>7s}"
          f"{'wow':>7s}{'D/C_w':>7s}{'cumCFR':>8s}")
    pc = pd_ = 0; prevn = None; weekly = []
    for w in sundays:
        b = cum_at(w)
        nc, nd = b[1]-pc, b[2]-pd_
        wow = nc/prevn if prevn else float("nan")
        print(f"{w.isoformat():12s}{b[0].isoformat():12s}{b[1]:7d}{b[2]:7d}{nc:7d}{nd:7d}"
              f"{wow:7.3f}{nd/max(nc,1):7.3f}{b[2]/b[1]:8.3f}")
        weekly.append((w, b[0], b[1], b[2], nc, nd))
        pc, pd_, prevn = b[1], b[2], nc

    # ---- log-linear growth on notification-only daily cases ----------------
    grid = spread_over_gaps(inc)
    for day,(c,k) in list(grid.items()):
        if day in NOTIFIED:
            grid[day] = (float(NOTIFIED[day][0]), float(NOTIFIED[day][1]))
    for win in (14, 21, 28):
        days = [d for d in grid if d > dt.date(2026,7,25)-dt.timedelta(days=win)]
        days.sort()
        yc = [grid[d][0] for d in days]; yd = [grid[d][1] for d in days]
        ac, rc, sec = loglin_fit(days, yc)
        ad, rd, sed = loglin_fit(days, yd)
        print(f"\n--- last {win} d (harmonisation excess removed) ---")
        print(f"  cases : r = {rc:+.4f}/d (SE {sec:.4f})  weekly factor {math.exp(7*rc):.3f}"
              f"  doubling {math.log(2)/rc if rc>0 else float('nan'):.1f} d"
              f"  level@25Jul {math.exp(ac+rc*(days[-1]-days[0]).days):.1f}/d")
        print(f"  deaths: r = {rd:+.4f}/d (SE {sed:.4f})  weekly factor {math.exp(7*rd):.3f}"
              f"  level@25Jul {math.exp(ad+rd*(days[-1]-days[0]).days):.1f}/d")

    # ---- Rt proxy from the renewal equation --------------------------------
    # Generation time for Ebola/BDBV: mean ~15.3 d, SD ~9.3 d (WHO Ebola Response
    # Team, NEJM 2014;371:1481-95, serial interval; BDBV incubation mean 6.3 d,
    # Int J Infect Dis 2026 doi:10.1016/j.ijid.2026.108939).  Wallinga-Lipsitch
    # (Proc R Soc B 2007;274:599-604) R = 1/M(-r) with a gamma generation time:
    #   R = (1 + r/beta)^alpha,  alpha = (mu/sd)^2, beta = mu/sd^2
    mu, sd = 15.3, 9.3
    alpha = (mu/sd)**2; beta = mu/sd**2
    for label, r in (("14d", None), ):
        pass
    days = sorted(d for d in grid if d > dt.date(2026,7,25)-dt.timedelta(days=21))
    _, r21, se21 = loglin_fit(days, [grid[d][0] for d in days])
    for rr, nm in ((r21-1.645*se21,"lo90"), (r21,"median"), (r21+1.645*se21,"hi90")):
        R = (1 + rr/beta)**alpha
        print(f"  Rt proxy ({nm}, r={rr:+.4f}/d) = {R:.2f}")

    # ---- Uganda -------------------------------------------------------------
    ug = list(csv.DictReader(open(ROOT/"data/processed/uganda/numerical_data_uganda_cases.csv")))
    last = ug[-1]
    nz = [r for r in ug if int(r["new_confirmed_cases"]) > 0]
    print(f"\n=== Uganda ===\n  series end {last['date']}  cumulative confirmed {last['cumulative_confirmed_cases']}")
    print(f"  last day with a new confirmed case: {nz[-1]['date']}")
    print(f"  weeks with zero new confirmed cases up to 2026-07-25: "
          f"{(dt.date(2026,7,25)-dt.date.fromisoformat(nz[-1]['date'])).days/7:.1f}")

if __name__ == "__main__":
    main()
