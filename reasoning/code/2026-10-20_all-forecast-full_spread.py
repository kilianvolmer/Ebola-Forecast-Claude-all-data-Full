#!/usr/bin/env python3
"""
2026-10-20 combined forecast -- deliverable 3.3: cross-border spillover from DRC
to its nine land-border neighbours.

Hazard model.  For neighbour i the weekly hazard of a first officially confirmed
BDBV case is
      lambda_i = kappa * ( pressure_i * movement_i * detection_i ) / sum_j(...)
where
  pressure_i  = weekly DRC confirmed cases in health zones adjacent to i's border
                (national weekly count x province share x border-proximity share),
  movement_i  = relative cross-border movement intensity,
  detection_i = probability an importation becomes an officially CONFIRMED,
                REPORTED case in i,
  kappa       = total weekly ANY-neighbour hazard, calibrated on the observed
                base rate of neighbour importations since Uganda's last case.

Local transmission is the importation hazard convolved with an onward-spread
probability and a confirmation lag.

ANY_NEIGHBOUR uses a shared lognormal factor (one common driver -- DRC incidence,
regional mobility, screening posture) so the neighbours are positively dependent.

Writes reasoning/code/2026-10-20_all-forecast-full_spread.json
"""
import json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT  = f"{ROOT}/reasoning/code/2026-10-20_all-forecast-full_fit.json"
OUT  = f"{ROOT}/reasoning/code/2026-10-20_all-forecast-full_spread.json"
RNG  = np.random.default_rng(7)
NZ   = 400_000

NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]

# ===========================================================================
# NAMED JUDGMENT CALLS
# ===========================================================================
# --- kappa: total weekly ANY-neighbour importation hazard -------------------
# Base rate.  Uganda's last confirmed case in this outbreak was 2026-06-21
# (data/processed/uganda/*, spread_summary.json); NO land-border neighbour has
# reported a confirmed BDBV case between then and the 2026-10-18 anchor
# (17.0 weeks), although DRC incidence ran 380-650 confirmed cases/week
# throughout.  The 2-3 October road transit of the Kenya-confirmed case through
# Kampala and Entebbe is counted as half an event (it was a live importation
# into Uganda that Uganda did not confirm).
# Prior Gamma(a0, b0) encodes the May-June Uganda experience (15 imported cases
# in ~5.5 weeks) and the WHO stochastic SEIRD 12-week probabilities
# (Lancet Infect Dis, 25 Jun 2026: Uganda 94.2%, South Sudan 69.3%), both of
# which proved far too high for the realised 17 weeks.
PRIOR_A0, PRIOR_B0 = 1.2, 9.0
OBS_EVENTS, OBS_WEEKS = 0.5, 17.0
# Uplift for what changed after that base period: the outbreak reached its
# 8th province (Nord Ubangi, Wapinda health zone, first case 2026-10-16) on the
# CAR border, Bas-Uele re-ignited (Dakwa 2026-10-08, Ganga 2026-10-09),
# North Kivu became the growth pole at ~40-44% of notifications on the Uganda
# border, and the outbreak produced its first onward international exportation
# on 2026-10-03.  Offsetting: 95-97% point-of-entry reporting completeness in
# Ituri and North Kivu, Rwandan and Ugandan border measures, and the North Kivu
# movement package in force from 2026-10-19.
KAPPA_UPLIFT = 1.15

# --- province weekly shares of national confirmed cases --------------------
# Dirichlet centre.  Source: the SitRep-derived provincial decomposition carried
# in reasoning/2026-10-13_all-forecast-full.md section 3.2 (Ituri 48.8%,
# North Kivu 43.1%, Haut-Uele ~5%, Tshopo ~2.3%, Bas-Uele ~0.7% of the 7 days to
# 2026-10-10), nudged for the mid-October additions (Nord Ubangi 2026-10-16;
# Bas-Uele Dakwa/Ganga) and cross-checked against MSF's 5 October statement that
# North Kivu is "nearly 40 per cent" of newly confirmed cases
# (Al Jazeera, 11 Oct 2026).
PROV_SHARE = {"Ituri": 0.470, "North Kivu": 0.440, "Haut-Uele": 0.050,
              "Tshopo": 0.022, "Bas-Uele": 0.013, "Nord Ubangi": 0.004,
              "Sud Ubangi": 0.001, "other": 0.000}
DIRICHLET_CONC = 120.0        # concentration: the split is approximate

