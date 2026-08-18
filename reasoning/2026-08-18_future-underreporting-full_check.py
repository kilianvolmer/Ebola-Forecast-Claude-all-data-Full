#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-08-18_full.csv.

Verifies, on the ROUNDED values actually written to disk:
  * header matches the required schema exactly
  * 18 rows per country (1 unreported_this_week + 4 late + 4 still, x2 metrics)
  * every fraction in [0, 1] and no 0.000/1.000 extremes
  * ordering lo90 <= lo50 <= median <= hi50 <= hi90
  * unreported_this_week ~= sum(late_+k) + still_+4
  * still_+k = unreported_this_week - sum_{j<=k} late_+j
  * still_unreported non-increasing in k
  * horizons / week-endings / anchors as framed

Then re-derives, from the in-repo files, the arithmetic the estimate rests on:
  * the ISO-weekly reported increments (cases / deaths) of the DRC series
  * the batch-reporting share q implied by WHO's week-30 measurement and by the
    22 July INSP harmonisation dump, divided by the current weekly volumes
  * the week-33 within-week daily flow and the treatment-centre share of deaths
and asserts that every current-week SitRep figure used is present verbatim in
data/spread-summaries/spread_summary.json.
"""

import csv
import json
import os
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting",
                        "2026-08-18_full.csv")
HEADER = ["forecast_date", "anchor_date", "current_week_ending", "country",
          "metric", "quantity", "horizon", "horizon_week_ending",
          "median", "lo50", "hi50", "lo90", "hi90"]
TOL = 0.0015 * 4          # rounding slack (3 dp, up to 5 rounded terms)

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


with open(CSV_PATH) as fh:
    rdr = csv.reader(fh)
    header = next(rdr)
    rows = [r for r in rdr]

check(header == HEADER, f"header mismatch: {header}")
check(len(rows) == 36, f"expected 36 data rows, got {len(rows)}")

by = {}
for r in rows:
    (fd, anchor, cwe, country, metric, quantity, horizon, hwe,
     med, lo50, hi50, lo90, hi90) = r
    v = [float(x) for x in (med, lo50, hi50, lo90, hi90)]
    check(fd == "2026-08-18", f"forecast_date {fd}")
    check(cwe == "2026-08-16", f"current_week_ending {cwe}")
    check(anchor == ("2026-08-15" if country == "DRC" else "2026-07-28"),
          f"anchor {anchor} for {country}")
    check(metric in ("cases", "deaths"), f"metric {metric}")
    check(quantity in ("unreported_this_week", "late_report_fraction",
                       "still_unreported_fraction"), f"quantity {quantity}")
    check(all(0.0 <= x <= 1.0 for x in v), f"out of [0,1]: {r}")
    check(all(0.0 < x < 1.0 for x in v), f"degenerate 0/1 value: {r}")
    m, l50, h50, l90, h90 = v
    check(l90 <= l50 <= m <= h50 <= h90, f"ordering violated: {r}")
    if quantity == "unreported_this_week":
        check(horizon == "0", f"horizon for unreported_this_week: {horizon}")
        check(hwe == cwe, f"horizon_week_ending for horizon 0: {hwe}")
    else:
        k = int(horizon)
        check(horizon in ("+1", "+2", "+3", "+4"), f"horizon {horizon}")
        want = (date(2026, 8, 16) + timedelta(days=7 * k)).isoformat()
        check(hwe == want, f"horizon_week_ending {hwe} != {want}")
    by[(country, metric, quantity, horizon)] = v

for country in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r[3] == country)
    check(n == 18, f"{country}: expected 18 rows, got {n}")
    for metric in ("cases", "deaths"):
        u = by[(country, metric, "unreported_this_week", "0")][0]
        late = [by[(country, metric, "late_report_fraction", f"+{k}")][0]
                for k in range(1, 5)]
        still = [by[(country, metric, "still_unreported_fraction", f"+{k}")][0]
                 for k in range(1, 5)]
        check(abs(u - (sum(late) + still[3])) <= TOL,
              f"{country}/{metric}: u={u:.3f} vs sum(late)+still4="
              f"{sum(late) + still[3]:.3f}")
        for k in range(4):
            want = u - sum(late[:k + 1])
            check(abs(still[k] - want) <= TOL,
                  f"{country}/{metric}: still_+{k+1}={still[k]:.3f} != "
                  f"{want:.3f}")
        check(all(still[i] >= still[i + 1] - 1e-9 for i in range(3)),
              f"{country}/{metric}: still_unreported not non-increasing {still}")
        print(f"{country:7s} {metric:6s} unreported={u:.3f}  "
              f"late={['%.3f' % x for x in late]}  "
              f"sum(late)={sum(late):.3f}  still_+4={still[3]:.3f}")

# ---------------------------------------------------------------------------
# the DRC daily series, with the three documented defects repaired
# ---------------------------------------------------------------------------
print("-" * 72)
series = {}
raw = {}
with open(os.path.join(REPO, "data", "processed",
                       "DRC_numerical_data_daily.csv")) as fh:
    for row in csv.DictReader(fh):
        d = row["date"]
        c = row["national_cumulative_confirmed_cases"]
        k = row["national_cumulative_confirmed_deaths"]
        if c and k:
            raw[d] = (int(c), int(k))
        if d == "2026-08-06":
            continue           # mis-parsed grid row (5 / 53 / 3 / 4 / 2)
        if d in ("2026-08-12", "2026-08-13", "2026-08-14"):
            continue           # death column mis-mapped (634 / 749 / 777)
        if d == "2026-08-08":
            continue           # carries SitRep N deg 085, reporting day 08-07
        if c and k:
            series[d] = (int(c), int(k))

# The three documented defects of the current vintage, asserted rather than
# assumed: the 08-06 row is not a cumulative grid at all; the 08-12/13/14 rows
# put the confirmed deaths in the recovered-cases column; and the row dated
# 08-08 carries SitRep N deg 085, whose reporting day is 07 August (SitRep
# N deg 086, the true 08 August report, has no row at all).
check(raw["2026-08-06"] == (5, 53), f"08-06 defect changed: {raw['2026-08-06']}")
check(raw["2026-08-12"][1] == 634 and raw["2026-08-13"][1] == 749
      and raw["2026-08-14"][1] == 777, "08-12/13/14 death-column defect changed")
check(raw["2026-08-08"] == (4209, 1916),
      f"08-08 row no longer equals SitRep N085 (day 07 Aug): {raw['2026-08-08']}")

# Values recovered from data/spread-summaries/spread_summary.json (INSP SitReps,
# quoted verbatim there).  The CSV row dated 2026-08-08 in fact carries SitRep
# N deg 085, whose reporting day is 2026-08-07; from 2026-08-09 onward the CSV
# dates match the SitRep reporting days one-for-one.
SITREP = {
    "2026-08-05": (4053, 1850, "4,053 cumulative confirmed cases and 1,850"),
    "2026-08-06": (4120, 1887, "4,120 cumulative confirmed cases and 1,887"),
    "2026-08-07": (4209, 1916, "4,209 cumulative confirmed cases and 1,916"),
    "2026-08-08": (4294, 1960, "4,294 confirmed cases and 1,960"),
    "2026-08-09": (4381, 2011, "4,381 confirmed cases and 2,011"),
    "2026-08-10": (4449, 2061, "4,449 confirmed cases and 2,061"),
    "2026-08-11": (4566, 2128, "4,566 confirmed cases and 2,128"),
    "2026-08-12": (4665, 2184, "4,665 confirmed cases and 2,184"),
    "2026-08-13": (4727, 2214, "4,727 confirmed cases and 2,214"),
    "2026-08-14": (4843, 2272, "4,843 confirmed cases and 2,272"),
    "2026-08-15": (4945, 2325, "4 945 cumulative confirmed cases and 2 325"),
}
blob = json.dumps(json.load(open(os.path.join(
    REPO, "data", "spread-summaries", "spread_summary.json"))))
for d, (c, k, quote) in SITREP.items():
    check(quote in blob, f"SitRep quote for {d} not found in spread_summary.json")
    if d in series:
        check(series[d] == (c, k),
              f"{d}: CSV {series[d]} != SitRep {(c, k)}")
    series[d] = (c, k)

marks = [("wk28", "2026-07-05", "2026-07-12"),
         ("wk29", "2026-07-12", "2026-07-19"),
         ("wk30", "2026-07-19", "2026-07-26"),
         ("wk31", "2026-07-26", "2026-08-02"),
         ("wk32", "2026-08-02", "2026-08-09"),
         ("wk33 (6 of 7 report-days)", "2026-08-09", "2026-08-15")]
inc = {}
for name, a, b in marks:
    ca, ka = series[a]
    cb, kb = series[b]
    inc[name.split()[0]] = (cb - ca, kb - ka)
    print(f"{name:26s} {a} -> {b}:  +{cb - ca:4d} cases  +{kb - ka:4d} deaths  "
          f"(deaths/cases {(kb - ka) / (cb - ca):.3f})")

# ---------------------------------------------------------------------------
# week-33 daily flow and the treatment-centre share of confirmed deaths
# ---------------------------------------------------------------------------
print("-" * 72)
days = ["2026-08-09", "2026-08-10", "2026-08-11", "2026-08-12", "2026-08-13",
        "2026-08-14", "2026-08-15"]
dc = [series[days[i + 1]][0] - series[days[i]][0] for i in range(6)]
dk = [series[days[i + 1]][1] - series[days[i]][1] for i in range(6)]
print("week 33 daily new cases  (10-15 Aug):", dc, "sum", sum(dc),
      f"= {sum(dc)/6:.1f}/day")
print("week 33 daily new deaths (10-15 Aug):", dk, "sum", sum(dk),
      f"= {sum(dk)/6:.1f}/day")
c32, k32 = inc["wk32"]
print(f"week 32 = {c32}/7 = {c32/7:.1f} cases/day, {k32}/7 = {k32/7:.1f} "
      f"deaths/day  ->  week-on-week x{(sum(dc)/6)/(c32/7):.3f} cases, "
      f"x{(sum(dk)/6)/(k32/7):.3f} deaths")

# INSP SitReps N deg 090 / 091 / 092 (spread_summary.json): community vs
# treatment-centre split of the confirmed deaths announced each day.
CTE = [("12 Aug", 25, 53), ("13 Aug", 16, 30), ("14 Aug", 20, 58)]
tot_c = sum(x[1] for x in CTE)
tot_n = sum(x[2] for x in CTE)
print("treatment-centre share of announced confirmed deaths, week 33: "
      + ", ".join(f"{d} {c}/{n} = {c/n:.1%}" for d, c, n in CTE)
      + f"  -> pooled {tot_c}/{tot_n} = {tot_c/tot_n:.1%}")
print("  (week 32 for comparison: 14/44 = 31.8%, 15/52 = 28.8%, 16/49 = 32.7%, "
      "8/29 = 27.6%)")

# ---------------------------------------------------------------------------
# batch / harmonisation share q, on current volumes
# ---------------------------------------------------------------------------
print("-" * 72)
w4c = sum(inc[w][0] for w in ("wk29", "wk30", "wk31", "wk32"))
w5c = w4c + inc["wk28"][0]
w4k = sum(inc[w][1] for w in ("wk29", "wk30", "wk31", "wk32"))
w5k = w4k + inc["wk28"][1]
print(f"accumulated reports: 4wk (wk29-32) {w4c} cases / {w4k} deaths; "
      f"5wk (wk28-32) {w5c} cases / {w5k} deaths")
print(f"  q_cases  from WHO wk30 batch 272 : {272/w4c:.3f} (4wk) / "
      f"{272/w5c:.3f} (5wk);  from the 22-Jul dump 369 : {369/w4c:.3f} / "
      f"{369/w5c:.3f}   -> model prior 0.125")
print(f"  q_deaths from WHO wk30 batch 174 : {174/w4k:.3f} (4wk) / "
      f"{174/w5k:.3f} (5wk);  from the 22-Jul dump 236 : {236/w4k:.3f} / "
      f"{236/w5k:.3f}   -> model prior 0.150")
print(f"  WHO wk30 batch shares as published: 272/839 = {272/839:.3f} of cases, "
      f"174/470 = {174/470:.3f} of deaths")

print("-" * 72)
if fails:
    print(f"FAILED {len(fails)} check(s):")
    for f in fails:
        print("  -", f)
    raise SystemExit(1)
print("ALL CHECKS PASSED")
