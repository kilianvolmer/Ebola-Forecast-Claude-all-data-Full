#!/usr/bin/env python3
"""
Frame builder for the 2026-10-13 DRC late-reporting (backfill) nowcast.

Reads ONLY in-repo current-outbreak sources and writes
reasoning/code/2026-10-13_future-underreporting-full_frame.json, which the model
script consumes.  Nothing is typed in by hand except the dates fixed by the
pipeline runtime contract; every current-outbreak count below is derived from

  * data/processed/DRC_numerical_data_daily.csv            cumulative confirmed cases/deaths
  * data/processed/DRC_numerical_data_daily_metadata.json  provenance of the anchor row
  * data/spread-summaries/spread_summary.json              per-SitRep national daily split
                                                           (community post-mortem deaths vs
                                                            intra-treatment-centre deaths),
                                                           publication lag (report_history)
  * data/context-summaries/context_summary.json            samples analysed / positivity,
                                                           alert verification and validation,
                                                           contact follow-up, reporting outages
  * data/npi-summaries/npi_summary.json                    safe-burial alerts / swabs / carry-over

NOTE on the cohort week.  Two rows of the processed CSV (2026-10-07, 2026-10-08)
carry no cumulative confirmed case/death value, and 2026-10-03 has no row at all.
The per-SitRep national narrative in spread_summary.json supplies the daily new
confirmed cases and the death split for 2026-10-04 .. 2026-10-10, and the
reconstruction closes EXACTLY on the processed series at 2026-10-09 and
2026-10-10 (checked below, `narrative_series_reconciliation`).  The daily series
used for the cohort week is therefore the narrative one, validated against the
CSV cumulatives; no number is invented.
"""
import csv
import datetime as dt
import json
import os
import re
from collections import OrderedDict

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(ROOT, "reasoning", "code",
                   "2026-10-13_future-underreporting-full_frame.json")

# ---------------------------------------------------------------- contract
FORECAST_DATE = dt.date(2026, 10, 13)       # pipeline runtime contract
CUTOFF = "2026-10-13T00:00:00Z"             # shared issue time
COUNTRY = "DRC"

CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING.weekday() == 6, CURRENT_WEEK_ENDING
COHORT_MONDAY = CURRENT_WEEK_ENDING - dt.timedelta(days=6)
HORIZON_WEEK_ENDINGS = {k: (CURRENT_WEEK_ENDING + dt.timedelta(days=7 * k)).isoformat()
                        for k in range(0, 5)}

# INSP publishes the SitRep for data day D on D+1 (checked below against
# report_history), so the last SitRep published on or before current_week_ending
# carries data day cohort_Monday + 5 = Sat 2026-10-10, i.e. cut_k = 5 + 7k.
CUT0_OFFSET = 5
CUT_OFFSETS = {k: CUT0_OFFSET + 7 * k for k in range(5)}
CUT_DATA_DAYS = {k: (COHORT_MONDAY + dt.timedelta(days=v)).isoformat()
                 for k, v in CUT_OFFSETS.items()}

MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August",
     "September", "October", "November", "December"])}
NUMWORD = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
           "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
           "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
           "nineteen": 19, "twenty": 20, "no": 0}
SPACES = "   "


def _num(tok):
    if tok is None:
        return None
    t = tok.strip()
    for ch in SPACES:
        t = t.replace(ch, "")
    t = t.replace(",", "")
    if t.isdigit():
        return int(t)
    return NUMWORD.get(tok.strip().lower())


def _date(txt):
    day, month, year = txt.split()
    return dt.date(int(year), MONTHS[month], int(day))


