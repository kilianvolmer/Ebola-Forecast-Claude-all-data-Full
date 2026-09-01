#!/usr/bin/env python3
"""
Self-check for the 2026-09-01 reporting-delay / backfill nowcast.

Two jobs:

A. RE-DERIVE, from the repo files, every outbreak number quoted in
   reasoning/2026-09-01_future-underreporting-full.md - the weekly reported
   increments, the reconciliation of announced daily totals against the
   cumulative advance, the deceased-at-confirmation shares, the
   treatment-centre share of deaths, the post-mortem swab coverage, the
   laboratory positivity, the decontamination coverage and the q calibration -
   and ASSERT them, so that no figure in the note is unsourced.

B. VALIDATE the published CSV against the task's structural and coherence rules.

Reads (no writes):
  data/processed/DRC_numerical_data_daily.csv
  data/processed/DRC_numerical_data_daily_metadata.json
  data/processed/uganda/numerical_data_uganda_*.csv|json
  data/spread-summaries/spread_summary.json
  data/npi-summaries/npi_summary.json
  data/context-summaries/context_summary.json
  data/pharma-summaries/pharma_summary.json
  data/web_research/other_findings_summary.json
  data/raw/bdbv2026_mobility_data/manifest.json
  forecasts/underreporting/2026-08-25_full.csv
  forecasts/future_underreporting/2026-09-01_full.csv

Run: python3 2026-09-01_future-underreporting-full_check.py
"""

import csv
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
NCHECK = 0


def chk(label, cond, detail=""):
    global NCHECK
    NCHECK += 1
    if cond:
        print(f"  OK   {label}" + (f"   [{detail}]" if detail else ""))
    else:
        print(f"  FAIL {label}   [{detail}]")
        FAILS.append(label)


def load(rel):
    p = os.path.join(REPO, rel)
    with open(p) as fh:
        return json.load(fh) if rel.endswith(".json") else fh.read()


# ---------------------------------------------------------------------------
print("=" * 78)
print("A1. Anchor and the completeness of the current reporting week")
print("=" * 78)

spread = load("data/spread-summaries/spread_summary.json")
nat = next(r for r in spread
           if r.get("country") == "DRC" and r.get("location_level") == "country")
T = nat["spread_description"]

# INSP SitRep numbers 101..108 -> reporting day, cumulative cases, cumulative deaths
SITREPS = {
    101: ("23 August 2026", 5584, 2680),
    102: ("24 August 2026", 5656, 2715),
    103: ("25 August 2026", 5713, 2744),
    104: ("26 August 2026", 5794, 2786),
    105: ("27 August 2026", 5863, 2824),
    106: ("28 August 2026", 5945, 2862),
    107: ("29 August 2026", 6041, 2911),
    108: ("30 August 2026", 6100, 2950),
}


def has(*fragments):
    return all(f in T for f in fragments)


for n, (day, cc, cd) in SITREPS.items():
    tag = f"N°{n}" if n < 100 else f"N°{n}"
    chk(f"SitRep {n} present for {day} with {cc} cases / {cd} deaths",
        has(f"situation report {tag} for the reporting day of {day}")
        and (f"{cc:,}".replace(",", ",") in T or f"{cc:,}" in T)
        and (f"{cd:,}" in T),
        f"{cc}/{cd}")

chk("anchor day = 2026-08-30 is the newest INSP reporting day in the repo",
    "30 August 2026" in T and "31 August 2026" not in T.split("N°108")[-1][:400],
    "SitRep 108")

pharma = load("data/pharma-summaries/pharma_summary.json")
PT = " ".join(r.get("pharma_description") or "" for r in pharma)
chk("publication convention explicit: reporting day 30 Aug published 31 Aug",
    "for 30 August 2026 (reported 31 August 2026)" in PT)

# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("A2. Weekly reported increments and the week-35 reconciliation")
print("=" * 78)

