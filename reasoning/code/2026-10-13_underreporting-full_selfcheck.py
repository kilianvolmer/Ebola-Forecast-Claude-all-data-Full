#!/usr/bin/env python3
"""
Standalone contract self-check for forecasts/underreporting/2026-10-13_full.csv.

Independent of the model script: it re-derives anchor_date and the anchor counts straight from
data/processed/DRC_numerical_data_daily.csv and then validates every requirement of the output
contract against the CSV as written on disk.

  * reporting_rate in (0,1]; underreporting_rate in [0,1); underreporting_factor >= 1
  * per metric the three quantities are the SAME distribution under the monotone transforms,
    for the median and EVERY bound, with the tails swapped (both transforms are decreasing)
  * ordering lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90
  * exactly 6 rows, header exactly as contracted, no horizon / days_from_anchor column
  * country = DRC, forecast_date = 2026-10-13, anchor_date = the re-derived anchor
  * rates to 3 dp, factor to 2 dp
  * rho_C < rho_D (cases under-ascertained more than deaths)
"""
import csv
import datetime as dt
import os

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-10-13_full.csv")
FORECAST_DATE = "2026-10-13"
CUTOFF = dt.date(2026, 10, 13)

HDR_TAIL = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
            "median",
            "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + HDR_TAIL

fails = []


def chk(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


# ---- re-derive the anchor from the series, independently of the model script --------------
anchor = None
anchor_c = anchor_d = None
with open(SRC) as fh:
    for r in csv.DictReader(fh):
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        if not c and not k:
            continue
        if dt.date.fromisoformat(r["date"]) > CUTOFF:
            continue
        anchor = r["date"]
        if c:
            anchor_c = int(c)
        if k:
            anchor_d = int(k)
print("re-derived anchor_date = %s  (cases %s, deaths %s)" % (anchor, anchor_c, anchor_d))

lines = [ln.rstrip("\n") for ln in open(CSV_OUT) if ln.strip()]
chk(lines[0] == ",".join(HEADER), "header matches the contract exactly")
chk(len(lines) - 1 == 6, "exactly 6 data rows (got %d)" % (len(lines) - 1))
chk("horizon" not in lines[0] and "days_from_anchor" not in lines[0],
    "no horizon / days_from_anchor column")

rows = list(csv.DictReader(open(CSV_OUT)))
chk(all(r["country"] == "DRC" for r in rows), "country = DRC on every row")
chk(all(r["forecast_date"] == FORECAST_DATE for r in rows), "forecast_date on every row")
chk(all(r["anchor_date"] == anchor for r in rows),
    "anchor_date = %s on every row, matching the independently re-derived anchor" % anchor)
chk(sorted({r["metric"] for r in rows}) == ["cases", "deaths"], "metrics = {cases, deaths}")
chk(sorted({r["quantity"] for r in rows}) ==
    ["reporting_rate", "underreporting_factor", "underreporting_rate"],
    "quantities = {reporting_rate, underreporting_rate, underreporting_factor}")
chk(len({(r["metric"], r["quantity"]) for r in rows}) == 6, "one row per metric x quantity")

for r in rows:
    v = [float(r[c]) for c in HDR_TAIL]
    tag = "%s/%s" % (r["metric"], r["quantity"])
    chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1)), "%-36s ascending" % tag)
    dps = {len(r[c].split(".")[1]) for c in HDR_TAIL}
    if r["quantity"] == "reporting_rate":
        chk(all(0.0 < x <= 1.0 for x in v), "%-36s in (0,1]" % tag)
        chk(dps == {3}, "%-36s 3 dp" % tag)
    elif r["quantity"] == "underreporting_rate":
        chk(all(0.0 <= x < 1.0 for x in v), "%-36s in [0,1)" % tag)
        chk(dps == {3}, "%-36s 3 dp" % tag)
    else:
        chk(all(x >= 1.0 for x in v), "%-36s >= 1" % tag)
        chk(dps == {2}, "%-36s 2 dp" % tag)

byk = {(r["metric"], r["quantity"]): r for r in rows}
rev = list(reversed(HDR_TAIL))
for m in ("cases", "deaths"):
    a, b, c3 = byk[(m, "reporting_rate")], byk[(m, "underreporting_rate")], \
        byk[(m, "underreporting_factor")]
    ok_r = ok_f = True
    for col, rcol in zip(HDR_TAIL, rev):
        p = float(a[col])
        ok_r = ok_r and abs(float(b[rcol]) - (1.0 - p)) <= 5e-4
        ok_f = ok_f and abs(float(c3[rcol]) - (1.0 / p)) <= 5e-3
    chk(ok_r, "%-7s underreporting_rate[loX]   = 1 - reporting_rate[hiX] on every bound" % m)
    chk(ok_f, "%-7s underreporting_factor[loX] = 1 / reporting_rate[hiX] on every bound" % m)
    chk(abs(float(b["median"]) - (1 - float(a["median"]))) <= 5e-4
        and abs(float(c3["median"]) - (1 / float(a["median"]))) <= 5e-3,
        "%-7s medians map to medians" % m)

mc = float(byk[("cases", "reporting_rate")]["median"])
md = float(byk[("deaths", "reporting_rate")]["median"])
chk(mc < md, "rho_C %.3f < rho_D %.3f (cases under-ascertained more than deaths)" % (mc, md))

print("\n%s  (%d failure(s))"
      % ("ALL CHECKS PASSED" if not fails else "CHECKS FAILED", len(fails)))
for m in fails:
    print("   - " + m)
raise SystemExit(1 if fails else 0)
