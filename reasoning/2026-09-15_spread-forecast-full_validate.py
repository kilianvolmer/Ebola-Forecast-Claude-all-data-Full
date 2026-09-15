#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Independent self-check of forecasts/spread/2026-09-15_full.csv.

Re-derives every structural claim from the raw in-repo files rather than trusting the
model script, then enforces the task's coherence rules on the published CSV:

  * header exactly as specified
  * 8 rows per neighbour + 8 ANY_NEIGHBOUR rows = 88
  * probabilities in [0, 1], 2 dp, interior (no 0.00, no 1.00)
  * non-decreasing across +1 -> +4 for every neighbour x event
  * local_transmission <= imported_case at every neighbour x horizon
  * max_i p_i <= ANY <= sum_i p_i per event x horizon
  * DRC never appears as a neighbour_country
  * forecast_date / anchor_date / horizon_date / days_from_anchor internally consistent
    and the horizons are the four Sunday week-endings on/after forecast_date
"""

import csv
import datetime
import json
import os
import sys

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV_PATH = os.path.join(REPO, "forecasts/spread/2026-09-15_full.csv")
DRC_TS = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
DRC_META = os.path.join(REPO, "data/processed/DRC_numerical_data_daily_metadata.json")
UGA_TS = os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_cases.csv")
SPREAD = os.path.join(REPO, "data/spread-summaries/spread_summary.json")
POE = os.path.join(REPO, "data/raw/bdbv2026_mobility_data/data/cross-border-movements/"
                         "processed/cross_border__poe_passengers__static.csv")
OSRM = os.path.join(REPO, "data/raw/bdbv2026_mobility_data/data/osrm/processed/"
                          "osrm__travel_time__static.matrix.csv")

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
          "neighbour_country", "event", "horizon", "horizon_date", "probability"]
NEIGHBOURS = ["Uganda", "South Sudan", "Rwanda", "Kenya", "Burundi",
              "Central African Republic", "Republic of the Congo", "Tanzania",
              "Zambia", "Angola"]
EVENTS = ["imported_case", "local_transmission"]
FORECAST_DATE = "2026-09-15"
ANCHOR_DATE = "2026-09-12"

fails = []


def check(cond, msg):
    if cond:
        print("  ok   %s" % msg)
    else:
        print("  FAIL %s" % msg)
        fails.append(msg)


# ---------------------------------------------------------------------------
print("A. Evidence re-derived from the raw files")
# ---------------------------------------------------------------------------
series = {}
with open(DRC_TS) as fh:
    for row in csv.DictReader(fh):
        if row["national_cumulative_confirmed_cases"]:
            series[row["date"]] = (
                int(row["national_cumulative_confirmed_cases"]),
                int(row["national_cumulative_confirmed_deaths"])
                if row["national_cumulative_confirmed_deaths"] else None)

check(series[ANCHOR_DATE] == (7200, 3475),
      "DRC daily CSV at the anchor 2026-09-12 = 7,200 confirmed / 3,475 deaths")
check(max(series) == ANCHOR_DATE,
      "2026-09-12 is the last dated row with a confirmed-case value (%s)" % max(series))

meta = json.load(open(DRC_META))
fb = meta["insp_fallback"]
check(fb["date"] == "2026-09-12" and int(fb["report_number"]) == 121
      and int(fb["values"]["national_cumulative_confirmed_cases"]) == 7200
      and int(fb["values"]["national_cumulative_confirmed_deaths"]) == 3475,
      "metadata insp_fallback points at INSP SitRep N.121 for 2026-09-12 (7,200/3,475)")
check(fb["post_url"] == "https://insp.cd/sitrep-n121-mvebdb-12-09-2026/",
      "metadata carries the SitRep N.121 source URL")
# Known parse artefact in the same block, RECORDED not used: the fallback grid read
# national_cumulative_recovered_cases as "7" for 2026-09-12 against 1,671 on
# 2026-09-10 in the CSV itself.  The forecast reads only confirmed cases and deaths,
# so it is unaffected; flagged in the reasoning note as a data caveat.
check(int(fb["values"]["national_cumulative_recovered_cases"]) == 7
      and series["2026-09-10"][0] == 7022,
      "recovered-cases fallback artefact ('7') is present but unused by this forecast")

spread = json.load(open(SPREAD))
by_loc = {}
for r in spread:
    by_loc.setdefault((r["country"], r["location"], r["location_level"]), []).append(r)

drc = by_loc[("DRC", "DRC", "country")][0]
check(drc["status"] == "active" and drc["last_confirmed_case_date"] == "2026-09-12",
      "spread_summary DRC country record: active, last confirmed case 2026-09-12")
check("7,200 confirmed cases and 3,475 confirmed deaths" in drc["spread_description"],
      "spread_summary quotes 7,200 / 3,475 for SitRep N.121 (agrees with the CSV)")

uga = by_loc[("Uganda", "Uganda", "country")][0]
check(uga["status"] == "ended" and uga["last_confirmed_case_date"] == "2026-06-21",
      "spread_summary Uganda country record: ENDED, last confirmed case 2026-06-21")
check("situation report 17, with data as of 6 September 2026, lists Uganda's outbreak "
      "status as ended" in uga["spread_description"],
      "WHO external situation report 17 (data as of 6 Sep 2026) still lists Uganda ended")

sud = by_loc[("DRC", "Sud Ubangi", "province")][0]
check(sud["status"] == "active" and sud["first_case_date"] == "2026-09-10",
      "Sud Ubangi is a NEW affected province, first case 2026-09-10")
check("Bulu health zone" in sud["spread_description"]
      and "left South Kivu Province on 10 July 2026" in sud["spread_description"],
      "Sud Ubangi reached through Bulu HZ by a traveller who left South Kivu on 10 Jul")

# active provinces at the anchor, from the province-level records
prov_status = {r["location"]: (r["status"], r["last_confirmed_case_date"])
               for r in spread
               if r["country"] == "DRC" and r["location_level"] == "province"}
check(sorted(p for p, (s, _) in prov_status.items() if s == "active")
      == ["Bas Uélé", "Haut-Uélé", "Ituri", "North Kivu", "Sud Ubangi", "Tshopo"],
      "six provinces active + South Kivu ended = seven affected provinces")

# days since last confirmed case for the border-relevant health zones
anchor = datetime.date(2026, 9, 12)
zones = {r["location"]: r for r in spread
         if r["country"] == "DRC" and r["location_level"] == "health_zone"}


def dsl(name):
    d = zones[name]["last_confirmed_case_date"]
    return (anchor - datetime.date(*map(int, d.split("-")))).days


for z, faces, expect in [("Tchomia", "Uganda / Lake Albert-Ntoroko", 0),
                         ("Mutwanga", "Uganda / Kasindi-Mpondwe", 0),
                         ("Ganga", "CAR / Uele axis", 1),
                         ("Logo", "Uganda / West Nile", 8),
                         ("Kayna", "nearest active zone to Rwanda", 8),
                         ("Rimba", "Uganda / Mahagi territory", 11),
                         ("Aru", "Uganda and South Sudan", 15),
                         ("Boga", "Uganda / Ntoroko", 19),
                         ("Gombari", "South Sudan axis", 23),
                         ("Viadana", "CAR", 25),
                         ("Ariwara", "Uganda / Odramacaku", 26),
                         ("Buta", "CAR", 31),
                         ("Mahagi", "Uganda / Goli", 47),
                         ("Adja", "Uganda / South Sudan", 48),
                         ("Goma", "Rwanda / Gisenyi", 110)]:
    check(dsl(z) == expect,
          "%-9s (%s): %d days since last confirmed case" % (z, faces, expect))

check(zones["Mahagi"]["status"] == "silent" and dsl("Mahagi") > 42,
      "Mahagi has passed the 42-day threshold (silent)")
check(zones["Goma"]["status"] == "ended",
      "Goma health zone (the Rwanda crossing) is ended, no case since 2026-05-25")

# Uganda's zero-event record
with open(UGA_TS) as fh:
    urows = list(csv.DictReader(fh))
check(urows[-1]["cumulative_confirmed_cases"] == "20"
      and all(int(r["new_confirmed_cases"]) == 0
              for r in urows if r["date"] > "2026-06-21"),
      "Uganda case series: flat at 20 confirmed, zero new cases after 2026-06-21")

# observed Uganda point-of-entry passenger volumes
with open(POE) as fh:
    poe = {r["nom"]: int(r["mean_daily_passengers"]) for r in csv.DictReader(fh)}
check(poe == {"Ariwara": 448, "Aru": 566, "Binza": 131, "Boga": 264,
              "Kamango": 1308, "Mahagi": 593, "Mutwanga": 1047},
      "observed Uganda PoE passengers/day match the mirrored Imperial MRC GIDA file")

# OSRM matrix: the routes the forecast leans on
with open(OSRM) as fh:
    rdr = csv.reader(fh)
    hdr = next(rdr)
    oidx = {c: i for i, c in enumerate(hdr[1:])}
    omat = {row[0]: row[1:] for row in rdr}
check(len(omat) == 519 and len(oidx) == 519, "OSRM matrix is 519 x 519 health zones")


def tmin(a, b):
    v = omat[a][oidx[b]]
    return None if v in ("NA", "") else float(v)


for a, b, lo, hi in [("Bunia", "Tchomia", 83, 84), ("Beni", "Mutwanga", 105, 106),
                     ("Katwa", "Mutwanga", 151, 152), ("Bunia", "Mahagi", 198, 199),
                     ("Katwa", "Goma", 238, 239), ("Kayna", "Goma", 148, 149),
                     ("Ganga", "Bili (Bas-Uele)", 390, 391),
                     ("Bulu", "Zongo", 436, 437), ("Bulu", "Libenge", 384, 385),
                     ("Katwa", "Uvira", 488, 489)]:
    t = tmin(a, b)
    check(t is not None and lo <= t <= hi,
          "OSRM %s -> %s = %.1f min" % (a, b, t if t else float("nan")))

# ---------------------------------------------------------------------------
print("\nB. Published CSV structure")
# ---------------------------------------------------------------------------
with open(CSV_PATH) as fh:
    rdr = csv.reader(fh)
    hdr = next(rdr)
    rows = [r for r in rdr]

check(hdr == HEADER, "header matches the specified column list")
check(len(rows) == 88, "88 data rows (10 neighbours x 2 events x 4 horizons + 8)")

P = {}
for r in rows:
    fdate, adate, dfa, src, nb, ev, hor, hdate, prob = r
    check_key = (nb, ev, hor)
    P[check_key] = float(prob)
    if fdate != FORECAST_DATE:
        fails.append("bad forecast_date %s" % fdate)
    if adate != ANCHOR_DATE:
        fails.append("bad anchor_date %s" % adate)
    if src != "DRC":
        fails.append("bad source_countries %s" % src)
    if ev not in EVENTS:
        fails.append("bad event %s" % ev)
    a = datetime.date(*map(int, adate.split("-")))
    h = datetime.date(*map(int, hdate.split("-")))
    if (h - a).days != int(dfa):
        fails.append("days_from_anchor %s inconsistent with %s" % (dfa, hdate))
    if len(prob.split(".")[1]) != 2:
        fails.append("probability %s not 2 dp" % prob)

check(all(f == FORECAST_DATE for f, *_ in rows), "every row carries forecast_date")
names = sorted({r[4] for r in rows})
check(names == sorted(NEIGHBOURS + ["ANY_NEIGHBOUR"]),
      "neighbour set is the 10 targets plus ANY_NEIGHBOUR")
check("DRC" not in names and "Democratic Republic of the Congo" not in names,
      "the affected country DRC never appears as a neighbour_country")
check("France" not in names and "Germany" not in names and "Ethiopia" not in names,
      "non-adjacent importation/medevac countries are excluded")

hd = sorted({(r[6], r[7], int(r[2])) for r in rows})
check(hd == [("+1", "2026-09-20", 8), ("+2", "2026-09-27", 15),
             ("+3", "2026-10-04", 22), ("+4", "2026-10-11", 29)],
      "horizons +1..+4 = 2026-09-20/27, 10-04, 10-11 at 8/15/22/29 days from anchor")
check(all(datetime.date(*map(int, d.split("-"))).weekday() == 6
          for _, d, _ in hd), "every horizon_date is a Sunday (this outbreak's "
                              "WHO reporting week-ending)")
check(min(d for _, d, _ in hd) >= FORECAST_DATE,
      "the first horizon is on/after forecast_date 2026-09-15")
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    n = sum(1 for r in rows if r[4] == nb)
    if n != 8:
        fails.append("%s has %d rows, expected 8" % (nb, n))
check(all(sum(1 for r in rows if r[4] == nb) == 8
          for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]), "exactly 8 rows per country")

# ---------------------------------------------------------------------------
print("\nC. Coherence rules")
# ---------------------------------------------------------------------------
HORS = ["+1", "+2", "+3", "+4"]
check(all(0.0 <= v <= 1.0 for v in P.values()), "all probabilities in [0, 1]")
check(all(0.0 < v < 1.0 for v in P.values()),
      "all probabilities strictly interior (no 0.00, no 1.00)")

mono = all(P[(nb, ev, HORS[k])] >= P[(nb, ev, HORS[k - 1])]
           for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"] for ev in EVENTS
           for k in range(1, 4))
check(mono, "cumulative probabilities non-decreasing across +1 -> +4 everywhere")

dom = all(P[(nb, "local_transmission", h)] <= P[(nb, "imported_case", h)]
          for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"] for h in HORS)
check(dom, "local_transmission <= imported_case at every country x horizon")

for ev in EVENTS:
    for h in HORS:
        vals = [P[(nb, ev, h)] for nb in NEIGHBOURS]
        a = P[("ANY_NEIGHBOUR", ev, h)]
        check(max(vals) - 1e-9 <= a <= sum(vals) + 1e-9,
              "%s %s: max %.2f <= ANY %.2f <= sum %.2f" % (ev, h, max(vals), a,
                                                           sum(vals)))
        # Independence reconstruction.  ANY is computed in the model on the UNROUNDED
        # p_i, then clipped into [max_i, sum_i] of the published rows.  Publication
        # rounding has a 0.01 FLOOR, so every published p_i >= its unrounded value and
        # 1 - prod(1 - p_i_published) is therefore an UPPER bound on the unrounded
        # independent aggregate.  The correct two-sided test is thus
        #     max_i p_i  <=  ANY  <=  max( max_i p_i , 1 - prod(1 - p_i_published) ).
        # For local_transmission nine of ten neighbours sit on the 0.01 floor
        # (unrounded 0.0007-0.0031), so the rounded product is far above the truth and
        # a tight two-sided band against it would be the wrong test.
        prod = 1.0
        for v in vals:
            prod *= (1 - v)
        ub = max(max(vals), 1 - prod)
        check(max(vals) - 1e-9 <= a <= ub + 1e-9,
              "%s %s: max %.2f <= ANY %.2f <= 1-prod(1-p_i_published) %.3f "
              "(upper bound, since 0.01-floor rounding inflates the product)"
              % (ev, h, max(vals), a, 1 - prod))

# ordering the evidence demands
o = [(nb, P[(nb, "imported_case", "+4")]) for nb in NEIGHBOURS]
o.sort(key=lambda t: -t[1])
check(o[0][0] == "Uganda",
      "Uganda is the highest-risk neighbour at +4 (only realised importation route)")
check(P[("South Sudan", "imported_case", "+4")]
      >= P[("Rwanda", "imported_case", "+4")],
      "South Sudan >= Rwanda at +4, as WHO's IHR EC importation tier requires")
check(P[("Burundi", "imported_case", "+4")]
      <= P[("Rwanda", "imported_case", "+4")],
      "Burundi <= Rwanda (South Kivu has had no case since 2026-05-29)")

print("\n%s" % ("ALL CHECKS PASSED" if not fails
                else "%d FAILURES:\n  %s" % (len(fails), "\n  ".join(fails))))
sys.exit(1 if fails else 0)