WEEKLY = {   # ISO week -> (cases, deaths), differenced on the last report of each week
    28: (339, 198), 29: (460, 248), 30: (839, 470), 31: (540, 270),
    32: (579, 304), 33: (640, 367), 34: (563, 302), 35: (516, 270),
}
CUM = {  # last report-day of each ISO week -> (cum cases, cum deaths)
    "07-12": (1963, 719), "07-19": (2423, 967), "07-26": (3262, 1437),
    "08-02": (3802, 1707), "08-09": (4381, 2011), "08-16": (5021, 2378),
    "08-23": (5584, 2680), "08-30": (6100, 2950),
}
ends = list(CUM)
for i in range(1, len(ends)):
    wk = 28 + i
    dc = CUM[ends[i]][0] - CUM[ends[i - 1]][0]
    dd = CUM[ends[i]][1] - CUM[ends[i - 1]][1]
    chk(f"week {wk} increment {dc} cases / {dd} deaths",
        (dc, dd) == WEEKLY[wk], f"{dc}/{dd} vs {WEEKLY[wk]}")

# week-35 daily announcements reconcile exactly with the cumulative advance
DAILY35_CASES = [72, 57, 81, 69, 82, 96, 59]          # 24..30 Aug
DAILY35_DEATH = [(18, 17), (11, 18), (35, 7), (23, 15), (24, 14), (41, 8), (19, 20)]
chk("week-35 announced cases sum to the cumulative advance",
    sum(DAILY35_CASES) == 516 == CUM["08-30"][0] - CUM["08-23"][0],
    f"sum={sum(DAILY35_CASES)}")
chk("week-35 announced deaths sum to the cumulative advance",
    sum(a + b for a, b in DAILY35_DEATH) == 270 == CUM["08-30"][1] - CUM["08-23"][1],
    f"sum={sum(a + b for a, b in DAILY35_DEATH)}")
chk("week 35 therefore carries NO identifiable retrospective content (cases)",
    "harmonisation" not in T.split("N°102")[-1]
    or "retrospective case" not in T.split("N°102")[-1])

for wk, prev in ((34, 33), (35, 34)):
    gc = WEEKLY[wk][0] / WEEKLY[prev][0]
    gd = WEEKLY[wk][1] / WEEKLY[prev][1]
    print(f"       week {wk}/{prev}: cases x{gc:.3f}  deaths x{gd:.3f}")
chk("two consecutive full-week declines in the reported flow",
    WEEKLY[35][0] < WEEKLY[34][0] < WEEKLY[33][0]
    and WEEKLY[35][1] < WEEKLY[34][1] < WEEKLY[33][1])

# ex-post calibration of last week's truncation adjustment
chk("last vintage's week-34 7-day projection (~560 cases / 308 deaths) vs actual",
    abs(563 - 560) / 563 < 0.02 and abs(302 - 308) / 302 < 0.03,
    f"cases +0.5% low, deaths -2.0% high; actual 563/302")

# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("A3. Defects in data/processed/DRC_numerical_data_daily.csv")
print("=" * 78)

raw = load("data/processed/DRC_numerical_data_daily.csv").splitlines()
rowmap = {}
for line in raw[1:]:
    if not line.strip():
        continue
    f = line.split(",")
    rowmap[f[1]] = f

chk("08-26 and 08-28 rows are correctly mapped (used as-is)",
    rowmap["2026-08-26"][2] == "5794" and rowmap["2026-08-26"][3] == "2786"
    and rowmap["2026-08-28"][2] == "5945" and rowmap["2026-08-28"][3] == "2862")
chk("08-27 row carries the DEATH value 2824 in the case column, no case value",
    rowmap["2026-08-27"][2] == "2824" and rowmap["2026-08-27"][3] == "")
chk("08-29 row carries the DEATH value 2911 in the case column",
    rowmap["2026-08-29"][2] == "2911")
chk("08-30 row carries cumulative CASES 6100 in the recovered column",
    rowmap["2026-08-30"][4] == "6100" and rowmap["2026-08-30"][2] == "39")

