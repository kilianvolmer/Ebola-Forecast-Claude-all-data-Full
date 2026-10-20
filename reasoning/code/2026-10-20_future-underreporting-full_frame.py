#!/usr/bin/env python3
"""
Frame builder for the 2026-10-20 reporting-delay / backfill nowcast
(2026 Bundibugyo virus disease outbreak, DRC).

Reads ONLY in-repo files.  Every current-outbreak number quoted in
reasoning/2026-10-20_future-underreporting-full.md is produced here and written
to 2026-10-20_future-underreporting-full_frame.json.  Nothing is typed in by
hand except the file paths and the frame dates.

Sources used
------------
data/processed/DRC_numerical_data_daily.csv            national cumulative confirmed cases/deaths
data/processed/DRC_numerical_data_daily_metadata.json  anchor provenance (INSP SitRep number / URL)
data/spread-summaries/spread_summary.json              per-SitRep national daily line; report_history
data/context-summaries/context_summary.json            samples analysed / positivity; national alerts
data/npi-summaries/npi_summary.json                    safe-burial alerts, swabs, bodies carried over
data/processed/README_bdbv2026_mobility_data.md        mobility snapshot freshness
"""
import csv
import datetime as dt
import json
import os
import re

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-20_future-underreporting-full"
OUT = os.path.join(CODE, f"{TAG}_frame.json")

FORECAST_DATE = dt.date(2026, 10, 20)
CUTOFF = "2026-10-20T00:00:00Z"

WORDS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
         "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
         "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
         "eighteen": 18, "nineteen": 19, "twenty": 20}


def num(tok):
    tok = tok.strip().lower().replace(" ", "").replace(" ", "").replace(" ", "")
    if tok.isdigit():
        return int(tok)
    return WORDS[tok]


def despace(s):
    """INSP figures are printed with thin/ordinary spaces inside the digits."""
    return re.sub(r"(?<=\d)[\s  ](?=\d)", "", s)


