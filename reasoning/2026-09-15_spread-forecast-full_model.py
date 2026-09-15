#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border spillover forecast, BDBV 2026 -- forecast_date 2026-09-15.

Force-of-importation survival model with an effective-distance kernel.

    lambda_j(t)      = kappa * alpha_j * [ (1-phi)*Lhat_j + phi*Hhat_j ] * rho^(t/7)
    P_imported_j(+k) = 1 - exp( - INTEGRAL of lambda_j over [anchor, horizon_k] )

Every epidemiological input traces to an in-repo file:

  data/processed/DRC_numerical_data_daily.csv           national cumulative series
  data/processed/DRC_numerical_data_daily_metadata.json provenance of the above
  data/processed/uganda/numerical_data_uganda_cases.csv Uganda case series
  data/spread-summaries/spread_summary.json             per-province / per-zone dailies,
                                                        health-zone status, Uganda "ended",
                                                        Sud Ubangi / Bulu newly affected
  data/context-summaries/context_summary.json           WHO risk assessments, PoE volumes,
                                                        Sud Ubangi surveillance blackout,
                                                        Fluvial-Corridor key messages
  data/npi-summaries/npi_summary.json                   point-of-entry functioning to 12 Sep
  data/web_research/flexible_summary.json               Lancet ID model, IHR EC readiness
                                                        scores, IOM SitRep 17 CAR flag and
                                                        Ituri onward-travel fractions,
                                                        WHO Kenya Busia border feature
  data/raw/bdbv2026_mobility_data/data/osrm/processed/osrm__travel_time__static.matrix.csv
  data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/
      cross_border__poe_passengers__static.csv

Method references (web; METHOD ONLY -- no current-outbreak figure was taken online):
  Klamser PP, Zachariae A, Maier BF, Baranov O, Jongen C, Schlosser F, Brockmann D,
    "Inferring country-specific import risk of diseases from the world air
    transportation network", PLoS Comput Biol 20(1):e1011775 (2024),
    doi:10.1371/journal.pcbi.1011775 -- effective-distance import risk; the
    exit-probability at a node (a hub's throughput is shared among the origins that
    reach it) is the justification for the catchment denominator D_g below.
    Verified 2026-09-15 at https://pmc.ncbi.nlm.nih.gov/articles/PMC10843136/
  Huber C, Watts A, Thomas-Bachli A, McIntyre E, Tuite A, Khan K, Cetron M,
    Merrill RD, "Using spatial and population mobility models to inform outbreak
    response approaches in the Ebola affected area, Democratic Republic of the
    Congo, 2018-2020", Spat Spatiotemporal Epidemiol 44:100558 (2023),
    doi:10.1016/j.sste.2022.100558 -- NEW THIS RUN.  Radiation model on drive-time
    plus road-network route analysis to place points of control/entry in the DRC's
    10th EVD outbreak; for Beni the road segments carrying the highest proportion of
    screenable travellers were the routes into UGANDA AND RWANDA, while routes to
    other DRC population centres carried relatively lower proportions.  Directly
    supports both the gateway-catchment normalisation and the Uganda > Rwanda
    ordering of the land channel now that transmission has shifted into North Kivu.
    Verified 2026-09-15 via Europe PMC (EXT_ID:36707191).
  Otsuki S, Nishiura H, PLOS ONE 11(9):e0163418 (2016),
    doi:10.1371/journal.pone.0163418 -- hazard-based importation model on effective
    distance; travel restriction achieved only ~20% relative risk reduction, which is
    why the exit-control multipliers chi are kept small.  Verified 2026-09-15.
  Kramer AM, Pulliam JT, Alexander LW, Park AW, Rohani P, Drake JM,
    R Soc Open Sci 3(8):160294 (2016), doi:10.1098/rsos.160294 -- generalised gravity
    model; an international border reduced transmission probability ~6-fold (fitted
    border multiplier ~0.167).  Verified 2026-09-15.
  van Zandvoort K, Procter SR, Azam JM, Sherratt K, Davies NG,
    Eurosurveillance 31(24):2600508 (2026), doi:10.2807/1560-7917.ES.2026.31.24.2600508
    -- 28 confirmed epidemic-linked Ebola cases outside Africa since 1976; EXCLUDING
    medical evacuations the crude risk since 2000 is 0.17 cases outside Africa per
    1,000 reported cases in Africa.  A LOWER reference for a land neighbour, since the
    paper itself states neighbouring countries are at greatest risk of cross-border
    spread.  Verified 2026-09-15 via Europe PMC.
  Althaus CL, Lancet Infect Dis 2015;15(5):507-8 -- NB dispersion k = 0.18.
  Toth DJA et al., Emerg Infect Dis 21(8):1402-8 (2015) -- R = 0.3 (immediate
    isolation) / 2.9 (delayed) for a single introduction.
  Rugarabamu S et al., Epidemiologia 2022;3(1):68-80,
    doi:10.3390/epidemiologia3010007 -- DRC -> Tanzania land/lake/air pathways all
    rated HIGH, land crossing the most likely pathway.  Verified 2026-09-15.
