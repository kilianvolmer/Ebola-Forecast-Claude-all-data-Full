#!/usr/bin/env python3
"""Self-check of forecasts/underreporting/2026-09-08_full.csv."""
import csv, os, sys
from collections import defaultdict

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
P = os.path.join(REPO, "forecasts", "underreporting", "2026-09-08_full.csv")
HDR = ["forecast_date", "anchor_date", "country", "metric", "quantity",
       "median", "lo50", "hi50", "lo90", "hi90"]
COLS = ["lo90", "lo50", "median", "hi50", "hi90"]
fails = []

with open(P) as f:
    rd = csv.reader(f)
    hdr = next(rd)
    rows = [r for r in rd if r]

assert hdr == HDR, f"header mismatch: {hdr}"
print("header OK:", ",".join(hdr))
print(f"rows: {len(rows)}")

recs = [dict(zip(HDR, r)) for r in rows]
byc = defaultdict(list)
for r in recs:
    byc[r["country"]].append(r)
for c, rs in byc.items():
    if len(rs) != 6:
        fails.append(f"{c}: {len(rs)} rows, expected 6")
    else:
        print(f"  {c}: 6 rows OK")

# per-row range + ordering
for r in recs:
    v = {k: float(r[k]) for k in COLS}
    q = r["quantity"]
    for k in COLS:
        if q == "reporting_rate" and not (0 < v[k] <= 1):
            fails.append(f"{r['country']}/{r['metric']}/{q}/{k}={v[k]} outside (0,1]")
        if q == "underreporting_rate" and not (0 <= v[k] < 1):
            fails.append(f"{r['country']}/{r['metric']}/{q}/{k}={v[k]} outside [0,1)")
        if q == "underreporting_factor" and not v[k] >= 1:
            fails.append(f"{r['country']}/{r['metric']}/{q}/{k}={v[k]} < 1")
    seq = [v[k] for k in COLS]
    if any(seq[i] > seq[i + 1] + 1e-12 for i in range(4)):
        fails.append(f"{r['country']}/{r['metric']}/{q}: not ascending {seq}")

# cross-quantity coherence
idx = {(r["country"], r["metric"], r["quantity"]): r for r in recs}
PAIR = {"median": "median", "lo50": "hi50", "hi50": "lo50", "lo90": "hi90", "hi90": "lo90"}
for (c, m) in {(r["country"], r["metric"]) for r in recs}:
    rr = idx[(c, m, "reporting_rate")]
    ur = idx[(c, m, "underreporting_rate")]
    uf = idx[(c, m, "underreporting_factor")]
    for k, kp in PAIR.items():
        p = float(rr[k])
        if abs((1 - p) - float(ur[kp])) > 5e-4:
            fails.append(f"{c}/{m}: 1-rr[{k}]={1-p:.4f} != ur[{kp}]={ur[kp]}")
        if abs((1 / p) - float(uf[kp])) > 5e-3:
            fails.append(f"{c}/{m}: 1/rr[{k}]={1/p:.4f} != uf[{kp}]={uf[kp]}")
    print(f"  coherence {c}/{m}: OK  (rr median {rr['median']}, factor {uf['median']})")

# metric/country differentiation
for c in byc:
    rc = float(idx[(c, "cases", "reporting_rate")]["median"])
    rdd = float(idx[(c, "deaths", "reporting_rate")]["median"])
    print(f"  {c}: cases rho={rc:.3f}  deaths rho={rdd:.3f}  (differ by {abs(rc-rdd):.3f})")
    if abs(rc - rdd) < 1e-9:
        fails.append(f"{c}: cases and deaths identical")
    if rc == 1.0 or rdd == 1.0:
        fails.append(f"{c}: reporting_rate = 1.0 reported")
cc = {c: float(idx[(c, 'cases', 'reporting_rate')]['median']) for c in byc}
if len(set(cc.values())) < len(cc):
    fails.append("countries not differentiated on cases")

# forecast_date / anchor_date
for r in recs:
    if r["forecast_date"] != "2026-09-08":
        fails.append(f"bad forecast_date {r['forecast_date']}")
    exp = "2026-09-05" if r["country"] == "DRC" else "2026-07-28"
    if r["anchor_date"] != exp:
        fails.append(f"{r['country']}: anchor {r['anchor_date']} != {exp}")
if "horizon" in hdr or "days_from_anchor" in hdr:
    fails.append("horizon column present")

print()
if fails:
    print("FAILED:")
    for x in fails:
        print("  -", x)
    sys.exit(1)
print("ALL CHECKS PASSED")
