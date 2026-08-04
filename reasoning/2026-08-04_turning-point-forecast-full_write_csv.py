#!/usr/bin/env python3
"""Emit forecasts/turning_points/2026-08-04_full.csv (80 rows + header).

Schema: forecast_date,anchor_date,days_from_anchor,country,metric,event,
        horizon,horizon_date,probability
"""
import csv
import os
from datetime import date

FORECAST_DATE = "2026-08-04"
OUT = ("/home/user/Ebola-Forecast-Claude-all-data-Full/"
       "forecasts/turning_points/2026-08-04_full.csv")

HORIZONS = [("+1", "2026-08-09"), ("+2", "2026-08-16"),
            ("+3", "2026-08-23"), ("+4", "2026-08-30")]
ANCHORS = {"DRC": "2026-08-02", "Uganda": "2026-07-28"}

# probability[country][metric][horizon] = (plateau, peak_decline, reacceleration)
P = {
    "DRC": {
        "cases": {"+1": (0.35, 0.09, 0.14),
                  "+2": (0.33, 0.14, 0.13),
                  "+3": (0.30, 0.19, 0.13),
                  "+4": (0.26, 0.23, 0.14)},
        "deaths": {"+1": (0.32, 0.08, 0.10),
                   "+2": (0.31, 0.12, 0.11),
                   "+3": (0.29, 0.17, 0.12),
                   "+4": (0.26, 0.21, 0.13)},
    },
    "Uganda": {
        "cases": {"+1": (0.03, 0.01, 0.02),
                  "+2": (0.03, 0.01, 0.04),
                  "+3": (0.04, 0.01, 0.06),
                  "+4": (0.04, 0.01, 0.07)},
        "deaths": {"+1": (0.01, 0.01, 0.01),
                   "+2": (0.01, 0.01, 0.02),
                   "+3": (0.02, 0.01, 0.02),
                   "+4": (0.02, 0.01, 0.03)},
    },
}


def d(s):
    y, m, dd = (int(x) for x in s.split("-"))
    return date(y, m, dd)


rows = []
for country in ("DRC", "Uganda"):
    anchor = ANCHORS[country]
    for metric in ("cases", "deaths"):
        for hz, hd in HORIZONS:
            pl, pk, re = P[country][metric][hz]
            any_ = round(pl + pk + re, 10)
            cont = round(1.0 - any_, 10)
            lead = (d(hd) - d(anchor)).days
            for event, prob in (
                ("continued_trend", cont),
                ("any_substantial_change", any_),
                ("plateau", pl),
                ("peak_decline", pk),
                ("reacceleration", re),
            ):
                rows.append([FORECAST_DATE, anchor, lead, country, metric,
                             event, hz, hd, f"{prob:.2f}"])

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country",
                "metric", "event", "horizon", "horizon_date", "probability"])
    w.writerows(rows)

# ---------------------------------------------------------------- self-check
with open(OUT) as f:
    rd = list(csv.DictReader(f))
assert len(rd) == 80, len(rd)
by = {}
for r in rd:
    by.setdefault((r["country"], r["metric"], r["horizon"]), {})[r["event"]] = float(r["probability"])
ok = True
for key, e in sorted(by.items()):
    s = e["continued_trend"] + e["any_substantial_change"]
    parts = e["plateau"] + e["peak_decline"] + e["reacceleration"]
    if abs(s - 1.0) > 0.01 or abs(parts - e["any_substantial_change"]) > 0.01:
        ok = False
        print("COHERENCE FAIL", key, s, parts, e)
    for v in e.values():
        if not 0.0 <= v <= 1.0:
            ok = False
            print("RANGE FAIL", key, v)
for c in ("DRC", "Uganda"):
    n = sum(1 for r in rd if r["country"] == c)
    print(f"{c}: {n} rows")
    for hz, _ in HORIZONS:
        cc = by[(c, "cases", hz)]["any_substantial_change"]
        dd = by[(c, "deaths", hz)]["any_substantial_change"]
        flag = "OK" if dd <= cc + 1e-9 else "LAG FAIL"
        print(f"  {hz}  any(cases)={cc:.2f}  any(deaths)={dd:.2f}  {flag}")
        if dd > cc + 1e-9:
            ok = False
print("ALL CHECKS PASS" if ok else "CHECKS FAILED")
print("wrote", OUT)
