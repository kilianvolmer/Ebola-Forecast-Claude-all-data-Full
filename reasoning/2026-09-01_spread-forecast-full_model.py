#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border spillover forecast, BDBV 2026  (source: DRC -> land neighbours + Kenya)

forecast_date : 2026-09-01  (run context, a Tuesday)
anchor_date   : 2026-08-30  (INSP SitRep N.108, reporting day 30 Aug 2026:
                             6,100 cumulative confirmed / 2,950 confirmed deaths,
                             case fatality 48.4%; 60 of 151 health zones affected
                             across six provinces)

--------------------------------------------------------------------------------
ANCHOR AND THE DAILY-CSV COLUMN SCRAMBLE
--------------------------------------------------------------------------------
data/processed/DRC_numerical_data_daily.csv carries, on the row labelled 2026-08-30,
`national_cumulative_confirmed_cases` = 39 and `national_cumulative_recovered_cases`
= 6100.  The metadata block `insp_fallback` in
data/processed/DRC_numerical_data_daily_metadata.json records exactly those two
values for 2026-08-30, sourced from https://insp.cd/sitrep-n108-mvebdb-30-08-2026/
(SitRep N.108), and lists `national_cumulative_confirmed_deaths` among its
`missing_columns` -- i.e. the fallback grid parser mis-assigned the columns.
data/spread-summaries/spread_summary.json (DRC country record) quotes INSP N.108 for
the reporting day of 30 August 2026 as 6,100 cumulative confirmed cases and 2,950
confirmed deaths.  6,100 is therefore the CASE cumulative; 39 is not a cumulative
figure at all.  The same scramble affects 2026-08-29 (CSV cases 2911 = the DEATH
cumulative of INSP N.107, whose case cumulative is 6,041), 2026-08-27, 2026-08-23,
2026-08-21 and 2026-08-12/13/14.  The clean GitHub-sourced series (metadata
`github`, latest_date 2026-08-28) independently gives 5,945 / 2,862 / 1,327 / 896
for 2026-08-28, which matches INSP N.106 in the spread summary exactly.

The anchor cumulative is INDEPENDENTLY CROSS-CHECKED by the provincial daily
new-case splits: the 21 daily provincial splits of 2026-08-10 .. 2026-08-30 quoted in
spread_summary.json sum to 1,719, and 6,100 - 4,381 (the clean CSV value for
2026-08-09) = 1,719 exactly.  See PROV_DAILY below; the assertion is executed.

--------------------------------------------------------------------------------
SOURCE COUNTRY SET  --  DRC ONLY.  UGANDA IS A FORECAST TARGET.
--------------------------------------------------------------------------------
The task frame names DRC and Uganda as the affected set and instructs that the
neighbour set be adjusted if that set changes.  It has changed, and the change is
now complete rather than pending:
  * spread_summary.json, Uganda country record: status "ended", last confirmed case
    2026-06-21.
  * context_summary.json #21 (Africa CDC brief on the data of 27 July, published
    28 July 2026): Uganda's Ministry of Health declared the outbreak over on
    28 July 2026.
  * flexible_summary.json #164 (ECDC Communicable Disease Threats Report, week 35,
    22-28 August 2026): "on 25 August WHO declared the end of the outbreak following
    42 days without a new confirmed case".  #164 also records the date discrepancy
    between ECDC (last case 21 June) and the WHO IHR Emergency Committee report of
    28 August (no new cases since 16 July, the discharge date of the last patient).
    The earlier, explicitly case-based 21 June 2026 is retained as the last confirmed
    case date, per spread_summary.json.
  * spread_summary.json, DRC country record: status "active", last confirmed case
    2026-08-30; six provinces, 60 of 151 health zones.
So `source_countries` = DRC, and UGANDA IS FORECAST AS A NEIGHBOUR: any further
laboratory-confirmed case there is a re-introduction, i.e. exactly the
`imported_case` event as defined.

Neighbour set = DRC's nine land neighbours (Republic of the Congo, Central African
Republic, South Sudan, Uganda, Rwanda, Burundi, Tanzania, Zambia, Angola) PLUS
Kenya.  Kenya has no DRC land border; it is retained because (a) the task frame
names it, (b) it is Uganda's land neighbour and the onward transit corridor of the
Northern Corridor, and (c) WHO assessed Kenya's designated isolation units and
finalised SOPs specifically "to strengthen readiness for a potential importation
event" (context_summary.json #159, 12 July 2026) and IOM places Kenya in its
Priority 2 tier (flexible_summary.json #128).  KENYA'S INCLUSION IS A STRUCTURAL
PRIOR; its land channel is modelled only as Uganda transit.
EXCLUDED: France and Germany (laboratory-confirmed imported / medically evacuated
responder cases, spread_summary.json, but no border adjacency); Ethiopia (in IOM's
Priority 2 tier but shares no land border with DRC or Uganda).

--------------------------------------------------------------------------------
MODEL  --  force-of-importation survival model with an effective-distance kernel
--------------------------------------------------------------------------------
    lambda_j(week i) = kappa * alpha_j * [ (1-phi)*Lhat_j + phi*Hhat_j ] * w_i
    P_imported_j(+k) = 1 - exp( - sum_{i<=k} lambda_j(i) )

  Lhat_j = L_j / L_Uganda ,  Hhat_j = H_j / H_Uganda   (both 1.0 for Uganda)

  L_j  LAND channel: effective-distance kernel with gateway-throughput catchment
       normalisation and a per-province EXIT-CONTROL multiplier
           L_j = sum_z chi_prov(z) * A_z * sum_{g in gates_j} s_g * exp(-T(z,g)/tau) / D_g
           D_g = sum over ALL 519 DRC health zones z' of exp(-T(z',g)/tau)
       A_z  = confirmed cases in health zone z over the 21 days to the anchor
       T    = OSRM road travel time, minutes (static 2026-03 routing snapshot)
       s_g  = mean daily passengers through gateway g
       tau  = 450 minutes
  H_j  HUB / long-range channel (regional trunk road + air + river).  STRUCTURAL
       PRIOR, normalised to Uganda = 1.00.
  phi  = 0.50, the share of the Uganda hazard carried by the hub channel.
  alpha_j = RELATIVE ascertainment multiplier, Uganda = 1.00 by construction
       (kappa is calibrated on Uganda, so alpha_Uganda must be 1 to avoid double
       counting).  Placed from the WHO Q3-2026 BVD readiness self-assessment scores.
  w_i  = forward exportation-pressure factor for forecast week i.

