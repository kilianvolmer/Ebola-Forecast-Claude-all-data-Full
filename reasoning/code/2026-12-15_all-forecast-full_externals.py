#!/usr/bin/env python3
"""
2026-12-15 combined BDBV forecast — all arithmetic done on EXTERNAL (web) inputs and on the
in-repo INSP laboratory line, kept in ONE place so every web-derived number is auditable.

Nothing here supplies a current-outbreak *level*: the ECDC province tables are used only as
SHARES, and the script asserts that each ECDC snapshot's national totals reproduce the
in-repo series `data/processed/DRC_numerical_data_daily.csv` on the same date.

Web sources (all re-read at the 2026-12-15T01:07Z cutoff; see the reasoning file §1.2):
  * ECDC communicable disease threats report, event 2026-EIP-00026, update of 2026-12-10
    (data to 2026-12-08)  https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10
  * ECDC same register, update of 2026-12-03 (data to 2026-12-01) and 2026-11-26 (to 2026-11-24)
  * epiforecasts BVDOutbreakSize, data as of 2026-11-24, page last updated 2026-11-27
    https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary

In-repo source for the laboratory line (province positives by day): the INSP daily reports
summarised in data/npi-summaries/npi_summary.json and data/context-summaries/context_summary.json
for reporting days 2026-12-06 .. 2026-12-12.
"""
import csv, json, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
OUT = ROOT / "reasoning/code/2026-12-15_all-forecast-full_externals.json"

