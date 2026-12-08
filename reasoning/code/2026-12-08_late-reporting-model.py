#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the 2026 Bundibugyo
outbreak in DRC.  Vintage 2026-12-08; cohort = ISO week 2026-W49 (Mon 2026-11-30 - Sun 2026-12-06).

WHAT IS ESTIMATED.  For the cohort of DRC cases whose SYMPTOM ONSET (and deaths whose DATE OF
DEATH) falls in the cohort week AND THAT WILL EVENTUALLY BE REPORTED AS CONFIRMED:
    unreported_this_week      = 1 - p_0                 (horizon 0)
    late_report_fraction_+k   = p_k - p_{k-1}           (horizons +1..+4, INCREMENTAL)
    still_unreported_+k       = 1 - p_k                 (horizons +1..+4, CUMULATIVE)
Occurrences that are NEVER reported are excluded: they belong to the separate under-reporting task.

ESTIMATOR.  Hoehle & an der Heiden (2014) formulation - p_k is a right-truncated delay CDF
evaluated at the cut, not an empirical completion ratio - with the McGough et al. (2020)
occurrence-intensity x delay-PMF decomposition and the van de Kassteele et al. (2019) shape
constraints (unimodal in delay, effectively zero beyond a maximum delay), which the lognormal
components satisfy by construction.  Park et al. (2024) +0.5-day double-interval-censoring
continuity correction.  Two channels are mixed: a routine surveillance pathway F_routine and a
BATCH channel of weight q (DHIS2 cleaning / provincial reconciliation) with no mass at lag 0 and
its own weekly timing H over (+1, +2, +3, +4, >+4).

    p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * Hcum_k

THIS VINTAGE.  The repository series runs to Saturday 2026-12-05, so SIX of the cohort week's
seven data days are observed and the cohort SUNDAY is not.  anchor_date is therefore 2026-12-05
(12 758 / 6 332, SitRep N°205) and it coincides EXACTLY with the publication cut: the last INSP
report ingested anywhere in this repository is the one published 2026-12-06 for data day
2026-12-05, i.e. the corpus boundary is 'everything published up to and including
current_week_ending'.  cut_0 = 5 is therefore observed rather than assumed, and the weight on the
data-day reading (cut_0 = 6, a row the series does not have) falls from 0.25 to 0.15.
Each draw carries ONE cut sequence, so the coherence identities hold exactly on every draw.

The published numbers are marginal quantiles of that joint distribution, so the identities hold
only approximately for the medians.

Every judgement call is a named entry of PARAMS carrying its justification and its 2026-12-01
value.  Every observed current-outbreak number comes from the frame JSON, which is built from
in-repo files only.

SciPy is absent on this image: the normal CDF (Hart/West rational approximation) and the
regularised lower incomplete gamma (Numerical-Recipes series / continued fraction) are implemented
in NumPy below and checked against closed-form values in the self-check script.

Safety boundary: population-level surveillance and reporting-delay statistics only.  No
laboratory, diagnostic, clinical or other operational-protocol content is used anywhere.

