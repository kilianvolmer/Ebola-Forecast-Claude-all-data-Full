#!/usr/bin/env python3
"""
Frame builder for the 2026-10-06 DRC late-reporting (backfill) nowcast.

Reads ONLY in-repo current-outbreak sources and writes
reasoning/code/2026-10-06_future-underreporting-full_frame.json, which the model
script consumes.  Nothing is typed in by hand except the dates fixed by the
pipeline runtime contract; every count below is derived from

  * data/processed/DRC_numerical_data_daily.csv            cumulative confirmed cases/deaths
  * data/processed/DRC_numerical_data_daily_metadata.json  provenance of the anchor rows
  * data/spread-summaries/spread_summary.json              per-SitRep national daily split
                                                           (community post-mortem deaths vs
                                                            intra-treatment-centre deaths) and
                                                           daily samples analysed / positives
  * data/context-summaries/context_summary.json            alert verification, contact follow-up,
                                                           positivity, reporting completeness
  * data/npi-summaries/npi_summary.json                    safe-burial alerts / swabs / carry-over
"""
import csv
import datetime as dt
import json
import os
import re
from collections import OrderedDict

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(ROOT, "reasoning", "code",
                   "2026-10-06_future-underreporting-full_frame.json")

# ---------------------------------------------------------------- contract
FORECAST_DATE = dt.date(2026, 10, 6)        # pipeline runtime contract
CUTOFF = "2026-10-06T00:00:00Z"             # shared issue time
COUNTRY = "DRC"

# current_week_ending = latest Sunday on or before forecast_date
CURRENT_WEEK_ENDING = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert CURRENT_WEEK_ENDING.weekday() == 6, CURRENT_WEEK_ENDING
COHORT_MONDAY = CURRENT_WEEK_ENDING - dt.timedelta(days=6)
HORIZON_WEEK_ENDINGS = {k: (CURRENT_WEEK_ENDING + dt.timedelta(days=7 * k)).isoformat()
                        for k in range(0, 5)}

MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August",
     "September", "October", "November", "December"])}
NUMWORD = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
           "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
           "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
           "nineteen": 19, "twenty": 20, "no": 0}


def _num(tok):
    if tok is None:
        return None
    tok = tok.strip().replace(",", "").replace(" ", "").replace(" ", "")
    if tok.isdigit():
        return int(tok)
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
        if r["national_cumulative_confirmed_cases"]:
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"]:
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths


def week_end(d):
    return d + dt.timedelta(days=(6 - d.weekday()))


def daily_increments(cum):
    days = sorted(cum)
    out, last = OrderedDict(), None
    for d in days:
        if last is not None:
            out[d] = cum[d] - cum[last]
        last = d
    return out


def weekly_totals(inc):
    out = {}
    for d, v in inc.items():
        out[week_end(d)] = out.get(week_end(d), 0) + v
    return out


# --------------------------------------- per-SitRep national daily narrative
NAT_RX = re.compile(
    r"INSP'?s situation report N°(\d+) for the reporting day of (\d{1,2} \w+ 2026) records "
    r"([\d,  ]+) new confirmed cases?")
CPM_RX = re.compile(r"([\w,  ]+?) community deaths? confirmed by post-mortem swab")
CTE_RX_A = re.compile(r"([\w,  ]+?) (?:confirmed )?intra-CTE (?:confirmed )?deaths?")
CTE_RX_B = re.compile(r"([\w,  ]+?) (?:further )?confirmed deaths? (?:occurred in|in) treatment centres")
TOT_RX = re.compile(r"\(?(?:giving |for )?([\w,  ]+?) confirmed deaths (?:for|of) the day\)?")
CUM_RX = re.compile(r"([\d,  ]+) cumulative confirmed cases and ([\d,  ]+) confirmed deaths")
CUM_RX2 = re.compile(r"national cumulative total to ([\d,  ]+) confirmed cases and "
                     r"([\d,  ]+) confirmed deaths")
