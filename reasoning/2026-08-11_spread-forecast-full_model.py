#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border spillover forecast, BDBV 2026 (DRC -> land neighbours).

forecast_date : 2026-08-11  (run context)
anchor_date   : 2026-08-07  (INSP SitRep N deg 085, reporting day 7 Aug 2026:
                             4,209 cumulative confirmed / 1,916 confirmed deaths)

ANCHOR RECONCILIATION
---------------------
data/processed/DRC_numerical_data_daily.csv carries 4209/1916/828 on a row LABELLED
2026-08-08, and its metadata records the GitHub INSP-sitrep series latest_date
2026-08-08 / latest_value 4209.  data/spread-summaries/spread_summary.json (DRC
country record) attributes exactly those figures to "INSP's situation report N deg 085
for the reporting day of 7 August 2026" and sets the DRC record's
last_confirmed_case_date to 2026-08-07.  The national institute (INSP) is the more
authoritative source for its own reporting day, so the anchor is dated 2026-08-07.
The row labelled 2026-08-06 in the same CSV (5 / 53 / 3 / 4 / 2) is a mis-parsed
INSP grid: the metadata's insp_gap_fallbacks entry for 2026-08-06 shows those are
24-hour INCREMENTS from SitRep N deg 084, whose true cumulative is 4,120 / 1,887.
That row is therefore not used anywhere below.

SOURCE COUNTRY SET  --  DRC only
--------------------------------
Uganda's Ministry of Health declared its outbreak OVER on 28 July 2026:
 * data/spread-summaries/spread_summary.json, Uganda country record, status "ended",
   last confirmed case 2026-06-21 (Africa CDC executive briefs No. 71, 74-77, 79-82).
 * data/web_research/flexible_summary.json #50 -- WHO Disease Outbreak News DON614
   (1 Aug 2026): "WHO monitoring continues for 42 days from Uganda's outbreak end
   declaration date of 28 July 2026 to confirm no missed transmission chains."
   This is WHO itself dating the declaration to 28 July, which resolves the apparent
   conflict with WHO's SitRep phrasing ("17 days without a new confirmed case" on
   2 Aug, counted from the 16 July discharge of the last patient).
 * data/processed/uganda/numerical_data_uganda_numerical_values.csv (as of
   2026-07-28): 0 current admissions, 0 active contacts under follow-up, 831/836
   contacts all completed.
Uganda therefore moves from *source* to *target*: any further confirmed case there is
a re-introduction, i.e. exactly the `imported_case` event.  Kenya has no DRC land
border but is retained in the target set as a second-order neighbour via the Uganda
transit corridor (see the reasoning file); flagged there as a structural prior.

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
       T    = OSRM road travel time in minutes, DRC health zone -> border gateway
              health zone (data/raw/bdbv2026_mobility_data/data/osrm/processed/
              osrm__travel_time__static.matrix.csv, retrieved_on 2026-03-17)
       s_g  = gateway crossing volume.  For UGANDA these are OBSERVED mean daily
              passengers (data/raw/bdbv2026_mobility_data/data/cross-border-movements/
              processed/cross_border__poe_passengers__static.csv, Imperial MRC GIDA
              18 May 2026).  Every other neighbour's s_g is a STRUCTURAL PRIOR on the
              same passengers/day scale.
       chi  = exit-control multiplier: the share of planned points of entry/control
              actually activated differs by an order of magnitude between provinces
              (INSP, 7 Aug 2026: Ituri 60/60, North Kivu 18/18, South Kivu 9/9 vs
              Haut-Uele 10/38 = 26.3% and Tshopo 6/19 = 31.6%), and Haut-Uele had
              never notified a single alert at its points of entry until 7 Aug 2026,
              when 9 of the day's 15 national alerts were notified there and NONE was
              validated, isolated or referred.  STRUCTURAL PRIOR, direction evidenced.
  H_j  hub / long-range channel (regional trunk road + air + river), a STRUCTURAL
       PRIOR normalised to Uganda = 1.00.  This is the channel that produced the 2026
       Kampala cluster (cases moved ~1,000 km from Ituri to Kampala) and the only
       channel in which the Congo-River corridor out of Kisangani can be represented.
  alpha_j = ascertainment multiplier, P(importation detected AND laboratory confirmed
       inside the horizon).  STRUCTURAL PRIOR from the in-repo WHO readiness evidence.
  phi = share of the Uganda hazard carried by the hub channel at calibration (0.50,
       structural prior, swept).

