#!/usr/bin/env python3
"""
Cross-border spillover forecast for the 2026 Bundibugyo virus disease (BDBV)
outbreak — forecast_date 2026-09-22, anchor 2026-09-18.

Model structure follows the published WHO spillover model for THIS outbreak:
  Chamla D, Belizaire MRD, Co IF, Jinadu K, Mamadu I, Atagbaza AO, Janabi MY.
  "Size of the 2026 Ebola outbreak and risk of cross-border spillover from
  Bundibugyo virus in Ituri Province, DR Congo, and its implications for
  preparedness: a recalibrated stochastic modelling study."
  Lancet Infect Dis, published 25 June 2026. doi:10.1016/S1473-3099(26)00320-8
  (recorded in data/web_research/flexible_summary.json, topic
   "cross-border spillover probabilities (stochastic SEIRD model)").

  Importation modelled as a Poisson hazard driven by infectious prevalence,
  country-specific cross-border mobility, point-of-entry detection sensitivity
  and a travel-while-infectious proportion; the importation probability is
  P = 1 - exp(-cumulative hazard).

Published 12-week importation probabilities (origin 2026-06-08 calibration):
  Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%.

This script (a) converts those to weekly hazards, (b) updates each with the
outcome actually observed between the model origin (2026-06-08) and the anchor
(2026-09-18) using a Jeffreys-style Gamma-Poisson posterior, (c) applies a
documented, evidence-based front multiplier per country, (d) derives hazards
for the six neighbours the published model did not cover by scaling off the
calibrated set, and (e) converts to cumulative probabilities at the four
weekly horizons, with an explicit detection/reporting lag.

Every input is either an in-repo evidence item (cited in the reasoning file
reasoning/2026-09-22_spread-forecast-full.md) or a clearly labelled
structural prior.
"""

from __future__ import annotations

import csv
import math
from datetime import date

# ----------------------------------------------------------------------------
# 1. Frame
# ----------------------------------------------------------------------------
FORECAST_DATE = date(2026, 9, 22)          # run context
ANCHOR_DATE = date(2026, 9, 18)            # last day of DRC national daily series
SOURCE_COUNTRIES = "DRC"                   # see reasoning: Uganda's outbreak was
                                           # declared over on 2026-07-28, so it is
                                           # a forecast target, not a source.

HORIZONS = [
    ("+1", date(2026, 9, 27)),
    ("+2", date(2026, 10, 4)),
    ("+3", date(2026, 10, 11)),
    ("+4", date(2026, 10, 18)),
]

# Detection/reporting lag from border crossing to a publicly reported
# laboratory confirmation. Anchored on the Sud-Ubangi index case
# (death 2026-09-05, alert 2026-09-07, confirmation reported 2026-09-09/10)
# and on Uganda's index case (admitted 2026-05-11, confirmed ~2026-05-15).
CONFIRM_LAG_DAYS = 4.0

# Mean serial interval for Ebola disease, used so that an onward generation is
# only counted once it could plausibly have occurred.  Structural prior.
SERIAL_INTERVAL_DAYS = 15.0

# ----------------------------------------------------------------------------
# 2. Published prior -> weekly hazard -> observed-outcome posterior
# ----------------------------------------------------------------------------
# 12-week importation probabilities from Chamla et al. (Lancet ID, 2026-06-25)
PUBLISHED_P12 = {
    "Uganda": 0.942,
    "South Sudan": 0.693,
    "Rwanda": 0.086,
    "Burundi": 0.020,
}

# Weeks elapsed between the published model's calibration origin (2026-06-08)
# and the anchor (2026-09-18).
WEEKS_OBSERVED = (ANCHOR_DATE - date(2026, 6, 8)).days / 7.0

# Confirmed importation EVENTS observed in each country over that window
# (in-repo: data/spread-summaries/spread_summary.json).
#  - Uganda: the truck-driver case confirmed 2026-06-21 (1 event); no case since.
#  - South Sudan, Rwanda, Burundi: no confirmed case at any point.
OBSERVED_EVENTS = {
    "Uganda": 1,
    "South Sudan": 0,
    "Rwanda": 0,
    "Burundi": 0,
}