"""

import csv
import datetime
import math
import os

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OSRM = os.path.join(REPO, "data/raw/bdbv2026_mobility_data/data/osrm/processed/"
                          "osrm__travel_time__static.matrix.csv")
POE = os.path.join(REPO, "data/raw/bdbv2026_mobility_data/data/cross-border-movements/"
                         "processed/cross_border__poe_passengers__static.csv")
DRC_TS = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
UGA_TS = os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_cases.csv")
OUT_CSV = os.path.join(REPO, "forecasts/spread/2026-09-15_full.csv")

FORECAST_DATE = datetime.date(2026, 9, 15)    # Tuesday, from the run context
ANCHOR_DATE = datetime.date(2026, 9, 12)      # INSP SitRep N.121, reporting day 12 Sep
WINDOW_START = datetime.date(2026, 8, 23)     # 21-day activity window to the anchor
UGA_LAST_CASE = datetime.date(2026, 6, 21)
SOURCE_COUNTRIES = "DRC"

# Reporting week-ending is SUNDAY.  WHO's weekly external situation reports carry
# "data as of" 6 Sep (report 17), 30 Aug (16; report 17 states it added 586 cases to
# report 16's total, and 6,686 - 586 = 6,100 = the CSV row for 2026-08-30), 23 Aug
# (15), 16 Aug (14), 9 Aug (13), 2 Aug (12) and 26 Jul (11) -- all Sundays.
# The four Sundays on/after forecast_date 2026-09-15 (a Tuesday):
HORIZON_DATES = [datetime.date(2026, 9, 20), datetime.date(2026, 9, 27),
                 datetime.date(2026, 10, 4), datetime.date(2026, 10, 11)]

TAU = 450.0        # effective-distance decay, minutes of road travel time
PHI = 0.50         # share of the Uganda hazard carried by the hub channel
F = [0.05, 0.35, 0.72, 0.90]
LANCET_W = 0.25    # log-space weight on the Lancet Infect Dis 12-week hazards
TIER_W = 0.40      # log-space weight on WHO's own importation tier

# ---------------------------------------------------------------------------
# 1.  National epidemiology at the anchor.
# ---------------------------------------------------------------------------
# Provincial daily NEW confirmed cases, 2026-08-23 .. 2026-09-12 (the 21 days to the
# anchor), quoted from the province records of data/spread-summaries/spread_summary.json
# (INSP SitReps N.101 - N.121).  Order below:
PROV_ORDER = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas Uele", "Sud Ubangi"]
PROV_DAILY = {
    "2026-08-23": (48, 14,  8, 0, 0, 0),   # N.101
    "2026-08-24": (61,  7,  3, 0, 1, 0),   # N.102, Ganga (Bas Uele) newly affected
    "2026-08-25": (34, 18,  5, 0, 0, 0),   # N.103
    "2026-08-26": (52, 22,  5, 2, 0, 0),   # N.104, Biena + Manguredjipa newly affected
    "2026-08-27": (43, 13, 11, 2, 0, 0),   # N.105
    "2026-08-28": (66, 12,  4, 0, 0, 0),   # N.106
    "2026-08-29": (61, 28,  7, 0, 0, 0),   # N.107
    "2026-08-30": (44,  8,  6, 0, 1, 0),   # N.108
    "2026-08-31": (49, 32,  5, 0, 0, 0),   # N.109, Lubero + Mutwanga return
    "2026-09-01": (39, 20,  4, 1, 0, 0),   # N.110
    "2026-09-02": (60, 25,  5, 2, 0, 0),   # N.111
    "2026-09-03": (60, 25,  9, 0, 0, 0),   # N.112, Logo returns after 3 Aug
    "2026-09-04": (53, 31,  2, 0, 0, 0),   # N.113, Kayna (North Kivu) newly affected
    "2026-09-05": (49, 31,  2, 0, 0, 0),   # N.114
    # N.115 (reporting day 6 Sep) is not summarised in spread_summary.json.  Its
    # provincial split is RECOVERED EXACTLY from the cumulatives that ARE quoted:
    #   Ituri      5,406 (N.116) - 41 (N.116 new) - 5,326 (N.114) = 39
    #   North Kivu 1,066 (N.116) - 27 (N.116 new) - 1,000 (N.114) = 39
    #   Haut-Uele    256 (N.116) -  3 (N.116 new) -   249 (N.114) =  4
    # 39 + 39 + 4 = 82 = the national delta 6,686 - 6,604 in the daily CSV.
    "2026-09-06": (39, 39,  4, 0, 0, 0),   # N.115, provincial split derived
    "2026-09-07": (41, 27,  3, 0, 0, 0),   # N.116
    "2026-09-08": (55, 27,  2, 2, 0, 0),   # N.117
    "2026-09-09": (47, 46,  6, 0, 0, 0),   # N.118
    "2026-09-10": (30, 43,  6, 0, 0, 1),   # N.119, Bulu (Sud Ubangi) newly affected
    "2026-09-11": (33, 50,  6, 1, 1, 0),   # N.120, Bas Uele after >10 days
    "2026-09-12": (44, 37,  3, 3, 0, 0),   # N.121  <- ANCHOR
}

# Provincial cumulative confirmed cases QUOTED in the province records, used to pin
# each province's 21-day window independently of the daily sums.
# (checkpoint date, quoted cumulative, sitrep)
PROV_CHECK = [
    ("Ituri",      "2026-08-29", 4972, "N.107"),
    ("Ituri",      "2026-09-12", 5615, "N.121"),
    ("North Kivu", "2026-08-26",  775, "N.104"),
    ("North Kivu", "2026-08-29",  828, "N.107"),
    ("North Kivu", "2026-09-12", 1269, "N.121"),
    ("Haut-Uele",  "2026-09-03",  245, "N.112"),
    ("Haut-Uele",  "2026-09-12",  279, "N.121"),
    ("Tshopo",     "2026-09-12",   28, "N.121"),
    ("Bas Uele",   "2026-09-12",    5, "N.120/N.121"),
    ("Sud Ubangi", "2026-09-12",    1, "N.119/N.121"),
]
# Cumulative on the day BEFORE the window opens (2026-08-22), derived by subtracting
# the quoted dailies from the quoted checkpoints above; asserted in main().
PROV_CUM_START = {"Ituri": 4607, "North Kivu": 714, "Haut-Uele": 173,
                  "Tshopo": 15, "Bas Uele": 2, "Sud Ubangi": 0, "South Kivu": 0}


def load_drc_series():
    """Clean cumulative confirmed cases/deaths by date from the daily CSV.

    DRC_numerical_data_daily_metadata.json records that the series is the INRB-UMIE
    GitHub mirror of the INSP sitrep files, with the insp_fallback block pointing at
    SitRep N.121 for 12 September 2026 (https://insp.cd/sitrep-n121-mvebdb-12-09-2026/,
    PDF SitRep_MVEBDB_121_12_09_2026.pdf), values 7,200 / 3,475.  Cross-checked below
    against the figures quoted in spread_summary.json.
    """
    out = {}
    with open(DRC_TS) as fh:
        for row in csv.DictReader(fh):
            v = row["national_cumulative_confirmed_cases"]
            d = row["national_cumulative_confirmed_deaths"]
            if v:
                out[row["date"]] = (int(v), int(d) if d else None)
    return out


def build_zone_activity():
    """A_z: confirmed cases per DRC health zone, 2026-08-23 .. 2026-09-12.

    Composition from the INSP per-zone daily breakdowns quoted in the province records
    of data/spread-summaries/spread_summary.json.  Days without a published per-zone
    split are NOT allocated; each province's allocated composition is rescaled to its
    observed 21-day total.  That rescaling is the only approximation in this layer.
    Haut-Uele is partially, Tshopo / Bas Uele / Sud Ubangi fully enumerated.
    Unallocated days: 2026-09-06 (N.115 not summarised), 2026-09-09 (N.118) and
    2026-09-10 (N.119), which publish provincial but not per-zone splits.
    """
    ituri_days = {
        "2026-08-23": {"Bunia": 19, "Rwampara": 11, "Mangala": 6, "Nizi": 3,
                       "Mongbwalu": 2, "Nia Nia": 2, "Kilo": 1, "Komanda": 1,
                       "Lita": 1, "Lolwa": 1, "Tchomia": 1},
        "2026-08-24": {"Bunia": 14, "Bambu": 12, "Nizi": 10, "Lita": 7,
                       "Rwampara": 7, "Mangala": 6, "Komanda": 2, "Boga": 1,
                       "Mongbwalu": 1, "Nyankunde": 1},
        "2026-08-25": {"Bambu": 9, "Nia Nia": 6, "Nizi": 6, "Bunia": 5,
                       "Mambasa": 3, "Mongbwalu": 2, "Lolwa": 1, "Nyankunde": 1,
                       "Rwampara": 1},
        "2026-08-26": {"Bunia": 19, "Mangala": 9, "Rwampara": 9, "Nizi": 8,
                       "Komanda": 4, "Bambu": 1, "Mandima": 1, "Mongbwalu": 1},
        "2026-08-27": {"Bunia": 11, "Bambu": 7, "Rwampara": 5, "Komanda": 4,
                       "Lita": 4, "Nia Nia": 4, "Nizi": 4, "Fataki": 1, "Gety": 1,
                       "Mangala": 1, "Tchomia": 1},
        "2026-08-28": {"Bunia": 28, "Mangala": 14, "Nizi": 6, "Rwampara": 4,
                       "Komanda": 3, "Mandima": 3, "Lita": 2, "Mongbwalu": 2,
                       "Nia Nia": 2, "Aru": 1, "Bambu": 1},
        "2026-08-29": {"Bunia": 17, "Mangala": 9, "Nia Nia": 9, "Lita": 8,
                       "Nizi": 6, "Rwampara": 6, "Komanda": 2, "Bambu": 1,
                       "Damas": 1, "Mongbwalu": 1, "Tchomia": 1},
        "2026-08-30": {"Mangala": 10, "Nizi": 10, "Bunia": 5, "Rwampara": 5,
                       "Komanda": 4, "Bambu": 3, "Lolwa": 3, "Fataki": 2,
                       "Mongbwalu": 1, "Nia Nia": 1},
        "2026-08-31": {"Mangala": 11, "Bunia": 10, "Komanda": 9, "Rwampara": 7,
                       "Bambu": 4, "Lita": 2, "Mongbwalu": 2, "Nizi": 2,
                       "Drodro": 1, "Nia Nia": 1},
        "2026-09-01": {"Rwampara": 7, "Bunia": 6, "Mangala": 6, "Nizi": 6,
                       "Komanda": 5, "Lita": 4, "Mongbwalu": 3, "Fataki": 1,
                       "Rimba": 1},
        "2026-09-02": {"Bunia": 31, "Mangala": 8, "Rwampara": 7, "Nizi": 5,
                       "Bambu": 3, "Nia Nia": 2, "Tchomia": 2, "Lita": 1,
                       "Mongbwalu": 1},
        "2026-09-03": {"Bunia": 11, "Nizi": 8, "Mangala": 7, "Mongbwalu": 7,
                       "Komanda": 6, "Lita": 6, "Rwampara": 6, "Nia Nia": 3,
                       "Bambu": 2, "Damas": 2, "Logo": 1, "Tchomia": 1},
        "2026-09-04": {"Bunia": 16, "Mangala": 9, "Komanda": 6, "Nizi": 5,
                       "Rwampara": 5, "Lita": 3, "Lolwa": 3, "Mandima": 2,
                       "Bambu": 1, "Drodro": 1, "Logo": 1, "Mongbwalu": 1},
        "2026-09-05": {"Bunia": 12, "Nizi": 12, "Mongbwalu": 8, "Nia Nia": 5,
                       "Komanda": 3, "Lita": 3, "Rwampara": 3, "Mangala": 2,
                       "Kilo": 1},
        # 2026-09-06 (N.115): no per-zone split published.
        "2026-09-07": {"Bunia": 14, "Mangala": 5, "Rwampara": 5, "Komanda": 4,
                       "Mongbwalu": 4, "Lita": 3, "Nizi": 2, "Tchomia": 2,
                       "Mandima": 1, "Nia Nia": 1},
        "2026-09-08": {"Bunia": 21, "Nizi": 14, "Rwampara": 7, "Damas": 2,
                       "Lita": 2, "Mandima": 2, "Mangala": 2, "Mongbwalu": 2,
                       "Komanda": 1, "Nia Nia": 1, "Tchomia": 1},
        # 2026-09-09 (N.118) and 2026-09-10 (N.119): provincial totals only.
        "2026-09-11": {"Bunia": 12, "Mongbwalu": 5, "Komanda": 4, "Nia Nia": 3,
                       "Tchomia": 3, "Mandima": 2, "Nizi": 2, "Bambu": 1,
                       "Rwampara": 1},
        "2026-09-12": {"Bunia": 14, "Rwampara": 6, "Komanda": 5, "Nia Nia": 5,
                       "Mongbwalu": 4, "Damas": 3, "Lita": 3, "Mangala": 2,
                       "Mandima": 1, "Tchomia": 1},
    }
    nk_days = {
        "2026-08-23": {"Katwa": 6, "Beni": 3, "Kalunguta": 2, "Musienene": 2,
                       "Butembo": 1},
        "2026-08-24": {"Katwa": 3, "Butembo": 2, "Beni": 1, "Oicha": 1},
        "2026-08-25": {"Katwa": 9, "Butembo": 6, "Musienene": 2, "Kalunguta": 1},
        "2026-08-26": {"Katwa": 8, "Butembo": 6, "Beni": 4, "Musienene": 2,
                       "Biena": 1, "Manguredjipa": 1},
        "2026-08-27": {"Katwa": 5, "Beni": 4, "Butembo": 3, "Masereka": 1},
        "2026-08-28": {"Butembo": 5, "Katwa": 4, "Beni": 2, "Musienene": 1},
        "2026-08-29": {"Katwa": 12, "Beni": 8, "Butembo": 4, "Musienene": 3,
                       "Vuhovi": 1},
        "2026-08-30": {"Beni": 2, "Mabalako": 2, "Butembo": 1, "Katwa": 1,
                       "Masereka": 1, "Musienene": 1},
        "2026-08-31": {"Katwa": 14, "Butembo": 9, "Musienene": 4, "Beni": 3,
                       "Lubero": 1, "Mutwanga": 1},
        "2026-09-01": {"Butembo": 6, "Beni": 5, "Katwa": 4, "Masereka": 2,
                       "Lubero": 1, "Mabalako": 1, "Manguredjipa": 1},
        "2026-09-02": {"Katwa": 8, "Butembo": 6, "Beni": 5, "Musienene": 2,
                       "Lubero": 1, "Mabalako": 1, "Masereka": 1, "Oicha": 1},
        "2026-09-03": {"Katwa": 11, "Butembo": 7, "Beni": 5, "Kalunguta": 1,
                       "Masereka": 1},
        "2026-09-04": {"Katwa": 13, "Musienene": 7, "Butembo": 4, "Beni": 1,
                       "Biena": 1, "Kayna": 1, "Kyondo": 1, "Lubero": 1,
                       "Manguredjipa": 1, "Vuhovi": 1},
        "2026-09-05": {"Butembo": 7, "Beni": 6, "Biena": 5, "Katwa": 5,
                       "Kyondo": 4, "Masereka": 2, "Lubero": 1, "Mabalako": 1},
        # 2026-09-06 (N.115): no per-zone split published.
        "2026-09-07": {"Katwa": 11, "Musienene": 6, "Beni": 5, "Butembo": 3,
                       "Manguredjipa": 1, "Vuhovi": 1},
        "2026-09-08": {"Katwa": 9, "Butembo": 6, "Beni": 4, "Kalunguta": 2,
                       "Kyondo": 2, "Vuhovi": 2, "Lubero": 1, "Musienene": 1},
        # 2026-09-09 (N.118) and 2026-09-10 (N.119): provincial totals only.
        "2026-09-11": {"Katwa": 14, "Beni": 9, "Butembo": 5, "Kalunguta": 5,
                       "Lubero": 5, "Masereka": 4, "Musienene": 3, "Mutwanga": 2,
                       "Vuhovi": 2, "Mabalako": 1},
        "2026-09-12": {"Beni": 14, "Katwa": 10, "Butembo": 6, "Musienene": 2,
                       "Biena": 1, "Kalunguta": 1, "Masereka": 1, "Mutwanga": 1,
                       "Vuhovi": 1},
    }
    hu_days = {
        "2026-08-23": {"Wamba": 5, "Boma Mangbetu": 2, "Isiro": 1},
        "2026-08-24": {"Isiro": 2, "Wamba": 1},
        "2026-08-25": {"Isiro": 4, "Wamba": 1},
        "2026-08-26": {"Isiro": 4, "Wamba": 1},
        "2026-08-27": {"Wamba": 6, "Pawa": 4, "Isiro": 1},
        "2026-08-28": {"Wamba": 4},
        "2026-08-29": {"Pawa": 4, "Isiro": 2, "Boma Mangbetu": 1},
        "2026-08-30": {"Pawa": 5, "Wamba": 1},
        "2026-08-31": {"Pawa": 4, "Wamba": 1},
        "2026-09-01": {"Isiro": 4},
        "2026-09-02": {"Pawa": 2, "Isiro": 1, "Rungu": 1, "Wamba": 1},
        "2026-09-03": {"Wamba": 4, "Isiro": 3, "Boma Mangbetu": 2},
        "2026-09-04": {"Isiro": 1, "Pawa": 1},
        "2026-09-05": {"Isiro": 2},
        # 2026-09-06 (N.115): no per-zone split published.
        "2026-09-07": {"Pawa": 3},
        "2026-09-08": {"Wamba": 2},
        # 2026-09-09 (N.118) and 2026-09-10 (N.119): provincial totals only.
        "2026-09-11": {"Pawa": 5, "Isiro": 1},
        "2026-09-12": {"Boma Mangbetu": 3},
    }
    # Tshopo, Bas Uele and Sud Ubangi are FULLY enumerated over the window.
    tshopo = {"Makiso Kisangani": 4, "Bafwasende": 6, "Mangobo": 2, "Kabondo": 1}
    basuele = {"Ganga": 3}
    sudubangi = {"Bulu": 1}

    def collapse(days):
        agg = {}
        for day in days.values():
            for z, n in day.items():
                agg[z] = agg.get(z, 0) + n
        return agg

    return {
        "Ituri": collapse(ituri_days),
        "North Kivu": collapse(nk_days),
        "Haut-Uele": collapse(hu_days),
        "Tshopo": tshopo,
        "Bas Uele": basuele,
        "Sud Ubangi": sudubangi,
        "South Kivu": {},
    }, {"Ituri": ituri_days, "North Kivu": nk_days, "Haut-Uele": hu_days}


# ---------------------------------------------------------------------------
# 2.  Exit-control multiplier by province of origin, at the anchor.
#     Evidence: npi_summary.json #13 (national point-of-entry / point-of-control
#     record, INSP reporting days 7-12 September 2026, corroborated by WHO and
#     Africa CDC) and context_summary.json #219, #220, #225, #226, #227, #228.
#       Ituri       1.05  -- LOWERED from 1.10.  ALL strategic points of entry and
#                            control were functional (100%) on 7, 9, 10, 11 and
#                            12 September, against only ONE of eleven (9.1%) on
#                            5 September; national reporting completeness rose
#                            71.1% -> 84.6% -> 88.0% -> 86.3% -> 88.9% -> 90.6%.
#                            NOT taken to 1.00: on 12 Sep only 40% of intercepted
#                            bodies were swabbed or secured -- three of five bodies
#                            passed the Kasenyi (Tchomia) and Mahagi (Anzida,
#                            Barriere DGDA) points of control without swab
#                            documentation -- insecurity still prevents commissioning
#                            of Avakubi, the Nzebi strike over non-payment continues
#                            and supervision mobility is insufficient at Rwampara
#                            and Bunia.
#       North Kivu  1.00  -- UNCHANGED, still the highest alert yield in the country
#                            (Mususa validated and referred 10 Sep; Maboya validated
#                            after in-depth investigation and referred 11 Sep).
#                            Countervailing but not enough to move it: community
#                            engagement actors unpaid for more than three months
#                            (context #226).
#       South Kivu  1.10  -- UNCHANGED.  Completeness 55.5%; Kavimvira, Kalundu Port
#                            SNCC and Baraka still have no isolation facility.
#                            Weight is nil: 0 cases in the window.
#       Haut-Uele   1.30  -- UNCHANGED at the ceiling.  Completeness 54.5% (11 Sep);
#                            five points of entry and control (Dusu, Apodo, Aungba,
#                            Gossamu, Doko) did not report on 12 Sep for want of
#                            network; providers unpaid for more than two months.
#                            84 thermoflash thermometers arrived on 10 Sep -- logged,
#                            too small to move the multiplier.
#       Tshopo      1.15  -- UNCHANGED.  18 of 30 planned points of control activated
#                            (60%) on 8, 10, 11 and 12 Sep; 12 of 30 on 9 Sep.
#       Bas Uele    1.25  -- RAISED from 1.20, reversing last run's cut.  NO
#                            point-of-entry report was received from the province on
#                            9 or 10 September; WHO put its point-of-entry reporting
#                            completeness at 34.6% on 6 September; roads are
#                            impassable and its community-engagement actors are
#                            without transport and demotivated; the Rubi Lisanga
#                            reference health centre was closed for 23 days; and one
#                            of the two exits from isolation on 12 Sep was a patient
#                            who had escaped.
#       Sud Ubangi  1.35  -- NEW, and the new ceiling.  The province transmits NO
#                            surveillance data at all: every alert indicator is
#                            carried as "not available" on 11 and 12 September and it
#                            appears in none of the report's point-of-entry,
#                            infection-prevention, case-management, risk-communication
#                            or logistics sections (context #225); contact listing
#                            around its first case was still under way on 11 Sep.
#     MAGNITUDE is a STRUCTURAL PRIOR, deliberately small: DRC screened 97.4-98.5% of
#     180,000-270,000 daily crossings in the week to the anchor and generated only
#     1-7 alerts a day, and Otsuki & Nishiura (2016) put the relative importation-risk
#     reduction achievable by travel restriction at about 20%.
# ---------------------------------------------------------------------------
CHI = {"Ituri": 1.05, "North Kivu": 1.00, "South Kivu": 1.10,
       "Haut-Uele": 1.30, "Tshopo": 1.15, "Bas Uele": 1.25, "Sud Ubangi": 1.35}

# ---------------------------------------------------------------------------
# 3.  Border gateways.  s_g = mean daily passengers.
#     Uganda: OBSERVED (cross_border__poe_passengers__static.csv, Imperial College
#     MRC GIDA report of 18 May 2026 citing sitreps), asserted against the file.
#     Tchomia (Lake Albert boat traffic to Ntoroko) has no PoE row in that file and is
#     a STRUCTURAL PRIOR at 150/day, retained from earlier runs.
#     All non-Uganda gateways are STRUCTURAL PRIORS on the same scale, UNCHANGED since
#     the 2026-08-04 run so that week-on-week movement is driven by the epidemiology
#     and not by re-tuning the priors.
# ---------------------------------------------------------------------------
GATES = {
    "Uganda": {"Kamango": 1308, "Mutwanga": 1047, "Mahagi": 593, "Aru": 566,
               "Ariwara": 448, "Boga": 264, "Binza": 131, "Tchomia": 150},
    "South Sudan": {"Aba": 300, "Aru": 250, "Ariwara": 200, "Faradje": 150,
                    "Dungu": 80, "Doruma": 50},
    "Rwanda": {"Goma": 3000, "Ruzizi": 900, "Kabare": 600},
    "Burundi": {"Uvira": 1200},
    "Tanzania": {"Kalemie": 120, "Uvira": 100, "Moba": 40},
    "Zambia": {"Sakania": 400, "Kasenga": 100, "Pweto": 60, "Kilwa": 40},
    "Central African Republic": {"Zongo": 500, "Yakoma": 60, "Mobayi Mbongo": 60,
                                 "Bondo": 60, "Monga": 40, "Bili (Bas-Uele)": 30,
                                 "Ango": 30},
    "Republic of the Congo": {"Kinshasa": 2000, "Libenge": 60, "Gemena": 20},
    "Angola": {"Lukula": 300, "Muanda": 200, "Kahemba": 150, "Kasongo Lunda": 150},
    "Kenya": {},          # no DRC land border -- Uganda transit, see KENYA_TRANSIT
}
KENYA_TRANSIT = 0.06      # share of the Uganda land channel reaching Kenya

# H_j: relative volume of LONG-RANGE travel out of the affected region into country j
# (regional trunk road + air + river), Uganda = 1.00.  STRUCTURAL PRIOR.
# THREE CHANGES THIS RUN, all evidenced in direction:
#   Republic of the Congo 0.20 -> 0.24.  The outbreak reached a SEVENTH province on
#     10 September: Bulu health zone, SUD UBANGI, whose Libenge crossing faces the
#     Republic of the Congo's Likouala.  The case is a 23-year-old man who left South
#     Kivu on 10 July and TRANSITED KISANGANI (a room of the REKAPI polyclinic in
#     Kabondo, Tshopo, was decontaminated after his passage) -- realised long-range
#     dissemination down the river axis, not a modelled one.  INSP's own key messages
#     for 11 and 12 September call for preparedness to be strengthened in "the
#     provinces of the Fluvial Corridor" (context_summary.json #224), and Kisangani
#     is still confirming (Mangobo 12 Sep, Bafwasende 11 and 12 Sep).  Held below a
#     larger move because Tshopo + Sud Ubangi together carry only 14 of the window's
#     1,686 cases, because of the "Fleuve Congo Sans Ebola" river-corridor initiative
#     (floating laboratories and isolation hubs at Kisangani, Mbandaka, Kwamouth and
#     Kinshasa; flexible_summary.json #125), and because IOM reports no positive case
#     on any vessel arriving at Kinshasa by riverine route (#78).
#   Central African Republic 0.10 -> 0.14.  IOM Multi-Country SitRep No. 17
#     (31 Aug - 6 Sep 2026, posted 11 September; flexible_summary.json #206)
#     explicitly flags "high risk of cross-border spread to the Central African
#     Republic prefectures of Haut-Mbomou and Mbomou given transmission in Haut-Uele
#     and Bas-Uele", citing porous borders, informal crossings and movement linked to
#     trade, family ties, health-care seeking, livelihoods, displacement and
#     insecurity.  Corroborating in-repo movement: Bas-Uele's Ganga confirmed again on
#     11 September after more than ten days, Haut-Uele's Isiro / Pawa / Boma Mangbetu
#     confirmed on 11-12 September, and Sud Ubangi's Zongo crossing faces Bangui.
#   Tanzania 0.10 -> 0.12.  The same IOM SitRep reports DTM findings that nearly 4%
#     of travellers leave Ituri for other locations across DRC, including Kinshasa,
#     "as well as to other countries including Uganda and TANZANIA" -- the first
#     in-repo mobility observation that names Tanzania as a destination of travellers
#     out of the epicentre province.  A small move: the observation is a share of
#     journeys, not a directed volume, and South Kivu (Tanzania's nearest affected
#     province by lake) remains at zero.
#   Uganda, Kenya, Rwanda, South Sudan, Burundi, Zambia, Angola UNCHANGED.
HUB = {
    "Uganda": 1.00, "Kenya": 0.25, "Rwanda": 0.18, "Tanzania": 0.12,
    "South Sudan": 0.14, "Burundi": 0.05, "Zambia": 0.06, "Angola": 0.06,
    "Republic of the Congo": 0.24, "Central African Republic": 0.14,
}

# WHO BVD-specific readiness self-assessment, third quarter 2026, 11 readiness
# domains, average percentage -- published in the second IHR Emergency Committee
# meeting report of 28 August 2026 (in-repo flexible_summary.json #152).
# No data were published for Burundi or Kenya.  No newer assessment exists in the
# repository at this anchor, so these are UNCHANGED.
READINESS = {
    "Rwanda": 94.0, "Zambia": 70.0, "South Sudan": 65.0, "Angola": 64.0,
    "Tanzania": 53.0, "Republic of the Congo": 50.0,
    "Central African Republic": 38.0,
}
# Countries with no published score, placed by judgment (STRUCTURAL PRIOR), all
# UNCHANGED this run:
#   Uganda 96 -- the only neighbour with a demonstrated BVD detection-and-containment
#     record this year (20 confirmed cases, 831/836 contacts all completing 21-day
#     follow-up, outbreak declared over 28 Jul 2026), mobile laboratories at the Bwera
#     and Arua border points, and a published 7-1-7 Early Action Review meeting all
#     three timeliness targets (Emerg Infect Dis 32(10), 1 Sep 2026; #175).  It is the
#     calibration country, so alpha == 1.00 by construction.
#   Kenya 88 -- WHO assessed its designated isolation units and finalised SOPs for a
#     potential importation event (12 Jul 2026, context #22); in August 2026 KNPHI
#     with WHO and IOM trained 35 health workers and engaged 45 border stakeholders at
#     Busia, Malaba and Lwakhakha, each crossing leaving with its own preparedness and
#     response work plan (WHO Kenya feature, 10 Sep 2026; flexible_summary.json #205).
#     HELD at 88 rather than raised because the same feature names a residual gap --
#     screening of small-scale traders at Busia One-Stop Border Post runs only
#     08:00-18:00, with no night-time screening for want of staff.
#   Burundi 60 -- readiness gaps named among the largest on the continent alongside
#     South Sudan and CAR (#39), IOM Priority 1b (#128, #206).
READINESS_JUDGED = {"Uganda": 96.0, "Kenya": 88.0, "Burundi": 60.0}

NEIGHBOURS = ["Uganda", "South Sudan", "Rwanda", "Kenya", "Burundi",
              "Central African Republic", "Republic of the Congo", "Tanzania",
              "Zambia", "Angola"]

# Lancet Infect Dis (Chamla, Belizaire, Co, Jinadu, Mamadu, Atagbaza; WHO),
# 25 Jun 2026, doi:10.1016/S1473-3099(26)00320-8 -- in-repo flexible_summary.json #5.
# 12-week importation probabilities.  The published values supersede the earlier SSRN
# preprint's (Uganda 79.9 / South Sudan 37.5 / Rwanda 3.0 / Burundi 0.4).
LANCET_12WK = {"Uganda": 0.942, "South Sudan": 0.693, "Rwanda": 0.086,
               "Burundi": 0.020}

# WHO's own importation tier, applied as a log-space constraint on the two members of
# that tier whose exposure the road kernel systematically under-sees.
#   * WHO weekly external situation report, data as of 16 Aug 2026 (context #49, #193):
#     "Uganda, South Sudan and the Central African Republic remaining at particularly
#     high risk of importation given their proximity, established cross-border
#     population movements and connectivity along major mobility corridors."
#   * WHO IHR Emergency Committee, second meeting report, 28 Aug 2026 (#155): "beyond
#     possible reintroduction into Uganda, the risk is highest for South Sudan,
#     reflecting its connectivity with the DRC"; CAR explicitly "not included at the
#     time the modelled estimates were calculated".
#   * WHO weekly external situation report 17, data as of 6 Sep 2026
#     (spread_summary.json, DRC record): risk of further spread VERY HIGH within the
#     country and HIGH for neighbouring countries sharing land borders, low elsewhere
#     in Africa and globally; the outbreak remains a PHEIC.
# South Sudan 0.30 UNCHANGED.  CAR 0.08 -> 0.10, on IOM SitRep 17's named-prefecture
# flag of 11 September (see HUB above).  BOTH FRACTIONS ARE STRUCTURAL PRIORS.
TIER_REF_FRACTION = {"South Sudan": 0.30, "Central African Republic": 0.10}


def read_matrix(path):
    with open(path) as fh:
        rdr = csv.reader(fh)
        hdr = next(rdr)
        cols = hdr[1:]
        idx = {c: i for i, c in enumerate(cols)}
        mat = {}
        for row in rdr:
            mat[row[0]] = row[1:]
    return mat, idx, cols


def main():
    # ---- 1. epidemiology ------------------------------------------------
    series = load_drc_series()
    # anchor and the four preceding 7-day boundaries, cross-checked against the INSP
    # figures quoted in spread_summary.json (DRC country record).
    assert series["2026-09-12"] == (7200, 3475), series["2026-09-12"]   # N.121
    assert series["2026-09-05"] == (6604, 3175)                         # N.114
    assert series["2026-08-29"][0] == 6041                              # N.107
    assert series["2026-08-22"][0] == 5514                              # N.100
    assert series["2026-08-15"][0] == 4945                              # N.093
    assert series["2026-06-21"][0] == 1048
    # The days that carry the recovered N.115 split must be present and consistent.
    assert series["2026-09-06"][0] - series["2026-09-05"][0] == 82
    assert series["2026-09-07"][0] - series["2026-09-06"][0] == 71      # N.116
    assert series["2026-09-10"][0] - series["2026-09-09"][0] == 80      # N.119

    cum_anchor = series["2026-09-12"][0]
    win_target = cum_anchor - series["2026-08-22"][0]                   # 1686

    # 21-day window reconciliation: provincial daily splits vs the cumulatives.
    prov_win = {p: 0 for p in PROV_ORDER}
    for tup in PROV_DAILY.values():
        for p, n in zip(PROV_ORDER, tup):
            prov_win[p] += n
    win_alloc = sum(prov_win.values())
    # Every province's daily sum reproduces every cumulative checkpoint QUOTED by INSP.
    for prov, dstr, quoted, tag in PROV_CHECK:
        run = PROV_CUM_START[prov]
        for day in sorted(PROV_DAILY):
            if day > dstr:
                break
            run += PROV_DAILY[day][PROV_ORDER.index(prov)]
        assert run == quoted, (prov, dstr, run, quoted, tag)
    # And the national window closes EXACTLY -- no unattributed case this run.
    assert win_alloc == win_target, (win_alloc, win_target)
    assert len(PROV_DAILY) == 21
    assert min(PROV_DAILY) == WINDOW_START.isoformat()
    assert max(PROV_DAILY) == ANCHOR_DATE.isoformat()

    # weekly national confirmed cases, 7-day windows ending at the anchor
    wk = []
    for back in (21, 14, 7, 0):
        d1 = ANCHOR_DATE - datetime.timedelta(days=back)
        d0 = d1 - datetime.timedelta(days=7)
        wk.append(series[d1.isoformat()][0] - series[d0.isoformat()][0])
    assert wk == [569, 527, 563, 596], wk

    # forward pressure: OLS log-linear slope over the four weekly counts, damped 50%
    ys = [math.log(v) for v in wk]
    xs = [0.0, 1.0, 2.0, 3.0]
    xbar, ybar = sum(xs) / 4, sum(ys) / 4
    slope = (sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
             / sum((x - xbar) ** 2 for x in xs))
    rho = math.exp(0.5 * slope)          # 50% damping, STRUCTURAL PRIOR

    # Calibration window: Uganda has been at risk and event-free over
    # 2026-06-22 .. 2026-09-12 inclusive = 83 days = 11.857 weeks, and the DRC cases
    # that generated that exposure accrued over exactly the same 83 days (cumulative
    # 1,048 on 21 Jun -> 7,200 at the anchor).
    cal_days = (ANCHOR_DATE - UGA_LAST_CASE).days                       # 83
    cal_weeks = cal_days / 7.0                                          # 11.857
    a_cal = (cum_anchor - series["2026-06-21"][0]) / cal_weeks
    a_recent = float(wk[-1])
    pressure_ratio = a_recent / a_cal
    h_uga_cal = 0.5 / cal_weeks          # Jeffreys Gamma(0.5, T) posterior mean

    # Uganda's own case series must confirm the zero-event record.
    with open(UGA_TS) as fh:
        urows = list(csv.DictReader(fh))
    assert urows[-1]["cumulative_confirmed_cases"] == "20"
    assert all(int(r["new_confirmed_cases"]) == 0
               for r in urows if r["date"] > UGA_LAST_CASE.isoformat())

    # Uganda gateway throughputs must match the in-repo observed PoE file exactly.
    with open(POE) as fh:
        observed = {r["nom"]: int(r["mean_daily_passengers"])
                    for r in csv.DictReader(fh)}
    assert observed == {"Ariwara": 448, "Aru": 566, "Binza": 131, "Boga": 264,
                        "Kamango": 1308, "Mahagi": 593, "Mutwanga": 1047}, observed
    for z, s in observed.items():
        assert GATES["Uganda"][z] == s, (z, s, GATES["Uganda"].get(z))
    assert "Tchomia" not in observed        # structural prior, not observed

    # ---- 2. land channel ------------------------------------------------
    mat, idx, cols = read_matrix(OSRM)
    all_zones = list(mat.keys())
    assert len(all_zones) == 519

    def tt(z, g):
        v = mat[z][idx[g]]
        return None if v in ("NA", "") else float(v)

    gate_names = sorted({g for gs in GATES.values() for g in gs})
    D = {}
    for g in gate_names:
        s = 0.0
        for z in all_zones:
            t = tt(z, g)
            if t is not None:
                s += math.exp(-t / TAU)
        D[g] = s

    zone_act, zone_days = build_zone_activity()
    A = {}
    coverage = {}
    for prov, zones in zone_act.items():
        alloc = sum(zones.values())
        target = prov_win.get(prov, 0)
        coverage[prov] = (alloc, target)
        if alloc == 0 or target == 0:
            continue
        k = target / alloc
        for z, n in zones.items():
            A[(prov, z)] = A.get((prov, z), 0.0) + n * k
    assert abs(sum(A.values()) - win_alloc) < 1e-6

    L = {}
    for j in NEIGHBOURS:
        tot = 0.0
        for (prov, z), a in A.items():
            if z not in mat:
                raise KeyError("zone not in OSRM matrix: %r" % z)
            chi = CHI[prov]
            acc = 0.0
            for g, s in GATES[j].items():
                t = tt(z, g)
                if t is None:
                    continue
                acc += s * math.exp(-t / TAU) / D[g]
            tot += chi * a * acc
        L[j] = tot
    L["Kenya"] = KENYA_TRANSIT * L["Uganda"]

    Lhat = {j: L[j] / L["Uganda"] for j in NEIGHBOURS}
    Hhat = {j: HUB[j] / HUB["Uganda"] for j in NEIGHBOURS}

    # per-zone contribution to each neighbour's land channel (diagnostics only)
    def zone_shares(j, top=6):
        parts = []
        for (prov, z), a in A.items():
            acc = 0.0
            for g, s in GATES[j].items():
                t = tt(z, g)
                if t is None:
                    continue
                acc += s * math.exp(-t / TAU) / D[g]
            parts.append((CHI[prov] * a * acc, z))
        tot = sum(p for p, _ in parts) or 1.0
        parts.sort(reverse=True)
        return [(z, 100.0 * p / tot) for p, z in parts[:top]]

    # ---- 3. relative ascertainment alpha_j ------------------------------
    scores = dict(READINESS)
    scores.update(READINESS_JUDGED)

    def rnorm(r):
        return max(0.0, min(1.0, (r - 30.0) / 70.0))

    alpha = {j: min(1.0, 0.60 + 0.42 * rnorm(scores[j])) for j in NEIGHBOURS}
    alpha["Uganda"] = 1.00            # calibration country, by construction

    # ---- 4. base weekly hazards ----------------------------------------
    kappa = h_uga_cal * pressure_ratio / alpha["Uganda"]
    lam0 = {j: kappa * alpha[j] * ((1 - PHI) * Lhat[j] + PHI * Hhat[j])
            for j in NEIGHBOURS}
    assert abs(lam0["Uganda"] - h_uga_cal * pressure_ratio) < 1e-12

    # ---- 5. blend against the Lancet model and WHO's importation tier ---
    lancet_h = {j: -math.log(1 - p) / 12.0 for j, p in LANCET_12WK.items()}
    lam = {}
    for j in NEIGHBOURS:
        v = lam0[j]
        if j in lancet_h:
            v = math.exp((1 - LANCET_W) * math.log(v)
                         + LANCET_W * math.log(lancet_h[j]))
        lam[j] = v
    tier_ref = {j: f * lam["Uganda"] for j, f in TIER_REF_FRACTION.items()}
    for j, ref in tier_ref.items():
        lam[j] = math.exp((1 - TIER_W) * math.log(lam[j]) + TIER_W * math.log(ref))

    # ---- 6. horizons, q_j and cumulative probabilities ------------------
    # The anchor (Sat 12 Sep) is not a Sunday, so the four horizon windows are 8, 15,
    # 22 and 29 days.  Hazard is accumulated DAY BY DAY with rho applied continuously.
    days = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]
    assert days == [8, 15, 22, 29], days
    assert all(h.weekday() == 6 for h in HORIZON_DATES)          # Sundays
    assert HORIZON_DATES[0] >= FORECAST_DATE
    r_day = rho ** (1.0 / 7.0)
    cum_wk = []
    acc = 0.0
    for k in range(4):
        d0 = 0 if k == 0 else days[k - 1]
        for d in range(d0 + 1, days[k] + 1):
            acc += (r_day ** d) / 7.0
        cum_wk.append(acc)
    blk_wk = [cum_wk[0]] + [cum_wk[k] - cum_wk[k - 1] for k in range(1, 4)]

    K_DISP, R_LO, R_HI = 0.18, 0.3, 2.9
    q_lo = 1 - (1 + R_LO / K_DISP) ** (-K_DISP)
    q_hi = 1 - (1 + R_HI / K_DISP) ** (-K_DISP)
    assert abs(q_lo - 0.1618) < 5e-4 and abs(q_hi - 0.4002) < 5e-4
    Q = {j: q_lo + (q_hi - q_lo) * (1 - rnorm(scores[j])) for j in NEIGHBOURS}

    imported, local = {}, {}
    for j in NEIGHBOURS:
        imported[j] = [1 - math.exp(-lam[j] * cum_wk[k]) for k in range(4)]
        hs = [lam[j] * blk_wk[i] for i in range(4)]
        p_loc = []
        for k in range(4):
            surv = 1.0
            for i in range(k + 1):
                surv *= (1 - hs[i] * Q[j] * F[k - i])
            p_loc.append(1 - surv)
        local[j] = p_loc

    # ---- 7. external checks ---------------------------------------------
    # (a) Kramer et al. 2016: an international border is an ~6-fold reduction in
    #     spatial-spread probability at equal distance and population.
    #     DOMESTIC: the outbreak reached FIVE new health zones inside the 21-day
    #     window -- Ganga 24 Aug, Biena and Manguredjipa 26 Aug, Kayna 4 Sep and Bulu
    #     10 Sep -- out of the 105 still-unaffected zones of the seven affected
    #     provinces (167 - 62 at the anchor, N.121).
    new_zones_in_window = 5
    unaffected_zones = 167 - 62
    new_zone_rate = (new_zones_in_window / 3.0) / unaffected_zones
    uga_all = lam["Uganda"] / 146.0
    uga_border = lam["Uganda"] / 15.0
    penalty_all = new_zone_rate / uga_all
    penalty_border = new_zone_rate / uga_border
    # (b) van Zandvoort et al., Eurosurveillance 2026;31(24):2600508: excluding medical
    #     evacuations, 0.17 Ebola cases outside Africa per 1,000 reported cases in
    #     Africa since 2000 (1.7 pre-peak / 0.46 post-peak per 1,000 for 2014-16 West
    #     Africa including medevacs).  The paper states neighbouring countries are at
    #     greatest risk of cross-border spread while analysing only intercontinental
    #     spread, so these are a LOWER reference for a land neighbour.
    tot_lam = sum(lam.values())
    model_rate_per_1000 = 1000.0 * tot_lam / a_recent
    phase1_rate = 1000.0 * 15 / (series["2026-06-21"][0] - 8)
    phase2_jeffreys = 1000.0 * 0.5 / (cum_anchor - series["2026-06-21"][0])

    # ---- 8. ANY_NEIGHBOUR ----------------------------------------------
    def any_of(vals):
        s = 1.0
        for v in vals:
            s *= (1 - v)
        return 1 - s

    any_imp = [any_of([imported[j][k] for j in NEIGHBOURS]) for k in range(4)]
    any_loc = [any_of([local[j][k] for j in NEIGHBOURS]) for k in range(4)]

    # ---- 9. round, enforce coherence, write ----------------------------
    def r2(x):
        return round(min(0.99, max(0.01, x)), 2)

    published = {"imported_case": {}, "local_transmission": {}}
    for j in NEIGHBOURS:
        for ev, arr in (("imported_case", imported[j]),
                        ("local_transmission", local[j])):
            vals = [r2(v) for v in arr]
            for k in range(1, 4):
                vals[k] = max(vals[k], vals[k - 1])
            published[ev][j] = vals
    for j in NEIGHBOURS:
        for k in range(4):
            published["local_transmission"][j][k] = min(
                published["local_transmission"][j][k],
                published["imported_case"][j][k])
        for k in range(1, 4):
            published["local_transmission"][j][k] = max(
                published["local_transmission"][j][k],
                published["local_transmission"][j][k - 1])

    agg = {"imported_case": [], "local_transmission": []}
    for ev, raw in (("imported_case", any_imp), ("local_transmission", any_loc)):
        for k in range(4):
            lo = max(published[ev][j][k] for j in NEIGHBOURS)
            hi = min(0.99, sum(published[ev][j][k] for j in NEIGHBOURS))
            agg[ev].append(round(min(hi, max(lo, raw[k])), 2))
        for k in range(1, 4):
            agg[ev][k] = max(agg[ev][k], agg[ev][k - 1])
    for k in range(4):
        agg["local_transmission"][k] = min(agg["local_transmission"][k],
                                           agg["imported_case"][k])

    rows = []
    for j in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            vals = agg[ev] if j == "ANY_NEIGHBOUR" else published[ev][j]
            for k in range(4):
                hd = HORIZON_DATES[k]
                rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                             (hd - ANCHOR_DATE).days, SOURCE_COUNTRIES, j, ev,
                             "+%d" % (k + 1), hd.isoformat(), "%.2f" % vals[k]])

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(["forecast_date", "anchor_date", "days_from_anchor",
                      "source_countries", "neighbour_country", "event", "horizon",
                      "horizon_date", "probability"])
        wtr.writerows(rows)

    # ---- diagnostics ----------------------------------------------------
    print("anchor %s  cum confirmed %d  cum deaths %d  CFR %.1f%%"
          % (ANCHOR_DATE, cum_anchor, series["2026-09-12"][1],
             100.0 * series["2026-09-12"][1] / cum_anchor))
    print("21-day window (%s..%s): national %d, allocated %d, province split %s"
          % (WINDOW_START, ANCHOR_DATE, win_target, win_alloc, prov_win))
    print("province shares: %s"
          % {p: "%.1f%%" % (100.0 * prov_win[p] / win_alloc) for p in PROV_ORDER})
    print("zone-composition coverage (allocated/province total): %s" % coverage)
    print("weekly rates (7-day windows to anchor) %s  OLS slope %+.5f/wk  "
          "rho(damped) %.4f" % (wk, slope, rho))
    print("horizon days %s -> weeks-equivalent %s (blocks %s)"
          % (days, ["%.4f" % x for x in cum_wk], ["%.4f" % x for x in blk_wk]))
    print("calibration: %d days (%.3f wk) zero importations; A_cal %.1f/wk, "
          "A_recent %.0f/wk, ratio %.3f; h_UGA_cal %.5f/wk"
          % (cal_days, cal_weeks, a_cal, a_recent, pressure_ratio, h_uga_cal))
    print("kappa %.6f" % kappa)
    print("%-26s %8s %8s %6s %6s %9s %9s" %
          ("neighbour", "Lhat", "Hhat", "alpha", "q", "lam0/wk", "lam/wk"))
    for j in NEIGHBOURS:
        print("%-26s %8.4f %8.4f %6.2f %6.3f %9.5f %9.5f"
              % (j, Lhat[j], Hhat[j], alpha[j], Q[j], lam0[j], lam[j]))
    print("Lancet weekly hazards: %s" % {k: round(v, 5) for k, v in lancet_h.items()})
    print("WHO-tier blend targets: %s" % {k: round(v, 5) for k, v in tier_ref.items()})
    for j in ("Uganda", "Rwanda", "South Sudan", "Central African Republic",
              "Republic of the Congo"):
        print("top land-channel zones, %-24s %s"
              % (j, ", ".join("%s %.1f%%" % t for t in zone_shares(j))))
    print("border-penalty check: DOMESTIC new zone %.5f/wk/zone (5 new zones in 21 d "
          "of %d unaffected); Uganda %.5f /wk/district (146) -> %.0fx, %.5f "
          "/wk/district (15 border) -> %.1fx [Kramer 2016 ~6x lies between]"
          % (new_zone_rate, unaffected_zones, uga_all, penalty_all, uga_border,
             penalty_border))
    print("exportation-rate check: model %.2f exported/1,000 source cases/wk across "
          "all 10 neighbours; this outbreak realised %.1f/1,000 in phase 1 "
          "(15 May-21 Jun) and <=%.2f/1,000 (Jeffreys) in phase 2 (22 Jun-12 Sep); "
          "van Zandvoort 2026 gives 1.7 pre-peak / 0.46 post-peak per 1,000 "
          "(medevacs included) and 0.17 per 1,000 since 2000 with medevacs excluded, "
          "for OUT-OF-AFRICA exportation"
          % (model_rate_per_1000, phase1_rate, phase2_jeffreys))
    print("unrounded imported +4wk: %s"
          % {j: round(imported[j][3], 4) for j in NEIGHBOURS})
    print("unrounded local +4wk:    %s"
          % {j: round(local[j][3], 4) for j in NEIGHBOURS})
    print("unrounded ANY imported:  %s" % [round(v, 4) for v in any_imp])
    print()
    print("%-26s %s | %s" % ("neighbour", "imported +1..+4", "local +1..+4"))
    for j in NEIGHBOURS:
        print("%-26s %s | %s" % (j, published["imported_case"][j],
                                 published["local_transmission"][j]))
    print("%-26s %s | %s" % ("ANY_NEIGHBOUR", agg["imported_case"],
                             agg["local_transmission"]))
    print("\nrows written: %d -> %s" % (len(rows), OUT_CSV))


if __name__ == "__main__":
    main()
