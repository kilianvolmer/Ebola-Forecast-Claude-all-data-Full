#!/usr/bin/env python3
"""
Emit forecasts/turning_points/2026-09-08_full.csv and run the coherence self-check.

Final probabilities = the calibrated Monte-Carlo base run
(2026-09-08_turning-point-forecast-full_sim.py) plus the judgement adjustments
documented in reasoning/2026-09-08_turning-point-forecast-full.md sections 3.8
and 4.2.  Uganda is an assembled re-introduction hazard, not a simulated
epidemic curve (section 4.2).
"""

import csv
import datetime as dt
from pathlib import Path

REPO = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
FORECAST_DATE = "2026-09-08"
OUT = REPO / "forecasts" / "turning_points" / f"{FORECAST_DATE}_full.csv"

ANCHOR = {"DRC": "2026-09-05", "Uganda": "2026-07-28"}
HORIZONS = [("+1", "2026-09-13"), ("+2", "2026-09-20"),
            ("+3", "2026-09-27"), ("+4", "2026-10-04")]

# plateau, peak_decline, reacceleration per horizon; continued_trend = 1 - their sum
P = {
    ("DRC", "cases"): [
        # +1                      +2                      +3                      +4
        dict(plateau=0.16, peak_decline=0.08, reacceleration=0.28),
        dict(plateau=0.18, peak_decline=0.12, reacceleration=0.31),
        dict(plateau=0.19, peak_decline=0.15, reacceleration=0.34),
        dict(plateau=0.20, peak_decline=0.17, reacceleration=0.36),
    ],
    ("DRC", "deaths"): [
        dict(plateau=0.14, peak_decline=0.11, reacceleration=0.07),
        dict(plateau=0.19, peak_decline=0.15, reacceleration=0.16),
        dict(plateau=0.22, peak_decline=0.16, reacceleration=0.22),
        dict(plateau=0.25, peak_decline=0.17, reacceleration=0.28),
    ],
    ("Uganda", "cases"): [
        dict(plateau=0.02, peak_decline=0.01, reacceleration=0.02),
        dict(plateau=0.02, peak_decline=0.01, reacceleration=0.04),
        dict(plateau=0.03, peak_decline=0.01, reacceleration=0.06),
        dict(plateau=0.03, peak_decline=0.01, reacceleration=0.08),
    ],
    ("Uganda", "deaths"): [
        dict(plateau=0.01, peak_decline=0.01, reacceleration=0.01),
        dict(plateau=0.01, peak_decline=0.01, reacceleration=0.02),
        dict(plateau=0.02, peak_decline=0.01, reacceleration=0.03),
        dict(plateau=0.02, peak_decline=0.01, reacceleration=0.04),
    ],
}

EVENT_ORDER = ["continued_trend", "any_substantial_change",
               "plateau", "peak_decline", "reacceleration"]

rows = []
for country in ("DRC", "Uganda"):
    a = dt.date.fromisoformat(ANCHOR[country])
    for metric in ("cases", "deaths"):
        for i, (h, hd) in enumerate(HORIZONS):
            p = P[(country, metric)][i]
            anyc = p["plateau"] + p["peak_decline"] + p["reacceleration"]
            vals = {
                "continued_trend": 1.0 - anyc,
                "any_substantial_change": anyc,
                "plateau": p["plateau"],
                "peak_decline": p["peak_decline"],
                "reacceleration": p["reacceleration"],
            }
            days = (dt.date.fromisoformat(hd) - a).days
            for ev in EVENT_ORDER:
                rows.append([FORECAST_DATE, ANCHOR[country], days, country,
                             metric, ev, h, hd, f"{vals[ev]:.2f}"])

OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country",
                "metric", "event", "horizon", "horizon_date", "probability"])
    w.writerows(rows)

# ------------------------------------------------------------------ self-check
fail = []
data = list(csv.DictReader(open(OUT)))

hdr = open(OUT).readline().strip()
if hdr != ("forecast_date,anchor_date,days_from_anchor,country,metric,event,"
           "horizon,horizon_date,probability"):
    fail.append(f"header mismatch: {hdr}")

idx = {}
for r in data:
    idx[(r["country"], r["metric"], r["horizon"], r["event"])] = float(r["probability"])
    p = float(r["probability"])
    if not (0.0 <= p <= 1.0):
        fail.append(f"probability out of range: {r}")
    if p in (0.0, 1.0):
        fail.append(f"probability at a boundary (0.00/1.00): {r}")

for country in ("DRC", "Uganda"):
    n = sum(1 for r in data if r["country"] == country)
    if n != 40:
        fail.append(f"{country}: {n} rows, expected 40")
    for metric in ("cases", "deaths"):
        for h, _ in HORIZONS:
            ct = idx[(country, metric, h, "continued_trend")]
            an = idx[(country, metric, h, "any_substantial_change")]
            pl = idx[(country, metric, h, "plateau")]
            pk = idx[(country, metric, h, "peak_decline")]
            ra = idx[(country, metric, h, "reacceleration")]
            if abs(ct + an - 1.0) > 0.01:
                fail.append(f"{country}/{metric}/{h}: continued+any = {ct+an:.3f}")
            if abs(an - (pl + pk + ra)) > 0.01:
                fail.append(f"{country}/{metric}/{h}: any != pl+pk+ra "
                            f"({an:.3f} vs {pl+pk+ra:.3f})")
    for h, _ in HORIZONS:
        dc = idx[(country, "cases", h, "any_substantial_change")]
        dd = idx[(country, "deaths", h, "any_substantial_change")]
        if dd > dc + 1e-9:
            fail.append(f"{country}/{h}: deaths any ({dd}) > cases any ({dc})")

# anchor / horizon arithmetic
for r in data:
    a = dt.date.fromisoformat(r["anchor_date"])
    hd = dt.date.fromisoformat(r["horizon_date"])
    if int(r["days_from_anchor"]) != (hd - a).days:
        fail.append(f"days_from_anchor wrong: {r}")
    if hd.weekday() != 6:
        fail.append(f"horizon_date not a Sunday: {r['horizon_date']}")
    if dt.date.fromisoformat(r["horizon_date"]) < dt.date.fromisoformat(FORECAST_DATE):
        fail.append(f"horizon before forecast_date: {r}")

print(f"rows written: {len(rows)}  ->  {OUT}")
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        line = "  ".join(
            f"{h}: c{idx[(country,metric,h,'continued_trend')]:.2f}"
            f"/p{idx[(country,metric,h,'plateau')]:.2f}"
            f"/d{idx[(country,metric,h,'peak_decline')]:.2f}"
            f"/r{idx[(country,metric,h,'reacceleration')]:.2f}"
            f"/ANY{idx[(country,metric,h,'any_substantial_change')]:.2f}"
            for h, _ in HORIZONS)
        print(f"  {country:7s} {metric:6s} {line}")

if fail:
    print("\nSELF-CHECK: FAIL")
    for f in fail:
        print("  -", f)
    raise SystemExit(1)
print("\nSELF-CHECK: PASS")
