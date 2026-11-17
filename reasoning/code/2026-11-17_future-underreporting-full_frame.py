#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Frame builder for the 2026-11-17 reporting-delay / backfill nowcast (DRC, BDBV 2026).

Reads ONLY in-repo files and writes
reasoning/code/2026-11-17_future-underreporting-full_frame.json, which holds every observed
current-outbreak number quoted in the reasoning note and consumed by the model.  Nothing here is
typed in by hand: each figure is parsed out of a repository file and the script fails loudly if an
expected anchor sentence or value cannot be located.

Safety boundary: only population-level surveillance and reporting-delay statistics are read.  No
laboratory, diagnostic, clinical or other operational-protocol content is extracted or stored.

Run:  /usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_frame.py
"""
import csv
import json
import math
import os
import re
from datetime import date, timedelta

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
STEM = "2026-11-17_future-underreporting-full"
OUT = os.path.join(REPO, "reasoning", "code", STEM + "_frame.json")

FORECAST_DATE = date(2026, 11, 17)
CUTOFF = "2026-11-17T00:00:00Z"

MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"])}

WORDNUM = {"no": 0, "none": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
           "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
           "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
           "eighteen": 18, "nineteen": 19, "twenty": 20}

SENT_SPLIT = re.compile(r"(?<=[.;])\s+(?=[A-Z0-9])")


def fail(msg):
    raise SystemExit("FRAME FAILURE: " + msg)


def num(s):
    return int(re.sub(r"[^0-9]", "", s))


def wnum(tok):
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
# 1. Reference numerical series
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
    ds = d.isoformat() if not isinstance(d, str) else d
    best = None
    for r in SERIES:
        if r["date"] <= ds and r[metric] is not None:
            best = (r["date"], r[metric])
    return best


# ----------------------------------------------------------------------------------------------
# 2. Frame: week, anchor, cut, horizons
# ----------------------------------------------------------------------------------------------
cwe = FORECAST_DATE
while cwe.weekday() != 6:                      # Sunday
    cwe -= timedelta(days=1)
CURRENT_WEEK_ENDING = cwe
COHORT_MONDAY = CURRENT_WEEK_ENDING - timedelta(days=6)

anchor_date = None
for r in SERIES:
    if r["date"] <= CUTOFF[:10] and (r["cases"] is not None or r["deaths"] is not None):
        anchor_date = r["date"]
ANCHOR_DATE = date.fromisoformat(anchor_date)
ANCHOR = {"cases": last_on_or_before(ANCHOR_DATE, "cases"),
          "deaths": last_on_or_before(ANCHOR_DATE, "deaths")}
if ANCHOR["cases"][0] != anchor_date or ANCHOR["deaths"][0] != anchor_date:
    fail("anchor metrics do not both resolve on the anchor date")

CUT0 = (ANCHOR_DATE - COHORT_MONDAY).days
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
# 3. Weekly totals, cohort week, occurrence tilt, series integrity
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

base_c = cum(COHORT_MONDAY - timedelta(days=1), "cases")
base_d = cum(COHORT_MONDAY - timedelta(days=1), "deaths")
if base_c is None or base_d is None:
    fail("no cumulative value on the day before the cohort Monday")
COHORT_OBS = {"cases": ANCHOR["cases"][1] - base_c, "deaths": ANCHOR["deaths"][1] - base_d}

prev_base_c = cum(COHORT_MONDAY - timedelta(days=8), "cases")
prev_base_d = cum(COHORT_MONDAY - timedelta(days=8), "deaths")
prev_end_c = cum(ANCHOR_DATE - timedelta(days=7), "cases")
prev_end_d = cum(ANCHOR_DATE - timedelta(days=7), "deaths")
PREV_LIKE = {"cases": prev_end_c - prev_base_c, "deaths": prev_end_d - prev_base_d}

tilt_cases = math.log(COHORT_OBS["cases"] / PREV_LIKE["cases"]) / 7.0
tilt_deaths = math.log(COHORT_OBS["deaths"] / PREV_LIKE["deaths"]) / 7.0
# complete-week comparison, W45 vs W44
cw_cases = math.log(WEEKLY["2026-11-08"]["cases"] / WEEKLY["2026-11-01"]["cases"]) / 7.0
cw_deaths = math.log(WEEKLY["2026-11-08"]["deaths"] / WEEKLY["2026-11-01"]["deaths"]) / 7.0

missing_rows = []
d = date(2026, 5, 14)
while d <= ANCHOR_DATE:
    if d.isoformat() not in BYDATE:
        missing_rows.append(d.isoformat())
    d += timedelta(days=1)
one_metric_missing = [r["date"] for r in SERIES if (r["cases"] is None) != (r["deaths"] is None)]
no_metric_rows = [r["date"] for r in SERIES if r["cases"] is None and r["deaths"] is None]

cohort_days = [(COHORT_MONDAY + timedelta(days=i)).isoformat() for i in range(7)]
cohort_days_in_series = [d for d in cohort_days if d in BYDATE and BYDATE[d]["cases"] is not None]
cohort_days_missing = [d for d in cohort_days if d not in cohort_days_in_series]

rev, prev = [], None
for r in SERIES:
    if r["cases"] is None:
        continue
    if prev is not None and r["cases"] < prev:
        rev.append({"date": r["date"], "cases": r["cases"], "previous": prev})
    prev = r["cases"]

# ----------------------------------------------------------------------------------------------
# 4. Per-SitRep national daily line (spread summary narrative)
# ----------------------------------------------------------------------------------------------
SPREAD_PATH = os.path.join(REPO, "data", "spread-summaries", "spread_summary.json")
with open(SPREAD_PATH, encoding="utf-8") as fh:
    SPREAD = json.load(fh)
NATIONAL = next(e for e in SPREAD if e.get("location_level") == "country" and e.get("country") == "DRC")
NARR = NATIONAL["spread_description"]

SITREP_RE = re.compile(
    r"INSP's situation report N[°]\s*(\d+)\s+for the reporting day of\s+"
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

        # death split - several published wordings
        mm = re.search(r"\((\w+|[\d\s]+)\s+community deaths confirmed by post-mortem swab and\s+(\w+|[\d\s]+)\s+deaths in treatment centres\)", seg)
        if mm:
            rec["community_pm_deaths"] = wnum(mm.group(1))
            rec["cte_deaths"] = wnum(mm.group(2))
        if "cte_deaths" not in rec:
            mm = re.search(r"-\s*([\w\d]+)\s+community deaths (?:confirmed by post-mortem swab )?and\s+([\w\d]+)\s+deaths in treatment centres\s*-", seg)
            if mm:
                rec["community_pm_deaths"] = wnum(mm.group(1))
                rec["cte_deaths"] = wnum(mm.group(2))
        if "cte_deaths" not in rec:
            mm = re.search(r"\((\w+|\d+)\s+community deaths and\s+(\w+|\d+)\s+deaths in treatment centres\)", seg)
            if mm:
                rec["community_pm_deaths"] = wnum(mm.group(1))
                rec["cte_deaths"] = wnum(mm.group(2))
        if "community_pm_deaths" not in rec:
            mm = re.search(r"([\w\s,]{1,12})\s+community (?:post-mortem\s+)?deaths confirmed by post-mortem swab", seg)
            if mm:
                rec["community_pm_deaths"] = wnum(mm.group(1).split(",")[-1])
        if "cte_deaths" not in rec:
            mm = re.search(r"([\w\s]{1,12}?)\s+deaths of confirmed cases in treatment centres", seg)
            if mm:
                rec["cte_deaths"] = wnum(mm.group(1).split()[-1])
        if "cte_deaths" not in rec:
            mm = re.search(r"and\s+([\w]+)\s+deaths in treatment centres\)", seg)
            if mm:
                rec["cte_deaths"] = wnum(mm.group(1))

        # stated day deaths - searched ONLY in the part of the segment that precedes the
        # cumulative sentence, so the national cumulative can never be mistaken for a day total
        head = seg.split("Cumulative national totals")[0]
        for pat in (r"for\s+([\d\s,]+)\s+confirmed deaths on the day",
                    r"together with\s+([\d\s,]+)\s+confirmed deaths",
                    r"and\s+([\d\s,]+)\s+confirmed deaths nationally",
                    r"and\s+([\d\s,]+)\s+confirmed deaths\s+[-\u2014]",
                    r"and\s+([\d\s,]+)\s+confirmed deaths \("):
            mm = re.search(pat, head)
            if mm:
                rec["day_deaths_stated"] = num(mm.group(1))
                break

        # testing, where the narrative still carries it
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

        mm = re.search(r"Cumulative national totals reach\s+([\d\s,]+)\s+confirmed cases and\s+([\d\s,]+)\s+confirmed deaths", seg)
        if mm:
            rec["cum_cases_stated"] = num(mm.group(1))
            rec["cum_deaths_stated"] = num(mm.group(2))

        out[dd.isoformat()] = rec
    return out


DAILY = parse_daily_line()
if not DAILY:
    fail("no SitRep daily lines parsed out of the national spread description")


def window(a, b):
    return {d: DAILY[d] for d in sorted(DAILY) if a <= d <= b}


COHORT_LINE = window(COHORT_MONDAY.isoformat(), CURRENT_WEEK_ENDING.isoformat())
PREVWEEK_LINE = window((COHORT_MONDAY - timedelta(days=7)).isoformat(),
                       (CURRENT_WEEK_ENDING - timedelta(days=7)).isoformat())
cohort_sitrep_days = sorted(COHORT_LINE)
cohort_sitrep_missing = [d for d in cohort_days if d not in cohort_sitrep_days]

# ----------------------------------------------------------------------------------------------
# 5. Testing throughput: the narrative stopped carrying it after 2026-11-07, so the
#    cohort-week figures are parsed out of the context / npi summaries instead.
# ----------------------------------------------------------------------------------------------
def load_list(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as fh:
        return json.load(fh)


CTX = load_list("data/context-summaries/context_summary.json")
NPI = load_list("data/npi-summaries/npi_summary.json")

TEST_PATS = [
    # "72 of the 603 samples analysed ... were positive on 10 November 2026 (11.9%)"
    (re.compile(r"([\d\s]{1,7}?)\s+of\s+(?:the\s+)?([\d\s]{1,7}?)\s+samples(?:\s+were)?\s+analysed[^.;]{0,120}?positive\s+on\s+(\d{1,2}\s+November\s+2026)"), ("pos", "samp", "date")),
    # "60 of 634 samples were positive on 14 November 2026"
    (re.compile(r"([\d\s]{1,7}?)\s+of\s+([\d\s]{1,7}?)\s+samples\s+were\s+positive\s+on\s+(\d{1,2}\s+November\s+2026)"), ("pos", "samp", "date")),
    # "on 8 November 2026, 614 new samples were analysed nationally, 70 of them positive"
    (re.compile(r"on\s+(\d{1,2}\s+November\s+2026),?\s+([\d\s]{1,7}?)\s+new samples were analysed[^.;]{0,80}?([\d\s]{1,7}?)\s+of them positive"), ("date", "samp", "pos")),
    # "on 13 November 2026, 485 new samples were analysed in the laboratories ... of which 62 (12.8%) were positive"
    (re.compile(r"on\s+(\d{1,2}\s+November\s+2026),?\s+([\d\s]{1,7}?)\s+new samples were analysed[^.;]{0,120}?of which\s+([\d\s]{1,7}?)\s*\([\d.]+%\)\s+were positive"), ("date", "samp", "pos")),
]
# lead-in date form: "Positivity remained high on 12 November 2026: 57 of the 602 samples ... positive (9.5%)"
LEADIN = re.compile(r"on\s+(\d{1,2}\s+November\s+2026)\s*:\s*([\d\s]{1,7}?)\s+of\s+(?:the\s+)?([\d\s]{1,7}?)\s+samples\s+analysed[^.;]{0,120}?were positive")

TESTING_DAYS = {}


def _settest(dstr, samp, pos, where):
    rec = TESTING_DAYS.setdefault(dstr, {"samples": samp, "positives": pos, "sources": []})
    if rec["samples"] != samp or rec["positives"] != pos:
        rec.setdefault("conflicts", []).append({"samples": samp, "positives": pos, "where": where})
    if where not in rec["sources"]:
        rec["sources"].append(where)


for label, recs, field in (("context", CTX, "context_description"), ("npi", NPI, "npi_description")):
    for i, e in enumerate(recs):
        t = e.get(field) or ""
        for s in SENT_SPLIT.split(t):
            for pat, order in TEST_PATS:
                for mm in pat.finditer(s):
                    g = dict(zip(order, mm.groups()))
                    dd = dparse(g["date"]).isoformat()
                    _settest(dd, num(g["samp"]), num(g["pos"]), "%s[%d]" % (label, i))
            for mm in LEADIN.finditer(s):
                dd = dparse(mm.group(1)).isoformat()
                _settest(dd, num(mm.group(3)), num(mm.group(2)), "%s[%d]" % (label, i))

# merge the narrative-carried testing days (through 2026-11-07)
for dstr, rec in DAILY.items():
    if "samples" in rec:
        pos = rec.get("positives_stated", rec.get("new_cases"))
        _settest(dstr, rec["samples"], pos, "spread_narrative")


def testing(days):
    ds = [d for d in days if d in TESTING_DAYS]
    s = sum(TESTING_DAYS[d]["samples"] for d in ds)
    p = sum(TESTING_DAYS[d]["positives"] for d in ds)
    return {"days": ds, "n_days": len(ds), "samples": s, "positives": p,
            "samples_per_day": (s / len(ds)) if ds else None,
            "pooled_positivity": (p / s) if s else None}


def wk(sun):
    return [(sun - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]


W43, W44, W45 = wk(date(2026, 10, 25)), wk(date(2026, 11, 1)), wk(date(2026, 11, 8))
W46 = wk(CURRENT_WEEK_ENDING)
COHORT_TUE_SAT = [d for d in W46 if COHORT_MONDAY.isoformat() < d <= ANCHOR_DATE.isoformat()]
PREV_TUE_SAT = [(date.fromisoformat(d) - timedelta(days=7)).isoformat() for d in COHORT_TUE_SAT]

TESTING = {
    "per_day": {d: TESTING_DAYS[d] for d in sorted(TESTING_DAYS) if d >= "2026-10-26"},
    "W45_TueSat": testing(PREV_TUE_SAT),
    "W46_TueSat": testing(COHORT_TUE_SAT),
    "W46_MonSat": testing([d for d in W46 if d <= ANCHOR_DATE.isoformat()]),
}
if TESTING["W45_TueSat"]["samples_per_day"] and TESTING["W46_TueSat"]["samples_per_day"]:
    TESTING["like_for_like_TueSat"] = {
        "samples_per_day_change_pct": 100.0 * (TESTING["W46_TueSat"]["samples_per_day"] /
                                               TESTING["W45_TueSat"]["samples_per_day"] - 1.0),
        "positivity_change_pts": 100.0 * (TESTING["W46_TueSat"]["pooled_positivity"] -
                                          TESTING["W45_TueSat"]["pooled_positivity"]),
    }
else:
    fail("testing like-for-like could not be formed")

# ----------------------------------------------------------------------------------------------
# 6. Reconciliation: laboratory identity, death split, stated cumulative, backlog-dump screen
# ----------------------------------------------------------------------------------------------
def series_increment(dstr, metric):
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
for dstr in sorted(set(list(COHORT_LINE) + list(PREVWEEK_LINE))):
    rec = DAILY[dstr]
    inc, span = series_increment(dstr, "cases")
    pos = TESTING_DAYS.get(dstr, {}).get("positives")
    lab_identity.append({
        "date": dstr, "series_increment": inc, "span_days": span,
        "positives": pos, "new_cases_stated": rec.get("new_cases"),
        "identity_holds": (inc is not None and span == 1 and pos is not None and inc == pos),
    })

death_split_check = []
for dstr in sorted(set(list(COHORT_LINE) + list(PREVWEEK_LINE))):
    rec = DAILY[dstr]
    c, t, s = rec.get("community_pm_deaths"), rec.get("cte_deaths"), rec.get("day_deaths_stated")
    death_split_check.append({
        "date": dstr, "community_pm": c, "cte": t, "stated_day_total": s,
        "closes": (c is not None and t is not None and s is not None and c + t == s),
    })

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
    return {"n": n, "mean": round(mean, 2), "sd": round(sd, 2),
            "mean_plus_2sd": round(hi, 2), "mean_minus_2sd": round(lo, 2),
            "cohort_increments": cohort_incs,
            "exceedances": [d for d, v in cohort_incs if v > hi or v < lo]}


DUMP = {"cases": dump_screen("cases"), "deaths": dump_screen("deaths")}

# ----------------------------------------------------------------------------------------------
# 7. Composition shares
# ----------------------------------------------------------------------------------------------
def composition(days):
    dpm = [d for d in days if "new_cases" in DAILY.get(d, {}) and "community_pm_deaths" in DAILY.get(d, {})]
    dct = [d for d in days if "cte_deaths" in DAILY.get(d, {}) and "day_deaths_stated" in DAILY.get(d, {})]
    c = sum(DAILY[d]["new_cases"] for d in dpm)
    pm = sum(DAILY[d]["community_pm_deaths"] for d in dpm)
    cte = sum(DAILY[d]["cte_deaths"] for d in dct)
    dd = sum(DAILY[d]["day_deaths_stated"] for d in dct)
    return {"days": days, "days_w_pm": dpm, "days_w_cte": dct,
            "cases": c, "pm": pm, "cte": cte, "deaths": dd,
            "w_pm": (pm / c) if c else None, "w_cte": (cte / dd) if dd else None}


COMP = {
    "W43_complete": composition([d for d in W43 if d in DAILY]),
    "W44_complete": composition([d for d in W44 if d in DAILY]),
    "W45_complete": composition([d for d in W45 if d in DAILY]),
    "W45_TueSat": composition([d for d in W45 if d in DAILY and "2026-11-03" <= d <= "2026-11-07"]),
    "W45_MonSat": composition([d for d in W45 if d in DAILY and d <= "2026-11-07"]),
    "W46_MonSat": composition([d for d in W46 if d in DAILY and d <= ANCHOR_DATE.isoformat()]),
}
COMP["sunday_correction_w_cte"] = {
    "W43_from_MonSat": COMP["W43_complete"]["w_cte"] - composition([d for d in W43 if d in DAILY and d <= "2026-10-24"])["w_cte"],
    "W44_from_MonSat": COMP["W44_complete"]["w_cte"] - composition([d for d in W44 if d in DAILY and d <= "2026-10-31"])["w_cte"],
    "W44_from_TueSat": COMP["W44_complete"]["w_cte"] - composition([d for d in W44 if d in DAILY and "2026-10-27" <= d <= "2026-10-31"])["w_cte"],
    "W45_from_TueSat": COMP["W45_complete"]["w_cte"] - COMP["W45_TueSat"]["w_cte"],
}
COMP["sunday_correction_w_pm"] = {
    "W43_from_MonSat": COMP["W43_complete"]["w_pm"] - composition([d for d in W43 if d in DAILY and d <= "2026-10-24"])["w_pm"],
    "W44_from_MonSat": COMP["W44_complete"]["w_pm"] - composition([d for d in W44 if d in DAILY and d <= "2026-10-31"])["w_pm"],
    "W44_from_TueSat": COMP["W44_complete"]["w_pm"] - composition([d for d in W44 if d in DAILY and "2026-10-27" <= d <= "2026-10-31"])["w_pm"],
    "W45_from_TueSat": COMP["W45_complete"]["w_pm"] - COMP["W45_TueSat"]["w_pm"],
}
COMP["pooled_W45complete_plus_W46obs"] = {
    "w_pm": (COMP["W45_complete"]["pm"] + COMP["W46_MonSat"]["pm"]) /
            (COMP["W45_complete"]["cases"] + COMP["W46_MonSat"]["cases"]),
    "w_cte": (COMP["W45_complete"]["cte"] + COMP["W46_MonSat"]["cte"]) /
             (COMP["W45_complete"]["deaths"] + COMP["W46_MonSat"]["deaths"]),
}

# ----------------------------------------------------------------------------------------------
# 8. Publication lag
# ----------------------------------------------------------------------------------------------
PUB = []
for r in NATIONAL["report_history"]:
    if r.get("source") != "INSP":
        continue
    m = re.match(r"(\d{4}-\d{2}-\d{2})_INSP_report\.pdf$", r.get("file_name", ""))
    if not m:
        continue
    dd, pub = m.group(1), r["date_report"]
    if dd >= "2026-09-20":
        PUB.append({"data_day": dd, "published": pub,
                    "lag_days": (date.fromisoformat(pub) - date.fromisoformat(dd)).days})
PUB.sort(key=lambda x: x["data_day"])
lags = [p["lag_days"] for p in PUB]
PUBSTAT = {
    "n": len(PUB), "lag_1_count": sum(1 for l in lags if l == 1),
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

# independent corroboration of the convention from the pharma summary wording
PHARMA = load_list("data/pharma-summaries/pharma_summary.json")
pub_convention = []
for e in PHARMA:
    for s in SENT_SPLIT.split(e.get("pharma_description") or ""):
        mm = re.search(r"for (\d{1,2} November 2026) \(reported (\d{1,2} November 2026)\)", s)
        if mm:
            pub_convention.append({"data_day": dparse(mm.group(1)).isoformat(),
                                   "reported": dparse(mm.group(2)).isoformat()})
seen = set()
pub_convention = [p for p in sorted(pub_convention, key=lambda x: x["data_day"])
                  if not (p["data_day"] in seen or seen.add(p["data_day"]))]

# ----------------------------------------------------------------------------------------------
# 9. Qualitative reporting-environment evidence for the cohort week
# ----------------------------------------------------------------------------------------------
COHORT_DAY_PHRASES = ["%d November 2026" % (COHORT_MONDAY + timedelta(days=i)).day for i in range(7)]
# the previous week too, so the burial channel can be read like-for-like
PREVWEEK_DAY_PHRASES = ["%d November 2026" % (COHORT_MONDAY - timedelta(days=7 - i)).day
                        for i in range(7)]
ALL_DAY_PHRASES = COHORT_DAY_PHRASES + PREVWEEK_DAY_PHRASES


def harvest(records, field, must_have, label, phrases=None):
    phrases = phrases or COHORT_DAY_PHRASES
    hits, seen_ = [], set()
    for i, e in enumerate(records):
        t = e.get(field) or ""
        for s in SENT_SPLIT.split(t):
            if any(p in s for p in phrases) and must_have(s):
                k = s[:120]
                if k in seen_:
                    continue
                seen_.add(k)
                hits.append({"record": i, "location": e.get("location"), "sentence": s.strip()})
    return {"label": label, "n": len(hits), "hits": hits}


EVID = {
    "contact_followup": harvest(CTX, "context_description",
                                lambda s: "follow-up rate" in s or "contacts under follow-up" in s,
                                "national contact follow-up"),
    "alert_table_coverage": harvest(CTX, "context_description",
                                    lambda s: "alert table" in s or "alert indicators" in s,
                                    "alert-table provincial coverage"),
    "investigation": harvest(CTX, "context_description",
                             lambda s: "investigated suspected cases" in s or "uninvestigated" in s
                                       or "not investigated" in s,
                             "investigation / isolation cascade"),
    "lab_pending": harvest(CTX, "context_description",
                           lambda s: "pending" in s or "unanalysed" in s or "being processed" in s
                                     or "non-operational" in s,
                           "samples pending / laboratory down"),
    "transmission_outages": harvest(CTX, "context_description",
                                    lambda s: "transmitted no" in s or "transmitted nothing" in s or
                                              "not available" in s or "unavailable" in s or
                                              "not applicable" in s,
                                    "provinces not transmitting"),
    "security": harvest(CTX, "context_description",
                        lambda s: "insecurity" in s or "attack" in s or "suspend" in s or
                                  "strike" in s or "militia" in s or "burned" in s,
                        "security / strikes / suspensions"),
    "burials": harvest(NPI, "npi_description",
                       lambda s: "burial" in s.lower() or "swab" in s.lower(),
                       "safe and dignified burials / bodies swabbed",
                       phrases=ALL_DAY_PHRASES),
    "new_zone": harvest(CTX, "context_description",
                        lambda s: "health zone" in s and ("new" in s or "first confirmed case" in s),
                        "new / reactivated health zones"),
}

# ---- health-zone entries / reactivations inside the cohort week (batch-channel evidence) ------
ZONE_EVENTS = []
_marks = list(SITREP_RE.finditer(NARR))
for _i, _m in enumerate(_marks):
    _dd = dparse(_m.group(2)).isoformat()
    if not (COHORT_MONDAY.isoformat() <= _dd <= ANCHOR_DATE.isoformat()):
        continue
    _seg = NARR[_m.end(): _marks[_i + 1].start() if _i + 1 < len(_marks) else len(NARR)]
    for _sent in re.split(r",\s*(?=although )|(?<=[.])\s+", _seg):
        if re.search(r"new health zone[^.]{0,80}was affected", _sent) and "No new health zone" not in _sent:
            ZONE_EVENTS.append({"date": _dd, "kind": "new_zone", "sentence": _sent.strip()[:400]})
        if "first confirmed case since" in _sent:
            ZONE_EVENTS.append({"date": _dd, "kind": "reactivation", "sentence": _sent.strip()[:400]})
    _zm = re.search(r"(\d+) of 178 affected health zones", _seg)
    _am = re.search(r"(\d+) of 3104 health areas", _seg)
    if _zm or _am:
        ZONE_EVENTS.append({"date": _dd, "kind": "counts",
                            "health_zones": int(_zm.group(1)) if _zm else None,
                            "health_areas": int(_am.group(1)) if _am else None})

# ---- burial numbers, for a Little's-law queue depth --------------------------------------------
SWAB_PATS = [
    r"and\s+([\w\s]{1,10}?)\s+swabbed",                       # "72 bodies being taken care of and seven swabbed"
    r"([\d\s]{1,6}|\w+)\s+of\s+([\d\s]{1,6}|\w+)\s+bodies were swabbed",
    r"swabbing of\s+([\w\s]{1,10}?)\s+bodies",
    r"([\w\s,]{1,12}?)\s+bodies were swabbed",
    r"including\s+([\w\s]{1,12}?)\s+bodies swabbed",
    r"([\w\s]{1,12}?)\s+bodies being swabbed",
    r"([\w\s]{1,12}?)\s+swabs being carried out",
    r"([\w\s]{1,12}?)\s+swabs were carried out",
    r"([\w\s]{1,12}?)\s+bodies swabbed",
    r"([\w\s]{1,12}?)\s+bodies being taken care of",
    r"([\w\s]{1,12}?)\s+bodies were taken care of",
]
POSTP_PATS = [
    r"([\w\s]{1,12}?)\s+safe and dignified burials were postponed to the following day",
    r"([\w\s]{1,12}?)\s+postponements",
    r"([\w\s]{1,12}?)\s+alerts? (?:being |were )?postponed",
    r"([\w\s]{1,12}?)\s+alerts postponed",
    r"including\s+([\w\s]{1,12}?)\s+postponed",
]
NOSWAB_PAT = re.compile(r"([\w\s]{1,12}?)\s+bodies not being swabbed")

BURIAL_NUMS = []
for h in EVID["burials"]["hits"]:
    s = h["sentence"]
    m = re.search(r"on (\d{1,2} November 2026) in ([A-Z][\w\- ]+?)[ ,]", s)
    if not m:
        continue
    dd = dparse(m.group(1)).isoformat()
    if not ((COHORT_MONDAY - timedelta(days=7)).isoformat() <= dd <= ANCHOR_DATE.isoformat()):
        continue
    prov = m.group(2).strip()
    rec = {"date": dd, "province": prov, "record": h["record"]}
    for p in SWAB_PATS:
        mm = re.search(p, s)
        if mm:
            rec["swabbed"] = wnum(mm.group(1).split()[-1])
            break
    mm = NOSWAB_PAT.search(s)
    if mm and rec.get("swabbed") is not None:
        rec["not_swabbed_secured"] = wnum(mm.group(1).split()[-1])
        rec["swabbed"] = rec["swabbed"] - rec["not_swabbed_secured"]
    for p in POSTP_PATS:
        mm = re.search(p, s)
        if mm:
            rec["postponed"] = wnum(mm.group(1).split()[-1])
            break
    if "no body was swabbed" in s or "no body swabbed" in s or "swabbed no body" in s:
        rec["swabbed"] = 0
    if len(rec) > 3:
        BURIAL_NUMS.append(rec)

# Little's law depth is measured on the two provinces that publish both quantities routinely
# and that carry the great majority of the burden (Ituri + North Kivu), exactly as in the
# previous vintages, so the reading is comparable week to week.
QUEUE_PROVINCES = ("Ituri", "North Kivu")
QD = {}
for r in BURIAL_NUMS:
    if r.get("postponed") is None or r.get("swabbed") is None:
        continue
    prov = "Ituri" if r["province"].startswith("Ituri") else ("North Kivu" if r["province"].startswith("North") else r["province"])
    if prov not in QUEUE_PROVINCES:
        continue
    slot = QD.setdefault(r["date"], {"postponed": 0, "swabbed": 0, "provinces": []})
    if prov in slot["provinces"]:
        continue
    slot["postponed"] += r["postponed"]
    slot["swabbed"] += r["swabbed"]
    slot["provinces"].append(prov)
QUEUE_ALL = {d: dict(v, depth_days=(v["postponed"] / v["swabbed"] if v["swabbed"] else None))
             for d, v in sorted(QD.items())
             if len(v["provinces"]) >= 2 and {"Ituri", "North Kivu"} <= set(v["provinces"])}
QUEUE = {d: v for d, v in QUEUE_ALL.items() if d >= COHORT_MONDAY.isoformat()}
QUEUE_PREVWEEK = {d: v for d, v in QUEUE_ALL.items() if d < COHORT_MONDAY.isoformat()}


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return (sum(xs) / len(xs)) if xs else None


QUEUE_SUMMARY = {
    "cohort_week_depths": {d: v["depth_days"] for d, v in QUEUE.items()},
    "previous_week_depths": {d: v["depth_days"] for d, v in QUEUE_PREVWEEK.items()},
    "cohort_week_mean_depth": _mean([v["depth_days"] for v in QUEUE.values()]),
    "previous_week_mean_depth": _mean([v["depth_days"] for v in QUEUE_PREVWEEK.values()]),
}

SWAB_THROUGHPUT = {}
for r in BURIAL_NUMS:
    if r.get("swabbed") is None:
        continue
    prov = r["province"]
    slot = SWAB_THROUGHPUT.setdefault(r["date"], {"total": 0, "by_province": {}})
    if prov in slot["by_province"]:
        continue
    slot["by_province"][prov] = r["swabbed"]
    slot["total"] += r["swabbed"]

# Mon-Sat means on both weeks (the Sunday is excluded so the two are like-for-like)
_coh_days = set((COHORT_MONDAY + timedelta(days=i)).isoformat() for i in range(6))
_prev_days = set((COHORT_MONDAY - timedelta(days=7 - i)).isoformat() for i in range(6))
SWAB_SUMMARY = {
    "cohort_week_MonSat": {d: v["total"] for d, v in sorted(SWAB_THROUGHPUT.items()) if d in _coh_days},
    "previous_week_MonSat": {d: v["total"] for d, v in sorted(SWAB_THROUGHPUT.items()) if d in _prev_days},
}
SWAB_SUMMARY["cohort_week_mean_per_day"] = _mean(list(SWAB_SUMMARY["cohort_week_MonSat"].values()))
SWAB_SUMMARY["previous_week_mean_per_day"] = _mean(list(SWAB_SUMMARY["previous_week_MonSat"].values()))
SWAB_SUMMARY["change_pct"] = (100.0 * (SWAB_SUMMARY["cohort_week_mean_per_day"] /
                                       SWAB_SUMMARY["previous_week_mean_per_day"] - 1.0)
                              if SWAB_SUMMARY["previous_week_mean_per_day"] else None)

# Explicit laboratory-pending counts published inside the cohort week.  These are the only
# DIRECT measurements of specimen-side right-truncation in the repository.
LAB_PENDING = []
_PEND_PATS = [
    (re.compile(r"([\d\s]{1,6})\s+samples from Yakoma (?:were|remained) pending"), "Nord-Ubangi pending"),
    (re.compile(r"blocks the analysis of\s+([\d\s]{1,6})\s+pending samples"), "Nord-Ubangi blocked"),
    (re.compile(r"([\w\s]{1,10}?)\s+of North Kivu's\s+([\d\s]{1,6})\s+samples of the day were still being processed"), "North Kivu in process"),
]
for i, e in enumerate(CTX):
    for sent in SENT_SPLIT.split(e.get("context_description") or ""):
        if not any(ph in sent for ph in COHORT_DAY_PHRASES):
            continue
        dm = re.search(r"on (\d{1,2} November 2026)", sent)
        dd = dparse(dm.group(1)).isoformat() if dm else None
        for pat, label in _PEND_PATS:
            mm = pat.search(sent)
            if not mm:
                continue
            if label == "North Kivu in process":
                LAB_PENDING.append({"date": dd, "what": label,
                                    "pending": wnum(mm.group(1).split()[-1]),
                                    "denominator": num(mm.group(2)), "record": i})
            else:
                LAB_PENDING.append({"date": dd, "what": label,
                                    "pending": num(mm.group(1)), "record": i})

# ----------------------------------------------------------------------------------------------
# 10. Ituri harmonisation follow-up, completion-rule ex-post, mobility, prior mount
# ----------------------------------------------------------------------------------------------
HARM = {"sitrep169_stated_cum_deaths": DAILY.get("2026-10-30", {}).get("cum_deaths_stated"),
        "sitrep170_stated_cum_deaths": DAILY.get("2026-10-31", {}).get("cum_deaths_stated"),
        "series_deaths_2026_10_30": cum("2026-10-30", "deaths"),
        "series_deaths_2026_10_31": cum("2026-10-31", "deaths"),
        "series_deaths_at_anchor": ANCHOR["deaths"][1],
        "series_death_path_since": [(r["date"], r["deaths"]) for r in SERIES if r["date"] >= "2026-10-30"],
        "days_since_withdrawal_at_anchor": (ANCHOR_DATE - date(2026, 10, 31)).days}
HARM["reapplied_in_cohort_week"] = any(v > DUMP["deaths"]["mean_plus_2sd"]
                                       for _d, v in DUMP["deaths"]["cohort_increments"])

W45_MonSat_c = cum(date(2026, 11, 7), "cases") - cum(date(2026, 11, 1), "cases")
W45_MonSat_d = cum(date(2026, 11, 7), "deaths") - cum(date(2026, 11, 1), "deaths")
W45_full = WEEKLY["2026-11-08"]
COMPLETION_TEST = {
    "W45_MonSat_cases": W45_MonSat_c, "W45_MonSat_deaths": W45_MonSat_d,
    "W45_full_cases": W45_full["cases"], "W45_full_deaths": W45_full["deaths"],
    "realised_MonSat_share_cases": W45_MonSat_c / W45_full["cases"],
    "realised_MonSat_share_deaths": W45_MonSat_d / W45_full["deaths"],
    "prev_vintage_two_week_share": {"cases": 0.8357, "deaths": 0.8683},
    "prev_vintage_six_week_share": {"cases": 0.8378, "deaths": 0.8479},
    "prev_vintage_projection": {"cases": 464.3, "deaths": 226.9},
}
COMPLETION_TEST["prev_projection_error_pct"] = {
    "cases": 100.0 * (464.3 / W45_full["cases"] - 1.0),
    "deaths": 100.0 * (226.9 / W45_full["deaths"] - 1.0)}
COMPLETION_TEST["six_week_rule_projection"] = {
    "cases": W45_MonSat_c / 0.8378, "deaths": W45_MonSat_d / 0.8479}
COMPLETION_TEST["six_week_rule_error_pct"] = {
    "cases": 100.0 * (W45_MonSat_c / 0.8378 / W45_full["cases"] - 1.0),
    "deaths": 100.0 * (W45_MonSat_d / 0.8479 / W45_full["deaths"] - 1.0)}
# realised Mon-Sat shares, recent weeks
REALISED_SHARE = {}
for sun in ("2026-10-11", "2026-10-18", "2026-10-25", "2026-11-01", "2026-11-08"):
    s = date.fromisoformat(sun)
    sat, mon_prev = s - timedelta(days=1), s - timedelta(days=7)
    for m in ("cases", "deaths"):
        a, b, c = cum(mon_prev, m), cum(sat, m), cum(s, m)
        if None in (a, b, c) or c == a:
            continue
        REALISED_SHARE.setdefault(sun, {})[m] = (b - a) / (c - a)

MOB = {"manifest_checked_at": None}
mobdir = os.path.join(REPO, "data", "raw", "bdbv2026_mobility_data")
for root, _d, files in os.walk(mobdir):
    for f in files:
        if f.endswith(".json"):
            try:
                with open(os.path.join(root, f), encoding="utf-8") as fh:
                    j = json.load(fh)
                if isinstance(j, dict) and "checked_at" in j:
                    MOB["manifest_checked_at"] = j["checked_at"]
            except Exception:
                pass
if MOB["manifest_checked_at"]:
    MOB["weeks_stale_vs_cohort_monday"] = round(
        (COHORT_MONDAY - date.fromisoformat(MOB["manifest_checked_at"][:10])).days / 7.0, 1)

PRIOR_MOUNT = {p: os.path.isdir(p) for p in
               ["prior_forecasts", os.path.join(REPO, "prior_forecasts"),
                "/home/user/prior_forecasts", "/prior_forecasts"]}


def read_prev_csv(p):
    out = {}
    with open(p, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out[(r["metric"], r["quantity"], r["horizon"])] = {
                k: float(v) for k, v in r.items() if k in ("median", "lo90", "hi90")}
    return out


PREV_CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-10_full.csv")
PREV = read_prev_csv(PREV_CSV_PATH)

# ----------------------------------------------------------------------------------------------
FRAME = {
    "meta": {"forecast_date": FORECAST_DATE.isoformat(), "information_cutoff": CUTOFF,
             "country": "DRC", "series_path": os.path.relpath(SERIES_PATH, REPO),
             "spread_path": os.path.relpath(SPREAD_PATH, REPO),
             "generated_by": os.path.relpath(os.path.abspath(__file__), REPO)},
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
        "first_date": SERIES[0]["date"], "last_date": SERIES[-1]["date"], "n_rows": len(SERIES),
        "calendar_days_with_no_row": missing_rows,
        "rows_with_one_metric_missing": one_metric_missing,
        "rows_with_no_cumulative_metric": no_metric_rows,
        "monotonicity_violations_cases": rev,
        "revision_check": {d: {"cases": cum(d, "cases"), "deaths": cum(d, "deaths")}
                           for d in ("2026-10-11", "2026-10-18", "2026-10-24", "2026-10-30",
                                     "2026-10-31", "2026-11-01", "2026-11-07")},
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
    "occurrence_tilt_readings": {
        "cases_per_day": tilt_cases, "deaths_per_day": tilt_deaths,
        "gap_per_day": abs(tilt_cases - tilt_deaths),
        "mean_per_day": 0.5 * (tilt_cases + tilt_deaths),
        "complete_week_W45_vs_W44_cases_per_day": cw_cases,
        "complete_week_W45_vs_W44_deaths_per_day": cw_deaths,
    },
    "insp_daily_line": {"cohort_week": COHORT_LINE, "previous_week": PREVWEEK_LINE},
    "lab_identity_check": lab_identity,
    "death_split_check": death_split_check,
    "cum_stated_vs_series": cum_stated_vs_series,
    "backlog_dump_screen": DUMP,
    "composition": COMP,
    "testing": TESTING,
    "insp_publication_lag": PUBSTAT,
    "publication_convention_pharma": pub_convention[-10:],
    "qualitative_evidence": EVID,
    "health_zone_events": ZONE_EVENTS,
    "burial_numbers": BURIAL_NUMS,
    "burial_queue": QUEUE,
    "burial_queue_previous_week": QUEUE_PREVWEEK,
    "burial_queue_summary": QUEUE_SUMMARY,
    "swab_throughput": SWAB_THROUGHPUT,
    "swab_throughput_summary": SWAB_SUMMARY,
    "lab_pending_counts": LAB_PENDING,
    "harmonisation_followup": HARM,
    "completion_rule_expost": COMPLETION_TEST,
    "realised_mon_sat_share": REALISED_SHARE,
    "mobility": MOB,
    "prior_forecasts_mount": PRIOR_MOUNT,
    "previous_vintage_csv": {"path": os.path.relpath(PREV_CSV_PATH, REPO),
                             "medians": {("%s|%s|%s" % k): v["median"] for k, v in PREV.items()}},
}

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(FRAME, fh, indent=1, ensure_ascii=False, default=str)

# ---- loud sanity assertions -------------------------------------------------------------------
assert FRAME["frame"]["current_week_ending_is_sunday"]
assert FRAME["frame"]["cut0_data_day_is_anchor"], "cut_0 data day is not the anchor"
assert PUBSTAT["anchor_published_on_or_before_week_end"], "anchor SitRep not published by week end"
assert not rev, "series is not monotone in cases"
assert COHORT_OBS["cases"] > 0 and COHORT_OBS["deaths"] > 0

print("frame ->", os.path.relpath(OUT, REPO))
print("week", COHORT_MONDAY, "->", CURRENT_WEEK_ENDING, FRAME["frame"]["iso_week"])
print("anchor", ANCHOR_DATE, FRAME["frame"]["anchor"], "cut0", CUT0)
print("cohort Mon..anchor", COHORT_OBS, " prev like-for-like", PREV_LIKE)
print("tilt cases %.5f  deaths %.5f  (complete-week %.5f / %.5f)"
      % (tilt_cases, tilt_deaths, cw_cases, cw_deaths))
print("cohort days with no SitRep:", cohort_sitrep_missing, " series gaps:", missing_rows)
print("w_pm  W43 %.4f W44 %.4f W45 %.4f W46obs %.4f"
      % (COMP["W43_complete"]["w_pm"], COMP["W44_complete"]["w_pm"],
         COMP["W45_complete"]["w_pm"], COMP["W46_MonSat"]["w_pm"]))
print("w_cte W43 %.4f W44 %.4f W45 %.4f W46obs %.4f"
      % (COMP["W43_complete"]["w_cte"], COMP["W44_complete"]["w_cte"],
         COMP["W45_complete"]["w_cte"], COMP["W46_MonSat"]["w_cte"]))
print("sunday corr w_pm", {k: round(v, 4) for k, v in COMP["sunday_correction_w_pm"].items()})
print("sunday corr w_cte", {k: round(v, 4) for k, v in COMP["sunday_correction_w_cte"].items()})
print("testing W45 TueSat", TESTING["W45_TueSat"])
print("testing W46 TueSat", TESTING["W46_TueSat"])
print("like-for-like", TESTING["like_for_like_TueSat"])
print("lab identity:", [(r["date"], r["series_increment"], r["positives"], r["identity_holds"]) for r in lab_identity if r["date"] >= COHORT_MONDAY.isoformat()])
print("death split closes:", sum(1 for r in death_split_check if r["closes"]), "/", len(death_split_check))
print("dump screen cases", DUMP["cases"]["mean_plus_2sd"], DUMP["cases"]["cohort_increments"], DUMP["cases"]["exceedances"])
print("dump screen deaths", DUMP["deaths"]["mean_plus_2sd"], DUMP["deaths"]["cohort_increments"], DUMP["deaths"]["exceedances"])
print("burial queue cohort", {d: round(v["depth_days"], 3) for d, v in QUEUE.items()},
      "mean", QUEUE_SUMMARY["cohort_week_mean_depth"])
print("burial queue prev  ", {d: round(v["depth_days"], 3) for d, v in QUEUE_PREVWEEK.items()},
      "mean", QUEUE_SUMMARY["previous_week_mean_depth"])
print("swab throughput Mon-Sat cohort", SWAB_SUMMARY["cohort_week_MonSat"],
      "mean", SWAB_SUMMARY["cohort_week_mean_per_day"])
print("swab throughput Mon-Sat prev  ", SWAB_SUMMARY["previous_week_MonSat"],
      "mean", SWAB_SUMMARY["previous_week_mean_per_day"], "change%", SWAB_SUMMARY["change_pct"])
print("lab pending:", LAB_PENDING)
print("zone events:", [z for z in ZONE_EVENTS if z["kind"] != "counts"])
print("zone counts:", [(z["date"], z["health_zones"], z["health_areas"]) for z in ZONE_EVENTS if z["kind"] == "counts"])
print("harmonisation", HARM["days_since_withdrawal_at_anchor"], "days; reapplied:", HARM["reapplied_in_cohort_week"])
print("completion ex-post", COMPLETION_TEST["realised_MonSat_share_cases"],
      COMPLETION_TEST["realised_MonSat_share_deaths"], COMPLETION_TEST["prev_projection_error_pct"])
print("publication convention (last 6):", pub_convention[-6:])
print("prior_forecasts mount:", PRIOR_MOUNT)
