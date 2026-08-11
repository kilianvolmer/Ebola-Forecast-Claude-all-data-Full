#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-08-11_full.csv.

Verifies, on the ROUNDED values actually written to disk:
  * header matches the required schema exactly
  * 18 rows per country (1 unreported_this_week + 4 late + 4 still, x2 metrics)
  * every fraction in [0, 1] and no 0.000/1.000 extremes
  * ordering lo90 <= lo50 <= median <= hi50 <= hi90
  * unreported_this_week ~= sum(late_+k) + still_+4
  * still_+k = unreported_this_week - sum_{j<=k} late_+j
  * still_unreported non-increasing in k
  * horizons / week-endings / anchors as framed
Also reprints the weekly reported increments the estimate is anchored on.
"""

import csv
import os
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting",
                        "2026-08-11_full.csv")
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
    check(fd == "2026-08-11", f"forecast_date {fd}")
    check(cwe == "2026-08-09", f"current_week_ending {cwe}")
    check(anchor == ("2026-08-08" if country == "DRC" else "2026-07-28"),
          f"anchor {anchor} for {country}")
    check(metric in ("cases", "deaths"), f"metric {metric}")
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
        want = (date(2026, 8, 9) + timedelta(days=7 * k)).isoformat()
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
# weekly reported increments the estimate is anchored on (ISO weeks, DRC)
# ---------------------------------------------------------------------------
print("-" * 72)
series = {}
with open(os.path.join(REPO, "data", "processed",
                       "DRC_numerical_data_daily.csv")) as fh:
    for row in csv.DictReader(fh):
        d = row["date"]
        c, k = row["national_cumulative_confirmed_cases"], \
            row["national_cumulative_confirmed_deaths"]
        if d == "2026-08-06":        # mis-parsed grid row (5 / 53), see model docstring
            continue
        if c and k:
            series[d] = (int(c), int(k))
# 2026-08-05 / 08-06 recovered from INSP SitReps N deg 083 / 084 via
# data/spread-summaries/spread_summary.json (the CSV lacks usable rows)
series["2026-08-05"] = (4053, 1850)
series["2026-08-06"] = (4120, 1887)

marks = [("wk27", "2026-06-27", "2026-07-05"), ("wk28", "2026-07-05", "2026-07-12"),
         ("wk29", "2026-07-12", "2026-07-19"), ("wk30", "2026-07-19", "2026-07-26"),
         ("wk31", "2026-07-26", "2026-08-02"),
         ("wk32 (5 report-days)", "2026-08-02", "2026-08-08")]
for name, a, b in marks:
    ca, ka = series[a]
    cb, kb = series[b]
    print(f"{name:22s} {a} -> {b}:  +{cb - ca:4d} cases  +{kb - ka:4d} deaths  "
          f"(deaths/cases {(kb - ka) / (cb - ca):.3f})")

print("-" * 72)
if fails:
    print(f"FAILED {len(fails)} check(s):")
    for f in fails:
        print("  -", f)
    raise SystemExit(1)
print("ALL CHECKS PASSED")
