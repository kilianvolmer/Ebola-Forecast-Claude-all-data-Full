#!/usr/bin/env python3
"""
2026-11-10 combined forecast -- deliverable 3.3: cross-border spillover from DRC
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

Writes reasoning/code/2026-11-10_all-forecast-full_spread.json
"""
import json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_fit.json"
OUT  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_spread.json"
RNG  = np.random.default_rng(1110)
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
# (data/processed/uganda/numerical_data_uganda_cases.csv, cumulative still 20;
# data/spread-summaries/spread_summary.json, status "ended" since 2026-07-28).
# NO land-border neighbour has reported a confirmed BDBV case between then and
# the 2026-11-07 anchor -- 139 days = 19.857 weeks -- while DRC ran 395-651
# confirmed cases a week throughout (mean 497.2/week over that stretch).
# Two "half events" remain in that window, both importations that crossed or
# originated in Uganda and that UGANDA did not confirm: the Kenya index case
# (transited Kampala by road 2 Oct, flew out of Entebbe 3 Oct) and Nigeria's
# index case (travelled from Uganda 3 Oct, confirmed in Abuja 20 Oct, since
# medevaced to Switzerland).  Genomic sequencing reported by WHO and Africa CDC
# shows the two viruses almost identical apart from one base pair, which links
# the two exportations to each other but still places no confirmed case in a
# land-border neighbour.  Nothing in the past week changes the count: ECDC's
# event 2026-EIP-00026 updates of 6 and 9 November 2026 report Kenya still at
# nine confirmed cases with its last case on 20 October and Nigeria still at
# one, and record a NEW exportation -- a confirmed frontline worker from
# Butembo medevaced by private jet from Bunia to the UNITED KINGDOM on
# 5-6 November (INSP SitReps N(175), N(176)) -- but the United Kingdom, like
# Kenya, Nigeria, Switzerland, France and Germany, shares no land border with
# DRC and is therefore in no row of this CSV.
PRIOR_A0, PRIOR_B0 = 1.2, 9.0        # Gamma prior on the weekly ANY hazard
OBS_EVENTS, OBS_WEEKS = 0.60, 19.857
# NEW THIS ROUND -- kappa is scaled with DRC incidence.  Because the hazard is
# allocated across neighbours by a NORMALISED share, the national weekly count
# cancels out of the allocation entirely and enters only through kappa.  The
# previous round noted this as an approximation; it is now made explicit, since
# the national count has fallen 503 -> 453 and the base rate was accumulated at
# a mean of 497.2 confirmed cases a week.  The scaling uses the same sub-linear
# exponent as the allocation, so a 9% fall in weekly cases is a 5.9% fall in
# the hazard.
KAPPA_BASERATE_MEAN_WEEKLY_CASES = 497.2
# Uplift for what changed after the base period.  KEPT at 1.10.
# UP: Nord-Ubangi's Yakoma health zone -- directly on the Ubangi facing CAR --
# notified a confirmed case on 6 November (INSP SitRep N(176)), its first since
# the zone entered the affected list on 28 October, in a province with no
# treatment centre and no isolation facility; Mahagi (Ituri), the zone opposite
# the Ugandan crossing at Goli, notified a new case on 4 November after a
# reported interval without confirmed cases (SitRep N(174)); the body of a
# 37-year-old man COMING FROM ARUA, UGANDA was intercepted at the Sans Plainte
# point of control (Ariwara) on 4 November, i.e. cross-border movement of
# potentially infectious material is still occurring in both directions despite
# the Ugandan measures; the point-of-entry network degraded further (the
# Magambe point of control in Haut-Uele at a standstill from 1 November because
# of the providers' strike with five of the province's 12 points of control not
# reporting, Bas-Uele point-of-entry completeness 45-59%, South Kivu 56% with
# the Kavimvira, Kalundu Port and Baraka crossings still having no isolation
# device and the only body notified at Kavimvira on 4 November not swabbed,
# 620 travellers -- 3.9% -- refusing screening in Haut-Uele on 5 November with
# a 36% refusal rate at Bangwene); national alert yield at the crossings fell to
# four to nine alerts a day for 256 000-324 000 travellers.
# DOWN: Uganda's border package of 1 November remains in force (ECDC, 9 Nov
# 2026: port-of-entry screening and "temporary travel bans to and from DRC");
# Kenya's cluster is closing out (five discharged 3 Nov, 46 contacts completed
# quarantine); Nigeria's 62 contacts are clearing; South Sudan has targeted
# temperature screening and health declaration forms at Juba and key entry
# points and Rwanda reinforced screening at its land crossings and at Kigali
# airport (ECDC, 3 and 9 Nov 2026); and the DRC incidence fall is now carried
# explicitly by KAPPA_BASERATE_MEAN_WEEKLY_CASES above rather than hidden here.
KAPPA_UPLIFT = 1.10

