#!/usr/bin/env python3
"""Implied late case / death counts for the week-36 cohort (context only).

The forecast itself is a set of FRACTIONS. This script turns them into counts so
the note can say what they mean operationally. It needs one extra ingredient the
forecast does not: an estimate of the week-36 seven-day reported flow, obtained
by scaling up the six observed report-days with the Sunday factor measured on
the three preceding complete weeks.
"""
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAILY = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
CSVP = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-09-08_full.csv")
UNDER = os.path.join(ROOT, "forecasts", "underreporting", "2026-09-08_full.csv")

d = {r["date"]: r for r in csv.DictReader(open(DAILY))}
C = lambda x: int(d[x]["national_cumulative_confirmed_cases"])
D = lambda x: int(d[x]["national_cumulative_confirmed_deaths"])

weeks = {33: ("2026-08-09", "2026-08-16"), 34: ("2026-08-16", "2026-08-23"),
         35: ("2026-08-23", "2026-08-30")}
sun_ratio_c, sun_ratio_d = [], []
for w, (a, b) in weeks.items():
    prev_sun = {33: "2026-08-15", 34: "2026-08-22", 35: "2026-08-29"}[w]
    wk_c, wk_d = C(b) - C(a), D(b) - D(a)
    sun_c, sun_d = C(b) - C(prev_sun), D(b) - D(prev_sun)
    sun_ratio_c.append(sun_c / (wk_c / 7))
    sun_ratio_d.append(sun_d / (wk_d / 7))
    print(f"week {w}: cases {wk_c} (Sun {sun_c}, ratio {sun_ratio_c[-1]:.2f}), "
          f"deaths {wk_d} (Sun {sun_d}, ratio {sun_ratio_d[-1]:.2f})")

rc = sum(sun_ratio_c) / 3
rd = sum(sun_ratio_d) / 3
obs_c = C("2026-09-05") - C("2026-08-30")   # 504 over 6 days
obs_d = D("2026-09-05") - D("2026-08-30")   # 225 over 6 days
sun_c = rc * obs_c / 6
sun_d = rd * obs_d / 6
wk36_c = obs_c + sun_c
wk36_d = obs_d + sun_d
print(f"\nweek-36 Sunday factor: cases {rc:.2f}, deaths {rd:.2f}")
print(f"week-36 7-day-equivalent reported flow: cases {wk36_c:.0f}, deaths {wk36_d:.0f}")

alpha = {}
for r in csv.DictReader(open(UNDER)):
    if r["quantity"] == "reporting_rate" and r["country"] == "DRC":
        alpha[r["metric"]] = float(r["median"])

vals = {}
for r in csv.DictReader(open(CSVP)):
    if r["country"] != "DRC":
        continue
    vals[(r["metric"], r["quantity"], r["horizon"])] = float(r["median"])

for metric, flow in (("cases", wk36_c), ("deaths", wk36_d)):
    N = flow / alpha[metric]          # steady-state: weekly eventual total = weekly flow
    print(f"\n--- DRC {metric}: alpha={alpha[metric]}, implied TRUE week-36 cohort N ~ {N:.0f}")
    u = vals[(metric, "unreported_this_week", "0")]
    print(f"  on-time reported            {(1-u)*N:6.0f}  ({1-u:.3f})")
    tot = 0.0
    for k in (1, 2, 3, 4):
        f = vals[(metric, "late_report_fraction", f"+{k}")]
        tot += f
        print(f"  late reports at +{k}          {f*N:6.0f}  ({f:.3f})")
    s4 = vals[(metric, "still_unreported_fraction", "+4")]
    print(f"  recoverable within 4 weeks  {tot*N:6.0f}  ({tot:.3f})")
    print(f"  still missing at +4         {s4*N:6.0f}  ({s4:.3f})")
    perm = 1 - alpha[metric]
    print(f"    of which never captured   {perm*N:6.0f}  ({perm:.3f}, permanent undercount)")
    print(f"    arriving only after +4    {(s4-perm)*N:6.0f}  ({s4-perm:.3f})")
