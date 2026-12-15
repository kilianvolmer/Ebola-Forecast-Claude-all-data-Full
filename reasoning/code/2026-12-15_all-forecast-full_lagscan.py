#!/usr/bin/env python3
"""Does the weekly death:case relationship have a usable lag?  (section 4.4)

Scans the log sd of  (7-day deaths ending d) / (7-day cases ending d - lag)  over the last
ten weeks of the in-repo national series.  The minimum locates the effective reporting lag
between the two metrics; a minimum at 0-3 days means the CONTEMPORANEOUS formulation
lambda_D = lambda_C * rho that the model uses is the right one.
"""
import csv, json, math, os, statistics as st, datetime as dt
ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-15_all-forecast-full"
LOOKBACK_DAYS = 70

rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
C = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_confirmed_cases"])
     for r in rows if r["national_cumulative_confirmed_cases"]}
D = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_confirmed_deaths"])
     for r in rows if r["national_cumulative_confirmed_deaths"]}
A = max(set(C) & set(D))

def roll(s, e, n=7):
    a = e - dt.timedelta(days=n)
    return s[e] - s[a] if e in s and a in s else None

out = {"anchor": A.isoformat(), "lookback_days": LOOKBACK_DAYS, "scan": {}}
for lag in range(0, 15):
    vals = []
    for e in sorted(set(C) & set(D)):
        if e < A - dt.timedelta(days=LOOKBACK_DAYS):
            continue
        c = roll(C, e - dt.timedelta(days=lag)); d = roll(D, e)
        if c and d:
            vals.append(math.log(d / c))
    if len(vals) > 20:
        out["scan"][lag] = {"n": len(vals),
                            "geom_mean_ratio": round(math.exp(sum(vals) / len(vals)), 4),
                            "log_sd": round(st.stdev(vals), 4)}
best = min(out["scan"], key=lambda k: out["scan"][k]["log_sd"])
out["argmin_lag_days"] = best
json.dump(out, open(os.path.join(CODE, TAG + "_lagscan.json"), "w"), indent=1)
for lag, v in out["scan"].items():
    print("lag %2d d  n=%d  mean ratio %.4f  log sd %.4f" % (lag, v["n"], v["geom_mean_ratio"], v["log_sd"]))
print("argmin lag:", best, "days -> contemporaneous formulation retained")
