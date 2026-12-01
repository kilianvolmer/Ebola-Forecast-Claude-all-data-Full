#!/usr/bin/env python3
"""External-benchmark arithmetic quoted in reasoning/2026-12-01_all-forecast-full.md.

All current-outbreak counts come from the in-repo national series; the external numbers are
cited in the reasoning file with their source and date and are typed in here as constants
with their provenance in the comment on the same line.
"""
import csv, json, math, os, datetime as dt
ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-01_all-forecast-full"

rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
C = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_confirmed_cases"])
     for r in rows if r["national_cumulative_confirmed_cases"]}
D = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_confirmed_deaths"])
     for r in rows if r["national_cumulative_confirmed_deaths"]}

out = {}

# --- Imperial College London / INRB, via the WHO Member State briefing deck of 2026-11-11,
#     data as of 2026-11-08: national Rt 1.25 (1.09-1.42), 46% (45-48%) of infections detected,
#     1 880 (1 480-2 370) new cases projected over the next two weeks.
IMP_PROJ, IMP_LO, IMP_HI, IMP_DET = 1880.0, 1480.0, 2370.0, 0.46
obs_2wk = C[dt.date(2026, 11, 22)] - C[dt.date(2026, 11, 8)]
out["imperial_check"] = {
    "window": "2026-11-08 -> 2026-11-22",
    "observed_new_confirmed": obs_2wk,
    "projection_read_as_infections_x_detected": round(IMP_PROJ * IMP_DET, 1),
    "ratio_if_infections": round(obs_2wk / (IMP_PROJ * IMP_DET), 3),
    "projection_read_as_reported_cases": IMP_PROJ,
    "ratio_if_reported_cases": round(obs_2wk / IMP_PROJ, 3),
    "band_if_infections": [round(IMP_LO * IMP_DET, 1), round(IMP_HI * IMP_DET, 1)],
}

# --- epiforecasts BVDOutbreakSize, snapshot retrieved 2026-12-01, data to 2026-11-24,
#     page last updated 2026-11-27: cumulative infections 22 492-26 813 (30% CrI),
#     20 297-29 698 (60%), 17 228-36 013 (90%), against 12 021 laboratory-confirmed cases.
EPI = {"30": (22492, 26813), "60": (20297, 29698), "90": (17228, 36013)}
EPI_CONF = 12021                      # the page's own confirmed-case denominator (data to 11-24)
assert C[dt.date(2026, 11, 24)] == EPI_CONF, "the external page's denominator matches the series"
out["epiforecasts_implied_case_reporting_rate"] = {
    k: [round(EPI_CONF / hi, 4), round(EPI_CONF / lo, 4)] for k, (lo, hi) in EPI.items()}
#     latest growth rate -0.006 .. +0.003 /day (30% CrI), -0.023 .. +0.024 (90%)
G30, G90 = (-0.006, 0.003), (-0.023, 0.024)
out["epiforecasts_growth"] = {
    "centre_per_day": sum(G30) / 2, "centre_pct_per_week": round(100 * math.expm1(sum(G30) / 2 * 7), 3),
    "implied_sd_per_week_from_90pct": round((G90[1] - G90[0]) / 2 * 7 / 1.645, 4)}

# --- Reuters satellite-cemetery excess-mortality read (23 and 29 November 2026):
#     Bunia official Ebola toll 707, excess deaths >1 000 in early November.
BUNIA_OFFICIAL, BUNIA_EXCESS = 707, 1000.0
out["reuters_bunia"] = {"official_ebola_deaths": BUNIA_OFFICIAL, "excess_deaths_lower_bound": BUNIA_EXCESS,
                        "implied_upper_bound_on_underascertainment_factor": round(BUNIA_EXCESS / BUNIA_OFFICIAL, 3),
                        "implied_lower_bound_on_death_reporting_rate_at_Bunia":
                            round(BUNIA_OFFICIAL / BUNIA_EXCESS, 3)}

# --- the anchor-week revision against the previous round
prev = {"cases": {"+1": 544}, "deaths": {"+1": 289}}      # forecasts/all/numbers/2026-11-24_full.csv
obs = {"cases": C[dt.date(2026, 11, 29)] - C[dt.date(2026, 11, 20)],
       "deaths": D[dt.date(2026, 11, 29)] - D[dt.date(2026, 11, 20)]}
out["previous_round_plus1"] = {m: {"published_median": prev[m]["+1"], "observed": obs[m],
                                   "ratio": round(obs[m] / prev[m]["+1"], 3)} for m in obs}

json.dump(out, open(os.path.join(CODE, TAG + "_externals.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
