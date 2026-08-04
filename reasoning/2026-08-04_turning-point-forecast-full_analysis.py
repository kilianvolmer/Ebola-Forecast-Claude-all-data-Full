#!/usr/bin/env python3
"""
Turning-point / regime-change analysis for the 2026 Bundibugyo virus disease
outbreak (DR Congo; cross-border Uganda).  forecast_date = 2026-08-04.

Inputs (all in-repo):
  data/processed/DRC_numerical_data_daily.csv
  data/processed/uganda/numerical_data_uganda_cases.csv
  data/processed/uganda/numerical_data_uganda_numerical_values.csv

Outputs: printed diagnostics only (weekly incidence, WoW ratios, log-linear
growth rate r, doubling time, Wallinga-Lipsitch Rt proxy, changepoint scan).

Methods sourced from the literature (see reasoning .md for full citations):
  * Wallinga & Lipsitch 2007 (Proc R Soc B 274:599-604) R = (1 + r/b)^a for a
    gamma-distributed generation interval with shape a, rate b.
  * Nash RK et al., Lancet Infect Dis 2024;24(12):e762-e773 -- pooled EVD
    serial interval 15.4 d (95% CI 13.2-17.5), onset-to-death 9.3 d.
"""
import csv
import math
from datetime import date, timedelta

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
DRC = f"{REPO}/data/processed/DRC_numerical_data_daily.csv"
UG = f"{REPO}/data/processed/uganda/numerical_data_uganda_cases.csv"


def d(s):
    y, m, dd = (int(x) for x in s.split("-"))
    return date(y, m, dd)


# ---------------------------------------------------------------- load DRC
rows = []
with open(DRC) as f:
    for r in csv.DictReader(f):
        if not r.get("date"):
            continue
        rows.append(
            (
                d(r["date"]),
                int(r["national_cumulative_confirmed_cases"]),
                int(r["national_cumulative_confirmed_deaths"]),
            )
        )
rows.sort()
print("DRC series:", rows[0][0], "->", rows[-1][0], f"({len(rows)} reporting days)")
print("anchor:", rows[-1])

# Daily increments, spreading gaps evenly over the missing days.
inc_c, inc_d = {}, {}
for (d0, c0, k0), (d1, c1, k1) in zip(rows, rows[1:]):
    n = (d1 - d0).days
    for i in range(n):
        day = d0 + timedelta(days=i + 1)
        inc_c[day] = (c1 - c0) / n
        inc_d[day] = (k1 - k0) / n

days = sorted(inc_c)
print("increment days:", days[0], "->", days[-1])
missing = [
    (rows[i][0], rows[i + 1][0])
    for i in range(len(rows) - 1)
    if (rows[i + 1][0] - rows[i][0]).days > 1
]
print("gaps (interpolated):", [(str(a), str(b)) for a, b in missing])

# ------------------------------------------- documented retrospective backfill
# All from data/context-summaries/context_summary.json (INSP footnotes):
#  2026-07-22 integration of harmonised Ituri + North Kivu provincial databases
#             (+369 cases / +236 deaths in one day; INSP: "do not reflect only
#             the notifications of the last 24 hours")
#  2026-07-26 North Kivu deaths harmonisation, 2 deaths removed (Katwa)
#  2026-07-27 North Kivu deaths harmonisation, 11 deaths added
#  2026-07-30 7 Haut-Uele deaths previously "under harmonisation" integrated
#  2026-08-02 North Kivu +23 cumulative deaths against 14 recorded in 24 h
#             (9 retrospective) + Haut-Uele deaths 30 -> 34 (4 retrospective)
neigh = [date(2026, 7, 20), date(2026, 7, 21), date(2026, 7, 23), date(2026, 7, 24)]
repl_c = float(np.mean([inc_c[x] for x in neigh]))
repl_d = float(np.mean([inc_d[x] for x in neigh]))
h = date(2026, 7, 22)
print(f"\n22-Jul harmonisation: raw +{inc_c[h]:.0f} cases / +{inc_d[h]:.0f} deaths")
print(
    f"  neighbour-mean replacement: {repl_c:.1f} cases / {repl_d:.1f} deaths"
    f"  -> excess {inc_c[h]-repl_c:.0f} cases / {inc_d[h]-repl_d:.0f} deaths"
)

adj_c = dict(inc_c)
adj_d = dict(inc_d)
adj_c[h] = repl_c
adj_d[h] = repl_d
# death-only retrospective attachments
for day, n in [
    (date(2026, 7, 26), -2),
    (date(2026, 7, 27), 11),
    (date(2026, 7, 30), 7),
    (date(2026, 8, 2), 13),
]:
    adj_d[day] = adj_d[day] - n

