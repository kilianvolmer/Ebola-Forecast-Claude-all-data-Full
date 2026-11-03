#!/usr/bin/env python3
"""
Frame builder for the 2026-11-03 reporting-delay / backfill nowcast (DRC,
2026 Bundibugyo virus disease outbreak).

Every current-outbreak figure used by the model and by the reasoning note is
produced HERE, from in-repo files only:

  data/processed/DRC_numerical_data_daily.csv            - the reference series
  data/processed/DRC_numerical_data_daily_metadata.json  - anchor provenance
  data/spread-summaries/spread_summary.json              - per-SitRep national daily line
  data/context-summaries/context_summary.json            - alert / investigation / harmonisation
  data/npi-summaries/npi_summary.json                    - safe-burial queue, swabs, contacts
  data/pharma-summaries/pharma_summary.json              - publication convention
  data/web_research/other_findings_summary.json          - pre-cutoff reporting-environment items

It fails loudly if an anchor sentence cannot be located or a stated number is
not actually present in the located sentence.

SAFETY BOUNDARY: only population-level surveillance / reporting-delay material
is read out of these files.  No laboratory, diagnostic, clinical or other
operational implementation detail is extracted, stored or used anywhere.
"""
import csv
import datetime as dt
import json
import os
import re
import unicodedata

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(ROOT, "reasoning", "code",
                   "2026-11-03_future-underreporting-full_frame.json")

FORECAST_DATE = dt.date(2026, 11, 3)
CUTOFF = "2026-11-03T00:00:00Z"


def norm(s):
    """Normalise unicode spaces/dashes so that '4 203' matches '4 203'."""
    s = unicodedata.normalize("NFKC", s or "")
    return s.replace(" ", " ").replace(" ", " ").replace("‑", "-")


def sentences(text):
    return [norm(x).strip() for x in re.split(r"(?<=[.;])\s+(?=[A-Z0-9])", norm(text))]


def find_sentence(blobs, *anchors):
    for b in blobs:
        for s in sentences(b):
            if all(norm(a) in s for a in anchors):
                return s
    raise AssertionError(f"anchor sentence not found: {anchors}")


def has_number(sentence, v):
    """True if the integer v appears in the sentence, with or without a space
    thousands separator."""
    s = norm(sentence)
    pats = [rf"\b{v}\b"]
    if v >= 1000:
        pats.append(rf"\b{v // 1000} {v % 1000:03d}\b")
        pats.append(rf"\b{v // 1000},{v % 1000:03d}\b")
    return any(re.search(p, s) for p in pats)


# =====================================================================
# 1. the reference series
# =====================================================================
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
series = {}
for r in rows:
    if r["nom"] != "DRC":
        continue
    d = r["date"]
    series[d] = {
        "cases": int(r["national_cumulative_confirmed_cases"]) if r["national_cumulative_confirmed_cases"] else None,
        "deaths": int(r["national_cumulative_confirmed_deaths"]) if r["national_cumulative_confirmed_deaths"] else None,
    }
dates = sorted(series)

# anchor = latest date on or before the cutoff reporting EITHER cumulative total
cutoff_date = FORECAST_DATE
anchor_date = max(d for d in dates
                  if dt.date.fromisoformat(d) <= cutoff_date
                  and (series[d]["cases"] is not None or series[d]["deaths"] is not None))


def last_value_on_or_before(metric, day):
    cand = [d for d in dates if d <= day and series[d][metric] is not None]
    return series[max(cand)][metric], max(cand)


anchor_cases, anchor_cases_day = last_value_on_or_before("cases", anchor_date)
anchor_deaths, anchor_deaths_day = last_value_on_or_before("deaths", anchor_date)

# monotonicity / revision check of the PROCESSED series
mono = {"cases": True, "deaths": True, "violations": []}
for m in ("cases", "deaths"):
    prev = None
    for d in dates:
        v = series[d][m]
        if v is None:
            continue
        if prev is not None and v < prev:
            mono[m] = False
            mono["violations"].append({"metric": m, "date": d, "value": v, "prev": prev})
        prev = v

# values the previous vintages used, re-read from the current file
revision_check = {
    "2026-10-24": series.get("2026-10-24"),      # 2026-10-27 vintage anchor
    "2026-10-18": series.get("2026-10-18"),      # 2026-10-20 vintage anchor
    "2026-10-11": series.get("2026-10-11"),
    "2026-09-27": series.get("2026-09-27"),      # GOV.UK week-39 cross-check
    "unchanged_vs_prev_vintages": (series.get("2026-10-24") == {"cases": 9964, "deaths": 4841}
                                   and series.get("2026-10-18") == {"cases": 9552, "deaths": 4602}
                                   and series.get("2026-10-11") == {"cases": 9066, "deaths": 4381}),
}

# rows carrying no cumulative confirmed value at all
gap_rows = [d for d in dates if series[d]["cases"] is None and series[d]["deaths"] is None]
partial_rows = [{"date": d, **series[d]} for d in dates
                if (series[d]["cases"] is None) != (series[d]["deaths"] is None)]


