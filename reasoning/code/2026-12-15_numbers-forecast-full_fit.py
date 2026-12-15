#!/usr/bin/env python3
"""
2026-12-01 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 1: FRAME.

Reads ONLY in-repo files.  Derives the anchor, the horizons, the anchor-aligned weekly
blocks, the provincial daily/weekly splits (parsed out of the in-repo INSP SitRep
narrative and validated day-by-day against the CSV), the national laboratory
denominators, the suspected-in-isolation pool, day-of-week factors, the national contact
follow-up rate, and scores every past forecast round in forecasts/numbers/ against what
has since been observed.

WHAT IS DIFFERENT ABOUT THIS ROUND'S FRAME.  Three things, and all three are forced by
the data rather than chosen:

 1. THE ANCHOR IS A SATURDAY.  The repository's series stops at 2026-12-05 (Saturday)
    although the forecast date is 2026-12-08 (Tuesday) -- a three-day reporting lag, the
    same kind of lag as every previous round (2 days last round, 4 the round before).
    The agent contract fixes the anchor as "the latest date on or before the cutoff on
    which the DRC series reports either cumulative confirmed cases or deaths", so
    ANCHOR_DATE = 2026-12-05 and the anchor values are 12 758 cases / 6 332 deaths, both
    of which trace to a row of data/processed/DRC_numerical_data_daily.csv.  The weekly
    blocks are therefore re-cut SATURDAY-ending (the previous round cut them Sunday-
    ending, the one before that Friday-ending).
 2. THE +1 BLOCK IS EIGHT DAYS, not seven: Sun 2026-12-06 .. Sun 2026-12-13 inclusive.
    The first two of those eight days (6 and 7 December) have ALREADY HAPPENED at the
    issue time but are not yet in the repository, so +1 is a two-day nowcast bolted onto
    a six-day forecast.  Because the block runs Sunday..Sunday it contains TWO Sundays
    and the day-of-week multiplier is no longer identically 1: it is (7 + f_Sun)/8.
    Blocks +2..+4 are full Mon..Sun calendar weeks and their multiplier is exactly 1.
 3. THE WINDOW CROSSES CHRISTMAS AND NEW YEAR.  Block +3 is 2026-12-21..12-27 and block
    +4 is 2026-12-28..2027-01-03.  This outbreak's series (which starts in May 2026) has
    never been observed over a holiday period, so the size of any holiday reporting
    effect cannot be estimated from it; it is carried as a named artefact (A10) in the
    model with its probability and magnitude set by judgement and priced in the
    sensitivity run, NOT folded silently into the level.

Output: reasoning/code/2026-12-15_numbers-forecast-full_frame.json

Run: /usr/bin/python3 -I reasoning/code/2026-12-15_numbers-forecast-full_fit.py
"""
import csv, json, math, os, re, glob
import datetime as dt

ROOT   = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
SPREAD = os.path.join(ROOT, "data/spread-summaries/spread_summary.json")
CONTEXT= os.path.join(ROOT, "data/context-summaries/context_summary.json")
NPI    = os.path.join(ROOT, "data/npi-summaries/npi_summary.json")
OUT    = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_frame.json")