# ----------------------------------------------------------------- 1. series
def load_series():
    rows = []
    with open(os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
        for r in csv.DictReader(fh):
            if r["nom"] != "DRC":
                continue
            d = dt.date.fromisoformat(r["date"])
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            rows.append({"date": d,
                         "cases": int(c) if c else None,
                         "deaths": int(k) if k else None})
    rows.sort(key=lambda x: x["date"])
    return rows


def cum_on(series, day):
    """Latest cumulative value on or before `day` for each metric."""
    out = {}
    for m in ("cases", "deaths"):
        v = [r for r in series if r["date"] <= day and r[m] is not None]
        out[m] = (v[-1][m], v[-1]["date"].isoformat()) if v else (None, None)
    return out


# ------------------------------------------- 2. per-SitRep national daily line
# The description is split on the SitRep headers first, so no fixed-width window
# can truncate a record or let one record read another's figures.
SITREP_SPLIT = re.compile(r"(?=INSP's situation report N\u00b0\d+ for the reporting day)")
SITREP_HEAD = re.compile(r"situation report N\u00b0(\d+) for the reporting day of (\d+) (\w+) 2026 "
                         r"records ([\d\s\u00a0]+) new confirmed cases")
DEATH_SPLIT_A = re.compile(          # "with X confirmed deaths of the day (Y community ... and Z ...)"
    r"with ([\w\s]+?) confirmed deaths of the day \((\w[\w\s]*?) community deaths"
    r"(?: confirmed by post-mortem swab)? and ([\w\s]+?) deaths in Ebola treatment centres", re.S)
DEATH_SPLIT_B = re.compile(          # "including Y community ... alongside Z ... , for/giving/( X"
    r"including ([\w\s]+?) community deaths confirmed by post-mortem swab.{0,400}?"
    r"alongside ([\w\s]+?) confirmed deaths in Ebola treatment centres.{0,240}?"
    r"(?:for|giving|\()\s*([\w\s]+?) confirmed deaths", re.S)
CUM_RE = re.compile(r"(?:reaches|taking the (?:national )?(?:DRC )?cumulative total to|"
                    r"The country reaches)\s+([\d,\s\u00a0]+) (?:cumulative )?confirmed cases"
                    r"(?: including)?[^.]{0,60}?([\d,\s\u00a0]+) (?:confirmed )?deaths")

MONTHS = {"May": 5, "June": 6, "July": 7, "August": 8, "September": 9, "October": 10}


def parse_sitreps(desc):
    out = {}
    for chunk in SITREP_SPLIT.split(desc):
        h = SITREP_HEAD.search(chunk)
        if not h or h.group(3) not in MONTHS:
            continue
        d = dt.date(2026, MONTHS[h.group(3)], int(h.group(2)))
        tail = chunk[h.end():]
        rec = {"sitrep": int(h.group(1)), "new_cases": num(h.group(4))}
        a = DEATH_SPLIT_A.search(tail)
        b = DEATH_SPLIT_B.search(tail)
        if a:
            rec["deaths_day"] = num(a.group(1))
            rec["community_pm_deaths"] = num(a.group(2))
            rec["cte_deaths"] = num(a.group(3))
        elif b:
            rec["community_pm_deaths"] = num(b.group(1))
            rec["cte_deaths"] = num(b.group(2))
            rec["deaths_day"] = num(b.group(3))
        c = CUM_RE.search(tail)
        if c:
            rec["cum_cases"] = num(c.group(1).replace(",", ""))
            rec["cum_deaths"] = num(c.group(2).replace(",", ""))
        out[d.isoformat()] = rec
    return out


# ------------------------------------------------- 3. testing / positivity
# "National sample positivity stood at 14.3% on 16 October 2026 (65 of 455 samples
#  analysed)"  /  "... 16.0% on 9 October (69 of 431) ..."   (year dropped in lists)
POS_RE = re.compile(r"(\d+(?:\.\d+)?)% on (\d+) October(?: 2026)? \((\d+) of ([\d\s\u00a0]+)"
                    r"(?: samples(?: analysed| were analysed)?)?\)")


def parse_testing(ctx_blob):
    """Only sentences that are explicitly about national sample positivity are read,
    so that contact-follow-up percentages of the form 'X% on D October (a of b)'
    cannot be mistaken for testing volumes."""
    out = {}
    for sent in re.split(r"(?<=[.;]) ", ctx_blob):
        low = sent.lower()
        if "positivity" not in low or "sample" not in low:
            continue
        for m in POS_RE.finditer(sent):
            pct, day, pos, tot = m.groups()
            d = dt.date(2026, 10, int(day)).isoformat()
            out.setdefault(d, {"positives": int(pos), "samples": num(tot),
                               "positivity_pct": float(pct)})
    return out


# ------------------------------------------------------- 4. national alerts
# Sentences are taken whole; each must name a day and a national alert volume.
OCT_DAY = re.compile(r"\b(\d{1,2}) October 2026\b")
ALERTS_RE = re.compile(r"\b([\d\u00a0\s]{3,7})\s+alerts (?:were )?notified|"
                       r"volume rose (?:by \d+% )?to ([\d\u00a0\s]{3,7}) alerts|"
                       r"\bto ([\d\u00a0\s]{3,7}) alerts\b")
VERIF_RE = re.compile(r"of which ([\d\s\u00a0]{3,7}) (?:were |are )?(?:stated as )?verified|"
                      r"all ([\d\s\u00a0]{3,7}) of (?:its|their) alerts")
VALID_RE = re.compile(r"([\d\s\u00a0]{2,6}) (?:\([\d.]+%(?: of those verified)?\) )?"
                      r"validated(?: as suspected cases)?")
INVEST_RE = re.compile(r"(?:complete at |)([\d\s\u00a0]{2,6}) (?:of [\d\s\u00a0]{2,6} |of them |"
                       r"of those suspects |of the suspects |suspects )?"
                       r"(?:being |were |are |stated as )?investigated")


def parse_alerts(ctx_blob):
    """National daily alert table: volume, verified, validated, investigated."""
    out = {}
    for sent in re.split(r"(?<=[.;]) ", ctx_blob):
        if "alert" not in sent:
            continue
        days = {int(x) for x in OCT_DAY.findall(sent)}
        if len(days) != 1:
            continue
        day = days.pop()
        if not 1 <= day <= 31:
            continue
        a = ALERTS_RE.search(sent)
        if not a:
            continue
        tot = num(next(g for g in a.groups() if g))
        if tot < 500:                      # provincial rows, not the national table
            continue
        d = dt.date(2026, 10, day).isoformat()
        rec = {"alerts": tot}
        v = VERIF_RE.search(sent)
        if v:
            rec["verified"] = num(next(g for g in v.groups() if g))
        va = VALID_RE.search(sent)
        if va:
            rec["validated"] = num(va.group(1))
        if re.search(r"all (?:of them|\d[\d\s\u00a0]*) (?:stated as |being )?investigated", sent):
            rec["investigated"] = rec.get("validated")
        else:
            c2 = re.search(r"complete at ([\d\s\u00a0]{2,6}) of ([\d\s\u00a0]{2,6})", sent)
            if c2:
                rec["investigated"] = num(c2.group(1))
            else:
                iv = INVEST_RE.search(sent)
                if iv:
                    rec["investigated"] = num(iv.group(1))
        prev = out.get(d, {})
        prev.update({k: val for k, val in rec.items() if k not in prev})
        out[d] = prev
    return out


# ------------------------------------------------------- 5. burial queue
# Split on the "INSP reported" record boundaries first, same reason as the SitReps.
NPI_SPLIT = re.compile(r"(?=INSP reported that )")
DAY_PROV = re.compile(r"on (\d{1,2}) October 2026 in (North Kivu|Ituri)\b")
SWAB_RE = re.compile(r"([\d\s\u00a0]{1,5}) (?:of ([\d\s\u00a0]{1,5}) )?bodies were swabbed")
ALERTS_IT = re.compile(r"of ([\d\s\u00a0]{1,5}) safe and dignified burial alerts")
CARRY_NEXT_RE = re.compile(r"([\d\s\u00a0]{1,5}) (?:safe and dignified burials|alerts) were "
                           r"carried over to the following day")
CARRY_IN_RE = re.compile(r"including ([\w\s]{1,12}?) carried over from the previous day|"
                         r"and ([\d\s\u00a0]{1,5}) alerts carried over from the previous day|"
                         r"\(([\d\s\u00a0]{1,5}) alerts and ([\d\s\u00a0]{1,5}) carried over\)")


def parse_burial(npi_blob):
    out = {"North Kivu": {}, "Ituri": {}}
    for chunk in NPI_SPLIT.split(npi_blob):
        m = DAY_PROV.search(chunk)
        if not m:
            continue
        day, province = int(m.group(1)), m.group(2)
        d = dt.date(2026, 10, day).isoformat()
        tail = chunk[m.end():]
        rec = {"province": province}
        al = ALERTS_IT.search(tail)
        if al:
            rec["alerts"] = num(al.group(1))
        s = SWAB_RE.search(tail)
        if s:
            rec["bodies_swabbed"] = num(s.group(1))
            if s.group(2):
                rec["bodies_expected"] = num(s.group(2))
        c = CARRY_NEXT_RE.search(tail)
        if c:
            rec["carried_over_to_next_day"] = num(c.group(1))
        ci = CARRY_IN_RE.search(tail)
        if ci:
            gs = [g for g in ci.groups() if g]
            rec["carried_in"] = num(gs[-1])
        prev = out[province].get(d, {})
        prev.update({k: v for k, v in rec.items() if k not in prev})
        out[province][d] = prev
    return out


# =====================================================================
def main():
    series = load_series()
    last = series[-1]["date"]

    # ---------------- frame dates
    cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
    assert cwe.weekday() == 6, "current_week_ending must be a Sunday"
    cohort_monday = cwe - dt.timedelta(days=6)
    anchor_rows = [r for r in series
                   if r["date"] <= FORECAST_DATE and (r["cases"] is not None or r["deaths"] is not None)]
    anchor_date = anchor_rows[-1]["date"]
    anc = cum_on(series, anchor_date)

    meta = json.load(open(os.path.join(ROOT, "data", "processed",
                                       "DRC_numerical_data_daily_metadata.json")))
    prov = None
    for e in [meta["insp_fallback"]] + meta["insp_gap_fallbacks"]:
        if e.get("date") == anchor_date.isoformat():
            prov = {"report_number": e.get("report_number"), "post_url": e.get("post_url"),
                    "pdf_url": e.get("pdf_url"), "values": e.get("values")}
    gh = meta["github"]["files"]["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]

    # ---------------- spread summary
    spread = json.load(open(os.path.join(ROOT, "data", "spread-summaries", "spread_summary.json")))
    drc = next(r for r in spread if r.get("location") == "DRC" and r.get("location_level") == "country")
    sitreps = parse_sitreps(drc["spread_description"])

    # publication lag, from report_history
    lags = []
    for e in drc["report_history"]:
        if e["source"] != "INSP":
            continue
        fm = re.match(r"(\d{4}-\d{2}-\d{2})", e["file_name"])
        if not fm:
            continue
        dd = dt.date.fromisoformat(fm.group(1))
        rd = dt.date.fromisoformat(e["date_report"])
        if dd >= dt.date(2026, 9, 20):
            lags.append({"data_day": dd.isoformat(), "date_report": rd.isoformat(),
                         "lag_days": (rd - dd).days})

    # ---------------- weekly totals from the series (cumulative differences)
    def week_total(sun):
        a = cum_on(series, sun - dt.timedelta(days=7))
        b = cum_on(series, sun)
        return {m: b[m][0] - a[m][0] for m in ("cases", "deaths")}

    weeks = {}
    for i in range(7, -1, -1):
        sun = cwe - dt.timedelta(days=7 * i)
        if sun < dt.date(2026, 8, 2):
            continue
        weeks[sun.isoformat()] = week_total(sun)

    cohort = week_total(cwe)

    # ---------------- cohort-week daily reconstruction & checks
    cohort_days = [(cohort_monday + dt.timedelta(days=i)).isoformat() for i in range(7)]
    daily = {}
    prev = cum_on(series, cohort_monday - dt.timedelta(days=1))
    pc, pk = prev["cases"][0], prev["deaths"][0]
    for d in cohort_days:
        row = next(r for r in series if r["date"].isoformat() == d)
        inc_c = row["cases"] - pc if row["cases"] is not None else None
        inc_k = row["deaths"] - pk if row["deaths"] is not None else None
        if row["cases"] is not None:
            pc = row["cases"]
        if row["deaths"] is not None:
            pk = row["deaths"]
        sr = sitreps.get(d, {})
        daily[d] = {"series_increment_cases": inc_c, "series_increment_deaths": inc_k,
                    "sitrep": sr.get("sitrep"), "narrative_new_cases": sr.get("new_cases"),
                    "narrative_deaths_day": sr.get("deaths_day"),
                    "community_pm_deaths": sr.get("community_pm_deaths"),
                    "cte_deaths": sr.get("cte_deaths"),
                    "death_split_closes": (sr.get("community_pm_deaths") is not None and
                                           sr.get("cte_deaths") is not None and
                                           sr["community_pm_deaths"] + sr["cte_deaths"]
                                           == sr.get("deaths_day")),
                    "deaths_narrative_equals_series": sr.get("deaths_day") == inc_k}

    # ---------------- composition (w_pm, w_cte) over the last complete weeks
    def comp(sun):
        days = [(sun - dt.timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
        pm = sum(sitreps[d]["community_pm_deaths"] for d in days
                 if d in sitreps and sitreps[d].get("community_pm_deaths") is not None)
        cte = sum(sitreps[d]["cte_deaths"] for d in days
                  if d in sitreps and sitreps[d].get("cte_deaths") is not None)
        nc = sum(sitreps[d]["new_cases"] for d in days if d in sitreps)
        ndays = sum(1 for d in days if d in sitreps and sitreps[d].get("cte_deaths") is not None)
        return {"days_with_split": ndays, "community_pm_deaths": pm, "cte_deaths": cte,
                "deaths": pm + cte, "narrative_new_cases": nc,
                "cte_share_of_deaths": round(cte / (pm + cte), 4) if pm + cte else None,
                "pm_share_of_confirmations": round(pm / nc, 4) if nc else None}

    composition = {s: comp(dt.date.fromisoformat(s)) for s in list(weeks)[-4:]}

    # ---------------- backlog-dump screen (resolvable single-day increments)
    incs = {"cases": [], "deaths": []}
    prev_row = None
    for r in series:
        if r["date"] < dt.date(2026, 8, 1):
            prev_row = r
            continue
        if prev_row is not None and (r["date"] - prev_row["date"]).days == 1:
            for m in ("cases", "deaths"):
                if r[m] is not None and prev_row[m] is not None:
                    incs[m].append(r[m] - prev_row[m])
        if r["cases"] is not None:
            prev_row = r
    import statistics as st
    screen = {}
    for m in ("cases", "deaths"):
        mu, sd = st.mean(incs[m]), st.pstdev(incs[m])
        cohort_inc = [daily[d][f"series_increment_{m}"] for d in cohort_days]
        screen[m] = {"n": len(incs[m]), "mean": round(mu, 3), "sd": round(sd, 3),
                     "mean_plus_2sd": round(mu + 2 * sd, 2),
                     "mean_minus_2sd": round(mu - 2 * sd, 2),
                     "cohort_week_increments": cohort_inc,
                     "high_exceedances": [x for x in cohort_inc if x > mu + 2 * sd],
                     "low_exceedances": [x for x in cohort_inc if x < mu - 2 * sd]}

    # ---------------- day-of-week profile of the report-date series
    dow = {i: [] for i in range(7)}
    prev_row = None
    for r in series:
        if r["date"] < dt.date(2026, 9, 1):
            prev_row = r
            continue
        if prev_row is not None and (r["date"] - prev_row["date"]).days == 1 and \
                r["cases"] is not None and prev_row["cases"] is not None:
            dow[r["date"].weekday()].append(r["cases"] - prev_row["cases"])
        if r["cases"] is not None:
            prev_row = r
    dow_profile = {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][i]:
                   {"n": len(v), "mean_new_cases": round(st.mean(v), 2) if v else None}
                   for i, v in dow.items()}

    # ---------------- context: testing, alerts
    ctx = json.load(open(os.path.join(ROOT, "data", "context-summaries", "context_summary.json")))
    ctx_blob = despace(" ".join(r.get("context_description") or "" for r in ctx))
    testing = parse_testing(ctx_blob)
    alerts = parse_alerts(ctx_blob)

    # laboratory identity: new confirmed cases == that day's positives
    lab = {}
    for d, t in sorted(testing.items()):
        if d in daily and daily[d]["narrative_new_cases"] is not None:
            lab[d] = {"new_confirmed_cases": daily[d]["narrative_new_cases"],
                      "positives": t["positives"],
                      "identical": daily[d]["narrative_new_cases"] == t["positives"]}

    # the one non-identical day is reconciled by the newly affected province whose
    # samples do not appear in the national positivity line (see frame notes)
    for d, v in lab.items():
        v["difference"] = v["new_confirmed_cases"] - v["positives"]

    cohort_testing = {d: testing[d] for d in cohort_days if d in testing}
    prevweek_days = [(cohort_monday - dt.timedelta(days=7 - i)).isoformat() for i in range(7)]
    prev_testing = {d: testing[d] for d in prevweek_days if d in testing}

    def pooled(t):
        s = sum(v["samples"] for v in t.values())
        p = sum(v["positives"] for v in t.values())
        return {"days": len(t), "samples": s, "positives": p,
                "mean_samples_per_day": round(s / len(t), 1) if t else None,
                "pooled_positivity_pct": round(100 * p / s, 2) if s else None}

    # ---------------- npi: burial queue
    npi = json.load(open(os.path.join(ROOT, "data", "npi-summaries", "npi_summary.json")))
    npi_blob = despace(" ".join(r.get("npi_description") or "" for r in npi))
    bur = parse_burial(npi_blob)
    nk, it = bur["North Kivu"], bur["Ituri"]
    nk_c = {d: nk[d] for d in cohort_days if d in nk}
    it_c = {d: it[d] for d in cohort_days if d in it}

    nk_swabs = [v["bodies_swabbed"] for v in nk_c.values() if "bodies_swabbed" in v]
    it_swabs = [v["bodies_swabbed"] for v in it_c.values() if "bodies_swabbed" in v]
    nk_queue_at_cut = nk_c.get(cwe.isoformat(), {}).get("carried_over_to_next_day")
    it_carry = [v["carried_in"] for v in it_c.values() if "carried_in" in v]
    it_queue_at_cut = round(st.mean(it_carry), 1) if it_carry else None

    swab_total = sum(nk_swabs) + sum(it_swabs)
    pm_cohort = sum(daily[d]["community_pm_deaths"] for d in cohort_days
                    if daily[d]["community_pm_deaths"] is not None)
    pm_rate = pm_cohort / swab_total if swab_total else None
    queue_at_cut = (nk_queue_at_cut or 0) + (it_queue_at_cut or 0)

    burial = {
        "north_kivu": nk_c, "ituri": it_c,
        "nk_mean_swabs_per_day": round(st.mean(nk_swabs), 2) if nk_swabs else None,
        "it_mean_swabs_per_day": round(st.mean(it_swabs), 2) if it_swabs else None,
        "nk_queue_at_cut_stated": nk_queue_at_cut,
        "it_queue_at_cut_proxy_mean_carry_in": it_queue_at_cut,
        "it_queue_at_cut_is_proxy": True,
        "queue_at_cut_bodies": queue_at_cut,
        "bodies_swabbed_cohort_week_two_provinces": swab_total,
        "community_pm_deaths_cohort_week_national": pm_cohort,
        "pm_confirmation_rate_per_body_swabbed": round(pm_rate, 4) if pm_rate else None,
        "expected_confirmed_deaths_in_queue_at_cut":
            round(queue_at_cut * pm_rate, 2) if pm_rate else None,
        "share_of_cohort_death_total":
            round(queue_at_cut * pm_rate / cohort["deaths"], 4) if pm_rate else None,
        "littles_law_days": {
            "north_kivu": round(nk_queue_at_cut / st.mean(nk_swabs), 3)
            if nk_queue_at_cut and nk_swabs else None,
            "ituri": round(it_queue_at_cut / st.mean(it_swabs), 3)
            if it_queue_at_cut and it_swabs else None},
    }

    # ---------------- quantified case-side deferral: validated suspected cases
    #                  left uninvestigated inside the cohort week
    ca = {d: alerts[d] for d in cohort_days if d in alerts}
    uninv = {d: (v["validated"] - v["investigated"])
             for d, v in ca.items()
             if v.get("validated") is not None and v.get("investigated") is not None}
    val_sum = sum(v["validated"] for v in ca.values() if v.get("validated") is not None)
    conf_sum = sum(daily[d]["narrative_new_cases"] for d in cohort_days
                   if daily[d]["narrative_new_cases"] is not None)
    yield_per_validated = conf_sum / val_sum if val_sum else None
    case_deferral = {
        "uninvestigated_validated_suspects_by_day": uninv,
        "total_uninvestigated": sum(uninv.values()),
        "validated_suspects_cohort_week": val_sum,
        "confirmations_cohort_week_narrative": conf_sum,
        "confirmation_yield_per_validated_suspect":
            round(yield_per_validated, 4) if yield_per_validated else None,
        "expected_confirmations_deferred":
            round(sum(uninv.values()) * yield_per_validated, 2) if yield_per_validated else None,
        "share_of_cohort_case_total":
            round(sum(uninv.values()) * yield_per_validated / cohort["cases"], 4)
            if yield_per_validated else None,
        "unverified_alerts_by_day": {d: v["alerts"] - v["verified"]
                                     for d, v in ca.items() if v.get("verified") is not None},
    }

    # ---------------- mobility freshness
    readme = open(os.path.join(ROOT, "data", "processed",
                               "README_bdbv2026_mobility_data.md")).read()
    checked = re.search(r"`checked_at`: \*\*([0-9TZ:-]+)\*\*", readme)

    # ---------------- cut convention
    cut0 = (anchor_date - cohort_monday).days
    frame = {
        "tag": TAG,
        "built_from": "in-repo files only",
        "contract": {
            "forecast_date": FORECAST_DATE.isoformat(),
            "information_cutoff": CUTOFF,
            "country": "DRC",
            "current_week_ending": cwe.isoformat(),
            "cohort_monday": cohort_monday.isoformat(),
            "iso_week": f"{cwe.isocalendar().year}-W{cwe.isocalendar().week:02d}",
            "series_last_date": last.isoformat(),
            "horizon_week_endings": [(cwe + dt.timedelta(days=7 * k)).isoformat()
                                     for k in range(5)],
            "cut0_offset_days_from_cohort_monday": cut0,
            "cut_offsets_from_cohort_monday": {str(k): cut0 + 7 * k for k in range(5)},
            "cut_data_days": {str(k): (cohort_monday + dt.timedelta(days=cut0 + 7 * k)).isoformat()
                              for k in range(5)},
            "cut0_data_day_is_anchor": (cohort_monday + dt.timedelta(days=cut0)) == anchor_date,
            "cut0_data_day_is_current_week_ending":
                (cohort_monday + dt.timedelta(days=cut0)) == cwe,
            "cohort_week_fully_observed": anchor_date == cwe,
        },
        "anchor": {
            "anchor_date": anchor_date.isoformat(),
            "cumulative_confirmed_cases": anc["cases"][0],
            "cumulative_confirmed_deaths": anc["deaths"][0],
            "provenance": prov,
            "github_mirror_latest": {"date": gh["latest_date"], "value": gh["latest_value"]},
        },
        "weekly_totals_from_series": weeks,
        "cohort_week_total": cohort,
        "cohort_week_daily": daily,
        "insp_publication_lag": {
            "rows": lags,
            "n": len(lags),
            "n_lag_1": sum(1 for x in lags if x["lag_days"] == 1),
            "n_lag_2": sum(1 for x in lags if x["lag_days"] == 2),
            "anchor_publication": next((x for x in lags
                                        if x["data_day"] == anchor_date.isoformat()), None),
            "last_published_on_or_before_cwe": max(
                (x for x in lags if dt.date.fromisoformat(x["date_report"]) <= cwe),
                key=lambda x: x["data_day"], default=None),
        },
        "composition": composition,
        "right_truncation": {
            "observed_report_days_in_cohort_week": sum(
                1 for d in cohort_days if daily[d]["series_increment_cases"] is not None),
            "note": ("The cohort REPORT week is complete: the anchor is the Sunday itself, so no "
                     "7-day-equivalent scaling is needed this vintage. A complete report week is "
                     "NOT a complete occurrence week."),
        },
        "backlog_dump_screen": screen,
        "day_of_week_profile_since_2026_09_01": dow_profile,
        "testing": {"cohort_week": cohort_testing, "cohort_week_pooled": pooled(cohort_testing),
                    "previous_week": prev_testing, "previous_week_pooled": pooled(prev_testing)},
        "lab_identity_check": {"days": lab, "n": len(lab),
                               "n_identical": sum(1 for v in lab.values() if v["identical"])},
        "national_alerts": ca,
        "case_side_deferral": case_deferral,
        "burial_queue": burial,
        "mobility": {"manifest_checked_at": checked.group(1) if checked else None,
                     "weeks_before_cohort_week": None},
    }

    if checked:
        ca = dt.date.fromisoformat(checked.group(1)[:10])
        frame["mobility"]["weeks_before_cohort_week"] = round((cohort_monday - ca).days / 7, 1)

    # ---------------- assertions
    c = frame["contract"]
    assert c["current_week_ending"] == "2026-10-18"
    assert c["cohort_monday"] == "2026-10-12"
    assert frame["anchor"]["anchor_date"] == "2026-10-18"
    assert c["cut0_data_day_is_anchor"] and c["cut0_data_day_is_current_week_ending"]
    assert c["cut0_offset_days_from_cohort_monday"] == 6
    assert frame["anchor"]["cumulative_confirmed_cases"] == 9552
    assert frame["anchor"]["cumulative_confirmed_deaths"] == 4602
    assert sum(1 for d in cohort_days if daily[d]["death_split_closes"]) == 7, \
        "death split must close on all seven cohort days"
    assert sum(1 for d in cohort_days if daily[d]["deaths_narrative_equals_series"]) == 7
    lid = frame["lab_identity_check"]
    assert lid["n"] == 7 and lid["n_identical"] == 6, lid
    # the single non-identical day (2026-10-16) differs by exactly 2: Nord-Ubangi became
    # the eighth affected province that day and its two confirmations are not in the
    # national positivity line, which lists Ituri, Haut-Uele, North Kivu, Tshopo, Bas-Uele.
    assert max(v["difference"] for v in lid["days"].values()) == 2

    json.dump(frame, open(OUT, "w"), indent=1, default=str)
    print("wrote", OUT)
    for k in ("contract", "anchor", "weekly_totals_from_series", "cohort_week_total",
              "right_truncation", "backlog_dump_screen", "day_of_week_profile_since_2026_09_01",
              "composition", "lab_identity_check", "national_alerts", "burial_queue"):
        print("\n===", k)
        print(json.dumps(frame[k], indent=1, default=str)[:3000])
    print("\n=== testing")
    print(json.dumps(frame["testing"]["cohort_week_pooled"], indent=1))
    print(json.dumps(frame["testing"]["previous_week_pooled"], indent=1))
    print("\n=== insp_publication_lag (summary)")
    print(json.dumps({k: v for k, v in frame["insp_publication_lag"].items() if k != "rows"},
                     indent=1))
    print("\n=== cohort_week_daily")
    print(json.dumps(frame["cohort_week_daily"], indent=1))


if __name__ == "__main__":
    main()