# ------------------------------------------------------- weekly (Sunday-ending)
def weekly(series, end):
    return sum(series.get(end - timedelta(days=i), 0.0) for i in range(7))


sundays = [x for x in days if x.weekday() == 6]
print("\nWeek-ending Sunday | cases raw / adj (WoW adj) | deaths raw / adj (WoW adj)")
prev_c = prev_k = None
tab = []
for s in sundays:
    if s - timedelta(days=6) < days[0]:
        continue
    rc, ac = weekly(inc_c, s), weekly(adj_c, s)
    rk, ak = weekly(inc_d, s), weekly(adj_d, s)
    wc = ac / prev_c if prev_c else float("nan")
    wk = ak / prev_k if prev_k else float("nan")
    tab.append((s, rc, ac, wc, rk, ak, wk))
    print(
        f"{s}  {rc:7.0f} /{ac:7.1f}  (x{wc:5.2f})   "
        f"{rk:6.0f} /{ak:6.1f}  (x{wk:5.2f})"
    )
    prev_c, prev_k = ac, ak

# ----------------------------------------------------- log-linear growth rate r
def loglin(series, end, win):
    xs, ys = [], []
    for i in range(win):
        day = end - timedelta(days=i)
        v = series.get(day)
        if v is None or v <= 0:
            continue
        xs.append(-i)
        ys.append(math.log(v))
    x = np.array(xs, float)
    y = np.array(ys, float)
    n = len(x)
    sx, sy = x.mean(), y.mean()
    b = ((x - sx) * (y - sy)).sum() / ((x - sx) ** 2).sum()
    a = sy - b * sx
    resid = y - (a + b * x)
    s2 = (resid**2).sum() / (n - 2)
    se = math.sqrt(s2 / ((x - sx) ** 2).sum())
    return b, b - 1.96 * se, b + 1.96 * se, n


anchor = rows[-1][0]
print("\nLog-linear r on adjusted daily incidence, windows ending", anchor)
print("metric  win      r/day        95% CI            doubling(d)")
for name, ser in (("cases", adj_c), ("deaths", adj_d)):
    for win in (10, 14, 21, 28):
        r, lo, hi, n = loglin(ser, anchor, win)
        dt = math.log(2) / r if r > 0 else float("nan")
        print(
            f"{name:6s} {win:3d}  {r:+.4f}  [{lo:+.4f},{hi:+.4f}]  "
            f"{dt:8.1f}   (n={n})"
        )

# also on the raw (unadjusted) series for comparison
print("\nSame on RAW (unadjusted) daily incidence:")
for name, ser in (("cases", inc_c), ("deaths", inc_d)):
    for win in (14, 21, 28):
        r, lo, hi, n = loglin(ser, anchor, win)
        dt = math.log(2) / r if r > 0 else float("nan")
        print(f"{name:6s} {win:3d}  {r:+.4f}  [{lo:+.4f},{hi:+.4f}]  {dt:8.1f}")

# r from cumulative endpoints (level-shift robust check)
def r_cum(idx_from, idx_to, col):
    (d0, c0, k0) = rows[idx_from]
    (d1, c1, k1) = rows[idx_to]
    v0, v1 = (c0, c1) if col == "cases" else (k0, k1)
    n = (d1 - d0).days
    return math.log(v1 / v0) / n, n, v0, v1


print("\nr from cumulative totals (14 d and 21 d back from anchor):")
for col in ("cases", "deaths"):
    for back in (14, 21, 28):
        target = anchor - timedelta(days=back)
        j = max(i for i, r in enumerate(rows) if r[0] <= target)
        r, n, v0, v1 = r_cum(j, len(rows) - 1, col)
        print(
            f"  {col:6s} {rows[j][0]} ({v0}) -> {anchor} ({v1})  "
            f"n={n}d  r_cum={r:+.4f}/d"
        )

# --------------------------------------------------- Wallinga-Lipsitch Rt proxy
def rt_proxy(r, mean, sd):
    """R = (1 + r/b)^a, gamma GI with shape a = (mean/sd)^2, rate b = mean/sd^2."""
    a = (mean / sd) ** 2
    b = mean / sd**2
    return (1 + r / b) ** a


print("\nWallinga-Lipsitch Rt proxy (gamma generation interval)")
print("GI mean/sd        r=+0.000  r(14d)   r(21d)   r(28d)")
r14 = loglin(adj_c, anchor, 14)[0]
r21 = loglin(adj_c, anchor, 21)[0]
r28 = loglin(adj_c, anchor, 28)[0]
r14lo, r14hi = loglin(adj_c, anchor, 14)[1:3]
r21lo, r21hi = loglin(adj_c, anchor, 21)[1:3]
for mean, sd in ((14, 9), (15.4, 9.3), (12, 5.2)):
    print(
        f" {mean:5.1f}/{sd:4.1f}      {1.0:6.2f}  "
        f"{rt_proxy(r14,mean,sd):7.2f}  {rt_proxy(r21,mean,sd):7.2f}  "
        f"{rt_proxy(r28,mean,sd):7.2f}"
    )
