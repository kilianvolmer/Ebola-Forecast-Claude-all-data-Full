#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border spillover forecast, BDBV 2026 (DRC -> land neighbours).

forecast_date : 2026-08-18  (run context)
anchor_date   : 2026-08-15  (INSP SitRep N deg 093, reporting day 15 Aug 2026:
                             4,945 cumulative confirmed / 2,325 confirmed deaths)

ANCHOR
------
data/processed/DRC_numerical_data_daily.csv carries 4945 confirmed on the row
labelled 2026-08-15, and its metadata (`insp_fallback`) records
  date 2026-08-15, values 4945 / 2325 / 1040,
  post_url https://insp.cd/sitrep-n093-mvebdb-15-08-2026/
data/spread-summaries/spread_summary.json (DRC country record) attributes exactly
those figures to "INSP's situation report N deg 093 for the reporting day of
15 August 2026" and sets the DRC record's last_confirmed_case_date to 2026-08-15.
CSV row date and INSP reporting day therefore agree this week (unlike the 2026-08-11
run, where the 4,209 figure sat on a row labelled 2026-08-08 but belonged to the
7 August reporting day).

Two data-quality flags in the same CSV, handled explicitly and not used:
  * rows 2026-08-12 / 13 / 14 carry the DEATH cumulative in the `recovered` column
    (2184 / 2214 / 2272, which match INSP N deg 090-092 exactly) and an unidentified
    value in the `deaths` column (634 / 749 / 777).  Only the confirmed-case column
    of those rows is used, and it matches INSP (4665 / 4727 / 4843).
  * the row labelled 2026-08-06 (5 / 53 / 3 / 4 / 2) is a mis-parsed INSP grid of
    24-hour increments (metadata `insp_gap_fallbacks`); not used anywhere.
  * the row labelled 2026-08-08 carries 4209, which is the 7 August reporting-day
    figure; INSP N deg 086 for 8 August gives 4,294.  Not used anywhere.

SOURCE COUNTRY SET  --  DRC only
--------------------------------
Uganda's Ministry of Health declared its outbreak OVER on 28 July 2026 and it has
stayed over through the newest in-repo record (Africa CDC executive brief No. 83,
reporting date 8 August 2026):
  * data/spread-summaries/spread_summary.json, Uganda country record, status
    "ended", last confirmed case 2026-06-21.
  * data/web_research/flexible_summary.json #50 -- WHO Disease Outbreak News DON614
    (1 Aug 2026) and DON615 (14 Aug 2026): WHO monitoring continues for 42 days from
    Uganda's outbreak end declaration date of 28 July 2026.
  * data/processed/uganda/numerical_data_uganda_numerical_values.csv (2026-07-28):
    0 current admissions, 0 active contacts, 831/831 contacts completed follow-up.
Uganda therefore stays a TARGET, not a source: any further confirmed case there is a
re-introduction, i.e. exactly the `imported_case` event.  Kenya has no DRC land
border but is retained as a second-order neighbour via the Uganda transit corridor
(structural prior, flagged in the reasoning file).

MODEL  --  force-of-importation survival model with an effective-distance kernel
------------------------------------------------------------------------------
For neighbour j the weekly hazard of a FIRST laboratory-confirmed importation is

    lambda_j = kappa * alpha_j * [ (1-phi) * L_j/L_UGA_cal
                                   + phi * (A_tot/A_tot_cal) * H_j/H_UGA ]

  L_j  land channel, effective distance with gateway-throughput catchment
       normalisation and a per-province EXIT-CONTROL multiplier:
           L_j = sum_z chi_prov(z) * A_z * sum_{g in gates_j} s_g*exp(-T(z,g)/tau)/D_g
           D_g = sum over ALL 519 DRC health zones z' of exp(-T(z',g)/tau)
       A_z  = confirmed cases in zone z in the 21 days to the anchor (build below)
       T    = OSRM road travel time in minutes (in-repo matrix, retrieved 2026-03-17)
       s_g  = gateway crossing volume; OBSERVED for Uganda, structural prior elsewhere
       chi  = exit-control multiplier by province of origin
  H_j  hub / long-range channel (regional trunk road + air + river), structural prior
  alpha_j = ascertainment multiplier (P(importation detected AND confirmed))
  phi = share of the Uganda hazard carried by the hub channel at calibration

CALIBRATION of kappa
--------------------
Uganda has detected NO importation since its last confirmed case on 21 June 2026
(data/processed/uganda/numerical_data_uganda_cases.csv) -- 55 days = 7.857 weeks to
the anchor.  Jeffreys Gamma(0.5, 7.857) posterior mean window-average weekly hazard
= 0.5/7.857 = 0.0636/wk.  kappa is solved so that lambda_UGANDA on a reconstructed
window-average profile equals that.  Forward hazards are evaluated on the ANCHOR zone
profile, so the shift of weight into North Kivu and Haut-Uele acts endogenously.

CURRENT-LEVEL FORWARD SCALING (new this week)
--------------------------------------------
A_z is measured over the 21 days to the anchor.  That window's mean weekly rate
(1,745/3 = 582 confirmed/wk) trails a still-growing epidemic by about ten days, so
using it as the forward level biases every hazard DOWN.  The forward activity LEVEL is
therefore refreshed to the most recent weekly rate from the same in-repo daily series,
(4,945 - 4,381)/6 x 7 = 658 confirmed/wk (INSP cross-check via spread_summary.json:
(4,945 - 4,294)/7 x 7 = 651/wk from N deg 086 for 8 Aug), i.e. a growth factor of
1.131 applied to both channels; the 21-day window still supplies the zone COMPOSITION.
This raises the forward/calibration activity ratio from 1.17 to 1.33.  The unscaled
variant and a variant scaled to the in-repo sibling case forecast
(forecasts/numbers/2026-08-18_full.csv, mean +1..+4 weekly median 812/wk) are both
printed at the end of the run.

