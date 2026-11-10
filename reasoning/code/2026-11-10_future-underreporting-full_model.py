#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the 2026 Bundibugyo
outbreak in DRC.  Vintage 2026-11-10; cohort = ISO week 2026-W45 (Mon 2026-11-02 - Sun 2026-11-08).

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

Every judgement call is a named entry of PARAMS carrying its justification and its 2026-11-03
value.  Every observed current-outbreak number comes from the frame JSON, which is built from
in-repo files only.

SciPy is absent on this image: the normal CDF (Hart/West rational approximation) and the
regularised lower incomplete gamma (Numerical-Recipes series / continued fraction) are implemented
in NumPy below and checked against closed-form values in the self-check script.

Safety boundary: population-level surveillance and reporting-delay statistics only.  No
laboratory, diagnostic, clinical or other operational-protocol content is used anywhere.

Run:  /usr/bin/python3.13 -I reasoning/code/2026-11-10_future-underreporting-full_model.py
"""
import csv
import json
import os
from datetime import date, timedelta

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CODE = os.path.join(REPO, "reasoning", "code")
FRAME_PATH = os.path.join(CODE, "2026-11-10_future-underreporting-full_frame.json")
DIAG_PATH = os.path.join(CODE, "2026-11-10_future-underreporting-full_diagnostics.json")
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting", "2026-11-10_full.csv")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")

# central 10..90% intervals -> percentile levels, ascending
PCTS = ([5, 10, 15, 20, 25, 30, 35, 40, 45] + [50] + [55, 60, 65, 70, 75, 80, 85, 90, 95])

N_DRAWS = 400_000
SEED = 20261110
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
# PARAMS - every judgement call, with its justification and its 2026-11-03 value
# =====================================================================
PARAMS = {
    # ---------------------------------------------------------------- occurrence tilt
    "occurrence_tilt_r_mean": {
        "value": -0.010, "unit": "log per day", "prev_vintage": -0.005,
        "why": ("Both metrics read NEGATIVE again and they have converged. Like-for-like Mon->Sat "
                "(the cohort Monday 2026-11-02 is inside the series even though no SitRep exists "
                "for that data day, because its counts are carried in the 2026-11-03 cumulative): "
                "cases 407 -> 388 = log -0.00683/day, deaths 216 -> 197 = log -0.01315/day "
                "(frame.occurrence_tilt_readings). The two readings are 0.0063/day apart against "
                "0.0127/day a week ago, so the compromise is better determined. The complete "
                "week-44 totals (472 / 239) were themselves below week 43 (508 / 285), so a mild "
                "continuing pull-back is the natural reading of the occurrence profile inside the "
                "cohort week."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.022, "unit": "log per day", "prev_vintage": 0.025,
        "why": ("Narrowed again because the two metric-specific readings agree in sign AND are "
                "closer than at any previous vintage. The sd still spans both of them at about "
                "one standard deviation and keeps a flat week inside the 70% interval, because "
                "report-date growth is only a proxy for occurrence-date growth."),
    },

    # ---------------------------------------------------------------- timeliness regime
    "regime_log_mean": {
        "value": 0.020, "unit": "log multiplier on reporting-side medians", "prev_vintage": 0.030,
        "scorecard": {
            "testing_throughput_and_positivity": -0.008,
            "investigation_deferral": +0.012,
            "contact_followup": +0.006,
            "publication_outage": +0.006,
            "security_and_stoppage": +0.004,
        },
        "why": ("A one-point UNWIND of last week's testing-squeeze premium, partly offset by new "
                "reporting-side disruption. The scorecard, all of it like-for-like Tue-Sat "
                "because the cohort week has no SitRep for its Monday: "
                "(a) TESTING -0.008 - samples analysed per day 450.4 -> 460.0 (+2.1%) with pooled "
                "positivity 14.34% -> 13.65% (-0.69 pt) (frame.testing). That is the exact "
                "REVERSAL of last week's signature (-14.0% throughput with +1.55 pt positivity) "
                "which is what the +0.030 was mostly bought for. "
                "(b) INVESTIGATION +0.012 - the two cohort days with a published line disagree "
                "violently. On 3 November Ituri investigated all 230 validated suspects and North "
                "Kivu all 238 (0 of 468 deferred); on 6 November the national alert table records "
                "262 of 506 validated suspected cases NOT investigated (149 North Kivu, 99 Ituri, "
                "13 Haut-Uele, 1 Sud-Ubangi) while the narrative of the same report claims 100%, "
                "so the published coverage is internally inconsistent. A mid-point reading of the "
                "two days (262/974 = 26.9% at the table, 0% at the narrative) is worse than week "
                "44's 8.4%, and an inconsistent report is itself a reporting-quality signal. "
                "(c) CONTACT FOLLOW-UP +0.006 - 83.9%, 82.7%, 82.6%, 75.4% on 3-6 November, mean "
                "81.2% against 85.7% over the Mon-Sat of week 44 (84.5, 85.4, 87.2, 84.5, 85.8, 86.6) "
                "and 85.4% over its full seven days, though INSP itself notes the 6 November fall "
                "is not comparable because Sud-Ubangi stopped transmitting and Nord-Ubangi fell "
                "to no contact at all, which is why this is 0.006 and not more. "
                "(d) PUBLICATION / CORPUS GAP +0.006 - the FIRST cohort-week day with no report at "
                "all in the record: the repository holds no INSP report for data day "
                "2026-11-02 (SitRep numbering runs N°171 for 1 November straight to N°173 "
                "for 3 November) and the processed series has no row for it "
                "(frame.publication_gap_2026_11_02). Honest caveat: the 3 November report "
                "quotes a contact-follow-up rate of 84.4% for the previous reporting day "
                "against the 84.0% published for 1 November, which is consistent with a "
                "2 November report having existed and being absent from the CORPUS rather "
                "than from INSP. Under that reading this component is an over-charge of up "
                "to 0.006; the whole regime factor is worth only about 0.001-0.002 on either "
                "headline (sensitivity scenario regime_as_prev), so the ambiguity does not "
                "move the deliverable. "
                "(e) SECURITY AND STOPPAGE +0.004 - Bafwasende (Tshopo) response activities "
                "suspended for insecurity with its data unavailable, an ADF attack on the night "
                "of 5-6 November emptying an observation site of high-risk contacts in Beni, the "
                "Bas-Uele providers' strike still running, Tshopo post-mortem swabbing near-"
                "stopped, and the Buta laboratory generator failure leaving received samples "
                "unanalysed on 3 and 4 November. Sum = +0.020."),
    },
    "regime_log_sd": {
        "value": 0.150, "unit": "log", "prev_vintage": 0.150,
        "why": ("Unchanged. It spans roughly a 0.81x-1.32x range on the reporting-side medians at "
                "90%, which is the honest width for a regime read off alert, investigation, "
                "testing and burial indicators rather than from measured turnaround times, and "
                "this week two of those indicators point in opposite directions."),
    },
    "regime_clip": {
        "value": [0.68, 1.50], "unit": "multiplier", "prev_vintage": [0.68, 1.50],
        "why": ("Unchanged; keeps the regime multiplier inside a physically sensible range, so "
                "that no draw can make reporting faster than a third again or slower than half "
                "again relative to the anchored component medians."),
    },

    # ---------------------------------------------------------------- case composition
    "w_pm_mean": {
        "value": 0.312, "unit": "share of confirmations that are community post-mortem",
        "prev_vintage": 0.340,
        "why": ("CUT, on a clear three-week downtrend measured in the data: complete W43 0.3552, "
                "complete W44 0.3305, cohort-week Tue-Sat 0.3089 (frame.composition). The "
                "partial-week bias is now measured on the matched window: for W44 the Tue-Sat "
                "reading 0.3313 against the complete 0.3305 is a correction of only -0.0008, so "
                "unlike w_cte this share has essentially NO Sunday bias, and last vintage's "
                "+0.0140 W43 reading was noise - which is exactly the n=1 risk the previous note "
                "flagged. Corrected cohort-week value 0.308; pooled complete-W44 + cohort-week "
                "0.3218. 0.312 sits between them. Lower w_pm routes more cases through the fast "
                "living channel, so this is a FASTER setting for cases."),
    },
    "w_pm_conc": {
        "value": 22, "unit": "Beta concentration", "prev_vintage": 25,
        "why": ("Widened slightly because the cohort-week reading rests on five days rather than "
                "six, the week's Monday being unpublished."),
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
        "why": ("Unchanged. The case series is a laboratory-RESULT-date series: on the cohort "
                "days that resolve to a single day the rise in cumulative confirmed cases equals "
                "that day's stated national positives on 2026-11-04 and 2026-11-05 exactly, and "
                "the only break is a single off-by-one in the published cumulative on 2026-11-06 "
                "(-1) that reverses on 2026-11-07 (+1) (frame.lab_identity_check). So there is no "
                "national AGGREGATION lag to price here, only the specimen->result step."),
    },
    "case_specimen_to_count_sdlog": {
        "value": [0.50, 0.95], "unit": "log, Uniform", "prev_vintage": [0.50, 0.95],
        "why": ("Unchanged. The repository publishes samples analysed and positives daily but "
                "never the time from collection to result, so this dispersion is not measurable "
                "here and is left at a width that spans a same-day result and a several-day one "
                "(frame: specimen turnaround is listed among what the evidence cannot assess).")},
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
        "value": [1.85, 4.60], "unit": "days, Uniform", "prev_vintage": [1.95, 4.90],
        "why": ("SPED UP, reversing part of last week's widening, because the physical queue "
                "measurably shortened while the refusal tail persisted. Little's law on the "
                "cohort days where both main provinces publish burials and swabs: 3 November "
                "(6 + 23) postponed / (75 + 53) swabbed = 0.227 d and 4 November (16 + 25) / "
                "(49 + 69) = 0.347 d (frame.burial_queue), against 0.556 d at last week's cut - "
                "a fall of about 40%. Swabbing throughput also rose, roughly 126-141 bodies a day "
                "across Ituri, North Kivu, Tshopo and Haut-Uele against about 108 a day a week "
                "ago. The central anchor therefore moves 3.425 -> 3.225 d (-5.8%), of which the "
                "regime unwind supplies about -1.0%. The cut is deliberately smaller than the "
                "queue measurement alone would justify, because the slow tail did NOT improve: "
                "Tshopo left seven bodies unswabbed on 3 November for want of application of the "
                "provincial decree and managed one swab on 5 November, INSP lists 'a low "
                "remounting of alerts, above all of deaths' among its challenges on 6 November, "
                "Bas-Uele could not complete three burials on 3 November under the providers' "
                "strike, and Ituri recorded 22 and 16 body-swab failures on 4 and 5 November."),
    },
    "death_to_pm_result_sdlog": {
        "value": [0.72, 1.20], "unit": "log, Uniform", "prev_vintage": [0.72, 1.20],
        "why": ("UNCHANGED at last week's widened value even though the median was cut, because "
                "the dispersion is driven by the provinces whose post-mortem channel is stopped "
                "rather than queued, and none of those stoppages ended inside the cohort week."),
    },

    # ---------------------------------------------------------------- death composition
    "w_cte_mean": {
        "value": 0.354, "unit": "share of deaths occurring inside a treatment centre",
        "prev_vintage": 0.358,
        "why": ("Essentially held. The cohort-week Tue-Sat reading is 0.3899, but the matched "
                "partial-week bias is now measured directly: for W44 the Tue-Sat reading 0.3886 "
                "against the complete 0.3515 is -0.0371, and the Mon-Sat corrections are -0.0434 "
                "(W43) and -0.0235 (W44), three readings all of the same sign "
                "(frame.composition.sunday_correction_w_cte). Correcting the cohort week gives "
                "0.3899 - 0.0371 = 0.3528, against the last complete week's 0.3515. 0.354 is the "
                "midpoint of those two. The correction itself is what last vintage's note asked "
                "for and it has now been measured on the matched Tue-Sat window rather than "
                "inferred from Mon-Sat."),
    },
    "w_cte_conc": {
        "value": 15, "unit": "Beta concentration", "prev_vintage": 16,
        "why": ("Widened slightly: the cohort-week reading rests on five days, not six, and the "
                "partial-to-complete correction rests on two matched weeks."),
    },
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform", "prev_vintage": [0.35, 1.00],
        "why": ("Unchanged: same-day to next-day. The community / intra-treatment-centre split "
                "closes EXACTLY against INSP's own stated day total on 5 of 5 published cohort "
                "days and on 7 of 7 days of the previous week (frame.death_split_check), so a "
                "treatment-centre death is in the same day's national table."),
    },
    "cte_death_to_report_sdlog": {
        "value": [0.50, 0.95], "unit": "log, Uniform", "prev_vintage": [0.50, 0.95],
        "why": ("Unchanged. The width still has to allow the occasional treatment-centre death "
                "that misses its own day's table and lands in the next one, which the daily "
                "split cannot rule out because it closes only at the level of the day total.")},

    # ---------------------------------------------------------------- the batch channel
    "q_cases_mean": {
        "value": 0.150, "unit": "share of the eventually-reported cohort arriving by batch",
        "prev_vintage": 0.155,
        "why": ("Trimmed. DOWN for: the 2026-11-02 publication outage was absorbed COMPLETELY "
                "within 24 hours - the 2026-11-03 report carries a two-day increment of 136 cases "
                "and 72 deaths, of which 74 and 38 belong to the Monday "
                "(frame.publication_gap_2026_11_02) - which is the first clean, directly "
                "observable measurement of the national aggregation channel's catch-up speed in "
                "this outbreak, and it is ONE DAY, not weeks; no new health zone entered the "
                "cumulative table with pre-accumulated cases this week (67 zones throughout, "
                "health areas 246 -> 247); and the laboratory identity holds on the two cohort "
                "days that resolve cleanly. UP for: Nord-Ubangi absent from the national alert "
                "table on 3 and 6 November and present only on the 5th, Sud-Ubangi transmitting "
                "nothing on the 5th, Bafwasende's data unavailable, and the Buta laboratory "
                "generator failure leaving received samples explicitly pending. Upper anchor "
                "unchanged: WHO's 26 July reconciliation added 272 of 839 cases = 32.4%."),
    },
    "q_cases_conc": {
        "value": 26, "unit": "Beta concentration", "prev_vintage": 26,
        "why": ("Unchanged. The case-side batch channel still has only two directly observed "
                "instances in the whole record - the Yakoma health zone entering the cumulative "
                "table with three pre-accumulated cases on 28 October, and this week's one-day "
                "publication outage - both tiny, so neither narrows nor widens this prior.")},
    "q_deaths_mean": {
        "value": 0.200, "unit": "same, for deaths", "prev_vintage": 0.215,
        "why": ("Trimmed from last week's sharp rise, on one week of follow-up evidence. The "
                "Ituri data-harmonisation of 29 October (+314 deaths across 97% of the province's "
                "health zones, taking the stated national cumulative to 5 372 in SitRep N°169) "
                "was withdrawn the next day and, SEVEN DAYS LATER AT THE ANCHOR, has still not "
                "been re-applied: the series runs 5 103, 5 126, 5 198, 5 230, 5 267, 5 302, 5 323 "
                "on the pre-harmonisation path and no cohort-week increment exceeds the "
                "backlog-dump screen on either metric (frame.harmonisation_followup, "
                "frame.backlog_dump_screen). That is a genuine downward update on how much of a "
                "week's eventual deaths this channel DELIVERS, though not on how large it could "
                "be. It is only a trim, not a reversal, because the channel's existence is now "
                "documented, because Tshopo's post-mortem ascertainment is explicitly weak ('a "
                "low remounting of alerts, above all of deaths', 6 November) so those deaths can "
                "only ever be attributed retrospectively, and because the standing upper anchor - "
                "WHO's 26 July reconciliation adding 174 of 470 deaths = 37.0% - is unchanged."),
    },
    "q_deaths_conc": {
        "value": 18, "unit": "Beta concentration", "prev_vintage": 20,
        "why": ("Widened further. One week of follow-up has shown the channel publishing a large "
                "jump, withdrawing it and then doing nothing for seven days; a distribution that "
                "has to cover both 'nothing at all' and 'a 314-death exercise' belongs wider, not "
                "narrower."),
    },
    "H_cases": {
        "value": [0.25, 0.26, 0.17, 0.11, 0.21], "scale": 13,
        "prev_vintage": [0.25, 0.26, 0.17, 0.11, 0.21],
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("UNCHANGED. The two forces cancel: the 2026-11-02 outage proves the national "
                "aggregation channel catches up in a day, which argues for near-horizon mass, "
                "while Nord-Ubangi and Sud-Ubangi are still intermittent and Bafwasende's flow "
                "has stopped altogether, which argues for far-horizon mass. Neither has moved "
                "enough to justify reweighting."),
    },
    "H_deaths": {
        "value": [0.14, 0.19, 0.18, 0.13, 0.36], "scale": 12,
        "prev_vintage": [0.16, 0.20, 0.18, 0.13, 0.33],
        "unit": "same, for deaths",
        "why": ("0.03 further moved into >+4, taken off +1 and +2. The direct evidence is this "
                "week's non-event: the one measured instance of this channel delivered NOTHING in "
                "the week after it was announced. A channel that announces, withdraws and then "
                "stays silent for seven days has its mass later than +1 or +2 by construction. "
                "Tshopo's and Bas-Uele's unswabbed deaths act the same way: a death never swabbed "
                "can only enter by a reconciliation exercise, on that timetable rather than a "
                "laboratory's."),
    },

    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 5, "unit": "days after the cohort Monday (2026-11-02)", "prev_vintage": 5,
        "why": ("UNCHANGED at 5 and, for the THIRD week running, the two defensible readings "
                "agree. (1) Anchor-based: the latest date on or before the cutoff carrying a "
                "cumulative confirmed total is 2026-11-07, a Saturday, anchoring 10 920 / 5 323 "
                "from INSP SitRep N°177 - day 5 of the cohort week Mon 2026-11-02 - Sun "
                "2026-11-08. (2) Publication-based ('reported BY current_week_ending'): INSP "
                "publishes the SitRep for data day D on D+1 - the lag is 1 day on 45 of the 46 "
                "SitReps for data days 2026-09-20 to 2026-11-07, the single exception being data "
                "day Sunday 2026-10-11 published Tuesday 2026-10-13 "
                "(frame.insp_publication_lag) - and the report for data day 2026-11-07 was "
                "published on Sunday 2026-11-08, i.e. ON current_week_ending, while no report for "
                "data day 2026-11-08 exists in the repository. Both give cut_0 = 5, so this "
                "week's headline is DIRECTLY comparable with the 2026-11-03 published headline "
                "(cases 0.902, deaths 0.620) with no convention adjustment. The spec-literal "
                "'state of the data at the end of Sunday 2026-11-08' reading (cut_0 = 6) is "
                "published as the `cut0_6` sensitivity scenario and is not the base case, because "
                "nothing dated 2026-11-08 exists in the repository."),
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