def weekly_hazard_from_p12(p12: float, weeks: float = 12.0) -> float:
    """Constant-hazard inversion of P = 1 - exp(-lambda * weeks)."""
    return -math.log(1.0 - p12) / weeks


def posterior_hazard(lam_prior: float, events: int, weeks: float) -> float:
    """Gamma-Poisson posterior mean with a Jeffreys-style shape offset.

    Prior: Gamma(shape=0.5, rate=1/lam_prior) — mean 0.5*lam_prior, very diffuse.
    Posterior mean after `events` in `weeks`: (0.5 + events) / (1/lam_prior + weeks).
    With 0 events this shrinks the published hazard hard toward the realised
    silence; with 1 event it stays close to the published value.
    """
    return (0.5 + events) / (1.0 / lam_prior + weeks)


prior_hazard = {k: weekly_hazard_from_p12(v) for k, v in PUBLISHED_P12.items()}
post_hazard = {
    k: posterior_hazard(prior_hazard[k], OBSERVED_EVENTS[k], WEEKS_OBSERVED)
    for k in PUBLISHED_P12
}

# ----------------------------------------------------------------------------
# 3. Front multipliers (evidence-based; see reasoning file for each citation)
# ----------------------------------------------------------------------------
# Applied to the posterior hazard to reflect how each border front has changed
# between the published model's Ituri-only calibration and the anchor.
FRONT_MULTIPLIER = {
    # West Nile front quiet (Mahagi 53 d, Ariwara 32 d, Aru 21 d since last
    # confirmed case) + official crossings still restricted (Kasindi still shut
    # per Radio Okapi 2026-09-17) + a 21-day school quarantine added 2026-09-13
    # + the strongest PoE regime in the region (39,935 screenings, 0 alerts,
    # IOM SitRep 18), offset by a hot Kasindi/Mutwanga-Beni front (Mutwanga
    # last case 2026-09-17, 1,047 mean daily passengers at Mpondwe;
    # Beni 2026-09-19).
    "Uganda": 0.90,
    # Dungu (Haut-Uele) reported its first confirmed case on 2026-09-18 and
    # INSP states the zone borders South Sudan, adding "reinforce cross-border
    # surveillance with South Sudan" to its key messages on 18 and 19 September.
    # Haut-Uele had only ~24% of its priority points of entry activated (5 Aug).
    "South Sudan": 1.80,
    # North Kivu is now the fastest-intensifying province (>50% of the day's new
    # confirmations on 2026-09-10) and WHO's 2026-09-13 two-week invasion-risk
    # forecast puts five Rwanda-facing / Goma-cluster zones (Karisimbi,
    # Nyiragongo, Rutshuru, Rwanguba, Kirotshe) in its top 20; one community
    # alert identified in Rusizi District, Rwanda (IOM SitRep 18).
    # Offsetting: no Rwanda-adjacent health zone is currently affected
    # (Goma's single case was 2026-05-25, 116 days before the anchor).
    "Rwanda": 2.20,
    # National scale ~2.9x the calibration-period weekly incidence (539/wk in
    # the 28 d to the anchor vs ~188/wk in the 21 d to 2026-06-08), Priority 1B,
    # refugee movements from eastern DRC (UNHCR), 7 alerts raised and tested at
    # Gatumba/Rumonge/Kobero in the week to 2026-09-13 (all negative); offset by
    # 112 days without a confirmed case in South Kivu, Burundi's proximate front.
    "Burundi": 2.00,
}

# ----------------------------------------------------------------------------
# 4. Final weekly importation hazards
# ----------------------------------------------------------------------------
# NOTE: no separate "global calibration" factor is applied. The Gamma-Poisson
# posterior above already conditions on the realised 14.6-week outcome in each
# country, which includes the 13 weeks with no importation into ANY neighbour.
LAMBDA = {}
for k in PUBLISHED_P12:
    LAMBDA[k] = post_hazard[k] * FRONT_MULTIPLIER[k]

# Rounded to 4 dp for reproducibility of the published numbers.
LAMBDA = {k: round(v, 4) for k, v in LAMBDA.items()}

