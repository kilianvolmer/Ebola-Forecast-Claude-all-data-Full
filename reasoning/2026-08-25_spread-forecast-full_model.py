#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border spillover forecast, BDBV 2026 (DRC -> land neighbours + Kenya).

forecast_date : 2026-08-25  (run context)
anchor_date   : 2026-08-22  (INSP SitRep N deg 0100, reporting day 22 Aug 2026:
                             5,514 cumulative confirmed / 2,642 confirmed deaths,
                             case fatality 47.9%)

ANCHOR AND THE CSV COLUMN SWAP
------------------------------
data/processed/DRC_numerical_data_daily.csv carries, on the row labelled 2026-08-22,
`national_cumulative_confirmed_cases` = 2642 and `national_cumulative_recovered_cases`
= 1200.  The metadata `insp_fallback` block records the same two values for
2026-08-22 with post_url https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/ (report
number 100) and lists `national_cumulative_confirmed_deaths` among its
`missing_columns` -- i.e. the fallback grid parser put the DEATH cumulative into the
case column.  data/spread-summaries/spread_summary.json (DRC country record) quotes
INSP N deg 0100 for the reporting day of 22 August 2026 as 5,514 cumulative confirmed
cases and 2,642 confirmed deaths.  2,642 is therefore the DEATH figure and the true
case cumulative is 5,514.  The same swap affects 2026-08-21 (CSV: cases 2606,
recovered 5458; INSP N deg 099: 5,458 cases / 2,606 deaths) and 2026-08-12/13/14
(deaths in the recovered column).  The 2026-08-06 row is a mis-parsed grid of 24-hour
increments (metadata `insp_gap_fallbacks`) and is not used.

The anchor cumulative is INDEPENDENTLY CONFIRMED by the provincial cumulatives of the
same report, which sum exactly:
   Ituri 4,607 + North Kivu 714 + Haut-Uele 173 + Tshopo 15 + South Kivu 3
   + Bas Uele 2 = 5,514.
All five clean daily-series values used below (2026-06-21, 2026-08-01, 2026-08-15,
2026-08-21 via the recovered column, 2026-08-22 via spread_summary) are asserted in
`anchor_numbers()`.

SOURCE COUNTRY SET  --  DRC only
--------------------------------
The task frame names DRC and Uganda as affected and instructs the neighbour set to be
adjusted if that set changes.  It has changed and the change has held for a fourth
consecutive run:
  * spread_summary.json, Uganda country record: status "ended", last confirmed case
    2026-06-21; Uganda's Ministry of Health declared the outbreak over on 28 July 2026.
  * WHO weekly external situation report 14 (data as of 16 August 2026) and Africa
    CDC executive brief No. 91 (16 August 2026) both describe the DRC as the ONLY
    active outbreak setting.
  * context_summary.json #21 (WHO, 16 August 2026): Uganda had recorded 31
    consecutive days without a new confirmed case since the discharge of its last
    patient on 16 July 2026, all contacts completed follow-up, no further cases.
So `source_countries` = DRC, and Uganda becomes a FORECAST TARGET: any further
confirmed case there is a re-introduction, i.e. exactly the `imported_case` event.
The neighbour set is DRC's nine land neighbours (the same nine that the IHR Emergency
Committee's updated Temporary Recommendations of 24 August 2026 place on a quarterly
reporting cadence as "the nine neighbouring/at-risk States Parties" --
flexible_summary.json #50/#95) plus Kenya, retained as a second-order neighbour via
the Uganda transit corridor.  Kenya's inclusion is a STRUCTURAL PRIOR.

MODEL  --  force-of-importation survival model with an effective-distance kernel
------------------------------------------------------------------------------
    lambda_j = kappa * alpha_j * [ (1-phi) * L_j/L_UGA_cal
                                   + phi * (A_tot/A_tot_cal) * H_j/H_UGA ]
    P_imported_j(+k) = 1 - (1 - lambda_j)^k

  L_j  land channel, effective distance with gateway-throughput catchment
       normalisation and a per-province EXIT-CONTROL multiplier:
           L_j = sum_z chi_prov(z) * A_z * sum_{g in gates_j} s_g*exp(-T(z,g)/tau)/D_g
           D_g = sum over ALL 519 DRC health zones z' of exp(-T(z',g)/tau)
  H_j  hub / long-range channel (regional trunk road + air + river), structural prior
  alpha_j  ascertainment multiplier: P(importation detected AND lab-confirmed)
  phi = 0.50, share of the Uganda hazard carried by the hub channel at calibration

CALIBRATION of kappa
--------------------
Uganda has detected no importation since its last confirmed case on 21 June 2026
(data/processed/uganda/numerical_data_uganda_cases.csv) -- 62 days = 8.857 weeks to
the anchor, one week longer than last run.  Jeffreys Gamma(0.5, 8.857) posterior mean
window-average weekly hazard = 0.5/8.857 = 0.05645/wk (0.0636 last run, -11%).

