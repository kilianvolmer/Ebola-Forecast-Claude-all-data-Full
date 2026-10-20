#!/usr/bin/env python3
"""Score every previous combined round's Numbers + turning-point calls against
what the in-repo DRC series has since reported, up to the 2026-10-20 cutoff."""
import csv, datetime as dt, json
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SER  = f"{ROOT}/data/processed/DRC_numerical_data_daily.csv"
QL   = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
QN   = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
        "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]

cases, deaths = {}, {}
for r in csv.DictReader(open(SER)):
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"].strip():
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip():
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])

def pct_of(qs, x):
    """Percentile of x under the 19 published quantiles (linear interpolation,
    extrapolating flat outside lo90/hi90)."""
    v = np.array(qs, float)
    if x <= v[0]:  return 5.0 if x == v[0] else 0.0
    if x >= v[-1]: return 95.0 if x == v[-1] else 100.0
    return float(np.interp(x, v, QL))

print(f"{'round':<12}{'anchor':<12}{'h':<4}{'date':<12}{'metric':<8}{'median':>8}{'obs':>8}{'pctile':>8}{'90% cover':>11}")
rows = []
for rd in ["2026-09-22","2026-09-29","2026-10-06","2026-10-13"]:
    p = f"{ROOT}/forecasts/all/numbers/{rd}_full.csv"
    for r in csv.DictReader(open(p)):
        if r["type"] != "new":
            continue
        a = dt.date.fromisoformat(r["anchor_date"]); h = dt.date.fromisoformat(r["horizon_date"])
        cum = cases if r["metric"] == "cases" else deaths
        if a not in cum or h not in cum:
            continue
        obs = cum[h] - cum[a]
        if not all(n in r for n in QN):
            continue                      # older rounds published fewer quantiles
        qs = [int(r[n]) for n in QN]
        pc = pct_of(qs, obs)
        cov = "in" if qs[0] <= obs <= qs[-1] else "OUT"
        print(f"{rd:<12}{r['anchor_date']:<12}{r['horizon']:<4}{r['horizon_date']:<12}"
              f"{r['metric']:<8}{qs[9]:>8}{obs:>8}{pc:>8.1f}{cov:>11}")
        rows.append((rd, r["horizon"], r["metric"], qs[9], obs, pc, cov))

print("\n--- summary of the four rounds, +1 horizon only ---")
for rd, h, m, med, obs, pc, cov in rows:
    if h == "+1":
        print(f"  {rd}  {m:<7} median {med:>5}  observed {obs:>5}  ratio {obs/med:5.3f}  percentile {pc:5.1f}")
pcs = [pc for rd, h, m, med, obs, pc, cov in rows]
print(f"\n  all {len(pcs)} scored horizons: mean percentile {np.mean(pcs):.1f}, "
      f"median {np.median(pcs):.1f}, share above 50: {np.mean([p>50 for p in pcs]):.2f}, "
      f"90% coverage {np.mean([c=='in' for *_ , c in rows]):.2f}")

# turning-point realisation for the 2026-10-13 round
print("\n--- 2026-10-13 turning points, +1 (week ending 2026-10-18) ---")
tp = list(csv.DictReader(open(f"{ROOT}/forecasts/all/turning_points/2026-10-13_full.csv")))
a = dt.date(2026,10,10)
for metric, cum in (("cases", cases), ("deaths", deaths)):
    # the prior round's own W_now (7-day count to its anchor) and the realised
    # 7-day count to 2026-10-18
    wnow = cum[a] - cum[a - dt.timedelta(7)]
    wreal = cum[dt.date(2026,10,18)] - cum[dt.date(2026,10,11)]
    print(f"  {metric}: prior W_now(7d to 10-10) = {wnow}, realised 7d to 10-18 = {wreal}, "
          f"ratio {wreal/wnow:.3f}")
    for r in tp:
        if r["metric"] == metric and r["horizon"] == "+1":
            print(f"     prior P({r['event']}) = {r['probability']}")
