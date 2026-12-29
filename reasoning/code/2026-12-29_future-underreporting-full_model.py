#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the 2026 Bundibugyo
outbreak in DRC.  Vintage 2026-12-29; cohort = ISO week 2026-W52 (Mon 2026-12-21 - Sun 2026-12-27).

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
BATCH channel of weight q (database cleaning / provincial reconciliation) with no mass at lag 0
and its own weekly timing H over (+1, +2, +3, +4, >+4).

    p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * Hcum_k

THE CUT IS A THREE-POINT MIXTURE, as at the previous vintage but reweighted:
    cut_0 = 5  PUBLICATION reading - everything INSP published on or before 2026-12-27, i.e.
               data day Saturday 2026-12-26.  The corpus states the publication date verbatim:
               "N°226 for the reporting day of 26 December 2026 (published 27 December 2026)"
               and "N°227 ... 27 December 2026 (published 28 December 2026)".        (prob 0.79)
    cut_0 = 4  SERIES reading - the processed CSV's last valued row, Friday 2026-12-25
               (14 001 / 7 066); its 2026-12-26 and 2026-12-27 rows are blank.        (prob 0.06)
    cut_0 = 6  DATA-DAY reading - "as of" data day Sunday 2026-12-27; that report EXISTS in the
               corpus this vintage (14 141 / 7 139) but was published 2026-12-28.     (prob 0.15)
Each draw carries ONE cut sequence, so the coherence identities hold exactly on every draw.

The published numbers are marginal quantiles of that joint distribution, so the identities hold
only approximately for the medians.

Every judgement call is a named entry of PARAMS carrying its justification and its 2026-12-22
value.  Every observed current-outbreak number comes from the frame JSON, which is built from
in-repo files only.

SciPy is absent on this image: the normal CDF (Hart/West rational approximation) and the
regularised lower incomplete gamma (Numerical-Recipes series / continued fraction) are implemented
in NumPy below and checked against closed-form values in the self-check script.

Safety boundary: population-level surveillance and reporting-delay statistics only.  No
laboratory, diagnostic, clinical or other operational-protocol content is used anywhere.

