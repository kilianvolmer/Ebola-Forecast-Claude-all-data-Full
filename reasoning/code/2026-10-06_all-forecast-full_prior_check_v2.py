#!/usr/bin/env python3
"""Calibration feedback: score the 2026-09-29 round's +1 (and bracketing) against
what the repository now reports, and summarise the other four deliverables."""
import csv, json, os, datetime as dt, math

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SER = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
rows = list(csv.DictReader(open(SER)))
C = {r["date"]: int(r["national_cumulative_confirmed_cases"])
     for r in rows if r["national_cumulative_confirmed_cases"].strip()}
D = {r["date"]: int(r["national_cumulative_confirmed_deaths"])
     for r in rows if r["national_cumulative_confirmed_deaths"].strip()}
FIT = json.load(open(os.path.join(ROOT, "reasoning", "code",
                                  "2026-10-06_all-forecast-full_fit.json")))
dowC = {int(k): v for k, v in FIT["dow_cases"].items()}
dowD = {int(k): v for k, v in FIT["dow_deaths"].items()}
rate7C = FIT["trailing"]["cases"]["7"]["per_day"]
rate7D = FIT["trailing"]["deaths"]["7"]["per_day"]

# nowcast the two days (03, 04 Oct) that the series does not yet carry,
# using the day-of-week-neutral trailing 7-day rate x the shrunk dow factor
def nowcast(last_date, upto, base_rate, dow):
    d = dt.date.fromisoformat(last_date)
    add = 0.0
    while d < dt.date.fromisoformat(upto):
        d += dt.timedelta(days=1)
        add += base_rate * dow[d.weekday()]
    return add

prior = os.path.join(ROOT, "forecasts", "all", "numbers", "2026-09-29_full.csv")
pr = list(csv.DictReader(open(prior)))
Q = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
     "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
qp = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
print("prior round 2026-09-29, anchor 2026-09-26 (8067 / 3901)\n")
for r in pr:
    if r["horizon"] != "+1":
        continue
    met, typ = r["metric"], r["type"]
    hd = r["horizon_date"]            # 2026-10-04
    base = rate7C if met == "cases" else rate7D
    dw = dowC if met == "cases" else dowD
    ser = C if met == "cases" else D
    last = max(ser)
    obs_cum = ser[last] + nowcast(last, hd, base, dw)
    anchor = 8067 if met == "cases" else 3901
    obs = obs_cum if typ == "cumulative" else obs_cum - anchor
    vals = [float(r[q]) for q in Q]
    # empirical percentile of the observation inside the published quantiles
    pct = None
    for i in range(18):
        if vals[i] <= obs <= vals[i + 1]:
            f = (obs - vals[i]) / max(1e-9, vals[i + 1] - vals[i])
            pct = qp[i] + f * (qp[i + 1] - qp[i])
            break
    if obs < vals[0]: pct = "<5"
    if obs > vals[-1]: pct = ">95"
    print("%-6s %-11s observed(nowcast to %s) %8.1f   median %7.0f  90%% [%.0f, %.0f]  pct %s"
          % (met, typ, hd, obs, vals[9], vals[0], vals[-1],
             ("%.0f" % pct) if isinstance(pct, float) else pct))
print("\nseries now runs to %s (%d / %d); the two days nowcast above are 10-03, 10-04"
      % (max(C), C[max(C)], D[max(D)]))

# what the prior round said elsewhere, for the write-up
for sub, key in (("turning_points", None), ("spread", None),
                 ("underreporting", None), ("future_underreporting", None)):
    p = os.path.join(ROOT, "forecasts", "all", sub, "2026-09-29_full.csv")
    rs = list(csv.DictReader(open(p)))
    if sub == "turning_points":
        print("\nprior turning points (median row set):")
        for met in ("cases", "deaths"):
            for ev in ("continued_trend", "peak_decline", "reacceleration", "plateau"):
                print("  %-7s %-20s" % (met, ev),
                      [x["probability"] for x in rs if x["metric"] == met and x["event"] == ev])
    if sub == "spread":
        print("\nprior spillover imported_case +4:",
              {x["neighbour_country"]: x["probability"] for x in rs
               if x["event"] == "imported_case" and x["horizon"] == "+4"})
    if sub == "underreporting":
        print("\nprior underreporting medians:",
              {(x["metric"], x["quantity"]): x["median"] for x in rs})
    if sub == "future_underreporting":
        print("\nprior late reporting medians:",
              {(x["metric"], x["quantity"], x["horizon"]): x["median"] for x in rs})
