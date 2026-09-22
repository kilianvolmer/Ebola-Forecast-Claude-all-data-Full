#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/2026-09-22_full.csv."""

import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-09-22_full.csv")

HEADER = ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
          "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
          "lo90", "hi90"]
HWE = {"0": "2026-09-20", "+1": "2026-09-27", "+2": "2026-10-04",
       "+3": "2026-10-11", "+4": "2026-10-18"}

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


with open(PATH) as fh:
    rdr = csv.reader(fh)
    hdr = next(rdr)
    body = [r for r in rdr]

check(hdr == HEADER, f"header mismatch: {hdr}")
check(len(body) == 36, f"expected 36 rows, got {len(body)}")

rows = [dict(zip(HEADER, r)) for r in body]

for r in rows:
    check(r["forecast_date"] == "2026-09-22", "bad forecast_date")
    check(r["current_week_ending"] == "2026-09-20", "bad current_week_ending")
    check(r["horizon_week_ending"] == HWE[r["horizon"]],
          f"horizon_week_ending mismatch {r['horizon']} {r['horizon_week_ending']}")
    check(r["metric"] in ("cases", "deaths"), "bad metric")
    check(r["quantity"] in ("unreported_this_week", "late_report_fraction",
                            "still_unreported_fraction"), "bad quantity")
    if r["quantity"] == "unreported_this_week":
        check(r["horizon"] == "0", "unreported_this_week must be horizon 0")
    else:
        check(r["horizon"] in ("+1", "+2", "+3", "+4"), "bad horizon")
    vals = [float(r[c]) for c in ("median", "lo50", "hi50", "lo90", "hi90")]
    for c in ("median", "lo50", "hi50", "lo90", "hi90"):
        check(len(r[c].split(".")[1]) == 3, f"not 3 dp: {r[c]}")
    med, lo50, hi50, lo90, hi90 = vals
    check(all(0.0 <= v <= 1.0 for v in vals), f"fraction out of [0,1]: {r}")
    check(lo90 <= lo50 <= med <= hi50 <= hi90,
          f"ordering violated: {r['country']} {r['metric']} {r['quantity']} {r['horizon']} {vals}")
    check(0.0 < med < 1.0, f"median at an extreme: {r}")

countries = sorted({r["country"] for r in rows})
check(countries == ["DRC", "Uganda"], f"countries: {countries}")
for c in countries:
    check(sum(1 for r in rows if r["country"] == c) == 18, f"{c} does not have 18 rows")

anchors = {r["country"]: r["anchor_date"] for r in rows}
check(anchors == {"DRC": "2026-09-19", "Uganda": "2026-07-28"}, f"anchors: {anchors}")

for c in countries:
    for m in ("cases", "deaths"):
        sub = [r for r in rows if r["country"] == c and r["metric"] == m]
        check(len(sub) == 9, f"{c}/{m} should have 9 rows")
        u = float(next(r["median"] for r in sub if r["quantity"] == "unreported_this_week"))
        late = [float(next(r["median"] for r in sub
                           if r["quantity"] == "late_report_fraction" and r["horizon"] == f"+{k}"))
                for k in (1, 2, 3, 4)]
        still = [float(next(r["median"] for r in sub
                            if r["quantity"] == "still_unreported_fraction" and r["horizon"] == f"+{k}"))
                 for k in (1, 2, 3, 4)]
        check(abs(u - (sum(late) + still[3])) <= 0.0015,
              f"{c}/{m}: u={u} != sum(late)+still4={sum(late)+still[3]}")
        run = u
        for k in range(4):
            run -= late[k]
            check(abs(run - still[k]) <= 0.0015,
                  f"{c}/{m}: still_+{k+1} incoherent ({run} vs {still[k]})")
        for k in range(3):
            check(still[k] >= still[k + 1] - 1e-9,
                  f"{c}/{m}: still not non-increasing at +{k+1}")
        check(all(x >= 0.0 for x in late), f"{c}/{m}: negative late_report_fraction")

if fails:
    print("FAILED")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("SELF-CHECK PASSED:", PATH)
print("  36 rows, 18 per country, header OK, coherence and ordering OK,"
      " all fractions strictly inside (0,1).")