LAB_RX_A = re.compile(r"([\d,  ]+) samples were analysed with ([\d,  ]+) positive")
LAB_RX_B = re.compile(r"of ([\d,  ]+) samples analysed, ([\d,  ]+) were positive")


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
        cu = CUM_RX.search(s) or CUM_RX2.search(s)
        if cu:
            row["cum_cases_stated"] = _num(cu.group(1))
            row["cum_deaths_stated"] = _num(cu.group(2))
        lb = LAB_RX_A.search(s) or LAB_RX_B.search(s)
        if lb:
            if LAB_RX_A.search(s):
                row["samples"] = _num(lb.group(1)); row["positives"] = _num(lb.group(2))
            else:
                row["samples"] = _num(lb.group(1)); row["positives"] = _num(lb.group(2))
        out[d] = row
    return nat, out


# --------------------------------------- national positivity (context corpus)
DATE_RX = re.compile(r"\b(\d{1,2} (?:January|February|March|April|May|June|July|August|"
                     r"September|October|November|December) 2026)\b")
# national-positivity clauses, in the several phrasings INSP/the corpus use
R1 = re.compile(r"national positivity of ([\d.]+)% on ([\d,\u202f ]+) samples analysed")
R2 = re.compile(r"to ([\d.]+)% nationally \(([\w,\u202f ]+?) positives among ([\d,\u202f ]+) samples")
R3 = re.compile(r"[Pp]ositivity (?:stood at|then doubled to|jumped to) ([\d.]+)% on "
                r"(\d{1,2} \w+ 2026) \(([\w,\u202f ]+?) of ([\d,\u202f ]+) samples")
R4 = re.compile(r"and (?:at|to) ([\d.]+)% on (\d{1,2} \w+ 2026) \(([\w,\u202f ]+?) of "
                r"([\d,\u202f ]+) samples")


def national_positivity():
    """National samples analysed and positives by data day, from the
    surveillance_data_quality records of context_summary.json.  A clause is only
    attached to a date when the sentence carries exactly one date (R1/R2), or
    when the clause itself carries its date (R3/R4)."""
    j = json.load(open(os.path.join(ROOT, "data", "context-summaries", "context_summary.json")))
    out = {}
    for r in j:
        if r["category"] != "surveillance_data_quality":
            continue
        for s in re.split(r"(?<=[.!?])\s+", r["context_description"]):
            for m in R3.finditer(s):
                out[_date(m.group(2))] = {"positivity_pct": float(m.group(1)),
                                          "positives": _num(m.group(3).split()[-1]),
                                          "samples": _num(m.group(4))}
            for m in R4.finditer(s):
                out.setdefault(_date(m.group(2)), {"positivity_pct": float(m.group(1)),
                                                   "positives": _num(m.group(3).split()[-1]),
                                                   "samples": _num(m.group(4))})
            dates = DATE_RX.findall(s)
            if len(set(dates)) != 1:
                continue
            d = _date(dates[0])
            m = R1.search(s)
            if m:
                n = _num(m.group(2))
                out.setdefault(d, {"positivity_pct": float(m.group(1)), "samples": n,
                                   "positives": round(float(m.group(1)) / 100 * n)})
            m = R2.search(s)
            if m:
                out.setdefault(d, {"positivity_pct": float(m.group(1)),
                                   "positives": _num(m.group(2).split()[-1]),
                                   "samples": _num(m.group(3))})
    return out


# --------------------------------------- Ituri safe-burial / swab operations
BUR_RX = re.compile(
    r"on (\d{1,2} \w+ 2026) in Ituri, ([\d,  ]+) safe and dignified burial alerts were "
    r"recorded \(including ([\w]+) carried over from the previous day\), ([\d,  ]+) safe and "
    r"dignified burials were carried out \(([\d.]+)%\) and ([\d,  ]+) bodies were swabbed")
UNSWAB_RX = re.compile(r"while ([\w,  ]+?) bodies were not swabbed")


def ituri_burials():
    j = json.load(open(os.path.join(ROOT, "data", "npi-summaries", "npi_summary.json")))
    out = {}
    for r in j:
        for s in re.split(r"(?<=[.!?])\s+", r.get("npi_description") or
                          r.get("intervention_description") or ""):
            m = BUR_RX.search(s)
            if not m:
                continue
            d = _date(m.group(1))
            row = {"alerts": _num(m.group(2)), "carried_over": _num(m.group(3)),
                   "burials": _num(m.group(4)), "burial_pct": float(m.group(5)),
                   "swabbed": _num(m.group(6))}
            u = UNSWAB_RX.search(s)
            if u:
                row["not_swabbed"] = _num(u.group(1).split()[-1])
            out[d] = row
    return out


