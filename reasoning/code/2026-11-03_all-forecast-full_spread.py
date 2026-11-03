#!/usr/bin/env python3
"""
2026-11-03 combined forecast -- deliverable 3.3: cross-border spillover from DRC
to its nine land-border neighbours.

Hazard model.  For neighbour i the weekly hazard of a newly reported, officially
confirmed BDBV case is
      lambda_i = kappa * (pressure_i^a * movement_i^b * detection_i * exit_leak_i)
                 / sum_j(...)
  pressure_i  = weekly DRC confirmed cases in health zones adjoining i's border
                (national weekly count x province share x border-proximity share
                 x relative under-ascertainment of that province),
  movement_i  = relative cross-border movement intensity,
  detection_i = probability an importation becomes an officially CONFIRMED,
                REPORTED case in i,
  exit_leak_i = probability an infected traveller leaves DRC undetected,
  kappa       = total weekly ANY-neighbour hazard, calibrated on the observed
                base rate since Uganda's last confirmed case.

Local transmission = the importation hazard convolved with an onward-spread
probability and a confirmation lag.

ANY_NEIGHBOUR uses a shared lognormal factor (one common driver: DRC incidence,
regional mobility, regional screening posture) so the neighbours are positively
dependent and ANY sits strictly inside [max_i p_i, min(1, sum_i p_i)].

Writes reasoning/code/2026-11-03_all-forecast-full_spread.json
"""
import json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT  = f"{ROOT}/reasoning/code/2026-11-03_all-forecast-full_fit.json"
OUT  = f"{ROOT}/reasoning/code/2026-11-03_all-forecast-full_spread.json"
RNG  = np.random.default_rng(1103)
NZ   = 400_000

# DRC's nine land-border neighbours.  Kenya (9 cases), Nigeria (1 case), France
# and Germany recorded cases in this outbreak but share no land border with DRC
# and are NOT in the CSV; DRC is the source country and never a neighbour row.
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]