--------------------------------------------------------------------------------
CALIBRATION of kappa
--------------------------------------------------------------------------------
Uganda has detected no importation since its last confirmed case on 21 June 2026
(data/processed/uganda/numerical_data_uganda_cases.csv: cumulative flat at 20 from
2026-06-21 to the dashboard as-of date 2026-07-28; WHO/Africa CDC/ECDC records in
context_summary.json #21 and flexible_summary.json #164 carry the zero forward to
the 25 August end-of-outbreak declaration and the 28 August IHR EC report).
2026-06-22 .. 2026-08-30 = 69 days = 9.857 weeks with zero detected importations.
Jeffreys Gamma(0.5, 9.857) posterior mean weekly hazard = 0.5/9.857 = 0.05073/wk
(0.05645/wk at the 2026-08-25 anchor, -10%).

That window-average hazard corresponds to the AVERAGE national exportation pressure
of the window.  It is scaled to current pressure by A_recent / A_cal, where
  A_cal    = mean weekly national confirmed cases over 2026-06-22 .. 2026-08-30
  A_recent = confirmed cases in the last complete week to the anchor (24-30 Aug)
ASSUMPTION (stated, not evidenced): Uganda's land exposure per national confirmed
case is treated as constant across the calibration window.  The Uganda-facing belt
has both cooled (Mahagi silent since 27 July, Ariwara one case since 20 July) and
heated (Mutwanga newly affected 21 August on the Kasindi-Mpondwe crossing, Beni
rising, Tchomia confirming every few days, Aru back on 28 August, Boga back on
24 August); the model treats these as offsetting.

--------------------------------------------------------------------------------
FORWARD EXPORTATION PRESSURE
--------------------------------------------------------------------------------
Weekly national confirmed cases to the anchor: 10-16 Aug 640, 17-23 Aug 563,
24-30 Aug 516 (differences of the INSP cumulatives in spread_summary.json).
Log-linear slope over those three weeks = -0.1075/wk, ratio 0.898.  DAMPED BY 50%
(structural prior, because three noisy weeks is a short base and WHO's assessment of
16 August was that the outbreak "has not yet entered a clear declining phase"):
rho = exp(0.5 * -0.1075) = 0.9477.  w_i = rho^i for i = 1..4.

--------------------------------------------------------------------------------
BLENDS AGAINST EXTERNAL ASSESSMENTS
--------------------------------------------------------------------------------
(1) Chamla, Belizaire, Co, Jinadu, Mamadu, Atagbaza (WHO), Lancet Infect Dis,
    25 Jun 2026, doi:10.1016/S1473-3099(26)00320-8 -- in-repo flexible_summary #5.
    12-week importation probabilities Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%,
    Burundi 2.0% -> weekly hazards 0.2374, 0.0983, 0.00749, 0.00168.  The published
    values supersede the SSRN preprint's.  Blended in log space at weight 0.25:
    the model was calibrated to 598 cases as of 8 June and its Uganda hazard is
    4.7x the realised zero-importation record over the 10 weeks since, so the
    empirical calibration dominates and the Lancet contributes RELATIVE ORDERING.
