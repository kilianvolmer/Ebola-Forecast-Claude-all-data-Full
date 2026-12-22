#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FRAME BUILDER for the 2026-12-22 reporting-delay / backfill nowcast (DRC, 2026 Bundibugyo).

Reads ONLY in-repo files and writes every observed current-outbreak quantity that the model and
the reasoning note use into 2026-12-22_future-underreporting-full_frame.json.  Nothing here is a
forecast: this file is evidence extraction plus arithmetic, with loud assertions wherever a fact
the model relies on could silently stop being true.

Cohort week = ISO 2026-W51, Mon 2026-12-14 .. Sun 2026-12-20.

A NEW FEATURE OF THIS VINTAGE.  The processed numerical series' final row (2026-12-19) carries
cumulative RECOVERED and suspected-in-isolation but BLANK cumulative confirmed cases/deaths, so
anchor_date = 2026-12-18 (13 566 / 6 800).  The INSP situation report for data day 2026-12-19
(N°219) IS in the repository corpus (spread_summary.json) and states 71 new confirmed cases,
43 confirmed deaths and cumulative 13 637 / 6 843, exactly consistent with the series' 12-18 row.
So the SERIES lags the NARRATIVE by one data day; both are in-repo and they do not contradict.
Both readings are carried below and the cut is published as a three-point mixture.

Safety boundary: population-level surveillance / reporting-delay statistics only.  Nothing is
read, extracted or written from the clinical, diagnostic, laboratory-method or treatment-protocol
portions of any source.