# ===========================================================================
# NAMED JUDGMENT CALLS
# ===========================================================================
# --- kappa: total weekly ANY-neighbour importation hazard -------------------
# Base rate.  Uganda's last confirmed case in this outbreak was 2026-06-21
# (data/processed/uganda/numerical_data_uganda_cases.csv, spread_summary.json);
# NO land-border neighbour has reported a confirmed BDBV case between then and
# the 2026-10-31 anchor -- 132 days = 18.857 weeks -- although DRC incidence ran
# 395-650 confirmed cases a week throughout.
# Two "half events" are counted in that window, both importations that crossed
# or originated in Uganda and that UGANDA did not confirm:
#   * the Kenya index case transited Kampala by road on 2 Oct and flew out of
#     Entebbe on 3 Oct 2026 (WHO AFRO sitrep 21);
#   * Nigeria's index case travelled from Uganda to Nigeria on 3 Oct 2026 and
#     was confirmed in Abuja on 20 Oct; Africa CDC says both index patients
#     passed through Entebbe on 3 October, Swiss authorities believe she was
#     infected in Uganda in September, Uganda disputes this and WHO says the
#     source is unknown (AP/PBS 20 Oct, AP/News4JAX 23 Oct, Al Jazeera and
#     Daily Monitor 25 Oct 2026).  The dispute is why it carries 0.25, not 0.5.
#   The two half-events stay at 0.60 (cut from 0.75 at the 2026-10-27 round):
#   Uganda closed out all 60 contacts it traced around the Kenyan transit case
#   on 25 Oct 2026 with no secondary infection, and all eight Kenyan secondary
#   cases arose inside quarantine, so neither near-miss produced a confirmed
#   case in a land-border neighbour.  Inside THIS cutoff the genomic result
#   (WHO/Africa CDC, 26 Oct and 1 Nov 2026) shows Nigeria's virus almost
#   identical to Kenya's index apart from one base pair, which Africa CDC reads
#   as "a similar virus, mutual infection or a common source" -- it links the
#   two exportations to each other but still does not place a confirmed case in
#   a neighbour, so the count is unchanged.
PRIOR_A0, PRIOR_B0 = 1.2, 9.0        # Gamma prior on the weekly ANY hazard
OBS_EVENTS, OBS_WEEKS = 0.60, 18.857
# Uplift for what changed after that base period.  CUT 1.18 -> 1.10.
# UP: Nord-Ubangi (CAR border) DOUBLED from three to six confirmed cases inside
# the week, Yakoma -- directly on the Ubangi facing CAR -- appearing for the
# first time in the cumulative table on 28 Oct with three cases; the province
# still has no treatment centre and no isolation facility and a confirmed
# patient escaped from isolation at HGR Wapinda; Bas-Uele's points of entry in
# the health zones bordering Nord-Ubangi and CAR "remain to be trained" (INSP,
# 30 Oct) and its control-point reporting is 64-73%; Sud-Ubangi reappeared in
# the national alert table on 30 Oct with the lowest screening coverage of the
# country (85% against 97%), 15% of its travellers refusing screening (23.4% at
# Akula) and its Zongo control point not operational so part of its detections
# sits outside the national figures; urban transmission continues in the four
# Kisangani health zones of Tshopo, a Congo-river port hub; South Kivu notified
# bodies repatriated from Burundi at the Kavimvira crossing on 28 and 30 Oct
# with NO swab taken, and its Kavimvira, Kalundu Port and Baraka points of entry
# have no isolation device at all; traveller volumes through the monitored
# crossings rose from 286 879 (25 Oct) to 318 649 (30 Oct) across seven
# provinces.
# DOWN, and this is the larger single change: UGANDA CLOSED ITS BORDER TO
# NON-ESSENTIAL DRC TRAVEL.  Africa CDC reports on 1 Nov 2026 that non-essential
# travellers who are DRC nationals are returned to DRC through the nearest point
# of entry at their own cost; returning Ugandans with a DRC travel history
# undergo 21 days of quarantine at their own cost; travellers with a DRC travel
# history may not transit Uganda by any means including chartered flights;
# passenger locator forms are mandatory with no exemption; a no-fly list applies
# to contacts of active cases; and screening at Entebbe and at all land
# crossings has been intensified, with strengthened community and health-facility
# surveillance.  Uganda is ~77% of the modelled ANY hazard, so a measure aimed
# squarely at that corridor dominates the uplift.  Also down: Kenya's cluster has
# reported no new case up to 1 Nov; Mahagi, re-affected on 21 Oct, has reported
# nothing since and sits at five cumulative cases.
KAPPA_UPLIFT = 1.10

# --- province weekly shares of national confirmed cases --------------------
# Centre of a Dirichlet, now taken directly from INSP's own province-by-province
# daily breakdown of NEW confirmed cases for the four days 28-31 October 2026
# (data/spread-summaries/spread_summary.json, DRC country record, SitRep N(167)
# to N(170)):  Ituri 40+28+34+32 = 134, North Kivu 30+45+25+18 = 118,
# Haut-Uele 6+3+4+3 = 16, Tshopo 2+1+0+0 = 3, total 271
#   -> Ituri 0.494, North Kivu 0.435, Haut-Uele 0.059, Tshopo 0.011.
# Tshopo is carried at 0.020 rather than 0.011 because Africa CDC's report of
# 27 Oct lists Kabondo among the zones with the most new confirmed cases of the
# day (five), i.e. the four-day window understates it; Nord-Ubangi at 0.006
# because it added three cases (Yakoma) inside the week; Bas-Uele at 0.005 and
# Sud-Ubangi at 0.001 on their silent-to-sporadic recent record.
PROV_SHARE = {"Ituri": 0.480, "North Kivu": 0.430, "Haut-Uele": 0.058,
              "Tshopo": 0.020, "Bas-Uele": 0.005, "Nord Ubangi": 0.006,
              "Sud Ubangi": 0.001, "other": 0.000}
