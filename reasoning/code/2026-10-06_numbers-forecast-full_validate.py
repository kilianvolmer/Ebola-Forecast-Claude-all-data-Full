#!/usr/bin/env python3
"""
2026-10-06 DRC numbers forecast -- STAGE 3: independent validation of the written CSV.

Deliberately re-derives everything from the RAW in-repo series rather than from the frame, so a
bug in ..._fit.py cannot pass unnoticed.  Checks:

  1. header matches the required schema exactly, 16 rows, DRC only
  2. anchor_date / anchor values / horizons / days_from_anchor re-derived from the raw CSV
  3. +1 covers the bridging interval (9 days), +2..+4 cover 7 days each
  4. every row is non-negative and ascending across the 19 quantile columns
  5. cumulative >= anchor, non-decreasing across horizons at every quantile level
  6. +1 cumulative == anchor + +1 new at every quantile level
  7. the median path is placed against naive benchmarks (persistence, 14-day, 21-day pace)
  8. interval widths are compared with the realised calibration of this repo's past runs
  9. the previous run (2026-09-29) is scored against what has since been observed

Run:  python3 reasoning/code/2026-10-06_numbers-forecast-full_validate.py
"""
import csv
import datetime as dt
import glob
import math
import os
import statistics

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
CSVOUT = os.path.join(ROOT, "forecasts", "numbers", "2026-10-06_full.csv")

FORECAST_DATE = dt.date(2026, 10, 6)
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date"] + QCOLS

fails, notes = [], []


def check(cond, msg):
    (notes if cond else fails).append(("OK  " if cond else "FAIL") + "  " + msg)


