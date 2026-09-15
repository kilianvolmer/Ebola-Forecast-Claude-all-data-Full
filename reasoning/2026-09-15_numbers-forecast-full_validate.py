#!/usr/bin/env python3
"""
Independent validator for forecasts/numbers/2026-09-15_full.csv.

Re-reads the written CSV and re-derives both anchors, both anchor weeks and the
four horizon dates straight from the repository, WITHOUT importing the fit or
model scripts and without reading the frame JSON.  Prints VALIDATION PASS/FAIL.
"""
import csv
import json
import datetime as dt
import os
import re

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV = os.path.join(REPO, "forecasts/numbers/2026-09-15_full.csv")
FORECAST_DATE = dt.date(2026, 9, 15)

fails = []


def chk(cond, msg):
    if not cond:
        fails.append(msg)


# ---------------------------------------------------------------- anchors
cum = {}
with open(os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")) as fh:
    for row in csv.DictReader(fh):
        c, k = row["national_cumulative_confirmed_cases"].strip(), \
               row["national_cumulative_confirmed_deaths"].strip()
        if c and k:
            cum[dt.date.fromisoformat(row["date"])] = (int(c), int(k))
dts = sorted(cum)
DRC_ANCHOR = dts[-1]
DRC_C, DRC_D = cum[DRC_ANCHOR]
prev7 = DRC_ANCHOR - dt.timedelta(days=7)
prev14 = DRC_ANCHOR - dt.timedelta(days=14)
wk_c = DRC_C - cum[prev7][0]
wk_d = DRC_D - cum[prev7][1]
pwk_c = cum[prev7][0] - cum[prev14][0]
print(f"DRC anchor {DRC_ANCHOR} ({DRC_ANCHOR.strftime('%A')})  {DRC_C} cases / {DRC_D} deaths"
      f"   anchor week {wk_c} cases / {wk_d} deaths (previous week {pwk_c})")
chk(all((b - a).days == 1 for a, b in zip(dts[-8:], dts[-7:])),
    "anchor week is not seven consecutive daily report-days")

snap = list(csv.DictReader(
    open(os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_numerical_values.csv"))))[-1]
UG_ANCHOR = dt.date.fromisoformat(snap["date"])
UG_C, UG_D = int(snap["cumulative_confirmed_cases"]), int(snap["cumulative_deaths"])
print(f"Uganda anchor {UG_ANCHOR}  {UG_C} cases / {UG_D} deaths")

# independent reconciliation of the DRC anchor against the INSP narration
spread = json.load(open(os.path.join(REPO, "data/spread-summaries/spread_summary.json")))
txt = [r for r in spread if r.get("location") == "DRC"
       and r.get("location_level") == "country"][0]["spread_description"]
m = re.search(r"situation report N[°o]\s*0*(\d+)\s*for the reporting day of\s*12 September 2026"
              r"(.{0,1500}?)cumulative total to ([\d,]+) confirmed cases and ([\d,]+) confirmed deaths",
              txt, re.S)
chk(m is not None, "no INSP narration found for the anchor date")
if m:
    nc, nd = int(m.group(3).replace(",", "")), int(m.group(4).replace(",", ""))
    print(f"  INSP SitRep n{m.group(1)} for 12 September 2026: {nc} cases / {nd} deaths")
    chk(nc == DRC_C and nd == DRC_D, "anchor does not reconcile with the INSP narration")

# ---------------------------------------------------------------- horizons
d = FORECAST_DATE
while d.weekday() != 6:
    d += dt.timedelta(days=1)
H = [d + dt.timedelta(days=7 * i) for i in range(4)]
chk(all(x.weekday() == 6 for x in H), "horizons are not Sundays")
chk(H[0] >= FORECAST_DATE, "first horizon is before forecast_date")
print("horizons: " + ", ".join(str(x) for x in H))

# ---------------------------------------------------------------- the CSV
rows = list(csv.DictReader(open(CSV)))
HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
chk(list(rows[0].keys()) == HEADER, f"header mismatch: {list(rows[0].keys())}")
chk(len(rows) == 32, f"row count {len(rows)} != 32")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r["country"] == c) == 16, f"{c} does not have 16 rows")
chk({r["country"] for r in rows} == {"DRC", "Uganda"}, "unexpected country set")
chk({r["metric"] for r in rows} == {"cases", "deaths"}, "unexpected metric set")
chk({r["type"] for r in rows} == {"new", "cumulative"}, "unexpected type set")
chk({r["horizon"] for r in rows} == {"+1", "+2", "+3", "+4"}, "unexpected horizon set")
chk(len({(r["country"], r["metric"], r["type"], r["horizon"]) for r in rows}) == 32,
    "duplicate country x metric x type x horizon key")

ANCH = {"DRC": (DRC_ANCHOR, DRC_C, DRC_D), "Uganda": (UG_ANCHOR, UG_C, UG_D)}
for r in rows:
    chk(r["forecast_date"] == str(FORECAST_DATE), "forecast_date wrong")
    a = ANCH[r["country"]][0]
    chk(r["anchor_date"] == str(a), f"{r['country']} anchor_date wrong")
    hd = H[int(r["horizon"][1:]) - 1]
    chk(r["horizon_date"] == str(hd), f"{r['country']} {r['horizon']} horizon_date wrong")
    chk(int(r["days_from_anchor"]) == (hd - a).days,
        f"{r['country']} {r['horizon']} days_from_anchor wrong")
    v = [int(r["lo90"]), int(r["lo50"]), int(r["median"]), int(r["hi50"]), int(r["hi90"])]
    chk(all(x >= 0 for x in v), f"negative value {r['country']} {r['metric']} {r['type']} {r['horizon']}")
    chk(v == sorted(v), f"ordering {r['country']} {r['metric']} {r['type']} {r['horizon']}")

# consistency, monotonicity and widening
for country in ("DRC", "Uganda"):
    anchor_date, ac, ad = ANCH[country]
    for metric, anchor in (("cases", ac), ("deaths", ad)):
        nw = sorted([r for r in rows if r["country"] == country and r["metric"] == metric
                     and r["type"] == "new"], key=lambda r: r["horizon"])
        cu = sorted([r for r in rows if r["country"] == country and r["metric"] == metric
                     and r["type"] == "cumulative"], key=lambda r: r["horizon"])
        run = anchor
        pw50 = pw90 = -1
        prev_med = anchor
        for i in range(4):
            run += int(nw[i]["median"])
            chk(int(cu[i]["median"]) == run,
                f"{country} {metric}: cumulative median != anchor + sum(new medians) at +{i+1}")
            chk(int(cu[i]["lo90"]) >= anchor,
                f"{country} {metric}: cumulative lo90 < anchor at +{i+1}")
            chk(int(cu[i]["median"]) >= prev_med,
                f"{country} {metric}: cumulative median decreases at +{i+1}")
            prev_med = int(cu[i]["median"])
            w50 = int(cu[i]["hi50"]) - int(cu[i]["lo50"])
            w90 = int(cu[i]["hi90"]) - int(cu[i]["lo90"])
            chk(w50 >= pw50, f"{country} {metric}: cumulative 50% band narrows at +{i+1}")
            chk(w90 >= pw90, f"{country} {metric}: cumulative 90% band narrows at +{i+1}")
            chk(w90 >= w50, f"{country} {metric}: 90% band not wider than 50% at +{i+1}")
            pw50, pw90 = w50, w90
        # a live hazard must not be displayed with zero upside
        if country == "Uganda":
            for i in range(4):
                chk(int(nw[i]["hi90"]) >= 1,
                    f"Uganda {metric}: new hi90 == 0 at +{i+1} (zero upside on a live hazard)")

# implied CFR on the median path must stay in the data-supported band
cc = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
             and r["type"] == "cumulative"], key=lambda r: r["horizon"])