# --- border-proximity shares: the fraction of a province's weekly confirmed
#     cases arising in health zones adjoining the named neighbour's border.
#     Built from the active-health-zone list of data/spread-summaries/spread_summary.json.
BORDER_SHARE = {
    "Uganda":                   {"Ituri": 0.30, "North Kivu": 0.55},   # Mahagi/Aru/Ariwara/Tchomia/Boga; Beni/Mutwanga-Kasindi/Kamango/Oicha/Butembo/Katwa/Mabalako
    "South Sudan":              {"Ituri": 0.10, "Haut-Uele": 0.35},    # Aru-Aba axis; Dungu/Faradje axis
    "Rwanda":                   {"North Kivu": 0.08},                  # Kayna/Kanyabayonga, southern Lubero; Goma/Rutshuru not yet affected
    "Central African Republic": {"Bas-Uele": 0.60, "Nord Ubangi": 0.80,
                                 "Haut-Uele": 0.08, "Sud Ubangi": 0.40, "Tshopo": 0.05},
    "Republic of the Congo":    {"Nord Ubangi": 0.15, "Sud Ubangi": 0.40, "Tshopo": 0.15},
    "Burundi":                  {},    # South Kivu silent since 2026-05-29
    "Tanzania":                 {},
    "Zambia":                   {},
    "Angola":                   {},
}
# A floor so that a neighbour with no adjacent affected province still carries a
# non-zero hazard: long-range movement inside DRC is demonstrated (the Sud Ubangi
# case travelled from South Kivu through Ituri and Tshopo by river; the Kenya
# case crossed Bas-Uele, Tshopo, North Kivu and Uganda before confirmation).
PRESSURE_FLOOR_FRAC = 0.008      # of the national weekly count

# --- relative under-ascertainment of the border provinces -------------------
# Used ONLY to apportion spillover hazard.  A province whose surveillance network
# is largely non-functional contributes more true border pressure per REPORTED
# case.  Bas-Uele: 19-20 of 41 notification sites functional, 0 of 11 points of
# entry reinforced, national border-hygiene programme non-operational, provincial
# health division out of diesel, PK12 Isiro providers on strike (INSP, 5-18 Oct
# 2026).  Nord Ubangi: affected for the first time on 2026-10-16.  Tshopo: ten
# private river ports of Makiso-Kisangani unscreened every Sunday.
ASCERT_ADJ = {"Ituri": 1.00, "North Kivu": 1.10, "Haut-Uele": 1.30, "Tshopo": 1.40,
              "Bas-Uele": 2.20, "Nord Ubangi": 2.50, "Sud Ubangi": 2.00, "other": 1.00}

# --- probability an infected traveller leaves DRC undetected on the DRC side -
# Ituri and North Kivu points of entry report at 95-97% completeness, yet the
# Kenya-confirmed case crossed Bas-Uele, Tshopo, North Kivu and the Ugandan
# border undetected in early October.  The CAR-facing network in Bas-Uele is
# the weakest in the country.
EXIT_LEAK = {"Uganda": 0.55, "Rwanda": 0.55, "South Sudan": 0.75,
             "Central African Republic": 0.95, "Republic of the Congo": 0.85,
             "Burundi": 0.70, "Tanzania": 0.70, "Zambia": 0.70, "Angola": 0.70}

# --- relative movement intensity (Uganda = 1) ------------------------------
# Uganda is the only one with in-repo volume data: 7 points of entry carrying
# 4,357 passengers/day, every one of them opposite an actively transmitting
# health zone (data/raw/bdbv2026_mobility_data/.../cross_border__poe_passengers__static.csv).
# The rest are judgments from corridor geography and reported trade/transport;
# flagged in the write-up as a driver that could not be measured.
MOVEMENT = {"Uganda": 1.00, "Rwanda": 0.45, "Burundi": 0.25, "South Sudan": 0.22,
            "Republic of the Congo": 0.16, "Central African Republic": 0.14,
            "Tanzania": 0.10, "Zambia": 0.08, "Angola": 0.08}

# --- probability an importation is officially confirmed and reported -------
DETECTION = {"Uganda": 0.85, "Rwanda": 0.80, "Burundi": 0.55, "Tanzania": 0.55,
             "Zambia": 0.55, "Republic of the Congo": 0.50,
             "Central African Republic": 0.50, "Angola": 0.45, "South Sudan": 0.35}

# --- probability that a confirmed importation is followed by at least one
#     locally acquired confirmed case -------------------------------------
# Uganda's own experience in this outbreak: 5 of 20 cases locally acquired, but
# with much higher readiness now.  Kenya's October cluster shows the opposite
# tail: family members of the index case were infected in-country, although all
# were already in quarantine when symptoms appeared.
P_ONWARD = {"Uganda": 0.33, "South Sudan": 0.40, "Central African Republic": 0.38,
            "Republic of the Congo": 0.32, "Rwanda": 0.24, "Burundi": 0.27,
            "Tanzania": 0.22, "Zambia": 0.20, "Angola": 0.20}
# probability the onward case is itself confirmed within L weeks of the import
ONWARD_CONFIRM_BY_LAG = [0.03, 0.20, 0.50, 0.72]

# --- dependence between neighbours ----------------------------------------
SHARED_FACTOR_LOG_SD = 0.45

# --- gravity exponents -----------------------------------------------------
# Importation flows scale SUB-linearly with the mass terms (standard gravity
# form).  Without this, multiplying three factors that all favour Uganda makes
# the allocation near winner-take-all (93% of the hazard on one neighbour),
# which contradicts WHO's 16 August 2026 assessment that the Central African
# Republic is at "particularly high risk of importation, together with Uganda
# and South Sudan", and the continental risk ranking (medRxiv, 27 Jul 2026)
# that places South Sudan, Rwanda, Tanzania, Zambia, Burundi, Angola and CAR all
# in the high-risk destination set.
ALPHA_PRESSURE = 0.65
BETA_MOVEMENT  = 0.75