# ---------------------------------------------------------------- daily series
def read_series():
    path = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
    cases, deaths = OrderedDict(), OrderedDict()
    for r in csv.DictReader(open(path)):
        if r["nom"] != "DRC":
            continue
        d = dt.date.fromisoformat(r["date"])
        if r["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths


def week_end(d):
    return d + dt.timedelta(days=(6 - d.weekday()))


def span_increments(cum):
    """Increment attributed to the SPAN (prev_date, date].  Days inside a span
    longer than one are not individually resolved by the CSV."""
    days = sorted(cum)
    out, last = OrderedDict(), None
    for d in days:
        if last is not None:
            out[d] = {"value": cum[d] - cum[last], "span_days": (d - last).days,
                      "from": last.isoformat()}
        last = d
    return out


# --------------------------------------- per-SitRep national daily narrative
NAT_RX = re.compile(
    r"INSP'?s situation report N°(\d+) for the reporting day of (\d{1,2} \w+ 2026) records "
    r"([\d,   ]+) new confirmed cases?")
CPM_RX = re.compile(r"([\w,   ]+?) community deaths? confirmed by post-mortem swab")
CTE_RX_A = re.compile(r"([\w,   ]+?) (?:confirmed )?intra-CTE (?:confirmed )?deaths?")
CTE_RX_B = re.compile(r"([\w,   ]+?) (?:further )?confirmed deaths? "
                      r"(?:occurred in|in) (?:Ebola )?treatment centres")
TOT_RX = re.compile(r"\(?(?:giving |for )?([\w,   ]+?) confirmed deaths (?:for|of) the day")
# "with 21 confirmed deaths of the day (13 community deaths and 8 deaths in Ebola treatment centres)"
SPLIT_RX = re.compile(r"\(([\w,   ]+?) community deaths? and "
                      r"([\w,   ]+?) deaths? in Ebola treatment centres\)")
CUM_RX = re.compile(r"([\d,   ]+) cumulative confirmed cases and "
                    r"([\d,   ]+) confirmed deaths")
CUM_RX2 = re.compile(r"(?:national )?cumulative total to ([\d,   ]+) confirmed cases "
                     r"and ([\d,   ]+) confirmed deaths")


def national_daily():
    j = json.load(open(os.path.join(ROOT, "data", "spread-summaries", "spread_summary.json")))
    nat = [r for r in j if r["location_level"] == "country" and r["country"] == "DRC"][0]
    out = {}
    for s in re.split(r"(?<=[.!?])\s+", nat["spread_description"]):
        m = NAT_RX.search(s)
        if not m:
            continue
        d = _date(m.group(2))
        row = {"sitrep": int(m.group(1)), "new_cases": _num(m.group(3))}
        c = CPM_RX.search(s)
        if c:
            row["community_pm_deaths"] = _num(c.group(1).split()[-1])
        k = CTE_RX_A.search(s) or CTE_RX_B.search(s)
        if k:
            row["cte_deaths"] = _num(k.group(1).split()[-1])
        t = TOT_RX.search(s)
        if t:
            row["new_deaths_stated"] = _num(t.group(1).split()[-1])
        sp = SPLIT_RX.search(s)
        if sp:                              # the "(13 community and 8 CTE)" phrasing
            row["community_pm_deaths"] = _num(sp.group(1).split()[-1])
            row["cte_deaths"] = _num(sp.group(2).split()[-1])
        cu = CUM_RX.search(s) or CUM_RX2.search(s)
        if cu:
            row["cum_cases_stated"] = _num(cu.group(1))
            row["cum_deaths_stated"] = _num(cu.group(2))
        out[d] = row
    return nat, out


# --------------------------------------- national samples analysed / positivity
DATE_RX = re.compile(r"\b(\d{1,2} (?:January|February|March|April|May|June|July|August|"
                     r"September|October|November|December) 2026)\b")
# "X% on <date> (p of n samples analysed)" in all the phrasings the corpus uses.
# Only applied inside a sentence that is explicitly about sample POSITIVITY, so that
# the identically-shaped contact-follow-up lists ("83.1% on 9 October (26 170 of
# 31 476)") cannot be mistaken for laboratory denominators.
P_ANY = re.compile(r"([\d.]+)% on (\d{1,2} (?:January|February|March|April|May|June|July|"
                   r"August|September|October|November|December)(?: 2026)?) "
                   r"\(([\w,   ]+?) of ([\d,   ]+)"
                   r"(?: samples[^)]*)?\)")
MAX_NATIONAL_SAMPLES_PER_DAY = 2000     # national daily denominators are in the hundreds


def national_positivity():
    j = json.load(open(os.path.join(ROOT, "data", "context-summaries", "context_summary.json")))
    out = {}
    for r in j:
        if r["category"] != "surveillance_data_quality":
            continue
        for s in re.split(r"(?<=[.!?])\s+", r["context_description"]):
            if "positivity" not in s.lower():
                continue
            for m in P_ANY.finditer(s):
                dtxt = m.group(2)
                if not dtxt.endswith("2026"):
                    dtxt += " 2026"
                d = _date(dtxt)
                pos, smp = _num(m.group(3).split()[-1]), _num(m.group(4))
                if pos is None or smp is None:
                    continue
                if smp > MAX_NATIONAL_SAMPLES_PER_DAY or pos > smp:
                    continue              # a provincial or non-laboratory denominator
                pct = float(m.group(1))
                if abs(pos / smp * 100 - pct) > 0.2:
                    continue              # the quoted % must match p/n -> national line
                out.setdefault(d, {"positivity_pct": pct, "positives": pos, "samples": smp})
    return out


# --------------------------------------- safe-burial / swab operations
ITURI_RX = re.compile(
    r"on (\d{1,2} \w+ 2026) in Ituri, of ([\d,   ]+) safe and dignified burial alerts "
    r"\(including ([\w]+) carried over from the previous day\), ([\d,   ]+) safe and "
    r"dignified burials were carried out \(([\d.]+)%\) and ([\d,   ]+) bodies were swabbed")
ITURI_CO_END = re.compile(r"([\w]+) alerts? still carried over at the end of the day")

NK_RX_A = re.compile(
    r"on (\d{1,2} \w+ 2026) in North Kivu, of ([\d,   ]+) safe and dignified burial "
    r"alerts(?: and ([\d,   ]+) alerts carried over from the previous day)?, "
    r"([\d,   ]+) safe and dignified burials were carried out"
    r"(?: \(([\d.]+)%\))? and ([\d,   ]+) bodies were swabbed")
NK_RX_B = re.compile(
    r"on (\d{1,2} \w+ 2026) in North Kivu, of ([\d,   ]+) expected deaths "
    r"\(([\d,   ]+) alerts and ([\d,   ]+) carried over\), "
    r"([\d,   ]+) safe and dignified burials were carried out \(([\d.]+)%\) and "
    r"([\d,   ]+) bodies were swabbed")
NK_CO_NEXT = re.compile(r"([\d,   ]+) alerts? carried over to the following day")


def burials():
    j = json.load(open(os.path.join(ROOT, "data", "npi-summaries", "npi_summary.json")))
    ituri, nk = {}, {}
    for r in j:
        t = r.get("npi_description") or r.get("intervention_description") or ""
        for s in re.split(r"(?<=[.!?])\s+", t):
            m = ITURI_RX.search(s)
            if m:
                d = _date(m.group(1))
                row = {"alerts": _num(m.group(2)), "carried_in": _num(m.group(3)),
                       "burials": _num(m.group(4)), "burial_pct": float(m.group(5)),
                       "swabbed": _num(m.group(6))}
                e = ITURI_CO_END.search(s)
                if e:
                    row["carried_out_end_of_day"] = _num(e.group(1))
                ituri[d] = row
            m = NK_RX_B.search(s)
            if m:
                d = _date(m.group(1))
                row = {"expected": _num(m.group(2)), "alerts": _num(m.group(3)),
                       "carried_in": _num(m.group(4)), "burials": _num(m.group(5)),
                       "burial_pct": float(m.group(6)), "swabbed": _num(m.group(7))}
                e = NK_CO_NEXT.search(s)
                if e:
                    row["carried_out_end_of_day"] = _num(e.group(1))
                nk[d] = row
                continue
            m = NK_RX_A.search(s)
            if m:
                d = _date(m.group(1))
                row = {"alerts": _num(m.group(2)), "carried_in": _num(m.group(3)),
                       "burials": _num(m.group(4)), "swabbed": _num(m.group(6))}
                if m.group(5):
                    row["burial_pct"] = float(m.group(5))
                e = NK_CO_NEXT.search(s)
                if e:
                    row["carried_out_end_of_day"] = _num(e.group(1))
                nk[d] = row
    return ituri, nk


# --------------------------------------- national alert volume / verification
def alert_days():
    """National alert volume / verification / validation by data day, from the
    surveillance_data_quality narrative.  Three phrasings occur; all three are
    parsed and the results merged."""
    j = json.load(open(os.path.join(ROOT, "data", "context-summaries", "context_summary.json")))
    txt = " ".join(r["context_description"] for r in j
                   if r["category"] == "surveillance_data_quality")
    out = {}

    # (a) "3 197 alerts [were reported] in the six [notifying] provinces on 7 October,
    #      all verified (100%) / of which 3 059 were verified (97.1%), 506 (15.8%) validated"
    for m in re.finditer(
            r"([\d   ,]+) alerts (?:were reported )?in (?:the )?(\w+) "
            r"(?:notifying )?provinces?(?:[^.;]*?)? on (\d{1,2} \w+)"
            r"(?:[^.;]*?all verified|[^.;]*?of which ([\d   ,]+) were verified "
            r"\(([\d.]+)%\)|[^.;]*?([\d.]+)% verified)?"
            r"[^.;]*?([\d   ,]+) \(([\d.]+)%\) validated", txt):
        d = _date(m.group(3) + " 2026")
        ver_n = _num(m.group(4)) if m.group(4) else None
        ver_p = (float(m.group(5)) if m.group(5)
                 else float(m.group(6)) if m.group(6) else 100.0)
        if ver_n is None:
            ver_n = round(_num(m.group(1)) * ver_p / 100)
        out[d] = {"alerts": _num(m.group(1)), "provinces": NUMWORD.get(m.group(2).lower()),
                  "verified": ver_n,
                  "verified_pct": ver_p,
                  "validated": _num(m.group(7)), "validated_pct": float(m.group(8))}

    # (b) "INSP reports for 6 October 2026 ... 3 035 alerts in the six provinces that
    #      notified alerts, all verified (100%), 494 (16.3%) validated"
    for m in re.finditer(
            r"for (\d{1,2} \w+ 2026)[^.;]*?: INSP reports ([\d   ,]+) alerts in the "
            r"(\w+) provinces that notified alerts, all verified \(100%\), "
            r"([\d   ,]+) \(([\d.]+)%\) validated", txt):
        d = _date(m.group(1))
        out.setdefault(d, {"alerts": _num(m.group(2)),
                           "provinces": NUMWORD.get(m.group(3).lower()),
                           "verified": _num(m.group(2)), "verified_pct": 100.0,
                           "validated": _num(m.group(4)), "validated_pct": float(m.group(5))})

    # (c) "... on 6 October 2026: INSP reports 3 035 alerts ..." (date-first phrasing)
    for m in re.finditer(
            r"on (\d{1,2} \w+ 2026): INSP reports ([\d   ,]+) alerts[^.;]*?, "
            r"all verified \(100%\), ([\d   ,]+) \(([\d.]+)%\) validated", txt):
        d = _date(m.group(1))
        out.setdefault(d, {"alerts": _num(m.group(2)), "provinces": None,
                           "verified": _num(m.group(2)), "verified_pct": 100.0,
                           "validated": _num(m.group(3)), "validated_pct": float(m.group(4))})
    return out


# ================================================================ build
def main():
    cases, deaths = read_series()
    anchor_date = max(max(cases), max(deaths))
    inc_c, inc_d = span_increments(cases), span_increments(deaths)

    nat_rec, nat = national_daily()
    pos = national_positivity()
    ituri, nk = burials()

    # ---------------- publication lag from report_history (the cut convention)
    lag = []
    for e in nat_rec["report_history"]:
        if e["source"] != "INSP":
            continue
        m = re.match(r"(\d{4}-\d{2}-\d{2})_", e["file_name"])
        if not m:
            continue
        data_day = dt.date.fromisoformat(m.group(1))
        pub = dt.date.fromisoformat(e["date_report"])
        if data_day >= dt.date(2026, 9, 20):
            lag.append({"data_day": data_day.isoformat(), "published": pub.isoformat(),
                        "lag_days": (pub - data_day).days,
                        "published_dow": pub.strftime("%a")})
    lag.sort(key=lambda r: r["data_day"])
    cut0_pub = [r for r in lag if r["published"] == CURRENT_WEEK_ENDING.isoformat()]

    # ---------------- narrative daily reconstruction of the cohort week
    cohort_days = [COHORT_MONDAY + dt.timedelta(days=i) for i in range(7)]
    narr_days = [d for d in cohort_days if d in nat]
    narrative = []
    for d in sorted(set(list(nat)) & set(cohort_days + [COHORT_MONDAY - dt.timedelta(days=1)])):
        n = nat[d]
        cpm, cte = n.get("community_pm_deaths"), n.get("cte_deaths")
        narrative.append({
            "date": d.isoformat(), "dow": d.strftime("%a"), "sitrep": n.get("sitrep"),
            "new_cases": n.get("new_cases"),
            "community_pm_deaths": cpm, "cte_deaths": cte,
            "new_deaths": (cpm + cte) if (cpm is not None and cte is not None) else None,
            "new_deaths_stated": n.get("new_deaths_stated"),
            "split_closes": (None if (cpm is None or cte is None
                                      or n.get("new_deaths_stated") is None)
                             else (cpm + cte) == n["new_deaths_stated"]),
            "samples": (pos.get(d) or {}).get("samples"),
            "positives": (pos.get(d) or {}).get("positives"),
            "positivity_pct": (pos.get(d) or {}).get("positivity_pct"),
            "cum_cases_stated": n.get("cum_cases_stated"),
            "cum_deaths_stated": n.get("cum_deaths_stated"),
        })

    # reconcile the narrative against the processed CSV cumulatives
    base_date = dt.date(2026, 10, 4)
    recon = []
    run_c, run_d = cases[base_date], deaths[base_date]
    for d in [base_date + dt.timedelta(days=i) for i in range(1, 7)]:
        run_c += nat[d]["new_cases"]
        run_d += nat[d]["community_pm_deaths"] + nat[d]["cte_deaths"]
        recon.append({"date": d.isoformat(), "narrative_cum_cases": run_c,
                      "narrative_cum_deaths": run_d,
                      "csv_cum_cases": cases.get(d), "csv_cum_deaths": deaths.get(d),
                      "match_cases": (cases.get(d) is None) or cases[d] == run_c,
                      "match_deaths": (deaths.get(d) is None) or deaths[d] == run_d})

    # ---------------- cohort-week observed volume (Mon .. anchor_date)
    obs_days = [d for d in cohort_days if d <= anchor_date]
    obs = {"n_days": len(obs_days),
           "first": obs_days[0].isoformat(), "last": obs_days[-1].isoformat(),
           "cases": cases[anchor_date] - cases[base_date],
           "deaths": deaths[anchor_date] - deaths[base_date],
           "cases_from_narrative": sum(nat[d]["new_cases"] for d in obs_days),
           "deaths_from_narrative": sum(nat[d]["community_pm_deaths"] + nat[d]["cte_deaths"]
                                        for d in obs_days)}
    obs["narrative_matches_csv"] = (obs["cases"] == obs["cases_from_narrative"]
                                    and obs["deaths"] == obs["deaths_from_narrative"])

    # ---------------- full weekly totals from the CSV cumulatives at week ends
    def weekly(cum):
        ends = sorted(d for d in cum if d.weekday() == 6)
        return {e: cum[e] - cum[p] for p, e in zip(ends, ends[1:])}

    wk_c, wk_d = weekly(cases), weekly(deaths)

    # ---------------- Mon..Sat share of the full week, last complete weeks
    # Sunday value needed; for every complete week it is the CSV daily increment,
    # for the week ending 2026-10-04 it is the narrative value (no CSV row 10-03).
    def sunday_value(week_ending, cum, nat_key):
        prev = week_ending - dt.timedelta(days=1)
        if prev in cum and week_ending in cum:
            return cum[week_ending] - cum[prev]
        n = nat.get(week_ending)
        if n is None:
            return None
        return (n["new_cases"] if nat_key == "cases"
                else n["community_pm_deaths"] + n["cte_deaths"])

    WINDOW = 6
    week_ends = sorted(w for w in wk_c if w <= week_end(anchor_date) - dt.timedelta(days=7))
    win = week_ends[-WINDOW:]
    sh_c, sh_d, detail = [], [], []
    for w in win:
        sc, sd = sunday_value(w, cases, "cases"), sunday_value(w, deaths, "deaths")
        if sc is None or sd is None:
            continue
        a, b = (wk_c[w] - sc) / wk_c[w], (wk_d[w] - sd) / wk_d[w]
        sh_c.append(a)
        sh_d.append(b)
        detail.append({"week_ending": w.isoformat(), "week_cases": wk_c[w],
                       "week_deaths": wk_d[w], "sunday_cases": sc, "sunday_deaths": sd,
                       "mon_sat_share_cases": round(a, 5), "mon_sat_share_deaths": round(b, 5)})
    mean_sh_c, mean_sh_d = sum(sh_c) / len(sh_c), sum(sh_d) / len(sh_d)

    prev_w = week_end(anchor_date) - dt.timedelta(days=7)
    trunc = {
        "n_observed_days": len(obs_days), "unobserved_days": 7 - len(obs_days),
        "window_weeks": detail,
        "mean_mon_sat_share_cases": round(mean_sh_c, 5),
        "mean_mon_sat_share_deaths": round(mean_sh_d, 5),
        "seven_day_equivalent_cases": round(obs["cases"] / mean_sh_c, 1),
        "seven_day_equivalent_deaths": round(obs["deaths"] / mean_sh_d, 1),
        "prev_week_ending": prev_w.isoformat(),
        "prev_week_cases": wk_c[prev_w], "prev_week_deaths": wk_d[prev_w],
    }
    trunc["growth_vs_prev_cases"] = round(
        trunc["seven_day_equivalent_cases"] / wk_c[prev_w] - 1, 4)
    trunc["growth_vs_prev_deaths"] = round(
        trunc["seven_day_equivalent_deaths"] / wk_d[prev_w] - 1, 4)

    # ---------------- ex-post test of the 2026-10-06 vintage's completion step
    w40 = dt.date(2026, 10, 4)
    expost = {
        "week_ending": w40.isoformat(),
        "observed_at_prev_vintage_mon_fri_cases": cases[dt.date(2026, 10, 2)] - cases[dt.date(2026, 9, 27)],
        "observed_at_prev_vintage_mon_fri_deaths": deaths[dt.date(2026, 10, 2)] - deaths[dt.date(2026, 9, 27)],
        "prev_vintage_projection_cases": 448.6,    # reasoning/2026-10-06_...md section 3.3
        "prev_vintage_projection_deaths": 222.3,
        "realised_week_cases": wk_c[w40], "realised_week_deaths": wk_d[w40],
    }
    expost["err_cases"] = round(expost["prev_vintage_projection_cases"] / wk_c[w40] - 1, 4)
    expost["err_deaths"] = round(expost["prev_vintage_projection_deaths"] / wk_d[w40] - 1, 4)

    # ---------------- laboratory identity: new confirmed cases == same-day positives
    lab = []
    for d in sorted(nat):
        if d < COHORT_MONDAY - dt.timedelta(days=14):
            continue
        p = (pos.get(d) or {}).get("positives")
        if p is None or nat[d].get("new_cases") is None:
            continue
        lab.append({"date": d.isoformat(), "new_cases": nat[d]["new_cases"],
                    "positives": p, "match": nat[d]["new_cases"] == p,
                    "in_cohort_week": d >= COHORT_MONDAY})
    lab_cohort = [r for r in lab if r["in_cohort_week"]]

    # ---------------- death-channel composition by week (narrative split)
    def comp(week_ending, upto=None):
        mon = week_ending - dt.timedelta(days=6)
        days = [mon + dt.timedelta(days=i) for i in range(7)]
        if upto:
            days = [d for d in days if d <= upto]
        days = [d for d in days if d in nat and nat[d].get("community_pm_deaths") is not None
                and nat[d].get("cte_deaths") is not None]
        if not days:
            return None
        cpm = sum(nat[d]["community_pm_deaths"] for d in days)
        cte = sum(nat[d]["cte_deaths"] for d in days)
        nc = sum(nat[d]["new_cases"] for d in days)
        nd = cpm + cte
        return {"week_ending": week_ending.isoformat(), "days_with_split": len(days),
                "community_pm_deaths": cpm, "cte_deaths": cte,
                "new_deaths": nd, "new_cases": nc,
                "cte_share_of_deaths": round(cte / nd, 4),
                "pm_share_of_confirmations": round(cpm / nc, 4)}

    composition = [c for c in (comp(dt.date(2026, 9, 20)), comp(dt.date(2026, 9, 27)),
                               comp(dt.date(2026, 10, 4)),
                               comp(CURRENT_WEEK_ENDING, upto=anchor_date)) if c]
    # three-week pooled (the weeks with a complete narrative split before the cohort)
    pool = [c for c in composition if c["week_ending"] != composition[0]["week_ending"]]
    pooled = {"weeks": [c["week_ending"] for c in pool],
              "cte_share_of_deaths": round(sum(c["cte_deaths"] for c in pool)
                                           / sum(c["new_deaths"] for c in pool), 4),
              "pm_share_of_confirmations": round(sum(c["community_pm_deaths"] for c in pool)
                                                 / sum(c["new_cases"] for c in pool), 4)}

    # ---------------- testing throughput / positivity, cohort week vs previous week
    def throughput(days):
        rows = [(d, pos[d]) for d in days if d in pos and pos[d].get("samples")]
        if not rows:
            return None
        S = sum(v["samples"] for _, v in rows)
        P = sum(v["positives"] for _, v in rows)
        return {"days": [d.isoformat() for d, _ in rows], "n_days": len(rows),
                "samples": S, "positives": P,
                "mean_samples_per_day": round(S / len(rows), 1),
                "pooled_positivity": round(P / S, 4),
                "mean_confirmations_per_day": round(P / len(rows), 1)}

    prev_days = [COHORT_MONDAY - dt.timedelta(days=7 - i) for i in range(7)]
    testing = {"cohort_week": throughput(obs_days), "previous_week": throughput(prev_days)}
    if testing["cohort_week"] and testing["previous_week"]:
        a, b = testing["cohort_week"], testing["previous_week"]
        testing["change"] = {
            "samples_per_day_rel": round(a["mean_samples_per_day"] / b["mean_samples_per_day"] - 1, 4),
            "pooled_positivity_rel": round(a["pooled_positivity"] / b["pooled_positivity"] - 1, 4),
            "confirmations_per_day_rel": round(
                a["mean_confirmations_per_day"] / b["mean_confirmations_per_day"] - 1, 4)}

    # ---------------- backlog-dump screen on resolvable daily increments since 1 Aug
    def mstats(inc):
        v = [r["value"] for d, r in inc.items()
             if d >= dt.date(2026, 8, 1) and r["span_days"] == 1]
        m = sum(v) / len(v)
        sd = (sum((x - m) ** 2 for x in v) / (len(v) - 1)) ** 0.5
        return {"n_single_day": len(v), "mean": round(m, 2), "sd": round(sd, 2),
                "threshold_mean_plus_2sd": round(m + 2 * sd, 1)}

    dump = {"cases": mstats(inc_c), "deaths": mstats(inc_d)}
    coh_c = [nat[d]["new_cases"] for d in obs_days]
    coh_d = [nat[d]["community_pm_deaths"] + nat[d]["cte_deaths"] for d in obs_days]
    dump["cohort_week_daily_cases"] = coh_c
    dump["cohort_week_daily_deaths"] = coh_d
    dump["cohort_week_max_case_increment"] = max(coh_c)
    dump["cohort_week_max_death_increment"] = max(coh_d)
    dump["cases"]["exceedances_in_cohort_week"] = sum(
        1 for x in coh_c if x > dump["cases"]["threshold_mean_plus_2sd"])
    dump["deaths"]["exceedances_in_cohort_week"] = sum(
        1 for x in coh_d if x > dump["deaths"]["threshold_mean_plus_2sd"])

    # ---------------- safe-burial queue: the death channel's measured backlog
    def bur_block(tbl, name):
        rows = {d.isoformat(): v for d, v in sorted(tbl.items()) if d >= COHORT_MONDAY}
        if not rows:
            return None
        sw = [v["swabbed"] for v in rows.values() if v.get("swabbed") is not None]
        ci = [v["carried_in"] for v in rows.values() if v.get("carried_in") is not None]
        last = sorted(rows)[-1]
        out = {"province": name, "daily": rows,
               "mean_swabbed_per_day": round(sum(sw) / len(sw), 2) if sw else None,
               "mean_carried_in": round(sum(ci) / len(ci), 2) if ci else None,
               "last_day": last,
               "carried_out_end_of_last_day": rows[last].get("carried_out_end_of_day")}
        # When INSP does not state the end-of-day carry-over for the last cohort day
        # (Ituri), the province's own mean "carried over from the previous day" is the
        # steady-state size of the same queue and is used instead; flagged as a proxy.
        out["queue_at_cut"] = out["carried_out_end_of_last_day"]
        out["queue_at_cut_is_proxy"] = False
        if out["queue_at_cut"] is None and out["mean_carried_in"] is not None:
            out["queue_at_cut"] = out["mean_carried_in"]
            out["queue_at_cut_is_proxy"] = True
        if out["queue_at_cut"] is not None and out["mean_swabbed_per_day"]:
            out["littles_law_queue_days"] = round(
                out["queue_at_cut"] / out["mean_swabbed_per_day"], 3)
        return out

    burial = {"ituri": bur_block(ituri, "Ituri"), "north_kivu": bur_block(nk, "North Kivu")}
    qi, qn = burial["ituri"], burial["north_kivu"]
    if qi and qn and qi.get("littles_law_queue_days") is not None \
            and qn.get("littles_law_queue_days") is not None:
        wi, wn = qi["mean_swabbed_per_day"], qn["mean_swabbed_per_day"]
        burial["national_swab_weighted_queue_days"] = round(
            (wi * qi["littles_law_queue_days"] + wn * qn["littles_law_queue_days"]) / (wi + wn), 3)
        burial["bodies_in_queue_at_cut"] = qi["queue_at_cut"] + qn["queue_at_cut"]
        # share of swabbed bodies that confirm, from the cohort week itself
        tot_pm = sum(nat[d]["community_pm_deaths"] for d in obs_days)
        tot_swab = sum(v["swabbed"] for v in list(qi["daily"].values()) if v.get("swabbed"))
        tot_swab += sum(v["swabbed"] for v in list(qn["daily"].values()) if v.get("swabbed"))
        burial["cohort_community_pm_deaths"] = tot_pm
        burial["cohort_bodies_swabbed_ituri_plus_nk"] = tot_swab
        burial["pm_confirmation_rate"] = round(tot_pm / tot_swab, 4)
        burial["expected_confirmed_deaths_in_queue_at_cut"] = round(
            burial["bodies_in_queue_at_cut"] * burial["pm_confirmation_rate"], 1)
        burial["queue_share_of_7day_equivalent_deaths"] = round(
            burial["expected_confirmed_deaths_in_queue_at_cut"]
            / trunc["seven_day_equivalent_deaths"], 4)

    # ---------------- national alert volume / verification inside the cohort week
    alerts = {d.isoformat(): v for d, v in sorted(alert_days().items())
              if d is not None and d >= COHORT_MONDAY - dt.timedelta(days=7)}

    # ---------------- anchor provenance
    meta = json.load(open(os.path.join(ROOT, "data", "processed",
                                       "DRC_numerical_data_daily_metadata.json")))
    fb = meta["insp_fallback"]

    frame = {
        "generated_by": "reasoning/code/2026-10-13_future-underreporting-full_frame.py",
        "contract": {"forecast_date": FORECAST_DATE.isoformat(), "information_cutoff": CUTOFF,
                     "country": COUNTRY,
                     "current_week_ending": CURRENT_WEEK_ENDING.isoformat(),
                     "cohort_monday": COHORT_MONDAY.isoformat(),
                     "iso_week": CURRENT_WEEK_ENDING.isocalendar()[1],
                     "horizon_week_endings": HORIZON_WEEK_ENDINGS,
                     "cut_offsets_from_cohort_monday": CUT_OFFSETS,
                     "cut_data_days": CUT_DATA_DAYS,
                     "cut0_data_day_is_anchor": CUT_DATA_DAYS[0] == anchor_date.isoformat(),
                     "cut0_sitrep_published_in_corpus": bool(cut0_pub)},
        "anchor": {"anchor_date": anchor_date.isoformat(),
                   "cumulative_confirmed_cases": cases[anchor_date],
                   "cumulative_confirmed_deaths": deaths[anchor_date],
                   "series_last_row": max(max(cases), max(deaths)).isoformat(),
                   "provenance": {"sitrep": fb.get("report_number"), "date": fb.get("date"),
                                  "post_url": fb.get("post_url"), "pdf_url": fb.get("pdf_url"),
                                  "values": fb.get("values")},
                   "anchor_equals_current_week_ending_minus_days":
                       (CURRENT_WEEK_ENDING - anchor_date).days},
        "insp_publication_lag": {"rows": lag,
                                 "distinct_lags": sorted(set(r["lag_days"] for r in lag)),
                                 "published_on_current_week_ending": cut0_pub},
        "cohort_week_narrative": narrative,
        "narrative_series_reconciliation": recon,
        "observed_cohort_volume": obs,
        "weekly_totals": {w.isoformat(): {"cases": wk_c[w], "deaths": wk_d.get(w)}
                          for w in sorted(wk_c)[-8:]},
        "right_truncation": trunc,
        "expost_prev_vintage_completion": expost,
        "lab_identity_check": {"rows": lab, "cohort_matches": sum(r["match"] for r in lab_cohort),
                               "cohort_rows": len(lab_cohort),
                               "all_matches": sum(r["match"] for r in lab),
                               "all_rows": len(lab)},
        "composition": composition, "composition_pooled_pre_cohort": pooled,
        "testing": testing,
        "backlog_dump_screen": dump,
        "burial_queue": burial,
        "national_alerts": alerts,
    }
    json.dump(frame, open(OUT, "w"), indent=1)
    print(json.dumps(frame, indent=1))


if __name__ == "__main__":
    main()
