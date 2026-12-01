#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the 2026 Bundibugyo
outbreak in DRC.  Vintage 2026-12-01; cohort = ISO week 2026-W48 (Mon 2026-11-23 - Sun 2026-11-29).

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

NEW THIS VINTAGE: the cohort week is COMPLETE in the repository.  For the first time the series
runs to the cohort Sunday itself (anchor_date 2026-11-29 = current_week_ending, 12 366 / 6 082,
SitRep N°199), so no data day has to be assumed.  cut_0 is still a two-point mixture, but it now
expresses a pure CONVENTION choice rather than an information gap: the publication reading
("everything published up to and including the week end") gives data day Saturday 2026-11-28 =
day 5, and the data-day reading ("the national totals the series states AS OF the week end")
gives Sunday 2026-11-29 = day 6.  The base case keeps the publication reading, 3:1
(`cut0_plus1_prob` = 0.25).  Last vintage's mixture, which pointed the other way, is dropped:
the ex-post test shows its assumed cut data day 2026-11-21 existed and was published on
2026-11-22 exactly as assumed.  Each draw carries ONE cut sequence, so the coherence identities
still hold exactly on every draw.

The coherence identities hold EXACTLY on every draw; the published numbers are marginal quantiles
of that joint distribution, so the identities hold only approximately for the medians.

Every judgement call is a named entry of PARAMS carrying its justification and its 2026-11-24
value.  Every observed current-outbreak number comes from the frame JSON, which is built from
in-repo files only.

SciPy is absent on this image: the normal CDF (Hart/West rational approximation) and the
regularised lower incomplete gamma (Numerical-Recipes series / continued fraction) are implemented
in NumPy below and checked against closed-form values in the self-check script.

Safety boundary: population-level surveillance and reporting-delay statistics only.  No
laboratory, diagnostic, clinical or other operational-protocol content is used anywhere.