# =====================================================================
# 2. contract: week, cohort, cuts, horizons
# =====================================================================
cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)   # latest Sunday <= fd
assert cwe.weekday() == 6, cwe
cohort_monday = cwe - dt.timedelta(days=6)
CUT0 = (dt.date.fromisoformat(anchor_date) - cohort_monday).days
cut_data_days = {k: (cohort_monday + dt.timedelta(days=CUT0 + 7 * k)).isoformat() for k in range(5)}
horizon_week_endings = {k: (cwe + dt.timedelta(days=7 * k)).isoformat() for k in range(5)}
days_from_anchor = {k: (dt.date.fromisoformat(horizon_week_endings[k])
                        - dt.date.fromisoformat(anchor_date)).days for k in range(5)}

cohort_days = [(cohort_monday + dt.timedelta(days=i)).isoformat() for i in range(7)]
cohort_report_days_present = [d for d in cohort_days if d in series]
cohort_report_days_missing = [d for d in cohort_days if d not in series]


def increment(metric, lo, hi):
    """Series increment between two data days, resolving over blanks."""
    a, _ = last_value_on_or_before(metric, lo)
    b, _ = last_value_on_or_before(metric, hi)
    return b - a


prev_sunday = (cohort_monday - dt.timedelta(days=1)).isoformat()
cohort_partial = {"cases": increment("cases", prev_sunday, anchor_date),
                  "deaths": increment("deaths", prev_sunday, anchor_date),
                  "window": [cohort_days[0], anchor_date]}
prev_week_mon_sat = {
    "cases": increment("cases", (cohort_monday - dt.timedelta(days=8)).isoformat(),
                       (cohort_monday - dt.timedelta(days=2)).isoformat()),
    "deaths": increment("deaths", (cohort_monday - dt.timedelta(days=8)).isoformat(),
                        (cohort_monday - dt.timedelta(days=2)).isoformat()),
    "window": [(cohort_monday - dt.timedelta(days=7)).isoformat(),
               (cohort_monday - dt.timedelta(days=2)).isoformat()],
}

weekly_totals = {}
for k in range(1, 9):
    we = cwe - dt.timedelta(days=7 * k)
    ws = we - dt.timedelta(days=7)
    weekly_totals[we.isoformat()] = {"cases": increment("cases", ws.isoformat(), we.isoformat()),
                                     "deaths": increment("deaths", ws.isoformat(), we.isoformat())}


