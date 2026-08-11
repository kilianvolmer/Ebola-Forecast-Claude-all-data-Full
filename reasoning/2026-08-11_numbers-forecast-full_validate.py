#!/usr/bin/env python3
"""
Independent validation of forecasts/numbers/2026-08-11_full.csv.
Re-reads the written CSV (does not import the model) and checks every self-check
condition, then audits how naive extrapolations of the observed series fall inside
or outside the published bands.
"""
import csv, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSVP = os.path.join(ROOT, "forecasts/numbers/2026-08-11_full.csv")
D = lambda s: dt.date.fromisoformat(s)

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
ANCHOR = {("DRC", "cases"): 4209, ("DRC", "deaths"): 1916,
          ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}

with open(CSVP) as f:
    rd = csv.reader(f)
    hdr = next(rd)
    rows = [dict(zip(hdr, r)) for r in rd]

fails = []
def chk(cond, msg):
    if not cond:
        fails.append(msg)

chk(hdr == HEADER, f"header mismatch: {hdr}")
chk(len(rows) == 32, f"row count {len(rows)} != 32")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r["country"] == c) == 16, f"{c} row count != 16")
chk(len({(r["country"], r["metric"], r["type"], r["horizon"]) for r in rows}) == 32,
    "duplicate country/metric/type/horizon key")
chk({r["forecast_date"] for r in rows} == {"2026-08-11"}, "forecast_date not uniform")

for r in rows:
    v = [int(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
    chk(all(v[i] <= v[i + 1] for i in range(4)),
        f"ordering {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}: {v}")
    chk(min(v) >= 0, f"negative {r}")
    chk(r["metric"] in ("cases", "deaths") and r["type"] in ("new", "cumulative"),
        "bad metric/type")
    chk(r["horizon"] in ("+1", "+2", "+3", "+4"), "bad horizon")
    # days_from_anchor consistent with the dates
    chk((D(r["horizon_date"]) - D(r["anchor_date"])).days == int(r["days_from_anchor"]),
        f"days_from_anchor mismatch {r['country']}/{r['horizon']}")
    chk(D(r["horizon_date"]).weekday() == 6, f"horizon_date not a Sunday: {r['horizon_date']}")
    chk(D(r["horizon_date"]) >= D("2026-08-11"), "horizon_date before forecast_date")

# widening 90% and 50% intervals
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for t in ("new", "cumulative"):
            sel = sorted([r for r in rows if r["country"] == c and r["metric"] == m
                          and r["type"] == t], key=lambda r: r["horizon"])
            for tag, k1, k2 in (("90", "hi90", "lo90"), ("50", "hi50", "lo50")):
                w = [int(r[k1]) - int(r[k2]) for r in sel]
                chk(all(w[i] <= w[i + 1] for i in range(len(w) - 1)),
                    f"{tag}% width narrows: {c}/{m}/{t} {w}")

# cumulative >= anchor everywhere, and cumulative median = anchor + sum(new medians)
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        base = ANCHOR[(c, m)]
        nw = [int(r["median"]) for r in sorted(
            [r for r in rows if r["country"] == c and r["metric"] == m and r["type"] == "new"],
            key=lambda r: r["horizon"])]
        cu = sorted([r for r in rows if r["country"] == c and r["metric"] == m
                     and r["type"] == "cumulative"], key=lambda r: r["horizon"])
        run = base
        for i, r in enumerate(cu):
            run += nw[i]
            chk(int(r["median"]) == run,
                f"cum median != anchor+sum(new) {c}/{m}/{r['horizon']}: {r['median']} vs {run}")
            for k in ("lo90", "lo50", "median", "hi50", "hi90"):
                chk(int(r[k]) >= base, f"cum {k} < anchor {c}/{m}/{r['horizon']}")
        # cumulative medians non-decreasing
        chk(all(int(cu[i]["median"]) <= int(cu[i + 1]["median"]) for i in range(3)),
            f"cumulative median decreases {c}/{m}")

# Implied CFR.  The median ratio is the quantity that must sit in a data-supported band.
# The "corner range" (lowest deaths over highest cases and vice versa) pairs opposite
# tails of two marginals that are strongly positively correlated across paths, so it is
# NOT a joint 90% interval and is printed only as a diagnostic; the path-consistent band
# is produced by the model script (44.8-51.1% at +4).
print("Implied cumulative CFR from the published DRC cumulative rows")
for h in ("+1", "+2", "+3", "+4"):
    cs = next(r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
              and r["type"] == "cumulative" and r["horizon"] == h)
    ds = next(r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
              and r["type"] == "cumulative" and r["horizon"] == h)
    med = int(ds["median"]) / int(cs["median"])
    lo = int(ds["lo90"]) / int(cs["hi90"])
    hi = int(ds["hi90"]) / int(cs["lo90"])
    print(f"  {h} {cs['horizon_date']}  median {med:.1%}   "
          f"(non-joint corner diagnostic {lo:.1%}-{hi:.1%})")
    chk(0.40 <= med <= 0.52, f"implied CFR median out of the data-supported band at {h}")
    chk(0.20 <= lo and hi <= 0.85, f"corner diagnostic implausible at {h}")

# also the marginal (block) implied ratio
print("\nImplied marginal deaths/cases per block, from the published new rows")
for h in ("+1", "+2", "+3", "+4"):
    cn = int(next(r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
                  and r["type"] == "new" and r["horizon"] == h)["median"])
    dn = int(next(r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
                  and r["type"] == "new" and r["horizon"] == h)["median"])
    print(f"  {h}: {dn}/{cn} = {dn/cn:.3f}")
    chk(0.35 <= dn / cn <= 0.72, f"marginal ratio out of the fitted band at {h}")

# ---------------- scenario coverage audit (not additional forecasts) -----------
print("\nScenario coverage of the DRC cumulative-case band")
AN, C0 = D("2026-08-07"), 4209
BL = [(D("2026-08-16"), 9), (D("2026-08-23"), 7), (D("2026-08-30"), 7), (D("2026-09-06"), 7)]
band = {}
for h, (hd, _b) in zip(("+1", "+2", "+3", "+4"), BL):
    r = next(x for x in rows if x["country"] == "DRC" and x["metric"] == "cases"
             and x["type"] == "cumulative" and x["horizon"] == h)
    band[h] = tuple(int(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90"))

def where(h, v):
    lo90, lo50, _m, hi50, hi90 = band[h]
    if lo50 <= v <= hi50:
        return "in 50%"
    if lo90 <= v <= hi90:
        return "in 90%"
    return "OUTSIDE"

SCEN = [("flat at the last observed 535/week",        535.0,  0.000),
        ("21-day log-linear fit (565/wk, -0.005/wk)", 565.4, -0.005),
        ("14-day log-linear fit (515/wk, -0.121/wk)", 515.5, -0.121),
        ("28-day log-linear fit (630/wk, +0.093/wk)", 629.9, +0.093),
        ("7-day  log-linear fit (602/wk, +0.249/wk)", 601.7, +0.249)]
for name, lam0, r in SCEN:
    cum, lam, out = C0, lam0, []
    for h, (hd, b) in zip(("+1", "+2", "+3", "+4"), BL):
        w = b / 7.0
        lam = lam * math.exp(r * w)
        cum += lam * w
        out.append(f"{h}: {cum:7.0f} {where(h, cum)}")
    print(f"  {name:44s} " + " | ".join(out))

print("\n" + ("VALIDATION PASS" if not fails else "VALIDATION FAIL"))
for m in fails:
    print("  -", m)