Run:  /usr/bin/python3 -I reasoning/code/2026-12-01_late-reporting-model.py
"""
import csv
import json
import os
from datetime import date, timedelta

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CODE = os.path.join(REPO, "reasoning", "code")
FRAME_PATH = os.path.join(CODE, "2026-12-01_late-reporting-frame.json")
DIAG_PATH = os.path.join(CODE, "2026-12-01_late-reporting-diagnostics.json")
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-12-01_full.csv")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

# central 10..90% intervals -> percentile levels, ascending
PCTS = ([5, 10, 15, 20, 25, 30, 35, 40, 45] + [50] + [55, 60, 65, 70, 75, 80, 85, 90, 95])

N_DRAWS = 400_000
SEED = 20261201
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
        "value": 5, "unit": "days after the cohort Monday (2026-11-23)", "prev_vintage": 5,
        "why": ("HELD at 5, and for the first time it is OBSERVED rather than inferred. The "
                "cohort week is Mon 2026-11-23 - Sun 2026-11-29 and, uniquely in this pipeline, "
                "all SEVEN of its data days are in the series (SitReps N°193-199) with "
                "anchor_date = 2026-11-29 = current_week_ending, anchoring 12 366 / 6 082. The "
                "publication-based rule used in every vintage of this note - 'everything PUBLISHED "
                "up to and including horizon_week_ending', INSP publishing data day D on D+1 - "
                "puts the cut at data day SATURDAY 2026-11-28, published Sunday 2026-11-29, which "
                "is day 5. Both facts are now in the repository rather than assumed: the lag is 1 "
                "day on 67 of the 68 INSP data days since 2026-09-20 (sole exception data day "
                "2026-10-11, published 2026-10-13), the 2026-11-28 report is dated 2026-11-29 and "
                "the 2026-11-29 report is dated 2026-11-30, i.e. AFTER the week end "
                "(frame.insp_publication_lag, frame.publication_convention_pharma). "
                "EX POST, the convention is vindicated. The 2026-11-24 vintage had to assume that "
                "data day Saturday 2026-11-21 existed and was published on Sunday 2026-11-22; it "
                "did and it was (SitRep N°191, 11 821 / 5 810 - frame.expost.cut_test), so the "
                "0.12 of weight that vintage put on the anchor-literal reading cut_0 = 4 was "
                "unnecessary and that mixture is DROPPED here. The alternative that remains is a "
                "pure convention question, and it is carried in `cut0_plus1_prob` below."),
    },
    "cut0_plus1_prob": {
        "value": 0.25, "unit": "probability that cut_0 is the data-day reading 6 rather than 5",
        "prev_vintage": 0.0,
        "why": ("NEW, and it replaces last week's mixture, which pointed the other way. This "
                "vintage the anchor IS the cohort Sunday, so the two defensible readings of "
                "'reported by current_week_ending' are both observable and differ only by "
                "convention: (i) PUBLICATION - the latest figures a reader could actually have "
                "held on Sunday 2026-11-29 are those of data day Saturday 2026-11-28 "
                "(12 318 / 6 056), cut_0 = 5; (ii) DATA-DAY - the series row labelled 2026-11-29 "
                "states the national totals AS OF that Sunday (12 366 / 6 082), cut_0 = 6, and it "
                "is also the row the task's own anchor definition selects. The base case keeps the "
                "publication reading, 3:1, for three reasons: it is the rule all eighteen previous "
                "vintages used, so the week-over-week series stays comparable; it has just been "
                "verified ex post; and Nyman (2026) puts the median lag from data date to PUBLIC "
                "availability at two days, i.e. if anything later than cut_0 = 5, not earlier. The "
                "0.25 on the data-day reading is large enough to matter because that reading is, "
                "this week, directly observed rather than hypothetical. Each draw carries ONE cut "
                "sequence, so the coherence identities are untouched; the mixture widens the LOWER "
                "tail of unreported_this_week. Both pure readings are published as the `cut0_5` "
                "and `cut0_6` scenarios, and `cut0_5_pure` is the like-for-like comparison with "
                "every earlier vintage."),
    },

    # ---------------------------------------------------------------- occurrence tilt
    "occurrence_tilt_r_mean": {
        "value": 0.002, "unit": "log per day", "prev_vintage": 0.000,
        "why": ("Lifted a hair off flat, to +0.002/day, and the effect on every published number "
                "is smaller than Monte-Carlo noise. This is the first vintage in which the cohort "
                "week is COMPLETE, so the week-over-week readings are complete-week against "
                "complete-week with no partial-window correction: W48 480 cases against W47's 454 "
                "= log +0.00796/day and 250 deaths against 239 = +0.00643/day; the preceding pair "
                "W47 against W46 gives +0.00383/day for cases and exactly 0.00000/day for deaths "
                "(frame.occurrence_tilt_readings). All four are positive or zero, mean +0.0046/day. "
                "Pulling the other way, epiforecasts' latest posterior for the LATEST growth rate "
                "(stable summary page retrieved 1 December 2026, data as of 24 November, page last "
                "updated 27 November) is -0.006 to +0.003 per day at 30% and -0.023 to +0.024 at "
                "90% - centred very slightly BELOW zero, and that estimate is of latent infection "
                "growth rather than of report-date growth, which is the quantity the occurrence "
                "tilt actually needs. +0.002 sits between a report-date reading of about +0.005 "
                "and a latent reading of about -0.002."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.024, "unit": "log per day", "prev_vintage": 0.024,
        "why": ("Unchanged. The four week-over-week readings are now tight (+0.000 to +0.008/day) "
                "but they are report-date readings, the cohort's own daily confirmation line still "
                "swings 69, 66, 68, 87, 78, 64, 48 inside the week, and epiforecasts' 90% interval "
                "on the latest growth rate alone spans -0.023 to +0.024. The sd keeps every "
                "reading inside about one standard deviation and a clearly declining week inside "
                "the 70% interval."),
    },

    # ---------------------------------------------------------------- timeliness regime
    "regime_log_mean": {
        "value": 0.054, "unit": "log multiplier on reporting-side medians", "prev_vintage": 0.008,
        "scorecard": {
            "testing_throughput_and_positivity": +0.009,
            "measured_specimen_pending_at_the_cut": +0.013,
            "laboratory_network_lost_to_insecurity": +0.004,
            "alert_table_and_investigation": +0.010,
            "contact_followup": +0.006,
            "publication_and_ingestion": 0.000,
            "security_and_stoppage": +0.012,
        },
        "why": ("RAISED sharply, from +0.008 to +0.054 - the largest single parameter move of any "
                "vintage of this note, and the one that drives the headline. Every laboratory-side "
                "indicator that improved last week reversed this week, and nothing else improved. "
                "The multiplier is exp(0.054) = 1.055, i.e. reporting-side medians about 5.5% "
                "slower; it is a third of one standard deviation of the regime factor itself, so "
                "it is a shift in the central setting rather than a claim of precision. The "
                "scorecard sums exactly to the value (asserted in the check script) and every "
                "comparison is complete-week against complete-week, the anchor being the cohort "
                "Sunday: "
                "(a) TESTING +0.009. Samples analysed per day 605.6 -> 524.1 (-13.45%) with pooled "
                "positivity 10.71% -> 13.08% (+2.37 pt) (frame.testing.like_for_like_full_week; "
                "the matched-day comparison is identical because both weeks publish all seven "
                "days). Fewer samples at a higher yield is slower confirmation. Sized the same way "
                "as last week's charge: ln(605.6/524.1) = 0.145 on the laboratory step, which at "
                "about 15% of the roughly 8-day case delay is about +0.022 on a whole-delay "
                "multiplier, discounted to +0.009 because INSP states the national sample totals "
                "cover only the laboratories that transmitted their data and because confirmed "
                "cases nevertheless ROSE (480 against 454), so part of the fall is a shrinking "
                "screening denominator rather than a slower laboratory. "
                "(b) MEASURED SPECIMEN-SIDE PENDING +0.013, reversing last week's -0.014 almost "
                "exactly. The only direct measurements of specimen-side right-truncation in the "
                "repository moved the wrong way at the epicentre: Ituri went from 320 samples "
                "tested with NONE left in progress on 20 November to 65 of the 231 samples "
                "received still under analysis on 27 November (28.1%), with one clean day in "
                "between (313 analysed, none left, 26 November); Bas-Uele still had 37 samples "
                "under analysis on 25 November; Nord-Ubangi ran 35 under analysis on 21 November, "
                "21 on 26 November and nine still in transport to the laboratory on 27 November "
                "(frame.lab_pending_counts). North Kivu is the exception and is why the charge is "
                "not larger: 10 of 251 in process on 24 November and 3 of 336 on 27 November, "
                "about 1%. "
                "(c) LABORATORY NETWORK LOST TO INSECURITY +0.004, a new line and deliberately "
                "small because it proved transient. Ituri ran 14 of 15 laboratories on "
                "24 November (Nizi disrupted) and 13 of 15 on 25 November (Nizi and Lita "
                "suspended for the precarious security situation), but was back to 15 of 15 by "
                "28 November (frame.laboratory_functionality). Haut-Uele, by contrast, sat at "
                "three of 13 (23%) on 23, 25, 26 and 29 November, as it has for weeks. "
                "(d) ALERT TABLE AND INVESTIGATION +0.010, held at about last week's level but "
                "with a sharper single event: NORTH KIVU transmitted no alert data at all on "
                "28 November, so the national alert table covered six provinces and the province "
                "that notified 26 of that day's 64 confirmed cases contributed nothing to the "
                "day's alert, investigation and referral picture; it returned on 29 November with "
                "1 666 alerts, itself a one-day catch-up. South Kivu was absent from the table on "
                "27 and 29 November. The isolation cascade still loses about half its investigated "
                "suspects (224 of 446 transferred on 24 November, 50.2%). Point-of-entry "
                "completeness runs 56-100% by province, Tshopo falling to 56% by 29 November. "
                "(e) CONTACT FOLLOW-UP +0.006, up from +0.004. The national rate fell on four "
                "consecutive days - 85.1, 82.1, 79.2, 77.6, 74.4% on 24-28 November - before "
                "recovering to 77.8% on 29 November, a cohort-week mean of 79.1% against 80.8% "
                "the previous week and far below the stated 95% target, and the denominator swung "
                "violently: 46 424 contacts on 25 November to 35 472 on 26 November (-23.6%, "
                "almost entirely Ituri, -40.1%), then 45 944 to 38 832 on 29 November with Ituri "
                "falling 25 268 to 16 447 (frame.contact_followup_series). "
                "(f) PUBLICATION AND INGESTION 0.000, charged at zero for the first time. There is "
                "no corpus shortfall at all this vintage: all seven cohort data days are in the "
                "series AND in the SitRep record, and each was published at a one-day lag. Last "
                "week's +0.002 residual priced a three-day ingestion gap that no longer exists. "
                "(g) SECURITY AND STOPPAGE +0.012, held, but on a worse week. More than 100 people "
                "were killed in late-November attacks across Ituri and North Kivu; health teams "
                "were blocked from reaching some communities in Ituri 'the previous week', some "
                "treatment centres were left short-staffed, staff were evacuated from an Ituri "
                "hospital after sheltering there three days and MONUSCO peacekeepers escorted "
                "health workers in Bunia (Euronews/AFP and AP, both 30 November 2026; "
                "data/web_research/other_findings_summary.json item 126). The Djugu clashes that "
                "began on 22 November continued into the cohort week with a response team "
                "evacuated after about 48 hours trapped (Senego, 23 November 2026, item 120). "
                "Strike movements persisted at Tchomia and reached Sud-Ubangi's community relays, "
                "and the Iga-Barriere and Avakubi points of control remain closed for insecurity. "
                "It is held rather than raised only because the laboratory-network consequence of "
                "that insecurity is charged separately in (c). "
                "Sum = +0.054."),
    },
    "regime_log_sd": {
        "value": 0.150, "unit": "log", "prev_vintage": 0.150,
        "why": ("Unchanged, on two arguments that cancel. NARROWER would be justified by the fact "
                "that, unlike last week, the indicators now point the same way - testing, pending, "
                "alerts, contacts and security all slower. WIDER would be justified by how "
                "violently each of them swings inside the week: Ituri's pending ran 0 on "
                "26 November and 65 of 231 on 27 November, the two main provinces' daily swab "
                "count ran 42, 77, 9, 17, 84, 56, and the contact denominator moved by a quarter "
                "in a day. The two cancel, and 0.150 still spans roughly 0.79x-1.29x on the "
                "reporting-side medians at 90%, the honest width for a regime read off alert, "
                "investigation, testing and burial indicators rather than measured turnarounds."),
    },
    "regime_clip": {
        "value": [0.68, 1.50], "unit": "multiplier", "prev_vintage": [0.68, 1.50],
        "why": ("Unchanged; keeps the regime multiplier inside a physically sensible range, so "
                "that no draw can make reporting faster than a third again or slower than half "
                "again relative to the anchored component medians."),
    },

    # ---------------------------------------------------------------- case composition
    "w_pm_mean": {
        "value": 0.334, "unit": "share of confirmations that are community post-mortem",
        "prev_vintage": 0.341,
        "why": ("Trimmed, a marginally FASTER setting for cases. The cohort week is complete, so "
                "this is a seven-day reading needing no partial-week correction: 157 community "
                "post-mortem confirmations among 480 cases = 0.3271, against complete W47 0.3480, "
                "complete W46 0.3213 and complete W45 0.3099 (frame.composition). Pooling complete "
                "W47 with complete W48 gives 0.3373 on 934 cases. 0.334 sits between the cohort "
                "reading and the pooled one, a little above the midpoint because the two most "
                "recent complete weeks are both above 0.32 and the mechanism is still visible in "
                "the laboratory data: on 27 November North Kivu's samples taken from the dead were "
                "32.1% positive (78 samples) against 14.3% on 217 new samples from the living, and "
                "INSP reports 32 of that day's 47 confirmed deaths (68.1%) as community deaths. "
                "For reference, the Mon-Fri sub-window of this same week would have read 0.3315, "
                "i.e. the partial-week correction the previous vintages had to estimate was worth "
                "only -0.004 this week (frame.composition.monfri_vs_complete_W48)."),
    },
    "w_pm_conc": {
        "value": 26, "unit": "Beta concentration", "prev_vintage": 22,
        "why": ("TIGHTENED, back above the 25 of two vintages ago, because the measurement is "
                "better than it has ever been: a complete seven-day week with no partial-window "
                "correction to estimate, on 480 cases, and four consecutive complete weeks now "
                "spanning only 0.3099-0.3480. It is not tightened further because the external "
                "picture of the community share remains disputed by several points."),
    },

    # ---------------------------------------------------------------- case routine delay
    "case_onset_to_specimen_median_logmean": {
        "value": float(np.log(4.4)), "unit": "log days", "prev_vintage": float(np.log(4.4)),
        "why": ("Unchanged. Anchored on the NEJM correspondence's onset-to-sample median of 4.8 d "
                "(95% CrI 3.5-7.8, n = 129) and on Ebengo et al.'s onset-to-sample Weibull "
                "(shape 1.157, scale 4.859, mean 4.6 d, n = 249) for this outbreak, shaded a "
                "little below the NEJM point because both anchors are early-phase. Nothing in the "
                "cohort week moves these anchors; the week's reporting environment is carried by "
                "the regime factor instead. Supporting this separation of level from week-to-week "
                "movement, WHO's Member State briefing deck of 20 October 2026 (data as of epi "
                "week 42) titles its surveillance-timeliness slide 'No improvement in delay "
                "between symptom onset and notification'."),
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
        "why": ("Unchanged in level. The case series remains a laboratory-RESULT-date series, and "
                "this week the identity is clean on ALL SEVEN cohort data days: the rise in the "
                "national cumulative confirmed total equals that day's published national "
                "positives exactly - 69, 66, 68, 87, 78, 64, 48 (frame.lab_identity_check, 7/7) - "
                "and the cumulative totals INSP states in its own narrative reconcile to the "
                "series with a gap of zero on all seven days (frame.cum_stated_vs_series). So "
                "there is still no national AGGREGATION lag to price here, only the "
                "specimen->result step, and the week's deterioration in that step is carried by "
                "the regime factor rather than by moving this anchor."),
    },
    "case_specimen_to_count_sdlog": {
        "value": [0.55, 1.05], "unit": "log, Uniform", "prev_vintage": [0.55, 1.05],
        "why": ("Unchanged. The dispersion across provinces is as wide as it has been: at the end "
                "of the cohort week North Kivu had about 1% of the day's samples still in process "
                "while Ituri had 28.1%, Bas-Uele 37 samples under analysis, Nord-Ubangi nine "
                "samples still in transport to a laboratory and Haut-Uele three of 13 "
                "laboratories working. A step whose same-day carry-over runs from about 1% to "
                "nearly a third within one week needs this width."),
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
        "value": [2.30, 5.90], "unit": "days, Uniform", "prev_vintage": [2.05, 5.30],
        "why": ("SLOWED by 11.6% on the central anchor, 3.675 -> 4.100 d, and this time the move "
                "is taken at close to face value because for the first time the two readings of "
                "the burial queue AGREE IN DIRECTION. Last week they did not (+135% on the mean of "
                "ratios against -15% pooled), which is why that vintage moved only +5%. "
                "The two-province Little's-law measure collapses this week - North Kivu publishes "
                "a postponement count on only one cohort day - so the like-for-like measure is "
                "ITURI-ONLY, built with one identical rule on both weeks "
                "(frame.burial_queue_summary.ituri_only). Cohort week: 25 November 28 postponed / "
                "9 swabbed = 3.111 d, 26 November 14/17 = 0.824 d, 27 November 14/5 = 2.800 d, "
                "28 November 14/56 = 0.250 d; mean 1.746 d, ratio of sums 70/87 = 0.805 d. "
                "Previous week: 16 November 14/85 = 0.165 d, 17 November 25/69 = 0.362 d, "
                "19 November 14/10 = 1.400 d, 20 November 14/8 = 1.750 d; mean 0.919 d, ratio of "
                "sums 67/172 = 0.390 d. The mean of ratios says +90%, the pooled ratio says +106%. "
                "The move applied here is the POOLED ABSOLUTE increase, 0.805 - 0.390 = +0.415 d "
                "added to a 3.675 d anchor, because an absolute queue increase is what Little's "
                "law actually delivers and the pooled reading is the one not dominated by a single "
                "day of collapsed swabbing. Corroborating: swab throughput across Ituri and North "
                "Kivu fell from 62.7 to 47.5 bodies a day (-24.3%, -25.4% on matched days), and on "
                "27 November Ituri swabbed five bodies while carrying out 59 of 81 burials with 18 "
                "failures and 14 postponements (frame.swab_throughput_summary)."),
    },
    "death_to_pm_result_sdlog": {
        "value": [0.80, 1.38], "unit": "log, Uniform", "prev_vintage": [0.80, 1.38],
        "why": ("Unchanged, deliberately. The reason it was widened last week - the two readings "
                "of the same queue disagreeing - has gone, which argues for narrowing; but the "
                "reason it was wide before that has not. Inside this one week Ituri swabbed 42, "
                "then nine, then 17, then five, then 56 bodies a day while North Kivu swabbed 77 "
                "and 79 on the two days it published, Tshopo handled 11 alerts with four swabs, "
                "and Haut-Uele ran two to seven. A national mixture over channels that differ by "
                "an order of magnitude in service rate within a week still needs this width; the "
                "level, not the spread, is where this week's news has been placed."),
    },

    # ---------------------------------------------------------------- death composition
    "w_cte_mean": {
        "value": 0.368, "unit": "share of deaths occurring inside a treatment centre",
        "prev_vintage": 0.378,
        "why": ("Trimmed, a marginally SLOWER setting for deaths because it routes more of them "
                "through the community post-mortem channel. Complete-week readings, no correction "
                "needed: W48 93 of 250 = 0.3720, W47 0.3444, W46 0.4059, W45 0.3737 "
                "(frame.composition); pooling the two most recent complete weeks gives 176 of "
                "491 = 0.3585 (the death denominator here is INSP's stated day totals, which "
                "exceed the series by 2 over week 47 because of the 16 November discrepancy). "
                "0.368 sits between the cohort reading and the pooled one. The "
                "daily readings remain volatile - 0.371, 0.514, 0.359, 0.286, 0.319, 0.323, "
                "0.462 - and the external picture still sits lower than INSP's own split: WHO's "
                "press conference of 18 November is reported putting two thirds of confirmed "
                "deaths outside treatment centres, i.e. w_cte about 0.33 "
                "(data/web_research/other_findings_summary.json, item 106), while for week 45 "
                "WHO's own 149/79 split gives 0.3465 against INSP's 0.3737 "
                "(frame.expost.who_community_facility_split). WHO's week-46 split, by contrast, "
                "reproduces INSP's 0.4059 exactly."),
    },
    "w_cte_conc": {
        "value": 17, "unit": "Beta concentration", "prev_vintage": 15,
        "why": ("Tightened, for the same reason as w_pm_conc: a complete seven-day week on 250 "
                "deaths rather than a five-day window on 184 with a sign-changing correction. It "
                "is not tightened further because the external community-death share is still "
                "disputed by about four points and the daily readings span 0.286-0.514."),
    },
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform", "prev_vintage": [0.35, 1.00],
        "why": ("Unchanged: same-day to next-day, and the evidence is cleaner than ever. The "
                "community / intra-treatment-centre split closes EXACTLY against INSP's own stated "
                "day total on all 14 published days of the cohort week and the previous week, and "
                "that stated day total equals the series increment on 13 of those 14 - all SEVEN "
                "cohort days among them - the single exception being 16 November, in the previous "
                "week (frame.death_split_check). A treatment-centre death is in the same day's "
                "national table."),
    },
    "cte_death_to_report_sdlog": {
        "value": [0.50, 0.95], "unit": "log, Uniform", "prev_vintage": [0.50, 0.95],
        "why": ("Unchanged. The width still has to allow the occasional treatment-centre death "
                "that misses its own day's table and lands in the next one, which a split that "
                "closes only at the level of the day total cannot rule out - 16 November's "
                "two-death discrepancy was exactly that kind of event.")},

    # ---------------------------------------------------------------- the batch channel
    "q_cases_mean": {
        "value": 0.158, "unit": "share of the eventually-reported cohort arriving by batch",
        "prev_vintage": 0.150,
        "why": ("Nudged up. DOWN for, unchanged from last week: no new or reactivated health zone "
                "on any cohort day - INSP states that no new health zone was affected on each of "
                "23-29 November and the national count stands unchanged at 69 of 178 zones and "
                "249 of 3 104 areas on all seven days (frame.health_zone_events) - the laboratory "
                "identity holding 7 of 7, the stated cumulative reconciling to the series with a "
                "gap of zero 7 of 7, and no backlog-dump exceedance in either metric. UP for, and "
                "this is what moves it: North Kivu contributing NOTHING to the national alert "
                "table on 28 November while notifying 26 of that day's confirmed cases, so a day "
                "of a major province's detection accumulated off-table and arrived in a 1 666-alert "
                "catch-up on 29 November; Haut-Uele at three of 13 laboratories; Ituri's pending "
                "back to 28.1% at the end of the week; health teams reported blocked from reaching "
                "some Ituri communities during the cohort week, whose cases can only be found "
                "retrospectively; and the dated but still unresolved statement that DRC suspected "
                "cases and deaths are 'temporarily excluded from the official counts pending data "
                "standardisation' so that 'the totals are therefore expected to change' "
                "(Contagion Live, 22 November 2026; other_findings_summary.json item 117). "
                "Ordinary specimen->result pending is NOT priced here - it is routine delay, "
                "already carried by F_routine. Upper anchor unchanged: WHO's 26 July "
                "reconciliation added 272 of 839 cases = 32.4%."),
    },
    "q_cases_conc": {
        "value": 26, "unit": "Beta concentration", "prev_vintage": 26,
        "why": ("Unchanged. The case-side batch channel still has only a handful of directly "
                "observed instances in the whole record - Yakoma entering with three "
                "pre-accumulated cases on 28 October, the one-day publication outage of "
                "2 November, the Watsa entry and Kambala reactivation of week 46, and now North "
                "Kivu's one-day alert-table absence - all small, so neither narrows nor widens "
                "this prior."),
    },
    "q_deaths_mean": {
        "value": 0.218, "unit": "same, for deaths", "prev_vintage": 0.212,
        "why": ("Raised again, modestly, on the same two-sided argument. On DELIVERY, the Ituri "
                "harmonisation of 29 October (+314 deaths, stated national cumulative 5 372 in "
                "SitRep N°169, withdrawn the next day) has now gone TWENTY-NINE days without being "
                "re-applied; the series runs the pre-harmonisation path to 6 082 and no cohort-week "
                "death increment comes near the backlog-dump screen's 55.7 "
                "(frame.harmonisation_followup, frame.backlog_dump_screen). On SIZE, the week "
                "again measured how many deaths can only ever be attributed retrospectively: the "
                "burial queue roughly doubled on both readings, swab throughput fell a quarter, "
                "and on 27 November Ituri swabbed five bodies against 81 burial alerts with 18 "
                "securing failures, while North Kivu carried 28 alerts over into a 122-alert day. "
                "A separate, independent signal points the same way but is NOT used to size this "
                "parameter because it is mostly about deaths that are never reported at all rather "
                "than reported late: Reuters' satellite analysis of new graves at Bunia's three "
                "main cemeteries and Mongbwalu's main burial site puts excess deaths above 1 000 "
                "in Bunia in early November against an official Bunia Ebola toll of 707 "
                "(other_findings_summary.json item 122, 23 and 29 November 2026). That belongs to "
                "the separate permanent under-reporting task. Upper anchor unchanged - WHO's "
                "26 July reconciliation added 174 of 470 deaths = 37.0%."),
    },
    "q_deaths_conc": {
        "value": 17, "unit": "Beta concentration", "prev_vintage": 17,
        "why": ("Unchanged and still wide. Four weeks of follow-up have shown this channel publish "
                "a large jump, withdraw it and then do nothing for twenty-nine days, while the "
                "stock of never-swabbed deaths it would have to clear kept growing. A distribution "
                "that must cover both 'nothing at all' and 'a 314-death exercise' belongs wide."),
    },
    "H_cases": {
        "value": [0.26, 0.26, 0.17, 0.11, 0.20], "scale": 13,
        "prev_vintage": [0.28, 0.27, 0.16, 0.10, 0.19],
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("Shifted 0.03 back OUT of +1 and +2 into the later horizons, undoing last week's "
                "move for the reason that justified it. Last week the fast catch-up route was "
                "'demonstrably clear' because the epicentre's laboratory backlog was empty at the "
                "cut; it is not clear now - Ituri ended the cohort week with 65 of 231 samples "
                "under analysis, two of its 15 laboratories had been suspended for insecurity "
                "mid-week, health teams were reported blocked from reaching some communities, and "
                "Haut-Uele remains at three of 13 laboratories with Bas-Uele at 37 samples under "
                "analysis and Nord-Ubangi's samples still in transport. North Kivu's near-zero "
                "carry-over is why the move is only 0.03."),
    },
    "H_deaths": {
        "value": [0.11, 0.17, 0.19, 0.14, 0.39], "scale": 12,
        "prev_vintage": [0.12, 0.18, 0.19, 0.14, 0.37],
        "unit": "same, for deaths",
        "why": ("0.02 moved back INTO >+4, reversing last week's 0.02 out of it. That move was made "
                "on a single dated statement that a data standardisation was under way and the "
                "totals were 'expected to change'; a further week has passed with no revised "
                "figure, no size, no date and no re-application of the Ituri exercise, which is "
                "now twenty-nine days silent, while the stock of deaths that were never swabbed "
                "grew again. The mass stays heavily beyond +4 - 0.39 against 0.20 for cases - "
                "because a death that was never swabbed can only ever enter by an administrative "
                "reconciliation rather than on a laboratory's timetable."),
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
    assert frame["insp_publication_lag"]["cut0_data_day_observed"], \
        "the cut data day is not observed in the series"
    assert not frame["insp_publication_lag"]["anchor_published_on_or_before_week_end"], \
        "the anchor SitRep IS published by the week end; the two cut readings would coincide"
    assert frame["expost"]["cut_test"]["mixture_weight_on_cut0_4_was_unnecessary"], \
        "the ex-post cut test did not vindicate the publication convention"
    assert fr["anchor_date"] == fr["current_week_ending"], \
        "the anchor is not the cohort Sunday; the cut mixture is mis-specified"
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
    print("case marginal delay median %.2f d ; death %.2f d ; regime x%.3f ; cut0>base share %.4f"
          % (diag["calibration"]["case_marginal_delay_median_days"],
             diag["calibration"]["death_marginal_delay_median_days"],
             diag["regime_multiplier"]["median"],
             diag["cut0_mixture"]["plus1_prob_realised"]))
    for c in ("cut0_4", "cut0_5", "cut0_6"):
        r_ = diag["pure_cut_runs"][c]
        print("  %-7s cases %.3f / %.3f   deaths %.3f / %.3f"
              % (c, r_["cases"]["unreported_this_week_median"], r_["cases"]["still_plus4_median"],
                 r_["deaths"]["unreported_this_week_median"], r_["deaths"]["still_plus4_median"]))


if __name__ == "__main__":
    main()
