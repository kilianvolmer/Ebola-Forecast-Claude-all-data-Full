"""Web-derived arithmetic + the in-repo INSP laboratory line, for the 2026-12-22 round.

NOTHING here is a current-outbreak LEVEL taken from the web: every external province table is
checked against the in-repo series on its own as-of date and is then used only as a SHARE.

Sources (all read at the 2026-12-22T00:58Z cutoff, all published at or before it):
  ECDC CDTR event register 2026-EIP-00026
    - update 2026-12-17, data to 2026-12-15:  national 13 392 / 6 710, eight-province table
      https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17
    - update 2026-12-10, data to 2026-12-08:  national 12 956 / 6 445, eight-province table
      https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10
    - update 2026-12-03, data to 2026-12-01:  national 12 484 / 6 162, Ituri and Nord-Kivu rows
      https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026
  epiforecasts BVDOutbreakSize, data as of 2026-11-24, page last updated 2026-11-27 (STILL not
      refreshed; 24 days stale at this anchor)
      https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary
  In-repo INSP laboratory line for the anchor week (province positives on new samples and on
      post-mortem/death samples), from data/context-summaries/context_summary.json.

Run with /usr/local/bin/python3.13
"""
import csv, json, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
OUT = ROOT / "reasoning/code/2026-12-22_all-forecast-full_externals.json"

# ---------------------------------------------------------------- in-repo series, for the asserts
rows = list(csv.DictReader(open(ROOT / "data/processed/DRC_numerical_data_daily.csv")))
cum_c = {r["date"]: int(r["national_cumulative_confirmed_cases"])
         for r in rows if r["national_cumulative_confirmed_cases"]}
cum_d = {r["date"]: int(r["national_cumulative_confirmed_deaths"])
         for r in rows if r["national_cumulative_confirmed_deaths"]}

# ---------------------------------------------------------------- ECDC province snapshots
ECDC = {
    "2026-12-01": {"Ituri": (8320, 3932), "Nord-Kivu": (3431, 1941)},          # partial row set
    "2026-12-08": {"Ituri": (8491, 4032), "Nord-Kivu": (3716, 2116),
                   "Haut-Uele": (601, 252), "Tshopo": (120, 38),
                   "Bas-Uele": (13, 4), "Nord-Ubangi": (10, 1),
                   "Sud-Ubangi": (2, 1), "Sud-Kivu": (3, 1)},
    "2026-12-15": {"Ituri": (8647, 4137), "Nord-Kivu": (3982, 2273),
                   "Haut-Uele": (613, 254), "Tshopo": (121, 38),
                   "Bas-Uele": (13, 4), "Nord-Ubangi": (11, 2),
                   "Sud-Ubangi": (2, 1), "Sud-Kivu": (3, 1)},
}
checks = {}
for d, tab in ECDC.items():
    if len(tab) == 8:
        sc = sum(v[0] for v in tab.values())
        sd = sum(v[1] for v in tab.values())
        checks[d] = {"ecdc_sum_cases": sc, "ecdc_sum_deaths": sd,
                     "repo_cases": cum_c[d], "repo_deaths": cum_d[d],
                     "cases_match": sc == cum_c[d], "deaths_match": sd == cum_d[d]}
        assert sc == cum_c[d] and sd == cum_d[d], (d, sc, sd, cum_c[d], cum_d[d])

def week_delta(d0, d1):
    a, b = ECDC[d0], ECDC[d1]
    out = {}
    for p in b:
        c0, k0 = a.get(p, (0, 0))
        c1, k1 = b[p]
        out[p] = (c1 - c0, k1 - k0)
    return out

W_LATEST = week_delta("2026-12-08", "2026-12-15")      # 2026-12-09 .. 2026-12-15
W_PREV_IK = week_delta("2026-12-01", "2026-12-08")     # Ituri / Nord-Kivu only are complete

tot_latest_c = sum(v[0] for v in W_LATEST.values())
tot_latest_d = sum(v[1] for v in W_LATEST.values())
assert tot_latest_c == cum_c["2026-12-15"] - cum_c["2026-12-08"]
assert tot_latest_d == cum_d["2026-12-15"] - cum_d["2026-12-08"]

share_latest = {p: W_LATEST[p][0] / tot_latest_c for p in W_LATEST}