def main():
    fit = json.load(open(FIT))
    weekly_cases = fit["weekly_cases"][-1][1]          # 486 confirmed cases, week to 2026-10-18
    kappa = KAPPA_UPLIFT * (PRIOR_A0 + OBS_EVENTS) / (PRIOR_B0 + OBS_WEEKS)

    provs = [p for p in PROV_SHARE]
    alpha = np.array([PROV_SHARE[p] for p in provs]) * DIRICHLET_CONC
    shares = RNG.dirichlet(alpha, size=NZ)             # (NZ, nprov)
    pidx = {p: i for i, p in enumerate(provs)}

    pressure = np.zeros((NZ, len(NEIGHBOURS)))
    for j, nb in enumerate(NEIGHBOURS):
        acc = np.zeros(NZ)
        for p, f in BORDER_SHARE[nb].items():
            acc += shares[:, pidx[p]] * f * ASCERT_ADJ[p]
        pressure[:, j] = weekly_cases * np.maximum(acc, PRESSURE_FLOOR_FRAC)

    raw = (pressure ** ALPHA_PRESSURE) \
          * (np.array([MOVEMENT[n] for n in NEIGHBOURS])[None, :] ** BETA_MOVEMENT) \
          * np.array([DETECTION[n] for n in NEIGHBOURS])[None, :] \
          * np.array([EXIT_LEAK[n] for n in NEIGHBOURS])[None, :]
    lam = kappa * raw / raw.sum(axis=1, keepdims=True)         # weekly hazard per neighbour

    zeta = np.exp(RNG.normal(0.0, SHARED_FACTOR_LOG_SD, NZ) - 0.5 * SHARED_FACTOR_LOG_SD ** 2)
    lam_z = lam * zeta[:, None]

    nK = 4
    p_imp = np.zeros((NZ, len(NEIGHBOURS), nK))
    p_loc = np.zeros((NZ, len(NEIGHBOURS), nK))
    onward = np.array([P_ONWARD[n] for n in NEIGHBOURS])[None, :]
    for k in range(nK):
        p_imp[:, :, k] = 1.0 - np.exp(-lam_z * (k + 1))
        # local: first importation in week j, onward case confirmed within k-j weeks
        acc = np.zeros((NZ, len(NEIGHBOURS)))
        for j in range(k + 1):
            first_in_j = np.exp(-lam_z * j) * (1.0 - np.exp(-lam_z))
            acc += first_in_j * onward * ONWARD_CONFIRM_BY_LAG[k - j]
        p_loc[:, :, k] = np.minimum(acc, p_imp[:, :, k])

    out = {"kappa_weekly_any": kappa,
           "weekly_cases_anchor": weekly_cases,
           "neighbours": NEIGHBOURS,
           "lambda_weekly_mean": lam.mean(axis=0).tolist(),
           "probs": {}, "any": {}}
    for j, nb in enumerate(NEIGHBOURS):
        out["probs"][nb] = {
            "imported_case":      [round(float(p_imp[:, j, k].mean()), 3) for k in range(nK)],
            "local_transmission": [round(float(p_loc[:, j, k].mean()), 3) for k in range(nK)],
        }
    for ev, P in (("imported_case", p_imp), ("local_transmission", p_loc)):
        anyp = [round(float((1.0 - np.prod(1.0 - P[:, :, k], axis=1)).mean()), 3) for k in range(nK)]
        out["any"][ev] = anyp
        out[f"bound_max_{ev}"] = [round(max(out["probs"][n][ev][k] for n in NEIGHBOURS), 3) for k in range(nK)]
        out[f"bound_sum_{ev}"] = [round(min(1.0, sum(out["probs"][n][ev][k] for n in NEIGHBOURS)), 3) for k in range(nK)]

    json.dump(out, open(OUT, "w"), indent=1)
    print("weekly confirmed cases at anchor:", weekly_cases)
    print("kappa (total weekly ANY hazard) = %.4f  -> 4-week ANY ~ %.3f"
          % (kappa, 1 - math.exp(-4 * kappa)))
    print("\n%-28s %-10s %s" % ("neighbour", "lam/wk", "imported +1..+4   |   local +1..+4"))
    for j, nb in enumerate(NEIGHBOURS):
        print("%-28s %-10.4f %s | %s" % (nb, out["lambda_weekly_mean"][j],
                                         out["probs"][nb]["imported_case"],
                                         out["probs"][nb]["local_transmission"]))
    print("\nANY_NEIGHBOUR imported", out["any"]["imported_case"])
    print("  bounds  max", out["bound_max_imported_case"], " sum", out["bound_sum_imported_case"])
    print("ANY_NEIGHBOUR local   ", out["any"]["local_transmission"])
    print("  bounds  max", out["bound_max_local_transmission"], " sum", out["bound_sum_local_transmission"])


if __name__ == "__main__":
    main()