DIRICHLET_CONC = 120.0

# --- border-proximity shares: fraction of a province's weekly confirmed cases
#     arising in health zones adjoining the named neighbour's border, from the
#     active-health-zone list in data/spread-summaries/spread_summary.json.
BORDER_SHARE = {
    # Ituri cut back 0.32 -> 0.30: Mahagi (opposite Goli, 593 passengers/day) was
    # re-affected on 21 Oct but has reported NOTHING since and stands at five
    # cumulative cases, and Ituri's new confirmations of 31 Oct were at Bunia,
    # Mandima, Mambasa, Mongbwalu, Nizi, Rwampara, Lita, Rimba, Mangala, Kilo and
    # Lolwa -- inland zones -- with Aru (last case 25 Oct) and Tchomia (29 Oct)
    # the only Uganda-facing ones still active.  North Kivu stays at 0.55: Beni,
    # Oicha, Mutwanga, Mabalako, Kalunguta and Kyondo all border the Ugandan
    # axis and all were active on 29-31 Oct.
    "Uganda":                   {"Ituri": 0.30, "North Kivu": 0.55},
    # South Sudan: Haut-Uele cut 0.35 -> 0.25.  The province's two zones nearest
    # the South Sudanese border, Dungu and Gombari, are both SILENT in
    # data/spread-summaries/spread_summary.json (last confirmed cases 18 Sep and
    # 20 Aug 2026); its four active zones on 30-31 Oct are Isiro, Wamba, Pawa and
    # Rungu, all in the centre of the province.  Ituri's 0.10 is kept: Aru, the
    # zone that reaches the South Sudanese border, was still active on 25 Oct.
    "South Sudan":              {"Ituri": 0.10, "Haut-Uele": 0.25},
    # Rwanda: cut 0.08 -> 0.06.  None of North Kivu's Rwanda-facing health zones
    # is currently transmitting -- Goma's only case dates from 25 May 2026 and
    # its episode is closed, and Nyiragongo and Rutshuru have never been
    # affected.  The province's southernmost active zones, Kayna and Lubero, sit
    # roughly 100 km north of the border.  It is held above the floor because
    # Goma-Gisenyi is one of the busiest crossings in the region and because
    # North Kivu's internal axis has been moving south.
    "Rwanda":                   {"North Kivu": 0.06},
    # Nord-Ubangi raised 0.80 -> 0.85: the province's suspected case at Yakoma
    # sits directly on the Ubangi opposite CAR, and its samples must be shipped
    # to Gbadolite for analysis.
    "Central African Republic": {"Bas-Uele": 0.60, "Nord Ubangi": 0.85,
                                 "Haut-Uele": 0.08, "Sud Ubangi": 0.40, "Tshopo": 0.05},
    "Republic of the Congo":    {"Nord Ubangi": 0.15, "Sud Ubangi": 0.40, "Tshopo": 0.15},
    "Burundi":                  {},   # South Kivu silent since 2026-05-29
    "Tanzania":                 {},
    "Zambia":                   {},
    "Angola":                   {},
}
# Floor so a neighbour with no adjacent affected province still carries a
# non-zero hazard: long-range internal movement is demonstrated (the Sud-Ubangi
# case travelled South Kivu -> Ituri -> Tshopo by river; the Kenya case crossed
# Bas-Uele, Tshopo, North Kivu and Uganda; three bodies were repatriated from
# Burundi and Kinshasa to the Kavimvira crossing at Uvira on 20 Oct, none
# swabbed).
PRESSURE_FLOOR_FRAC = 0.008      # of the national weekly count