# previous ECDC week: Ituri and Nord-Kivu measured, the rest carried at the latest week's shares
prev_tot = cum_c["2026-12-08"] - cum_c["2026-12-01"]
prev_IK = {p: W_PREV_IK[p][0] for p in ("Ituri", "Nord-Kivu")}
prev_resid = prev_tot - sum(prev_IK.values())
resid_latest = {p: W_LATEST[p][0] for p in W_LATEST if p not in ("Ituri", "Nord-Kivu")}
resid_sum = max(sum(resid_latest.values()), 1)
share_prev = {p: prev_IK[p] / prev_tot for p in prev_IK}
for p, v in resid_latest.items():
    share_prev[p] = prev_resid * (v / resid_sum) / prev_tot

# ---------------------------------------------------------------- in-repo INSP laboratory line
# Province positives reported by INSP for days of the anchor week 2026-12-12..2026-12-18.
# NEW-sample positives + DEATH(post-mortem)-sample positives approximate the day's NEW
# confirmations; re-samples and virological follow-ups are re-tests of known patients and are
# excluded.  Counts are quoted in data/context-summaries/context_summary.json (national
# laboratory-positivity entry, starting_date 2026-09-25); days without published counts are
# omitted rather than imputed.
INSP_LAB = {                      # date: {province: (new_sample_positives, death_sample_positives)}
    "2026-12-14": {"Nord-Kivu": (25, 14), "Ituri": (16, 11)},
    "2026-12-16": {"Nord-Kivu": (19, 13), "Ituri": (10, 7)},
    "2026-12-17": {"Nord-Kivu": (31, 14), "Ituri": (10, 5)},
}
lab_tot = {}
for day, tab in INSP_LAB.items():
    for p, (a, b) in tab.items():
        lab_tot[p] = lab_tot.get(p, 0) + a + b
lab_sum = sum(lab_tot.values())
# the laboratory line covers only Ituri and Nord-Kivu; the remaining provinces are given the
# latest ECDC week's residual share and Ituri/Nord-Kivu split the rest in the lab line's ratio
resid_share_latest = sum(share_latest[p] for p in share_latest if p not in ("Ituri", "Nord-Kivu"))
share_lab = {p: (lab_tot[p] / lab_sum) * (1.0 - resid_share_latest) for p in lab_tot}
for p in share_latest:
    if p not in share_lab:
        share_lab[p] = share_latest[p]

# ---------------------------------------------------------------- blended province split
W_ECDC_LATEST, W_LAB, W_ECDC_PREV = 0.45, 0.40, 0.15
provinces = sorted(set(share_latest) | set(share_lab) | set(share_prev))
blend = {}
for p in provinces:
    blend[p] = (W_ECDC_LATEST * share_latest.get(p, 0.0)
                + W_LAB * share_lab.get(p, 0.0)
                + W_ECDC_PREV * share_prev.get(p, 0.0))
z = sum(blend.values())
blend = {p: v / z for p, v in blend.items()}

# ---------------------------------------------------------------- province death:case ratios
# two-week pooled, from the two complete ECDC weeks where both rows exist
ratio_prov = {}
for p in ("Ituri", "Nord-Kivu"):
    c = W_LATEST[p][0] + W_PREV_IK[p][0]
    k = W_LATEST[p][1] + W_PREV_IK[p][1]
    ratio_prov[p] = k / c
for p in ("Haut-Uele", "Tshopo", "Nord-Ubangi"):
    c, k = W_LATEST.get(p, (0, 0))
    ratio_prov[p] = (k / c) if c >= 5 else None
RATIO_FALLBACK = 0.35          # small provinces with <5 confirmations in the week
for p, v in list(ratio_prov.items()):
    if v is None:
        ratio_prov[p] = RATIO_FALLBACK

def mix_ratio(share):
    num = 0.0
    den = 0.0
    for p, s in share.items():
        r = ratio_prov.get(p, RATIO_FALLBACK)
        num += s * r
        den += s
    return num / den

rho_mix = mix_ratio(blend)
rho_mix_prev = mix_ratio({p: share_prev.get(p, 0.0) for p in provinces})
mix_shift_log_per_week = math.log(rho_mix / rho_mix_prev)

