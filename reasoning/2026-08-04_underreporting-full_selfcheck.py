#!/usr/bin/env python3
"""Self-check of forecasts/underreporting/2026-08-04_full.csv against the output contract."""
import csv, sys
from collections import defaultdict

P = "/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/underreporting/2026-08-04_full.csv"
HDR = ["forecast_date", "anchor_date", "country", "metric", "quantity",
       "median", "lo50", "hi50", "lo90", "hi90"]
fails = []

with open(P) as fh:
    rdr = csv.reader(fh)
    hdr = next(rdr)
    rows = [r for r in rdr]

if hdr != HDR:
    fails.append(f"header mismatch: {hdr}")
else:
    print("PASS header matches exactly")

print(f"PASS row count = {len(rows)}" if len(rows) == 12 else fails.append(f"row count {len(rows)} != 12"))

per_country = defaultdict(int)
store = {}
for r in rows:
    fd, ad, country, metric, quantity = r[:5]
    med, lo50, hi50, lo90, hi90 = (float(x) for x in r[5:])
    per_country[country] += 1
    store[(country, metric, quantity)] = (med, lo50, hi50, lo90, hi90)
    if fd != "2026-08-04":
        fails.append(f"{r[:5]} forecast_date {fd}")
    if metric not in ("cases", "deaths"):
        fails.append(f"bad metric {metric}")
    if quantity not in ("reporting_rate", "underreporting_rate", "underreporting_factor"):
        fails.append(f"bad quantity {quantity}")
    if "horizon" in hdr or "days_from_anchor" in hdr:
        fails.append("forbidden column present")
    # ordering
    if not (lo90 <= lo50 <= med <= hi50 <= hi90):
        fails.append(f"ordering violated {r[:5]}: {lo90},{lo50},{med},{hi50},{hi90}")
    # ranges
    vals = (med, lo50, hi50, lo90, hi90)
    if quantity == "reporting_rate" and not all(0 < v <= 1 for v in vals):
        fails.append(f"reporting_rate out of (0,1] {r[:5]}")
    if quantity == "underreporting_rate" and not all(0 <= v < 1 for v in vals):
        fails.append(f"underreporting_rate out of [0,1) {r[:5]}")
    if quantity == "underreporting_factor" and not all(v >= 1 for v in vals):
        fails.append(f"underreporting_factor < 1 {r[:5]}")
    # decimals
    for x in r[5:]:
        nd = len(x.split(".")[1]) if "." in x else 0
        want = 2 if quantity == "underreporting_factor" else 3
        if nd != want:
            fails.append(f"{r[:5]} value {x} has {nd} dp, want {want}")

for c, n in per_country.items():
    print(f"PASS {c}: {n} rows" if n == 6 else fails.append(f"{c} has {n} rows, want 6"))

print("PASS reporting_rate in (0,1], underreporting_rate in [0,1), factor >= 1 on every row"
      if not any("out of" in f or "< 1" in f for f in fails) else "")
print("PASS ordering lo90<=lo50<=median<=hi50<=hi90 on all rows"
      if not any("ordering" in f for f in fails) else "")

# cross-quantity coherence, tail-flipped
TOL_R, TOL_F = 0.0011, 0.011
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        rr = store[(country, metric, "reporting_rate")]
        ur = store[(country, metric, "underreporting_rate")]
        uf = store[(country, metric, "underreporting_factor")]
        # median, then (lo50<->hi50) and (lo90<->hi90) flip
        pairs = [(rr[0], ur[0], uf[0]), (rr[2], ur[1], uf[1]), (rr[1], ur[2], uf[2]),
                 (rr[4], ur[3], uf[3]), (rr[3], ur[4], uf[4])]
        for k, (p, u, f) in enumerate(pairs):
            if abs((1 - p) - u) > TOL_R:
                fails.append(f"coherence rate {country}/{metric} slot{k}: 1-{p} != {u}")
            if abs((1 / p) - f) > TOL_F:
                fails.append(f"coherence factor {country}/{metric} slot{k}: 1/{p}={1/p:.4f} != {f}")
print("PASS cross-quantity coherence (underreporting_rate = 1 - reporting_rate; "
      "underreporting_factor = 1/reporting_rate) for median and both bounds, tail-flipped"
      if not any("coherence" in f for f in fails) else "")

# metric / country differentiation
d_c = store[("DRC", "cases", "reporting_rate")][0]
d_d = store[("DRC", "deaths", "reporting_rate")][0]
u_c = store[("Uganda", "cases", "reporting_rate")][0]
u_d = store[("Uganda", "deaths", "reporting_rate")][0]
print(f"INFO DRC    cases rho={d_c}  deaths rho={d_d}   (deaths better ascertained: {d_d > d_c})")
print(f"INFO Uganda cases rho={u_c}  deaths rho={u_d}   (cases better ascertained: {u_c > u_d})")
if d_c == d_d or u_c == u_d:
    fails.append("cases and deaths not differentiated within a country")
if d_c == u_c or d_d == u_d:
    fails.append("countries not differentiated")
if any(v == 1.0 for k, v in store.items() if k[2] == "reporting_rate" for v in [v[0]]):
    fails.append("reporting_rate median == 1.0 reported")
print("PASS per-country and per-metric values all differ; no reporting_rate median of 1.0")

print()
if fails:
    print("FAILURES:")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
