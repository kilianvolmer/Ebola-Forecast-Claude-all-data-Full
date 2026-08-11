#!/usr/bin/env python3
"""
Turning-point / regime-change analysis for the 2026 Bundibugyo virus disease outbreak.
forecast_date = 2026-08-11.

Every outbreak figure used here traces to an in-repo file:
  - data/processed/DRC_numerical_data_daily.csv                (INSP sitrep GitHub mirror, INRB-UMIE/BDBV2026-Data)
  - data/processed/DRC_numerical_data_daily_metadata.json      (provenance; exposes the bad 2026-08-06 fallback row)
  - data/spread-summaries/spread_summary.json                  (INSP sitrep N.080-085 / Africa CDC briefs 77-82 data-dated figures)
  - data/web_research/other_findings_summary.json              (DRC Ministry of Communication 28-Jul situation point)
  - data/processed/uganda/numerical_data_uganda_cases.csv      (Uganda MoH dashboard)

Methods (web-sourced, cited in the reasoning .md):
  - Wallinga & Lipsitch 2007 Proc R Soc B 274:599-604 -> R = (1 + r/b)^a for a gamma generation interval
  - Nash et al. 2024 Lancet Infect Dis (EVD parameter review) -> serial interval 15.4 d (SD ~9.3), onset-to-death 9.3 d
  - piecewise log-linear single-changepoint scan with an F test (standard structural-break test)
"""
import csv, json, math, datetime as dt
from itertools import product

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
D = dt.date.fromisoformat

# ---------------------------------------------------------------- 1. load
def load_drc():
    rows = []
    with open(f"{ROOT}/data/processed/DRC_numerical_data_daily.csv") as fh:
        for r in csv.DictReader(fh):
            c = r["national_cumulative_confirmed_cases"]
            d = r["national_cumulative_confirmed_deaths"]
            rows.append((D(r["date"]), int(c) if c else None, int(d) if d else None))
    return rows

raw = load_drc()

# The row labelled 2026-08-06 (5 cases / 53 deaths / 3 recovered) is a mis-scrape from the
# INSP PDF fallback (see metadata insp_gap_fallbacks, post_url sitrep-n084-mvebdb-06-08-2026):
# cumulative counts cannot fall from 3973 to 5.  Dropped.
BAD_ROWS = {D("2026-08-06")}

# The row labelled 2026-08-08 carries 4209 / 1916 == INSP sitrep N.085 for the *reporting day
# of 7 August 2026* (spread_summary.json, DRC record; Africa CDC brief 82 same figures).
# 4209 - 3973 = 236 = 80 (5 Aug) + 67 (6 Aug) + 89 (7 Aug), the three published daily
# confirmations -> the row is publication-dated, not data-dated.  Re-dated to 2026-08-07.
REDATE = {D("2026-08-08"): D("2026-08-07")}

series = {}
for d0, c, dd in raw:
    if d0 in BAD_ROWS:
        continue
    d0 = REDATE.get(d0, d0)
    if c is not None or dd is not None:
        series[d0] = (c, dd)

# Fills for the 5 and 6 August data days, from in-repo qualitative extractions of the same
# INSP / Africa CDC sitreps (data/spread-summaries/spread_summary.json, DRC record):
#   sitrep N.083, reporting day 5 Aug 2026: 4,053 cases / 1,850 deaths (80 new cases, 49 deaths)
#   sitrep N.084, reporting day 6 Aug 2026: 4,120 cases / 1,887 deaths (67 new cases)
# and the 28 July data day from the DRC Ministry of Communication situation point posted
# 30 Jul (other_findings_summary.json[0]): 3,442 cases / 1,521 deaths.
FILLS = {
    D("2026-07-28"): (3442, 1521),
    D("2026-08-05"): (4053, 1850),
    D("2026-08-06"): (4120, 1887),
}
for k, v in FILLS.items():
    series.setdefault(k, v)

dates = sorted(series)
ANCHOR = dates[-1]
print(f"anchor_date = {ANCHOR}  cases={series[ANCHOR][0]}  deaths={series[ANCHOR][1]}")
print(f"n reporting days = {len(dates)}  first = {dates[0]}")

# ---------------------------------------------------------------- 2. daily incidence, gaps spread evenly
def daily(idx):
    """Return {date: incidence} with multi-day gap increments spread evenly."""
    pts = [(d0, series[d0][idx]) for d0 in dates if series[d0][idx] is not None]
    out = {}
    for (d1, v1), (d2, v2) in zip(pts, pts[1:]):
        n = (d2 - d1).days
        per = (v2 - v1) / n
        for k in range(1, n + 1):
            out[d1 + dt.timedelta(days=k)] = per
    return out

inc_c, inc_d = daily(0), daily(1)

# ---------------------------------------------------------------- 3. harmonisation allocations
# INSP integrated the harmonised Ituri + North Kivu provincial databases on 2026-07-22,
# footnoting that the jump does "not reflect only the notifications of the last 24 hours"
# (context_summary.json, surveillance_data_quality/DRC).  Raw increment +369 cases / +236 deaths.
HARM = D("2026-07-22")
NEIGH = [D("2026-07-20"), D("2026-07-21"), D("2026-07-23"), D("2026-07-24")]

