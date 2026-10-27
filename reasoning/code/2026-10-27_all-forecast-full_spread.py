#!/usr/bin/env python3
"""
2026-10-27 combined forecast -- deliverable 3.3: cross-border spillover from DRC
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

Writes reasoning/code/2026-10-27_all-forecast-full_spread.json
"""
import json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT  = f"{ROOT}/reasoning/code/2026-10-27_all-forecast-full_fit.json"
OUT  = f"{ROOT}/reasoning/code/2026-10-27_all-forecast-full_spread.json"
RNG  = np.random.default_rng(27)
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
# the 2026-10-24 anchor -- 125 days = 17.857 weeks -- although DRC incidence ran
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
#   The two half-events are CUT 0.75 -> 0.60 this round: Uganda closed out all
#   60 contacts it traced around the Kenyan transit case on 25 Oct 2026 with
#   no secondary infection and no case in the border district of Kasese
#   (Daily Monitor and Al Jazeera/AFP-Reuters, 25 Oct 2026), and all eight
#   Kenyan secondary cases arose inside quarantine, so neither near-miss
#   produced a confirmed case in a land-border neighbour.
PRIOR_A0, PRIOR_B0 = 1.2, 9.0        # Gamma prior on the weekly ANY hazard
OBS_EVENTS, OBS_WEEKS = 0.60, 17.857
# Uplift for what changed after that base period.  UP: Mahagi health zone
# (Ituri, on the Ugandan border at Goli) reported its first case since 27 July
# on 21 Oct 2026; WHO's 19 Oct trend analysis reports renewed intensification
# (+10.4% confirmed cases over 29 Sep-19 Oct vs the preceding 21 days) with the
# largest health-zone increases at Mandima +148%, Mambasa +275%, Mabalako +114%,
# Oicha +65% and Beni +23%, i.e. concentrated on the Uganda-facing axis;
# Nord-Ubangi (CAR border) now has three cases, no treatment or isolation
# facility at all, its second confirmed case escaped isolation on 24 Oct and the
# family of a suspected case at Yakoma, on the Ubangi facing CAR, refuses
# isolation; Bas-Uele's point-of-entry network remains non-functional.
# DOWN: all eight secondary Kenyan cases arose among contacts already in
# quarantine, i.e. the one proven exportation chain was contained; neighbour
# readiness operations are funded and running; the North Kivu movement package
# has been in force since 19 Oct.
KAPPA_UPLIFT = 1.18

# --- province weekly shares of national confirmed cases --------------------
# Centre of a Dirichlet.  Sources: WHO's 19 Oct trend analysis (Ituri's relative
# contribution declining but rebounding slightly, North Kivu elevated but
# fluctuating, Haut-Uele stable, Tshopo renewed upward activity); INSP's daily
# psychosocial tables for 23-24 Oct 2026 (Ituri 27 then 28 new confirmed cases,
# North Kivu 28 then 28); MSF's "nearly 40 per cent" for North Kivu
# (Al Jazeera, 11 Oct 2026); and the SitRep-derived decomposition carried in
# reasoning/2026-10-13_all-forecast-full.md section 3.2.  Approximate.
PROV_SHARE = {"Ituri": 0.470, "North Kivu": 0.430, "Haut-Uele": 0.055,
              "Tshopo": 0.028, "Bas-Uele": 0.010, "Nord Ubangi": 0.006,
              "Sud Ubangi": 0.001, "other": 0.000}
DIRICHLET_CONC = 120.0

# --- border-proximity shares: fraction of a province's weekly confirmed cases
#     arising in health zones adjoining the named neighbour's border, from the
#     active-health-zone list in data/spread-summaries/spread_summary.json.
BORDER_SHARE = {
    # Ituri raised 0.30 -> 0.32 because Mahagi (opposite Goli, 593 passengers/day)
    # re-entered the active list on 21 Oct, joining Aru, Ariwara, Tchomia, Boga.
    "Uganda":                   {"Ituri": 0.32, "North Kivu": 0.55},
    "South Sudan":              {"Ituri": 0.10, "Haut-Uele": 0.35},
    "Rwanda":                   {"North Kivu": 0.08},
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
# Bas-Uele: 3-5 of its 20 points of control not reporting on 21-24 Oct, PNHF
# non-operational, 88-91% of travellers sensitised (the lowest nationally).
# Nord-Ubangi: 210 unclassifiable alerts on 20 Oct, no ETC or isolation
# facility, samples shipped out of province (raised 2.50 -> 2.60).
# Tshopo: ten private river ports of Makiso-Kisangani unscreened every Sunday,
# and responders withdrawn from Bafwasende after the 24 Oct machete attack.
ASCERT_ADJ = {"Ituri": 1.00, "North Kivu": 1.10, "Haut-Uele": 1.30, "Tshopo": 1.45,
              "Bas-Uele": 2.20, "Nord Ubangi": 2.60, "Sud Ubangi": 2.00, "other": 1.00}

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
# Uganda cut 0.85 -> 0.82: it detected and reported all 20 of its own 2026 cases
# under a 7-1-7 target, but it did not confirm either of the two October
# travellers who left its territory infectious.
DETECTION = {"Uganda": 0.82, "Rwanda": 0.80, "Burundi": 0.55, "Tanzania": 0.55,
             "Zambia": 0.55, "Republic of the Congo": 0.50,
             "Central African Republic": 0.50, "Angola": 0.45, "South Sudan": 0.35}

# --- probability a confirmed importation is followed by >=1 locally acquired
#     CONFIRMED case ---------------------------------------------------------
# Uganda's own experience: 5 of 20 cases locally acquired.  Kenya's October
# cluster is the live calibration in both directions: eight secondary cases
# (four hospital staff, four relatives) from a single importation, but all were
# already in quarantine when symptoms appeared, so the chain stayed traceable.
P_ONWARD = {"Uganda": 0.34, "South Sudan": 0.40, "Central African Republic": 0.38,
            "Republic of the Congo": 0.32, "Rwanda": 0.26, "Burundi": 0.27,
            "Tanzania": 0.22, "Zambia": 0.20, "Angola": 0.20}
# probability the onward case is itself confirmed within L weeks of the import
ONWARD_CONFIRM_BY_LAG = [0.03, 0.20, 0.50, 0.72]

# --- dependence between neighbours ----------------------------------------
SHARED_FACTOR_LOG_SD = 0.45

# --- gravity exponents -----------------------------------------------------
# Importation flows scale SUB-linearly with the mass terms.  Without this,
# multiplying four factors that all favour Uganda puts ~93% of the hazard on one
# neighbour, contradicting WHO's 16 Aug 2026 assessment that CAR is at
# "particularly high risk of importation, together with Uganda and South Sudan".
ALPHA_PRESSURE = 0.65
BETA_MOVEMENT  = 0.75


def main():
    fit = json.load(open(FIT))
    weekly_cases = fit["weekly_cases"][-1][1]        # 509 confirmed, week to 2026-10-24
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

    raw = (pressure ** ALPHA_PRESSURE
           * (np.array([MOVEMENT[n] for n in NEIGHBOURS])[None, :] ** BETA_MOVEMENT)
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