Run:  /usr/bin/python3 -I reasoning/code/2026-12-08_late-reporting-model.py
"""
import csv
import json
import os
from datetime import date, timedelta

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CODE = os.path.join(REPO, "reasoning", "code")
FRAME_PATH = os.path.join(CODE, "2026-12-08_late-reporting-frame.json")
DIAG_PATH = os.path.join(CODE, "2026-12-08_late-reporting-diagnostics.json")
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-08_full.csv")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

# central 10..90% intervals -> percentile levels, ascending
PCTS = ([5, 10, 15, 20, 25, 30, 35, 40, 45] + [50] + [55, 60, 65, 70, 75, 80, 85, 90, 95])

N_DRAWS = 400_000
SEED = 20261208
CHUNK = 50_000


# =====================================================================
# NumPy replacements for the SciPy special functions this model needs
# =====================================================================
def ncdf(x):
    """Standard normal CDF, Hart/West double-precision rational approximation."""
    x = np.asarray(x, dtype=float)
    z = np.abs(x)
    out = np.empty_like(z)

    big = z > 37.0
    out[big] = 0.0

    m = ~big
    zm = z[m]
    e = np.exp(-0.5 * zm * zm)
    small = zm < 7.07106781186547
    r = np.empty_like(zm)

    zs = zm[small]
    num = (((((3.52624965998911e-02 * zs + 0.700383064443688) * zs + 6.37396220353165) * zs
              + 33.912866078383) * zs + 112.079291497871) * zs + 221.213596169931) * zs \
        + 220.206867912376
    den = ((((((8.83883476483184e-02 * zs + 1.75566716318264) * zs + 16.064177579207) * zs
               + 86.7807322029461) * zs + 296.564248779674) * zs + 637.333633378831) * zs
           + 793.826512519948) * zs + 440.413735824752
    r[small] = e[small] * num / den

    zl = zm[~small]
    r[~small] = e[~small] / (zl + 1.0 / (zl + 2.0 / (zl + 3.0 / (zl + 4.0 / (zl + 0.65))))) \
        / 2.506628274631
    out[m] = r

    return np.where(x > 0.0, 1.0 - out, out)


def _lgamma(a):
    return np.vectorize(__import__("math").lgamma)(np.asarray(a, dtype=float))


def _gser(a, x, itmax=400, eps=3e-14):
    ap = np.array(a, dtype=float)
    s = 1.0 / ap
    d = s.copy()
    for _ in range(itmax):
        ap = ap + 1.0
        d = d * x / ap
        s = s + d
        if np.all(np.abs(d) < np.abs(s) * eps):
            break
    return s * np.exp(-x + a * np.log(x) - _lgamma(a))


def _gcf(a, x, itmax=400, eps=3e-14, fpmin=1e-300):
    b = x + 1.0 - a
    c = 1.0 / fpmin
    d = 1.0 / b
    h = d.copy() if isinstance(d, np.ndarray) else d
    for i in range(1, itmax + 1):
        an = -i * (i - a)
        b = b + 2.0
        d = an * d + b
        d = np.where(np.abs(d) < fpmin, fpmin, d)
        c = b + an / c
        c = np.where(np.abs(c) < fpmin, fpmin, c)
        d = 1.0 / d
        de = d * c
        h = h * de
        if np.all(np.abs(de - 1.0) < eps):
            break
    return np.exp(-x + a * np.log(x) - _lgamma(a)) * h


def gammainc_lower(a, x):
    """Regularised lower incomplete gamma P(a, x)."""
    a = np.asarray(a, dtype=float)
    x = np.asarray(x, dtype=float)
    out = np.zeros(np.broadcast(a, x).shape, dtype=float)
    aa, xx = np.broadcast_arrays(a, x)
    pos = xx > 0
    use_series = pos & (xx < aa + 1.0)
    use_cf = pos & ~use_series
    if np.any(use_series):
        out[use_series] = _gser(aa[use_series], xx[use_series])
    if np.any(use_cf):
        out[use_cf] = 1.0 - _gcf(aa[use_cf], xx[use_cf])
    return out


# =====================================================================
# PARAMS - every judgement call, with its justification and its 2026-12-01 value
# =====================================================================
PARAMS = {
    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 5, "unit": "days after the cohort Monday (2026-11-30)", "prev_vintage": 5,
        "why": ("HELD at 5, and this vintage it is the CLEANEST it has ever been, because the "
                "repository's own corpus boundary coincides with it exactly. The cohort week is "
                "Mon 2026-11-30 - Sun 2026-12-06. The publication-based rule used in every vintage "
                "of this note - 'everything PUBLISHED up to and including horizon_week_ending', "
                "INSP publishing data day D on D+1 - puts the cut at data day SATURDAY 2026-12-05, "
                "published Sunday 2026-12-06, which is day 5 after the cohort Monday. Three "
                "repository facts pin it: (i) the INSP publication lag is 1 day on 73 of the 74 "
                "data days since 2026-09-20, the sole exception being data day 2026-10-11 "
                "published 2026-10-13 (frame.insp_publication_lag); (ii) the pharma summary states "
                "the convention in INSP's own words on all six cohort days - 'INSP reported for D "
                "(reported D+1)' (frame.publication_convention_pharma); (iii) the LAST INSP report "
                "ingested anywhere in this repository is the one published 2026-12-06 for data day "
                "2026-12-05, so the corpus boundary IS the cut "
                "(frame.insp_publication_lag.corpus_boundary_equals_week_end = true). The cut data "
                "day is also exactly anchor_date, so nothing about the cut has to be assumed."),
    },
    "cut0_plus1_prob": {
        "value": 0.15, "unit": "probability that cut_0 is the data-day reading 6 rather than 5",
        "prev_vintage": 0.25,
        "why": ("REDUCED from 0.25 to 0.15, on the previous vintage's own stated logic. That "
                "vintage put a quarter of the weight on the data-day reading BECAUSE the cohort "
                "Sunday's row was, uniquely, observed in the series, so 'the national totals as "
                "of the week end' was a fact rather than a hypothesis. This week it is a "
                "hypothesis again: the series ends at Saturday 2026-12-05 and the 2026-12-06 row "
                "is absent (frame.insp_publication_lag.dataday_reading_row_observed = false), "
                "while the publication reading is not merely conventional but is exactly what the "
                "repository holds. The weight is not taken to zero because the question - does "
                "'reported by current_week_ending' mean published by that date or as of that date "
                "- remains a definition rather than a fact, the Sunday row certainly exists at "
                "INSP, and the task's own anchor definition is framed on data days. Each draw "
                "carries ONE cut sequence, so the coherence identities are untouched; the mixture "
                "widens the LOWER tail of unreported_this_week. Both pure readings are published "
                "as the cut0_5 and cut0_6 scenarios, and cut0_5_pure is the like-for-like "
                "comparison with every earlier vintage."),
    },

    # ---------------------------------------------------------------- occurrence tilt
    "occurrence_tilt_r_mean": {
        "value": 0.003, "unit": "log per day", "prev_vintage": 0.002,
        "why": ("Lifted 0.001, an effect smaller than Monte-Carlo noise on every published number. "
                "The cohort week has six of its seven days, so the week-over-week readings are "
                "taken on MATCHED Mon-Sat windows: W49 392 cases against W48's 432 = "
                "log -0.01388/day, and 250 deaths against 224 = +0.01569/day; the preceding "
                "complete-week pair W48/W47 gives +0.00796/day for cases and +0.00643/day for "
                "deaths (frame.occurrence_tilt_readings). The four readings now straddle zero "
                "with a mean of +0.00405/day - cases down, deaths up. Pulling the same way for "
                "once, epiforecasts' latest growth-rate posterior (development build retrieved "
                "8 December 2026, data as of 4 December) has moved UP to -0.002 to +0.009 per day "
                "at 30% (-0.019 to +0.031 at 90%), midpoint +0.0035, where a week ago it was "
                "-0.006 to +0.003. +0.003 sits essentially on both anchors."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.024, "unit": "log per day", "prev_vintage": 0.024,
        "why": ("Unchanged. The four report-date readings now span -0.014 to +0.016/day, the "
                "cohort's own daily confirmation line swings 60, 58, 66, 67, 51, 90 inside the "
                "week - the 5 December value is a 76.5% one-day rise on INSP's own statement - "
                "and epiforecasts' 90% interval on the latest growth rate alone spans -0.019 to "
                "+0.031. The sd keeps every reading inside about one standard deviation."),
    },

    # ---------------------------------------------------------------- timeliness regime
    "regime_log_mean": {
        "value": 0.018, "unit": "log multiplier on reporting-side medians", "prev_vintage": 0.054,
        "scorecard": {
            "testing_throughput_and_positivity": -0.002,
            "measured_specimen_pending_at_the_cut": -0.009,
            "laboratory_and_sampling_network": +0.002,
            "alert_table_and_investigation": +0.004,
            "contact_followup": +0.005,
            "publication_and_ingestion": +0.002,
            "security_and_stoppage": +0.016,
        },
        "why": ("CUT BACK sharply, from +0.054 to +0.018, unwinding two thirds of last week's "
                "record move. Every LABORATORY-side indicator that deteriorated last week has "
                "reversed; the SECURITY side is worse than it has ever been. The multiplier is "
                "exp(0.018) = 1.018, i.e. reporting-side medians about 1.8% slower than their "
                "anchored component medians, about an eighth of one standard deviation of the "
                "regime factor itself. The scorecard sums exactly to the value (asserted in the "
                "check script) and every comparison is matched Mon-Sat, because the cohort week "
                "has six observed days: "
                "(a) TESTING -0.002, a small CREDIT where last week carried +0.009. Samples "
                "analysed per day 541.7 -> 531.5 on matched Mon-Sat windows (-1.88%) with pooled "
                "positivity 13.29% -> 12.29% (-1.00 pt) (frame.testing.matched_mon_sat_change). "
                "Flat throughput at a falling yield is more screening per confirmation, the "
                "opposite of last week's fewer-samples-higher-yield reading, and it is sized the "
                "same way: ln(541.7/531.5) = 0.019 on the laboratory step, about 15% of the "
                "roughly 8-day case delay, is about +0.003, which the 1-point positivity fall "
                "turns into a small credit rather than a charge. It is kept small because INSP "
                "again states the national sample totals cover only the laboratories that "
                "transmitted their data. "
                "(b) MEASURED SPECIMEN-SIDE PENDING -0.009, reversing last week's +0.013. The only "
                "direct measurements of specimen-side right-truncation in the repository are "
                "essentially CLEAR AT THE CUT: on data day Saturday 2026-12-05 Ituri received 253 "
                "samples and tested all of them (0 pending) and North Kivu received 294 and "
                "analysed 291 (3, or 1.0%), against the 2026-11-27 reading of 65 of Ituri's 231 "
                "samples still under analysis (28.1%) that drove last week's charge "
                "(frame.lab_pending_counts). The credit is NOT the full reversal because the same "
                "series shows a large new mid-week bulge in North Kivu - 86 of 274 pending on "
                "2 December (31.4%) and 102 of 291 on 3 December (35.1%) - cleared by 4-5 "
                "December, so the province that now notifies about half the confirmations spent "
                "two of six cohort days with a third of its samples in hand unanalysed. "
                "(c) LABORATORY AND SAMPLING NETWORK +0.002, down from +0.004. No Ituri "
                "laboratory was suspended this week - last week's Nizi and Lita outage proved "
                "transient - and the network is being extended (a project for three further "
                "laboratories at Fataki, Bambu-Mine and Mangala stated for 1 December; a GeneXpert "
                "instrument received by Nord-Ubangi on 3 December and installed at Yakoma on "
                "4 December). Against that, Nord-Ubangi's confirmation capacity still depends on "
                "a pending supply of kits and reagents, Haut-Uele remained at three of 13 "
                "laboratories (23%) on 3 December as it has for weeks, and Tshopo's sampling "
                "collapsed outright on 4 December - two of 19 validated suspected cases sampled "
                "(11%), no post-mortem swab taken on the day's death alerts and all 12 safe-burial "
                "alerts carried over - recovering only partly on 5 December with two swabs on 13 "
                "death alerts. "
                "(d) ALERT TABLE AND INVESTIGATION +0.004, down from +0.010. Coverage improved "
                "markedly: seven provinces transmitted alert data on each of 1-5 December (six on "
                "30 November, Sud-Ubangi's row empty and South Kivu absent), against a cohort week "
                "in which North Kivu was off the table entirely on one day; and alert volume ran "
                "4 487-5 728 a day against 2 380-3 492 a week earlier "
                "(frame.alert_table). The charge is not zero because the isolation cascade got "
                "worse, not better: the share of investigated suspects transferred to a transit or "
                "treatment centre ran 51.5, 52.7, 49.3, 50.8, 46.6, 45.3% across the six cohort "
                "days, a falling line ending below last week's 50.2%, with Bas-Uele transferring "
                "none of its investigated suspects on any day. "
                "(e) CONTACT FOLLOW-UP +0.005, essentially held at last week's +0.006 although the "
                "published rate IMPROVED. The national rate ran 81.3, 81.2, 80.3, 82.6, 82.4, "
                "81.0% across the cohort days, a mean of 81.5% against 79.1% the week before - but "
                "on a denominator that collapsed 28% in four days, from 39 496 contacts under "
                "follow-up on 1 December to 28 319 on 5 December, the fall concentrated in Ituri "
                "(17 568 -> 6 756, -62%, its rate rising from 84.4% to 93.3% as it shrank) and in "
                "Nord-Ubangi (47 -> zero), with Sud-Ubangi's and Bas-Uele's indicators carried as "
                "'not available' on every day (frame.contact_followup_series). A rate that rises "
                "because the base falls is not faster surveillance. Africa CDC's own framing at a "
                "3 December briefing is the external reading of the same thing: about 200 000 "
                "contacts identified against roughly 750 000 expected (27%), and only 11% of newly "
                "detected cases coming from people already on contact lists - i.e. nearly nine in "
                "ten confirmations are found outside the traced population, which is the slow "
                "route. "
                "(f) PUBLICATION AND INGESTION +0.002, where last week was charged zero. The cut "
                "data day itself is observed and was published at a one-day lag, so p_0 is "
                "unaffected; but the cohort SUNDAY (2026-12-06) is absent from both the series and "
                "the SitRep record, and two INSP reports that had been published by the "
                "information cut-off - data days 2026-12-06 and 2026-12-07 - are not in the "
                "corpus (frame.insp_publication_lag.published_reports_not_yet_ingested_at_cutoff). "
                "That costs one of seven cohort days in every composition and testing reading and "
                "removes the observability of the data-day cut. "
                "(g) SECURITY AND STOPPAGE +0.016, up from +0.012 and now the largest single line "
                "by a wide margin. The WHO Director-General's post of 6 December 2026, read in "
                "full in the repository's web record, states that fighting is disrupting the "
                "response in Ituri, Haut-Uele and North Kivu; that fresh clashes displaced 74 000 "
                "people in North Kivu and 40 000 in Ituri; that CONTACT TRACING, PATIENT CARE, "
                "DECONTAMINATION AND SAFE BURIALS are being disrupted - i.e. the reporting "
                "functions themselves; and that WHO evacuated or moved 31 staff cut off from seven "
                "Ituri health zones, with further evacuations at Wamba and Uvira. Two drivers "
                "transporting response supplies were killed on the night of 5-6 December, at the "
                "cut itself. INSP's own records add that an armed incursion on 1 December emptied "
                "the Mambunga and Vube health areas of the Rungu health zone in Haut-Uele, the "
                "response searching for where its community relays and listed contacts had gone; "
                "that on 5 December a response team was refused access by security services to the "
                "military camp at the Aero Matari point of control (Isiro) where a body had been "
                "notified, so that alert could be neither investigated nor sampled; and that on "
                "3 December seven bodies were intercepted at Ituri points of control, some linked "
                "to presumed armed-group attacks, and transferred without immediate swabbing. "
                "Sum = +0.018."),
    },
    "regime_log_sd": {
        "value": 0.155, "unit": "log", "prev_vintage": 0.150,
        "why": ("WIDENED a little, for the first time in several vintages, because the indicators "
                "now point in OPPOSITE directions rather than the same one. The laboratory side "
                "improved sharply (pending clear at the cut, swab throughput up 82%, alert "
                "coverage restored) while the security side deteriorated sharply (114 000 newly "
                "displaced, 31 staff evacuated from seven health zones, safe burials named as "
                "disrupted, two response drivers killed at the cut). A regime read off indicators "
                "that disagree deserves more spread than one read off indicators that agree. The "
                "cohort week also has only six of seven days. 0.155 spans roughly 0.78x-1.29x on "
                "the reporting-side medians at 90%."),
    },
    "regime_clip": {
        "value": [0.68, 1.50], "unit": "multiplier", "prev_vintage": [0.68, 1.50],
        "why": ("Unchanged; keeps the regime multiplier inside a physically sensible range, so "
                "that no draw can make reporting faster than a third again or slower than half "
                "again relative to the anchored component medians."),
    },

    # ---------------------------------------------------------------- case composition
    "w_pm_mean": {
        "value": 0.371, "unit": "share of confirmations that are community post-mortem",
        "prev_vintage": 0.334,
        "why": ("RAISED hard, +0.037, and this is the largest single mover of the case headline "
                "this vintage. It is a SLOWER setting for cases, because a post-mortem "
                "confirmation carries the whole onset-to-death interval before any swab is taken. "
                "The cohort's six observed days give 158 community post-mortem confirmations among "
                "392 cases = 0.4031, against complete W48 0.3271, complete W47 0.3480, complete "
                "W46 0.3213 and complete W45 0.3099 (frame.composition). The jump is not one odd "
                "day: the daily ratio runs 0.433, 0.431, 0.409, 0.448, 0.392, 0.333, above 0.39 "
                "on five of six days. It is corrected for the missing Sunday with the one "
                "correction this repository can actually measure - on complete W48, the Mon-Sat "
                "window reads w_pm 0.3310 against the complete week's 0.3271, so a Mon-Sat window "
                "reads +0.0039 too HIGH - giving a corrected cohort reading of 0.3991. Pooling "
                "complete W48 with the corrected cohort gives 0.3595 on 872 cases. The value is "
                "then 0.7 x pooled + 0.3 x cohort, the same 70/30 rule the 2026-12-01 vintage "
                "used, = 0.3714 (frame.composition.derivation). The mechanism is visible in the "
                "laboratory line all week: North Kivu's samples taken from the dead were 28-42% "
                "positive against 10-20% on new samples from the living, and on 30 November INSP "
                "recorded 26 of the day's 40 confirmed deaths (65.0%) as community deaths with "
                "seven of Ituri's 81 admissions already in an advanced phase. Africa CDC's finding "
                "that only 11% of newly detected cases come from people already on contact lists "
                "says the same thing from the other end."),
    },
    "w_pm_conc": {
        "value": 22, "unit": "Beta concentration", "prev_vintage": 26,
        "why": ("LOOSENED from 26 to 22, undoing last week's tightening. The measurement is worse "
                "than last week's in two ways: the cohort week is six days rather than seven, so "
                "a partial-window correction has to be estimated again; and the five complete or "
                "corrected weekly readings now span 0.3099-0.3991, a range half again as wide as "
                "the 0.3099-0.3480 that justified tightening to 26. A +0.07 one-week move in a "
                "composition share should widen the band, not narrow it."),
    },

    # ---------------------------------------------------------------- case routine delay
    "case_onset_to_specimen_median_logmean": {
        "value": float(np.log(4.4)), "unit": "log days", "prev_vintage": float(np.log(4.4)),
        "why": ("Unchanged. Anchored on the NEJM correspondence's onset-to-sample median of 4.8 d "
                "(95% CrI 3.5-7.8, n = 129) and on Ebengo et al.'s onset-to-sample Weibull "
                "(shape 1.157, scale 4.859, mean 4.6 d, n = 249) for this outbreak, shaded a "
                "little below the NEJM point because both anchors are early-phase. Nothing in the "
                "cohort week moves these anchors; the week's reporting environment is carried by "
                "the regime factor and by the composition shares instead. WHO's Member State "
                "briefing deck of 20 October 2026 still titles its surveillance-timeliness slide "
                "'No improvement in delay between symptom onset and notification'."),
    },
    "case_onset_to_specimen_median_logsd": {
        "value": 0.19, "unit": "log days", "prev_vintage": 0.19,
        "why": ("Unchanged: the spread of the onset-to-specimen MEDIAN across draws, set so that "
                "the drawn median stays inside the NEJM 95% credible interval most of the time "
                "before the clip bites.")},
    "case_onset_to_specimen_median_clip": {
        "value": [3.0, 7.8], "unit": "days", "prev_vintage": [3.0, 7.8],
        "why": "Unchanged: the NEJM 95% credible interval on the median."},
    "case_onset_to_specimen_sdlog": {
        "value": [0.72, 1.05], "unit": "log, Uniform", "prev_vintage": [0.72, 1.05],
        "why": ("Unchanged; places the component mean near the NEJM onset-to-sample mean of "
                "7.4 d given the median above."),
    },
    "case_specimen_to_count_median": {
        "value": [0.55, 1.80], "unit": "days, Uniform", "prev_vintage": [0.55, 1.80],
        "why": ("Unchanged in level. The case series remains a laboratory-RESULT-date series and "
                "the identity is clean on ALL SIX observed cohort data days: the rise in the "
                "national cumulative confirmed total equals that day's published national "
                "positives exactly - 60, 58, 66, 67, 51, 90 (frame.lab_identity_check, 6/6) - and "
                "the cumulative totals INSP states in its own narrative reconcile to the series "
                "with a gap of zero on all six (frame.cum_stated_vs_series). So there is still no "
                "national AGGREGATION lag to price here, only the specimen->result step, whose "
                "week-to-week movement is carried by the regime factor."),
    },
    "case_specimen_to_count_sdlog": {
        "value": [0.55, 1.05], "unit": "log, Uniform", "prev_vintage": [0.55, 1.05],
        "why": ("Unchanged, and for a new reason. Last week the dispersion was wide because the "
                "two main provinces differed by an order of magnitude AT the cut (Ituri 28.1% "
                "pending, North Kivu about 1%). This week they agree at the cut - both essentially "
                "clear - but the same province swung from 86 and 102 samples pending on 2-3 "
                "December to three on 5 December. A step whose carry-over moves from a third to "
                "nothing inside three days needs this width whether the spread is across "
                "provinces or across days."),
    },
    "onset_to_death_median": {
        "value": [7.2, 9.6], "unit": "days, Uniform", "prev_vintage": [7.2, 9.6],
        "why": ("Unchanged, and this is the one component NOT scaled by the regime factor because "
                "it is biology, not reporting. Spans the pooled EVD onset-to-death estimate of "
                "9.3 d (95% CI 8.5-10.1) carried in data/web_research/flexible_summary.json."),
    },
    "onset_to_death_sdlog": {
        "value": [0.45, 0.75], "unit": "log, Uniform", "prev_vintage": [0.45, 0.75],
        "why": ("Unchanged, and like its median this is biology rather than reporting, so it is "
                "not scaled by the regime factor and no week's surveillance indicators should "
                "move it.")},

    # ---------------------------------------------------------------- the shared burial channel
    "death_to_pm_result_median": {
        "value": [2.05, 5.65], "unit": "days, Uniform", "prev_vintage": [2.30, 5.90],
        "why": ("SPED UP by 0.25 d on the central anchor, 4.100 -> 3.850, unwinding about 60% of "
                "last week's +0.415 d. The move is the MEDIAN of the three defensible "
                "like-for-like readings of the burial queue's Little's-law depth "
                "(frame.burial_queue_summary), which is the same kind of quantity the previous "
                "vintage applied (a pooled ABSOLUTE change, because that is what Little's law "
                "delivers) but taken as a median because the three readings disagree by a factor "
                "of fifteen: "
                "(i) ITURI-ONLY, the exact measure the 2026-12-01 vintage used, built with one "
                "identical rule on both weeks: W48 70 postponed / 87 swabbed = 0.805 d on four "
                "days (25-28 November) against W49 33/184 = 0.179 d on three days (30 November "
                "14/65, 2 December 7/71, 5 December 12/48) - a change of -0.625 d, with the "
                "mean-of-ratios reading agreeing in direction (1.746 -> 0.188 d, -89%). "
                "(ii) TWO-PROVINCE W49 against Ituri-only W48: North Kivu now publishes a "
                "postponement count on two cohort days (2 December 65 postponed / 75 swabbed, "
                "5 December 87 postponed / 78 swabbed, the swab count read off '80 burials carried "
                "out with two swab failures'), and its queue is DEEP and GROWING - 0.993 d pooled "
                "against its own W47 reading of 0.335 d. Pooling both provinces gives W49 185/337 "
                "= 0.549 d, a change of -0.256 d. "
                "(iii) TWO-PROVINCE ON BOTH WEEKS, adding North Kivu's 27 November reading (28 "
                "postponed alerts carried into the day, 79 swabbed) to W48: 98/166 = 0.590 d "
                "against W49's 0.549 d, a change of -0.041 d. "
                "The median is -0.256 d and 0.250 is applied. Taking reading (i) at face value "
                "would be wrong this week: North Kivu is now notifying about half the day's "
                "confirmations and its queue went the other way. Corroborating the direction, "
                "swab throughput across the two provinces rose from a mean of 47.7 to 86.7 bodies "
                "a day (+81.8%) on matched Mon-Sat windows "
                "(frame.swab_throughput). The half-width of the uniform (1.80 d) is unchanged."),
    },
    "death_to_pm_result_sdlog": {
        "value": [0.80, 1.38], "unit": "log, Uniform", "prev_vintage": [0.80, 1.38],
        "why": ("Unchanged, and the case for the width is stronger than ever. The two provinces "
                "that carry the burial channel now differ by a factor of FIVE in queue depth in "
                "the same week (Ituri 0.179 d, North Kivu 0.993 d), Ituri's own daily swab count "
                "ran 65, 14, 71, 11, 47, 48, Tshopo took no swab at all on 4 December and two on "
                "13 death alerts on 5 December, and Haut-Uele's one notified body on 5 December "
                "could not be reached at all. A national mixture over channels that differ by an "
                "order of magnitude in service rate needs this width; this week's news is placed "
                "in the LEVEL."),
    },

    # ---------------------------------------------------------------- death composition
    "w_cte_mean": {
        "value": 0.376, "unit": "share of deaths occurring inside a treatment centre",
        "prev_vintage": 0.368,
        "why": ("Nudged up 0.008, a marginally FASTER setting for deaths because it routes a few "
                "more of them through the same-day treatment-centre channel. Cohort reading 92 of "
                "250 = 0.3680 on six days; corrected for the missing Sunday with the W48-measured "
                "correction (complete 0.3720 against Mon-Sat 0.3616, so a Mon-Sat window reads "
                "-0.0104 too LOW) the cohort reads 0.3784. Pooling complete W48 with the corrected "
                "cohort gives 0.3752 on 500 deaths, and the same 70/30 rule gives 0.3762 "
                "(frame.composition.derivation). The daily readings remain volatile - 0.350, "
                "0.375, 0.426, 0.388, 0.355, 0.302 - and the external picture still sits lower "
                "than INSP's own split (WHO's 18 November press conference reported putting w_cte "
                "near 0.33; WHO's own week-45 split gave 0.3465 against INSP's 0.3737, while its "
                "week-46 split reproduced INSP's 0.4059 exactly), which is why it is not moved "
                "further. North Kivu's own 5 December breakdown - community 35 (39.8%), health-care "
                "establishments 41 (46.6%), treatment centres 11 (12.5%) - is a reminder that a "
                "death in a health-care establishment is not a death in a treatment centre, and "
                "that the two-way national split hides a third, intermediate channel."),
    },
    "w_cte_conc": {
        "value": 16, "unit": "Beta concentration", "prev_vintage": 17,
        "why": ("Loosened one notch, for the same reason as w_pm_conc: the cohort week is six days "
                "rather than seven, so the partial-window correction has to be estimated again. "
                "It is loosened only one notch because, unlike w_pm, the reading itself barely "
                "moved (0.372 complete W48 against 0.378 corrected W49)."),
    },
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform", "prev_vintage": [0.35, 1.00],
        "why": ("Unchanged: same-day to next-day. The community / intra-treatment-centre split "
                "closes EXACTLY against INSP's own stated day total on all six observed cohort "
                "days, and that stated day total equals the series increment on all six "
                "(frame.death_split_check, 6/6 and 6/6). A treatment-centre death is in the same "
                "day's national table."),
    },
    "cte_death_to_report_sdlog": {
        "value": [0.50, 0.95], "unit": "log, Uniform", "prev_vintage": [0.50, 0.95],
        "why": ("Unchanged. The width still has to allow the occasional treatment-centre death "
                "that misses its own day's table and lands in the next one, which a split that "
                "closes only at the level of the day total cannot rule out.")},

    # ---------------------------------------------------------------- the batch channel
    "q_cases_mean": {
        "value": 0.165, "unit": "share of the eventually-reported cohort arriving by batch",
        "prev_vintage": 0.158,
        "why": ("Nudged up again, and the reason is displacement rather than laboratory backlog. "
                "DOWN for, and stronger than last week: no new or reactivated health zone on any "
                "cohort day - INSP states that no new health zone was affected on each of "
                "30 November to 5 December and the national count stands unchanged at 69 of 178 "
                "zones and 249 of 3 104 areas on all six (frame.health_zone_events); the "
                "laboratory identity holding 6 of 6; the stated cumulative reconciling to the "
                "series with a gap of zero 6 of 6; no backlog-dump exceedance in either metric "
                "(the cohort's largest case increment, 90 on 5 December, sits below the screen's "
                "104.7, and the largest death increment, 49, below 55.7); the alert table back to "
                "seven provinces; and specimen pending essentially clear at the cut. "
                "UP for, and this is what moves it: the response lost physical reach of populations "
                "during the cohort week on a scale not previously recorded here. WHO reports fresh "
                "clashes displacing 74 000 people in North Kivu and 40 000 in Ituri, and 31 WHO "
                "staff evacuated or moved from SEVEN Ituri health zones, with contact tracing and "
                "safe burials explicitly disrupted; INSP reports the population of two Haut-Uele "
                "health areas fleeing an armed incursion on 1 December with the response searching "
                "for where its community relays and listed contacts had gone; Ituri's listed "
                "contacts fell 62% in four days; and Tshopo's sampling collapsed for a day. Cases "
                "occurring in a health zone the response cannot enter are found, if at all, "
                "retrospectively. The move is kept to +0.007 because an unknown and probably large "
                "part of that loss is NEVER-reported rather than late-reported, and never-reported "
                "cases belong to the separate under-reporting task. The still-unresolved statement "
                "that DRC suspected cases and deaths are 'temporarily excluded from the official "
                "counts pending data standardisation' is now sixteen days old with no revised "
                "figure. Upper anchor unchanged: WHO's 26 July reconciliation added 272 of 839 "
                "cases = 32.4%."),
    },
    "q_cases_conc": {
        "value": 26, "unit": "Beta concentration", "prev_vintage": 26,
        "why": ("Unchanged. The case-side batch channel still has only a handful of directly "
                "observed instances in the whole record - Yakoma entering with three "
                "pre-accumulated cases on 28 October, the one-day publication outage of "
                "2 November, the Watsa entry and Kambala reactivation of week 46, North Kivu's "
                "one-day alert-table absence in week 48 - all small, so neither narrows nor widens "
                "this prior."),
    },
    "q_deaths_mean": {
        "value": 0.214, "unit": "same, for deaths", "prev_vintage": 0.218,
        "why": ("Trimmed slightly, the first downward move this parameter has made. On SIZE, the "
                "stock of deaths that can only ever be attributed retrospectively grew more slowly "
                "than in any recent week: swab throughput across the two main provinces rose 82% "
                "(47.7 -> 86.7 bodies a day on matched windows) and Ituri's postponement queue "
                "collapsed from 0.805 d to 0.179 d. Against that, North Kivu's queue is deep and "
                "growing (87 alerts postponed at the end of the cut day, with 86 carried into it), "
                "Tshopo took no post-mortem swab at all on 4 December, and one Haut-Uele body "
                "could not be reached by the response at all on 5 December. On DELIVERY, nothing "
                "has changed at all: the Ituri harmonisation of 29 October (+314 deaths, stated "
                "national cumulative 5 372 in SitRep N°169, withdrawn the next day) has now gone "
                "THIRTY-SEVEN days without being re-applied and the series runs the "
                "pre-harmonisation path to 6 332. A new, dated and independent finding points the "
                "other way and is why the trim is only 0.004: a Preprints.org preprint of "
                "3 December 2026 measuring this outbreak's own national surveillance finds the lag "
                "between case confirmation and recorded OUTCOME lengthening from about 20 days to "
                "about 41 days between August and mid-November 2026 - a different delay from the "
                "one modelled here, but direct evidence that this system's administrative closure "
                "of records is getting slower, not faster. Reuters' satellite cemetery analysis "
                "points the same way and is again NOT used, because it concerns deaths that are "
                "probably never reported at all. Upper anchor unchanged - WHO's 26 July "
                "reconciliation added 174 of 470 deaths = 37.0%."),
    },
    "q_deaths_conc": {
        "value": 17, "unit": "Beta concentration", "prev_vintage": 17,
        "why": ("Unchanged and still wide. Five weeks of follow-up have shown this channel publish "
                "a large jump, withdraw it and then do nothing for thirty-seven days, while the "
                "stock of never-swabbed deaths it would have to clear kept moving in both "
                "directions by province. A distribution that must cover both 'nothing at all' and "
                "'a 314-death exercise' belongs wide."),
    },
    "H_cases": {
        "value": [0.27, 0.27, 0.17, 0.10, 0.19], "scale": 13,
        "prev_vintage": [0.26, 0.26, 0.17, 0.11, 0.20],
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("Shifted 0.02 back INTO +1 and +2, i.e. two thirds of last week's 0.03 move out of "
                "them is reversed. The condition that justified that move has gone on the "
                "laboratory side: the epicentre ended the cohort week with NO samples left "
                "unanalysed (253 received, 253 tested on 5 December) against 65 of 231 a week "
                "earlier, North Kivu at three of 294, no Ituri laboratory suspended, and the alert "
                "table back to seven provinces. It is not reversed in full because the reasons to "
                "be slow have moved rather than disappeared: Haut-Uele is still at three of 13 "
                "laboratories, Nord-Ubangi still cannot confirm for want of kits and reagents, and "
                "cases occurring in the seven Ituri health zones WHO's staff were evacuated from, "
                "or among the 114 000 newly displaced, cannot reach a laboratory on any "
                "timetable."),
    },
    "H_deaths": {
        "value": [0.13, 0.17, 0.19, 0.14, 0.37], "scale": 12,
        "prev_vintage": [0.11, 0.17, 0.19, 0.14, 0.39],
        "unit": "same, for deaths",
        "why": ("0.02 moved out of >+4 into +1, reversing last week's 0.02 into it. The physical "
                "post-mortem route sped up measurably - 82% more bodies swabbed a day across the "
                "two main provinces, Ituri's queue down four fifths - and a body that is swabbed "
                "is confirmed on a laboratory's timetable rather than an administrator's. The "
                "mass stays heavily beyond +4 - 0.37 against 0.19 for cases - because a death that "
                "is never swabbed can only ever enter by administrative reconciliation, the one "
                "such exercise on record is thirty-seven days silent, and the one new quantified "
                "finding about this system's administrative lags says they are lengthening (about "
                "20 days to about 41 days from case confirmation to recorded outcome, August to "
                "mid-November 2026)."),
    },
}

# =====================================================================
# helpers
# =====================================================================
def beta_from_mean_conc(rng, mean, conc, size):
    return rng.beta(mean * conc, (1.0 - mean) * conc, size=size)


def fenton_wilkinson(mu1, s1, mu2, s2):
    """Lognormal approximation to the sum of two independent lognormals (Fenton 1960 /
    Wilkinson moment matching).  Keeps each component unimodal in delay and effectively zero
    at a maximum delay, as van de Kassteele et al. (2019) require of a nowcast delay density."""
    m = np.exp(mu1 + 0.5 * s1 ** 2) + np.exp(mu2 + 0.5 * s2 ** 2)
    v = ((np.exp(s1 ** 2) - 1.0) * np.exp(2 * mu1 + s1 ** 2) +
         (np.exp(s2 ** 2) - 1.0) * np.exp(2 * mu2 + s2 ** 2))
    s2_ = np.log1p(v / m ** 2)
    return np.log(m) - 0.5 * s2_, np.sqrt(s2_)


def lncdf_vec(t, mu, s):
    """P(delay <= t) for a lognormal, t a per-draw VECTOR; zero wherever t <= 0."""
    t = np.asarray(t, dtype=float)
    out = np.zeros_like(mu)
    pos = t > 0
    if np.any(pos):
        out[pos] = ncdf((np.log(t[pos]) - mu[pos]) / s[pos])
    return out


def lncdf(t, mu, s):
    """Scalar-t version, used by the calibration grid."""
    if t <= 0:
        return np.zeros_like(mu)
    return ncdf((np.log(t) - mu) / s)


# =====================================================================
# one chunk of draws
# =====================================================================
def draw_chunk(rng, n, P=None, cut0_fixed=None):
    P = P or {k: v.get("value") for k, v in PARAMS.items()}

    # ---- the cut sequence: one per draw (see PARAMS['cut0_offset_days'])
    if cut0_fixed is not None:
        cut0 = np.full(n, float(cut0_fixed))
    else:
        plus = rng.random(n) < P["cut0_plus1_prob"]
        cut0 = np.where(plus, P["cut0_offset_days"] + 1.0, float(P["cut0_offset_days"]))

    # system-wide timeliness regime (reporting side only)
    g = np.exp(rng.normal(P["regime_log_mean"], P["regime_log_sd"], n))
    g = np.clip(g, P["regime_clip"][0], P["regime_clip"][1])

    # occurrence-day weights, exp(r*u) normalised, u = 0 (Mon) .. 6 (Sun)
    r = rng.normal(P["occurrence_tilt_r_mean"], P["occurrence_tilt_r_sd"], n)[:, None]
    u = np.arange(7)[None, :]
    w_u = np.exp(r * u)
    w_u = w_u / w_u.sum(axis=1, keepdims=True)

    # shared physical channel: death -> post-mortem result
    pm_med = rng.uniform(*P["death_to_pm_result_median"], n) * g
    pm_s = rng.uniform(*P["death_to_pm_result_sdlog"], n)
    pm_mu = np.log(pm_med)

    # ---------------- CASES ----------------
    s1_med = np.exp(rng.normal(P["case_onset_to_specimen_median_logmean"],
                               P["case_onset_to_specimen_median_logsd"], n))
    s1_med = np.clip(s1_med, *P["case_onset_to_specimen_median_clip"]) * g
    s1_s = rng.uniform(*P["case_onset_to_specimen_sdlog"], n)
    s2_med = rng.uniform(*P["case_specimen_to_count_median"], n) * g
    s2_s = rng.uniform(*P["case_specimen_to_count_sdlog"], n)
    live_mu, live_s = fenton_wilkinson(np.log(s1_med), s1_s, np.log(s2_med), s2_s)

    od_med = rng.uniform(*P["onset_to_death_median"], n)          # biology: NOT scaled by g
    od_s = rng.uniform(*P["onset_to_death_sdlog"], n)
    pmc_mu, pmc_s = fenton_wilkinson(np.log(od_med), od_s, pm_mu, pm_s)

    w_pm = beta_from_mean_conc(rng, P["w_pm_mean"], P["w_pm_conc"], n)

    # ---------------- DEATHS ----------------
    cte_med = rng.uniform(*P["cte_death_to_report_median"], n) * g
    cte_s = rng.uniform(*P["cte_death_to_report_sdlog"], n)
    cte_mu = np.log(cte_med)
    w_cte = beta_from_mean_conc(rng, P["w_cte_mean"], P["w_cte_conc"], n)

    # ---------------- batch channel ----------------
    q_c = (beta_from_mean_conc(rng, P["q_cases_mean"], P["q_cases_conc"], n)
           if P["q_cases_mean"] > 0 else np.zeros(n))
    q_d = (beta_from_mean_conc(rng, P["q_deaths_mean"], P["q_deaths_conc"], n)
           if P["q_deaths_mean"] > 0 else np.zeros(n))
    Hc = rng.dirichlet(np.array(P["H_cases"]) * PARAMS["H_cases"]["scale"], n)
    Hd = rng.dirichlet(np.array(P["H_deaths"]) * PARAMS["H_deaths"]["scale"], n)
    Hc_cum = np.cumsum(Hc[:, :4], axis=1)
    Hd_cum = np.cumsum(Hd[:, :4], axis=1)

    out = {}
    for metric in ("cases", "deaths"):
        p = np.zeros((n, 5))
        for k in range(5):
            acc = np.zeros(n)
            for j in range(7):
                t = cut0 + 7 * k - j + 0.5        # Park et al. continuity correction
                if metric == "cases":
                    F = ((1.0 - w_pm) * lncdf_vec(t, live_mu, live_s)
                         + w_pm * lncdf_vec(t, pmc_mu, pmc_s))
                else:
                    F = (w_cte * lncdf_vec(t, cte_mu, cte_s)
                         + (1.0 - w_cte) * lncdf_vec(t, pm_mu, pm_s))
                acc += w_u[:, j] * F
            q = q_c if metric == "cases" else q_d
            Hcum = np.zeros(n) if k == 0 else (Hc_cum if metric == "cases" else Hd_cum)[:, k - 1]
            p[:, k] = (1.0 - q) * acc + q * Hcum
        out[metric] = p

    diag = {"g": g, "w_pm": w_pm, "w_cte": w_cte, "q_cases": q_c, "q_deaths": q_d,
            "live_mu": live_mu, "live_s": live_s, "pmc_mu": pmc_mu, "pmc_s": pmc_s,
            "cte_mu": cte_mu, "cte_s": cte_s, "pm_mu": pm_mu, "pm_s": pm_s,
            "s1_med": s1_med, "Hc": Hc, "Hd": Hd, "r": r[:, 0], "cut0": cut0}
    return out, diag


def run(n_draws=N_DRAWS, seed=SEED, P=None, cut0_fixed=None, keep_diag=True):
    rng = np.random.default_rng(seed)
    acc = {m: [] for m in ("cases", "deaths")}
    D = []
    done = 0
    while done < n_draws:
        n = min(CHUNK, n_draws - done)
        o, d = draw_chunk(rng, n, P=P, cut0_fixed=cut0_fixed)
        for m in acc:
            acc[m].append(o[m])
        if keep_diag:
            D.append(d)
        done += n
    return {m: np.vstack(v) for m, v in acc.items()}, D


def deliverables(P_mat):
    """Per-draw deliverable quantities.  Coherence is exact by construction."""
    res = {}
    for m, p in P_mat.items():
        assert np.all(p >= -1e-12) and np.all(p <= 1 + 1e-12), m
        p = np.clip(p, 0.0, 1.0)
        p = np.maximum.accumulate(p, axis=1)
        unrep = 1.0 - p[:, 0]
        late = np.diff(p, axis=1)
        still = 1.0 - p[:, 1:]
        assert np.allclose(unrep, late.sum(axis=1) + still[:, 3], atol=1e-9)
        for k in range(4):
            assert np.allclose(still[:, k], unrep - late[:, :k + 1].sum(axis=1), atol=1e-9)
        assert np.all(np.diff(still, axis=1) <= 1e-9)
        assert np.all(still[:, 0] <= unrep + 1e-9)
        res[m] = {"p": p, "unreported_this_week": unrep, "late": late, "still": still}
    return res


# =====================================================================
def main():
    frame = json.load(open(FRAME_PATH, encoding="utf-8"))
    fr = frame["frame"]

    assert fr["cut0_offset_days"] == PARAMS["cut0_offset_days"]["value"], \
        "frame and model disagree on cut_0"
    assert fr["cut0_dataday_reading_offset_days"] == PARAMS["cut0_offset_days"]["value"] + 1, \
        "the data-day cut is not exactly one day later; the mixture is mis-specified"
    assert frame["insp_publication_lag"]["cut0_published_on_or_before_week_end"], \
        "the cut data day's SitRep was not published on or before current_week_ending"
    assert frame["insp_publication_lag"]["cut0_data_day_observed_in_series"], \
        "the cut data day is not observed in the series"
    assert frame["insp_publication_lag"]["anchor_equals_cut0_data_day"], \
        "anchor_date and the cut data day have diverged; the cut would have to be assumed"
    assert frame["insp_publication_lag"]["corpus_boundary_equals_week_end"], \
        "the corpus boundary is no longer 'published on or before current_week_ending'"
    assert not frame["insp_publication_lag"]["dataday_reading_row_observed"], \
        "the cohort Sunday IS in the series; cut0_plus1_prob should be raised, not lowered"
    assert fr["anchor_is_cohort_saturday"], \
        "the anchor is not the cohort Saturday; the cut mixture is mis-specified"
    assert fr["cohort_days_missing"] == ["2026-12-06"], fr["cohort_days_missing"]
    assert fr["current_week_ending_is_sunday"]
    # the regime scorecard must sum EXACTLY to the parameter it justifies
    sc = sum(PARAMS["regime_log_mean"]["scorecard"].values())
    assert abs(sc - PARAMS["regime_log_mean"]["value"]) < 1e-12, (sc, PARAMS["regime_log_mean"]["value"])
    # the burial-queue move must equal the median of the three like-for-like readings, +/- 0.02 d
    med_read = frame["burial_queue_summary"]["median_reading_days"]
    prev_c = sum(PARAMS["death_to_pm_result_median"]["prev_vintage"]) / 2.0
    now_c = sum(PARAMS["death_to_pm_result_median"]["value"]) / 2.0
    assert abs((now_c - prev_c) - med_read) < 0.02, (now_c - prev_c, med_read)
    # the composition means must equal the frame's 70/30 derivation to 0.002
    assert abs(PARAMS["w_pm_mean"]["value"] - frame["composition"]["derivation"]["implied_w_pm_mean"]) < 0.002
    assert abs(PARAMS["w_cte_mean"]["value"] - frame["composition"]["derivation"]["implied_w_cte_mean"]) < 0.002

    P_mat, D = run()
    res = deliverables(P_mat)

    rows = []
    for metric in ("cases", "deaths"):
        R = res[metric]
        blocks = [("unreported_this_week", 0, R["unreported_this_week"][:, None]),
                  ("late_report_fraction", 1, R["late"]),
                  ("still_unreported_fraction", 1, R["still"])]
        for quantity, kstart, arr in blocks:
            for col in range(arr.shape[1]):
                k = kstart + col if quantity != "unreported_this_week" else 0
                qs = np.percentile(arr[:, col], PCTS)
                qs = np.maximum.accumulate(qs)          # enforce ascending order exactly
                hwe = (date.fromisoformat(fr["current_week_ending"]) + timedelta(days=7 * k))
                rows.append([
                    frame["meta"]["forecast_date"], fr["anchor_date"], fr["current_week_ending"],
                    "DRC", metric, quantity,
                    ("0" if quantity == "unreported_this_week" else "+%d" % k),
                    hwe.isoformat(),
                ] + ["%.3f" % min(max(v, 0.0), 1.0) for v in qs])

    order = {"unreported_this_week": 0, "late_report_fraction": 1, "still_unreported_fraction": 2}
    rows.sort(key=lambda r: (0 if r[4] == "cases" else 1, order[r[5]],
                             0 if r[6] == "0" else int(r[6][1:])))

    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(HEADER)
        w.writerows(rows)

    # ---------------- diagnostics ----------------
    def med(a):
        return float(np.median(a))

    g = np.concatenate([d["g"] for d in D])
    cut0 = np.concatenate([d["cut0"] for d in D])
    diag = {
        "meta": {"n_draws": N_DRAWS, "seed": SEED,
                 "frame": os.path.relpath(FRAME_PATH, REPO),
                 "csv": os.path.relpath(CSV_PATH, REPO),
                 "numpy": np.__version__, "scipy": "absent on this image"},
        "cut0_mixture": {"base": PARAMS["cut0_offset_days"]["value"],
                         "plus1_prob_target": PARAMS["cut0_plus1_prob"]["value"],
                         "plus1_prob_realised": float(np.mean(cut0 > PARAMS["cut0_offset_days"]["value"])),
                         "cuts_days_after_cohort_monday_base":
                             {k: PARAMS["cut0_offset_days"]["value"] + 7 * k for k in range(5)}},
        "p_k_medians": {m: [med(res[m]["p"][:, k]) for k in range(5)] for m in res},
        "conditional_weekly_delay_pmf_medians": {
            m: {"lag0": med(res[m]["p"][:, 0]),
                "+1": med(res[m]["late"][:, 0]), "+2": med(res[m]["late"][:, 1]),
                "+3": med(res[m]["late"][:, 2]), "+4": med(res[m]["late"][:, 3]),
                ">+4": med(res[m]["still"][:, 3])} for m in res},
        "headline": {m: {"unreported_this_week_median": med(res[m]["unreported_this_week"]),
                         "unreported_this_week_90pct": [
                             float(np.percentile(res[m]["unreported_this_week"], 5)),
                             float(np.percentile(res[m]["unreported_this_week"], 95))],
                         "still_plus4_median": med(res[m]["still"][:, 3]),
                         "still_plus4_90pct": [float(np.percentile(res[m]["still"][:, 3], 5)),
                                               float(np.percentile(res[m]["still"][:, 3], 95))]}
                     for m in res},
        "median_identity_residuals": {
            m: {"sum_late_plus_still4_minus_unreported":
                med(res[m]["late"][:, 0]) + med(res[m]["late"][:, 1]) + med(res[m]["late"][:, 2])
                + med(res[m]["late"][:, 3]) + med(res[m]["still"][:, 3])
                - med(res[m]["unreported_this_week"])} for m in res},
        "regime_multiplier": {"median": med(g),
                              "p05": float(np.percentile(g, 5)),
                              "p95": float(np.percentile(g, 95))},
        "calibration": {},
        "params": {k: {kk: vv for kk, vv in v.items()} for k, v in PARAMS.items()},
    }

    # marginal delay CDFs and calibration anchors
    cat = lambda key: np.concatenate([d[key] for d in D])
    live_mu, live_s = cat("live_mu"), cat("live_s")
    pmc_mu, pmc_s = cat("pmc_mu"), cat("pmc_s")
    cte_mu, cte_s = cat("cte_mu"), cat("cte_s")
    pm_mu, pm_s = cat("pm_mu"), cat("pm_s")
    w_pm, w_cte, s1 = cat("w_pm"), cat("w_cte"), cat("s1_med")

    grid = [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5, 10.5, 12.5, 14.5, 17.5, 21.5, 28.5, 35.5]
    Fc, Fd = [], []
    for t in grid:
        Fc.append(float(np.mean((1 - w_pm) * lncdf(t, live_mu, live_s)
                                + w_pm * lncdf(t, pmc_mu, pmc_s))))
        Fd.append(float(np.mean(w_cte * lncdf(t, cte_mu, cte_s)
                                + (1 - w_cte) * lncdf(t, pm_mu, pm_s))))
    diag["marginal_delay_cdf"] = {"t_days": grid, "cases": Fc, "deaths": Fd}

    def marg_median(F):
        for i in range(1, len(grid)):
            if F[i] >= 0.5:
                t0, t1, f0, f1 = grid[i - 1], grid[i], F[i - 1], F[i]
                return float(t0 + (0.5 - f0) * (t1 - t0) / (f1 - f0))
        return None

    # Ebengo et al. Gamma(5.335, rate 0.620): the one direct onset->REPORT measurement here
    eb = [float(gammainc_lower(np.array([5.335]), np.array([0.620 * t]))[0]) for t in grid]
    diag["calibration"] = {
        "living_channel_onset_to_specimen_median_days": med(s1),
        "nejm_onset_to_sample_median_point_and_cri": [4.8, 3.5, 7.8],
        "case_marginal_delay_median_days": marg_median(Fc),
        "death_marginal_delay_median_days": marg_median(Fd),
        "ebengo_gamma_mean_days": 5.335 / 0.620,
        "ebengo_gamma_cdf_on_grid": eb,
        "case_cdf_minus_ebengo_on_grid": [a - b for a, b in zip(Fc, eb)],
        "external_delay_range_days": {"epiforecasts_isiro_implied_mean": 4.0,
                                      "akhmetzhanov_north_kivu_mean": 11.6,
                                      "tariq_terminal_mean": 11.9},
    }

    # ---- pure-cut re-runs: the two conventions on their own, plus the anchor-literal reading the
    # previous vintage had to carry.  These are what the hand-check compares against (a mixture's
    # median is not the mixture of medians) and what the note publishes as the cut0_* scenarios.
    diag["pure_cut_runs"] = {}
    for c in (5, 6):
        pm_, _ = run(n_draws=120_000, seed=SEED + 101, cut0_fixed=c, keep_diag=False)
        rr = deliverables(pm_)
        diag["pure_cut_runs"]["cut0_%d" % c] = {
            m: {"p_k_medians": [med(rr[m]["p"][:, k]) for k in range(5)],
                "unreported_this_week_median": med(rr[m]["unreported_this_week"]),
                "unreported_this_week_90pct": [
                    float(np.percentile(rr[m]["unreported_this_week"], 5)),
                    float(np.percentile(rr[m]["unreported_this_week"], 95))],
                "still_plus4_median": med(rr[m]["still"][:, 3])}
            for m in ("cases", "deaths")}

    with open(DIAG_PATH, "w", encoding="utf-8") as fh:
        json.dump(diag, fh, indent=1, ensure_ascii=False)

    print("CSV  ->", os.path.relpath(CSV_PATH, REPO), "(%d rows)" % len(rows))
    print("DIAG ->", os.path.relpath(DIAG_PATH, REPO))
    for m in ("cases", "deaths"):
        h = diag["headline"][m]
        pmf = diag["conditional_weekly_delay_pmf_medians"][m]
        print("%-6s unreported_this_week %.3f (90%% %.3f-%.3f)  still_+4 %.3f (%.3f-%.3f)"
              % (m, h["unreported_this_week_median"], h["unreported_this_week_90pct"][0],
                 h["unreported_this_week_90pct"][1], h["still_plus4_median"],
                 h["still_plus4_90pct"][0], h["still_plus4_90pct"][1]))
        print("       pmf lag0 %.3f +1 %.3f +2 %.3f +3 %.3f +4 %.3f >+4 %.3f"
              % (pmf["lag0"], pmf["+1"], pmf["+2"], pmf["+3"], pmf["+4"], pmf[">+4"]))
    print("case marginal delay median %.2f d ; death %.2f d ; regime x%.3f ; cut0>base share %.4f"
          % (diag["calibration"]["case_marginal_delay_median_days"],
             diag["calibration"]["death_marginal_delay_median_days"],
             diag["regime_multiplier"]["median"],
             diag["cut0_mixture"]["plus1_prob_realised"]))
    for c in ("cut0_5", "cut0_6"):
        r_ = diag["pure_cut_runs"][c]
        print("  %-7s cases %.3f / %.3f   deaths %.3f / %.3f"
              % (c, r_["cases"]["unreported_this_week_median"], r_["cases"]["still_plus4_median"],
                 r_["deaths"]["unreported_this_week_median"], r_["deaths"]["still_plus4_median"]))


if __name__ == "__main__":
    main()
