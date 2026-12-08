#!/usr/bin/env python3
"""External-benchmark arithmetic quoted in reasoning/2026-12-08_all-forecast-full.md.

All current-outbreak counts used in the forecast come from the in-repo national series;
the external numbers below are cited in the reasoning file with source and date and are
typed in here as constants with their provenance in the comment on the same line.
This script also derives the PROVINCE INCIDENCE SPLIT and the MIX-IMPLIED death:case ratio
used by _model.py (rho_bar) and _spread.py (province shares).
"""
import csv, json, math, os, datetime as dt
ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-08_all-forecast-full"

rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
C = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_confirmed_cases"])
     for r in rows if r["national_cumulative_confirmed_cases"]}
D = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_confirmed_deaths"])
     for r in rows if r["national_cumulative_confirmed_deaths"]}

out = {}

# =====================================================================================
# ECDC communicable-disease-threats register for this event, province tables.
#   https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/<date>
#   2026-11-19 update (its totals reproduce the in-repo series at 2026-11-16) ;
#   2026-11-26 update, data to 2026-11-24 ;
#   2026-12-03 update, data to 2026-12-01.  Retrieved 2026-12-08.
# The NATIONAL totals of each snapshot are asserted against the in-repo series below, so
# the province split is only ever used as a *share* of a quantity the repository also has.
# =====================================================================================
ECDC = {
 "2026-11-16": {"nat": (11504, 5630), "Ituri": (7911, 3738), "Nord-Kivu": (2925, 1623),
                "Haut-Uele": (532, 229), "Tshopo": (108, 33), "Bas-Uele": (13, 4),
                "Nord Ubangi": (10, 1), "Sud Ubangi": (2, 1), "Sud-Kivu": (3, 1)},
 "2026-11-24": {"nat": (12021, 5904), "Ituri": (8140, 3843), "Nord-Kivu": (3181, 1779),
                "Haut-Uele": (561, 240), "Tshopo": (111, 35), "Bas-Uele": (13, 4),
                "Nord Ubangi": (10, 1), "Sud Ubangi": (2, 1), "Sud-Kivu": (3, 1)},
 "2026-12-01": {"nat": (12484, 6162), "Ituri": (8320, 3932), "Nord-Kivu": (3431, 1941),
                "Haut-Uele": (586, 245), "Tshopo": (119, 37), "Bas-Uele": (13, 4),
                "Nord Ubangi": (10, 1), "Sud Ubangi": (2, 1), "Sud-Kivu": (3, 1)},
}
PROVS = ["Ituri", "Nord-Kivu", "Haut-Uele", "Tshopo", "Bas-Uele", "Nord Ubangi",
         "Sud Ubangi", "Sud-Kivu"]
checks = {}
for d, t in ECDC.items():
    s = (sum(t[p][0] for p in PROVS), sum(t[p][1] for p in PROVS))
    dd = dt.date.fromisoformat(d)
    checks[d] = {"province_sum": s, "ecdc_national": t["nat"],
                 "in_repo_series": (C[dd], D[dd]),
                 "sum_matches_ecdc": s == t["nat"],
                 "ecdc_matches_in_repo_series": t["nat"] == (C[dd], D[dd])}
    assert s == t["nat"], d
    assert t["nat"] == (C[dd], D[dd]), d          # the external table reproduces the in-repo series
out["ecdc_province_snapshot_checks"] = checks