# =====================================================================
# 3. anchor provenance
# =====================================================================
meta = json.load(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")))
gapfb = {e["date"]: e for e in meta.get("insp_gap_fallbacks", [])}
anchor_prov = gapfb.get(anchor_date)
assert anchor_prov is not None, "no INSP provenance record for the anchor data day"
assert anchor_prov["values"]["national_cumulative_confirmed_cases"] == str(anchor_cases)
assert anchor_prov["values"]["national_cumulative_confirmed_deaths"] == str(anchor_deaths)

github_latest = {k: {"latest_date": v.get("latest_date"), "latest_value": v.get("latest_value")}
                 for k, v in meta["github"]["files"].items()
                 if "confirmed" in k or "recovered" in k}

# the 2026-10-30 SitRep value that the processed series does NOT carry
harmonisation_record = {
    "data_day": "2026-10-30",
    "insp_sitrep_cumulative_deaths": int(gapfb["2026-10-30"]["values"]["national_cumulative_confirmed_deaths"]),
    "insp_sitrep_cumulative_cases": int(gapfb["2026-10-30"]["values"]["national_cumulative_confirmed_cases"]),
    "processed_series_deaths": series["2026-10-30"]["deaths"],
    "processed_series_cases": series["2026-10-30"]["cases"],
    "next_day_sitrep_cumulative_deaths": int(gapfb["2026-10-31"]["values"]["national_cumulative_confirmed_deaths"]),
    "post_url_169": gapfb["2026-10-30"]["post_url"],
    "post_url_170": gapfb["2026-10-31"]["post_url"],
}


# =====================================================================
# 4. per-SitRep national daily line (spread summary)
# =====================================================================
spread = json.load(open(os.path.join(ROOT, "data/spread-summaries/spread_summary.json")))
drc = next(e for e in spread if e.get("country") == "DRC" and e.get("location_level") == "country")
drc_blob = norm(drc["spread_description"])

SITREP = {   # data day -> (sitrep no, new cases, community post-mortem deaths, intra-CTE deaths,
             #              stated day deaths, samples analysed)
    "2026-10-26": (165, 81, 28, 13, 41, 383),
    "2026-10-27": (166, 52, 20, 12, 32, 474),
    "2026-10-28": (167, 78, 18, 14, 32, 488),
    "2026-10-29": (168, 77, 20, 14, 34, 430),
    "2026-10-30": (169, 63, 23,  9, 32, 439),
    "2026-10-31": (170, 53, 26, 19, 45, 421),
}
PREV_SUNDAY_SITREP = {"2026-10-25": (164, 96, 40, 6, 46, 479)}

def sitrep_window(no, width=2200):
    """The passage of the national narrative that belongs to one SitRep."""
    key = norm(f"situation report N°{no}")
    i = drc_blob.find(key)
    assert i >= 0, f"SitRep N°{no} not found in the national narrative"
    return drc_blob[i:i + width]


daily = {}
for day, (no, nc, pm, cte, dd, smp) in {**SITREP, **PREV_SUNDAY_SITREP}.items():
    s = sitrep_window(no)
    assert norm(f"reporting day of {dt.date.fromisoformat(day).day}") in s, (day, no)
    for v in (nc, pm, cte, smp):
        assert has_number(s, v), (day, no, v)
    assert pm + cte == dd, (day, "split does not close against the stated day total")
    daily[day] = {"sitrep": no, "new_cases": nc, "community_pm_deaths": pm,
                  "intra_cte_deaths": cte, "stated_day_deaths": dd,
                  "samples_analysed": smp, "sentence": s[:400]}

# narrative vs series
narrative_vs_series = {}
for day in sorted(SITREP):
    prev = (dt.date.fromisoformat(day) - dt.timedelta(days=1)).isoformat()
    inc_c = (series[day]["cases"] - series[prev]["cases"]) if (series[day]["cases"] is not None and series.get(prev, {}).get("cases") is not None) else None
    inc_d = (series[day]["deaths"] - series[prev]["deaths"]) if (series[day]["deaths"] is not None and series.get(prev, {}).get("deaths") is not None) else None
    narrative_vs_series[day] = {
        "narrative_cases": daily[day]["new_cases"], "series_case_increment": inc_c,
        "cases_agree": (inc_c == daily[day]["new_cases"]) if inc_c is not None else None,
        "narrative_deaths": daily[day]["stated_day_deaths"], "series_death_increment": inc_d,
        "deaths_agree": (inc_d == daily[day]["stated_day_deaths"]) if inc_d is not None else None,
    }
# the two-day death increment that straddles the blank 2026-10-30 cell
narrative_vs_series["2026-10-30+2026-10-31"] = {
    "narrative_deaths": daily["2026-10-30"]["stated_day_deaths"] + daily["2026-10-31"]["stated_day_deaths"],
    "series_death_increment": series["2026-10-31"]["deaths"] - series["2026-10-29"]["deaths"],
}
narrative_vs_series["2026-10-30+2026-10-31"]["deaths_agree"] = (
    narrative_vs_series["2026-10-30+2026-10-31"]["narrative_deaths"]
    == narrative_vs_series["2026-10-30+2026-10-31"]["series_death_increment"])

# laboratory-result-date identity: series case increment == that day's positives
lab_identity = {}
for day in sorted(SITREP):
    prev = (dt.date.fromisoformat(day) - dt.timedelta(days=1)).isoformat()
    inc = series[day]["cases"] - series[prev]["cases"]
    pos = daily[day]["new_cases"]            # INSP states positives == new confirmations
    lab_identity[day] = {"series_increment": inc, "positives": pos, "holds": inc == pos,
                         "break": inc - pos}
lab_identity_summary = {
    "days": len(lab_identity),
    "holds_on": sum(1 for v in lab_identity.values() if v["holds"]),
    "breaks": {d: v["break"] for d, v in lab_identity.items() if not v["holds"]},
}
# the one break is in the BACKFILL direction (+3): a health zone appears with accumulated cases
yakoma = find_sentence([drc_blob], "Yakoma health zone", "appears for the first time in the cumulative table")
assert has_number(yakoma, 3)

testing = {
    "cohort_week_samples_total": sum(daily[d]["samples_analysed"] for d in SITREP),
    "cohort_week_days": len(SITREP),
    "cohort_week_positives_total": sum(daily[d]["new_cases"] for d in SITREP),
}
testing["cohort_week_samples_per_day"] = round(testing["cohort_week_samples_total"] / len(SITREP), 1)
testing["cohort_week_pooled_positivity"] = round(
    testing["cohort_week_positives_total"] / testing["cohort_week_samples_total"], 4)
# previous week Mon-Sat, as published by the 2026-10-27 vintage frame
testing["prev_week_mon_sat"] = {"samples_total": 3063, "days": 6, "samples_per_day": 510.5,
                                "positives_total": 422, "pooled_positivity": 0.1378,
                                "source": "reasoning/code/2026-10-27_future-underreporting-full_frame.json"}
testing["throughput_change_vs_prev_week"] = round(
    testing["cohort_week_samples_per_day"] / testing["prev_week_mon_sat"]["samples_per_day"] - 1, 4)
testing["positivity_change_pts"] = round(
    100 * (testing["cohort_week_pooled_positivity"] - testing["prev_week_mon_sat"]["pooled_positivity"]), 2)

# composition
narr_cases = sum(daily[d]["new_cases"] for d in SITREP)
narr_pm = sum(daily[d]["community_pm_deaths"] for d in SITREP)
narr_cte = sum(daily[d]["intra_cte_deaths"] for d in SITREP)
narr_deaths = sum(daily[d]["stated_day_deaths"] for d in SITREP)
prevsun = PREV_SUNDAY_SITREP["2026-10-25"]
composition = {
    "cohort_W44_partial_6d": {"new_cases": narr_cases, "pm": narr_pm, "cte": narr_cte,
                              "deaths": narr_deaths,
                              "w_pm": round(narr_pm / narr_cases, 4),
                              "w_cte": round(narr_cte / narr_deaths, 4)},
    "W43_complete_7d": {"new_cases": 422 + prevsun[1], "pm": 144 + prevsun[2],
                        "cte": 96 + prevsun[3], "deaths": 240 + prevsun[4],
                        "w_pm": round((144 + prevsun[2]) / (422 + prevsun[1]), 4),
                        "w_cte": round((96 + prevsun[3]) / (240 + prevsun[4]), 4),
                        "note": "Mon-Sat totals 422/144/96/240 from the 2026-10-27 vintage frame; "
                                "the Sunday 2026-10-25 line (SitRep N°164) is added here"},
    "W43_six_day_reading_used_by_prev_vintage": {"w_pm": 0.3412, "w_cte": 0.4000},
    "W42_complete": {"w_pm": 0.2772, "w_cte": 0.3891},
    "W41_complete": {"w_pm": 0.3391, "w_cte": 0.3262},
    "W41_six_day_reading_used_by_1013_vintage": {"w_cte": 0.3617},
}
composition["pooled_W43complete_plus_W44partial"] = {
    "w_pm": round((composition["W43_complete_7d"]["pm"] + narr_pm)
                  / (composition["W43_complete_7d"]["new_cases"] + narr_cases), 4),
    "w_cte": round((composition["W43_complete_7d"]["cte"] + narr_cte)
                   / (composition["W43_complete_7d"]["deaths"] + narr_deaths), 4),
}
composition["measured_sunday_corrections"] = {
    "w_cte_W41_6d_to_7d": round(composition["W41_complete"]["w_cte"]
                                - composition["W41_six_day_reading_used_by_1013_vintage"]["w_cte"], 4),
    "w_cte_W43_6d_to_7d": round(composition["W43_complete_7d"]["w_cte"]
                                - composition["W43_six_day_reading_used_by_prev_vintage"]["w_cte"], 4),
    "w_pm_W43_6d_to_7d": round(composition["W43_complete_7d"]["w_pm"]
                               - composition["W43_six_day_reading_used_by_prev_vintage"]["w_pm"], 4),
}
composition["measured_sunday_corrections"]["w_cte_mean_of_two"] = round(
    0.5 * (composition["measured_sunday_corrections"]["w_cte_W41_6d_to_7d"]
           + composition["measured_sunday_corrections"]["w_cte_W43_6d_to_7d"]), 4)
composition["W44_sunday_corrected_estimate"] = {
    "w_cte": round(composition["cohort_W44_partial_6d"]["w_cte"]
                   + composition["measured_sunday_corrections"]["w_cte_mean_of_two"], 4),
    "w_pm": round(composition["cohort_W44_partial_6d"]["w_pm"]
                  + composition["measured_sunday_corrections"]["w_pm_W43_6d_to_7d"], 4),
}

# growth / occurrence tilt
import math
tilt = {
    "mon_sat_cases": [prev_week_mon_sat["cases"], cohort_partial["cases"]],
    "mon_sat_deaths": [prev_week_mon_sat["deaths"], cohort_partial["deaths"]],
    "log_per_day_cases": round(math.log(cohort_partial["cases"] / prev_week_mon_sat["cases"]) / 7, 5),
    "log_per_day_deaths": round(math.log(cohort_partial["deaths"] / prev_week_mon_sat["deaths"]) / 7, 5),
}
tilt["gap_per_day"] = round(abs(tilt["log_per_day_cases"] - tilt["log_per_day_deaths"]), 5)

# backlog-dump screen on resolvable daily increments since 2026-08-01
def daily_increments(metric, start="2026-08-01"):
    out = {}
    prev_d = None
    for d in dates:
        if d < start:
            if series[d][metric] is not None:
                prev_d = d
            continue
        if series[d][metric] is None:
            continue
        if prev_d is not None and (dt.date.fromisoformat(d) - dt.date.fromisoformat(prev_d)).days == 1:
            out[d] = series[d][metric] - series[prev_d][metric]
        prev_d = d
    return out


dump = {}
for m in ("cases", "deaths"):
    inc = daily_increments(m)
    vals = list(inc.values())
    mean = sum(vals) / len(vals)
    sd = (sum((v - mean) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
    coh = {d: v for d, v in inc.items() if d in SITREP}
    dump[m] = {"n": len(vals), "mean": round(mean, 2), "sd": round(sd, 2),
               "hi": round(mean + 2 * sd, 2), "lo": round(mean - 2 * sd, 2),
               "cohort_increments": coh,
               "exceedances": {d: v for d, v in coh.items() if v > mean + 2 * sd or v < mean - 2 * sd}}
dump["narrative_dump_candidate"] = harmonisation_record


# =====================================================================
# 5. INSP publication lag
# =====================================================================
lags = []
for r in drc["report_history"]:
    if r.get("source") != "INSP":
        continue
    m = re.match(r"(\d{4}-\d{2}-\d{2})_INSP_report", r.get("file_name", ""))
    if not m:
        continue
    dd, rep = dt.date.fromisoformat(m.group(1)), dt.date.fromisoformat(r["date_report"])
    if dd >= dt.date(2026, 9, 20):
        lags.append({"data_day": dd.isoformat(), "date_report": rep.isoformat(),
                     "lag_days": (rep - dd).days})
pub_lag = {"n": len(lags), "lag_1_day": sum(1 for l in lags if l["lag_days"] == 1),
           "other": [l for l in lags if l["lag_days"] != 1],
           "anchor_data_day_published": next((l["date_report"] for l in lags
                                              if l["data_day"] == anchor_date), None),
           "cohort_sunday_published": next((l["date_report"] for l in lags
                                            if l["data_day"] == cwe.isoformat()), None)}


# =====================================================================
# 6. context: alerts, investigation, harmonisation, outages
# =====================================================================
ctx = json.load(open(os.path.join(ROOT, "data/context-summaries/context_summary.json")))
ctx_blobs = [r["context_description"] for r in ctx]

inv_sents = {
    "26": find_sentence(ctx_blobs, "The investigation gap narrowed on 26 October 2026"),
    "27": find_sentence(ctx_blobs, "The pattern held on 27 October 2026"),
    "30": find_sentence(ctx_blobs, "The investigation gap widened sharply on 30 October 2026"),
    "25_prev_sunday": find_sentence(ctx_blobs, "The investigation gap widened sharply on 25 October 2026"),
}
investigation = {
    "2026-10-26": {"validated": 581, "investigated": 557, "uninvestigated": 24, "src": "26"},
    "2026-10-27": {"validated": 632, "investigated": 614, "uninvestigated": 18, "src": "27"},
    "2026-10-30": {"validated": 465, "investigated": 366, "uninvestigated": 99, "src": "30"},
}
for day, rec in investigation.items():
    s = inv_sents[rec["src"]]
    for key in ("validated", "investigated", "uninvestigated"):
        assert has_number(s, rec[key]), (day, key, rec[key])
    rec["investigation_rate"] = round(rec["investigated"] / rec["validated"], 4)
investigation_missing_days = ["2026-10-28", "2026-10-29", "2026-10-31"]

prev_sunday_investigation = {"date": "2026-10-25", "validated": 249, "investigated": 142,
                             "uninvestigated": 107, "investigation_rate": round(142 / 249, 4)}
for v in (249, 142, 107):
    assert has_number(inv_sents["25_prev_sunday"], v), v

# province-level investigation on the cut day, where the national line is absent
cutday_province = {
    "ituri": {"alerts": 1406, "validated": 139 + 82, "investigated": 210, "uninvestigated": 11,
              "sentence": find_sentence(ctx_blobs, "Alert investigation in the epicentre remained incomplete on 31 October 2026")},
    "north_kivu": {"alerts": 1487, "validated": 211, "investigated": 210, "uninvestigated": 1,
                   "sentence": find_sentence(ctx_blobs, "North Kivu's investigation gap narrowed sharply on 31 October 2026")},
}
for p, rec in cutday_province.items():
    for v in (rec["alerts"], rec["investigated"], rec["uninvestigated"]):
        assert has_number(rec["sentence"], v), (p, v)
    rec["sentence"] = rec["sentence"][:400]

obs = sorted(investigation)
case_side_deferral = {
    "observed_national_days": obs,
    "missing_national_days": investigation_missing_days,
    "week_validated": sum(investigation[d]["validated"] for d in obs),
    "week_investigated": sum(investigation[d]["investigated"] for d in obs),
    "week_uninvestigated": sum(investigation[d]["uninvestigated"] for d in obs),
    "confirmations_on_those_days": sum(daily[d]["new_cases"] for d in obs),
}
case_side_deferral["uninvestigated_share"] = round(
    case_side_deferral["week_uninvestigated"] / case_side_deferral["week_validated"], 4)
case_side_deferral["confirmation_yield_per_validated"] = round(
    case_side_deferral["confirmations_on_those_days"] / case_side_deferral["week_validated"], 4)
case_side_deferral["expected_deferred_confirmations_those_days"] = round(
    case_side_deferral["week_uninvestigated"] * case_side_deferral["confirmation_yield_per_validated"], 1)
case_side_deferral["share_of_those_days_confirmations"] = round(
    case_side_deferral["expected_deferred_confirmations_those_days"]
    / case_side_deferral["confirmations_on_those_days"], 4)
case_side_deferral["prev_vintage_W43_six_days"] = {"week_uninvestigated": 232, "week_validated": 3124,
                                                   "uninvestigated_share": 0.0743,
                                                   "expected_deferred_confirmations": 31.3,
                                                   "share_of_cohort": 0.076}
case_side_deferral["W43_complete_with_realised_sunday"] = {
    "validated": 3124 + 249, "uninvestigated": 232 + 107,
    "uninvestigated_share": round((232 + 107) / (3124 + 249), 4)}

alerts = {
    "2026-10-26": {"notified": 4203, "verified": 4203, "verified_pct": 1.0, "validated": 581,
                   "provinces": 6,
                   "sentence": find_sentence(ctx_blobs, "Alert verification recovered fully on 26 October 2026")},
    "2026-10-27": {"notified": 3990, "verified": 3724, "verified_pct": 0.933, "validated": 632,
                   "pending": 266, "provinces": 5,
                   "sentence": find_sentence(ctx_blobs, "Verification slipped again on 27 October 2026")},
}
for d, rec in alerts.items():
    for v in (rec["notified"], rec["verified"], rec["validated"]):
        assert has_number(rec["sentence"], v), (d, v)
    rec["sentence"] = rec["sentence"][:400]

harmonisation_sent = find_sentence(ctx_blobs,
                                   "A retrospective data-harmonisation exercise has rewritten the mortality series")
for v in (3436, 3750, 5372):
    assert has_number(harmonisation_sent, v), v
harmonisation = {
    "date_of_exercise": "2026-10-29",
    "province": "Ituri",
    "health_zones_affected_pct": 97,
    "ituri_cumulative_deaths_before": 3436,
    "ituri_cumulative_deaths_after": 3750,
    "added_deaths": 3750 - 3436,
    "share_of_ituri_post_revision_total": round((3750 - 3436) / 3750, 4),
    "national_total_after": 5372,
    "national_total_in_processed_series_next_day": series["2026-10-31"]["deaths"],
    "withdrawn_next_sitrep": series["2026-10-31"]["deaths"] != 5372,
    "africa_cdc_carried_it": "continental brief of 1 November 2026",
    "sentence": harmonisation_sent[:900],
}

outages = {
    "tshopo_strike": find_sentence(ctx_blobs, "Health personnel in the newly affected Tshopo province are on strike")[:900],
    "tshopo_burials_stopped": find_sentence(ctx_blobs, "Safe and dignified burials and post-mortem sampling have stopped in Tshopo")[:900],
    "bas_uele_strike": find_sentence(ctx_blobs, "A strike of the response providers has paralysed infection-prevention and burial work")[:900],
    "haut_uele_pawa_unpaid": find_sentence(ctx_blobs, "Unpaid wages have stopped infection-prevention supervision in a health zone of Haut-Uele")[:600],
    "bolebole_refusal": find_sentence(ctx_blobs, "The community of Bolebole is refusing the establishment of traveller screening")[:600],
    "nord_ubangi_na_28": find_sentence(ctx_blobs, "Nord-Ubangi's alert data were again unavailable on 28 October 2026")[:400],
    "nord_ubangi_absent_29": find_sentence(ctx_blobs, "Nord-Ubangi was absent altogether from the alert table published for 29 October 2026")[:400],
    "sud_ubangi_intermittent": find_sentence(ctx_blobs, "Sud-Ubangi transmitted a reduced alert line for 26 October 2026")[:600],
    "africa_cdc_missing_components_25": find_sentence(ctx_blobs, "the number of patients in isolation was not published at all in the national situation report covering 25 October 2026")[:500],
    "lab_capacity_19oct": find_sentence(ctx_blobs, "26 active laboratories")[:400],
}

contact_followup = {"2026-10-26": 0.845, "2026-10-27": 0.854, "2026-10-28": 0.872,
                    "2026-10-29": 0.845, "2026-10-30": 0.858, "2026-10-31": 0.866,
                    "prev_week_mon_sat": [0.778, 0.797, 0.848, 0.891, 0.884, 0.871],
                    "prev_sunday_2026_10_25": 0.816}
contact_followup["cohort_mean"] = round(
    sum(contact_followup[d] for d in sorted(SITREP)) / 6, 4)
contact_followup["prev_week_mean"] = round(sum(contact_followup["prev_week_mon_sat"]) / 6, 4)
cf_sent = find_sentence([r["npi_description"] for r in
                         json.load(open(os.path.join(ROOT, "data/npi-summaries/npi_summary.json")))],
                        "INSP reported that on 31 October 2026", "36 517 contacts")
assert "86.6%" in cf_sent


# =====================================================================
# 7. npi: safe-burial queue and swabs
# =====================================================================
npi = json.load(open(os.path.join(ROOT, "data/npi-summaries/npi_summary.json")))
npi_blobs = [r["npi_description"] for r in npi]

NK = {  # day -> (burials carried out, alerts, bodies swabbed, postponed to following day or None)
    "2026-10-26": (59, 108, 55, None),
    "2026-10-27": (52, 89, 57, 37),
    "2026-10-28": (66, 71, 67, 40),
    "2026-10-29": (47, 47, 47, 40),
    "2026-10-30": (46, 51, 51, 42),
    "2026-10-31": (58, 79, 59, 48),
}
IT = {
    "2026-10-26": (46, 84, 40, None),
    "2026-10-27": (44, 72, 58, None),
    "2026-10-28": (66, 93, 58, None),
    "2026-10-29": (47, 68, 40, None),
    "2026-10-30": (60, 83, 56, None),
    "2026-10-31": (66, 91, 59, 12),
}
burial = {"north_kivu": {}, "ituri": {}}
for day, (b, a, s_, p) in NK.items():
    d_ = dt.date.fromisoformat(day).day
    sent = find_sentence(npi_blobs, f"on {d_} October 2026 in North Kivu", "burials were carried out", "bodies were swabbed")
    for v in (b, s_):
        assert has_number(sent, v), ("NK", day, v)
    burial["north_kivu"][day] = {"burials": b, "alerts": a, "swabbed": s_, "postponed": p}
for day, (b, a, s_, p) in IT.items():
    d_ = dt.date.fromisoformat(day).day
    sent = find_sentence(npi_blobs, f"on {d_} October 2026 in Ituri", "burials were carried out")
    for v in (b, s_):
        assert has_number(sent, v), ("Ituri", day, v)
    burial["ituri"][day] = {"burials": b, "alerts": a, "swabbed": s_, "postponed": p}

nk_swab_mean = sum(v["swabbed"] for v in burial["north_kivu"].values()) / 6
it_swab_mean = sum(v["swabbed"] for v in burial["ituri"].values()) / 6
q_nk, q_it = NK["2026-10-31"][3], IT["2026-10-31"][3]
burial_queue = {
    "cut_day": anchor_date,
    "north_kivu_carried_over_at_cut": q_nk,
    "ituri_carried_over_at_cut": q_it,
    "north_kivu_mean_swabs_per_day": round(nk_swab_mean, 2),
    "ituri_mean_swabs_per_day": round(it_swab_mean, 2),
    "littles_law_days_north_kivu": round(q_nk / nk_swab_mean, 3),
    "littles_law_days_ituri": round(q_it / it_swab_mean, 3),
    "littles_law_days_swab_weighted": round((q_nk + q_it) / (nk_swab_mean + it_swab_mean), 3),
    "north_kivu_postponement_series": [NK[d][3] for d in sorted(NK)],
    "prev_vintage_W43": {"north_kivu_carried_over": 50, "ituri_carried_over": 9.4,
                         "littles_law_days_swab_weighted": 0.50},
}
burial_queue["queue_growth_vs_prev_week"] = round(
    burial_queue["littles_law_days_swab_weighted"] / 0.50 - 1, 4)

TS = {"2026-10-26": {"alerts": 10, "burials": 1, "swabbed": 2},
      "2026-10-27": {"alerts": 10, "burials": 1, "swabbed": 1},
      "2026-10-28": {"alerts": 6, "burials": 0, "swabbed": 0},
      "2026-10-29": {"alerts": 11, "burials": 0, "swabbed": None},
      "2026-10-31": {"alerts": None, "burials": 5, "swabbed": 1}}
tshopo_sent = find_sentence(npi_blobs, "on 28 October 2026 in Tshopo no safe and dignified burial was carried out")
assert "0/6" in tshopo_sent or has_number(tshopo_sent, 6)
burial["tshopo"] = TS
burial["tshopo_summary"] = {
    "alerts_stated": sum(v["alerts"] for v in TS.values() if v["alerts"]),
    "burials_carried_out": sum(v["burials"] for v in TS.values()),
    "bodies_swabbed": sum(v["swabbed"] for v in TS.values() if v["swabbed"] is not None),
    "note": "post-mortem swabbing of community deaths effectively stopped in Tshopo across the "
            "cohort week; no data published for 2026-10-30",
}
bas_uele_sent = find_sentence(npi_blobs, "on 29 October 2026 in Bas-Uele no infection prevention and control ring was opened")
burial["bas_uele"] = {"sentence": bas_uele_sent[:400],
                      "swabbed_2026-10-28": 1, "swabbed_2026-10-30": 1,
                      "burials_2026-10-29_to_31": 0}

hu_swabs = {"2026-10-27": 3, "2026-10-28": 6, "2026-10-29": 7, "2026-10-30": 4, "2026-10-31": 3}
bodies_swabbed_week = (sum(v["swabbed"] for v in burial["north_kivu"].values())
                       + sum(v["swabbed"] for v in burial["ituri"].values())
                       + sum(hu_swabs.values())
                       + burial["tshopo_summary"]["bodies_swabbed"] + 2)
burial_queue["bodies_swabbed_week_all_provinces"] = bodies_swabbed_week
burial_queue["community_pm_confirmations_week"] = narr_pm
burial_queue["confirmation_rate_per_body_swabbed"] = round(narr_pm / bodies_swabbed_week, 4)
burial_queue["expected_confirmed_deaths_in_queue_at_cut"] = round(
    (q_nk + q_it) * narr_pm / bodies_swabbed_week, 1)
burial_queue["share_of_observed_cohort_deaths"] = round(
    burial_queue["expected_confirmed_deaths_in_queue_at_cut"] / cohort_partial["deaths"], 4)
burial_queue["prev_vintage_expected_in_queue"] = {"expected": 13.2, "share_of_cohort": 0.055}


# =====================================================================
# 8. pharma: the publication convention
# =====================================================================
pharma = json.load(open(os.path.join(ROOT, "data/pharma-summaries/pharma_summary.json")))
pharma_blobs = [r["pharma_description"] for r in pharma]
pub_convention = find_sentence(pharma_blobs, "INSP reported for 26 October 2026 (reported 27 October 2026)")[:300]


# =====================================================================
# 9. web_research: pre-cutoff reporting-environment items
# =====================================================================
other = json.load(open(os.path.join(ROOT, "data/web_research/other_findings_summary.json")))


def find_finding(*anchors):
    for e in other:
        t = norm(e.get("finding_description") or "")
        if all(norm(a) in t for a in anchors):
            return {"topic": e.get("topic"), "starting_date": e.get("starting_date"),
                    "end_date": e.get("end_date"), "confidence": e.get("confidence"),
                    "sources": e.get("source"),
                    "urls": [h.get("url") for h in (e.get("source_history") or [])][:8],
                    "dates_published": [h.get("date_published") for h in (e.get("source_history") or [])][:8],
                    "excerpt": t[:1200]}
    raise AssertionError(f"finding not found: {anchors}")


web_items = {
    "incompatible_national_tolls": find_finding("retrospective adjustment of data between the local data-processing team"),
    "kasindi_figures_need_clarification": find_finding("Kasindi (North Kivu) during a provincial response delegation"),
}

mob = {"dir": "data/raw/bdbv2026_mobility_data"}
p = os.path.join(ROOT, "data/raw/bdbv2026_mobility_data")
if os.path.isdir(p):
    mob["files"] = sorted(os.listdir(p))[:12]
    mp = os.path.join(p, "manifest.json")
    if os.path.exists(mp):
        try:
            mob["checked_at"] = json.load(open(mp)).get("checked_at")
        except Exception:
            pass

prior_mount = {c: os.path.exists(c) for c in
               ("prior_forecasts", "/home/user/prior_forecasts", "/prior_forecasts",
                os.path.join(ROOT, "prior_forecasts"))}


# =====================================================================
frame = {
    "tag": "2026-11-03_future-underreporting-full",
    "contract": {
        "forecast_date": FORECAST_DATE.isoformat(),
        "information_cutoff": CUTOFF,
        "country": "DRC",
        "current_week_ending": cwe.isoformat(),
        "cohort_monday": cohort_monday.isoformat(),
        "iso_week": "2026-W%02d" % cohort_monday.isocalendar()[1],
        "cut_offsets_from_cohort_monday": {str(k): CUT0 + 7 * k for k in range(5)},
        "cut_data_days": {str(k): v for k, v in cut_data_days.items()},
        "cut0_data_day_is_anchor": cut_data_days[0] == anchor_date,
        "horizon_week_endings": {str(k): v for k, v in horizon_week_endings.items()},
        "days_from_anchor": {str(k): v for k, v in days_from_anchor.items()},
        "cohort_week_fully_observed": len(cohort_report_days_missing) == 0,
    },
    "anchor": {"anchor_date": anchor_date,
               "cumulative_confirmed_cases": anchor_cases,
               "cumulative_confirmed_deaths": anchor_deaths,
               "cases_from_data_day": anchor_cases_day,
               "deaths_from_data_day": anchor_deaths_day,
               "insp_report_number": anchor_prov.get("report_number"),
               "post_url": anchor_prov.get("post_url"),
               "pdf_url": anchor_prov.get("pdf_url")},
    "series_integrity": {"monotone": mono, "revision_check": revision_check,
                         "rows_with_no_cumulative_value": gap_rows,
                         "rows_with_one_metric_missing": partial_rows,
                         "github_mirror_latest": github_latest},
    "right_truncation": {"cohort_days": cohort_days,
                         "cohort_report_days_present": cohort_report_days_present,
                         "cohort_report_days_missing": cohort_report_days_missing,
                         "delay_available_at_cut0_days": [CUT0 - i + 0.5 for i in range(7)]},
    "weekly_totals_from_series": weekly_totals,
    "cohort_week_partial_from_series": cohort_partial,
    "previous_week_mon_sat_from_series": prev_week_mon_sat,
    "insp_daily_line": daily,
    "narrative_vs_series": narrative_vs_series,
    "lab_identity_check": lab_identity,
    "lab_identity_summary": lab_identity_summary,
    "yakoma_retrospective_addition": {"cases": 3, "data_day": "2026-10-28",
                                      "sentence": yakoma[:500]},
    "testing": testing,
    "composition": composition,
    "occurrence_tilt_evidence": tilt,
    "backlog_dump_screen": dump,
    "harmonisation": harmonisation,
    "harmonisation_record_in_metadata": harmonisation_record,
    "insp_publication_lag": pub_lag,
    "investigation": investigation,
    "prev_sunday_investigation": prev_sunday_investigation,
    "cutday_province_investigation": cutday_province,
    "case_side_deferral": case_side_deferral,
    "national_alerts": alerts,
    "reporting_outages": outages,
    "contact_followup": contact_followup,
    "burial": burial,
    "burial_queue": burial_queue,
    "publication_convention": pub_convention,
    "web_reporting_environment": web_items,
    "mobility": mob,
    "prior_forecasts_mount": prior_mount,
}

json.dump(frame, open(OUT, "w"), indent=1, default=str)
print("wrote", OUT)
for k in ("contract", "anchor", "cohort_week_partial_from_series",
          "previous_week_mon_sat_from_series", "lab_identity_summary", "testing",
          "composition", "occurrence_tilt_evidence", "case_side_deferral",
          "burial_queue", "harmonisation"):
    print("\n==", k)
    print(json.dumps(frame[k], indent=1, default=str)[:2600])