# --- relative under-ascertainment of the border provinces -------------------
# Used ONLY to apportion hazard: a province whose surveillance is largely
# non-functional contributes more TRUE border pressure per REPORTED case.
# Bas-Uele: control-point reporting 64-73% on 29-31 Oct, providers on strike or
# threatening to strike at PK12 Isiro and PK25 Koteli, and the points of entry
# of the health zones bordering Nord-Ubangi and CAR not yet trained.
# Nord-Ubangi: alert data carried as 'not available' on 29 AND 30 Oct, so the
# province contributes nothing at all to the national detection picture; no ETC
# and no isolation facility; a confirmed patient escaped at HGR Wapinda.
# Sud-Ubangi raised 2.00 -> 2.30: 15% of its travellers refused screening on
# 30 Oct (23.4% at Akula), the lowest screening coverage nationally (85% v 97%),
# its Libenge and Dongo control points did not report, point-of-entry
# completeness 60%, and cases entering through Zongo do not appear in the
# monitoring table because that control point is not operational.
# Tshopo raised 1.45 -> 1.55: an open strike of the health personnel with
# assaults on the teams (contact follow-up 73.0%, the country's lowest for three
# days running), a building of the Bafwasende treatment centre burned down on
# 30-31 Oct and two confirmed cases still absconded, no safe burial and no swab
# on 28-29 Oct, and the Kisangani laboratory in pre-stockout with two platform
# modules out of order.
ASCERT_ADJ = {"Ituri": 1.00, "North Kivu": 1.10, "Haut-Uele": 1.30, "Tshopo": 1.55,
              "Bas-Uele": 2.20, "Nord Ubangi": 2.60, "Sud Ubangi": 2.30, "other": 1.00}

# --- probability an infected traveller leaves DRC undetected ---------------
EXIT_LEAK = {"Uganda": 0.55, "Rwanda": 0.55, "South Sudan": 0.75,
             "Central African Republic": 0.95, "Republic of the Congo": 0.85,
             "Burundi": 0.70, "Tanzania": 0.70, "Zambia": 0.70, "Angola": 0.70}

# --- relative movement intensity (Uganda = 1) ------------------------------
# Only Uganda's is measured in the repo: 7 points of entry carrying 4 357
# passengers/day, every one opposite an actively transmitting health zone
# (data/raw/bdbv2026_mobility_data/.../cross_border__poe_passengers__static.csv:
# Kamango/Busunga 1 308, Mutwanga/Mpondwe 1 047, Mahagi/Goli 593, Aru/Vurra 566,
# Ariwara/Odramacaku 448, Boga/Ntoroko 264, Binza/Busanza 131).  The other eight
# are corridor judgments and are flagged as unmeasured in the write-up.
MOVEMENT = {"Uganda": 1.00, "Rwanda": 0.45, "Burundi": 0.25, "South Sudan": 0.22,
            "Republic of the Congo": 0.16, "Central African Republic": 0.14,
            "Tanzania": 0.10, "Zambia": 0.08, "Angola": 0.08}

# --- probability an importation is officially confirmed and reported -------
# Uganda raised 0.82 -> 0.86: the measures instituted after the Nigerian case
# (Africa CDC, 1 Nov 2026) add mandatory passenger locator forms with no
# exemption, 21-day quarantine of returning Ugandans with a DRC travel history,
# intensified screening at Entebbe and all land crossings and strengthened
# community and health-facility surveillance, so an importation that does occur
# is more likely to be found and confirmed.  It stays below 0.90 because the two
# October travellers who left Ugandan territory infectious were not confirmed
# there.
DETECTION = {"Uganda": 0.86, "Rwanda": 0.80, "Burundi": 0.55, "Tanzania": 0.55,
             "Zambia": 0.55, "Republic of the Congo": 0.50,
             "Central African Republic": 0.50, "Angola": 0.45, "South Sudan": 0.35}