CURRENT-LEVEL FORWARD SCALING
-----------------------------
A_z is measured over the 21 days to the anchor (2 Aug - 22 Aug), mean 588.7/wk.  The
most recent weekly rate is (5,514 - 4,945)/7 = 569/wk, so the growth factor is 0.967
-- BELOW one for the first time in this forecast series (it was 1.131 last week).
WHO's own SitRep 14 count of 564 confirmed in the 7 days to 16 August corroborates
the level.  The 21-day window still supplies the zone COMPOSITION.

BLENDS AGAINST EXTERNAL ASSESSMENTS
-----------------------------------
(1) Chamla, Belizaire, Co, Jinadu, Mamadu, Atagbaza (WHO), Lancet Infect Dis,
    25 Jun 2026, doi:10.1016/S1473-3099(26)00320-8 (in-repo flexible_summary #5):
    12-week importation probabilities Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%,
    Burundi 2.0%.  Blended in log space, weights unchanged.
(2) NEW THIS RUN -- WHO's importation tiering of 16 August 2026 (in-repo
    context_summary.json #49 and #193, WHO weekly external situation report 14):
    "Uganda, South Sudan and the Central African Republic remaining at particularly
    high risk of importation given their proximity, established cross-border
    population movements and connectivity along major mobility corridors."
    CAR is newly named in that top tier.  The road kernel cannot see it (Bas Uele
    carries 2 of 1,766 cases in the window and the CAR crossings on that axis are
    minor bush posts), and the Lancet model does not cover CAR at all.  Per the
    task's source-precedence rule, WHO's own current assessment outranks a July
    preprint and a June model, so CAR's hazard is blended in log space against a
    tier reference.  Magnitude of the reference is a STRUCTURAL PRIOR (see TIER_REF).

LOCAL TRANSMISSION
------------------
P_local_j(k) = 1 - prod_{i<=k} ( 1 - h_j * q_j * f(k-i) )
q_j = P(>=1 secondary case | one detected introduction), inside the negative-binomial
interval [0.162, 0.400] implied by the Ebola-specific dispersion parameter k = 0.18
(Althaus CL, "Ebola superspreading", Lancet Infect Dis 2015;15(5):507-508) with
R = 0.3 (immediate isolation) and R = 2.9 (delayed recognition) from Toth et al.,
Emerg Infect Dis 21(8), Aug 2015.
f(d) = [0.05, 0.35, 0.72, 0.90] from BDBV mean incubation 6.3 days (flexible_summary
#22) plus the 10-16 day average inter-case interval (US CDC MMWR 11 Jun 2026, #49).

METHOD REFERENCES (web; method only -- no current-outbreak figure taken online)
  * Klamser PP, Zachariae A, Maier BF, Baranov O, Jongen C, Schlosser F, Brockmann D,
    "Inferring country-specific import risk of diseases from the world air
    transportation network", PLOS Comput Biol 20(1):e1011775 (2024),
    doi:10.1371/journal.pcbi.1011775 -- the effective-distance import-risk framework
    (d_eff = d0 - ln P_ij) and, crucially for D_g, its EXIT PROBABILITY at a node,
    q_i = N(i) / [N(i) + sum of N over the downstream nodes of i on the shortest-path
    tree].  D_g is the travel-time-weighted analogue of that denominator: a border
    post's fixed daily throughput is shared among the origin zones that can reach it.
    (VERIFIED AND CORRECTED THIS RUN: the 2026-08-18 run attributed this paper to
    "Iannelli, Koher, Brockmann et al."; that is the author list of the earlier
    "Effective distances for epidemics spreading on complex networks", Phys Rev E
    2017, which the 2024 paper builds on.  The e1011775 author list is as above.)
  * Althaus CL, "Ebola superspreading", Lancet Infect Dis 2015;15(5):507-508 --
    negative-binomial dispersion k = 0.18 (95% CI 0.10-0.26) fitted to 152 individuals
    in Guinea; used for q_j.
  * Toth DJA, Gundlapalli AV, Khader K, Pettey WBP, Rubin MA, Adler FR, Samore MH,
    "Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and
    Delayed Transmission Control", Emerg Infect Dis 21(8):1402-1408 (Aug 2015) --
    R0/Rc for a single introduction with immediate vs delayed control.
  * Rugarabamu S, George J, Mbanzulu KM, Mwanyika GO, Misinzo G, Mboera LEG,
    "Estimating Risk of Introduction of Ebola Virus Disease from the Democratic
    Republic of Congo to Tanzania: A Qualitative Assessment", Epidemiologia
    2022;3(1):68-80, doi:10.3390/epidemiologia3010007 -- NEW THIS RUN.  A
    pathway-level assessment for one of the neighbours here: land, air and
    boat/lake pathways all rated HIGH probability, land the most frequently used,
    lake/boat traffic about twice air volume, >15,000 arrivals from DRC in 2018, and
    12 of 20 Kigoma ports unofficial with minimal screening.  Used as external
    support for keeping Tanzania strictly above zero despite a road travel time of
    456+ minutes from the nearest weighted active zone -- and as a caution that a
    qualitative "high" rating did NOT translate into a single confirmed exportation
    to Tanzania during the whole 2018-2020 Nord-Kivu outbreak.
  * ECDC DRC/Uganda Ebola page; CDC MMWR 68(50) -- 2018-2020 Nord-Kivu exportation
    record, the historical low-end reality check.

ANY_NEIGHBOUR = 1 - prod_j (1 - p_j) under an explicit approximate-independence
assumption, computed on the UNROUNDED values and clipped into
[max_j p_j, sum_j p_j] of the published rows.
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
OUT_CSV = os.path.join(REPO, "forecasts/spread/2026-08-25_full.csv")

FORECAST_DATE = datetime.date(2026, 8, 25)
ANCHOR_DATE = datetime.date(2026, 8, 22)
UGA_LAST_CASE = datetime.date(2026, 6, 21)
SOURCE_COUNTRIES = "DRC"
# Weekly reporting week-endings are Sundays: WHO weekly external situation report 14
# has "data as of 16 August 2026", report 12 "as of 2 August 2026" and report 11
# "as of 26 July 2026" - all Sundays (data/spread-summaries/spread_summary.json).
# The next four Sundays on/after forecast_date 2026-08-25 (a Tuesday):
HORIZON_DATES = [datetime.date(2026, 8, 30), datetime.date(2026, 9, 6),
                 datetime.date(2026, 9, 13), datetime.date(2026, 9, 20)]

TAU = 450.0        # effective-distance decay, minutes of road travel time
PHI = 0.50         # share of the Uganda hazard from the hub channel at calibration
F = [0.05, 0.35, 0.72, 0.90]

# ---------------------------------------------------------------------------
# 1.  A_z : confirmed cases per DRC health zone in the 21 days to the anchor
#     (2026-08-02 .. 2026-08-22).
#
#     (a) PROVINCE TOTALS from INSP provincial cumulatives in spread_summary.json:
#             prov 21-day = cumulative(22 Aug, N deg 0100) - cumulative(1 Aug, N deg 079)
#         The six provincial differences sum to 1,766, EXACTLY the national
#         5,514 - 3,748.  Unlike the 2026-08-18 run there is no residual
#         approximation and no rescaling in the provincial layer this week.
#
#     (b) WITHIN-PROVINCE COMPOSITION from INSP zone-level daily breakdowns over the
#         window.  WHO weekly external situation report 14 (data as of 16 Aug) gives
#         provincial 21-day totals and named the fastest-rising zones but publishes
#         no per-zone 21-day count table in the in-repo summary, and WHO SitRep 12's
#         table (13 Jul - 2 Aug) now overlaps this window by a single day, so unlike
#         the 2026-08-18 run the composition is built from INSP alone.
#         Coverage: Ituri 669/1,329 cases (50.3%), North Kivu 176/314 (56.1%),
#         Haut-Uele 90/113 (79.6%), Tshopo 8/8 and Bas Uele 2/2 (full enumeration).
# ---------------------------------------------------------------------------
PROV_CUM_ANCHOR = {"Ituri": 4607, "North Kivu": 714, "Haut-Uele": 173,
                   "Tshopo": 15, "Bas Uele": 2, "South Kivu": 3}
PROV_CUM_0801 = {"Ituri": 3278, "North Kivu": 400, "Haut-Uele": 60,
                 "Tshopo": 7, "Bas Uele": 0, "South Kivu": 3}

# INSP zone-level confirmations, 2 - 22 August 2026, from spread_summary.json.
# Ituri: the eleven reporting days carrying a complete per-zone breakdown
#   (2, 3, 4, 5, 12, 13, 15, 19, 20, 21, 22 Aug; 656 cases, day totals
#    39+58+85+61+67+41+89+56+63+62+35), PLUS the confirmations individually recorded
#   in the health-zone records on days without a full breakdown (Aru 9 Aug;
#   Tchomia 9 Aug x2 and 18 Aug; Gety 14 Aug x2 and 17 Aug; Aungba 14 Aug;
#   Damas 14 Aug x2 and 16 Aug x2; Ariwara 17 Aug).  The 6, 7, 8, 10, 11, 14, 16, 17
#   and 18 August reports give no full Ituri per-zone split and their residual is
#   deliberately NOT allocated.
INSP_WINDOW = {
    "Ituri": {
        "Bunia": 9 + 11 + 25 + 17 + 23 + 5 + 41 + 25 + 10 + 8 + 17,      # 191
        "Rwampara": 11 + 19 + 18 + 16 + 18 + 5 + 11 + 7 + 9 + 5 + 2,     # 121
        "Nizi": 5 + 8 + 21 + 6 + 7 + 4 + 10 + 9 + 13 + 23 + 6,           # 112
        "Bambu": 4 + 5 + 8 + 11 + 12 + 1,                                #  41
        "Mangala": 1 + 2 + 2 + 15 + 10 + 5 + 3,                          #  38
        "Nia Nia": 1 + 8 + 2 + 5 + 5 + 3 + 4 + 3 + 5 + 1,                #  37
        "Lita": 4 + 1 + 9 + 1 + 1 + 4 + 2 + 4,                           #  26
        "Mongbwalu": 2 + 1 + 5 + 3 + 2 + 1 + 2 + 5,                      #  21
        "Fataki": 5 + 5 + 4 + 3 + 1 + 1,                                 #  19
        "Komanda": 1 + 1 + 1 + 3 + 1 + 3 + 1,                            #  11
        "Mandima": 3 + 1 + 5 + 2,                                        #  11
        "Tchomia": 2 + 2 + 1 + 1 + 1 + 1 + 2 + 1,                        #  11 (incl. 9, 18 Aug)
        "Damas": 1 + 2 + 2 + 2,                                          #   7 (incl. 14, 16 Aug)
        "Nyankunde": 1 + 2 + 1,                                          #   4
        "Lolwa": 3 + 1,                                                  #   4
        "Gety": 1 + 2 + 1,                                               #   4 (incl. 14, 17 Aug)
        "Aungba": 1 + 1 + 1,                                             #   3 (incl. 14 Aug)
        "Aru": 1 + 1,                                                    #   2 (incl. 9 Aug)
        "Ariwara": 1,                                                    #   1 (17 Aug, ends its silence)
        "Drodro": 1, "Mambasa": 1, "Kilo": 1, "Logo": 1, "Rimba": 1,
        # no confirmation in the window - the West Nile belt that has cooled
        "Mahagi": 0, "Adja": 0, "Boga": 0, "Kambala": 0,
    },
    "North Kivu": {
        "Katwa": 10 + 9 + 5 + 8 + 13 + 12 + 5 + 6 + 7 + 11 + 8,          #  94
        "Beni": 3 + 1 + 5 + 1 + 1 + 6 + 3 + 1 + 6,                       #  27
        "Butembo": 2 + 3 + 2 + 1 + 1 + 3 + 5 + 4 + 1,                    #  22
        "Musienene": 2 + 1 + 1 + 2 + 2 + 1 + 1 + 3 + 2,                  #  15
        "Kalunguta": 1 + 1 + 1 + 1 + 1 + 1,                              #   6 (incl. 9, 14, 16 Aug)
        "Kyondo": 1 + 1 + 1,                                             #   3 (incl. 14 Aug)
        "Vuhovi": 1 + 1 + 1,                                             #   3 (incl. 16 Aug)
        "Mabalako": 1 + 1,                                               #   2 (12 Aug re-introduction, 22 Aug)
        "Masereka": 1,                                                   #   1 (9 Aug)
        "Oicha": 1,                                                      #   1 (17 Aug)
        "Lubero": 1,                                                     #   1 (2 Aug, first case)
        "Mutwanga": 1,                                                   #   1 (21 Aug, NEWLY AFFECTED,
                                                                         #      on the Mpondwe crossing)
        "Goma": 0,
    },
    "Haut-Uele": {
        # 2,3,4,5,9,11,12,13,14,15,16,17,18,19,20,21,22 Aug per-zone splits
        "Isiro": 1 + 2 + 4 + 1 + 1 + 2 + 4 + 2 + 3 + 5 + 8 + 3 + 2 + 3 + 4,   # 45
        "Wamba": 14 + 12 + 4 + 1,                                             # 31
        "Pawa": 3 + 2 + 1,                                                    #  6
        "Boma Mangbetu": 2 + 2 + 1 + 1,                                       #  6
        "Gombari": 1 + 1,                                                     #  2
        "Rungu": 0,
    },
    # Tshopo: full enumeration of the 2 - 22 Aug window (province 7 -> 15).
    # Bafwasende 5 Aug and the unnamed provincial case of 6 Aug (assigned to
    # Bafwasende - stated approximation, 1 case); Kabondo 12 Aug; Tshopo health zone
    # 13 Aug (newly affected); Makiso-Kisangani 14 Aug (omitted from N deg 092 and
    # restored by the N deg 093 footnote), 15 Aug and 16 Aug; Mangobo +1 in the
    # 15 Aug cumulative table; the 19 Aug harmonisation added one undated
    # retrospective case, assigned to Makiso-Kisangani (stated approximation).
    "Tshopo": {"Makiso Kisangani": 4, "Bafwasende": 2, "Kabondo": 1,
               "Tshopo": 1, "Mangobo": 1, "Wanierukula": 0,
               "Lubunga (Tshopo)": 0},
    # Bas Uele: Buta 12 Aug (community death, onset 1 Aug) and Viadana 18 Aug
    # (living case, NEWLY AFFECTED - the province's second health zone).
    "Bas Uele": {"Buta": 1, "Viadana": 1},
    "South Kivu": {"Miti Murhesa": 0},
}

# Exit-control multiplier by province of origin, at the anchor.
# Evidence (npi_summary.json #13 and context_summary.json #150, #156, #186, all
# carrying INSP reporting days to 22 August 2026):
#   Ituri, North Kivu, South Kivu: 100% of planned points of control activated on
#     20-22 Aug (Ituri 60/60 with 100% reporting completeness), so 1.00.
#   Haut-Uele: the weakest border filter in the country - only 11 of 38 priority
#     points of entry activated (28.9%) on 17 Aug, 36.4% on 18 Aug, no point-of-entry
#     data at all on 19-20 Aug, point-of-entry reporting completeness 45% (5 of 11)
#     on 22 Aug, FIVE points of control on strike for want of remuneration on 21-22
#     Aug, no alert data transmitted at all for 19 Aug, contact follow-up 56.6-77.9%.
#     Unchanged at 1.25.
#   Tshopo: REDUCED 1.15 -> 1.05.  Point-of-control activation rose from 7/20 (35.0%)
#     to 17/22 (77.3%) by 19-22 Aug, the province resumed transmitting alert data on
#     17 Aug (49 alerts) and 18 Aug (111), and the national 'Fleuve Congo Sans Ebola'
#     initiative launched on 20 Aug 2026 puts floating mobile laboratories and
#     isolation hubs on the Kisangani-Kinshasa corridor.
#   Bas Uele: REDUCED 1.35 -> 1.25.  The province resumed transmitting alert data on
#     16 Aug after its blackout, but contact follow-up is still the weakest in the
#     country (18.9% on 16 Aug, 53.4% on 22 Aug) and point-of-entry reporting
#     completeness is 42.1% (8 of 19).
# MAGNITUDE is a structural prior, kept modest because point-of-entry screening
# detects very little anywhere: 3 alerts nationally out of 246,466 crossings on
# 22 August.
CHI = {"Ituri": 1.00, "North Kivu": 1.00, "South Kivu": 1.00,
       "Haut-Uele": 1.25, "Tshopo": 1.05, "Bas Uele": 1.25}

# Zones already affected on/before 2026-07-23 (the midpoint of the Uganda
# zero-importation calibration window 2026-06-22 .. 2026-08-22); first_case_date
# <= 2026-07-23 in spread_summary.json, plus zones with a null first_case_date that
# were demonstrably active well before that date.  Used ONLY to rebuild the
# calibration-window profile.
AFFECTED_BY_20260723 = {
    "Bunia", "Rwampara", "Mongbwalu", "Nizi", "Lita", "Nia Nia", "Mangala",
    "Bambu", "Tchomia", "Nyankunde", "Fataki", "Mambasa", "Damas", "Mandima",
    "Drodro", "Komanda", "Kilo", "Lolwa", "Logo", "Rimba", "Aru", "Boga",
    "Kambala", "Aungba", "Ariwara", "Mahagi",
    "Katwa", "Butembo", "Musienene", "Beni", "Kyondo", "Oicha", "Masereka",
    "Kalunguta", "Goma",
    "Wamba", "Isiro", "Pawa", "Boma Mangbetu", "Rungu",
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

# H_j: relative volume of LONG-RANGE travel out of the affected region into country j
# (regional trunk road + air + river), normalised to Uganda = 1.00.  STRUCTURAL PRIOR.
# ONE CHANGE THIS RUN: Republic of the Congo 0.14 -> 0.16.
#   The road kernel is the wrong instrument for this neighbour - the real corridor is
#   the Congo River, Kisangani (Tshopo) downstream to Kinshasa and across to
#   Brazzaville - so the hub term is the only place the river can be represented, and
#   FOUR independent institutional signals raised the assessed size of that channel
#   in the week to the anchor, none of them present last week:
#     * 20 Aug 2026 - the DRC Government launched 'Fleuve Congo Sans Ebola', a US$9m
#       emergency multisectoral initiative to secure the Kisangani-Kinshasa corridor,
#       federating >10 ministries and 14 public institutions with WHO, IOM, UNICEF and
#       WFP, triggered by "the risk of spread along the river following 10 reported
#       cases in Kisangani", and whose STATED AIMS include reducing "transmission risk
#       toward the Republic of the Congo and the Central African Republic"
#       (flexible_summary.json #125);
#     * WHO, 16 Aug: Tshopo "and particularly the Kisangani transport hub, is of
#       particular concern because of its connectivity ... and the potential for
#       longer-distance dissemination towards Kinshasa" (context_summary.json #49);
#     * IOM Multi-Country SitRep No. 14 (21 Aug): IOM co-leads the continental
#       points-of-entry technical working group and "is prioritising monitoring at
#       points of entry and control along the Congo River" (#128);
#     * the IHR Emergency Committee's updated Temporary Recommendations, published
#       24 Aug 2026, ADD provisions for inland-waterway surveillance and vessel
#       monitoring that the 22 May text did not contain (#95).
#   Countervailing: Kisangani's own activity is FLAT (Tshopo contributes 8 of the
#   window's 1,766 cases, last confirmed case 16 Aug), the permanent river inspection
#   post 65 km upstream of Kinshasa inspects every downstream vessel, and the new
#   initiative creates isolation capacity at Kisangani, Mbandaka, Kwamouth and
#   Kinshasa plus floating mobile laboratories.  Those mitigations are prospective -
#   the initiative's own "first intensive phase" runs three months, i.e. mostly beyond
#   this forecast's four-week horizon - and the detection half of them is carried by
#   ALPHA (0.90 -> 0.95) rather than by HUB.  Magnitude of the 0.14 -> 0.16 step is a
#   STRUCTURAL PRIOR; only its direction is evidenced.
HUB = {
    "Uganda": 1.00, "Kenya": 0.25, "Rwanda": 0.18, "Tanzania": 0.10,
    "South Sudan": 0.12, "Burundi": 0.05, "Zambia": 0.06, "Angola": 0.06,
    "Republic of the Congo": 0.16, "Central African Republic": 0.03,
}

# alpha_j: P(importation detected and laboratory confirmed inside the horizon).
# STRUCTURAL PRIOR anchored on the WHO preparedness evidence in context_summary.json
# #22 (updated 16 Aug 2026) and the readiness-gap ranking in flexible_summary.json #39.
# TWO CHANGES THIS RUN, both from WHO's 16 August 2026 report:
#   * repeat readiness assessments have now been completed by EIGHT high-priority
#     countries - Angola, the CENTRAL AFRICAN REPUBLIC, South Sudan, Tanzania, Kenya,
#     the REPUBLIC OF THE CONGO, Rwanda and Zambia (six a fortnight ago);
#   * CAR has deployed a mobile laboratory at Obo, near its borders with the DRC and
#     South Sudan, with enhanced surveillance (flexible_summary #124), and hosted the
#     14-15 Aug Bangui cross-border meeting;
#   * the Republic of the Congo gains the floating mobile laboratories of the
#     'Fleuve Congo Sans Ebola' river network (#125).
# So CAR 0.70 -> 0.78 and Republic of the Congo 0.90 -> 0.95.  CAR remains the lowest.
ALPHA = {
    "Uganda": 1.15, "Rwanda": 1.12, "Kenya": 1.12, "Zambia": 1.05,
    "Tanzania": 1.00, "Republic of the Congo": 0.95, "Angola": 0.95,
    "South Sudan": 0.85, "Burundi": 0.80, "Central African Republic": 0.78,
}

# q_j = P(>=1 secondary case | one detected introduction), inside [0.162, 0.400].
# Placed within the interval by readiness.  CAR 0.36 -> 0.34 and Republic of the
# Congo 0.24 -> 0.23 on the same repeat-readiness/laboratory evidence as ALPHA.
Q = {
    "Rwanda": 0.17, "Uganda": 0.18, "Kenya": 0.18, "Tanzania": 0.20,
    "Zambia": 0.20, "Angola": 0.20, "Republic of the Congo": 0.23,
    "South Sudan": 0.32, "Burundi": 0.32, "Central African Republic": 0.34,
}

NEIGHBOURS = ["Uganda", "South Sudan", "Rwanda", "Burundi",
              "Central African Republic", "Republic of the Congo",
              "Tanzania", "Zambia", "Angola", "Kenya"]

LANCET_P12 = {"Uganda": 0.942, "South Sudan": 0.693, "Rwanda": 0.086,
              "Burundi": 0.020}
W_MODEL = {"Uganda": 0.80, "South Sudan": 0.50, "Rwanda": 0.50, "Burundi": 0.50}

# WHO importation tiering, 16 August 2026 (context_summary.json #49, #193; WHO weekly
# external situation report 14): "Uganda, South Sudan and the Central African
# Republic remaining at particularly high risk of importation".  Uganda and South
# Sudan are already at the top of the model+Lancet ordering; CAR is not, and neither
# the road kernel nor the Lancet model can see what WHO is describing.  CAR's hazard
# is therefore blended in log space against a tier reference set at
# TIER_REF_FRAC x the blended South Sudan hazard.  DIRECTION is WHO-evidenced (and
# corroborated by IOM Multi-Country SitRep No. 14, 21 Aug 2026, which records the
# spread into Bas-Uele and rising Haut-Uele cases as raising cross-border risk toward
# South Sudan AND the Central African Republic).  MAGNITUDE - both TIER_REF_FRAC and
# W_TIER - is a STRUCTURAL PRIOR: the discount to half of South Sudan reflects that
# Bas Uele carries 2 of 1,766 window cases, that its nearest weighted zone is 448-619
# minutes from a CAR gateway against South Sudan's 0, and that CAR's crossings on
# that axis are minor bush posts.
# TIER_REF_FRAC = 0.60: WHO names the three countries in the order Uganda >
# South Sudan > CAR; IOM's risk tiering (Multi-Country SitRep No. 14, 21 Aug 2026)
# places South Sudan in Priority 1b and CAR one tier lower in Priority 2; and
# Bas Uele, the CAR-facing province, carries 2 of the window's 1,766 confirmed cases
# against Haut-Uele's 113 on the South-Sudan-facing axis.  0.60 is a compromise
# between WHO's same-tier statement and those two ordering signals.
# W_TIER = 0.50 is the same weight this run gives the model against every external
# assessment that has no realised event to anchor it (South Sudan, Rwanda, Burundi).
TIER_A = {"Central African Republic"}
TIER_REF_FRAC = 0.60
W_TIER = 0.50      # weight on the model+prior hazard; 1 - W_TIER on the tier reference


# ---------------------------------------------------------------------------
def drc_series():
    out = {}
    with open(DRC_TS) as fh:
        for rec in csv.DictReader(fh):
            row = {k: (int(v) if v else None) for k, v in rec.items()
                   if k not in ("nom", "date")}
            out[rec["date"]] = row
    return out


def anchor_numbers():
    """Anchor + calibration quantities, read from the in-repo daily series with the
    2026-08-21/22 column swap reconciled against INSP N deg 099/0100 as quoted in
    spread_summary.json."""
    s = drc_series()
    # clean rows
    cum_uga_last = s["2026-06-21"]["national_cumulative_confirmed_cases"]
    assert cum_uga_last == 1048, cum_uga_last
    cum_0801 = s["2026-08-01"]["national_cumulative_confirmed_cases"]     # window start
    assert cum_0801 == 3748, cum_0801
    cum_0815 = s["2026-08-15"]["national_cumulative_confirmed_cases"]     # last week's anchor
    assert cum_0815 == 4945, cum_0815
    # 2026-08-21: the CSV puts the DEATH cumulative in the case column (2606) and the
    # CASE cumulative in the recovered column (5458).  INSP N deg 099 gives 5,458/2,606.
    assert s["2026-08-21"]["national_cumulative_confirmed_cases"] == 2606
    assert s["2026-08-21"]["national_cumulative_recovered_cases"] == 5458
    # 2026-08-22: the same parser wrote deaths 2642 into the case column; INSP N deg
    # 0100 (spread_summary.json) gives 5,514 confirmed / 2,642 confirmed deaths.
    assert s["2026-08-22"]["national_cumulative_confirmed_cases"] == 2642
    cum_anchor = 5514
    # provincial cross-check: the six INSP provincial cumulatives sum to the national
    assert sum(PROV_CUM_ANCHOR.values()) == cum_anchor, sum(PROV_CUM_ANCHOR.values())
    assert sum(PROV_CUM_0801.values()) == cum_0801, sum(PROV_CUM_0801.values())

    a21_anchor = cum_anchor - cum_0801                        # 1,766
    wk_now = float(cum_anchor - cum_0815)                     # 569/wk over 7 days
    growth = (wk_now * 3.0) / a21_anchor                      # 0.967
    weeks = (ANCHOR_DATE - UGA_LAST_CASE).days / 7.0          # 8.857
    a21_cal = (cum_anchor - cum_uga_last) / weeks * 3.0       # window-average 21-day
    lam_uga_cal = 0.5 / weeks                                 # Jeffreys, 0 events
    return a21_anchor, a21_cal, lam_uga_cal, weeks, growth, wk_now


def build_A(a21_anchor):
    """Anchor zone-activity profile A_z over 2026-08-02 .. 2026-08-22."""
    tgt = {p: float(PROV_CUM_ANCHOR[p] - PROV_CUM_0801[p]) for p in PROV_CUM_ANCHOR}
    assert abs(sum(tgt.values()) - a21_anchor) < 1e-9, (sum(tgt.values()), a21_anchor)

    A, prov_of = {}, {}
    for prov, tot in tgt.items():
        share = INSP_WINDOW.get(prov, {})
        norm = float(sum(share.values()))
        for z in share:
            A[z] = (tot * share[z] / norm) if (norm > 0 and tot > 0) else 0.0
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


def build(tau=TAU, phi=PHI, growth_on=True, tier_on=True, verbose=True):
    a21_anchor, a21_cal, lam_uga_cal, weeks, growth, wk_now = anchor_numbers()
    if not growth_on:
        growth = 1.0
    M, poe = load_osrm(), load_poe()
    for g, s in GATES["Uganda"].items():           # verify against the in-repo file
        if g in poe:
            assert abs(poe[g] - s) < 1e-6, (g, poe[g], s)
    D = gate_catchments(M, tau)

    A_anc, prov_of = build_A(a21_anchor)

    # calibration profile: zone set of 23 Jul 2026, anchor shares, window-average level
    a_cal = {z: v for z, v in A_anc.items() if z in AFFECTED_BY_20260723}
    tot = sum(a_cal.values())
    a_cal = {z: v * a21_cal / tot for z, v in a_cal.items()}
    L_cal = land_coupling(a_cal, prov_of, M, D, tau)
    L_ref = L_cal["Uganda"]
    L_anc = land_coupling(A_anc, prov_of, M, D, tau)

    kappa = lam_uga_cal / ALPHA["Uganda"]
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

    # WHO 16-Aug importation tiering: CAR joins Uganda and South Sudan at the top tier
    if tier_on:
        for j in TIER_A:
            h_tier = TIER_REF_FRAC * blended["South Sudan"]
            blended[j] = math.exp(W_TIER * math.log(blended[j])
                                  + (1.0 - W_TIER) * math.log(h_tier))

    if verbose:
        print("tau=%.0f min  phi=%.2f  kappa=%.6g" % (tau, phi, kappa))
        print("Uganda zero-importation window: %s .. %s = %.3f weeks; "
              "Jeffreys window-average hazard %.5f/wk"
              % ((UGA_LAST_CASE + datetime.timedelta(days=1)).isoformat(),
                 ANCHOR_DATE.isoformat(), weeks, lam_uga_cal))
        print("21-day national confirmed incidence: calibration window-avg=%.0f  "
              "anchor 21-day (2-22 Aug)=%.0f  current weekly rate=%.0f/wk -> "
              "forward 21-day-equivalent=%.0f  (growth factor %.3f)  fwd/cal=%.3f"
              % (a21_cal, a21_anchor, wk_now, a21_fwd, growth, scale))
        print("anchor provincial 21-day totals: " + ", ".join(
            "%s %.0f" % (p, sum(v for z, v in A_anc.items() if prov_of[z] == p))
            for p in PROV_CUM_ANCHOR))
        top = sorted(A_anc.items(), key=lambda kv: -kv[1])[:14]
        print("top anchor zones: " + ", ".join("%s %.0f" % (z, v) for z, v in top))
        belt = ["Mutwanga", "Tchomia", "Ariwara", "Aru", "Mahagi", "Gety", "Aungba",
                "Boga", "Adja", "Logo", "Beni", "Oicha", "Mabalako", "Kyondo",
                "Isiro", "Wamba", "Gombari", "Buta", "Viadana", "Makiso Kisangani"]
        print("border-belt weights: " + ", ".join(
            "%s %.1f" % (z, A_anc.get(z, 0.0)) for z in belt))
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
        print("   CAR (WHO tier-A blend): model P4=%.4f  tier ref h=%.4f/wk  "
              "final P4=%.4f"
              % (1 - (1 - lam["Central African Republic"]) ** 4,
                 TIER_REF_FRAC * blended["South Sudan"],
                 1 - (1 - blended["Central African Republic"]) ** 4))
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
    print("%-26s %-62s %7s" % ("neighbour", "top pairs (zone->gate, share)", "T_min"))
    for j in NEIGHBOURS:
        if not GATES[j]:
            print("%-26s %-62s %7s" % (j, "no land border (Uganda transit)", "-"))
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
        print("%-26s %-62s %7.0f" % (j, top, min(c[3] for c in contrib)))
    print()
    print("=== Uganda gate composition (share of the Uganda land channel) ===")
    contrib = {}
    for z, a in A_anc.items():
        if a <= 0 or z not in M:
            continue
        for g, s in GATES["Uganda"].items():
            t = M[z].get(g)
            if t is not None:
                contrib[g] = contrib.get(g, 0.0) + (CHI[prov_of[z]] * a * s
                                                    * math.exp(-t / tau) / D[g])
    tot = sum(contrib.values())
    for g, v in sorted(contrib.items(), key=lambda kv: -kv[1]):
        print("   %-12s %5.1f%%" % (g, 100 * v / tot))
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
            assert all(x not in (0.0, 1.0) for x in v), (event, j)
    for j in order:
        for k in range(4):
            assert (pub["local_transmission"][j][k]
                    <= pub["imported_case"][j][k] + 1e-12), (j, k)
    for event in ("imported_case", "local_transmission"):
        for k in range(4):
            ps = [pub[event][j][k] for j in NEIGHBOURS]
            a = pub[event]["ANY_NEIGHBOUR"][k]
            assert max(ps) - 1e-9 <= a <= sum(ps) + 1e-9, (event, k)
    for k, hd in enumerate(HORIZON_DATES):
        assert hd.weekday() == 6, hd                      # Sunday
        assert hd >= FORECAST_DATE, hd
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
    print("\nunrounded +4 imported_case: " + ", ".join(
        "%s %.4f" % (j, raw["imported_case"][j][3]) for j in NEIGHBOURS))
    print("unrounded +4 local_transmission: " + ", ".join(
        "%s %.4f" % (j, raw["local_transmission"][j][3]) for j in NEIGHBOURS))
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

    # -------- structural variants
    print("\nstructural variants (+4 imported_case):")
    no_g = build(growth_on=False, verbose=False)
    no_t = build(tier_on=False, verbose=False)
    base = build(verbose=False)
    a21_anchor, _, _, _, growth, wk_now = anchor_numbers()
    # Ascertainment: the sibling in-repo underreporting forecasts across the whole
    # calibration window give DRC case reporting rates of 0.382 (25 Jul), 0.434
    # (2 Aug), 0.440 (8 Aug), 0.439 (15 Aug) and 0.420 (22 Aug) - mean 0.423 against
    # the anchor's 0.420, so the forward/calibration correction is 0.423/0.420 =
    # 1.007 and the level effect CANCELS.  No ascertainment correction is applied.
    asc = 0.423 / 0.420
    # Upside variant: the epidemic resumes at the previous week's confirmed rate
    # (4,945 - 4,294 = 651/wk, INSP N deg 086 for 8 Aug to N deg 093 for 15 Aug)
    # instead of the observed 569/wk.
    up = 651.0 / wk_now
    print("%-26s %10s %10s %10s %10s %10s"
          % ("neighbour", "21d-mean", "no-WHO-tier", "published", "asc-corr",
             "651/wk"))
    for j in NEIGHBOURS:
        print("%-26s %10.3f %10.3f %10.3f %10.3f %10.3f"
              % (j, 1 - (1 - no_g[j]) ** 4, 1 - (1 - no_t[j]) ** 4,
                 1 - (1 - base[j]) ** 4,
                 1 - (1 - min(base[j] * asc, 0.99)) ** 4,
                 1 - (1 - min(base[j] * up, 0.99)) ** 4))


if __name__ == "__main__":
    main()