def allocate(inc, alloc):
    inc = dict(inc)
    if alloc == "C":
        return inc
    base = sum(inc[d0] for d0 in NEIGH) / len(NEIGH)
    excess = inc[HARM] - base
    inc[HARM] = base
    if alloc == "B":                      # back-spread over the 4 weeks ending 19 Jul, pro rata
        win = [d0 for d0 in inc if D("2026-06-22") <= d0 <= D("2026-07-19")]
        tot = sum(inc[d0] for d0 in win)
        for d0 in win:
            inc[d0] += excess * inc[d0] / tot
    return inc

ALLOCS = {"A": 0.45, "B": 0.40, "C": 0.15}

# ---------------------------------------------------------------- 4. weekly incidence (week ending Sunday)
def week_end(d0):
    return d0 + dt.timedelta(days=(6 - d0.weekday()) % 7)

def weekly(inc):
    w = {}
    for d0, v in inc.items():
        w.setdefault(week_end(d0), [0.0, 0])
        w[week_end(d0)][0] += v
        w[week_end(d0)][1] += 1
    return w

print("\n=== weekly incidence, week ending Sunday (n = reporting days covered) ===")
for name in ("cases", "deaths"):
    inc0 = inc_c if name == "cases" else inc_d
    print(f"\n-- {name} --")
    hdr = f"{'week end':>12} " + "".join(f"{a:>10}{'WoW':>7}" for a in ALLOCS) + "   n"
    print(hdr)
    tabs = {a: weekly(allocate(inc0, a)) for a in ALLOCS}
    wks = sorted(tabs["A"])
    for i, w in enumerate(wks):
        if w < D("2026-06-14"):
            continue
        line = f"{str(w):>12} "
        for a in ALLOCS:
            v = tabs[a][w][0]
            prev = tabs[a][wks[i - 1]][0] if i else None
            # scale a truncated final week to 7 days for the WoW ratio
            n_now, n_prev = tabs[a][w][1], (tabs[a][wks[i-1]][1] if i else 7)
            wow = ((v / n_now) / (prev / n_prev)) if prev else float("nan")
            line += f"{v:>10.1f}{wow:>7.2f}"
        line += f"   {tabs['A'][w][1]}"
        print(line)

# ---------------------------------------------------------------- 5. log-linear growth rate r
def loglin(inc, end, ndays):
    xs, ys = [], []
    for k in range(ndays):
        d0 = end - dt.timedelta(days=k)
        v = inc.get(d0)
        if v is not None and v > 0:
            xs.append(-k); ys.append(math.log(v))
    n = len(xs)
    if n < 4:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    resid = [y - (a + b * x) for x, y in zip(xs, ys)]
    s2 = sum(r * r for r in resid) / (n - 2)
    se = math.sqrt(s2 / sxx)
    return b, b - 1.96 * se, b + 1.96 * se, n

print("\n=== log-linear growth rate r (per day), windows ending at the anchor data day ===")
print(f"{'metric':>7} {'alloc':>5} {'win':>4} {'r':>9} {'lo':>9} {'hi':>9}  {'dbl/half (d)':>13}")
for name, inc0 in (("cases", inc_c), ("deaths", inc_d)):
    for a in ALLOCS:
        ia = allocate(inc0, a)
        for w in (10, 14, 21, 28):
            res = loglin(ia, ANCHOR, w)
            if not res:
                continue
            r, lo, hi, n = res
            t = math.log(2) / abs(r) if abs(r) > 1e-6 else float("inf")
            print(f"{name:>7} {a:>5} {w:>4} {r:>9.4f} {lo:>9.4f} {hi:>9.4f}  {t:>13.1f}")

# ---------------------------------------------------------------- 6. Wallinga-Lipsitch Rt proxy
def wl_rt(r, mean, sd):
    """R = (1 + r/b)^a for a gamma generation interval, shape a=(mean/sd)^2, rate b=mean/sd^2."""
    a = (mean / sd) ** 2
    b = mean / sd ** 2
    v = 1 + r / b
    return v ** a if v > 0 else float("nan")

print("\n=== Wallinga-Lipsitch Rt proxy (allocation A) ===")
GIS = [(14.0, 9.0), (15.4, 9.3), (12.0, 5.2)]
iaA = allocate(inc_c, "A")
print(f"{'GI mean/sd':>12} " + "".join(f"{'r'+str(w)+'d':>10}" for w in (14, 21, 28)))
for mean, sd in GIS:
    line = f"{mean:>5.1f}/{sd:<6.1f}"
    for w in (14, 21, 28):
        r = loglin(iaA, ANCHOR, w)[0]
        line += f"{wl_rt(r, mean, sd):>10.2f}"
    print(line)
r14, lo14, hi14, _ = loglin(iaA, ANCHOR, 14)
r21, lo21, hi21, _ = loglin(iaA, ANCHOR, 21)
print(f"  14-d CI on Rt (15.4/9.3): [{wl_rt(lo14,15.4,9.3):.2f}, {wl_rt(hi14,15.4,9.3):.2f}]")
print(f"  21-d CI on Rt (15.4/9.3): [{wl_rt(lo21,15.4,9.3):.2f}, {wl_rt(hi21,15.4,9.3):.2f}]")