# --- probability a confirmed importation is followed by >=1 locally acquired
#     CONFIRMED case ---------------------------------------------------------
# Uganda's own experience: 5 of 20 cases locally acquired.  Kenya's October
# cluster is the live calibration in both directions: eight secondary cases from
# a single importation (four of the nine Kenyan cases are health workers), but
# all eight tested positive while ALREADY IN QUARANTINE, so the chain stayed
# traceable; Kenya has reported no new case up to 1 Nov 2026.  Uganda cut
# 0.34 -> 0.30 because a 21-day quarantine of returnees with a DRC travel
# history catches part of an importation before it seeds onward cases.
P_ONWARD = {"Uganda": 0.30, "South Sudan": 0.40, "Central African Republic": 0.38,
            "Republic of the Congo": 0.32, "Rwanda": 0.26, "Burundi": 0.27,
            "Tanzania": 0.22, "Zambia": 0.20, "Angola": 0.20}
# probability the onward case is itself confirmed within L weeks of the import
ONWARD_CONFIRM_BY_LAG = [0.03, 0.20, 0.50, 0.72]

# --- dependence between neighbours ----------------------------------------
SHARED_FACTOR_LOG_SD = 0.45

# --- formal entry restrictions in force at the cutoff ----------------------
# Multiplies the movement term.  It is the EFFECTIVE movement of a potentially
# infectious traveller across the border, not total traffic.  Uganda 0.70: the
# 1 November package (above) turns back non-essential DRC nationals, bars
# transit and quarantines returnees, which removes a large part of the
# discretionary flow across seven points of entry carrying 4 357 passengers/day.
# It is 0.70 rather than lower because the measures apply at FORMAL crossings
# and the documented failure mode of this outbreak is informal movement: the
# Kenya index case crossed Uganda by road undetected on 2 October under
# screening that was already in place, and Sud-Ubangi records 15% of travellers
# simply refusing screening.  No other neighbour has announced an equivalent
# measure inside the cutoff, so all eight carry 1.00.
ENTRY_RESTRICTION = {"Uganda": 0.70, "Rwanda": 1.00, "Burundi": 1.00,
                     "South Sudan": 1.00, "Republic of the Congo": 1.00,
                     "Central African Republic": 1.00, "Tanzania": 1.00,
                     "Zambia": 1.00, "Angola": 1.00}

# --- gravity exponents -----------------------------------------------------
# Importation flows scale SUB-linearly with the mass terms.  Without this,
# multiplying four factors that all favour Uganda puts ~93% of the hazard on one
# neighbour, contradicting WHO's 16 Aug 2026 assessment that CAR is at
# "particularly high risk of importation, together with Uganda and South Sudan".
ALPHA_PRESSURE = 0.65
BETA_MOVEMENT  = 0.75