CALIBRATION of kappa (the single absolute scale)
------------------------------------------------
Uganda has detected NO importation since its last confirmed case on 21 June 2026
(data/processed/uganda/numerical_data_uganda_cases.csv) -- 47 days = 6.714 weeks to
the anchor -- while DRC confirmed incidence rose from 1,048 to 4,209.  With 0 events
the Jeffreys Gamma(0.5, 6.714) posterior mean WINDOW-AVERAGE weekly hazard is
0.5/6.714 = 0.0745/wk.  kappa is solved so that lambda_UGANDA, evaluated on a
reconstructed window-average profile, equals that.  The reconstruction uses the zone
set affected by the window midpoint (15 July 2026; first_case_date <= 2026-07-15 in
spread_summary.json) with the anchor relative shares, rescaled to the window-average
21-day national incidence (4209-1048)/6.714*3 = 1,412 confirmed cases.  Forward
hazards are then evaluated on the ANCHOR profile, so the August escalation of
Haut-Uele and the border belt raises the forward hazard ENDOGENOUSLY.

CROSS-CHECK / BLEND: Chamla, Belizaire, Co, Jinadu, Mamadu, Atagbaza (WHO), "Size of
the 2026 Ebola outbreak and risk of cross-border spillover from Bundibugyo virus in
Ituri Province, DR Congo", Lancet Infect Dis, 25 Jun 2026,
doi:10.1016/S1473-3099(26)00320-8 (in-repo data/web_research/flexible_summary.json
#5): 12-week importation probabilities Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%,
Burundi 2.0% -> constant weekly hazards -ln(1-p)/12.  Blended with the model hazard in
log space.  The Lancet Uganda hazard implies P(0 events in 6.714 wk) = 0.16, so it is
discounted (weight 0.20) but not ignored.

LOCAL TRANSMISSION
------------------
P_local_j(k) = 1 - prod_{i<=k} ( 1 - h_j * q_j * f(k-i) )
q_j = P(>=1 secondary case | introduction), bounded by a negative-binomial branching
process: CDC EID 21(8), Aug 2015, "Estimates of Outbreak Risk from New Introductions
of Ebola with Immediate and Delayed Transmission Control"
(https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article).  P(>=1 secondary) =
1-(1+R/k)^-k gives 0.21 at R=0.3,k=0.5 (immediate isolation) up to 0.62-0.74 at
R=2.9 (delayed recognition); q_j is placed in that interval by readiness.  Realised
in-repo precedent: Uganda's 15 imported cases produced 5 locally acquired cases,
while the imported cases in France (24 Jun 2026) and Germany (Frankfurt medevac,
12 Jul 2026) produced none.
f(d) = P(the onward generation is confirmed within d further weeks) =
[0.05, 0.35, 0.72, 0.90], from BDBV mean incubation 6.3 days (Bongiovanni et al.,
Int J Infect Dis, final version 6 Aug 2026, in-repo flexible_summary #22) plus the
10-16 day average inter-case interval (US CDC, MMWR 11 Jun 2026, flexible_summary #49).

METHOD REFERENCES (web; method only -- no current-outbreak figures taken online)
  * Iannelli, Koher, Brockmann et al., "Inferring country-specific import risk of
    diseases from the world air transportation network", PLOS Comput Biol
    20(1):e1011775, doi:10.1371/journal.pcbi.1011775 -- effective-distance import-risk
    framework (d_eff = d0 - ln P; fixed-throughput exit probability at each node,
    which is the source of the catchment normalisation D_g).
  * CDC EID 21(8) 2015 branching-process outbreak-risk bounds (above).
  * ECDC DRC/Uganda Ebola page + CDC MMWR 68(50) for the 2018-2020 Nord-Kivu
    exportation record used as the historical low-end reality check.

ANY_NEIGHBOUR = 1 - prod_j (1 - p_j) under an explicit approximate-independence
assumption (a regional surge, or one index case travelling onward through two
countries, correlates the risks, so independence slightly overstates the union),
clipped into [max_j p_j, sum_j p_j] of the published rows.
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
UGA_TS = os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_cases.csv")
OUT_CSV = os.path.join(REPO, "forecasts/spread/2026-08-11_full.csv")

FORECAST_DATE = datetime.date(2026, 8, 11)
ANCHOR_DATE = datetime.date(2026, 8, 7)
SOURCE_COUNTRIES = "DRC"
# Weekly reporting week-endings are Sundays: WHO weekly external situation report 12
# has "data as of 2 August 2026" and report 11 "as of 26 July 2026" - both Sundays
# (data/spread-summaries/spread_summary.json).  The next four Sundays on/after
# forecast_date 2026-08-11 (a Tuesday):
HORIZON_DATES = [datetime.date(2026, 8, 16), datetime.date(2026, 8, 23),
                 datetime.date(2026, 8, 30), datetime.date(2026, 9, 6)]

TAU = 450.0        # effective-distance decay, minutes of road travel time
PHI = 0.50         # share of the Uganda hazard from the hub channel at calibration
F = [0.05, 0.35, 0.72, 0.90]

# ---------------------------------------------------------------------------
# 1.  A_z : confirmed cases per DRC health zone in the 21 days to the anchor
#     (2026-07-18 .. 2026-08-07).
#
#     Zone composition WITHIN each province: WHO weekly external situation report 12
#     health-zone table, "data as of 2 August 2026", as transcribed per zone in
#     data/spread-summaries/spread_summary.json ("N cases ... in the previous 21
#     days").  Zones first affected after the WHO cut-off, or with an INSP-reported
#     confirmation between 3 and 7 August, are added from INSP SitRep N deg 081-085
#     (same file).
#
#     Province TOTALS: WHO's 21-day window ends 2026-08-02, the anchor's ends
#     2026-08-07, so the window is ROLLED FORWARD five days:
#         anchor_21d(prov) = WHO12_21d(prov)  +  INSP increments 3-7 Aug (prov)
#                                             -  estimated increments 13-17 Jul (prov)
#     * INSP provincial increments 3-7 Aug 2026 (SitRep N deg 081-085; the 5 Aug
#       report gives only the national total of 80, allocated on the mean provincial
#       mix of the four surrounding days, with Gombari/Haut-Uele and Bafwasende/Tshopo
#       each guaranteed their one newly affected zone):
#         3 Aug I 58, NK 12, HU  2, T 0 |  4 Aug I 85, NK 10, HU 4, T 0
#         5 Aug I 62, NK 11, HU  6, T 1 |  6 Aug I 42, NK 11, HU 13, T 1
#         7 Aug I 73, NK 12, HU  4, T 0 -> totals I 320, NK 56, HU 29, T 2 = 407,
#       which reconciles exactly with the national series (4209 - 3802 = 407).
#     * The 13-17 Jul increments to be dropped are not reported by province, so the
#       national total for those days from the in-repo daily series (2267 - 1963 = 304)
#       is split on WHO12's own provincial shares.  STATED APPROXIMATION.
#     The result is rescaled so that the provincial totals sum to the anchor 21-day
#     national total.  Net effect and the key change of the week: Haut-Uele's
#     exportation weight rises about 45% relative to WHO's 21-day table to 2 August.
# ---------------------------------------------------------------------------
WHO12_21D = {
    # ---- Ituri (WHO SitRep 12, 21 days to 2026-08-02) ----
    "Ituri": {
        "Bunia": 380, "Rwampara": 250, "Nizi": 271, "Mongbwalu": 216, "Lita": 82,
        "Nia Nia": 68, "Mangala": 55, "Bambu": 33, "Fataki": 30, "Tchomia": 24,
        "Kilo": 20, "Nyankunde": 16, "Damas": 13, "Adja": 11, "Komanda": 10,
        "Mandima": 8, "Drodro": 6, "Ariwara": 6, "Mambasa": 5, "Rimba": 5,
        "Lolwa": 5, "Aungba": 4, "Mahagi": 4,
        # border zones with an INSP-reported confirmation after the WHO cut-off:
        "Aru": 3,     # WHO 2 + 1 new confirmed case (community death) INSP N deg 083, 5 Aug
        "Logo": 3,    # WHO 2 + 1 new confirmed case INSP N deg 081, 3 Aug
        "Gety": 1,    # reactivated: first confirmation since 21 May, INSP N deg 083, 5 Aug
        "Boga": 0, "Kambala": 0,
    },
    # ---- North Kivu ----
    "North Kivu": {
        "Katwa": 110, "Butembo": 41, "Beni": 33, "Musienene": 32, "Kyondo": 6,
        "Kalunguta": 5, "Masereka": 2, "Oicha": 1,
        "Lubero": 1,   # first confirmed case, a death, 2 Aug 2026
        "Vuhovi": 1,   # re-introduction episode, first case 2 Aug 2026
        "Goma": 0, "Mabalako": 0,
    },
    # ---- Haut-Uele ----
    "Haut-Uele": {
        "Isiro": 18, "Boma Mangbetu": 11, "Pawa": 9, "Wamba": 8, "Rungu": 1,
        "Gombari": 1,  # newly affected 5 Aug 2026, case imported from PK-51 Niania
    },
    # ---- Tshopo ----
    "Tshopo": {
        "Wanierukula": 1, "Kabondo": 1,
        "Bafwasende": 1,  # newly affected 5 Aug 2026, Niania axis
        "Makiso Kisangani": 0, "Lubunga (Tshopo)": 0, "Mangobo": 0,
    },
    # ---- South Kivu ----
    "South Kivu": {"Miti Murhesa": 0},
}
# INSP provincial increments 3-7 Aug 2026 (SitRep N deg 081-085); see above.
INC_AUG3_7 = {"Ituri": 320.0, "North Kivu": 56.0, "Haut-Uele": 29.0,
              "Tshopo": 2.0, "South Kivu": 0.0}

# Exit-control multiplier by province of origin (see module docstring).
CHI = {"Ituri": 1.00, "North Kivu": 1.00, "South Kivu": 1.00,
       "Haut-Uele": 1.25, "Tshopo": 1.15}

# Zones already affected on/before 2026-07-15 (first_case_date <= 2026-07-15 in
# data/spread-summaries/spread_summary.json; zones whose first_case_date is null but
# which were active well before that date are included).  Used ONLY to rebuild the
# calibration-window profile.
AFFECTED_BY_20260715 = {
    "Bunia", "Rwampara", "Mongbwalu", "Nizi", "Lita", "Nia Nia", "Mangala",
    "Bambu", "Tchomia", "Nyankunde", "Fataki", "Mambasa", "Damas", "Mandima",
    "Drodro", "Komanda", "Kilo", "Lolwa", "Logo", "Rimba", "Aru", "Boga",
    "Kambala", "Gety", "Aungba", "Ariwara", "Mahagi",
    "Katwa", "Butembo", "Musienene", "Beni", "Kyondo", "Oicha", "Masereka",
    "Kalunguta", "Goma", "Mabalako", "Vuhovi",
    "Wamba", "Isiro", "Pawa", "Boma Mangbetu",
    "Makiso Kisangani", "Lubunga (Tshopo)", "Mangobo",
    "Miti Murhesa",
}

# ---------------------------------------------------------------------------
# 2.  Border gateways.  s_g in mean daily passengers.
#     Uganda: OBSERVED (cross_border__poe_passengers__static.csv), asserted below.
#     All others: STRUCTURAL PRIOR on the same scale, unchanged from the 2026-08-04
#     run so that week-on-week movement is driven by the epidemiology, not by
#     re-tuned priors.
# ---------------------------------------------------------------------------
GATES = {
    "Uganda": {  # observed PoE volumes; Tchomia (Lake Albert boats) is a prior
        "Kamango": 1308, "Mutwanga": 1047, "Mahagi": 593, "Aru": 566,
        "Ariwara": 448, "Boga": 264, "Binza": 131, "Tchomia": 150,
    },
    "South Sudan": {   # Aru/Ingbokolo-Yei and the Aba-Kaya/Nimule roads
        "Aba": 300, "Aru": 250, "Ariwara": 200, "Faradje": 150,
        "Dungu": 80, "Doruma": 50,
    },
    "Rwanda": {        # Goma-Gisenyi and Bukavu-Rusizi, both very high volume
        "Goma": 3000, "Ruzizi": 900, "Kabare": 600,
    },
    "Burundi": {       # Uvira-Gatumba into Bujumbura
        "Uvira": 1200,
    },
    "Tanzania": {      # Lake Tanganyika ferries only
        "Kalemie": 120, "Uvira": 100, "Moba": 40,
    },
    "Zambia": {        # Kasumbalesa (assigned to Sakania) and minor Katanga posts
        "Sakania": 400, "Kasenga": 100, "Pweto": 60, "Kilwa": 40,
    },
    "Central African Republic": {   # Zongo-Bangui ferry plus minor Uele posts
        "Zongo": 500, "Yakoma": 60, "Mobayi Mbongo": 60, "Bondo": 60,
        "Monga": 40, "Bili (Bas-Uele)": 30,
    },
    "Republic of the Congo": {      # Kinshasa-Brazzaville Beach ferry
        "Kinshasa": 2000, "Libenge": 60, "Gemena": 20,
    },
    "Angola": {        # Kongo Central / Kwango posts and Cabinda
        "Lukula": 300, "Muanda": 200, "Kahemba": 150, "Kasongo Lunda": 150,
    },
    "Kenya": {},       # no DRC land border - Uganda transit, see KENYA_TRANSIT
}
KENYA_TRANSIT = 0.06

# H_j: relative volume of LONG-RANGE travel out of the affected region into country j.
# STRUCTURAL PRIOR.  Changed from the 2026-08-04 run for one country only:
#   Republic of the Congo 0.10 -> 0.14, because the hub term is the only channel in
#   which the Congo-River corridor can be represented and two new pieces of in-repo
#   evidence bear on it: IOM Multi-Country SitRep 12 (27 Jul - 2 Aug 2026, posted
#   7 Aug, flexible_summary #78) reports IOM "expanding surveillance in Kinshasa
#   following an alert involving a vessel carrying approximately 200 passengers with a
#   probable case", and WHO's "Fleuve sans Ebola" project trained 85 river shipowners
#   in Tshopo on 3-4 Aug 2026 (npi_summary #136) - both indicating that the river
#   channel is now an operational concern.  Flowminder's Kisangani rapid release
#   (flexible_summary #83) flags Congo-River traffic and river ports "including
#   settlements bordering the Republic of the Congo" as surveillance priorities.
HUB = {
    "Uganda": 1.00, "Kenya": 0.25, "Rwanda": 0.18, "Tanzania": 0.10,
    "South Sudan": 0.12, "Burundi": 0.05, "Zambia": 0.06, "Angola": 0.06,
    "Republic of the Congo": 0.14, "Central African Republic": 0.03,
}

# alpha_j: P(importation detected and laboratory confirmed inside the horizon).
# STRUCTURAL PRIOR from the WHO preparedness/prioritisation evidence in
# data/context-summaries/context_summary.json #22 (Priority 1A/1B/2 tiers; average
# readiness score flat at 58% among Priority 1+2 countries; 31 of 47 Member States
# have updated their readiness assessment as of 2 Aug 2026) and the readiness-gap
# ranking in data/web_research/flexible_summary.json #39 (gaps largest in South
# Sudan, Burundi and CAR).  Changed from the 2026-08-04 run only where WHO recorded
# new readiness evidence on 2 Aug 2026: "repeat readiness assessments expanded from
# three to six high-priority countries, KENYA, RWANDA and ZAMBIA joining Angola,
# South Sudan and Tanzania and demonstrating continued improvements".
ALPHA = {
    "Uganda": 1.15,   # 32 PoEs screening, mobile labs Bwera+Arua, mandatory digital
                      # Passenger Locator Forms, post-declaration 42-day WHO monitoring
    "Rwanda": 1.12,   # repeat readiness assessment completed (WHO, 2 Aug 2026)
    "Kenya": 1.12,    # isolation units + SOPs assessed 12 Jul; repeat assessment 2 Aug
    "Zambia": 1.05,   # repeat readiness assessment completed (WHO, 2 Aug 2026)
    "Tanzania": 1.00,
    "Angola": 0.95,
    "Republic of the Congo": 0.90,
    "South Sudan": 0.85,              # 2 ETUs assessed, Juba ToT for 80+ HCWs,
                                      # regional deployment re-added 2 Aug 2026
    "Burundi": 0.80,
    "Central African Republic": 0.70,  # largest readiness gap
}

# q_j = P(>=1 secondary case | introduction), between the immediate-control (0.21) and
# delayed-recognition (0.62-0.74) NB branching-process bounds.  Unchanged.
Q = {
    "Uganda": 0.25, "Rwanda": 0.22, "Kenya": 0.25, "Tanzania": 0.28,
    "Zambia": 0.28, "Angola": 0.28, "Republic of the Congo": 0.32,
    "South Sudan": 0.45, "Burundi": 0.45, "Central African Republic": 0.50,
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
    # 4209 is carried on the row labelled 2026-08-08; spread_summary attributes it to
    # INSP SitRep N deg 085 for reporting day 2026-08-07 (see module docstring).
    cum_anchor = s["2026-08-08"]
    assert cum_anchor == 4209, cum_anchor
    cum_d21 = s["2026-07-17"]          # last row on/before 2026-07-18 minus one day
    assert cum_d21 == 2267, cum_d21
    cum_uga_last = s["2026-06-21"]     # Uganda's last confirmed case, 2026-06-21
    assert cum_uga_last == 1048, cum_uga_last
    a21_anchor = cum_anchor - cum_d21                       # 21 days to the anchor
    # national confirmations 13-17 Jul 2026, the five days that drop out of WHO's
    # 21-day window when it is rolled forward to the anchor
    drop = s["2026-07-17"] - s["2026-07-12"]
    assert drop == 304, drop
    weeks = (ANCHOR_DATE - datetime.date(2026, 6, 21)).days / 7.0
    a21_cal = (cum_anchor - cum_uga_last) / weeks * 3.0     # window-average 21-day
    lam_uga_cal = 0.5 / weeks                              # Jeffreys, 0 events
    return a21_anchor, a21_cal, lam_uga_cal, weeks, drop


def prov_totals(a21_anchor, drop):
    """Roll WHO SitRep 12's provincial 21-day totals forward five days."""
    who = {p: float(sum(z.values())) for p, z in WHO12_21D.items()}
    who_tot = sum(who.values())
    shifted = {p: who[p] + INC_AUG3_7[p] - drop * who[p] / who_tot for p in who}
    k = a21_anchor / sum(shifted.values())
    return {p: v * k for p, v in shifted.items()}


def build_A(a21_anchor, drop):
    """Anchor zone-activity profile: WHO SitRep 12 within-province composition,
    scaled to the rolled-forward provincial totals."""
    tgt = prov_totals(a21_anchor, drop)
    A, prov_of = {}, {}
    for prov, zones in WHO12_21D.items():
        base = float(sum(zones.values()))
        for z, v in zones.items():
            A[z] = 0.0 if base == 0 else v * tgt[prov] / base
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


def build(tau=TAU, phi=PHI, verbose=True):
    a21_anchor, a21_cal, lam_uga_cal, weeks, drop = anchor_numbers()
    M, poe = load_osrm(), load_poe()
    for g, s in GATES["Uganda"].items():           # verify against the in-repo file
        if g in poe:
            assert abs(poe[g] - s) < 1e-6, (g, poe[g], s)
    D = gate_catchments(M, tau)

    A_anc, prov_of = build_A(a21_anchor, drop)

    # calibration profile: zone set of 15 Jul 2026, anchor shares, window-average level
    a_cal = {z: v for z, v in A_anc.items() if z in AFFECTED_BY_20260715}
    tot = sum(a_cal.values())
    a_cal = {z: v * a21_cal / tot for z, v in a_cal.items()}
    L_cal = land_coupling(a_cal, prov_of, M, D, tau)
    L_ref = L_cal["Uganda"]
    L_anc = land_coupling(A_anc, prov_of, M, D, tau)

    kappa = lam_uga_cal / ALPHA["Uganda"]
    scale = a21_anchor / a21_cal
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
        print("Uganda zero-importation window: 2026-06-22 .. %s = %.3f weeks; "
              "Jeffreys window-average hazard %.4f/wk"
              % (ANCHOR_DATE.isoformat(), weeks, lam_uga_cal))
        print("21-day national confirmed incidence: calibration window-avg=%.0f  "
              "anchor(%s)=%.0f  ratio=%.2f"
              % (a21_cal, ANCHOR_DATE.isoformat(), a21_anchor, scale))
        print("anchor provincial 21-day totals: " + ", ".join(
            "%s %.0f" % (p, sum(v for z, v in A_anc.items() if prov_of[z] == p))
            for p in WHO12_21D))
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
    a21_anchor, _, _, _, drop = anchor_numbers()
    M = load_osrm()
    D = gate_catchments(M, tau)
    A_anc, prov_of = build_A(a21_anchor, drop)
    print("=== land-channel drivers: top (active zone -> border gateway) pairs ===")
    print("%-26s %-52s %7s" % ("neighbour", "top pairs (zone->gate, share)", "T_min"))
    for j in NEIGHBOURS:
        if not GATES[j]:
            print("%-26s %-52s %7s" % (j, "no land border (Uganda transit)", "-"))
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
        print("%-26s %-52s %7.0f" % (j, top, min(c[3] for c in contrib)))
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


if __name__ == "__main__":
    main()