# Neighbours not covered by the published model: scaled off South Sudan, which
# is the best-characterised "new land front" comparator.
#   CAR 0.55  - WHO names CAR with Uganda and South Sudan as at particularly
#               high risk of importation (2026-08-16) and, on 2026-09-13, flags
#               that Sud-Ubangi borders CAR and the Republic of the Congo;
#               Bas-Uele (Viadana 2026-09-15, Ganga 2026-09-11) borders CAR.
#               Priority 1B. Readiness gap large.
#   RoC 0.40  - Sud-Ubangi / Ubangi river front (single confirmed case
#               2026-09-10; Africa CDC calls for cross-border surveillance
#               along the Ubangi). Upgraded to Priority 1B on 2026-09-13.
#   Kenya 0.19- no land border with DRC; exposure via air hubs and via Uganda,
#               which is itself outbreak-free. Priority 2, readiness assessed.
SCALED_OFF_SOUTH_SUDAN = {
    "Central African Republic": 0.55,
    "Republic of the Congo": 0.40,
    "Kenya": 0.19,
}
for name, frac in SCALED_OFF_SOUTH_SUDAN.items():
    LAMBDA[name] = round(LAMBDA["South Sudan"] * frac, 4)

# Far-field neighbours: WHO Priority 2 (2026-09-13), no confirmed case in any
# DRC province adjacent to them at any point in this outbreak. These are
# STRUCTURAL PRIORS, set below the model-derived Burundi hazard to respect
# WHO's Priority 1B vs Priority 2 ordering, and ordered among themselves by the
# mobility corridors named in the evidence (Lake Tanganyika / Kigoma; the
# Congo-river "Fluvial Corridor" toward Kinshasa and onward to Angola;
# Kasumbalesa trucking to Zambia).
LAMBDA["Tanzania"] = 0.0012
LAMBDA["Angola"] = 0.0010
LAMBDA["Zambia"] = 0.0008

# P(>=1 onward generation | importation).
# Historical anchor: of the 7 Ebola introductions outside Guinea/Liberia/
# Sierra Leone by April 2015, 3 produced onward transmission (Nigeria 19,
# Mali 7, USA 2) and 4 produced none -> ~0.43
# (Rainisch et al., Emerg Infect Dis 2015;21(8), https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article).
# Differentiated by the readiness evidence: readiness gaps largest in South
# Sudan, Burundi and the Central African Republic (medRxiv 2026.07.21.26358330),
# which are held at the historical base rate; countries with demonstrated
# containment capacity (Uganda 2019 and 2026, Rwanda, Kenya) are set below it.
Q_ONWARD = {
    "Uganda": 0.28,
    "South Sudan": 0.43,
    "Central African Republic": 0.43,
    "Republic of the Congo": 0.38,
    "Rwanda": 0.28,
    "Kenya": 0.28,
    "Burundi": 0.43,
    "Tanzania": 0.28,
    "Angola": 0.38,
    "Zambia": 0.28,
}

NEIGHBOURS = [
    "Uganda",
    "South Sudan",
    "Central African Republic",
    "Republic of the Congo",
    "Rwanda",
    "Kenya",
    "Burundi",
    "Tanzania",
    "Angola",
    "Zambia",
]

# Reporting floor: two decimal places cannot express a sub-1% probability, and
# the brief asks for interior values. 0.01 is read as "<=1%", not as exactly 1%.
FLOOR = 0.01


def cumulative_import_p(lam: float, days_from_anchor: float) -> float:
    w = max(0.0, (days_from_anchor - CONFIRM_LAG_DAYS)) / 7.0
    return 1.0 - math.exp(-lam * w)


def cumulative_local_p(lam: float, q: float, days_from_anchor: float) -> float:
    w = max(0.0, (days_from_anchor - CONFIRM_LAG_DAYS - SERIAL_INTERVAL_DAYS)) / 7.0
    return q * (1.0 - math.exp(-lam * w))


