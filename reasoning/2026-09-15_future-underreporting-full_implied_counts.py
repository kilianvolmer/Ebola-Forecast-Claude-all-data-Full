#!/usr/bin/env python3
"""Implied late case / death counts for the week-37 cohort (context only).

The forecast itself is in FRACTIONS and does not depend on anything here.  To
turn fractions into counts two extra ingredients are needed, and both are stated
explicitly because both are assumptions rather than measurements:

  (a) a seven-day equivalent of the week-37 REPORTED flow, obtained by adding
      back the missing Sunday (2026-09-13) with the mean Sunday share of a week
      measured on weeks 33-36 of the same in-repo series; and
  (b) a steady-state step: a week's EVENTUAL reported total equals its reported
      flow (true for a stationary epidemic; with the flow now flat this is a
      milder assumption than in the two previous vintages).

True cohort = reported flow / alpha, with alpha the separately estimated
permanent ascertainment imported from forecasts/underreporting/2026-09-08_full.csv.

Run:  python3 reasoning/2026-09-15_future-underreporting-full_implied_counts.py
"""

import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "reasoning")
DAILY = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
FUT = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-09-15_full.csv")
UND = os.path.join(ROOT, "forecasts", "underreporting", "2026-09-08_full.csv")

d = {r["date"]: r for r in csv.DictReader(open(DAILY))}


def cum(day, metric):
    col = ("national_cumulative_confirmed_cases" if metric == "cases"
           else "national_cumulative_confirmed_deaths")
    return int(d[day][col])


# ---- (a) Sunday share of a week, weeks 33-36, and the week-37 7-day equivalent
WEEKS = [("wk33", "2026-08-09", "2026-08-15", "2026-08-16"),
         ("wk34", "2026-08-16", "2026-08-22", "2026-08-23"),
         ("wk35", "2026-08-23", "2026-08-29", "2026-08-30"),
         ("wk36", "2026-08-30", "2026-09-05", "2026-09-06")]

share = {}
for metric in ("cases", "deaths"):
    vals = []
    for _, start, sat, sun in WEEKS:
        week = cum(sun, metric) - cum(start, metric)
        sunday = cum(sun, metric) - cum(sat, metric)
        vals.append(sunday / week)
    share[metric] = sum(vals) / len(vals)
    print(f"Sunday share of a week, {metric}: "
          + ", ".join(f"{w[0]} {v:.4f}" for w, v in zip(WEEKS, vals))
          + f"  -> mean {share[metric]:.5f}")

six = {m: cum("2026-09-12", m) - cum("2026-09-06", m) for m in ("cases", "deaths")}
seven = {m: six[m] / (1.0 - share[m]) for m in ("cases", "deaths")}
print(f"\nweek 37 observed 6-day flow: {six['cases']} cases / {six['deaths']} deaths")
print(f"week 37 7-day equivalent:    {seven['cases']:.1f} cases / {seven['deaths']:.1f} deaths")

# ex-post test of the 2026-09-08 vintage's own truncation adjustment
wk36 = {m: cum("2026-09-06", m) - cum("2026-08-30", m) for m in ("cases", "deaths")}
print(f"\nex-post: the 2026-09-08 note predicted week 36 = 574 cases / 261 deaths; "
      f"actual {wk36['cases']} / {wk36['deaths']} "
      f"({100*(574/wk36['cases']-1):+.1f}% / {100*(261/wk36['deaths']-1):+.1f}%)")

# ---- alpha and the published fractions --------------------------------------
alpha = {}
perm = {}
for r in csv.DictReader(open(UND)):
    if r["country"] != "DRC":
        continue
    if r["quantity"] == "reporting_rate":
        alpha[r["metric"]] = float(r["median"])
    if r["quantity"] == "underreporting_rate":
        perm[r["metric"]] = float(r["median"])

fut = {}
for r in csv.DictReader(open(FUT)):
    if r["country"] != "DRC":
        continue
    fut[(r["metric"], r["quantity"], r["horizon"])] = float(r["median"])

print("\nImplied counts for the DRC week-37 cohort (context only):")
out = {}
for metric in ("cases", "deaths"):
    true = seven[metric] / alpha[metric]
    u0 = fut[(metric, "unreported_this_week", "0")]
    late = [fut[(metric, "late_report_fraction", f"+{k}")] for k in (1, 2, 3, 4)]
    s4 = fut[(metric, "still_unreported_fraction", "+4")]
    on_time = true * (1.0 - u0)
    late_n = [true * x for x in late]
    still_n = true * s4
    perm_n = true * perm[metric]
    after_n = true * (s4 - perm[metric])
    out[metric] = dict(true=true, on_time=on_time, late=late_n, recoverable=sum(late_n),
                       still_at_4=still_n, permanent=perm_n, after_plus4=after_n)
    print(f"  {metric:6s} true cohort ~{true:7.0f} | on time {on_time:5.0f} | "
          f"late +1..+4 {' '.join(f'{x:5.0f}' for x in late_n)} | "
          f"recoverable {sum(late_n):5.0f} | still missing at +4 {still_n:5.0f} "
          f"(permanent {perm_n:.0f} + {after_n:.0f} arriving after +4)")

print(f"\n  Of the {six['cases']} confirmed cases printed in week 37's six reports, only "
      f"~{out['cases']['on_time']:.0f} belong to week-37 onsets; ~{out['cases']['recoverable']:.0f} "
      f"more week-37 cases should surface over the following four weeks.")

json.dump({"sunday_share": share, "six_day": six, "seven_day": seven,
           "alpha": alpha, "permanent": perm,
           "implied": {k: {kk: (list(vv) if isinstance(vv, list) else round(vv, 1))
                           for kk, vv in v.items()} for k, v in out.items()}},
          open(os.path.join(HERE, "2026-09-15_future-underreporting-full_implied_counts.json"), "w"),
          indent=1, default=lambda o: round(float(o), 1))