def load():
    C, D = {}, {}
    for r in csv.DictReader(open(SERIES)):
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])
        if d > FORECAST_DATE:
            continue
        if r["national_cumulative_confirmed_cases"]:
            C[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"]:
            D[d] = int(r["national_cumulative_confirmed_deaths"])
    return C, D


def main():
    C, D = load()
    anchor_date = max(set(C) | set(D))
    anchor = {"cases": C[anchor_date], "deaths": D[anchor_date]}

    horizons, d = [], FORECAST_DATE + dt.timedelta(days=1)
    while len(horizons) < 4:
        if d.weekday() == 6:
            horizons.append(d)
        d += dt.timedelta(days=1)

    print(f"re-derived anchor_date {anchor_date} ({anchor_date.strftime('%A')})  "
          f"cases {anchor['cases']}  deaths {anchor['deaths']}")
    print("re-derived horizons:", [(h.isoformat(), (h - anchor_date).days) for h in horizons])

    with open(CSVOUT) as f:
        raw = list(csv.reader(f))
    check(raw[0] == HEADER, "header matches the required schema exactly")
    rows = [dict(zip(HEADER, r)) for r in raw[1:]]
    check(len(rows) == 16, f"16 rows (found {len(rows)})")
    check(all(r["country"] == "DRC" for r in rows), "country is DRC on every row")
    check(all(r["forecast_date"] == "2026-10-06" for r in rows), "forecast_date is 2026-10-06")
    check(all(r["anchor_date"] == anchor_date.isoformat() for r in rows),
          f"anchor_date is the re-derived {anchor_date}")
    check({(r["metric"], r["type"], r["horizon"]) for r in rows} ==
          {(m, t, f"+{i}") for m in ("cases", "deaths") for t in ("new", "cumulative")
           for i in range(1, 5)},
          "all 2 metrics x 2 types x 4 horizons present exactly once")

    idx = {(r["metric"], r["type"], r["horizon"]): r for r in rows}
    expect_days = {f"+{i+1}": (horizons[i] - anchor_date).days for i in range(4)}
    for r in rows:
        h = r["horizon"]
        check(int(r["days_from_anchor"]) == expect_days[h],
              f"{r['metric']}/{r['type']}/{h} days_from_anchor = {expect_days[h]}")
        check(r["horizon_date"] == horizons[int(h[1:]) - 1].isoformat(),
              f"{r['metric']}/{r['type']}/{h} horizon_date correct")

    block_days = [expect_days["+1"]] + [expect_days[f"+{i}"] - expect_days[f"+{i-1}"]
                                        for i in (2, 3, 4)]
    check(block_days == [9, 7, 7, 7],
          f"+1 bridges {block_days[0]} days, +2..+4 cover 7 days each (got {block_days})")

    for r in rows:
        v = [int(r[c]) for c in QCOLS]
        check(all(x >= 0 for x in v), f"{r['metric']}/{r['type']}/{r['horizon']} all >= 0")
        check(all(v[i] <= v[i + 1] for i in range(18)),
              f"{r['metric']}/{r['type']}/{r['horizon']} quantiles ascending lo90..hi90")

    for m in ("cases", "deaths"):
        a = anchor[m]
        prev = None
        for i in range(1, 5):
            v = [int(idx[(m, "cumulative", f"+{i}")][c]) for c in QCOLS]
            check(all(x >= a for x in v), f"{m} cumulative +{i} >= anchor {a}")
            if prev is not None:
                check(all(v[j] >= prev[j] for j in range(19)),
                      f"{m} cumulative non-decreasing +{i-1} -> +{i} at every quantile")
            prev = v
        n1 = [int(idx[(m, "new", "+1")][c]) for c in QCOLS]
        c1 = [int(idx[(m, "cumulative", "+1")][c]) for c in QCOLS]
        check(c1 == [a + x for x in n1], f"{m}: +1 cumulative == anchor + +1 new at every quantile")

    # ---------------------------------------------------- 7. median vs naive benchmarks
    print("\nmedian path against naive benchmarks")
    for m, S in (("cases", C), ("deaths", D)):
        wk7 = S[anchor_date] - S[anchor_date - dt.timedelta(days=7)]
        wk14 = S[anchor_date] - S[anchor_date - dt.timedelta(days=14)]
        wk21 = S[anchor_date] - S[anchor_date - dt.timedelta(days=21)]
        med1 = int(idx[(m, "new", "+1")]["median"])
        bench = {"persistence(7d pace)": wk7 / 7 * 9, "14d pace": wk14 / 14 * 9,
                 "21d pace": wk21 / 21 * 9}
        print(f"  {m:6s} +1 (9 days): median {med1}   " +
              "   ".join(f"{k} {v:.0f} (x{med1/v:.2f})" for k, v in bench.items()))
        lo, hi = int(idx[(m, "new", "+1")]["lo90"]), int(idx[(m, "new", "+1")]["hi90"])
        for k, v in bench.items():
            check(lo <= v <= hi, f"{m} +1: naive benchmark '{k}' ({v:.0f}) lies inside the 90% band")
        med4 = int(idx[(m, "new", "+4")]["median"])
        print(f"  {m:6s} +4 weekly median {med4} vs anchor week {wk7} "
              f"(x{med4/wk7:.3f}, {math.log(med4/wk7)/4:+.4f}/week over four weeks)")

    # ------------------------------------------------- 8. interval widths vs past runs
    print("\ninterval width (90% width / median) vs the realised calibration of past runs")
    hist = {1: 0.86, 2: 1.21, 3: 1.61, 4: 2.07}
    for m in ("cases", "deaths"):
        w = []
        for i in range(1, 5):
            r = idx[(m, "new", f"+{i}")]
            w.append((int(r["hi90"]) - int(r["lo90"])) / int(r["median"]))
        print(f"  {m:6s} " + "  ".join(f"+{i+1}: {w[i]:.2f} (past {hist[i+1]:.2f})" for i in range(4)))
        for i in range(4):
            check(0.45 * hist[i + 1] <= w[i] <= 1.6 * hist[i + 1],
                  f"{m} +{i+1} 90% width within a factor of the historically calibrated width")

    # ------------------------------------------------------- 9. score the previous runs
    print("\ncalibration audit of this repo's past DRC 'new' forecasts (all runs, scored so far)")
    per = {}
    for f_ in sorted(glob.glob(os.path.join(ROOT, "forecasts", "numbers", "*_full.csv"))):
        if f_.endswith("2026-10-06_full.csv"):
            continue
        for r in csv.DictReader(open(f_)):
            if r["type"] != "new" or r.get("country", "DRC") != "DRC":
                continue
            hd = dt.date.fromisoformat(r["horizon_date"])
            ad = dt.date.fromisoformat(r["anchor_date"])
            h = int(r["horizon"])
            start = ad if h == 1 else hd - dt.timedelta(days=7)
            S = C if r["metric"] == "cases" else D
            if hd not in S or start not in S:
                continue
            obs = S[hd] - S[start]
            med = float(r["median"])
            if med <= 0:
                continue
            a = per.setdefault(h, {"n": 0, "c50": 0, "c90": 0, "lr": []})
            a["n"] += 1
            if float(r["lo50"]) <= obs <= float(r["hi50"]):
                a["c50"] += 1
            if float(r["lo90"]) <= obs <= float(r["hi90"]):
                a["c90"] += 1
            a["lr"].append(math.log(obs / med))
    for h in sorted(per):
        a = per[h]
        print(f"  +{h}: n={a['n']:2d}  50% cov {a['c50']/a['n']:.2f}  90% cov {a['c90']/a['n']:.2f}"
              f"  mean log(obs/median) {statistics.mean(a['lr']):+.3f}"
              f"  sd {statistics.stdev(a['lr']):.3f}")

    # partial score of the 2026-09-29 run's +1 (its horizon 2026-10-04 is not yet observed)
    print("\npartial score of the 2026-09-29 run (+1 horizon 2026-10-04, series runs to "
          f"{anchor_date})")
    prev = os.path.join(ROOT, "forecasts", "numbers", "2026-09-29_full.csv")
    for r in csv.DictReader(open(prev)):
        if r["type"] != "new" or r["horizon"] != "+1":
            continue
        ad = dt.date.fromisoformat(r["anchor_date"])
        hd = dt.date.fromisoformat(r["horizon_date"])
        S = C if r["metric"] == "cases" else D
        obs = S[anchor_date] - S[ad]
        obs_days = (anchor_date - ad).days
        full_days = (hd - ad).days
        extrap = obs / obs_days * full_days
        med = float(r["median"])
        qs = [float(r[c]) for c in QCOLS]
        lev = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
        pct = 97.5 if extrap >= qs[-1] else (2.5 if extrap <= qs[0] else next(
            lev[i] + (extrap - qs[i]) / (qs[i + 1] - qs[i]) * (lev[i + 1] - lev[i])
            for i in range(18) if qs[i] <= extrap <= qs[i + 1]))
        print(f"  {r['metric']:6s}: forecast median {med:.0f} over {full_days}d "
              f"({med/full_days:.1f}/day); observed {obs} in {obs_days}d ({obs/obs_days:.1f}/day); "
              f"pace-extrapolated {extrap:.0f} sits at the ~{pct:.0f}th percentile")

    print("\n" + "=" * 78)
    for s in notes:
        print(" ", s)
    for s in fails:
        print(" ", s)
    print("=" * 78)
    print(f"{len(notes)} checks passed, {len(fails)} failed")
    print("VALIDATION " + ("PASS" if not fails else "FAIL"))
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