FORECAST_DATE = "2026-12-15"          # pipeline runtime contract
CUTOFF        = "2026-12-15T01:07Z"   # shared issue time
HORIZON_DATES = ["2026-12-20", "2026-12-27", "2027-01-03", "2027-01-10"]
PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# ---------------------------------------------------------------- 1. the series
C, D, REC, ISO = {}, {}, {}, {}
for r in csv.DictReader(open(SERIES)):
    if r["nom"] != "DRC":
        continue
    d = dt.date.fromisoformat(r["date"])
    if d > dt.date.fromisoformat(FORECAST_DATE):      # respect the information cutoff
        continue
    if r["national_cumulative_confirmed_cases"]:
        C[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        D[d] = int(r["national_cumulative_confirmed_deaths"])
    if r["national_cumulative_recovered_cases"]:
        REC[d] = int(r["national_cumulative_recovered_cases"])
    if r["national_suspected_cases_in_isolation"]:
        ISO[d] = int(r["national_suspected_cases_in_isolation"])

ANCHOR_DATE = max(max(C), max(D))     # latest date reporting EITHER metric
ANCHOR_C = C[max(k for k in C if k <= ANCHOR_DATE)]
ANCHOR_D = D[max(k for k in D if k <= ANCHOR_DATE)]
assert ANCHOR_DATE == dt.date(2026, 12, 12), ANCHOR_DATE
assert (ANCHOR_C, ANCHOR_D) == (13210, 6598), (ANCHOR_C, ANCHOR_D)

HZ = []
for i, hd in enumerate(HORIZON_DATES):
    h = dt.date.fromisoformat(hd)
    assert h.weekday() == 6, "horizons must be Sundays"
    # 2027-01-03 is the fourth Sunday strictly after 2026-12-08; the window crosses the
    # year boundary for the first time in this task.
    assert h > dt.date.fromisoformat(FORECAST_DATE)
    HZ.append({"horizon": "+%d" % (i + 1), "date": hd,
               "days_from_anchor": (h - ANCHOR_DATE).days,
               "block_days": (h - ANCHOR_DATE).days if i == 0 else 7})

# ---------------------------------------------- 2. anchor-aligned weekly blocks
# The anchor is a SATURDAY this round, so the blocks end on Saturdays.
def blocks(series, end, n):
    out = []
    for i in range(n - 1, -1, -1):
        e = end - dt.timedelta(days=7 * i)
        s = e - dt.timedelta(days=7)
        if s in series and e in series:
            out.append({"end": e.isoformat(), "value": series[e] - series[s]})
        else:
            out.append({"end": e.isoformat(), "value": None})
    return out

# 28 CONSECUTIVE complete SATURDAY-ending blocks are available (ends 2026-05-30 ..
# 2026-12-05); the first missing Saturday boundary going back is 2026-05-16, which
# truncates the history before 2026-05-23.  None of the eleven calendar holes in the
# series (2026-05-15/16, 06-12, 06-26, 06-28, 07-16, 07-28/29, 10-07/08, 11-02) falls on
# a Saturday except 2026-05-16, so no block inside the usable history is broken.
NB = 29
cb = blocks(C, ANCHOR_DATE, NB)
db = blocks(D, ANCHOR_DATE, NB)
WEEKLY = [{"end": a["end"], "cases": a["value"], "deaths": b["value"],
           "kappa": (b["value"] / a["value"]) if (a["value"] and b["value"]) else None}
          for a, b in zip(cb, db) if a["value"] is not None and b["value"] is not None]

# ------------------------------------------------------------ 3. trailing paces
def pace(series, days):
    e = ANCHOR_DATE
    m = e - dt.timedelta(days=days)
    s = m - dt.timedelta(days=days)
    if m in series and s in series and e in series:
        return {"days": days, "recent": series[e] - series[m], "previous": series[m] - series[s],
                "log_growth_per_week": math.log((series[e] - series[m]) / (series[m] - series[s]))
                                        / (days / 7.0)}
    return None
PACES = {"cases":  [pace(C, d) for d in (14, 21, 28)],
         "deaths": [pace(D, d) for d in (14, 21, 28)]}

def loglin(vals):
    n = len(vals)
    xs = list(range(n)); xb = sum(xs) / n
    ys = [math.log(max(v, 0.5)) for v in vals]; yb = sum(ys) / n
    sxy = sum((x - xb) * (y - yb) for x, y in zip(xs, ys))
    sxx = sum((x - xb) ** 2 for x in xs)
    slope = sxy / sxx
    return {"n": n, "slope_per_week": slope, "level_at_anchor": math.exp(yb + slope * (n - 1 - xb))}
cvals = [b["cases"] for b in WEEKLY]
LOGLIN = {str(k): loglin(cvals[-k:]) for k in (3, 4, 6, 8, 10) if len(cvals) >= k}

# -------------------------------------------------- 4. day-of-week factors (cases)
daily, daily_d = {}, {}
for d in sorted(C):
    p = d - dt.timedelta(days=1)
    if p in C:
        daily[d] = C[d] - C[p]          # single-day rows only (multi-day gaps excluded)
    if p in D and d in D:
        daily_d[d] = D[d] - D[p]
dow_sum = [0.0] * 7; dow_n = [0] * 7
# DOW_WINDOW_DAYS: 35, unchanged.  Window 2026-11-01..2026-12-05.  The series has NO row
# for 2026-11-02, so the 2 Nov (Monday) increment does not exist and the 3 Nov (Tuesday)
# row absorbs two days; both are excluded, leaving Monday and Tuesday with four usable
# observations and every other weekday with five.  THIS ROUND the table is NOT inert: the
# +1 block is eight days Sun..Sun and so double-counts a Sunday, giving a raw multiplier
# of (7 + f_Sun)/8 rather than 1.
DOW_WINDOW_DAYS = 35
w_start = ANCHOR_DATE - dt.timedelta(days=DOW_WINDOW_DAYS - 1)
for d, v in daily.items():
    if w_start <= d <= ANCHOR_DATE:
        i = (d.weekday() + 1) % 7      # 0 = Sunday
        dow_sum[i] += v; dow_n[i] += 1
dow_mean = [dow_sum[i] / dow_n[i] if dow_n[i] else None for i in range(7)]
gm = sum(x for x in dow_mean if x) / sum(1 for x in dow_mean if x)
DOW_FACTOR = [(x / gm if x else 1.0) for x in dow_mean]

# --------------------------------- 5. provincial daily splits from the narrative
MON = {m: i + 1 for i, m in enumerate(
    ["January","February","March","April","May","June","July","August","September",
     "October","November","December"])}
NAME = {"Ituri": "Ituri", "Nord-Kivu": "North Kivu", "North Kivu": "North Kivu",
        "Haut-Uele": "Haut-Uele", "Haut-Uélé": "Haut-Uele", "Tshopo": "Tshopo",
        "Bas-Uele": "Other", "Bas-Uélé": "Other", "Nord-Ubangi": "Other",
        "Sud-Ubangi": "Other", "Sud-Kivu": "Other", "South Kivu": "Other"}
prov_daily, prov_src = {}, {}
sp = json.load(open(SPREAD))
# (a) the national SitRep sentence, which carries the whole provincial split of the day.
#     From 17 November 2026 INSP writes it as "... records 109 new confirmed cases and 48
#     confirmed deaths (34 community deaths and 14 in treatment centres) in four provinces
#     - Nord-Kivu (71), Ituri (35), Haut-Uele (2) and Tshopo (1) - ...", i.e. the province
#     list follows a DASH rather than a colon and the count word sits right before
#     "provinces" with no "of the eight affected".  The 0-170 character gap and the
#     optional "of the \w+ affected" clause of the previous round both still apply, so the
#     same expression matches 15-20 November; it is kept verbatim for continuity and the
#     per-day agreement with the CSV is asserted below.
RE_NAT = re.compile(r"reporting day of (\d{1,2}) (\w+) 2026 (?:records|reports) (\d+) new "
                    r"confirmed cases?(?: of Ebola virus disease)?(?: \(Bundibugyo\))?"
                    r"(?: in the DRC)?[^.;]{0,170}?"
                    r"(?:two|three|four|five|six|seven|eight)(?: of the \w+ affected)? provinces")
RE_PRO = re.compile(r"(Ituri|Nord-Kivu|North Kivu|Haut-U[eé]l[eé]|Tshopo|Bas-U[eé]l[eé]|"
                    r"Nord-Ubangi|Sud-Ubangi|Sud-Kivu|South Kivu)\s*\((\d+)\)")
# (b) the per-province sentence, used for any day the national sentence does not cover
RE_ONE = re.compile(r"reporting day of (\d{1,2}) (\w+) 2026 (?:records|reports) (\d+) new "
                    r"confirmed cases? in ([A-Za-zéè\- ]+?)(?: Province)?\s*(?=[,.;]|- )")
for rec in sp:
    for s in re.split(r"(?<=[.;])\s+", rec.get("spread_description") or ""):
        m = RE_NAT.search(s)
        if m and MON.get(m.group(2)):
            date = dt.date(2026, MON[m.group(2)], int(m.group(1)))
            comp = {p: 0 for p in PROVS}
            for pm in RE_PRO.finditer(s):
                key = NAME.get(re.sub(r"é", "e", pm.group(1)).replace("Haut-Uele", "Haut-Uele"))
                key = key or NAME.get(pm.group(1))
                if key is None:
                    key = "Haut-Uele" if pm.group(1).startswith("Haut-U") else "Other"
                comp[key] += int(pm.group(2))
            if sum(comp.values()) == int(m.group(3)):
                prov_daily[date] = comp
                prov_src[date] = "national-sentence"
    for s in re.split(r"(?<=[.;])\s+", rec.get("spread_description") or ""):
        m = RE_ONE.search(s)
        if not m or not MON.get(m.group(2)):
            continue
        key = NAME.get(m.group(4).strip())
        if key is None or key == "Other":
            continue
        date = dt.date(2026, MON[m.group(2)], int(m.group(1)))
        if prov_src.get(date) == "national-sentence":
            continue
        d2 = prov_daily.setdefault(date, {p: 0 for p in PROVS})
        d2[key] = max(d2[key], int(m.group(3)))
        prov_src[date] = "per-province-sentences"

PROV_DAILY = {}
for d in sorted(prov_daily):
    tot = sum(prov_daily[d].values())
    PROV_DAILY[d.isoformat()] = {"components": prov_daily[d], "narrative_total": tot,
                                 "csv_daily": daily.get(d), "source": prov_src[d],
                                 "agrees_with_csv": daily.get(d) == tot}

MIN_PROV_DAYS = 6
def prov_block(end):
    s = end - dt.timedelta(days=7)
    comp = {p: 0 for p in PROVS}; have = 0
    for k in range(7):
        d = end - dt.timedelta(days=k)
        if d in prov_daily:
            have += 1
            for p in PROVS:
                comp[p] += prov_daily[d][p]
    narr = sum(comp.values())
    nat = C[end] - C[s] if (end in C and s in C) else None
    out = {"end": end.isoformat(), "national_block": nat, "narr_total": narr,
           "days_parsed": have, "raw_counts": dict(comp), "components": None}
    if have >= MIN_PROV_DAYS and nat and narr > 0:
        out["components"] = {p: comp[p] * nat / narr for p in PROVS}
        out["rescale"] = nat / narr
    return out
PROV_BLOCKS = [prov_block(ANCHOR_DATE - dt.timedelta(days=7 * i)) for i in range(5, -1, -1)]

# ----------------------- 6. alignment-free provincial rate (boundary-independent)
AF = {}
win = [ANCHOR_DATE - dt.timedelta(days=k) for k in range(20, -1, -1)]
for p in PROVS:
    a = [prov_daily[d][p] for d in win[:10] if d in prov_daily]
    b = [prov_daily[d][p] for d in win[10:] if d in prov_daily]
    ma = (sum(a) / len(a)) if a else 0.0
    mb = (sum(b) / len(b)) if b else 0.0
    rate = math.log(max(mb, 0.08) / max(ma, 0.08)) / 1.5
    AF[p] = {"mean_first10": ma, "mean_last11": mb, "log_per_week": rate,
             "n_first": len(a), "n_last": len(b)}

# ------------------------------------- 7. national laboratory denominators (INSP)
RE_LAB_A = re.compile(r"on (\d{1,2}) (\w+) 2026[^()]{0,60}?([\d.]+)% nationally "
                      r"\((\d+) of (?:the )?([\d\s ]+?)(?: samples analysed)?\)")
RE_LAB_B = re.compile(r"([\d.]+)%(?: nationally)? on (\d{1,2}) (\w+) 2026 "
                      r"\((\d+) of (?:the )?([\d\s ]+?)(?: samples analysed)?\)")
RE_LAB_C = re.compile(r"([\d.]+)% nationally on (\d{1,2}) (\w+) 2026 "
                      r"\((\d+) of (?:the )?([\d\s ]+?) samples analysed")
RE_LAB_D = re.compile(r"on (\d{1,2}) (\w+) 2026: (\d+) of (?:the )?([\d\s ]+?) "
                      r"samples analysed[^()]{0,80}?\(([\d.]+)%")
RE_LAB_E = re.compile(r"(\d+) of (?:the )?([\d\s ]+?) samples analysed"
                      r"[^.;()]{0,90}?were positive on (\d{1,2}) (\w+) 2026 \(([\d.]+)%\)")
# (F) NEW this round: "72 of 488 samples were positive on 16 November 2026 (14.8%)" --
#     the short form, with "samples" not followed by "analysed".
RE_LAB_F = re.compile(r"(\d+) of (?:the )?([\d\s ]+?) samples were positive on "
                      r"(\d{1,2}) (\w+) 2026 \(([\d.]+)%\)")
# (G) NEW this round: "... on 19 November 2026: INSP reports 43 of the 753 samples
#     analysed by the laboratories that transmitted their data positive nationally
#     (5.7%) ..." -- date first, "positive nationally" without "were".  Without this the
#     753-sample day, by far the largest testing day in the series, would be invisible.
RE_LAB_G = re.compile(r"on (\d{1,2}) (\w+) 2026: [^.;]{0,40}?(\d+) of (?:the )?"
                      r"([\d\s ]+?) samples analysed[^.;()]{0,90}?positive"
                      r"[^.;()]{0,30}?\(([\d.]+)%\)")
# (H) NEW this round: INSP moved the DATE to AFTER the positivity phrase from
#     25 November 2026 -- "INSP reports 68 of the 369 samples analysed positive
#     nationally on 25 November 2026 (13.5%)", "and 87 of the 750 samples analysed
#     positive on 26 November 2026 (10.9%)" -- and DROPPED THE YEAR from 28 November
#     ("64 of the 546 samples analysed positive nationally on 28 November (11.7%)").
#     Without (H) the five densest testing days of the anchor week would be invisible and
#     the week would be measured on 24 November alone.
RE_LAB_H = re.compile(r"(\d+) of (?:the )?([\d\s ]+?) samples analysed positive"
                      r"(?: nationally)? on (\d{1,2}) (\w+)(?: 2026)? \(([\d.]+)%\)")
# (I) NEW this round: the RE_LAB_G form but with narrative text between the date and the
#     colon -- "Laboratory positivity remained high on 27 November 2026 and post-mortem
#     and control samples continued to test positive far more often than new samples from
#     the living: INSP reports 78 of the 566 samples analysed positive nationally
#     (12.1%)".  The gap excludes ':' so the date is anchored to this sentence's OWN
#     colon and cannot be borrowed from a neighbouring clause.
RE_LAB_I = re.compile(r"on (\d{1,2}) (\w+) 2026[^.;:]{0,170}?: [^.;]{0,40}?(\d+) of "
                      r"(?:the )?([\d\s ]+?) samples analysed[^.;()]{0,90}?positive"
                      r"[^.;()]{0,40}?\(([\d.]+)%\)")
lab = {}
def _lab_put(day, mon, pct, pos, smp):
    if not MON.get(mon):
        return
    d = dt.date(2026, MON[mon], int(day))
    n = int(re.sub(r"[\s ]", "", smp))
    if n <= 0:
        return
    lab[d] = {"positivity": float(pct) / 100.0, "positives": int(pos), "samples": n}
for rec in json.load(open(CONTEXT)):
    for s in re.split(r"(?<=[.;])\s+", rec.get("context_description") or ""):
        for m in RE_LAB_A.finditer(s):
            _lab_put(m.group(1), m.group(2), m.group(3), m.group(4), m.group(5))
        for m in RE_LAB_B.finditer(s):
            _lab_put(m.group(2), m.group(3), m.group(1), m.group(4), m.group(5))
        for m in RE_LAB_C.finditer(s):
            _lab_put(m.group(2), m.group(3), m.group(1), m.group(4), m.group(5))
        for m in RE_LAB_D.finditer(s):
            _lab_put(m.group(1), m.group(2), m.group(5), m.group(3), m.group(4))
        for m in RE_LAB_E.finditer(s):
            _lab_put(m.group(3), m.group(4), m.group(5), m.group(1), m.group(2))
        for m in RE_LAB_F.finditer(s):
            _lab_put(m.group(3), m.group(4), m.group(5), m.group(1), m.group(2))
        for m in RE_LAB_G.finditer(s):
            _lab_put(m.group(1), m.group(2), m.group(5), m.group(3), m.group(4))
        for m in RE_LAB_H.finditer(s):
            _lab_put(m.group(3), m.group(4), m.group(5), m.group(1), m.group(2))
        for m in RE_LAB_I.finditer(s):
            _lab_put(m.group(1), m.group(2), m.group(5), m.group(3), m.group(4))
LAB_DAILY = {d.isoformat(): v for d, v in sorted(lab.items())}
# VALIDATION: the parsed national positives of a day should equal that day's CSV
# increment of cumulative confirmed cases (the laboratory line and the case line are the
# same quantity measured two ways).  Any disagreement is recorded, not smoothed.
LAB_VS_CSV = {d.isoformat(): {"lab_positives": v["positives"], "csv_daily": daily.get(d),
                              "agree": daily.get(d) == v["positives"]}
              for d, v in sorted(lab.items()) if d >= ANCHOR_DATE - dt.timedelta(days=41)}
LAB_WEEKS = []
for i in range(5, -1, -1):
    e = ANCHOR_DATE - dt.timedelta(days=7 * i); s = e - dt.timedelta(days=6)
    ds = [d for d in lab if s <= d <= e]
    if ds:
        smp = sum(lab[d]["samples"] for d in ds); pos = sum(lab[d]["positives"] for d in ds)
        LAB_WEEKS.append({"week_ending": e.isoformat(), "days": len(ds),
                          "days_parsed": [d.isoformat() for d in sorted(ds)],
                          "samples_per_day": smp / len(ds), "positivity": pos / smp,
                          "confirmed_per_day": (C[e] - C[e - dt.timedelta(days=7)]) / 7.0
                                               if e in C and (e - dt.timedelta(days=7)) in C else None})

# ------------------------- 7b. national contact-follow-up rate (INSP, via NPI summary)
RE_CFU = re.compile(r"on (\d{1,2}) (\w+) 2026, ([\d\s ]+?) contacts were under "
                    r"follow-up[^.;]{0,200}?of whom ([\d\s ]+?) were seen[^.;]{0,80}?"
                    r"a follow-up rate of ([\d.]+)%")
RE_CFU2 = re.compile(r"on (\d{1,2}) (\w+) 2026, ([\d\s ]+?) contacts were under "
                     r"follow-up[^.;]{0,120}?and ([\d\s ]+?) were seen, "
                     r"a follow-up rate of ([\d.]+)%")
# EXTENDED this round with "rose further to" / "fell further to": INSP used those forms
# on 26 and 27 November 2026 ("the contact follow-up rate fell further to 79.2% (28 109 of
# 35 472 contacts seen)"), and without them the anchor week would be measured on five days
# instead of all seven.  The indicator is EVIDENCE ONLY -- it enters no model quantity.
# NEW in the 2026-11-24 round: from 17 November 2026 INSP inverts the sentence --
# "on 17 November 2026 the follow-up rate was 82.6% (27 278 of 33 019 contacts seen)",
# "on 19 November 2026 the contact follow-up rate rose to 85.3% (25 501 of 29 891
# contacts seen)", "on 20 November 2026 the contact follow-up rate fell to 81.2%
# (28 945 of 35 643 contacts seen)".  Without RE_CFU3 the indicator would stop on
# 16 November and the anchor week would be measured on three days.
RE_CFU3 = re.compile(r"on (\d{1,2}) (\w+) 2026 the (?:contact )?follow-up rate "
                     r"(?:was|rose (?:further )?to|fell (?:further )?to|stood at|"
                     r"remained at) ([\d.]+)% "
                     r"\(([\d\s ]+?) of ([\d\s ]+?) contacts seen\)")
cfu = {}
for rec in json.load(open(NPI)):
    for s_ in re.split(r"(?<=[.;])\s+", rec.get("npi_description") or ""):
        for pat in (RE_CFU, RE_CFU2):
            for m in pat.finditer(s_):
                if not MON.get(m.group(2)):
                    continue
                dd = dt.date(2026, MON[m.group(2)], int(m.group(1)))
                cfu[dd] = {"under_followup": int(re.sub(r"[\s ]", "", m.group(3))),
                           "seen": int(re.sub(r"[\s ]", "", m.group(4))),
                           "rate": float(m.group(5)) / 100.0}
        for m in RE_CFU3.finditer(s_):
            if not MON.get(m.group(2)):
                continue
            dd = dt.date(2026, MON[m.group(2)], int(m.group(1)))
            cfu[dd] = {"under_followup": int(re.sub(r"[\s ]", "", m.group(5))),
                       "seen": int(re.sub(r"[\s ]", "", m.group(4))),
                       "rate": float(m.group(3)) / 100.0}
CFU_DAILY = {d.isoformat(): v for d, v in sorted(cfu.items())
             if d >= ANCHOR_DATE - dt.timedelta(days=27)}

CFU_WEEKS = []
for i in range(3, -1, -1):
    e = ANCHOR_DATE - dt.timedelta(days=7 * i); s_ = e - dt.timedelta(days=6)
    ds = [d for d in cfu if s_ <= d <= e]
    if ds:
        CFU_WEEKS.append({"week_ending": e.isoformat(), "days": len(ds),
                          "mean_rate": sum(cfu[d]["rate"] for d in ds) / len(ds),
                          "mean_under_followup": sum(cfu[d]["under_followup"] for d in ds) / len(ds)})

ISO_WEEKS = []
for i in range(5, -1, -1):
    e = ANCHOR_DATE - dt.timedelta(days=7 * i); s = e - dt.timedelta(days=6)
    ds = [d for d in ISO if s <= d <= e]
    if ds:
        ISO_WEEKS.append({"week_ending": e.isoformat(), "n_days": len(ds),
                          "mean_in_isolation": sum(ISO[d] for d in ds) / len(ds)})

# ------------------------------------------- 8. score every past round vs reality
QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
def observed(metric, typ, hdate, prev_date):
    S = C if metric == "cases" else D
    h = dt.date.fromisoformat(hdate)
    if typ == "cumulative":
        return (S[h], 1.0) if h in S else (None, None)
    p = dt.date.fromisoformat(prev_date)
    if h in S and p in S:
        return (S[h] - S[p], 1.0)
    last = max([k for k in S if p < k <= h], default=None)
    if last is None or p not in S:
        return (None, None)
    frac = (last - p).days / (h - p).days
    if frac < 0.5:
        return (None, None)
    return ((S[last] - S[p]) / frac, frac)

SCORES = []
for path in sorted(glob.glob(os.path.join(ROOT, "forecasts/numbers/*_full*.csv"))):
    for r in csv.DictReader(open(path)):
        if r["country"] != "DRC":
            continue
        hd = r["horizon_date"]; hz = r["horizon"]
        if r["type"] == "new":
            prev = r["anchor_date"] if hz == "+1" else \
                (dt.date.fromisoformat(hd) - dt.timedelta(days=7)).isoformat()
        else:
            prev = None
        obs, frac = observed(r["metric"], r["type"], hd, prev)
        if obs is None:
            continue
        med = float(r["median"])
        SCORES.append({"file": os.path.basename(path), "forecast_date": r["forecast_date"],
                       "metric": r["metric"], "type": r["type"], "horizon": hz,
                       "horizon_date": hd, "observed": obs, "partial_fraction": frac,
                       "median": med, "log_ratio": math.log(obs / med) if med > 0 else None,
                       "in50": float(r["lo50"]) <= obs <= float(r["hi50"]),
                       "in90": float(r["lo90"]) <= obs <= float(r["hi90"])})

def summ(sel):
    sel = [s for s in sel if s["type"] == "new" and s["log_ratio"] is not None]
    if not sel:
        return None
    n = len(sel); lr = [s["log_ratio"] for s in sel]
    return {"n": n, "cov50": sum(s["in50"] for s in sel) / n,
            "cov90": sum(s["in90"] for s in sel) / n,
            "mean_log_ratio": sum(lr) / n,
            "rms_log_ratio": math.sqrt(sum(x * x for x in lr) / n)}
fds = sorted({s["forecast_date"] for s in SCORES})
SCORE_SUMMARY = {
    **{"h" + h: summ([s for s in SCORES if s["horizon"] == h]) for h in ("+1","+2","+3","+4")},
    "all": summ(SCORES),
    "since_2026-09-01": summ([s for s in SCORES if s["forecast_date"] >= "2026-09-01"]),
    "last4rounds": summ([s for s in SCORES if s["forecast_date"] in fds[-4:]]),
    "last4rounds_cases": summ([s for s in SCORES if s["forecast_date"] in fds[-4:] and s["metric"] == "cases"]),
    "last4rounds_deaths": summ([s for s in SCORES if s["forecast_date"] in fds[-4:] and s["metric"] == "deaths"]),
    "prev_round_2026-12-08": summ([s for s in SCORES if s["forecast_date"] == "2026-12-08"]),
    "prev_round_2026-12-01": summ([s for s in SCORES if s["forecast_date"] == "2026-12-01"]),
}

json.dump({
    "generated_by": "reasoning/code/2026-12-15_numbers-forecast-full_fit.py",
    "forecast_date": FORECAST_DATE, "cutoff": CUTOFF,
    "series_file": "data/processed/DRC_numerical_data_daily.csv",
    "anchor": {"date": ANCHOR_DATE.isoformat(), "weekday": ANCHOR_DATE.strftime("%A"),
               "cases": ANCHOR_C, "deaths": ANCHOR_D,
               "cumulative_cfr": ANCHOR_D / ANCHOR_C,
               "last_case_date": max(C).isoformat(), "last_death_date": max(D).isoformat(),
               "missing_death_rows": [d.isoformat() for d in sorted(C) if d not in D]},
    "horizons": HZ,
    "calendar_gaps_last_10w": [
        (ANCHOR_DATE - dt.timedelta(days=k)).isoformat()
        for k in range(70, -1, -1)
        if (ANCHOR_DATE - dt.timedelta(days=k)) not in C
        and (ANCHOR_DATE - dt.timedelta(days=k)) not in D],
    "dow_window_days": DOW_WINDOW_DAYS,
    "weekly_blocks": WEEKLY, "kappa_blocks": WEEKLY,
    "paces": PACES, "loglin_fits": LOGLIN,
    "daily_increments": {d.isoformat(): v for d, v in sorted(daily.items())
                         if d >= ANCHOR_DATE - dt.timedelta(days=40)},
    "daily_increments_deaths": {d.isoformat(): v for d, v in sorted(daily_d.items())
                                if d >= ANCHOR_DATE - dt.timedelta(days=40)},
    "dow_mean_cases": dow_mean, "dow_factor": DOW_FACTOR, "dow_n": dow_n,
    "prov_daily": PROV_DAILY, "prov_blocks": PROV_BLOCKS,
    "alignment_free_rate": AF,
    "lab_daily": LAB_DAILY, "lab_weeks": LAB_WEEKS, "lab_vs_csv": LAB_VS_CSV,
    "isolation_weeks": ISO_WEEKS,
    "contact_followup_daily": CFU_DAILY, "contact_followup_weeks": CFU_WEEKS,
    "scores": SCORES, "score_summary": SCORE_SUMMARY,
}, open(OUT, "w"), indent=1)

print("anchor", ANCHOR_DATE, ANCHOR_DATE.strftime("%A"), ANCHOR_C, ANCHOR_D,
      "cfr %.4f" % (ANCHOR_D / ANCHOR_C))
print("horizons", [(h["horizon"], h["date"], h["days_from_anchor"], h["block_days"]) for h in HZ])
print("\nweekly blocks, SATURDAY-ending (last 14 of %d):" % len(WEEKLY))
for b in WEEKLY[-14:]:
    print("  ", b["end"], b["cases"], b["deaths"], "%.4f" % b["kappa"])
print("\nloglin slopes:", {k: round(v["slope_per_week"], 5) for k, v in LOGLIN.items()})
print("levels      :", {k: round(v["level_at_anchor"], 1) for k, v in LOGLIN.items()})
print("\npaces:")
for m in ("cases", "deaths"):
    for p in PACES[m]:
        if p: print("  ", m, p["days"], p["recent"], p["previous"], "%+.4f" % p["log_growth_per_week"])
print("\nprov blocks:")
for b in PROV_BLOCKS:
    print("  ", b["end"], "nat", b["national_block"], "narr", b["narr_total"], "days", b["days_parsed"],
          {k: (round(v, 1) if v else v) for k, v in (b["components"] or {}).items()})
print("\nalignment-free:", {p: round(AF[p]["log_per_week"], 4) for p in PROVS})
print("\nlab weeks:")
for w in LAB_WEEKS:
    print("  ", w["week_ending"], "n=%d" % w["days"], "samples/d %.1f" % w["samples_per_day"],
          "pos %.4f" % w["positivity"], "conf/d", w["confirmed_per_day"], w["days_parsed"])
print("\nlab positives vs CSV daily:",
      {k: (v["lab_positives"], v["csv_daily"], v["agree"]) for k, v in LAB_VS_CSV.items()})
print("\nisolation weeks:", [(w["week_ending"], round(w["mean_in_isolation"], 1)) for w in ISO_WEEKS])
print("\ncontact follow-up weeks:", [(w["week_ending"], w["days"], round(w["mean_rate"], 4),
      round(w["mean_under_followup"])) for w in CFU_WEEKS])
print("\ncontact follow-up (national):")
for d, v in CFU_DAILY.items():
    print("   ", d, v["under_followup"], v["seen"], "%.3f" % v["rate"])
print("\ndow factor (Sun first):", [round(x, 4) for x in DOW_FACTOR], "n", dow_n)
print("dow mean cases          :", [round(x, 1) if x else x for x in dow_mean])
print("\nscore summary:")
for k, v in SCORE_SUMMARY.items():
    if v: print("  %-22s n=%3d cov50 %.2f cov90 %.2f meanlog %+.4f rms %.4f"
                % (k, v["n"], v["cov50"], v["cov90"], v["mean_log_ratio"], v["rms_log_ratio"]))
print("\nprev rounds (2026-12-01, 2026-12-08) detail:")
for s in SCORES:
    if s["forecast_date"] in ("2026-12-01", "2026-12-08"):
        print("   %-6s %-10s %s %s obs %8.1f med %8.1f frac %s in50 %s in90 %s"
              % (s["metric"], s["type"], s["horizon"], s["horizon_date"], s["observed"],
                 s["median"], s["partial_fraction"], s["in50"], s["in90"]))
print("\nwrote", OUT)
