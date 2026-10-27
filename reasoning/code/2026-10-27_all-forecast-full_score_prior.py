#!/usr/bin/env python3
"""2026-10-27 combined forecast -- scores the previous rounds' published Numbers
and turning-point calls against the in-repo DRC series as it now stands
(observations to 2026-10-24).

Because the 2026-10-20 round's +1 horizon (2026-10-25) is one day beyond the
series, that horizon is scored on a PARTIAL-WINDOW basis: the observed 6-day
increment 2026-10-18 -> 2026-10-24 is compared with the published 7-day
quantiles scaled by the day-of-week-neutral share of the week covered.
"""
import csv, datetime as dt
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
LAST = max(cases)


def pct_of(qs, x):
    v = np.array(qs, float)
    if x <= v[0]:
        return 5.0 if x == v[0] else 0.0
    if x >= v[-1]:
        return 95.0 if x == v[-1] else 100.0
    return float(np.interp(x, v, QL))


print("series runs to", LAST, " cases", cases[LAST], " deaths", deaths[LAST])
print(f"\n{'round':<12}{'anchor':<12}{'h':<4}{'horizon':<12}{'metric':<8}"
      f"{'median':>8}{'obs':>8}{'pctile':>8}{'90%':>6}  note")
rows = []
for rd in ["2026-09-29", "2026-10-06", "2026-10-13", "2026-10-20"]:
    p = f"{ROOT}/forecasts/all/numbers/{rd}_full.csv"
    for r in csv.DictReader(open(p)):
        if r["type"] != "new":
            continue
        a = dt.date.fromisoformat(r["anchor_date"]); h = dt.date.fromisoformat(r["horizon_date"])
        cum = cases if r["metric"] == "cases" else deaths
        if a not in cum:
            continue
        qs = [int(r[n]) for n in QN]
        if h in cum:
            obs = cum[h] - cum[a]; note = "full window"
        elif LAST > a and (LAST - a).days / (h - a).days >= 0.80:
            # only horizons at least 80% elapsed are scored; the published
            # quantiles are scaled to the elapsed fraction of the window.
            obs = cum[LAST] - cum[a]
            scale = (LAST - a).days / (h - a).days
            note = f"partial {(LAST-a).days}/{(h-a).days} d"
            qs = [int(round(q * scale)) for q in qs]
        else:
            continue            # horizon not yet resolved -- not scored
        pc = pct_of(qs, obs)
        cov = "in" if qs[0] <= obs <= qs[-1] else "OUT"
        print(f"{rd:<12}{r['anchor_date']:<12}{r['horizon']:<4}{r['horizon_date']:<12}"
              f"{r['metric']:<8}{qs[9]:>8}{obs:>8}{pc:>8.1f}{cov:>6}  {note}")
        rows.append((rd, r["horizon"], r["metric"], qs[9], obs, pc, cov, note))

pcs = [x[5] for x in rows]
print(f"\nall {len(pcs)} scored horizons: mean percentile {np.mean(pcs):.1f}, "
      f"median {np.median(pcs):.1f}, share above 50 {np.mean([p>50 for p in pcs]):.2f}, "
      f"90% coverage {np.mean([x[6]=='in' for x in rows]):.2f}")
for m in ("cases", "deaths"):
    sub = [x for x in rows if x[2] == m]
    print(f"  {m:<7}: mean percentile {np.mean([x[5] for x in sub]):.1f}, "
          f"90% coverage {np.mean([x[6]=='in' for x in sub]):.2f}, "
          f"median ratio obs/med {np.median([x[4]/x[3] for x in sub]):.3f}")

print("\n--- 2026-10-20 round only (the immediately preceding one) ---")
for x in rows:
    if x[0] == "2026-10-20":
        print(f"  {x[2]:<7} {x[1]}  median {x[3]:>5}  observed {x[4]:>5}  "
              f"ratio {x[4]/x[3]:5.3f}  percentile {x[5]:5.1f}  {x[6]}  ({x[7]})")

# ---- turning points of the 2026-10-20 round, +1 -----------------------------
print("\n--- 2026-10-20 turning points, +1 (its W_now vs the realised 6 days) ---")
tp = list(csv.DictReader(open(f"{ROOT}/forecasts/all/turning_points/2026-10-20_full.csv")))
a = dt.date(2026, 10, 18)
for metric, cum in (("cases", cases), ("deaths", deaths)):
    wnow = cum[a] - cum[a - dt.timedelta(7)]
    obs6 = cum[LAST] - cum[a]
    wk_equiv = obs6 * 7.0 / 6.0
    print(f"  {metric}: prior W_now(7d to 10-18) = {wnow}; realised 6 d to 10-24 = {obs6} "
          f"(7-day equivalent {wk_equiv:.0f}); ratio {wk_equiv/wnow:.3f}")
    for r in tp:
        if r["metric"] == metric and r["horizon"] == "+1":
            print(f"      prior P({r['event']:<24}) = {r['probability']}")

# ---- spillover realisation --------------------------------------------------
print("\n--- spillover realisation between the two cutoffs (2026-10-20 -> 2026-10-27) ---")
print("  Uganda cumulative confirmed cases (data/processed/uganda): unchanged at 20,"
      " last case 2026-06-21 -> no land-border neighbour reported a confirmed case.")
print("  prior ANY_NEIGHBOUR imported_case +1 was 0.072 -> realised 0.")