Run:  /usr/bin/python3 -I reasoning/code/2026-12-29_future-underreporting-full_model.py
"""
import csv
import json
import os
from datetime import date, timedelta

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CODE = os.path.join(REPO, "reasoning", "code")
FRAME_PATH = os.path.join(CODE, "2026-12-29_future-underreporting-full_frame.json")
DIAG_PATH = os.path.join(CODE, "2026-12-29_future-underreporting-full_diagnostics.json")
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-29_full.csv")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

# central 10..90% intervals -> percentile levels, ascending
PCTS = ([5, 10, 15, 20, 25, 30, 35, 40, 45] + [50] + [55, 60, 65, 70, 75, 80, 85, 90, 95])

N_DRAWS = 400_000
SEED = 20261229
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
# PARAMS - every judgement call, with its justification and its 2026-12-22 value
# =====================================================================
PARAMS = {
    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 5, "unit": "days after the cohort Monday (2026-12-21)", "prev_vintage": 5,
        "why": ("HELD at 5: the PUBLICATION reading, as in every vintage of this note. The cohort "
                "week is Mon 2026-12-21 - Sun 2026-12-27. 'Everything PUBLISHED up to and "
                "including current_week_ending', with INSP publishing data day D on D+1, puts the "
                "cut at data day SATURDAY 2026-12-26, published Sunday 2026-12-27 - five days "
                "after the cohort Monday. Four repository facts pin it, one of them new. "
                "(i) The INSP publication lag is 1 day on 94 of the 96 data days since "
                "2026-09-20, the only exceptions being data days 2026-10-01 and 2026-10-11 "
                "(frame.insp_publication_lag). (ii) The pharma summary states the convention in "
                "INSP's own words on ALL SEVEN cohort days - 'INSP reported for D (reported "
                "D+1)' (frame.publication_convention_pharma, 7/7). (iii) NEW: the spread summary "
                "states the publication date of the cut day INSIDE the sentence that reports it "
                "- \"N°226 for the reporting day of 26 December 2026 (published 27 December "
                "2026)\" - and of the following day - \"N°227 ... 27 December 2026 (published "
                "28 December 2026)\". That is the first time the cut has been fixed by INSP's "
                "own explicit publication date rather than inferred from the lag. (iv) The last "
                "INSP report in the corpus is data day 2026-12-27, published 2026-12-28, i.e. "
                "one data day PAST the publication cut - so the corpus no longer stops at the "
                "cut, and the data-day branch is now an observed row rather than a hypothesis."),
    },
    "cut0_plus1_prob": {
        "value": 0.15, "unit": "probability that cut_0 is the data-day reading 6 rather than 5",
        "prev_vintage": 0.15,
        "why": ("HELD at 0.15. The question it prices - does 'reported by current_week_ending' "
                "mean PUBLISHED by that date or AS OF that date - is a definition, and the "
                "definition has not changed. What HAS changed is that the cohort-Sunday data day "
                "is now observed in the corpus (SitRep N°227: 59 new cases, 26 deaths, "
                "cumulative 14 141 / 7 139), so the branch is no longer counterfactual. That "
                "cuts both ways: the content certainly exists (an argument for weight), but it "
                "was published on 2026-12-28, after the week ended, so a reader at the week end "
                "demonstrably could not have had it (an argument against). The two cancel and "
                "the weight is held, exactly as it has been held at every vintage since "
                "2026-09-29."),
    },
    "cut0_minus1_prob": {
        "value": 0.06, "unit": "probability that cut_0 is the processed-series reading 4",
        "prev_vintage": 0.10,
        "why": ("LOWERED 0.10 -> 0.06 on a clean ex-post test. The 2026-12-22 vintage introduced "
                "this branch because the series' 2026-12-19 row carried blank confirmed-count "
                "cells, and weighted it 0.10 partly on the belief - taken from 2026-10-07 and "
                "2026-10-08, which never filled - that such gaps do not self-heal. THE "
                "2026-12-19 ROW HAS SINCE BEEN FILLED (13 637 / 6 843, exactly the narrative "
                "value; frame.revision_check['2026-12-19'].ingestion_gap_self_healed = true), so "
                "the gap was a publication-lag artefact of the ingestion job, not a lost day. "
                "The branch is not dropped, because (a) TWO cohort rows are blank this vintage "
                "(2026-12-26 and 2026-12-27) rather than one, (b) the October pair still has "
                "never filled, and (c) a reader who takes the processed CSV as the whole of "
                "'what has been reported' genuinely is at cut 4."),
    },

    # ---------------------------------------------------------------- occurrence intensity
    "occurrence_tilt_r_mean": {
        "value": -0.005, "unit": "log change in daily occurrence intensity per day within the "
                                 "cohort week", "prev_vintage": -0.005,
        "why": ("HELD at -0.005, now with a tighter external agreement than at any previous "
                "vintage. In-repo report-date readings: W52/W51 announced-new cases "
                "-0.01138/day and deaths -0.00059/day; W52/W51 cumulative-delta cases +0.00033 "
                "and deaths +0.00907 (this pair is contaminated by the 26 December harmonisation, "
                "which added 33 cases and 14 deaths of OLD occurrence to the cumulative); "
                "W51/W50 complete cases -0.00230 and deaths -0.00404. Mean of the three case "
                "readings -0.00445; mean of the two uncontaminated death readings -0.00231. "
                "epiforecasts BVDOutbreakSize (development build retrieved 2026-12-29, data as "
                "of 2026-12-18) puts the latest growth rate at -0.011 to +0.001/day (30%) with a "
                "midpoint of exactly -0.005, and its 13 566 cases at the cut-off reproduce the "
                "series exactly. -0.005 sits between the in-repo case mean and the epiforecasts "
                "midpoint and inside every interval."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.024, "unit": "sd of r across draws", "prev_vintage": 0.024,
        "why": ("HELD. The six in-repo readings span -0.0114 to +0.0091/day - a wider spread "
                "than last week's - the cohort's daily case line swings 50, 69, 47, 71, 55, 47, "
                "59 and its death line 38, 38, 19, 43, 45, 34, 26, and epiforecasts' own 90% "
                "interval alone spans -0.031 to +0.022. 0.024 covers all of that."),
    },

    # ---------------------------------------------------------------- timeliness regime
    "regime_log_mean": {
        "value": 0.035, "unit": "log multiplier on every REPORTING-side delay median",
        "prev_vintage": 0.027,
        "scorecard": {
            "a_testing_volume_and_yield": +0.003,
            "b_measured_specimen_pending": +0.001,
            "c_peripheral_laboratory_and_sampling_network": +0.006,
            "d_alert_table_and_investigation": +0.005,
            "e_contact_follow_up": +0.004,
            "f_publication_and_observability": +0.004,
            "g_security_and_stoppage": +0.012,
        },
        "why": ("RAISED 0.027 -> 0.035 on a named scorecard that sums exactly to the value "
                "(asserted in main()). (a) TESTING +0.003, reversing last week's -0.005 credit: "
                "on the four weekdays both epicentre provinces published in BOTH weeks, "
                "two-province receipts are 527.25/day against 528.25 (-0.2%) while the "
                "positivity proxy rises 10.18% -> 11.24% (+1.06 pt); North Kivu alone, across "
                "all six cohort days, falls 327.7 -> 300.5 receipts a day (-8.3%). Less "
                "screening per confirmation is slower ascertainment. (b) MEASURED SPECIMEN "
                "PENDING +0.001: pooled two-province pending actually improves, 3.81% -> 3.49%, "
                "and at the cut day North Kivu is at 2.95% against last week's pooled 3.51%; "
                "but North Kivu alone worsens 4.37% -> 5.10%, INSP names a backlog that "
                "'reappeared in North Kivu on 23 December' with 'delays of transport and of "
                "processing of the samples', the first day beyond the cut has North Kivu pending "
                "at 12.61%, and Ituri published no laboratory line on the last three cohort days "
                "including the cut day (10 of 12 province-days against 12 of 12 last week). "
                "(c) PERIPHERAL LABORATORY AND SAMPLING NETWORK +0.006: Haut-Uele at three of 13 "
                "laboratories (23%) on every cohort day with point-of-entry completeness down to "
                "five of 17 (29%) on 25-27 December and no contact data at all on 26 December; "
                "Bas-Uele with 13 of 26 samples non-conforming on 21 December and 13 cases "
                "awaiting the clarification of their status, six of 20 haemolysed on 25 December "
                "and two of five non-conforming on 27 December; Tshopo sampling 10 of 35 "
                "suspects with five of 14 post-mortem swabs done on 22 December and swabbing NO "
                "body at all on 23 and 26 December. (d) ALERT TABLE AND INVESTIGATION +0.005: "
                "volume up 2.1% to 5 296.8 alerts a day, but the investigated share of validated "
                "alerts falls 82.3% -> 77.4% and the transferred share of investigated alerts "
                "66.5% -> 60.0%, with only five of six cohort Mon-Sat days carrying seven "
                "provinces (Bas-Uele absent 26 December). (e) CONTACT FOLLOW-UP +0.004, down "
                "from +0.008: the national rate recovers 75.6% -> 79.7% on the five "
                "comparable-scope cohort days at a denominator only 1.8% smaller, but it is "
                "still 2.2 points below the 81.9% of two weeks ago, the denominator fell 15.7% "
                "in a single day on 24 December, Haut-Uele transmitted nothing on 26 December, "
                "and the cohort Sunday collapses to 71.2% with North Kivu at 65.4%. "
                "(f) PUBLICATION AND OBSERVABILITY +0.004: for the FIRST time the cohort week is "
                "complete in the narrative, all seven data days (a credit), and the "
                "community/treatment-centre death split closes against INSP's stated day total "
                "on 7 of 7 days; against that, the national laboratory positivity identity is "
                "still absent, the processed series failed to ingest TWO cohort days rather than "
                "one, and the published daily line stopped reconciling with the published "
                "cumulative on two of seven days (+34/+14 on 26 December, -1 death on "
                "27 December) - disclosed, but it means the two published series no longer agree. "
                "(g) SECURITY AND STOPPAGE +0.012, down from +0.014: soldiers of the national "
                "army assaulted the staff of an Ituri point of control and stripped it of its "
                "equipment on 25 December; a safe-burial team refused to deploy at "
                "Banase/Zunguluka for insecurity on 24 December; the Butsili health centre was "
                "vandalised and nurses threatened with weapons at Beni on 26 December; the North "
                "Kivu points of control were on strike on 20-21 December; the drinking-water "
                "supply of 21 Ituri points of control was cut on 26 December; Tshopo carries a "
                "staff strike and five months of PECH arrears. Against that, and why the line is "
                "lower than last week's: no new health zone was affected on ANY of the seven "
                "cohort days, there was no province-wide response strike, no treatment-centre "
                "arson and no ville morte. Sum = +0.035."),
    },
    "regime_log_sd": {
        "value": 0.165, "unit": "sd of log g", "prev_vintage": 0.165,
        "why": ("HELD at the widened level. The indicators remain discordant - pooled pending "
                "improving while North Kivu's worsens, contact follow-up recovering while the "
                "alert cascade deteriorates, a complete narrative week alongside a series that "
                "lost two days - and the week added a new source of dispersion (a published "
                "cumulative that moved by more than the published daily line). Neither widening "
                "nor narrowing is justified."),
    },
    "regime_clip": {
        "value": [0.68, 1.50], "unit": "multiplicative clip on g", "prev_vintage": [0.68, 1.50],
        "why": "HELD: a 32% speed-up or a 50% slow-down bounds anything the record supports.",
    },

    # ---------------------------------------------------------------- case channel
    "w_pm_mean": {
        "value": 0.366, "unit": "share of cohort cases first ascertained by community "
                                "post-mortem swab", "prev_vintage": 0.359,
        "why": ("RAISED 0.359 -> 0.366, and for the first time WITHOUT a partial-window "
                "correction: the cohort week is observed on all seven data days, so the raw "
                "reading is the complete-week reading. Cohort complete 146/398 = 0.36683; pooled "
                "with complete W51 (155/431) 301/829 = 0.36309; 70/30 -> 0.3657. The complete-week "
                "readings now run 0.3271 (W48), 0.4093 (W49), 0.3432 (W50), 0.3596 (W51), 0.3668 "
                "(W52). A higher post-mortem share is SLOWER for cases, because that channel "
                "carries the whole onset-to-death interval before any specimen exists."),
    },
    "w_pm_conc": {
        "value": 22, "unit": "Beta concentration", "prev_vintage": 20,
        "why": ("TIGHTENED one notch, 20 -> 22. The reason the previous vintages held it loose "
                "was the partial-window correction, whose magnitude test had failed; that "
                "correction is not used at all this vintage because the window is complete, so "
                "one error source is removed. The move is one notch and no more, because the "
                "complete-week share still moved 0.343 -> 0.360 -> 0.367 over three weeks."),
    },
    "case_onset_to_specimen_median_logmean": {
        "value": float(np.log(4.4)), "unit": "log days", "prev_vintage": float(np.log(4.4)),
        "why": ("UNCHANGED. Anchored on the NEJM review's onset-to-sample statistic (point 4.8 d, "
                "95% CrI 3.5-7.8) and on Ebengo et al.'s Weibull mean of about 4.6 d for this "
                "outbreak's own line list, set slightly below both because the living channel "
                "excludes the post-mortem cases that lengthen the pooled statistic. WHO's "
                "11 December 2026 Member-State deck independently reports an average "
                "symptom-onset-to-notification delay of about four days, which is the same order."),
    },
    "case_onset_to_specimen_median_logsd": {
        "value": 0.19, "unit": "log days", "prev_vintage": 0.19,
        "why": "UNCHANGED: between-draw uncertainty about the median, clipped to the NEJM CrI.",
    },
    "case_onset_to_specimen_median_clip": {
        "value": [3.0, 7.8], "unit": "days", "prev_vintage": [3.0, 7.8],
        "why": "UNCHANGED: the NEJM 95% CrI on the onset-to-sample median.",
    },
    "case_onset_to_specimen_sdlog": {
        "value": [0.72, 1.05], "unit": "log-sd range", "prev_vintage": [0.72, 1.05],
        "why": ("UNCHANGED: Ebengo et al. report 56.8% of patients tested within three days of "
                "onset against a mean of about 4.6 d, which requires a right-skewed component of "
                "about this width."),
    },
    "case_specimen_to_count_median": {
        "value": [0.55, 1.80], "unit": "days", "prev_vintage": [0.55, 1.80],
        "why": ("HELD. The national identity that once pinned this level - INSP's sentence 'of N "
                "samples analysed, M were positive' - has not appeared for any data day since "
                "2026-12-05, a third consecutive vintage without it. The provincial substitute "
                "says the same thing about the LEVEL as last week (Ituri analysed everything it "
                "received on every day it published; North Kivu's pending ran 0, 0, 7.8, 15.3, "
                "0.7, 3.0%), so there is no positive evidence on which to move it."),
    },
    "case_specimen_to_count_sdlog": {
        "value": [0.55, 1.20], "unit": "log-sd range", "prev_vintage": [0.55, 1.15],
        "why": ("WIDENED one notch, [0.55, 1.15] -> [0.55, 1.20]. Last week the width was held "
                "rather than widened BECAUSE the provincial substitute for the missing national "
                "identity had improved to 12 of 12 province-days with both provinces reporting "
                "at the cut. This week it degrades to 10 of 12, with Ituri silent on the cut day "
                "and the two days before it, so the quantity that stands in for the lost "
                "identity is itself less observed. The widening is one notch and affects the "
                "tails, not the median."),
    },
    "onset_to_death_median": {
        "value": [7.2, 9.6], "unit": "days", "prev_vintage": [7.2, 9.6],
        "why": ("UNCHANGED, and deliberately NOT scaled by the regime factor: this is the "
                "biological onset-to-death interval, pooled from published EVD estimates, not a "
                "reporting step."),
    },
    "onset_to_death_sdlog": {
        "value": [0.45, 0.75], "unit": "log-sd range", "prev_vintage": [0.45, 0.75],
        "why": "UNCHANGED: biology.",
    },

    # ---------------------------------------------------------------- death channel
    "death_to_pm_result_median": {
        "value": [1.82, 5.82], "unit": "days", "prev_vintage": [1.93, 5.93],
        "why": ("CENTRE MOVED 3.927 -> 3.820 d (-0.107), the MEDIAN of the three like-for-like "
                "Little's-law readings of the week-over-week change in the burial queue "
                "(end-of-day postponed alerts / bodies swabbed that day): Ituri-only augmented "
                "+0.053 d (WORSE), two-province strict -0.107 d, two-province augmented -0.132 d. "
                "The two provinces move in opposite directions this week - Ituri's depth rises "
                "0.149 -> 0.202 d while North Kivu's falls 1.402 -> 0.925 d - which is why the "
                "median rather than the mean is taken, as at every previous vintage. Robustness: "
                "dropping the deepest single cohort row (North Kivu, 26 December) leaves the "
                "two-province change at -0.202 d. Throughput is also split: matched Mon-Sat, "
                "Ituri falls 60.3 -> 48.7 bodies swabbed a day (-19.3%) while North Kivu rises "
                "74.0 -> 80.25 (+8.4%). HALF-WIDTH HELD at 2.00 d: the measurement has now moved "
                "-0.256, +0.271, -0.194, -0.107 d in four consecutive weeks, and Tshopo - where "
                "the chain swabbed NO body on 23 and 26 December and deferred 73 alerts - is "
                "outside this channel entirely."),
    },
    "death_to_pm_result_sdlog": {
        "value": [0.80, 1.38], "unit": "log-sd range", "prev_vintage": [0.80, 1.38],
        "why": ("UNCHANGED. The spread of this channel is set by refusals, insecurity and "
                "capacity, all of which are still present: a burial team refused to deploy at "
                "Banase/Zunguluka on 24 December, Tshopo recorded 17 swab failures and 73 "
                "deferred alerts on 26 December, and Beni's morgue needed cross-cutting support "
                "to decongest 36 carried-over bodies on 23 December."),
    },
    "w_cte_mean": {
        "value": 0.394, "unit": "share of cohort deaths occurring inside treatment centres",
        "prev_vintage": 0.378,
        "why": ("RAISED 0.378 -> 0.394, again from a COMPLETE week with no partial-window "
                "correction. Cohort complete 97/243 = 0.39918; pooled with complete W51 (89/244) "
                "186/487 = 0.38193; 70/30 -> 0.3940. The split closes exactly against INSP's own "
                "stated day total on 7 of 7 cohort days. A higher treatment-centre share is "
                "FASTER for deaths, because those deaths enter the same day's table. External "
                "check: WHO's Director-General told the UN Security Council on 9 December 2026 "
                "that six in ten Ebola deaths occurred outside treatment centres, i.e. w_cte "
                "about 0.40; the model now sits essentially on that figure."),
    },
    "w_cte_conc": {
        "value": 17, "unit": "Beta concentration", "prev_vintage": 15,
        "why": ("TIGHTENED one notch, 15 -> 17, for the same reason as w_pm_conc: the window is "
                "complete, so the partial-window error source is gone. Only one notch, because "
                "the complete-week share has moved 0.400 -> 0.365 -> 0.399 over three weeks."),
    },
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days", "prev_vintage": [0.35, 1.00],
        "why": ("UNCHANGED: same-day to next-day. The community / treatment-centre split closes "
                "against INSP's stated day total on 7 of 7 cohort days (146 + 97 = 243), which "
                "is the identity this parameter rests on, and it has never failed."),
    },
    "cte_death_to_report_sdlog": {
        "value": [0.50, 0.95], "unit": "log-sd range", "prev_vintage": [0.50, 0.95],
        "why": "UNCHANGED.",
    },

    # ---------------------------------------------------------------- batch channel
    "q_cases_mean": {
        "value": 0.175, "unit": "share of eventually-reported cohort CASES arriving only through "
                                "database cleaning / provincial reconciliation",
        "prev_vintage": 0.175,
        "why": ("HELD, now for the first time against a DIRECTLY OBSERVED delivery. On data day "
                "26 December INSP's highlights state that 'the data of the Kayna and Alimbongo "
                "health zones (North Kivu Province) have been harmonised', revising Kayna from "
                "3 to 20 confirmed cases and Alimbongo from 6 to 22 - 33 cases added - with no "
                "new confirmed case notified in either zone that day. The national cumulative "
                "moved +34 cases more than the announced daily line on that date "
                "(frame.batch_screen_silent_restatements), so the harmonisation accounts for "
                "essentially the whole discrepancy. That is the first non-withdrawn batch "
                "delivery in the record and it confirms the channel is real and material: 33 "
                "cases is 8.3% of the cohort week's 398. Against raising it: over the 46 "
                "consecutive-day pairs the corpus supports, total silent mass is only +35 cases, "
                "i.e. about 5.3 a week, and the 26 December event is the only large one; against "
                "lowering it: the exercise that WAS announced for Ituri and Tshopo went silent "
                "after 19 December with its 493 unattributed Ituri deaths neither cleared nor "
                "restated, the 29 October Ituri harmonisation is now 58 days un-applied, and "
                "ECDC states (17 December 2026) that 'data reported by DRC on confirmed cases "
                "and deaths are under continuous review and harmonisation'. The legs cancel. "
                "Upper anchor unchanged (WHO 26 July: 272 of 839 cases = 32.4%)."),
    },
    "q_cases_conc": {
        "value": 26, "unit": "Beta concentration", "prev_vintage": 26,
        "why": ("HELD. One delivery does not pin a rate; the channel is lumpy by construction "
                "(zero on 42 of 46 observed day-pairs, then 33 cases at once)."),
    },
    "q_deaths_mean": {
        "value": 0.240, "unit": "share of eventually-reported cohort DEATHS arriving only "
                                "through reconciliation", "prev_vintage": 0.230,
        "why": ("RAISED 0.230 -> 0.240 on a dated, quantified pending stock that did not exist "
                "last week. INSP records for 27 December that 'the salient point for Tshopo "
                "remains the confirmation of Ebola on the island of Kisanga at Kisangani, after "
                "more than 30 community deaths, announced on 26 December 2026 by the provincial "
                "Minister of Health without the number of cases being communicated, so the "
                "extent of the transmission detected on the island is not reflected in the "
                "province's published figures, which still record no new confirmed case that "
                "day'. That is a block of community deaths explicitly confirmed and explicitly "
                "NOT in the national figures. Alongside it: Tshopo's burial chain carried out NO "
                "swab on 23 December (15 of 16 alerts deferred) and NO swab on 26 December (10 "
                "alerts on top of 80 carried over, 17 failures, 73 deferred). Against, and why "
                "the move is only +0.010: the 26 December harmonisation delivered 14 deaths, "
                "North Kivu's queue drained 1.402 -> 0.925 d, and part of the Kisanga block will "
                "be NEVER reported rather than late - that part belongs to the separate "
                "under-reporting task and nothing in the repository separates the two. Upper "
                "anchor unchanged (WHO 26 July: 174 of 470 deaths = 37.0%)."),
    },
    "q_deaths_conc": {
        "value": 17, "unit": "Beta concentration", "prev_vintage": 17,
        "why": "HELD: the stock is observed, its disposition is not.",
    },
    "H_cases": {
        "value": [0.28, 0.26, 0.17, 0.11, 0.18], "scale": 13,
        "unit": "weekly timing of the batch channel over (+1, +2, +3, +4, >+4)",
        "prev_vintage": [0.27, 0.26, 0.17, 0.11, 0.19],
        "why": ("0.01 moved from >+4 back into +1, a deliberately small reversal of last week's "
                "move. FOR moving mass earlier: the channel visibly DELIVERED inside the cohort "
                "week (Kayna and Alimbongo, 26 December) after fourteen days in which the "
                "announced Ituri/Tshopo exercise delivered nothing - the first observed, "
                "non-withdrawn delivery of the whole record - and the political pressure behind "
                "it is dated and recent. AGAINST: what it delivered was OLD. WHO's 11 December "
                "briefing deck classified Alimbongo as non-active (last case 22-42 days before "
                "2 December) and Kayna as controlled (more than 42 days), so those 33 cases had "
                "been waiting several weeks - direct evidence that when this channel fires, it "
                "fires far out in the tail. The two considerations nearly cancel; 0.01 is the "
                "minimum move that records that a delivery happened."),
    },
    "H_deaths": {
        "value": [0.14, 0.17, 0.19, 0.14, 0.36], "scale": 12,
        "unit": "weekly timing of the batch channel over (+1, +2, +3, +4, >+4)",
        "prev_vintage": [0.14, 0.17, 0.19, 0.14, 0.36],
        "why": ("HELD, with the two legs explicitly cancelling. The 26 December harmonisation "
                "delivered 14 deaths, which argues for earlier mass; but the Kisanga island "
                "block (more than 30 community deaths, confirmed 26 December, explicitly not in "
                "the province's published figures) and a Tshopo burial chain that swabbed no "
                "body on two of the cohort's seven days argue the other way, and the only "
                "quantified finding anywhere about this system's administrative lag still says "
                "it is LENGTHENING (confirmation to recorded outcome, about 20 days to about 41 "
                "days, August to mid-November 2026; Preprints.org, 3 December 2026, v2 "
                "21 December 2026). The mass stays heavily beyond +4 (0.36 against 0.18 for "
                "cases) because a death that is never swabbed can only ever enter by "
                "administrative reconciliation."),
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

    # ---- the cut sequence: ONE per draw, a three-point mixture this vintage
    #      base-1 (processed-series reading) / base (publication reading) / base+1 (data-day)
    #      see PARAMS['cut0_offset_days'], ['cut0_plus1_prob'], ['cut0_minus1_prob']
    if cut0_fixed is not None:
        cut0 = np.full(n, float(cut0_fixed))
    else:
        u_ = rng.random(n)
        p_minus = P.get("cut0_minus1_prob", 0.0)
        p_plus = P["cut0_plus1_prob"]
        assert p_minus + p_plus <= 1.0
        base = float(P["cut0_offset_days"])
        cut0 = np.where(u_ < p_minus, base - 1.0,
                        np.where(u_ < p_minus + p_plus, base + 1.0, base))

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
    meta = frame["meta"]

    # ---- structural assertions: the frame and the model must agree on the cut geometry
    assert frame["cut0_offset_days"] == PARAMS["cut0_offset_days"]["value"], \
        "frame and model disagree on cut_0"
    assert frame["cut0_dataday_reading_offset_days"] == PARAMS["cut0_offset_days"]["value"] + 1, \
        "the data-day cut is not exactly one day later; the mixture is mis-specified"
    assert frame["cut0_series_reading_offset_days"] == PARAMS["cut0_offset_days"]["value"] - 1, \
        "the processed-series cut is not exactly one day earlier; the mixture is mis-specified"
    assert frame["cohort_narrative_complete_7_of_7"], \
        "the cohort week is NOT complete in the narrative; the composition rule assumes it is"
    assert frame["cut"]["series_blank_cohort_days"] == ["2026-12-26", "2026-12-27"], \
        frame["cut"]["series_blank_cohort_days"]
    assert frame["cut"]["dataday_reading_row_observed_in_narrative"], \
        "the cohort Sunday is NOT in the record; the cut-6 branch would be counterfactual again"
    assert frame["revision_check"]["2026-12-19"]["ingestion_gap_self_healed"], \
        "the 2026-12-19 ingestion gap did NOT heal; cut0_minus1_prob should not have been cut"
    assert frame["series"]["monotone_non_decreasing"], "the series has been restated downward"
    assert all(v["unchanged"] for v in frame["revision_check"].values()), \
        "a data day quoted by the previous vintage has been restated"
    assert frame["verified_quotations"]["n_failed"] == 0
    assert date.fromisoformat(meta["current_week_ending"]).weekday() == 6

    # the regime scorecard must sum EXACTLY to the parameter it justifies
    sc = sum(PARAMS["regime_log_mean"]["scorecard"].values())
    assert abs(sc - PARAMS["regime_log_mean"]["value"]) < 1e-12, \
        (sc, PARAMS["regime_log_mean"]["value"])
    # the burial-queue move must equal the median of the three like-for-like readings, +/- 0.02 d
    med_read = frame["burial_queue"]["median_reading_days"]
    prev_c = sum(PARAMS["death_to_pm_result_median"]["prev_vintage"]) / 2.0
    now_c = sum(PARAMS["death_to_pm_result_median"]["value"]) / 2.0
    assert abs((now_c - prev_c) - med_read) < 0.02, (now_c - prev_c, med_read)
    # the composition means must equal the frame's 70/30 derivation to 0.002
    assert abs(PARAMS["w_pm_mean"]["value"]
               - frame["composition"]["derivation"]["implied_w_pm_mean"]) < 0.002
    assert abs(PARAMS["w_cte_mean"]["value"]
               - frame["composition"]["derivation"]["implied_w_cte_mean"]) < 0.002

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
                hwe = (date.fromisoformat(meta["current_week_ending"]) + timedelta(days=7 * k))
                rows.append([
                    meta["forecast_date"], frame["anchor"]["anchor_date"],
                    meta["current_week_ending"], "DRC", metric, quantity,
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
    base = PARAMS["cut0_offset_days"]["value"]
    diag = {
        "meta": {"n_draws": N_DRAWS, "seed": SEED,
                 "frame": os.path.relpath(FRAME_PATH, REPO),
                 "csv": os.path.relpath(CSV_PATH, REPO),
                 "numpy": np.__version__, "scipy": "absent on this image"},
        "cut0_mixture": {"base": base,
                         "plus1_prob_target": PARAMS["cut0_plus1_prob"]["value"],
                         "minus1_prob_target": PARAMS["cut0_minus1_prob"]["value"],
                         "plus1_prob_realised": float(np.mean(cut0 > base)),
                         "minus1_prob_realised": float(np.mean(cut0 < base)),
                         "cuts_days_after_cohort_monday_base":
                             {k: base + 7 * k for k in range(5)}},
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
    def cat(key):
        return np.concatenate([d[key] for d in D])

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
        "who_deck_onset_to_notification_mean_days": 4.0,
        "case_marginal_delay_median_days": marg_median(Fc),
        "death_marginal_delay_median_days": marg_median(Fd),
        "ebengo_gamma_mean_days": 5.335 / 0.620,
        "ebengo_gamma_median_days": 8.074,
        "ebengo_gamma_cdf_on_grid": eb,
        "case_cdf_minus_ebengo_on_grid": [a - b for a, b in zip(Fc, eb)],
        "external_delay_range_days": {"epiforecasts_isiro_implied_mean": 4.0,
                                      "akhmetzhanov_north_kivu_mean": 11.6,
                                      "tariq_terminal_mean": 11.9},
    }

    # ---- pure-cut re-runs: each convention on its own.  These are what the hand-check compares
    # against (a mixture's median is not the mixture of medians) and what the note publishes as
    # the cut0_* scenarios.
    diag["pure_cut_runs"] = {}
    for c in (4, 5, 6):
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

    # ---- structural floor on unreported_this_week implied by the cut alone
    floors = {}
    for c in (4, 5, 6):
        r_ = np.full(1, PARAMS["occurrence_tilt_r_mean"]["value"])
        wu = np.exp(r_[:, None] * np.arange(7)[None, :])
        wu = wu / wu.sum()
        floors["cut0_%d" % c] = float(wu[0, [j for j in range(7) if c - j + 0.5 <= 0]].sum())
    diag["structural_floor_unreported_this_week"] = floors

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
    print("case marginal delay median %.2f d ; death %.2f d ; regime x%.3f ; cut0 <base %.4f "
          ">base %.4f" % (diag["calibration"]["case_marginal_delay_median_days"],
                          diag["calibration"]["death_marginal_delay_median_days"],
                          diag["regime_multiplier"]["median"],
                          diag["cut0_mixture"]["minus1_prob_realised"],
                          diag["cut0_mixture"]["plus1_prob_realised"]))
    print("structural floors", diag["structural_floor_unreported_this_week"])
    for c in ("cut0_4", "cut0_5", "cut0_6"):
        r_ = diag["pure_cut_runs"][c]
        print("  %-7s cases %.3f / %.3f   deaths %.3f / %.3f"
              % (c, r_["cases"]["unreported_this_week_median"], r_["cases"]["still_plus4_median"],
                 r_["deaths"]["unreported_this_week_median"], r_["deaths"]["still_plus4_median"]))


if __name__ == "__main__":
    main()