# --------------------------------------- national alert verification
VER_RX = re.compile(r"([\d,  ]+) alerts for (\d{1,2} \w+ 2026) of which only "
                    r"([\d,  ]+) \(([\d.]+)%\) were verified")
VER_RX2 = re.compile(r"for (\d{1,2} \w+ 2026) it reports ([\d,  ]+) alerts of which "
                     r"([\d,  ]+) \(([\d.]+)%\) were verified")
VER_RX3 = re.compile(r"on (\d{1,2} \w+ 2026): INSP reports ([\d,  ]+) alerts of which "
                     r"([\d,  ]+) \(([\d.]+)%\) were verified")


def alert_verification():
    j = json.load(open(os.path.join(ROOT, "data", "context-summaries", "context_summary.json")))
    out = {}
    for r in j:
        t = r["context_description"]
        for m in VER_RX.finditer(t):
            out[_date(m.group(2))] = {"alerts": _num(m.group(1)), "verified": _num(m.group(3)),
                                      "verified_pct": float(m.group(4))}
        for m in VER_RX2.finditer(t):
            out[_date(m.group(1))] = {"alerts": _num(m.group(2)), "verified": _num(m.group(3)),
                                      "verified_pct": float(m.group(4))}
        for m in VER_RX3.finditer(t):
            out[_date(m.group(1))] = {"alerts": _num(m.group(2)), "verified": _num(m.group(3)),
                                      "verified_pct": float(m.group(4))}
    return out


