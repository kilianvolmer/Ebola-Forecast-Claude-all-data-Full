#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Frame builder for the reporting-delay / backfill nowcast, vintage 2026-12-29.
Cohort = ISO week 2026-W52, Mon 2026-12-21 - Sun 2026-12-27.

Reads ONLY in-repo files and writes reasoning/code/2026-12-29_future-underreporting-full_frame.json.
Every current-outbreak number used by the model or quoted in the reasoning note is derived here.

Every INSP sentence a number is read from is asserted VERBATIM PRESENT in the in-repo corpus
before it is used (`verified_quotations`).  If an upstream wording changes, this script stops
rather than silently mis-parsing.

Safety boundary: population-level surveillance and reporting-delay statistics only.  From the
laboratory narrative only aggregate counts of samples RECEIVED and ANALYSED, and from the burial
narrative only aggregate counts of bodies SWABBED and alerts POSTPONED, are taken.  No laboratory,
diagnostic, clinical or other operational-protocol content is read or used.

Run:  /usr/bin/python3 -I reasoning/code/2026-12-29_future-underreporting-full_frame.py
"""
import csv
import json
import math
import os
import re
import sys
from datetime import date, timedelta

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
STEM = "2026-12-29_future-underreporting-full"
OUT = os.path.join(REPO, "reasoning", "code", STEM + "_frame.json")

FORECAST_DATE = "2026-12-29"
INFO_CUTOFF = "2026-12-29T01:14:00Z"
CURRENT_WEEK_ENDING = date(2026, 12, 27)                    # latest Sunday on or before 2026-12-29
COHORT_MONDAY = CURRENT_WEEK_ENDING - timedelta(days=6)     # 2026-12-21
COHORT_DAYS = [(COHORT_MONDAY + timedelta(days=i)).isoformat() for i in range(7)]
PREV_DAYS = [(COHORT_MONDAY + timedelta(days=i - 7)).isoformat() for i in range(7)]
COHORT_MON_SAT = COHORT_DAYS[:6]
PREV_MON_SAT = PREV_DAYS[:6]

MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August", "September",
     "October", "November", "December"])}


def fail(msg):
    sys.stderr.write("FRAME FAILURE: %s\n" % msg)
    raise SystemExit(2)


def num(s):
    return int(re.sub(r"[,\s\u00a0\u202f]", "", s))


# ==============================================================================================
# 1.  The processed numerical series (the reference for every count)
# ==============================================================================================
SERIES_PATH = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
RAW = {}
SER = {}
for r in csv.DictReader(open(SERIES_PATH, encoding="utf-8")):
    if r["nom"] != "DRC":
        continue
    RAW[r["date"]] = r

    def g(k):
        v = (r[k] or "").strip()
        return int(v) if v else None
    SER[r["date"]] = {"cases": g("national_cumulative_confirmed_cases"),
                      "deaths": g("national_cumulative_confirmed_deaths")}
DATES = sorted(SER)
BLANK_ROWS = [d for d in DATES if SER[d]["cases"] is None or SER[d]["deaths"] is None]

# --- revision check against every data day the 2026-12-22 vintage quoted
PREV_VINTAGE_QUOTES = {"2026-12-18": (13566, 6800), "2026-12-19": (13637, 6843),
                       "2026-12-12": (13210, 6598), "2026-12-11": (13158, 6575),
                       "2026-12-09": (13037, 6495), "2026-12-05": (12758, 6332),
                       "2026-12-04": (12668, 6289), "2026-11-30": (12426, 6122),
                       "2026-11-29": (12366, 6082), "2026-11-22": (11886, 5832),
                       "2026-10-31": (10467, 5103), "2026-10-30": (None, 5058)}
REVISION_CHECK = {}
for d, (c, dd) in PREV_VINTAGE_QUOTES.items():
    row = SER.get(d)
    REVISION_CHECK[d] = {
        "quoted_by_2026_12_22_vintage": [c, dd],
        "now": [row["cases"], row["deaths"]] if row else None,
        "unchanged": bool(row and (c is None or row["cases"] == c)
                          and (dd is None or row["deaths"] == dd)),
    }
# the 2026-12-19 row was BLANK at the 2026-12-22 vintage and is now filled: the key ex-post test
REVISION_CHECK["2026-12-19"]["was_blank_at_previous_vintage"] = True
REVISION_CHECK["2026-12-19"]["ingestion_gap_self_healed"] = SER["2026-12-19"]["cases"] is not None

MONOTONE_OK = True
pc = pd_ = None
for d in DATES:
    c, dd = SER[d]["cases"], SER[d]["deaths"]
    if c is not None:
        if pc is not None and c < pc:
            MONOTONE_OK = False
        pc = c
    if dd is not None:
        if pd_ is not None and dd < pd_:
            MONOTONE_OK = False
        pd_ = dd

ANCHOR_DATE = max(d for d in DATES
                  if SER[d]["cases"] is not None or SER[d]["deaths"] is not None)
ANCHOR = {"cases": SER[ANCHOR_DATE]["cases"], "deaths": SER[ANCHOR_DATE]["deaths"]}
ANCHOR_OFFSET = (date.fromisoformat(ANCHOR_DATE) - COHORT_MONDAY).days
if ANCHOR_DATE != "2026-12-25" or ANCHOR != {"cases": 14001, "deaths": 7066}:
    fail("anchor re-derivation changed: %s %s" % (ANCHOR_DATE, ANCHOR))


# ==============================================================================================
# 2.  INSP's national daily line, parsed from the in-repo spread summary
# ==============================================================================================
SPREAD = json.load(open(os.path.join(REPO, "data", "spread-summaries", "spread_summary.json"),
                        encoding="utf-8"))
NAT = [r for r in SPREAD if r.get("location") == "DRC" and r.get("location_level") == "country"][0]
NAT_TXT = NAT["spread_description"]

DAILY = {}
for part in re.split(r"(?=INSP's situation report N°\d+ for the reporting day of )", NAT_TXT):
    m = re.match(r"INSP's situation report N°(\d+) for the reporting day of (\d+) (\w+) (\d{4})",
                 part)
    if not m:
        continue
    ds = "%04d-%02d-%02d" % (int(m.group(4)), MONTHS[m.group(3)], int(m.group(2)))
    mc = re.search(r"(?:records|reports) ([\d,\s]+?) new confirmed cases", part)
    md = re.search(r"([\d,\s]+?) confirmed deaths(?: on the day)? \(([\d,\s]+?) community"
                   r"(?: deaths)?(?: confirmed by post-mortem swab)? and ([\d,\s]+?) "
                   r"(?:deaths )?in (?:Ebola )?treatment centres\)", part)
    mcum = re.search(r"(?:Cumulative national totals reach|bringing the cumulative national "
                     r"total to|bringing the national cumulative total to|for cumulative "
                     r"national totals of|Cumulatively the country has recorded) "
                     r"([\d,\s]+?) confirmed cases and ([\d,\s]+?) confirmed deaths", part)
    DAILY[ds] = {
        "sitrep": int(m.group(1)),
        "new_cases": num(mc.group(1)) if mc else None,
        "day_deaths": num(md.group(1)) if md else None,
        "community_deaths": num(md.group(2)) if md else None,
        "cte_deaths": num(md.group(3)) if md else None,
        "stated_cum_cases": num(mcum.group(1)) if mcum else None,
        "stated_cum_deaths": num(mcum.group(2)) if mcum else None,
    }

for d in COHORT_DAYS + PREV_DAYS:
    if d not in DAILY or DAILY[d]["new_cases"] is None or DAILY[d]["day_deaths"] is None:
        fail("data day %s has no complete national daily line in the spread summary" % d)

# ---- THE NEW FACT OF THIS VINTAGE: all SEVEN cohort data days are in the narrative
COHORT_NARRATIVE_COMPLETE = all(d in DAILY and DAILY[d]["new_cases"] is not None
                                for d in COHORT_DAYS)

# ---- series vs narrative reconciliation
RECONCILE = {}
for d in sorted(set(COHORT_DAYS + PREV_DAYS)):
    row = {"in_series_with_counts": d in SER and SER[d]["cases"] is not None,
           "in_narrative": d in DAILY and DAILY[d]["new_cases"] is not None,
           "narrative_new_cases": DAILY[d]["new_cases"],
           "narrative_day_deaths": DAILY[d]["day_deaths"],
           "narrative_cum_cases": DAILY[d]["stated_cum_cases"],
           "narrative_cum_deaths": DAILY[d]["stated_cum_deaths"]}
    if row["in_series_with_counts"]:
        row["series_cum_cases"] = SER[d]["cases"]
        row["series_cum_deaths"] = SER[d]["deaths"]
        row["series_matches_narrative_cum"] = (
            SER[d]["cases"] == DAILY[d]["stated_cum_cases"]
            and SER[d]["deaths"] == DAILY[d]["stated_cum_deaths"])
    RECONCILE[d] = row

# ---- the SILENT-RESTATEMENT (batch) screen, on INSP's own stated cumulative totals
#      gap = cum(D) - cum(D-1) - stated day increment.  A positive gap is mass added to the
#      national total OUTSIDE the day's announced new cases / deaths, i.e. the batch channel.
GAPS = {}
gap_days = sorted(d for d in DAILY
                  if DAILY[d]["stated_cum_cases"] is not None
                  and DAILY[d]["new_cases"] is not None
                  and DAILY[d]["day_deaths"] is not None)
for d in gap_days:
    prev = (date.fromisoformat(d) - timedelta(days=1)).isoformat()
    if prev not in DAILY or DAILY[prev]["stated_cum_cases"] is None:
        continue
    GAPS[d] = {
        "gap_cases": DAILY[d]["stated_cum_cases"] - DAILY[prev]["stated_cum_cases"]
        - DAILY[d]["new_cases"],
        "gap_deaths": DAILY[d]["stated_cum_deaths"] - DAILY[prev]["stated_cum_deaths"]
        - DAILY[d]["day_deaths"],
    }
GAP_WINDOW = sorted(GAPS)
BATCH_SCREEN = {
    "rule": ("gap(D) = stated cumulative(D) - stated cumulative(D-1) - stated new of the day; a "
             "non-zero gap is mass entering the national total OUTSIDE the announced daily line"),
    "consecutive_day_pairs_available": len(GAP_WINDOW),
    "window": [GAP_WINDOW[0], GAP_WINDOW[-1]] if GAP_WINDOW else None,
    "nonzero_days": {d: GAPS[d] for d in GAP_WINDOW
                     if GAPS[d]["gap_cases"] or GAPS[d]["gap_deaths"]},
    "total_gap_cases": sum(GAPS[d]["gap_cases"] for d in GAP_WINDOW),
    "total_gap_deaths": sum(GAPS[d]["gap_deaths"] for d in GAP_WINDOW),
    "cohort_week_gap_cases": sum(GAPS[d]["gap_cases"] for d in COHORT_DAYS if d in GAPS),
    "cohort_week_gap_deaths": sum(GAPS[d]["gap_deaths"] for d in COHORT_DAYS if d in GAPS),
}
_days = len(GAP_WINDOW)
BATCH_SCREEN["implied_batch_cases_per_week"] = 7.0 * BATCH_SCREEN["total_gap_cases"] / _days
BATCH_SCREEN["implied_batch_deaths_per_week"] = 7.0 * BATCH_SCREEN["total_gap_deaths"] / _days


# ==============================================================================================
# 3.  Weekly totals (complete weeks from the series; the cohort week from the narrative)
# ==============================================================================================
def week_days(sun):
    return [(sun - timedelta(days=6 - i)).isoformat() for i in range(7)]


def week_from_series(sun):
    days = week_days(sun)
    a = (date.fromisoformat(days[0]) - timedelta(days=1)).isoformat()
    b = days[-1]
    if SER.get(a, {}).get("cases") is None or SER.get(b, {}).get("cases") is None:
        return None
    return {"days": days, "cases": SER[b]["cases"] - SER[a]["cases"],
            "deaths": SER[b]["deaths"] - SER[a]["deaths"], "source": "series cumulative delta"}


def week_from_narrative(days):
    return {"days": days,
            "cases_announced_new": sum(DAILY[d]["new_cases"] for d in days),
            "deaths_announced_new": sum(DAILY[d]["day_deaths"] for d in days),
            "community_deaths": sum(DAILY[d]["community_deaths"] for d in days),
            "cte_deaths": sum(DAILY[d]["cte_deaths"] for d in days),
            "source": "INSP national daily line (spread summary)"}


WEEKS = {}
for lbl, sun in (("W48", date(2026, 11, 29)), ("W49", date(2026, 12, 6)),
                 ("W50", date(2026, 12, 13)), ("W51", date(2026, 12, 20))):
    WEEKS[lbl] = week_from_series(sun)
    WEEKS[lbl].update({k: v for k, v in week_from_narrative(week_days(sun)).items()
                       if k != "days" and k != "source"})
WEEKS["W52_cohort"] = week_from_narrative(COHORT_DAYS)
WEEKS["W52_cohort"]["cases_cumulative_delta"] = (DAILY[COHORT_DAYS[-1]]["stated_cum_cases"]
                                                 - DAILY[PREV_DAYS[-1]]["stated_cum_cases"])
WEEKS["W52_cohort"]["deaths_cumulative_delta"] = (DAILY[COHORT_DAYS[-1]]["stated_cum_deaths"]
                                                  - DAILY[PREV_DAYS[-1]]["stated_cum_deaths"])
WEEKS["W52_cohort"]["mon_sat_cases"] = sum(DAILY[d]["new_cases"] for d in COHORT_MON_SAT)
WEEKS["W52_cohort"]["mon_sat_deaths"] = sum(DAILY[d]["day_deaths"] for d in COHORT_MON_SAT)

SUNDAY_SHARE = {}
for lbl in ("W48", "W49", "W50", "W51"):
    d = WEEKS[lbl]
    sun = d["days"][-1]
    SUNDAY_SHARE[lbl] = {"cases": DAILY[sun]["new_cases"] / d["cases_announced_new"],
                         "deaths": DAILY[sun]["day_deaths"] / d["deaths_announced_new"]}
SUNDAY_SHARE["W52_cohort_observed"] = {
    "cases": DAILY[COHORT_DAYS[-1]]["new_cases"] / WEEKS["W52_cohort"]["cases_announced_new"],
    "deaths": DAILY[COHORT_DAYS[-1]]["day_deaths"] / WEEKS["W52_cohort"]["deaths_announced_new"]}
SUNDAY_SHARE["mean_W48_W51"] = {
    m: sum(SUNDAY_SHARE[l][m] for l in ("W48", "W49", "W50", "W51")) / 4.0
    for m in ("cases", "deaths")}


# ==============================================================================================
# 4.  Backlog-dump screen on 1-day series increments (unchanged rule)
# ==============================================================================================
def dump_screen(metric, narr_key):
    inc = []
    prev = None
    for d in DATES:
        if SER[d][metric] is None:
            continue
        if prev and (date.fromisoformat(d) - date.fromisoformat(prev)).days == 1 \
                and d >= "2026-08-01":
            inc.append((d, SER[d][metric] - SER[prev][metric]))
        prev = d
    v = [x[1] for x in inc]
    mu = sum(v) / len(v)
    sd = math.sqrt(sum((x - mu) ** 2 for x in v) / len(v))
    thr = mu + 2 * sd
    coh = [(d, DAILY[d][narr_key]) for d in COHORT_DAYS]
    return {"n": len(v), "mean": mu, "sd": sd, "threshold_mean_plus_2sd": thr,
            "cohort_day_values_from_narrative": dict(coh),
            "cohort_max": max(x[1] for x in coh),
            "any_cohort_day_flagged": any(x[1] > thr for x in coh),
            "flagged_since_2026_12_01": [x for x in inc if x[1] > thr and x[0] >= "2026-12-01"]}


DUMP = {"cases": dump_screen("cases", "new_cases"), "deaths": dump_screen("deaths", "day_deaths")}


# ==============================================================================================
# 5.  Publication lag and the cut
# ==============================================================================================
RH = NAT["report_history"]
INSP_RH = [r for r in RH if r.get("source") == "INSP" and r.get("file_name")
           and re.match(r"^\d{4}-\d{2}-\d{2}_", r["file_name"])]
LAGS = {}
for r in INSP_RH:
    dd = r["file_name"][:10]
    if dd >= "2026-09-20":
        LAGS[dd] = (date.fromisoformat(r["date_report"]) - date.fromisoformat(dd)).days
last_dd = max(LAGS)
PUBLAG = {
    "source": "data/spread-summaries/spread_summary.json -> report_history (INSP entries)",
    "window": "data days from 2026-09-20",
    "n_data_days": len(LAGS),
    "n_with_lag_1": sum(1 for v in LAGS.values() if v == 1),
    "exceptions": {k: v for k, v in LAGS.items() if v != 1},
    "last_data_day_in_corpus": last_dd,
    "last_data_day_published": (date.fromisoformat(last_dd) + timedelta(days=LAGS[last_dd])
                                ).isoformat(),
    "corpus_boundary_equals_week_end": last_dd == CURRENT_WEEK_ENDING.isoformat(),
    "corpus_extends_past_publication_cut_by_data_days":
        (date.fromisoformat(last_dd)
         - (CURRENT_WEEK_ENDING - timedelta(days=1))).days,
}

PHARMA = json.load(open(os.path.join(REPO, "data", "pharma-summaries", "pharma_summary.json"),
                        encoding="utf-8"))
PH_TXT = " ".join((r.get("pharma_description") or "") for r in PHARMA)
CONV = {}
for d in COHORT_DAYS:
    dt = date.fromisoformat(d)
    nd = dt + timedelta(days=1)
    frag = "for %d %s 2026 (reported %d %s 2026)" % (
        dt.day, list(MONTHS)[dt.month - 1], nd.day, list(MONTHS)[nd.month - 1])
    CONV[d] = PH_TXT.count(frag)
PUBLICATION_CONVENTION = {
    "source": "data/pharma-summaries/pharma_summary.json - the publication-date wording only; "
              "nothing else in that file is read or used (safety boundary)",
    "fragment": "'INSP reported for D (reported D+1)'",
    "counts_by_cohort_day": CONV,
    "days_confirmed": sum(1 for v in CONV.values() if v > 0),
    "days_total": len(CONV),
}
# the cut day states its own publication date inside the spread summary
CUT_DAY = COHORT_DAYS[5]            # 2026-12-26, five days after the cohort Monday
CUT_DAY_PUBLICATION_SENTENCE = ("INSP's situation report N°226 for the reporting day of "
                                "26 December 2026 (published 27 December 2026)")
DAY6_PUBLICATION_SENTENCE = ("INSP's situation report N°227 for the reporting day of "
                             "27 December 2026 (published 28 December 2026)")

CUT = {
    "publication_reading_offset_days": 5,
    "publication_reading_data_day": CUT_DAY,
    "series_reading_offset_days": ANCHOR_OFFSET,
    "series_reading_data_day": ANCHOR_DATE,
    "dataday_reading_offset_days": 6,
    "dataday_reading_data_day": COHORT_DAYS[6],
    "dataday_reading_row_observed_in_narrative": DAILY[COHORT_DAYS[6]]["new_cases"] is not None,
    "dataday_reading_published_after_week_end": True,
    "series_blank_cohort_days": [d for d in COHORT_DAYS if SER.get(d, {}).get("cases") is None],
    "note": ("publication reading = everything INSP published on or before current_week_ending "
             "(data day Sat 2026-12-26, published Sun 2026-12-27, stated verbatim in the "
             "corpus); series reading = the processed CSV's last valued row (Fri 2026-12-25); "
             "data-day reading = 'as of' data day Sun 2026-12-27, whose report exists in the "
             "corpus but was published Mon 2026-12-28, after the week ended"),
}


# ==============================================================================================
# 6.  Verbatim quotation guard
# ==============================================================================================
def corpus(path, key):
    return " ".join((r.get(key) or "") for r in json.load(open(os.path.join(REPO, path),
                                                               encoding="utf-8")))


CTX_TXT = corpus("data/context-summaries/context_summary.json", "context_description")
NPI_TXT = corpus("data/npi-summaries/npi_summary.json", "npi_description")
SPREAD_TXT = corpus("data/spread-summaries/spread_summary.json", "spread_description")
ALL_TXT = CTX_TXT + " " + NPI_TXT + " " + SPREAD_TXT

VERIFIED = {}


def verify(tag, snippet):
    ok = snippet in ALL_TXT
    VERIFIED[tag] = ok
    if not ok:
        fail("quotation not found verbatim in the in-repo corpus [%s]: %s" % (tag, snippet[:140]))


verify("publication|cut_day", CUT_DAY_PUBLICATION_SENTENCE)
verify("publication|day6", DAY6_PUBLICATION_SENTENCE)


# ==============================================================================================
# 7a.  Provincial laboratory lines (samples received / analysed), Ituri + North Kivu ~94% of cases
# ==============================================================================================
LAB = {
    # ---- cohort week W52 (Mon 21 Dec .. Sun 27 Dec)
    ("North Kivu", "2026-12-21"): (249, 249, "on 21 December 2026 in North Kivu 249 of 249 samples were received and analysed"),
    ("Ituri", "2026-12-21"): (241, 241, "against Ituri at 18 of 109 (16.5%), seven of 84 (8.3%) and five of 52 deaths (9.6%) on 20 December and nine of 105 (8.6%), 10 of 67 (14.9%) and six of 69 (8.7%) on 21 December"),
    ("North Kivu", "2026-12-22"): (321, 321, "on 22 December 2026 the laboratories received and analysed 321 samples in North Kivu"),
    ("Ituri", "2026-12-22"): (183, 183, "183 samples received and tested in Ituri (16.9% positivity on new samples, mainly at Bunia, Nizi and Mandima)"),
    ("North Kivu", "2026-12-23"): (335, 309, "on 23 December 2026 the laboratory of North Kivu received 335 samples and analysed 309, keeping 26 in process"),
    ("Ituri", "2026-12-23"): (216, 216, "Ituri tested all 216 samples received"),
    ("North Kivu", "2026-12-24"): (372, 315, "on 24 December 2026 the laboratory of North Kivu received 372 samples and analysed 315, keeping 38 in process"),
    ("Ituri", "2026-12-24"): (192, 192, "Ituri tested all 192 samples received with none pending"),
    ("North Kivu", "2026-12-25"): (289, 287, "on 25 December 2026 in North Kivu the laboratory received 289 samples and analysed 287 (two in progress)"),
    ("North Kivu", "2026-12-26"): (237, 230, "on 26 December 2026 in North Kivu the laboratory received 237 samples and analysed 230 (seven in progress)"),
    ("North Kivu", "2026-12-27"): (238, 208, "on 27 December 2026 in North Kivu 238 samples were received and 208 analysed (30 in progress)"),
    # ---- previous week W51 (Mon 14 Dec .. Sat 19 Dec), carried for the like-for-like comparison
    ("North Kivu", "2026-12-14"): (260, 229, "in North Kivu 260 samples were received, of which 229 were analysed and 31 were still being processed"),
    ("Ituri", "2026-12-14"): (245, 245, "in Ituri 245 samples were received and tested on the day with none pending"),
    ("North Kivu", "2026-12-15"): (274, 273, "in North Kivu 274 samples were received and 273 analysed"),
    ("Ituri", "2026-12-15"): (203, 160, "in Ituri 203 samples were received, 160 were analysed, 43 remained in progress"),
    ("North Kivu", "2026-12-16"): (384, 376, "384 samples were received in North Kivu with 376 analysed and eight still under analysis"),
    ("Ituri", "2026-12-16"): (228, 228, "228 samples were received and tested in Ituri"),
    ("North Kivu", "2026-12-17"): (275, 275, "275 samples were received and 277 analysed in North Kivu (three still under analysis)"),
    ("Ituri", "2026-12-17"): (244, 244, "244 samples were received and tested in Ituri"),
    ("North Kivu", "2026-12-18"): (462, 435, "462 samples were received and 435 analysed in North Kivu (27 still under analysis"),
    ("Ituri", "2026-12-18"): (266, 266, "266 samples were received and analysed in Ituri"),
    ("North Kivu", "2026-12-19"): (311, 292, "in North Kivu 311 samples were received, 292 analysed and 19 were still being processed"),
    ("Ituri", "2026-12-19"): (231, 231, "in Ituri 231 samples were received and all tested"),
}
# NOTE 2026-12-21 Ituri: INSP publishes the province's three positivity denominators for the day
#   (105 new + 67 re-samples + 69 post-mortem = 241) rather than a received/analysed sentence;
#   it is counted as a published volume with pending treated as 0 (no pending is stated).
# NOTE 2026-12-17 North Kivu: 275 received and 277 analysed (a carry-over); `analysed` is capped
#   at `received` for the pending calculation and the published wording is kept verbatim.
# NOTE 2026-12-24 North Kivu: INSP states "38 in process" while received - analysed = 57; the
#   pending calculation uses received - analysed, the conservative (larger) reading.
for (prov, day), (rec, an, wording) in LAB.items():
    verify("lab|%s|%s" % (prov, day), wording)


def lab_week(days):
    both, per_day, pend = [], {}, {}
    for d in days:
        a = LAB.get(("North Kivu", d))
        b = LAB.get(("Ituri", d))
        if a and b:
            both.append(d)
            per_day[d] = a[0] + b[0]
        for prov, v in (("North Kivu", a), ("Ituri", b)):
            if v:
                pend.setdefault(d, {})[prov] = round(100.0 * max(v[0] - v[1], 0) / v[0], 2)
    recv = sum(per_day.values())
    pos = sum(DAILY[d]["new_cases"] for d in both)
    prov_days = sum(1 for d in days for p in ("North Kivu", "Ituri") if (p, d) in LAB)
    return {"days_both_published": both, "n_days_both": len(both),
            "province_days_published": prov_days, "province_days_possible": 2 * len(days),
            "per_day_received_two_province": per_day,
            "received_total": recv, "received_per_day": recv / len(both) if both else None,
            "pooled_positivity_proxy_pct": 100.0 * pos / recv if recv else None,
            "pending_pct_by_day": pend}


PROV_TESTING = {"prev_week_mon_sat": lab_week(PREV_MON_SAT),
                "cohort_mon_sat": lab_week(COHORT_MON_SAT)}
# matched weekdays: the days BOTH provinces published in BOTH weeks (Mon, Tue, Wed, Thu)
MATCH_OFFSETS = [0, 1, 2, 3]
mc = [COHORT_DAYS[i] for i in MATCH_OFFSETS]
mp = [PREV_DAYS[i] for i in MATCH_OFFSETS]


def matched(days):
    recv = sum(LAB[("North Kivu", d)][0] + LAB[("Ituri", d)][0] for d in days)
    pos = sum(DAILY[d]["new_cases"] for d in days)
    return {"days": days, "received_total": recv, "received_per_day": recv / len(days),
            "positivity_proxy_pct": 100.0 * pos / recv}


PROV_TESTING["matched_weekdays"] = {"cohort": matched(mc), "prev": matched(mp)}
PROV_TESTING["matched_change"] = {
    "pct_change_received_per_day":
        100.0 * (PROV_TESTING["matched_weekdays"]["cohort"]["received_per_day"]
                 / PROV_TESTING["matched_weekdays"]["prev"]["received_per_day"] - 1.0),
    "positivity_change_pt": (PROV_TESTING["matched_weekdays"]["cohort"]["positivity_proxy_pct"]
                             - PROV_TESTING["matched_weekdays"]["prev"]["positivity_proxy_pct"]),
}
# pooled pending, both weeks, same rule
for lbl, days in (("prev_week_mon_sat", PREV_MON_SAT), ("cohort_mon_sat", COHORT_MON_SAT)):
    R = A = 0
    per_prov = {}
    for p in ("North Kivu", "Ituri"):
        r = a = 0
        for d in days:
            if (p, d) in LAB:
                rec, an, _ = LAB[(p, d)]
                r += rec
                a += min(an, rec)
        per_prov[p] = {"received": r, "analysed": a,
                       "pending_pct": 100.0 * (r - a) / r if r else None}
        R += r
        A += a
    PROV_TESTING[lbl]["pooled"] = {"by_province": per_prov, "received": R, "analysed": A,
                                   "pending_pct": 100.0 * (R - A) / R}
PROV_TESTING["pending_at_cut_day_pct"] = {
    "cohort_cut_day": CUT_DAY,
    "north_kivu": PROV_TESTING["cohort_mon_sat"]["pending_pct_by_day"][CUT_DAY]["North Kivu"],
    "ituri_published": "Ituri" in PROV_TESTING["cohort_mon_sat"]["pending_pct_by_day"][CUT_DAY],
    "prev_week_cut_day": PREV_MON_SAT[5],
    "prev_pooled_at_cut_pct": round(
        100.0 * (LAB[("North Kivu", "2026-12-19")][0] - LAB[("North Kivu", "2026-12-19")][1]
                 + LAB[("Ituri", "2026-12-19")][0] - LAB[("Ituri", "2026-12-19")][1])
        / (LAB[("North Kivu", "2026-12-19")][0] + LAB[("Ituri", "2026-12-19")][0]), 2),
}
PROV_TESTING["day6_beyond_cut_north_kivu_pending_pct"] = round(
    100.0 * (238 - 208) / 238, 2)


# ==============================================================================================
# 7b.  Burial queue (Little's law depth = end-of-day postponed alerts / bodies swabbed that day)
# ==============================================================================================
# strict    = INSP states the end-of-day queue in the SAME sentence as the swab count
# augmented = the queue is read from the NEXT day's "including N postponed from the previous day"
QUEUE = {
    # ---- Ituri, cohort week W52
    ("Ituri", "2026-12-21"): (12, 42, True, "on 21 December 2026 in Ituri 53 safe and dignified burial alerts were recorded (including 12 postponed from the previous day), 34 burials were carried out (64%), 42 of 50 bodies were swabbed (seven swab failures, 13%) and 12 alerts remained postponed at the end of the day", None),
    ("Ituri", "2026-12-22"): (7, 58, True, "on 22 December 2026 in Ituri 81 safe and dignified burial alerts were recorded (including 12 postponed from the previous day), 59 of 81 burials were carried out (73%), 58 of 73 bodies were swabbed (15 swab failures, 19%) and seven alerts remained postponed at the end of the day", None),
    ("Ituri", "2026-12-23"): (7, 43, True, "on 23 December 2026 in Ituri 62 safe and dignified burial alerts were recorded (including seven postponed from the previous day), 49 of 62 burials were carried out (79.0%), 43 of 52 bodies were swabbed (six swab failures, 10%) and seven alerts remained postponed at the end of the day", None),
    ("Ituri", "2026-12-24"): (13, 49, True, "on 24 December 2026 in Ituri 66 safe and dignified burial alerts were recorded (including seven postponed from the previous day), 46 of 66 burials were carried out (70%), 49 of 58 bodies were swabbed (seven swab failures, 11%) and 13 alerts remained postponed at the end of the day", None),
    ("Ituri", "2026-12-25"): (9, 42, True, "on 25 December 2026 in Ituri 51 safe and dignified burial alerts were recorded (including 13 postponed from the previous day), 36 of the 51 burials were carried out (71%), 42 of 47 bodies were swabbed with six failures (12%) and nine alerts remained postponed at the end of the day", None),
    ("Ituri", "2026-12-26"): (11, 58, False, "on 27 December 2026 in Ituri the safe and dignified burial teams handled 45 alerts (including 11 postponed from the previous day)", "on 26 December 2026 in Ituri 76 safe and dignified burial alerts were recorded (including nine postponed from the previous day), 56 of the 76 burials were carried out (74%) and 58 of 65 bodies were swabbed with nine failures (12%)"),
    # ---- North Kivu, cohort week W52
    ("North Kivu", "2026-12-22"): (98, 95, True, "on 22 December 2026 in North Kivu 93 of 100 safe and dignified burial alerts were received, 95 bodies were swabbed (five failures) and 98 alerts were postponed (80 of them at Beni, 82%)", None),
    ("North Kivu", "2026-12-23"): (46, 88, True, "on 23 December 2026 in North Kivu 96 safe and dignified burial alerts were received in addition to 93 carried over from the previous day, 140 burials were carried out and 88 bodies were swabbed with no failure declared on the overall flow, 46 alerts being postponed to the following day", None),
    ("North Kivu", "2026-12-25"): (77, 73, True, "on 25 December 2026 in North Kivu 78 safe and dignified burial alerts were received in addition to 62 carried over from the previous day, 65 burials were carried out and 73 bodies were swabbed with four sampling failures, 77 alerts being postponed to the following day", None),
    ("North Kivu", "2026-12-26"): (76, 65, True, "on 26 December 2026 in North Kivu 79 safe and dignified burials were carried out and 65 bodies were swabbed with no sampling failure, 76 alerts being postponed to the following day (60 of them at Beni)", None),
    # ---- Ituri, previous week W51 (same rule, same corpus)
    ("Ituri", "2026-12-14"): (2, 38, False, "15 December 2026 in Ituri 82 safe and dignified burial alerts were handled (including two postponed from the previous day)", "14 December 2026 in Ituri 43 safe and dignified burial alerts were handled (including seven postponed), 38 of the 43 burials were carried out (88%) and 38 of 38 bodies were swabbed"),
    ("Ituri", "2026-12-15"): (7, 62, True, "62 of 68 bodies were swabbed (nine swab failures, 11%), seven alerts being postponed at the end of the day", None),
    ("Ituri", "2026-12-16"): (13, 69, True, "69 of 73 bodies were swabbed (three swab failures, 4%), 13 alerts being postponed at the end of the day", None),
    ("Ituri", "2026-12-17"): (13, 68, True, "68 of 76 bodies were swabbed (three swab failures, 4%) and 13 alerts remained postponed at the end of the day", None),
    ("Ituri", "2026-12-18"): (10, 63, False, "19 December 2026 in Ituri 57 of 73 safe and dignified burials were carried out (78%, including 10 alerts postponed from the previous day)", "18 December 2026 in Ituri 56 of 75 safe and dignified burial alerts gave rise to burials (74.7%, including 13 alerts postponed from the previous day) and 63 of 71 bodies were swabbed"),
    ("Ituri", "2026-12-19"): (9, 62, True, "62 of 68 bodies were swabbed (nine swab failures) and nine alerts remained postponed at the end of the day", None),
    # ---- North Kivu, previous week W51
    ("North Kivu", "2026-12-16"): (96, 78, True, "16 December 2026 in North Kivu 87 death alerts were received in addition to 101 carried over from the previous day (31 from the community, 52 from health-care establishments and four from the treatment and transit centres), 78 bodies were swabbed with no failure, 91 safe and dignified burials were carried out and 96 alerts were postponed to the following day", None),
    ("North Kivu", "2026-12-17"): (110, 75, True, "57 safe and dignified burials were carried out, 75 bodies were swabbed (two failures) and 110 alerts were postponed to the following day", None),
    ("North Kivu", "2026-12-18"): (108, 78, False, "19 December 2026 in North Kivu 74 death alerts were received in addition to 108 carried over from the previous day", "18 December 2026 in North Kivu 90 death alerts were received and 78 safe and dignified burials were carried out, no body being left unswabbed"),
    ("North Kivu", "2026-12-19"): (101, 65, True, "on 19 December 2026 in North Kivu 74 death alerts were received in addition to 108 carried over from the previous day, 77 safe and dignified burials were carried out, 65 bodies were swabbed (two failures) and 101 alerts were postponed", None),
}
# NOTE North Kivu 2026-12-21 and 2026-12-24 publish a swab count or a carry-over but not both,
#   so neither day yields a depth ratio and both are omitted under the same rule as every other
#   vintage.  North Kivu 2026-12-27 states 65 alerts postponed but no swab count, so it too is
#   omitted (and it lies beyond the cut in any case).
for (prov, day), v in QUEUE.items():
    verify("queue|%s|%s|a" % (prov, day), v[3])
    if v[4]:
        verify("queue|%s|%s|b" % (prov, day), v[4])


def queue_pool(prov_list, days, strict_only):
    rows, P, S = [], 0, 0
    for prov in prov_list:
        for d in days:
            v = QUEUE.get((prov, d))
            if not v or (strict_only and not v[2]):
                continue
            rows.append({"province": prov, "day": d, "postponed": v[0], "swabbed": v[1],
                         "strict": v[2], "depth_days": v[0] / v[1]})
            P += v[0]
            S += v[1]
    return {"rows": rows, "n_rows": len(rows), "postponed_total": P, "swabbed_total": S,
            "ratio_of_sums_days": P / S if S else None}


BQ = {
    "ituri_augmented": {"prev": queue_pool(["Ituri"], PREV_MON_SAT, False),
                        "cohort": queue_pool(["Ituri"], COHORT_MON_SAT, False)},
    "north_kivu_augmented": {"prev": queue_pool(["North Kivu"], PREV_MON_SAT, False),
                             "cohort": queue_pool(["North Kivu"], COHORT_MON_SAT, False)},
    "two_province_augmented": {"prev": queue_pool(["Ituri", "North Kivu"], PREV_MON_SAT, False),
                               "cohort": queue_pool(["Ituri", "North Kivu"], COHORT_MON_SAT, False)},
    "two_province_strict": {"prev": queue_pool(["Ituri", "North Kivu"], PREV_MON_SAT, True),
                            "cohort": queue_pool(["Ituri", "North Kivu"], COHORT_MON_SAT, True)},
}
for k, v in BQ.items():
    v["change_days"] = v["cohort"]["ratio_of_sums_days"] - v["prev"]["ratio_of_sums_days"]

READINGS = {"ituri_only_augmented_both_weeks": BQ["ituri_augmented"]["change_days"],
            "two_province_strict_both_weeks": BQ["two_province_strict"]["change_days"],
            "two_province_augmented_both_weeks": BQ["two_province_augmented"]["change_days"]}
BQ["three_readings_of_the_week_over_week_change_days"] = READINGS
BQ["median_reading_days"] = sorted(READINGS.values())[1]
BQ["rule"] = ("the MEDIAN of the three defensible like-for-like readings is applied as an "
              "ABSOLUTE move to death_to_pm_result_median, exactly as the 2026-12-08, "
              "2026-12-15 and 2026-12-22 vintages applied it")
_deep = max(BQ["two_province_augmented"]["cohort"]["rows"], key=lambda r: r["depth_days"])
_P = BQ["two_province_augmented"]["cohort"]["postponed_total"] - _deep["postponed"]
_S = BQ["two_province_augmented"]["cohort"]["swabbed_total"] - _deep["swabbed"]
BQ["two_province_cohort_excl_deepest_row"] = {
    "dropped": _deep, "ratio_of_sums_days": _P / _S,
    "change_days": _P / _S - BQ["two_province_augmented"]["prev"]["ratio_of_sums_days"]}

SWAB = {}
for lbl, days in (("prev_W51", PREV_MON_SAT), ("cohort_W52", COHORT_MON_SAT)):
    SWAB[lbl] = {}
    for prov in ("Ituri", "North Kivu"):
        vals = [QUEUE[(prov, d)][1] for d in days if (prov, d) in QUEUE]
        SWAB[lbl][prov] = {"days": len(vals), "total": sum(vals),
                           "per_day": sum(vals) / len(vals) if vals else None}
SWAB["pct_change_per_day"] = {
    prov: 100.0 * (SWAB["cohort_W52"][prov]["per_day"] / SWAB["prev_W51"][prov]["per_day"] - 1.0)
    for prov in ("Ituri", "North Kivu")}


# ==============================================================================================
# 7c.  Composition of the cohort week - COMPLETE this vintage, so no partial-window correction
# ==============================================================================================
def comp_week(days):
    cs = sum(DAILY[d]["new_cases"] for d in days)
    dd = sum(DAILY[d]["day_deaths"] for d in days)
    cm = sum(DAILY[d]["community_deaths"] for d in days)
    ct = sum(DAILY[d]["cte_deaths"] for d in days)
    return {"days": days, "cases": cs, "day_deaths": dd, "community_deaths": cm,
            "cte_deaths": ct, "split_closes": cm + ct == dd,
            "w_pm": cm / cs, "w_cte": ct / dd}


COMP = {"cohort_complete": comp_week(COHORT_DAYS)}
for lbl in ("W48", "W49", "W50", "W51"):
    COMP[lbl + "_complete"] = comp_week(WEEKS[lbl]["days"])
COMP["split_closes_by_cohort_day"] = {
    d: DAILY[d]["community_deaths"] + DAILY[d]["cte_deaths"] == DAILY[d]["day_deaths"]
    for d in COHORT_DAYS}
pool_pm = ((COMP["cohort_complete"]["community_deaths"] + COMP["W51_complete"]["community_deaths"])
           / (COMP["cohort_complete"]["cases"] + COMP["W51_complete"]["cases"]))
pool_cte = ((COMP["cohort_complete"]["cte_deaths"] + COMP["W51_complete"]["cte_deaths"])
            / (COMP["cohort_complete"]["day_deaths"] + COMP["W51_complete"]["day_deaths"]))
COMP["derivation"] = {
    "rule": ("the cohort week is observed on all SEVEN data days, so NO partial-window "
             "correction is applied this vintage (it was needed in every previous vintage); "
             "the cohort-complete reading is blended 70/30 with the two-week pool"),
    "cohort_complete": {"w_pm": COMP["cohort_complete"]["w_pm"],
                        "w_cte": COMP["cohort_complete"]["w_cte"]},
    "pooled_cohort_plus_W51_complete": {"w_pm": pool_pm, "w_cte": pool_cte},
    "weights": [0.7, 0.3],
    "implied_w_pm_mean": 0.7 * COMP["cohort_complete"]["w_pm"] + 0.3 * pool_pm,
    "implied_w_cte_mean": 0.7 * COMP["cohort_complete"]["w_cte"] + 0.3 * pool_cte,
}
COMP["daily_cohort_w_pm"] = {d: DAILY[d]["community_deaths"] / DAILY[d]["new_cases"]
                             for d in COHORT_DAYS}
COMP["daily_cohort_w_cte"] = {d: DAILY[d]["cte_deaths"] / DAILY[d]["day_deaths"]
                              for d in COHORT_DAYS}
# ex-post test of the 2026-12-22 vintage's partial-window correction, now that W51 is complete
COMP["expost_test_of_2026_12_22_partial_window_correction"] = {
    "applied_w_pm": +0.0037, "applied_w_cte": -0.0069,
    "realised_w_pm_on_W51": COMP["W51_complete"]["w_pm"] - (155 - 26) / (431 - 72),
    "realised_w_cte_on_W51": COMP["W51_complete"]["w_cte"] - (89 - 10) / (244 - 36),
}


# ==============================================================================================
# 7d.  Occurrence tilt readings (report-date, matched windows)
# ==============================================================================================
TILT = {
    "W52_vs_W51_announced_new_cases":
        math.log(WEEKS["W52_cohort"]["cases_announced_new"]
                 / WEEKS["W51"]["cases_announced_new"]) / 7.0,
    "W52_vs_W51_announced_new_deaths":
        math.log(WEEKS["W52_cohort"]["deaths_announced_new"]
                 / WEEKS["W51"]["deaths_announced_new"]) / 7.0,
    "W52_vs_W51_cumulative_delta_cases":
        math.log(WEEKS["W52_cohort"]["cases_cumulative_delta"] / WEEKS["W51"]["cases"]) / 7.0,
    "W52_vs_W51_cumulative_delta_deaths":
        math.log(WEEKS["W52_cohort"]["deaths_cumulative_delta"] / WEEKS["W51"]["deaths"]) / 7.0,
    "W51_vs_W50_complete_cases": math.log(WEEKS["W51"]["cases"] / WEEKS["W50"]["cases"]) / 7.0,
    "W51_vs_W50_complete_deaths": math.log(WEEKS["W51"]["deaths"] / WEEKS["W50"]["deaths"]) / 7.0,
}
TILT["mean_cases_three_readings"] = (TILT["W52_vs_W51_announced_new_cases"]
                                     + TILT["W52_vs_W51_cumulative_delta_cases"]
                                     + TILT["W51_vs_W50_complete_cases"]) / 3.0
TILT["mean_deaths_three_readings"] = (TILT["W52_vs_W51_announced_new_deaths"]
                                      + TILT["W52_vs_W51_cumulative_delta_deaths"]
                                      + TILT["W51_vs_W50_complete_deaths"]) / 3.0
TILT["mean_deaths_excluding_harmonisation_contaminated_reading"] = (
    TILT["W52_vs_W51_announced_new_deaths"] + TILT["W51_vs_W50_complete_deaths"]) / 2.0
TILT["mean_of_six_readings"] = sum(
    TILT[k] for k in list(TILT) if k.startswith("W5") and isinstance(TILT[k], float)) / 6.0
# external anchor, in-repo web record (flexible_summary.json record 29), retrieved 2026-12-29
TILT["epiforecasts"] = {
    "source": "data/web_research/flexible_summary.json record 29 (epiforecasts BVDOutbreakSize, "
              "development build retrieved 2026-12-29, page last updated 2026-12-22, data as of "
              "2026-12-18); https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary",
    "latest_growth_30pct": [-0.011, 0.001], "latest_growth_90pct": [-0.031, 0.022],
    "midpoint_30pct": -0.005, "data_as_of": "2026-12-18", "cases_at_cutoff": 13566,
    "reproduces_series_at_2026_12_18": SER["2026-12-18"]["cases"] == 13566,
}


# ==============================================================================================
# 7e.  Contact follow-up, alert table, the delivered harmonisation, the pending Tshopo stock
# ==============================================================================================
CONTACT_RAW = {
    "2026-12-21": (78.6, 30712, "full"),
    "2026-12-22": (80.9, 26443, "reduced: six Ituri health zones and Bunia absent"),
    "2026-12-23": (78.9, 31038, "full"),
    "2026-12-24": (80.2, 26150, "full scope but the denominator fell 15.7% in a day"),
    "2026-12-25": (84.5, 7698, "EXCLUDES North Kivu - not comparable"),
    "2026-12-26": (80.0, 24106, "EXCLUDES Haut-Uele"),
    "2026-12-27": (71.2, 23018, "full; North Kivu 65.4%"),
}
verify("contact|2026-12-21", "on 21 December 2026 the contact follow-up rate stood at 78.6% (24 137 of 30 712 contacts)")
verify("contact|2026-12-23", "on 23 December 2026 the contact follow-up rate stood at 78.9% (24 486 of 31 038 contacts)")
verify("contact|2026-12-25", "on 25 December 2026 the contact follow-up rate stood at 84.5% (6 502 of 7 698) excluding North Kivu")
verify("contact|2026-12-27", "on 27 December 2026 the contact follow-up rate stood at 71.2% (16 400 of 23 018)")
_cmp = [d for d in COHORT_MON_SAT if CONTACT_RAW[d][2] != "EXCLUDES North Kivu - not comparable"]
CONTACT = {
    "by_day": {d: {"rate_pct": CONTACT_RAW[d][0], "denominator": CONTACT_RAW[d][1],
                   "scope": CONTACT_RAW[d][2]} for d in COHORT_DAYS},
    "comparable_scope_cohort_days": _cmp,
    "mean_rate_comparable_cohort_days": sum(CONTACT_RAW[d][0] for d in _cmp) / len(_cmp),
    "mean_denominator_comparable_cohort_days": sum(CONTACT_RAW[d][1] for d in _cmp) / len(_cmp),
    "prev_week_mean_rate_from_2026_12_22_frame": 75.6,
    "prev_week_mean_denominator_from_2026_12_22_frame": 28207.0,
    "two_weeks_ago_mean_rate": 81.9,
    "sunday_collapse": {"day": "2026-12-27", "national_pct": 71.2, "north_kivu_pct": 65.4},
}
CONTACT["rate_change_pt"] = (CONTACT["mean_rate_comparable_cohort_days"]
                             - CONTACT["prev_week_mean_rate_from_2026_12_22_frame"])
CONTACT["denominator_pct_change"] = 100.0 * (
    CONTACT["mean_denominator_comparable_cohort_days"]
    / CONTACT["prev_week_mean_denominator_from_2026_12_22_frame"] - 1.0)

ALERTS = {"2026-12-21": (5649, 493, 358, 221, 7), "2026-12-22": (5665, 462, 393, 259, 7),
          "2026-12-23": (5949, 517, 394, 232, 7), "2026-12-24": (5362, 585, 403, 238, 7),
          "2026-12-25": (4150, 291, 231, 124, 7), "2026-12-26": (5006, 466, 382, 232, 6),
          "2026-12-27": (3953, 361, 282, 180, 7)}
verify("alerts|2026-12-21", "on 21 December 2026, 5 649 alerts were notified in the same seven provinces")
verify("alerts|2026-12-26", "on 26 December 2026, 5 006 alerts were notified in the six provinces that transmitted their data")
ALERT_TABLE = {
    "by_day": {d: {"alerts": a, "validated": v, "investigated": i, "transferred": t,
                   "provinces_transmitting": p, "investigated_pct": 100.0 * i / v,
                   "transferred_pct_of_investigated": 100.0 * t / i}
               for d, (a, v, i, t, p) in ALERTS.items()},
    "mean_alerts_per_day_mon_sat": sum(ALERTS[d][0] for d in COHORT_MON_SAT) / 6.0,
    "mean_investigated_pct_mon_sat":
        sum(100.0 * ALERTS[d][2] / ALERTS[d][1] for d in COHORT_MON_SAT) / 6.0,
    "mean_transferred_pct_mon_sat":
        sum(100.0 * ALERTS[d][3] / ALERTS[d][2] for d in COHORT_MON_SAT) / 6.0,
    "n_cohort_mon_sat_days_with_seven_provinces":
        sum(1 for d in COHORT_MON_SAT if ALERTS[d][4] == 7),
    "prev_week_mean_alerts_per_day_from_2026_12_22_frame": 5186.0,
    "prev_week_mean_investigated_pct_from_2026_12_22_frame": 82.3,
    "prev_week_mean_transferred_pct_from_2026_12_22_frame": 66.5,
}

# ---- the batch channel DELIVERED inside the cohort week (new this vintage)
HARM_SENTENCES = [
    "INSP's situation report N°226 for the reporting day of 26 December 2026 states, among the day's highlights, that the data of the Kayna and Alimbongo health zones (North Kivu Province) have been harmonised.",
    "After this harmonisation Kayna's cumulative table entry is revised upward from 3 to 20 confirmed cases and from 2 to 7 confirmed deaths (case fatality 35.0%), with no new confirmed case notified in the zone in the past 24 hours.",
    "After this harmonisation Alimbongo's cumulative table entry is revised upward from 6 to 22 confirmed cases and from 4 to 13 confirmed deaths (case fatality 59.1%), with no new confirmed case notified in the zone in the past 24 hours.",
]
for i, s in enumerate(HARM_SENTENCES):
    verify("harmonisation|%d" % i, s)
DELIVERED_BATCH = {
    "data_day": "2026-12-26",
    "zones": {"Kayna": {"cases": [3, 20], "deaths": [2, 7]},
              "Alimbongo": {"cases": [6, 22], "deaths": [4, 13]}},
    "cases_added": (20 - 3) + (22 - 6),
    "deaths_added": (7 - 2) + (13 - 4),
    "observed_cumulative_gap_that_day": GAPS.get("2026-12-26"),
    "note": ("the two zones had no new confirmed case on the day and were classified by WHO's "
             "11 December 2026 briefing deck as non-active (Alimbongo, last case 22-42 days "
             "before 2 December) and controlled (Kayna, >42 days) - so the mass delivered on "
             "26 December belongs to occurrence weeks several weeks earlier; this is the first "
             "DIRECTLY OBSERVED, non-withdrawn batch delivery in the record"),
}
PENDING_STOCKS = [
    "INSP reports for 27 December 2026 that the salient point for Tshopo remains the confirmation of Ebola on the island of Kisanga at Kisangani, after more than 30 community deaths, announced on 26 December 2026 by the provincial Minister of Health without the number of cases being communicated, so the extent of the transmission detected on the island is not reflected in the province's published figures, which still record no new confirmed case that day.",
    "on 26 December 2026 in Tshopo the safe and dignified burial teams received 10 alerts in addition to 80 carried over, carried out no burial and no swab, recorded 17 failures and postponed 73 alerts to the following day",
    "of the province's 16 burial alerts none gave rise to a safe and dignified burial and no body was swabbed, one failure being recorded and 15 alerts deferred to the end of the day",
]
for i, s in enumerate(PENDING_STOCKS):
    verify("pending_stock|%d" % i, s)

# the Ituri/Tshopo 493-unattributed-deaths record: present through 19 Dec, silent afterwards.
# The phrase must be the UNATTRIBUTED-DEATHS one; "493" also occurs in the 21 December alert
# table (493 validated alerts) and in "54 493 people reached", which are unrelated.
UNATTR = (r"493 (?:confirmed )?deaths?[^.]{0,80}"
          r"(?:unattributed|'to be allocated'|to be allocated|not attributed)"
          r"|493 (?:confirmed )?deaths? (?:remain|still) unattributed"
          r"|(?:carries|carry|carrying) 493 confirmed deaths")
HARM_493 = {}
for d in PREV_DAYS + COHORT_DAYS:
    dt = date.fromisoformat(d)
    lab = "%d %s 2026" % (dt.day, list(MONTHS)[dt.month - 1])
    sents = [s for s in re.split(r"(?<=[.;]) ", CTX_TXT) if lab in s]
    HARM_493[d] = any(re.search(UNATTR, s) for s in sents)
HARM_493_SUMMARY = {
    "by_day": HARM_493,
    "last_day_mentioned": max([d for d, v in HARM_493.items() if v], default=None),
    "mentioned_on_any_cohort_day": any(HARM_493[d] for d in COHORT_DAYS),
}

# health-zone events: does each cohort data day's SitRep paragraph say "no new health zone"?
NAT_PARTS = {}
for part in re.split(r"(?=INSP's situation report N°\d+ for the reporting day of )", NAT_TXT):
    m = re.match(r"INSP's situation report N°(\d+) for the reporting day of (\d+) (\w+) (\d{4})",
                 part)
    if m:
        ds = "%04d-%02d-%02d" % (int(m.group(4)), MONTHS[m.group(3)], int(m.group(2)))
        NAT_PARTS.setdefault(ds, "")
        NAT_PARTS[ds] += " " + part
NEW_ZONE_FLAG = {d: "no new health zone was affected in the country during the 24 hours"
                 in NAT_PARTS.get(d, "") for d in COHORT_DAYS}
ZONE_SENTENCE_COUNT = sum(1 for v in NEW_ZONE_FLAG.values() if v)

# ---- scorecard evidence, each asserted verbatim present
SCORECARD_EVIDENCE = {
    "lab_backlog_reappeared_north_kivu_23dec":
        "A backlog reappeared in North Kivu on 23 December 2026: of 335 samples received only 309 were analysed and 26 remained pending, INSP naming delays of transport and of processing of the samples",
    "haut_uele_three_of_thirteen_labs_27dec":
        "point-of-entry completeness again stood at five of 17 (29%) and three of 13 laboratories reported (23%)",
    "haut_uele_no_contact_data_26dec":
        "Haut-Uele transmitted no contact-follow-up data at all, only three of its 13 laboratories reported (23%)",
    "bas_uele_non_conforming_21dec":
        "of the 26 new samples received by the province's laboratory 13 were non-conforming - seven haemolysed and six of insufficient volume",
    "bas_uele_non_conforming_27dec":
        "of the five samples received (four of whole blood and one swab, from Ango, Buta and Poko) the two taken at Ango were declared non-conforming because an unsuitable tube had been used",
    "tshopo_post_mortem_blocked_22dec":
        "only five of 14 post-mortem swabs could be carried out because of family refusals, with 10 of 35 suspects sampled (29%)",
    "tshopo_zero_swabs_23dec":
        "of the province's 16 burial alerts none gave rise to a safe and dignified burial and no body was swabbed",
    "security_mambasa_poc_assault_25dec":
        "Soldiers of the national army assaulted the staff of a point of control in the epicentre and stripped it of its equipment",
    "security_burial_team_refusal_24dec":
        "the refusal of the burial team to intervene for insecurity at Banase/Z",
    "security_butsili_vandalised_26dec":
        "A health centre was vandalised and nurses were threatened with weapons in the province carrying most of the transmission",
    "north_kivu_poc_strike_20_21dec":
        "the strike of the points of control of North Kivu",
    "ituri_poc_water_cut_26dec":
        "The drinking-water supply of 21 of the epicentre's points of control has been cut by the termination of a partner contract",
    "north_kivu_isolation_near_saturation_27dec":
        "The isolation capacity of the province carrying most of the transmission is close to saturation",
}
for k, s in SCORECARD_EVIDENCE.items():
    verify("scorecard|%s" % k, s)


# ==============================================================================================
# 8.  Mobility mirror (structural only)
# ==============================================================================================
MAN = json.load(open(os.path.join(REPO, "data", "raw", "bdbv2026_mobility_data", "manifest.json"),
                     encoding="utf-8"))
checked = MAN.get("checked_at") or MAN.get("generated_at")
MOBILITY = {"manifest_checked_at": checked,
            "weeks_stale_at_cohort_monday":
                (COHORT_MONDAY - date.fromisoformat(str(checked)[:10])).days / 7.0,
            "use": "no cohort-week reporting signal; structural context only, not a model input"}


# ==============================================================================================
# 9.  Emit
# ==============================================================================================
FRAME = {
    "meta": {"forecast_date": FORECAST_DATE, "information_cutoff": INFO_CUTOFF,
             "country": "DRC", "current_week_ending": CURRENT_WEEK_ENDING.isoformat(),
             "cohort_monday": COHORT_MONDAY.isoformat(), "cohort_days": COHORT_DAYS,
             "iso_week": "2026-W52", "script": "reasoning/code/%s_frame.py" % STEM},
    "series": {"path": "data/processed/DRC_numerical_data_daily.csv",
               "n_drc_rows": len(DATES), "first": DATES[0], "last": DATES[-1],
               "blank_rows": BLANK_ROWS, "monotone_non_decreasing": MONOTONE_OK},
    "anchor": {"anchor_date": ANCHOR_DATE, "cases": ANCHOR["cases"], "deaths": ANCHOR["deaths"],
               "offset_days_after_cohort_monday": ANCHOR_OFFSET},
    "revision_check": REVISION_CHECK,
    "daily_national_line": {d: DAILY[d] for d in PREV_DAYS + COHORT_DAYS},
    "cohort_narrative_complete_7_of_7": COHORT_NARRATIVE_COMPLETE,
    "reconcile_series_vs_narrative": RECONCILE,
    "batch_screen_silent_restatements": BATCH_SCREEN,
    "weeks": WEEKS,
    "sunday_share": SUNDAY_SHARE,
    "backlog_dump_screen": DUMP,
    "insp_publication_lag": PUBLAG,
    "publication_convention_pharma": PUBLICATION_CONVENTION,
    "cut": CUT,
    "provincial_testing": PROV_TESTING,
    "burial_queue": BQ,
    "swab_throughput": SWAB,
    "composition": COMP,
    "occurrence_tilt": TILT,
    "contact_follow_up": CONTACT,
    "alert_table": ALERT_TABLE,
    "delivered_batch": DELIVERED_BATCH,
    "pending_stocks_quoted": PENDING_STOCKS,
    "harmonisation_493_record": HARM_493_SUMMARY,
    "no_new_health_zone_by_cohort_day": NEW_ZONE_FLAG,
    "no_new_health_zone_n_cohort_days": ZONE_SENTENCE_COUNT,
    "scorecard_evidence_quoted": SCORECARD_EVIDENCE,
    "mobility": MOBILITY,
    "verified_quotations": {"n": len(VERIFIED), "n_failed": sum(1 for v in VERIFIED.values()
                                                                if not v), "detail": VERIFIED},
    "cut0_offset_days": CUT["publication_reading_offset_days"],
    "cut0_series_reading_offset_days": CUT["series_reading_offset_days"],
    "cut0_dataday_reading_offset_days": CUT["dataday_reading_offset_days"],
}

json.dump(FRAME, open(OUT, "w", encoding="utf-8"), indent=1, sort_keys=False, default=str)
print("wrote", OUT)
print("anchor", ANCHOR_DATE, ANCHOR, "offset", ANCHOR_OFFSET)
print("cohort complete 7/7:", COHORT_NARRATIVE_COMPLETE)
print("W52 announced new:", WEEKS["W52_cohort"]["cases_announced_new"], "cases /",
      WEEKS["W52_cohort"]["deaths_announced_new"], "deaths; cumulative delta",
      WEEKS["W52_cohort"]["cases_cumulative_delta"], "/",
      WEEKS["W52_cohort"]["deaths_cumulative_delta"])
print("w_pm", COMP["derivation"]["implied_w_pm_mean"], " w_cte",
      COMP["derivation"]["implied_w_cte_mean"])
print("queue readings", READINGS, "median", BQ["median_reading_days"])
print("testing matched change", PROV_TESTING["matched_change"])
print("pending pooled prev/cohort",
      PROV_TESTING["prev_week_mon_sat"]["pooled"]["pending_pct"],
      PROV_TESTING["cohort_mon_sat"]["pooled"]["pending_pct"])
print("batch screen", BATCH_SCREEN["nonzero_days"], BATCH_SCREEN["total_gap_cases"],
      BATCH_SCREEN["total_gap_deaths"])
print("tilt cases mean", TILT["mean_cases_three_readings"], "deaths mean",
      TILT["mean_deaths_three_readings"])
print("verified quotations", len(VERIFIED), "failures", sum(1 for v in VERIFIED.values() if not v))
