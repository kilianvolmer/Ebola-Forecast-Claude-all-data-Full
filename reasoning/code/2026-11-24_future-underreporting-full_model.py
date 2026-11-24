#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the 2026 Bundibugyo
outbreak in DRC.  Vintage 2026-11-24; cohort = ISO week 2026-W47 (Mon 2026-11-16 - Sun 2026-11-22).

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

NEW THIS VINTAGE: cut_0 is itself a random variable.  The repository series ends on FRIDAY
2026-11-20 (day 4 of the cohort week) while the publication convention - INSP publishes data day D
on D+1, on 58 of the 59 reports since 2026-09-20 - puts the last report published on or before
current_week_ending at data day SATURDAY 2026-11-21 (day 5).  The two readings therefore DIVERGE
for the first time since 2026-10-06.  The base case is the publication reading (cut_0 = 5), with a
probability `cut0_minus1_prob` of the anchor-literal reading (cut_0 = 4); each draw carries ONE
cut sequence, so the coherence identities still hold exactly on every draw.

The coherence identities hold EXACTLY on every draw; the published numbers are marginal quantiles
of that joint distribution, so the identities hold only approximately for the medians.

Every judgement call is a named entry of PARAMS carrying its justification and its 2026-11-17
value.  Every observed current-outbreak number comes from the frame JSON, which is built from
in-repo files only.

SciPy is absent on this image: the normal CDF (Hart/West rational approximation) and the
regularised lower incomplete gamma (Numerical-Recipes series / continued fraction) are implemented
in NumPy below and checked against closed-form values in the self-check script.

Safety boundary: population-level surveillance and reporting-delay statistics only.  No
laboratory, diagnostic, clinical or other operational-protocol content is used anywhere.