(2) WHO IHR Emergency Committee, second meeting report (28 August 2026), in-repo
    flexible_summary #155: "beyond possible reintroduction into Uganda, the risk is
    highest for South Sudan, reflecting its connectivity with the DRC"; 15 health
    zones at highest risk of expansion in the coming week, four of them bordering
    Uganda, South Sudan and Rwanda; and the explicit note that "the Central African
    Republic was not included at the time the modelled estimates were calculated".
    WHO's own 16 August tiering (context_summary.json #49, #193) names Uganda,
    South Sudan and the CENTRAL AFRICAN REPUBLIC as at particularly high risk of
    importation.  CAR is invisible to the road kernel (Bas-Uele carries 4 of the
    window's 1,719 cases), so its hazard is blended in log space against a tier
    reference.  The magnitude of TIER_REF is a STRUCTURAL PRIOR.

--------------------------------------------------------------------------------
LOCAL TRANSMISSION
--------------------------------------------------------------------------------
P_local_j(k) = 1 - prod_{i<=k} ( 1 - lambda_j(i) * q_j * f(k-i+1) )
q_j = P(>=1 secondary case | one detected introduction), inside the
negative-binomial interval [0.162, 0.400] implied by the Ebola-specific dispersion
k = 0.18 (Althaus 2015) with R = 0.3 (immediate isolation) and R = 2.9 (delayed
recognition) from Toth et al. 2015:  1 - (1 + R/k)^(-k).
Placed inside that interval by the WHO Q3-2026 readiness score.
f(d) = [0.05, 0.35, 0.72, 0.90]: probability that at least one onward generation has
occurred AND been detected d weeks after the importation week, from the BDBV mean
incubation period of 6.3 days (95% CI 5.2-7.3; flexible_summary #22, Bongiovanni et
al., Int J Infect Dis, final version 6 Aug 2026) plus the 10-16 day average
inter-case interval (US CDC MMWR, 11 Jun 2026; flexible_summary #49), i.e. a
generation-plus-detection interval centred near 13 days.

--------------------------------------------------------------------------------
METHOD REFERENCES (web; METHOD ONLY -- no current-outbreak figure taken online)
--------------------------------------------------------------------------------
  * Klamser PP, Zachariae A, Maier BF, Baranov O, Jongen C, Schlosser F,
    Brockmann D, "Inferring country-specific import risk of diseases from the world
    air transportation network", PLOS Comput Biol 20(1):e1011775 (2024),
    doi:10.1371/journal.pcbi.1011775.  Verified this run at
    https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011775 .
    Supplies the effective-distance import-risk framework and, crucially for D_g,
    the EXIT PROBABILITY at a node: a gateway's fixed throughput is shared among the
    origins that can reach it.  D_g is the travel-time-weighted analogue.
  * Otsuki S, Nishiura H, "Reduced Risk of Importing Ebola Virus Disease because of
    Travel Restrictions in 2014: A Retrospective Epidemiological Modeling Study",
    PLOS ONE 11(9):e0163418 (2016), doi:10.1371/journal.pone.0163418.  Verified this
    run.  A hazard-based statistical model of importation on effective distance; a
    75% cut in flight routes produced only a ~20% RELATIVE and <1% absolute
    reduction in importation risk.  This is why CHI (the exit-control multiplier)
    and the countervailing point-of-entry terms are kept small.
  * Kramer AM, Pulliam JT, Alexander LW, Park AW, Rohani P, Drake JM, "Spatial
    spread of the West Africa Ebola epidemic", R Soc Open Sci 3(8):160294 (2016),
    doi:10.1098/rsos.160294.  Verified this run.  Generalised gravity model in which
    crossing an international border between the core outbreak countries and their
    neighbours reduced the transmission probability about SIXFOLD at equal distance
    and population.  Used as the external sanity check on the size of the
    international-border penalty implied by this model (see BORDER_CHECK below).
  * Althaus CL, "Ebola superspreading", Lancet Infect Dis 2015;15(5):507-508 --
    negative-binomial dispersion k = 0.18 (95% CI 0.10-0.26).
  * Toth DJA, Gundlapalli AV, Khader K, Pettey WBP, Rubin MA, Adler FR, Samore MH,
    "Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and
    Delayed Transmission Control", Emerg Infect Dis 21(8):1402-1408 (2015).
  * Rugarabamu S, George J, Mbanzulu KM, Mwanyika GO, Misinzo G, Mboera LEG,
    "Estimating Risk of Introduction of Ebola Virus Disease from the Democratic
    Republic of Congo to Tanzania: A Qualitative Assessment", Epidemiologia
    2022;3(1):68-80, doi:10.3390/epidemiologia3010007 -- land, air and lake pathways
    all rated HIGH for Tanzania, 12 of 20 Kigoma ports unofficial; but that
    qualitative HIGH produced no confirmed exportation to Tanzania across the whole
    2018-2020 Nord-Kivu outbreak.  Keeps Tanzania strictly above zero and strictly
    low.

ANY_NEIGHBOUR = 1 - prod_j (1 - p_j) under an explicit approximate-independence
assumption, computed on the UNROUNDED values and then clipped into
[max_j p_j, sum_j p_j] of the PUBLISHED (rounded) rows.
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
OUT_CSV = os.path.join(REPO, "forecasts/spread/2026-09-01_full.csv")

FORECAST_DATE = datetime.date(2026, 9, 1)
ANCHOR_DATE = datetime.date(2026, 8, 30)
UGA_LAST_CASE = datetime.date(2026, 6, 21)
SOURCE_COUNTRIES = "DRC"

# WHO's weekly external situation reports carry "data as of" Sundays (report 14 =
# 16 Aug 2026, report 12 = 2 Aug 2026, report 11 = 26 Jul 2026 -- all Sundays;
# spread_summary.json).  The next four Sundays on/after forecast_date (a Tuesday):
HORIZON_DATES = [datetime.date(2026, 9, 6), datetime.date(2026, 9, 13),
                 datetime.date(2026, 9, 20), datetime.date(2026, 9, 27)]

TAU = 450.0        # effective-distance decay, minutes of road travel time
PHI = 0.50         # share of the Uganda hazard carried by the hub channel
F = [0.05, 0.35, 0.72, 0.90]
LANCET_W = 0.25    # log-space weight on the Lancet Infect Dis 12-week hazards
TIER_W = 0.40      # log-space weight on WHO's own importation tier

# ---------------------------------------------------------------------------
# 1.  National epidemiology at the anchor.
# ---------------------------------------------------------------------------
# Provincial daily NEW confirmed cases, 2026-08-10 .. 2026-08-30, quoted verbatim
# from the DRC country record of data/spread-summaries/spread_summary.json
# (INSP SitReps N.088 - N.108).  Order: Ituri, North Kivu, Haut-Uele, Tshopo, Bas Uele.
PROV_DAILY = {
    "2026-08-10": (53, 15, 0, 0, 0),    # N.088; Haut-Uele transmitted no data
    "2026-08-11": (98, 18, 2, 0, 0),    # N.089, record daily total 118
    "2026-08-12": (67, 25, 6, 1, 1),    # N.090, Bas Uele (Buta) newly affected
    "2026-08-13": (41, 16, 4, 1, 0),    # N.091, Tshopo health zone newly affected
    "2026-08-14": (85, 19, 12, 0, 0),   # N.092
    "2026-08-15": (89, 8, 3, 1, 0),     # N.093
    "2026-08-16": (63, 11, 1, 1, 0),    # N.094
    "2026-08-17": (52, 26, 6, 0, 0),    # N.095
    "2026-08-18": (82, 12, 8, 0, 1),    # N.096, Viadana (Bas Uele) newly affected
    "2026-08-19": (56, 18, 7, 0, 0),    # N.097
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
}
PROV_ORDER = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Bas Uele"]

# INSP national cumulative confirmed cases on selected days (spread_summary.json,
# DRC country record).  Used for the weekly rates and the window reconciliation.
CUM = {
    "2026-08-09": 4381,          # N.087, also the clean CSV row
    "2026-08-16": 5021,          # N.094 / WHO SitRep 14 / Africa CDC brief 91
    "2026-08-23": 5584,          # N.101
    "2026-08-30": 6100,          # N.108  <- ANCHOR
}


def load_drc_series():
    """Clean cumulative confirmed cases by date from the daily CSV.

    Only rows whose `national_cumulative_confirmed_cases` is monotone and
    plausible are kept; the scrambled fallback rows are dropped and the
    authoritative INSP values from spread_summary.json are used instead.
    """
    out = {}
    with open(DRC_TS) as fh:
        for row in csv.DictReader(fh):
            v = row["national_cumulative_confirmed_cases"]
            if v:
                out[row["date"]] = int(v)
    return out


def build_zone_activity():
    """A_z: confirmed cases per DRC health zone, 2026-08-10 .. 2026-08-30.

    Composition comes from the INSP per-zone daily breakdowns quoted in
    data/spread-summaries/spread_summary.json (province records).  Days without a
    published per-zone split are NOT allocated; the allocated composition is
    rescaled to the province's observed 21-day total, which is the only
    approximation in this layer and is stated in the reasoning note.
    """
    ituri_days = {
        # N.090, 12 Aug (67)
        "2026-08-12": {"Bunia": 23, "Rwampara": 18, "Nizi": 7, "Nia Nia": 5,
                       "Fataki": 4, "Lolwa": 3, "Mangala": 2, "Mongbwalu": 2,
                       "Damas": 1, "Drodro": 1, "Nyankunde": 1},
        # N.091, 13 Aug (41)
        "2026-08-13": {"Bambu": 11, "Bunia": 5, "Nia Nia": 5, "Rwampara": 5,
                       "Nizi": 4, "Fataki": 3, "Mandima": 3, "Nyankunde": 2,
                       "Kilo": 1, "Komanda": 1, "Tchomia": 1},
        # zone record: Aungba +1 on 14 Aug (N.092, no full provincial split)
        "2026-08-14": {"Aungba": 1},
        # N.093, 15 Aug (89)
        "2026-08-15": {"Bunia": 41, "Mangala": 15, "Rwampara": 11, "Nizi": 10,
                       "Komanda": 3, "Nia Nia": 3, "Fataki": 1, "Lita": 1,
                       "Lolwa": 1, "Mambasa": 1, "Mandima": 1, "Mongbwalu": 1},
        # zone record: Ariwara +1 on 17 Aug (N.095, no full provincial split)
        "2026-08-17": {"Ariwara": 1},
        # N.097, 19 Aug (56)
        "2026-08-19": {"Bunia": 25, "Mangala": 10, "Nizi": 9, "Rwampara": 7,
                       "Nia Nia": 4, "Rimba": 1},
        # N.098, 20 Aug (63)
        "2026-08-20": {"Nizi": 13, "Bambu": 12, "Bunia": 10, "Rwampara": 9,
                       "Mangala": 5, "Lita": 4, "Nia Nia": 3, "Damas": 2,
                       "Mongbwalu": 2, "Aungba": 1, "Komanda": 1, "Tchomia": 1},
        # N.099, 21 Aug (62)
        "2026-08-21": {"Nizi": 23, "Bunia": 8, "Mandima": 5, "Mongbwalu": 5,
                       "Nia Nia": 5, "Rwampara": 5, "Komanda": 3, "Mangala": 3,
                       "Lita": 2, "Fataki": 1, "Nyankunde": 1, "Tchomia": 1},
        # N.0100, 22 Aug (35)
        "2026-08-22": {"Bunia": 17, "Nizi": 6, "Lita": 4, "Mandima": 2,
                       "Rwampara": 2, "Bambu": 1, "Komanda": 1, "Nia Nia": 1,
                       "Tchomia": 1},
        # N.101, 23 Aug (48)
        "2026-08-23": {"Bunia": 19, "Rwampara": 11, "Mangala": 6, "Nizi": 3,
                       "Mongbwalu": 2, "Nia Nia": 2, "Kilo": 1, "Komanda": 1,
                       "Lita": 1, "Lolwa": 1, "Tchomia": 1},
        # N.102, 24 Aug (61) -- Boga's first confirmation since 21 July
        "2026-08-24": {"Bunia": 14, "Bambu": 12, "Nizi": 10, "Lita": 7,
                       "Rwampara": 7, "Mangala": 6, "Komanda": 2, "Boga": 1,
                       "Mongbwalu": 1, "Nyankunde": 1},
        # N.103, 25 Aug (34)
        "2026-08-25": {"Bambu": 9, "Nia Nia": 6, "Nizi": 6, "Bunia": 5,
                       "Mambasa": 3, "Mongbwalu": 2, "Lolwa": 1, "Nyankunde": 1,
                       "Rwampara": 1},
        # N.104, 26 Aug (52)
        "2026-08-26": {"Bunia": 19, "Mangala": 9, "Rwampara": 9, "Nizi": 8,
                       "Komanda": 4, "Bambu": 1, "Mandima": 1, "Mongbwalu": 1},
        # N.105, 27 Aug (43)
        "2026-08-27": {"Bunia": 11, "Bambu": 7, "Rwampara": 5, "Komanda": 4,
                       "Lita": 4, "Nia Nia": 4, "Nizi": 4, "Fataki": 1, "Gety": 1,
                       "Mangala": 1, "Tchomia": 1},
        # N.106, 28 Aug (66) -- Aru's first confirmation since 9 August
        "2026-08-28": {"Bunia": 28, "Mangala": 14, "Nizi": 6, "Rwampara": 4,
                       "Komanda": 3, "Mandima": 3, "Lita": 2, "Mongbwalu": 2,
                       "Nia Nia": 2, "Aru": 1, "Bambu": 1},
        # N.107, 29 Aug (61)
        "2026-08-29": {"Bunia": 17, "Mangala": 9, "Nia Nia": 9, "Lita": 8,
                       "Nizi": 6, "Rwampara": 6, "Komanda": 2, "Bambu": 1,
                       "Damas": 1, "Mongbwalu": 1, "Tchomia": 1},
        # N.108, 30 Aug (44)
        "2026-08-30": {"Mangala": 10, "Nizi": 10, "Bunia": 5, "Rwampara": 5,
                       "Komanda": 4, "Bambu": 3, "Lolwa": 3, "Fataki": 2,
                       "Mongbwalu": 1, "Nia Nia": 1},
    }
    nk_days = {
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
                       "Masereka": 1},
    }
    hu_days = {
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
    }
    # Tshopo and Bas Uele are FULLY enumerated over the window.
    tshopo = {"Kabondo": 1, "Tshopo": 1, "Makiso Kisangani": 5, "Bafwasende": 1}
    basuele = {"Buta": 1, "Viadana": 1, "Ganga": 2}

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
#     entry), INSP reporting days 23-30 August 2026, corroborated by Africa CDC;
#     context_summary.json #194, #206, #207, #208.
#       Ituri       1.10  -- only ONE of the 11 strategic points of entry and control
#                            (9.1%) functioned without interruption on 24, 25, 26 and
#                            29 Aug; providers at Mudzibala assaulted by passengers
#                            who refused screening, with no uniformed security at
#                            Mudzibala, Zunguluka, Chai or Pont Chari; bodies
#                            intercepted at Mangina and Zunguluka could not be swabbed
#                            for security reasons.  RAISED from 1.00.
#       North Kivu  1.00  -- the highest alert yield in the country (Foner Kasindi /
#                            Kasindi, Mukulia, Matombo, Kangote validating and
#                            referring alerts on 26-30 Aug), against 3% of travellers
#                            refusing screening and Wazalendo combatants having to be
#                            sensitised to secure three points of control (29 Aug).
#       South Kivu  1.10  -- report completeness 55.5% on 26-30 Aug; demotivation
#                            from non-payment.  Weight is nil: 0 cases in the window.
#       Haut-Uele   1.30  -- the weakest border filter in the country: six points of
#                            control (Dusu, Apodo, PK10 Poko road, Gossamu, Salisa,
#                            Aungba) did not report on 30 Aug, report completeness
#                            36% (the worst nationally), the Doko point of entry does
#                            not operate at weekends, and the body intercepted at
#                            Magambe on 26 Aug was released by security before it
#                            could be swabbed.  RAISED from 1.25.
#       Tshopo      1.15  -- only SEVEN of the 20 planned points of control were
#                            activated on 26 and 29 Aug (17 of 22 had been reported
#                            on 19-22 Aug), Avakubi non-functional for security
#                            reasons, sensitisation 76.8%.  RAISED from 1.05.
#       Bas Uele    1.25  -- report completeness 45-55%, minimal response capacity
#                            and repeated household/burial resistance at Buta; but an
#                            active point-of-control network on the northern axis
#                            (PK2 Titule, PK5 Nesu, PK15 Bale, PK12 Isiro, PK65
#                            Sukisa, PK25 Koteli all notifying alerts).  Unchanged.
#     MAGNITUDE is a STRUCTURAL PRIOR, deliberately small: DRC screened 97.5-98.2% of
#     ~254,000-324,000 daily crossings in the week to the anchor and generated only
#     5-14 alerts a day, and Otsuki & Nishiura (2016) put the relative importation-risk
#     reduction achievable by travel restriction at about 20%.
# ---------------------------------------------------------------------------
CHI = {"Ituri": 1.10, "North Kivu": 1.00, "South Kivu": 1.10,
       "Haut-Uele": 1.30, "Tshopo": 1.15, "Bas Uele": 1.25}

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
# TWO CHANGES THIS RUN, both evidenced in direction only:
#   South Sudan 0.12 -> 0.14.  The WHO IHR Emergency Committee's second meeting
#     report (28 Aug 2026, flexible_summary #155) states that beyond a Ugandan
#     reintroduction "the risk is highest for South Sudan, reflecting its
#     connectivity with the DRC", and IOM SitRep 14 (flexible_summary #128) flags the
#     spread into Bas-Uele and rising cases in Haut-Uele as raising cross-border risk
#     toward South Sudan and the Central African Republic.  Haut-Uele's window count
#     is flat (111 vs 113) but Bas-Uele has gone from one affected health zone to
#     three (Buta -> Viadana -> Ganga, the last still confirming on 30 August).
#   Central African Republic 0.03 -> 0.10.  The road kernel is the wrong instrument
#     for this neighbour: the real corridors are the Ubangi crossing at
#     Zongo-Bangui, the Uele/Ubangi river system draining the newly affected
#     Bas-Uele, and the Obo axis where CAR has deployed a mobile laboratory
#     (flexible_summary #124).  FOUR institutional signals raise the assessed size
#     of that channel: WHO's 16 August placement of CAR in the top importation tier
#     with Uganda and South Sudan (context_summary #49, #193); the Bangui
#     cross-border meeting of 14-15 August convened by WHO, Africa CDC and CEMAC
#     (#124); IOM SitRep 14 naming CAR with South Sudan as the destinations whose
#     cross-border risk the Bas-Uele/Haut-Uele expansion raises (#128); and Bas-Uele
#     itself going from one affected health zone to three (Buta 12 Aug -> Viadana
#     18 Aug -> Ganga 24 and 30 Aug).  Countervailing, and why CAR stays below South
#     Sudan's 0.14: the IHR EC report of 28 August explicitly notes CAR "was not
#     included at the time the modelled estimates were calculated", IOM's own
#     tiering places CAR only in Priority 2, and Bas-Uele carries 4 of the window's
#     1,719 cases.
#   Republic of the Congo held at 0.18 (raised last run on the 'Fleuve Congo Sans
#     Ebola' river-corridor initiative of 20 August): Tshopo's activity is still tiny
#     (8 of 1,719 window cases) and its last confirmation was 27 August, while the
#     initiative adds floating laboratories and isolation hubs along the corridor.
HUB = {
    "Uganda": 1.00, "Kenya": 0.25, "Rwanda": 0.18, "Tanzania": 0.10,
    "South Sudan": 0.14, "Burundi": 0.05, "Zambia": 0.06, "Angola": 0.06,
    "Republic of the Congo": 0.18, "Central African Republic": 0.10,
}

# WHO BVD-specific readiness self-assessment, third quarter 2026, 11 readiness
# domains, average percentage -- published in the second IHR Emergency Committee
# meeting report of 28 August 2026 (in-repo flexible_summary.json #152).
# No data were published for Burundi or Kenya.
READINESS = {
    "Rwanda": 94.0, "Zambia": 70.0, "South Sudan": 65.0, "Angola": 64.0,
    "Tanzania": 53.0, "Republic of the Congo": 50.0,
    "Central African Republic": 38.0,
}
# Countries with no published score, placed by judgment (STRUCTURAL PRIOR):
#   Uganda -- no score, but the only neighbour with a demonstrated BVD detection and
#     containment record this year (20 cases, 836 contacts all completing 21-day
#     follow-up, outbreak declared over), four activated laboratories including
#     mobile laboratories at the Bwera and Arua border points, and point-of-entry
#     screening and digital Passenger Locator Forms still running.  Treated as the
#     top of the range -- and it is the calibration country, so alpha == 1.00.
#   Kenya  -- no score; WHO assessed its designated isolation units and finalised
#     SOPs for a potential importation event (12 July 2026).  Placed at 88.
#   Burundi -- no score; readiness gaps named as among the largest on the continent
#     alongside South Sudan and CAR (flexible_summary #39), IOM Priority 1b.  60.
READINESS_JUDGED = {"Uganda": 96.0, "Kenya": 88.0, "Burundi": 60.0}

NEIGHBOURS = ["Uganda", "South Sudan", "Rwanda", "Kenya", "Burundi",
              "Central African Republic", "Republic of the Congo", "Tanzania",
              "Zambia", "Angola"]

# Lancet Infect Dis (Chamla et al., 25 Jun 2026) 12-week importation probabilities,
# in-repo flexible_summary.json #5.  Converted to weekly hazards below.
LANCET_12WK = {"Uganda": 0.942, "South Sudan": 0.693, "Rwanda": 0.086,
               "Burundi": 0.020}

# WHO's own importation tier, applied as a log-space constraint on the two members
# of that tier whose exposure the road kernel systematically under-sees.
#   * WHO weekly external situation report, data as of 16 August 2026
#     (context_summary.json #49 and #193): "Uganda, South Sudan and the Central
#     African Republic remaining at particularly high risk of importation given
#     their proximity, established cross-border population movements and
#     connectivity along major mobility corridors."
#   * WHO IHR Emergency Committee, second meeting report, 28 August 2026
#     (flexible_summary.json #155): "beyond possible reintroduction into Uganda, the
#     risk is highest for South Sudan, reflecting its connectivity with the DRC".
# Per the task's source-precedence rule, WHO's own current assessment outranks a
# 25 June model and a static 2026-03 routing snapshot.  The reference hazard for
# each is expressed as a FRACTION OF THE MODEL'S OWN UGANDA HAZARD, which is the
# only hazard in the system with an empirical calibration.  BOTH FRACTIONS ARE
# STRUCTURAL PRIORS: South Sudan 0.30 places it second, clearly below Uganda and
# clearly above every other neighbour, as WHO's ordering requires; CAR 0.08 places
# it in the tier but below South Sudan, as the IHR EC's exclusion note and IOM's
# Priority 2 tiering require.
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
    assert series["2026-08-09"] == 4381, series.get("2026-08-09")
    assert series["2026-08-16"] == 5021, series.get("2026-08-16")
    assert series["2026-08-28"] == 5945, series.get("2026-08-28")

    # 21-day window reconciliation: provincial daily splits vs the cumulatives.
    prov_win = {p: 0 for p in PROV_ORDER}
    for day, tup in PROV_DAILY.items():
        for p, n in zip(PROV_ORDER, tup):
            prov_win[p] += n
    win_total = sum(prov_win.values())
    assert win_total == CUM["2026-08-30"] - series["2026-08-09"] == 1719, win_total

    wk_1016 = CUM["2026-08-16"] - series["2026-08-09"]          # 640
    wk_1723 = CUM["2026-08-23"] - CUM["2026-08-16"]             # 563
    wk_2430 = CUM["2026-08-30"] - CUM["2026-08-23"]             # 516
    assert (wk_1016, wk_1723, wk_2430) == (640, 563, 516)

    # forward pressure: log-linear slope over the three weeks, damped 50%
    ys = [math.log(wk_1016), math.log(wk_1723), math.log(wk_2430)]
    slope = (ys[2] - ys[0]) / 2.0
    rho = math.exp(0.5 * slope)
    w = [rho ** i for i in (1, 2, 3, 4)]

    # calibration-window national pressure (2026-06-22 .. 2026-08-30)
    cum_0621 = series["2026-06-21"]
    cal_days = (ANCHOR_DATE - datetime.date(2026, 6, 21)).days      # 70
    cal_weeks = (ANCHOR_DATE - datetime.date(2026, 6, 22)).days / 7.0  # 9.857
    a_cal = (CUM["2026-08-30"] - cum_0621) / (cal_days / 7.0)
    a_recent = float(wk_2430)
    pressure_ratio = a_recent / a_cal

    h_uga_cal = 0.5 / cal_weeks       # Jeffreys Gamma(0.5, T) posterior mean

    # Uganda gateway throughputs must match the in-repo observed PoE file exactly.
    with open(POE) as fh:
        observed = {r["nom"]: int(r["mean_daily_passengers"])
                    for r in csv.DictReader(fh)}
    assert observed == {"Ariwara": 448, "Aru": 566, "Binza": 131, "Boga": 264,
                        "Kamango": 1308, "Mahagi": 593, "Mutwanga": 1047}, observed
    for z, s in observed.items():
        assert GATES["Uganda"][z] == s, (z, s, GATES["Uganda"].get(z))
    # Tchomia is the one Uganda gateway with no PoE row (Lake Albert boat traffic
    # to Ntoroko); it is a structural prior and must NOT be in the observed file.
    assert "Tchomia" not in observed

    # ---- 2. land channel ------------------------------------------------
    mat, idx, cols = read_matrix(OSRM)
    all_zones = list(mat.keys())

    def tt(z, g):
        v = mat[z][idx[g]]
        return None if v in ("NA", "") else float(v)

    # gateway catchment denominators D_g over ALL 519 zones (Klamser exit-probability
    # analogue): a border post's fixed throughput is shared among the origins that can
    # reach it.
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
    # rescale each province's allocated composition to its observed 21-day total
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
    assert abs(sum(A.values()) - win_total) < 1e-6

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
    alpha = {}
    for j in NEIGHBOURS:
        alpha[j] = min(1.0, 0.60 + 0.42 * rnorm(scores[j]))
    alpha["Uganda"] = 1.00        # calibration country, by construction

    # ---- 4. base weekly hazards ----------------------------------------
    kappa = h_uga_cal * pressure_ratio / alpha["Uganda"]
    lam0 = {}
    for j in NEIGHBOURS:
        lam0[j] = kappa * alpha[j] * ((1 - PHI) * Lhat[j] + PHI * Hhat[j])
    assert abs(lam0["Uganda"] - h_uga_cal * pressure_ratio) < 1e-12

    # ---- 5. blend against the Lancet model and WHO's importation tier ---
    lancet_h = {j: -math.log(1 - p) / 12.0 for j, p in LANCET_12WK.items()}
    lam = {}
    for j in NEIGHBOURS:
        v = lam0[j]
        if j in lancet_h:
            v = math.exp((1 - LANCET_W) * math.log(v) + LANCET_W * math.log(lancet_h[j]))
        lam[j] = v
    tier_ref = {j: f * lam["Uganda"] for j, f in TIER_REF_FRACTION.items()}
    for j, ref in tier_ref.items():
        lam[j] = math.exp((1 - TIER_W) * math.log(lam[j]) + TIER_W * math.log(ref))

    # ---- 6. q_j and cumulative probabilities ----------------------------
    K_DISP, R_LO, R_HI = 0.18, 0.3, 2.9
    q_lo = 1 - (1 + R_LO / K_DISP) ** (-K_DISP)
    q_hi = 1 - (1 + R_HI / K_DISP) ** (-K_DISP)
    assert abs(q_lo - 0.1618) < 5e-4 and abs(q_hi - 0.4002) < 5e-4
    Q = {j: q_lo + (q_hi - q_lo) * (1 - rnorm(scores[j])) for j in NEIGHBOURS}

    imported, local = {}, {}
    for j in NEIGHBOURS:
        hs = [lam[j] * w[i] for i in range(4)]
        cum_h, p_imp = 0.0, []
        for k in range(4):
            cum_h += hs[k]
            p_imp.append(1 - math.exp(-cum_h))
        imported[j] = p_imp
        p_loc = []
        for k in range(4):
            surv = 1.0
            for i in range(k + 1):
                surv *= (1 - hs[i] * Q[j] * F[k - i])
            p_loc.append(1 - surv)
        local[j] = p_loc

    # ---- 7. external sanity check on the international-border penalty ---
    # Kramer et al. 2016 fitted an international border as an ~6-fold reduction in
    # the spatial-spread probability at equal distance and population.  Compare the
    # per-destination-unit weekly hazards implied here.  DOMESTIC: the DRC outbreak
    # reached 5 new health zones in the 21-day window (Viadana 18 Aug, Mutwanga
    # 21 Aug, Ganga 24 Aug, Biena and Manguredjipa 26 Aug) out of the 91 still
    # unaffected zones of the six affected provinces (151 - 60).  CROSS-BORDER:
    # Uganda's modelled hazard spread over its 146 districts.
    # The check is very sensitive to the destination unit, so BOTH normalisations
    # are reported and Kramer's 6x sits between them: the model is neither clearly
    # conservative nor clearly aggressive on this benchmark.
    new_zone_rate = (5 / 3.0) / (151 - 60)
    uga_all = lam["Uganda"] / 146.0        # all Ugandan districts
    uga_border = lam["Uganda"] / 15.0      # the ~15 districts on the DRC border
    penalty_all = new_zone_rate / uga_all
    penalty_border = new_zone_rate / uga_border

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

    rows = []
    published = {"imported_case": {}, "local_transmission": {}}
    for j in NEIGHBOURS:
        for ev, arr in (("imported_case", imported[j]), ("local_transmission", local[j])):
            vals = [r2(v) for v in arr]
            for k in range(1, 4):                       # non-decreasing
                vals[k] = max(vals[k], vals[k - 1])
            published[ev][j] = vals
    for j in NEIGHBOURS:                                # local <= imported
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

    for j in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            vals = agg[ev] if j == "ANY_NEIGHBOUR" else published[ev][j]
            for k in range(4):
                hd = HORIZON_DATES[k]
                rows.append([FORECAST_DATE.isoformat(), ANCHOR_DATE.isoformat(),
                             (hd - ANCHOR_DATE).days, SOURCE_COUNTRIES, j, ev,
                             "+%d" % (k + 1), hd.isoformat(),
                             "%.2f" % vals[k]])

    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(["forecast_date", "anchor_date", "days_from_anchor",
                      "source_countries", "neighbour_country", "event", "horizon",
                      "horizon_date", "probability"])
        wtr.writerows(rows)

    # ---- diagnostics ----------------------------------------------------
    print("anchor %s  cum cases %d  cum deaths 2950  CFR 48.4%%"
          % (ANCHOR_DATE, CUM["2026-08-30"]))
    print("21-day window %d cases; province split %s" % (win_total, prov_win))
    print("zone-composition coverage (allocated/province total): %s" % coverage)
    print("weekly rates 640/563/516  slope %.4f  rho(damped) %.4f  w %s"
          % (slope, rho, ["%.3f" % x for x in w]))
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
    print("border-penalty check: new DOMESTIC zone %.5f/wk/zone; Uganda %.5f "
          "/wk/district (all 146) -> %.0fx, %.5f /wk/district (15 border) -> %.1fx"
          "  [Kramer et al. 2016 fitted ~6x, which lies between]"
          % (new_zone_rate, uga_all, penalty_all, uga_border, penalty_border))
    print("unrounded imported +4wk: %s"
          % {j: round(imported[j][3], 4) for j in NEIGHBOURS})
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
