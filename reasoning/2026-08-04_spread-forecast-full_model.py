#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border spillover forecast, BDBV 2026 (DRC -> land neighbours).

forecast_date : 2026-08-04  (run context)
anchor_date   : 2026-08-02  (INSP SitRep N deg 080, reporting day 2 Aug 2026;
                             data/processed/DRC_numerical_data_daily.csv last row)

SOURCE COUNTRY SET
------------------
DRC only.  Uganda's Ministry of Health declared its outbreak OVER on 28 July 2026
(Africa CDC executive situation briefs No. 71 / 74 / 75 / 76, recorded in
data/spread-summaries/spread_summary.json, Uganda country record, status "ended";
last confirmed case 21 June 2026; 0 contacts under follow-up and 0 admissions in
data/processed/uganda/numerical_data_uganda_numerical_values.csv as of 2026-07-28).
Uganda therefore moves from *source* to *target*: any further confirmed case there
is a re-introduction.  Kenya has no DRC land border but is retained in the target
set (see reasoning file) as a second-order neighbour via the Uganda transit
corridor and as a WHO Priority-2 country.

MODEL  --  force-of-importation survival model with an effective-distance kernel
------------------------------------------------------------------------------
For neighbour j the weekly hazard of a FIRST laboratory-confirmed importation is

    lambda_j = kappa * alpha_j * [ (1-phi) * L_j/L_UGA_cal
                                   + phi * (A_tot/A_tot_ref) * H_j/H_UGA ]

Both channels are normalised to their Uganda value at the calibration point, so
phi is genuinely "the share of Uganda's hazard carried by the hub channel".

  L_j  land channel (effective distance, with gateway-throughput catchment
       normalisation -- a border post has a FIXED daily throughput that is shared
       among the origin zones that can reach it, so a high-volume post deep in a
       dense road network such as Goma-Gisenyi offers only a small share of its
       traffic to a distant origin zone):
           L_j = sum_z A_z * sum_{g in gates_j} s_g * exp(-T(z,g)/tau) / D_g
           D_g = sum over ALL 519 DRC health zones z' of exp(-T(z',g)/tau)
       A_z = confirmed cases in zone z in the 21 days to the anchor
             (WHO weekly external situation report 11, data as of 26 Jul 2026,
              health-zone table, as recorded in spread_summary.json; updated from
              INSP SitRep N deg 077-080 for zones affected after 26 Jul)
       T(z,g) = OSRM road travel time, minutes, DRC health zone z -> border
             gateway health zone g
             (data/raw/bdbv2026_mobility_data/data/osrm/processed/
              osrm__travel_time__static.matrix.csv, retrieved 2026-03-17)
       s_g = gateway crossing volume.  For UGANDA these are OBSERVED mean daily
             passengers from data/raw/bdbv2026_mobility_data/data/
             cross-border-movements/processed/cross_border__poe_passengers__static.csv
             (Imperial MRC GIDA, 18 May 2026).  For every other neighbour s_g is a
             STRUCTURAL PRIOR on the same passengers/day scale (see GATES below).
       tau = effective-distance decay, minutes.

  H_j  hub / long-range channel: relative volume of LONG-RANGE travel out of the
       affected region into country j (regional road trunk + air), a structural
       prior.  This is the channel that produced the 2026 Kampala cluster: cases
       moved ~1000 km from Ituri to Kampala, not across the adjacent border.

  alpha_j = ascertainment multiplier: P(an importation is detected AND laboratory
       confirmed within the horizon), from WHO readiness evidence.  STRUCTURAL PRIOR.

  phi = share of the Uganda hazard carried by the hub channel at calibration.
       STRUCTURAL PRIOR (0.50), sensitivity-tested.

CALIBRATION of kappa (the single absolute scale)
------------------------------------------------
Uganda detected NO importation in the 6 weeks 22 Jun - 2 Aug 2026 (last confirmed
case 21 Jun 2026) while DRC confirmed incidence roughly doubled.  With 0 events in
6 weeks the Jeffreys (Gamma(0.5, 6)) posterior mean weekly hazard is 0.5/6 =
0.0833/wk, and that is the WINDOW-AVERAGE hazard.  kappa is therefore solved so
that lambda_UGANDA, evaluated on a reconstructed WINDOW-AVERAGE profile, equals
0.0833/wk.  The reconstruction uses the zone set affected by the window midpoint
(12 Jul 2026, first_case_date <= 12 Jul in spread_summary.json) with the anchor
relative shares, rescaled to the window-average 21-day national incidence
(3802 - 1048) / 6 weeks * 3 weeks = 1377 confirmed cases
(DRC_numerical_data_daily.csv, 21 Jun and 2 Aug rows).  The forward hazards are
then evaluated on the ANCHOR zone profile, so the July escalation of the West Nile
/ Lake Albert border belt (Mahagi, Ariwara, Adja, Aungba, Logo, Tchomia) raises
the forward hazard endogenously instead of by hand.

