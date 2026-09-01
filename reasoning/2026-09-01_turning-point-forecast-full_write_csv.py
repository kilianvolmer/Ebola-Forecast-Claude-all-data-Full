#!/usr/bin/env python3
"""
Emit forecasts/turning_points/2026-09-01_full.csv and run the coherence
self-check.  Probabilities are the simulation base run of
reasoning/2026-09-01_turning-point-forecast-full_sim.py with the judgement
adjustments documented in section 3.8 / 4.2 of
reasoning/2026-09-01_turning-point-forecast-full.md.
"""
import csv, os
from datetime import date

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FORECAST_DATE = "2026-09-01"
HORIZONS = ["2026-09-06", "2026-09-13", "2026-09-20", "2026-09-27"]

ANCHOR = {"DRC": ("2026-08-30", [7, 14, 21, 28]),
          "Uganda": ("2026-07-28", [40, 47, 54, 61])}

# country -> metric -> event -> [ +1, +2, +3, +4 ]
P = {
    "DRC": {
        "cases": {
            "continued_trend": [0.45, 0.38, 0.31, 0.25],
            "plateau":         [0.31, 0.31, 0.33, 0.36],
            "peak_decline":    [0.10, 0.13, 0.17, 0.20],
            "reacceleration":  [0.14, 0.18, 0.19, 0.19],
        },
        "deaths": {
            "continued_trend": [0.60, 0.47, 0.37, 0.29],
            "plateau":         [0.28, 0.34, 0.37, 0.40],
            "peak_decline":    [0.06, 0.09, 0.12, 0.15],
            "reacceleration":  [0.06, 0.10, 0.14, 0.16],
        },
    },
    "Uganda": {
        "cases": {
            "continued_trend": [0.95, 0.94, 0.91, 0.89],
            "plateau":         [0.02, 0.02, 0.03, 0.03],
            "peak_decline":    [0.01, 0.01, 0.01, 0.01],
            "reacceleration":  [0.02, 0.03, 0.05, 0.07],
        },
        "deaths": {
            "continued_trend": [0.97, 0.96, 0.95, 0.94],
            "plateau":         [0.01, 0.01, 0.01, 0.02],
            "peak_decline":    [0.01, 0.01, 0.01, 0.01],
            "reacceleration":  [0.01, 0.02, 0.03, 0.03],
        },
    },
}

EVENTS = ["continued_trend", "any_substantial_change", "plateau",
          "peak_decline", "reacceleration"]

rows = []
for country in ("DRC", "Uganda"):
    anchor_date, lags = ANCHOR[country]
    for metric in ("cases", "deaths"):
        p = P[country][metric]
        anyc = [round(p["plateau"][i] + p["peak_decline"][i] + p["reacceleration"][i], 2)
                for i in range(4)]
        vals = dict(p)
        vals["any_substantial_change"] = anyc
        for event in EVENTS:
            for i in range(4):
                rows.append([FORECAST_DATE, anchor_date, lags[i], country, metric,
                             event, f"+{i+1}", HORIZONS[i], f"{vals[event][i]:.2f}"])

out_dir = os.path.join(ROOT, "forecasts", "turning_points")
os.makedirs(out_dir, exist_ok=True)
path = os.path.join(out_dir, f"{FORECAST_DATE}_full.csv")
n = 2
while os.path.exists(path):
    path = os.path.join(out_dir, f"{FORECAST_DATE}_full_v{n}.csv")
    n += 1

with open(path, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country",
                "metric", "event", "horizon", "horizon_date", "probability"])
    w.writerows(rows)

# ------------------------------------------------------------------ self-check
ok = True
msgs = []
idx = {}
for r in rows:
    idx[(r[3], r[4], r[5], r[6])] = float(r[8])

for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for i in range(4):
            hz = f"+{i+1}"
            ct = idx[(country, metric, "continued_trend", hz)]
            ac = idx[(country, metric, "any_substantial_change", hz)]
            pl = idx[(country, metric, "plateau", hz)]
            pk = idx[(country, metric, "peak_decline", hz)]
            re_ = idx[(country, metric, "reacceleration", hz)]
            if abs(ct + ac - 1.0) > 0.011:
                ok = False; msgs.append(f"SUM1 {country} {metric} {hz}: {ct}+{ac}")
            if abs(ac - (pl + pk + re_)) > 0.011:
                ok = False; msgs.append(f"SUM2 {country} {metric} {hz}: {ac} vs {pl+pk+re_:.2f}")
            for name, v in (("ct", ct), ("ac", ac), ("pl", pl), ("pk", pk), ("re", re_)):
                if not (0.0 < v < 1.0):
                    ok = False; msgs.append(f"RANGE {country} {metric} {hz} {name}={v}")
    for i in range(4):
        hz = f"+{i+1}"
        if idx[(country, "deaths", "any_substantial_change", hz)] > \
           idx[(country, "cases", "any_substantial_change", hz)] + 1e-9:
            ok = False; msgs.append(f"LAG {country} {hz}")

per_country = {c: sum(1 for r in rows if r[3] == c) for c in ("DRC", "Uganda")}
if per_country != {"DRC": 40, "Uganda": 40}:
    ok = False; msgs.append(f"ROWS {per_country}")

print(f"wrote {path}  ({len(rows)} rows; per country {per_country})")
print("SELF-CHECK:", "PASS" if ok else "FAIL")
for m in msgs:
    print("   ", m)

print()
print("summary (any_substantial_change):")
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        v = [idx[(country, metric, "any_substantial_change", f"+{i+1}")] for i in range(4)]
        print(f"  {country:7s} {metric:6s} " + "  ".join(f"{x:.2f}" for x in v))
