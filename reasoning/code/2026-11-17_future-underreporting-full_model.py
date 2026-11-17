#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the 2026 Bundibugyo
outbreak in DRC.  Vintage 2026-11-17; cohort = ISO week 2026-W46 (Mon 2026-11-09 - Sun 2026-11-15).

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

The coherence identities hold EXACTLY on every draw; the published numbers are marginal quantiles
of that joint distribution, so the identities hold only approximately for the medians.

Every judgement call is a named entry of PARAMS carrying its justification and its 2026-11-10
value.  Every observed current-outbreak number comes from the frame JSON, which is built from
in-repo files only.

SciPy is absent on this image: the normal CDF (Hart/West rational approximation) and the
regularised lower incomplete gamma (Numerical-Recipes series / continued fraction) are implemented
in NumPy below and checked against closed-form values in the self-check script.

Safety boundary: population-level surveillance and reporting-delay statistics only.  No
laboratory, diagnostic, clinical or other operational-protocol content is used anywhere.

Run:  /usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_model.py
"""
import csv
import json
import os
from datetime import date, timedelta

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CODE = os.path.join(REPO, "reasoning", "code")
FRAME_PATH = os.path.join(CODE, "2026-11-17_future-underreporting-full_frame.json")
DIAG_PATH = os.path.join(CODE, "2026-11-17_future-underreporting-full_diagnostics.json")
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-17_full.csv")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

# central 10..90% intervals -> percentile levels, ascending
PCTS = ([5, 10, 15, 20, 25, 30, 35, 40, 45] + [50] + [55, 60, 65, 70, 75, 80, 85, 90, 95])

N_DRAWS = 400_000
SEED = 20261117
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
    r[~small] = e[~small] / (zl + 1.0 / (zl + 2.0 / (zl + 3.0 / (zl + 4.0 / (zl + 0.65)))) ) \
        / 2.506628274631
    out[m] = r

    return np.where(x > 0.0, 1.0 - out, out)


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


def _lgamma(a):
    return np.vectorize(__import__("math").lgamma)(np.asarray(a, dtype=float))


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
# PARAMS - every judgement call, with its justification and its 2026-11-10 value
# =====================================================================
PARAMS = {
    # ---------------------------------------------------------------- occurrence tilt
    "occurrence_tilt_r_mean": {
        "value": 0.000, "unit": "log per day", "prev_vintage": -0.010,
        "why": ("RAISED TO FLAT. The two like-for-like Mon->Sat readings have RE-DIVERGED and now "
                "point in opposite directions: cases 388 -> 386 = log -0.00074/day (essentially "
                "flat) and deaths 197 -> 214 = log +0.01182/day "
                "(frame.occurrence_tilt_readings), a gap of 0.0126/day against 0.0063/day a week "
                "ago. Their midpoint is +0.0055/day. Pulling the other way, the first COMPLETE "
                "comparison of the two preceding weeks is negative on both metrics: W45 458 / 228 "
                "against W44 472 / 239, i.e. -0.00430/day and -0.00673/day "
                "(frame.occurrence_tilt_readings.complete_week_*). 0.000 is the compromise "
                "between a positive partial-week midpoint and a negative complete-week reading, "
                "and it is also the value the epiforecasts latest-growth-rate posterior straddles "
                "(-0.002 to 0.006 per day at 30%, data to 1 November; "
                "data/web_research/flexible_summary.json)."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.024, "unit": "log per day", "prev_vintage": 0.022,
        "why": ("WIDENED because the two metric-specific readings have re-diverged to 0.0126/day "
                "and now straddle zero in opposite directions, so the central value is less well "
                "determined than a week ago. The sd still covers both readings inside about one "
                "standard deviation and keeps a clearly declining week inside the 70% interval."),
    },

    # ---------------------------------------------------------------- timeliness regime
    "regime_log_mean": {
        "value": 0.010, "unit": "log multiplier on reporting-side medians", "prev_vintage": 0.020,
        "scorecard": {
            "testing_throughput_and_positivity": -0.020,
            "alert_table_and_investigation": +0.012,
            "contact_followup_base": +0.008,
            "publication_outage": 0.000,
            "security_and_stoppage": +0.010,
        },
        "why": ("HALVED, on the largest measured timeliness improvement of any vintage set against "
                "a visibly degrading reporting base. The scorecard, like-for-like Tue->Sat because "
                "the cohort Monday carries no published sample line: "
                "(a) TESTING -0.020 - samples analysed per day 460.0 -> 594.2 (+29.2%) with pooled "
                "positivity 13.65% -> 11.24% (-2.41 pt) (frame.testing.like_for_like_TueSat). "
                "More throughput at lower yield is unambiguously faster confirmation. The charge "
                "is sized, not guessed: if the laboratory step scaled inversely with throughput, "
                "a +29.2% rise would cut it by about 22% in log terms (ln 1.292 = 0.256), and the "
                "laboratory step (specimen->count, median about 1.2 d) is roughly 15% of the "
                "case marginal delay of about 8 d, giving about -0.033 on a whole-delay "
                "multiplier. It is cut to -0.020 because the published denominators now "
                "explicitly include control re-samples and follow-up tests as well as new "
                "suspects (Ituri 10 November: 18.3% among new suspects, 13.8% among re-samples, "
                "23.0% among follow-up tests; North Kivu 13 November: 78 new, 35 control "
                "re-samples and 37 from deaths), and because INSP states the national sample "
                "totals cover only the laboratories that transmitted their data, so part of the "
                "rise is re-testing and part is coverage. The direction is also the one the "
                "Research Square preprint of 10 November 2026 measures over the outbreak's first "
                "three months (laboratory throughput IRR 1.56 per 30 days). "
                "(b) ALERT TABLE AND INVESTIGATION +0.012 - held at last week's charge, for a "
                "different reason. The uninvestigated-suspect count that drove last week's charge "
                "is NOT PUBLISHED AT ALL in the cohort week; what is published is the alert "
                "table shrinking - seven of eight provinces on 10 and 13 November, six of eight "
                "on 11, 12 and 14 November, with Haut-Uele's alert indicators 'not available' on "
                "11 November and carried as zero on 12 November although the province transmitted "
                "its contact data the same day, and Nord-Ubangi's carried as zero on 14 November "
                "although it reported 154 contacts followed at 100% - plus an isolation cascade "
                "still losing about half its investigated suspects (306 of 562 transferred on "
                "10 November, 267 of 522 on 11 November, 210 of 349 on 12 November) and a "
                "point-of-entry table that does not reconcile with its own narrative on "
                "14 November (23 living alerts and 14 bodies in the Ituri narrative against five "
                "and three in the indicator table). "
                "(c) CONTACT FOLLOW-UP BASE +0.008 - the RATE improved (79.7, 85.5, 80.9, 82.6, "
                "83.8, 83.1 on 9-14 November, mean 82.6%, against 81.2% over the published "
                "Mon-Sat of week 45) but the BASE collapsed: contacts under follow-up ran 33 900, "
                "36 863, 38 645, 36 990, 33 828 and then 25 864 on 14 November, a loss of 7 964 "
                "(23.5%) in one day driven by Ituri falling 11 510 -> 5 298 (-54%), across five "
                "or six reporting provinces that change from day to day, INSP itself stating the "
                "published rates 'are not comparable between the two days'. A rising rate on a "
                "collapsing denominator is a reporting-integrity signal, not an improvement, so "
                "this is charged slightly higher than last week's +0.006. "
                "(d) PUBLICATION 0.000 - down from +0.006. There is NO publication gap this week: "
                "INSP reports N°179-N°184 exist for all six cohort data days 9-14 November, each "
                "published the following day, and the pharma summary's own wording confirms the "
                "convention through 'for 14 November 2026 (reported 15 November 2026)' "
                "(frame.publication_convention_pharma). "
                "(e) SECURITY AND STOPPAGE +0.010 - up from +0.004 and the week's clearest "
                "deterioration. An entire province's laboratory is down at the cut: INSP reports "
                "18 Yakoma samples pending on 12 and 13 November, then on 14 November that the "
                "Yakoma laboratory 'remains non-operational, which blocks the analysis of 51 "
                "pending samples' and that no sample at all could be taken in Nord-Ubangi that "
                "day (frame.lab_pending_counts). Tshopo carries a stock-out of buffer reagent and "
                "a near stock-out of diesel for its generator; Bas-Uele sent no sample to the "
                "Isiro laboratory on 14 November; a health centre was burned at Lolwa and the "
                "response suspended at Fataki after militia clashes in Ituri on 8 November "
                "(data/web_research/other_findings_summary.json); the Kasenyi treatment-centre "
                "staff were on strike for non-payment on 8-9 November and Tshopo's public-agent "
                "strike continued. Sum = +0.010."),
    },
    "regime_log_sd": {
        "value": 0.150, "unit": "log", "prev_vintage": 0.150,
        "why": ("Unchanged. It spans roughly a 0.81x-1.32x range on the reporting-side medians at "
                "90%, which is the honest width for a regime read off alert, investigation, "
                "testing and burial indicators rather than from measured turnaround times, and "
                "this week the indicators again point in opposite directions - the laboratory "
                "faster by 29%, the burial channel slower by 64%, the contact base down 23.5%."),
    },
    "regime_clip": {
        "value": [0.68, 1.50], "unit": "multiplier", "prev_vintage": [0.68, 1.50],
        "why": ("Unchanged; keeps the regime multiplier inside a physically sensible range, so "
                "that no draw can make reporting faster than a third again or slower than half "
                "again relative to the anchored component medians."),
    },

    # ---------------------------------------------------------------- case composition
    "w_pm_mean": {
        "value": 0.318, "unit": "share of confirmations that are community post-mortem",
        "prev_vintage": 0.312,
        "why": ("RAISED SLIGHTLY: the three-week downtrend stopped. Measured shares are complete "
                "W43 0.3552, complete W44 0.3305, complete W45 0.3099 and the cohort week's "
                "Mon-Sat 0.3212 (frame.composition). The partial-week correction for this share "
                "is now measured TWICE on matched windows and is essentially nil both times: "
                "-0.0008 for W44 and +0.0010 for W45 (frame.composition.sunday_correction_w_pm), "
                "confirming the correction this pipeline made a week ago and refuting the +0.0140 "
                "single W43 reading it discarded. So the cohort-week value needs no correction: "
                "0.321. Pooled complete-W45 + cohort week gives 0.3156. 0.318 sits between them. "
                "Higher w_pm routes more cases through the slow post-mortem channel, so this is a "
                "SLOWER setting for cases - and it is the mechanically coherent companion of the "
                "higher w_cte below, because both reflect post-mortem ascertainment failing in "
                "the weaker provinces while the epicentre keeps swabbing."),
    },
    "w_pm_conc": {
        "value": 25, "unit": "Beta concentration", "prev_vintage": 22,
        "why": ("Narrowed back: the cohort-week reading rests on SIX published days this week "
                "(9-14 November) rather than five, there being no publication gap."),
    },

    # ---------------------------------------------------------------- case routine delay
    "case_onset_to_specimen_median_logmean": {
        "value": float(np.log(4.4)), "unit": "log days", "prev_vintage": float(np.log(4.4)),
        "why": ("Unchanged. Anchored on the NEJM correspondence's onset-to-sample median of 4.8 d "
                "(95% CrI 3.5-7.8, n = 129) and on Ebengo et al.'s onset-to-sample Weibull "
                "(shape 1.157, scale 4.859, mean 4.6 d, n = 249) for this outbreak, shaded a "
                "little below the NEJM point because both anchors are early-phase. Nothing in the "
                "cohort week moves these anchors; the week's own reporting environment is carried "
                "by the regime factor instead."),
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
        "why": ("Unchanged in level. The case series remains a laboratory-RESULT-date series: on "
                "all SIX cohort data days the rise in the national cumulative confirmed total "
                "equals that day's published national positives exactly - 52, 72, 83, 57, 62, 60 "
                "(frame.lab_identity_check, 6/6, against 2/2 clean days a week ago). So there is "
                "still no national AGGREGATION lag to price here, only the specimen->result step. "
                "The week's 29% throughput rise is carried by the regime factor, which multiplies "
                "this median, rather than by moving the anchor."),
    },
    "case_specimen_to_count_sdlog": {
        "value": [0.55, 1.05], "unit": "log, Uniform", "prev_vintage": [0.50, 0.95],
        "why": ("WIDENED, on the first DIRECT measurements of specimen-side right-truncation in "
                "this repository and on how far apart they are. INSP reports that on 12 November "
                "three of North Kivu's 309 samples of the day were still being processed (1.0%) "
                "and on 14 November - the anchor day itself - that 118 of its 250 were (47.2%) "
                "(frame.lab_pending_counts), while Nord-Ubangi's Yakoma laboratory held 18 "
                "pending samples on 12 and 13 November and 51 on 14 November with no sample taken "
                "at all. A step whose same-day carry-over moves between 1% and 47% within two "
                "days is more dispersed than last week's width allowed; the central level is not "
                "moved, because these counts are of samples of the day rather than turnaround "
                "times and cannot calibrate a median."),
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
        "value": [2.00, 5.00], "unit": "days, Uniform", "prev_vintage": [1.85, 4.60],
        "why": ("SLOWED, reversing last week's cut and then some, because the physical queue "
                "measurably lengthened while throughput fell. Little's law on the cohort days "
                "where both main provinces publish postponements and swabs: 11 November "
                "(14 + 29) postponed / (58 + 7) swabbed = 0.662 d, 12 November (14 + 16) / "
                "(38 + 57) = 0.316 d and 13 November (16 + 15) / (23 + 49) = 0.431 d, mean "
                "0.469 d, against 0.227 d and 0.347 d (mean 0.287 d) a week ago - the same "
                "parser reproduces both of last week's figures exactly "
                "(frame.burial_queue_summary), so this is a like-for-like +63.5%. Swabbing "
                "throughput fell at the same time: 102, 83, 67, 98, 94, 116 bodies a day Mon-Sat "
                "across the reporting provinces, mean 93.3, against 133.0 on the previous week's "
                "readable days, -29.8% (frame.swab_throughput_summary). The central anchor "
                "therefore moves 3.225 -> 3.500 d (+8.5%), of which the regime unwind returns "
                "about -1.0%. The move is deliberately smaller than the queue measurement alone "
                "would justify, because the queue is measured on only three days and because "
                "part of what looks like a longer queue is really a stoppage priced in q_deaths "
                "instead: Tshopo swabbed NO body on 9, 11, 12 and 13 November and left five "
                "unswabbed on 14 November, and Bas-Uele carried out no safe and dignified burial "
                "at all on any cohort day although it swabbed 22 bodies on each of 13 and "
                "14 November."),
    },
    "death_to_pm_result_sdlog": {
        "value": [0.75, 1.28], "unit": "log, Uniform", "prev_vintage": [0.72, 1.20],
        "why": ("WIDENED. The provinces have pulled further apart inside one week: Ituri still "
                "completes 59-83% of its burial alerts and swabbed 44 bodies on the anchor day, "
                "North Kivu swung from 67 swabs on 10 November to SEVEN on 11 November and back "
                "to 50 on 14 November, Haut-Uele manages two to 13 a day, and Tshopo is at zero "
                "on four of six cohort days. One national mixture over channels that differ by "
                "an order of magnitude in service rate needs more dispersion, not less."),
    },

    # ---------------------------------------------------------------- death composition
    "w_cte_mean": {
        "value": 0.382, "unit": "share of deaths occurring inside a treatment centre",
        "prev_vintage": 0.354,
        "why": ("RAISED, the largest single parameter move of this vintage, and the mechanism "
                "matters. The cohort-week Mon-Sat reading is 90 of 214 = 0.4206 against complete "
                "W45's 0.3737 and complete W44's 0.3515 (frame.composition). The partial-week "
                "correction is measured negative on all four available windows - W43 Mon-Sat "
                "-0.0434, W44 Mon-Sat -0.0235, W44 Tue-Sat -0.0371 and W45 Tue-Sat -0.0163, mean "
                "-0.0301 (frame.composition.sunday_correction_w_cte) - so the corrected cohort "
                "value is about 0.4206 - 0.028 = 0.393 and the midpoint with complete W45 is "
                "0.383. 0.382 is set there. INTERPRETATION, because this is NOT a claim that "
                "fewer people are dying in the community: it is the arithmetic consequence of "
                "post-mortem ascertainment failing in the weak provinces, which removes community "
                "deaths from the CONFIRMED numerator while treatment-centre deaths continue to be "
                "counted. External reporting points the same way: Africa CDC and MSF are quoted "
                "in the same week putting community deaths at about 65% of ALL deaths "
                "(data/web_research/other_findings_summary.json) against the 58% of CONFIRMED "
                "deaths INSP's own daily split gives. The faster routine channel this parameter "
                "buys is therefore paid for in q_deaths and H_deaths below."),
    },
    "w_cte_conc": {
        "value": 16, "unit": "Beta concentration", "prev_vintage": 15,
        "why": ("Narrowed very slightly: the cohort reading rests on six published days rather "
                "than five. It is kept wide in absolute terms because the daily readings are "
                "volatile - 0.424, 0.348, 0.263, 0.441, 0.481, 0.611 across 9-14 November - and "
                "because the partial-to-complete correction itself rests on four windows."),
    },
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform", "prev_vintage": [0.35, 1.00],
        "why": ("Unchanged: same-day to next-day. The community / intra-treatment-centre split "
                "closes EXACTLY against INSP's own stated day total on 12 of 12 published days "
                "across the cohort week and the previous week (frame.death_split_check), so a "
                "treatment-centre death is in the same day's national table."),
    },
    "cte_death_to_report_sdlog": {
        "value": [0.50, 0.95], "unit": "log, Uniform", "prev_vintage": [0.50, 0.95],
        "why": ("Unchanged. The width still has to allow the occasional treatment-centre death "
                "that misses its own day's table and lands in the next one, which the daily "
                "split cannot rule out because it closes only at the level of the day total.")},

    # ---------------------------------------------------------------- the batch channel
    "q_cases_mean": {
        "value": 0.155, "unit": "share of the eventually-reported cohort arriving by batch",
        "prev_vintage": 0.150,
        "why": ("Nudged back up. UP for: a NEW health zone entered the cumulative table inside "
                "the cohort week - Watsa in Haut-Uele on 11 November, taking affected zones "
                "67 -> 68 and health areas 247 -> 248 - and Kambala in Ituri recorded its first "
                "confirmed case since 30 June 2026 on 12 November, the two routes by which "
                "pre-accumulated or previously unascertained chains enter a national cumulative; "
                "and the alert table lost a province on three of the six cohort days. DOWN for: "
                "no publication outage at all this week, and the laboratory identity holding on "
                "6 of 6 cohort days rather than 2 of 2. The explicit pending counts "
                "(51 at Yakoma, 118 of 250 in North Kivu on the anchor day) are NOT priced here - "
                "they are ordinary specimen->result delay, already carried by the routine "
                "channel. Upper anchor unchanged: WHO's 26 July reconciliation added 272 of 839 "
                "cases = 32.4%."),
    },
    "q_cases_conc": {
        "value": 26, "unit": "Beta concentration", "prev_vintage": 26,
        "why": ("Unchanged. The case-side batch channel still has only a handful of directly "
                "observed instances in the whole record - Yakoma health zone entering with three "
                "pre-accumulated cases on 28 October, the one-day publication outage of "
                "2 November, and this week's Watsa entry and Kambala reactivation - all small, so "
                "neither narrows nor widens this prior.")},
    "q_deaths_mean": {
        "value": 0.208, "unit": "same, for deaths", "prev_vintage": 0.200,
        "why": ("Raised modestly: the channel's SIZE argument strengthened this week even as its "
                "DELIVERY argument weakened further. On delivery, the Ituri harmonisation of "
                "29 October (+314 deaths, stated national cumulative 5 372 in SitRep N°169, "
                "withdrawn the next day) has now gone FOURTEEN days without being re-applied - "
                "the series runs 5 354, 5 387, 5 433, 5 471, 5 505, 5 532, 5 568 on the "
                "pre-harmonisation path and no cohort-week death increment approaches the "
                "backlog-dump screen's 56.4 (frame.harmonisation_followup, "
                "frame.backlog_dump_screen). On size, the week measured how many deaths can only "
                "ever be attributed retrospectively: Tshopo swabbed NO body on 9, 11, 12 and "
                "13 November and left five unswabbed on 14 November, Bas-Uele performed no safe "
                "and dignified burial on any cohort day while describing 'an important gap in the "
                "upward reporting and management of community-death alerts', North Kivu secured "
                "six bodies without a swab on 13 November and two on 14 November, Ituri ran a "
                "20% failure rate on 13 and 14 November, Sud-Ubangi's single death alert of "
                "14 November ended in a failed burial with no swab, and none of the four bodies "
                "intercepted at Ituri's crossings on 12 November was swabbed or secured. The "
                "companion of the higher w_cte: deaths that escape the swab leave the confirmed "
                "numerator now and can only re-enter by reconciliation. Upper anchor unchanged - "
                "WHO's 26 July reconciliation added 174 of 470 deaths = 37.0%."),
    },
    "q_deaths_conc": {
        "value": 17, "unit": "Beta concentration", "prev_vintage": 18,
        "why": ("Widened again. Two weeks of follow-up have shown this channel publish a large "
                "jump, withdraw it and then do nothing for fourteen days, while the stock of "
                "never-swabbed deaths it would have to clear kept growing. A distribution that "
                "must cover both 'nothing at all' and 'a 314-death exercise' belongs wider."),
    },
    "H_cases": {
        "value": [0.27, 0.27, 0.16, 0.10, 0.20], "scale": 13,
        "prev_vintage": [0.25, 0.26, 0.17, 0.11, 0.21],
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("Shifted slightly towards the NEAR horizons. The cohort week's two dated "
                "laboratory blockages both have stated, near-term remedies - INSP reports the "
                "Nord-Ubangi RadiOne laboratory being MOVED TO YAKOMA to speed up analysis while "
                "its 51 samples wait, and all 15 of Ituri's laboratories functioning on "
                "12 November with three further proximity laboratories planned - and national "
                "throughput is up 29%. Against that, the alert table lost a province on three of "
                "six days and Bafwasende's flow has still not restarted, which is why the move is "
                "0.02 at +1 and +2 rather than more."),
    },
    "H_deaths": {
        "value": [0.12, 0.17, 0.18, 0.14, 0.39], "scale": 12,
        "prev_vintage": [0.14, 0.19, 0.18, 0.13, 0.36],
        "unit": "same, for deaths",
        "why": ("A further 0.03 moved into >+4, taken off +1 and +2. Fourteen days of silence "
                "after the withdrawn Ituri exercise is a second week of direct evidence that this "
                "channel does not deliver at +1 or +2. The unswabbed deaths accumulating in "
                "Tshopo, Bas-Uele and at Ituri's crossings can only enter by a reconciliation "
                "exercise, on an administrative timetable rather than a laboratory's, and nothing "
                "in the cohort week dates such an exercise."),
    },

    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 5, "unit": "days after the cohort Monday (2026-11-09)", "prev_vintage": 5,
        "why": ("UNCHANGED at 5 and, for the FOURTH week running, the two defensible readings "
                "agree. (1) Anchor-based: the latest date on or before the cutoff carrying a "
                "cumulative confirmed total is 2026-11-14, a Saturday, anchoring 11 376 / 5 568 "
                "from INSP SitRep N°184 - day 5 of the cohort week Mon 2026-11-09 - Sun "
                "2026-11-15. (2) Publication-based ('reported BY current_week_ending'): INSP "
                "publishes the SitRep for data day D on D+1 - the lag is 1 day on 52 of the 53 "
                "reports for data days 2026-09-20 to 2026-11-14, the single exception being data "
                "day Sunday 2026-10-11 published Tuesday 2026-10-13 "
                "(frame.insp_publication_lag) - and the pharma summary's own wording confirms the "
                "anchor's report as 'for 14 November 2026 (reported 15 November 2026)', i.e. "
                "published ON current_week_ending, while no report for data day 2026-11-15 exists "
                "in the repository. Both give cut_0 = 5, so this week's headline is DIRECTLY "
                "comparable with the 2026-11-10 published headline (cases 0.896, deaths 0.601) "
                "with no convention adjustment. The spec-literal 'state of the data at the end of "
                "Sunday 2026-11-15' reading (cut_0 = 6) is published as the `cut0_6` sensitivity "
                "scenario and is not the base case, because nothing dated 2026-11-15 exists in "
                "the repository."),
    },
}


CUTS = {k: PARAMS["cut0_offset_days"]["value"] + 7 * k for k in range(5)}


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


def lncdf(t, mu, s):
    """P(delay <= t) for a lognormal; identically zero for non-positive t."""
    if t <= 0:
        return np.zeros_like(mu)
    return ncdf((np.log(t) - mu) / s)


# =====================================================================
# one chunk of draws
# =====================================================================
def draw_chunk(rng, n, P=None, cuts=None):
    P = P or {k: v.get("value") for k, v in PARAMS.items()}
    cuts = cuts or CUTS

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
                t = cuts[k] - j + 0.5          # Park et al. continuity correction
                if metric == "cases":
                    F = (1.0 - w_pm) * lncdf(t, live_mu, live_s) + w_pm * lncdf(t, pmc_mu, pmc_s)
                else:
                    F = w_cte * lncdf(t, cte_mu, cte_s) + (1.0 - w_cte) * lncdf(t, pm_mu, pm_s)
                acc += w_u[:, j] * F
            q = q_c if metric == "cases" else q_d
            Hcum = np.zeros(n) if k == 0 else (Hc_cum if metric == "cases" else Hd_cum)[:, k - 1]
            p[:, k] = (1.0 - q) * acc + q * Hcum
        out[metric] = p

    diag = {"g": g, "w_pm": w_pm, "w_cte": w_cte, "q_cases": q_c, "q_deaths": q_d,
            "live_mu": live_mu, "live_s": live_s, "pmc_mu": pmc_mu, "pmc_s": pmc_s,
            "cte_mu": cte_mu, "cte_s": cte_s, "pm_mu": pm_mu, "pm_s": pm_s,
            "s1_med": s1_med, "Hc": Hc, "Hd": Hd, "r": r[:, 0]}
    return out, diag


def run(n_draws=N_DRAWS, seed=SEED, P=None, cuts=None, keep_diag=True):
    rng = np.random.default_rng(seed)
    acc = {m: [] for m in ("cases", "deaths")}
    D = []
    done = 0
    while done < n_draws:
        n = min(CHUNK, n_draws - done)
        o, d = draw_chunk(rng, n, P=P, cuts=cuts)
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
    assert fr["cut0_data_day_is_anchor"], "cut_0 data day is not the anchor this vintage"
    assert frame["insp_publication_lag"]["anchor_published_on_or_before_week_end"], \
        "the anchor's SitRep was not published on or before current_week_ending"
    assert fr["current_week_ending_is_sunday"]

    P_mat, D = run()
    res = deliverables(P_mat)

    rows = []
    for metric in ("cases", "deaths"):
        R = res[metric]
        blocks = [("unreported_this_week", 0, R["unreported_this_week"][:, None])]
        blocks.append(("late_report_fraction", 1, R["late"]))
        blocks.append(("still_unreported_fraction", 1, R["still"]))
        for quantity, kstart, arr in blocks:
            for col in range(arr.shape[1]):
                k = kstart + col if quantity != "unreported_this_week" else 0
                qs = np.percentile(arr[:, col], PCTS)
                qs = np.maximum.accumulate(qs)          # enforce ascending order exactly
                hwe = (date.fromisoformat(fr["current_week_ending"]) + timedelta(days=7 * k))
                rows.append([
                    frame["meta"]["forecast_date"], fr["anchor_date"], fr["current_week_ending"],
                    "DRC", metric, quantity, ("0" if quantity == "unreported_this_week" else "+%d" % k),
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
    diag = {
        "meta": {"n_draws": N_DRAWS, "seed": SEED,
                 "frame": os.path.relpath(FRAME_PATH, REPO),
                 "csv": os.path.relpath(CSV_PATH, REPO),
                 "numpy": np.__version__, "scipy": "absent on this image"},
        "cuts_days_after_cohort_monday": CUTS,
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
    live_mu = np.concatenate([d["live_mu"] for d in D])
    live_s = np.concatenate([d["live_s"] for d in D])
    pmc_mu = np.concatenate([d["pmc_mu"] for d in D])
    pmc_s = np.concatenate([d["pmc_s"] for d in D])
    cte_mu = np.concatenate([d["cte_mu"] for d in D])
    cte_s = np.concatenate([d["cte_s"] for d in D])
    pm_mu = np.concatenate([d["pm_mu"] for d in D])
    pm_s = np.concatenate([d["pm_s"] for d in D])
    w_pm = np.concatenate([d["w_pm"] for d in D])
    w_cte = np.concatenate([d["w_cte"] for d in D])
    s1 = np.concatenate([d["s1_med"] for d in D])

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
    print("case marginal delay median %.2f d ; death %.2f d ; regime x%.3f"
          % (diag["calibration"]["case_marginal_delay_median_days"],
             diag["calibration"]["death_marginal_delay_median_days"],
             diag["regime_multiplier"]["median"]))


if __name__ == "__main__":
    main()
