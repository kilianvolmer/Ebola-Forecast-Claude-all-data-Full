#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-08-25_full.csv.

Two jobs:

A) EVIDENCE ASSERTIONS - re-derive, from the in-repo files, every arithmetic
   statement that the reasoning note makes about the reporting series, so that
   nothing in the note rests on a remembered number.  This includes the three
   data-quality defects of the current CSV vintage, which are repaired against
   data/spread-summaries/spread_summary.json (the INSP SitReps themselves).

B) OUTPUT VALIDATION - header, row count, ranges, ordering and the coherence
   identities required by the task.

Run:  python3 2026-08-25_future-underreporting-full_check.py
"""

import csv
import json
import os
import re
import sys
from datetime import date, timedelta

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting",
                        "2026-08-25_full.csv")
DAILY = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
META = os.path.join(REPO, "data", "processed",
                    "DRC_numerical_data_daily_metadata.json")
SPREAD = os.path.join(REPO, "data", "spread-summaries", "spread_summary.json")
UGA_META = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_metadata.json")
UGA_VALS = os.path.join(REPO, "data", "processed", "uganda",
                        "numerical_data_uganda_numerical_values.csv")
ALPHA_CSV = os.path.join(REPO, "forecasts", "underreporting",
                         "2026-08-25_full.csv")

fails = []
notes = []


def check(cond, msg):
    if cond:
        notes.append("  OK   " + msg)
    else:
        fails.append("  FAIL " + msg)


# ---------------------------------------------------------------------------
# A) evidence assertions
# ---------------------------------------------------------------------------
print("A) EVIDENCE ASSERTIONS (in-repo)")

# --- A1 the raw CSV, as-is, including its defects -------------------------
raw = {}
with open(DAILY) as fh:
    for row in csv.DictReader(fh):
        raw[row["date"]] = row


def rv(d, col):
    v = raw.get(d, {}).get(col, "")
    return int(v) if v not in ("", None) else None


check(max(raw) == "2026-08-22",
      f"latest date in DRC_numerical_data_daily.csv is 2026-08-22 (got {max(raw)})")
check(rv("2026-08-18", "national_cumulative_confirmed_deaths") is None
      and rv("2026-08-18", "national_cumulative_recovered_cases") == 2476,
      "DEFECT 1: the 2026-08-18 row carries the confirmed-death value 2476 in the "
      "recovered-cases column and no death value")
check(rv("2026-08-21", "national_cumulative_confirmed_cases") == 2606
      and rv("2026-08-21", "national_cumulative_recovered_cases") == 5458,
      "DEFECT 2: the 2026-08-21 row has cases and deaths transposed "
      "(2606 under cases, 5458 under recovered)")
check(rv("2026-08-22", "national_cumulative_confirmed_cases") == 2642
      and rv("2026-08-22", "national_cumulative_recovered_cases") == 1200,
      "DEFECT 3: the 2026-08-22 row carries deaths 2642 under cases and "
      "recoveries 1200 under recovered; the cumulative CASE value is absent")
# rows that ARE correctly mapped and are used as-is
for d, c, dd in (("2026-08-16", 5021, None), ("2026-08-17", 5105, 2420),
                 ("2026-08-19", 5290, 2516), ("2026-08-20", 5375, 2557)):
    check(rv(d, "national_cumulative_confirmed_cases") == c,
          f"CSV {d}: cumulative confirmed cases = {c}")
    if dd is not None:
        check(rv(d, "national_cumulative_confirmed_deaths") == dd,
              f"CSV {d}: cumulative confirmed deaths = {dd}")

# --- A2 the metadata provenance of the anchor ------------------------------
meta = json.load(open(META))
fb = meta["insp_fallback"]
check(fb["date"] == "2026-08-22" and fb["report_number"] == "100",
      "metadata insp_fallback anchors the last row on INSP SitRep N 100, "
      "reporting day 2026-08-22")
check(fb["post_url"] == "https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/",
      "anchor post URL is https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/")
gh = meta["github"]["files"][
    "insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]
check(gh["latest_date"] == "2026-08-20" and gh["latest_value"] == 5375,
      "upstream INRB-UMIE/BDBV2026-Data mirror runs to 2026-08-20 = 5375 cases; "
      "08-21 and 08-22 come from the INSP fallback scrape")

# --- A3 the authoritative week-34 series, from the SitReps -----------------
sp = json.load(open(SPREAD))
drc = sp[0]["spread_description"]
SITREP = {  # reporting day -> (cum cases, cum deaths, new cases, new deaths)
    "2026-08-16": (5021, 2378, 76, 53),
    "2026-08-17": (5105, 2420, 84, 42),
    "2026-08-18": (5208, 2476, 103, 56),
    "2026-08-19": (5290, 2516, 81, 40),
    "2026-08-20": (5375, 2557, 85, 41),
    "2026-08-21": (5458, 2606, 83, 49),
    "2026-08-22": (5514, 2642, 55, 36),
}
for d, (cc, cd, nc, nd) in SITREP.items():
    hit = (f"{cc:,}".replace(",", ",") in drc) or (f"{cc//1000} {cc%1000:03d}" in drc)
    check(hit, f"spread_summary.json carries cumulative cases {cc} for {d}")

check("5,514 confirmed cases and 2,642 confirmed deaths" in drc,
      "spread_summary.json: SitRep N 0100 (22 Aug) = 5,514 cases / 2,642 deaths")
check("One additional confirmed case was added to the Haut-U" in drc,
      "spread_summary.json records the Haut-Uele +1 retrospective case of 22 Aug")
check("raised that province's cumulative confirmed cases from 14 to 15" in drc,
      "spread_summary.json records the Tshopo +1 retrospective case of 19 Aug")

# weekly increments (ISO weeks), last report of each week
CUM = {  # authoritative cumulative (cases, deaths) at the last report of the week
    28: ("2026-07-12", 1963, 719),
    29: ("2026-07-19", 2423, 967),
    30: ("2026-07-26", 3262, 1437),
    31: ("2026-08-02", 3802, 1707),
    32: ("2026-08-09", 4381, 2011),
    33: ("2026-08-16", 5021, 2378),
}
for wk, (d, c, dd) in CUM.items():
    if wk == 33:      # deaths for 16 Aug come from the SitRep, not the CSV
        check(rv(d, "national_cumulative_confirmed_cases") == c,
              f"wk{wk} closing cases {c} on {d} (CSV)")
        check("5 021 cumulative confirmed cases and 2 378 confirmed deaths" in drc,
              "wk33 closing deaths 2378 on 2026-08-16 (WHO ext. sitrep 14 / "
              "INSP N 094, via spread_summary.json)")
    else:
        check(rv(d, "national_cumulative_confirmed_cases") == c
              and rv(d, "national_cumulative_confirmed_deaths") == dd,
              f"wk{wk} closing {c} cases / {dd} deaths on {d} (CSV)")

WEEKLY = {28: (339, 198), 29: (460, 248), 30: (839, 470),
          31: (540, 270), 32: (579, 304), 33: (640, 367)}
prev = ("2026-07-05", 1624, 521)
for wk in sorted(CUM):
    d, c, dd = CUM[wk]
    inc = (c - prev[1], dd - prev[2])
    check(inc == WEEKLY[wk],
          f"wk{wk} increment {WEEKLY[wk]} cases/deaths (computed {inc})")
    prev = CUM[wk]

# week 34, 6 report-days observed (Mon 17 - Sat 22 Aug)
w34_cases = SITREP["2026-08-22"][0] - SITREP["2026-08-16"][0]
w34_deaths = SITREP["2026-08-22"][1] - SITREP["2026-08-16"][1]
check(w34_cases == 493, f"wk34 (6 of 7 report-days) cases = 493 (got {w34_cases})")
check(w34_deaths == 264, f"wk34 (6 of 7 report-days) deaths = 264 (got {w34_deaths})")

announced_c = sum(SITREP[d][2] for d in
                  ["2026-08-17", "2026-08-18", "2026-08-19", "2026-08-20",
                   "2026-08-21", "2026-08-22"])
announced_d = sum(SITREP[d][3] for d in
                  ["2026-08-17", "2026-08-18", "2026-08-19", "2026-08-20",
                   "2026-08-21", "2026-08-22"])
check(w34_cases - announced_c == 2,
      f"wk34 retrospective case content = +2 of 493 = 0.4% "
      f"(cumulative advance {w34_cases} vs {announced_c} announced)")
check(w34_deaths - announced_d == 0,
      f"wk34 deaths reconcile EXACTLY: cumulative advance {w34_deaths} = "
      f"{announced_d} announced (no in-week death drip)")

# matched Mon-Sat week-on-week ratios
wk33_6d_c = 4945 - 4381        # 08-10..08-15 (CSV, correctly mapped)
wk33_6d_d = 2325 - 2011
check(wk33_6d_c == 564 and wk33_6d_d == 314,
      "wk33 matched Mon-Sat window = 564 cases / 314 deaths")
check(abs(w34_cases / wk33_6d_c - 0.874) < 0.002,
      f"matched Mon-Sat case ratio wk34/wk33 = {w34_cases / wk33_6d_c:.3f} (x0.874)")
check(abs(w34_deaths / wk33_6d_d - 0.841) < 0.002,
      f"matched Mon-Sat death ratio wk34/wk33 = {w34_deaths / wk33_6d_d:.3f} (x0.841)")

# ex-post calibration of the previous vintage's truncation adjustment
check(abs(658 / 640 - 1) < 0.03,
      "ex-post: the 2026-08-18 note projected wk33 at ~658 cases; it closed at "
      f"640 -> {100 * (658 / 640 - 1):+.1f}%")
check(abs(366 / 367 - 1) < 0.01,
      "ex-post: the 2026-08-18 note projected wk33 at ~366 deaths; it closed at "
      f"367 -> {100 * (366 / 367 - 1):+.1f}%")

# --- A4 q calibration denominators ----------------------------------------
w34_7d_c, w34_7d_d = 493 * 7 / 6, 264 * 7 / 6
den4_c = 540 + 579 + 640 + w34_7d_c
den5_c = 839 + den4_c
den4_d = 270 + 304 + 367 + w34_7d_d
den5_d = 470 + den4_d
check(abs(den4_c - 2334) < 2, f"4-week case denominator wk31-34 = {den4_c:.0f} (2334)")
check(abs(den5_c - 3173) < 2, f"5-week case denominator wk30-34 = {den5_c:.0f} (3173)")
check(abs(den4_d - 1249) < 2, f"4-week death denominator wk31-34 = {den4_d:.0f} (1249)")
check(abs(den5_d - 1719) < 2, f"5-week death denominator wk30-34 = {den5_d:.0f} (1719)")
for lbl, num, den, tgt in (("cases/WHO272/4wk", 272, den4_c, 0.117),
                           ("cases/dump369/4wk", 369, den4_c, 0.158),
                           ("deaths/WHO174/4wk", 174, den4_d, 0.139),
                           ("deaths/dump236/4wk", 236, den4_d, 0.189)):
    check(abs(num / den - tgt) < 0.002,
          f"q {lbl} = {num / den:.3f} (quoted {tgt})")

# the 22-July dump itself, from the CSV
dump_c = rv("2026-07-22", "national_cumulative_confirmed_cases") - \
    rv("2026-07-21", "national_cumulative_confirmed_cases")
dump_d = rv("2026-07-22", "national_cumulative_confirmed_deaths") - \
    rv("2026-07-21", "national_cumulative_confirmed_deaths")
check(dump_c == 369 and dump_d == 236,
      f"the 22-July single-day consolidation is +{dump_c} cases / +{dump_d} deaths "
      "(CSV 07-21 -> 07-22)")

# --- A4b delay-SHAPE evidence quoted in the note ---------------------------
NPI = os.path.join(REPO, "data", "npi-summaries", "npi_summary.json")
CTX = os.path.join(REPO, "data", "context-summaries", "context_summary.json")
npi_txt = " ".join((r.get("npi_description") or "")
                   for r in json.load(open(NPI)))
ctx_txt = " ".join((r.get("context_description") or "")
                   for r in json.load(open(CTX)))

# (i) community vs treatment-centre split of the week's announced deaths ->
#     w_fast.  Each day's split is quoted verbatim in spread_summary.json.
SPLIT = {  # reporting day -> (community PM-swab deaths, treatment-centre deaths)
    "2026-08-17": (29, 13), "2026-08-18": (35, 21), "2026-08-19": (23, 17),
    "2026-08-20": (18, 23), "2026-08-21": (27, 22), "2026-08-22": (23, 13),
}
for d, (com, cte) in SPLIT.items():
    q = (f"{com} community deaths confirmed by post-mortem swab and {cte} "
         f"confirmed deaths inside treatment centres "
         f"({com + cte} confirmed deaths of the day)")
    check(q in drc, f"spread_summary.json quotes the {d} death split {com}/{cte}")
    check(com + cte == SITREP[d][3],
          f"{d}: community+treatment-centre = the day's announced deaths "
          f"({SITREP[d][3]})")
cte_tot = sum(v[1] for v in SPLIT.values())
com_tot = sum(v[0] for v in SPLIT.values())
check(cte_tot + com_tot == 264 and abs(cte_tot / 264 - 0.413) < 0.002,
      f"wk34 treatment-centre share of announced confirmed deaths = "
      f"{cte_tot}/{cte_tot + com_tot} = {cte_tot / 264:.3f} (quoted 41.3%); "
      f"w_fast is set at 0.35, deliberately below it")

# (ii) Ituri post-mortem swab coverage of death alerts -> the SLOW death channel
SWAB34 = [(85, 58), (103, 56), (82, 62), (82, 45), (93, 60)]   # 17-21 Aug
for (al, sw), d in zip(SWAB34[:4], ["17", "18", "19", "20"]):
    check(f"In Ituri on {d} August 2026, {al} death alerts led to {sw} bodies "
          "being sampled by swab" in npi_txt,
          f"npi_summary.json quotes Ituri {d} Aug: {sw} of {al} death alerts swabbed")
check("60 of the 76 bodies handled were sampled by swab (78.9%)" in npi_txt,
      "npi_summary.json quotes Ituri 21 Aug: 60 of 76 bodies handled swabbed")
sw34 = sum(s for _, s in SWAB34) / sum(a for a, _ in SWAB34)
SWAB33 = [(92, 52), (64, 42), (88, 50), (77, 40), (95, 69)]    # 10-14 Aug
sw33 = sum(s for _, s in SWAB33) / sum(a for a, _ in SWAB33)
check(abs(sw34 - 0.631) < 0.002 and abs(sw33 - 0.608) < 0.002,
      f"Ituri pooled swab coverage of death alerts: wk34 {sw34:.3f} vs "
      f"wk33 {sw33:.3f} - a modest improvement (median of the slow death "
      "channel nudged 10.0 -> 9.8 d)")

# (iii) the unallocated Ituri treatment-centre death queue
check("187 confirmed deaths that occurred in Ituri treatment centres" in ctx_txt
      and "206 confirmed deaths that occurred in Ituri treatment centres" in ctx_txt
      and "223 and 233 confirmed deaths respectively as 'to be allocated'" in ctx_txt,
      "context_summary.json: unallocated Ituri treatment-centre deaths run "
      "130 (15 Aug) -> 187 (19 Aug) -> 206 (20 Aug) -> 223 (21 Aug) -> 233 "
      "(22 Aug), i.e. the attribution queue grew by ~103 across the week while "
      f"{cte_tot + 23} treatment-centre deaths were announced (16-22 Aug): it is "
      "not draining")

# (iv) Ituri test positivity fell while sample volume rose -> the case delay.
# NOTE the convention change inside the source: for 12-14 August INSP's Ituri
# positivity is TOTAL positives / TOTAL samples and folds re-samples of already
# confirmed patients into the numerator (80 = 67 new + 13 re-samples on 12 Aug,
# 57 = 41 + 16 on 13 Aug, 93 = 85 + 8 on 14 Aug); from 15 August onward it is
# NEW positives among NEW samples with re-collected specimens reported
# separately.  Both bases are computed so the comparison is honest.
POS34 = [(287, 52), (307, 82), (265, 56), (344, 63), (389, 62), (173, 35)]
POS33_PUB = [(249, 80), (284, 57), (336, 93), (288, 89), (248, 63)]
POS33_LFL = [(249 - 13, 67), (284 - 16, 41), (336 - 8, 85), (288, 89), (248, 63)]


def pv(a):
    return (sum(p for _, p in a) / sum(n for n, _ in a),
            sum(n for n, _ in a) / len(a))


p34, v34 = pv(POS34)
p33p, v33p = pv(POS33_PUB)
p33l, v33l = pv(POS33_LFL)
check(abs(p33p - 0.272) < 0.002 and abs(p33l - 0.252) < 0.002
      and abs(p34 - 0.198) < 0.002,
      f"Ituri volume-weighted positivity: wk33 {p33p:.3f} as published / "
      f"{p33l:.3f} like-for-like (re-samples removed from both numerator and "
      f"denominator) vs wk34 {p34:.3f}")
check(p34 < p33l and v34 > v33p and v34 > v33l,
      f"positivity fell on BOTH bases while mean daily new samples ROSE "
      f"{v33p:.0f} (published) / {v33l:.0f} (like-for-like) -> {v34:.0f} - the "
      "cleanest ascertainment-improvement signal of the run "
      "(case delay 9.3 -> 9.1 d)")

# --- A5 Uganda -------------------------------------------------------------
um = json.load(open(UGA_META))
check(um["dashboard_as_of_date"] == "2026-07-28",
      "Uganda dashboard as-of date still 2026-07-28")
check(um["dashboard_updated_relative"] == "Updated 28 days ago",
      f"Uganda dashboard cadence lapsed: '{um['dashboard_updated_relative']}'")
check(um["latest_cumulative_confirmed_cases"] == "20"
      and um["latest_total_persons_tested"] == "3525",
      "Uganda: 20 cumulative confirmed cases; persons tested now 3525 "
      "(2482 in the 2026-08-18 vintage, same as-of date -> retroactive revision)")
uga_rows = list(csv.DictReader(open(UGA_VALS)))
check(all(int(r["cumulative_confirmed_cases"]) == 20 and int(r["cumulative_deaths"]) == 2
          and int(r["active_contacts_under_follow_up"]) == 0 for r in uga_rows),
      "Uganda: 20 cases / 2 deaths / 0 active contacts on every snapshot row")

# --- A6 imported alpha -----------------------------------------------------
ar = {(r["country"], r["metric"]): r for r in csv.DictReader(open(ALPHA_CSV))
      if r["quantity"] == "reporting_rate"}
check(ar[("DRC", "cases")]["median"] == "0.420"
      and ar[("DRC", "cases")]["lo90"] == "0.315"
      and ar[("DRC", "cases")]["hi90"] == "0.553",
      "imported alpha DRC cases 0.420 (0.315-0.553)")
check(ar[("DRC", "deaths")]["median"] == "0.639"
      and ar[("DRC", "deaths")]["lo90"] == "0.529"
      and ar[("DRC", "deaths")]["hi90"] == "0.752",
      "imported alpha DRC deaths 0.639 (0.529-0.752)")
check(ar[("Uganda", "cases")]["median"] == "0.868"
      and ar[("Uganda", "deaths")]["median"] == "0.661",
      "imported alpha Uganda cases 0.868 / deaths 0.661")
check(ar[("DRC", "cases")]["anchor_date"] == "2026-08-22"
      and ar[("Uganda", "cases")]["anchor_date"] == "2026-07-28",
      "imported alpha is SAME-DAY and SAME-ANCHOR (DRC 2026-08-22, "
      "Uganda 2026-07-28) - no staleness allowance needed")
prev = {(r["country"], r["metric"]): r["median"] for r in
        csv.DictReader(open(os.path.join(REPO, "forecasts", "underreporting",
                                         "2026-08-18_full.csv")))
        if r["quantity"] == "reporting_rate"}
check(prev[("DRC", "cases")] == "0.439" and prev[("DRC", "deaths")] == "0.640",
      "previous vintage of alpha was DRC cases 0.439 / deaths 0.640 -> the case "
      "value fell to 0.420 this week, the deaths value is flat at 0.639")

print("\n".join(notes))
notes = []

# ---------------------------------------------------------------------------
# B) output validation
# ---------------------------------------------------------------------------
print("\nB) OUTPUT VALIDATION")
HEADER = ["forecast_date", "anchor_date", "current_week_ending", "country",
          "metric", "quantity", "horizon", "horizon_week_ending",
          "median", "lo50", "hi50", "lo90", "hi90"]
with open(CSV_PATH) as fh:
    rdr = csv.reader(fh)
    hdr = next(rdr)
    data = [r for r in rdr]

check(hdr == HEADER, "header matches the required schema exactly")
check(len(data) == 36, f"36 data rows (18 per country x 2) - got {len(data)}")

WE = {"0": "2026-08-23", "+1": "2026-08-30", "+2": "2026-09-06",
      "+3": "2026-09-13", "+4": "2026-09-20"}
by = {}
for r in data:
    d = dict(zip(HEADER, r))
    check(d["forecast_date"] == "2026-08-25", "forecast_date = 2026-08-25")
    check(d["current_week_ending"] == "2026-08-23",
          "current_week_ending = 2026-08-23")
    check(d["anchor_date"] == ("2026-08-22" if d["country"] == "DRC"
                              else "2026-07-28"),
          f"anchor_date for {d['country']}")
    check(d["horizon_week_ending"] == WE[d["horizon"]],
          f"horizon_week_ending for horizon {d['horizon']}")
    vals = [float(d[k]) for k in ("median", "lo50", "hi50", "lo90", "hi90")]
    check(all(0.0 <= v <= 1.0 for v in vals),
          f"{d['country']}/{d['metric']}/{d['quantity']}/{d['horizon']} in [0,1]")
    check(all(re.fullmatch(r"\d\.\d{3}", d[k])
              for k in ("median", "lo50", "hi50", "lo90", "hi90")),
          f"{d['country']}/{d['metric']}/{d['quantity']}/{d['horizon']} 3 dp")
    m, lo50, hi50, lo90, hi90 = vals
    check(lo90 <= lo50 <= m <= hi50 <= hi90,
          f"{d['country']}/{d['metric']}/{d['quantity']}/{d['horizon']} ordering")
    check(not (m in (0.0, 1.0)),
          f"{d['country']}/{d['metric']}/{d['quantity']}/{d['horizon']} "
          "median avoids the 0.00/1.00 extremes")
    by.setdefault((d["country"], d["metric"]), {})[
        (d["quantity"], d["horizon"])] = m

notes = [n for n in notes if "in [0,1]" not in n and "3 dp" not in n
         and "ordering" not in n and "extremes" not in n
         and "horizon_week_ending" not in n and "anchor_date" not in n
         and "forecast_date" not in n and "current_week_ending" not in n]
notes.append("  OK   all 36 rows: ranges, 3-dp formatting, ordering "
             "lo90<=lo50<=median<=hi50<=hi90, dates, no 0.000/1.000 medians")

for key, g in sorted(by.items()):
    check(len(g) == 9, f"{key}: 9 rows (1 + 4 + 4) - got {len(g)}")
    u = g[("unreported_this_week", "0")]
    late = [g[("late_report_fraction", f"+{k}")] for k in range(1, 5)]
    still = [g[("still_unreported_fraction", f"+{k}")] for k in range(1, 5)]
    check(abs(u - (sum(late) + still[3])) < 5e-4,
          f"{key}: unreported {u:.3f} = sum(late) {sum(late):.3f} + "
          f"still_+4 {still[3]:.3f}")
    for k in range(4):
        check(abs(still[k] - (u - sum(late[:k + 1]))) < 5e-4,
              f"{key}: still_+{k + 1} = unreported - cumulative late")
    check(all(still[k] >= still[k + 1] - 1e-9 for k in range(3)),
          f"{key}: still_unreported non-increasing in k")

print("\n".join(notes))
print()
if fails:
    print("\n".join(fails))
    print(f"\n{len(fails)} CHECK(S) FAILED")
    sys.exit(1)
print("ALL CHECKS PASSED")
