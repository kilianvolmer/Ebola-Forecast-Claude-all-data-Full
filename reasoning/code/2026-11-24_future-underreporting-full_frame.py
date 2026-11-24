#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Frame builder for the 2026-11-24 reporting-delay / backfill nowcast (DRC, BDBV 2026).

Reads ONLY in-repo files and writes
reasoning/code/2026-11-24_future-underreporting-full_frame.json, which holds every observed
current-outbreak number quoted in the reasoning note and consumed by the model.  Nothing here is
typed in by hand: each figure is parsed out of a repository file and the script fails loudly if an
expected anchor sentence or value cannot be located.

Cohort = ISO week 2026-W47 (Mon 2026-11-16 - Sun 2026-11-22).  The repository series ends on
Friday 2026-11-20, so this vintage has a 4-day anchor-to-forecast_date gap; section 8 of the
output measures the publication convention and section 11 measures, ex post, whether last
vintage's identical-looking corpus shortfall was an INGESTION lag or a PUBLICATION pause.

Safety boundary: only population-level surveillance and reporting-delay statistics are read.  No
laboratory, diagnostic, clinical or other operational-protocol content is extracted or stored.

Run:  /usr/bin/python3 -I reasoning/code/2026-11-24_future-underreporting-full_frame.py
"""
import csv
import json
import math
import os
import re
from datetime import date, timedelta

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
STEM = "2026-11-24_future-underreporting-full"
OUT = os.path.join(REPO, "reasoning", "code", STEM + "_frame.json")

FORECAST_DATE = date(2026, 11, 24)
CUTOFF = "2026-11-24T00:00:00Z"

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


def load_list(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as fh:
        return json.load(fh)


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

ANCHOR_OFFSET = (ANCHOR_DATE - COHORT_MONDAY).days          # day index of the anchor in the week
# Publication-convention cut: the latest data day whose SitRep is published (lag 1) on or before
# current_week_ending, i.e. the Saturday = day 5.  Measured in section 8 and tested in section 11.
PUB_LAG_CONVENTION = 1
CUT0_PUBLICATION = (CURRENT_WEEK_ENDING - timedelta(days=PUB_LAG_CONVENTION) - COHORT_MONDAY).days
CUT0 = CUT0_PUBLICATION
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
        "cut_data_day_published": (COHORT_MONDAY + timedelta(days=CUT0 + 7 * k + PUB_LAG_CONVENTION)).isoformat(),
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
# complete-week comparison, W46 vs W45 (both now complete in the series)
cw_cases = math.log(WEEKLY["2026-11-15"]["cases"] / WEEKLY["2026-11-08"]["cases"]) / 7.0
cw_deaths = math.log(WEEKLY["2026-11-15"]["deaths"] / WEEKLY["2026-11-08"]["deaths"]) / 7.0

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

        # death split - several published wordings, oldest first
        for pat in (
            r"\((\w+|[\d\s]+)\s+community deaths confirmed by post-mortem swab and\s+(\w+|[\d\s]+)\s+deaths in treatment centres\)",
            r"-\s*([\w\d]+)\s+community deaths (?:confirmed by post-mortem swab )?and\s+([\w\d]+)\s+deaths in treatment centres\s*-",
            r"\((\w+|\d+)\s+community deaths and\s+(\w+|\d+)\s+deaths in treatment centres\)",
            r"\((\w+|\d+)\s+community deaths and\s+(\w+|\d+)\s+in treatment centres\)",
        ):
            mm = re.search(pat, seg)
            if mm:
                rec["community_pm_deaths"] = wnum(mm.group(1))
                rec["cte_deaths"] = wnum(mm.group(2))
                break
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
        head = re.split(r"Cumulative national totals|cumulative national totals of", seg)[0]
        for pat in (r"for\s+([\d\s,]+)\s+confirmed deaths on the day",
                    r"together with\s+([\d\s,]+)\s+confirmed deaths",
                    r"and\s+([\d\s,]+)\s+confirmed deaths nationally",
                    r"and\s+([\d\s,]+)\s+confirmed deaths\s+[-—]",
                    r"and\s+([\d\s,]+)\s+confirmed deaths \("):
            mm = re.search(pat, head)
            if mm:
                rec["day_deaths_stated"] = num(mm.group(1))
                break

        # testing, where the narrative carries it
        mm = re.search(r"Of\s+([\d\s,]+)\s+samples analysed", seg)
        if mm:
            rec["samples"] = num(mm.group(1))
        else:
            mm = re.search(r"([\d\s,]+)\s+of\s+([\d\s,]+)\s+samples analysed were positive", seg)
            if mm:
                rec["positives_stated"] = num(mm.group(1))
                rec["samples"] = num(mm.group(2))
        mm = re.search(r"of\s+([\d\s,]+)\s+samples analysed,\s+([\d\s,]+)\s+\(([\d.]+)%\) were po", seg)
        if mm:
            rec["samples"] = num(mm.group(1))
            rec["positives_stated"] = num(mm.group(2))
            rec["positivity_stated"] = float(mm.group(3))
        mm = re.search(r"([\d\s,]+)\s*\(([\d.]+)%\) were positive", seg)
        if mm and "positives_stated" not in rec:
            rec["positives_stated"] = num(mm.group(1))
            rec["positivity_stated"] = float(mm.group(2))

        mm = re.search(r"Cumulative national totals reach\s+([\d\s,]+)\s+confirmed cases and\s+([\d\s,]+)\s+confirmed deaths", seg)
        if not mm:
            mm = re.search(r"cumulative national totals of\s+([\d\s,]+)\s+confirmed cases and\s+([\d\s,]+)\s+confirmed deaths", seg)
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

for dstr in cohort_sitrep_days:
    r = DAILY[dstr]
    for key in ("new_cases", "community_pm_deaths", "cte_deaths", "day_deaths_stated"):
        if key not in r:
            fail("cohort daily line %s is missing %s" % (dstr, key))

# ----------------------------------------------------------------------------------------------
# 5. Testing throughput (context / npi summaries carry the cohort-week line)
# ----------------------------------------------------------------------------------------------
CTX = load_list("data/context-summaries/context_summary.json")
NPI = load_list("data/npi-summaries/npi_summary.json")

TEST_PATS = [
    (re.compile(r"([\d\s]{1,7}?)\s+of\s+(?:the\s+)?([\d\s]{1,7}?)\s+samples(?:\s+were)?\s+analysed[^.;]{0,120}?positive\s+on\s+(\d{1,2}\s+November\s+2026)"), ("pos", "samp", "date")),
    (re.compile(r"([\d\s]{1,7}?)\s+of\s+([\d\s]{1,7}?)\s+samples\s+were\s+positive\s+on\s+(\d{1,2}\s+November\s+2026)"), ("pos", "samp", "date")),
    (re.compile(r"on\s+(\d{1,2}\s+November\s+2026),?\s+([\d\s]{1,7}?)\s+new samples were analysed[^.;]{0,80}?([\d\s]{1,7}?)\s+of them positive"), ("date", "samp", "pos")),
    (re.compile(r"on\s+(\d{1,2}\s+November\s+2026),?\s+([\d\s]{1,7}?)\s+new samples were analysed[^.;]{0,120}?of which\s+([\d\s]{1,7}?)\s*\([\d.]+%\)\s+were positive"), ("date", "samp", "pos")),
    (re.compile(r"on\s+(\d{1,2}\s+November\s+2026),?\s+([\d\s]{1,7}?)\s+new samples were analysed[^.;]{0,120}?with\s+([\d\s]{1,7}?)\s+positive"), ("date", "samp", "pos")),
    (re.compile(r"on\s+(\d{1,2}\s+November\s+2026),?\s+([\d\s]{1,7}?)\s+samples were analysed[^.;]{0,120}?([\d\s]{1,7}?)\s+of them testing positive"), ("date", "samp", "pos")),
    (re.compile(r"on\s+(\d{1,2}\s+November\s+2026),?\s+([\d\s]{1,7}?)\s+new samples were analysed[^.;]{0,160}?,\s+([\d\s]{1,7}?)\s+of them\s+\([\d.]+%\)\s+testing positive"), ("date", "samp", "pos")),
    (re.compile(r"INSP reports\s+([\d\s]{1,7}?)\s+of the\s+([\d\s]{1,7}?)\s+samples analysed[^.;]{0,120}?positive nationally"), ("pos", "samp", None)),
]
LEADIN = re.compile(r"on\s+(\d{1,2}\s+November\s+2026)\s*:\s*([\d\s]{1,7}?)\s+of\s+(?:the\s+)?([\d\s]{1,7}?)\s+samples\s+analysed[^.;]{0,120}?were positive")
LEADIN2 = re.compile(r"on\s+(\d{1,2}\s+November\s+2026)\s*:\s*INSP reports\s+([\d\s]{1,7}?)\s+of the\s+([\d\s]{1,7}?)\s+samples analysed[^.;]{0,160}?positive nationally")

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
                if order[2] is None:
                    continue
                for mm in pat.finditer(s):
                    g = dict(zip(order, mm.groups()))
                    dd = dparse(g["date"]).isoformat()
                    _settest(dd, num(g["samp"]), num(g["pos"]), "%s[%d]" % (label, i))
            for mm in LEADIN.finditer(s):
                dd = dparse(mm.group(1)).isoformat()
                _settest(dd, num(mm.group(3)), num(mm.group(2)), "%s[%d]" % (label, i))
            for mm in LEADIN2.finditer(s):
                dd = dparse(mm.group(1)).isoformat()
                _settest(dd, num(mm.group(3)), num(mm.group(2)), "%s[%d]" % (label, i))

# merge the narrative-carried testing days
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


W44, W45, W46 = wk(date(2026, 11, 1)), wk(date(2026, 11, 8)), wk(date(2026, 11, 15))
W47 = wk(CURRENT_WEEK_ENDING)
# like-for-like windows: cohort Monday -> anchor, and the same weekday span one week earlier
COHORT_MONFRI = [d for d in W47 if d <= ANCHOR_DATE.isoformat()]
PREV_MONFRI = [(date.fromisoformat(d) - timedelta(days=7)).isoformat() for d in COHORT_MONFRI]

TESTING = {
    "per_day": {d: TESTING_DAYS[d] for d in sorted(TESTING_DAYS) if d >= "2026-11-01"},
    "W46_MonFri": testing(PREV_MONFRI),
    "W47_MonFri": testing(COHORT_MONFRI),
    "W46_full": testing(W46),
}
if TESTING["W46_MonFri"]["samples_per_day"] and TESTING["W47_MonFri"]["samples_per_day"]:
    TESTING["like_for_like_MonFri"] = {
        "samples_per_day_change_pct": 100.0 * (TESTING["W47_MonFri"]["samples_per_day"] /
                                               TESTING["W46_MonFri"]["samples_per_day"] - 1.0),
        "positivity_change_pts": 100.0 * (TESTING["W47_MonFri"]["pooled_positivity"] -
                                          TESTING["W46_MonFri"]["pooled_positivity"]),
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
    inc, span = series_increment(dstr, "deaths")
    death_split_check.append({
        "date": dstr, "community_pm": c, "cte": t, "stated_day_total": s,
        "series_increment": inc, "span_days": span,
        "closes": (c is not None and t is not None and s is not None and c + t == s),
        "matches_series": (s is not None and inc is not None and span == 1 and s == inc),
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


def monfri(week_days):
    """Mon..Fri of a week given as a 7-element Monday-first list."""
    return [d for d in week_days if d in DAILY][:5]


COMP = {
    "W44_complete": composition([d for d in W44 if d in DAILY]),
    "W45_complete": composition([d for d in W45 if d in DAILY]),
    "W46_complete": composition([d for d in W46 if d in DAILY]),
    "W45_MonFri": composition(monfri(W45)),
    "W46_MonFri": composition(monfri(W46)),
    "W47_MonFri": composition([d for d in W47 if d in DAILY and d <= ANCHOR_DATE.isoformat()]),
}
# partial-week (Mon-Fri) -> complete-week correction, measured on the two most recent complete weeks
COMP["monfri_correction_w_cte"] = {
    "W45": COMP["W45_complete"]["w_cte"] - COMP["W45_MonFri"]["w_cte"],
    "W46": COMP["W46_complete"]["w_cte"] - COMP["W46_MonFri"]["w_cte"],
}
COMP["monfri_correction_w_pm"] = {
    "W45": COMP["W45_complete"]["w_pm"] - COMP["W45_MonFri"]["w_pm"],
    "W46": COMP["W46_complete"]["w_pm"] - COMP["W46_MonFri"]["w_pm"],
}
COMP["monfri_correction_mean"] = {
    "w_cte": sum(COMP["monfri_correction_w_cte"].values()) / 2.0,
    "w_pm": sum(COMP["monfri_correction_w_pm"].values()) / 2.0,
}
COMP["corrected_cohort"] = {
    "w_cte": COMP["W47_MonFri"]["w_cte"] + COMP["monfri_correction_mean"]["w_cte"],
    "w_pm": COMP["W47_MonFri"]["w_pm"] + COMP["monfri_correction_mean"]["w_pm"],
}
COMP["pooled_W46complete_plus_W47obs"] = {
    "w_pm": (COMP["W46_complete"]["pm"] + COMP["W47_MonFri"]["pm"]) /
            (COMP["W46_complete"]["cases"] + COMP["W47_MonFri"]["cases"]),
    "w_cte": (COMP["W46_complete"]["cte"] + COMP["W47_MonFri"]["cte"]) /
             (COMP["W46_complete"]["deaths"] + COMP["W47_MonFri"]["deaths"]),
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
seen_dd = set()
PUB = [p for p in PUB if not (p["data_day"] in seen_dd or seen_dd.add(p["data_day"]))]
lags = [p["lag_days"] for p in PUB]
PUBSTAT = {
    "n": len(PUB), "lag_1_count": sum(1 for l in lags if l == 1),
    "exceptions": [p for p in PUB if p["lag_days"] != 1],
    "latest_data_day_with_report": PUB[-1]["data_day"],
    "latest_report_published": PUB[-1]["published"],
    "anchor_published": next((p["published"] for p in PUB if p["data_day"] == ANCHOR_DATE.isoformat()), None),
    "cohort_data_days_with_report": [p["data_day"] for p in PUB if p["data_day"] in cohort_days],
    "cohort_data_days_without_report": [d for d in cohort_days
                                        if d not in [p["data_day"] for p in PUB]],
}
PUBSTAT["anchor_published_on_or_before_week_end"] = (
    PUBSTAT["anchor_published"] is not None and
    PUBSTAT["anchor_published"] <= CURRENT_WEEK_ENDING.isoformat())
PUBSTAT["corpus_shortfall_data_days"] = [
    (FORECAST_DATE - timedelta(days=i)).isoformat() for i in range(1, 5)
    if (FORECAST_DATE - timedelta(days=i)).isoformat() > ANCHOR_DATE.isoformat()]
PUBSTAT["cut0_publication_data_day"] = (COHORT_MONDAY + timedelta(days=CUT0)).isoformat()
PUBSTAT["cut0_data_day_is_anchor"] = (COHORT_MONDAY + timedelta(days=CUT0)) == ANCHOR_DATE
PUBSTAT["cut0_data_day_observed"] = PUBSTAT["cut0_publication_data_day"] in BYDATE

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
PREVWEEK_DAY_PHRASES = ["%d November 2026" % (COHORT_MONDAY - timedelta(days=7 - i)).day
                        for i in range(7)]
ALL_DAY_PHRASES = COHORT_DAY_PHRASES + PREVWEEK_DAY_PHRASES


def harvest(records, field, must_have, label, phrases=None, cap=40):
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
                hits.append({"record": i, "location": e.get("location"), "sentence": s.strip()[:900]})
    return {"label": label, "n": len(hits), "hits": hits[:cap]}


EVID = {
    "contact_followup": harvest(CTX, "context_description",
                                lambda s: "follow-up rate" in s or "contacts under follow-up" in s,
                                "national contact follow-up"),
    "alert_table_coverage": harvest(CTX, "context_description",
                                    lambda s: "alert table" in s or "alert indicators" in s
                                              or "transmitted no alert data" in s,
                                    "alert-table provincial coverage"),
    "investigation": harvest(CTX, "context_description",
                             lambda s: "investigated suspect" in s or "uninvestigated" in s
                                       or "not investigated" in s,
                             "investigation / isolation cascade"),
    "lab_pending": harvest(CTX, "context_description",
                           lambda s: "pending" in s or "unanalysed" in s or "being processed" in s
                                     or "non-operational" in s or "in process" in s
                                     or "under analysis" in s or "awaiting processing" in s,
                           "samples pending / laboratory down"),
    "transmission_outages": harvest(CTX, "context_description",
                                    lambda s: "transmitted no" in s or "transmitted nothing" in s or
                                              "not available" in s or "unavailable" in s or
                                              "not applicable" in s,
                                    "provinces not transmitting"),
    "security": harvest(CTX, "context_description",
                        lambda s: "insecurity" in s or "attack" in s or "suspend" in s or
                                  "strike" in s or "militia" in s or "burned" in s or
                                  "clash" in s,
                        "security / strikes / suspensions"),
    "burials": harvest(NPI, "npi_description",
                       lambda s: "burial" in s.lower() or "swab" in s.lower(),
                       "safe and dignified burials / bodies swabbed",
                       phrases=ALL_DAY_PHRASES, cap=80),
    "new_zone": harvest(CTX, "context_description",
                        lambda s: "health zone" in s and ("new" in s or "first confirmed case" in s),
                        "new / reactivated health zones"),
    "late_detection": harvest(CTX, "context_description",
                              lambda s: "post-mortem positivity" in s or "advanced phase" in s
                                        or "detected too late" in s or "at or after death" in s,
                              "detection at or after death"),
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
        if "No new health zone was affected" in _sent:
            ZONE_EVENTS.append({"date": _dd, "kind": "no_new_zone"})
    _zm = re.search(r"(\d+) of 178 affected health zones", _seg)
    _am = re.search(r"(\d+) of 3,?104 health areas", _seg)
    if _zm or _am:
        ZONE_EVENTS.append({"date": _dd, "kind": "counts",
                            "health_zones": int(_zm.group(1)) if _zm else None,
                            "health_areas": int(_am.group(1).replace(",", "")) if _am else None})

# ---- burial numbers, for a Little's-law queue depth --------------------------------------------
# (regex, kind).  kind "swabbed" is a count of swabs actually taken; kind "taken_care" is a count
# of bodies handled, from which the explicitly-not-swabbed-but-secured ones must be deducted.
# Order matters: the "X of Y bodies ... swabbed" forms must be tried before the bare "Y bodies
# ... swabbed" forms, or the DENOMINATOR would be read as the swab count.
SWAB_PATS = [
    (r"([\w\d]+)\s+of\s+(?:the\s+)?([\w\d]+)\s+bodies (?:were|being) swabbed", "swabbed"),
    (r"and\s+([\w\d]+)\s+swabbed", "swabbed"),
    (r"including\s+([\w\d]+)\s+bodies swabbed", "swabbed"),
    (r"swabbing of\s+([\w\d]+)\s+bodies", "swabbed"),
    (r"([\w\d]+)\s+bodies (?:were |being )?swabbed", "swabbed"),
    (r"([\w\d]+)\s+swabs (?:being |were )?carried out", "swabbed"),
    (r"([\w\d]+)\s+swabs were", "swabbed"),
    (r"([\w\d]+)\s+bodies (?:were |being )?taken care of", "taken_care"),
]
POSTP_PATS = [
    r"([\w\d]+)\s+safe and dignified burials were postponed to the following day",
    r"([\w\d]+)\s+postponements",
    r"([\w\d]+)\s+alerts? (?:being |were )?postponed",
    r"([\w\d]+)\s+burials? (?:being |were )?postponed",
    r"including\s+([\w\d]+)\s+postponed",
]
NOSWAB_PAT = re.compile(r"([\w\s]{1,12}?)\s+bodies not being swabbed")
SECURED_PAT = re.compile(r"([\w\s]{1,12}?)\s+(?:bodies|further bodies)\s+(?:remaining unsecured|being neither secured nor swabbed|not being swabbed but secured|were secured|being secured)")

# A single harvested sentence can carry TWO data days ("... on 17 November ... and that on
# 18 November ..."), and an INSP report for day D is sometimes published inside a sentence that
# opens with day D-1.  Split every sentence on an explicit second date marker and read each
# segment against its own date, so no day's numbers are attributed to another day.
DAY_SPLIT = re.compile(r"(?:,?\s+and\s+that\s+on\s+|;\s*on\s+|,\s+and\s+on\s+)(?=\d{1,2}\s+November\s+2026)")
DATE_IN_SEG = re.compile(r"(\d{1,2} November 2026)")
PROV_IN_SEG = re.compile(r"\bin\s+(Ituri|North Kivu|Nord-Kivu|Haut-Uele|Tshopo|Bas-Uele|Sud-Ubangi|Nord-Ubangi|South Kivu)\b")

# Only sentences that INSP itself reports day-by-day are used for the queue and throughput
# measurement; Africa CDC and WHO recaps restate several days at once and would double count.
BURIAL_NUMS = []
for h in EVID["burials"]["hits"]:
    s0 = h["sentence"]
    if not s0.startswith("INSP reported that"):
        continue
    head_prov = PROV_IN_SEG.search(s0)
    for seg in DAY_SPLIT.split(s0):
        dm = DATE_IN_SEG.search(seg)
        if not dm:
            continue
        dd = dparse(dm.group(1)).isoformat()
        if not ((COHORT_MONDAY - timedelta(days=7)).isoformat() <= dd <= ANCHOR_DATE.isoformat()):
            continue
        pm_ = PROV_IN_SEG.search(seg) or head_prov
        if not pm_:
            continue
        prov = {"Nord-Kivu": "North Kivu"}.get(pm_.group(1), pm_.group(1))
        rec = {"date": dd, "province": prov, "record": h["record"]}
        kind = None
        for p, k in SWAB_PATS:
            mm = re.search(p, seg)
            if mm:
                rec["swabbed"] = wnum(mm.group(1).split()[-1])
                rec["swab_pattern_kind"] = kind = k
                break
        mm = NOSWAB_PAT.search(seg)
        if mm and rec.get("swabbed") is not None:
            rec["not_swabbed_secured"] = wnum(mm.group(1).split()[-1])
            if kind == "taken_care":          # the base figure is a TOTAL handled, so deduct
                rec["swabbed"] = rec["swabbed"] - rec["not_swabbed_secured"]
        for p in POSTP_PATS:
            mm = re.search(p, seg)
            if mm:
                rec["postponed"] = wnum(mm.group(1).split()[-1])
                break
        if "no body was swabbed" in seg or "no body swabbed" in seg or "swabbed no body" in seg:
            rec["swabbed"] = 0
        if len(rec) > 3:
            rec["segment"] = seg.strip()[:300]
            BURIAL_NUMS.append(rec)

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
QUEUE_PREVWEEK = {d: v for d, v in QUEUE_ALL.items()
                  if (COHORT_MONDAY - timedelta(days=7)).isoformat() <= d
                  <= (ANCHOR_DATE - timedelta(days=7)).isoformat()}


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return (sum(xs) / len(xs)) if xs else None


QUEUE_SUMMARY = {
    "cohort_week_depths": {d: v["depth_days"] for d, v in QUEUE.items()},
    "previous_week_depths": {d: v["depth_days"] for d, v in QUEUE_PREVWEEK.items()},
    "cohort_week_mean_depth": _mean([v["depth_days"] for v in QUEUE.values()]),
    "previous_week_mean_depth": _mean([v["depth_days"] for v in QUEUE_PREVWEEK.values()]),
    # ratio-of-sums ("pooled Little's law"), robust to a single day of collapsed swabbing
    "cohort_week_pooled_depth": (sum(v["postponed"] for v in QUEUE.values()) /
                                 sum(v["swabbed"] for v in QUEUE.values())
                                 if sum(v["swabbed"] for v in QUEUE.values()) else None),
    "previous_week_pooled_depth": (sum(v["postponed"] for v in QUEUE_PREVWEEK.values()) /
                                   sum(v["swabbed"] for v in QUEUE_PREVWEEK.values())
                                   if sum(v["swabbed"] for v in QUEUE_PREVWEEK.values()) else None),
}

# Throughput is measured on the SAME two provinces as the queue (Ituri + North Kivu), which are
# the only ones that publish a swab count on essentially every day and which carry the great
# majority of the burden; the rule is identical on both weeks, so the comparison is like-for-like.
SWAB_THROUGHPUT = {}
SWAB_THROUGHPUT_ALL = {}
for r in BURIAL_NUMS:
    if r.get("swabbed") is None:
        continue
    prov = r["province"]
    slot_all = SWAB_THROUGHPUT_ALL.setdefault(r["date"], {"total": 0, "by_province": {}})
    if prov not in slot_all["by_province"]:
        slot_all["by_province"][prov] = r["swabbed"]
        slot_all["total"] += r["swabbed"]
    if prov not in QUEUE_PROVINCES:
        continue
    slot = SWAB_THROUGHPUT.setdefault(r["date"], {"total": 0, "by_province": {}})
    if prov in slot["by_province"]:
        continue
    slot["by_province"][prov] = r["swabbed"]
    slot["total"] += r["swabbed"]

_coh_days = set(d for d in COHORT_MONFRI)
_prev_days = set(PREV_MONFRI)
SWAB_SUMMARY = {
    "cohort_week_MonFri": {d: v["total"] for d, v in sorted(SWAB_THROUGHPUT.items()) if d in _coh_days},
    "previous_week_MonFri": {d: v["total"] for d, v in sorted(SWAB_THROUGHPUT.items()) if d in _prev_days},
}
SWAB_SUMMARY["cohort_week_mean_per_day"] = _mean(list(SWAB_SUMMARY["cohort_week_MonFri"].values()))
SWAB_SUMMARY["previous_week_mean_per_day"] = _mean(list(SWAB_SUMMARY["previous_week_MonFri"].values()))
SWAB_SUMMARY["change_pct"] = (100.0 * (SWAB_SUMMARY["cohort_week_mean_per_day"] /
                                       SWAB_SUMMARY["previous_week_mean_per_day"] - 1.0)
                              if SWAB_SUMMARY["previous_week_mean_per_day"] else None)
SWAB_SUMMARY["cohort_week_min_day"] = (min(SWAB_SUMMARY["cohort_week_MonFri"].values())
                                       if SWAB_SUMMARY["cohort_week_MonFri"] else None)
SWAB_SUMMARY["previous_week_min_day"] = (min(SWAB_SUMMARY["previous_week_MonFri"].values())
                                         if SWAB_SUMMARY["previous_week_MonFri"] else None)

# Explicit laboratory-pending counts published inside and just before the cohort week: the only
# DIRECT measurements of specimen-side right-truncation in the repository.
LAB_PENDING = []
_PEND_PATS = [
    (re.compile(r"blocks the analysis of\s+([\d\s]{1,6})\s+pending samples"), "Nord-Ubangi blocked"),
    (re.compile(r"([\d\s]{1,6})\s+samples of Nord-Ubangi remain pending"), "Nord-Ubangi pending"),
    (re.compile(r"([\w\s]{1,10}?)\s+of North Kivu's\s+([\d\s]{1,6})\s+samples of the day were still being processed"), "North Kivu in process"),
    (re.compile(r"([\w\s]{1,10}?)\s+of North Kivu's\s+([\d\s]{1,6})\s+samples received was still being analysed"), "North Kivu in process"),
    (re.compile(r"([\d\s]{1,6})\s+of Ituri's samples were still in process"), "Ituri in process"),
    (re.compile(r"tested\s+([\d\s]{1,6})\s+samples with none left in progress"), "Ituri none in progress"),
    (re.compile(r"([\d\s]{1,6})\s+of Bas-Uele's samples remain awaiting processing"), "Bas-Uele awaiting"),
    (re.compile(r"([\d\s]{1,6})\s+samples are still under analysis in Nord-Ubangi"), "Nord-Ubangi under analysis"),
    (re.compile(r"([\d\s]{1,6})\s+analyses remain in progress in Nord-Ubangi"), "Nord-Ubangi in progress"),
    (re.compile(r"([\d\s]{1,6})\s+samples were carried over"), "Nord-Ubangi carried over"),
]
_PEND_PHRASES = ["%d November 2026" % d for d in range(14, 23)]
for i, e in enumerate(CTX):
    for sent in SENT_SPLIT.split(e.get("context_description") or ""):
        if not any(ph in sent for ph in _PEND_PHRASES):
            continue
        for pat, label in _PEND_PATS:
            for mm in pat.finditer(sent):
                # date nearest before the match, else the sentence's first date
                pre = sent[:mm.start()]
                dms = re.findall(r"(?:on|for)\s+(\d{1,2} November 2026)", pre)
                if not dms:
                    dms = re.findall(r"(\d{1,2} November 2026)", sent)
                dd = dparse(dms[-1]).isoformat() if dms else None
                rec = {"date": dd, "what": label, "record": i}
                if label.endswith("in process") and mm.lastindex and mm.lastindex >= 2:
                    rec["pending"] = wnum(mm.group(1).split()[-1])
                    rec["denominator"] = num(mm.group(2))
                elif label == "Ituri none in progress":
                    rec["pending"] = 0
                    rec["denominator"] = num(mm.group(1))
                else:
                    rec["pending"] = num(mm.group(1))
                LAB_PENDING.append(rec)

# ----------------------------------------------------------------------------------------------
# 10. Ituri harmonisation follow-up, mobility, prior mount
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

# ----------------------------------------------------------------------------------------------
# 11. EX-POST tests of the 2026-11-17 vintage
# ----------------------------------------------------------------------------------------------
def read_prev_csv(p):
    out = {}
    with open(p, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out[(r["metric"], r["quantity"], r["horizon"])] = {
                k: float(v) for k, v in r.items() if k in ("median", "lo90", "hi90")}
    return out


PREV_CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-17_full.csv")
PREV = read_prev_csv(PREV_CSV_PATH)
PREV2_CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-10_full.csv")
PREV2 = read_prev_csv(PREV2_CSV_PATH)

# (a) Was last vintage's identical corpus shortfall an INGESTION lag or a PUBLICATION pause?
#     At the 2026-11-17 cutoff the corpus ended at data day 2026-11-14.  Data days 2026-11-15 and
#     2026-11-16 are now in the series, and report_history dates their publication.
_pub_by_dd = {p["data_day"]: p["published"] for p in PUB}
INGESTION_TEST = {
    "prev_vintage_forecast_date": "2026-11-17",
    "prev_vintage_anchor_date": "2026-11-14",
    "data_days_absent_from_prev_corpus": ["2026-11-15", "2026-11-16"],
    "now_in_series": {d: {"cases": cum(d, "cases"), "deaths": cum(d, "deaths")}
                      for d in ("2026-11-15", "2026-11-16")},
    "publication_dates_now_known": {d: _pub_by_dd.get(d) for d in ("2026-11-15", "2026-11-16")},
    "verdict": None,
}
INGESTION_TEST["verdict"] = (
    "ingestion lag, not publication pause"
    if (INGESTION_TEST["publication_dates_now_known"]["2026-11-15"] == "2026-11-16"
        and cum("2026-11-15", "cases") is not None)
    else "unresolved")

# (b) Realised completion of the W46 cohort: how much of the complete week was in the series at
#     each cut the 2026-11-17 vintage used.
_w46_mon = date(2026, 11, 9)
_w46_sun = date(2026, 11, 15)
_w46_base_c, _w46_base_d = cum(_w46_mon - timedelta(days=1), "cases"), cum(_w46_mon - timedelta(days=1), "deaths")
W46_COMPLETION = {}
for off, lbl in ((5, "cut0_Sat_2026-11-14"), (6, "Sun_2026-11-15"), (12, "cut1_Sat_2026-11-21")):
    dd = _w46_mon + timedelta(days=off)
    v = last_on_or_before(dd, "cases")
    vd = last_on_or_before(dd, "deaths")
    W46_COMPLETION[lbl] = {
        "data_day_used": v[0],
        "cases_since_week_start": v[1] - _w46_base_c,
        "deaths_since_week_start": vd[1] - _w46_base_d,
    }
W46_COMPLETION["complete_week_from_series"] = {"cases": WEEKLY["2026-11-15"]["cases"],
                                               "deaths": WEEKLY["2026-11-15"]["deaths"]}
W46_COMPLETION["realised_MonSat_share"] = {
    "cases": W46_COMPLETION["cut0_Sat_2026-11-14"]["cases_since_week_start"] / WEEKLY["2026-11-15"]["cases"],
    "deaths": W46_COMPLETION["cut0_Sat_2026-11-14"]["deaths_since_week_start"] / WEEKLY["2026-11-15"]["deaths"]}

# (c) WHO's independent week-46 total, parsed out of the narrative (cross-check on the series)
WHO_W46 = {}
mm = re.search(r"([\d\s,]+)\s+confirmed cases and\s+([\d\s,]+)\s+confirmed deaths were reported during "
               r"epidemiological week 46", NARR)
if mm:
    WHO_W46 = {"cases": num(mm.group(1)), "deaths": num(mm.group(2)),
               "series_week46": WEEKLY["2026-11-15"]}
    WHO_W46["agrees_with_series"] = (WHO_W46["cases"] == WEEKLY["2026-11-15"]["cases"] and
                                     WHO_W46["deaths"] == WEEKLY["2026-11-15"]["deaths"])
# WHO's community / treatment-facility death split for weeks 45 and 46
WHO_SPLIT = {}
for i, e in enumerate(CTX):
    for s in SENT_SPLIT.split(e.get("context_description") or ""):
        m2 = re.search(r"community deaths decreased from\s+(\d+)\s+in week 45 to\s+(\d+)\s+in week 46"
                       r"[^.;]*?deaths in treatment facilities rose from\s+(\d+)\s+to\s+(\d+)", s)
        if m2:
            WHO_SPLIT = {"w45_community": int(m2.group(1)), "w46_community": int(m2.group(2)),
                         "w45_facility": int(m2.group(3)), "w46_facility": int(m2.group(4)),
                         "record": i}
            WHO_SPLIT["w45_w_cte"] = WHO_SPLIT["w45_facility"] / (WHO_SPLIT["w45_facility"] + WHO_SPLIT["w45_community"])
            WHO_SPLIT["w46_w_cte"] = WHO_SPLIT["w46_facility"] / (WHO_SPLIT["w46_facility"] + WHO_SPLIT["w46_community"])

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
        "anchor_offset_days": ANCHOR_OFFSET,
        "anchor_weekday": ANCHOR_DATE.strftime("%A"),
        "cut0_offset_days": CUT0,
        "cut0_rule": "publication-based: latest data day whose SitRep is published (lag 1) on or "
                     "before current_week_ending",
        "cut0_data_day": (COHORT_MONDAY + timedelta(days=CUT0)).isoformat(),
        "cut0_data_day_is_anchor": (COHORT_MONDAY + timedelta(days=CUT0)) == ANCHOR_DATE,
        "cut0_anchor_literal_offset_days": ANCHOR_OFFSET,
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
                                     "2026-10-31", "2026-11-01", "2026-11-07", "2026-11-14")},
    },
    "right_truncation": {
        "cohort_report_days": cohort_days,
        "cohort_report_days_in_series": cohort_days_in_series,
        "cohort_report_days_missing": cohort_days_missing,
        "cohort_sitrep_days": cohort_sitrep_days,
        "cohort_sitrep_missing": cohort_sitrep_missing,
        "delay_available_at_cut0_days": [CUT0 - u + 0.5 for u in range(7)],
        "delay_available_at_anchor_literal_days": [ANCHOR_OFFSET - u + 0.5 for u in range(7)],
        "structural_floor_unreported_uniform_weights": {
            "cut0_%d" % CUT0: sum(1 for u in range(7) if CUT0 - u + 0.5 <= 0) / 7.0,
            "cut0_%d" % ANCHOR_OFFSET: sum(1 for u in range(7) if ANCHOR_OFFSET - u + 0.5 <= 0) / 7.0,
        },
    },
    "weekly_totals_from_series": WEEKLY,
    "cohort_week_observed": COHORT_OBS,
    "previous_week_like_for_like": PREV_LIKE,
    "occurrence_tilt_readings": {
        "window": "cohort Monday -> anchor (%s..%s) vs the same span one week earlier"
                  % (COHORT_MONDAY.isoformat(), ANCHOR_DATE.isoformat()),
        "cases_per_day": tilt_cases, "deaths_per_day": tilt_deaths,
        "gap_per_day": abs(tilt_cases - tilt_deaths),
        "mean_per_day": 0.5 * (tilt_cases + tilt_deaths),
        "complete_week_W46_vs_W45_cases_per_day": cw_cases,
        "complete_week_W46_vs_W45_deaths_per_day": cw_deaths,
        "complete_week_mean_per_day": 0.5 * (cw_cases + cw_deaths),
        "cohort_daily_new_cases": [(d, DAILY[d].get("new_cases")) for d in cohort_sitrep_days],
        "cohort_daily_deaths": [(d, DAILY[d].get("day_deaths_stated")) for d in cohort_sitrep_days],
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
    "swab_throughput_all_provinces_parsed": SWAB_THROUGHPUT_ALL,
    "swab_throughput_summary": SWAB_SUMMARY,
    "lab_pending_counts": LAB_PENDING,
    "harmonisation_followup": HARM,
    "mobility": MOB,
    "prior_forecasts_mount": PRIOR_MOUNT,
    "expost": {
        "ingestion_vs_publication": INGESTION_TEST,
        "w46_completion": W46_COMPLETION,
        "who_week46_cross_check": WHO_W46,
        "who_community_facility_split": WHO_SPLIT,
    },
    "previous_vintage_csv": {"path": os.path.relpath(PREV_CSV_PATH, REPO),
                             "medians": {("%s|%s|%s" % k): v["median"] for k, v in PREV.items()},
                             "p90": {("%s|%s|%s" % k): [v["lo90"], v["hi90"]] for k, v in PREV.items()}},
    "vintage_before_that_csv": {"path": os.path.relpath(PREV2_CSV_PATH, REPO),
                                "medians": {("%s|%s|%s" % k): v["median"] for k, v in PREV2.items()}},
}

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(FRAME, fh, indent=1, ensure_ascii=False, default=str)

# ---- loud sanity assertions -------------------------------------------------------------------
assert FRAME["frame"]["current_week_ending_is_sunday"]
assert PUBSTAT["anchor_published_on_or_before_week_end"], "anchor SitRep not published by week end"
assert not rev, "series is not monotone in cases"
assert COHORT_OBS["cases"] > 0 and COHORT_OBS["deaths"] > 0
assert len(cohort_sitrep_days) >= 5, "fewer than five cohort data days carry a SitRep line"

print("frame ->", os.path.relpath(OUT, REPO))
print("week", COHORT_MONDAY, "->", CURRENT_WEEK_ENDING, FRAME["frame"]["iso_week"])
print("anchor", ANCHOR_DATE, ANCHOR_DATE.strftime("%a"), FRAME["frame"]["anchor"],
      "anchor offset", ANCHOR_OFFSET, " cut0 (publication)", CUT0)
print("cohort Mon..anchor", COHORT_OBS, " prev like-for-like", PREV_LIKE)
print("tilt cases %.5f  deaths %.5f  (complete-week %.5f / %.5f)"
      % (tilt_cases, tilt_deaths, cw_cases, cw_deaths))
print("cohort days with no SitRep:", cohort_sitrep_missing, " series gaps:", missing_rows)
print("structural floors:", FRAME["right_truncation"]["structural_floor_unreported_uniform_weights"])
print("w_pm  W44 %.4f W45 %.4f W46 %.4f W47MonFri %.4f"
      % (COMP["W44_complete"]["w_pm"], COMP["W45_complete"]["w_pm"],
         COMP["W46_complete"]["w_pm"], COMP["W47_MonFri"]["w_pm"]))
print("w_cte W44 %.4f W45 %.4f W46 %.4f W47MonFri %.4f"
      % (COMP["W44_complete"]["w_cte"], COMP["W45_complete"]["w_cte"],
         COMP["W46_complete"]["w_cte"], COMP["W47_MonFri"]["w_cte"]))
print("Mon-Fri corrections", COMP["monfri_correction_w_pm"], COMP["monfri_correction_w_cte"])
print("corrected cohort", COMP["corrected_cohort"], " pooled", COMP["pooled_W46complete_plus_W47obs"])
print("testing W46 MonFri", {k: TESTING["W46_MonFri"][k] for k in ("n_days", "samples", "positives", "samples_per_day", "pooled_positivity")})
print("testing W47 MonFri", {k: TESTING["W47_MonFri"][k] for k in ("n_days", "samples", "positives", "samples_per_day", "pooled_positivity")})
print("like-for-like", TESTING["like_for_like_MonFri"])
print("lab identity cohort:", [(r["date"], r["series_increment"], r["positives"], r["identity_holds"]) for r in lab_identity if r["date"] >= COHORT_MONDAY.isoformat()])
print("death split closes:", sum(1 for r in death_split_check if r["closes"]), "/", len(death_split_check),
      " matches series:", sum(1 for r in death_split_check if r["matches_series"]), "/", len(death_split_check))
print("dump screen cases", DUMP["cases"]["mean_plus_2sd"], DUMP["cases"]["cohort_increments"], DUMP["cases"]["exceedances"])
print("dump screen deaths", DUMP["deaths"]["mean_plus_2sd"], DUMP["deaths"]["cohort_increments"], DUMP["deaths"]["exceedances"])
print("burial queue cohort", {d: round(v["depth_days"], 3) for d, v in QUEUE.items()},
      "mean", QUEUE_SUMMARY["cohort_week_mean_depth"], "pooled", QUEUE_SUMMARY["cohort_week_pooled_depth"])
print("burial queue prev  ", {d: round(v["depth_days"], 3) for d, v in QUEUE_PREVWEEK.items()},
      "mean", QUEUE_SUMMARY["previous_week_mean_depth"], "pooled", QUEUE_SUMMARY["previous_week_pooled_depth"])
print("swabs Mon-Fri cohort", SWAB_SUMMARY["cohort_week_MonFri"], "mean", SWAB_SUMMARY["cohort_week_mean_per_day"])
print("swabs Mon-Fri prev  ", SWAB_SUMMARY["previous_week_MonFri"], "mean", SWAB_SUMMARY["previous_week_mean_per_day"], "change%", SWAB_SUMMARY["change_pct"])
print("lab pending:", LAB_PENDING)
print("zone events:", [z for z in ZONE_EVENTS if z["kind"] not in ("counts",)])
print("zone counts:", [(z["date"], z["health_zones"], z["health_areas"]) for z in ZONE_EVENTS if z["kind"] == "counts"])
print("harmonisation", HARM["days_since_withdrawal_at_anchor"], "days; reapplied:", HARM["reapplied_in_cohort_week"])
print("ex-post ingestion test:", INGESTION_TEST["verdict"], INGESTION_TEST["publication_dates_now_known"])
print("W46 completion:", json.dumps(W46_COMPLETION, default=str))
print("WHO W46 cross-check:", WHO_W46)
print("WHO community/facility split:", WHO_SPLIT)
print("publication convention (last 6):", pub_convention[-6:])
print("publication lag: n=%d lag1=%d exceptions=%s latest data day %s published %s"
      % (PUBSTAT["n"], PUBSTAT["lag_1_count"], PUBSTAT["exceptions"],
         PUBSTAT["latest_data_day_with_report"], PUBSTAT["latest_report_published"]))
print("corpus shortfall data days:", PUBSTAT["corpus_shortfall_data_days"])
print("prior_forecasts mount:", PRIOR_MOUNT)
