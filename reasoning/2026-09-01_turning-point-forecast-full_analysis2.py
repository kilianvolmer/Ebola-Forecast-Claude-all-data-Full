#!/usr/bin/env python3
"""
Supplementary diagnostics for the 2026-09-01 turning-point round.
  (a) day-of-week-adjusted daily series, and the change-point scan re-run on it
  (b) growth rate r from the CUMULATIVE series over n days
  (c) a renewal-equation (Cori-style) Rt on the DOW-adjusted daily series
  (d) rolling 7-day totals, to see the shape inside the last fortnight
Sources of the series and of the method citations: see
reasoning/2026-09-01_turning-point-forecast-full_analysis.py
Cori A et al. Am J Epidemiol 2013;178:1505-12 (doi 10.1093/aje/kwt133) -- renewal Rt.
"""
import math
from datetime import date, timedelta

import numpy as np

import importlib.util, sys
spec = importlib.util.spec_from_file_location(
    "a1", "/home/user/Ebola-Forecast-Claude-all-data-Full/reasoning/"
          "2026-09-01_turning-point-forecast-full_analysis.py")
a1 = importlib.util.module_from_spec(spec)
_stdout = sys.stdout
sys.stdout = open("/dev/null", "w")
spec.loader.exec_module(a1)
sys.stdout = _stdout

inc_c, inc_d = a1.inc_cA, a1.inc_dA
cum = a1.cum
ANCHOR = a1.ANCHOR
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def dow_factors(inc, lo, hi):
    acc = {i: [] for i in range(7)}
    d = lo
    while d <= hi:
        win = [inc.get(d + timedelta(days=k)) for k in range(-3, 4)]
        if all(v is not None and v > 0 for v in win) and inc.get(d):
            acc[d.weekday()].append(inc[d] / float(np.mean(win)))
        d += timedelta(days=1)
    f = {i: float(np.mean(acc[i])) for i in range(7)}
    m = float(np.mean(list(f.values())))
    return {i: f[i] / m for i in range(7)}


fc = dow_factors(inc_c, date(2026, 7, 13), date(2026, 8, 27))
fd = dow_factors(inc_d, date(2026, 7, 13), date(2026, 8, 27))
adj_c = {d: v / fc[d.weekday()] for d, v in inc_c.items()}
adj_d = {d: v / fd[d.weekday()] for d, v in inc_d.items()}

print("=" * 78)
print("(a) DOW-ADJUSTED daily confirmed cases / deaths, 16-30 August")
d = date(2026, 8, 16)
while d <= ANCHOR:
    print(f"  {d} {names[d.weekday()]}  raw {inc_c[d]:6.1f}/{inc_d[d]:5.1f}"
          f"   adj {adj_c[d]:6.1f}/{adj_d[d]:5.1f}")
    d += timedelta(days=1)

print()
print("CHANGE-POINT SCAN on the DOW-adjusted series (min segment 7 days)")
print("  metric  win   single r    best break     r before    r after    F(2,n-4)")
for label, inc in (("cases", adj_c), ("deaths", adj_d)):
    for w in (21, 28, 35, 42, 49):
        b1, brk, ba, bb, F, n = a1.changepoint(inc, ANCHOR, w, min_seg=7)
        print(f"  {label:7s} {w:3d}  {b1:+.4f}   {brk}   {ba:+.4f}   {bb:+.4f}    {F:6.2f}")

print()
print("GROWTH RATE on the DOW-adjusted series")
print("  metric  win      r/day         95% CI          Rt(15.4/9.3)")
for label, inc in (("cases", adj_c), ("deaths", adj_d)):
    for w in (14, 21, 28, 35):
        b, lo, hi, n = a1.loglin(inc, ANCHOR, w)
        print(f"  {label:7s} {w:3d}  {b:+.4f}  [{lo:+.4f},{hi:+.4f}]   "
              f"{a1.r_to_R(b,15.4,9.3):.2f} [{a1.r_to_R(lo,15.4,9.3):.2f},"
              f"{a1.r_to_R(hi,15.4,9.3):.2f}]")

print()
print("=" * 78)
print("(b) r FROM THE CUMULATIVE SERIES over n days ending", ANCHOR)
print("     r = ln(C(t)/C(t-n)) / n  is contaminated by history; the incidence-")
print("     equivalent used here is r = ln(I_last_n / I_prev_n)/n on n-day blocks.")
for label, inc in (("cases", inc_c), ("deaths", inc_d)):
    for n in (7, 14, 21):
        last = sum(inc[ANCHOR - timedelta(days=i)] for i in range(n))
        prev = sum(inc[ANCHOR - timedelta(days=n + i)] for i in range(n))
        r = math.log(last / prev) / n
        print(f"  {label:7s} n={n:2d}: {last:7.1f} vs {prev:7.1f}  ratio {last/prev:.3f}"
              f"   r {r:+.4f}/day   Rt {a1.r_to_R(r,15.4,9.3):.2f}"
              f"   {'halving' if r<0 else 'doubling'} {abs(math.log(2)/r):5.1f} d")
    c1 = cum[ANCHOR][0] if label == "cases" else cum[ANCHOR][1]
    print(f"  {label:7s} cumulative at anchor: {c1}")

