#!/usr/bin/env python3
"""
Independent validator for forecasts/numbers/2026-09-08_full.csv.

Re-derives both anchors, the horizon dates and the anchor-week case/death
totals straight from the repository, WITHOUT importing the fit or model
scripts, then re-checks every structural and calibration property.
"""
import csv
import json
import os
import re
import datetime as dt

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV = os.path.join(REPO, "forecasts/numbers/2026-09-08_full.csv")
FORECAST_DATE = dt.date(2026, 9, 8)

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


# ---------------------------------------------------------------- 1. header
with open(CSV) as fh:
    raw = fh.read().splitlines()
check(raw[0] == ",".join(HEADER), f"header mismatch: {raw[0]}")
rows = list(csv.DictReader(open(CSV)))
check(len(rows) == 32, f"expected 32 rows, got {len(rows)}")

# ------------------------------------------------- 2. anchors, from the repo
cum = {}
with open(os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")) as fh:
    for r in csv.DictReader(fh):
        c, k = (r["national_cumulative_confirmed_cases"].strip(),
                r["national_cumulative_confirmed_deaths"].strip())
        if c and k:
            cum[dt.date.fromisoformat(r["date"])] = (int(c), int(k))
d_anchor = max(cum)
d_cases, d_deaths = cum[d_anchor]
print(f"DRC anchor re-derived from the processed CSV: {d_anchor} "
      f"{d_cases} cases / {d_deaths} deaths (CFR {d_deaths/d_cases:.4%})")

# cross-check the anchor against the INSP SitRep narration in spread_summary
spread = json.load(open(os.path.join(REPO, "data/spread-summaries/spread_summary.json")))
txt = [r for r in spread if r.get("location") == "DRC"
       and r.get("location_level") == "country"][0]["spread_description"]
m = re.search(r"situation report N[°o]\s*0*114\b.{0,900}?national cumulative reaches\s+"
              r"([\d,]+)\s+confirmed cases and\s+([\d,]+)\s+confirmed deaths", txt, re.S)
check(m is not None, "INSP SitRep n114 not found in spread_summary.json")
if m:
    sc, sd_ = int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))
    print(f"  INSP SitRep n114 (reporting day 5 September 2026): {sc} / {sd_}")
    check((sc, sd_) == (d_cases, d_deaths),
          f"anchor disagrees with INSP n114: CSV {d_cases}/{d_deaths} vs {sc}/{sd_}")

# metadata provenance
meta = json.load(open(os.path.join(REPO,
                 "data/processed/DRC_numerical_data_daily_metadata.json")))