CROSS-CHECK: Chamla et al., "Size of the 2026 Ebola outbreak and risk of
cross-border spillover from Bundibugyo virus in Ituri Province, DR Congo",
Lancet Infect Dis, 25 Jun 2026, doi:10.1016/S1473-3099(26)00320-8 (in-repo
data/web_research/flexible_summary.json entry #5) gives 12-week importation
probabilities Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%
-> constant weekly hazards -ln(1-p)/12 of 0.2373, 0.0984, 0.00749, 0.00168.
The script prints the model/Lancet comparison.  The published Uganda figure is
NOT adopted directly because it is incompatible with the observed 6-week zero
(P(0 events | 0.2373/wk, 6 wk) = 0.24); the model's Uganda hazard is the
in-repo-evidence-calibrated value and is reported alongside the Lancet value.

LOCAL TRANSMISSION
------------------
An importation in week i yields a DETECTED onward generation by week k with
probability q_j * f(k-i):
    P_local_j(k) = 1 - prod_{i<=k} ( 1 - h_j(i) * q_j * f(k-i) )
q_j = P(>=1 secondary case | introduction).  Bounded by a negative-binomial
branching process, CDC EID 21(8) Aug 2015, "Estimates of Outbreak Risk from New
Introductions of Ebola with Immediate and Delayed Transmission Control"
(https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article): delayed control uses
R0 = 2.9 for the imported index case and Rc = 0.3 afterwards, immediate control
R = 0.3, dispersion k in {0.1, 1, 10}.  For an NB offspring distribution
P(>=1 secondary) = 1 - (1 + R/k)^(-k): 0.21 at R=0.3,k=0.5 (immediate isolation)
up to 0.62-0.74 at R=2.9 (delayed recognition).  q_j is placed in that interval by
readiness.  Realised in-repo precedent: Uganda's 15 imported cases produced 5
locally acquired cases (>=1 onward generation), while the imported cases in France
(24 Jun 2026) and Germany (Frankfurt medevac, 12 Jul 2026) produced none.
f(d) = P(the onward generation is confirmed within d further weeks), from BDBV mean
incubation 6.3 days (Bongiovanni et al., Int J Infect Dis, 28 Jun 2026,
doi:10.1016/j.ijid.2026.108939, in-repo flexible_summary #22) plus the 10-16 day
average inter-case interval reported by US CDC (MMWR 75(22), 11 Jun 2026,
https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e2.htm, in-repo flexible_summary #49)
-> f = [0.05, 0.35, 0.72, 0.90].

METHOD REFERENCES (web, method only -- no current-outbreak figures taken online)
    - Iannelli, Koher, Brockmann et al., "Inferring country-specific import risk of
      diseases from the world air transportation network", PLOS Comput Biol
      20(1):e1011775, doi:10.1371/journal.pcbi.1011775 -- effective-distance
      import-risk framework, d_eff = d0 - ln(P), hazard declining in d_eff.
    - Otsuki & Nishiura / Kinoshita et al. hazard-based importation framing:
      importation modelled as a Poisson hazard proportional to infectious
      prevalence at origin times a mobility kernel.
    - CDC EID 21(8) 2015 branching-process outbreak-risk estimates (above).

ANY_NEIGHBOUR = 1 - prod_j (1 - p_j) under an explicit approximate-independence
assumption; a regional surge (or one onward-travelling index case) correlates the
risks, so independence slightly overstates the union.  Bounded by
max_j p_j <= ANY <= sum_j p_j.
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
OUT_CSV = os.path.join(REPO, "forecasts/spread/2026-08-04_full.csv")

FORECAST_DATE = datetime.date(2026, 8, 4)
ANCHOR_DATE = datetime.date(2026, 8, 2)
SOURCE_COUNTRIES = "DRC"
# Weekly reporting week-endings are Sundays: WHO weekly external situation report 11
# has "data as of 26 July 2026" and report 10 "as of 19 July 2026" - both Sundays
# (data/context-summaries + data/spread-summaries). Next four Sundays on/after
# forecast_date 2026-08-04 (a Tuesday):
HORIZON_DATES = [datetime.date(2026, 8, 9), datetime.date(2026, 8, 16),
                 datetime.date(2026, 8, 23), datetime.date(2026, 8, 30)]

TAU = 450.0        # effective-distance decay, minutes of road travel time
PHI = 0.50         # share of the Uganda hazard from the hub channel at calibration
F = [0.05, 0.35, 0.72, 0.90]

# ----------------------------------------------------------------------------
# 1. A_z : confirmed cases per DRC health zone in the 21 days to the anchor.
#    Primary source: WHO weekly external situation report 11 (data as of
#    2026-07-26) health-zone table, as transcribed in
#    data/spread-summaries/spread_summary.json ("... in the previous 21 days").
#    Zones with no WHO 21-day row, or first affected after 26 Jul 2026, are taken
#    from INSP SitRep N deg 073-080 as transcribed in the same file.
#    Keys are OSRM matrix labels.
# ----------------------------------------------------------------------------
A_ANCHOR = {
    # --- Ituri (WHO SitRep 11 21-day counts) ---
    "Bunia": 301, "Rwampara": 211, "Mongbwalu": 208, "Nizi": 273, "Lita": 77,
    "Nia Nia": 57, "Mangala": 43, "Bambu": 29, "Tchomia": 22, "Nyankunde": 18,
    "Fataki": 15, "Mambasa": 13, "Damas": 11, "Mandima": 11, "Adja": 11,
    "Mahagi": 10, "Drodro": 7, "Ariwara": 7, "Komanda": 6, "Kilo": 5,
    "Lolwa": 5, "Logo": 4, "Rimba": 3, "Aru": 2, "Boga": 0, "Kambala": 0,
    "Gety": 0,
    # Aungba: WHO gave 5 cumulative at 26 Jul with an internally inconsistent
    # 21-day flag; INSP N deg 073/077/080 record 1 case 26 Jul, 3 on 30 Jul and
    # 1 on 2 Aug -> 5 cases in the 21 days to the anchor.
    "Aungba": 5,
    # --- North Kivu ---
    "Katwa": 84, "Butembo": 32, "Musienene": 23, "Beni": 16, "Kyondo": 9,
    "Oicha": 1, "Masereka": 1, "Kalunguta": 1,
    "Lubero": 1,        # first confirmed case 2 Aug 2026 (INSP N deg 080)
    "Vuhovi": 1,        # new episode, first case 2 Aug 2026 (INSP N deg 080)
    "Goma": 0, "Mabalako": 0,
    # --- Haut-Uele ---
    "Isiro": 12, "Wamba": 11, "Pawa": 10, "Boma Mangbetu": 7, "Rungu": 1,
    # --- Tshopo ---
    "Makiso Kisangani": 3, "Lubunga (Tshopo)": 1, "Mangobo": 1,
    "Wanierukula": 1,   # confirmed 29 Jul 2026 (INSP N deg 077)
    # --- South Kivu ---
    "Miti Murhesa": 0,
}

# Zones already affected on/before 2026-07-12 (first_case_date <= 12 Jul 2026 in
# data/spread-summaries/spread_summary.json).  Used only to rebuild the
# calibration-window profile.
AFFECTED_BY_20260712 = {
    "Bunia", "Rwampara", "Mongbwalu", "Nizi", "Lita", "Nia Nia", "Mangala",
    "Bambu", "Tchomia", "Nyankunde", "Fataki", "Mambasa", "Damas", "Mandima",
    "Drodro", "Komanda", "Kilo", "Lolwa", "Logo", "Rimba", "Aru", "Boga",
    "Kambala", "Gety", "Aungba", "Ariwara",
    "Katwa", "Butembo", "Musienene", "Beni", "Kyondo", "Oicha", "Masereka",
    "Kalunguta", "Goma", "Mabalako", "Vuhovi",
    "Wamba",
    "Makiso Kisangani", "Lubunga (Tshopo)", "Mangobo",
    "Miti Murhesa",
}
# Window-average 21-day national confirmed incidence over the 6-week zero window
# 22 Jun - 2 Aug 2026 (DRC_numerical_data_daily.csv): (3802 - 1048)/6 * 3 = 1377.
A21_CAL = 1377.0
LAMBDA_UGA_CAL = 0.5 / 6.0    # Jeffreys mean, 0 events in the 6 weeks to anchor

# ----------------------------------------------------------------------------
# 2. Border gateways.  s_g in mean daily passengers.
#    Uganda: OBSERVED (cross_border__poe_passengers__static.csv).
#    All others: STRUCTURAL PRIOR on the same scale (documented in the reasoning
#    file); relative magnitudes reflect whether the crossing is a high-volume
#    paved/ferry trunk crossing or a minor bush/lake crossing.
# ----------------------------------------------------------------------------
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
    # Kenya has NO DRC land border.  Its land coupling is second-order, through
    # Uganda: the Goli-Mahagi-Bunia road links Ituri to Uganda and on to Kenya
    # (SSHAP Ituri context briefing, in-repo flexible_summary #9).  Modelled as
    # the Uganda land coupling attenuated by KENYA_TRANSIT.
    "Kenya": {},
}
KENYA_TRANSIT = 0.06

# H_j: relative volume of LONG-RANGE travel out of the affected region (Ituri /
# North Kivu / Haut-Uele, plus Kinshasa as DRC's own onward hub) into country j.
# STRUCTURAL PRIOR.  Uganda = 1.0 because Kampala is the regional market and
# medical-referral destination for Ituri and North Kivu (SSHAP Ituri briefing,
# flexible_summary #9: strong economic ties between Bunia and Uganda, the
# Goli-Mahagi-Bunia road links Ituri to Uganda and on to Kenya) and because that
# is the channel that actually produced the 2026 Kampala cluster.  Kenya is second
# (Nairobi is the regional air hub and is named among the higher-probability
# international gateway countries by the airline-mediated importation analysis,
# flexible_summary #16, with Belgium, France, South Africa and the UAE).
HUB = {
    "Uganda": 1.00, "Kenya": 0.25, "Rwanda": 0.18, "Tanzania": 0.10,
    "South Sudan": 0.12, "Burundi": 0.05, "Zambia": 0.06, "Angola": 0.06,
    "Republic of the Congo": 0.10, "Central African Republic": 0.03,
}

# Ascertainment multiplier alpha_j: P(importation detected and laboratory
# confirmed inside the horizon).  STRUCTURAL PRIOR from WHO readiness evidence in
# data/context-summaries/context_summary.json (Priority 1A/1B/2 framework;
# average readiness score 58% among Priority 1+2 countries; readiness gaps
# largest in South Sudan, Burundi and CAR per the continental importation-risk
# preprint, flexible_summary #39).
ALPHA = {
    "Uganda": 1.15,                    # 32 PoEs screening, mobile labs Bwera+Arua
    "Rwanda": 1.10, "Kenya": 1.10,     # isolation units + SOPs assessed 12 Jul
    "Tanzania": 1.00, "Zambia": 1.00,
    "Angola": 0.95,                    # repeat readiness assessment completed
    "Republic of the Congo": 0.90,
    "South Sudan": 0.85,               # 2 ETUs assessed, ToT for 80+ HCWs, Juba
    "Burundi": 0.80,                   # readiness gap; deployment from 19 Jul
    "Central African Republic": 0.70,  # largest readiness gap
}

# q_j = P(>=1 secondary case | introduction), placed between the immediate-control
# (0.21) and delayed-recognition (0.62-0.74) NB branching-process bounds.
Q = {
    "Uganda": 0.25, "Rwanda": 0.22, "Kenya": 0.25, "Tanzania": 0.28,
    "Zambia": 0.28, "Angola": 0.28, "Republic of the Congo": 0.32,
    "South Sudan": 0.45, "Burundi": 0.45, "Central African Republic": 0.50,
}

NEIGHBOURS = ["Uganda", "South Sudan", "Rwanda", "Burundi",
              "Central African Republic", "Republic of the Congo",
              "Tanzania", "Zambia", "Angola", "Kenya"]

# Lancet Infect Dis (25 Jun 2026) 12-week importation probabilities, converted to a
# constant weekly hazard -ln(1-p)/12 and BLENDED with the model hazard in log space.
# W_MODEL is the weight on this script's hazard.
#   Uganda 0.80 : Uganda's own realised record (0 importations in the 6 weeks to the
#                 anchor) is direct evidence and is this model's calibration target;
#                 the Lancet value implies P(0 events in 6 wk) = 0.24, so it is
#                 discounted but not ignored.
#   South Sudan / Rwanda / Burundi 0.50 : neither has a realised importation, so the
#                 two estimates are independent and equally weighted.  This is what
#                 reconciles the model (which over-weights the Goma-Gisenyi crossing
#                 because the OSRM car profile under-states travel time on the
#                 conflict-affected Butembo-Beni-Goma road) with WHO's own corridor
#                 assessment, which names only Uganda and South Sudan as cross-border
#                 destinations (WHO weekly external situation report 11, 26 Jul 2026).
LANCET_P12 = {"Uganda": 0.942, "South Sudan": 0.693, "Rwanda": 0.086,
              "Burundi": 0.020}
W_MODEL = {"Uganda": 0.80, "South Sudan": 0.50, "Rwanda": 0.50, "Burundi": 0.50}


# ----------------------------------------------------------------------------
def load_osrm():
    with open(OSRM) as fh:
        r = csv.reader(fh)
        hdr = next(r)
        cols = hdr[1:]
        M = {}
        for row in r:
            if not row:
                continue
            M[row[0]] = {c: (None if v in ("NA", "") else float(v))
                         for c, v in zip(cols, row[1:])}
    return M


def load_poe():
    out = {}
    with open(POE) as fh:
        for rec in csv.DictReader(fh):
            out[rec["nom"]] = float(rec["mean_daily_passengers"])
    return out


def gate_catchments(M, tau):
    """D_g = sum over all 519 DRC health zones of exp(-T(z,g)/tau).

    A border post has a fixed daily throughput shared among the origin zones that
    can reach it; D_g normalises for how contested each post's traffic is.
    """
    gates = sorted({g for j in NEIGHBOURS for g in GATES[j]})
    D = {}
    for g in gates:
        tot = 0.0
        for z, row in M.items():
            t = row.get(g)
            if t is not None:
                tot += math.exp(-t / tau)
        D[g] = tot
    return D


def land_coupling(A, M, D, tau):
    """L_j for every neighbour, given a zone-activity profile A."""
    L = {}
    for j in NEIGHBOURS:
        tot = 0.0
        for z, a in A.items():
            if a <= 0 or z not in M:
                continue
            row = M[z]
            for g, s in GATES[j].items():
                t = row.get(g)
                if t is None:
                    continue
                tot += a * s * math.exp(-t / tau) / D[g]
        L[j] = tot
    # Kenya: Uganda land coupling attenuated through the Uganda transit corridor
    L["Kenya"] = L["Uganda"] * KENYA_TRANSIT
    return L


def build(tau=TAU, phi=PHI, verbose=True):
    M = load_osrm()
    poe = load_poe()
    # verify the Uganda gateway volumes against the in-repo PoE file
    for g, s in GATES["Uganda"].items():
        if g in poe:
            assert abs(poe[g] - s) < 1e-6, (g, poe[g], s)
    D = gate_catchments(M, tau)

    # --- calibration profile: window-average of 22 Jun - 2 Aug 2026 ----------
    a_cal = {z: v for z, v in A_ANCHOR.items() if z in AFFECTED_BY_20260712}
    a_cal = {z: v * A21_CAL / sum(a_cal.values()) for z, v in a_cal.items()}
    L_cal = land_coupling(a_cal, M, D, tau)
    L_ref = L_cal["Uganda"]

    L_anc = land_coupling(A_ANCHOR, M, D, tau)
    tot_anc = sum(A_ANCHOR.values())

    # Both channels are 1.0 for Uganda at the calibration point, so
    # lambda_UGA(cal) = kappa * alpha_UGA  ->  kappa = LAMBDA_UGA_CAL / alpha_UGA
    kappa = LAMBDA_UGA_CAL / ALPHA["Uganda"]
    scale = tot_anc / A21_CAL
    lam = {}
    for j in NEIGHBOURS:
        lam[j] = kappa * ALPHA[j] * ((1.0 - phi) * L_anc[j] / L_ref
                                     + phi * scale * HUB[j] / HUB["Uganda"])

    # ---- reconcile with the published Lancet Infect Dis hazards (log-space) ----
    blended = dict(lam)
    for j, p in LANCET_P12.items():
        h_lan = -math.log(1.0 - p) / 12.0
        w = W_MODEL[j]
        blended[j] = math.exp(w * math.log(lam[j]) + (1.0 - w) * math.log(h_lan))

    if verbose:
        print("tau=%.0f min  phi=%.2f  kappa=%.6g" % (tau, phi, kappa))
        print("21-day national confirmed incidence: calibration window-avg=%.0f  "
              "anchor(2 Aug)=%.0f  ratio=%.2f" % (A21_CAL, tot_anc, scale))
        print()
        print("%-26s %10s %10s %8s %8s %8s %8s %8s" %
              ("neighbour", "L(cal)", "L(anch)", "L/Lugac", "h_mod",
               "h_lancet", "h_final", "P4"))
        for j in NEIGHBOURS:
            hl = ("%8.4f" % (-math.log(1 - LANCET_P12[j]) / 12.0)
                  if j in LANCET_P12 else "%8s" % "-")
            print("%-26s %10.4g %10.4g %8.4f %8.4f %s %8.4f %8.4f"
                  % (j, L_cal[j], L_anc[j], L_anc[j] / L_ref, lam[j], hl,
                     blended[j], 1 - (1 - blended[j]) ** 4))
        print()
        print("Lancet 12-week P -> 4-week equivalent, vs published forecast:")
        for j, p in sorted(LANCET_P12.items()):
            h = -math.log(1 - p) / 12.0
            print("   %-14s lancet P4=%.3f   model P4=%.3f   published P4=%.3f"
                  % (j, 1 - (1 - h) ** 4, 1 - (1 - lam[j]) ** 4,
                     1 - (1 - blended[j]) ** 4))
        print()
    return blended


def curves(h, q):
    """Cumulative importation and local-transmission probabilities, +1..+4."""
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
    """Top contributing (active zone -> border gateway) pairs per neighbour, and
    the road travel time from the nearest ACTIVE zone to the nearest gateway."""
    M = load_osrm()
    D = gate_catchments(M, tau)
    print("\n=== land-channel drivers: top (zone -> gateway) contributions ===")
    print("%-26s %-34s %7s" % ("neighbour", "top pairs (zone->gate, share)",
                               "T_min"))
    for j in NEIGHBOURS:
        if not GATES[j]:
            print("%-26s %-34s %7s" % (j, "no land border (via Uganda transit)", "-"))
            continue
        contrib = []
        for z, a in A_ANCHOR.items():
            if a <= 0 or z not in M:
                continue
            for g, s in GATES[j].items():
                t = M[z].get(g)
                if t is None:
                    continue
                contrib.append((a * s * math.exp(-t / tau) / D[g], z, g, t))
        tot = sum(c[0] for c in contrib)
        contrib.sort(reverse=True)
        tmin = min(c[3] for c in contrib)
        top = "; ".join("%s->%s %.0f%%" % (z, g, 100 * v / tot)
                        for v, z, g, t in contrib[:3])
        print("%-26s %-34s %7.0f" % (j, top, tmin))
        print("%-26s   (nearest active zone to a gateway: %.0f min road time)"
              % ("", tmin))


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

    # ANY_NEIGHBOUR from the UNROUNDED model values (several neighbours sit below
    # the 0.01 reporting floor, so multiplying floored values would manufacture a
    # spurious aggregate), then clipped into [max, sum] of the published rows.
    for event in ("imported_case", "local_transmission"):
        agg = []
        for k in range(4):
            surv = reduce(lambda a, j: a * (1.0 - raw[event][j][k]),
                          NEIGHBOURS, 1.0)
            a = round(1.0 - surv, 2)
            ps = [pub[event][j][k] for j in NEIGHBOURS]
            a = min(max(a, max(ps)), round(sum(ps), 2))
            agg.append(a)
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
            "forecast_date", "anchor_date", "days_from_anchor",
            "source_countries", "neighbour_country", "event", "horizon",
            "horizon_date", "probability"])
        w.writeheader()
        w.writerows(rows)

    # ----------------------------------------------------------- self-check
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

    print("%-26s %-18s %5s %5s %5s %5s" % ("neighbour", "event", "+1", "+2",
                                           "+3", "+4"))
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

    # ------------------------------------------------------ sensitivity sweep
    print("\nsensitivity of the +4 imported_case probability")
    print("%-26s %s" % ("neighbour", "  ".join(
        "t%d/p%.1f" % (t, p) for t in (300, 450, 600, 900) for p in (0.3, 0.5, 0.7))))
    grid = {}
    for t in (300, 450, 600, 900):
        for p in (0.3, 0.5, 0.7):
            grid[(t, p)] = build(tau=float(t), phi=p, verbose=False)
    for j in NEIGHBOURS:
        cells = []
        for t in (300, 450, 600, 900):
            for p in (0.3, 0.5, 0.7):
                h = grid[(t, p)][j]
                cells.append("%9.3f" % (1.0 - (1.0 - h) ** 4))
        print("%-26s %s" % (j, "".join(cells)))


if __name__ == "__main__":
    main()