Run:  /usr/bin/python3 -I reasoning/code/2026-12-22_future-underreporting-full_frame.py
"""
import csv
import json
import os
import re
from datetime import date, timedelta

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
STEM = "2026-12-22_future-underreporting-full"
OUT = os.path.join(REPO, "reasoning", "code", STEM + "_frame.json")

FORECAST_DATE = "2026-12-22"
INFO_CUTOFF = "2026-12-22T00:58:00Z"
CURRENT_WEEK_ENDING = date(2026, 12, 20)                   # latest Sunday on or before forecast_date
COHORT_MONDAY = CURRENT_WEEK_ENDING - timedelta(days=6)    # 2026-12-14
COHORT_DAYS = [(COHORT_MONDAY + timedelta(days=i)).isoformat() for i in range(7)]
PREV_DAYS = [(COHORT_MONDAY + timedelta(days=i - 7)).isoformat() for i in range(7)]
COHORT_MON_SAT = COHORT_DAYS[:6]
PREV_MON_SAT = PREV_DAYS[:6]

MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August",
     "September", "October", "November", "December"])}


def fail(msg):
    raise SystemExit("FRAME FAIL: " + msg)


def num(s):
    return int(re.sub(r"[^\d]", "", s))


# ==============================================================================================
# 1.  The numerical series
# ==============================================================================================
SERIES_PATH = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
ROWS = [r for r in csv.DictReader(open(SERIES_PATH, encoding="utf-8")) if r["nom"] == "DRC"]
SER, RAW = {}, {}
for r in ROWS:
    c = r["national_cumulative_confirmed_cases"].strip()
    d_ = r["national_cumulative_confirmed_deaths"].strip()
    SER[r["date"]] = {"cases": int(c) if c else None, "deaths": int(d_) if d_ else None}
    RAW[r["date"]] = r
DATES = sorted(SER)

for i in range(1, len(DATES)):
    for m in ("cases", "deaths"):
        a, b = SER[DATES[i - 1]][m], SER[DATES[i]][m]
        if a is not None and b is not None and b < a:
            fail("series not monotone in %s at %s" % (m, DATES[i]))

BLANK_ROWS = [d for d in DATES if SER[d]["cases"] is None or SER[d]["deaths"] is None]

# revision check: every data day the 2026-12-15 vintage quoted
PREV_VINTAGE_QUOTES = {"2026-12-12": (13210, 6598), "2026-12-11": (13158, 6575),
                       "2026-12-09": (13037, 6495), "2026-12-05": (12758, 6332),
                       "2026-12-04": (12668, 6289), "2026-11-30": (12426, 6122),
                       "2026-11-29": (12366, 6082), "2026-11-22": (11886, 5832),
                       "2026-10-31": (10467, 5103)}
REVISION_CHECK = {}
for k, v in PREV_VINTAGE_QUOTES.items():
    got = (SER[k]["cases"], SER[k]["deaths"])
    REVISION_CHECK[k] = {"quoted_2026_12_15": list(v), "now": list(got), "unchanged": got == v}
    if got != v:
        fail("the 2026-12-15 vintage's data day %s has been RESTATED: %s -> %s" % (k, v, got))
REVISION_CHECK["2026-10-30_deaths"] = {
    "value": SER["2026-10-30"]["deaths"], "pre_harmonisation_expected": 5058,
    "unchanged": SER["2026-10-30"]["deaths"] == 5058,
    "days_since_29_oct_exercise": (date(2026, 12, 19) - date(2026, 10, 29)).days}

# anchor
ANCHOR_DATE = max(d for d in DATES
                  if SER[d]["cases"] is not None or SER[d]["deaths"] is not None)
ANCHOR = {"cases": SER[ANCHOR_DATE]["cases"], "deaths": SER[ANCHOR_DATE]["deaths"]}
ANCHOR_OFFSET = (date.fromisoformat(ANCHOR_DATE) - COHORT_MONDAY).days


def inc(ds, metric, src):
    """1-day increment at ds, from a {date: {...}} mapping that may have gaps."""
    if ds not in src:
        return None
    prev = max([x for x in sorted(src) if x < ds], default=None)
    if prev is None or src[ds][metric] is None or src[prev][metric] is None:
        return None
    return src[ds][metric] - src[prev][metric]


# ==============================================================================================
# 2.  The INSP national daily line, parsed from the in-repo spread summary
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
    mc = re.search(r"records ([\d,\s]+?) new confirmed cases", part)
    md = re.search(r"([\d,\s]+?) confirmed deaths(?: on the day)? \(([\d,\s]+?) community deaths"
                   r"(?: confirmed by post-mortem swab)? and ([\d,\s]+?) deaths in treatment "
                   r"centres\)", part)
    mcum = re.search(r"(?:Cumulative national totals reach|bringing the cumulative national "
                     r"total to|for cumulative national totals of) ([\d,\s]+?) confirmed cases "
                     r"and ([\d,\s]+?) confirmed deaths", part)
    DAILY[ds] = {
        "sitrep": int(m.group(1)),
        "new_cases": num(mc.group(1)) if mc else None,
        "day_deaths": num(md.group(1)) if md else None,
        "community_deaths": num(md.group(2)) if md else None,
        "cte_deaths": num(md.group(3)) if md else None,
        "stated_cum_cases": num(mcum.group(1)) if mcum else None,
        "stated_cum_deaths": num(mcum.group(2)) if mcum else None,
    }

for d in COHORT_MON_SAT:
    if d not in DAILY or DAILY[d]["new_cases"] is None or DAILY[d]["day_deaths"] is None:
        fail("cohort data day %s has no complete national daily line in the spread summary" % d)

# the SERIES-vs-NARRATIVE reconciliation (both in-repo)
RECONCILE = {}
for d in sorted(set(COHORT_DAYS + PREV_DAYS)):
    row = {"in_series": d in SER and SER[d]["cases"] is not None,
           "in_narrative": d in DAILY and DAILY[d]["new_cases"] is not None}
    if row["in_narrative"]:
        row["narrative_new_cases"] = DAILY[d]["new_cases"]
        row["narrative_day_deaths"] = DAILY[d]["day_deaths"]
        row["narrative_cum_cases"] = DAILY[d]["stated_cum_cases"]
        row["narrative_cum_deaths"] = DAILY[d]["stated_cum_deaths"]
    if row["in_series"]:
        row["series_cum_cases"] = SER[d]["cases"]
        row["series_cum_deaths"] = SER[d]["deaths"]
        row["series_inc_cases"] = inc(d, "cases", SER)
        row["series_inc_deaths"] = inc(d, "deaths", SER)
        if row["in_narrative"] and DAILY[d]["stated_cum_cases"] is not None:
            row["cum_gap_cases"] = SER[d]["cases"] - DAILY[d]["stated_cum_cases"]
            row["cum_gap_deaths"] = SER[d]["deaths"] - DAILY[d]["stated_cum_deaths"]
            row["day_total_equals_series_inc"] = (
                row["series_inc_cases"] == DAILY[d]["new_cases"]
                and row["series_inc_deaths"] == DAILY[d]["day_deaths"])
    RECONCILE[d] = row

# the cut data day: 2026-12-19, narrative only
CUT_DAY = "2026-12-19"
CUT_DAY_ROW = {
    "data_day": CUT_DAY,
    "in_series_with_counts": SER[CUT_DAY]["cases"] is not None,
    "series_row_exists": CUT_DAY in SER,
    "series_row_other_columns": {k: RAW[CUT_DAY][k] for k in
                                 ("national_cumulative_recovered_cases",
                                  "national_suspected_cases_in_isolation")},
    "narrative_sitrep": DAILY[CUT_DAY]["sitrep"],
    "narrative_new_cases": DAILY[CUT_DAY]["new_cases"],
    "narrative_day_deaths": DAILY[CUT_DAY]["day_deaths"],
    "narrative_cum_cases": DAILY[CUT_DAY]["stated_cum_cases"],
    "narrative_cum_deaths": DAILY[CUT_DAY]["stated_cum_deaths"],
    "narrative_cum_equals_anchor_plus_day":
        DAILY[CUT_DAY]["stated_cum_cases"] == ANCHOR["cases"] + DAILY[CUT_DAY]["new_cases"]
        and DAILY[CUT_DAY]["stated_cum_deaths"] == ANCHOR["deaths"] + DAILY[CUT_DAY]["day_deaths"],
}
if not CUT_DAY_ROW["narrative_cum_equals_anchor_plus_day"]:
    fail("the 2026-12-19 narrative does not reconcile with the 2026-12-18 anchor")


# ==============================================================================================
# 3.  Weekly totals.  Narrative-based where the series has a gap.
# ==============================================================================================
def week_days(sun):
    return [(sun - timedelta(days=6 - i)).isoformat() for i in range(7)]


def total(days, key_series, key_narr):
    """Sum of daily increments, preferring the series and falling back to the INSP daily line."""
    tot, src = 0, {}
    for ds in days:
        v = inc(ds, key_series, SER)
        if v is None and ds in DAILY and DAILY[ds][key_narr] is not None:
            v, s = DAILY[ds][key_narr], "narrative"
        else:
            s = "series"
        if v is None:
            continue
        tot += v
        src[ds] = {"value": v, "source": s}
    return tot, src


WEEKS = {}
for lbl, sun in (("W47", date(2026, 11, 22)), ("W48", date(2026, 11, 29)),
                 ("W49", date(2026, 12, 6)), ("W50", date(2026, 12, 13)),
                 ("W51", CURRENT_WEEK_ENDING)):
    days = week_days(sun)
    c, cs = total(days, "cases", "new_cases")
    d_, ds_ = total(days, "deaths", "day_deaths")
    WEEKS[lbl] = {"week_ending": sun.isoformat(), "days": days, "cases": c, "deaths": d_,
                  "case_day_sources": cs, "death_day_sources": ds_,
                  "n_case_days": len(cs), "n_death_days": len(ds_)}

MONSAT = {}
for lbl in ("W48", "W49", "W50", "W51"):
    days = WEEKS[lbl]["days"][:6]
    c, _ = total(days, "cases", "new_cases")
    d_, _ = total(days, "deaths", "day_deaths")
    MONSAT[lbl] = {"days": days, "cases": c, "deaths": d_}

# Sunday share of a COMPLETE reporting week (the partial-window completion rule)
SUNDAY_SHARE = {}
for lbl in ("W48", "W49", "W50"):
    sun = WEEKS[lbl]["days"][6]
    sc, sd = inc(sun, "cases", SER), inc(sun, "deaths", SER)
    SUNDAY_SHARE[lbl] = {"sunday": sun, "sunday_cases": sc, "sunday_deaths": sd,
                         "week_cases": WEEKS[lbl]["cases"], "week_deaths": WEEKS[lbl]["deaths"],
                         "share_cases": sc / WEEKS[lbl]["cases"],
                         "share_deaths": sd / WEEKS[lbl]["deaths"]}
SUNDAY_SHARE["mean_share_cases"] = sum(SUNDAY_SHARE[l]["share_cases"] for l in
                                       ("W48", "W49", "W50")) / 3.0
SUNDAY_SHARE["mean_share_deaths"] = sum(SUNDAY_SHARE[l]["share_deaths"] for l in
                                        ("W48", "W49", "W50")) / 3.0


# ==============================================================================================
# 4.  Backlog-dump screen on 1-day increments since 2026-08-01
# ==============================================================================================
def dump_screen(metric, narr_key):
    vals, dmap = [], {}
    for ds in DATES:
        if ds < "2026-08-01":
            continue
        v = inc(ds, metric, SER)
        if v is None and ds in DAILY and DAILY[ds][narr_key] is not None:
            v = DAILY[ds][narr_key]
        if v is None:
            continue
        vals.append(v)
        dmap[ds] = v
    n = len(vals)
    mean = sum(vals) / n
    sd = (sum((v - mean) ** 2 for v in vals) / (n - 1)) ** 0.5
    thr = mean + 2 * sd
    coh = {d: dmap[d] for d in COHORT_MON_SAT if d in dmap}
    return {"n": n, "mean": mean, "sd": sd, "threshold_mean_plus_2sd": thr,
            "cohort_increments": coh, "cohort_max": max(coh.values()),
            "cohort_flagged_days": [d for d, v in coh.items() if v > thr],
            "flagged_days_since_aug": [d for d, v in dmap.items() if v > thr]}


DUMP = {"cases": dump_screen("cases", "new_cases"), "deaths": dump_screen("deaths", "day_deaths")}


# ==============================================================================================
# 5.  Publication lag and the cut
# ==============================================================================================
RH = NAT["report_history"]
INSP_RH = [r for r in RH if r["source"] == "INSP" and
           re.match(r"^\d{4}-\d{2}-\d{2}_INSP_report\.pdf$", r["file_name"] or "")]
LAGS = {}
for r in INSP_RH:
    dd = r["file_name"][:10]
    LAGS[dd] = (date.fromisoformat(r["date_report"]) - date.fromisoformat(dd)).days
recent = {k: v for k, v in LAGS.items() if k >= "2026-09-20"}
PUBLAG = {
    "n_data_days_since_2026_09_20": len(recent),
    "n_at_lag_1": sum(1 for v in recent.values() if v == 1),
    "exceptions": {k: v for k, v in recent.items() if v != 1},
    "cohort_day_lags": {d: LAGS.get(d) for d in COHORT_DAYS},
    "last_data_day_in_corpus": max(LAGS),
    "last_publication_date_in_corpus": max(r["date_report"] for r in INSP_RH),
    "corpus_boundary_equals_week_end":
        max(r["date_report"] for r in INSP_RH) == CURRENT_WEEK_ENDING.isoformat(),
    "cut0_data_day": CUT_DAY,
    "cut0_published_on_or_before_week_end":
        LAGS.get(CUT_DAY) is not None
        and (date.fromisoformat(CUT_DAY) + timedelta(days=LAGS[CUT_DAY])) <= CURRENT_WEEK_ENDING,
    "cut0_data_day_in_series_with_counts": SER[CUT_DAY]["cases"] is not None,
    "cut0_data_day_in_narrative": DAILY[CUT_DAY]["new_cases"] is not None,
    "dataday_reading_row_observed": CURRENT_WEEK_ENDING.isoformat() in DAILY,
    "anchor_equals_cut0_data_day": ANCHOR_DATE == CUT_DAY,
}

# INSP's own publication convention, in its own words, from the pharma summary (ONLY this)
PHARMA = json.load(open(os.path.join(REPO, "data", "pharma-summaries", "pharma_summary.json"),
                        encoding="utf-8"))
PH_TXT = " ".join((r.get("pharma_description") or "") for r in PHARMA)
CONV = {}
for d in COHORT_MON_SAT:
    dt = date.fromisoformat(d)
    pat = r"%d %s 2026 \(reported %d %s 2026\)" % (
        dt.day, list(MONTHS)[dt.month - 1],
        (dt + timedelta(days=1)).day, list(MONTHS)[(dt + timedelta(days=1)).month - 1])
    CONV[d] = bool(re.search(pat, PH_TXT))
PUBLICATION_CONVENTION = {"source": "data/pharma-summaries/pharma_summary.json, the publication "
                                     "convention wording ONLY ('INSP reported for D (reported "
                                     "D+1)'); no clinical content read or used",
                          "cohort_days_matching_lag_1": CONV,
                          "n_matching": sum(CONV.values())}


# ==============================================================================================
# 6.  Narrative corpora (context + npi), used only to VERIFY quoted sentences
# ==============================================================================================
def corpus(path, key):
    return " ".join((r.get(key) or "") for r in
                    json.load(open(os.path.join(REPO, path), encoding="utf-8")))


CTX_TXT = corpus("data/context-summaries/context_summary.json", "context_description")
NPI_TXT = corpus("data/npi-summaries/npi_summary.json", "npi_description")
ALL_TXT = CTX_TXT + " " + NPI_TXT + " " + NAT_TXT

VERIFIED = {}


def verify(tag, snippet):
    """Assert that a quoted INSP sentence fragment is literally present in the in-repo corpus."""
    ok = snippet in ALL_TXT
    VERIFIED[tag] = {"snippet": snippet, "found": ok}
    if not ok:
        fail("quoted fragment not found in the corpus [%s]: %r" % (tag, snippet))
    return ok


# ---------------------------------------------------------------------------------------------
# 6a.  Provincial laboratory lines (received / analysed), Ituri + North Kivu = ~94% of cases
#      Every row carries the INSP wording it is read from, and that wording is asserted present.
# ---------------------------------------------------------------------------------------------
LAB = {
    # cohort week  (W51, Mon 14 Dec .. Sat 19 Dec)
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
    # previous week (W50, Mon 7 Dec .. Sat 12 Dec) - carried for the like-for-like comparison
    ("North Kivu", "2026-12-07"): (181, 181, "181 samples were received and all analysed in North Kivu"),
    ("Ituri", "2026-12-07"): (189, 189, "189 samples were received and tested in 17 health zones of Ituri"),
    ("North Kivu", "2026-12-08"): (290, 290, "290 samples were received and all analysed in North Kivu"),
    ("Ituri", "2026-12-08"): (270, 270, "270 samples were received and tested in Ituri"),
    ("North Kivu", "2026-12-09"): (301, 299, "301 samples were received in North Kivu of which 299 were analysed and two were pending"),
    ("Ituri", "2026-12-09"): (244, 244, "244 samples were received and tested in Ituri"),
    ("North Kivu", "2026-12-10"): (217, 210, "217 samples were received in North Kivu of which 210 were analysed and seven were pending"),
    ("North Kivu", "2026-12-11"): (293, 259, "293 samples were received and 259 analysed in North Kivu"),
    ("North Kivu", "2026-12-12"): (306, 300, "306 samples were received and 300 analysed in North Kivu (six still being processed)"),
    ("Ituri", "2026-12-11"): (259, 259, "259 samples were received and all tested in Ituri"),
}
# NOTE on 2026-12-17 North Kivu: INSP states 275 received and 277 analysed (more analysed than
# received, a carry-over from the previous day), so `analysed` is capped at `received` for the
# pending calculation; the published wording is kept verbatim above.
for (prov, day), (rec, an, wording) in LAB.items():
    verify("lab|%s|%s" % (prov, day), wording)

def lab_week(days):
    """Two-province receipts on the days BOTH provinces published a laboratory line."""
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
    pos = 0
    for d in both:
        pos += DAILY[d]["new_cases"]
    return {"days_both_published": both, "n_days": len(both), "per_day_received": per_day,
            "received_total": recv, "received_per_day": recv / len(both) if both else None,
            "national_positives_on_those_days": {d: DAILY[d]["new_cases"] for d in both},
            "pooled_positivity_proxy_pct": 100.0 * pos / recv if recv else None,
            "pending_pct_by_day": pend}


PROV_TESTING = {"prev_week_mon_sat": lab_week(PREV_MON_SAT),
                "cohort_mon_sat": lab_week(COHORT_MON_SAT)}
PROV_TESTING["change"] = {
    "received_per_day_prev": PROV_TESTING["prev_week_mon_sat"]["received_per_day"],
    "received_per_day_cohort": PROV_TESTING["cohort_mon_sat"]["received_per_day"],
    "pct_change_received_per_day":
        100.0 * (PROV_TESTING["cohort_mon_sat"]["received_per_day"]
                 / PROV_TESTING["prev_week_mon_sat"]["received_per_day"] - 1.0),
    "positivity_prev_pct": PROV_TESTING["prev_week_mon_sat"]["pooled_positivity_proxy_pct"],
    "positivity_cohort_pct": PROV_TESTING["cohort_mon_sat"]["pooled_positivity_proxy_pct"],
    "positivity_change_pt": (PROV_TESTING["cohort_mon_sat"]["pooled_positivity_proxy_pct"]
                             - PROV_TESTING["prev_week_mon_sat"]["pooled_positivity_proxy_pct"]),
    "note": ("positivity here is the national daily confirmation count over the TWO PROVINCES' "
             "received samples, so it is a PROXY (national numerator, two-province denominator). "
             "Used only for the week-over-week DIRECTION."),
}
# matched-weekday check (Mon, Tue, Wed, Fri - the weekdays the previous week published)
MATCH_WD = ["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-18"]
PROV_TESTING["matched_weekday_cohort_received_per_day"] = sum(
    PROV_TESTING["cohort_mon_sat"]["per_day_received"][d] for d in MATCH_WD) / 4.0
PROV_TESTING["pending_total_cohort"] = {
    prov: {"received": sum(v[0] for (p, d), v in LAB.items()
                           if p == prov and d in COHORT_MON_SAT),
           "analysed": sum(min(v[1], v[0]) for (p, d), v in LAB.items()
                           if p == prov and d in COHORT_MON_SAT)}
    for prov in ("North Kivu", "Ituri")}
for prov, v in PROV_TESTING["pending_total_cohort"].items():
    v["pending"] = v["received"] - v["analysed"]
    v["pending_pct"] = 100.0 * v["pending"] / v["received"]
PROV_TESTING["pending_at_the_cut"] = {
    prov: {"received": LAB[(prov, CUT_DAY)][0], "analysed": min(*LAB[(prov, CUT_DAY)][:2]),
           "pending_pct": 100.0 * max(LAB[(prov, CUT_DAY)][0] - LAB[(prov, CUT_DAY)][1], 0)
                          / LAB[(prov, CUT_DAY)][0]}
    for prov in ("North Kivu", "Ituri")}
PROV_TESTING["province_days_with_a_published_lab_line_in_cohort"] = sum(
    1 for (p, d) in LAB if d in COHORT_MON_SAT)
PROV_TESTING["province_days_possible_in_cohort"] = 12
PROV_TESTING["national_positivity_line_days_in_cohort"] = [
    d for d in COHORT_MON_SAT
    if re.search(r"samples analysed, [\d\s,]+ \([\d.]+%\) were positive", ALL_TXT)
    and False]          # the national line is absent for every cohort day - see note below
PROV_TESTING["national_positivity_line_present_anywhere_after_2026_12_05"] = bool(
    re.search(r"on 1[4-9] December 2026[^.]{0,400}samples analysed, [\d\s,]+ \([\d.]+%\) were "
              r"positive", ALL_TXT))

# ---------------------------------------------------------------------------------------------
# 6b.  Burial queue (Little's law depth = end-of-day postponed alerts / bodies swabbed that day)
# ---------------------------------------------------------------------------------------------
# strict = INSP states the end-of-day queue in the SAME sentence as the swab count.
# augmented = the queue is read from the NEXT day's "including N postponed from the previous day".
QUEUE = {
    # ---- Ituri, cohort week
    ("Ituri", "2026-12-14"): (2, 38, False, "15 December 2026 in Ituri 82 safe and dignified burial alerts were handled (including two postponed from the previous day)", "14 December 2026 in Ituri 43 safe and dignified burial alerts were handled (including seven postponed), 38 of the 43 burials were carried out (88%) and 38 of 38 bodies were swabbed"),
    ("Ituri", "2026-12-15"): (7, 62, True, "62 of 68 bodies were swabbed (nine swab failures, 11%), seven alerts being postponed at the end of the day", None),
    ("Ituri", "2026-12-16"): (13, 69, True, "69 of 73 bodies were swabbed (three swab failures, 4%), 13 alerts being postponed at the end of the day", None),
    ("Ituri", "2026-12-17"): (13, 68, True, "68 of 76 bodies were swabbed (three swab failures, 4%) and 13 alerts remained postponed at the end of the day", None),
    ("Ituri", "2026-12-18"): (10, 63, False, "19 December 2026 in Ituri 57 of 73 safe and dignified burials were carried out (78%, including 10 alerts postponed from the previous day)", "18 December 2026 in Ituri 56 of 75 safe and dignified burial alerts gave rise to burials (74.7%, including 13 alerts postponed from the previous day) and 63 of 71 bodies were swabbed"),
    ("Ituri", "2026-12-19"): (9, 62, True, "62 of 68 bodies were swabbed (nine swab failures) and nine alerts remained postponed at the end of the day", None),
    # ---- North Kivu, cohort week
    ("North Kivu", "2026-12-16"): (96, 78, True, "16 December 2026 in North Kivu 87 death alerts were received in addition to 101 carried over from the previous day (31 from the community, 52 from health-care establishments and four from the treatment and transit centres), 78 bodies were swabbed with no failure, 91 safe and dignified burials were carried out and 96 alerts were postponed to the following day", None),
    ("North Kivu", "2026-12-17"): (110, 75, True, "57 safe and dignified burials were carried out, 75 bodies were swabbed (two failures) and 110 alerts were postponed to the following day", None),
    ("North Kivu", "2026-12-18"): (108, 78, False, "19 December 2026 in North Kivu 74 death alerts were received in addition to 108 carried over from the previous day", "18 December 2026 in North Kivu 90 death alerts were received and 78 safe and dignified burials were carried out, no body being left unswabbed"),
    ("North Kivu", "2026-12-19"): (101, 65, True, "77 safe and dignified burials were carried out, 65 bodies were swabbed (two failures) and 101 alerts were postponed", None),
    # ---- Ituri, previous week (W50) - identical rule, carried from the same corpus
    ("Ituri", "2026-12-07"): (8, 35, True, "35 of 42 bodies were swabbed (seven failures, 13%), eight alerts being postponed at the end of the day", None),
    ("Ituri", "2026-12-08"): (14, 59, True, "59 of 70 bodies were swabbed (nine failures, 11%), 14 alerts being postponed at the end of the day", None),
    ("Ituri", "2026-12-09"): (27, 79, True, "79 of 91 bodies were swabbed (16 failures, 15%), 27 alerts being postponed at the end of the day", None),
    ("Ituri", "2026-12-11"): (8, 61, False, "12 December 2026 in Ituri 67 safe and dignified burial alerts were handled (including eight postponed from the previous day)", "11 December 2026 in Ituri 83 safe and dignified burial alerts were handled (including 23 postponed from the previous day), 67 of 80 burials were carried out (83.8%) and 61 of 79 bodies were swabbed"),
    ("Ituri", "2026-12-12"): (8, 52, True, "52 of 58 bodies were swabbed, eight alerts being postponed at the end of the day", None),
    # ---- North Kivu, previous week (W50)
    ("North Kivu", "2026-12-08"): (89, 2, True, "two bodies were swabbed with eight swab failures, 89 alerts being postponed", None),
    ("North Kivu", "2026-12-09"): (76, 83, True, "83 bodies were swabbed with no swab failure, 76 alerts being postponed to the following day", None),
    ("North Kivu", "2026-12-10"): (89, 57, True, "57 bodies were swabbed (five swab failures), 89 alerts being postponed to the following day", None),
    ("North Kivu", "2026-12-11"): (76, 68, False, "12 December 2026 in North Kivu 72 death alerts were received in addition to 76 carried over from the previous day", "on 11 December 2026 in North Kivu 57 safe and dignified burials were carried out of the 80 death alerts received (71.3%) and 68 bodies were swabbed"),
    ("North Kivu", "2026-12-12"): (78, 58, True, "58 bodies were swabbed (four swab failures), 78 alerts being postponed to the following day", None),
}
for (prov, day), v in QUEUE.items():
    verify("queue|%s|%s|a" % (prov, day), v[3])
    if v[4]:
        verify("queue|%s|%s|b" % (prov, day), v[4])

# North Kivu 2026-12-07, same strict rule as every other row
QUEUE[("North Kivu", "2026-12-07")] = (
    99, 77, True,
    "on 7 December 2026 in North Kivu 84 new deaths were notified in addition to 87 alerts "
    "carried over from the previous day, 69 safe and dignified burials were carried out and 77 "
    "bodies were swabbed with no swab failure, 99 alerts being postponed to the following day",
    None)
verify("queue|North Kivu|2026-12-07|a", QUEUE[("North Kivu", "2026-12-07")][3])


def queue_pool(prov_list, days, strict_only):
    rows, P, S = [], 0, 0
    for prov in prov_list:
        for d in days:
            v = QUEUE.get((prov, d))
            if not v:
                continue
            if strict_only and not v[2]:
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
              "ABSOLUTE move to death_to_pm_result_median, exactly as the 2026-12-08 and "
              "2026-12-15 vintages applied it; an absolute change is what Little's law delivers")

# robustness: drop the deepest single cohort row
_deep = max(BQ["two_province_augmented"]["cohort"]["rows"], key=lambda r: r["depth_days"])
_P = BQ["two_province_augmented"]["cohort"]["postponed_total"] - _deep["postponed"]
_S = BQ["two_province_augmented"]["cohort"]["swabbed_total"] - _deep["swabbed"]
BQ["two_province_cohort_excl_deepest_row"] = {
    "dropped": _deep, "ratio_of_sums_days": _P / _S,
    "change_days": _P / _S - BQ["two_province_augmented"]["prev"]["ratio_of_sums_days"]}

# swab throughput, matched Mon-Sat
SWAB = {}
for lbl, days in (("prev_W50", PREV_MON_SAT), ("cohort_W51", COHORT_MON_SAT)):
    SWAB[lbl] = {}
    for prov in ("Ituri", "North Kivu"):
        vals = [QUEUE[(prov, d)][1] for d in days if (prov, d) in QUEUE]
        SWAB[lbl][prov] = {"days": len(vals), "total": sum(vals),
                           "per_day": sum(vals) / len(vals) if vals else None}
SWAB["pct_change_per_day"] = {
    prov: 100.0 * (SWAB["cohort_W51"][prov]["per_day"] / SWAB["prev_W50"][prov]["per_day"] - 1.0)
    for prov in ("Ituri", "North Kivu")}

# ---------------------------------------------------------------------------------------------
# 6c.  Composition of the cohort week
# ---------------------------------------------------------------------------------------------
PARTIAL_WINDOW_CORRECTION_SHRINK = 0.60


def comp_week(days):
    cs = sum(DAILY[d]["new_cases"] for d in days if d in DAILY)
    dd = sum(DAILY[d]["day_deaths"] for d in days if d in DAILY)
    cm = sum(DAILY[d]["community_deaths"] for d in days if d in DAILY)
    ct = sum(DAILY[d]["cte_deaths"] for d in days if d in DAILY)
    return {"days": [d for d in days if d in DAILY], "cases": cs, "day_deaths": dd,
            "community_deaths": cm, "cte_deaths": ct,
            "split_closes": cm + ct == dd,
            "w_pm": cm / cs if cs else None, "w_cte": ct / dd if dd else None}


COMP = {"cohort_mon_sat": comp_week(COHORT_MON_SAT)}
for lbl in ("W48", "W49", "W50"):
    COMP[lbl + "_complete"] = comp_week(WEEKS[lbl]["days"])
    COMP[lbl + "_mon_sat"] = comp_week(WEEKS[lbl]["days"][:6])
CORR = {}
for lbl in ("W48", "W49", "W50"):
    CORR[lbl] = {"w_pm": COMP[lbl + "_complete"]["w_pm"] - COMP[lbl + "_mon_sat"]["w_pm"],
                 "w_cte": COMP[lbl + "_complete"]["w_cte"] - COMP[lbl + "_mon_sat"]["w_cte"]}
CORR["mean_w_pm"] = sum(CORR[l]["w_pm"] for l in ("W48", "W49", "W50")) / 3.0
CORR["mean_w_cte"] = sum(CORR[l]["w_cte"] for l in ("W48", "W49", "W50")) / 3.0
# ex-post test of the 2026-12-15 vintage's applied half-strength correction
CORR["expost_test_of_2026_12_15"] = {
    "applied_w_pm": +0.0031, "realised_w_pm_on_W50": CORR["W50"]["w_pm"],
    "applied_w_cte": -0.0052, "realised_w_cte_on_W50": CORR["W50"]["w_cte"],
    "sign_agrees_w_pm": CORR["W50"]["w_pm"] > 0, "sign_agrees_w_cte": CORR["W50"]["w_cte"] < 0}

c_raw = COMP["cohort_mon_sat"]["w_pm"]
t_raw = COMP["cohort_mon_sat"]["w_cte"]
c_corr = c_raw + PARTIAL_WINDOW_CORRECTION_SHRINK * CORR["mean_w_pm"]
t_corr = t_raw + PARTIAL_WINDOW_CORRECTION_SHRINK * CORR["mean_w_cte"]
pool_pm = ((COMP["cohort_mon_sat"]["community_deaths"] + COMP["W50_complete"]["community_deaths"])
           / (COMP["cohort_mon_sat"]["cases"] + COMP["W50_complete"]["cases"]))
pool_cte = ((COMP["cohort_mon_sat"]["cte_deaths"] + COMP["W50_complete"]["cte_deaths"])
            / (COMP["cohort_mon_sat"]["day_deaths"] + COMP["W50_complete"]["day_deaths"]))
COMP["derivation"] = {
    "shrink": PARTIAL_WINDOW_CORRECTION_SHRINK,
    "mean_correction_over_W48_W49_W50": {"w_pm": CORR["mean_w_pm"], "w_cte": CORR["mean_w_cte"]},
    "per_week_corrections": {l: CORR[l] for l in ("W48", "W49", "W50")},
    "expost": CORR["expost_test_of_2026_12_15"],
    "cohort_raw": {"w_pm": c_raw, "w_cte": t_raw},
    "cohort_corrected": {"w_pm": c_corr, "w_cte": t_corr},
    "pooled_cohort_plus_complete_prev_week": {"w_pm": pool_pm, "w_cte": pool_cte},
    "weights": [0.7, 0.3],
    "implied_w_pm_mean": 0.7 * c_corr + 0.3 * pool_pm,
    "implied_w_cte_mean": 0.7 * t_corr + 0.3 * pool_cte,
}
COMP["daily_cohort_w_pm"] = {d: DAILY[d]["community_deaths"] / DAILY[d]["new_cases"]
                             for d in COHORT_MON_SAT}
COMP["daily_cohort_w_cte"] = {d: DAILY[d]["cte_deaths"] / DAILY[d]["day_deaths"]
                              for d in COHORT_MON_SAT}

# ---------------------------------------------------------------------------------------------
# 6d.  Occurrence tilt readings (report-date, matched windows)
# ---------------------------------------------------------------------------------------------
import math
TILT = {
    "W51_vs_W50_mon_sat_cases": math.log(MONSAT["W51"]["cases"] / MONSAT["W50"]["cases"]) / 7.0,
    "W51_vs_W50_mon_sat_deaths": math.log(MONSAT["W51"]["deaths"] / MONSAT["W50"]["deaths"]) / 7.0,
    "W50_vs_W49_complete_cases": math.log(WEEKS["W50"]["cases"] / WEEKS["W49"]["cases"]) / 7.0,
    "W50_vs_W49_complete_deaths": math.log(WEEKS["W50"]["deaths"] / WEEKS["W49"]["deaths"]) / 7.0,
}
TILT["mean_of_four_report_date_readings"] = sum(TILT.values()) / 4.0
TILT["epiforecasts_latest_growth_30pct"] = [-0.006, 0.005]
TILT["epiforecasts_latest_growth_90pct"] = [-0.024, 0.025]
TILT["epiforecasts_midpoint_30pct"] = -0.0005
TILT["epiforecasts_data_as_of"] = "2026-12-12"
TILT["epiforecasts_page_updated"] = "2026-12-15"
TILT["epiforecasts_cases_at_cutoff"] = 13210
TILT["epiforecasts_reproduces_series_at_2026_12_12"] = SER["2026-12-12"]["cases"] == 13210

# ---------------------------------------------------------------------------------------------
# 6e.  Contact follow-up, alert table, harmonisation, health-zone events
# ---------------------------------------------------------------------------------------------
CONTACT = {
    "cohort": {"2026-12-14": (74.4, 28842), "2026-12-15": (74.4, 31873),
               "2026-12-16": (74.4, 30910), "2026-12-17": (73.5, 25055),
               "2026-12-18": (77.8, 26575), "2026-12-19": (78.9, 25986)},
    "prev_week_from_2026_12_15_frame": {"2026-12-07": (81.2, 31581), "2026-12-08": (81.6, 30215),
                                        "2026-12-09": (83.8, 30309), "2026-12-10": (80.0, 30877),
                                        "2026-12-11": (82.8, 31420), "2026-12-12": (82.0, 31353)},
}
verify("contact|2026-12-14", "the contact follow-up rate stood at 74.4% (21 460 of 28 842 contacts seen)")
verify("contact|2026-12-17", "the contact follow-up rate stood at 73.5% (18 410 of 25 055 contacts seen)")
verify("contact|2026-12-19", "the contact follow-up rate stood at 78.9% (20 494 of 25 986 contacts seen)")
CONTACT["cohort_mean_rate"] = sum(v[0] for v in CONTACT["cohort"].values()) / 6.0
CONTACT["prev_mean_rate"] = sum(v[0] for v in
                                CONTACT["prev_week_from_2026_12_15_frame"].values()) / 6.0
CONTACT["cohort_mean_denominator"] = sum(v[1] for v in CONTACT["cohort"].values()) / 6.0
CONTACT["prev_mean_denominator"] = sum(
    v[1] for v in CONTACT["prev_week_from_2026_12_15_frame"].values()) / 6.0
CONTACT["rate_change_pt"] = CONTACT["cohort_mean_rate"] - CONTACT["prev_mean_rate"]
CONTACT["denominator_pct_change"] = 100.0 * (CONTACT["cohort_mean_denominator"]
                                             / CONTACT["prev_mean_denominator"] - 1.0)

ALERTS = {"2026-12-14": (4724, 473, 358, 242), "2026-12-15": (5793, 556, 434, 284),
          "2026-12-16": (4531, 492, 478, 277), "2026-12-17": (5533, 459, 379, 261),
          "2026-12-18": (5361, 542, 436, 299), "2026-12-19": (5172, 447, 356, 252)}
verify("alerts|2026-12-14", "4 724 alerts were notified in the seven provinces")
verify("alerts|2026-12-19", "5 172 alerts were notified in the seven provinces")
ALERT_TABLE = {
    "by_day": {d: {"alerts": a, "validated": v, "investigated": i, "transferred": t,
                   "investigated_pct": 100.0 * i / v, "transferred_pct_of_investigated":
                       100.0 * t / i} for d, (a, v, i, t) in ALERTS.items()},
    "n_days_with_seven_provinces": 6,
    "mean_alerts_per_day": sum(a for a, _, _, _ in ALERTS.values()) / 6.0,
    "mean_investigated_pct": sum(100.0 * i / v for _, v, i, _ in ALERTS.values()) / 6.0,
    "mean_transferred_pct_of_investigated": sum(100.0 * t / i for _, _, i, t in ALERTS.values()) / 6.0,
    "prev_week_mean_alerts_per_day_from_2026_12_15_frame":
        (4400 + 5944 + 4955 + 4593 + 4849 + 4787) / 6.0,
    "prev_week_investigated_pct_observed_days_from_2026_12_15_frame": [84.3, 86.1, 83.7],
    "prev_week_transferred_pct_observed_days_from_2026_12_15_frame": [52.5, 68.0],
}

HARM_DAYS = []
for d in COHORT_MON_SAT + PREV_MON_SAT:
    dt = date.fromisoformat(d)
    lab = "%d %s 2026" % (dt.day, list(MONTHS)[dt.month - 1])
    HARM_DAYS.append({"day": d,
                      "harmonisation_mentioned": bool(
                          re.search(r"(?:reconciliation|harmonisation)[^.]{0,400}%s" % lab,
                                    CTX_TXT) or
                          re.search(r"%s[^.]{0,400}(?:reconciliation|harmonisation)" % lab,
                                    CTX_TXT)),
                      "unattributed_493_mentioned": bool(
                          re.search(r"%s[^.]{0,400}493" % lab, CTX_TXT) or
                          re.search(r"493[^.]{0,400}%s" % lab, CTX_TXT))})
HARMONISATION = {
    "record": "data/context-summaries/context_summary.json, category surveillance_data_quality, "
              "location national, starting_date 2026-12-06",
    "days": HARM_DAYS,
    "n_cohort_days_mentioned": sum(1 for r in HARM_DAYS
                                   if r["day"] in COHORT_MON_SAT and r["harmonisation_mentioned"]),
    "validation_meeting_language_present_on_cohort_days": [
        d for d in COHORT_MON_SAT
        if re.search(r"%d %s 2026: INSP again reports[^.]{0,400}validation"
                     % (date.fromisoformat(d).day, "December"), CTX_TXT)],
    "unattributed_ituri_deaths": 493,
    "last_two_cohort_days_drop_the_validation_meeting": bool(
        "The backlog of unattributed deaths was unchanged on 18 December 2026" in CTX_TXT
        and "The backlog of unattributed deaths was unchanged on 19 December 2026" in CTX_TXT),
    "days_announced_without_delivery": (date(2026, 12, 19) - date(2026, 12, 6)).days + 1,
}
verify("harmonisation|18dec", "The backlog of unattributed deaths was unchanged on 18 December 2026")
verify("harmonisation|19dec", "The backlog of unattributed deaths was unchanged on 19 December 2026")

HZ = {d: ("no new health zone was affected in the country during the 24 hours" in
          NAT_TXT[max(0, NAT_TXT.find("reporting day of %d December 2026"
                                      % date.fromisoformat(d).day)):][:4000])
      for d in COHORT_MON_SAT}
HEALTH_ZONE_EVENTS = {
    "no_new_zone_days": sum(1 for v in HZ.values() if v), "by_day": HZ,
    "national_count_sentence_present":
        "69 of 178 affected health zones (38.8%) across eight provinces and 249 of 3,104 health "
        "areas (8.0%)" in NAT_TXT,
    "zones_at_42_days_plus": "Sud-Ubangi (22 September 2026, 88 days) and in Bas-Uele "
                             "(9 October 2026, 71 days)" in NAT_TXT,
}

# ---------------------------------------------------------------------------------------------
# 6f.  Right-truncation arithmetic, mobility staleness, ex-post tests
# ---------------------------------------------------------------------------------------------
RIGHT_TRUNC = {
    "cut0_publication_reading_days_after_cohort_monday":
        (date.fromisoformat(CUT_DAY) - COHORT_MONDAY).days,
    "cut0_series_reading_days_after_cohort_monday": ANCHOR_OFFSET,
    "cut0_dataday_reading_days_after_cohort_monday":
        (CURRENT_WEEK_ENDING - COHORT_MONDAY).days,
    "cohort_days_with_zero_delay_available_at_publication_cut": ["2026-12-20"],
    "cohort_days_with_zero_delay_available_at_series_cut": ["2026-12-19", "2026-12-20"],
    "expost_sunday_share_W50": {"cases": SUNDAY_SHARE["W50"]["share_cases"],
                                "deaths": SUNDAY_SHARE["W50"]["share_deaths"],
                                "uniform": 1.0 / 7.0},
}

MOB_DIR = os.path.join(REPO, "data", "raw", "bdbv2026_mobility_data")
mob_files = sorted(os.listdir(MOB_DIR)) if os.path.isdir(MOB_DIR) else []
mob_manifest = None
for f in mob_files:
    if "manifest" in f.lower() and f.endswith(".json"):
        try:
            mob_manifest = json.load(open(os.path.join(MOB_DIR, f), encoding="utf-8"))
        except Exception:
            mob_manifest = None
MOBILITY = {"dir_exists": os.path.isdir(MOB_DIR), "n_files": len(mob_files),
            "files_head": mob_files[:12],
            "checked_at": (mob_manifest or {}).get("checked_at"),
            "note": "carries no cohort-week reporting signal; not a model input"}

EXPOST = {
    "no_restatement": all(v["unchanged"] for k, v in REVISION_CHECK.items()
                          if k != "2026-10-30_deaths"),
    "2026_10_30_death_cell_still_pre_harmonisation":
        REVISION_CHECK["2026-10-30_deaths"]["unchanged"],
    "previous_cohort_sunday_now_observable": {
        "day": "2026-12-13", "cases": inc("2026-12-13", "cases", SER),
        "deaths": inc("2026-12-13", "deaths", SER)},
    "2026_12_15_vintage_assumed_cut_day_2026_12_12_published_2026_12_13":
        LAGS.get("2026-12-12") == 1,
    "2026_12_15_vintage_implied_count_rule": {
        "predicted_complete_W50_cases": 428.5, "actual_complete_W50_cases": WEEKS["W50"]["cases"],
        "predicted_complete_W50_deaths": 248.3,
        "actual_complete_W50_deaths": WEEKS["W50"]["deaths"]},
    "narrative_vs_series_day_total_mismatch_days": [
        d for d, r in RECONCILE.items()
        if r.get("day_total_equals_series_inc") is False],
    "publication_lag_held_for_every_new_data_day":
        all(LAGS.get(d) == 1 for d in
            ["2026-12-13", "2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17",
             "2026-12-18", "2026-12-19"]),
}

# ==============================================================================================
# 7.  Assemble
# ==============================================================================================
FRAME = {
    "meta": {"forecast_date": FORECAST_DATE, "information_cutoff": INFO_CUTOFF,
             "country": "DRC", "stem": STEM,
             "series_file": "data/processed/DRC_numerical_data_daily.csv",
             "generated_by": "reasoning/code/%s_frame.py" % FORECAST_DATE},
    "frame": {
        "current_week_ending": CURRENT_WEEK_ENDING.isoformat(),
        "current_week_ending_is_sunday": CURRENT_WEEK_ENDING.weekday() == 6,
        "iso_week": CURRENT_WEEK_ENDING.isocalendar()[1],
        "cohort_monday": COHORT_MONDAY.isoformat(),
        "cohort_days": COHORT_DAYS,
        "anchor_date": ANCHOR_DATE,
        "anchor": ANCHOR,
        "anchor_offset_days_after_cohort_monday": ANCHOR_OFFSET,
        "anchor_is_cohort_friday": date.fromisoformat(ANCHOR_DATE).weekday() == 4,
        "series_last_row": DATES[-1],
        "series_blank_count_rows": BLANK_ROWS,
        "cohort_days_in_series_with_counts": [d for d in COHORT_DAYS
                                              if d in SER and SER[d]["cases"] is not None],
        "cohort_days_in_narrative": [d for d in COHORT_DAYS if d in DAILY],
        "cohort_days_missing_everywhere": [d for d in COHORT_DAYS
                                           if d not in DAILY and d not in SER],
        "cut0_offset_days": (date.fromisoformat(CUT_DAY) - COHORT_MONDAY).days,
        "cut0_series_reading_offset_days": ANCHOR_OFFSET,
        "cut0_dataday_reading_offset_days": (CURRENT_WEEK_ENDING - COHORT_MONDAY).days,
    },
    "cut_day_row": CUT_DAY_ROW,
    "series_weeks": WEEKS,
    "series_mon_sat": MONSAT,
    "sunday_share": SUNDAY_SHARE,
    "revision_check": REVISION_CHECK,
    "backlog_dump_screen": DUMP,
    "daily_line": {d: DAILY[d] for d in sorted(set(COHORT_DAYS + PREV_DAYS)) if d in DAILY},
    "series_vs_narrative": RECONCILE,
    "insp_publication_lag": PUBLAG,
    "publication_convention_pharma": PUBLICATION_CONVENTION,
    "provincial_testing": PROV_TESTING,
    "burial_queue": BQ,
    "swab_throughput_matched_mon_sat": SWAB,
    "composition": COMP,
    "occurrence_tilt_readings": TILT,
    "contact_followup": CONTACT,
    "alert_table": ALERT_TABLE,
    "data_harmonisation_exercise": HARMONISATION,
    "health_zone_events": HEALTH_ZONE_EVENTS,
    "right_truncation": RIGHT_TRUNC,
    "mobility": MOBILITY,
    "expost": EXPOST,
    "verified_quotations": VERIFIED,
}

# ---- loud assertions on everything the model leans on -----------------------------------------
assert FRAME["frame"]["current_week_ending_is_sunday"]
assert ANCHOR_DATE == "2026-12-18" and ANCHOR == {"cases": 13566, "deaths": 6800}, (ANCHOR_DATE, ANCHOR)
assert FRAME["frame"]["cut0_offset_days"] == 5
assert FRAME["frame"]["cut0_series_reading_offset_days"] == 4
assert FRAME["frame"]["cut0_dataday_reading_offset_days"] == 6
assert PUBLAG["corpus_boundary_equals_week_end"], PUBLAG
assert PUBLAG["cut0_published_on_or_before_week_end"]
assert PUBLAG["cut0_data_day_in_narrative"]
assert not PUBLAG["cut0_data_day_in_series_with_counts"], "the 12-19 counts are now in the series"
assert not PUBLAG["dataday_reading_row_observed"]
assert PUBLICATION_CONVENTION["n_matching"] == 6, PUBLICATION_CONVENTION
assert COMP["cohort_mon_sat"]["split_closes"], "the community/CTE split no longer closes"
assert all(RECONCILE[d].get("day_total_equals_series_inc") for d in COHORT_MON_SAT[:5]), \
    "a cohort day's stated day total no longer equals the series increment"
assert DUMP["cases"]["cohort_flagged_days"] == [] and DUMP["deaths"]["cohort_flagged_days"] == []
assert HEALTH_ZONE_EVENTS["no_new_zone_days"] == 6, HEALTH_ZONE_EVENTS
assert HARMONISATION["n_cohort_days_mentioned"] >= 4, HARMONISATION
assert PROV_TESTING["province_days_with_a_published_lab_line_in_cohort"] == 12
assert not PROV_TESTING["national_positivity_line_present_anywhere_after_2026_12_05"], \
    "the national positives line is back; the lab identity check can be run again"
assert BQ["two_province_augmented"]["cohort"]["n_rows"] >= 9

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(FRAME, fh, indent=1, ensure_ascii=False)

print("FRAME ->", os.path.relpath(OUT, REPO))
print("current_week_ending %s (ISO W%d)  cohort Mon %s" %
      (CURRENT_WEEK_ENDING, FRAME["frame"]["iso_week"], COHORT_MONDAY))
print("anchor_date %s  cases %d  deaths %d  (offset %d d after cohort Monday)" %
      (ANCHOR_DATE, ANCHOR["cases"], ANCHOR["deaths"], ANCHOR_OFFSET))
print("cut day %s (narrative only): +%d cases, +%d deaths -> cum %d / %d" %
      (CUT_DAY, DAILY[CUT_DAY]["new_cases"], DAILY[CUT_DAY]["day_deaths"],
       DAILY[CUT_DAY]["stated_cum_cases"], DAILY[CUT_DAY]["stated_cum_deaths"]))
print("W51 Mon-Sat  cases %d  deaths %d   | W50 Mon-Sat cases %d deaths %d | W50 complete %d/%d"
      % (MONSAT["W51"]["cases"], MONSAT["W51"]["deaths"], MONSAT["W50"]["cases"],
         MONSAT["W50"]["deaths"], WEEKS["W50"]["cases"], WEEKS["W50"]["deaths"]))
print("w_pm raw %.4f -> corrected %.4f ; pooled %.4f ; implied %.4f"
      % (c_raw, c_corr, pool_pm, COMP["derivation"]["implied_w_pm_mean"]))
print("w_cte raw %.4f -> corrected %.4f ; pooled %.4f ; implied %.4f"
      % (t_raw, t_corr, pool_cte, COMP["derivation"]["implied_w_cte_mean"]))
print("queue  Ituri %.3f -> %.3f | NK %.3f -> %.3f | 2-prov aug %.3f -> %.3f | strict %.3f -> %.3f"
      % (BQ["ituri_augmented"]["prev"]["ratio_of_sums_days"],
         BQ["ituri_augmented"]["cohort"]["ratio_of_sums_days"],
         BQ["north_kivu_augmented"]["prev"]["ratio_of_sums_days"],
         BQ["north_kivu_augmented"]["cohort"]["ratio_of_sums_days"],
         BQ["two_province_augmented"]["prev"]["ratio_of_sums_days"],
         BQ["two_province_augmented"]["cohort"]["ratio_of_sums_days"],
         BQ["two_province_strict"]["prev"]["ratio_of_sums_days"],
         BQ["two_province_strict"]["cohort"]["ratio_of_sums_days"]))
print("three readings %s -> median %.4f d" % (READINGS, BQ["median_reading_days"]))
print("testing  recv/day %.1f -> %.1f (%+.1f%%) ; positivity %.2f%% -> %.2f%% (%+.2f pt)"
      % (PROV_TESTING["change"]["received_per_day_prev"],
         PROV_TESTING["change"]["received_per_day_cohort"],
         PROV_TESTING["change"]["pct_change_received_per_day"],
         PROV_TESTING["change"]["positivity_prev_pct"],
         PROV_TESTING["change"]["positivity_cohort_pct"],
         PROV_TESTING["change"]["positivity_change_pt"]))
print("contacts rate %.1f%% -> %.1f%% (%+.1f pt) ; denominator %+.1f%%"
      % (CONTACT["prev_mean_rate"], CONTACT["cohort_mean_rate"], CONTACT["rate_change_pt"],
         CONTACT["denominator_pct_change"]))
print("tilt readings %s -> mean %.5f/day" %
      ({k: round(v, 5) for k, v in TILT.items() if k.startswith("W")},
       TILT["mean_of_four_report_date_readings"]))
print("sunday share mean cases %.4f deaths %.4f" %
      (SUNDAY_SHARE["mean_share_cases"], SUNDAY_SHARE["mean_share_deaths"]))
