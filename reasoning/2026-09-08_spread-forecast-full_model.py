#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border spillover forecast, BDBV 2026 -- forecast_date 2026-09-08.

Force-of-importation survival model with an effective-distance kernel.

    lambda_j(t)      = kappa * alpha_j * [ (1-phi)*Lhat_j + phi*Hhat_j ] * rho^t
    P_imported_j(+k) = 1 - exp( - INTEGRAL of lambda_j over [anchor, horizon_k] )

Every epidemiological input traces to an in-repo file:

  data/processed/DRC_numerical_data_daily.csv          national cumulative series
  data/processed/DRC_numerical_data_daily_metadata.json provenance of the above
  data/processed/uganda/numerical_data_uganda_cases.csv Uganda case series
  data/spread-summaries/spread_summary.json            per-province / per-zone dailies,
                                                       health-zone status, Uganda "ended"
  data/context-summaries/context_summary.json          WHO risk assessments, PoE volumes
  data/npi-summaries/npi_summary.json                  point-of-entry functioning
  data/web_research/flexible_summary.json              Lancet ID model, IHR EC readiness
                                                       scores and importation ranking,
                                                       IOM priority tiering
  data/raw/bdbv2026_mobility_data/data/osrm/processed/osrm__travel_time__static.matrix.csv
  data/raw/bdbv2026_mobility_data/data/cross-border-movements/processed/
      cross_border__poe_passengers__static.csv

Method references (web; method only -- no current-outbreak figure taken online):
  Klamser et al., PLOS Comput Biol 20(1):e1011775 (2024)  effective-distance import risk
  Otsuki & Nishiura, PLOS ONE 11(9):e0163418 (2016)       hazard-based importation model
  Kramer et al., R Soc Open Sci 3(8):160294 (2016)        ~6x international-border penalty
  Althaus, Lancet Infect Dis 2015;15(5):507-8             NB dispersion k = 0.18
  Toth et al., Emerg Infect Dis 21(8):1402-8 (2015)       R = 0.3 / 2.9 per introduction
  van Zandvoort et al., Eurosurveillance 2026;31(24):2600508
                                                          case-exportation rate per 1,000
                                                          source cases (external check)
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
OUT_CSV = os.path.join(REPO, "forecasts/spread/2026-09-08_full.csv")

FORECAST_DATE = datetime.date(2026, 9, 8)     # Tuesday, from the run context
ANCHOR_DATE = datetime.date(2026, 9, 5)       # INSP SitRep N.114, reporting day 5 Sep
UGA_LAST_CASE = datetime.date(2026, 6, 21)
SOURCE_COUNTRIES = "DRC"

# Reporting week-ending is SUNDAY: WHO's weekly external situation reports carry
# "data as of" 23 Aug (report 15), 16 Aug (14), 2 Aug (12), 26 Jul (11) -- all
# Sundays (spread_summary.json / context_summary.json).  The next four Sundays
# on/after forecast_date 2026-09-08 (a Tuesday):
HORIZON_DATES = [datetime.date(2026, 9, 13), datetime.date(2026, 9, 20),
                 datetime.date(2026, 9, 27), datetime.date(2026, 10, 4)]

TAU = 450.0        # effective-distance decay, minutes of road travel time
PHI = 0.50         # share of the Uganda hazard carried by the hub channel
F = [0.05, 0.35, 0.72, 0.90]
LANCET_W = 0.25    # log-space weight on the Lancet Infect Dis 12-week hazards
TIER_W = 0.40      # log-space weight on WHO's own importation tier