CROSS-CHECK / BLEND: Chamla, Belizaire, Co, Jinadu, Mamadu, Atagbaza (WHO), Lancet
Infect Dis, 25 Jun 2026, doi:10.1016/S1473-3099(26)00320-8 (in-repo
data/web_research/flexible_summary.json #5): 12-week importation probabilities
Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%.  Blended in log space.

LOCAL TRANSMISSION
------------------
P_local_j(k) = 1 - prod_{i<=k} ( 1 - h_j * q_j * f(k-i) )
q_j = P(>=1 secondary case | one detected introduction).  For a negative-binomial
offspring distribution P(>=1 secondary) = 1 - (1 + R/k)^(-k).  THIS WEEK the
dispersion parameter is taken from the Ebola-specific empirical estimate
k = 0.18 (95% CI 0.10-0.26) of Althaus CL, "Ebola superspreading", Lancet Infect Dis
2015;15(5):507-508 (fitted to the Faye et al. Guinea transmission trees, 152
individuals, 72% of whom generated no further case), rather than the k = 0.5 used in
the 2026-08-11 run.  With k = 0.18 the interval is
    R = 0.3 (immediate isolation)      -> q = 0.162
    R = 2.9 (delayed recognition)      -> q = 0.400
using the R values of Toth, Gundlapalli, Khader, Pettey, Rubin, Adler & Samore,
"Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and
Delayed Transmission Control", Emerg Infect Dis 21(8), Aug 2015.  q_j is placed in
[0.162, 0.400] by readiness.  The revision is downward and is corroborated by the
realised in-repo record: ~18 detected introductions of infected people in this
outbreak (Uganda 15, Germany 2 medevacs, France 1; the Czech transfer was a contact and
the UK evacuation an asymptomatic precaution, neither a confirmed case) have produced
onward transmission in essentially one chain (Uganda's 5 locally acquired cases, 4 of
them health workers of the facility that admitted case 1) -- an empirical
per-introduction rate of roughly 0.05-0.20.

f(d) = P(the onward generation is confirmed within d further weeks) =
[0.05, 0.35, 0.72, 0.90], from BDBV mean incubation 6.3 days (in-repo
flexible_summary #22) plus the 10-16 day average inter-case interval (US CDC MMWR,
11 Jun 2026, in-repo flexible_summary #49).

METHOD REFERENCES (web; method only -- no current-outbreak figure taken online)
  * Iannelli, Koher, Brockmann et al., "Inferring country-specific import risk of
    diseases from the world air transportation network", PLOS Comput Biol
    20(1):e1011775 -- effective-distance import-risk framework and the
    fixed-throughput exit probability that motivates the catchment normalisation D_g.
  * Althaus CL, "Ebola superspreading", Lancet Infect Dis 2015;15(5):507-508 -- the
    Ebola offspring-distribution dispersion parameter k = 0.18 used for q_j.
  * Toth et al., Emerg Infect Dis 21(8), Aug 2015 -- R0/Rc scenarios for a single
    Ebola introduction with immediate vs delayed transmission control.
  * ECDC DRC/Uganda Ebola page and CDC MMWR 68(50) -- the 2018-2020 Nord-Kivu
    exportation record used as the historical low-end reality check.

ANY_NEIGHBOUR = 1 - prod_j (1 - p_j) under an explicit approximate-independence
assumption, clipped into [max_j p_j, sum_j p_j] of the published rows.
"""

import csv
import datetime
import math
import os
from functools import reduce

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OSRM = os.path.join(
    REPO, "data/raw/bdbv2026_mobility_data/data/osrm/processed/"
          "osrm__travel_time__static.matrix.csv")
POE = os.path.join(
    REPO, "data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/"
          "cross_border__poe_passengers__static.csv")
DRC_TS = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
OUT_CSV = os.path.join(REPO, "forecasts/spread/2026-08-18_full.csv")

FORECAST_DATE = datetime.date(2026, 8, 18)
ANCHOR_DATE = datetime.date(2026, 8, 15)
UGA_LAST_CASE = datetime.date(2026, 6, 21)
SOURCE_COUNTRIES = "DRC"
# Weekly reporting week-endings are Sundays: WHO weekly external situation report 12
# has "data as of 2 August 2026" and report 11 "as of 26 July 2026" - both Sundays
# (data/spread-summaries/spread_summary.json).  The next four Sundays on/after
# forecast_date 2026-08-18 (a Tuesday):
HORIZON_DATES = [datetime.date(2026, 8, 23), datetime.date(2026, 8, 30),
                 datetime.date(2026, 9, 6), datetime.date(2026, 9, 13)]

TAU = 450.0        # effective-distance decay, minutes of road travel time
PHI = 0.50         # share of the Uganda hazard from the hub channel at calibration
F = [0.05, 0.35, 0.72, 0.90]

# ---------------------------------------------------------------------------
# 1.  A_z : confirmed cases per DRC health zone in the 21 days to the anchor
#     (2026-07-26 .. 2026-08-15).
#
#     (a) PROVINCE TOTALS are now built DIRECTLY from INSP provincial cumulatives
#         recorded in data/spread-summaries/spread_summary.json, which removes the
#         window-roll-forward approximation used in the 2026-08-11 run:
#             prov 21-day = cumulative(15 Aug) - cumulative(25 Jul)
#         cumulative(15 Aug), INSP SitRep N deg 093: Ituri 4,194 | North Kivu 596 |
#             Haut-Uele 138 | Tshopo 13 | Bas Uele 1 | South Kivu 1
#         cumulative(25 Jul): North Kivu 306 (= 314 on 26 Jul minus the 8 new cases
#             of that day), Haut-Uele 38 (= 39 minus 1), Tshopo 5, South Kivu 1,
#             Bas Uele 0; Ituri 2,850 as the residual against the national 3,200 of
#             25 Jul in data/processed/DRC_numerical_data_daily.csv.
#         The six provincial differences sum to 1,743 against the national
#         4,945 - 3,200 = 1,745 (the 2-unit gap is the North Kivu over-count that
#         INSP corrected on 4 August); the profile is rescaled to 1,745.
#
#     (b) WITHIN-PROVINCE COMPOSITION is a weighted blend of
#         - WHO weekly external situation report 12 health-zone table, "data as of
#           2 August 2026" (21-day counts 13 Jul - 2 Aug), as transcribed per zone in
#           spread_summary.json.  Weight = the 26 Jul - 2 Aug share of the window's
#           case mass, 602/1745 = 0.345 (602 = 3,802 - 3,200 from the daily series).
#         - INSP zone-level daily breakdowns for 3-15 Aug 2026 (below).  Weight 0.655.
#         Tshopo and Bas Uele are small enough to enumerate in full, so they use the
#         INSP enumeration alone.
# ---------------------------------------------------------------------------
PROV_CUM_ANCHOR = {"Ituri": 4194, "North Kivu": 596, "Haut-Uele": 138,
                   "Tshopo": 13, "Bas Uele": 1, "South Kivu": 1}
PROV_CUM_0725 = {"Ituri": 2850, "North Kivu": 306, "Haut-Uele": 38,
                 "Tshopo": 5, "Bas Uele": 0, "South Kivu": 1}

# WHO SitRep 12 health-zone 21-day counts (13 Jul - 2 Aug 2026).
WHO12_21D = {
    "Ituri": {
        "Bunia": 380, "Rwampara": 250, "Nizi": 271, "Mongbwalu": 216, "Lita": 82,
        "Nia Nia": 68, "Mangala": 55, "Bambu": 33, "Fataki": 30, "Tchomia": 24,
        "Kilo": 20, "Nyankunde": 16, "Damas": 13, "Adja": 11, "Komanda": 10,
        "Mandima": 8, "Drodro": 6, "Ariwara": 6, "Mambasa": 5, "Rimba": 5,
        "Lolwa": 5, "Aungba": 4, "Mahagi": 4, "Aru": 2, "Logo": 2,
        "Gety": 0, "Boga": 0, "Kambala": 0,
    },
    "North Kivu": {
        "Katwa": 110, "Butembo": 41, "Beni": 33, "Musienene": 32, "Kyondo": 6,
        "Kalunguta": 5, "Masereka": 2, "Oicha": 1, "Lubero": 1, "Vuhovi": 1,
        "Goma": 0, "Mabalako": 0,
    },
    "Haut-Uele": {
        "Isiro": 18, "Boma Mangbetu": 11, "Pawa": 9, "Wamba": 8, "Rungu": 1,
        "Gombari": 0,
    },
}

# INSP zone-level confirmations 3-15 Aug 2026, from spread_summary.json.
# Ituri: the three reporting days with a complete per-zone breakdown (12, 13 and
# 15 Aug, 197 cases), plus the border-belt confirmations individually recorded in the
# zone records on days without a full breakdown (Logo 3 Aug; Aru and Gety 5 Aug;
# Aru and Tchomia 9 Aug; Aungba and Gety 14 Aug).  The 11 Aug report names ten Ituri
# zones without per-zone counts and is deliberately NOT allocated.
INSP_AUG = {
    "Ituri": {
        "Bunia": 23 + 5 + 41, "Rwampara": 18 + 5 + 11, "Nizi": 7 + 4 + 10,
        "Nia Nia": 5 + 5 + 3, "Fataki": 4 + 3 + 1, "Lolwa": 3 + 1,
        "Mangala": 2 + 15, "Mongbwalu": 2 + 1, "Damas": 1, "Drodro": 1,
        "Nyankunde": 1 + 2, "Bambu": 11, "Mandima": 3 + 1, "Kilo": 1,
        "Komanda": 1 + 3, "Mambasa": 1, "Lita": 1,
        "Tchomia": 1 + 2,        # 13 Aug (full breakdown) + 9 Aug (zone record)
        "Aru": 1 + 1,            # 5 Aug + 9 Aug
        "Gety": 1 + 2,           # 5 Aug + 14 Aug
        "Logo": 1,               # 3 Aug
        "Aungba": 1,             # 14 Aug
        "Mahagi": 0, "Ariwara": 0, "Adja": 0, "Rimba": 0, "Boga": 0, "Kambala": 0,
    },
    "North Kivu": {   # 5, 12, 13 and 15 Aug per-zone breakdowns (60 cases)
        "Katwa": 8 + 13 + 12 + 5, "Beni": 1 + 5 + 1 + 1, "Butembo": 2 + 1 + 1,
        "Musienene": 2 + 2 + 1 + 1, "Kyondo": 1, "Mabalako": 1, "Vuhovi": 1,
        "Kalunguta": 1, "Masereka": 0, "Oicha": 0, "Lubero": 0, "Goma": 0,
    },
    "Haut-Uele": {    # 5, 9, 11, 12, 13, 14 and 15 Aug per-zone breakdowns (49 cases)
        "Isiro": 1 + 1 + 2 + 4 + 2 + 3, "Wamba": 14 + 12, "Pawa": 3 + 2,
        "Boma Mangbetu": 2 + 2, "Gombari": 1, "Rungu": 0,
    },
    # Tshopo: full enumeration of the 26 Jul - 15 Aug window.  Kabondo 27 Jul (WHO
    # SitRep 12 date of last case) and 12 Aug; Wanie-Rukula 29 Jul; Bafwasende 5 Aug
    # plus the unnamed provincial case of 6 Aug (assigned to Bafwasende, the province's
    # then-active zone -- stated approximation, 1 case); Tshopo health zone 13 Aug;
    # Makiso-Kisangani 14 Aug; Mangobo +1 in the 15 Aug cumulative table.
    "Tshopo": {"Kabondo": 2, "Wanierukula": 1, "Bafwasende": 2,
               "Tshopo": 1, "Makiso Kisangani": 1, "Mangobo": 1,
               "Lubunga (Tshopo)": 0},
    # Bas Uele: Buta, 1 confirmed case (INSP N deg 090, 12 Aug 2026, onset 1 Aug).
    "Bas Uele": {"Buta": 1},
}
FULL_ENUM = {"Tshopo", "Bas Uele"}          # provinces using INSP_AUG alone
W_WHO = 602.0 / 1745.0                       # 26 Jul - 2 Aug share of the window

# Exit-control multiplier by province of origin.  Direction evidenced by the
# point-of-entry/point-of-control activation gap and the alert-reporting gap at the
# anchor (INSP N deg 093, 15 Aug 2026, and npi_summary.json #13 / context_summary.json
# #150, #156, #186):
#   Ituri 60/60, North Kivu 18/18, South Kivu 9/9 activated (100%);
#   Tshopo 7/20 (35.0%), completeness 57.1%, NO alert data transmitted 13-15 Aug;
#   Haut-Uele 10/38 (26.3%), no alert notified at its points of entry on 14 Aug, a
#     providers' strike deprived six of its points of control of reporting on 15 Aug,
#     contact follow-up 61.6-61.8% (weakest of the provinces);
#   Bas Uele: every alert indicator "not available" since it became affected, and it
#     does not appear in the point-of-entry table at all.
# MAGNITUDE is a structural prior, kept deliberately modest because point-of-entry
# screening detects very little anywhere (9 alerts nationally on 15 Aug).
CHI = {"Ituri": 1.00, "North Kivu": 1.00, "South Kivu": 1.00,
       "Haut-Uele": 1.25, "Tshopo": 1.15, "Bas Uele": 1.35}

# Zones already affected on/before 2026-07-19 (the midpoint of the Uganda
# zero-importation calibration window 2026-06-22 .. 2026-08-15); first_case_date
# <= 2026-07-19 in spread_summary.json, plus zones with a null first_case_date that
# were demonstrably active well before that date.  Used ONLY to rebuild the
# calibration-window profile.
AFFECTED_BY_20260719 = {
    "Bunia", "Rwampara", "Mongbwalu", "Nizi", "Lita", "Nia Nia", "Mangala",
    "Bambu", "Tchomia", "Nyankunde", "Fataki", "Mambasa", "Damas", "Mandima",
    "Drodro", "Komanda", "Kilo", "Lolwa", "Logo", "Rimba", "Aru", "Boga",
    "Kambala", "Aungba", "Ariwara", "Mahagi", "Adja",
    "Katwa", "Butembo", "Musienene", "Beni", "Kyondo", "Oicha", "Masereka",
    "Kalunguta", "Goma",
    "Wamba", "Isiro", "Pawa", "Boma Mangbetu",
    "Makiso Kisangani", "Lubunga (Tshopo)", "Mangobo",
}

# ---------------------------------------------------------------------------
# 2.  Border gateways.  s_g in mean daily passengers.
#     Uganda: OBSERVED (cross_border__poe_passengers__static.csv, Imperial College
#     MRC GIDA 18 May 2026), asserted against the file below.
#     All others: STRUCTURAL PRIOR on the same scale, UNCHANGED since the 2026-08-04
#     run so that week-on-week movement is driven by the epidemiology.
# ---------------------------------------------------------------------------
GATES = {
    "Uganda": {
        "Kamango": 1308, "Mutwanga": 1047, "Mahagi": 593, "Aru": 566,
        "Ariwara": 448, "Boga": 264, "Binza": 131, "Tchomia": 150,
    },
    "South Sudan": {
        "Aba": 300, "Aru": 250, "Ariwara": 200, "Faradje": 150,
        "Dungu": 80, "Doruma": 50,
    },
    "Rwanda": {"Goma": 3000, "Ruzizi": 900, "Kabare": 600},
    "Burundi": {"Uvira": 1200},
    "Tanzania": {"Kalemie": 120, "Uvira": 100, "Moba": 40},
    "Zambia": {"Sakania": 400, "Kasenga": 100, "Pweto": 60, "Kilwa": 40},
    "Central African Republic": {
        "Zongo": 500, "Yakoma": 60, "Mobayi Mbongo": 60, "Bondo": 60,
        "Monga": 40, "Bili (Bas-Uele)": 30,
    },
    "Republic of the Congo": {"Kinshasa": 2000, "Libenge": 60, "Gemena": 20},
    "Angola": {"Lukula": 300, "Muanda": 200, "Kahemba": 150, "Kasongo Lunda": 150},
    "Kenya": {},       # no DRC land border - Uganda transit, see KENYA_TRANSIT
}
KENYA_TRANSIT = 0.06

# H_j: relative volume of LONG-RANGE travel out of the affected region into country j.
# STRUCTURAL PRIOR.  UNCHANGED from the 2026-08-11 run, including the Republic of the
# Congo value of 0.14 that was raised last week on the Kinshasa river alert.  The
# week's evidence on that channel is genuinely two-sided and nets out:
#   AGGRAVATING - Kisangani returned to active transmission, with three distinct
#     health zones of a city of ~1.6 million at the head of Congo-River navigation
#     confirming in three consecutive days (Kabondo 12 Aug, INSP N deg 090; Tshopo
#     health zone newly affected 13 Aug, N deg 091; Makiso-Kisangani 14 Aug, N deg 093
#     footnote, ending its silence since 11 July), in a province that transmitted NO
#     alert data at all on 13, 14 or 15 August.
#   MITIGATING - the Kinshasa vessel alert that motivated last week's increase
#     RESOLVED NEGATIVE: the boat with >200 passengers held 65 km from Kinshasa on
#     6 Aug was released on 7 Aug after all seven symptomatic passengers tested
#     negative, and a PERMANENT river inspection post was established at that point,
#     with every downstream vessel now inspected and health-declaration forms
#     recording departure time, passenger numbers and health concerns
#     (data/web_research/other_findings_summary.json #25 and
#      data/web_research/effectiveness_summary.json #16).
HUB = {
    "Uganda": 1.00, "Kenya": 0.25, "Rwanda": 0.18, "Tanzania": 0.10,
    "South Sudan": 0.12, "Burundi": 0.05, "Zambia": 0.06, "Angola": 0.06,
    "Republic of the Congo": 0.14, "Central African Republic": 0.03,
}

# alpha_j: P(importation detected and laboratory confirmed inside the horizon).
# STRUCTURAL PRIOR from the WHO preparedness/prioritisation evidence in
# context_summary.json #22 and the readiness-gap ranking in flexible_summary.json #39.
# UNCHANGED from the 2026-08-11 run: WHO published no new weekly situation report in
# the week to the anchor (the newest remains report 12, data as of 2 Aug 2026), so
# there is no new readiness evidence to move it.
ALPHA = {
    "Uganda": 1.15, "Rwanda": 1.12, "Kenya": 1.12, "Zambia": 1.05,
    "Tanzania": 1.00, "Angola": 0.95, "Republic of the Congo": 0.90,
    "South Sudan": 0.85, "Burundi": 0.80, "Central African Republic": 0.70,
}

# q_j = P(>=1 secondary case | one detected introduction), inside the
# negative-binomial branching-process interval [0.162, 0.400] implied by the
# Ebola-specific dispersion parameter k = 0.18 (Althaus, Lancet Infect Dis 2015) with
# R = 0.3 (immediate isolation) and R = 2.9 (delayed recognition) from Toth et al.,
# EID 21(8) 2015.  Placed within the interval by readiness.  REVISED DOWNWARD from the
# 2026-08-11 run, which used k = 0.5.
Q = {
    "Rwanda": 0.17, "Uganda": 0.18, "Kenya": 0.18, "Tanzania": 0.20,
    "Zambia": 0.20, "Angola": 0.20, "Republic of the Congo": 0.24,
    "South Sudan": 0.32, "Burundi": 0.32, "Central African Republic": 0.36,
}

NEIGHBOURS = ["Uganda", "South Sudan", "Rwanda", "Burundi",
              "Central African Republic", "Republic of the Congo",
              "Tanzania", "Zambia", "Angola", "Kenya"]

LANCET_P12 = {"Uganda": 0.942, "South Sudan": 0.693, "Rwanda": 0.086,
              "Burundi": 0.020}
W_MODEL = {"Uganda": 0.80, "South Sudan": 0.50, "Rwanda": 0.50, "Burundi": 0.50}


# ---------------------------------------------------------------------------
def drc_series():
    out = {}
    with open(DRC_TS) as fh:
        for rec in csv.DictReader(fh):
            v = rec["national_cumulative_confirmed_cases"]
            if v:
                out[rec["date"]] = int(v)
    return out


def anchor_numbers():
    """Anchor + calibration quantities, all read from the in-repo daily series."""
    s = drc_series()
    cum_anchor = s["2026-08-15"]
    assert cum_anchor == 4945, cum_anchor
    cum_0725 = s["2026-07-25"]                 # start of the anchor 21-day window
    assert cum_0725 == 3200, cum_0725
    cum_0802 = s["2026-08-02"]                 # WHO SitRep 12 data cut-off
    assert cum_0802 == 3802, cum_0802
    cum_0809 = s["2026-08-09"]                 # newest clean 6-day stretch
    assert cum_0809 == 4381, cum_0809
    cum_uga_last = s["2026-06-21"]             # Uganda's last confirmed case
    assert cum_uga_last == 1048, cum_uga_last
    a21_anchor = cum_anchor - cum_0725                       # 1,745
    w_who = (cum_0802 - cum_0725) / float(a21_anchor)        # 602/1745
    assert abs(w_who - W_WHO) < 1e-6, (w_who, W_WHO)
    # CURRENT-LEVEL FORWARD SCALING (new this week).  A_z is measured over the 21 days
    # to the anchor, whose mean weekly rate (1,745/3 = 582/wk) trails a still-growing
    # epidemic by about ten days.  The forward hazard is therefore evaluated at the
    # MOST RECENT weekly rate, taken from the newest uninterrupted stretch of the same
    # in-repo daily series: (4,945 - 4,381)/6 x 7 = 658 confirmed/wk (cross-check
    # against INSP N deg 086 for 8 Aug, 4,294: (4,945-4,294)/7 x 7 = 651/wk).  The
    # 21-day window still supplies the zone COMPOSITION; only the LEVEL is refreshed.
    wk_now = (cum_anchor - cum_0809) / 6.0 * 7.0
    growth = (wk_now * 3.0) / a21_anchor                     # 1.131
    weeks = (ANCHOR_DATE - UGA_LAST_CASE).days / 7.0         # 7.857
    a21_cal = (cum_anchor - cum_uga_last) / weeks * 3.0      # window-average 21-day
    lam_uga_cal = 0.5 / weeks                                # Jeffreys, 0 events
    return a21_anchor, a21_cal, lam_uga_cal, weeks, growth, wk_now


def build_A(a21_anchor):
    """Anchor zone-activity profile A_z over 2026-07-26 .. 2026-08-15."""
    tgt_raw = {p: float(PROV_CUM_ANCHOR[p] - PROV_CUM_0725[p]) for p in PROV_CUM_ANCHOR}
    k = a21_anchor / sum(tgt_raw.values())
    tgt = {p: v * k for p, v in tgt_raw.items()}

    A, prov_of = {}, {}
    for prov, tot in tgt.items():
        insp = INSP_AUG.get(prov, {})
        who = WHO12_21D.get(prov, {})
        s_insp, s_who = float(sum(insp.values())), float(sum(who.values()))
        zones = set(insp) | set(who)
        if not zones or tot <= 0:
            for z in zones:
                A[z], prov_of[z] = 0.0, prov
            continue
        w = 1.0 if prov in FULL_ENUM else W_WHO
        share = {}
        for z in zones:
            a = (insp.get(z, 0) / s_insp) if s_insp else 0.0
            b = (who.get(z, 0) / s_who) if s_who else 0.0
            share[z] = ((1.0 - w) * a + w * b) if prov not in FULL_ENUM else a
        norm = sum(share.values())
        for z in zones:
            A[z] = tot * share[z] / norm if norm else 0.0
            prov_of[z] = prov
    return A, prov_of


def load_osrm():
    with open(OSRM) as fh:
        r = csv.reader(fh)
        cols = next(r)[1:]
        return {row[0]: {c: (None if v in ("NA", "") else float(v))
                         for c, v in zip(cols, row[1:])}
                for row in r if row}


def load_poe():
    with open(POE) as fh:
        return {rec["nom"]: float(rec["mean_daily_passengers"])
                for rec in csv.DictReader(fh)}


def gate_catchments(M, tau):
    """D_g = sum over all 519 DRC health zones of exp(-T(z,g)/tau): a border post has
    a fixed daily throughput shared among the origin zones that can reach it."""
    D = {}
    for g in sorted({g for j in NEIGHBOURS for g in GATES[j]}):
        D[g] = sum(math.exp(-row[g] / tau) for row in M.values()
                   if row.get(g) is not None)
    return D


def land_coupling(A, prov_of, M, D, tau):
    L = {}
    for j in NEIGHBOURS:
        tot = 0.0
        for z, a in A.items():
            if a <= 0 or z not in M:
                continue
            chi = CHI[prov_of[z]]
            row = M[z]
            for g, s in GATES[j].items():
                t = row.get(g)
                if t is not None:
                    tot += chi * a * s * math.exp(-t / tau) / D[g]
        L[j] = tot
    L["Kenya"] = L["Uganda"] * KENYA_TRANSIT
    return L


def build(tau=TAU, phi=PHI, growth_on=True, verbose=True):
    a21_anchor, a21_cal, lam_uga_cal, weeks, growth, wk_now = anchor_numbers()
    if not growth_on:
        growth = 1.0
    M, poe = load_osrm(), load_poe()
    for g, s in GATES["Uganda"].items():           # verify against the in-repo file
        if g in poe:
            assert abs(poe[g] - s) < 1e-6, (g, poe[g], s)
    D = gate_catchments(M, tau)

    A_anc, prov_of = build_A(a21_anchor)

    # calibration profile: zone set of 19 Jul 2026, anchor shares, window-average level
    a_cal = {z: v for z, v in A_anc.items() if z in AFFECTED_BY_20260719}
    tot = sum(a_cal.values())
    a_cal = {z: v * a21_cal / tot for z, v in a_cal.items()}
    L_cal = land_coupling(a_cal, prov_of, M, D, tau)
    L_ref = L_cal["Uganda"]
    L_anc = land_coupling(A_anc, prov_of, M, D, tau)

    kappa = lam_uga_cal / ALPHA["Uganda"]
    # forward activity level = 21-day measurement x current-level scaling
    a21_fwd = a21_anchor * growth
    L_anc = {j: v * growth for j, v in L_anc.items()}
    scale = a21_fwd / a21_cal
    lam = {j: kappa * ALPHA[j] * ((1.0 - phi) * L_anc[j] / L_ref
                                 + phi * scale * HUB[j] / HUB["Uganda"])
           for j in NEIGHBOURS}

    blended = dict(lam)
    for j, p in LANCET_P12.items():
        h_lan = -math.log(1.0 - p) / 12.0
        w = W_MODEL[j]
        blended[j] = math.exp(w * math.log(lam[j]) + (1.0 - w) * math.log(h_lan))

    if verbose:
        print("tau=%.0f min  phi=%.2f  kappa=%.6g" % (tau, phi, kappa))
        print("Uganda zero-importation window: %s .. %s = %.3f weeks; "
              "Jeffreys window-average hazard %.4f/wk"
              % ((UGA_LAST_CASE + datetime.timedelta(days=1)).isoformat(),
                 ANCHOR_DATE.isoformat(), weeks, lam_uga_cal))
        print("21-day national confirmed incidence: calibration window-avg=%.0f  "
              "anchor 21-day measurement=%.0f  current weekly rate=%.0f/wk -> "
              "forward 21-day-equivalent=%.0f  (growth factor %.3f)  ratio=%.2f"
              % (a21_cal, a21_anchor, wk_now, a21_fwd, growth, scale))
        print("anchor provincial 21-day totals: " + ", ".join(
            "%s %.0f" % (p, sum(v for z, v in A_anc.items() if prov_of[z] == p))
            for p in PROV_CUM_ANCHOR))
        top = sorted(A_anc.items(), key=lambda kv: -kv[1])[:12]
        print("top anchor zones: " + ", ".join("%s %.0f" % (z, v) for z, v in top))
        print()
        print("%-26s %10s %10s %8s %8s %8s %8s %8s" %
              ("neighbour", "L(cal)", "L(anch)", "L/Lugac", "h_mod", "h_lancet",
               "h_final", "P4"))
        for j in NEIGHBOURS:
            hl = ("%8.4f" % (-math.log(1 - LANCET_P12[j]) / 12.0)
                  if j in LANCET_P12 else "%8s" % "-")
            print("%-26s %10.4g %10.4g %8.4f %8.4f %s %8.4f %8.4f"
                  % (j, L_cal[j], L_anc[j], L_anc[j] / L_ref, lam[j], hl,
                     blended[j], 1 - (1 - blended[j]) ** 4))
        print()
        print("Lancet 12-week P -> 4-week equivalent, vs this forecast:")
        for j, p in sorted(LANCET_P12.items()):
            h = -math.log(1 - p) / 12.0
            print("   %-14s lancet P4=%.3f   model P4=%.3f   blended P4=%.3f"
                  % (j, 1 - (1 - h) ** 4, 1 - (1 - lam[j]) ** 4,
                     1 - (1 - blended[j]) ** 4))
        print()
        print("q_j bounds from NB branching process, k=0.18 (Althaus 2015): "
              "R=0.3 -> %.3f ; R=2.9 -> %.3f"
              % (1 - (1 + 0.3 / 0.18) ** -0.18, 1 - (1 + 2.9 / 0.18) ** -0.18))
        print()
    return blended


def curves(h, q):
    imp, loc = [], []
    for k in range(4):
        s_i = s_l = 1.0
        for i in range(k + 1):
            s_i *= (1.0 - h)
            s_l *= (1.0 - h * q * F[k - i])
        imp.append(1.0 - s_i)
        loc.append(1.0 - s_l)
    return imp, loc


def enforce(seq, cap=None, floor=0.01, ceil=0.99):
    out, prev = [], 0.0
    for i, v in enumerate(seq):
        r = min(max(round(v, 2), floor), ceil)
        r = max(r, prev)
        if cap is not None:
            r = min(r, cap[i])
        out.append(r)
        prev = r
    return out


def diagnostics(tau=TAU):
    a21_anchor = anchor_numbers()[0]
    M = load_osrm()
    D = gate_catchments(M, tau)
    A_anc, prov_of = build_A(a21_anchor)
    print("=== land-channel drivers: top (active zone -> border gateway) pairs ===")
    print("%-26s %-56s %7s" % ("neighbour", "top pairs (zone->gate, share)", "T_min"))
    for j in NEIGHBOURS:
        if not GATES[j]:
            print("%-26s %-56s %7s" % (j, "no land border (Uganda transit)", "-"))
            continue
        contrib = []
        for z, a in A_anc.items():
            if a <= 0 or z not in M:
                continue
            for g, s in GATES[j].items():
                t = M[z].get(g)
                if t is not None:
                    contrib.append((CHI[prov_of[z]] * a * s
                                    * math.exp(-t / tau) / D[g], z, g, t))
        tot = sum(c[0] for c in contrib)
        contrib.sort(reverse=True)
        top = "; ".join("%s->%s %.0f%%" % (z, g, 100 * v / tot)
                        for v, z, g, t in contrib[:3])
        print("%-26s %-56s %7.0f" % (j, top, min(c[3] for c in contrib)))
    print()


def main():
    lam = build()
    diagnostics()

    raw = {"imported_case": {}, "local_transmission": {}}
    pub = {"imported_case": {}, "local_transmission": {}}
    for j in NEIGHBOURS:
        i_raw, l_raw = curves(lam[j], Q[j])
        raw["imported_case"][j] = i_raw
        raw["local_transmission"][j] = l_raw
        i_pub = enforce(i_raw)
        pub["imported_case"][j] = i_pub
        pub["local_transmission"][j] = enforce(l_raw, cap=i_pub)

    # ANY_NEIGHBOUR from the UNROUNDED model values (several neighbours sit below the
    # 0.01 reporting floor, so multiplying floored values would manufacture a spurious
    # aggregate), then clipped into [max, sum] of the PUBLISHED rows.
    for event in ("imported_case", "local_transmission"):
        agg = []
        for k in range(4):
            surv = reduce(lambda a, j: a * (1.0 - raw[event][j][k]), NEIGHBOURS, 1.0)
            a = round(1.0 - surv, 2)
            ps = [pub[event][j][k] for j in NEIGHBOURS]
            agg.append(min(max(a, max(ps)), round(sum(ps), 2)))
        for k in range(1, 4):
            agg[k] = max(agg[k], agg[k - 1])
        pub[event]["ANY_NEIGHBOUR"] = agg
    for k in range(4):
        pub["local_transmission"]["ANY_NEIGHBOUR"][k] = min(
            pub["local_transmission"]["ANY_NEIGHBOUR"][k],
            pub["imported_case"]["ANY_NEIGHBOUR"][k])

    order = NEIGHBOURS + ["ANY_NEIGHBOUR"]
    rows = []
    for j in order:
        for event in ("imported_case", "local_transmission"):
            for k in range(4):
                rows.append({
                    "forecast_date": FORECAST_DATE.isoformat(),
                    "anchor_date": ANCHOR_DATE.isoformat(),
                    "days_from_anchor": (HORIZON_DATES[k] - ANCHOR_DATE).days,
                    "source_countries": SOURCE_COUNTRIES,
                    "neighbour_country": j,
                    "event": event,
                    "horizon": "+%d" % (k + 1),
                    "horizon_date": HORIZON_DATES[k].isoformat(),
                    "probability": "%.2f" % pub[event][j][k],
                })

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=[
            "forecast_date", "anchor_date", "days_from_anchor", "source_countries",
            "neighbour_country", "event", "horizon", "horizon_date", "probability"])
        w.writeheader()
        w.writerows(rows)

    # ------------------------------------------------------------- self-check
    for event in ("imported_case", "local_transmission"):
        for j in order:
            v = pub[event][j]
            assert all(0.0 <= x <= 1.0 for x in v), (event, j)
            assert all(v[i] <= v[i + 1] + 1e-12 for i in range(3)), (event, j)
    for j in order:
        for k in range(4):
            assert (pub["local_transmission"][j][k]
                    <= pub["imported_case"][j][k] + 1e-12), (j, k)
    for event in ("imported_case", "local_transmission"):
        for k in range(4):
            ps = [pub[event][j][k] for j in NEIGHBOURS]
            a = pub[event]["ANY_NEIGHBOUR"][k]
            assert max(ps) - 1e-9 <= a <= sum(ps) + 1e-9, (event, k)
    assert len(rows) == (len(NEIGHBOURS) + 1) * 8, len(rows)
    assert "DRC" not in [r["neighbour_country"] for r in rows]

    print("%-26s %-18s %5s %5s %5s %5s" % ("neighbour", "event", "+1", "+2", "+3",
                                           "+4"))
    for j in order:
        for event in ("imported_case", "local_transmission"):
            print("%-26s %-18s %5.2f %5.2f %5.2f %5.2f"
                  % (j, event, *pub[event][j]))
    print()
    for event in ("imported_case", "local_transmission"):
        for k in range(4):
            ps = [pub[event][j][k] for j in NEIGHBOURS]
            print("%s +%d  max=%.2f <= ANY=%.2f <= sum=%.2f"
                  % (event, k + 1, max(ps), pub[event]["ANY_NEIGHBOUR"][k],
                     round(sum(ps), 2)))
    print("\nrows: %d -> %s" % (len(rows), OUT_CSV))
    print("self-check: PASS")

    # -------------------------------------------------------- sensitivity sweep
    print("\nsensitivity of the +4 imported_case probability "
          "(tau in {300,450,600,900} min x phi in {0.3,0.5,0.7})")
    grid = {(t, p): build(tau=float(t), phi=p, verbose=False)
            for t in (300, 450, 600, 900) for p in (0.3, 0.5, 0.7)}
    print("%-26s %9s %9s" % ("neighbour", "min P4", "max P4"))
    for j in NEIGHBOURS:
        vals = [1.0 - (1.0 - grid[(t, p)][j]) ** 4
                for t in (300, 450, 600, 900) for p in (0.3, 0.5, 0.7)]
        print("%-26s %9.3f %9.3f" % (j, min(vals), max(vals)))

    # -------- structural variants: no current-level scaling, and a forward-path scan
    print("\nstructural variants (+4 imported_case):")
    no_g = build(growth_on=False, verbose=False)
    base = build(verbose=False)
    _, _, _, _, growth, wk_now = anchor_numbers()
    # upside variant: forward pressure scaled to the in-repo sibling case forecast
    # (forecasts/numbers/2026-08-18_full.csv, mean of the +1..+4 weekly medians,
    # 803/778/814/853 = 812/wk) instead of the current 658/wk.
    up = 812.0 / wk_now
    print("%-26s %10s %10s %10s" % ("neighbour", "21d-mean", "published", "proj-path"))
    for j in NEIGHBOURS:
        h_up = base[j] * up
        print("%-26s %10.3f %10.3f %10.3f"
              % (j, 1 - (1 - no_g[j]) ** 4, 1 - (1 - base[j]) ** 4,
                 1 - (1 - min(h_up, 0.99)) ** 4))


if __name__ == "__main__":
    main()
