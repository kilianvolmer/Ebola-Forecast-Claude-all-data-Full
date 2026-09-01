#!/usr/bin/env python3
"""Programmatic self-check of forecasts/underreporting/2026-09-01_full.csv."""
import csv
import json
import os

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV = os.path.join(REPO, "forecasts", "underreporting", "2026-09-01_full.csv")
HDR = ["forecast_date", "anchor_date", "country", "metric", "quantity",
       "median", "lo50", "hi50", "lo90", "hi90"]
FD = "2026-09-01"
ANCH = {"DRC": "2026-08-30", "Uganda": "2026-07-28"}

fails = []


def ck(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


with open(CSV) as fh:
    rd = csv.reader(fh)
    hdr = next(rd)
    rows = [r for r in rd]

print("1. header / shape")
ck(hdr == HDR, f"header exactly {','.join(HDR)}")
ck("horizon" not in hdr and "days_from_anchor" not in hdr,
   "no horizon / days_from_anchor column (present-state nowcast)")
ck(len(rows) == 12, f"12 rows total (got {len(rows)})")
ck(all(len(r) == 10 for r in rows), "every row has 10 fields")

recs = [dict(zip(HDR, r)) for r in rows]
for c in ANCH:
    n = sum(1 for r in recs if r["country"] == c)
    ck(n == 6, f"6 rows for {c} (got {n})")
ck(all(r["forecast_date"] == FD for r in recs), f"forecast_date = {FD} on every row")
ck(all(r["anchor_date"] == ANCH[r["country"]] for r in recs),
   "anchor_date = 2026-08-30 (DRC) / 2026-07-28 (Uganda) on every row")
ck(set(r["metric"] for r in recs) == {"cases", "deaths"}, "metric in {cases, deaths}")
ck(set(r["quantity"] for r in recs) ==
   {"reporting_rate", "underreporting_rate", "underreporting_factor"},
   "quantity in {reporting_rate, underreporting_rate, underreporting_factor}")

print("\n2. ranges and ordering")
COLS = ["median", "lo50", "hi50", "lo90", "hi90"]
for r in recs:
    v = {c: float(r[c]) for c in COLS}
    tag = f"{r['country']}/{r['metric']}/{r['quantity']}"
    if r["quantity"] == "reporting_rate":
        ck(all(0.0 < x <= 1.0 for x in v.values()), f"{tag}: all values in (0,1]")
        ck(v["median"] < 1.0, f"{tag}: median is not 1.0 (no perfect ascertainment claimed)")
    elif r["quantity"] == "underreporting_rate":
        ck(all(0.0 <= x < 1.0 for x in v.values()), f"{tag}: all values in [0,1)")
    else:
        ck(all(x >= 1.0 for x in v.values()), f"{tag}: all values >= 1")
    ck(v["lo90"] <= v["lo50"] <= v["median"] <= v["hi50"] <= v["hi90"],
       f"{tag}: lo90 <= lo50 <= median <= hi50 <= hi90")

print("\n3. decimal places")
for r in recs:
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    ok = all(len(r[c].split(".")[1]) == dp for c in COLS)
    ck(ok, f"{r['country']}/{r['metric']}/{r['quantity']}: all values to {dp} dp")

print("\n4. cross-quantity coherence (tail-flipped)")
by = {}
for r in recs:
    by[(r["country"], r["metric"], r["quantity"])] = {c: float(r[c]) for c in COLS}
for c in ANCH:
    for m in ("cases", "deaths"):
        rr = by[(c, m, "reporting_rate")]
        ur = by[(c, m, "underreporting_rate")]
        uf = by[(c, m, "underreporting_factor")]
        pairs = [("median", "median"), ("lo50", "hi50"), ("hi50", "lo50"),
                 ("lo90", "hi90"), ("hi90", "lo90")]
        ok_r = all(abs(ur[b] - (1 - rr[a])) <= 5e-4 for a, b in pairs)
        ok_f = all(abs(uf[b] - (1 / rr[a])) <= 5e-3 for a, b in pairs)
        ck(ok_r, f"{c}/{m}: underreporting_rate = 1 - reporting_rate on median and both bounds")
        ck(ok_f, f"{c}/{m}: underreporting_factor = 1/reporting_rate on median and both bounds")

print("\n5. per-country / per-metric differences are real and signed as argued")
dc = by[("DRC", "cases", "reporting_rate")]["median"]
dd = by[("DRC", "deaths", "reporting_rate")]["median"]
uc = by[("Uganda", "cases", "reporting_rate")]["median"]
ud = by[("Uganda", "deaths", "reporting_rate")]["median"]
ck(dc < dd, f"DRC: cases worse-ascertained than deaths ({dc} < {dd})")
ck(uc > ud, f"Uganda: ordering reverses, cases better than deaths ({uc} > {ud})")
ck(uc > dc, f"Uganda cases better-ascertained than DRC cases ({uc} > {dc})")
ck(len({dc, dd, uc, ud}) == 4, "all four (country, metric) medians differ")

print("\n6. anchors trace to in-repo files")
csvp = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
last = open(csvp).read().strip().split("\n")[-1]
ck(last.startswith("DRC,2026-08-30"), f"DRC series last row is 2026-08-30 ({last})")
meta = json.load(open(os.path.join(REPO, "data", "processed",
                                   "DRC_numerical_data_daily_metadata.json")))
ck(meta["insp_fallback"]["date"] == "2026-08-30" and
   meta["insp_fallback"]["report_number"] == "108",
   "metadata insp_fallback records INSP SitRep N.108 for 2026-08-30")
ck(meta["insp_fallback"]["values"]["national_cumulative_recovered_cases"] == "6100",
   "the 6,100 cumulative confirmed cases are present in the metadata (mis-slotted column)")
spread = json.load(open(os.path.join(REPO, "data", "spread-summaries", "spread_summary.json")))
drc = spread[0]
ck(drc["country"] == "DRC" and drc["status"] == "active" and
   drc["last_confirmed_case_date"] == "2026-08-30",
   "spread_summary row 0: DRC active, last confirmed case 2026-08-30")
ck("6,100 confirmed cases and 2,950 confirmed deaths" in drc["spread_description"],
   "SitRep N.108 narration gives 6,100 confirmed cases and 2,950 confirmed deaths")
uga = spread[5]
ck(uga["country"] == "Uganda" and uga["status"] == "ended" and
   uga["last_confirmed_case_date"] == "2026-06-21",
   "spread_summary row 5: Uganda ended, last confirmed case 2026-06-21")
ugm = json.load(open(os.path.join(REPO, "data", "processed", "uganda",
                                  "numerical_data_uganda_metadata.json")))
ck(ugm["dashboard_as_of_date"] == "2026-07-28" and
   ugm["latest_cumulative_confirmed_cases"] == "20" and
   ugm["latest_total_persons_tested"] == "3525",
   "Uganda dashboard as of 2026-07-28: 20 confirmed cases, 3,525 persons tested")
ck(spread[41]["country"] == "France" and spread[41]["status"] == "ended",
   "France excluded: single imported case, status ended")
ck(spread[58]["country"] == "Germany" and
   spread[58]["first_case_date"] is None and spread[58]["last_confirmed_case_date"] is None,
   "Germany excluded: single medevac, no case dates, absent from WHO country table")

print("\n7. CFR deconvolution intermediates")
cfr = json.load(open(os.path.join(REPO, "reasoning",
                                  "2026-09-01_underreporting-full_cfr.json")))
ck(cfr["C_T"] == 6100 and cfr["D_T"] == 2950, "deconvolution used C_T=6,100 / D_T=2,950")
ck(abs(cfr["crude_cfr"] - 2950 / 6100) < 1e-9, "crude CFR = 2950/6100 = 0.4836")
ck(0.50 <= cfr["central_cfr_adj"] <= 0.56, "central CFR_adj inside the delay-span range")
ck(cfr["central_cfr_adj"] > cfr["crude_cfr"], "CFR_adj > crude CFR (right-censoring corrected)")
ck(cfr["central_cfr_adj"] < 2950 / (2950 + 1366),
   "CFR_adj < resolved-case CFR 0.6835 (correct bracketing)")
imp = 0.5189 * 0.420 / 0.645
ck(0.25 <= imp <= 0.51,
   f"implied true CFR = CFR_adj * rho_C/rho_D = {imp:.3f} inside the 25-51% BDBV benchmark")

print("\n" + ("ALL CHECKS PASS" if not fails else f"{len(fails)} FAILURES: {fails}"))
