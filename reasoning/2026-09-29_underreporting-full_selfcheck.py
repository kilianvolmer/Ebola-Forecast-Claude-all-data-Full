#!/usr/bin/env python3
"""
2026-09-29 underreporting nowcast -- self-check of forecasts/underreporting/2026-09-29_full.csv.

Checks, exactly as the task's self-check asks:
  1. header matches the required contract exactly
  2. 6 rows = 1 country (DRC) x 2 metrics x 3 quantities
  3. reporting_rate in (0,1]; underreporting_rate in [0,1); underreporting_factor >= 1
  4. ascending order lo90 <= lo80 <= ... <= lo10 <= median <= hi10 <= ... <= hi90 on every row
  5. per metric the three quantities are the SAME distribution under the monotone transforms
     rr -> 1-rr and rr -> 1/rr, with the bounds swapped (median->median, lo90<->hi90, ...)
  6. rates to 3 dp, factor to 2 dp
  7. anchor_date is the latest date <= the cutoff on which the DRC series reports either
     cumulative confirmed cases or cumulative confirmed deaths, and the anchor values match
"""
import csv
import datetime as dt
import os

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-09-29_full.csv")
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
CUTOFF = dt.date(2026, 9, 29)

HDR = ("forecast_date,anchor_date,country,metric,quantity,"
       "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
       "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")

fails = []


def chk(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


with open(CSV_OUT) as fh:
    lines = [ln.rstrip("\n") for ln in fh if ln.strip()]

print("=== header and shape ===")
chk(lines[0] == HDR, "header matches the required contract exactly")
chk(len(lines) - 1 == 6, "6 data rows (got %d)" % (len(lines) - 1))

rows = list(csv.DictReader(open(CSV_OUT)))
cols = HDR.split(",")[5:]

chk(all(r["country"] == "DRC" for r in rows), "country is DRC on every row")
chk(sorted({r["metric"] for r in rows}) == ["cases", "deaths"],
    "metrics are exactly {cases, deaths}")
chk(sorted({r["quantity"] for r in rows}) ==
    ["reporting_rate", "underreporting_factor", "underreporting_rate"],
    "quantities are exactly the three required")
chk(len({(r["metric"], r["quantity"]) for r in rows}) == 6, "one row per metric x quantity")
chk(all(r["forecast_date"] == "2026-09-29" for r in rows), "forecast_date = 2026-09-29")
chk("horizon" not in HDR and "days_from_anchor" not in HDR,
    "no horizon / days_from_anchor columns (present-state nowcast)")

print("\n=== anchor ===")
series = []
with open(SRC) as fh:
    for r in csv.DictReader(fh):
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        if c or k:
            series.append((r["date"], c, k))
cand = [x for x in series if dt.date.fromisoformat(x[0]) <= CUTOFF]
expected_anchor = cand[-1][0]
chk(all(r["anchor_date"] == expected_anchor for r in rows),
    "anchor_date = %s on every row (latest date <= cutoff with a cumulative value)"
    % expected_anchor)
print("        anchor values from the series: %s confirmed cases, %s confirmed deaths"
      % (cand[-1][1], cand[-1][2]))

print("\n=== ranges, ordering and decimal places ===")
for r in rows:
    vals = [float(r[c]) for c in cols]
    tag = "%s/%s" % (r["metric"], r["quantity"])
    chk(all(vals[i] <= vals[i + 1] + 1e-12 for i in range(len(vals) - 1)),
        "%-34s ascending lo90 <= ... <= median <= ... <= hi90" % tag)
    if r["quantity"] == "reporting_rate":
        chk(all(0.0 < v <= 1.0 for v in vals), "%-34s all values in (0,1]" % tag)
        chk(all(len(r[c].split(".")[1]) == 3 for c in cols), "%-34s 3 decimal places" % tag)
    elif r["quantity"] == "underreporting_rate":
        chk(all(0.0 <= v < 1.0 for v in vals), "%-34s all values in [0,1)" % tag)
        chk(all(len(r[c].split(".")[1]) == 3 for c in cols), "%-34s 3 decimal places" % tag)
    else:
        chk(all(v >= 1.0 for v in vals), "%-34s all values >= 1" % tag)
        chk(all(len(r[c].split(".")[1]) == 2 for c in cols), "%-34s 2 decimal places" % tag)

print("\n=== coherence of the three quantities per metric ===")
idx = {(r["metric"], r["quantity"]): r for r in rows}
rev = list(reversed(cols))
for metric in ("cases", "deaths"):
    rr = idx[(metric, "reporting_rate")]
    ur = idx[(metric, "underreporting_rate")]
    uf = idx[(metric, "underreporting_factor")]
    ok_r = ok_f = True
    for c, cr in zip(cols, rev):
        p = float(rr[c])
        ok_r &= abs(float(ur[cr]) - (1.0 - p)) <= 5e-4
        ok_f &= abs(float(uf[cr]) - (1.0 / p)) <= 5e-3
    chk(ok_r, "%-7s underreporting_rate   = 1 - reporting_rate with bounds swapped" % metric)
    chk(ok_f, "%-7s underreporting_factor = 1 / reporting_rate with bounds swapped" % metric)
    chk(abs(float(ur["median"]) - (1.0 - float(rr["median"]))) <= 5e-4
        and abs(float(uf["median"]) - (1.0 / float(rr["median"]))) <= 5e-3,
        "%-7s medians map to medians" % metric)

print("\n=== case / death separation ===")
rc = float(idx[("cases", "reporting_rate")]["median"])
rd = float(idx[("deaths", "reporting_rate")]["median"])
chk(rc < rd, "cases are under-ascertained more than deaths (rho_C %.3f < rho_D %.3f)" % (rc, rd))

print("\n%s  (%d failure(s))" % ("ALL CHECKS PASSED" if not fails else "CHECKS FAILED",
                                 len(fails)))
for m in fails:
    print("   - " + m)
