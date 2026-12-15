#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the 2026 Bundibugyo
outbreak in DRC.  Vintage 2026-12-15; cohort = ISO week 2026-W50 (Mon 2026-12-07 - Sun 2026-12-13).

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

THIS VINTAGE.  The repository series runs to Saturday 2026-12-12, so SIX of the cohort week's
seven data days are observed and the cohort SUNDAY is not.  anchor_date is therefore 2026-12-12
(13 210 / 6 598, SitRep N°212) and it coincides EXACTLY with the publication cut: the last INSP
report ingested anywhere in this repository is the one published 2026-12-13 for data day
2026-12-12, i.e. the corpus boundary is 'everything published up to and including
current_week_ending'.  cut_0 = 5 is therefore observed rather than assumed and the weight on the
data-day reading (cut_0 = 6, a row the series does not have) is held at 0.15.
Each draw carries ONE cut sequence, so the coherence identities hold exactly on every draw.

The published numbers are marginal quantiles of that joint distribution, so the identities hold
only approximately for the medians.

Every judgement call is a named entry of PARAMS carrying its justification and its 2026-12-08
value.  Every observed current-outbreak number comes from the frame JSON, which is built from
in-repo files only.

SciPy is absent on this image: the normal CDF (Hart/West rational approximation) and the
regularised lower incomplete gamma (Numerical-Recipes series / continued fraction) are implemented
in NumPy below and checked against closed-form values in the self-check script.

Safety boundary: population-level surveillance and reporting-delay statistics only.  No
laboratory, diagnostic, clinical or other operational-protocol content is used anywhere.