gh = meta["github"]["files"]
check(gh["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]["latest_value"] == d_cases,
      "GitHub mirror case total disagrees with the anchor")
check(gh["insp_sitrep__national_cumulative_confirmed_deaths__daily.csv"]["latest_value"] == d_deaths,
      "GitHub mirror death total disagrees with the anchor")
print(f"  INRB-UMIE/BDBV2026-Data mirror latest: "
      f"{gh['insp_sitrep__national_cumulative_confirmed_cases__daily.csv']['latest_date']} "
      f"{gh['insp_sitrep__national_cumulative_confirmed_cases__daily.csv']['latest_value']} / "
      f"{gh['insp_sitrep__national_cumulative_confirmed_deaths__daily.csv']['latest_value']}")

snap = list(csv.DictReader(open(os.path.join(
    REPO, "data/processed/uganda/numerical_data_uganda_numerical_values.csv"))))[-1]
u_anchor = dt.date.fromisoformat(snap["date"])
u_cases = int(snap["cumulative_confirmed_cases"])
u_deaths = int(snap["cumulative_deaths"])
print(f"Uganda anchor re-derived: {u_anchor} {u_cases} cases / {u_deaths} deaths")

# ------------------------------------------------------------- 3. horizons
h, d = [], FORECAST_DATE
while d.weekday() != 6:
    d += dt.timedelta(days=1)
for i in range(4):
    h.append(d + dt.timedelta(days=7 * i))
print("Horizons re-derived (Sunday week-endings on/after forecast_date): " +
      ", ".join(x.isoformat() for x in h))

ANCH = {"DRC": (d_anchor, d_cases, d_deaths), "Uganda": (u_anchor, u_cases, u_deaths)}

# --------------------------------------------------------- 4. row structure
for r in rows:
    check(r["forecast_date"] == FORECAST_DATE.isoformat(), f"bad forecast_date {r}")
    check(r["metric"] in ("cases", "deaths"), f"bad metric {r['metric']}")
    check(r["type"] in ("new", "cumulative"), f"bad type {r['type']}")
    check(r["horizon"] in ("+1", "+2", "+3", "+4"), f"bad horizon {r['horizon']}")
    country = r["country"]
    check(country in ANCH, f"unexpected country {country}")
    a = ANCH[country][0]
    check(r["anchor_date"] == a.isoformat(), f"bad anchor_date for {country}")
    i = int(r["horizon"][1:]) - 1
    check(r["horizon_date"] == h[i].isoformat(),
          f"bad horizon_date {r['horizon_date']} at {r['horizon']}")
    check(int(r["days_from_anchor"]) == (h[i] - a).days,
          f"days_from_anchor mismatch {country} {r['horizon']}")
    v = [int(r["lo90"]), int(r["lo50"]), int(r["median"]), int(r["hi50"]), int(r["hi90"])]
    check(all(x >= 0 for x in v), f"negative value {r}")
    check(v == sorted(v), f"ordering violated {country} {r['metric']} {r['type']} "
                          f"{r['horizon']} {v}")

# --------------------------------------- 5. per-group counts, widths, identity
for country in ("DRC", "Uganda"):
    sub = [r for r in rows if r["country"] == country]
    check(len(sub) == 16, f"{country} has {len(sub)} rows")
    a, ac, ad = ANCH[country]
    for metric, anchor in (("cases", ac), ("deaths", ad)):
        nw = sorted([r for r in sub if r["metric"] == metric and r["type"] == "new"],
                    key=lambda r: r["horizon"])
        cu = sorted([r for r in sub if r["metric"] == metric and r["type"] == "cumulative"],
                    key=lambda r: r["horizon"])
        check(len(nw) == 4 and len(cu) == 4, f"{country} {metric} horizon count")
        run = anchor
        for i in range(4):
            run += int(nw[i]["median"])
            check(int(cu[i]["median"]) == run,
                  f"{country} {metric}: cumulative median {cu[i]['median']} != "
                  f"anchor+sum(new)={run} at +{i+1}")
            for b in ("lo90", "lo50", "median", "hi50", "hi90"):
                check(int(cu[i][b]) >= anchor,
                      f"{country} {metric} cumulative {b} below anchor at +{i+1}")
        for g, lbl in ((nw, "new"), (cu, "cumulative")):
            w50 = [int(x["hi50"]) - int(x["lo50"]) for x in g]
            w90 = [int(x["hi90"]) - int(x["lo90"]) for x in g]
            check(all(w50[i] <= w50[i + 1] for i in range(3)),
                  f"{country} {metric} {lbl} 50% widths not non-decreasing {w50}")
            check(all(w90[i] <= w90[i + 1] for i in range(3)),
                  f"{country} {metric} {lbl} 90% widths not non-decreasing {w90}")

# -------------------------------------------------------- 6. CFR consistency
print("\nImplied cumulative CFR and marginal deaths/case on the DRC median path:")
cc = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
             and r["type"] == "cumulative"], key=lambda r: r["horizon"])
dd = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
             and r["type"] == "cumulative"], key=lambda r: r["horizon"])
nc = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
             and r["type"] == "new"], key=lambda r: r["horizon"])
nd = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
             and r["type"] == "new"], key=lambda r: r["horizon"])
for i in range(4):
    cfr = int(dd[i]["median"]) / int(cc[i]["median"])
    marg = int(nd[i]["median"]) / int(nc[i]["median"])
    print(f"  +{i+1} {cc[i]['horizon_date']}  cum CFR {cfr*100:5.2f}%   marginal {marg:.3f}")
    check(0.44 <= cfr <= 0.56, f"cumulative CFR {cfr:.3f} outside 44-56% at +{i+1}")
    check(0.38 <= marg <= 0.70, f"marginal deaths/case {marg:.3f} outside 0.38-0.70 at +{i+1}")

# ------------------------------- 7. anchor-week rates re-derived from the CSV
w_end, w_start = d_anchor, d_anchor - dt.timedelta(days=7)
wc = cum[w_end][0] - cum[w_start][0]
wd = cum[w_end][1] - cum[w_start][1]
print(f"\nAnchor trailing-7 window {w_start} -> {w_end}: {wc} cases, {wd} deaths "
      f"(kappa {wd/wc:.4f})")
c1 = int(nc[0]["median"]) / ((h[0] - d_anchor).days / 7)
print(f"  +1 median weekly-equivalent new cases = {c1:.1f} against {wc} observed "
      f"({c1/wc-1:+.1%})")
check(0.60 * wc <= c1 <= 1.6 * wc, "+1 weekly-equivalent median implausibly far from the anchor week")

print("\nVALIDATION " + ("PASS" if not fails else "FAIL"))
for f in fails:
    print("  -", f)