# ---------------------------------------------------------------------------
# 1.  National epidemiology at the anchor.
# ---------------------------------------------------------------------------
# Provincial daily NEW confirmed cases, 2026-08-16 .. 2026-09-05 (the 21 days to
# the anchor), quoted from the province records of
# data/spread-summaries/spread_summary.json (INSP SitReps N.094 - N.114).
# Order: Ituri, North Kivu, Haut-Uele, Tshopo, Bas Uele.  (South Kivu: 0 all days.)
PROV_DAILY = {
    "2026-08-16": (63, 11, 1, 1, 0),    # N.094
    "2026-08-17": (52, 26, 6, 0, 0),    # N.095
    "2026-08-18": (82, 12, 8, 0, 1),    # N.096, Viadana (Bas Uele) newly affected
    "2026-08-19": (56, 18, 7, 0, 0),    # N.097  (national delta 82: 1 unattributed)
    "2026-08-20": (63, 17, 5, 0, 0),    # N.098
    "2026-08-21": (62, 18, 3, 0, 0),    # N.099, Mutwanga (North Kivu) newly affected
    "2026-08-22": (35, 16, 5, 0, 0),    # N.0100, incl. +1 Haut-Uele reconciliation
    "2026-08-23": (48, 14, 8, 0, 0),    # N.101
    "2026-08-24": (61, 7, 3, 0, 1),     # N.102, Ganga (Bas Uele) newly affected
    "2026-08-25": (34, 18, 5, 0, 0),    # N.103
    "2026-08-26": (52, 22, 5, 2, 0),    # N.104, Biena + Manguredjipa newly affected
    "2026-08-27": (43, 13, 11, 2, 0),   # N.105
    "2026-08-28": (66, 12, 4, 0, 0),    # N.106
    "2026-08-29": (61, 28, 7, 0, 0),    # N.107
    "2026-08-30": (44, 8, 6, 0, 1),     # N.108
    "2026-08-31": (49, 32, 5, 0, 0),    # N.109, Lubero + Mutwanga return
    "2026-09-01": (39, 20, 4, 1, 0),    # N.110
    "2026-09-02": (60, 25, 5, 2, 0),    # N.111
    "2026-09-03": (60, 25, 9, 0, 0),    # N.112, Logo returns after 3 Aug
    "2026-09-04": (53, 31, 2, 0, 0),    # N.113, Kayna (North Kivu) newly affected
    "2026-09-05": (49, 31, 2, 0, 0),    # N.114  <- ANCHOR
}
PROV_ORDER = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas Uele"]

# Provincial cumulative confirmed cases quoted in the province records, used to
# fix each province's 21-day window total independently of the daily sums.
PROV_CUM = {                      # (cum at 2026-08-15, cum at 2026-09-05)
    "Ituri":       (4194, 5326),  # N.094 gives 4257 after +63 on 16 Aug; N.114 5326
    "North Kivu":  (596, 1000),   # N.094 gives 607 after +11 on 16 Aug; N.114 1000
    "Haut-Uele":   (138, 249),    # N.094 gives 139 after +1 on 16 Aug;  N.114 249
}


