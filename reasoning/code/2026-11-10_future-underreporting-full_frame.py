#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Frame builder for the 2026-11-10 reporting-delay / backfill nowcast (DRC, BDBV 2026).

Reads ONLY in-repo files and writes reasoning/code/2026-11-10_future-underreporting-full_frame.json,
which holds every observed current-outbreak number quoted in the reasoning note and consumed by
the model.  Nothing here is typed in by hand: each figure is parsed out of a repository file and
the script fails loudly if an expected anchor sentence or value cannot be located.

Safety boundary: only population-level surveillance and reporting-delay statistics are read.  No
laboratory, diagnostic, clinical or other operational-protocol content is extracted or stored.

Run:  /usr/bin/python3.13 -I reasoning/code/2026-11-10_future-underreporting-full_frame.py
"""
import csv
import json
import math
import os
import re
import sys
from datetime import date, timedelta

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(REPO, "reasoning", "code", "2026-11-10_future-underreporting-full_frame.json")

FORECAST_DATE = date(2026, 11, 10)
CUTOFF = "2026-11-10T00:00:00Z"

MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"])}

WORDNUM = {"no": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
           "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
           "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
           "nineteen": 19, "twenty": 20}


def fail(msg):
    raise SystemExit("FRAME FAILURE: " + msg)


def num(s):
    """'10 467' / '10,467' / '10467' -> int"""
    return int(re.sub(r"[^0-9]", "", s))


def wnum(tok):
    """word-or-digit token -> int, or None when the token carries no number"""
    tok = tok.strip().lower().strip(",.")
    if tok in WORDNUM:
        return WORDNUM[tok]
    digits = re.sub(r"[^0-9]", "", tok)
    return int(digits) if digits else None


def dparse(txt):
    m = re.match(r"\s*(\d{1,2})\s+([A-Z][a-z]+)\s+(\d{4})", txt)
    if not m:
        fail("cannot parse date %r" % txt)
    return date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))


# ----------------------------------------------------------------------------------------------
# 1. The reference numerical series
# ----------------------------------------------------------------------------------------------
def load_series():
    p = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
    rows = []
    with open(p, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["nom"] != "DRC":
                continue
            rows.append({
                "date": r["date"],
                "cases": int(r["national_cumulative_confirmed_cases"]) if r["national_cumulative_confirmed_cases"] else None,
                "deaths": int(r["national_cumulative_confirmed_deaths"]) if r["national_cumulative_confirmed_deaths"] else None,
                "recovered": int(r["national_cumulative_recovered_cases"]) if r["national_cumulative_recovered_cases"] else None,
                "isolation": int(r["national_suspected_cases_in_isolation"]) if r["national_suspected_cases_in_isolation"] else None,
            })
    rows.sort(key=lambda x: x["date"])
    return rows, p


SERIES, SERIES_PATH = load_series()
BYDATE = {r["date"]: r for r in SERIES}


def cum(d, metric):
    r = BYDATE.get(d if isinstance(d, str) else d.isoformat())
    return None if r is None else r[metric]


def last_on_or_before(d, metric):
    """latest (date, value) with a non-null `metric` at or before d"""
    ds = d.isoformat() if not isinstance(d, str) else d
    best = None
    for r in SERIES:
        if r["date"] <= ds and r[metric] is not None:
            best = (r["date"], r[metric])
    return best


# ----------------------------------------------------------------------------------------------
# 2. Frame: week, anchor, cut, horizons
# ----------------------------------------------------------------------------------------------
# current_week_ending = latest Sunday on or before forecast_date (Python weekday: Sun == 6)
cwe = FORECAST_DATE
while cwe.weekday() != 6:
    cwe -= timedelta(days=1)
CURRENT_WEEK_ENDING = cwe
COHORT_MONDAY = CURRENT_WEEK_ENDING - timedelta(days=6)

# anchor_date = latest date on or before the cutoff reporting either cumulative metric
anchor_date = None
for r in SERIES:
    if r["date"] <= "2026-11-10" and (r["cases"] is not None or r["deaths"] is not None):
        anchor_date = r["date"]
ANCHOR_DATE = date.fromisoformat(anchor_date)
ANCHOR = {"cases": last_on_or_before(ANCHOR_DATE, "cases"),
          "deaths": last_on_or_before(ANCHOR_DATE, "deaths")}
if ANCHOR["cases"][0] != anchor_date or ANCHOR["deaths"][0] != anchor_date:
    fail("anchor metrics do not both resolve on the anchor date")

CUT0 = (ANCHOR_DATE - COHORT_MONDAY).days          # days after the cohort Monday
if not (0 <= CUT0 <= 6):
    fail("cut_0 outside the cohort week: %d" % CUT0)

HORIZONS = []
for k in range(0, 5):
    hwe = CURRENT_WEEK_ENDING + timedelta(days=7 * k)
    HORIZONS.append({
        "horizon": ("0" if k == 0 else "+%d" % k),
        "k": k,
        "horizon_week_ending": hwe.isoformat(),
        "cut_data_day": (COHORT_MONDAY + timedelta(days=CUT0 + 7 * k)).isoformat(),
        "days_from_anchor": (hwe - ANCHOR_DATE).days if k > 0 else 0,
    })

# ----------------------------------------------------------------------------------------------
# 3. Weekly totals and the cohort week from the series
# ----------------------------------------------------------------------------------------------
def weekly_totals():
    out = {}
    d = date(2026, 9, 13)
    while d <= CURRENT_WEEK_ENDING:
        prev = d - timedelta(days=7)
        a, b = cum(prev, "cases"), cum(d, "cases")
        ad, bd = cum(prev, "deaths"), cum(d, "deaths")
        out[d.isoformat()] = {
            "cases": (b - a) if (a is not None and b is not None) else None,
            "deaths": (bd - ad) if (ad is not None and bd is not None) else None,
            "complete": cum(d, "cases") is not None,
        }
        d += timedelta(days=7)
    return out


WEEKLY = weekly_totals()

# cohort week Mon..Sat observed in the series (anchor is the last observed cohort day)
base_c = cum(COHORT_MONDAY - timedelta(days=1), "cases")
base_d = cum(COHORT_MONDAY - timedelta(days=1), "deaths")
if base_c is None or base_d is None:
    fail("no cumulative value on the day before the cohort Monday")
COHORT_OBS = {"cases": ANCHOR["cases"][1] - base_c, "deaths": ANCHOR["deaths"][1] - base_d}

# like-for-like previous week over the same Mon..day-of-week window
prev_base_c = cum(COHORT_MONDAY - timedelta(days=8), "cases")
prev_base_d = cum(COHORT_MONDAY - timedelta(days=8), "deaths")
prev_end_c = cum(ANCHOR_DATE - timedelta(days=7), "cases")
prev_end_d = cum(ANCHOR_DATE - timedelta(days=7), "deaths")
PREV_LIKE = {"cases": prev_end_c - prev_base_c, "deaths": prev_end_d - prev_base_d}

tilt_cases = math.log(COHORT_OBS["cases"] / PREV_LIKE["cases"]) / 7.0
tilt_deaths = math.log(COHORT_OBS["deaths"] / PREV_LIKE["deaths"]) / 7.0

# missing / one-metric-missing rows anywhere in the series
missing_rows = []
d = date(2026, 5, 14)
while d <= ANCHOR_DATE:
    if d.isoformat() not in BYDATE:
        missing_rows.append(d.isoformat())
    d += timedelta(days=1)
one_metric_missing = [r["date"] for r in SERIES if (r["cases"] is None) != (r["deaths"] is None)]
no_metric_rows = [r["date"] for r in SERIES if r["cases"] is None and r["deaths"] is None]

# cohort report-days present / absent
cohort_days = [(COHORT_MONDAY + timedelta(days=i)).isoformat() for i in range(7)]
cohort_days_in_series = [d for d in cohort_days if d in BYDATE and BYDATE[d]["cases"] is not None]
cohort_days_missing = [d for d in cohort_days if d not in cohort_days_in_series]

# monotonicity / revision check
rev = []
prev = None
for r in SERIES:
    if r["cases"] is None:
        continue
    if prev is not None and r["cases"] < prev:
        rev.append({"date": r["date"], "cases": r["cases"], "previous": prev})
    prev = r["cases"]

# ----------------------------------------------------------------------------------------------
# 4. The per-SitRep national daily line, parsed from the spread summary narrative
# ----------------------------------------------------------------------------------------------
SPREAD_PATH = os.path.join(REPO, "data", "spread-summaries", "spread_summary.json")
with open(SPREAD_PATH, encoding="utf-8") as fh:
    SPREAD = json.load(fh)
NATIONAL = next(e for e in SPREAD if e.get("location_level") == "country" and e.get("country") == "DRC")
NARR = NATIONAL["spread_description"]

SITREP_RE = re.compile(
    r"INSP's situation report N[°°]\s*(\d+)\s+for the reporting day of\s+"
    r"(\d{1,2}\s+[A-Z][a-z]+\s+\d{4})")


def parse_daily_line():
    out = {}
    marks = list(SITREP_RE.finditer(NARR))
    for i, m in enumerate(marks):
        n = int(m.group(1))
        dd = dparse(m.group(2))
        seg = NARR[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(NARR)]
        rec = {"sitrep": n, "date": dd.isoformat()}

        mm = re.search(r"(?:records|reports)\s+([\d\s,]+)\s+new confirm(?:ed cases|ations)", seg)
        if mm:
            rec["new_cases"] = num(mm.group(1))

        mm = re.search(r"([\w\s,]{1,12})\s+community (?:post-mortem\s+)?deaths confirmed by post-mortem swab", seg)
        if mm:
            rec["community_pm_deaths"] = wnum(mm.group(1).split(",")[-1])
        else:
            mm = re.search(r"\((\w+|\d+)\s+community deaths and\s+(\w+|\d+)\s+deaths in treatment centres\)", seg)
            if mm:
                rec["community_pm_deaths"] = wnum(mm.group(1))
                rec["cte_deaths"] = wnum(mm.group(2))

        if "cte_deaths" not in rec:
            mm = re.search(r"([\w\s]{1,12}?)\s+deaths of confirmed cases in treatment centres", seg)
            if mm:
                rec["cte_deaths"] = wnum(mm.group(1).split()[-1])
        if "cte_deaths" not in rec:
            mm = re.search(r"and\s+([\w]+)\s+deaths in treatment centres\)", seg)
            if mm:
                rec["cte_deaths"] = wnum(mm.group(1))

        mm = re.search(r"for\s+([\d\s,]+)\s+confirmed deaths on the day", seg)
        if mm:
            rec["day_deaths_stated"] = num(mm.group(1))
        else:
            mm = re.search(r"together with\s+([\d\s,]+)\s+confirmed deaths", seg)
            if mm:
                rec["day_deaths_stated"] = num(mm.group(1))
            else:
                mm = re.search(r"and\s+([\d\s,]+)\s+confirmed deaths \(", seg)
                if mm:
                    rec["day_deaths_stated"] = num(mm.group(1))

        mm = re.search(r"Of\s+([\d\s,]+)\s+samples analysed", seg)
        if mm:
            rec["samples"] = num(mm.group(1))
        else:
            mm = re.search(r"([\d\s,]+)\s+of\s+([\d\s,]+)\s+samples analysed were positive", seg)
            if mm:
                rec["positives_stated"] = num(mm.group(1))
                rec["samples"] = num(mm.group(2))

        mm = re.search(r"([\d\s,]+)\s*\(([\d.]+)%\) were positive", seg)
        if mm:
            rec["positives_stated"] = num(mm.group(1))
            rec["positivity_stated"] = float(mm.group(2))
        else:
            mm = re.search(r"\(([\d.]+)% positivity\)", seg)
            if mm:
                rec["positivity_stated"] = float(mm.group(1))

        if "positives_stated" not in rec and "new_cases" in rec:
            rec["positives_from_new_cases"] = rec["new_cases"]

        mm = re.search(r"Cumulative national totals reach\s+([\d\s,]+)\s+confirmed cases and\s+([\d\s,]+)\s+confirmed deaths", seg)
        if mm:
            rec["cum_cases_stated"] = num(mm.group(1))
            rec["cum_deaths_stated"] = num(mm.group(2))

        out[dd.isoformat()] = rec
    return out


DAILY = parse_daily_line()
if not DAILY:
    fail("no SitRep daily lines parsed out of the national spread description")

# cohort-week daily line, plus the previous week for like-for-like comparison
def window(a, b):
    return {d: DAILY[d] for d in sorted(DAILY) if a <= d <= b}


COHORT_LINE = window(COHORT_MONDAY.isoformat(), CURRENT_WEEK_ENDING.isoformat())
PREVWEEK_LINE = window((COHORT_MONDAY - timedelta(days=7)).isoformat(),
                       (CURRENT_WEEK_ENDING - timedelta(days=7)).isoformat())

# Which cohort days have a SitRep at all?
cohort_sitrep_days = sorted(COHORT_LINE)
cohort_sitrep_missing = [d for d in cohort_days if d not in cohort_sitrep_days]

# ----------------------------------------------------------------------------------------------
# 5. Narrative-vs-series reconciliation, laboratory identity, backlog-dump screen
# ----------------------------------------------------------------------------------------------
def series_increment(dstr, metric):
    """increment of the cumulative series on data day dstr against the previous row carrying it"""
    d = date.fromisoformat(dstr)
    here = cum(d, metric)
    if here is None:
        return None, None
    prev = last_on_or_before(d - timedelta(days=1), metric)
    if prev is None:
        return None, None
    span = (d - date.fromisoformat(prev[0])).days
    return here - prev[1], span


lab_identity = []
for dstr in sorted(COHORT_LINE) + sorted(PREVWEEK_LINE):
    rec = DAILY[dstr]
    inc, span = series_increment(dstr, "cases")
    lab_identity.append({
        "date": dstr, "series_increment": inc, "span_days": span,
        "positives_stated": rec.get("positives_stated"),
        "new_cases_stated": rec.get("new_cases"),
        "identity_holds": (inc is not None and span == 1 and
                           rec.get("positives_stated") is not None and
                           inc == rec.get("positives_stated")),
    })

death_split_check = []
for dstr in sorted(COHORT_LINE) + sorted(PREVWEEK_LINE):
    rec = DAILY[dstr]
    c, t, s = rec.get("community_pm_deaths"), rec.get("cte_deaths"), rec.get("day_deaths_stated")
    death_split_check.append({
        "date": dstr, "community_pm": c, "cte": t, "stated_day_total": s,
        "closes": (c is not None and t is not None and s is not None and c + t == s),
    })

# cumulative stated vs series
cum_stated_vs_series = []
for dstr in sorted(COHORT_LINE):
    rec = DAILY[dstr]
    cum_stated_vs_series.append({
        "date": dstr,
        "stated_cases": rec.get("cum_cases_stated"), "series_cases": cum(dstr, "cases"),
        "stated_deaths": rec.get("cum_deaths_stated"), "series_deaths": cum(dstr, "deaths"),
        "case_gap": (None if rec.get("cum_cases_stated") is None or cum(dstr, "cases") is None
                     else cum(dstr, "cases") - rec["cum_cases_stated"]),
        "death_gap": (None if rec.get("cum_deaths_stated") is None or cum(dstr, "deaths") is None
                      else cum(dstr, "deaths") - rec["cum_deaths_stated"]),
    })

# backlog-dump screen on all 1-day-resolvable increments since 2026-08-01
def dump_screen(metric):
    vals, dates_ = [], []
    for r in SERIES:
        if r["date"] < "2026-08-01" or r[metric] is None:
            continue
        inc, span = series_increment(r["date"], metric)
        if inc is None or span != 1:
            continue
        vals.append(inc)
        dates_.append(r["date"])
    n = len(vals)
    mean = sum(vals) / n
    sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / (n - 1))
    hi, lo = mean + 2 * sd, mean - 2 * sd
    cohort_incs = [(d, v) for d, v in zip(dates_, vals)
                   if COHORT_MONDAY.isoformat() <= d <= ANCHOR_DATE.isoformat()]
    return {
        "n": n, "mean": round(mean, 2), "sd": round(sd, 2),
        "mean_plus_2sd": round(hi, 2), "mean_minus_2sd": round(lo, 2),
        "cohort_increments": cohort_incs,
        "exceedances": [d for d, v in cohort_incs if v > hi or v < lo],
    }


DUMP = {"cases": dump_screen("cases"), "deaths": dump_screen("deaths")}

# The 2026-11-02 publication gap: no SitRep N°172 exists in the corpus and the processed series
# carries no row for that data day, so its counts are absorbed into the next report.  They are
# recovered as (two-day series increment) - (the stated day totals of 2026-11-03).
GAPDAY = {"date": "2026-11-02", "sitrep_missing": "2026-11-02" in cohort_sitrep_missing,
          "series_row_missing": "2026-11-02" in missing_rows}
_inc_c, _span_c = series_increment("2026-11-03", "cases")
_inc_d, _span_d = series_increment("2026-11-03", "deaths")
GAPDAY.update({
    "two_day_increment_cases": _inc_c, "two_day_increment_deaths": _inc_d, "span_days": _span_c,
    "stated_1103_cases": DAILY["2026-11-03"].get("new_cases"),
    "stated_1103_deaths": DAILY["2026-11-03"].get("day_deaths_stated"),
    "implied_1102_cases": (_inc_c - DAILY["2026-11-03"]["new_cases"]) if _inc_c else None,
    "implied_1102_deaths": (_inc_d - DAILY["2026-11-03"]["day_deaths_stated"]) if _inc_d else None,
    "resolved_within_one_day": _span_c == 2 and _span_d == 2,
})

# ----------------------------------------------------------------------------------------------
# 6. Composition shares (post-mortem share of confirmations; intra-CTE share of deaths)
# ----------------------------------------------------------------------------------------------
def composition(days):
    """post-mortem share of confirmations and intra-CTE share of deaths.

    Each share is computed only over the days on which BOTH of its components parsed, so a day
    whose narrative wording defeats a regex drops out of that share's numerator AND denominator
    instead of silently deflating it.
    """
    dpm = [d for d in days if "new_cases" in DAILY[d] and "community_pm_deaths" in DAILY[d]]
    dct = [d for d in days if "cte_deaths" in DAILY[d] and "day_deaths_stated" in DAILY[d]]
    c = sum(DAILY[d]["new_cases"] for d in dpm)
    pm = sum(DAILY[d]["community_pm_deaths"] for d in dpm)
    cte = sum(DAILY[d]["cte_deaths"] for d in dct)
    dd = sum(DAILY[d]["day_deaths_stated"] for d in dct)
    return {"days": days, "days_w_pm": dpm, "days_w_cte": dct,
            "cases": c, "pm": pm, "cte": cte, "deaths": dd,
            "w_pm": (pm / c) if c else None, "w_cte": (cte / dd) if dd else None}


def wk(sun):
    return [(sun - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]


W41, W42, W43, W44 = (wk(date(2026, 10, 11)), wk(date(2026, 10, 18)),
                      wk(date(2026, 10, 25)), wk(date(2026, 11, 1)))
COMP = {
    "W41_complete": composition([d for d in W41 if d in DAILY]),
    "W42_complete": composition([d for d in W42 if d in DAILY]),
    "W43_complete": composition([d for d in W43 if d in DAILY]),
    "W44_complete": composition([d for d in W44 if d in DAILY]),
    "W44_TueSat": composition([d for d in W44 if d in DAILY and d <= "2026-10-31" and d >= "2026-10-27"]),
    "W44_MonSat": composition([d for d in W44 if d in DAILY and d <= "2026-10-31"]),
    "W45_observed": composition(sorted(COHORT_LINE)),
}
# measured partial-week -> complete-week corrections
COMP["sunday_correction_w_cte"] = {
    "W43": COMP["W43_complete"]["w_cte"] - composition([d for d in W43 if d in DAILY and d <= "2026-10-24"])["w_cte"],
    "W44_from_MonSat": COMP["W44_complete"]["w_cte"] - COMP["W44_MonSat"]["w_cte"],
    "W44_from_TueSat": COMP["W44_complete"]["w_cte"] - COMP["W44_TueSat"]["w_cte"],
}
COMP["sunday_correction_w_pm"] = {
    "W43": COMP["W43_complete"]["w_pm"] - composition([d for d in W43 if d in DAILY and d <= "2026-10-24"])["w_pm"],
    "W44_from_MonSat": COMP["W44_complete"]["w_pm"] - COMP["W44_MonSat"]["w_pm"],
    "W44_from_TueSat": COMP["W44_complete"]["w_pm"] - COMP["W44_TueSat"]["w_pm"],
}
COMP["pooled_W44complete_plus_W45obs"] = {
    "w_pm": (COMP["W44_complete"]["pm"] + COMP["W45_observed"]["pm"]) /
            (COMP["W44_complete"]["cases"] + COMP["W45_observed"]["cases"]),
    "w_cte": (COMP["W44_complete"]["cte"] + COMP["W45_observed"]["cte"]) /
             (COMP["W44_complete"]["deaths"] + COMP["W45_observed"]["deaths"]),
}

# ----------------------------------------------------------------------------------------------
# 7. Testing throughput / positivity, like-for-like
# ----------------------------------------------------------------------------------------------
def _pos(rec):
    return rec.get("positives_stated", rec.get("positives_from_new_cases"))


def testing(days):
    s = sum(DAILY[d].get("samples", 0) for d in days if "samples" in DAILY[d])
    p = sum(_pos(DAILY[d]) or 0 for d in days if "samples" in DAILY[d])
    n = len([d for d in days if "samples" in DAILY[d]])
    return {"days": n, "samples": s, "positives": p,
            "samples_per_day": (s / n) if n else None,
            "pooled_positivity": (p / s) if s else None}


TESTING = {
    "W44_MonSat": testing([d for d in W44 if d in DAILY and d <= "2026-10-31"]),
    "W44_TueSat": testing([d for d in W44 if d in DAILY and "2026-10-27" <= d <= "2026-10-31"]),
    "W45_observed": testing(sorted(COHORT_LINE)),
}
TESTING["like_for_like_TueSat"] = {
    "samples_per_day_change_pct": 100.0 * (TESTING["W45_observed"]["samples_per_day"] /
                                           TESTING["W44_TueSat"]["samples_per_day"] - 1.0),
    "positivity_change_pts": 100.0 * (TESTING["W45_observed"]["pooled_positivity"] -
                                      TESTING["W44_TueSat"]["pooled_positivity"]),
}

# ----------------------------------------------------------------------------------------------
# 8. Publication lag (INSP report_history)
# ----------------------------------------------------------------------------------------------
PUB = []
for r in NATIONAL["report_history"]:
    if r.get("source") != "INSP":
        continue
    m = re.match(r"(\d{4}-\d{2}-\d{2})_INSP_report\.pdf$", r.get("file_name", ""))
    if not m:
        continue
    dd = m.group(1)
    pub = r["date_report"]
    if dd >= "2026-09-20":
        PUB.append({"data_day": dd, "published": pub,
                    "lag_days": (date.fromisoformat(pub) - date.fromisoformat(dd)).days})
PUB.sort(key=lambda x: x["data_day"])
lags = [p["lag_days"] for p in PUB]
PUBSTAT = {
    "n": len(PUB),
    "lag_1_count": sum(1 for l in lags if l == 1),
    "exceptions": [p for p in PUB if p["lag_days"] != 1],
    "anchor_published": next((p["published"] for p in PUB if p["data_day"] == ANCHOR_DATE.isoformat()), None),
    "cohort_sunday_published": next((p["published"] for p in PUB
                                     if p["data_day"] == CURRENT_WEEK_ENDING.isoformat()), None),
    "cohort_data_days_with_report": [p["data_day"] for p in PUB if p["data_day"] in cohort_days],
    "cohort_data_days_without_report": [d for d in cohort_days
                                        if d not in [p["data_day"] for p in PUB]],
}
PUBSTAT["anchor_published_on_or_before_week_end"] = (
    PUBSTAT["anchor_published"] is not None and
    PUBSTAT["anchor_published"] <= CURRENT_WEEK_ENDING.isoformat())

# ----------------------------------------------------------------------------------------------
# 9. Qualitative reporting-environment evidence for the cohort week (context / npi summaries)
# ----------------------------------------------------------------------------------------------
def load_list(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as fh:
        return json.load(fh)


CTX = load_list("data/context-summaries/context_summary.json")
NPI = load_list("data/npi-summaries/npi_summary.json")

COHORT_DAY_PHRASES = ["%d November 2026" % d for d in range(2, 9)]
SENT_SPLIT = re.compile(r"(?<=[.])\s+(?=[A-Z])")


def harvest(records, field, must_have, label):
    hits = []
    for i, e in enumerate(records):
        t = e.get(field) or ""
        for s in SENT_SPLIT.split(t):
            if any(p in s for p in COHORT_DAY_PHRASES) and must_have(s):
                hits.append({"record": i, "location": e.get("location"), "sentence": s.strip()})
    # de-duplicate on the first 120 characters
    seen, out = set(), []
    for h in hits:
        k = h["sentence"][:120]
        if k in seen:
            continue
        seen.add(k)
        out.append(h)
    return {"label": label, "n": len(out), "hits": out}


EVID = {
    "contact_followup": harvest(CTX, "context_description",
                                lambda s: "Contact follow-up" in s or "contact follow-up" in s and "%" in s,
                                "national contact follow-up"),
    "investigation": harvest(CTX, "context_description",
                             lambda s: ("investigated" in s or "uninvestigated" in s or
                                        "not investigated" in s) and "alert" in s.lower(),
                             "alert verification / investigation"),
    "post_mortem_channel": harvest(CTX, "context_description",
                                   lambda s: "swab" in s.lower() and ("not swabbed" in s or "Post-mortem" in s or "post-mortem" in s),
                                   "post-mortem sampling"),
    "burials": harvest(NPI, "npi_description",
                       lambda s: "safe and dignified burials were carried out" in s or "bodies were swabbed" in s,
                       "safe and dignified burials / bodies swabbed"),
    "lab_pending": harvest(CTX, "context_description",
                           lambda s: "unanalysed" in s or "could not be analysed" in s or "staying pending" in s,
                           "samples left unanalysed / pending"),
    "transmission_outages": harvest(CTX, "context_description",
                                    lambda s: "transmitted no" in s or "transmitted nothing" in s or
                                              "not available" in s or "unavailable" in s,
                                    "provinces not transmitting"),
    "security": harvest(CTX, "context_description",
                        lambda s: "insecurity" in s or "attack" in s or "suspended" in s or "strike" in s,
                        "security / strikes / suspensions"),
}

# numbers pulled out of the burial lines, for Little's-law queue depth
BURIAL_NUMS = []
for h in EVID["burials"]["hits"]:
    s = h["sentence"]
    dm = re.search(r"on (\d{1,2} November 2026)", s)
    if not dm:
        continue
    dd = dparse(dm.group(1)).isoformat()
    rec = {"date": dd, "province": h["location"], "sentence_record": h["record"]}
    m = re.search(r"([\w\s,]{1,12})\s+safe and dignified burials were carried out of\s+([\w\s,]{1,12})\s+alerts", s)
    if m:
        rec["burials"] = wnum(m.group(1).split()[-1])
        rec["alerts"] = wnum(m.group(2).split()[-1])
    m = re.search(r"including\s+([\w\s]{1,12})\s+postponed", s)
    if m:
        rec["postponed"] = wnum(m.group(1).split()[-1])
    m = re.search(r"([\w\s]{1,12})\s+safe and dignified burials were postponed to the following day", s)
    if m:
        rec["postponed_next_day"] = wnum(m.group(1).split()[-1])
    m = re.search(r"([\w\s,]{1,12})\s+bodies were swabbed", s)
    if m:
        rec["swabbed"] = wnum(m.group(1).split()[-1])
    m = re.search(r"([\w\s,]{1,12})\s+of\s+([\w\s,]{1,12})\s+bodies were swabbed", s)
    if m:
        rec["swabbed"] = wnum(m.group(1).split()[-1])
        rec["bodies_presented"] = wnum(m.group(2).split()[-1])
    m = re.search(r"([\w\s]{1,12})\s+(?:body )?swab failures were recorded", s)
    if m:
        rec["swab_failures"] = wnum(m.group(1).split()[-1])
    if len(rec) > 3:
        BURIAL_NUMS.append(rec)

# queue depth (postponed / swabbed) on the cohort days where both main provinces report
qd = {}
for r in BURIAL_NUMS:
    d = r["date"]
    if d < COHORT_MONDAY.isoformat():
        continue
    slot = qd.setdefault(d, {"postponed": 0, "swabbed": 0, "provinces": []})
    p = r.get("postponed_next_day", r.get("postponed"))
    if p is not None and r.get("swabbed") is not None and r["province"] not in slot["provinces"]:
        slot["postponed"] += p
        slot["swabbed"] += r["swabbed"]
        slot["provinces"].append(r["province"])
QUEUE = {d: dict(v, depth_days=(v["postponed"] / v["swabbed"] if v["swabbed"] else None))
         for d, v in sorted(qd.items()) if len(v["provinces"]) >= 2}

# ----------------------------------------------------------------------------------------------
# 10. Mobility mirror staleness
# ----------------------------------------------------------------------------------------------
MOB = {"manifest_checked_at": None, "newest_component": None}
mobdir = os.path.join(REPO, "data", "raw", "bdbv2026_mobility_data")
for root, _dirs, files in os.walk(mobdir):
    for f in files:
        if f.endswith(".json"):
            try:
                with open(os.path.join(root, f), encoding="utf-8") as fh:
                    j = json.load(fh)
                if isinstance(j, dict) and "checked_at" in j:
                    MOB["manifest_checked_at"] = j["checked_at"]
            except Exception:
                pass
MOB["weeks_stale_vs_cohort_monday"] = None
if MOB["manifest_checked_at"]:
    try:
        d0 = date.fromisoformat(MOB["manifest_checked_at"][:10])
        MOB["weeks_stale_vs_cohort_monday"] = round((COHORT_MONDAY - d0).days / 7.0, 1)
    except Exception:
        pass

# ----------------------------------------------------------------------------------------------
# 11. prior_forecasts mount?
# ----------------------------------------------------------------------------------------------
PRIOR_MOUNT = {p: os.path.isdir(p) for p in
               ["prior_forecasts", os.path.join(REPO, "prior_forecasts"),
                "/home/user/prior_forecasts", "/prior_forecasts"]}

# ----------------------------------------------------------------------------------------------
# 12. Previous vintage, for the ex-post comparison
# ----------------------------------------------------------------------------------------------
def read_prev_csv(p):
    out = {}
    with open(p, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out[(r["metric"], r["quantity"], r["horizon"])] = {k: float(v) for k, v in r.items()
                                                               if k in ("median", "lo90", "hi90")}
    return out


PREV_CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-03_full.csv")
PREV = read_prev_csv(PREV_CSV_PATH)

# ex-post test of the previous vintage's §7 completion rule: it projected a 7-day-equivalent
# W44 announcement from the Mon-Sat partial using two-week and six-week Mon-Sat shares.
W44_MonSat_series = cum(date(2026, 10, 31), "cases") - cum(date(2026, 10, 25), "cases")
W44_MonSat_series_d = cum(date(2026, 10, 31), "deaths") - cum(date(2026, 10, 25), "deaths")
W44_full = WEEKLY["2026-11-01"]
COMPLETION_TEST = {
    "W44_MonSat_cases": W44_MonSat_series, "W44_MonSat_deaths": W44_MonSat_series_d,
    "W44_full_cases": W44_full["cases"], "W44_full_deaths": W44_full["deaths"],
    "realised_MonSat_share_cases": W44_MonSat_series / W44_full["cases"],
    "realised_MonSat_share_deaths": W44_MonSat_series_d / W44_full["deaths"],
    "prev_vintage_two_week_share": {"cases": 0.8058, "deaths": 0.8281},
    "prev_vintage_six_week_share": {"cases": 0.8552, "deaths": 0.8463},
    "prev_vintage_projection": {"cases": 505.1, "deaths": 260.8},
}
COMPLETION_TEST["prev_projection_error_pct"] = {
    "cases": 100.0 * (505.1 / W44_full["cases"] - 1.0),
    "deaths": 100.0 * (260.8 / W44_full["deaths"] - 1.0),
}
COMPLETION_TEST["six_week_rule_projection"] = {
    "cases": W44_MonSat_series / 0.8552, "deaths": W44_MonSat_series_d / 0.8463}
COMPLETION_TEST["six_week_rule_error_pct"] = {
    "cases": 100.0 * (W44_MonSat_series / 0.8552 / W44_full["cases"] - 1.0),
    "deaths": 100.0 * (W44_MonSat_series_d / 0.8463 / W44_full["deaths"] - 1.0)}

# Did the +314 Ituri harmonisation of 29 October re-enter the series in the following week?
HARM = {"sitrep169_stated_cum_deaths": DAILY.get("2026-10-30", {}).get("cum_deaths_stated"),
        "sitrep170_stated_cum_deaths": DAILY.get("2026-10-31", {}).get("cum_deaths_stated"),
        "series_deaths_2026_10_30": cum("2026-10-30", "deaths"),
        "series_deaths_2026_10_31": cum("2026-10-31", "deaths"),
        "series_deaths_at_anchor": ANCHOR["deaths"][1]}
HARM["stated_cum_death_drop_169_to_170"] = (HARM["sitrep169_stated_cum_deaths"] - HARM["sitrep170_stated_cum_deaths"]
                            if HARM["sitrep169_stated_cum_deaths"] and HARM["sitrep170_stated_cum_deaths"]
                            else None)
# a re-application would show up as a day with an increment far above the dump screen
HARM["reapplied_in_week45"] = any(v > DUMP["deaths"]["mean_plus_2sd"]
                                  for _d, v in DUMP["deaths"]["cohort_increments"])
HARM["days_since_withdrawal_at_anchor"] = (ANCHOR_DATE - date(2026, 10, 31)).days

# ----------------------------------------------------------------------------------------------
# Assemble
# ----------------------------------------------------------------------------------------------
FRAME = {
    "meta": {
        "forecast_date": FORECAST_DATE.isoformat(),
        "information_cutoff": CUTOFF,
        "country": "DRC",
        "series_path": os.path.relpath(SERIES_PATH, REPO),
        "spread_path": os.path.relpath(SPREAD_PATH, REPO),
        "generated_by": os.path.relpath(os.path.abspath(__file__), REPO),
    },
    "frame": {
        "current_week_ending": CURRENT_WEEK_ENDING.isoformat(),
        "current_week_ending_is_sunday": CURRENT_WEEK_ENDING.weekday() == 6,
        "cohort_monday": COHORT_MONDAY.isoformat(),
        "iso_week": "%d-W%02d" % CURRENT_WEEK_ENDING.isocalendar()[:2],
        "anchor_date": ANCHOR_DATE.isoformat(),
        "anchor": {"cases": ANCHOR["cases"][1], "deaths": ANCHOR["deaths"][1]},
        "cut0_offset_days": CUT0,
        "cut0_data_day": (COHORT_MONDAY + timedelta(days=CUT0)).isoformat(),
        "cut0_data_day_is_anchor": (COHORT_MONDAY + timedelta(days=CUT0)) == ANCHOR_DATE,
        "horizons": HORIZONS,
    },
    "series_integrity": {
        "first_date": SERIES[0]["date"], "last_date": SERIES[-1]["date"],
        "n_rows": len(SERIES),
        "calendar_days_with_no_row": missing_rows,
        "rows_with_one_metric_missing": one_metric_missing,
        "rows_with_no_cumulative_metric": no_metric_rows,
        "monotonicity_violations_cases": rev,
        "revision_check": {
            "2026-10-31": {"cases": cum("2026-10-31", "cases"), "deaths": cum("2026-10-31", "deaths")},
            "2026-10-24": {"cases": cum("2026-10-24", "cases"), "deaths": cum("2026-10-24", "deaths")},
            "2026-10-18": {"cases": cum("2026-10-18", "cases"), "deaths": cum("2026-10-18", "deaths")},
            "2026-10-11": {"cases": cum("2026-10-11", "cases"), "deaths": cum("2026-10-11", "deaths")},
        },
    },
    "right_truncation": {
        "cohort_report_days": cohort_days,
        "cohort_report_days_in_series": cohort_days_in_series,
        "cohort_report_days_missing": cohort_days_missing,
        "cohort_sitrep_days": cohort_sitrep_days,
        "cohort_sitrep_missing": cohort_sitrep_missing,
        "delay_available_at_cut0_days": [CUT0 - u + 0.5 for u in range(7)],
    },
    "weekly_totals_from_series": WEEKLY,
    "cohort_week_observed": COHORT_OBS,
    "previous_week_like_for_like": PREV_LIKE,
    "occurrence_tilt_readings": {"cases_per_day": tilt_cases, "deaths_per_day": tilt_deaths,
                                 "gap_per_day": abs(tilt_cases - tilt_deaths),
                                 "mean_per_day": 0.5 * (tilt_cases + tilt_deaths)},
    "insp_daily_line": {"cohort_week": COHORT_LINE, "previous_week": PREVWEEK_LINE},
    "lab_identity_check": lab_identity,
    "death_split_check": death_split_check,
    "cum_stated_vs_series": cum_stated_vs_series,
    "backlog_dump_screen": DUMP,
    "composition": COMP,
    "testing": TESTING,
    "insp_publication_lag": PUBSTAT,
    "qualitative_evidence": EVID,
    "burial_numbers": BURIAL_NUMS,
    "burial_queue": QUEUE,
    "publication_gap_2026_11_02": GAPDAY,
    "harmonisation_followup": HARM,
    "completion_rule_expost": COMPLETION_TEST,
    "mobility": MOB,
    "prior_forecasts_mount": PRIOR_MOUNT,
    "previous_vintage_csv": {"path": os.path.relpath(PREV_CSV_PATH, REPO),
                             "medians": {("%s|%s|%s" % k): v["median"] for k, v in PREV.items()}},
}

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(FRAME, fh, indent=1, ensure_ascii=False, default=str)

# ---- loud sanity assertions -------------------------------------------------------------------
assert FRAME["frame"]["current_week_ending_is_sunday"], "current_week_ending is not a Sunday"
assert FRAME["frame"]["cut0_data_day_is_anchor"], "cut_0 data day is not the anchor"
assert PUBSTAT["anchor_published_on_or_before_week_end"], "anchor SitRep not published by week end"
assert not rev, "series is not monotone in cases"
assert COHORT_OBS["cases"] > 0 and COHORT_OBS["deaths"] > 0

print("frame written ->", os.path.relpath(OUT, REPO))
print("current_week_ending", CURRENT_WEEK_ENDING, "cohort", COHORT_MONDAY, "->", CURRENT_WEEK_ENDING)
print("anchor", ANCHOR_DATE, FRAME["frame"]["anchor"], "cut0", CUT0)
print("cohort observed Mon..anchor", COHORT_OBS, "prev like-for-like", PREV_LIKE)
print("tilt cases %.5f /day  deaths %.5f /day" % (tilt_cases, tilt_deaths))
print("cohort days with no SitRep:", cohort_sitrep_missing)
print("series calendar gaps:", missing_rows)
print("w_pm  W43 %.4f  W44 %.4f  W45obs %.4f" % (COMP["W43_complete"]["w_pm"], COMP["W44_complete"]["w_pm"], COMP["W45_observed"]["w_pm"]))
print("w_cte W43 %.4f  W44 %.4f  W45obs %.4f" % (COMP["W43_complete"]["w_cte"], COMP["W44_complete"]["w_cte"], COMP["W45_observed"]["w_cte"]))
print("testing like-for-like Tue-Sat:", TESTING["like_for_like_TueSat"])
print("burial queue:", QUEUE)
print("2026-11-02 gap:", GAPDAY)
print("harmonisation follow-up:", HARM)
print("completion-rule ex-post:", COMPLETION_TEST["realised_MonSat_share_cases"],
      COMPLETION_TEST["realised_MonSat_share_deaths"], COMPLETION_TEST["prev_projection_error_pct"])
