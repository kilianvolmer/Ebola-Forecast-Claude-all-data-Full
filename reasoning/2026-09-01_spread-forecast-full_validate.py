#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Independent self-check of forecasts/spread/2026-09-01_full.csv.

Re-reads the published CSV from disk (it does not import the model) and checks
every constraint the task states, plus the frame values against the in-repo
evidence files.
"""

import csv
import datetime
import os
import sys

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV_PATH = os.path.join(REPO, "forecasts/spread/2026-09-01_full.csv")

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
          "neighbour_country", "event", "horizon", "horizon_date", "probability"]
NEIGHBOURS = {"Uganda", "South Sudan", "Rwanda", "Kenya", "Burundi",
              "Central African Republic", "Republic of the Congo", "Tanzania",
              "Zambia", "Angola"}
EVENTS = ["imported_case", "local_transmission"]
HORIZONS = ["+1", "+2", "+3", "+4"]
HDATES = ["2026-09-06", "2026-09-13", "2026-09-20", "2026-09-27"]
FORECAST_DATE = "2026-09-01"
ANCHOR_DATE = "2026-08-30"
SOURCES = "DRC"

fails = []


def chk(cond, msg):
    print(("  OK   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


with open(CSV_PATH) as fh:
    rdr = csv.reader(fh)
    hdr = next(rdr)
    rows = [r for r in rdr]

print("== structure ==")
chk(hdr == HEADER, "header matches the required column order")
chk(len(rows) == 88, "88 data rows (10 neighbours x 2 events x 4 horizons + 8 "
                     "aggregate) -- got %d" % len(rows))

rec = {}
for r in rows:
    fd, ad, dfa, src, nb, ev, hz, hd, p = r
    chk_key = (nb, ev, hz)
    if chk_key in rec:
        fails.append("duplicate row %s" % (chk_key,))
    rec[chk_key] = float(p)
    if fd != FORECAST_DATE or ad != ANCHOR_DATE or src != SOURCES:
        fails.append("frame mismatch in row %s" % r)
    k = HORIZONS.index(hz)
    if hd != HDATES[k]:
        fails.append("horizon_date mismatch %s" % r)
    want = (datetime.date.fromisoformat(hd)
            - datetime.date.fromisoformat(ANCHOR_DATE)).days
    if int(dfa) != want:
        fails.append("days_from_anchor mismatch %s" % r)
    if len(p.split(".")[-1]) != 2:
        fails.append("probability not 2 dp: %s" % r)

chk(not [f for f in fails if "frame" in f or "mismatch" in f or "duplicate" in f
         or "2 dp" in f],
    "forecast_date / anchor_date / source_countries / horizon_date / "
    "days_from_anchor / 2-dp formatting consistent on all rows")

names = {r[4] for r in rows}
chk(names == NEIGHBOURS | {"ANY_NEIGHBOUR"},
    "neighbour set is exactly the 10 targets plus ANY_NEIGHBOUR")
chk("DRC" not in names and "DR Congo" not in names and
    "Democratic Republic of the Congo" not in names,
    "the affected source country never appears as a neighbour_country row")
chk("France" not in names and "Germany" not in names,
    "non-adjacent imported/medevac countries excluded")
for nb in sorted(names):
    n = sum(1 for r in rows if r[4] == nb)
    chk(n == 8, "%s has exactly 8 rows" % nb)

print("== range ==")
bad = [(k, v) for k, v in rec.items() if not (0.0 <= v <= 1.0)]
chk(not bad, "every probability lies in [0, 1]")
extreme = [(k, v) for k, v in rec.items() if v <= 0.0 or v >= 1.0]
chk(not extreme, "no probability is exactly 0.00 or 1.00 (interior values)")

print("== monotonicity across +1 -> +4 ==")
ok = True
for nb in sorted(names):
    for ev in EVENTS:
        vals = [rec[(nb, ev, h)] for h in HORIZONS]
        if any(vals[i] > vals[i + 1] for i in range(3)):
            ok = False
            print("     non-monotone: %s / %s -> %s" % (nb, ev, vals))
chk(ok, "cumulative probabilities are non-decreasing for every neighbour x event")

print("== local_transmission <= imported_case ==")
ok = True
for nb in sorted(names):
    for h in HORIZONS:
        if rec[(nb, "local_transmission", h)] > rec[(nb, "imported_case", h)]:
            ok = False
            print("     violation: %s %s" % (nb, h))
chk(ok, "local_transmission <= imported_case at every neighbour x horizon")

print("== ANY_NEIGHBOUR bounds ==")
ok = True
for ev in EVENTS:
    for h in HORIZONS:
        ps = [rec[(nb, ev, h)] for nb in NEIGHBOURS]
        any_p = rec[("ANY_NEIGHBOUR", ev, h)]
        lo, hi = max(ps), min(1.0, sum(ps))
        good = lo - 1e-9 <= any_p <= hi + 1e-9
        if not good:
            ok = False
        print("     %-18s %s  max %.2f <= ANY %.2f <= sum %.2f   %s"
              % (ev, h, lo, any_p, hi, "ok" if good else "VIOLATION"))
chk(ok, "max_i p_i <= ANY_NEIGHBOUR <= sum_i p_i for every event x horizon")

print("== frame values against the in-repo evidence ==")
with open(os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")) as fh:
    ser = {r["date"]: r["national_cumulative_confirmed_cases"]
           for r in csv.DictReader(fh)}
chk(ser.get("2026-08-28") == "5945",
    "clean DRC daily series row 2026-08-28 = 5,945 confirmed (GitHub-sourced)")
chk(ser.get("2026-08-09") == "4381",
    "clean DRC daily series row 2026-08-09 = 4,381 confirmed (window base)")
with open(os.path.join(REPO,
          "data/processed/uganda/numerical_data_uganda_cases.csv")) as fh:
    ug = list(csv.DictReader(fh))
last_ug = max(r["date"] for r in ug if int(r["new_confirmed_cases"]) > 0)
chk(last_ug == "2026-06-21",
    "Uganda's last new confirmed case in the in-repo series is 2026-06-21")
chk(ug[-1]["cumulative_confirmed_cases"] == "20",
    "Uganda's cumulative confirmed cases flat at 20 to the dashboard as-of date")
chk(datetime.date.fromisoformat(ANCHOR_DATE).strftime("%A") == "Sunday"
    and all(datetime.date.fromisoformat(d).strftime("%A") == "Sunday"
            for d in HDATES),
    "anchor and all four horizon dates fall on the outbreak's Sunday "
    "reporting week-ending")
chk(datetime.date.fromisoformat(HDATES[0])
    >= datetime.date.fromisoformat(FORECAST_DATE),
    "the first horizon is the first week-ending on/after forecast_date")

print()
if fails:
    print("SELF-CHECK FAILED (%d):" % len(fails))
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("SELF-CHECK PASSED -- all constraints satisfied.")