print(
    f"  CI on 14-d r: Rt in [{rt_proxy(r14lo,15.4,9.3):.2f},"
    f"{rt_proxy(r14hi,15.4,9.3):.2f}] (GI 15.4/9.3)"
)
print(
    f"  CI on 21-d r: Rt in [{rt_proxy(r21lo,15.4,9.3):.2f},"
    f"{rt_proxy(r21hi,15.4,9.3):.2f}] (GI 15.4/9.3)"
)

# --------------------------------------------------------- 7-day rolling means
print("\n7-day rolling mean of adjusted daily incidence (cases / deaths):")
for s in sundays[-8:]:
    if s - timedelta(days=6) < days[0]:
        continue
    print(f"  {s}  {weekly(adj_c,s)/7:6.1f}  {weekly(adj_d,s)/7:6.1f}")
for extra in (anchor,):
    print(f"  {extra}* {weekly(adj_c,extra)/7:6.1f}  {weekly(adj_d,extra)/7:6.1f}")

# --------------------------------------------- simple changepoint scan on log r
print("\nChangepoint scan: piecewise log-linear fit of adjusted daily cases,")
print("last 42 d, one break; report break date minimising residual SS")
end = anchor
win = 42
pts = []
for i in range(win):
    day = end - timedelta(days=i)
    v = adj_c.get(day)
    if v and v > 0:
        pts.append(((day - end).days, math.log(v), day))
pts.sort()
X = np.array([p[0] for p in pts], float)
Y = np.array([p[1] for p in pts], float)


def ss(x, y):
    if len(x) < 3:
        return 1e9, 0.0
    A = np.vstack([np.ones_like(x), x]).T
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ beta
    return float((res**2).sum()), float(beta[1])


tot, slope_all = ss(X, Y)
best = None
for k in range(6, len(X) - 6):
    s1, b1 = ss(X[:k], Y[:k])
    s2, b2 = ss(X[k:], Y[k:])
    if best is None or s1 + s2 < best[0]:
        best = (s1 + s2, pts[k][2], b1, b2)
print(f"  single-slope SS={tot:.3f}  r={slope_all:+.4f}/d")
print(
    f"  best break at {best[1]}: SS={best[0]:.3f}  "
    f"r_before={best[2]:+.4f}/d  r_after={best[3]:+.4f}/d"
)

# ------------------------------------------------------------------- Uganda
print("\n================ UGANDA ================")
ug = []
with open(UG) as f:
    for r in csv.DictReader(f):
        ug.append((d(r["date"]), int(r["new_confirmed_cases"]), int(r["cumulative_confirmed_cases"])))
ug.sort()
print("series:", ug[0][0], "->", ug[-1][0], f"({len(ug)} rows)")
print("anchor:", ug[-1])
last_pos = max(x for x, n, c in ug if n > 0)
zeros = sum(1 for x, n, c in ug if x > last_pos)
print("last day with a new confirmed case:", last_pos)
print("consecutive reported zero-incidence days in file:", zeros)
print("days from last case to forecast_date 2026-08-04:", (date(2026, 8, 4) - last_pos).days)

# 0-event Jeffreys / rule-of-three hazard for a new detected case per week
weeks_quiet = (ug[-1][0] - last_pos).days / 7
# Jeffreys posterior mean for a Poisson rate with 0 events in T: 0.5/T
lam = 0.5 / weeks_quiet
print(f"quiescent span in anchor file: {weeks_quiet:.2f} weeks")
print(f"Jeffreys posterior mean weekly rate of >=1 detected case: {lam:.3f}")
print(f"  P(>=1 in a week) = {1-math.exp(-lam):.3f}")
print(f"rule-of-three 95%% upper bound on weekly rate: {3/weeks_quiet:.3f}")

# ------------------------------------------------------------------ horizons
print("\n================ HORIZONS ================")
fdate = date(2026, 8, 4)
hz = []
x = fdate
while x.weekday() != 6:
    x += timedelta(days=1)
for k in range(4):
    hz.append(x + timedelta(days=7 * k))
for i, hd in enumerate(hz, 1):
    print(
        f"  +{i}  {hd} ({hd.strftime('%A')})  "
        f"DRC lead {(hd-anchor).days} d   Uganda lead {(hd-ug[-1][0]).days} d"
    )