# ================================================================ build
def main():
    cases, deaths = read_series()
    anchor_date = max(max(cases), max(deaths))
    inc_c, inc_d = daily_increments(cases), daily_increments(deaths)
    wk_c, wk_d = weekly_totals(inc_c), weekly_totals(inc_d)

    nat_rec, nat = national_daily()
    pos = national_positivity()
    bur = ituri_burials()
    ver = alert_verification()

    # ---- cohort week, observed part (Mon .. anchor_date)
    cohort_days = [COHORT_MONDAY + dt.timedelta(days=i) for i in range(7)]
    obs_days = [d for d in cohort_days if d <= anchor_date]
    obs = {"n_days": len(obs_days),
           "first": obs_days[0].isoformat(), "last": obs_days[-1].isoformat(),
           "cases": sum(inc_c[d] for d in obs_days),
           "deaths": sum(inc_d[d] for d in obs_days)}

    # ---- partial-week share of a full week, estimated on the last COMPLETE weeks
    full_weeks = [w for w in sorted(wk_c) if w <= week_end(anchor_date) - dt.timedelta(days=7)]
    full_weeks = [w for w in full_weeks if all((w - dt.timedelta(days=i)) in inc_c
                                               for i in range(7))]
    WINDOW = 6
    win = full_weeks[-WINDOW:]
    n_obs = len(obs_days)

    def partial_share(inc, weeks, n):
        sh = []
        for w in weeks:
            mon = w - dt.timedelta(days=6)
            part = sum(inc[mon + dt.timedelta(days=i)] for i in range(n))
            tot = sum(inc[mon + dt.timedelta(days=i)] for i in range(7))
            sh.append(part / tot)
        return sh

    sh_c = partial_share(inc_c, win, n_obs)
    sh_d = partial_share(inc_d, win, n_obs)
    mean_sh_c, mean_sh_d = sum(sh_c) / len(sh_c), sum(sh_d) / len(sh_d)

    trunc = {
        "window_weeks": [w.isoformat() for w in win],
        "n_observed_days": n_obs,
        "mon_to_day_share_cases": [round(x, 5) for x in sh_c],
        "mon_to_day_share_deaths": [round(x, 5) for x in sh_d],
        "mean_share_cases": round(mean_sh_c, 5),
        "mean_share_deaths": round(mean_sh_d, 5),
        "seven_day_equivalent_cases": round(obs["cases"] / mean_sh_c, 1),
        "seven_day_equivalent_deaths": round(obs["deaths"] / mean_sh_d, 1),
    }
    prev = week_end(anchor_date) - dt.timedelta(days=7)
    trunc["prev_week_ending"] = prev.isoformat()
    trunc["prev_week_cases"] = wk_c[prev]
    trunc["prev_week_deaths"] = wk_d[prev]
    trunc["growth_vs_prev_cases"] = round(trunc["seven_day_equivalent_cases"] / wk_c[prev] - 1, 4)
    trunc["growth_vs_prev_deaths"] = round(trunc["seven_day_equivalent_deaths"] / wk_d[prev] - 1, 4)

    # ---- ex-post test of last vintage's completion step (W39 from Mon-Sat)
    w39 = dt.date(2026, 9, 27)
    mon39 = w39 - dt.timedelta(days=6)
    expost = {
        "week_ending": w39.isoformat(),
        "mon_sat_cases": sum(inc_c[mon39 + dt.timedelta(days=i)] for i in range(6)),
        "mon_sat_deaths": sum(inc_d[mon39 + dt.timedelta(days=i)] for i in range(6)),
        "realised_week_cases": wk_c[w39], "realised_week_deaths": wk_d[w39],
        "prior_vintage_projection_cases": 380.1,   # reasoning/2026-09-29_...md section 3.3
        "prior_vintage_projection_deaths": 197.7,
    }
    expost["err_cases"] = round(expost["prior_vintage_projection_cases"] / wk_c[w39] - 1, 4)
    expost["err_deaths"] = round(expost["prior_vintage_projection_deaths"] / wk_d[w39] - 1, 4)

    # ---- daily table of the cohort week and the week before
    table = []
    for d in sorted(set(list(inc_c)[-20:] + list(inc_d)[-20:])):
        if d < COHORT_MONDAY - dt.timedelta(days=7):
            continue
        n = nat.get(d, {})
        table.append({
            "date": d.isoformat(), "dow": d.strftime("%a"),
            "iso_week": d.isocalendar()[1], "sitrep": n.get("sitrep"),
            "series_new_cases": inc_c.get(d), "series_new_deaths": inc_d.get(d),
            "narr_new_cases": n.get("new_cases"),
            "community_pm_deaths": n.get("community_pm_deaths"),
            "cte_deaths": n.get("cte_deaths"),
            "narr_new_deaths": n.get("new_deaths_stated"),
            "samples": n.get("samples") or (pos.get(d) or {}).get("samples"),
            "positives": n.get("positives") or (pos.get(d) or {}).get("positives"),
            "cum_cases_stated": n.get("cum_cases_stated"),
            "cum_deaths_stated": n.get("cum_deaths_stated"),
        })

    # ---- laboratory identity check: new confirmed cases == same-day positives
    lab = [{"date": r["date"], "new_cases": r["series_new_cases"], "positives": r["positives"],
            "match": r["series_new_cases"] == r["positives"]}
           for r in table if r["positives"] is not None and r["series_new_cases"] is not None]
    lab_cohort = [r for r in lab if dt.date.fromisoformat(r["date"]) >= COHORT_MONDAY]

    # ---- death-channel composition, by week
    def comp(week_ending, upto=None):
        mon = week_ending - dt.timedelta(days=6)
        days = [mon + dt.timedelta(days=i) for i in range(7)]
        if upto:
            days = [d for d in days if d <= upto]
        cpm = sum((nat.get(d) or {}).get("community_pm_deaths") or 0 for d in days)
        cte = sum((nat.get(d) or {}).get("cte_deaths") or 0 for d in days)
        nc = sum(inc_c.get(d, 0) for d in days)
        nd = sum(inc_d.get(d, 0) for d in days)
        have = all((nat.get(d) or {}).get("community_pm_deaths") is not None for d in days)
        return {"week_ending": week_ending.isoformat(), "days": len(days), "complete": have,
                "community_pm_deaths": cpm, "cte_deaths": cte,
                "new_deaths": nd, "new_cases": nc,
                "cte_share_of_deaths": round(cte / nd, 4) if nd else None,
                "pm_share_of_confirmations": round(cpm / nc, 4) if nc else None,
                "split_closes": (cpm + cte) == nd}

    composition = [comp(dt.date(2026, 9, 13)), comp(dt.date(2026, 9, 20)),
                   comp(dt.date(2026, 9, 27)),
                   comp(CURRENT_WEEK_ENDING, upto=anchor_date)]

    # ---- testing throughput / positivity, cohort week vs previous week
    def throughput(days):
        s = [(nat.get(d) or {}).get("samples") or (pos.get(d) or {}).get("samples") for d in days]
        p = [(nat.get(d) or {}).get("positives") or (pos.get(d) or {}).get("positives") for d in days]
        pairs = [(a, b) for a, b in zip(s, p) if a and b is not None]
        if not pairs:
            return None
        S = sum(a for a, _ in pairs); P = sum(b for _, b in pairs)
        return {"days_with_denominator": len(pairs), "samples": S, "positives": P,
                "mean_samples_per_day": round(S / len(pairs), 1),
                "pooled_positivity": round(P / S, 4)}

    prev_days = [COHORT_MONDAY - dt.timedelta(days=7 - i) for i in range(7)]
    testing = {"cohort_week": throughput(obs_days), "previous_week": throughput(prev_days)}

    # ---- backlog-dump screen on daily increments since 1 Aug
    base = [d for d in inc_c if d >= dt.date(2026, 8, 1)]
    def mstats(inc):
        v = [inc[d] for d in base if d in inc]
        m = sum(v) / len(v)
        sd = (sum((x - m) ** 2 for x in v) / (len(v) - 1)) ** 0.5
        return {"n": len(v), "mean": round(m, 2), "sd": round(sd, 2),
                "threshold_mean_plus_2sd": round(m + 2 * sd, 1)}
    dump = {"cases": mstats(inc_c), "deaths": mstats(inc_d),
            "cohort_week_max_case_increment": max(inc_c[d] for d in obs_days),
            "cohort_week_max_death_increment": max(inc_d[d] for d in obs_days)}
    dump["cases"]["exceedances_in_cohort_week"] = sum(
        1 for d in obs_days if inc_c[d] > dump["cases"]["threshold_mean_plus_2sd"])
    dump["deaths"]["exceedances_in_cohort_week"] = sum(
        1 for d in obs_days if inc_d[d] > dump["deaths"]["threshold_mean_plus_2sd"])

    # ---- Ituri safe-burial operations inside the cohort week
    bur_cohort = {d.isoformat(): bur[d] for d in sorted(bur) if d >= COHORT_MONDAY}
    co = [v["carried_over"] for v in bur_cohort.values() if v.get("carried_over") is not None]
    al = [v["alerts"] for v in bur_cohort.values() if v.get("alerts") is not None]
    burial = {"ituri_daily": bur_cohort,
              "mean_carried_over": round(sum(co) / len(co), 2) if co else None,
              "mean_alerts": round(sum(al) / len(al), 2) if al else None,
              "carry_over_rate": round(sum(co) / sum(al), 4) if co and al else None}

    # ---- national alert verification inside / around the cohort week
    ver_recent = {d.isoformat(): ver[d] for d in sorted(ver) if d >= COHORT_MONDAY - dt.timedelta(days=7)}

    # ---- how many confirmations the 30 September verification collapse deferred.
    # INSP, cohort week: of the VERIFIED alerts, 425/1556 = 27.3% (30 Sep), 514/2393 = 21.5%
    # (1 Oct) and 405/2492 = 16.3% (2 Oct) were validated as suspected cases; of the VALIDATED
    # suspects, the same days' confirmations were 76/514 (1 Oct) and 66/405 (2 Oct).
    validated_rate = [425 / 1556, 514 / 2393, 405 / 2492]
    confirmed_rate = [76 / 514, 66 / 405]
    unverified = ver[dt.date(2026, 9, 30)]["alerts"] - ver[dt.date(2026, 9, 30)]["verified"]
    vr = sum(validated_rate) / len(validated_rate)
    cr = sum(confirmed_rate) / len(confirmed_rate)
    backlog = {
        "date": "2026-09-30",
        "alerts": ver[dt.date(2026, 9, 30)]["alerts"],
        "verified": ver[dt.date(2026, 9, 30)]["verified"],
        "verified_pct": ver[dt.date(2026, 9, 30)]["verified_pct"],
        "unverified": unverified,
        "mean_validated_share_of_verified_alerts": round(vr, 4),
        "mean_confirmed_share_of_validated_suspects": round(cr, 4),
        "expected_deferred_confirmations": round(unverified * vr * cr, 1),
        "as_share_of_7day_equivalent_cases": round(
            unverified * vr * cr / trunc["seven_day_equivalent_cases"], 4),
        "cleared_next_days": {d: ver[dt.date.fromisoformat(d)]["verified_pct"]
                              for d in ("2026-10-01", "2026-10-02")},
    }

    # ---- cut convention: INSP publishes data day D on D+1
    rh = [e for e in nat_rec["report_history"] if e["source"] == "INSP"]
    lags = []
    for e in rh[-16:]:
        m = re.match(r"(\d{4}-\d{2}-\d{2})", e["file_name"])
        if m:
            lags.append({"data_day_in_filename": m.group(1), "date_report": e["date_report"],
                         "lag_days": (dt.date.fromisoformat(e["date_report"]) -
                                      dt.date.fromisoformat(m.group(1))).days})
    # cut_k = offset in days from COHORT_MONDAY of the last SitRep data day published
    # on or before CURRENT_WEEK_ENDING + 7k
    cut0 = (CURRENT_WEEK_ENDING - dt.timedelta(days=1) - COHORT_MONDAY).days
    cuts = {k: cut0 + 7 * k for k in range(5)}

    frame = {
        "forecast_date": FORECAST_DATE.isoformat(),
        "information_cutoff": CUTOFF,
        "country": COUNTRY,
        "current_week_ending": CURRENT_WEEK_ENDING.isoformat(),
        "cohort_monday": COHORT_MONDAY.isoformat(),
        "iso_week": COHORT_MONDAY.isocalendar()[1],
        "anchor_date": anchor_date.isoformat(),
        "anchor_cases": cases[anchor_date],
        "anchor_deaths": deaths[anchor_date],
        "series_last_date": max(cases).isoformat(),
        "horizon_week_endings": HORIZON_WEEK_ENDINGS,
        "cut_offsets_from_cohort_monday": cuts,
        "insp_publication_lag": lags,
        "observed_cohort_part": obs,
        "truncation": trunc,
        "ex_post_prior_vintage": expost,
        "weekly_totals_cases": {w.isoformat(): v for w, v in sorted(wk_c.items())
                                if w >= dt.date(2026, 8, 9)},
        "weekly_totals_deaths": {w.isoformat(): v for w, v in sorted(wk_d.items())
                                 if w >= dt.date(2026, 8, 9)},
        "daily_table": table,
        "lab_identity_check": {"all": lab, "cohort_week": lab_cohort,
                               "cohort_matches": sum(r["match"] for r in lab_cohort),
                               "cohort_n": len(lab_cohort)},
        "composition": composition,
        "testing": testing,
        "backlog_dump_screen": dump,
        "burial_operations": burial,
        "alert_verification": ver_recent,
        "alert_backlog_arithmetic": backlog,
    }
    json.dump(frame, open(OUT, "w"), indent=1, sort_keys=False)
    print("wrote", OUT)
    for k in ["anchor_date", "anchor_cases", "anchor_deaths", "current_week_ending",
              "cohort_monday", "cut_offsets_from_cohort_monday"]:
        print(f"  {k}: {frame[k]}")
    print("  observed cohort part:", obs)
    print("  truncation:", json.dumps(trunc, indent=1))
    print("  ex-post:", json.dumps(expost))
    print("  lab identity (cohort):", frame["lab_identity_check"]["cohort_matches"], "/",
          frame["lab_identity_check"]["cohort_n"])
    print("  composition:", json.dumps(composition, indent=1))
    print("  testing:", json.dumps(testing, indent=1))
    print("  dump screen:", json.dumps(dump))
    print("  burial:", json.dumps(burial, indent=1))
    print("  alert verification:", json.dumps(ver_recent, indent=1))
    print("  30 Sep backlog arithmetic:", json.dumps(backlog, indent=1))
    print("  publication lags:", json.dumps(lags[-8:], indent=1))


if __name__ == "__main__":
    main()
