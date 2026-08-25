#!/usr/bin/env python3
"""Emit forecasts/turning_points/2026-08-25_full.csv and run the coherence self-check."""
import csv
from datetime import date

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = f"{ROOT}/forecasts/turning_points/2026-08-25_full.csv"

FORECAST = date(2026, 8, 25)
HORIZONS = [date(2026, 8, 30), date(2026, 9, 6), date(2026, 9, 13), date(2026, 9, 20)]
ANCHOR = {"DRC": date(2026, 8, 22), "Uganda": date(2026, 7, 28)}

# probability[(country, metric)] = [(continued, plateau, peak_decline, reacceleration)] x 4
P = {
    ("DRC", "cases"): [
        (0.46, 0.27, 0.17, 0.10),
        (0.38, 0.30, 0.20, 0.12),
        (0.31, 0.32, 0.24, 0.13),
        (0.26, 0.33, 0.27, 0.14),
    ],
    ("DRC", "deaths"): [
        (0.62, 0.20, 0.13, 0.05),
        (0.51, 0.25, 0.17, 0.07),
        (0.40, 0.29, 0.22, 0.09),
        (0.32, 0.31, 0.26, 0.11),
    ],
    ("Uganda", "cases"): [
        (0.95, 0.02, 0.01, 0.02),
        (0.94, 0.02, 0.01, 0.03),
        (0.91, 0.03, 0.01, 0.05),
        (0.88, 0.03, 0.01, 0.08),
    ],
    ("Uganda", "deaths"): [
        (0.97, 0.01, 0.01, 0.01),
        (0.96, 0.01, 0.01, 0.02),
        (0.95, 0.01, 0.01, 0.03),
        (0.93, 0.02, 0.01, 0.04),
    ],
}

rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for k, (cont, plat, peak, reacc) in enumerate(P[(country, metric)]):
            anyc = round(plat + peak + reacc, 2)
            hd = HORIZONS[k]
            lead = (hd - ANCHOR[country]).days
            for event, prob in (("continued_trend", cont),
                                ("any_substantial_change", anyc),
                                ("plateau", plat),
                                ("peak_decline", peak),
                                ("reacceleration", reacc)):
                rows.append([FORECAST.isoformat(), ANCHOR[country].isoformat(), lead,
                             country, metric, event, f"+{k+1}", hd.isoformat(),
                             f"{prob:.2f}"])

with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country",
                "metric", "event", "horizon", "horizon_date", "probability"])
    w.writerows(rows)

# ---------------------------------------------------------------- self-check
ok = True


def chk(cond, msg):
    global ok
    if not cond:
        ok = False
        print("FAIL:", msg)


idx = {}
for r in rows:
    idx[(r[3], r[4], r[5], r[6])] = float(r[8])

for country in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r[3] == country)
    chk(n == 40, f"{country} has {n} rows, expected 40")
    for metric in ("cases", "deaths"):
        for k in range(1, 5):
            h = f"+{k}"
            cont = idx[(country, metric, "continued_trend", h)]
            anyc = idx[(country, metric, "any_substantial_change", h)]
            plat = idx[(country, metric, "plateau", h)]
            peak = idx[(country, metric, "peak_decline", h)]
            re_ = idx[(country, metric, "reacceleration", h)]
            chk(abs(cont + anyc - 1.0) <= 0.010,
                f"{country}/{metric}/{h}: continued+any = {cont+anyc:.3f}")
            chk(abs(anyc - (plat + peak + re_)) <= 0.010,
                f"{country}/{metric}/{h}: any={anyc:.2f} vs sum={plat+peak+re_:.2f}")
            for nm, v in (("cont", cont), ("any", anyc), ("plat", plat),
                          ("peak", peak), ("reacc", re_)):
                chk(0.0 <= v <= 1.0, f"{country}/{metric}/{h}/{nm} out of [0,1]")
                chk(0.0 < v < 1.0, f"{country}/{metric}/{h}/{nm} is degenerate ({v})")
    for k in range(1, 5):
        h = f"+{k}"
        c = idx[(country, "cases", "any_substantial_change", h)]
        d = idx[(country, "deaths", "any_substantial_change", h)]
        chk(d <= c + 1e-9, f"{country}/{h}: deaths any ({d}) > cases any ({c})")

chk(len(rows) == 80, f"total rows {len(rows)}, expected 80")
print("SELF-CHECK:", "PASS" if ok else "FAIL")
print("written:", OUT, f"({len(rows)} data rows)")
