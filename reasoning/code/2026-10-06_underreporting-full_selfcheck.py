#!/usr/bin/env python3
"""
Standalone contract self-check for forecasts/underreporting/2026-10-06_full.csv.

Re-derives the anchor independently from data/processed/DRC_numerical_data_daily.csv and
validates every requirement of the output contract:
  * reporting_rate in (0,1]; underreporting_rate in [0,1); underreporting_factor >= 1
  * per metric the three quantities are the SAME distribution under the monotone transforms,
    for the median and EVERY bound (the transforms are decreasing, so the bounds swap)
  * ordering lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90
  * exactly 6 rows; header matches exactly; no horizon / days_from_anchor column
  * country = DRC, forecast_date = 2026-10-06, anchor_date = the re-derived anchor
  * rates to 3 dp, factor to 2 dp
  * case reporting rate < death reporting rate (the justified case/death difference)
"""
import csv
import datetime as dt
import os

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-10-06_full.csv")
FORECAST_DATE = "2026-10-06"
CUTOFF_DATE = dt.date(2026, 10, 6)

HDR_TAIL = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
            "median",
            "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + HDR_TAIL

# ---- independently re-derive the anchor ------------------------------------------------
anchor = None
anchor_c = anchor_d = None
with open(SRC) as fh:
    for r in csv.DictReader(fh):
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        if not c and not k:
            continue
        if dt.date.fromisoformat(r["date"]) <= CUTOFF_DATE:
            anchor, anchor_c, anchor_d = r["date"], c, k
print("re-derived anchor_date = %s  (cases %s, deaths %s)" % (anchor, anchor_c, anchor_d))

fails = []


def chk(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


with open(CSV_OUT) as fh:
    lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
chk(lines[0] == ",".join(HEADER), "header matches the required contract exactly")
chk(len(lines) - 1 == 6, "6 data rows (got %d)" % (len(lines) - 1))
chk("horizon" not in lines[0] and "days_from_anchor" not in lines[0],
    "no horizon / days_from_anchor column")

rows = list(csv.DictReader(open(CSV_OUT)))
chk(all(r["country"] == "DRC" for r in rows), "country = DRC on every row")
chk(all(r["forecast_date"] == FORECAST_DATE for r in rows), "forecast_date on every row")
chk(all(r["anchor_date"] == anchor for r in rows),
    "anchor_date = %s on every row (re-derived from the series)" % anchor)
chk(sorted({r["metric"] for r in rows}) == ["cases", "deaths"], "metrics = {cases, deaths}")
chk(sorted({r["quantity"] for r in rows}) ==
    ["reporting_rate", "underreporting_factor", "underreporting_rate"],
    "quantities = the three required")
chk(len({(r["metric"], r["quantity"]) for r in rows}) == 6, "one row per metric x quantity")

for r in rows:
    v = [float(r[c]) for c in HDR_TAIL]
    tag = "%s/%s" % (r["metric"], r["quantity"])
    chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1)), "%-36s ascending" % tag)
    if r["quantity"] == "reporting_rate":
        chk(all(0.0 < x <= 1.0 for x in v), "%-36s in (0,1]" % tag)
        chk(all(len(r[c].split(".")[1]) == 3 for c in HDR_TAIL), "%-36s 3 dp" % tag)
    elif r["quantity"] == "underreporting_rate":
        chk(all(0.0 <= x < 1.0 for x in v), "%-36s in [0,1)" % tag)
        chk(all(len(r[c].split(".")[1]) == 3 for c in HDR_TAIL), "%-36s 3 dp" % tag)
    else:
        chk(all(x >= 1.0 for x in v), "%-36s >= 1" % tag)
        chk(all(len(r[c].split(".")[1]) == 2 for c in HDR_TAIL), "%-36s 2 dp" % tag)

byk = {(r["metric"], r["quantity"]): r for r in rows}
rev = list(reversed(HDR_TAIL))
for metric in ("cases", "deaths"):
    a, b, c3 = (byk[(metric, q)] for q in
                ("reporting_rate", "underreporting_rate", "underreporting_factor"))
    ok_r = all(abs(float(b[rc]) - (1.0 - float(a[co]))) <= 5e-4
               for co, rc in zip(HDR_TAIL, rev))
    ok_f = all(abs(float(c3[rc]) - (1.0 / float(a[co]))) <= 5e-3
               for co, rc in zip(HDR_TAIL, rev))
    chk(ok_r, "%-7s underreporting_rate   = 1 - reporting_rate, bounds swapped" % metric)
    chk(ok_f, "%-7s underreporting_factor = 1 / reporting_rate, bounds swapped" % metric)
    chk(abs(float(b["median"]) - (1.0 - float(a["median"]))) <= 5e-4
        and abs(float(c3["median"]) - (1.0 / float(a["median"]))) <= 5e-3,
        "%-7s medians map to medians" % metric)

mc = float(byk[("cases", "reporting_rate")]["median"])
md = float(byk[("deaths", "reporting_rate")]["median"])
chk(mc < md, "cases under-ascertained more than deaths (%.3f < %.3f)" % (mc, md))

print("\n%s  (%d failure(s))"
      % ("ALL SELF-CHECKS PASSED" if not fails else "SELF-CHECK FAILED", len(fails)))
for m in fails:
    print("   - " + m)
raise SystemExit(1 if fails else 0)