# ---------------------------------------------------------------- epiforecasts read-outs
EPIF = {
    "data_as_of": "2026-11-24", "page_updated": "2026-11-27",
    "staleness_days_at_anchor": (dt.date(2026, 12, 18) - dt.date(2026, 11, 24)).days,
    "R_30": [0.92, 1.05], "R_90": [0.72, 1.36],
    "growth_per_day_30": [-0.006, 0.003], "growth_per_day_90": [-0.023, 0.024],
    "infections_90": [17228, 36013], "confirmed_at_cutoff": 12021,
    "cfr_30": [0.49, 0.55], "cfr_90": [0.40, 0.63],
}
EPIF["growth_centre_per_week"] = 7 * 0.5 * (EPIF["growth_per_day_30"][0] + EPIF["growth_per_day_30"][1])
EPIF["growth_sd_per_week"] = 7 * (EPIF["growth_per_day_90"][1] - EPIF["growth_per_day_90"][0]) / (2 * 1.645)
EPIF["ascertainment_box_90"] = [EPIF["confirmed_at_cutoff"] / EPIF["infections_90"][1],
                                EPIF["confirmed_at_cutoff"] / EPIF["infections_90"][0]]

# ---------------------------------------------------------------- spillover base rate inputs
UGANDA_LAST_CASE = "2026-06-21"
ANCHOR = "2026-12-18"
event_free_days = (dt.date.fromisoformat(ANCHOR) - dt.date.fromisoformat(UGANDA_LAST_CASE)).days

out = {
    "ecdc_national_checks": checks,
    "ecdc_week_latest_2026-12-09_to_2026-12-15": {p: list(v) for p, v in W_LATEST.items()},
    "ecdc_week_prev_ituri_nordkivu": {p: list(v) for p, v in W_PREV_IK.items()},
    "province_shares_ecdc_latest": share_latest,
    "province_shares_ecdc_prev": share_prev,
    "insp_lab_line": INSP_LAB,
    "insp_lab_totals": lab_tot,
    "province_shares_insp_lab": share_lab,
    "blend_weights": {"ecdc_latest": W_ECDC_LATEST, "insp_lab": W_LAB, "ecdc_prev": W_ECDC_PREV},
    "province_shares_blended": blend,
    "province_death_case_ratio_2wk": ratio_prov,
    "mix_implied_death_case_ratio": rho_mix,
    "mix_implied_death_case_ratio_prev_week": rho_mix_prev,
    "mix_shift_log_per_week": mix_shift_log_per_week,
    "epiforecasts": EPIF,
    "spillover_base": {"uganda_last_case": UGANDA_LAST_CASE, "anchor": ANCHOR,
                       "event_free_days": event_free_days,
                       "event_free_weeks": event_free_days / 7.0},
}
OUT.write_text(json.dumps(out, indent=1))

print("ECDC national checks:", json.dumps(checks, indent=1))
print("\nlatest ECDC week (12-09..12-15) cases/deaths by province:",
      {p: list(v) for p, v in W_LATEST.items()}, " total", tot_latest_c, "/", tot_latest_d)
print("shares  ECDC latest:", {p: round(v, 4) for p, v in share_latest.items()})
print("shares  INSP lab   :", {p: round(v, 4) for p, v in share_lab.items()},
      " (raw totals", lab_tot, ")")
print("shares  ECDC prev  :", {p: round(v, 4) for p, v in share_prev.items()})
print("BLEND              :", {p: round(v, 4) for p, v in blend.items()})
print("\nprovince death:case (2-week pooled):", {p: round(v, 4) for p, v in ratio_prov.items()})
print("mix-implied ratio %.4f  (prev week %.4f)  -> shift %+.5f log/wk"
      % (rho_mix, rho_mix_prev, mix_shift_log_per_week))
print("\nepiforecasts: stale %d days; growth centre %+.5f/wk sd %.4f/wk; ascertainment box %s"
      % (EPIF["staleness_days_at_anchor"], EPIF["growth_centre_per_week"],
         EPIF["growth_sd_per_week"], [round(x, 3) for x in EPIF["ascertainment_box_90"]]))
print("spillover: event-free %d days (%.3f weeks) since Uganda's last case"
      % (event_free_days, event_free_days / 7.0))
