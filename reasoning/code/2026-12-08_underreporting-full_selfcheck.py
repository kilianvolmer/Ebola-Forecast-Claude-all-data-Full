#!/usr/bin/env python3
"""Re-read forecasts/underreporting/2026-12-08_full.csv and validate every contract rule.

Nothing here is taken on trust from the model script: the CSV is parsed from disk and the
anchor is re-derived from data/processed/DRC_numerical_data_daily.csv.
"""
import csv
import datetime as dt
import os

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-12-08_full.csv")
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
PREV = os.path.join(REPO, "forecasts", "underreporting", "2026-12-01_full.csv")
CUTOFF = dt.date(2026, 12, 8)

HDR = ("forecast_date,anchor_date,country,metric,quantity,"
       "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
       "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")

ok = True


def chk(cond, msg):
    global ok
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        ok = False


with open(CSV) as fh:
    lines = [l.rstrip("\n") for l in fh if l.strip()]
chk(lines[0] == HDR, "header matches the contract exactly")
with open(PREV) as fh:
    prev_hdr = fh.readline().rstrip("\n")
chk(lines[0] == prev_hdr, "header is byte-identical to the previous round's CSV")
chk(len(lines) == 7, "exactly 6 data rows + header (got %d data rows)" % (len(lines) - 1))

rows = list(csv.DictReader(open(CSV)))
cols = HDR.split(",")[5:]

# anchor re-derived from the series
series = []
for r in csv.DictReader(open(SRC)):
    c = r["national_cumulative_confirmed_cases"].strip()
    k = r["national_cumulative_confirmed_deaths"].strip()
    if (c or k) and dt.date.fromisoformat(r["date"]) <= CUTOFF:
        series.append((r["date"], c, k))
anchor = series[-1][0]
chk(anchor == "2026-12-05", "anchor_date re-derived from the series = %s" % anchor)
chk(series[-1][1] == "12758" and series[-1][2] == "6332",
    "anchor values 12,758 cases / 6,332 deaths come from the series")

chk(all(r["forecast_date"] == "2026-12-08" for r in rows), "forecast_date = 2026-12-08")
chk(all(r["anchor_date"] == anchor for r in rows), "anchor_date = %s on every row" % anchor)
chk(all(r["country"] == "DRC" for r in rows), "country = DRC on every row")
chk(sorted(set(r["metric"] for r in rows)) == ["cases", "deaths"], "metrics = cases, deaths")
chk(sorted(set(r["quantity"] for r in rows))
    == ["reporting_rate", "underreporting_factor", "underreporting_rate"],
    "quantities = reporting_rate, underreporting_rate, underreporting_factor")
chk("horizon" not in HDR and "days_from_anchor" not in HDR,
    "no horizon / days_from_anchor columns (present-state nowcast)")

idx = {(r["metric"], r["quantity"]): r for r in rows}
for metric in ("cases", "deaths"):
    rr = [float(idx[(metric, "reporting_rate")][c]) for c in cols]
    ur = [float(idx[(metric, "underreporting_rate")][c]) for c in cols]
    uf = [float(idx[(metric, "underreporting_factor")][c]) for c in cols]
    chk(all(0.0 < v <= 1.0 for v in rr), "%s: reporting_rate in (0,1] on every column" % metric)
    chk(all(0.0 <= v < 1.0 for v in ur), "%s: underreporting_rate in [0,1)" % metric)
    chk(all(v >= 1.0 for v in uf), "%s: underreporting_factor >= 1" % metric)
    for name, v in (("reporting_rate", rr), ("underreporting_rate", ur),
                    ("underreporting_factor", uf)):
        chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1)),
            "%s/%s: lo90 <= ... <= median <= ... <= hi90" % (metric, name))
    n = len(cols) - 1                                  # 18
    chk(all(abs(ur[i] - (1.0 - rr[n - i])) < 5e-4 for i in range(len(cols))),
        "%s: underreporting_rate[i] = 1 - reporting_rate[18-i] on all 19 columns" % metric)
    chk(all(abs(uf[i] - (1.0 / rr[n - i])) < 5e-3 for i in range(len(cols))),
        "%s: underreporting_factor[i] = 1 / reporting_rate[18-i] on all 19 columns" % metric)
    # decimal places
    chk(all(len(idx[(metric, q)][c].split(".")[1]) == 3
            for q in ("reporting_rate", "underreporting_rate") for c in cols),
        "%s: rates printed to 3 dp" % metric)
    chk(all(len(idx[(metric, "underreporting_factor")][c].split(".")[1]) == 2 for c in cols),
        "%s: factor printed to 2 dp" % metric)

rr_c = float(idx[("cases", "reporting_rate")]["median"])
rr_d = float(idx[("deaths", "reporting_rate")]["median"])
chk(rr_c < rr_d, "case reporting rate (%.3f) below death reporting rate (%.3f), as the"
                 " mechanism requires" % (rr_c, rr_d))

prev = {(r["metric"], r["quantity"]): r for r in csv.DictReader(open(PREV))}
print("\n  movement against 2026-12-01 (anchor 2026-11-29):")
for metric in ("cases", "deaths"):
    for q in ("reporting_rate", "underreporting_factor"):
        print("    %-6s %-22s %s -> %s  (90%%: %s-%s -> %s-%s)"
              % (metric, q, prev[(metric, q)]["median"], idx[(metric, q)]["median"],
                 prev[(metric, q)]["lo90"], prev[(metric, q)]["hi90"],
                 idx[(metric, q)]["lo90"], idx[(metric, q)]["hi90"]))

print("\nSELF-CHECK %s" % ("PASSED" if ok else "FAILED"))
raise SystemExit(0 if ok else 1)