def main():
    fit = json.load(open(FIT))
    weekly_cases = fit["weekly_cases"][-1][1]        # 503 confirmed, week to 2026-10-31
    kappa = KAPPA_UPLIFT * (PRIOR_A0 + OBS_EVENTS) / (PRIOR_B0 + OBS_WEEKS)

    provs = list(PROV_SHARE)
    alpha = np.array([PROV_SHARE[p] for p in provs]) * DIRICHLET_CONC
    shares = RNG.dirichlet(alpha, size=NZ)
    pidx = {p: i for i, p in enumerate(provs)}

    pressure = np.zeros((NZ, len(NEIGHBOURS)))
    for j, nb in enumerate(NEIGHBOURS):
        acc = np.zeros(NZ)
        for p, f in BORDER_SHARE[nb].items():
            acc += shares[:, pidx[p]] * f * ASCERT_ADJ[p]
        pressure[:, j] = weekly_cases * np.maximum(acc, PRESSURE_FLOOR_FRAC)

    move_eff = np.array([MOVEMENT[n] * ENTRY_RESTRICTION[n] for n in NEIGHBOURS])
    raw = (pressure ** ALPHA_PRESSURE
           * (move_eff[None, :] ** BETA_MOVEMENT)
           * np.array([DETECTION[n] for n in NEIGHBOURS])[None, :]
           * np.array([EXIT_LEAK[n] for n in NEIGHBOURS])[None, :])
    lam = kappa * raw / raw.sum(axis=1, keepdims=True)

    zeta = np.exp(RNG.normal(0.0, SHARED_FACTOR_LOG_SD, NZ) - 0.5 * SHARED_FACTOR_LOG_SD ** 2)
    lam_z = lam * zeta[:, None]

    nK = 4
    p_imp = np.zeros((NZ, len(NEIGHBOURS), nK))
    p_loc = np.zeros((NZ, len(NEIGHBOURS), nK))
    onward = np.array([P_ONWARD[n] for n in NEIGHBOURS])[None, :]
    for k in range(nK):
        p_imp[:, :, k] = 1.0 - np.exp(-lam_z * (k + 1))
        acc = np.zeros((NZ, len(NEIGHBOURS)))
        for j in range(k + 1):
            first_in_j = np.exp(-lam_z * j) * (1.0 - np.exp(-lam_z))
            acc += first_in_j * onward * ONWARD_CONFIRM_BY_LAG[k - j]
        p_loc[:, :, k] = np.minimum(acc, p_imp[:, :, k])

    out = {"kappa_weekly_any": kappa, "weekly_cases_anchor": weekly_cases,
           "anchor_date": fit["anchor_date"], "neighbours": NEIGHBOURS,
           "lambda_weekly_mean": lam.mean(axis=0).tolist(),
           "pressure_mean": pressure.mean(axis=0).tolist(),
           "probs": {}, "any": {}}
    for j, nb in enumerate(NEIGHBOURS):
        out["probs"][nb] = {
            "imported_case":      [round(float(p_imp[:, j, k].mean()), 3) for k in range(nK)],
            "local_transmission": [round(float(p_loc[:, j, k].mean()), 3) for k in range(nK)],
        }
    for ev, P in (("imported_case", p_imp), ("local_transmission", p_loc)):
        out["any"][ev] = [round(float((1.0 - np.prod(1.0 - P[:, :, k], axis=1)).mean()), 3)
                          for k in range(nK)]
        out[f"bound_max_{ev}"] = [round(max(out["probs"][n][ev][k] for n in NEIGHBOURS), 3)
                                  for k in range(nK)]
        out[f"bound_sum_{ev}"] = [round(min(1.0, sum(out["probs"][n][ev][k] for n in NEIGHBOURS)), 3)
                                  for k in range(nK)]
    out["entry_restriction"] = ENTRY_RESTRICTION
    out["move_eff"] = {n: float(MOVEMENT[n] * ENTRY_RESTRICTION[n]) for n in NEIGHBOURS}
    out["params"] = {k: v for k, v in globals().items()
                     if k.isupper() and isinstance(v, (int, float))}
    json.dump(out, open(OUT, "w"), indent=1)

    print("weekly confirmed cases at the anchor:", weekly_cases)
    print("kappa (total weekly ANY hazard) = %.5f  -> 4-week ANY (independent) %.3f"
          % (kappa, 1 - math.exp(-4 * kappa)))
    print("\n%-28s %-9s %-9s %s" % ("neighbour", "pressure", "lam/wk", "imported +1..+4 | local +1..+4"))
    for j, nb in enumerate(NEIGHBOURS):
        print("%-28s %-9.1f %-9.4f %s | %s"
              % (nb, out["pressure_mean"][j], out["lambda_weekly_mean"][j],
                 out["probs"][nb]["imported_case"], out["probs"][nb]["local_transmission"]))
    print("\nANY_NEIGHBOUR imported", out["any"]["imported_case"])
    print("  bounds  max", out["bound_max_imported_case"], " sum", out["bound_sum_imported_case"])
    print("ANY_NEIGHBOUR local   ", out["any"]["local_transmission"])
    print("  bounds  max", out["bound_max_local_transmission"], " sum", out["bound_sum_local_transmission"])


if __name__ == "__main__":
    main()