# ---------------------------------------------------------------- 7. single-changepoint scan
def sse_fit(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return sum((y - my) ** 2 for y in ys), 0.0
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    return sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys)), b

def changepoint(inc, end, window, minseg=5):
    pts = []
    for k in range(window):
        d0 = end - dt.timedelta(days=window - 1 - k)
        v = inc.get(d0)
        if v is not None and v > 0:
            pts.append((k, math.log(v), d0))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; ds = [p[2] for p in pts]
    n = len(pts)
    sse0, b0 = sse_fit(xs, ys)
    best = None
    for i in range(minseg, n - minseg):
        s1, b1 = sse_fit(xs[:i], ys[:i])
        s2, b2 = sse_fit(xs[i:], ys[i:])
        if best is None or s1 + s2 < best[0]:
            best = (s1 + s2, ds[i], b1, b2)
    sse1, bd, b1, b2 = best
    F = ((sse0 - sse1) / 2) / (sse1 / (n - 4))
    return b0, bd, b1, b2, F, n

print("\n=== single-changepoint scan of log(daily incidence) ===")
print(f"{'metric':>7} {'alloc':>5} {'win':>4} {'r_single':>9} {'break':>12} {'r_before':>9} {'r_after':>9} {'F':>7}")
for name, inc0 in (("cases", inc_c), ("deaths", inc_d)):
    for a in ALLOCS:
        ia = allocate(inc0, a)
        for w in (28, 35, 42, 49):
            b0, bd, b1, b2, F, n = changepoint(ia, ANCHOR, w)
            print(f"{name:>7} {a:>5} {w:>4} {b0:>9.4f} {str(bd):>12} {b1:>9.4f} {b2:>9.4f} {F:>7.2f}")

# ---------------------------------------------------------------- 8. published daily confirmations (data-dated)
print("\n=== published daily confirmations, data-dated (INSP sitrep numbers) ===")
prev = None
for d0 in dates:
    if d0 < D("2026-07-26"):
        continue
    c, dd = series[d0]
    if prev is not None and c is not None:
        nd = (d0 - prev[0]).days
        print(f"  {d0}  cum {c:>5} / {dd:>5}   new/day cases {(c-prev[1])/nd:>6.1f}   deaths {(dd-prev[2])/nd:>6.1f}   ({nd}d)")
    if c is not None:
        prev = (d0, c, dd)

# ---------------------------------------------------------------- 9. 7-day rolling means
print("\n=== 7-day rolling mean of daily incidence (allocation A) ===")
iaA_c, iaA_d = allocate(inc_c, "A"), allocate(inc_d, "A")
for w in sorted(weekly(iaA_c)):
    if w < D("2026-06-21"):
        continue
    tot_c = sum(iaA_c.get(w - dt.timedelta(days=k), 0) for k in range(7))
    tot_d = sum(iaA_d.get(w - dt.timedelta(days=k), 0) for k in range(7))
    n = sum(1 for k in range(7) if (w - dt.timedelta(days=k)) in iaA_c)
    print(f"  {w}  cases {tot_c/7:>6.1f}/d   deaths {tot_d/7:>6.1f}/d   (days present {n})")

# ---------------------------------------------------------------- 10. Uganda
print("\n=== Uganda ===")
rows = list(csv.DictReader(open(f"{ROOT}/data/processed/uganda/numerical_data_uganda_cases.csv")))
last_case = max(r["date"] for r in rows if int(r["new_confirmed_cases"]) > 0)
end = max(r["date"] for r in rows)
zeros = sum(1 for r in rows if r["date"] > last_case and int(r["new_confirmed_cases"]) == 0)
print(f"  cumulative confirmed cases {rows[-1]['cumulative_confirmed_cases']} at {end}")
print(f"  last case with new confirmations: {last_case}; consecutive reported zero days after it: {zeros}")
fd = D("2026-08-11")
print(f"  days from last confirmed case ({last_case}) to forecast_date: {(fd - D(last_case)).days}")
T = zeros / 7.0
print(f"  quiescence in the anchor file: {T:.2f} weeks -> Jeffreys Poisson rate 0.5/T = {0.5/T:.4f}/week")
print(f"     P(>=1 detected case in a week) = {1-math.exp(-0.5/T):.4f};  rule-of-three 95% UB = {3/T:.3f}/week")

# ---------------------------------------------------------------- 11. horizons
print("\n=== horizons ===")
fd = D("2026-08-11")
h = fd + dt.timedelta(days=(6 - fd.weekday()) % 7)
if h < fd:
    h += dt.timedelta(days=7)
UG_ANCHOR = D("2026-07-28")
for k in range(1, 5):
    hd = h + dt.timedelta(days=7 * (k - 1))
    print(f"  +{k}  {hd} ({hd.strftime('%A')})  DRC days_from_anchor={(hd-ANCHOR).days}  UGA days_from_anchor={(hd-UG_ANCHOR).days}")
