#!/usr/bin/env python3
"""Emit forecasts/turning_points/2026-08-11_full.csv with a built-in coherence self-check."""
import csv, datetime as dt, os

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = f"{ROOT}/forecasts/turning_points/2026-08-11_full.csv"
FORECAST_DATE = "2026-08-11"
D = dt.date.fromisoformat

HORIZONS = [("+1", "2026-08-16"), ("+2", "2026-08-23"), ("+3", "2026-08-30"), ("+4", "2026-09-06")]

ANCHOR = {"DRC": "2026-08-07", "Uganda": "2026-07-28"}

# (plateau, peak_decline, reacceleration) per horizon; continued_trend and
# any_substantial_change are derived so they cannot drift out of coherence.
P = {
    ("DRC", "cases"):      [(0.17, 0.05, 0.13), (0.25, 0.11, 0.15), (0.28, 0.17, 0.16), (0.29, 0.22, 0.17)],
    ("DRC", "deaths"):     [(0.13, 0.03, 0.06), (0.22, 0.07, 0.11), (0.26, 0.13, 0.13), (0.28, 0.18, 0.14)],
    ("Uganda", "cases"):   [(0.02, 0.01, 0.02), (0.02, 0.01, 0.04), (0.03, 0.01, 0.05), (0.03, 0.01, 0.07)],
    ("Uganda", "deaths"):  [(0.01, 0.01, 0.01), (0.01, 0.01, 0.02), (0.01, 0.01, 0.03), (0.01, 0.01, 0.04)],
}

rows = []
for country in ("DRC", "Uganda"):
    a = ANCHOR[country]
    for metric in ("cases", "deaths"):
        for i, (h, hd) in enumerate(HORIZONS):
            plat, peak, reacc = P[(country, metric)][i]
            any_ = round(plat + peak + reacc, 2)
            cont = round(1.0 - any_, 2)
            dfa = (D(hd) - D(a)).days
            for ev, pr in (("continued_trend", cont), ("any_substantial_change", any_),
                           ("plateau", plat), ("peak_decline", peak), ("reacceleration", reacc)):
                rows.append([FORECAST_DATE, a, dfa, country, metric, ev, h, hd, f"{pr:.2f}"])

os.makedirs(os.path.dirname(OUT), exist_ok=True)
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "event", "horizon", "horizon_date", "probability"]
with open(OUT, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEADER)
    w.writerows(rows)

# ---------------------------------------------------------------- self-check
with open(OUT) as fh:
    rd = list(csv.DictReader(fh))
assert list(rd[0].keys()) == HEADER, "header mismatch"

ok, errs = True, []
per_country = {}
byk = {}
for r in rd:
    p = float(r["probability"])
    if not (0.0 <= p <= 1.0):
        errs.append(f"probability out of range: {r}")
    byk[(r["country"], r["metric"], r["horizon"], r["event"])] = p
    per_country[r["country"]] = per_country.get(r["country"], 0) + 1

for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for h, _ in HORIZONS:
            g = lambda e: byk[(country, metric, h, e)]
            if abs(g("continued_trend") + g("any_substantial_change") - 1.0) > 0.01:
                errs.append(f"{country}/{metric}/{h}: cont + any != 1")
            if abs(g("any_substantial_change") - (g("plateau") + g("peak_decline") + g("reacceleration"))) > 0.01:
                errs.append(f"{country}/{metric}/{h}: any != plateau+peak+reacc")
    for h, _ in HORIZONS:
        if byk[(country, "deaths", h, "any_substantial_change")] > byk[(country, "cases", h, "any_substantial_change")] + 1e-9:
            errs.append(f"{country}/{h}: deaths any_change > cases any_change")

for country, n in per_country.items():
    if n != 40:
        errs.append(f"{country}: {n} rows (expected 40)")

zero_one = [r for r in rd if float(r["probability"]) in (0.0, 1.0)]
if zero_one:
    errs.append(f"{len(zero_one)} probabilities at 0.00 or 1.00")

print(f"rows: {len(rd)}  " + "  ".join(f"{c}={n}" for c, n in per_country.items()))
print("SELF-CHECK:", "PASS" if not errs else "FAIL")
for e in errs:
    print("  !", e)

print("\nany_substantial_change summary")
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        vals = [byk[(country, metric, h, "any_substantial_change")] for h, _ in HORIZONS]
        print(f"  {country:<7} {metric:<7} " + "  ".join(f"{v:.2f}" for v in vals))
print(f"\nwritten: {OUT}")