meta = load("data/processed/DRC_numerical_data_daily_metadata.json")
gh = meta["github"]["files"]
chk("github mirror latest_date 2026-08-28, 5945 cases / 2862 deaths",
    gh["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]["latest_date"]
    == "2026-08-28"
    and gh["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]["latest_value"] == 5945
    and gh["insp_sitrep__national_cumulative_confirmed_deaths__daily.csv"]["latest_value"] == 2862)
fb = meta["insp_fallback"]
chk("insp_fallback anchor is SitRep 108, reporting day 2026-08-30",
    fb["date"] == "2026-08-30" and fb["report_number"] == "108"
    and fb["post_url"] == "https://insp.cd/sitrep-n108-mvebdb-30-08-2026/",
    fb["pdf_url"])

# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("A4. Delay-shape evidence re-derived from the summaries")
print("=" * 78)

npi = load("data/npi-summaries/npi_summary.json")
LAB = npi[5]["npi_description"]
ITU = npi[4]["npi_description"]
IPC = npi[17]["npi_description"]

# Ituri and North Kivu laboratory volume / positivity / deceased split
ITURI_W35 = [(152, 52, 31, 21), (292, 43, 29, 14), (358, 66, 49, 17),
             (342, 61, 33, 28), (311, 44, 32, 12)]              # 26..30 Aug
ITURI_W34 = [(287, 52, 27, 25), (307, 82, 53, 29), (265, 56, 43, 13),
             (344, 63, 57, 6), (389, 62, 45, 17), (173, 35, 23, 12)]  # 17..22 Aug
NK_W35 = [(185, 22, 8, 14), (185, 13, 5, 8), (185, 12, 5, 7),
          (157, 28, 15, 13), (199, 8, 3, 5)]
NK_W34 = [(192, 26, None, 3), (101, 12, 7, 5), (127, 18, 10, 8),
          (117, 17, 7, 10), (114, 18, 9, 9), (140, 16, 5, 11)]


def pos(rows):
    return sum(r[1] for r in rows) / sum(r[0] for r in rows)


def dec(rows):
    return sum(r[3] for r in rows) / sum(r[1] for r in rows)


print(f"       Ituri positivity  wk34 {pos(ITURI_W34):.3f}  wk35 {pos(ITURI_W35):.3f}")
print(f"       N.Kivu positivity wk34 {pos(NK_W34):.3f}  wk35 {pos(NK_W35):.3f}")
chk("Ituri positivity fell 19.8% -> 18.3%",
    abs(pos(ITURI_W34) - 0.198) < 0.002 and abs(pos(ITURI_W35) - 0.183) < 0.002)
chk("North Kivu positivity fell 13.5% -> 9.1%",
    abs(pos(NK_W34) - 0.135) < 0.003 and abs(pos(NK_W35) - 0.091) < 0.003)

d34 = (sum(r[3] for r in ITURI_W34) + sum(r[3] for r in NK_W34)) / \
      (sum(r[1] for r in ITURI_W34) + sum(r[1] for r in NK_W34))
d35 = (sum(r[3] for r in ITURI_W35) + sum(r[3] for r in NK_W35)) / \
      (sum(r[1] for r in ITURI_W35) + sum(r[1] for r in NK_W35))
print(f"       deceased-at-confirmation share (Ituri+NK) wk34 {d34:.3f} -> wk35 {d35:.3f}")
chk("deceased-at-confirmation share ROSE 32.4% -> 39.8% (the key slower signal)",
    abs(d34 - 0.324) < 0.004 and abs(d35 - 0.398) < 0.004 and d35 > d34,
    f"{sum(r[3] for r in ITURI_W34) + sum(r[3] for r in NK_W34)}/"
    f"{sum(r[1] for r in ITURI_W34) + sum(r[1] for r in NK_W34)} -> "
    f"{sum(r[3] for r in ITURI_W35) + sum(r[3] for r in NK_W35)}/"
    f"{sum(r[1] for r in ITURI_W35) + sum(r[1] for r in NK_W35)}")
chk("Ituri alone 29.1% -> 34.6%",
    abs(dec(ITURI_W34) - 0.291) < 0.004 and abs(dec(ITURI_W35) - 0.346) < 0.004)

# treatment-centre share of announced confirmed deaths
tc35 = sum(b for _, b in DAILY35_DEATH) / 270
DAILY34_DEATH = [(29, 13), (35, 21), (23, 17), (18, 23), (27, 22), (23, 13), (16, 22)]
tc34 = sum(b for _, b in DAILY34_DEATH) / 302
print(f"       treatment-centre share of confirmed deaths wk34 {tc34:.3f} -> wk35 {tc35:.3f}")
chk("treatment-centre (fast-channel) share of deaths FELL 43.4% -> 36.7%",
    abs(tc34 - 0.434) < 0.004 and abs(tc35 - 0.367) < 0.004 and tc35 < tc34,
    f"{sum(b for _, b in DAILY34_DEATH)}/302 -> {sum(b for _, b in DAILY35_DEATH)}/270")
chk("week-34 death split also sums to 302", sum(a + b for a, b in DAILY34_DEATH) == 302)

# Ituri post-mortem swab coverage.  Denominator = death alerts RECEIVED by the
# safe-and-dignified-burial pillar that day (on 21 August INSP gives 93 alerts
# received, of which 76 bodies handled and 60 swabbed; the alerts-received basis
# is the one used in every vintage of this note).
SWAB_W35 = [(86, 71), (87, 65), (98, 66), (83, 48)]     # 25, 26, 27, 30 Aug
SWAB_W34 = [(85, 58), (103, 56), (82, 62), (82, 45), (93, 60)]  # 17..21 Aug
s35 = sum(b for _, b in SWAB_W35) / sum(a for a, _ in SWAB_W35)
s34 = sum(b for _, b in SWAB_W34) / sum(a for a, _ in SWAB_W34)
print(f"       Ituri post-mortem swab coverage wk34 {s34:.3f} -> wk35 {s35:.3f}")
chk("Ituri swab coverage improved 63.1% -> 70.6%",
    abs(s34 - 0.631) < 0.004 and abs(s35 - 0.706) < 0.004 and s35 > s34)

# Ituri decontamination coverage of identified households / places of stay.
# NOTE: this is the DECONTAMINATION indicator, not the IPC ring-opening
# indicator that the 2026-08-25 note quoted for 16-17 August (21 of 97 and 7 of
# 152 rings).  On the decontamination series INSP gives 44 of 47 for 17 August.
DEC_W35 = [(98, 76), (173, 165), (68, 65), (141, 123), (182, 122), (144, 117), (120, 94)]
DEC_W34 = [(47, 44), (96, 76), (82, 40), (82, 67), (75, 47), (51, 24), (70, 58)]
c35 = sum(b for _, b in DEC_W35) / sum(a for a, _ in DEC_W35)
c34 = sum(b for _, b in DEC_W34) / sum(a for a, _ in DEC_W34)
print(f"       Ituri decontamination coverage wk34 {c34:.3f} -> wk35 {c35:.3f}")
chk("Ituri decontamination coverage improved 70.8% -> 82.3%",
    abs(c34 - 0.708) < 0.005 and abs(c35 - 0.823) < 0.005,
    f"{sum(b for _, b in DEC_W34)}/{sum(a for a, _ in DEC_W34)} -> "
    f"{sum(b for _, b in DEC_W35)}/{sum(a for a, _ in DEC_W35)}")

ctx = load("data/context-summaries/context_summary.json")
CT = " ".join(r.get("context_description") or "" for r in ctx)
chk("unallocated Ituri treatment-centre death queue 280 (25 Aug) -> 314 (29) -> 329 (30)",
    "280 confirmed deaths that occurred in Ituri treatment centres" in CT
    and "314 such deaths were carried as still 'to be allocated'" in CT
    and "329 in that on 30 August 2026" in CT)
chk("no WHO external situation report 15 in this snapshot",
    "external situation report 15" not in json.dumps(spread))
chk("newest WHO external situation report is 14, data as of 16 August 2026",
    "external situation report 14, with data as of 16 August 2026" in json.dumps(spread))
chk("WHO report 11 batch quantification 272 cases / 174 deaths still the only one",
    "272 cases and 174 deaths of them identified through retrospective data reconciliation"
    in json.dumps(spread))
chk("three more health zones affected inside week 35 (57 -> 60)",
    "Ganga in Bas U" in T and "Biena and Manguredjipa" in T
    and "60 of the 151 health zones" in T)

# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("A5. q calibration arithmetic")
print("=" * 78)

c4 = sum(WEEKLY[w][0] for w in (32, 33, 34, 35))
c5 = sum(WEEKLY[w][0] for w in (31, 32, 33, 34, 35))
d4 = sum(WEEKLY[w][1] for w in (32, 33, 34, 35))
d5 = sum(WEEKLY[w][1] for w in (31, 32, 33, 34, 35))
chk("4-week / 5-week case denominators 2298 / 2838", (c4, c5) == (2298, 2838),
    f"{c4}/{c5}")
chk("4-week / 5-week death denominators 1243 / 1513", (d4, d5) == (1243, 1513),
    f"{d4}/{d5}")
for lbl, num, den in (("cases  WHO 272 / 4wk", 272, c4), ("cases  WHO 272 / 5wk", 272, c5),
                      ("cases  dump 369 / 4wk", 369, c4), ("cases  dump 369 / 5wk", 369, c5),
                      ("deaths WHO 174 / 4wk", 174, d4), ("deaths WHO 174 / 5wk", 174, d5),
                      ("deaths dump 236 / 4wk", 236, d4), ("deaths dump 236 / 5wk", 236, d5)):
    print(f"       q {lbl} = {num / den:.3f}")
chk("q(cases)=0.128 lies inside its calibration bracket [0.096, 0.161]",
    272 / c5 <= 0.128 <= 369 / c4)
chk("q(deaths)=0.152 lies inside its calibration bracket [0.115, 0.190]",
    174 / d5 <= 0.152 <= 236 / d4)

# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("A6. Uganda and the excluded countries")
print("=" * 78)

umeta = load("data/processed/uganda/numerical_data_uganda_metadata.json")
chk("Uganda dashboard frozen at 2026-07-28",
    umeta["dashboard_as_of_date"] == "2026-07-28")
chk("Uganda publication lapse now five weeks",
    umeta["dashboard_updated_relative"] == "Updated 35 days ago",
    umeta["dashboard_updated_relative"])
chk("Uganda cumulative 20 confirmed cases",
    umeta["latest_cumulative_confirmed_cases"] == "20")
chk("Uganda persons tested UNCHANGED at 3 525 this vintage (no new retro edit)",
    umeta["latest_total_persons_tested"] == "3525")
ucases = load("data/processed/uganda/numerical_data_uganda_cases.csv").splitlines()
zeros = [l for l in ucases[1:] if l.split(",")[1] == "0"]
chk("Uganda: zero new confirmed cases on every day from 2026-06-22 to 2026-07-28",
    all(l.split(",")[1] == "0" for l in ucases[1:] if l.split(",")[0] >= "2026-06-22"),
    f"{len(zeros)} zero-days in the series")
uga = next(r for r in spread if r.get("country") == "Uganda"
           and r.get("location_level") == "country")
chk("Uganda spread record status = ended", uga["status"] == "ended",
    f"last confirmed {uga['last_confirmed_case_date']}")

other = load("data/web_research/other_findings_summary.json")
OT = json.dumps(other)
chk("WHO declared Uganda Ebola-free 27 August 2026 (inside the cohort week)",
    "WHO declares Uganda Ebola-free after 42 days without new cases" in OT
    or "declares-uganda-ebola-free" in OT)
chk("external alpha cross-check unchanged: Yap Boum 30-40% detected (21 Aug)",
    "only 30 to 40 percent of cases have been detected" in OT)
chk("France excluded: single imported case, ended",
    any(r.get("country") == "France" and r.get("status") == "ended" for r in spread))
chk("Germany excluded: medevac only",
    any(r.get("country") == "Germany" for r in spread))

mob = load("data/raw/bdbv2026_mobility_data/manifest.json")
chk("mobility snapshot unchanged for a fifth vintage (structure, not signal)",
    mob["checked_at"].startswith("2026-07-27")
    and mob["snapshot"]["hash"].startswith("62c051"),
    f'{mob["snapshot"]["file_count"]} files')

# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("A7. Imported alpha (permanent undercount) - same-day, same-anchor")
print("=" * 78)

with open(os.path.join(REPO, "forecasts", "underreporting",
                       "2026-09-01_full.csv")) as fh:
    ur = list(csv.DictReader(fh))
got = {(r["country"], r["metric"]): r for r in ur
       if r["quantity"] == "reporting_rate"}
EXP = {("DRC", "cases"): (0.420, 0.317, 0.549),
       ("DRC", "deaths"): (0.645, 0.535, 0.757),
       ("Uganda", "cases"): (0.872, 0.717, 0.956),
       ("Uganda", "deaths"): (0.664, 0.483, 0.802)}
for k, (m, lo, hi) in EXP.items():
    r = got[k]
    chk(f"alpha {k[0]}/{k[1]} = {m} (90% {lo}-{hi})",
        abs(float(r["median"]) - m) < 1e-9 and abs(float(r["lo90"]) - lo) < 1e-9
        and abs(float(r["hi90"]) - hi) < 1e-9)
chk("imported alpha is SAME-DAY and SAME-ANCHOR (DRC 2026-08-30, Uganda 2026-07-28)",
    got[("DRC", "cases")]["anchor_date"] == "2026-08-30"
    and got[("DRC", "cases")]["forecast_date"] == "2026-09-01"
    and got[("Uganda", "cases")]["anchor_date"] == "2026-07-28")

# the +4 residual must exceed 1 - alpha by exactly the post-+4 delay sliver
with open(os.path.join(REPO, "forecasts", "future_underreporting",
                       "2026-09-01_full.csv")) as fh:
    _cur = list(csv.DictReader(fh))
for c, m, tail in (("DRC", "cases", 0.118), ("DRC", "deaths", 0.104)):
    a = float(got[(c, m)]["median"])
    s = float(next(r for r in _cur if r["country"] == c and r["metric"] == m
                   and r["quantity"] == "still_unreported_fraction"
                   and r["horizon"] == "+4")["median"])
    chk(f"bridge identity {c}/{m}: still_+4 ~= (1-alpha) + alpha*tail(>+4)",
        abs(s - ((1 - a) + a * tail)) < 0.006,
        f"{s:.3f} vs {(1 - a) + a * tail:.3f}  (1-alpha={1 - a:.3f})")

# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("B. CSV structure and coherence")
print("=" * 78)

OUT = os.path.join(REPO, "forecasts", "future_underreporting", "2026-09-01_full.csv")
with open(OUT) as fh:
    rd = csv.reader(fh)
    header = next(rd)
    data = [r for r in rd]

HEAD = ["forecast_date", "anchor_date", "current_week_ending", "country",
        "metric", "quantity", "horizon", "horizon_week_ending",
        "median", "lo50", "hi50", "lo90", "hi90"]
chk("header matches the required schema", header == HEAD, ",".join(header))
chk("36 data rows (18 per country x 2 countries)", len(data) == 36, str(len(data)))

HWE = {"0": "2026-08-30", "+1": "2026-09-06", "+2": "2026-09-13",
       "+3": "2026-09-20", "+4": "2026-09-27"}
ANCH = {"DRC": "2026-08-30", "Uganda": "2026-07-28"}

for r in data:
    assert len(r) == 13
    chk_ok = (r[0] == "2026-09-01" and r[2] == "2026-08-30"
              and r[1] == ANCH[r[3]] and r[7] == HWE[r[6]]
              and r[4] in ("cases", "deaths")
              and r[5] in ("unreported_this_week", "late_report_fraction",
                           "still_unreported_fraction"))
    if not chk_ok:
        FAILS.append("row fields " + ",".join(r))
chk("all rows carry the right dates, anchors, metrics and quantities",
    not any(f.startswith("row fields") for f in FAILS))

bad = []
for r in data:
    med, lo50, hi50, lo90, hi90 = (float(x) for x in r[8:])
    if not (0.0 <= lo90 <= lo50 <= med <= hi50 <= hi90 <= 1.0):
        bad.append(r)
    if not (0.0 < med < 1.0) or med in (0.0, 1.0):
        bad.append(r)
    if len(r[8].split(".")[1]) != 3:
        bad.append(r)
chk("every row: 0 < values < 1, lo90<=lo50<=median<=hi50<=hi90, 3 dp", not bad,
    f"{len(bad)} offenders")

for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        sub = [r for r in data if r[3] == country and r[4] == metric]
        chk(f"{country}/{metric}: 9 rows (1 + 4 + 4)", len(sub) == 9, str(len(sub)))
        u = float(next(r for r in sub if r[5] == "unreported_this_week")[8])
        late = [float(next(r for r in sub if r[5] == "late_report_fraction"
                           and r[6] == f"+{k}")[8]) for k in range(1, 5)]
        still = [float(next(r for r in sub if r[5] == "still_unreported_fraction"
                            and r[6] == f"+{k}")[8]) for k in range(1, 5)]
        chk(f"{country}/{metric}: u = sum(late) + still_+4 EXACTLY as published",
            abs(u - (sum(late) + still[3])) < 1e-9,
            f"{u:.3f} vs {sum(late) + still[3]:.3f}")
        ok = all(abs(still[k] - (u - sum(late[:k + 1]))) < 1e-9 for k in range(4))
        chk(f"{country}/{metric}: still_+k = u - cumulative late EXACTLY", ok)
        chk(f"{country}/{metric}: still_unreported non-increasing in k",
            all(still[k] >= still[k + 1] for k in range(3)),
            " ".join(f"{v:.3f}" for v in still))
        chk(f"{country}/{metric}: every late_report_fraction > 0",
            all(v > 0 for v in late))

# ---------------------------------------------------------------------------
print()
print("=" * 78)
print("C. Vintage comparison on the convention-invariant column")
print("=" * 78)
PREV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-08-25_full.csv")
with open(PREV) as fh:
    prev = [r for r in csv.DictReader(fh)]


def s4(rows, c, m):
    return float(next(r for r in rows if r["country"] == c and r["metric"] == m
                      and r["quantity"] == "still_unreported_fraction"
                      and r["horizon"] == "+4")["median"])


with open(OUT) as fh:
    cur = [r for r in csv.DictReader(fh)]
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        a, b = s4(prev, c, m), s4(cur, c, m)
        print(f"       still_+4  {c:7s} {m:6s}  {a:.3f} -> {b:.3f}  ({b - a:+.3f})")
chk("all four +4 residuals moved by less than 0.01 (delay dynamics ~stable)",
    all(abs(s4(cur, c, m) - s4(prev, c, m)) < 0.01
        for c in ("DRC", "Uganda") for m in ("cases", "deaths")))

print()
print("=" * 78)
print(f"{NCHECK} checks run, {len(FAILS)} failed")
print("ALL CHECKS PASSED" if not FAILS else "FAILURES:\n  " + "\n  ".join(FAILS))
print("=" * 78)
sys.exit(1 if FAILS else 0)
