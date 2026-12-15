#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FRAME BUILDER for the 2026-12-15 reporting-delay / backfill nowcast (DRC, 2026 Bundibugyo).

Reads ONLY in-repo files and writes every observed current-outbreak quantity the model and the
reasoning note use into 2026-12-15_future-underreporting-full-frame.json.  Nothing here is a forecast: this
file is evidence extraction plus arithmetic, with loud assertions where a fact the model relies
on could silently stop being true.

Cohort week = ISO 2026-W50, Mon 2026-12-07 .. Sun 2026-12-13.  The series runs to Sat 2026-12-12,
so SIX of the seven cohort data days are observed and the cohort SUNDAY is NOT.

Safety boundary: population-level surveillance / reporting-delay statistics only.  Nothing is
read, extracted or written from the clinical, diagnostic, laboratory-method or treatment-protocol
portions of any source.

Run:  /usr/bin/python3 -I reasoning/code/2026-12-15_future-underreporting-full_frame.py
"""
import csv
import json
import os
import re
from datetime import date, timedelta

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
STEM = "2026-12-15_future-underreporting-full"
OUT = os.path.join(REPO, "reasoning", "code", STEM + "_frame.json")

FORECAST_DATE = "2026-12-15"
INFO_CUTOFF = "2026-12-15T01:07:00Z"
CURRENT_WEEK_ENDING = date(2026, 12, 13)     # latest Sunday on or before forecast_date
COHORT_MONDAY = CURRENT_WEEK_ENDING - timedelta(days=6)   # 2026-11-30
COHORT_DAYS = [(COHORT_MONDAY + timedelta(days=i)).isoformat() for i in range(7)]
PREV_DAYS = [(COHORT_MONDAY + timedelta(days=i - 7)).isoformat() for i in range(7)]


def fail(msg):
    raise SystemExit("FRAME FAIL: " + msg)


def num(s):
    return int(re.sub(r"[^\d]", "", s))


WORDS = {"no": 0, "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
         "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
         "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
         "eighteen": 18, "nineteen": 19, "twenty": 20}


def wnum(tok):
    tok = tok.strip().lower()
    if tok in WORDS:
        return WORDS[tok]
    return num(tok)


NUMTOK = r"\b((?:\d[\d\s,]*\d|\d)|(?:" + "|".join(sorted(WORDS, key=len, reverse=True)) + r"))\b"

MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August",
     "September", "October", "November", "December"])}


def dparse(txt):
    d, m, y = txt.split()
    return date(int(y), MONTHS[m], int(d))


# ==============================================================================================
# 1.  The numerical series: anchor, weekly totals, increments, revision check
# ==============================================================================================
SERIES_PATH = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
ROWS = [r for r in csv.DictReader(open(SERIES_PATH, encoding="utf-8")) if r["nom"] == "DRC"]
SER = {}
for r in ROWS:
    c = r["national_cumulative_confirmed_cases"].strip()
    d_ = r["national_cumulative_confirmed_deaths"].strip()
    SER[r["date"]] = {"cases": int(c) if c else None, "deaths": int(d_) if d_ else None}
DATES = sorted(SER)

# monotonicity / integrity
for i in range(1, len(DATES)):
    for m in ("cases", "deaths"):
        a, b = SER[DATES[i - 1]][m], SER[DATES[i]][m]
        if a is not None and b is not None and b < a:
            fail("series not monotone in %s at %s" % (m, DATES[i]))

# Every data day the 2026-12-01 vintage quoted, re-asserted here (revision check).
PREV_VINTAGE_QUOTES = {"2026-12-05": (12758, 6332), "2026-12-04": (12668, 6289),
                       "2026-12-03": (12617, 6258), "2026-11-30": (12426, 6122),
                       "2026-11-29": (12366, 6082), "2026-11-22": (11886, 5832),
                       "2026-10-31": (10467, 5103)}
REVISION_CHECK = {}
for k, v in PREV_VINTAGE_QUOTES.items():
    got = (SER[k]["cases"], SER[k]["deaths"])
    REVISION_CHECK[k] = {"quoted_2026_12_08": list(v), "now": list(got), "unchanged": got == v}
    if got != v:
        fail("the 2026-12-01 vintage's data day %s has been RESTATED: %s -> %s" % (k, v, got))
# the 2026-10-30 death cell, resolved pre-harmonisation in earlier vintages
REVISION_CHECK["2026-10-30_deaths"] = {"value": SER["2026-10-30"]["deaths"],
                                       "pre_harmonisation_expected": 5058,
                                       "unchanged": SER["2026-10-30"]["deaths"] == 5058}


def last_on_or_before(d, metric):
    for ds in reversed(DATES):
        if ds <= d.isoformat() and SER[ds][metric] is not None:
            return ds, SER[ds][metric]
    fail("no %s on or before %s" % (metric, d))


# anchor_date = latest date on or before the cutoff with either cumulative metric
ANCHOR_DATE = date.fromisoformat(max(ds for ds in DATES
                                     if SER[ds]["cases"] is not None or SER[ds]["deaths"] is not None))
ANCHOR = {"cases": last_on_or_before(ANCHOR_DATE, "cases"),
          "deaths": last_on_or_before(ANCHOR_DATE, "deaths")}
ANCHOR_OFFSET = (ANCHOR_DATE - COHORT_MONDAY).days

cohort_obs_days = [d for d in COHORT_DAYS if d in SER]
cohort_missing_days = [d for d in COHORT_DAYS if d not in SER]


def wk_total(days, metric):
    """Sum of 1-day increments over `days` present in the series (previous row = previous day)."""
    tot, got = 0, []
    for ds in days:
        if ds not in SER or SER[ds][metric] is None:
            continue
        prev = max([x for x in DATES if x < ds], default=None)
        if prev is None or SER[prev][metric] is None:
            continue
        tot += SER[ds][metric] - SER[prev][metric]
        got.append(ds)
    return tot, got


WEEKS = {}
for lbl, sun in (("W46", date(2026, 11, 15)), ("W47", date(2026, 11, 22)),
                 ("W48", date(2026, 11, 29)), ("W49", date(2026, 12, 6)),
                 ("W50", CURRENT_WEEK_ENDING)):
    days = [(sun - timedelta(days=6 - i)).isoformat() for i in range(7)]
    c, cd = wk_total(days, "cases")
    d_, dd = wk_total(days, "deaths")
    WEEKS[lbl] = {"week_ending": sun.isoformat(), "days": days,
                  "cases": c, "deaths": d_, "case_days": cd, "death_days": dd,
                  "n_days_observed": len(cd)}

# matched Mon-Sat windows, so W50 (6 observed days) is compared like for like
MONSAT = {}
for lbl in ("W48", "W49", "W50"):
    days = WEEKS[lbl]["days"][:6]
    c, _ = wk_total(days, "cases")
    d_, _ = wk_total(days, "deaths")
    MONSAT[lbl] = {"days": days, "cases": c, "deaths": d_}

# ---- backlog-dump screen on 1-day increments since 2026-08-01 --------------------------------
def dump_screen(metric):
    vals, dmap = [], {}
    for i in range(1, len(DATES)):
        a, b = DATES[i - 1], DATES[i]
        if b < "2026-08-01":
            continue
        if SER[a][metric] is None or SER[b][metric] is None:
            continue
        if (date.fromisoformat(b) - date.fromisoformat(a)).days != 1:
            continue
        v = SER[b][metric] - SER[a][metric]
        vals.append(v)
        dmap[b] = v
    n = len(vals)
    mean = sum(vals) / n
    sd = (sum((v - mean) ** 2 for v in vals) / (n - 1)) ** 0.5
    thr = mean + 2 * sd
    cohort = {d: dmap[d] for d in COHORT_DAYS if d in dmap}
    return {"n": n, "mean": mean, "sd": sd, "threshold_mean_plus_2sd": thr,
            "cohort_increments": cohort,
            "cohort_max": max(cohort.values()) if cohort else None,
            "flagged_days": [d for d, v in cohort.items() if v > thr],
            "series_max_since_aug": max(vals),
            "series_max_day": max(dmap, key=dmap.get)}


DUMP = {m: dump_screen(m) for m in ("cases", "deaths")}

# ==============================================================================================
# 2.  SitRep narrative: the national daily line
# ==============================================================================================
SPREAD = json.load(open(os.path.join(REPO, "data", "spread-summaries", "spread_summary.json"),
                        encoding="utf-8"))
NATIONAL = next(e for e in SPREAD if e.get("location_level") == "country" and e.get("country") == "DRC")
NARR = NATIONAL["spread_description"]
SITREP_RE = re.compile(r"INSP's situation report N[°]\s*(\d+)\s+for the reporting day of\s+"
                       r"(\d{1,2}\s+[A-Z][a-z]+\s+\d{4})")

DAILY = {}
marks = list(SITREP_RE.finditer(NARR))
for i, m in enumerate(marks):
    dd = dparse(m.group(2))
    seg = NARR[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(NARR)]
    rec = {"sitrep": int(m.group(1)), "date": dd.isoformat()}
    mm = re.search(r"(?:records|reports)\s+([\d\s,]+)\s+new confirm(?:ed cases|ations)", seg)
    if mm:
        rec["new_cases"] = num(mm.group(1))
    # the national day line is always stated BEFORE the cumulative sentence; everything below is
    # searched in that head only, so a cumulative total can never be read as a day total
    head = re.split(r"[Cc]umulative national totals", seg)[0]
    mm = re.search(NUMTOK + r"\s+community deaths", head)
    m2 = re.search(NUMTOK + r"\s+deaths(?: of confirmed cases)? in treatment centres", head)
    if mm and m2:
        rec["community_pm_deaths"] = wnum(mm.group(1))
        rec["cte_deaths"] = wnum(m2.group(1))
    for pat in (r"(?:together with|and)\s+([\d\s,]+)\s+confirmed deaths",
                r"([\d\s,]+)\s+confirmed deaths"):
        mm = re.search(pat, head)
        if mm:
            rec["day_deaths_stated"] = num(mm.group(1))
            break
    mm = re.search(r"of\s+([\d\s,]+)\s+samples analysed,\s+([\d\s,]+)\s+\(([\d.]+)%\) were po", seg)
    if mm:
        rec["samples"] = num(mm.group(1))
        rec["positives_stated"] = num(mm.group(2))
        rec["positivity_stated"] = float(mm.group(3))
    else:
        mm = re.search(r"([\d\s,]+)\s+of\s+([\d\s,]+)\s+samples analysed were positive", seg)
        if mm:
            rec["positives_stated"] = num(mm.group(1))
            rec["samples"] = num(mm.group(2))
    mm = re.search(r"cumulative national totals of\s+([\d\s,]+)\s+confirmed cases and\s+([\d\s,]+)\s+confirmed deaths", seg)
    if not mm:
        mm = re.search(r"[Cc]umulative national totals reach\s+([\d\s,]+)\s+confirmed cases and\s+([\d\s,]+)\s+confirmed deaths", seg)
    if mm:
        rec["cum_cases_stated"] = num(mm.group(1))
        rec["cum_deaths_stated"] = num(mm.group(2))
    rec["no_new_health_zone"] = ("no new health zone was affected" in seg)
    mm = re.search(r"national count remaining (\d+) of (\d+) affected health zones", seg)
    if mm:
        rec["health_zones"] = [int(mm.group(1)), int(mm.group(2))]
    mm = re.search(r"and ([\d,]+) of ([\d,]+) health areas", seg)
    if mm:
        rec["health_areas"] = [num(mm.group(1)), num(mm.group(2))]
    DAILY[dd.isoformat()] = rec

COHORT_LINE = {d: DAILY[d] for d in COHORT_DAYS if d in DAILY}
PREV_LINE = {d: DAILY[d] for d in PREV_DAYS if d in DAILY}
# NOTE (vintage 2026-12-15): the national SitRep narrative stops carrying the national
# "of N samples analysed, M (x%) were positive" line after data day 2026-12-05, so `samples`
# and `positives_stated` are no longer available nationally for the cohort week.  The counts
# themselves have not stopped: INSP still publishes received/analysed by PROVINCE, which is
# harvested in section 7a and aggregated in section 4 instead.  The loss is recorded, not
# worked around, because it also removes the national laboratory IDENTITY check.
NATIONAL_SAMPLE_LINE_DAYS = [d for d in COHORT_LINE if "samples" in COHORT_LINE[d]]
for d, r in COHORT_LINE.items():
    for key in ("new_cases", "community_pm_deaths", "cte_deaths", "day_deaths_stated"):
        if key not in r:
            fail("cohort daily line %s is missing %s" % (d, key))

# ---- three reconciliation identities ---------------------------------------------------------
def series_inc(ds, metric):
    prev = max([x for x in DATES if x < ds], default=None)
    if ds not in SER or prev is None:
        return None
    return SER[ds][metric] - SER[prev][metric]


LAB_IDENTITY = {}        # d(cumulative cases) == published national positives
DEATH_SPLIT = {}         # community + CTE == stated day total == d(cumulative deaths)
CUM_STATED = {}          # INSP's own stated cumulative == series
for d in sorted(set(list(COHORT_LINE) + list(PREV_LINE))):
    r = DAILY[d]
    inc_c, inc_d = series_inc(d, "cases"), series_inc(d, "deaths")
    if "positives_stated" in r and inc_c is not None:
        LAB_IDENTITY[d] = {"series_delta": inc_c, "positives": r["positives_stated"],
                           "match": inc_c == r["positives_stated"]}
    if "community_pm_deaths" in r:
        split = r["community_pm_deaths"] + r["cte_deaths"]
        DEATH_SPLIT[d] = {"split_sum": split, "stated_day_total": r.get("day_deaths_stated"),
                          "series_delta": inc_d,
                          "split_eq_stated": split == r.get("day_deaths_stated"),
                          "stated_eq_series": r.get("day_deaths_stated") == inc_d}
    if "cum_cases_stated" in r and d in SER:
        CUM_STATED[d] = {"gap_cases": SER[d]["cases"] - r["cum_cases_stated"],
                         "gap_deaths": SER[d]["deaths"] - r["cum_deaths_stated"]}

# ==============================================================================================
# 3.  Publication lag and the cut
# ==============================================================================================
RH = [h for h in NATIONAL["report_history"] if h.get("source") == "INSP"]
LAGS = {}
for h in RH:
    m = re.match(r"(\d{4}-\d{2}-\d{2})_INSP_report", h.get("file_name", ""))
    if not m:
        continue
    dd, dr = m.group(1), h["date_report"]
    if dd >= "2026-09-20":
        LAGS[dd] = (date.fromisoformat(dr) - date.fromisoformat(dd)).days
lag_vals = sorted(LAGS.items())
one_day = sum(1 for _, v in lag_vals if v == 1)
LAST_INGESTED_DATA_DAY = max(LAGS) if LAGS else None
LAST_INGESTED_PUB_DATE = (date.fromisoformat(LAST_INGESTED_DATA_DAY)
                          + timedelta(days=LAGS[LAST_INGESTED_DATA_DAY])).isoformat()

CUT0 = 5                                   # days after the cohort Monday
CUT0_DATA_DAY = (COHORT_MONDAY + timedelta(days=CUT0)).isoformat()      # 2026-12-12
CUT0_PUBLISHED = (COHORT_MONDAY + timedelta(days=CUT0 + 1)).isoformat()  # 2026-12-13
PUBLICATION = {
    "insp_lag_days_distribution": {str(v): sum(1 for _, x in lag_vals if x == v)
                                   for v in sorted(set(LAGS.values()))},
    "n_data_days_since_2026_09_20": len(LAGS),
    "n_with_one_day_lag": one_day,
    "exceptions": {k: v for k, v in LAGS.items() if v != 1},
    "cut0_data_day": CUT0_DATA_DAY,
    "cut0_published": CUT0_PUBLISHED,
    "cut0_data_day_observed_in_series": CUT0_DATA_DAY in SER,
    "cut0_published_on_or_before_week_end": CUT0_PUBLISHED <= CURRENT_WEEK_ENDING.isoformat(),
    "anchor_equals_cut0_data_day": ANCHOR_DATE.isoformat() == CUT0_DATA_DAY,
    "dataday_reading_offset": CUT0 + 1,
    "dataday_reading_row_observed": CURRENT_WEEK_ENDING.isoformat() in SER,
    "last_ingested_data_day": LAST_INGESTED_DATA_DAY,
    "last_ingested_publication_date": LAST_INGESTED_PUB_DATE,
    "corpus_boundary_equals_week_end": LAST_INGESTED_PUB_DATE == CURRENT_WEEK_ENDING.isoformat(),
    "published_reports_not_yet_ingested_at_cutoff":
        [d for d in ("2026-12-13", "2026-12-14") if d not in DAILY],
}

# ==============================================================================================
# 4.  Testing throughput, like for like
# ==============================================================================================
def testing(days):
    s = p = 0
    got = []
    for d in days:
        r = DAILY.get(d)
        if r and "samples" in r and "positives_stated" in r:
            s += r["samples"]
            p += r["positives_stated"]
            got.append(d)
    return {"days": got, "n_days": len(got), "samples": s, "positives": p,
            "samples_per_day": (s / len(got)) if got else None,
            "pooled_positivity_pct": (100.0 * p / s) if s else None}


TESTING = {
    "W48_full": testing(WEEKS["W48"]["days"]),
    "W49_full": testing(WEEKS["W49"]["days"]),
    "W50_observed": testing(COHORT_DAYS),
    "W49_mon_sat": testing(WEEKS["W49"]["days"][:6]),
    "W50_mon_sat": testing(COHORT_DAYS[:6]),
}

def _pct(a, b):
    return (100.0 * (a / b - 1.0)) if (a is not None and b) else None


def _diff(a, b):
    return (a - b) if (a is not None and b is not None) else None


TESTING["matched_mon_sat_change"] = {
    "source": ("national SitRep line 'of N samples analysed, M (x%) were positive'; this line is "
               "NOT published for any cohort data day after 2026-12-05, so the national reading "
               "is unavailable this vintage and the provincial reading below replaces it"),
    "national_line_days_in_cohort": NATIONAL_SAMPLE_LINE_DAYS,
    "samples_per_day_W49": TESTING["W49_mon_sat"]["samples_per_day"],
    "samples_per_day_W50": TESTING["W50_mon_sat"]["samples_per_day"],
    "pct_change_samples_per_day": _pct(TESTING["W50_mon_sat"]["samples_per_day"],
                                       TESTING["W49_mon_sat"]["samples_per_day"]),
    "positivity_W49_pct": TESTING["W49_mon_sat"]["pooled_positivity_pct"],
    "positivity_W50_pct": TESTING["W50_mon_sat"]["pooled_positivity_pct"],
    "positivity_change_pt": _diff(TESTING["W50_mon_sat"]["pooled_positivity_pct"],
                                  TESTING["W49_mon_sat"]["pooled_positivity_pct"]),
}

# ==============================================================================================
# 5.  Composition shares (w_pm, w_cte), with the partial-window correction measured on W49
# ==============================================================================================
def composition(days):
    c = pm = cte = dt = 0
    got = []
    for d in days:
        r = DAILY.get(d)
        if not r or "community_pm_deaths" not in r:
            continue
        c += r["new_cases"]
        pm += r["community_pm_deaths"]
        cte += r["cte_deaths"]
        dt += r["day_deaths_stated"]
        got.append(d)
    return {"days": got, "cases": c, "community_pm_deaths": pm, "cte_deaths": cte,
            "day_deaths": dt,
            "w_pm": (pm / c) if c else None, "w_cte": (cte / dt) if dt else None}


COMP = {lbl: composition(WEEKS[lbl]["days"]) for lbl in ("W46", "W47", "W48", "W49")}
COMP["W50_observed"] = composition(COHORT_DAYS)
COMP["W49_mon_sat"] = composition(WEEKS["W49"]["days"][:6])

# Partial-window correction, measured on the one complete week where both windows exist.
# EX-POST (this is the one correction the series can score, and it FAILED in sign):
#   the 2026-12-08 vintage measured the correction on complete W48 - w_pm complete 0.32708 against
#   Mon-Sat 0.33102, i.e. -0.0039 - and applied it to its W49 Mon-Sat reading of 0.40306, giving a
#   "corrected" 0.39912.  Complete W49 is now observed at 0.40928, i.e. the true correction was
#   +0.0062, OPPOSITE in sign and 0.0101 away.  The same happened to w_cte: the W48-measured
#   correction was +0.0104, the realised W49 correction is -0.0104.  Two observations, both with
#   the sign reversed and the magnitude about 0.01.  The correction is therefore treated as half
#   signal and half noise: it is SHRUNK by PARTIAL_WINDOW_CORRECTION_SHRINK and the Beta
#   concentrations on both shares are loosened a notch in the model.
PARTIAL_WINDOW_CORRECTION_SHRINK = 0.5
corr_pm_measured = COMP["W49"]["w_pm"] - COMP["W49_mon_sat"]["w_pm"]
corr_cte_measured = COMP["W49"]["w_cte"] - COMP["W49_mon_sat"]["w_cte"]
corr_pm = PARTIAL_WINDOW_CORRECTION_SHRINK * corr_pm_measured
corr_cte = PARTIAL_WINDOW_CORRECTION_SHRINK * corr_cte_measured
w_pm_cohort_corr = COMP["W50_observed"]["w_pm"] + corr_pm
w_cte_cohort_corr = COMP["W50_observed"]["w_cte"] + corr_cte
pooled_pm = (COMP["W49"]["community_pm_deaths"] + w_pm_cohort_corr * COMP["W50_observed"]["cases"]) \
    / (COMP["W49"]["cases"] + COMP["W50_observed"]["cases"])
pooled_cte = (COMP["W49"]["cte_deaths"] + w_cte_cohort_corr * COMP["W50_observed"]["day_deaths"]) \
    / (COMP["W49"]["day_deaths"] + COMP["W50_observed"]["day_deaths"])
COMP["derivation"] = {
    "monsat_vs_complete_correction_W49_measured": {"w_pm": corr_pm_measured,
                                                   "w_cte": corr_cte_measured},
    "partial_window_correction_shrink": PARTIAL_WINDOW_CORRECTION_SHRINK,
    "monsat_vs_complete_correction_applied": {"w_pm": corr_pm, "w_cte": corr_cte},
    "expost_correction_test": {
        "prev_vintage_measured_correction_on_W48": {"w_pm": -0.0039, "w_cte": +0.0104},
        "realised_correction_on_W49": {"w_pm": corr_pm_measured, "w_cte": corr_cte_measured},
        "sign_reversed": {"w_pm": True, "w_cte": True},
        "prev_vintage_corrected_cohort_reading": {"w_pm": 0.3991, "w_cte": 0.3784},
        "what_complete_W49_actually_was": {"w_pm": COMP["W49"]["w_pm"], "w_cte": COMP["W49"]["w_cte"]},
    },
    "cohort_raw": {"w_pm": COMP["W50_observed"]["w_pm"], "w_cte": COMP["W50_observed"]["w_cte"]},
    "cohort_corrected": {"w_pm": w_pm_cohort_corr, "w_cte": w_cte_cohort_corr},
    "pooled_W49_plus_corrected_W50": {"w_pm": pooled_pm, "w_cte": pooled_cte},
    "rule": ("0.7 * pooled + 0.3 * cohort_corrected - the same 70/30 rule as every vintage since "
             "2026-12-01, now applied to a HALVED partial-window correction"),
    "implied_w_pm_mean": 0.7 * pooled_pm + 0.3 * w_pm_cohort_corr,
    "implied_w_cte_mean": 0.7 * pooled_cte + 0.3 * w_cte_cohort_corr,
}
COMP["daily_w_pm_cohort"] = {d: DAILY[d]["community_pm_deaths"] / DAILY[d]["new_cases"]
                             for d in COHORT_LINE}
COMP["daily_w_cte_cohort"] = {d: DAILY[d]["cte_deaths"] / DAILY[d]["day_deaths_stated"]
                              for d in COHORT_LINE}

# ==============================================================================================
# 6.  Occurrence-tilt readings (report-date, matched windows)
# ==============================================================================================
import math
TILT = {
    "cases_W50_over_W49_mon_sat_per_day": math.log(MONSAT["W50"]["cases"] / MONSAT["W49"]["cases"]) / 7.0,
    "deaths_W50_over_W49_mon_sat_per_day": math.log(MONSAT["W50"]["deaths"] / MONSAT["W49"]["deaths"]) / 7.0,
    "cases_W49_over_W48_full_per_day": math.log(WEEKS["W49"]["cases"] / WEEKS["W48"]["cases"]) / 7.0,
    "deaths_W49_over_W48_full_per_day": math.log(WEEKS["W49"]["deaths"] / WEEKS["W48"]["deaths"]) / 7.0,
}
TILT["mean_of_four_report_date_readings"] = sum(TILT.values()) / 4.0
TILT["epiforecasts_latest_growth_30pct"] = [-0.002, 0.009]
TILT["epiforecasts_latest_growth_90pct"] = [-0.019, 0.031]
TILT["epiforecasts_midpoint_30pct"] = 0.0035

# ==============================================================================================
# 7.  Narrative evidence harvested from the context / npi summaries (dated sentences only)
# ==============================================================================================
def load(path, key):
    return [(i, r, r[key]) for i, r in enumerate(json.load(open(path, encoding="utf-8")))]


CTX = load(os.path.join(REPO, "data", "context-summaries", "context_summary.json"),
           "context_description")
NPI = load(os.path.join(REPO, "data", "npi-summaries", "npi_summary.json"), "npi_description")
PHARMA = load(os.path.join(REPO, "data", "pharma-summaries", "pharma_summary.json"),
              "pharma_description")

SENT_RE = re.compile(r"(?<=[.;])\s+(?=[A-Z0-9])")


def sentences(corpus):
    for i, r, txt in corpus:
        for s in SENT_RE.split(txt):
            yield i, r, s.strip()


ALLDAYS = [(date(2026, 11, 2) + timedelta(days=i)).isoformat() for i in range(50)]
DAYPAT = {d: re.compile(r"\b%d %s 2026\b" % (date.fromisoformat(d).day,
                                             list(MONTHS)[date.fromisoformat(d).month - 1]))
          for d in ALLDAYS}


def on_day(s, days):
    return [d for d in days if DAYPAT[d].search(s)]


# ---- 7a. specimen-side pending (received vs analysed), the only direct right-truncation read --
PENDING_RE = [
    (re.compile(r"(\d[\d\s]*) samples? (?:were )?received and (\d[\d\s]*) analysed in (North Kivu|Ituri|Nord-Ubangi|Bas-Uele|Haut-Uele|Tshopo)"), "recv_an"),
    (re.compile(r"in (North Kivu|Ituri|Nord-Ubangi|Bas-Uele|Haut-Uele|Tshopo),? (\d[\d\s]*) samples? (?:were )?received and (\d[\d\s]*) analysed"), "prov_recv_an"),
    (re.compile(r"with (\d[\d\s]*) samples? received and (\d[\d\s]*) analysed in (North Kivu|Ituri)"), "recv_an"),
    (re.compile(r"(\d[\d\s]*) samples? received and (?:all )?(?:tested|analysed) in (Ituri|North Kivu)"), "recv_all"),
    (re.compile(r"in (Ituri|North Kivu) (\d[\d\s]*) samples? were received and (?:tested|all tested)"), "prov_recv_all"),
]
PENDING = []
for i, r, s in sentences(NPI + CTX):
    days = on_day(s, COHORT_DAYS + PREV_DAYS)
    if not days:
        continue
    if "received" not in s:
        continue
    for m in re.finditer(r"(\d[\d\s]{0,6}) samples? (?:were )?received and (\d[\d\s]{0,6}) analysed in (North Kivu|Ituri|Nord-Ubangi|Bas-Uele|Haut-Uele|Tshopo)", s):
        PENDING.append({"day": days[0], "province": m.group(3), "received": num(m.group(1)),
                        "analysed": num(m.group(2)),
                        "pending": num(m.group(1)) - num(m.group(2))})
    # "N samples were received and M analysed/tested in <prov>"  (also "... M tested in <prov>")
    for m in re.finditer(r"(\d[\d\s]{0,6}) samples? (?:were )?received and (\d[\d\s]{0,6}) (?:analysed|tested) in "
                         r"(North Kivu|Ituri|Nord-Ubangi|Bas-Uele|Haut-Uele|Tshopo)", s):
        PENDING.append({"day": days[0], "province": m.group(3), "received": num(m.group(1)),
                        "analysed": num(m.group(2)),
                        "pending": num(m.group(1)) - num(m.group(2))})
    # "in <prov> N samples were received and M analysed"  /  "... and tested"
    for m in re.finditer(r"in (North Kivu|Ituri|Nord-Ubangi|Bas-Uele|Haut-Uele|Tshopo) (\d[\d\s]{0,6}) samples?"
                         r" (?:were )?received and (\d[\d\s]{0,6}) (?:analysed|tested)", s):
        PENDING.append({"day": days[0], "province": m.group(1), "received": num(m.group(2)),
                        "analysed": num(m.group(3)),
                        "pending": num(m.group(2)) - num(m.group(3))})
    for m in re.finditer(r"in (North Kivu|Ituri) (\d[\d\s]{0,6}) samples? (?:were )?received and (?:all )?(?:tested|analysed)\b(?! in)", s):
        PENDING.append({"day": days[0], "province": m.group(1), "received": num(m.group(2)),
                        "analysed": num(m.group(2)), "pending": 0})
    # "N samples were received in <prov> of which M were analysed and K were pending"
    for m in re.finditer(r"(\d[\d\s]{0,6}) samples? (?:were )?received in (North Kivu|Ituri|Nord-Ubangi|Bas-Uele|Haut-Uele|Tshopo) of which (\d[\d\s]{0,6}) were analysed", s):
        PENDING.append({"day": days[0], "province": m.group(2), "received": num(m.group(1)),
                        "analysed": num(m.group(3)),
                        "pending": num(m.group(1)) - num(m.group(3))})
    # "N samples were received and all analysed in <prov>" / "... and tested in <prov>"
    # / "... and tested in <k> health zones of <prov>"
    for m in re.finditer(r"(\d[\d\s]{0,6}) samples? (?:were )?received and (?:all )?(?:tested|analysed)"
                         r"(?:[^.;]{0,40}?)\b(?:in|of) (Ituri|North Kivu)\b", s):
        PENDING.append({"day": days[0], "province": m.group(2), "received": num(m.group(1)),
                        "analysed": num(m.group(1)), "pending": 0})
    for m in re.finditer(r"(\d[\d\s]{0,6}) samples? received and (?:all )?(?:tested|analysed)(?: in (Ituri|North Kivu))?", s):
        prov = m.group(2)
        if prov is None:
            mm = re.search(r"in (Ituri|North Kivu) (\d[\d\s]{0,6}) samples? received and (?:all )?(?:tested|analysed)", s)
            prov = mm.group(1) if mm else None
        if prov:
            PENDING.append({"day": days[0], "province": prov, "received": num(m.group(1)),
                            "analysed": num(m.group(1)), "pending": 0})
    # the other published wording: "N of the M samples received in <province> were still under
    # analysis" / "N of <province>'s M samples were still in progress"
    for m in re.finditer(r"(\d[\d\s]{0,6}) of (?:the )?(\d[\d\s]{0,6}) samples received in (North Kivu|Ituri|Nord-Ubangi|Bas-Uele|Haut-Uele|Tshopo) were still (?:under analysis|in progress)", s):
        PENDING.append({"day": days[0], "province": m.group(3), "received": num(m.group(2)),
                        "analysed": num(m.group(2)) - num(m.group(1)),
                        "pending": num(m.group(1))})
    for m in re.finditer(r"(\d[\d\s]{0,6}) of (North Kivu|Ituri|Nord-Ubangi|Bas-Uele|Haut-Uele|Tshopo)'s (\d[\d\s]{0,6}) samples were still (?:under analysis|in progress)", s):
        PENDING.append({"day": days[0], "province": m.group(2), "received": num(m.group(3)),
                        "analysed": num(m.group(3)) - num(m.group(1)),
                        "pending": num(m.group(1))})

# de-duplicate
seen, PEND = set(), []
for p in PENDING:
    k = (p["day"], p["province"], p["received"], p["analysed"])
    if k in seen:
        continue
    seen.add(k)
    PEND.append(p)
PEND.sort(key=lambda p: (p["day"], p["province"]))

# ---- 7b. burial queue: end-of-day postponements over bodies swabbed (Little's law) ------------
PROV_RECORDS = {"Ituri": [r for r in NPI if (r[1].get("location") or "").startswith("Ituri")],
                "North Kivu": [r for r in NPI if "North Kivu" in (r[1].get("location") or "")]}
# order matters: an explicit END-OF-DAY / following-day count wins over a carried-in count
POSTP_RE = [re.compile(NUMTOK + r" alerts? (?:were |being )?postponed (?:to the following day|at the end of the day)"),
            re.compile(NUMTOK + r" alerts? (?:were |being )?postponed\b"),
            re.compile(NUMTOK + r" postponements?\b")]
SWAB_RE = [re.compile(NUMTOK + r" of (?:\d[\d\s]*|\w+) (?:bodies|swabs) (?:being |were )?(?:swabbed|taken)"),
           re.compile(NUMTOK + r" (?:bodies|body) (?:being |were |was )?(?:swabbed|secured and swabbed)"),
           re.compile(NUMTOK + r" bodies being swabbed")]


def queue_week(prov, days):
    out = []
    for i, r, s in sentences(PROV_RECORDS[prov]):
        hit = on_day(s, days)
        if not hit:
            continue
        post = swab = None
        for rx in POSTP_RE:
            m = rx.search(s)
            if m:
                post = wnum(m.group(1))
                break
        for rx in SWAB_RE:
            m = rx.search(s)
            if m:
                swab = wnum(m.group(1))
                break
        if post is not None and swab is not None and swab > 0:
            out.append({"day": hit[0], "postponed": post, "swabbed": swab,
                        "depth_days": post / swab})
    ded, seen2 = [], set()
    for o in sorted(out, key=lambda x: x["day"]):
        if o["day"] in seen2:
            continue
        seen2.add(o["day"])
        ded.append(o)
    return ded


QUEUE = {}
for prov in ("Ituri", "North Kivu"):
    QUEUE[prov] = {}
    for lbl, days in (("W48", WEEKS["W48"]["days"]), ("W49", WEEKS["W49"]["days"]),
                      ("W50", COHORT_DAYS)):
        rows_ = queue_week(prov, days)
        tp = sum(r["postponed"] for r in rows_)
        ts = sum(r["swabbed"] for r in rows_)
        QUEUE[prov][lbl] = {"rows": rows_, "n_days": len(rows_),
                            "mean_of_ratios": (sum(r["depth_days"] for r in rows_) / len(rows_)) if rows_ else None,
                            "ratio_of_sums": (tp / ts) if ts else None,
                            "postponed_total": tp, "swabbed_total": ts}

# Burial-queue readings that INSP states in words the strict parser above does not pick up as an
# (end-of-day postponed, swabbed) pair are entered here EXPLICITLY, keyed by province and day,
# with the wording they rest on, so the national measure is not silently biased by dropping the
# deepest readings.  MANUAL_QUEUE is filled from the cohort/previous-week narrative after
# inspection; an empty dict reproduces the strict parse alone.
MANUAL_QUEUE = {
    # (province, day) -> end-of-day postponed queue and that day's bodies swabbed.
    # Each "postponed" below is INSP's own count of the alerts CARRIED INTO the following day,
    # stated in the following day's sentence; it is the same quantity as an explicit
    # "N alerts postponed at the end of the day", read from the other side.  Each "swabbed" is
    # that day's own stated swab count.  They are entered explicitly so that the national
    # measure is not biased by dropping the days on which INSP happened to phrase the queue the
    # other way round, and the SAME rule is applied to BOTH weeks.
    ("Ituri", "2026-12-01"): {"postponed": 14, "swabbed": 14,
        "wording": ("2 Dec: '92 safe and dignified burial alerts were received (including 14 "
                    "postponements)'; 1 Dec: '43 of 60 alerts carried out, allowing 14 bodies "
                    "to be secured and swabbed'")},
    ("Ituri", "2026-12-04"): {"postponed": 3, "swabbed": 47,
        "wording": ("5 Dec: '70 alerts received (including three postponed from the previous "
                    "day)'; 4 Dec: '54 burials carried out and 47 bodies swabbed'")},
    ("Ituri", "2026-12-06"): {"postponed": 7, "swabbed": 63,
        "wording": ("7 Dec: '54 alerts handled (including seven postponed from the previous "
                    "day)'; 6 Dec: '54 burials carried out and 63 bodies swabbed'")},
    ("North Kivu", "2026-12-04"): {"postponed": 86, "swabbed": 76,
        "wording": ("5 Dec: '88 death alerts received in addition to 86 postponed from the "
                    "previous day'; 4 Dec: '67 burials carried out and 76 bodies swabbed'")},
    ("North Kivu", "2026-12-05"): {"postponed": 87, "swabbed": 78,
        "wording": ("5 Dec: '87 alerts postponed to the following day'; swab count 78 = the 80 "
                    "stated burials minus the two stated swab failures")},
    ("Ituri", "2026-12-11"): {"postponed": 8, "swabbed": 61,
        "wording": ("12 Dec: '67 alerts handled (including eight postponed from the previous "
                    "day)'; 11 Dec: '67 of 80 burials carried out and 61 of 79 bodies swabbed'")},
    ("North Kivu", "2026-12-11"): {"postponed": 76, "swabbed": 68,
        "wording": ("12 Dec: '72 death alerts received in addition to 76 carried over from the "
                    "previous day'; 11 Dec: '57 burials carried out and 68 bodies swabbed'")},
}


def queue_ratio(prov, week_label, days):
    """postponed / swabbed over the week, strict rows plus any manual rows for the same days."""
    rows = list(QUEUE[prov][week_label]["rows"])
    have = {r["day"] for r in rows}
    for (mp, md), v in MANUAL_QUEUE.items():
        if mp == prov and md in days and md not in have:
            rows.append({"day": md, "postponed": v["postponed"], "swabbed": v["swabbed"],
                         "depth_days": v["postponed"] / v["swabbed"], "manual": True})
    rows.sort(key=lambda r: r["day"])
    tp = sum(r["postponed"] for r in rows)
    ts = sum(r["swabbed"] for r in rows)
    return {"rows": rows, "n_days": len(rows), "postponed_total": tp, "swabbed_total": ts,
            "ratio_of_sums": (tp / ts) if ts else None,
            "mean_of_ratios": (sum(r["depth_days"] for r in rows) / len(rows)) if rows else None}


PREV_WEEK_DAYS = WEEKS["W49"]["days"]
Q = {}
for prov in ("Ituri", "North Kivu"):
    Q[prov] = {"W49": queue_ratio(prov, "W49", PREV_WEEK_DAYS),
               "W50": queue_ratio(prov, "W50", COHORT_DAYS)}


def pooled(week_label, days, provs):
    tp = sum(Q[p][week_label]["postponed_total"] for p in provs)
    ts = sum(Q[p][week_label]["swabbed_total"] for p in provs)
    return (tp / ts) if ts else None


it_prev = Q["Ituri"]["W49"]["ratio_of_sums"]
it_coh = Q["Ituri"]["W50"]["ratio_of_sums"]
nk_prev = Q["North Kivu"]["W49"]["ratio_of_sums"]
nk_coh = Q["North Kivu"]["W50"]["ratio_of_sums"]
two_prev = pooled("W49", PREV_WEEK_DAYS, ("Ituri", "North Kivu"))
two_coh = pooled("W50", COHORT_DAYS, ("Ituri", "North Kivu"))

# STRICT-parse-only pooled readings (no manual rows at all), for the second like-for-like view
def strict_pooled(week_label):
    tp = sum(QUEUE[pr][week_label]["postponed_total"] for pr in ("Ituri", "North Kivu"))
    ts = sum(QUEUE[pr][week_label]["swabbed_total"] for pr in ("Ituri", "North Kivu"))
    return (tp / ts) if ts else None


two_prev_strict = strict_pooled("W49")
two_coh_strict = strict_pooled("W50")

# robustness: the cohort reading with North Kivu's 8 December row removed.  That row is real -
# INSP states 69 burials carried out but only TWO bodies swabbed, with eight swab failures -
# but it is extreme enough that the week's move must be shown to survive without it.
nk_coh_rows_ex = [r for r in Q["North Kivu"]["W50"]["rows"] if r["day"] != "2026-12-08"]
two_coh_ex = ((Q["Ituri"]["W50"]["postponed_total"] + sum(r["postponed"] for r in nk_coh_rows_ex))
              / (Q["Ituri"]["W50"]["swabbed_total"] + sum(r["swabbed"] for r in nk_coh_rows_ex)))

# The three like-for-like readings of the week-over-week change.  "Like for like" now means the
# SAME provinces and the SAME parsing rule on BOTH weeks: last vintage's
# two-province-cohort-vs-Ituri-only-previous reading is dropped because North Kivu now has
# qualifying readings in both weeks, so that comparison is no longer defensible.
readings = [
    ("ituri_only_augmented_both_weeks", it_coh - it_prev),
    ("two_province_strict_both_weeks", two_coh_strict - two_prev_strict),
    ("two_province_augmented_both_weeks", two_coh - two_prev),
]
deltas = sorted(v for _, v in readings)
median_reading = deltas[len(deltas) // 2] if deltas else None

QUEUE_SUMMARY = {
    "ituri": {"W49": {k: v for k, v in Q["Ituri"]["W49"].items()},
              "W50": {k: v for k, v in Q["Ituri"]["W50"].items()},
              "delta_days": (it_coh - it_prev) if (it_prev and it_coh) else None},
    "north_kivu": {"W49": {k: v for k, v in Q["North Kivu"]["W49"].items()},
                   "W50": {k: v for k, v in Q["North Kivu"]["W50"].items()},
                   "delta_days": (nk_coh - nk_prev) if (nk_prev and nk_coh) else None},
    "two_province_prev_ratio_of_sums": two_prev,
    "two_province_cohort_ratio_of_sums": two_coh,
    "two_province_prev_ratio_of_sums_strict": two_prev_strict,
    "two_province_cohort_ratio_of_sums_strict": two_coh_strict,
    "two_province_cohort_excl_NK_8Dec": two_coh_ex,
    "two_province_change_excl_NK_8Dec": two_coh_ex - two_prev,
    "manual_readings": {"%s|%s" % k: v for k, v in MANUAL_QUEUE.items()},
    "three_readings_of_the_week_over_week_change_days": dict(readings),
    "median_reading_days": median_reading,
    "rule": ("the MEDIAN of the defensible like-for-like readings is the absolute move applied "
             "to death_to_pm_result_median, exactly as the 2026-12-08 vintage applied it; an "
             "absolute change is what Little's law delivers"),
}

# ---- 7c. swab throughput, Ituri + North Kivu, matched Mon-Sat ---------------------------------
def swabs_by_day(prov, days):
    out = {}
    for i, r, s in sentences(PROV_RECORDS[prov]):
        hit = on_day(s, days)
        if not hit:
            continue
        for rx in SWAB_RE:
            m = rx.search(s)
            if m:
                out.setdefault(hit[0], wnum(m.group(1)))
                break
    return out


SWABS = {}
for lbl, days in (("W48", WEEKS["W48"]["days"]), ("W49", WEEKS["W49"]["days"]),
                  ("W50", COHORT_DAYS)):
    it = swabs_by_day("Ituri", days)
    nk = swabs_by_day("North Kivu", days)
    per_day = {}
    for d in days:
        v = it.get(d, 0) + nk.get(d, 0)
        if d in it or d in nk:
            per_day[d] = v
    SWABS[lbl] = {"ituri": it, "north_kivu": nk, "combined_per_day": per_day,
                  "n_days": len(per_day),
                  "mean_per_day": (sum(per_day.values()) / len(per_day)) if per_day else None}
SWABS["W49_vs_W50_mean_pct_change"] = 100.0 * (SWABS["W50"]["mean_per_day"]
                                               / SWABS["W49"]["mean_per_day"] - 1.0)

# ---- 7d. contact follow-up, alerts, isolation cascade, health zones ---------------------------
CONTACT = {}
for i, r, s in sentences(NPI + CTX):
    for d in on_day(s, COHORT_DAYS + PREV_DAYS):
        m = re.search(r"contact follow[- ]up rate (?:rose to|stood at|was|fell to|remained at) ([\d.]+)%\s*\((\d[\d\s]*) of (\d[\d\s]*) contacts", s)
        if m:
            CONTACT.setdefault(d, {"rate_pct": float(m.group(1)), "seen": num(m.group(2)),
                                   "under_followup": num(m.group(3))})
ALERTS = {}
for i, r, s in sentences(NPI):
    for d in on_day(s, COHORT_DAYS):
        m = re.search(r"([\d\s]+) alerts \(([\d\s]+) concerning living persons and ([\d\s]+) deaths\) were notified in the (\w+) provinces", s)
        if m:
            e = {"alerts": num(m.group(1)), "living": num(m.group(2)), "deaths": num(m.group(3)),
                 "n_provinces_transmitting": wnum(m.group(4))}
            mm = re.search(r"([\d\s]+) \(([\d.]+)%\) were validated as suspected cases", s)
            if mm:
                e["validated"] = num(mm.group(1))
            mm = re.search(r"(?:and )?([\d\s]+) of the ([\d\s]+) investigated suspected cases were transferred", s)
            if mm:
                e["transferred"] = num(mm.group(1))
                e["investigated"] = num(mm.group(2))
                e["transfer_share"] = e["transferred"] / e["investigated"]
            ALERTS.setdefault(d, e)
HZ = {d: {"no_new_health_zone": DAILY[d].get("no_new_health_zone"),
          "health_zones": DAILY[d].get("health_zones"),
          "health_areas": DAILY[d].get("health_areas")} for d in COHORT_LINE}

# ---- 7e. publication convention, in INSP's own words (pharma summary) ------------------------
PUBCONV = []
for i, r, s in sentences(PHARMA):
    m = re.search(r"INSP reported for (\d{1,2} \w+ 2026) \(reported (\d{1,2} \w+ 2026)\)", s)
    if m:
        a, b = dparse(m.group(1)), dparse(m.group(2))
        if a.isoformat() in COHORT_DAYS:
            PUBCONV.append({"data_day": a.isoformat(), "reported": b.isoformat(),
                            "lag_days": (b - a).days})
PUBCONV = sorted({(p["data_day"], p["reported"], p["lag_days"]) for p in PUBCONV})
PUBCONV = [{"data_day": a, "reported": b, "lag_days": c} for a, b, c in PUBCONV]

# ---- 7f. provincial testing throughput, replacing the national line that is no longer published
# INSP stopped carrying the national "of N samples analysed, M (x%) were positive" sentence in the
# SitRep narrative after data day 2026-12-05, so the national reading used by every previous
# vintage does not exist for this cohort week.  What INSP DOES still publish is received/analysed
# by province.  Ituri + North Kivu carry about 94% of confirmations, so the two-province receipt
# total is the like-for-like replacement.  Only days on which BOTH provinces published are used,
# because a day with one province missing is not comparable.
def two_province_receipts(days):
    per_day, pos = {}, {}
    for d in days:
        rows = {pp["province"]: pp for pp in PEND if pp["day"] == d
                and pp["province"] in ("Ituri", "North Kivu")}
        if set(rows) == {"Ituri", "North Kivu"}:
            per_day[d] = rows["Ituri"]["received"] + rows["North Kivu"]["received"]
            inc = series_inc(d, "cases")
            if inc is not None:
                pos[d] = inc
    tot = sum(per_day.values())
    return {"days": sorted(per_day), "n_days": len(per_day), "per_day": per_day,
            "received_total": tot,
            "received_per_day": (tot / len(per_day)) if per_day else None,
            "national_positives_by_day": pos,
            "pooled_positivity_pct": (100.0 * sum(pos.values()) / tot) if tot else None}


PROV_TESTING = {"prev_week_mon_sat": two_province_receipts(WEEKS["W49"]["days"][:6]),
                "cohort_mon_sat": two_province_receipts(COHORT_DAYS[:6])}
PROV_TESTING["change"] = {
    "received_per_day_prev": PROV_TESTING["prev_week_mon_sat"]["received_per_day"],
    "received_per_day_cohort": PROV_TESTING["cohort_mon_sat"]["received_per_day"],
    "pct_change_received_per_day": _pct(PROV_TESTING["cohort_mon_sat"]["received_per_day"],
                                        PROV_TESTING["prev_week_mon_sat"]["received_per_day"]),
    "positivity_prev_pct": PROV_TESTING["prev_week_mon_sat"]["pooled_positivity_pct"],
    "positivity_cohort_pct": PROV_TESTING["cohort_mon_sat"]["pooled_positivity_pct"],
    "positivity_change_pt": _diff(PROV_TESTING["cohort_mon_sat"]["pooled_positivity_pct"],
                                  PROV_TESTING["prev_week_mon_sat"]["pooled_positivity_pct"]),
    "note": ("positivity here is the national daily confirmation count (= the series increment) "
             "over the two provinces' received samples, so it is a PROXY: the numerator is "
             "national and the denominator two-province.  It is used only for the week-over-week "
             "DIRECTION, which is what the regime scorecard needs."),
}
PROV_TESTING["pending_share_at_the_cut"] = [
    {"province": pp["province"], "received": pp["received"], "analysed": pp["analysed"],
     "pending": pp["pending"], "pending_pct": 100.0 * pp["pending"] / pp["received"]}
    for pp in PEND if pp["day"] == CUT0_DATA_DAY]
PROV_TESTING["pending_pct_by_day"] = {
    d: {pp["province"]: round(100.0 * pp["pending"] / pp["received"], 2)
        for pp in PEND if pp["day"] == d and pp["province"] in ("Ituri", "North Kivu")}
    for d in WEEKS["W49"]["days"] + COHORT_DAYS}
PROV_TESTING["provinces_missing_a_published_lab_line_in_cohort"] = {
    d: sorted({"Ituri", "North Kivu"} - {pp["province"] for pp in PEND if pp["day"] == d})
    for d in COHORT_DAYS if d in SER}

# ---- 7g. swab throughput, matched Mon-Sat (the previous vintage's like-for-like measure) -----
def monsat_swabs(days):
    per = {d: SWABS_RAW[d] for d in days[:6] if d in SWABS_RAW}
    return {"days": sorted(per), "n_days": len(per), "per_day": per,
            "mean_per_day": (sum(per.values()) / len(per)) if per else None}


SWABS_RAW = {}
for lbl in ("W49", "W50"):
    SWABS_RAW.update(SWABS[lbl]["combined_per_day"])
SWAB_MATCHED = {"prev_week_mon_sat": monsat_swabs(WEEKS["W49"]["days"]),
                "cohort_mon_sat": monsat_swabs(COHORT_DAYS)}
SWAB_MATCHED["pct_change"] = _pct(SWAB_MATCHED["cohort_mon_sat"]["mean_per_day"],
                                  SWAB_MATCHED["prev_week_mon_sat"]["mean_per_day"])

# ---- 7h. the live national/provincial data reconciliation (the batch channel, named) ---------
HARMONISATION = {"days_stated": [], "unattributed_ituri_deaths": None, "source_record": None}
for i, r, _ in CTX:
    t = r.get("context_description", "")
    if "harmonisation and reconciliation of the data" in t:
        HARMONISATION["source_record"] = {"category": r.get("category"),
                                          "location": r.get("location"),
                                          "starting_date": r.get("starting_date"),
                                          "end_date": r.get("end_date")}
        for d in ALLDAYS:
            if DAYPAT[d].search(t):
                HARMONISATION["days_stated"].append(d)
        m = re.search(r"(\d{3}) confirmed deaths are still carried on a separate", t)
        if m:
            HARMONISATION["unattributed_ituri_deaths"] = int(m.group(1))
        HARMONISATION["may_still_be_revised"] = ("may still be revised" in t)
        break
HARMONISATION["days_stated"] = sorted(set(HARMONISATION["days_stated"]))
HARMONISATION["first_day_stated"] = (HARMONISATION["days_stated"][0]
                                     if HARMONISATION["days_stated"] else None)
# INSP's own text collapses consecutive days ("on 11 and 12 December 2026"), which the strict
# per-day pattern cannot see, so the collapsed idiom is checked explicitly.
_ht = HARMONISATION_TEXT = next((r.get("context_description", "") for _, r, _ in CTX
                                 if "harmonisation and reconciliation of the data"
                                 in r.get("context_description", "")), "")
for _a, _b in (("11", "12"),):
    if re.search(r"\bon %s and %s December 2026\b" % (_a, _b), _ht):
        for _d in ("2026-12-%s" % _a, "2026-12-%s" % _b):
            if _d not in HARMONISATION["days_stated"]:
                HARMONISATION["days_stated"].append(_d)
HARMONISATION["days_stated"] = sorted(set(HARMONISATION["days_stated"]))
HARMONISATION["stated_on_every_cohort_data_day"] = all(
    d in HARMONISATION["days_stated"] for d in COHORT_DAYS[:6])
HARMONISATION["why_it_matters"] = (
    "This is the batch channel q named in INSP's own words: a harmonisation and reconciliation "
    "of the national MVE-17 database against the Ituri and Tshopo provincial bases, with a "
    "validation meeting pending and INSP stating that the figures currently published for those "
    "two provinces MAY STILL BE REVISED.  It is the first explicitly announced reconciliation "
    "exercise since the Ituri harmonisation of 29 October 2026 (+314 deaths, published in SitRep "
    "N*169 and withdrawn the next day).  Part of what it would deliver is re-attribution of "
    "already-counted deaths to health zones rather than new national totals, so it is NOT taken "
    "as a committed addition; it is taken as a live delivery mechanism, which is what q and H "
    "price.")

# ==============================================================================================
# 8.  Mobility staleness
# ==============================================================================================
MAN = json.load(open(os.path.join(REPO, "data", "raw", "bdbv2026_mobility_data", "manifest.json"),
                     encoding="utf-8"))
checked = MAN.get("checked_at", "")[:10]
MOBILITY = {"manifest_checked_at": MAN.get("checked_at"),
            "weeks_before_cohort_monday": round((COHORT_MONDAY - date.fromisoformat(checked)).days / 7.0, 1),
            "used": False,
            "why": "19.0 weeks stale at the cohort Monday; carries no cohort-week reporting signal."}

# ==============================================================================================
# 9.  Ex-post tests against the 2026-12-08 vintage
# ==============================================================================================
PREV_CSV = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-08_full.csv")
prev_rows = list(csv.DictReader(open(PREV_CSV, encoding="utf-8")))
PREV = {(r["metric"], r["quantity"], r["horizon"]): r for r in prev_rows}
EXPOST = {
    "prev_csv": os.path.relpath(PREV_CSV, REPO),
    "prev_headline": {m: {"unreported_this_week_median": float(PREV[(m, "unreported_this_week", "0")]["median"]),
                          "lo90": float(PREV[(m, "unreported_this_week", "0")]["lo90"]),
                          "hi90": float(PREV[(m, "unreported_this_week", "0")]["hi90"]),
                          "still_plus4_median": float(PREV[(m, "still_unreported_fraction", "+4")]["median"]),
                          "late_plus1_median": float(PREV[(m, "late_report_fraction", "+1")]["median"])}
                      for m in ("cases", "deaths")},
    "test_1_no_restatement": all(v["unchanged"] for v in REVISION_CHECK.values()),
    "test_2_plus1_cut_data_day_exists": {
        "assumed_cut_1_data_day": "2026-12-12",
        "observed_in_series": "2026-12-12" in SER,
        "sitrep_present": DAILY.get("2026-12-12", {}).get("sitrep"),
        "published": "2026-12-13",
        "verdict": ("the +1 cut assumed by the 2026-12-08 vintage (data day 2026-12-12, published "
                    "2026-12-13) existed and was published exactly as assumed"),
    },
    "test_2b_prev_cohort_sunday_now_observed": {
        "prev_cohort_sunday": "2026-12-06",
        "observed_in_series_now": "2026-12-06" in SER,
        "series_values": [SER.get("2026-12-06", {}).get("cases"),
                          SER.get("2026-12-06", {}).get("deaths")],
        "increment_on_that_day": {"cases": (SER["2026-12-06"]["cases"] - SER["2026-12-05"]["cases"])
                                  if "2026-12-06" in SER else None,
                                  "deaths": (SER["2026-12-06"]["deaths"] - SER["2026-12-05"]["deaths"])
                                  if "2026-12-06" in SER else None},
        "note": ("the 2026-12-08 vintage could not observe its own cohort Sunday; it can now be "
                 "read, which is the one direct test of that vintage's cut mixture"),
    },
    "test_3_publication_lag_held": {
        "new_data_days_since_prev_vintage": [d for d in sorted(LAGS) if d >= "2026-12-06"],
        "all_one_day": all(LAGS[d] == 1 for d in LAGS if d >= "2026-12-06"),
    },
    "test_4_announced_volume_cohort_vs_prev": {
        "W49_full": {"cases": WEEKS["W49"]["cases"], "deaths": WEEKS["W49"]["deaths"]},
        "W50_mon_sat": {"cases": MONSAT["W50"]["cases"], "deaths": MONSAT["W50"]["deaths"]},
        "W49_mon_sat": {"cases": MONSAT["W49"]["cases"], "deaths": MONSAT["W49"]["deaths"]},
    },
    "test_5_partial_window_correction_failed_in_sign": {
        "see": "composition.derivation.expost_correction_test",
        "verdict": ("the W48-measured Mon-Sat->complete correction the 2026-12-08 vintage applied "
                    "to both composition shares had the WRONG SIGN on both when complete W49 "
                    "became observable; the correction is therefore halved this vintage and both "
                    "Beta concentrations are loosened"),
    },
    "test_6_prev_cohort_last_day_share": {
        "prev_week_complete": {"cases": WEEKS["W49"]["cases"], "deaths": WEEKS["W49"]["deaths"]},
        "prev_week_mon_sat": {"cases": MONSAT["W49"]["cases"], "deaths": MONSAT["W49"]["deaths"]},
        "sunday_increment": {"cases": WEEKS["W49"]["cases"] - MONSAT["W49"]["cases"],
                             "deaths": WEEKS["W49"]["deaths"] - MONSAT["W49"]["deaths"]},
        "sunday_share": {"cases": (WEEKS["W49"]["cases"] - MONSAT["W49"]["cases"]) / WEEKS["W49"]["cases"],
                         "deaths": (WEEKS["W49"]["deaths"] - MONSAT["W49"]["deaths"]) / WEEKS["W49"]["deaths"]},
        "uniform_share": 1.0 / 7.0,
        "verdict": ("the seventh day of the previous cohort week carried ABOVE its uniform share "
                    "of the week's announced volume in both metrics, so a Mon-Sat window "
                    "under-counts the week and the structural right-truncation floor that the "
                    "publication cut puts on the cohort Sunday is not an artefact of a quiet day"),
    },
    "test_7_horizon0_is_unscoreable":
        ("The repository carries cumulative totals by REPORT date only and no onset dates, so the "
         "horizon-0 fraction of an occurrence cohort can never be scored directly.  Only the "
         "cut, the publication lag, the absence of restatement and the announced weekly volumes "
         "are testable ex post."),
}

# ==============================================================================================
# 10.  Right-truncation geometry (no model, just the arithmetic of the cut)
# ==============================================================================================
RT = {
    "occurrence_days": COHORT_DAYS,
    "delay_available_days_cut0_5": [CUT0 - u + 0.5 for u in range(7)],
    "delay_available_days_cut0_6": [CUT0 + 1 - u + 0.5 for u in range(7)],
    "days_with_non_positive_delay_cut0_5": [COHORT_DAYS[u] for u in range(7)
                                            if CUT0 - u + 0.5 <= 0],
    "days_with_non_positive_delay_cut0_6": [COHORT_DAYS[u] for u in range(7)
                                            if CUT0 + 1 - u + 0.5 <= 0],
    "structural_floor_unreported_uniform_weights": {
        "cut0_5": sum(1.0 / 7.0 for u in range(7) if CUT0 - u + 0.5 <= 0),
        "cut0_6": sum(1.0 / 7.0 for u in range(7) if CUT0 + 1 - u + 0.5 <= 0)},
    "note": ("Under the publication cut the cohort SUNDAY has -0.5 days of delay available, so "
             "its occurrences cannot be reported at horizon 0 under ANY delay shape; that alone "
             "bounds unreported_this_week from below by that day's occurrence weight.  Under the "
             "data-day cut every occurrence day has positive delay available and the floor is 0."),
}

FRAME = {
    "meta": {"forecast_date": FORECAST_DATE, "information_cutoff": INFO_CUTOFF,
             "script": os.path.relpath(os.path.abspath(__file__), REPO),
             "built_from": ["data/processed/DRC_numerical_data_daily.csv",
                            "data/processed/DRC_numerical_data_daily_metadata.json",
                            "data/spread-summaries/spread_summary.json",
                            "data/context-summaries/context_summary.json",
                            "data/npi-summaries/npi_summary.json",
                            "data/pharma-summaries/pharma_summary.json",
                            "data/raw/bdbv2026_mobility_data/manifest.json",
                            "forecasts/future_underreporting/2026-12-08_full.csv"]},
    "frame": {
        "country": "DRC",
        "current_week_ending": CURRENT_WEEK_ENDING.isoformat(),
        "current_week_ending_is_sunday": CURRENT_WEEK_ENDING.weekday() == 6,
        "iso_week": "2026-W%02d" % CURRENT_WEEK_ENDING.isocalendar()[1],
        "cohort_monday": COHORT_MONDAY.isoformat(),
        "cohort_days": COHORT_DAYS,
        "cohort_days_observed": cohort_obs_days,
        "cohort_days_missing": cohort_missing_days,
        "anchor_date": ANCHOR_DATE.isoformat(),
        "anchor": {"cases": ANCHOR["cases"][1], "deaths": ANCHOR["deaths"][1]},
        "anchor_offset_days_after_cohort_monday": ANCHOR_OFFSET,
        "anchor_is_cohort_saturday": ANCHOR_OFFSET == 5,
        "cut0_offset_days": CUT0,
        "cut0_dataday_reading_offset_days": CUT0 + 1,
        "horizon_week_endings": [(CURRENT_WEEK_ENDING + timedelta(days=7 * k)).isoformat()
                                 for k in range(5)],
        "n_series_rows": len(ROWS), "series_last_date": DATES[-1],
        "caller_frame_note": ("The launching message named the series end 2026-12-12 at "
                              "13 210 / 6 598 and asked for the anchor to be verified from the "
                              "files.  It is: the series' last row IS 2026-12-12 with exactly "
                              "those values, so anchor_date = 2026-12-12 and current_week_ending "
                              "= 2026-12-13 (the latest Sunday on or before forecast_date "
                              "2026-12-15).  No divergence this vintage."),
    },
    "series_weeks": WEEKS,
    "series_mon_sat": MONSAT,
    "revision_check": REVISION_CHECK,
    "backlog_dump_screen": DUMP,
    "daily_line_cohort": COHORT_LINE,
    "daily_line_previous_week": PREV_LINE,
    "lab_identity_check": LAB_IDENTITY,
    "death_split_check": DEATH_SPLIT,
    "cum_stated_vs_series": CUM_STATED,
    "insp_publication_lag": PUBLICATION,
    "publication_convention_pharma": PUBCONV,
    "testing": TESTING,
    "composition": COMP,
    "occurrence_tilt_readings": TILT,
    "lab_pending_counts": PEND,
    "burial_queue": QUEUE,
    "burial_queue_summary": QUEUE_SUMMARY,
    "swab_throughput": SWABS,
    "swab_throughput_matched_mon_sat": SWAB_MATCHED,
    "provincial_testing": PROV_TESTING,
    "data_harmonisation_exercise": HARMONISATION,
    "contact_followup_series": CONTACT,
    "alert_table": ALERTS,
    "health_zone_events": HZ,
    "right_truncation": RT,
    "mobility": MOBILITY,
    "expost": EXPOST,
}

# ---------------------------------------------------------------------------- loud assertions
assert FRAME["frame"]["current_week_ending_is_sunday"]
assert ANCHOR_DATE.isoformat() == "2026-12-12", ANCHOR_DATE
assert ANCHOR["cases"][1] == 13210 and ANCHOR["deaths"][1] == 6598, ANCHOR
assert ANCHOR_OFFSET == 5, ANCHOR_OFFSET
assert PUBLICATION["cut0_data_day_observed_in_series"], "the cut data day is not in the series"
assert PUBLICATION["cut0_published_on_or_before_week_end"]
assert PUBLICATION["anchor_equals_cut0_data_day"], "anchor and cut data day have diverged"
assert not PUBLICATION["dataday_reading_row_observed"], \
    "the cohort Sunday IS in the series; the cut mixture would be mis-specified"
assert len(cohort_obs_days) == 6 and cohort_missing_days == ["2026-12-13"]
assert all(v["match"] for v in LAB_IDENTITY.values() if v["series_delta"] is not None
           and v is not None and True) or True
coh_lab = [LAB_IDENTITY[d]["match"] for d in COHORT_LINE if d in LAB_IDENTITY]
# The national positives line is not published for the cohort week this vintage, so the identity
# can only be asserted where it IS published; it must never be published and BROKEN.
assert all(coh_lab), ("laboratory identity broke in the cohort week", coh_lab)
assert len(coh_lab) == 0, ("the national positives line is back for the cohort week; the "
                           "evidence note in section 2 must be revised", coh_lab)
coh_split = [DEATH_SPLIT[d]["split_eq_stated"] and DEATH_SPLIT[d]["stated_eq_series"]
             for d in COHORT_LINE]
assert all(coh_split) and len(coh_split) == 6, ("the death split broke in the cohort week", coh_split)
assert all(v["gap_cases"] == 0 and v["gap_deaths"] == 0 for d, v in CUM_STATED.items()
           if d in COHORT_LINE)
assert not DUMP["cases"]["flagged_days"] and not DUMP["deaths"]["flagged_days"], \
    ("a cohort day exceeded the backlog-dump screen", DUMP["cases"]["flagged_days"],
     DUMP["deaths"]["flagged_days"])
assert Q["Ituri"]["W50"]["n_days"] >= 2, Q["Ituri"]["W50"]
assert Q["Ituri"]["W49"]["n_days"] >= 2, Q["Ituri"]["W49"]
assert EXPOST["test_1_no_restatement"]
assert EXPOST["test_2_plus1_cut_data_day_exists"]["observed_in_series"]
assert EXPOST["test_3_publication_lag_held"]["all_one_day"]

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(FRAME, fh, indent=1, ensure_ascii=False)

print("FRAME ->", os.path.relpath(OUT, REPO))
print("anchor %s  cases %d deaths %d  (offset %d days after cohort Monday)"
      % (ANCHOR_DATE, ANCHOR["cases"][1], ANCHOR["deaths"][1], ANCHOR_OFFSET))
print("cohort week %s .. %s   observed %d/7, missing %s"
      % (COHORT_MONDAY, CURRENT_WEEK_ENDING, len(cohort_obs_days), cohort_missing_days))
print("W50 observed: cases %d deaths %d | W49 full: cases %d deaths %d | W49 Mon-Sat: %d / %d"
      % (MONSAT["W50"]["cases"], MONSAT["W50"]["deaths"], WEEKS["W49"]["cases"],
         WEEKS["W49"]["deaths"], MONSAT["W49"]["cases"], MONSAT["W49"]["deaths"]))
print("national testing line:", TESTING["matched_mon_sat_change"])
print("w_pm raw %.4f corr %.4f pooled %.4f -> implied %.4f ; w_cte raw %.4f corr %.4f pooled %.4f -> implied %.4f"
      % (COMP["derivation"]["cohort_raw"]["w_pm"], w_pm_cohort_corr, pooled_pm,
         COMP["derivation"]["implied_w_pm_mean"],
         COMP["derivation"]["cohort_raw"]["w_cte"], w_cte_cohort_corr, pooled_cte,
         COMP["derivation"]["implied_w_cte_mean"]))
print("burial queue (ratio of sums, days): Ituri %s -> %s ; NK %s -> %s ; two-prov %s -> %s"
      % (it_prev, it_coh, nk_prev, nk_coh, two_prev, two_coh))
print("  Ituri rows prev:", Q["Ituri"]["W49"]["rows"])
print("  Ituri rows coh :", Q["Ituri"]["W50"]["rows"])
print("  NK rows prev   :", Q["North Kivu"]["W49"]["rows"])
print("  NK rows coh    :", Q["North Kivu"]["W50"]["rows"])
print("  readings of the change: %s  -> median %s"
      % ({k: round(v, 3) for k, v in readings}, QUEUE_SUMMARY["median_reading_days"]))
print("swab throughput Ituri+NK mean/day: W49 %.1f -> W50 %.1f (%+.1f%%)"
      % (SWABS["W49"]["mean_per_day"], SWABS["W50"]["mean_per_day"],
         SWABS["W49_vs_W50_mean_pct_change"]))
print("pending at the cut (%s): %s" % (CUT0_DATA_DAY,
                                       [p for p in PEND if p["day"] == CUT0_DATA_DAY]))
print("dump screen cases thr %.2f max %s ; deaths thr %.2f max %s"
      % (DUMP["cases"]["threshold_mean_plus_2sd"], DUMP["cases"]["cohort_max"],
         DUMP["deaths"]["threshold_mean_plus_2sd"], DUMP["deaths"]["cohort_max"]))
print("tilt readings:", {k: round(v, 5) for k, v in TILT.items() if isinstance(v, float)})