# ----------------------------------------------------------------- in-repo series
S_C, S_D = {}, {}
for r in csv.DictReader(open(ROOT / "data/processed/DRC_numerical_data_daily.csv")):
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        S_C[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        S_D[d] = int(r["national_cumulative_confirmed_deaths"])
ANCHOR = max(S_C)

# ----------------------------------------------------------------- ECDC province snapshots
# cumulative confirmed cases / deaths by province, exactly as the dated ECDC pages print them
ECDC = {
    "2026-11-24": {"national": (12021, 5904)},                       # totals only (prior round)
    "2026-12-01": {"national": (12484, 6162),
                   "Ituri": (8320, 3932), "Nord-Kivu": (3431, 1941)},
    "2026-12-08": {"national": (12956, 6445),
                   "Ituri": (8491, 4032), "Nord-Kivu": (3716, 2116),
                   "Haut-Uele": (601, 252), "Tshopo": (120, 38),
                   "Bas-Uele": (13, 4), "Nord-Ubangi": (10, 1),
                   "Sud-Ubangi": (2, 1), "Sud-Kivu": (3, 1)},
}
assertions = []
for ds, tab in ECDC.items():
    d = dt.date.fromisoformat(ds)
    nc, nd = tab["national"]
    ok = (S_C.get(d) == nc) and (S_D.get(d) == nd)
    assertions.append({"date": ds, "ecdc": [nc, nd], "in_repo": [S_C.get(d), S_D.get(d)], "match": ok})
    assert ok, f"ECDC national totals at {ds} do not reproduce the in-repo series"
# the 2026-12-08 province rows must sum to the national totals
_sum = [sum(v[i] for k, v in ECDC["2026-12-08"].items() if k != "national") for i in (0, 1)]
assert _sum == list(ECDC["2026-12-08"]["national"]), _sum

# province increments over the two most recent ECDC weeks
prov_inc = {}
for k in ("Ituri", "Nord-Kivu"):
    a, b = ECDC["2026-12-01"][k], ECDC["2026-12-08"][k]
    prov_inc[k] = {"w2_cases": b[0] - a[0], "w2_deaths": b[1] - a[1]}
nat_w2 = (ECDC["2026-12-08"]["national"][0] - ECDC["2026-12-01"]["national"][0],
          ECDC["2026-12-08"]["national"][1] - ECDC["2026-12-01"]["national"][1])
# residual (Haut-Uele + Tshopo + the silent provinces) in the 12-01 -> 12-08 week
res_c = nat_w2[0] - sum(prov_inc[k]["w2_cases"] for k in prov_inc)
res_d = nat_w2[1] - sum(prov_inc[k]["w2_deaths"] for k in prov_inc)

# the PREVIOUS ECDC week (2026-11-24 -> 2026-12-01), as published in the 2026-12-03 update and
# carried in the 2026-12-08 round's _externals.json (province increments, not levels)
PREV_WEEK = {"Nord-Kivu": (250, 162), "Ituri": (180, 89), "Haut-Uele": (25, 5), "Tshopo": (8, 2)}
prev_nat_c = sum(v[0] for v in PREV_WEEK.values())

# ----------------------------------------------------------------- the ECDC share tables
share_w2 = {"Nord-Kivu": prov_inc["Nord-Kivu"]["w2_cases"] / nat_w2[0],
            "Ituri": prov_inc["Ituri"]["w2_cases"] / nat_w2[0],
            "Haut-Uele": res_c / nat_w2[0], "Tshopo": 0.0}
share_w1 = {k: v[0] / prev_nat_c for k, v in PREV_WEEK.items()}

# ----------------------------------------------------------------- in-repo laboratory line
# INSP daily province positives (new samples from the living + post-mortem swabs; repeat
# samples for virological follow-up of KNOWN positives are excluded because they are not new
# confirmations).  Reporting days 2026-12-06 .. 2026-12-12, from the in-repo INSP summaries.
LAB = {   # day: {province: positives}
    "2026-12-06": {"Nord-Kivu": 26 + 22, "Ituri": 19 + 13, "Haut-Uele": 1, "Tshopo": 0},
    "2026-12-07": {"Nord-Kivu": 22 + 13, "Ituri": 7 + 4, "Haut-Uele": 6, "Tshopo": 0},
    "2026-12-08": {"Nord-Kivu": 30 + 10, "Ituri": 25 + 14, "Haut-Uele": 0, "Tshopo": 1},
    "2026-12-09": {"Nord-Kivu": 21 + 21, "Ituri": 24 + 15, "Haut-Uele": 0, "Tshopo": 1},
    "2026-12-10": {"Nord-Kivu": 15 + 14, "Ituri": 14 + 10, "Haut-Uele": 3, "Tshopo": 0},
    "2026-12-11": {"Nord-Kivu": 16 + 10, "Ituri": 15 + 7,  "Haut-Uele": 0, "Tshopo": 0},
    "2026-12-12": {"Nord-Kivu": 13 + 12, "Ituri": 13 + 1,  "Haut-Uele": 0, "Tshopo": 0},
}
lab_tot = {}
for day, pv in LAB.items():
    for k, v in pv.items():
        lab_tot[k] = lab_tot.get(k, 0) + v
lab_n = sum(lab_tot.values())
share_lab = {k: v / lab_n for k, v in lab_tot.items()}
# how well the laboratory line reproduces the series over the anchor week
anchor_week_cases = S_C[ANCHOR] - S_C[ANCHOR - dt.timedelta(days=7)]
anchor_week_deaths = S_D[ANCHOR] - S_D[ANCHOR - dt.timedelta(days=7)]
lab_vs_series = lab_n / anchor_week_cases

# ----------------------------------------------------------------- blended province shares
# 0.45 on the latest ECDC week (2026-12-02..12-08), 0.40 on the in-repo laboratory line for the
# anchor week itself (2026-12-06..12-12), 0.15 on the previous ECDC week.  The laboratory line
# is the only estimator that covers the whole anchor week; the ECDC weeks are the only ones
# that are a clean national reconciliation.
W_ECDC_LATEST, W_LAB, W_ECDC_PREV = 0.45, 0.40, 0.15
provs = ["Nord-Kivu", "Ituri", "Haut-Uele", "Tshopo"]
share_blend = {p: (W_ECDC_LATEST * share_w2.get(p, 0.0)
                   + W_LAB * share_lab.get(p, 0.0)
                   + W_ECDC_PREV * share_w1.get(p, 0.0)) for p in provs}
_s = sum(share_blend.values())
share_blend = {k: v / _s for k, v in share_blend.items()}

# ----------------------------------------------------------------- province death:case ratios
# pooled over the two ECDC weeks 2026-11-24 -> 2026-12-08 (14 days)
pooled = {"Nord-Kivu": (PREV_WEEK["Nord-Kivu"][0] + prov_inc["Nord-Kivu"]["w2_cases"],
                        PREV_WEEK["Nord-Kivu"][1] + prov_inc["Nord-Kivu"]["w2_deaths"]),
          "Ituri": (PREV_WEEK["Ituri"][0] + prov_inc["Ituri"]["w2_cases"],
                    PREV_WEEK["Ituri"][1] + prov_inc["Ituri"]["w2_deaths"]),
          "Haut-Uele": (PREV_WEEK["Haut-Uele"][0] + res_c, PREV_WEEK["Haut-Uele"][1] + res_d),
          "Tshopo": PREV_WEEK["Tshopo"]}
prov_ratio = {k: v[1] / v[0] for k, v in pooled.items()}

mix_latest = sum(share_blend[p] * prov_ratio[p] for p in provs)
_s1 = sum(share_w1.values())
mix_prev = sum((share_w1[p] / _s1) * prov_ratio[p] for p in provs)
mix_shift_log_per_week = math.log(mix_latest / mix_prev)

# ----------------------------------------------------------------- epiforecasts (unrefreshed)
EPIF = {
    "data_as_of": "2026-11-24", "page_last_updated": "2026-11-27",
    "staleness_days_vs_anchor": (ANCHOR - dt.date(2026, 11, 24)).days,
    "R_30pct": [0.92, 1.05], "R_90pct": [0.72, 1.36],
    "growth_rate_per_day_30pct": [-0.006, 0.003], "growth_rate_per_day_90pct": [-0.023, 0.024],
    "cum_infections_90pct": [17228, 36013], "cum_infections_30pct": [22492, 26813],
    "confirmed_at_cutoff": 12021, "CFR_30pct": [0.49, 0.55],
}
assert S_C[dt.date(2026, 11, 24)] == EPIF["confirmed_at_cutoff"]
EPIF["growth_rate_per_week_30pct_centre"] = 7 * 0.5 * sum(EPIF["growth_rate_per_day_30pct"])
EPIF["implied_reporting_rate_box_90pct"] = [EPIF["confirmed_at_cutoff"] / EPIF["cum_infections_90pct"][1],
                                            EPIF["confirmed_at_cutoff"] / EPIF["cum_infections_90pct"][0]]

# ----------------------------------------------------------------- spillover base rate inputs
UG_LAST = dt.date(2026, 6, 21)           # data/processed/uganda/numerical_data_uganda_cases.csv
EVENT_FREE_DAYS = (ANCHOR - UG_LAST).days
EVENT_FREE_WEEKS = EVENT_FREE_DAYS / 7.0
drc_at_ug_last = S_C[UG_LAST]
drc_mean_week_since = (S_C[ANCHOR] - drc_at_ug_last) / EVENT_FREE_DAYS * 7.0

ext = {
    "cutoff": "2026-12-15T01:07Z",
    "anchor_date": ANCHOR.isoformat(),
    "ecdc_assertions": assertions,
    "ecdc_week_2026-12-02_to_12-08": {"national": nat_w2, "provinces": prov_inc,
                                      "residual_cases": res_c, "residual_deaths": res_d},
    "ecdc_week_2026-11-25_to_12-01": PREV_WEEK,
    "share_ecdc_latest": share_w2, "share_ecdc_prev": {k: v / _s1 for k, v in share_w1.items()},
    "lab_line_anchor_week": {"by_province": lab_tot, "total_positives": lab_n,
                             "series_week_cases": anchor_week_cases,
                             "series_week_deaths": anchor_week_deaths,
                             "lab_over_series": lab_vs_series, "shares": share_lab},
    "share_blend_weights": {"ecdc_latest": W_ECDC_LATEST, "lab_line": W_LAB, "ecdc_prev": W_ECDC_PREV},
    "province_shares_blended": share_blend,
    "province_pooled_2wk": pooled, "province_death_case_ratio": prov_ratio,
    "mix_implied_death_case_ratio": mix_latest,
    "mix_implied_previous_week": mix_prev,
    "mix_shift_log_per_week": mix_shift_log_per_week,
    "epiforecasts": EPIF,
    "spillover_base": {"uganda_last_case": UG_LAST.isoformat(),
                       "event_free_days": EVENT_FREE_DAYS,
                       "event_free_weeks": EVENT_FREE_WEEKS,
                       "drc_cum_at_uganda_last_case": drc_at_ug_last,
                       "drc_mean_cases_per_week_since": drc_mean_week_since,
                       "anchor_week_cases": anchor_week_cases},
}
OUT.write_text(json.dumps(ext, indent=1, default=str))

print("ECDC assertions:", [(a["date"], a["match"]) for a in assertions])
print("ECDC week 12-02..12-08 national", nat_w2, "provinces", prov_inc, "residual", res_c, res_d)
print("shares  ECDC latest", {k: round(v, 3) for k, v in share_w2.items()})
print("        lab line   ", {k: round(v, 3) for k, v in share_lab.items()},
      " lab/series %.3f" % lab_vs_series)
print("        ECDC prev  ", {k: round(v / _s1, 3) for k, v in share_w1.items()})
print("        BLEND      ", {k: round(v, 3) for k, v in share_blend.items()})
print("province pooled 2wk", pooled)
print("province death:case", {k: round(v, 3) for k, v in prov_ratio.items()})
print("mix-implied ratio %.4f (prev week mix %.4f) -> log shift %+.5f/wk"
      % (mix_latest, mix_prev, mix_shift_log_per_week))
print("anchor week: %d cases, %d deaths, observed ratio %.4f"
      % (anchor_week_cases, anchor_week_deaths, anchor_week_deaths / anchor_week_cases))
print("spillover base: %d event-free days (%.3f weeks), DRC mean %.1f cases/wk since"
      % (EVENT_FREE_DAYS, EVENT_FREE_WEEKS, drc_mean_week_since))
print("epiforecasts staleness %d days; weekly growth centre %+.5f"
      % (EPIF["staleness_days_vs_anchor"], EPIF["growth_rate_per_week_30pct_centre"]))