print()
print("=" * 78)
print("(c) RENEWAL (Cori 2013) Rt on the DOW-adjusted series, gamma GI 15.4/9.3,")
print("    7-day sliding windows, discretised generation interval")
mu, sd = 15.4, 9.3
k = (mu / sd) ** 2
theta = sd ** 2 / mu
from math import lgamma


def gamma_cdf(x, kk, th):
    if x <= 0:
        return 0.0
    # regularised lower incomplete gamma by series/continued fraction
    a, xx = kk, x / th
    if xx < a + 1:
        s, term = 1.0 / a, 1.0 / a
        for i in range(1, 500):
            term *= xx / (a + i)
            s += term
            if abs(term) < abs(s) * 1e-12:
                break
        return s * math.exp(-xx + a * math.log(xx) - lgamma(a))
    b, c, dd, hh = xx + 1 - a, 1e300, 0.0, 0.0
    dd = 1.0 / b
    hh = dd
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2
        dd = an * dd + b
        if abs(dd) < 1e-300:
            dd = 1e-300
        c = b + an / c
        if abs(c) < 1e-300:
            c = 1e-300
        dd = 1.0 / dd
        de = dd * c
        hh *= de
        if abs(de - 1) < 1e-12:
            break
    return 1.0 - math.exp(-xx + a * math.log(xx) - lgamma(a)) * hh


w = []
for s in range(1, 41):
    w.append(gamma_cdf(s, k, theta) - gamma_cdf(s - 1, k, theta))
w = np.asarray(w) / sum(w)

days = sorted(adj_c)
for label, inc in (("cases", adj_c), ("deaths", adj_d)):
    print(f"  -- {label} --")
    for end in [date(2026, 8, 2), date(2026, 8, 9), date(2026, 8, 16),
                date(2026, 8, 23), date(2026, 8, 30)]:
        num = den = 0.0
        for i in range(7):
            t = end - timedelta(days=i)
            lam = 0.0
            for s in range(1, 41):
                v = inc.get(t - timedelta(days=s))
                if v:
                    lam += w[s - 1] * v
            if lam > 0:
                num += inc.get(t, 0.0)
                den += lam
        print(f"     week ending {end}: Rt = {num/den:.3f}")

print()
print("=" * 78)
print("(d) ROLLING 7-DAY TOTALS (cases / deaths), 16-30 August")
d = date(2026, 8, 16)
while d <= ANCHOR:
    tc = sum(inc_c[d - timedelta(days=i)] for i in range(7))
    td = sum(inc_d[d - timedelta(days=i)] for i in range(7))
    print(f"  7 days ending {d}: cases {tc:6.1f}   deaths {td:6.1f}")
    d += timedelta(days=1)

print()
print("PEAK-TO-DATE and drawdown")
best_c = max(sum(inc_c[dd - timedelta(days=i)] for i in range(7))
             for dd in [date(2026, 8, 1) + timedelta(days=j) for j in range(30)])
best_d = max(sum(inc_d[dd - timedelta(days=i)] for i in range(7))
             for dd in [date(2026, 8, 1) + timedelta(days=j) for j in range(30)])
now_c = sum(inc_c[ANCHOR - timedelta(days=i)] for i in range(7))
now_d = sum(inc_d[ANCHOR - timedelta(days=i)] for i in range(7))
print(f"  cases : max rolling-7 {best_c:.1f}  now {now_c:.1f}  drawdown {100*(1-now_c/best_c):.1f}%")
print(f"  deaths: max rolling-7 {best_d:.1f}  now {now_d:.1f}  drawdown {100*(1-now_d/best_d):.1f}%")

print()
print("=" * 78)
print("(e) PROVINCIAL SPLIT of daily confirmations (spread_summary.json, N-o 094..108)")
PROV = {  # date: (Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele)
    "2026-08-16": (63, 11, 1, 1, 0), "2026-08-17": (52, 26, 6, 0, 0),
    "2026-08-18": (82, 12, 8, 0, 1), "2026-08-19": (56, 18, 7, 0, 0),
    "2026-08-20": (63, 17, 5, 0, 0), "2026-08-21": (62, 18, 3, 0, 0),
    "2026-08-22": (35, 16, 4, 0, 0), "2026-08-23": (48, 14, 8, 0, 0),
    "2026-08-24": (61, 7, 3, 0, 1), "2026-08-25": (34, 18, 5, 0, 0),
    "2026-08-26": (52, 22, 5, 2, 0), "2026-08-27": (43, 13, 11, 2, 0),
    "2026-08-28": (66, 12, 4, 0, 0), "2026-08-29": (61, 28, 7, 0, 0),
    "2026-08-30": (44, 8, 6, 0, 1),
}
labels = ["Ituri", "NKivu", "HUele", "Tshopo", "BUele"]
for lo, hi in (("2026-08-17", "2026-08-23"), ("2026-08-24", "2026-08-30")):
    tot = [0] * 5
    for kk, v in PROV.items():
        if lo <= kk <= hi:
            for j in range(5):
                tot[j] += v[j]
    print(f"  {lo}..{hi}: " + "  ".join(f"{labels[j]} {tot[j]:4d}" for j in range(5))
          + f"   total {sum(tot)}")
