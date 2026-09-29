#!/usr/bin/env python3
"""
2026-09-29 DRC numbers forecast -- STAGE 3: independent validation and scenario coverage audit.

Re-derives the anchor, the horizons and the anchor-week blocks straight from
data/processed/DRC_numerical_data_daily.csv WITHOUT importing the fit or model scripts, then
checks forecasts/numbers/2026-09-29_full.csv against the task's self-check list, prices a set of
undamped alternative scenarios into the published cumulative-case band, and scores the previous
run (forecasts/numbers/2026-09-22_full.csv) against what has since been reported.

Run: python3 reasoning/code/2026-09-29_numbers-forecast-full_validate.py
"""
import csv
import datetime as dt
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
CSV = os.path.join(ROOT, "forecasts", "numbers", "2026-09-29_full.csv")
PRIORS = [os.path.join(ROOT, "forecasts", "numbers", f) for f in
          ("2026-09-15_full.csv", "2026-09-22_full.csv")]

FORECAST_DATE = dt.date(2026, 9, 29)
QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
          "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
          + ",".join(QNAMES))

fails = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


def main():
    # ---------------------------------------------------- independent frame re-derivation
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
    anchor = max(set(C) | set(D))
    aC, aD = C[anchor], D[anchor]
    hs, d = [], FORECAST_DATE + dt.timedelta(days=1)
    while len(hs) < 4:
        if d.weekday() == 6:
            hs.append(d)
            d += dt.timedelta(days=7)
        else:
            d += dt.timedelta(days=1)
    print(f"independent anchor: {anchor}  cases={aC}  deaths={aD}")
    print(f"independent horizons: {[h.isoformat() for h in hs]}  "
          f"days_from_anchor={[(h-anchor).days for h in hs]}")

    # ------------------------------------------------------------------------ CSV checks
    raw = open(CSV).read().splitlines()
    print("\nCSV structure")
    check(raw[0] == HEADER, "header matches exactly")
    rows = list(csv.DictReader(open(CSV)))
    check(len(rows) == 16, f"16 rows (got {len(rows)})")
    check(all(r["country"] == "DRC" for r in rows), "country is DRC on every row")
    check(all(r["forecast_date"] == "2026-09-29" for r in rows), "forecast_date 2026-09-29")
    check(all(r["anchor_date"] == anchor.isoformat() for r in rows),
          f"anchor_date {anchor.isoformat()} on every row")
    keys = {(r["metric"], r["type"], r["horizon"]) for r in rows}
    want = {(m, t, f"+{i}") for m in ("cases", "deaths") for t in ("new", "cumulative")
            for i in range(1, 5)}
    check(keys == want, "one row per metric x type x horizon, no duplicates")
    for r in rows:
        i = int(r["horizon"][1:]) - 1
        check(r["horizon_date"] == hs[i].isoformat(),
              f"horizon_date {r['horizon']} = {hs[i]}")
        check(int(r["days_from_anchor"]) == (hs[i] - anchor).days,
              f"days_from_anchor {r['horizon']} = {(hs[i]-anchor).days}")

    print("\nordering and non-negativity")
    bad = []
    for r in rows:
        v = [int(r[n]) for n in QNAMES]
        if not all(v[i] <= v[i + 1] for i in range(len(v) - 1)):
            bad.append(("order", r["metric"], r["type"], r["horizon"]))
        if any(x < 0 for x in v):
            bad.append(("negative", r["metric"], r["type"], r["horizon"]))
    check(not bad, f"lo90<=lo80<=...<=median<=...<=hi90 and all >= 0 in all 16 rows ({bad})")

    print("\ncumulative coherence")
    idx = {(r["metric"], r["type"], r["horizon"]): r for r in rows}
    for metric, anc in (("cases", aC), ("deaths", aD)):
        ok1 = all(int(idx[(metric, "cumulative", "+1")][n]) ==
                  anc + int(idx[(metric, "new", "+1")][n]) for n in QNAMES)
        check(ok1, f"{metric}: +1 cumulative = anchor + +1 new at every one of the 19 quantiles")
        ok2 = True
        ok3 = True
        for n in QNAMES:
            seq = [int(idx[(metric, "cumulative", f"+{i}")][n]) for i in range(1, 5)]
            ok2 &= all(seq[i] <= seq[i + 1] for i in range(3))
            ok3 &= all(s >= anc for s in seq)
        check(ok2, f"{metric}: cumulative non-decreasing across +1..+4 at every quantile")
        check(ok3, f"{metric}: cumulative >= anchor ({anc}) at every quantile")

    print("\ninterval width grows with horizon (90% band on cumulative)")
    for metric in ("cases", "deaths"):
        w = [int(idx[(metric, "cumulative", f"+{i}")]["hi90"]) -
             int(idx[(metric, "cumulative", f"+{i}")]["lo90"]) for i in range(1, 5)]
        check(all(w[i] <= w[i + 1] for i in range(3)), f"{metric} 90% width {w}")
        w5 = [int(idx[(metric, "cumulative", f"+{i}")]["hi50"]) -
              int(idx[(metric, "cumulative", f"+{i}")]["lo50"]) for i in range(1, 5)]
        check(all(w5[i] <= w5[i + 1] for i in range(3)), f"{metric} 50% width {w5}")

    # ------------------------------------------------- scenario coverage audit (cases)
    # Undamped constant-rate scenarios run off the anchor week (395 confirmed cases,
    # 2026-09-20..26). Each is placed inside the published cumulative-case band.
    print("\nscenario coverage audit -- cumulative confirmed cases")
    W0 = C[anchor] - C[anchor - dt.timedelta(days=7)]
    deltas = [8 / 7, 1.0, 1.0, 1.0]
    scenarios = [
        ("last-2-week mean log ratio continues     r=-0.206/wk", -0.2057),
        ("last-3-week mean log ratio continues     r=-0.118/wk", -0.1181),
        ("4-block log-linear slope                 r=-0.130/wk", -0.1296),
        ("last-4-week mean log ratio               r=-0.072/wk", -0.0721),
        ("5-block log-linear slope                 r=-0.075/wk", -0.0753),
        ("WHO-style 21-day national comparison     r=-0.026/wk", -0.0263),
        ("plateau, the 8-week Aug-Sep regime       r= 0.000/wk", 0.0),
        ("IHR case-based Rt 1.24                   r=+0.098/wk", +0.0980),
        ("IHR mortality-based Rt 1.55              r=+0.199/wk", +0.1990),
    ]
    band = {i: (int(idx[("cases", "cumulative", f"+{i}")]["lo90"]),
                int(idx[("cases", "cumulative", f"+{i}")]["lo50"]),
                int(idx[("cases", "cumulative", f"+{i}")]["median"]),
                int(idx[("cases", "cumulative", f"+{i}")]["hi50"]),
                int(idx[("cases", "cumulative", f"+{i}")]["hi90"])) for i in range(1, 5)}
    print(f"  {'scenario':50s} " + "  ".join(f"{'+'+str(i):>16s}" for i in range(1, 5)))
    for name, r in scenarios:
        lam = W0 * (r / (1 - math.exp(-r))) if abs(r) > 1e-9 else W0
        cum, out = aC, []
        for b, dl in enumerate(deltas):
            f = (math.exp(r * dl) - 1) / r if abs(r) > 1e-9 else dl
            cum += lam * f
            lam *= math.exp(r * dl)
            lo90, lo50, med, hi50, hi90 = band[b + 1]
            where = ("<lo90" if cum < lo90 else ">hi90" if cum > hi90 else
                     "in50" if lo50 <= cum <= hi50 else "in90")
            out.append(f"{cum:10.0f} {where:>5s}")
        print(f"  {name:50s} " + "  ".join(out))

    # ---------------------------------------------------------------- score the prior run
    print("\nprior runs against what has since been reported")
    for PRIOR in [q for q in PRIORS if os.path.exists(q)]:
        print(" ", os.path.basename(PRIOR))
        for r in csv.DictReader(open(PRIOR)):
            if r.get("country") != "DRC":
                continue
            hd = dt.date.fromisoformat(r["horizon_date"])
            obs = C.get(hd) if r["metric"] == "cases" else D.get(hd)
            src = "reported"
            if obs is None and hd == dt.date(2026, 9, 27):
                # 27 Sep is one day past the series; state the estimate as an estimate.
                rate = ((C[anchor] - C[anchor - dt.timedelta(days=7)]) / 7 if r["metric"] == "cases"
                        else (D[anchor] - D[anchor - dt.timedelta(days=7)]) / 7)
                obs = round((C[anchor] if r["metric"] == "cases" else D[anchor]) + rate)
                src = "ESTIMATE (anchor + 1 mean day)"
            if obs is None or r["type"] != "cumulative":
                continue
            med, lo, hi = int(r["median"]), int(r["lo90"]), int(r["hi90"])
            lo5, hi5 = int(r["lo50"]), int(r["hi50"])
            verd = ("inside 50%" if lo5 <= obs <= hi5 else
                    "inside 90%" if lo <= obs <= hi else "OUTSIDE 90%")
            print(f"  {r['metric']:6s} {r['horizon']} {hd}  median {med:6d} "
                  f"[{lo5}-{hi5}] ({lo}-{hi})  vs {obs:6d} {src:32s} "
                  f"{100*(med-obs)/obs:+6.1f}%  {verd}")
    print("\nVALIDATION", "PASS" if not fails else f"FAIL ({len(fails)})")


if __name__ == "__main__":
    main()
