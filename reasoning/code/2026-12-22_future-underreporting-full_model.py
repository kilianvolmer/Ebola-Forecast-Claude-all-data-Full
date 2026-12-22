#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the 2026 Bundibugyo
outbreak in DRC.  Vintage 2026-12-22; cohort = ISO week 2026-W51 (Mon 2026-12-14 - Sun 2026-12-20).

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

THIS VINTAGE'S CUT IS A THREE-POINT MIXTURE, which is new.  The processed numerical series' final
row (2026-12-19) carries recovered and isolation figures but BLANK cumulative confirmed
cases/deaths, so anchor_date is 2026-12-18 (13 566 / 6 800), the cohort FRIDAY.  The INSP
situation report for data day 2026-12-19 (N°219) IS in the repository corpus and states
71 new cases, 43 deaths and cumulative 13 637 / 6 843, exactly anchor + day.  So:
    cut_0 = 5  PUBLICATION reading  - everything INSP published on or before 2026-12-20,
                                      i.e. data day Saturday 2026-12-19          (prob 0.75)
    cut_0 = 4  SERIES reading       - the processed series' last valued row, 2026-12-18 (0.10)
    cut_0 = 6  DATA-DAY reading     - "as of" the week-ending data day 2026-12-20, a row that
                                      exists nowhere in the repository                (0.15)
Each draw carries ONE cut sequence, so the coherence identities hold exactly on every draw.

The published numbers are marginal quantiles of that joint distribution, so the identities hold
only approximately for the medians.

Every judgement call is a named entry of PARAMS carrying its justification and its 2026-12-15
value.  Every observed current-outbreak number comes from the frame JSON, which is built from
in-repo files only.

SciPy is absent on this image: the normal CDF (Hart/West rational approximation) and the
regularised lower incomplete gamma (Numerical-Recipes series / continued fraction) are implemented
in NumPy below and checked against closed-form values in the self-check script.

Safety boundary: population-level surveillance and reporting-delay statistics only.  No
laboratory, diagnostic, clinical or other operational-protocol content is used anywhere.