dd = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
             and r["type"] == "cumulative"], key=lambda r: r["horizon"])
nc = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
             and r["type"] == "new"], key=lambda r: r["horizon"])
nd = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
             and r["type"] == "new"], key=lambda r: r["horizon"])
print(f"\nanchor cumulative CFR {DRC_D / DRC_C:.2%}; anchor-week marginal "
      f"deaths/case {wk_d / wk_c:.4f}")
for i in range(4):
    f = int(dd[i]["median"]) / int(cc[i]["median"])
    k = int(nd[i]["median"]) / int(nc[i]["median"])
    blk = (H[i] - DRC_ANCHOR).days - (0 if i == 0 else (H[i - 1] - DRC_ANCHOR).days)
    print(f"  +{i+1} {H[i]}  block {blk} d   cum CFR {f:.2%}   marginal kappa {k:.3f}"
          f"   weekly-equivalent new cases {int(nc[i]['median']) * 7 / blk:.0f}"
          f"   (anchor week {wk_c})")
    chk(0.40 <= f <= 0.55, f"implied cumulative CFR {f:.2%} outside 40-55% at +{i+1}")
    chk(0.34 <= k <= 0.62, f"marginal kappa {k:.3f} outside 0.34-0.62 at +{i+1}")

# the +1 block is 8 days because the anchor is a Saturday
chk((H[0] - DRC_ANCHOR).days == 8, "the +1 DRC block is not 8 days")

print("\n" + ("VALIDATION PASS" if not fails else "VALIDATION FAIL"))
for f in fails:
    print("  - " + f)