Run:  /usr/bin/python3 -I reasoning/code/2026-11-24_future-underreporting-full_model.py
"""
import csv
import json
import os
from datetime import date, timedelta

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CODE = os.path.join(REPO, "reasoning", "code")
FRAME_PATH = os.path.join(CODE, "2026-11-24_future-underreporting-full_frame.json")
DIAG_PATH = os.path.join(CODE, "2026-11-24_future-underreporting-full_diagnostics.json")
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-24_full.csv")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

# central 10..90% intervals -> percentile levels, ascending
PCTS = ([5, 10, 15, 20, 25, 30, 35, 40, 45] + [50] + [55, 60, 65, 70, 75, 80, 85, 90, 95])

N_DRAWS = 400_000
SEED = 20261124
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
# PARAMS - every judgement call, with its justification and its 2026-11-17 value
# =====================================================================
PARAMS = {
    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 5, "unit": "days after the cohort Monday (2026-11-16)", "prev_vintage": 5,
        "why": ("HELD at 5, but for the first time since 2026-10-06 the two defensible readings "
                "DIVERGE and the choice is the single largest judgement of this vintage. "
                "(1) Anchor-literal: the latest date on or before the cutoff carrying a cumulative "
                "confirmed total is 2026-11-20, a FRIDAY - day 4 of the cohort week Mon 2026-11-16 "
                "- Sun 2026-11-22 - anchoring 11 762 / 5 775 from INSP SitRep N°190. "
                "(2) Publication-based ('reported BY current_week_ending'), the convention used in "
                "every vintage of this note: INSP publishes the SitRep for data day D on D+1 - the "
                "lag is 1 day on 58 of the 59 reports for data days 2026-09-20 to 2026-11-20, the "
                "single exception being data day Sunday 2026-10-11 published Tuesday 2026-10-13 "
                "(frame.insp_publication_lag) - and the pharma summary states the convention in "
                "words for the anchor itself, 'for 20 November 2026 (reported 21 November 2026)' "
                "(frame.publication_convention_pharma). The last data day whose report is "
                "published on or before Sunday 2026-11-22 is therefore SATURDAY 2026-11-21 = "
                "day 5. "
                "WHY THE PUBLICATION READING IS THE BASE CASE. The gap between them is a CORPUS "
                "shortfall, and the previous vintage proves, ex post, that such a shortfall is an "
                "INGESTION lag rather than a publication pause: at the 2026-11-17 cutoff this "
                "repository ended at data day 2026-11-14, yet data day 2026-11-15 was published on "
                "2026-11-16 - before that cutoff - and is now in the series at 11 432 / 5 593 "
                "(frame.expost.ingestion_vs_publication, verdict 'ingestion lag, not publication "
                "pause'). The same inference is what the 2026-10-06 vintage made on an identical "
                "four-day anchor gap, and it was right. The anchor-literal reading is published as "
                "the `cut0_4` scenario and, because that inference is not certain, it also enters "
                "the base case with probability `cut0_minus1_prob` below. The spec-literal "
                "'state of the data at the end of Sunday 2026-11-22' reading is the `cut0_6` "
                "scenario."),
    },
    "cut0_minus1_prob": {
        "value": 0.12, "unit": "probability that cut_0 is the anchor-literal 4 rather than 5",
        "prev_vintage": 0.0,
        "why": ("NEW. Last week the two readings coincided and no mixture was needed; this week "
                "they differ by one day, so the convention itself is uncertain and that "
                "uncertainty is carried in the base case rather than hidden in a footnote. 0.12 is "
                "set above the pure historical base rate because the corpus shortfall is one data "
                "day worse than last week's: 1 of 59 published reports since 2026-09-20 missed the "
                "1-day lag (1.7%), 9 of the 191 calendar days from 2026-05-14 to the anchor carry "
                "no series row at all (4.7%, frame.series_integrity.calendar_days_with_no_row), "
                "and an allowance is added for the possibility that the three-day shortfall "
                "(2026-11-21, 22, 23 absent against two last week) is the stream slowing rather "
                "than the ingest lagging. Every draw carries ONE cut sequence, so the coherence "
                "identities are unaffected; the mixture widens the UPPER tail of "
                "unreported_this_week, which is the honest direction."),
    },

    # ---------------------------------------------------------------- occurrence tilt
    "occurrence_tilt_r_mean": {
        "value": 0.000, "unit": "log per day", "prev_vintage": 0.000,
        "why": ("UNCHANGED at flat, and the readings are tighter around zero than a week ago. The "
                "like-for-like Mon->Fri comparison (the anchor is a Friday, so the window is five "
                "days on both weeks) gives cases 326 -> 330 = log +0.00174/day and deaths 178 -> "
                "182 = +0.00317/day, a gap of only 0.0014/day against 0.0126/day a week ago "
                "(frame.occurrence_tilt_readings). The first comparison of two COMPLETE weeks that "
                "both now exist in the series splits: W46 442 cases against W45's 458 = "
                "-0.00508/day, W46 239 deaths against 228 = +0.00673/day, midpoint +0.00083/day. "
                "All four readings sit inside +/-0.007/day of zero and straddle it, and "
                "epiforecasts' latest growth-rate posterior (page retrieved 24 November 2026, data "
                "to 18 November) is -0.01 to 0.011 per day at 60% and -0.021 to 0.024 at 90%, "
                "an interval the page itself says does not show a clearly shrinking epidemic. "
                "AGAINST flat, and the reason the sd below is not narrowed: the cohort week's own "
                "daily REPORTED line falls hard - 72, 109, 67, 43, 39 confirmations with pooled "
                "positivity moving 14.8%, 16.3%, 10.4%, 5.7%, 6.2% - but that is a laboratory-"
                "result-date line whose occurrences are mostly in earlier weeks, so it is weak "
                "evidence about the tilt of occurrence WITHIN this week."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.024, "unit": "log per day", "prev_vintage": 0.024,
        "why": ("Unchanged. The partial-week readings have converged but the two complete-week "
                "readings still point in opposite directions by 0.0118/day, and the cohort week's "
                "own reported line and positivity both fall steeply at the end of the week while "
                "the week-over-week totals are flat. The sd covers every reading inside about one "
                "standard deviation and keeps a clearly declining week inside the 70% interval."),
    },

    # ---------------------------------------------------------------- timeliness regime
    "regime_log_mean": {
        "value": 0.008, "unit": "log multiplier on reporting-side medians", "prev_vintage": 0.010,
        "scorecard": {
            "testing_throughput_and_positivity": -0.008,
            "measured_specimen_pending_at_the_cut": -0.014,
            "alert_table_and_investigation": +0.012,
            "contact_followup_base": +0.004,
            "publication": +0.002,
            "security_and_stoppage": +0.012,
        },
        "why": ("Nudged down from +0.010 to +0.008: the laboratory side improved again, by less "
                "than last week on throughput but by much more on the one quantity that is a "
                "DIRECT measurement of right-truncation, while the alert, contact and security "
                "sides are unchanged to slightly worse. The scorecard sums exactly to the value "
                "(asserted in _check.py) and is read like-for-like Mon->Fri on both weeks, the "
                "anchor being a Friday: "
                "(a) TESTING -0.008 - samples analysed per day 578.8 -> 635.4 (+9.78%) with pooled "
                "positivity 11.26% -> 10.39% (-0.88 pt) (frame.testing.like_for_like_MonFri). More "
                "throughput at lower yield is faster confirmation, but the move is a third of last "
                "week's +29.2%, so the charge is a third of last week's -0.020. It is sized, not "
                "guessed: if the laboratory step scaled inversely with throughput a +9.78% rise "
                "would cut it by ln 1.0978 = 0.093 in log terms, and that step (specimen->count, "
                "median about 1.2 d) is roughly 15% of the case marginal delay of about 8 d, "
                "giving about -0.014 on a whole-delay multiplier; it is discounted to -0.008 "
                "because INSP states the national sample totals cover only the laboratories that "
                "transmitted their data and because the published denominators mix re-samples and "
                "post-mortem swabs with new suspects (North Kivu on 20 November: 128 new samples, "
                "37 re-samples and 43 taken from the dead). "
                "(b) MEASURED SPECIMEN-SIDE PENDING -0.014, a new scorecard line and the week's "
                "clearest improvement. The only direct measurements of specimen-side "
                "right-truncation in the repository collapsed towards zero in the two provinces "
                "that carry the great majority of the burden: Ituri had 60 samples still in "
                "process on 15 November and, on the anchor day, all 15 of its laboratories "
                "functioning (100%) and 320 samples tested with NONE left in progress; North Kivu "
                "went from 118 of 250 samples of the day still being processed on 14 November "
                "(47.2%) to 1 of 165 on 16 November (0.6%); and the Nord-Ubangi laboratory that "
                "was non-operational with 51 blocked samples on 14 November had analyses "
                "'effectively started' by 15 November and analysed 17 of 19 samples on the anchor "
                "day (frame.lab_pending_counts). "
                "(c) ALERT TABLE AND INVESTIGATION +0.012 - held. Haut-Uele transmitted NO alert "
                "data on 16, 17, 19 and 20 November, four of the five cohort data days, its alert "
                "indicators carried as zero and only three of its 13 laboratories functional "
                "(23.1%), with Africa CDC judging its two confirmations of 17 November 'probably "
                "incomplete'; it returned on 18 November with 223 alerts, which is itself a "
                "one-day catch-up of a missing line. The isolation cascade still loses about half "
                "its investigated suspects (263 of 529 on 16 November, 271 of 527 on 18 November, "
                "292 of 573 on 20 November). Point-of-entry completeness runs 56-100% by province "
                "with Sud-Ubangi 'not available' and Nord-Ubangi 'not applicable' repeatedly, and "
                "Ituri's community-engagement pillar reported from ten of its 28 health zones "
                "(36%) on the anchor day. "
                "(d) CONTACT FOLLOW-UP BASE +0.004 - halved from +0.008, because the integrity "
                "signal is milder. The rate ran 81.6, 82.6, 79.2, 85.3 and 81.2% Mon->Fri (mean "
                "82.0%) against 79.7, 85.5, 80.9, 82.6 and 83.8% (82.5%) the week before, and the "
                "base ran 35 570, 33 019, 32 524, 29 891 and 35 643 contacts (mean 33 329 against "
                "36 045, -7.5%) across five or six reporting provinces. There is no counterpart to "
                "last week's 23.5% one-day collapse, and the base is back above 35 000 at the cut. "
                "(e) PUBLICATION +0.002 - a residual only. The convention held on 58 of 59 reports "
                "and is stated in words for the anchor day; the corpus shortfall is carried by "
                "cut0_minus1_prob, not here, so that it is not counted twice. The +0.002 prices "
                "the risk that a stream which has not reached this corpus for three data days is "
                "also slower downstream. "
                "(f) SECURITY AND STOPPAGE +0.012 - up from +0.010 and broadening. A 'dry strike' "
                "of health-centre providers prevented the swabbing of a body intercepted at the "
                "Pk25 Koteli point of control on the anchor day; the strike at Tchomia ran through "
                "15-20 November and a providers' strike in Bas-Uele on 17 November; the Bavamazuwa "
                "2 point of control is inactive over two months of per-diem arrears, Butuhe has "
                "been closed for about eight weeks after the killing of a provider and Avakubi for "
                "insecurity; INSP names generalised delays in paying providers in Ituri, North "
                "Kivu, Haut-Uele and Bas-Uele as hampering the point-of-entry pillar; a body that "
                "had tested positive was seized from the burial team at Musienene on 18 November; "
                "and the army began clashing with the Convention revolutionnaire populaire in "
                "Djugu from Sunday 22 November - the cohort Sunday - with a response team reported "
                "trapped in a hospital in the Mangala health zone "
                "(data/web_research/other_findings_summary.json, Senego 23 November 2026), while "
                "WHO is reported recording more than 80 attacks on health services in six months. "
                "Sum = +0.008."),
    },
    "regime_log_sd": {
        "value": 0.150, "unit": "log", "prev_vintage": 0.150,
        "why": ("Unchanged. It spans roughly a 0.81x-1.32x range on the reporting-side medians at "
                "90%, which is the honest width for a regime read off alert, investigation, "
                "testing and burial indicators rather than from measured turnaround times, and "
                "the indicators again point in opposite directions - specimen-side pending at or "
                "near zero in the epicentre, swab throughput collapsing to 12 bodies a day "
                "mid-week, the alert table short of a province on four days in five."),
    },
    "regime_clip": {
        "value": [0.68, 1.50], "unit": "multiplier", "prev_vintage": [0.68, 1.50],
        "why": ("Unchanged; keeps the regime multiplier inside a physically sensible range, so "
                "that no draw can make reporting faster than a third again or slower than half "
                "again relative to the anchored component medians."),
    },

    # ---------------------------------------------------------------- case composition
    "w_pm_mean": {
        "value": 0.341, "unit": "share of confirmations that are community post-mortem",
        "prev_vintage": 0.318,
        "why": ("RAISED, the largest composition move of the vintage, and a SLOWER setting for "
                "cases because it routes more confirmations through the post-mortem channel whose "
                "clock starts at onset-to-death. Measured shares: complete W44 0.3305, complete "
                "W45 0.3099, complete W46 0.3213 and the cohort week's Mon->Fri 117 of 330 = "
                "0.3545 (frame.composition). The complete-W46 figure is independently confirmed: "
                "WHO's week-46 community-death count of 142 against the series' 442 week-46 cases "
                "reproduces 0.3213 exactly. The Mon->Fri partial-week correction is measured on "
                "the two weeks that now have both windows and is small and of inconsistent sign "
                "(+0.0010 for W45, -0.0162 for W46, mean -0.0076), giving a corrected cohort value "
                "of 0.3470; pooling complete W46 with the cohort Mon->Fri gives 0.3355. 0.341 sits "
                "between them. The mechanism is measured rather than assumed: INSP's laboratory "
                "data put North Kivu's post-mortem positivity at 37% on 17 November, 27% on "
                "18 November and 30% on the anchor day against 22%, 10.8% and 4% among samples "
                "from living patients, with 26 of the province's 79 positives of 17 November "
                "coming from the dead, so a rising share of all confirmations is being made at or "
                "after death."),
    },
    "w_pm_conc": {
        "value": 22, "unit": "Beta concentration", "prev_vintage": 25,
        "why": ("Widened back: the cohort reading rests on FIVE published days this week rather "
                "than six, the series and the SitRep record both stopping at Friday 2026-11-20, "
                "and the Mon->Fri correction that converts it to a whole week is measured on only "
                "two windows and changes sign between them."),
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
                "all FIVE cohort data days the rise in the national cumulative confirmed total "
                "equals that day's published national positives exactly - 72, 109, 67, 43, 39 "
                "(frame.lab_identity_check, 5/5) - and the cumulative totals INSP states in its "
                "own narrative reconcile to the series with a gap of zero on all five days "
                "(frame.cum_stated_vs_series). So there is still no national AGGREGATION lag to "
                "price here, only the specimen->result step, and the week's throughput and pending "
                "improvements are carried by the regime factor rather than by moving this anchor."),
    },
    "case_specimen_to_count_sdlog": {
        "value": [0.55, 1.05], "unit": "log, Uniform", "prev_vintage": [0.55, 1.05],
        "why": ("Unchanged, deliberately, even though the LEVEL of specimen-side pending improved "
                "sharply (scorecard line b). The DISPERSION has not: at the cut Ituri had 0 of 320 "
                "samples in progress and North Kivu 1 of 165, while Bas-Uele had 26 awaiting "
                "processing at Buta with seven of 19 samples declared non-conforming and two "
                "forwarded to the Isiro laboratory, and Nord-Ubangi carried 16 samples over and "
                "had INSP state an 'absolute necessity' to deploy a second testing platform 'as a "
                "matter of urgency to speed up the delivery of results'. A step whose same-day "
                "carry-over runs from 0% in the epicentre to a third of the day's samples in the "
                "periphery needs this width."),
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
        "value": [2.05, 5.30], "unit": "days, Uniform", "prev_vintage": [2.00, 5.00],
        "why": ("SLOWED by a further 5.0% on the central anchor, 3.500 -> 3.675 d, deliberately "
                "much less than the headline queue statistic would justify. Little's law on the "
                "cohort days where BOTH main provinces publish postponements and swabs: "
                "16 November (14 + 21) postponed / (85 + 53) swabbed = 0.254 d, 17 November "
                "(25 + 19) / (69 + 75) = 0.306 d and 19 November (14 + 19) / (10 + 2) = 2.750 d, "
                "mean 1.103 d against 0.469 d a week ago (+135%) - but the ratio of sums, which is "
                "not dominated by one day of collapsed swabbing, is 112/294 = 0.381 d against "
                "104/232 = 0.448 d, i.e. -15% (frame.burial_queue_summary). The same parser "
                "reproduces all three of last week's depths (0.662, 0.316, 0.431) exactly, so both "
                "readings are like-for-like. Swab throughput across the same two provinces ran "
                "138, 144, 16, 12, 67 bodies a day Mon->Fri, mean 75.4 against 79.4 (-5.0%), with "
                "a two-day collapse to 16 and 12 against a previous-week MINIMUM of 65 "
                "(frame.swab_throughput_summary). Ituri's own swab count fell 85, 69, 11, 10, 8 "
                "across the week while it still recorded 87 death alerts on the anchor day. The "
                "level is therefore raised only a little - the pooled queue says faster, the "
                "mean-of-ratios says much slower, the throughput says slightly slower - and the "
                "two-day stoppage is paid for in the dispersion below and in q_deaths. One direct "
                "measurement at the fast end is published: a body intercepted at the Mudzi Bala "
                "point of control on 18 November returned a positive swab on 19 November, one day."),
    },
    "death_to_pm_result_sdlog": {
        "value": [0.80, 1.38], "unit": "log, Uniform", "prev_vintage": [0.75, 1.28],
        "why": ("WIDENED again, and this is where most of the burial channel's news is placed. "
                "Inside one week Ituri ran 85, 69, 11, 10 and 8 swabs a day and North Kivu 53, 75, "
                "5, 2 and 59 - the two channels moved in OPPOSITE directions on the same days and "
                "each spans an order of magnitude - while Tshopo kept three secured bodies at a "
                "morgue pending the arrival of families, Bas-Uele swabbed or secured only 50% of "
                "the bodies intercepted at its crossings with 'none at all elsewhere', and a "
                "positive body was seized from the burial team at Musienene. One national mixture "
                "over channels this far apart in service rate needs more dispersion, not less."),
    },

    # ---------------------------------------------------------------- death composition
    "w_cte_mean": {
        "value": 0.378, "unit": "share of deaths occurring inside a treatment centre",
        "prev_vintage": 0.382,
        "why": ("Trimmed slightly, a marginally SLOWER setting for deaths. The cohort week's "
                "Mon->Fri reading is 67 of 184 = 0.3641 against complete W46's 0.4059 and complete "
                "W45's 0.3737 (frame.composition). Complete W46 is independently confirmed by WHO, "
                "which reports 142 community and 97 treatment-facility deaths in week 46 - exactly "
                "0.4059 - while for week 45 WHO's 149/79 gives 0.3465 against INSP's daily-split "
                "0.3737, a disagreement noted rather than resolved "
                "(frame.expost.who_community_facility_split). The Mon->Fri correction is measured "
                "on the two weeks that have both windows and changes sign (-0.0163 for W45, "
                "+0.0238 for W46, mean +0.0038), giving a corrected cohort value of 0.3679; pooling "
                "complete W46 with the cohort Mon->Fri gives 0.3877. 0.378 sits between them, a "
                "little above the midpoint because the pooled figure rests on 423 deaths and the "
                "corrected one on 184. The daily readings remain volatile - 0.487, 0.292, 0.351, "
                "0.405, 0.261 - and the external picture still disagrees with INSP's own split: "
                "WHO's press conference of 18 November is reported putting two thirds of confirmed "
                "deaths outside treatment centres (w_cte about 0.33) against the roughly 0.59-0.64 "
                "community share INSP's daily line gives "
                "(data/web_research/other_findings_summary.json, item 106)."),
    },
    "w_cte_conc": {
        "value": 15, "unit": "Beta concentration", "prev_vintage": 16,
        "why": ("Widened very slightly: the cohort reading rests on five published days rather "
                "than six, the Mon->Fri correction changes sign between its two windows, and the "
                "external community-death share is disputed by about 5 percentage points."),
    },
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform", "prev_vintage": [0.35, 1.00],
        "why": ("Unchanged: same-day to next-day. The community / intra-treatment-centre split "
                "closes EXACTLY against INSP's own stated day total on 12 of 12 published days "
                "across the cohort week and the previous week, and that stated day total equals "
                "the series increment on 11 of those 12 days, the single exception being "
                "16 November (39 stated against a series rise of 37) "
                "(frame.death_split_check), so a treatment-centre death is in the same day's "
                "national table."),
    },
    "cte_death_to_report_sdlog": {
        "value": [0.50, 0.95], "unit": "log, Uniform", "prev_vintage": [0.50, 0.95],
        "why": ("Unchanged. The width still has to allow the occasional treatment-centre death "
                "that misses its own day's table and lands in the next one, which the daily "
                "split cannot rule out because it closes only at the level of the day total - and "
                "16 November's two-death discrepancy is exactly that kind of event.")},

    # ---------------------------------------------------------------- the batch channel
    "q_cases_mean": {
        "value": 0.150, "unit": "share of the eventually-reported cohort arriving by batch",
        "prev_vintage": 0.155,
        "why": ("Nudged back down. DOWN for: NO new or reactivated health zone on any cohort day - "
                "INSP states that no new health zone was affected on each of 16, 17, 18, 19 and "
                "20 November and the national count stands unchanged at 68 of 178 zones and 248 of "
                "3 104 areas on all five days (frame.health_zone_events), against a new zone "
                "(Watsa) and a reactivation (Kambala) inside last week's cohort; the laboratory "
                "identity holding 5 of 5; the stated cumulative reconciling to the series with a "
                "gap of zero 5 of 5; and Ituri reporting zero samples in progress at the cut. UP "
                "for: Haut-Uele's alert line carried as zero on four of the five cohort days with "
                "three of 13 laboratories functional, which is a province's detection accumulating "
                "off-table; and a dated external statement that DRC suspected cases and deaths are "
                "'temporarily excluded from the official counts pending data standardisation' so "
                "that 'the totals are therefore expected to change' (Contagion Live, 22 November "
                "2026, reporting US CDC figures as of 17 November; "
                "data/web_research/other_findings_summary.json item 117) - a reconciliation "
                "pending by name, although for the suspected columns rather than the confirmed "
                "denominator used here. The explicit pending counts (26 at Buta, 26 then 16 in "
                "Nord-Ubangi) are NOT priced here: they are ordinary specimen->result delay, "
                "already carried by the routine channel. Upper anchor unchanged: WHO's 26 July "
                "reconciliation added 272 of 839 cases = 32.4%."),
    },
    "q_cases_conc": {
        "value": 26, "unit": "Beta concentration", "prev_vintage": 26,
        "why": ("Unchanged. The case-side batch channel still has only a handful of directly "
                "observed instances in the whole record - Yakoma health zone entering with three "
                "pre-accumulated cases on 28 October, the one-day publication outage of "
                "2 November, and last week's Watsa entry and Kambala reactivation - all small, so "
                "neither narrows nor widens this prior.")},
    "q_deaths_mean": {
        "value": 0.212, "unit": "same, for deaths", "prev_vintage": 0.208,
        "why": ("Raised modestly again, on the same two-sided argument as last week. On DELIVERY, "
                "the Ituri harmonisation of 29 October (+314 deaths, stated national cumulative "
                "5 372 in SitRep N°169, withdrawn the next day) has now gone TWENTY days without "
                "being re-applied - the series runs 5 568, 5 593, 5 630, 5 678, 5 715, 5 752, "
                "5 775 on the pre-harmonisation path and no cohort-week death increment "
                "approaches the backlog-dump screen's 56.2 "
                "(frame.harmonisation_followup, frame.backlog_dump_screen). On SIZE, the week "
                "again measured how many deaths can only ever be attributed retrospectively: "
                "Ituri recorded 87 death alerts on the anchor day and swabbed eight bodies, with "
                "22 burial failures (23%) and 14 alerts postponed; only 50% of the bodies "
                "intercepted at Bas-Uele's crossings were swabbed or secured and 'none at all "
                "elsewhere'; a body intercepted at Pk25 Koteli could not be swabbed because of a "
                "total strike; Tshopo held three secured but unswabbed bodies at a morgue pending "
                "families; and a body that had tested positive was seized from the burial team at "
                "Musienene. Against that, the new dated statement that a data standardisation is "
                "pending and totals are 'expected to change' is the first evidence in three weeks "
                "that the channel may actually fire, which is taken in H_deaths rather than here. "
                "Upper anchor unchanged - WHO's 26 July reconciliation added 174 of 470 deaths = "
                "37.0%."),
    },
    "q_deaths_conc": {
        "value": 17, "unit": "Beta concentration", "prev_vintage": 17,
        "why": ("Unchanged and still wide. Three weeks of follow-up have shown this channel "
                "publish a large jump, withdraw it and then do nothing for twenty days, while the "
                "stock of never-swabbed deaths it would have to clear kept growing. A distribution "
                "that must cover both 'nothing at all' and 'a 314-death exercise' belongs wide."),
    },
    "H_cases": {
        "value": [0.28, 0.27, 0.16, 0.10, 0.19], "scale": 13,
        "prev_vintage": [0.27, 0.27, 0.16, 0.10, 0.20],
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("Shifted 0.01 further towards +1, out of >+4. The epicentre's laboratory backlog "
                "is empty at the cut - all 15 of Ituri's laboratories operational and 320 samples "
                "tested with none left in progress - and North Kivu's same-day carry-over is down "
                "to 0.6%, so the fast catch-up route is demonstrably clear for about 85% of the "
                "burden. The move is only 0.01 because the slow route is not: Bas-Uele has 26 "
                "samples awaiting processing and declared seven of 19 non-conforming on the anchor "
                "day, Nord-Ubangi carried 16 over and needs a second platform 'as a matter of "
                "urgency', and Haut-Uele has three of 13 laboratories functional and no alert line "
                "on four of five cohort days."),
    },
    "H_deaths": {
        "value": [0.12, 0.18, 0.19, 0.14, 0.37], "scale": 12,
        "prev_vintage": [0.12, 0.17, 0.18, 0.14, 0.39],
        "unit": "same, for deaths",
        "why": ("0.02 moved OUT of >+4 into +2 and +3, reversing a three-week drift, because for "
                "the first time since the withdrawn Ituri exercise there is a DATED statement that "
                "a reconciliation is actually under way: Contagion Live of 22 November 2026 "
                "reports that DRC suspected cases and deaths are temporarily excluded from the "
                "official counts pending data standardisation and that the totals are expected to "
                "change. The mass stays heavily beyond +4 - 0.37 against 0.19 for cases - because "
                "the source is single, gives no size and no date for the revised figures, the "
                "Ituri exercise itself has now been silent for twenty days, and a death that was "
                "never swabbed can only enter by an administrative reconciliation rather than on "
                "a laboratory's timetable."),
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
        minus = rng.random(n) < P["cut0_minus1_prob"]
        cut0 = np.where(minus, P["cut0_offset_days"] - 1.0, float(P["cut0_offset_days"]))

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
    assert fr["cut0_anchor_literal_offset_days"] == PARAMS["cut0_offset_days"]["value"] - 1, \
        "the anchor-literal cut is not exactly one day earlier; the mixture is mis-specified"
    assert frame["insp_publication_lag"]["anchor_published_on_or_before_week_end"], \
        "the anchor's SitRep was not published on or before current_week_ending"
    assert frame["expost"]["ingestion_vs_publication"]["verdict"] == \
        "ingestion lag, not publication pause", \
        "the ex-post ingestion test did not resolve; the cut convention is unsupported"
    assert fr["current_week_ending_is_sunday"]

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
                         "minus1_prob_target": PARAMS["cut0_minus1_prob"]["value"],
                         "minus1_prob_realised": float(np.mean(cut0 < PARAMS["cut0_offset_days"]["value"])),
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

    # ---- pure-cut re-runs: the two readings on their own, plus the spec-literal one.  These are
    # what the hand-check compares against (a mixture's median is not the mixture of medians) and
    # what §9 of the note publishes as the cut0_4 / cut0_5 / cut0_6 scenarios.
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
    print("case marginal delay median %.2f d ; death %.2f d ; regime x%.3f ; cut0<base share %.4f"
          % (diag["calibration"]["case_marginal_delay_median_days"],
             diag["calibration"]["death_marginal_delay_median_days"],
             diag["regime_multiplier"]["median"],
             diag["cut0_mixture"]["minus1_prob_realised"]))


if __name__ == "__main__":
    main()