def load_drc_series():
    """Clean cumulative confirmed cases by date from the daily CSV.

    The metadata block records that every case/death value to 2026-09-05 now comes
    from the INRB-UMIE GitHub mirror of the INSP sitrep series
    (insp_sitrep__national_cumulative_confirmed_cases__daily.csv, latest_date
    2026-09-05); the 2026-08-30 column scramble seen in the previous repository
    sync is gone.  Values are cross-checked against spread_summary.json below.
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
    """A_z: confirmed cases per DRC health zone, 2026-08-16 .. 2026-09-05.

    Composition from the INSP per-zone daily breakdowns quoted in the province
    records of data/spread-summaries/spread_summary.json.  Days without a
    published per-zone split are NOT allocated; each province's allocated
    composition is rescaled to its observed 21-day total.  That rescaling is the
    only approximation in this layer.  Haut-Uele, Tshopo and Bas Uele are fully
    enumerated; Ituri and North Kivu are not.
    """
    ituri_days = {
        # 16-18 Aug: N.094/095/096 publish no Ituri per-zone split.
        "2026-08-17": {"Ariwara": 1},                       # zone record, N.095
        "2026-08-19": {"Bunia": 25, "Mangala": 10, "Nizi": 9, "Rwampara": 7,
                       "Nia Nia": 4, "Rimba": 1},
        "2026-08-20": {"Nizi": 13, "Bambu": 12, "Bunia": 10, "Rwampara": 9,
                       "Mangala": 5, "Lita": 4, "Nia Nia": 3, "Damas": 2,
                       "Mongbwalu": 2, "Aungba": 1, "Komanda": 1, "Tchomia": 1},
        "2026-08-21": {"Nizi": 23, "Bunia": 8, "Mandima": 5, "Mongbwalu": 5,
                       "Nia Nia": 5, "Rwampara": 5, "Komanda": 3, "Mangala": 3,
                       "Lita": 2, "Fataki": 1, "Nyankunde": 1, "Tchomia": 1},
        "2026-08-22": {"Bunia": 17, "Nizi": 6, "Lita": 4, "Mandima": 2,
                       "Rwampara": 2, "Bambu": 1, "Komanda": 1, "Nia Nia": 1,
                       "Tchomia": 1},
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
    }
    nk_days = {
        # 16-18 Aug: N.094/095/096 publish no North Kivu per-zone split.
        "2026-08-19": {"Beni": 6, "Katwa": 6, "Butembo": 3, "Musienene": 3},
        "2026-08-20": {"Katwa": 7, "Butembo": 5, "Beni": 3, "Musienene": 2},
        "2026-08-21": {"Katwa": 11, "Butembo": 4, "Beni": 1, "Kyondo": 1,
                       "Mutwanga": 1},
        "2026-08-22": {"Katwa": 8, "Beni": 6, "Butembo": 1, "Mabalako": 1},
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
    }
    hu_days = {                                   # FULLY enumerated over the window
        "2026-08-16": {"Pawa": 1},
        "2026-08-17": {"Isiro": 5, "Boma Mangbetu": 1},
        "2026-08-18": {"Isiro": 8},
        "2026-08-19": {"Wamba": 4, "Isiro": 3},
        "2026-08-20": {"Isiro": 2, "Boma Mangbetu": 1, "Gombari": 1, "Wamba": 1},
        "2026-08-21": {"Isiro": 3},
        "2026-08-22": {"Isiro": 4, "Gombari": 1},   # +1 reconciliation into Gombari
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
    }
    # Tshopo and Bas Uele are FULLY enumerated over the window.
    tshopo = {"Makiso Kisangani": 5, "Bafwasende": 1, "Mangobo": 1, "Kabondo": 1}
    basuele = {"Viadana": 1, "Ganga": 2}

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
        "South Kivu": {},
    }


# ---------------------------------------------------------------------------
# 2.  Exit-control multiplier by province of origin, at the anchor.
#     Evidence: npi_summary.json #13 (national point-of-entry / point-of-control
#     entry, INSP reporting days 2-5 September 2026, corroborated by Africa CDC)
#     and context_summary.json #76.
#       Ituri       1.10  -- UNCHANGED.  Still only ONE of the 11 strategic points
#                            of entry and control (9.1%) operating without
#                            interruption on 2, 3, 4 and 5 September; Avakubi
#                            non-functional for security reasons; Nzebi, Frigo,
#                            Galay, Pont Ituri, Makoko 2, Mabakese, Bey and Foner
#                            Mambasa on strike for lack of payment; 2,581 refusals
#                            of screening and 2,998 of hand washing on 5 Sep,
#                            motivated by rumours of poisoning of the water and of
#                            the thermoflash thermometers.
#       North Kivu  1.00  -- UNCHANGED, still the highest alert yield in the
#                            country: Mususa, Maboya and Mukulia validated and
#                            referred alerts on 3 Sep; a corpse intercepted at PK5
#                            (Beni) on 4 Sep; two corpses at Mukulia and a live
#                            alert VALIDATED AT FONER KASINDI (Mutwanga) referred
#                            to the Kasindi health centre on 5 Sep.
#       South Kivu  1.10  -- UNCHANGED.  Report completeness 55.5%; Kavimvira,
#                            Kalundu Port SNCC and Baraka still have no isolation
#                            facility.  Weight is nil: 0 cases in the window.
#       Haut-Uele   1.30  -- UNCHANGED at the ceiling.  Report completeness fell
#                            from 64.0% to 55.0% by 5 Sep, when five points of
#                            entry and control (Doko, Dusu, Apodo, Aungba,
#                            Gossamu) could not transmit for lack of connection;
#                            228 refusals of screening at Magambe.
#       Tshopo      1.15  -- UNCHANGED.  18 of 30 planned points of control
#                            activated on 3 and 5 Sep (60%), 12 of 30 on 4 Sep.
#       Bas Uele    1.20  -- LOWERED from 1.25, the only chi change this run and
#                            the only one with clear directional evidence: two new
#                            points of control were activated on 4 Sep on the
#                            CAR-facing axis (PK3 Ango and PK5 Dakwa), equipped by
#                            WHO with hand-washing devices, thermoflash
#                            thermometers and leg guards; PK4 on the Kisangani road
#                            was safety-assessed and is functional 24 h a day; the
#                            province notified 6 alerts on 4 Sep and 5 on 5 Sep,
#                            all investigated and invalidated.
#     MAGNITUDE is a STRUCTURAL PRIOR, deliberately small: DRC screened 97.8-98.2%
#     of 252,000-267,000 daily crossings in the week to the anchor and generated
#     only 9-10 alerts a day, and Otsuki & Nishiura (2016) put the relative
#     importation-risk reduction achievable by travel restriction at about 20%.
# ---------------------------------------------------------------------------
CHI = {"Ituri": 1.10, "North Kivu": 1.00, "South Kivu": 1.10,
       "Haut-Uele": 1.30, "Tshopo": 1.15, "Bas Uele": 1.20}

# ---------------------------------------------------------------------------
# 3.  Border gateways.  s_g = mean daily passengers.
#     Uganda: OBSERVED (cross_border__poe_passengers__static.csv, Imperial College
#     MRC GIDA report of 18 May 2026 citing sitreps), asserted against the file.
#     Tchomia (Lake Albert boat traffic to Ntoroko) has no PoE row in that file and
#     is a STRUCTURAL PRIOR at 150/day, retained from earlier runs.
#     All non-Uganda gateways are STRUCTURAL PRIORS on the same scale, UNCHANGED
#     since the 2026-08-04 run so that week-on-week movement is driven by the
#     epidemiology and not by re-tuning the priors.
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

# H_j: relative volume of LONG-RANGE travel out of the affected region into
# country j (regional trunk road + air + river), Uganda = 1.00.  STRUCTURAL PRIOR.
# ONE CHANGE THIS RUN, evidenced in direction only:
#   Republic of the Congo 0.18 -> 0.20.  The Kisangani river hub has re-activated
#     after a fortnight of silence: Mangobo confirmed on 1 September and Kabondo
#     and Makiso-Kisangani on 2 September (spread_summary.json, Tshopo province
#     record, INSP N.110/N.111), so all three urban Kisangani health zones have
#     confirmed inside six days.  WHO's assessment of 16 August named Tshopo "and
#     particularly the Kisangani transport hub" as of particular concern because of
#     its connectivity and "the potential for longer-distance dissemination towards
#     Kinshasa" (context_summary.json #49).  Held BELOW a larger move because the
#     province still carries only 8 of the window's 1,658 attributed cases, because
#     the 'Fleuve Congo Sans Ebola' initiative of 20 August is installing floating
#     laboratories and isolation hubs at Kisangani, Mbandaka, Kwamouth and Kinshasa
#     (flexible_summary.json #125), and because IOM reports no positive case on any
#     vessel arriving at Kinshasa by riverine route (#78).
#   Central African Republic HELD at 0.10.  Bas-Uele has reported NO confirmed case
#     since Ganga on 30 August -- six days at the anchor -- and the province's
#     CAR-facing point-of-control network was strengthened on 4 September (PK3 Ango,
#     PK5 Dakwa).  The institutional signals that justified the 0.03 -> 0.10 move on
#     2026-09-01 (WHO's 16 Aug top-tier placement, the Bangui meeting of 14-15 Aug,
#     IOM SitRep 14) are unchanged, so the level is retained but not raised.
#   South Sudan HELD at 0.14; Uganda, Kenya, Rwanda, Tanzania, Burundi, Zambia and
#     Angola all unchanged.  No new evidence moves them.
HUB = {
    "Uganda": 1.00, "Kenya": 0.25, "Rwanda": 0.18, "Tanzania": 0.10,
    "South Sudan": 0.14, "Burundi": 0.05, "Zambia": 0.06, "Angola": 0.06,
    "Republic of the Congo": 0.20, "Central African Republic": 0.10,
}

# WHO BVD-specific readiness self-assessment, third quarter 2026, 11 readiness
# domains, average percentage -- published in the second IHR Emergency Committee
# meeting report of 28 August 2026 (in-repo flexible_summary.json #152).
# No data were published for Burundi or Kenya.  No newer assessment exists in the
# repository at this anchor, so these are unchanged.
READINESS = {
    "Rwanda": 94.0, "Zambia": 70.0, "South Sudan": 65.0, "Angola": 64.0,
    "Tanzania": 53.0, "Republic of the Congo": 50.0,
    "Central African Republic": 38.0,
}
# Countries with no published score, placed by judgment (STRUCTURAL PRIOR):
#   Uganda 96 -- the only neighbour with a demonstrated BVD detection-and-
#     containment record this year (20 confirmed cases, 836 contacts all completing
#     21-day follow-up, outbreak declared over 28 Jul 2026), four activated
#     laboratories including mobile laboratories at the Bwera and Arua border
#     points, and a published 7-1-7 Early Action Review in which all three
#     timeliness targets were met -- detection 6 days, notification <1 day, early
#     response completed in 2 days (Emerg Infect Dis 32(10), 1 Sep 2026;
#     flexible_summary.json #175).  It is the calibration country, so alpha == 1.00.
#   Kenya 88  -- WHO assessed its designated isolation units and finalised SOPs for
#     a potential importation event (12 Jul 2026, context_summary.json #22).
#   Burundi 60 -- readiness gaps named among the largest on the continent alongside
#     South Sudan and CAR (flexible_summary.json #39), IOM Priority 1b (#128).
READINESS_JUDGED = {"Uganda": 96.0, "Kenya": 88.0, "Burundi": 60.0}

NEIGHBOURS = ["Uganda", "South Sudan", "Rwanda", "Kenya", "Burundi",
              "Central African Republic", "Republic of the Congo", "Tanzania",
              "Zambia", "Angola"]

# Lancet Infect Dis (Chamla, Belizaire, Co, Jinadu, Mamadu, Atagbaza; WHO),
# 25 Jun 2026, doi:10.1016/S1473-3099(26)00320-8 -- in-repo flexible_summary.json
# #5.  12-week importation probabilities.  The published values supersede the
# earlier SSRN preprint's (Uganda 79.9 / South Sudan 37.5 / Rwanda 3.0 /
# Burundi 0.4), which must not be used.
LANCET_12WK = {"Uganda": 0.942, "South Sudan": 0.693, "Rwanda": 0.086,
               "Burundi": 0.020}

# WHO's own importation tier, applied as a log-space constraint on the two members
# of that tier whose exposure the road kernel systematically under-sees.
#   * WHO weekly external situation report, data as of 16 August 2026
#     (context_summary.json #49): "Uganda, South Sudan and the Central African
#     Republic remaining at particularly high risk of importation given their
#     proximity, established cross-border population movements and connectivity
#     along major mobility corridors."
#   * WHO IHR Emergency Committee, second meeting report, 28 August 2026
#     (flexible_summary.json #155): "beyond possible reintroduction into Uganda,
#     the risk is highest for South Sudan, reflecting its connectivity with the
#     DRC"; 15 health zones at highest risk of expansion in the coming week, four
#     of them bordering Uganda, South Sudan and Rwanda; CAR explicitly "not
#     included at the time the modelled estimates were calculated".
#   * WHO Rapid Risk Assessment as of 20 August 2026 (context_summary.json #49):
#     risk of further spread HIGH for neighbouring countries sharing land borders
#     with DRC, low elsewhere in Africa and globally.
# BOTH FRACTIONS ARE STRUCTURAL PRIORS, unchanged from the previous run.
TIER_REF_FRACTION = {"South Sudan": 0.30, "Central African Republic": 0.08}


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
    # anchor and the four preceding 7-day boundaries, cross-checked against the
    # INSP figures quoted in spread_summary.json (DRC country record).
    assert series["2026-09-05"] == (6604, 3175), series["2026-09-05"]   # N.114
    assert series["2026-08-29"][0] == 6041                              # N.107
    assert series["2026-08-22"][0] == 5514                              # N.0100
    assert series["2026-08-15"][0] == 4945                              # N.093
    assert series["2026-08-08"][0] == 4294                              # N.086
    assert series["2026-06-21"][0] == 1048

    cum_anchor = series["2026-09-05"][0]
    win_target = cum_anchor - series["2026-08-15"][0]                   # 1659

    # 21-day window reconciliation: provincial daily splits vs the cumulatives.
    prov_win = {p: 0 for p in PROV_ORDER}
    for tup in PROV_DAILY.values():
        for p, n in zip(PROV_ORDER, tup):
            prov_win[p] += n
    win_alloc = sum(prov_win.values())
    # Each province's daily sum must equal its own cumulative delta.
    for p, (c0, c1) in PROV_CUM.items():
        assert prov_win[p] == c1 - c0, (p, prov_win[p], c1 - c0)
    # One national case on 2026-08-19 is not attributed to any province in the
    # published splits (national delta 82 vs 81 allocated).  Tolerated, recorded.
    assert 0 <= win_target - win_alloc <= 2, (win_target, win_alloc)

    # weekly national confirmed cases, 7-day windows ending at the anchor
    wk = []
    for back in (21, 14, 7, 0):
        d1 = ANCHOR_DATE - datetime.timedelta(days=back)
        d0 = d1 - datetime.timedelta(days=7)
        wk.append(series[d1.isoformat()][0] - series[d0.isoformat()][0])
    assert wk == [651, 569, 527, 563], wk

    # forward pressure: OLS log-linear slope over the four weekly counts, damped 50%
    ys = [math.log(v) for v in wk]
    xs = [0.0, 1.0, 2.0, 3.0]
    xbar, ybar = sum(xs) / 4, sum(ys) / 4
    slope = (sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
             / sum((x - xbar) ** 2 for x in xs))
    rho = math.exp(0.5 * slope)          # 50% damping, STRUCTURAL PRIOR

    # Calibration window: Uganda has been at risk and event-free over
    # 2026-06-22 .. 2026-09-05 inclusive = 76 days = 10.857 weeks, and the DRC
    # cases that generated that exposure accrued over exactly the same 76 days
    # (cumulative 1,048 on 21 Jun -> 6,604 at the anchor).  The previous run used
    # 76 days for the numerator and 69 for the exposure denominator; both now use
    # the same 76-day window, which lowers kappa by about 1.3%.
    cal_days = (ANCHOR_DATE - UGA_LAST_CASE).days                       # 76
    cal_weeks = cal_days / 7.0                                          # 10.857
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

    zone_act = build_zone_activity()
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
    # The anchor (Sat 5 Sep) is not a Sunday, so the four horizon windows are
    # 8, 15, 22 and 29 days, not 7/14/21/28.  Hazard is accumulated DAY BY DAY
    # with the damped weekly decay rho applied continuously.
    days = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]
    assert days == [8, 15, 22, 29], days
    r_day = rho ** (1.0 / 7.0)
    # weeks-equivalent of exposure to each horizon, and per-block increments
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
    # (a) Kramer et al. 2016 fitted an international border as an ~6-fold reduction
    #     in spatial-spread probability at equal distance and population.
    #     DOMESTIC: the outbreak reached SIX new health zones inside the 21-day
    #     window -- Viadana 18 Aug, Mutwanga 21 Aug, Ganga 24 Aug, Biena and
    #     Manguredjipa 26 Aug, Kayna 4 Sep -- out of the 90 still-unaffected zones
    #     of the six affected provinces (151 - 61).
    new_zones_in_window = 6      # Viadana, Mutwanga, Ganga, Biena, Manguredjipa, Kayna
    new_zone_rate = (new_zones_in_window / 3.0) / (151 - 61)
    uga_all = lam["Uganda"] / 146.0
    uga_border = lam["Uganda"] / 15.0
    penalty_all = new_zone_rate / uga_all
    penalty_border = new_zone_rate / uga_border
    # (b) van Zandvoort et al., Eurosurveillance 2026;31(24):2600508 (18 Jun 2026):
    #     case exportation risk from the 2014-16 West Africa epidemic was 1.7
    #     (95% CI 0.95-2.7) exported cases per 1,000 source cases before the peak
    #     and 0.46 (0.17-0.73) after it -- but for cases OUTSIDE AFRICA, 20 of 24
    #     of which were medical evacuations.  The paper states that "neighbouring
    #     countries are at greatest risk of cross-border spread" while analysing
    #     only intercontinental spread, so those rates are a LOWER reference for a
    #     land neighbour, not an upper one.
    tot_lam = sum(lam.values())
    model_rate_per_1000 = 1000.0 * tot_lam / a_recent
    # realised rates in THIS outbreak (spread_summary.json + Uganda case series)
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
          % (ANCHOR_DATE, cum_anchor, series["2026-09-05"][1],
             100.0 * series["2026-09-05"][1] / cum_anchor))
    print("21-day window (2026-08-16..2026-09-05): national %d, allocated %d, "
          "province split %s" % (win_target, win_alloc, prov_win))
    print("province shares: %s"
          % {p: "%.1f%%" % (100.0 * prov_win[p] / win_alloc) for p in PROV_ORDER})
    print("zone-composition coverage (allocated/province total): %s" % coverage)
    print("weekly rates (7-day windows to anchor) %s  OLS slope %.5f  "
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
    print("border-penalty check: DOMESTIC new zone %.5f/wk/zone; Uganda %.5f "
          "/wk/district (146) -> %.0fx, %.5f /wk/district (15 border) -> %.1fx "
          "[Kramer 2016 ~6x lies between]"
          % (new_zone_rate, uga_all, penalty_all, uga_border, penalty_border))
    print("exportation-rate check: model %.2f exported/1,000 source cases/wk across "
          "all 10 neighbours; this outbreak realised %.1f/1,000 in phase 1 "
          "(15 May-21 Jun) and <=%.2f/1,000 (Jeffreys) in phase 2 (22 Jun-5 Sep); "
          "van Zandvoort 2026 gives 1.7 pre-peak / 0.46 post-peak per 1,000 for "
          "OUT-OF-AFRICA exportation"
          % (model_rate_per_1000, phase1_rate, phase2_jeffreys))
    print("unrounded imported +4wk: %s"
          % {j: round(imported[j][3], 4) for j in NEIGHBOURS})
    print("unrounded local +4wk:    %s"
          % {j: round(local[j][3], 4) for j in NEIGHBOURS})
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
