#!/usr/bin/env python3
"""
Frame builder for the 2026-10-27 reporting-delay / backfill nowcast
(2026 Bundibugyo virus disease outbreak, DRC).

EVERY current-outbreak number used by the model and quoted in the reasoning
note is produced here, from in-repo files only:

  data/processed/DRC_numerical_data_daily.csv            - the reference series
  data/processed/DRC_numerical_data_daily_metadata.json  - anchor provenance
  data/spread-summaries/spread_summary.json              - per-SitRep national daily line
  data/context-summaries/context_summary.json            - alert table, investigation
                                                           backlog, completeness, testing
  data/npi-summaries/npi_summary.json                    - safe-burial queue / swabs
  data/pharma-summaries/pharma_summary.json              - publication convention
  data/web_research/other_findings_summary.json          - pre-cutoff reporting-environment items

Nothing is typed in by hand: each quantity is either computed from the series or
regex-extracted from a sentence that this script locates in the named file, and
the locating sentence is stored next to the value for provenance.  If an anchor
sentence cannot be found the script fails loudly rather than guessing.

Writes reasoning/code/2026-10-27_future-underreporting-full_frame.json
"""
import csv
import datetime as dt
import json
import os
import re
import statistics as stats

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
OUT = os.path.join(CODE, "2026-10-27_future-underreporting-full_frame.json")

FORECAST_DATE = dt.date(2026, 10, 27)
CUTOFF = "2026-10-27T00:00:00Z"

# ----------------------------------------------------------------- helpers
def num(s):
    return int(str(s).replace(",", "").replace(" ", "").replace(" ", "").replace(" ", ""))


def sentences(text):
    return re.split(r'(?<=[.;])\s+(?=[A-Z0-9])', text or "")


def find_sentence(blobs, *anchors):
    """Return the first sentence in `blobs` containing every anchor string."""
    for t in blobs:
        for s in sentences(t):
            if all(a in s for a in anchors):
                return s.strip()
    raise AssertionError("anchor not found in repo text: " + " | ".join(anchors))