Run:  /usr/bin/python3 -I reasoning/code/2026-12-22_future-underreporting-full_model.py
"""
import csv
import json
import os
from datetime import date, timedelta

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CODE = os.path.join(REPO, "reasoning", "code")
FRAME_PATH = os.path.join(CODE, "2026-12-22_future-underreporting-full_frame.json")
DIAG_PATH = os.path.join(CODE, "2026-12-22_future-underreporting-full_diagnostics.json")
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-22_full.csv")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

# central 10..90% intervals -> percentile levels, ascending
PCTS = ([5, 10, 15, 20, 25, 30, 35, 40, 45] + [50] + [55, 60, 65, 70, 75, 80, 85, 90, 95])

N_DRAWS = 400_000
SEED = 20261222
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
# PARAMS - every judgement call, with its justification and its 2026-12-15 value
# =====================================================================
PARAMS = {
    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 5, "unit": "days after the cohort Monday (2026-12-14)", "prev_vintage": 5,
        "why": ("HELD at 5: the PUBLICATION reading, as in every vintage of this note. The cohort "
                "week is Mon 2026-12-14 - Sun 2026-12-20. 'Everything PUBLISHED up to and "
                "including current_week_ending', with INSP publishing data day D on D+1, puts the "
                "cut at data day SATURDAY 2026-12-19, published Sunday 2026-12-20 - five days "
                "after the cohort Monday. Three repository facts pin it. (i) The INSP publication "
                "lag is 1 day on 87 of the 88 data days since 2026-09-20, the sole exception "
                "being data day 2026-10-11 (frame.insp_publication_lag). (ii) The pharma summary "
                "states the convention in INSP's own words on all six cohort days - 'INSP "
                "reported for D (reported D+1)' (frame.publication_convention_pharma, 6/6). "
                "(iii) The LAST INSP report ingested anywhere in this repository is the one "
                "published 2026-12-20 for data day 2026-12-19, so the corpus boundary IS the cut "
                "(frame.insp_publication_lag.corpus_boundary_equals_week_end = true). "
                "WHAT IS NEW: the cut data day is NOT anchor_date this week. The processed "
                "series' 2026-12-19 row carries recovered and isolation figures but BLANK "
                "cumulative confirmed cases/deaths, so anchor_date = 2026-12-18 (13 566 / 6 800). "
                "The INSP report for 2026-12-19 is nevertheless in the corpus "
                "(spread_summary.json, SitRep N°219: 71 new cases, 43 deaths, cumulative "
                "13 637 / 6 843 = exactly anchor + day), so the information existed at the week "
                "end even though the numerical series did not ingest it. That divergence is "
                "priced by cut0_minus1_prob, not by moving this value."),
    },
    "cut0_plus1_prob": {
        "value": 0.15, "unit": "probability that cut_0 is the data-day reading 6 rather than 5",
        "prev_vintage": 0.15,
        "why": ("UNCHANGED. The question it prices - does 'reported by current_week_ending' mean "
                "PUBLISHED by that date or AS OF that date - is a definition rather than a fact, "
                "and the 2026-12-20 data-day row exists nowhere in the repository, neither in the "
                "series nor in the SitRep narrative "
                "(frame.insp_publication_lag.dataday_reading_row_observed = false). The weight is "
                "not taken to zero because that Sunday report certainly exists at INSP and the "
                "task's anchor definition is framed on data days. Each draw carries ONE cut "
                "sequence, so the coherence identities are untouched; the mixture widens the "
                "LOWER tail of unreported_this_week."),
    },
    "cut0_minus1_prob": {
        "value": 0.10, "unit": "probability that cut_0 is the processed-series reading 4",
        "prev_vintage": 0.00,
        "why": ("NEW THIS VINTAGE, and the only structural change to the estimator. The "
                "reference series in data/processed/ carries BLANK cumulative confirmed "
                "cases/deaths on its final row, 2026-12-19, so by the task's own definition "
                "anchor_date = 2026-12-18 - the cohort FRIDAY, four days after the cohort Monday "
                "(frame.frame.anchor_offset_days_after_cohort_monday = 4). A reader who takes the "
                "processed series as the whole of what 'has been reported' is therefore at cut 4, "
                "with BOTH the cohort Saturday and the cohort Sunday carrying no available delay. "
                "Weight 0.10 rather than more because (a) the blank is an ingestion gap, not an "
                "INSP non-publication: the SitRep for 2026-12-19 is in the corpus and its "
                "cumulative totals reconcile exactly to the 12-18 anchor plus the day "
                "(frame.cut_day_row.narrative_cum_equals_anchor_plus_day = true); (b) the same "
                "repository has had this kind of blank twice before (2026-10-07, 2026-10-08) "
                "without the underlying reports being missing; and (c) the publication reading is "
                "the convention every previous vintage used, so changing it wholesale would break "
                "comparability. The mixture widens the UPPER tail of unreported_this_week, which "
                "is the honest direction for a surveillance gap of this kind."),
    },

    # ---------------------------------------------------------------- occurrence tilt
    "occurrence_tilt_r_mean": {
        "value": -0.005, "unit": "log per day", "prev_vintage": 0.001,
        "why": ("MOVED DOWN 0.006, to a clearly negative tilt, because every available reading "
                "has turned negative. Matched report-date windows "
                "(frame.occurrence_tilt_readings): W51/W50 Mon-Sat cases 359 against 370 = "
                "-0.00431/day and deaths 208 against 214 = -0.00406/day; the preceding "
                "complete-week pair W50/W49 gives 438 against 474 = -0.01128/day for cases and "
                "251 against 302 = -0.02642/day for deaths. All FOUR readings are now negative, "
                "with a mean of -0.01152/day, where a week ago the mean was -0.00132 and the "
                "signs were mixed. The external anchor has MOVED and now agrees in sign: "
                "epiforecasts' BVDOutbreakSize development build, re-fetched at this vintage's "
                "cut-off, is updated to data as of 12 DECEMBER 2026 (page updated 15 December), "
                "with a latest growth rate of -0.006 to +0.005 per day at 30% (-0.024 to +0.025 "
                "at 90%), midpoint -0.0005, and R 0.92-1.07 at 30%; its 13 210 laboratory-"
                "confirmed cases at the cut-off reproduce this repository's series at data day "
                "2026-12-12 EXACTLY. -0.005 is close to the midpoint of the two anchors "
                "(-0.0115 in repo, -0.0005 external) and inside both. A negative tilt puts more "
                "of the cohort on the early days of the week, where more delay is available, so "
                "it lowers the headline slightly."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.024, "unit": "log per day", "prev_vintage": 0.024,
        "why": ("Unchanged. The four report-date readings span -0.026 to -0.004/day, the cohort's "
                "own daily confirmation line swings 68, 46, 53, 48, 73, 71 and its daily death "
                "line 43, 32, 31, 26, 33, 43, and epiforecasts' 90% interval on the latest growth "
                "rate alone spans -0.024 to +0.025. The sd keeps every reading inside about one "
                "standard deviation."),
    },

    # ---------------------------------------------------------------- timeliness regime
    "regime_log_mean": {
        "value": 0.027, "unit": "log multiplier on reporting-side medians", "prev_vintage": 0.021,
        "scorecard": {
            "testing_throughput_and_positivity": -0.005,
            "measured_specimen_pending_at_the_cut": -0.001,
            "laboratory_and_sampling_network": +0.005,
            "alert_table_and_investigation": +0.001,
            "contact_followup": +0.008,
            "publication_and_observability": +0.005,
            "security_and_stoppage": +0.014,
        },
        "why": ("Raised 0.006, to exp(0.027) = 1.027, i.e. reporting-side medians about 2.7% "
                "slower than their anchored component medians. The scorecard sums EXACTLY to the "
                "value (asserted in the check script) and every comparison is matched Mon-Sat. "
                "NOTE: the burial queue's own movement is NOT in this scorecard - it is carried, "
                "as in every vintage, by death_to_pm_result_median - so there is no double "
                "counting. "
                "(a) TESTING -0.005, a bigger credit than last week's -0.002. On the days both "
                "epicentre provinces published a laboratory line, two-province receipts rose from "
                "506.8 to 563.8 samples a day (+11.3%) while the pooled positivity proxy fell "
                "from 12.33% to 10.61% (-1.72 pt) (frame.provincial_testing.change). Restricting "
                "to the four weekdays the previous week published gives 580.5 a day (+14.6%) and "
                "10.34% (-2.0 pt), so the direction does not depend on which days are compared. "
                "More screening per confirmation is faster ascertainment. "
                "(b) MEASURED SPECIMEN-SIDE PENDING -0.001, a much smaller credit than last "
                "week's -0.006. For the first time in three vintages BOTH epicentre provinces "
                "published a laboratory line on ALL SIX cohort days, including the cut day "
                "(12 of 12 province-days, against 10 of 12 last week), which is what makes the "
                "reading trustworthy. But the level is worse: pooled across the week the two "
                "provinces left 129 of 3 383 samples unanalysed (3.81%; North Kivu 4.37%, Ituri "
                "3.03%) and at the CUT the pooled pending share was 3.51% (North Kivu 19 of 311 "
                "= 6.11%, Ituri 0 of 231) against North Kivu's 1.96% a week ago. Better observed, "
                "slightly more clogged: the credit nearly cancels. "
                "(c) LABORATORY AND SAMPLING NETWORK +0.005, up from +0.004. Haut-Uele stayed at "
                "three of 13 laboratories (23.1%) on every cohort day and on 19 December "
                "published a sample table that does not reconcile (62 samples against 55 "
                "positives); Bas-Uele returned 22 invalid results among 32 analysed on "
                "18 December, carried 21 samples over on 19 December, asked for authorisation to "
                "destroy samples held more than a month and reported a shortage of analysers, "
                "with INSP naming 'the increase of invalid results linked to sample conservation "
                "delays' as a challenge; Tshopo sampled six of 24 suspected cases on 16 December; "
                "and overheating of laboratory rooms threatening reagent stability is named on "
                "two cohort days. "
                "(d) ALERT TABLE AND INVESTIGATION +0.001, down from +0.002. Seven provinces "
                "transmitted alert data on ALL SIX cohort days, daily alert volume rose 5.4% "
                "(4 921 to 5 186 a day) and the transfer share of investigated suspects ran "
                "57.9-70.8% with a mean of 66.5%, against 52.5% and 68.0% on the only two days "
                "the previous week stated it. Against that, the investigation gap one step "
                "earlier persisted and widened slightly: 75.7, 78.1, 97.2, 82.6, 80.4 and 79.6% "
                "of validated alerts investigated, mean 82.3%, against 83.7-86.1% a week ago "
                "(frame.alert_table). "
                "(e) CONTACT FOLLOW-UP +0.008, up sharply from +0.003, and the largest single "
                "debit of the vintage. The national rate fell from a mean of 81.9% to 75.6% "
                "(74.4, 74.4, 74.4, 73.5, 77.8, 78.9) and the denominator fell 8.9% (30 959 to "
                "28 207) (frame.contact_followup). INSP attributes the fall explicitly to the "
                "strike of response providers in several North Kivu health zones; Beni saw only "
                "32% of its contacts on 17 December with 2 293 lost to follow-up for more than "
                "72 hours, and Rungu in Haut-Uele saw 12 of 131 contacts, 119 of them having "
                "moved after armed exactions. The debit is not larger because the series turned: "
                "73.5% -> 77.8% -> 78.9% on the last three cohort days, after the strike was "
                "lifted on the evening of 17 December. "
                "(f) PUBLICATION AND OBSERVABILITY +0.005, up from +0.004. The national "
                "laboratory IDENTITY CHECK remains unavailable - INSP's 'of N samples analysed, M "
                "(x%) were positive' line is published for no cohort day, a second consecutive "
                "vintage without it; the cohort SUNDAY is absent from both series and narrative; "
                "and - new - the processed numerical series itself failed to ingest the cut day's "
                "cumulative cases and deaths, so the reference series lags its own narrative by "
                "one data day. Against that, the SitRep for every cohort day including the cut "
                "day IS in the corpus, the stated cumulative totals reconcile to the series with "
                "a gap of ZERO on all five series days, and the community/treatment-centre death "
                "split closes against the stated day total 6/6. "
                "(g) SECURITY AND STOPPAGE +0.014, down from +0.016 but still the largest item. "
                "Inside the cohort week: more than a hundred Beni response workers - risk "
                "communication, psychosocial, burial, logistics and security pillars - protested "
                "on 14 December over seven months of arrears, with police warning shots and "
                "vandalism at the health-zone office (Radio Okapi, 15 December 2026); point-of-"
                "control staff in Beni, Oicha and Mabalako struck from 14 December; the Masereka "
                "transit-centre providers struck; INSP records Beni's infection-prevention and "
                "safe-burial activities PARALYSED by demonstrators on 16 December; petrol-bomb "
                "attacks hit two health facilities including MSF's Ebola treatment centre on "
                "16 December, the third time in 40 days (MSF, 17 December 2026); a 'ville morte' "
                "shutdown was called for 16 December and partly observed in Beni; and Beni's "
                "general-hospital morgue was reported holding 98 bodies against 26 places on "
                "18 December. Against all that, and why the level is LOWER than last week: the "
                "burial contractors suspended their strike on 14 December itself, the wider "
                "provider strike was lifted on the evening of 17 December with measurable "
                "recovery on 18-19 December, no new health zone was affected on any cohort day, "
                "no open-ended cut-off of health zones is recorded inside this week, the WHO "
                "Director-General visited Kinshasa, Bunia and Mabalako on 18-20 December, and the "
                "national health ministry committed on 21 December to pay registered responders. "
                "Sum = +0.027."),
    },
    "regime_log_sd": {
        "value": 0.165, "unit": "log", "prev_vintage": 0.160,
        "why": ("WIDENED a third notch. The indicators are more discordant than at any previous "
                "vintage: testing throughput is up 11-15% and both epicentre laboratories "
                "published every single cohort day, while contact follow-up fell 6.3 points, a "
                "multi-pillar strike ran through the middle of the week and treatment centres "
                "were fire-bombed. The national laboratory identity check is still missing and "
                "the reference series now lags its own narrative. A regime read off indicators "
                "that disagree this strongly deserves more spread. 0.165 spans roughly "
                "0.78x-1.35x on the reporting-side medians at 90%."),
    },
    "regime_clip": {
        "value": [0.68, 1.50], "unit": "multiplier", "prev_vintage": [0.68, 1.50],
        "why": ("Unchanged; keeps the regime multiplier inside a physically sensible range, so "
                "that no draw can make reporting faster than a third again or slower than half "
                "again relative to the anchored component medians."),
    },

    # ---------------------------------------------------------------- case composition
    "w_pm_mean": {
        "value": 0.359, "unit": "share of confirmations that are community post-mortem",
        "prev_vintage": 0.361,
        "why": ("Trimmed 0.002 - effectively unchanged, and the quietest this parameter has been "
                "in five vintages. The cohort's six observed days give 129 community post-mortem "
                "confirmations among 359 cases = 0.3593, against complete W50 0.3432, complete "
                "W49 0.4093 and complete W48 0.3271 (frame.composition). The daily ratio runs "
                "0.382, 0.413, 0.377, 0.292, 0.301, 0.394 - the tightest daily spread of any "
                "cohort week so far. The missing-Sunday correction is now estimated as the MEAN "
                "of the three observable Mon-Sat-to-complete corrections (W48 -0.0039, W49 "
                "+0.0062, W50 +0.0162; mean +0.0062) and applied at shrink 0.60, giving "
                "+0.0037 and a corrected cohort reading of 0.3630 "
                "(frame.composition.derivation). Pooling the cohort with complete W50 gives "
                "0.3505 on 796 cases, and the same 70/30 rule gives 0.3593. The shrink is raised "
                "from 0.50 to 0.60 because the correction has now PASSED its second ex-post test "
                "in sign - the 2026-12-15 vintage applied +0.0031 and the realised W50 correction "
                "is +0.0162, the same direction - while failing it badly in magnitude, which is "
                "why the shrink is raised only one notch and the concentration is not tightened."),
    },
    "w_pm_conc": {
        "value": 20, "unit": "Beta concentration", "prev_vintage": 20,
        "why": ("HELD at 20. The sign test on the partial-window correction passed this week, "
                "which argues for tightening; the magnitude test failed by a factor of five "
                "(+0.0031 applied against +0.0155 realised), which argues for loosening. The "
                "weekly readings still swing 0.3271, 0.4093, 0.3425, 0.3593 across four weeks. "
                "Holding is the honest response to two tests that point opposite ways."),
    },

    # ---------------------------------------------------------------- case routine delay
    "case_onset_to_specimen_median_logmean": {
        "value": float(np.log(4.4)), "unit": "log days", "prev_vintage": float(np.log(4.4)),
        "why": ("Unchanged. Anchored on the NEJM correspondence's onset-to-sample median of 4.8 d "
                "(95% CrI 3.5-7.8, n = 129) and on Ebengo et al.'s onset-to-sample Weibull "
                "(shape 1.157, scale 4.859, mean 4.6 d, n = 249) for this outbreak, shaded a "
                "little below the NEJM point because both anchors are early-phase. Nothing in the "
                "cohort week moves these anchors; the week's reporting environment is carried by "
                "the regime factor and by the composition shares instead."),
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
        "why": ("Unchanged in LEVEL. The national laboratory identity that pinned this level for "
                "eight vintages - the rise in the cumulative confirmed total equalling that day's "
                "published national positives - is still unavailable: INSP's national positives "
                "sentence appears for no cohort day (frame.provincial_testing."
                "national_positivity_line_present_anywhere_after_2026_12_05 = false). What does "
                "hold is the weaker aggregation check: INSP's own stated cumulative totals "
                "reconcile to the series with a gap of ZERO on every cohort day the series "
                "carries, and on the cut day the narrative's cumulative equals the 12-18 anchor "
                "plus that day's stated increment exactly. Moving the level with no positive "
                "evidence either way would be guessing."),
    },
    "case_specimen_to_count_sdlog": {
        "value": [0.55, 1.15], "unit": "log, Uniform", "prev_vintage": [0.55, 1.15],
        "why": ("HELD at the widened value. The identity check is still missing, which is why the "
                "width stays; it is not widened further because the provincial substitute "
                "improved materially - both epicentre provinces published a laboratory line on "
                "all six cohort days including the cut day, and the pending shares that replace "
                "the identity are now measured rather than partly inferred (North Kivu 11.9, 0.4, "
                "2.1, 0.0, 5.8, 6.1%; Ituri 0.0, 21.2, 0.0, 0.0, 0.0, 0.0%)."),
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
                "not scaled by the regime factor and no week's surveillance indicators move it.")},

    # ---------------------------------------------------------------- the shared burial channel
    "death_to_pm_result_median": {
        "value": [1.93, 5.93], "unit": "days, Uniform", "prev_vintage": [2.12, 6.12],
        "why": ("SPED UP by 0.194 d on the central anchor, 4.121 -> 3.927, almost exactly "
                "unwinding last week's +0.271. The move is the MEDIAN of the three defensible "
                "like-for-like readings of the burial queue's Little's-law depth "
                "(end-of-day postponed alerts divided by bodies swabbed that day), which is the "
                "rule the 2026-12-08 and 2026-12-15 vintages used, with the same reading set as "
                "last week (frame.burial_queue): "
                "(i) ITURI ONLY, augmented on both weeks: 0.227 -> 0.149 d, a change of "
                "-0.078 d; (ii) TWO PROVINCES, STRICT parse on both weeks: 0.972 -> 0.729 d, "
                "-0.244 d; (iii) TWO PROVINCES, AUGMENTED on both weeks (adding the days on which "
                "INSP states the queue from the other side, as the NEXT day's 'including N "
                "postponed from the previous day'): 0.906 -> 0.713 d, -0.194 d. The median is "
                "-0.194 and is applied as an ABSOLUTE move, because that is what Little's law "
                "delivers; note that applying the weekly CHANGE is equivalent to tracking the "
                "LEVEL, so this is a level-tracking rule and not a random walk. "
                "Both provinces improved: Ituri ended the week with 9 alerts postponed against "
                "62 bodies swabbed, North Kivu with 101 against 65, and the extreme row that "
                "drove last week's deterioration - North Kivu swabbing two bodies on 8 December - "
                "has no counterpart this week. Dropping the deepest single cohort row still "
                "leaves the two-province change at -0.286 d "
                "(frame.burial_queue.two_province_cohort_excl_deepest_row), so the direction does "
                "not depend on one day. Swab THROUGHPUT also rose: Ituri 57.2 -> 60.3 bodies a "
                "day (+5.5%) and North Kivu 57.5 -> 74.0 (+28.7%) "
                "(frame.swab_throughput_matched_mon_sat). "
                "AGAINST the move, and why the half-width stays at 2.00 d: the Beni general-"
                "hospital morgue was reported holding 98 bodies against a 26-place capacity on "
                "18 December with community leaders urging families to stop delaying burials "
                "(Radio Moto and Radio Okapi, 20 December 2026; the sources state most of the "
                "98 are long-unclaimed non-Ebola bodies, so it is an upstream constraint, not a "
                "measure of Ebola burial refusal); INSP records bodies buried without safe and "
                "dignified burial in Tshopo on 17 and 18 December and refusals of post-mortem "
                "swabs in Tshopo and Haut-Uele; Tshopo and Haut-Uele remain outside the channel "
                "entirely; and this measurement has now moved -0.256, +0.271 and -0.194 d in "
                "three consecutive weeks, which is direct evidence that its level is unstable at "
                "the +/-0.3 d scale."),
    },
    "death_to_pm_result_sdlog": {
        "value": [0.80, 1.38], "unit": "log, Uniform", "prev_vintage": [0.80, 1.38],
        "why": ("Unchanged in dispersion on the component; the vintage's extra uncertainty about "
                "this channel stays in the HALF-WIDTH of the median's uniform (2.00 d), because "
                "what the record shows is instability of the LEVEL, not of the within-week "
                "spread. The case for width remains overwhelming: Ituri and North Kivu differ by "
                "a factor of nine in queue depth in the same week (0.149 d against 1.402 d), and "
                "North Kivu's own end-of-day queue ran 99, 96, 110, 108, 101 alerts."),
    },

    # ---------------------------------------------------------------- death composition
    "w_cte_mean": {
        "value": 0.378, "unit": "share of deaths occurring inside a treatment centre",
        "prev_vintage": 0.400,
        "why": ("LOWERED 0.022, a SLOWER setting for deaths because it routes more of them "
                "through the community post-mortem channel instead of the same-day treatment-"
                "centre table. Cohort reading 79 of 208 = 0.3798 on six days, against complete "
                "W50 0.4000 and complete W49 0.3576. The missing-Sunday correction, now the mean "
                "of three observable weeks (W48 +0.0104, W49 -0.0104, W50 -0.0346; mean -0.0115) "
                "applied at shrink 0.60, gives -0.0069 and a corrected cohort reading of 0.3729. "
                "Pooling the cohort with complete W50 gives 0.3908 on 458 deaths, and the same "
                "70/30 rule gives 0.3783 (frame.composition.derivation). The daily readings are "
                "0.395, 0.406, 0.355, 0.462, 0.333, 0.349 - the tightest daily spread this "
                "parameter has shown. The external check still broadly agrees: the WHO Director-"
                "General told the UN Security Council on 9 December 2026 that six in ten Ebola "
                "deaths occurred outside treatment centres, i.e. w_cte about 0.40, so 0.378 sits "
                "just below WHO's framing rather than at odds with it. The move is also coherent "
                "with the week's own story: the Beni treatment centre was fire-bombed twice on "
                "16 December and a 'ville morte' was called the same day, both of which push "
                "deaths out of treatment centres and into the community."),
    },
    "w_cte_conc": {
        "value": 15, "unit": "Beta concentration", "prev_vintage": 15,
        "why": ("HELD at 15. The partial-window correction passed its sign test on this share too "
                "(the 2026-12-15 vintage applied -0.0052 and the realised W50 correction is "
                "-0.0346) but was out by a factor of seven in magnitude, and the weekly readings "
                "span 0.3576-0.4346 across three weeks. A share that moves -0.022 in a week after "
                "moving +0.024 the week before belongs in a wide prior."),
    },
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform", "prev_vintage": [0.35, 1.00],
        "why": ("Unchanged: same-day to next-day. The community / intra-treatment-centre split "
                "closes EXACTLY against INSP's own stated day total on all six cohort days, and "
                "that stated day total equals the series increment on all five cohort days the "
                "series carries (frame.series_vs_narrative). This remains the only daily identity "
                "the cohort week supplies, the national laboratory one still being absent."),
    },
    "cte_death_to_report_sdlog": {
        "value": [0.50, 0.95], "unit": "log, Uniform", "prev_vintage": [0.50, 0.95],
        "why": ("Unchanged. The width still has to allow the occasional treatment-centre death "
                "that misses its own day's table and lands in the next one, which a split that "
                "closes only at the level of the day total cannot rule out.")},

    # ---------------------------------------------------------------- the batch channel
    "q_cases_mean": {
        "value": 0.175, "unit": "share of the eventually-reported cohort arriving by batch",
        "prev_vintage": 0.175,
        "why": ("HELD. The SIZE of the batch channel is unchanged or slightly larger - the "
                "announced Ituri/Tshopo harmonisation has now been reported on every day from "
                "6 to 19 December, FOURTEEN consecutive days, with the 493 unattributed Ituri "
                "deaths unchanged on every one of them and nothing delivered "
                "(frame.data_harmonisation_exercise); the 29 October Ituri exercise is now "
                "51 days un-applied, the 2026-10-30 death cell still reading its pre-"
                "harmonisation 5 058. A reconciliation that keeps not happening does not shrink "
                "the stock it is meant to clear. "
                "AGAINST raising it: no new or reactivated health zone on any cohort day - the "
                "national count stands unchanged at 69 of 178 zones and 249 of 3 104 areas on all "
                "six - and two provinces have now passed 42 days since their last confirmed case "
                "(Sud-Ubangi 88 days, Bas-Uele 71) with Nord-Ubangi four days short, which is a "
                "shrinking rather than a growing periphery; the alert table complete at seven "
                "provinces 6/6; no backlog-dump exceedance in either metric (largest cohort case "
                "increment 73 against a screen of 105.2, largest death increment 43 against "
                "56.8); and the stated cumulative reconciling to the series with a gap of zero. "
                "What has changed is the TIMING, not the size, so the move this week is in H_cases "
                "rather than here. Upper anchor unchanged: WHO's 26 July reconciliation added "
                "272 of 839 cases = 32.4%."),
    },
    "q_cases_conc": {
        "value": 26, "unit": "Beta concentration", "prev_vintage": 26,
        "why": ("Unchanged. The case-side batch channel still has only a handful of directly "
                "observed instances in the whole record, all small, and the announced "
                "Ituri/Tshopo reconciliation has still delivered nothing that can be measured."),
    },
    "q_deaths_mean": {
        "value": 0.230, "unit": "same, for deaths", "prev_vintage": 0.230,
        "why": ("HELD, with the two legs pulling in opposite directions and roughly cancelling. "
                "SIZE DOWN: the two-province burial queue improved from 0.906 d to 0.713 d, swab "
                "throughput rose 5.5% in Ituri and 28.7% in North Kivu, and no open-ended cut-off "
                "of health zones from safe burials is recorded inside the cohort week. "
                "SIZE UP: Beni's general-hospital morgue held 98 bodies against 26 places on "
                "18 December with families urged to stop delaying burials; INSP records bodies "
                "buried without safe and dignified burial in Tshopo on 17 and 18 December and "
                "refusals of post-mortem swabs in Tshopo and Haut-Uele; North Kivu still ended "
                "every reported cohort day with about 100 alerts postponed; and the "
                "treatment-centre arson of 16 December pushes deaths towards the community route. "
                "DELIVERY DOWN: the announced reconciliation is now fourteen days old with "
                "nothing delivered, and on the last two cohort days INSP's record drops the "
                "'validation meeting' language altogether and states only that the backlog of 493 "
                "unattributed Ituri deaths is unchanged. That is a timing signal, taken in "
                "H_deaths. Upper anchor unchanged - WHO's 26 July reconciliation added 174 of 470 "
                "deaths = 37.0%."),
    },
    "q_deaths_conc": {
        "value": 17, "unit": "Beta concentration", "prev_vintage": 17,
        "why": ("Unchanged and still wide. Seven weeks of follow-up have shown this channel "
                "publish a large jump, withdraw it, do nothing for fifty-one days and then "
                "announce a fresh reconciliation whose output nobody has seen. A distribution "
                "that must cover both 'nothing at all' and 'a 314-death exercise' belongs wide."),
    },
    "H_cases": {
        "value": [0.27, 0.26, 0.17, 0.11, 0.19], "scale": 13,
        "prev_vintage": [0.28, 0.27, 0.17, 0.11, 0.17],
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("0.02 moved BACK out of +1 and +2 into >+4, reversing most of last week's move. "
                "Last week the announced Ituri/Tshopo reconciliation with a pending validation "
                "meeting justified pulling batch mass earlier. Two weeks later the exercise has "
                "been announced on fourteen consecutive days, has delivered nothing, and on "
                "18 and 19 December INSP's own record no longer mentions the validation meeting "
                "at all - it reports only that the 493 unattributed Ituri deaths are unchanged "
                "(frame.data_harmonisation_exercise.last_two_cohort_days_drop_the_validation_"
                "meeting = true). An exercise that keeps slipping is less likely to land inside "
                "four weeks, not more. The move is only 0.02 because the counter-pressure is "
                "real and dated: the President put the outbreak in his state-of-the-nation "
                "address on 14 December, the WHO Director-General visited Kinshasa, Bunia and "
                "Mabalako on 18-20 December, and the health ministry committed on 21 December to "
                "a biometric register and regular payment of response personnel - all of which "
                "raise the political cost of an unreconciled national database."),
    },
    "H_deaths": {
        "value": [0.14, 0.17, 0.19, 0.14, 0.36], "scale": 12,
        "prev_vintage": [0.15, 0.18, 0.19, 0.14, 0.34],
        "unit": "same, for deaths",
        "why": ("0.02 moved back out of +1 and +2 into >+4, for the same reason as H_cases and "
                "with the same small size. The reconciliation is specifically about DEATHS - 493 "
                "Ituri deaths on a 'to be allocated' line - and it is exactly that line which "
                "INSP now reports as simply unchanged, two weeks running, with the validation "
                "meeting no longer mentioned. The mass stays heavily beyond +4 (0.36 against 0.19 "
                "for cases) because a death that is never swabbed can only ever enter by "
                "administrative reconciliation, because the one previous exercise was withdrawn "
                "within a day, and because the one quantified finding about this system's "
                "administrative lags still says they are lengthening (confirmation to recorded "
                "outcome, about 20 days to about 41 days, August to mid-November 2026)."),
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
    fr = frame["frame"]

    assert fr["cut0_offset_days"] == PARAMS["cut0_offset_days"]["value"], \
        "frame and model disagree on cut_0"
    assert fr["cut0_dataday_reading_offset_days"] == PARAMS["cut0_offset_days"]["value"] + 1, \
        "the data-day cut is not exactly one day later; the mixture is mis-specified"
    assert fr["cut0_series_reading_offset_days"] == PARAMS["cut0_offset_days"]["value"] - 1, \
        "the processed-series cut is not exactly one day earlier; the mixture is mis-specified"
    assert frame["insp_publication_lag"]["cut0_published_on_or_before_week_end"], \
        "the cut data day's SitRep was not published on or before current_week_ending"
    assert frame["insp_publication_lag"]["cut0_data_day_in_narrative"], \
        "the cut data day has no INSP daily line in the corpus"
    assert not frame["insp_publication_lag"]["cut0_data_day_in_series_with_counts"], \
        "the cut data day's counts ARE in the series now; cut0_minus1_prob should go to zero"
    assert frame["insp_publication_lag"]["corpus_boundary_equals_week_end"], \
        "the corpus boundary is no longer 'published on or before current_week_ending'"
    assert not frame["insp_publication_lag"]["dataday_reading_row_observed"], \
        "the cohort Sunday IS in the record; cut0_plus1_prob should be raised, not lowered"
    assert frame["cut_day_row"]["narrative_cum_equals_anchor_plus_day"], \
        "the cut day's narrative no longer reconciles with the anchor"
    assert fr["anchor_is_cohort_friday"], \
        "the anchor is not the cohort Friday; the cut mixture is mis-specified"
    assert fr["cohort_days_missing_everywhere"] == ["2026-12-20"], \
        fr["cohort_days_missing_everywhere"]
    assert fr["current_week_ending_is_sunday"]
    # the regime scorecard must sum EXACTLY to the parameter it justifies
    sc = sum(PARAMS["regime_log_mean"]["scorecard"].values())
    assert abs(sc - PARAMS["regime_log_mean"]["value"]) < 1e-12, (sc, PARAMS["regime_log_mean"]["value"])
    # the burial-queue move must equal the median of the three like-for-like readings, +/- 0.02 d
    med_read = frame["burial_queue"]["median_reading_days"]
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
                         "minus1_prob_target": PARAMS["cut0_minus1_prob"]["value"],
                         "plus1_prob_realised": float(np.mean(cut0 > PARAMS["cut0_offset_days"]["value"])),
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

    # ---- pure-cut re-runs: the two conventions on their own, plus the anchor-literal reading the
    # previous vintage had to carry.  These are what the hand-check compares against (a mixture's
    # median is not the mixture of medians) and what the note publishes as the cut0_* scenarios.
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
    print("case marginal delay median %.2f d ; death %.2f d ; regime x%.3f ; cut0 <base %.4f >base %.4f"
          % (diag["calibration"]["case_marginal_delay_median_days"],
             diag["calibration"]["death_marginal_delay_median_days"],
             diag["regime_multiplier"]["median"],
             diag["cut0_mixture"]["minus1_prob_realised"],
             diag["cut0_mixture"]["plus1_prob_realised"]))
    for c in ("cut0_4", "cut0_5", "cut0_6"):
        r_ = diag["pure_cut_runs"][c]
        print("  %-7s cases %.3f / %.3f   deaths %.3f / %.3f"
              % (c, r_["cases"]["unreported_this_week_median"], r_["cases"]["still_plus4_median"],
                 r_["deaths"]["unreported_this_week_median"], r_["deaths"]["still_plus4_median"]))


if __name__ == "__main__":
    main()
