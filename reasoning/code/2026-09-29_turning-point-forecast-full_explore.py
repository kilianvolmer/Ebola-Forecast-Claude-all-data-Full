#!/usr/bin/env python3
"""Exploratory read of the DRC BDBV-2026 national series (read-only).

Prints the reported cumulative series, per-day increments between consecutive
reporting dates, ISO-week aggregates of *new* confirmed cases and deaths,
week-over-week ratios, growth rates and doubling times.

Source of all current-outbreak figures:
  data/processed/DRC_numerical_data_daily.csv  (INSP DRC sitreps, in-repo)
"""
import csv
import datetime as dt
import math

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = f"{REPO}/data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 9, 29)  # information cutoff 2026-09-29T01:00Z

COLS = {
    "cases": "national_cumulative_confirmed_cases",
    "deaths": "national_cumulative_confirmed_deaths",
}


def load(col):
    out = []
    with open(SERIES) as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            if d > CUTOFF:
                continue
            v = r[col].strip()
            if v:
                out.append((d, int(v)))
    return out


def interpolate_daily(series):
    """Linear interpolation of the cumulative series onto every calendar day,
    then first differences -> daily new counts. Gaps in reporting are spread
    evenly, which is the standard way to read these sitrep series."""
    daily = {}
    for i in range(1, len(series)):
        d0, v0 = series[i - 1]
        d1, v1 = series[i]
        gap = (d1 - d0).days
        inc = (v1 - v0) / gap
        for k in range(1, gap + 1):
            daily[d0 + dt.timedelta(days=k)] = inc
    return daily


def iso_weeks(daily):
    """Aggregate interpolated daily new counts into Mon-Sun weeks."""
    wk = {}
    for d, v in daily.items():
        monday = d - dt.timedelta(days=d.weekday())
        wk.setdefault(monday, 0.0)
        wk[monday] += v
    return dict(sorted(wk.items()))


for metric, col in COLS.items():
    s = load(col)
    print("=" * 78)
    print(f"{metric}: n_reports={len(s)}  first={s[0]}  last={s[-1]}")
    print("-" * 78)
    print("last 20 reporting dates: date cum delta gapdays per_day")
    for i in range(max(1, len(s) - 20), len(s)):
        d0, v0 = s[i - 1]
        d1, v1 = s[i]
        gap = (d1 - d0).days
        print(f"  {d1} {v1:6d} {v1 - v0:5d} {gap:2d} {(v1 - v0) / gap:8.2f}")

    daily = interpolate_daily(s)
    wk = iso_weeks(daily)
    print("-" * 78)
    print("Mon-start weekly NEW (interpolated): week_start  new  wow_ratio  r/day  Td")
    keys = list(wk)
    for i, k in enumerate(keys):
        if k < dt.date(2026, 6, 15):
            continue
        prev = wk[keys[i - 1]] if i else float("nan")
        ratio = wk[k] / prev if i and prev else float("nan")
        r = math.log(ratio) / 7 if ratio == ratio and ratio > 0 else float("nan")
        td = math.log(2) / r if r == r and r != 0 else float("nan")
        complete = (k + dt.timedelta(days=6)) <= s[-1][0]
        print(
            f"  {k} {wk[k]:8.1f} {ratio:8.3f} {r:+8.4f} {td:8.1f}"
            f"{'' if complete else '   <partial>'}"
        )

    # trailing-window growth rates on the interpolated daily curve
    print("-" * 78)
    days = sorted(daily)
    for w in (7, 10, 14, 21, 28):
        last = days[-w:]
        prev = days[-2 * w:-w]
        a = sum(daily[d] for d in last)
        b = sum(daily[d] for d in prev)
        ratio = a / b if b else float("nan")
        r = math.log(ratio) / w
        print(
            f"  last {w:2d}d new={a:8.1f}  prior {w:2d}d new={b:8.1f}  "
            f"ratio={ratio:6.3f}  r={r:+.5f}/d  Td={math.log(2) / r if r else float('nan'):7.1f}d"
        )