# --- province weekly shares of national confirmed cases --------------------
# Centre of a Dirichlet, taken from INSP's own province-by-province daily
# breakdown of NEW confirmed cases for the five days 3-7 November 2026
# (data/spread-summaries/spread_summary.json, DRC country record, SitReps
# N(173) to N(177)):
#   Ituri 23+30+28+47+24 = 152, North Kivu 36+36+32+24+12 = 140,
#   Haut-Uele 3+6+1+4+5 = 19, Tshopo 0+1+1+0+0 = 2, Nord-Ubangi 0+0+0+1+0 = 1,
#   total 314  ->  Ituri 0.484, North Kivu 0.446, Haut-Uele 0.061,
#                  Tshopo 0.006, Nord-Ubangi 0.003.
# The epicentre moved WITHIN the week: North Kivu carried 58.1% of the new
# confirmations on 3 November and 51.6% on 5 November, then Ituri took 61.8% on
# 6 November and 58.5% on 7 November.  Tshopo is carried at 0.012 rather than
# its reported 0.006 because the province is in a partial reporting blackout --
# Bafwasende's response activities are stopped for insecurity and its contact
# data are unavailable, contact follow-up ran 46-52%, and seven bodies went
# unswabbed on 3 November -- so its reported share understates it.  Nord-Ubangi
# is carried at 0.006 (Yakoma reported on 6 November), Bas-Uele at 0.004 and
# Sud-Ubangi at 0.001 on their silent-to-sporadic recent record; WHO's external
# situation report 24 records Bas-Uele, South Kivu and Sud-Ubangi with no
# confirmed case in the 21 days to 1 November.
PROV_SHARE = {"Ituri": 0.475, "North Kivu": 0.442, "Haut-Uele": 0.060,
              "Tshopo": 0.012, "Bas-Uele": 0.004, "Nord Ubangi": 0.006,
              "Sud Ubangi": 0.001, "other": 0.000}
DIRICHLET_CONC = 120.0

# --- border-proximity shares: fraction of a province's weekly confirmed cases
#     arising in health zones adjoining the named neighbour's border, from the
#     active-health-zone list in data/spread-summaries/spread_summary.json.
BORDER_SHARE = {
    # Ituri RAISED back 0.30 -> 0.32: Mahagi, the zone opposite the Ugandan
    # crossing at Goli (593 passengers/day, the third busiest in the measured
    # table), notified a NEW confirmed case on 4 November after a reported
    # interval without one (INSP SitRep N(174)), and on the same day a body
    # coming from Arua in Uganda was intercepted at the Sans Plainte point of
    # control in Ariwara -- the Uganda-facing axis is live again.  North Kivu
    # stays at 0.55: Beni, Oicha, Mutwanga, Mabalako, Kalunguta and Kyondo all
    # border the Ugandan axis, North Kivu carried 44.6% of the week's
    # province-attributed confirmations, and the ADF attack of 5-6 November
    # that emptied an observation site of high-risk contacts was in Beni
    # territory itself.
    "Uganda":                   {"Ituri": 0.32, "North Kivu": 0.55},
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
# RAISED this round for the three provinces whose surveillance degraded most:
#  Tshopo 1.55 -> 1.75: contact follow-up 46.1% (5 Nov) and 52.0% (6 Nov), the
#    lowest in the country, with Bafwasende's data unavailable because its
#    response activities are STOPPED for insecurity; young people invaded the
#    Meteo treatment centre at Kabondo on 4 November to seize a body by force
#    and tried again at Bafwasende on 5 November, burning a community relay's
#    house; seven bodies went unswabbed on 3 November.
#  Haut-Uele 1.30 -> 1.45: the providers' strike halted the Magambe point of
#    control from 1 November and it was still stopped on 5 November, only nine
#    of the province's 12 points of control reported, 620 travellers (3.9%)
#    refused screening on 5 November with a 36% refusal rate at Bangwene, no
#    infection-prevention ring could be opened at Isiro on 4 or 5 November
#    because of community resistance, and only four of seven health zones
#    transmitted their infection-prevention data.
#  North Kivu 1.10 -> 1.15: contact follow-up 73.4% on 6 November with none of
#    Kayna's 141, Vuhovi's 587 or Lubero's 301 contacts seen on the days INSP
#    names them, an ADF attack emptying an observation site of high-risk
#    contacts in Beni territory on the night of 5-6 November, and the Butuhe
#    point of control still closed since 26 September.
# Bas-Uele, Nord-Ubangi and Sud-Ubangi are unchanged: Bas-Uele point-of-entry
# completeness 45-59% with five Viadana control points struck on 3 November and
# 47 suspected cases isolated in ordinary health establishments; Nord-Ubangi
# with no treatment centre and no isolation facility; Sud-Ubangi with the Zongo
# control point still not operational.
ASCERT_ADJ = {"Ituri": 1.00, "North Kivu": 1.15, "Haut-Uele": 1.45, "Tshopo": 1.75,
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
    weekly_cases = fit["weekly_cases"][-1][1]        # 453 confirmed, week to 2026-11-07
    kappa_raw = (PRIOR_A0 + OBS_EVENTS) / (PRIOR_B0 + OBS_WEEKS)
    inc_scale = (weekly_cases / KAPPA_BASERATE_MEAN_WEEKLY_CASES) ** ALPHA_PRESSURE
    kappa = KAPPA_UPLIFT * kappa_raw * inc_scale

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

    out = {"kappa_weekly_any": kappa, "kappa_raw": kappa_raw,
           "kappa_incidence_scale": inc_scale, "weekly_cases_anchor": weekly_cases,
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
    print("kappa_raw %.5f  x uplift %.2f  x incidence scale %.4f  = kappa %.5f"
          "  -> 4-week ANY (independent, no shared factor) %.3f"
          % (kappa_raw, KAPPA_UPLIFT, inc_scale, kappa, 1 - math.exp(-4 * kappa)))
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
