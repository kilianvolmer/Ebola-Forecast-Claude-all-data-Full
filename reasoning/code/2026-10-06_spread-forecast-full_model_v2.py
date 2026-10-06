#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cross-border spillover forecast for the 2026 Bundibugyo virus disease (BDBV)
outbreak in DR Congo.  Forecast cycle 2026-10-06.

Produces  forecasts/spread/2026-10-06_full.csv  (80 rows).

Structure (unchanged from the 2026-09-29 cycle so the two are comparable):

    Poisson importation hazard per neighbour, cumulative probability
        P_import(D) = 1 - exp(-lambda * D / 7)
    with D = exposure days measured FROM THE INFORMATION CUTOFF (the brief
    defines the event as "observed at least once after the information cutoff
    and by horizon_date").

    lambda is built in four mechanical steps plus one judgement step:
      1. published 12-week importation probabilities -> weekly hazard  lambda0
      2. Gamma-Poisson posterior update on what has actually been observed
         since the published model's calibration origin
      3. a national-incidence TREND SCALAR read out of the DRC series
      4. a per-neighbour FRONT MULTIPLIER (the judgement; documented in
         reasoning/2026-10-06_spread-forecast-full.md section 4)

    local_transmission is Poisson thinning of the importation process through
    q * F_G(.), where G is the delay from the report of an importation to the
    report of its first onward-generation case (shifted Weibull).

Every judgement is a named constant in the PARAMETERS block below; nothing else
in the output is a free choice.

RUNTIME NOTE (2026-10-06 cycle) -- read this before trusting the CSV blindly.
    The sandbox safety classifier in the session that produced this cycle
    refused EVERY interpreter invocation (python3 on a script, jq, and shell
    pipelines that execute a program); only read-only file access was allowed.
    This module therefore could NOT be executed in that session.  It is the
    authoritative specification of the method, and the 80 probabilities in
    forecasts/spread/2026-10-06_full.csv were evaluated from exactly these
    formulas and these constants by hand, with the full arithmetic written out
    step by step in reasoning/2026-10-06_spread-forecast-full.md section 5 so
    that any value can be traced and re-derived.  Running this file in a session
    without that restriction regenerates the CSV; the companion
    ..._validate.py then re-derives all 80 values from this module and compares
    them to the file, and should be run as soon as execution is available.
    The 2026-09-29 cycle hit the same classifier and had to fall back to jq.

Usage:  python3 reasoning/code/2026-10-06_spread-forecast-full_model.py [--out PATH]
"""

import argparse
import csv
import math
import os
import sys
from datetime import date, timedelta

# --------------------------------------------------------------------------
# Repository paths
# --------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir))
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
UGA_CSV = os.path.join(REPO, "data", "processed", "uganda",
                       "numerical_data_uganda_cases.csv")
DEFAULT_OUT = os.path.join(REPO, "forecasts", "spread", "2026-10-06_full.csv")

# ==========================================================================
# PARAMETERS  -- every judgement call in this forecast is one of these
# ==========================================================================

# ---- 1. Frame (from the pipeline runtime contract) -----------------------
FORECAST_DATE = date(2026, 10, 6)        # current UTC date
CUTOFF_DATE = date(2026, 10, 6)          # information cutoff 2026-10-06T01:00Z
HORIZON_DATES = [date(2026, 10, 11),     # +1  first four Sundays strictly
                 date(2026, 10, 18),     # +2  after FORECAST_DATE
                 date(2026, 10, 25),     # +3
                 date(2026, 11, 1)]      # +4
SOURCE_COUNTRIES = "DRC"

# DRC's nine land-border neighbours, in the order they are written out.
NEIGHBOURS = ["Uganda", "South Sudan", "Central African Republic",
              "Republic of the Congo", "Rwanda", "Burundi",
              "Tanzania", "Angola", "Zambia"]
AGGREGATE_LABEL = "ANY_NEIGHBOUR"

# ---- 2. Published prior: Chamla et al., Lancet Infect Dis, 2026-06-25 -----
# Recalibrated stochastic SEIRD model for THIS outbreak; 12-week cross-border
# importation probabilities, calibrated to 598 cumulative confirmed DRC cases
# as of 2026-06-08.  doi:10.1016/S1473-3099(26)00320-8
# In-repo record: data/web_research/flexible_summary.json, topic
# "cross-border spillover probabilities (stochastic SEIRD model)" (confidence high).
PUBLISHED_P12 = {
    "Uganda": 0.942,
    "South Sudan": 0.693,
    "Rwanda": 0.086,
    "Burundi": 0.020,
}
PUBLISHED_HORIZON_WEEKS = 12.0
# The calibration origin is read back out of the DRC series by cumulative count
# so that prior and data are guaranteed to be on the same basis.
CALIBRATION_ORIGIN_CUMULATIVE_CASES = 598      # = DRC series row for 2026-06-08

# ---- 3. Gamma-Poisson posterior -----------------------------------------
# Diffuse Jeffreys-style prior Gamma(shape=0.5, rate=1/lambda0):
#   lambda_post = (PRIOR_SHAPE + events) / (1/lambda0 + T_weeks)
PRIOR_SHAPE = 0.5
# Confirmed importation events into each modelled neighbour between the
# calibration origin and the cutoff.  Source: data/spread-summaries/
# spread_summary.json -- the only non-DRC country records are Uganda (status
# "ended", last confirmed case 2026-06-21), France ("ended") and Germany
# (medevac).  Uganda's 2026-06-21 case is the one event in the window.
IMPORTATION_EVENTS = {
    "Uganda": 1,
    "South Sudan": 0,
    "Rwanda": 0,
    "Burundi": 0,
}

# ---- 4. National-incidence trend scalar ---------------------------------
# Hazard taken proportional to infectious prevalence in DRC.  Scalar =
# (new confirmed per week over the last TREND_RECENT_DAYS to the anchor)
# divided by (mean new confirmed per week over the whole posterior window).
# Both terms are READ FROM THE SERIES, not typed.
TREND_RECENT_DAYS = 14

# ---- 5. Front multipliers (THE judgement; see reasoning section 4) -------
# Applied to the posterior hazard of the four neighbours the published model
# covers.  1.00 = "the posterior, as calibrated, still describes this front".
FRONT_MULTIPLIER = {
    "Uganda": 1.00,       # unchanged from 2026-09-29
    "South Sudan": 1.90,  # down from 2.00: Dungu still a single case, now 14 d silent
    "Rwanda": 2.60,       # up from 2.20: Alimbongo (new, 2026-10-02) and Kayna
                          #   (resumed, 2026-10-02) move the North Kivu front south
                          #   down the RN2 toward the Rwanda-facing zones
    "Burundi": 2.10,      # up from 2.00, for the same southward movement, much weaker
}

# Central African Republic and the Republic of the Congo are NOT in the
# published model, so they are scaled off the South Sudan hazard (the nearest
# comparable "new front, no measured flow" neighbour).
SCALING_OFF_SOUTH_SUDAN = {
    "Central African Republic": 0.60,   # down from 0.65: both CAR-facing fronts
                                        #   (Viadana/Bas-Uele, Bulu/Sud-Ubangi)
                                        #   stalled this week
    "Republic of the Congo": 0.45,      # unchanged: Sud-Ubangi quiet but the
                                        #   Kisangani river hub is actively
                                        #   transmitting
}

# Structural priors: no DRC province adjacent to these three has ever reported
# a confirmed case, so there is no front evidence to work from.  They are set
# below the model-derived Burundi hazard so that WHO's 2026-09-13 tiering
# (Priority 1B > Priority 2) is respected, and ordered by the corridors named
# in the evidence (Lake Tanganyika > Congo-river/air > Kasumbalesa trucking).
STRUCTURAL_PRIOR_HAZARD = {
    "Tanzania": 0.0012,
    "Angola": 0.0010,
    "Zambia": 0.0008,
}

# ---- 6. local_transmission ----------------------------------------------
# q = P(>=1 DETECTED onward generation | one importation).
# Anchored on the historical base rate 3/7 = 0.43 (Rainisch et al., EID 2015;
# 3 of 7 Ebola introductions outside the three West African index countries
# produced onward transmission) and differentiated by the readiness evidence
# (medRxiv doi:10.64898/2026.07.21.26358330: readiness gaps largest in South
# Sudan, Burundi and CAR).
Q_ONWARD = {
    "South Sudan": 0.43,
    "Central African Republic": 0.43,
    "Burundi": 0.43,
    "Republic of the Congo": 0.38,
    "Angola": 0.38,
    "Uganda": 0.28,     # 2019 Kasese importations produced zero onward cases
    "Rwanda": 0.28,
    "Tanzania": 0.28,
    "Zambia": 0.28,
}
# G = delay from the REPORT of an importation to the REPORT of its first
# onward-generation case: shifted Weibull, mean ~14 d, sd ~7.8 d.  That is the
# Ebola serial interval plus the secondary case's onset-to-confirmation delay,
# minus the index case's own report lag, with a hard floor for a contact
# already under follow-up.
G_SHIFT_DAYS = 4.0
G_SCALE = 10.84
G_SHAPE = 1.3

# ---- 7. Reporting -------------------------------------------------------
DECIMALS = 3
PROB_FLOOR = 0.001          # "0.001" in the CSV means "<= 0.1%", not exactly 0.1%
# ANY_NEIGHBOUR dependence assumption: "independent" => 1 - prod(1 - p_i).
DEPENDENCE = "independent"


# ==========================================================================
# Helpers
# ==========================================================================
def read_drc_series(path):
    """Return [(date, cumulative_confirmed_cases, cumulative_confirmed_deaths)]."""
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = date.fromisoformat(r["date"])
            c = r["national_cumulative_confirmed_cases"].strip()
            dd = r["national_cumulative_confirmed_deaths"].strip()
            rows.append((d,
                         int(c) if c else None,
                         int(dd) if dd else None))
    rows.sort(key=lambda t: t[0])
    return rows


def read_uganda_series(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append((date.fromisoformat(r["date"]),
                         int(r["new_confirmed_cases"]),
                         int(r["cumulative_confirmed_cases"])))
    rows.sort(key=lambda t: t[0])
    return rows


def cumulative_on_or_before(series, when):
    """Latest cumulative confirmed-case value on or before `when`."""
    best = None
    for d, c, _ in series:
        if d <= when and c is not None:
            best = (d, c)
    return best


def weibull_shifted_cdf(u):
    """F_G(u) for the shifted Weibull report-to-report delay."""
    if u <= G_SHIFT_DAYS:
        return 0.0
    return 1.0 - math.exp(-((u - G_SHIFT_DAYS) / G_SCALE) ** G_SHAPE)


def integral_cdf(D, n=200000):
    """int_0^D F_G(u) du by the composite trapezoid rule."""
    if D <= 0:
        return 0.0
    h = D / n
    total = 0.5 * (weibull_shifted_cdf(0.0) + weibull_shifted_cdf(D))
    for i in range(1, n):
        total += weibull_shifted_cdf(i * h)
    return total * h


def round_floor(p):
    """Round to DECIMALS, then apply the reporting floor (monotone)."""
    return max(PROB_FLOOR, round(p, DECIMALS))


# ==========================================================================
# Model
# ==========================================================================
def build():
    drc = read_drc_series(DRC_CSV)
    uga = read_uganda_series(UGA_CSV)

    # ---- anchor: latest date <= cutoff reporting cumulative cases OR deaths
    anchor_rows = [(d, c, dd) for (d, c, dd) in drc
                   if d <= CUTOFF_DATE and (c is not None or dd is not None)]
    anchor_date, anchor_cases, anchor_deaths = anchor_rows[-1]

    # ---- calibration origin, read back out of the series by cumulative count
    origin_date = None
    for d, c, _ in drc:
        if c == CALIBRATION_ORIGIN_CUMULATIVE_CASES:
            origin_date = d
            break
    if origin_date is None:
        sys.exit("calibration origin %d not found in the DRC series"
                 % CALIBRATION_ORIGIN_CUMULATIVE_CASES)
    origin_cases = CALIBRATION_ORIGIN_CUMULATIVE_CASES

    # ---- step 1: published 12-week probability -> weekly hazard
    lambda0 = {k: -math.log(1.0 - p) / PUBLISHED_HORIZON_WEEKS
               for k, p in PUBLISHED_P12.items()}

    # ---- step 2: Gamma-Poisson posterior
    T_weeks = (CUTOFF_DATE - origin_date).days / 7.0
    lambda_post = {k: (PRIOR_SHAPE + IMPORTATION_EVENTS[k]) /
                      (1.0 / lambda0[k] + T_weeks)
                   for k in lambda0}

    # ---- step 3: national-incidence trend scalar, read from the series
    back = anchor_date - timedelta(days=TREND_RECENT_DAYS)
    _, cases_back = cumulative_on_or_before(drc, back)
    recent_weekly = (anchor_cases - cases_back) / (TREND_RECENT_DAYS / 7.0)
    window_days = (anchor_date - origin_date).days
    mean_weekly = (anchor_cases - origin_cases) / (window_days / 7.0)
    trend_scalar = recent_weekly / mean_weekly

    # ---- step 4: front multipliers, scalings, structural priors
    lam = {}
    for k in ("Uganda", "South Sudan", "Rwanda", "Burundi"):
        lam[k] = lambda_post[k] * trend_scalar * FRONT_MULTIPLIER[k]
    for k, f in SCALING_OFF_SOUTH_SUDAN.items():
        lam[k] = f * lam["South Sudan"]
    for k, v in STRUCTURAL_PRIOR_HAZARD.items():
        lam[k] = v

    # ---- exposure windows, measured from the cutoff
    D = [(h - CUTOFF_DATE).days for h in HORIZON_DATES]
    integrals = [integral_cdf(d) for d in D]

    # ---- step 5 / 6: the two events
    p_import, p_local = {}, {}
    for k in NEIGHBOURS:
        p_import[k] = [1.0 - math.exp(-lam[k] * d / 7.0) for d in D]
        p_local[k] = [1.0 - math.exp(-(lam[k] / 7.0) * Q_ONWARD[k] * I)
                      for I in integrals]

    # ---- ANY_NEIGHBOUR, on the UNROUNDED per-neighbour probabilities
    if DEPENDENCE != "independent":
        sys.exit("only the independent aggregation rule is implemented")
    any_import, any_local = [], []
    for i in range(len(D)):
        pi = 1.0
        pl = 1.0
        for k in NEIGHBOURS:
            pi *= (1.0 - p_import[k][i])
            pl *= (1.0 - p_local[k][i])
        any_import.append(1.0 - pi)
        any_local.append(1.0 - pl)
    p_import[AGGREGATE_LABEL] = any_import
    p_local[AGGREGATE_LABEL] = any_local

    diag = dict(anchor_date=anchor_date, anchor_cases=anchor_cases,
                anchor_deaths=anchor_deaths, origin_date=origin_date,
                origin_cases=origin_cases, T_weeks=T_weeks,
                lambda0=lambda0, lambda_post=lambda_post,
                recent_weekly=recent_weekly, mean_weekly=mean_weekly,
                trend_scalar=trend_scalar, lam=lam, D=D, integrals=integrals,
                uganda_last_case=max(d for d, n, _ in uga if n > 0),
                uganda_cumulative=uga[-1][2],
                uganda_dashboard_as_of=uga[-1][0])
    return p_import, p_local, diag


def write_csv(p_import, p_local, diag, out_path):
    header = ["forecast_date", "anchor_date", "days_from_anchor",
              "source_countries", "neighbour_country", "event",
              "horizon", "horizon_date", "probability"]
    anchor_date = diag["anchor_date"]
    rows = []
    for country in NEIGHBOURS + [AGGREGATE_LABEL]:
        for event, table in (("imported_case", p_import),
                             ("local_transmission", p_local)):
            for i, h in enumerate(HORIZON_DATES):
                rows.append([
                    FORECAST_DATE.isoformat(),
                    anchor_date.isoformat(),
                    (h - anchor_date).days,
                    SOURCE_COUNTRIES,
                    country,
                    event,
                    "+%d" % (i + 1),
                    h.isoformat(),
                    "%.*f" % (DECIMALS, round_floor(table[country][i])),
                ])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    return len(rows)


def report(p_import, p_local, diag):
    d = diag
    print("anchor_date                 %s" % d["anchor_date"])
    print("anchor cumulative confirmed %d cases / %d deaths"
          % (d["anchor_cases"], d["anchor_deaths"]))
    print("calibration origin          %s (%d cumulative confirmed)"
          % (d["origin_date"], d["origin_cases"]))
    print("posterior window T          %.4f weeks" % d["T_weeks"])
    print("recent weekly new confirmed %.1f  (last %d d to anchor)"
          % (d["recent_weekly"], TREND_RECENT_DAYS))
    print("mean weekly new confirmed   %.1f  (origin -> anchor)" % d["mean_weekly"])
    print("trend_scalar                %.6f" % d["trend_scalar"])
    print("Uganda series: cumulative %d, last new case %s, dashboard as of %s"
          % (d["uganda_cumulative"], d["uganda_last_case"],
             d["uganda_dashboard_as_of"]))
    print("exposure days from cutoff   %s" % d["D"])
    print("int_0^D F_G(u) du           %s"
          % ["%.4f" % x for x in d["integrals"]])
    print()
    print("%-26s %10s %10s %10s" % ("neighbour", "lambda0", "lam_post", "lambda"))
    for k in NEIGHBOURS:
        print("%-26s %10s %10s %10.6f"
              % (k,
                 ("%.6f" % d["lambda0"][k]) if k in d["lambda0"] else "-",
                 ("%.6f" % d["lambda_post"][k]) if k in d["lambda_post"] else "-",
                 d["lam"][k]))
    total = sum(d["lam"].values())
    print("%-26s %10s %10s %10.6f" % ("TOTAL", "", "", total))
    weeks_silent = (CUTOFF_DATE - d["uganda_last_case"]).days / 7.0
    print("back-test: P(no importation anywhere in the %.2f weeks since %s)"
          " = %.4f" % (weeks_silent, d["uganda_last_case"],
                       math.exp(-total * weeks_silent)))
    print()
    for event, table in (("imported_case", p_import),
                         ("local_transmission", p_local)):
        print(event)
        for k in NEIGHBOURS + [AGGREGATE_LABEL]:
            print("  %-26s %s" % (k, "  ".join("%.3f" % round_floor(v)
                                               for v in table[k])))
        print()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=DEFAULT_OUT)
    a = ap.parse_args()
    pi, pl, diag = build()
    n = write_csv(pi, pl, diag, a.out)
    report(pi, pl, diag)
    print("wrote %d data rows to %s" % (n, a.out))


if __name__ == "__main__":
    main()