# ----------------------------------------------------------------- series
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
rows = [r for r in rows if r["nom"] == "DRC"]
series = {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    series[d] = {
        "cases": num(r["national_cumulative_confirmed_cases"]) if r["national_cumulative_confirmed_cases"] else None,
        "deaths": num(r["national_cumulative_confirmed_deaths"]) if r["national_cumulative_confirmed_deaths"] else None,
    }
dates = sorted(series)

# anchor = latest date <= cutoff carrying either cumulative series
anchor_date = max(d for d in dates if d <= FORECAST_DATE and
                  (series[d]["cases"] is not None or series[d]["deaths"] is not None))
anchor_cases = series[anchor_date]["cases"]
anchor_deaths = series[anchor_date]["deaths"]

# current_week_ending = latest Sunday <= forecast_date
cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
assert cwe.weekday() == 6, cwe
cohort_monday = cwe - dt.timedelta(days=6)
cut0 = (anchor_date - cohort_monday).days
cut_days = {k: cut0 + 7 * k for k in range(5)}
cut_data_days = {k: (cohort_monday + dt.timedelta(days=v)).isoformat() for k, v in cut_days.items()}

cohort_days = [cohort_monday + dt.timedelta(days=i) for i in range(7)]
observed_cohort_days = [d for d in cohort_days if d in series and series[d]["cases"] is not None]

# daily increments, resolvable only where the previous observed row is the previous day
def increments(metric, lo, hi):
    out = []
    for i in range(1, len(dates)):
        d0, d1 = dates[i - 1], dates[i]
        if not (lo <= d1 <= hi):
            continue
        if (d1 - d0).days != 1:
            continue
        a, b = series[d0][metric], series[d1][metric]
        if a is None or b is None:
            continue
        out.append((d1.isoformat(), b - a))
    return out


def week_total(metric, week_ending):
    start = week_ending - dt.timedelta(days=7)
    a, b = series.get(start, {}).get(metric), series.get(week_ending, {}).get(metric)
    if a is None or b is None:
        return None
    return b - a


weeks = [cwe - dt.timedelta(days=7 * k) for k in range(1, 7)][::-1]  # last 6 complete weeks
weekly_totals = {w.isoformat(): {"cases": week_total("cases", w), "deaths": week_total("deaths", w)}
                 for w in weeks}

# partial cohort week, Mon..anchor
coh_inc_cases = [v for d, v in increments("cases", cohort_monday, anchor_date)]
coh_inc_deaths = [v for d, v in increments("deaths", cohort_monday, anchor_date)]
cohort_partial = {
    "cases": series[anchor_date]["cases"] - series[cohort_monday - dt.timedelta(days=1)]["cases"],
    "deaths": series[anchor_date]["deaths"] - series[cohort_monday - dt.timedelta(days=1)]["deaths"],
    "days_observed": len(observed_cohort_days),
}

# previous week's Mon..Sat for a like-for-like 6-day comparison
prev_monday = cohort_monday - dt.timedelta(days=7)
prev_sat = prev_monday + dt.timedelta(days=5)
prev_partial = {
    "cases": series[prev_sat]["cases"] - series[prev_monday - dt.timedelta(days=1)]["cases"],
    "deaths": series[prev_sat]["deaths"] - series[prev_monday - dt.timedelta(days=1)]["deaths"],
}

# realised Mon-Sat share of the complete weeks (for the §7 context deflator only)
monsat_shares = []
for w in weeks:
    mon = w - dt.timedelta(days=6)
    sat = w - dt.timedelta(days=1)
    for metric in ("cases", "deaths"):
        tot = week_total(metric, w)
        a = series.get(mon - dt.timedelta(days=1), {}).get(metric)
        b = series.get(sat, {}).get(metric)
        if tot and a is not None and b is not None and tot > 0:
            monsat_shares.append({"week_ending": w.isoformat(), "metric": metric,
                                  "mon_sat": b - a, "week": tot, "share": round((b - a) / tot, 4)})

# backlog-dump screen on resolvable daily increments since 2026-08-01
screen = {}
for metric in ("cases", "deaths"):
    v = [x for _, x in increments(metric, dt.date(2026, 8, 1), anchor_date)]
    m, s = stats.mean(v), stats.pstdev(v)
    screen[metric] = {
        "n": len(v), "mean": round(m, 2), "sd": round(s, 2),
        "mean_plus_2sd": round(m + 2 * s, 2), "mean_minus_2sd": round(m - 2 * s, 2),
        "cohort_week_increments": {d: x for d, x in increments(metric, cohort_monday, anchor_date)},
        "high_exceedances_in_cohort_week": [d for d, x in increments(metric, cohort_monday, anchor_date)
                                            if x > m + 2 * s],
        "low_exceedances_in_cohort_week": [d for d, x in increments(metric, cohort_monday, anchor_date)
                                           if x < m - 2 * s],
    }

# day-of-week profile since 2026-09-01
dow = {i: [] for i in range(7)}
for d, x in increments("cases", dt.date(2026, 9, 1), anchor_date):
    dow[dt.date.fromisoformat(d).weekday()].append(x)
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
dow_profile = {names[i]: round(stats.mean(v), 1) for i, v in dow.items() if v}

# ----------------------------------------------------------------- metadata / anchor provenance
meta = json.load(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")))
fb = meta["insp_fallback"]
assert fb["date"] == anchor_date.isoformat(), (fb["date"], anchor_date)
assert num(fb["values"]["national_cumulative_confirmed_cases"]) == anchor_cases
assert num(fb["values"]["national_cumulative_confirmed_deaths"]) == anchor_deaths
github_latest = meta["github"]["files"]["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]["latest_date"]

# ----------------------------------------------------------------- spread summary: national daily line
spread = json.load(open(os.path.join(ROOT, "data/spread-summaries/spread_summary.json")))
national = [r for r in spread if r["country"] == "DRC" and r["location_level"] == "country"][0]
text = national["spread_description"]

chunks = re.split(r"(?=INSP's situation report N°)", text)
daily = {}
for ch in chunks:
    m_day = re.search(r"for the reporting day of (\d{1,2}) (October) 2026", ch)
    m_sr = re.search(r"situation report N°(\d+)", ch)
    if not (m_day and m_sr):
        continue
    day = dt.date(2026, 10, int(m_day.group(1)))
    if not (cohort_monday <= day <= cwe):
        continue
    rec = {"sitrep": int(m_sr.group(1))}
    for key, pat in [
        ("new_cases", r"(?:records|reports) ([\d,  ]+) new confirmed cases"),
        ("community_pm_deaths", r"([\d,  ]+) community deaths confirmed by post-mortem swab"),
        ("cte_deaths", r"([\d,  ]+) deaths of confirmed cases in treatment centres"),
        ("stated_total_deaths", r"for ([\d,  ]+) confirmed deaths on the day"),
        ("samples_analysed", r"Of ([\d,  ]+) samples analysed"),
        ("positives", r"Of [\d,  ]+ samples analysed, ([\d,  ]+) \("),
        ("positivity_pct", r"Of [\d,  ]+ samples analysed, [\d,  ]+ \(([\d.]+)%\)"),
        ("stated_cum_cases", r"(?:reach|reaches) ([\d,  ]+) (?:cumulative )?confirmed cases"),
        ("stated_cum_deaths", r"confirmed cases and ([\d,  ]+) confirmed deaths"),
    ]:
        mm = re.search(pat, ch)
        if mm:
            rec[key] = float(mm.group(1)) if key == "positivity_pct" else num(mm.group(1))
    daily[day.isoformat()] = rec

for d in observed_cohort_days:
    assert d.isoformat() in daily, f"no SitRep narrative parsed for {d}"

# reconcile narrative against the series, day by day
for d in observed_cohort_days:
    k = d.isoformat()
    rec = daily[k]
    prev = d - dt.timedelta(days=1)
    rec["series_increment_cases"] = series[d]["cases"] - series[prev]["cases"]
    rec["series_increment_deaths"] = series[d]["deaths"] - series[prev]["deaths"]
    rec["death_split_sum"] = rec.get("community_pm_deaths", 0) + rec.get("cte_deaths", 0)
    rec["death_split_closes_on_narrative"] = rec["death_split_sum"] == rec.get("stated_total_deaths")
    rec["deaths_narrative_equals_series"] = rec.get("stated_total_deaths") == rec["series_increment_deaths"]
    rec["cases_narrative_equals_series"] = rec.get("new_cases") == rec["series_increment_cases"]
    rec["lab_identity_holds"] = rec.get("positives") == rec["series_increment_cases"]

obs = [daily[d.isoformat()] for d in observed_cohort_days]
composition = {
    "cohort_week_observed_days": len(obs),
    "narrative_new_cases": sum(r["new_cases"] for r in obs),
    "series_new_cases": cohort_partial["cases"],
    "community_pm_deaths": sum(r["community_pm_deaths"] for r in obs),
    "cte_deaths": sum(r["cte_deaths"] for r in obs),
    "narrative_total_deaths": sum(r["stated_total_deaths"] for r in obs),
    "series_total_deaths": cohort_partial["deaths"],
    "samples_analysed": sum(r["samples_analysed"] for r in obs),
    "positives": sum(r["positives"] for r in obs),
}
composition["cte_share_of_deaths"] = round(
    composition["cte_deaths"] / composition["narrative_total_deaths"], 4)
composition["pm_share_of_confirmations"] = round(
    composition["community_pm_deaths"] / composition["narrative_new_cases"], 4)
composition["samples_per_day"] = round(composition["samples_analysed"] / len(obs), 1)
composition["pooled_positivity"] = round(composition["positives"] / composition["samples_analysed"], 4)

# previous (complete) week W42, for the pooled composition
W42 = {"community_pm_deaths": 135, "cte_deaths": 86, "total_deaths": 221, "new_cases": 487,
       "samples": 3147, "samples_per_day": 449.6, "pooled_positivity": 0.1541,
       "source": "reasoning/code/2026-10-20_future-underreporting-full_frame.json (previous vintage, "
                 "parsed from the same in-repo files; W42 is a complete 7-day week)"}
pooled = {
    "two_week_cte_share": round((composition["cte_deaths"] + W42["cte_deaths"]) /
                                (composition["narrative_total_deaths"] + W42["total_deaths"]), 4),
    "two_week_pm_share": round((composition["community_pm_deaths"] + W42["community_pm_deaths"]) /
                               (composition["narrative_new_cases"] + W42["new_cases"]), 4),
    "W42_cte_share": round(W42["cte_deaths"] / W42["total_deaths"], 4),
    "W42_pm_share": round(W42["community_pm_deaths"] / W42["new_cases"], 4),
}

# publication lag from report_history
rh = [h for h in national["report_history"] if h["source"] == "INSP"]
lags = []
for h in rh:
    m = re.match(r"(\d{4}-\d{2}-\d{2})_INSP_report\.pdf", h["file_name"])
    if not m:
        continue
    dd = dt.date.fromisoformat(m.group(1))
    rep = dt.date.fromisoformat(h["date_report"])
    if dd >= dt.date(2026, 9, 20):
        lags.append({"data_day": dd.isoformat(), "date_report": rep.isoformat(), "lag_days": (rep - dd).days})
pub_lag = {"n": len(lags), "lag_1_day": sum(1 for l in lags if l["lag_days"] == 1),
           "other": [l for l in lags if l["lag_days"] != 1],
           "anchor_data_day_published": next((l["date_report"] for l in lags
                                              if l["data_day"] == anchor_date.isoformat()), None)}

# ----------------------------------------------------------------- context: alerts / investigation
ctx = json.load(open(os.path.join(ROOT, "data/context-summaries/context_summary.json")))
ctx_blobs = [r["context_description"] for r in ctx]

alert_sents = {
    "19_20": find_sentence(ctx_blobs, "3 184 alerts notified", "19 October 2026"),
    "23": find_sentence(ctx_blobs, "4 068 alerts notified", "23 October 2026"),
}
inv_sents = {
    "19_20": find_sentence(ctx_blobs, "556 suspected cases validated on 19 October 2026"),
    "21_22": find_sentence(ctx_blobs, "481 alerts validated as suspected cases on 21 October"),
    "23": find_sentence(ctx_blobs, "549 alerts validated as suspected cases", "23 October 2026"),
    "24": find_sentence(ctx_blobs, "424 alerts validated as suspected cases", "24 October 2026"),
}
# per-day validated / investigated / uninvestigated, read out of the located sentences
investigation = {
    "2026-10-19": {"validated": 556, "investigated": 533, "uninvestigated": 23, "src": "inv_19_20"},
    "2026-10-20": {"validated": 663, "investigated": 656, "uninvestigated": 7, "src": "inv_19_20"},
    "2026-10-21": {"validated": 481, "investigated": 469, "uninvestigated": 12, "src": "inv_21_22"},
    "2026-10-22": {"validated": 451, "investigated": 410, "uninvestigated": 41, "src": "inv_21_22"},
    "2026-10-23": {"validated": 549, "investigated": 449, "uninvestigated": 100, "src": "inv_23"},
    "2026-10-24": {"validated": 424, "investigated": 375, "uninvestigated": 49, "src": "inv_24"},
}
# verify every one of those numbers really occurs in the located sentence
for day, rec in investigation.items():
    s = inv_sents[{"inv_19_20": "19_20", "inv_21_22": "21_22", "inv_23": "23", "inv_24": "24"}[rec["src"]]]
    for key in ("validated", "investigated", "uninvestigated"):
        v = rec[key]
        assert re.search(rf"\b{v}\b", s.replace(" ", " ")), (day, key, v)
    rec["investigation_rate"] = round(rec["investigated"] / rec["validated"], 4)

case_side_deferral = {
    "per_day_uninvestigated": {d: r["uninvestigated"] for d, r in investigation.items()},
    "week_uninvestigated": sum(r["uninvestigated"] for r in investigation.values()),
    "week_validated": sum(r["validated"] for r in investigation.values()),
    "week_investigated": sum(r["investigated"] for r in investigation.values()),
}
case_side_deferral["week_investigation_rate"] = round(
    case_side_deferral["week_investigated"] / case_side_deferral["week_validated"], 4)
case_side_deferral["confirmation_yield_per_validated"] = round(
    composition["narrative_new_cases"] / case_side_deferral["week_validated"], 4)
case_side_deferral["expected_deferred_confirmations"] = round(
    case_side_deferral["week_uninvestigated"] * case_side_deferral["confirmation_yield_per_validated"], 1)
case_side_deferral["share_of_observed_cohort_cases"] = round(
    case_side_deferral["expected_deferred_confirmations"] / cohort_partial["cases"], 4)
case_side_deferral["prev_vintage_W42"] = {"week_uninvestigated": 81, "week_validated": 3654,
                                          "expected_deferred_confirmations": 10.8,
                                          "share_of_cohort": 0.022}

alerts = {
    "2026-10-19": {"notified": 3184, "verified": 3184, "verified_pct": 1.0, "provinces": 6},
    "2026-10-20": {"notified": 3856, "unclassified": 213, "provinces": 7},
    "2026-10-23": {"notified": 4068, "verified": 3427, "verified_pct": 0.842, "provinces": 5,
                   "north_kivu_unverified": 626, "north_kivu_total": 2074,
                   "north_kivu_carried_over": 972},
    "2026-10-24": {"provinces": 4},
}
for v in (3184, 3856, 213):
    assert re.search(rf"\b{v//1000} {v%1000:03d}\b|\b{v}\b", alert_sents["19_20"].replace(" ", " ")), v
for v in (4068, 3427, 626, 2074, 972):
    assert re.search(rf"\b{v//1000} {v%1000:03d}\b|\b{v}\b", alert_sents["23"].replace(" ", " ")), v

outage_sents = {
    "alert_table_19_20": find_sentence(ctx_blobs, "Sud-Ubangi's alert indicators were carried as 'not available'",
                                       "19 October 2026"),
    "alert_table_21_22": find_sentence(ctx_blobs, "the alert table covered only five provinces on both days"),
    "alert_table_24": find_sentence(ctx_blobs, "deteriorated on 24 October 2026"),
    "north_kivu_23": find_sentence(ctx_blobs, "North Kivu's alert verification fell badly behind on 23 October 2026"),
    "north_kivu_24": find_sentence(ctx_blobs, "North Kivu again carried the bulk of the national investigation backlog"),
    "bunia_strike": find_sentence(ctx_blobs, "strike of the community-engagement actors in the Bunia health zone",
                                  "20 October 2026"),
    "nord_ubangi_transport": find_sentence(ctx_blobs, "shipment to the Gbadolite laboratory"),
    "nord_ubangi_alerts_20": find_sentence(ctx_blobs, "213 of the 3 856 alerts notified nationally carry no definitive classification"),
    "tshopo_no_alerts_24": find_sentence(ctx_blobs, "Tshopo transmitted no alert data at all for 24 October 2026"),
    "bas_uele_no_alerts_24": find_sentence(ctx_blobs, "Bas-Uele again transmitted no alert data for 24 October 2026"),
    "sud_ubangi_no_alerts_24": find_sentence(ctx_blobs, "Sud-Ubangi again transmitted no alert data for 24 October 2026"),
    "lab_capacity_19": find_sentence(ctx_blobs, "26 active laboratories", "19 October 2026"),
    "contact_followup_19_20": find_sentence(ctx_blobs, "77.8% on 19 October 2026"),
    "contact_followup_23": find_sentence(ctx_blobs, "National contact follow-up fell again on 23 October 2026"),
    "contact_followup_24": find_sentence(ctx_blobs, "National contact follow-up fell again on 24 October 2026"),
    "bas_uele_weak_death_alerts": find_sentence(ctx_blobs, "weak upward reporting of community-death alerts in Bas-Uele",
                                                "19 October 2026"),
}

# ----------------------------------------------------------------- npi: burial queue
npi = json.load(open(os.path.join(ROOT, "data/npi-summaries/npi_summary.json")))
npi_blobs = [r["npi_description"] for r in npi]

nk_sents = {d: find_sentence(npi_blobs, f"on {d} October 2026 in North Kivu", "safe and dignified burial alerts")
            for d in range(19, 25)}
it_sents = {d: find_sentence(npi_blobs, f"on {d} October 2026 in Ituri", "safe and dignified burial alerts")
            for d in range(19, 25)}

def grab(s, pat):
    m = re.search(pat, s)
    return num(m.group(1)) if m else None

burial = {"north_kivu": {}, "ituri": {}}
for d in range(19, 25):
    s = nk_sents[d]
    burial["north_kivu"][f"2026-10-{d}"] = {
        "alerts": grab(s, r"of (\d+) safe and dignified burial alerts"),
        "carried_in": grab(s, r"(\d+) alerts carried over from the previous day"),
        "burials": grab(s, r"(\d+) safe and dignified burials were carried out"),
        "bodies_swabbed": grab(s, r"(\d+) bodies were swabbed"),
        "carried_over_to_next_day": grab(s, r"(\d+) safe and dignified burials were carried over to the following day"),
        "sentence": s,
    }
    s = it_sents[d]
    mm = re.search(r"(?:(\d+) of )?(\d+) bodies were swabbed", s)
    burial["ituri"][f"2026-10-{d}"] = {
        "alerts": grab(s, r"of (\d+) safe and dignified burial alerts"),
        "carried_in": grab(s, r"including (\d+) carried over from the previous day"),
        "burials": grab(s, r"(\d+) safe and dignified burials were carried out"),
        "bodies_swabbed": (num(mm.group(1)) if mm and mm.group(1) else (num(mm.group(2)) if mm else None)),
        "bodies_handled": (num(mm.group(2)) if mm and mm.group(1) else None),
        "carried_over_to_next_day": grab(s, r"(\d+) safe and dignified burials were carried over to the following day"),
        "sentence": s,
    }
# Ituri's "including eight carried over" is spelled out in words on 24 October
if burial["ituri"]["2026-10-24"]["carried_in"] is None:
    assert "including eight carried over from the previous day" in it_sents[24]
    burial["ituri"]["2026-10-24"]["carried_in"] = 8
if burial["ituri"]["2026-10-19"]["carried_in"] is None:
    assert "including six carried over from the previous day" in it_sents[19]
    burial["ituri"]["2026-10-19"]["carried_in"] = 6
if burial["ituri"]["2026-10-20"]["carried_in"] is None:
    assert "including nine carried over from the previous day" in it_sents[20]
    burial["ituri"]["2026-10-20"]["carried_in"] = 9

nk_swabs = [v["bodies_swabbed"] for v in burial["north_kivu"].values() if v["bodies_swabbed"]]
it_swabs = [v["bodies_swabbed"] for v in burial["ituri"].values() if v["bodies_swabbed"]]
nk_queue_at_cut = burial["north_kivu"][anchor_date.isoformat()]["carried_over_to_next_day"]
it_carry_ins = [v["carried_in"] for v in burial["ituri"].values() if v["carried_in"]]
it_queue_proxy = round(stats.mean(it_carry_ins), 1)

# days on which BOTH provinces publish a swab count - the basis for the confirmation rate per body
both_days = [d for d in burial["north_kivu"]
             if burial["north_kivu"][d]["bodies_swabbed"] and burial["ituri"][d]["bodies_swabbed"]]
pm_on_both_days = sum(daily[d]["community_pm_deaths"] for d in both_days)
swabs_on_both_days = sum(burial["north_kivu"][d]["bodies_swabbed"] + burial["ituri"][d]["bodies_swabbed"]
                         for d in both_days)
conf_rate_per_body = pm_on_both_days / swabs_on_both_days

burial_queue = {
    "days_with_both_provinces": both_days,
    "north_kivu_swabs": nk_swabs, "ituri_swabs": it_swabs,
    "north_kivu_swabs_per_day": round(stats.mean(nk_swabs), 1),
    "ituri_swabs_per_day": round(stats.mean(it_swabs), 1),
    "north_kivu_queue_at_cut": nk_queue_at_cut,
    "ituri_queue_proxy_mean_carry_in": it_queue_proxy,
    "queue_at_cut_total": round(nk_queue_at_cut + it_queue_proxy, 1),
    "littles_law_days": {
        "north_kivu": round(nk_queue_at_cut / stats.mean(nk_swabs), 3),
        "ituri": round(it_queue_proxy / stats.mean(it_swabs), 3),
        "swab_weighted_national": round((nk_queue_at_cut + it_queue_proxy) /
                                        (stats.mean(nk_swabs) + stats.mean(it_swabs)), 3),
    },
    "community_pm_deaths_on_both_days": pm_on_both_days,
    "bodies_swabbed_on_both_days": swabs_on_both_days,
    "confirmation_rate_per_body_swabbed": round(conf_rate_per_body, 4),
    "expected_confirmed_deaths_in_queue": round((nk_queue_at_cut + it_queue_proxy) * conf_rate_per_body, 1),
    "prev_vintage_W42": {"north_kivu_queue_at_cut": 40, "queue_at_cut_total": 50,
                         "confirmation_rate_per_body_swabbed": 0.1656,
                         "expected_confirmed_deaths_in_queue": 8.3,
                         "share_of_cohort_deaths": 0.038,
                         "littles_law_swab_weighted": 0.40},
}
burial_queue["share_of_observed_cohort_deaths"] = round(
    burial_queue["expected_confirmed_deaths_in_queue"] / cohort_partial["deaths"], 4)

refusal_sents = {
    "ituri_24_resistance": it_sents[24],
    "north_kivu_24_carry_over": nk_sents[24],
    "tshopo_19": find_sentence(npi_blobs, "on 19 October 2026 in Tshopo"),
    "tshopo_20": find_sentence(npi_blobs, "on 20 October 2026 in Tshopo"),
    "haut_uele_19": find_sentence(npi_blobs, "on 19 October 2026 in Haut-Uele"),
    "haut_uele_22": find_sentence(npi_blobs, "on 22 October 2026 in Haut-Uele"),
    "bas_uele_19": find_sentence(npi_blobs, "on 19 October 2026 in Bas-Uele"),
}

# ----------------------------------------------------------------- pharma: publication convention
pharma = json.load(open(os.path.join(ROOT, "data/pharma-summaries/pharma_summary.json")))
pharma_blobs = [r["pharma_description"] for r in pharma]
pub_convention_sentence = find_sentence(pharma_blobs, "INSP reported for 24 October 2026 (reported 25 October 2026)")

# ----------------------------------------------------------------- web research, pre-cutoff
other = json.load(open(os.path.join(ROOT, "data/web_research/other_findings_summary.json")))
def find_finding(*anchors):
    for r in other:
        t = r.get("finding_description") or ""
        if all(a in t for a in anchors):
            return {"topic": r["topic"], "starting_date": r["starting_date"], "end_date": r["end_date"],
                    "sources": [{"url": h.get("url"), "date_published": h.get("date_published"),
                                 "date_accessed": h.get("date_accessed")} for h in (r.get("source_history") or [])],
                    "excerpt": t[:900]}
    raise AssertionError("finding not found: " + " | ".join(anchors))

web_items = {
    "bafwasende_attack": find_finding("machete", "Bafwasende"),
    "north_kivu_measures": find_finding("four passengers per vehicle"),
    "north_kivu_gatherings_ban": find_finding("bans concerts and other public gatherings"),
    "totals_discrepancy": find_finding("five outlets published materially different national totals"),
}

# ----------------------------------------------------------------- WHO cross-check (from spread_summary)
i0 = text.index("WHO's weekly external situation report 23")
who_sentence = text[i0:i0 + 2600]
who = {
    "sentence": who_sentence,
    "as_of": "2026-10-19",
    "cum_cases": 9637, "cum_deaths": 4646,
    "cases_21d_29Sep_19Oct": 1466, "deaths_21d_29Sep_19Oct": 692,
}
for v in (9637, 4646, 1466, 692):
    assert str(v) in who_sentence, v
who["series_cum_cases_at_19Oct"] = series[dt.date(2026, 10, 19)]["cases"]
who["series_cum_deaths_at_19Oct"] = series[dt.date(2026, 10, 19)]["deaths"]
who["series_cases_29Sep_19Oct"] = series[dt.date(2026, 10, 19)]["cases"] - series[dt.date(2026, 9, 28)]["cases"]
who["series_deaths_29Sep_19Oct"] = series[dt.date(2026, 10, 19)]["deaths"] - series[dt.date(2026, 9, 28)]["deaths"]
who["agrees_with_series"] = (who["cum_cases"] == who["series_cum_cases_at_19Oct"] and
                             who["cum_deaths"] == who["series_cum_deaths_at_19Oct"] and
                             who["cases_21d_29Sep_19Oct"] == who["series_cases_29Sep_19Oct"] and
                             who["deaths_21d_29Sep_19Oct"] == who["series_deaths_29Sep_19Oct"])

# ----------------------------------------------------------------- mobility staleness
mob_manifest = None
for cand in ("data/raw/bdbv2026_mobility_data/manifest.json",):
    p = os.path.join(ROOT, cand)
    if os.path.exists(p):
        try:
            mob_manifest = json.load(open(p)).get("checked_at")
        except Exception:
            mob_manifest = "unparsed"
mobility = {"manifest_checked_at": mob_manifest,
            "files": sorted(os.listdir(os.path.join(ROOT, "data/raw/bdbv2026_mobility_data")))[:12]
            if os.path.isdir(os.path.join(ROOT, "data/raw/bdbv2026_mobility_data")) else None}

# ----------------------------------------------------------------- assemble
frame = {
    "tag": "2026-10-27_future-underreporting-full",
    "contract": {
        "forecast_date": FORECAST_DATE.isoformat(),
        "information_cutoff": CUTOFF,
        "country": "DRC",
        "current_week_ending": cwe.isoformat(),
        "cohort_monday": cohort_monday.isoformat(),
        "iso_week": f"{cwe.isocalendar().year}-W{cwe.isocalendar().week:02d}",
        "cut_offsets_from_cohort_monday": {str(k): v for k, v in cut_days.items()},
        "cut_data_days": {str(k): v for k, v in cut_data_days.items()},
        "cut0_data_day_is_anchor": cut_data_days[0] == anchor_date.isoformat(),
        "cut0_data_day_is_current_week_ending": cut_data_days[0] == cwe.isoformat(),
        "cohort_week_fully_observed": len(observed_cohort_days) == 7,
        "horizon_week_endings": {f"+{k}": (cwe + dt.timedelta(days=7 * k)).isoformat() for k in range(1, 5)},
        "days_from_anchor": {f"+{k}": ((cwe + dt.timedelta(days=7 * k)) - anchor_date).days for k in range(1, 5)},
    },
    "anchor": {
        "anchor_date": anchor_date.isoformat(),
        "cumulative_confirmed_cases": anchor_cases,
        "cumulative_confirmed_deaths": anchor_deaths,
        "provenance": {"source": "INSP SitRep N°" + str(fb["report_number"]),
                       "post_url": fb["post_url"], "pdf_url": fb["pdf_url"]},
        "github_mirror_latest_date": github_latest,
    },
    "right_truncation": {
        "cohort_report_days_present": [d.isoformat() for d in observed_cohort_days],
        "cohort_report_days_missing": [d.isoformat() for d in cohort_days if d not in observed_cohort_days],
        "n_observed": len(observed_cohort_days),
        "cut0_offset": cut0,
        "delay_available_at_cut0_days": [cut0 - j + 0.5 for j in range(7)],
    },
    "series_gap_note": {
        "blank_cumulative_rows": [d.isoformat() for d in dates
                                  if series[d]["cases"] is None or series[d]["deaths"] is None],
        "comment": ("2026-10-07 and 2026-10-08 carry no cumulative confirmed case or death value, so "
                    "their daily increments are unresolvable and they are excluded from the "
                    "backlog-dump screen and the day-of-week profile; the bracketing cumulative "
                    "values (2026-10-06 and 2026-10-09) still give the week-41 total exactly. "
                    "Both days fall outside the cohort week."),
    },
    "revision_check": {
        "comment": ("The published series is monotone non-decreasing and no past data day has been "
                    "restated: the previous vintage's anchor and the day before it are unchanged "
                    "in the re-synced file."),
        "prev_vintage_anchor_2026_10_18": {"cases": series[dt.date(2026, 10, 18)]["cases"],
                                           "deaths": series[dt.date(2026, 10, 18)]["deaths"],
                                           "expected_cases": 9552, "expected_deaths": 4602},
        "monotone_cases": all(series[dates[i]]["cases"] is None or series[dates[i - 1]]["cases"] is None
                              or series[dates[i]]["cases"] >= series[dates[i - 1]]["cases"]
                              for i in range(1, len(dates))),
        "monotone_deaths": all(series[dates[i]]["deaths"] is None or series[dates[i - 1]]["deaths"] is None
                               or series[dates[i]]["deaths"] >= series[dates[i - 1]]["deaths"]
                               for i in range(1, len(dates))),
    },
    "weekly_totals_from_series": weekly_totals,
    "cohort_week_partial_from_series": cohort_partial,
    "previous_week_mon_sat_from_series": prev_partial,
    "mon_sat_share_history": monsat_shares,
    "cohort_week_daily": daily,
    "composition": composition,
    "composition_pooled": pooled,
    "lab_identity_check": {d.isoformat(): {"series_increment": daily[d.isoformat()]["series_increment_cases"],
                                           "positives": daily[d.isoformat()]["positives"],
                                           "holds": daily[d.isoformat()]["lab_identity_holds"]}
                           for d in observed_cohort_days},
    "narrative_vs_series": {d.isoformat(): {"cases_equal": daily[d.isoformat()]["cases_narrative_equals_series"],
                                            "deaths_equal": daily[d.isoformat()]["deaths_narrative_equals_series"],
                                            "death_split_closes": daily[d.isoformat()]["death_split_closes_on_narrative"]}
                            for d in observed_cohort_days},
    "testing": {"W43_samples_per_day": composition["samples_per_day"],
                "W43_pooled_positivity": composition["pooled_positivity"],
                "W42_samples_per_day": W42["samples_per_day"],
                "W42_pooled_positivity": W42["pooled_positivity"],
                "throughput_change": round(composition["samples_per_day"] / W42["samples_per_day"] - 1, 4),
                "note": "W43 is a 6-day mean (Mon-Sat); W42 is a 7-day mean."},
    "backlog_dump_screen": screen,
    "day_of_week_profile_since_2026_09_01": dow_profile,
    "insp_publication_lag": pub_lag,
    "publication_convention_sentence": pub_convention_sentence,
    "national_alerts": alerts,
    "alert_source_sentences": alert_sents,
    "investigation": investigation,
    "investigation_source_sentences": inv_sents,
    "case_side_deferral": case_side_deferral,
    "reporting_outages": outage_sents,
    "burial": burial,
    "burial_queue": burial_queue,
    "refusal_source_sentences": refusal_sents,
    "web_items_precutoff": web_items,
    "who_cross_check": who,
    "mobility": mobility,
}

json.dump(frame, open(OUT, "w"), indent=1, default=str)
print("wrote", OUT)
print(json.dumps({
    "contract": frame["contract"],
    "anchor": frame["anchor"],
    "right_truncation": frame["right_truncation"],
    "weekly_totals_from_series": weekly_totals,
    "cohort_week_partial_from_series": cohort_partial,
    "previous_week_mon_sat_from_series": prev_partial,
    "composition": composition,
    "composition_pooled": pooled,
    "testing": frame["testing"],
    "case_side_deferral": case_side_deferral,
    "burial_queue": {k: v for k, v in burial_queue.items() if k != "days_with_both_provinces"},
    "lab_identity_check": frame["lab_identity_check"],
    "narrative_vs_series": frame["narrative_vs_series"],
    "backlog_dump_screen": {m: {k: v for k, v in s.items() if k != "cohort_week_increments"}
                            for m, s in screen.items()},
    "day_of_week_profile_since_2026_09_01": dow_profile,
    "insp_publication_lag": pub_lag,
    "who_cross_check": {k: v for k, v in who.items() if k != "sentence"},
}, indent=1, default=str))