def main() -> None:
    rows = []
    raw = {"imported_case": {}, "local_transmission": {}}

    for country in NEIGHBOURS:
        lam = LAMBDA[country]
        q = Q_ONWARD[country]
        for hz, hdate in HORIZONS:
            d = (hdate - ANCHOR_DATE).days
            pi = cumulative_import_p(lam, d)
            pl = cumulative_local_p(lam, q, d)
            raw["imported_case"].setdefault(hz, {})[country] = pi
            raw["local_transmission"].setdefault(hz, {})[country] = pl

    for country in NEIGHBOURS:
        for event in ("imported_case", "local_transmission"):
            for hz, hdate in HORIZONS:
                d = (hdate - ANCHOR_DATE).days
                p = max(FLOOR, round(raw[event][hz][country], 2))
                rows.append(
                    dict(
                        forecast_date=FORECAST_DATE.isoformat(),
                        anchor_date=ANCHOR_DATE.isoformat(),
                        days_from_anchor=d,
                        source_countries=SOURCE_COUNTRIES,
                        neighbour_country=country,
                        event=event,
                        horizon=hz,
                        horizon_date=hdate.isoformat(),
                        probability=f"{p:.2f}",
                    )
                )

    # ANY_NEIGHBOUR aggregate: 1 - prod(1 - p_i) on the UNROUNDED per-neighbour
    # probabilities, under an approximate-independence assumption across
    # neighbours (see reasoning file for why this is conservative-to-neutral).
    for event in ("imported_case", "local_transmission"):
        for hz, hdate in HORIZONS:
            d = (hdate - ANCHOR_DATE).days
            prod = 1.0
            for country in NEIGHBOURS:
                prod *= 1.0 - raw[event][hz][country]
            any_p = 1.0 - prod
            # the aggregate can never be below the largest reported single
            # neighbour probability
            max_reported = max(
                max(FLOOR, round(raw[event][hz][c], 2)) for c in NEIGHBOURS
            )
            any_p = max(any_p, max_reported)
            rows.append(
                dict(
                    forecast_date=FORECAST_DATE.isoformat(),
                    anchor_date=ANCHOR_DATE.isoformat(),
                    days_from_anchor=d,
                    source_countries=SOURCE_COUNTRIES,
                    neighbour_country="ANY_NEIGHBOUR",
                    event=event,
                    horizon=hz,
                    horizon_date=hdate.isoformat(),
                    probability=f"{any_p:.2f}",
                )
            )

    out = "/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-09-22_full.csv"
    fields = [
        "forecast_date",
        "anchor_date",
        "days_from_anchor",
        "source_countries",
        "neighbour_country",
        "event",
        "horizon",
        "horizon_date",
        "probability",
    ]
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    # ---- diagnostics -------------------------------------------------------
    print(f"weeks observed since published-model origin: {WEEKS_OBSERVED:.2f}")
    print("\n country                     prior/wk  post/wk   final/wk")
    for k in PUBLISHED_P12:
        print(
            f" {k:<26} {prior_hazard[k]:.5f}  {post_hazard[k]:.5f}  {LAMBDA[k]:.4f}"
        )
    for k in list(SCALED_OFF_SOUTH_SUDAN) + ["Tanzania", "Angola", "Zambia"]:
        print(f" {k:<26} {'-':>7}  {'-':>7}  {LAMBDA[k]:.4f}")

    lam_tot = sum(LAMBDA[c] for c in NEIGHBOURS)
    print(f"\n aggregate hazard  = {lam_tot:.4f} / week")
    print(
        f" P(0 importations into any neighbour over the realised 13 weeks) "
        f"= {math.exp(-lam_tot * 13):.3f}"
    )

    print("\n imported_case (unrounded):")
    for c in NEIGHBOURS:
        vals = " ".join(f"{raw['imported_case'][h][c]:.4f}" for h, _ in HORIZONS)
        print(f"  {c:<26} {vals}")
    print("\n local_transmission (unrounded):")
    for c in NEIGHBOURS:
        vals = " ".join(f"{raw['local_transmission'][h][c]:.4f}" for h, _ in HORIZONS)
        print(f"  {c:<26} {vals}")

    # alternative aggregate if the caller wants Uganda treated as a source
    ex = [c for c in NEIGHBOURS if c != "Uganda"]
    print("\n ANY_NEIGHBOUR excluding Uganda (for the alternative frame):")
    for event in ("imported_case", "local_transmission"):
        vals = []
        for hz, _ in HORIZONS:
            prod = 1.0
            for c in ex:
                prod *= 1.0 - raw[event][hz][c]
            vals.append(f"{1.0 - prod:.4f}")
        print(f"  {event:<20} {' '.join(vals)}")

    print(f"\n wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