def inc(a, b):
    """province increments between two ECDC snapshots"""
    A, B = ECDC[a], ECDC[b]
    days = (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days
    r = {p: (B[p][0] - A[p][0], B[p][1] - A[p][1]) for p in PROVS}
    r["_days"] = days
    r["_nat"] = (B["nat"][0] - A["nat"][0], B["nat"][1] - A["nat"][1])
    return r

w1 = inc("2026-11-16", "2026-11-24")      # 8 days
w2 = inc("2026-11-24", "2026-12-01")      # 7 days
out["province_increments"] = {"2026-11-16_to_11-24": w1, "2026-11-24_to_12-01": w2}

# recent-incidence province shares = the latest ECDC week
nat_c2 = w2["_nat"][0]
shares = {p: w2[p][0] / nat_c2 for p in PROVS}
# the previous window is 8 days long, so its shares are compared on a per-day basis
out["province_case_shares_latest_week"] = {p: round(v, 4) for p, v in shares.items()}
out["province_case_shares_prev_week"] = {p: round(w1[p][0] / w1["_nat"][0], 4) for p in PROVS}

# province-specific death:case ratios, pooled over the two ECDC weeks
pooled = {p: (w1[p][0] + w2[p][0], w1[p][1] + w2[p][1]) for p in PROVS}
prov_rho = {p: (pooled[p][1] / pooled[p][0] if pooled[p][0] > 0 else None) for p in PROVS}
out["province_death_case_ratio_pooled_2wk"] = {p: (round(v, 4) if v is not None else None)
                                               for p, v in prov_rho.items()}
# mix-implied national death:case ratio at the LATEST week's case mix
PROV_RHO_FALLBACK = 0.30     # provinces with no cases in the two weeks: a neutral placeholder
mix = sum(shares[p] * (prov_rho[p] if prov_rho[p] is not None else PROV_RHO_FALLBACK)
          for p in PROVS)
out["mix_implied_death_case_ratio"] = round(mix, 4)
# the same mix computed on the PREVIOUS ECDC week's case shares: the difference is the
# per-week log drift in the national ratio that the province mix shift alone produces.
shares_prev = {p: w1[p][0] / w1["_nat"][0] for p in PROVS}
mix_prev = sum(shares_prev[p] * (prov_rho[p] if prov_rho[p] is not None else PROV_RHO_FALLBACK)
               for p in PROVS)
out["mix_implied_death_case_ratio_prev_week"] = round(mix_prev, 4)
out["mix_shift_log_per_week"] = round(math.log(mix / mix_prev), 5)
out["observed_national_ratio_latest_ecdc_week"] = round(w2["_nat"][1] / w2["_nat"][0], 4)
out["observed_national_ratio_two_ecdc_weeks"] = round(
    (w1["_nat"][1] + w2["_nat"][1]) / (w1["_nat"][0] + w2["_nat"][0]), 4)

# =====================================================================================
# epiforecasts BVDOutbreakSize, snapshot retrieved 2026-12-08, DATA TO 2026-11-24,
#   page last updated 2026-11-27 (i.e. UNCHANGED since the previous round):
#   cumulative infections 22 492-26 813 (30% CrI), 20 297-29 698 (60%), 17 228-36 013 (90%)
#   against 12 021 laboratory-confirmed cases; latest growth -0.006..+0.003/day (30% CrI),
#   -0.023..+0.024 (90%); latest R 0.92-1.05 (30%), 0.72-1.36 (90%).
#   https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary
# =====================================================================================
EPI = {"30": (22492, 26813), "60": (20297, 29698), "90": (17228, 36013)}
EPI_CONF = 12021
assert C[dt.date(2026, 11, 24)] == EPI_CONF, "the external page's denominator matches the series"
out["epiforecasts_implied_case_reporting_rate"] = {
    k: [round(EPI_CONF / hi, 4), round(EPI_CONF / lo, 4)] for k, (lo, hi) in EPI.items()}
G30, G90 = (-0.006, 0.003), (-0.023, 0.024)
out["epiforecasts_growth"] = {
    "data_as_of": "2026-11-24", "page_updated": "2026-11-27",
    "days_stale_vs_anchor": (dt.date(2026, 12, 5) - dt.date(2026, 11, 24)).days,
    "centre_per_day": sum(G30) / 2, "centre_pct_per_week": round(100 * math.expm1(sum(G30) / 2 * 7), 3),
    "implied_sd_per_week_from_90pct": round((G90[1] - G90[0]) / 2 * 7 / 1.645, 4)}
EPI_R = {"30": (0.92, 1.05), "90": (0.72, 1.36)}
out["epiforecasts_R"] = EPI_R

# =====================================================================================
# Imperial College London / INRB, via the WHO Member State briefing deck of 2026-11-11,
#   data as of 2026-11-08: national Rt 1.25 (1.09-1.42), 46% (45-48%) of infections detected,
#   1 880 (1 480-2 370) new cases projected over the following two weeks.
# =====================================================================================
IMP_PROJ, IMP_LO, IMP_HI, IMP_DET = 1880.0, 1480.0, 2370.0, 0.46
obs_2wk = C[dt.date(2026, 11, 22)] - C[dt.date(2026, 11, 8)]
out["imperial_check"] = {
    "window": "2026-11-08 -> 2026-11-22", "observed_new_confirmed": obs_2wk,
    "projection_read_as_infections_x_detected": round(IMP_PROJ * IMP_DET, 1),
    "ratio_if_infections": round(obs_2wk / (IMP_PROJ * IMP_DET), 3),
    "ratio_if_reported_cases": round(obs_2wk / IMP_PROJ, 3),
    "band_if_infections": [round(IMP_LO * IMP_DET, 1), round(IMP_HI * IMP_DET, 1)]}

# =====================================================================================
# Reuters satellite-cemetery excess-mortality read (23 and 29 November 2026):
#   Bunia official Ebola toll 707, excess deaths >1 000 in early November.
# =====================================================================================
BUNIA_OFFICIAL, BUNIA_EXCESS = 707, 1000.0
out["reuters_bunia"] = {"official_ebola_deaths": BUNIA_OFFICIAL,
                        "excess_deaths_lower_bound": BUNIA_EXCESS,
                        "implied_upper_bound_on_underascertainment_factor": round(BUNIA_EXCESS / BUNIA_OFFICIAL, 3),
                        "implied_lower_bound_on_death_reporting_rate_at_Bunia": round(BUNIA_OFFICIAL / BUNIA_EXCESS, 3)}

# =====================================================================================
# The previous round's +1 window, scored on the series as it now stands.
#   forecasts/all/numbers/2026-12-01_full.csv : +1 window 2026-11-29 -> 2026-12-06,
#   published medians 456 cases / 237 deaths.  The series stops at 2026-12-05, so the
#   window is 6 of 7 days elapsed; the comparison is made on the ELAPSED part.
# =====================================================================================
prev = {"cases": 456, "deaths": 237}
a0, a1 = dt.date(2026, 11, 29), dt.date(2026, 12, 5)
obs6 = {"cases": C[a1] - C[a0], "deaths": D[a1] - D[a0]}
out["previous_round_plus1_partial"] = {
    "window": "2026-11-29 -> 2026-12-06 (6 of 7 days observed)",
    **{m: {"published_median_7d": prev[m], "observed_6d": obs6[m],
           "published_median_scaled_to_6d": round(prev[m] * 6 / 7, 1),
           "ratio_on_6d": round(obs6[m] / (prev[m] * 6 / 7), 3)} for m in obs6}}

# the realised death:case ratio of the partial +1 window against what the previous round implied
out["previous_round_ratio_miss"] = {
    "observed_6d_ratio": round(obs6["deaths"] / obs6["cases"], 4),
    "previous_round_implied_ratio": round(prev["deaths"] / prev["cases"], 4),
    "miss_pct": round(100 * (obs6["deaths"] / obs6["cases"]) / (prev["deaths"] / prev["cases"]) - 100, 1)}

# =====================================================================================
# Spillover base rate: last confirmed case in any DRC land-border neighbour
#   (Uganda, 2026-06-21; data/processed/uganda/numerical_data_uganda_cases.csv).
# =====================================================================================
LAST_NB = dt.date(2026, 6, 21)
ANCH = max(max(C), max(D))
weeks_free = (ANCH - LAST_NB).days / 7.0
mean_wk = (C[ANCH] - C[LAST_NB]) / (ANCH - LAST_NB).days * 7.0
out["spillover_base"] = {"last_neighbour_case": LAST_NB.isoformat(), "anchor": ANCH.isoformat(),
                         "event_free_days": (ANCH - LAST_NB).days,
                         "event_free_weeks": round(weeks_free, 3),
                         "drc_mean_weekly_confirmed_over_period": round(mean_wk, 1)}

json.dump(out, open(os.path.join(CODE, TAG + "_externals.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