Run:  /usr/bin/python3 -I reasoning/code/2026-12-15_future-underreporting-full_model.py
"""
import csv
import json
import os
from datetime import date, timedelta

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CODE = os.path.join(REPO, "reasoning", "code")
FRAME_PATH = os.path.join(CODE, "2026-12-15_future-underreporting-full_frame.json")
DIAG_PATH = os.path.join(CODE, "2026-12-15_future-underreporting-full_diagnostics.json")
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-15_full.csv")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

# central 10..90% intervals -> percentile levels, ascending
PCTS = ([5, 10, 15, 20, 25, 30, 35, 40, 45] + [50] + [55, 60, 65, 70, 75, 80, 85, 90, 95])

N_DRAWS = 400_000
SEED = 20261215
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
# PARAMS - every judgement call, with its justification and its 2026-12-08 value
# =====================================================================
PARAMS = {
    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 5, "unit": "days after the cohort Monday (2026-12-07)", "prev_vintage": 5,
        "why": ("HELD at 5, on exactly the same three repository facts as last vintage, all of "
                "which still hold. The cohort week is Mon 2026-12-07 - Sun 2026-12-13. The "
                "publication-based rule used in every vintage of this note - 'everything "
                "PUBLISHED up to and including horizon_week_ending', INSP publishing data day D "
                "on D+1 - puts the cut at data day SATURDAY 2026-12-12, published Sunday "
                "2026-12-13, which is day 5 after the cohort Monday. (i) The INSP publication lag "
                "is 1 day on 80 of the 81 data days since 2026-09-20, the sole exception being "
                "data day 2026-10-11 published 2026-10-13 (frame.insp_publication_lag). (ii) The "
                "pharma summary states the convention in INSP's own words on all six cohort days "
                "- 'INSP reported for D (reported D+1)' "
                "(frame.publication_convention_pharma, 6/6 at lag 1). (iii) The LAST INSP report "
                "ingested anywhere in this repository is the one published 2026-12-13 for data "
                "day 2026-12-12, so the corpus boundary IS the cut "
                "(frame.insp_publication_lag.corpus_boundary_equals_week_end = true). The cut "
                "data day is also exactly anchor_date (2026-12-12, 13 210 / 6 598), so nothing "
                "about the cut has to be assumed."),
    },
    "cut0_plus1_prob": {
        "value": 0.15, "unit": "probability that cut_0 is the data-day reading 6 rather than 5",
        "prev_vintage": 0.15,
        "why": ("UNCHANGED, because the observational situation is identical to last vintage's: "
                "the series ends at Saturday 2026-12-12 and the cohort Sunday row 2026-12-13 is "
                "absent (frame.insp_publication_lag.dataday_reading_row_observed = false), while "
                "the publication reading is exactly what the repository holds. The weight is not "
                "taken to zero because the question - does 'reported by current_week_ending' mean "
                "published by that date or as of that date - remains a definition rather than a "
                "fact, the Sunday row certainly exists at INSP, and the task's own anchor "
                "definition is framed on data days. Each draw carries ONE cut sequence, so the "
                "coherence identities are untouched; the mixture widens the LOWER tail of "
                "unreported_this_week. Both pure readings are published as the cut0_5 and cut0_6 "
                "scenarios, and cut0_5_pure is the like-for-like comparison with every earlier "
                "vintage."),
    },

    # ---------------------------------------------------------------- occurrence tilt
    "occurrence_tilt_r_mean": {
        "value": 0.001, "unit": "log per day", "prev_vintage": 0.003,
        "why": ("Trimmed 0.002, an effect smaller than Monte-Carlo noise on every published "
                "number. The cohort week has six of its seven days, so the week-over-week "
                "readings are taken on MATCHED Mon-Sat windows: W50 370 cases against W49's 392 "
                "= log -0.00825/day, and 214 deaths against 250 = -0.02221/day; the preceding "
                "complete-week pair W49/W48 gives -0.00180/day for cases and +0.02699/day for "
                "deaths (frame.occurrence_tilt_readings). The four readings now span -0.022 to "
                "+0.027 with a mean of -0.00132/day, where a week ago the mean was +0.00405. "
                "The external anchor has NOT moved and is now a week stale: epiforecasts' "
                "development build was re-fetched at this vintage's cut-off and is unchanged "
                "(data as of 4 December 2026, page last updated 8 December 2026), still giving a "
                "latest growth rate of -0.002 to +0.009 per day at 30% (-0.019 to +0.031 at "
                "90%), midpoint +0.0035. +0.001 is roughly the midpoint of the two anchors and "
                "sits inside both."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.024, "unit": "log per day", "prev_vintage": 0.024,
        "why": ("Unchanged. The four report-date readings now span -0.022 to +0.027/day, the "
                "cohort's own daily confirmation line swings 48, 68, 81, 68, 53, 52 and its "
                "daily death line 32, 29, 50, 50, 30, 23, and epiforecasts' 90% interval on the "
                "latest growth rate alone spans -0.019 to +0.031. The sd keeps every reading "
                "inside about one standard deviation."),
    },

    # ---------------------------------------------------------------- timeliness regime
    "regime_log_mean": {
        "value": 0.021, "unit": "log multiplier on reporting-side medians", "prev_vintage": 0.018,
        "scorecard": {
            "testing_throughput_and_positivity": -0.002,
            "measured_specimen_pending_at_the_cut": -0.006,
            "laboratory_and_sampling_network": +0.004,
            "alert_table_and_investigation": +0.002,
            "contact_followup": +0.003,
            "publication_and_observability": +0.004,
            "security_and_stoppage": +0.016,
        },
        "why": ("Nudged up 0.003, to exp(0.021) = 1.021, i.e. reporting-side medians about 2.1% "
                "slower than their anchored component medians - about an eighth of one standard "
                "deviation of the regime factor itself. The scorecard sums exactly to the value "
                "(asserted in the check script) and every comparison is matched Mon-Sat, because "
                "the cohort week has six observed days. NOTE: the burial queue's own deterioration "
                "is NOT in this scorecard - it is carried, as in every vintage, by "
                "death_to_pm_result_median - so there is no double counting. "
                "(a) TESTING -0.002, held. The national 'of N samples analysed, M (x%) were "
                "positive' line is NOT published for any cohort data day, so the national reading "
                "every previous vintage used does not exist; the like-for-like replacement is the "
                "two-province (Ituri + North Kivu, ~94% of confirmations) receipt total on the "
                "days both provinces published: 499.0 -> 506.8 samples received a day (+1.55%) "
                "with the pooled positivity proxy 12.98% -> 12.33% (-0.64 pt) "
                "(frame.provincial_testing.change). Flat throughput at a falling yield is more "
                "screening per confirmation, the same small credit as last week. "
                "(b) MEASURED SPECIMEN-SIDE PENDING -0.006, a smaller credit than last week's "
                "-0.009. At the cut North Kivu had 6 of 306 samples still under analysis (2.0%) "
                "and Ituri published nothing; across the cohort week North Kivu ran 0.0, 0.0, "
                "0.66, 3.23, 11.60, 1.96% pending and Ituri 0% on each of the four days it "
                "published (frame.provincial_testing.pending_pct_by_day). That is clear, but it "
                "is less well observed than last week, when BOTH provinces published at the cut: "
                "Ituri's laboratory line is MISSING on 2026-12-10 and on the cut day itself "
                "(frame.provincial_testing.provinces_missing_a_published_lab_line_in_cohort). "
                "(c) LABORATORY AND SAMPLING NETWORK +0.004, up from +0.002. Haut-Uele remained "
                "at three of 13 laboratories (23%) on 8 and 9 December with a point-of-entry "
                "report completeness of 23.5% on 9 December attributed to connectivity and "
                "mobility; Tshopo collected and received 46 samples over 7-11 December for ONE "
                "sample analysed with a valid result; Bas-Uele carried 36 samples in report "
                "between its health-zone offices and its laboratory, analysing none on "
                "11 December; and Haut-Uele's own provincial health chief publicly asked on "
                "14 December for round-the-clock laboratory staffing because samples arriving at "
                "night wait hours for a result (ACP, 14 December 2026). "
                "(d) ALERT TABLE AND INVESTIGATION +0.002, down from +0.004. Seven provinces "
                "transmitted alert data on ALL SIX cohort days, alert volume ran 4 400-5 944 a "
                "day, and the transfer share of investigated suspects recovered sharply to "
                "52.5% and 68.0% on the two days the table states it, against a falling "
                "51.5-45.3% line a week ago (frame.alert_table). The charge is not zero because "
                "a NEW gap opened one step earlier: only 370 of 439 validated alerts were "
                "investigated on 10 December (84.3%), 439 of 510 on 11 December (86.1%) and 374 "
                "of 447 on 12 December (83.7%), where a week ago every validated alert was "
                "recorded as investigated. "
                "(e) CONTACT FOLLOW-UP +0.003, down from +0.005. The collapse stopped and partly "
                "reversed: the national denominator ran 31 581, 30 215, 30 309, 30 877, 31 420, "
                "31 353 across the cohort days against a fall from 39 496 to 28 319 in the four "
                "days before, and the rate ran 81.2, 81.6, 83.8, 80.0, 82.8, 82.0% (mean 81.9% "
                "against 81.5%) (frame.contact_followup_series). It is still a charge because the "
                "rate is far below the 95% threshold, Haut-Uele stood at 63.9% and North Kivu at "
                "76.5% on 10 December, three provinces have no contact under follow-up at all, "
                "and Africa CDC's framing is unchanged - about 27% of expected contacts "
                "identified and only 11% of new cases coming from people already on contact "
                "lists. "
                "(f) PUBLICATION AND OBSERVABILITY +0.004, up from +0.002. The cut data day is "
                "observed and was published at a one-day lag, so p_0 is unaffected; but the "
                "cohort SUNDAY (2026-12-13) is absent from both the series and the SitRep record, "
                "two INSP reports published by the information cut-off (data days 2026-12-13 and "
                "2026-12-14) are not in the corpus, and - new this vintage - the national "
                "laboratory IDENTITY CHECK that has pinned the case channel in every previous "
                "vintage (series increment == published national positives) cannot be run at all, "
                "because INSP's national positives line is not published for any cohort day. "
                "Losing a check is not the same as failing it, which is why the charge is small; "
                "the weaker substitutes - INSP's own stated cumulative totals reconciling to the "
                "series with a gap of zero 6/6, and the community/treatment-centre death split "
                "closing against the stated day total and the series increment 6/6 - both hold. "
                "(g) SECURITY AND STOPPAGE +0.016, held at last week's level but now carried by "
                "stoppage as much as by violence. Reuters and Al Jazeera (10-11 December 2026) "
                "report that fighting cut SEVEN Ituri health zones off from humanitarian aid for "
                "about two weeks, that health workers could not monitor 1 000 contacts there and "
                "that TESTING AND SAFE BURIALS were prevented; WHO's Catherine Smallwood "
                "(8 December) reports 18 of Nizi's 20 health facilities closed and about 80% of "
                "the population displaced, with more than 30 responders relocated or evacuated. "
                "INSP names strike movements of health personnel among its coordination "
                "challenges on ALL SIX cohort days and, on 12 December, gives them an explicit "
                "operational effect on the functioning of the health areas and facilities; the "
                "Bunia safe-burial teams and their drivers struck on 7-9 December over more than "
                "two months of unpaid wages, leaving seven bodies unburied (TV5MONDE Afrique via "
                "Tchadinfos, 9 December; an AP photograph dates the protest to 7 December); the "
                "Beni safe-and-dignified-burial pillar was on strike over three months of arrears "
                "until 14 December (ACP); a pay commission was sequestered at the Ganga "
                "health-zone office in Bas-Uele on 11-12 December; the Butuhe point of control "
                "remains closed; and security constraints kept community relays out of villages "
                "in the Pawa and Boma Mangbetu health zones on 12 December. Against all that, no "
                "new mass-displacement event is recorded INSIDE the cohort week, Bafwasende's "
                "health and response activities restarted on 7 December after about six weeks, "
                "and North Kivu's ambulances completed all 38 and all 40 journeys requested on "
                "11 and 12 December. On balance the level is held. Sum = +0.021."),
    },
    "regime_log_sd": {
        "value": 0.160, "unit": "log", "prev_vintage": 0.155,
        "why": ("WIDENED a second notch. The indicators still point in OPPOSITE directions - the "
                "laboratory, the alert table and contact follow-up all improved while the burial "
                "channel, the stoppages and the cut-off zones all worsened - and this vintage "
                "ALSO loses an observable: the national laboratory identity check cannot be run, "
                "and Ituri published no laboratory line on two of six cohort days including the "
                "cut day. A regime read off fewer and more discordant indicators deserves more "
                "spread. 0.160 spans roughly 0.79x-1.33x on the reporting-side medians at 90%."),
    },
    "regime_clip": {
        "value": [0.68, 1.50], "unit": "multiplier", "prev_vintage": [0.68, 1.50],
        "why": ("Unchanged; keeps the regime multiplier inside a physically sensible range, so "
                "that no draw can make reporting faster than a third again or slower than half "
                "again relative to the anchored component medians."),
    },

    # ---------------------------------------------------------------- case composition
    "w_pm_mean": {
        "value": 0.361, "unit": "share of confirmations that are community post-mortem",
        "prev_vintage": 0.371,
        "why": ("Trimmed 0.010, a FASTER setting for cases, because a post-mortem confirmation "
                "carries the whole onset-to-death interval before any swab is taken. Last week's "
                "spike has largely unwound: the cohort's six observed days give 121 community "
                "post-mortem confirmations among 370 cases = 0.3270, against complete W49 0.4093, "
                "complete W48 0.3271, complete W47 (three parsed days) 0.3112 and complete W46 "
                "0.3213 (frame.composition). The daily ratio runs 0.313, 0.221, 0.432, 0.397, "
                "0.283, 0.269 - volatile, and below 0.33 on four of six days. The missing-Sunday "
                "correction measured on complete W49 is +0.0062, but it is applied at HALF "
                "strength (+0.0031, giving a corrected cohort reading of 0.3301) because that "
                "correction has just failed its first ex-post test in both shares: the "
                "2026-12-08 vintage measured -0.0039 on W48 and the realised W49 correction is "
                "+0.0062, opposite in sign (frame.composition.derivation.expost_correction_test). "
                "Pooling complete W49 with the corrected cohort gives 0.3746 on 844 cases, and "
                "the same 70/30 rule gives 0.3613 (frame.composition.derivation). The direction "
                "is corroborated by the week's own death split: deaths inside treatment centres "
                "rose to 43.5% of the day total, so proportionally fewer deaths - and so fewer "
                "case confirmations - are arriving by the post-mortem route."),
    },
    "w_pm_conc": {
        "value": 20, "unit": "Beta concentration", "prev_vintage": 22,
        "why": ("LOOSENED again, from 22 to 20, for a reason the data has now supplied rather "
                "than a reason of principle: the partial-window correction this estimator depends "
                "on was shown to be wrong in sign when complete W49 became observable, and the "
                "weekly readings now swing 0.3212, 0.3112, 0.3271, 0.4093, 0.3270 across five "
                "weeks - a +0.08 jump followed by a -0.08 fall. A share that moves like that "
                "should be drawn from a wider prior."),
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
        "why": ("Unchanged in LEVEL, deliberately, although the check that pinned it is gone. "
                "Every previous vintage justified this level by the national laboratory identity "
                "- the rise in the cumulative confirmed total equalling that day's published "
                "national positives - which cannot be run this week because INSP's national "
                "positives line is not published for any cohort day "
                "(frame.lab_identity_check is empty for the cohort). What does still hold is the "
                "weaker aggregation check: INSP's own stated cumulative totals reconcile to the "
                "series with a gap of ZERO on all six cohort days "
                "(frame.cum_stated_vs_series, 6/6), which rules out a lag between INSP's "
                "narrative and the series but not between the laboratory and INSP. Moving the "
                "level with no positive evidence in either direction would be guessing, so the "
                "loss of the check is priced in the DISPERSION instead (see "
                "case_specimen_to_count_sdlog) and in the regime scorecard's line (f)."),
    },
    "case_specimen_to_count_sdlog": {
        "value": [0.55, 1.15], "unit": "log, Uniform", "prev_vintage": [0.55, 1.05],
        "why": ("WIDENED at the top, from 1.05 to 1.15, and this is where the lost identity check "
                "is priced. For eight vintages the specimen->count step has been held narrow "
                "because a daily identity tied the national count to the day's laboratory "
                "positives; this week that identity is unobservable. The provincial evidence that "
                "replaces it is good but incomplete - North Kivu 2.0% pending at the cut, Ituri "
                "silent at the cut and on 10 December, North Kivu at 11.6% pending on "
                "11 December, Bas-Uele carrying 36 samples between its health zones and its "
                "laboratory and Tshopo returning one valid result from 46 samples over five days. "
                "A step that can no longer be verified daily, and whose provincial readings range "
                "from 0% to 11.6% carry-over inside one week, needs more dispersion, not a "
                "different centre."),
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
        "value": [2.12, 6.12], "unit": "days, Uniform", "prev_vintage": [2.05, 5.65],
        "why": ("SLOWED by 0.271 d on the central anchor, 3.850 -> 4.121, more than unwinding "
                "last week's -0.250 and putting the channel slower than at any vintage since "
                "2026-11-24. The move is the MEDIAN of the three defensible like-for-like "
                "readings of the burial queue's Little's-law depth "
                "(frame.burial_queue_summary), which is the same rule the 2026-12-08 vintage "
                "applied, with ONE change of definition: that vintage's "
                "'two-province-cohort-against-Ituri-only-previous' reading is dropped, because "
                "North Kivu now has qualifying readings in BOTH weeks and that comparison is no "
                "longer like for like. The three readings are: "
                "(i) ITURI ONLY, same augmented rule on both weeks: W49 57 postponed / 308 "
                "swabbed = 0.185 d on six days against W50 65/286 = 0.227 d on five days, a "
                "change of +0.042 d. "
                "(ii) TWO PROVINCES, STRICT parse only on both weeks: 0.573 -> 0.972 d, +0.399 d. "
                "(iii) TWO PROVINCES, AUGMENTED on both weeks (adding the days on which INSP "
                "states the queue from the other side, as the NEXT day's 'including N postponed "
                "from the previous day'): 0.635 -> 0.907 d, +0.271 d. "
                "The median is +0.271 and 0.271 is applied as an ABSOLUTE move, because that is "
                "what Little's law delivers. The deterioration is driven by North Kivu, whose "
                "augmented depth went 1.101 -> 1.470 d: it swabbed only TWO bodies on 8 December "
                "against 69 burials carried out, with eight swab failures, and ended five of six "
                "cohort days with 76-99 alerts postponed. Removing that one extreme day still "
                "leaves the two-province change at +0.163 d "
                "(frame.burial_queue_summary.two_province_change_excl_NK_8Dec), so the direction "
                "does not depend on it. The qualitative record says the same thing: the Bunia "
                "safe-burial teams struck on 7-9 December over unpaid wages leaving seven bodies "
                "unburied, the Beni burial pillar was on strike until 14 December over three "
                "months of arrears, and Reuters reports safe burials prevented outright in seven "
                "cut-off Ituri health zones. Note the cross-current that keeps the move from "
                "being larger: swab THROUGHPUT rose 21.3% on matched Mon-Sat windows (86.7 -> "
                "105.2 bodies a day across the two provinces, frame.swab_throughput_matched_mon_sat) "
                "- the teams are swabbing more bodies than last week, but the alert inflow rose "
                "faster still."),
    },
    "death_to_pm_result_sdlog": {
        "value": [0.80, 1.38], "unit": "log, Uniform", "prev_vintage": [0.80, 1.38],
        "why": ("Unchanged in level of dispersion on the component; the vintage's extra "
                "uncertainty about this channel is placed in the HALF-WIDTH of the median's "
                "uniform instead (1.80 -> 2.00 d), because what the ex-post record now shows is "
                "instability of the LEVEL, not of the within-week spread. The case for width "
                "remains overwhelming: Ituri and North Kivu differ by a factor of six in queue "
                "depth in the same week (0.227 d against 1.470 d), North Kivu's own daily swab "
                "count ran 77, 2, 83, 57, 68, 58, and Tshopo swabbed 1, 1, 1, 0, 1 and 3 bodies "
                "against 11, 12, 8, 13, 17 and 12 death alerts."),
    },

    # ---------------------------------------------------------------- death composition
    "w_cte_mean": {
        "value": 0.400, "unit": "share of deaths occurring inside a treatment centre",
        "prev_vintage": 0.376,
        "why": ("RAISED 0.024, the largest move this parameter has made, and a FASTER setting for "
                "deaths because it routes more of them through the same-day treatment-centre "
                "channel. Cohort reading 93 of 214 = 0.4346 on six days; the missing-Sunday "
                "correction measured on complete W49 is -0.0104 but is applied at HALF strength "
                "(-0.0052, giving 0.4294) for the same ex-post reason as w_pm - the 2026-12-08 "
                "vintage measured +0.0104 on W48 and the realised W49 correction is -0.0104, "
                "opposite in sign. Pooling complete W49 (0.3576 on 302 deaths) with the corrected "
                "cohort gives 0.3874 on 516 deaths, and the same 70/30 rule gives 0.4000 "
                "(frame.composition.derivation). The daily readings remain volatile - 0.531, "
                "0.483, 0.300, 0.460, 0.500, 0.391 - but for the first time the external picture "
                "AGREES with INSP's own split rather than sitting below it: the WHO "
                "Director-General told the UN Security Council on 9 December 2026 that six in ten "
                "Ebola deaths occurred outside treatment centres, i.e. w_cte about 0.40, where "
                "WHO's November framing had been two thirds outside (w_cte about 0.33). That "
                "agreement is why the parameter is allowed to move this far in one week."),
    },
    "w_cte_conc": {
        "value": 15, "unit": "Beta concentration", "prev_vintage": 16,
        "why": ("Loosened one notch, from 16 to 15, for the same reason as w_pm_conc: the "
                "partial-window correction has been shown unreliable in sign, the cohort week is "
                "six days rather than seven, and the weekly readings now span 0.3576-0.4346 "
                "across two consecutive weeks. A single-week move of +0.024 in a composition "
                "share should widen the band, not narrow it."),
    },
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform", "prev_vintage": [0.35, 1.00],
        "why": ("Unchanged: same-day to next-day. The community / intra-treatment-centre split "
                "closes EXACTLY against INSP's own stated day total on all six observed cohort "
                "days, and that stated day total equals the series increment on all six "
                "(frame.death_split_check, 6/6 and 6/6). A treatment-centre death is in the same "
                "day's national table. This is now the ONLY daily identity the cohort week "
                "supplies, the national laboratory one having gone, which is a further reason not "
                "to disturb it."),
    },
    "cte_death_to_report_sdlog": {
        "value": [0.50, 0.95], "unit": "log, Uniform", "prev_vintage": [0.50, 0.95],
        "why": ("Unchanged. The width still has to allow the occasional treatment-centre death "
                "that misses its own day's table and lands in the next one, which a split that "
                "closes only at the level of the day total cannot rule out.")},

    # ---------------------------------------------------------------- the batch channel
    "q_cases_mean": {
        "value": 0.175, "unit": "share of the eventually-reported cohort arriving by batch",
        "prev_vintage": 0.165,
        "why": ("Raised 0.010, and for the first time in this series the reason is a batch "
                "exercise INSP has ANNOUNCED rather than an inference from disruption. From "
                "6 December 2026 and on every cohort data day to 12 December, INSP reports among "
                "the day's highlights that a work of HARMONISATION AND RECONCILIATION of the data "
                "is under way between the Data Management pillar and the provinces of ITURI and "
                "TSHOPO, that a harmonisation meeting with stakeholders will be held for "
                "validation, that it is consolidating the national MVE-17 database and "
                "identifying discordances and missing data requiring correction or validation by "
                "the provincial teams, and - explicitly - that THE FIGURES CURRENTLY PUBLISHED "
                "FOR ITURI AND TSHOPO MAY STILL BE REVISED "
                "(frame.data_harmonisation_exercise, 7/7 days). This is the first announced "
                "reconciliation since the Ituri exercise of 29 October 2026 that was published "
                "and withdrawn the next day. It is worth +0.012. "
                "AGAINST, worth -0.002: no new or reactivated health zone on any cohort day - the "
                "national count stands unchanged at 69 of 178 zones and 249 of 3 104 areas on all "
                "six (frame.health_zone_events); the stated cumulative reconciling to the series "
                "with a gap of zero 6/6; no backlog-dump exceedance in either metric (the "
                "cohort's largest case increment, 81 on 9 December, sits below the screen's "
                "104.1, and the largest death increment, 50, below 56.0); the alert table "
                "complete at seven provinces on all six days; and Bafwasende's health and "
                "response activities restarting on 7 December after about six weeks, which "
                "RECONNECTS a zone rather than losing one. "
                "The move is held to +0.010 net because much of what the reconciliation would "
                "deliver is re-attribution of deaths already counted nationally to health zones, "
                "not new national totals, and because an unknown and probably large part of the "
                "loss in the seven cut-off Ituri health zones is NEVER-reported rather than "
                "late-reported, and never-reported cases belong to the separate under-reporting "
                "task. Upper anchor unchanged: WHO's 26 July reconciliation added 272 of 839 "
                "cases = 32.4%."),
    },
    "q_cases_conc": {
        "value": 26, "unit": "Beta concentration", "prev_vintage": 26,
        "why": ("Unchanged. The case-side batch channel still has only a handful of directly "
                "observed instances in the whole record - Yakoma entering with three "
                "pre-accumulated cases on 28 October, the one-day publication outage of "
                "2 November, the Watsa entry and Kambala reactivation of week 46, North Kivu's "
                "one-day alert-table absence in week 48 - all small. The newly announced "
                "Ituri/Tshopo reconciliation is a reason to move the MEAN, not yet a reason to "
                "narrow or widen the spread: nothing has been delivered."),
    },
    "q_deaths_mean": {
        "value": 0.230, "unit": "same, for deaths", "prev_vintage": 0.214,
        "why": ("Raised 0.016, reversing last week's trim and then some, on both of this "
                "parameter's legs at once. "
                "On SIZE, the stock of deaths that can only ever be attributed retrospectively "
                "grew: the two-province burial queue deepened from 0.635 d to 0.907 d; North Kivu "
                "swabbed two bodies on 8 December against 69 burials carried out; the Bunia "
                "safe-burial teams struck on 7-9 December leaving seven bodies unburied and "
                "several at the morgue; Reuters reports safe burials prevented in seven cut-off "
                "Ituri health zones; and bodies escaping post-mortem ascertainment are recorded on "
                "four separate cohort days - two bodies linked to an attack in Mandima on "
                "7 December, five bodies intercepted at Ituri points of control without any swab "
                "on 8 December, a Haut-Uele body taken away before the burial team arrived on "
                "11 December, and on 12 December a Tshopo body that could not be intercepted "
                "because the taxi drivers refused to collaborate plus three bodies at Musienene "
                "and Kalunguta not secured because the body bag was refused. "
                "On DELIVERY, which has been frozen for six weeks, something has finally moved: "
                "INSP reports on every cohort day that the national database is being reconciled "
                "with the Ituri and Tshopo provincial bases with a validation meeting pending, "
                "and that 493 confirmed deaths in Ituri are still carried on a separate 'to be "
                "allocated' line (frame.data_harmonisation_exercise). "
                "AGAINST: swab throughput rose 21.3% on matched Mon-Sat windows, and w_cte rose "
                "to 0.400, so proportionally more deaths are occurring where they are counted the "
                "same day. Those are why the move is +0.016 and not larger. Upper anchor "
                "unchanged - WHO's 26 July reconciliation added 174 of 470 deaths = 37.0%."),
    },
    "q_deaths_conc": {
        "value": 17, "unit": "Beta concentration", "prev_vintage": 17,
        "why": ("Unchanged and still wide. Six weeks of follow-up have shown this channel publish "
                "a large jump, withdraw it, do nothing for forty-four days and then announce a "
                "fresh reconciliation whose output nobody has seen. A distribution that must "
                "cover both 'nothing at all' and 'a 314-death exercise' belongs wide."),
    },
    "H_cases": {
        "value": [0.28, 0.27, 0.17, 0.11, 0.17], "scale": 13,
        "prev_vintage": [0.27, 0.27, 0.17, 0.10, 0.19],
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("0.02 moved out of >+4 into +1 and +4. The reason is the announced Ituri/Tshopo "
                "reconciliation with a validation meeting PENDING: a batch exercise that has been "
                "announced and is being worked on daily is far more likely to land inside four "
                "weeks than the dormant channel of the last six weeks. The move is only 0.02 "
                "because the same week supplies the opposite argument - seven Ituri health zones "
                "were cut off from testing for about two weeks, Haut-Uele is still at three of 13 "
                "laboratories with 23.5% point-of-entry reporting completeness, Bas-Uele carried "
                "36 samples between its health zones and its laboratory, and Tshopo returned one "
                "valid result from 46 samples over five days. Cases occurring where no sample can "
                "be taken do not arrive on a laboratory's timetable at all."),
    },
    "H_deaths": {
        "value": [0.15, 0.18, 0.19, 0.14, 0.34], "scale": 12,
        "prev_vintage": [0.13, 0.17, 0.19, 0.14, 0.37],
        "unit": "same, for deaths",
        "why": ("0.03 moved out of >+4 into +1 and +2. The announced reconciliation is "
                "specifically about DEATHS - 493 Ituri deaths sit on a 'to be allocated' line and "
                "INSP says the published provincial figures may still be revised - and it has a "
                "validation meeting pending, which is the first dated delivery prospect this "
                "channel has had since 29 October. Swabbing throughput also rose 21.3%, and a "
                "body that is swabbed is confirmed on a laboratory's timetable rather than an "
                "administrator's. The mass stays heavily beyond +4 - 0.34 against 0.17 for cases "
                "- because a death that is never swabbed can only ever enter by administrative "
                "reconciliation, because the one previous exercise was withdrawn within a day, "
                "and because the one quantified finding about this system's administrative lags "
                "still says they are lengthening (confirmation to recorded outcome, about 20 days "
                "to about 41 days, August to mid-November 2026)."),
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
    assert fr["cohort_days_missing"] == ["2026-12-13"], fr["cohort_days_missing"]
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
