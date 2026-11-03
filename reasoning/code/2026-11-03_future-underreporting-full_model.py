#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak, DRC.  Vintage 2026-11-03.

Denominator: the cohort of DRC cases with SYMPTOM ONSET (deaths with DATE OF
DEATH) in the 7 days ending current_week_ending (Mon 2026-10-26 .. Sun
2026-11-01, ISO week 2026-W44) THAT WILL EVENTUALLY BE REPORTED AS CONFIRMED.
Occurrences that are NEVER reported are excluded here; they belong to the
separate permanent under-reporting task.

Estimator, per metric and per Monte-Carlo draw:

    p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

    unreported_this_week    = 1 - p_0
    late_report_fraction_+k = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

so the coherence identities hold EXACTLY on every draw; the published numbers
are marginal quantiles of that joint distribution.

The architecture is deliberately identical to the 2026-10-27 and 2026-10-20
vintages, so that the `ALL_as_prev` scenario of the sensitivity script
reproduces the 2026-10-27 published medians; every movement in this week's
numbers is attributable to the named parameter updates below.  Every judgement
call is a named entry of PARAMS carrying its own justification string, its
2026-10-27 value, and the in-repo file or citation it rests on.  Run the frame
builder first.

SAFETY BOUNDARY: population-level surveillance and reporting-delay statistics
only.  No laboratory, diagnostic, clinical or other operational implementation
detail is used anywhere in this model.
"""
import datetime as dt
import json
import os

import math

import numpy as np

# ---------------------------------------------------------------------
# SciPy is not available on this image, so the two special functions the
# model needs are implemented here in NumPy.
#   ncdf  - standard normal CDF, Hart/West double-precision rational
#           approximation (accuracy ~1e-15), used for every lognormal CDF.
#   gammainc_lower / GammaDist - regularised lower incomplete gamma by the
#           Numerical-Recipes series / continued-fraction split, used ONLY for
#           the Ebengo et al. onset-to-report calibration in the diagnostics.
# Both are checked against closed-form values in the self-check script.
# ---------------------------------------------------------------------
_SQRT2PI = 2.5066282746310002


def ncdf(x):
    """P(Z <= x) for the standard normal (Hart 1968 / West 2005)."""
    x = np.asarray(x, dtype=float)
    xa = np.abs(x)
    out = np.zeros_like(xa)
    small = xa < 7.07106781186547
    mid = (~small) & (xa <= 37.0)
    if np.any(small):
        z = xa[small]
        e = np.exp(-0.5 * z * z)
        num = 3.52624965998911e-02 * z + 0.700383064443688
        num = num * z + 6.37396220353165
        num = num * z + 33.912866078383
        num = num * z + 112.079291497871
        num = num * z + 221.213596169931
        num = num * z + 220.206867912376
        den = 8.83883476483184e-02 * z + 1.75566716318264
        den = den * z + 16.064177579207
        den = den * z + 86.7807322029461
        den = den * z + 296.564248779674
        den = den * z + 637.333633378831
        den = den * z + 793.826512519948
        den = den * z + 440.413735824752
        out[small] = e * num / den
    if np.any(mid):
        z = xa[mid]
        e = np.exp(-0.5 * z * z)
        b = z + 0.65
        b = z + 4.0 / b
        b = z + 3.0 / b
        b = z + 2.0 / b
        b = z + 1.0 / b
        out[mid] = e / b / _SQRT2PI
    return np.where(x > 0, 1.0 - out, out)


def _gser(a, x):
    ap, s, d = a, 1.0 / a, 1.0 / a
    for _ in range(500):
        ap += 1.0
        d *= x / ap
        s += d
        if abs(d) < abs(s) * 1e-15:
            break
    return s * math.exp(-x + a * math.log(x) - math.lgamma(a))


def _gcf(a, x):
    tiny = 1e-300
    b, c, d = x + 1.0 - a, 1.0 / tiny, 1.0 / (x + 1.0 - a)
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-15:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def gammainc_lower(a, x):
    """Regularised lower incomplete gamma P(a, x)."""
    if x <= 0:
        return 0.0
    return _gser(a, x) if x < a + 1.0 else 1.0 - _gcf(a, x)


class GammaDist:
    """Minimal Gamma(shape, scale) with the moments and the CDF used here."""

    def __init__(self, shape, scale):
        self.a, self.scale = float(shape), float(scale)

    def mean(self):
        return self.a * self.scale

    def std(self):
        return math.sqrt(self.a) * self.scale

    def cdf(self, x):
        return gammainc_lower(self.a, x / self.scale)

    def median(self):
        lo, hi = 1e-9, self.a * self.scale * 50.0
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if self.cdf(mid) < 0.5:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-11-03_future-underreporting-full"
FRAME = os.path.join(CODE, f"{TAG}_frame.json")
DIAG = os.path.join(CODE, f"{TAG}_diagnostics.json")
CSV = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-11-03_full.csv")

N_DRAWS = 400_000
SEED = 20261103
CHUNK = 50_000

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

# =====================================================================
# PARAMETERS.  Each entry: value, what it is, what it rests on, and its
# 2026-10-27 value.  Frame references are keys of
# reasoning/code/2026-11-03_future-underreporting-full_frame.json.
# =====================================================================
PARAMS = {

    # ---------------------------------------------------------------- shared
    "occurrence_tilt_r_mean": {
        "value": -0.005,
        "unit": "log change per day in the occurrence intensity across the cohort week",
        "prev_vintage": 0.010,
        "why": (
            "TURNED SLIGHTLY NEGATIVE, and for the first time this vintage the two metrics AGREE "
            "in sign. The cohort week is again six of seven report-days "
            "(frame.right_truncation), so the honest like-for-like comparison is Mon-Sat against "
            "Mon-Sat (frame.cohort_week_partial_from_series vs "
            "frame.previous_week_mon_sat_from_series): cases 412 -> 407 (-1.2% on the week, log "
            "-0.00174/day) and deaths 239 -> 216 (-9.6%, log -0.01446/day), a gap of only "
            "0.0127/day against 0.032/day a week ago. The complete-week series "
            "(frame.weekly_totals_from_series) is 487, 463, 486, 508 cases and 224, 233, 221, 285 "
            "deaths, i.e. a W43 that was ABOVE trend on both metrics, which makes a mild pull-back "
            "in W44 the natural reading rather than a turn. -0.005/day = -3.4% per week sits "
            "between the two readings, shaded towards the less noisy case reading; the death "
            "reading is shrunk because a single Mon-Sat comparison on ~220 deaths is noisy. A "
            "negative tilt LOWERS unreported_this_week slightly (more cohort mass on the early "
            "days of the week, which have more delay available). The sensitivity shows the effect "
            "is nil to three decimals either way."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.025, "unit": "log per day", "prev_vintage": 0.030,
        "why": ("NARROWED from 0.030 because the two metrics' own Mon-Sat readings are now "
                "0.0127/day apart rather than 0.032/day, so a single shared tilt has less to "
                "span. +-2 sd runs -0.055 to +0.045 per day = -32% to +37% per week."),
    },
    "regime_log_mean": {
        "value": 0.030, "unit": "log multiplier on every reporting-side median",
        "prev_vintage": 0.020,
        "why": (
            "RAISED from +2% to +3%. The new, measured slower signal is on the TESTING side and "
            "it is unambiguous: samples analysed fell from 510.5 to 439.2 a day (-14.0%, both "
            "Mon-Sat means) while pooled positivity ROSE from 13.78% to 15.33% (+1.55 points) "
            "(frame.testing). Falling throughput with rising yield is the signature of testing "
            "becoming scarcer relative to need, which lengthens the onset-to-specimen interval "
            "for the marginal case; it is the opposite of last week's +15.7% throughput with "
            "falling positivity, which was the main thing holding the factor down to +2%. The "
            "investigation deferral persisted at about the same rate: across the three cohort "
            "days for which INSP published a national line (26, 27 and 30 October) 141 of 1 678 "
            "validated suspected cases (8.4%) were left UNINVESTIGATED on the day, against 232 of "
            "3 124 (7.4%) over the six observed days of W43 (frame.case_side_deferral); the worst "
            "day, 30 October, left 99 of 465 (21.3%) uninvestigated, 86 of them in North Kivu. "
            "Also slower: a health-personnel strike in Tshopo running 27-31 October with "
            "aggressions and threats against the response teams, holding that province's "
            "contact-follow-up rate at 44.5-73.2%, the lowest in the country every day "
            "(frame.reporting_outages.tshopo_strike); a providers' strike in Bas-Uele from "
            "29 October; and the Pawa (Haut-Uele) infection-prevention supervisors refusing to "
            "work for unpaid wages. OFFSETTING, and the reason the move is only +0.01: alert "
            "VERIFICATION recovered - all 4 203 alerts verified on 26 October (100.0%) and 3 724 "
            "of 3 990 (93.3%) on 27 October, against W43's 84.2% low with 972 alerts carried over "
            "in one province (frame.national_alerts); North Kivu's investigation gap collapsed "
            "from 86 uninvestigated on 30 October to 1 on 31 October "
            "(frame.cutday_province_investigation); national contact follow-up averaged 85.7% "
            "against 84.5% in the previous Mon-Sat window (frame.contact_followup); and the "
            "national series is still a laboratory-result-date series on five of six cohort days "
            "(frame.lab_identity_check). The PERSISTENT part of the week's backlog - the "
            "provinces whose upward flow stopped altogether - is priced separately in q, not "
            "here."),
    },
    "regime_log_sd": {
        "value": 0.150, "unit": "log", "prev_vintage": 0.150,
        "why": (
            "Unchanged. The delay distribution is still CONSTRUCTED, not fitted - the processed "
            "report-date series is still monotone and still carries no backward revision "
            "(frame.series_integrity.monotone), so no reporting triangle exists - and the spread "
            "the factor has to span is the same as a week ago: this outbreak's own direct "
            "onset-to-report measurement (Ebengo et al. 2026, Gamma mean 8.6 d) sits between "
            "epiforecasts' ~4 d Isiro-based prior and Akhmetzhanov et al. 2019's 11.6 d mean for "
            "North Kivu 2018-19."),
    },
    "regime_clip": {"value": [0.68, 1.50], "unit": "multiplier", "prev_vintage": [0.68, 1.50],
                    "why": "Unchanged; the lower clip keeps the epiforecasts ~4 d anchor reachable."},

    # ---------------------------------------------------------------- cases
    "w_pm_mean": {
        "value": 0.340,
        "unit": "share of case confirmations that are post-mortem",
        "prev_vintage": 0.320,
        "why": ("RAISED, and the raise is partly an EX-POST CORRECTION. Observed community "
                "post-mortem deaths / new confirmations (frame.composition): cohort week W44 "
                "135/404 = 0.3342 on its six observed days; W43 now COMPLETE (the Sunday "
                "2026-10-25 line of SitRep N°164 has since been published) 184/518 = 0.3552, "
                "against the 0.3412 six-day reading the previous vintage had to use - so the "
                "Sunday moved the share UP by 1.4 points and the previous vintage's 0.320, shaded "
                "towards the pooled value, was about 3.5 points BELOW what W43 turned out to be. "
                "Two-week pooled (W43 complete + W44 observed) = 319/922 = 0.3460. Applying the "
                "one measured Sunday correction (+0.014) to this week's six-day reading gives "
                "0.348. The mean is therefore set at 0.340, between the six-day reading (0.334) "
                "and the pooled and Sunday-corrected values (0.346, 0.348), i.e. NOT shaded down "
                "towards the pooled value as last week, because that shading is the error the "
                "realised W43 exposed. Raising w_pm moves the CASE channel SLOWER, because "
                "post-mortem confirmations carry the whole onset-to-death interval before any "
                "reporting step."),
    },
    "w_pm_conc": {"value": 25, "unit": "Beta concentration", "prev_vintage": 25,
                  "why": ("Unchanged (sd ~0.092). Three of the four most recent complete or "
                          "near-complete readings now cluster at 0.334-0.355 and W42's 0.277 "
                          "looks like the outlier, which argues for tightening; but this week's "
                          "reading still rests on six days and carries a Sunday correction "
                          "estimated from a single realised Sunday, which argues for widening. "
                          "The two cancel.")},

    "case_onset_to_specimen_median_logmean": {
        "value": float(np.log(4.4)), "unit": "log days", "prev_vintage": float(np.log(4.4)),
        "why": ("Unchanged; the two population-level anchors are unchanged. (1) NEJM "
                "correspondence 'Clinical Characteristics of Patients Infected with Bundibugyo "
                "Virus, DRC 2026' (doi 10.1056/NEJMc2608070): among 129 patients who tested "
                "positive and had both dates recorded, onset -> sample collection had median "
                "4.8 d (95% CrI 3.5-7.8), mean 7.4 d (5.3-13.5). (2) Ebengo et al. 2026 "
                "(Epidemiological.org, 12 Jun 2026; in-repo data/web_research/"
                "flexible_summary.json): onset -> sample Weibull(shape 1.157, scale 4.859) on "
                "n=249, mean 4.6 d, hence median 4.859*(ln2)^(1/1.157) = 3.54 d. ONLY these "
                "population-level surveillance-delay statistics were taken from either source. "
                "This week's measured testing squeeze is carried by the regime factor instead, so "
                "that the anchor itself stays pinned to the two citations."),
    },
    "case_onset_to_specimen_median_logsd": {"value": 0.19, "unit": "log days", "prev_vintage": 0.19,
                                            "why": "Matches the NEJM 95% CrI 3.5-7.8 on the median."},
    "case_onset_to_specimen_median_clip": {"value": [3.0, 7.8], "unit": "days",
                                           "prev_vintage": [3.0, 7.8],
                                           "why": "The NEJM credible interval on the median."},
    "case_onset_to_specimen_sdlog": {
        "value": [0.72, 1.05], "unit": "log, Uniform", "prev_vintage": [0.72, 1.05],
        "why": ("Unchanged. Chosen so the component mean sits near the NEJM mean of 7.4 d given a "
                "median near 4.8 d (mean/median = exp(s^2/2) => s ~ 0.93 at the centre)."),
    },
    "case_specimen_to_count_median": {
        "value": [0.55, 1.80], "unit": "days, Uniform", "prev_vintage": [0.55, 1.80],
        "why": ("Unchanged. The national series is still a result-date series: the daily rise in "
                "national cumulative confirmed cases equals that day's national positives on FIVE "
                "of the six observed cohort days exactly (frame.lab_identity_check). The sixth, "
                "28 October, breaks the identity by +3 in the BACKFILL direction, the opposite of "
                "last week's -10 break: INSP's SitRep N°167 states 78 new confirmations while the "
                "national cumulative rises by 81 (10 193 -> 10 274), and the narrative records "
                "that the Yakoma health zone (Nord-Ubangi) 'appears for the first time in the "
                "cumulative table with 3 confirmed cases' "
                "(frame.yakoma_retrospective_addition) - a retrospective addition of accumulated "
                "cases in a newly listed health zone, i.e. an instance of the batch channel, "
                "priced in q rather than here. Laboratory head-room remains far larger than "
                "throughput (WHO, 19 Oct 2026: 26 active laboratories, combined capacity over "
                "5 000 samples/day, against 439.2 samples/day actually analysed this week)."),
    },
    "case_specimen_to_count_sdlog": {"value": [0.50, 0.95], "unit": "log, Uniform",
                                     "prev_vintage": [0.50, 0.95],
                                     "why": "Unchanged. Unimodal, effectively zero beyond ~2 weeks."},

    "onset_to_death_median": {
        "value": [7.2, 9.6], "unit": "days, Uniform", "prev_vintage": [7.2, 9.6],
        "why": ("Unchanged - biological, and NOT scaled by the regime factor. WHO, 2 August 2026, "
                "on the 1 052 deaths analysed: median interval from symptom onset to death of "
                "eight days, almost half of deaths within the first week (in-repo "
                "context_summary.json). The pooled literature estimate 9.3 d (95% CI 8.5-10.1; "
                "Nash et al., Lancet Infect Dis 2024) and the IDM spatial model's input mean of "
                "12 d bracket it from above."),
    },
    "onset_to_death_sdlog": {"value": [0.45, 0.75], "unit": "log, Uniform",
                             "prev_vintage": [0.45, 0.75],
                             "why": "Unchanged. Consistent with 'almost half of deaths within the "
                                    "first week'."},

    "death_to_pm_result_median": {
        "value": [1.95, 4.90], "unit": "days, Uniform", "prev_vintage": [1.85, 4.40],
        "why": ("RAISED AGAIN, and this week the evidence is a channel STOPPAGE rather than a "
                "queue. (1) TWO PROVINCES stopped confirming community deaths for most of the "
                "cohort week. In Tshopo INSP records 10 burial alerts with 1 burial and 2 bodies "
                "swabbed on 26 October, 10 alerts with 1 burial and 1 swab on 27 October, NO safe "
                "and dignified burial and NONE of six bodies swabbed on 28 October, 11 alerts and "
                "no burial on 29 October, and a resumption of five burials with one swab on "
                "31 October - about four bodies swabbed against roughly 37 alerts across the week "
                "(frame.burial.tshopo, frame.reporting_outages.tshopo_burials_stopped); the "
                "province is simultaneously under a health-personnel strike with aggressions "
                "against the teams. In Bas-Uele a providers' strike at Buta, Ganga and Viadana "
                "from 29 October left no safe and dignified burial carried out on 29, 30 or "
                "31 October, with one body swabbed (frame.burial.bas_uele). (2) The QUEUE grew: "
                "North Kivu's burials postponed to the following day ran 37, 40, 40, 42, 48 "
                "through the week and stood at 48 at the cut, Ituri postponed 12, and Little's "
                "law on the two provinces that publish a queue gives North Kivu 48/56.0 = 0.86 d, "
                "Ituri 12/51.8 = 0.23 d and a swab-weighted national 60/107.8 = 0.556 d against "
                "0.50 d a week ago, +11% (frame.burial_queue). (3) The refusal tail persisted: "
                "Ituri recorded 13-16 swab failures a day on 28-31 October (16.7-17%) and "
                "resistance at Bambu, Mangala and Mandima, and Haut-Uele a family resistance "
                "preventing a burial on the cut day. The central anchor rises 3.125 -> 3.425 d "
                "(+9.6%), of which the +3% regime factor supplies part, so the increment SPECIFIC "
                "to the burial channel is about +6.4% - more than the +11% queue growth alone "
                "would justify on a queue that is ~0.56 d of a ~3.4 d interval (+3.7%), the "
                "balance being the two stopped provinces. The widening is again asymmetric "
                "(upper bound +0.50 d against lower +0.10 d) because a stoppage fattens the right "
                "tail rather than shifting the body."),
    },
    "death_to_pm_result_sdlog": {"value": [0.72, 1.20], "unit": "log, Uniform",
                                 "prev_vintage": [0.70, 1.12],
                                 "why": ("Widened for the two provincial stoppages named above, "
                                         "which produce a small set of very long delays rather "
                                         "than a uniformly slower channel, and for the burning of "
                                         "a building of the Bafwasende treatment centre in Tshopo "
                                         "reported by Africa CDC in its brief published "
                                         "1 November 2026 for reporting date 30 October (in-repo "
                                         "data/pharma-summaries/pharma_summary.json), in the same "
                                         "health zone where a nurse was killed on 24 October.")},

    # ---------------------------------------------------------------- deaths
    "w_cte_mean": {
        "value": 0.358,
        "unit": "share of confirmed deaths that occur inside a treatment centre",
        "prev_vintage": 0.390,
        "why": ("CUT, and this is the clearest ex-post correction of the vintage. The previous "
                "note set 0.390 between W42's complete 0.3891 and W43's six-day reading of "
                "0.4000, on a 'three-week rising trend'. W43 is now complete: 102/286 = 0.3566 "
                "(frame.composition.W43_complete_7d) - the Sunday moved the share DOWN by 4.3 "
                "points and the trend was an artefact of partial weeks. That is the SECOND "
                "measured instance of the same error in the same direction: the 2026-10-13 "
                "vintage read W41 at 0.3617 from six days against a complete 0.3262, -3.5 points "
                "(frame.composition.measured_sunday_corrections). This week's six-day reading is "
                "81/216 = 0.3750; applying the mean of those two measured Sunday corrections "
                "(-0.0394) gives 0.336, and the two-week pooled value is 0.3645. The mean is set "
                "at 0.358 - essentially the last COMPLETE week's value, and between the "
                "Sunday-corrected estimate (0.336) and the pooled value (0.364) - rather than at "
                "the six-day reading. Lowering w_cte moves the DEATH channel SLOWER, because it "
                "shifts weight from same-day treatment-centre deaths to the community post-mortem "
                "channel."),
    },
    "w_cte_conc": {"value": 16, "unit": "Beta concentration", "prev_vintage": 18,
                   "why": ("WIDENED again (sd 0.112 -> 0.118). The six-day reading of this share "
                           "has now been wrong by -3.5 and -4.3 points on the two occasions it "
                           "could be checked, and this vintage applies a correction estimated "
                           "from those two observations alone, so the correction itself is "
                           "uncertain.")},
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform", "prev_vintage": [0.35, 1.00],
        "why": ("Unchanged. INSP's SitRep for data day D lists the confirmed deaths OF THAT DAY, "
                "and the community / intra-treatment-centre split closes exactly against INSP's "
                "own stated day total on 6 of 6 observed cohort days; the stated day totals also "
                "close exactly against the series on the four days the series resolves "
                "individually and across the 30-31 October pair (32 + 45 = 77 = 5 103 - 5 026) "
                "(frame.narrative_vs_series), so this is same-day to next-day."),
    },
    "cte_death_to_report_sdlog": {"value": [0.50, 0.95], "unit": "log, Uniform",
                                  "prev_vintage": [0.50, 0.95], "why": "Unchanged. Short, unimodal."},

    # ------------------------------------------- harmonisation / batch channel
    "q_cases_mean": {
        "value": 0.155,
        "unit": "share of the eventually-reported cohort that reaches the national total only "
                "through DHIS2 cleaning / provincial reconciliation",
        "prev_vintage": 0.150,
        "why": ("RAISED by a third of last week's step. UP: (a) the channel became directly "
                "OBSERVABLE on the case side for the first time - on 28 October the series rose "
                "by 81 against 78 stated new confirmations because the Yakoma health zone "
                "(Nord-Ubangi) entered the cumulative table with 3 confirmed cases already "
                "accumulated (frame.yakoma_retrospective_addition); it is a small number, but it "
                "is the signature of exactly this channel and it points the opposite way to last "
                "week's -10 break. (b) The investigation deferral did not clear: 141 of 1 678 "
                "validated suspects (8.4%) uninvestigated across the three cohort days with a "
                "national line, worth about 16.5 deferred confirmations or 8.4% of those days' "
                "196 confirmations, against 7.6% a week ago (frame.case_side_deferral); and the "
                "realised W43 Sunday, which the previous vintage could not see, was the worst day "
                "on record for this indicator - 107 of 249 validated suspects left uninvestigated "
                "(frame.prev_sunday_investigation), taking complete-W43 to 339 of 3 373 (10.1%). "
                "(c) Provinces went silent again: Nord-Ubangi's alert indicators 'not available' "
                "on 28 October and the province absent altogether on 29 October, Sud-Ubangi "
                "intermittent (absent 27 and 29 October), and national alert lines published for "
                "five provinces on 27 and 29 October and six on 26 and 30 October "
                "(frame.reporting_outages). (d) Strikes in Tshopo (health personnel, 27-31 "
                "October) and Bas-Uele (providers, from 29 October). DOWN-weighting, and the "
                "reason the step is only +0.005: alert verification recovered to 100.0% on "
                "26 October on the largest alert volume of the record (4 203); North Kivu's "
                "investigation gap collapsed from 86 to 1 between 30 and 31 October; there is no "
                "case-side backlog dump (frame.backlog_dump_screen - no daily case increment "
                "outside mean +- 2 sd); and contact follow-up improved. UPPER anchor unchanged: "
                "WHO's reconciliation week to 26 July 2026 added 272 of 839 cases = 32.4%."),
    },
    "q_cases_conc": {"value": 26, "unit": "Beta concentration", "prev_vintage": 26,
                     "why": "Unchanged; sd ~0.070, 90% of the mass runs roughly 0.05-0.28, inside "
                            "the 32.4% upper anchor."},
    "q_deaths_mean": {
        "value": 0.215, "unit": "same, for deaths", "prev_vintage": 0.180,
        "why": ("RAISED SHARPLY - the largest single parameter move of any vintage in this series "
                "- because this week the retrospective death-attribution channel was MEASURED "
                "directly on this outbreak for the first time. INSP reports that a data "
                "HARMONISATION exercise carried out on 29 October 2026 between the national "
                "data-management pillar and the provincial incident-management system of Ituri, "
                "affecting the data reported for 97% of the province's health zones, raised "
                "Ituri's cumulative confirmed deaths from 3 436 to 3 750 - plus 314 deaths, i.e. "
                "8.4% of the province's post-revision total - and carried the national cumulative "
                "to 5 372 in SitRep N°169 for data day 30 October; Africa CDC repeats the figures "
                "in its continental brief of 1 November 2026 and states that the mortality series "
                "published before the revision cannot be compared with those published after it "
                "(frame.harmonisation). Ituri holds about 71% of cumulative cases. A single "
                "provincial exercise that retroactively adds 8.4% of that province's eventual "
                "confirmed deaths is a direct lower bound on the share of any occurrence week's "
                "eventual deaths that arrives only through reconciliation, because such exercises "
                "recur; the standing upper anchor is WHO's reconciliation week to 26 July 2026, "
                "which added 174 of 470 deaths = 37.0%. Three further supports: (a) the "
                "harmonisation was then WITHDRAWN - SitRep N°170 for 31 October reports 5 103, "
                "which is exactly 5 026 + 32 + 45 from the stated day totals, so the +314 is not "
                "in the series this forecast is anchored on and must still arrive later "
                "(frame.harmonisation.withdrawn_next_sitrep; the processed series leaves the "
                "30 October death cell blank rather than carrying 5 372). (b) Tshopo's community "
                "post-mortem channel stopped for most of the cohort week and Bas-Uele's burials "
                "stopped from 29 October, so deaths occurring there in W44 can only enter through "
                "retrospective attribution if they enter at all. (c) Ituri's health-zone table "
                "has carried several hundred confirmed deaths 'to be allocated' since early "
                "October, which is the same mechanism. DOWN: nothing material. The step is held "
                "to +0.035 rather than more because the 8.4% figure is cumulative over months of "
                "the epidemic, not a per-week rate, and because q is the share of the cohort that "
                "reaches the total ONLY through this channel, not the share ever touched by it."),
    },
    "q_deaths_conc": {"value": 20, "unit": "Beta concentration", "prev_vintage": 23,
                      "why": ("WIDENED (sd 0.078 -> 0.089). The harmonisation episode shows this "
                              "channel moving in large discrete jumps that can be published and "
                              "then withdrawn within 24 hours, which is a wider distribution than "
                              "a smooth trickle of corrections.")},

    "H_cases": {
        "value": [0.25, 0.26, 0.17, 0.11, 0.21], "scale": 13,
        "prev_vintage": [0.25, 0.27, 0.17, 0.11, 0.20],
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("0.01 of mass moved from +2 beyond +4. Last week's shift was made for North "
                "Kivu's provincial movement-restriction package of 19 October; that package is "
                "now two weeks old and North Kivu's own indicators recovered inside the cohort "
                "week (verification, and an investigation gap that fell from 86 to 1 between "
                "30 and 31 October), so no further mass is moved towards the near horizons. What "
                "is moved beyond +4 is for the provinces whose upward flow has no working "
                "mechanism at the cut: strikes running in Tshopo and Bas-Uele with no stated end, "
                "Nord-Ubangi absent from the alert table, Sud-Ubangi intermittent."),
    },
    "H_deaths": {
        "value": [0.16, 0.20, 0.18, 0.13, 0.33], "scale": 12,
        "prev_vintage": [0.18, 0.22, 0.19, 0.13, 0.28],
        "unit": "same, for deaths",
        "why": ("0.05 of mass moved into >+4, the largest reweighting of this vector in the "
                "series, and it follows directly from the Ituri harmonisation (see "
                "q_deaths_mean). That exercise rewrote deaths accumulated over MONTHS of the "
                "epidemic in a single day: it is an observation of this channel delivering at "
                "lags far beyond four weeks, not within them. It was then withdrawn in the next "
                "situation report, so even arrival is not final, which lengthens the effective "
                "lag further. Tshopo's stopped post-mortem swabbing and Bas-Uele's stopped "
                "burials act the same way: a death that is never swabbed can only be attributed "
                "retrospectively, on the timetable of a reconciliation exercise rather than of a "
                "laboratory."),
    },

    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 5, "unit": "days after the cohort Monday (2026-10-26)", "prev_vintage": 5,
        "why": ("UNCHANGED at 5, and for the second week running the two defensible readings "
                "AGREE. (1) Anchor-based reading, the convention used in every vintage of this "
                "note: the latest date on or before the cutoff carrying a cumulative confirmed "
                "total is 2026-10-31, a SATURDAY, anchoring 10 467 / 5 103 from INSP SitRep "
                "N°170 (frame.anchor), which is day 5 of the cohort week Mon 2026-10-26 - Sun "
                "2026-11-01. (2) Publication-based reading, 'reported by current_week_ending': "
                "INSP publishes the SitRep for data day D on D+1 - the lag is 1 day on 39 of the "
                "40 SitReps for data days from 2026-09-20 to 2026-10-31, the single exception "
                "being data day Sunday 2026-10-11 published on Tuesday 2026-10-13 "
                "(frame.insp_publication_lag) - and the SitRep for data day 2026-10-31 was "
                "published on Sunday 2026-11-01, i.e. ON current_week_ending "
                "(frame.insp_publication_lag.anchor_data_day_published), while no report for data "
                "day 2026-11-01 exists in the repository at all. So the last SitRep published on "
                "or before the Sunday also carries data day 2026-10-31: cut_0 = 5 on both "
                "readings. The cohort REPORT week is therefore six of seven days observed "
                "(frame.right_truncation), and the spec-literal 'state of the data at the end of "
                "Sunday 2026-11-01' reading (cut_0 = 6) is published as the `cut0_6` sensitivity "
                "scenario. Because the cut is the same as last week's, this week's headline is "
                "DIRECTLY comparable with the 2026-10-27 published headline (cases 0.901, deaths "
                "0.585) with no convention adjustment."),
    },
}

CUTS = {k: PARAMS["cut0_offset_days"]["value"] + 7 * k for k in range(5)}


# =====================================================================
# helpers
# =====================================================================
def beta_from_mean_conc(rng, mean, conc, size):
    return rng.beta(mean * conc, (1.0 - mean) * conc, size=size)


def fenton_wilkinson(mu1, s1, mu2, s2):
    """Lognormal approximation to the sum of two independent lognormals.
    Moment matching (Fenton 1960 / Wilkinson); keeps the component unimodal in
    delay and effectively zero at a maximum delay, as van de Kassteele et al.
    (2019) require of a nowcast delay density."""
    m = np.exp(mu1 + 0.5 * s1 ** 2) + np.exp(mu2 + 0.5 * s2 ** 2)
    v = ((np.exp(s1 ** 2) - 1.0) * np.exp(2 * mu1 + s1 ** 2) +
         (np.exp(s2 ** 2) - 1.0) * np.exp(2 * mu2 + s2 ** 2))
    s2_ = np.log1p(v / m ** 2)
    return np.log(m) - 0.5 * s2_, np.sqrt(s2_)


def lncdf(t, mu, s):
    """P(delay <= t) for a lognormal; zero for non-positive t."""
    if t <= 0:
        return np.zeros_like(mu)
    return ncdf((np.log(t) - mu) / s)


# =====================================================================
# one chunk of draws
# =====================================================================
def draw_chunk(rng, n, P=None, cuts=None):
    P = P or {k: v.get("value") for k, v in PARAMS.items()}
    cuts = cuts or CUTS

    # ---- system-wide timeliness regime (reporting side only)
    g = np.exp(rng.normal(P["regime_log_mean"], P["regime_log_sd"], n))
    g = np.clip(g, P["regime_clip"][0], P["regime_clip"][1])

    # ---- occurrence-day weights, exp(r*u) normalised, u = 0 (Mon) .. 6 (Sun)
    r = rng.normal(P["occurrence_tilt_r_mean"], P["occurrence_tilt_r_sd"], n)[:, None]
    u = np.arange(7)[None, :]
    w_u = np.exp(r * u)
    w_u = w_u / w_u.sum(axis=1, keepdims=True)

    # ---- shared physical channel: death -> post-mortem result
    pm_med = rng.uniform(*P["death_to_pm_result_median"], n) * g
    pm_s = rng.uniform(*P["death_to_pm_result_sdlog"], n)
    pm_mu = np.log(pm_med)

    # ================= CASES =================
    # living channel: onset -> specimen, then specimen -> national count
    s1_med = np.exp(rng.normal(P["case_onset_to_specimen_median_logmean"],
                               P["case_onset_to_specimen_median_logsd"], n))
    s1_med = np.clip(s1_med, *P["case_onset_to_specimen_median_clip"]) * g
    s1_s = rng.uniform(*P["case_onset_to_specimen_sdlog"], n)
    s2_med = rng.uniform(*P["case_specimen_to_count_median"], n) * g
    s2_s = rng.uniform(*P["case_specimen_to_count_sdlog"], n)
    live_mu, live_s = fenton_wilkinson(np.log(s1_med), s1_s, np.log(s2_med), s2_s)

    # post-mortem channel: onset -> death (biological, NOT scaled), then death -> result
    od_med = rng.uniform(*P["onset_to_death_median"], n)          # no g
    od_s = rng.uniform(*P["onset_to_death_sdlog"], n)
    pmc_mu, pmc_s = fenton_wilkinson(np.log(od_med), od_s, pm_mu, pm_s)

    w_pm = beta_from_mean_conc(rng, P["w_pm_mean"], P["w_pm_conc"], n)

    # ================= DEATHS =================
    cte_med = rng.uniform(*P["cte_death_to_report_median"], n) * g
    cte_s = rng.uniform(*P["cte_death_to_report_sdlog"], n)
    cte_mu = np.log(cte_med)
    w_cte = beta_from_mean_conc(rng, P["w_cte_mean"], P["w_cte_conc"], n)

    # ================= harmonisation channel =================
    q_c = beta_from_mean_conc(rng, P["q_cases_mean"], P["q_cases_conc"], n) \
        if P["q_cases_mean"] > 0 else np.zeros(n)
    q_d = beta_from_mean_conc(rng, P["q_deaths_mean"], P["q_deaths_conc"], n) \
        if P["q_deaths_mean"] > 0 else np.zeros(n)
    Hc = rng.dirichlet(np.array(P["H_cases"]) * PARAMS["H_cases"]["scale"], n)
    Hd = rng.dirichlet(np.array(P["H_deaths"]) * PARAMS["H_deaths"]["scale"], n)
    Hc_cum = np.cumsum(Hc[:, :4], axis=1)      # cumulative over +1..+4; >+4 is the remainder
    Hd_cum = np.cumsum(Hd[:, :4], axis=1)

    out = {}
    for metric in ("cases", "deaths"):
        p = np.zeros((n, 5))
        for k in range(5):
            acc = np.zeros(n)
            for j in range(7):
                t = cuts[k] - j + 0.5
                if metric == "cases":
                    F = (1.0 - w_pm) * lncdf(t, live_mu, live_s) + w_pm * lncdf(t, pmc_mu, pmc_s)
                else:
                    F = w_cte * lncdf(t, cte_mu, cte_s) + (1.0 - w_cte) * lncdf(t, pm_mu, pm_s)
                acc += w_u[:, j] * F
            q = q_c if metric == "cases" else q_d
            Hcum = np.zeros(n) if k == 0 else (Hc_cum if metric == "cases" else Hd_cum)[:, k - 1]
            p[:, k] = (1.0 - q) * acc + q * Hcum
        out[metric] = p

    diag = {
        "g": g, "w_pm": w_pm, "w_cte": w_cte, "q_cases": q_c, "q_deaths": q_d,
        "live_mu": live_mu, "live_s": live_s, "pmc_mu": pmc_mu, "pmc_s": pmc_s,
        "cte_mu": cte_mu, "cte_s": cte_s, "pm_mu": pm_mu, "pm_s": pm_s,
        "s1_med": s1_med, "Hc": Hc, "Hd": Hd, "r": r[:, 0],
    }
    return out, diag


def run(n_draws=N_DRAWS, seed=SEED, P=None, cuts=None):
    rng = np.random.default_rng(seed)
    acc = {m: [] for m in ("cases", "deaths")}
    D = []
    done = 0
    while done < n_draws:
        n = min(CHUNK, n_draws - done)
        o, d = draw_chunk(rng, n, P=P, cuts=cuts)
        for m in acc:
            acc[m].append(o[m])
        D.append(d)
        done += n
    return {m: np.vstack(v) for m, v in acc.items()}, D


def deliverables(P_mat):
    """Per-draw deliverable quantities; coherence exact by construction."""
    res = {}
    for m, p in P_mat.items():
        assert np.all(p >= -1e-12) and np.all(p <= 1 + 1e-12), m
        p = np.clip(p, 0.0, 1.0)
        p = np.maximum.accumulate(p, axis=1)   # true by construction up to fp noise
        unrep = 1.0 - p[:, 0]
        late = np.diff(p, axis=1)              # (n,4) : +1..+4
        still = 1.0 - p[:, 1:]                 # (n,4) : +1..+4
        assert np.allclose(unrep, late.sum(axis=1) + still[:, 3], atol=1e-9)
        for k in range(4):
            assert np.allclose(still[:, k], unrep - late[:, :k + 1].sum(axis=1), atol=1e-9)
        assert np.all(np.diff(still, axis=1) <= 1e-9)
        assert np.all(still[:, 0] <= unrep + 1e-9)
        res[m] = {"p": p, "unreported_this_week": unrep, "late": late, "still": still}
    return res


# =====================================================================
def main():
    frame = json.load(open(FRAME))
    con, anc = frame["contract"], frame["anchor"]
    assert con["cut_offsets_from_cohort_monday"]["0"] == PARAMS["cut0_offset_days"]["value"], \
        "frame and model disagree on cut_0"
    assert con["cut0_data_day_is_anchor"], "cut_0 data day is not the anchor this vintage"
    assert frame["insp_publication_lag"]["anchor_data_day_published"] <= con["current_week_ending"], \
        "the anchor's SitRep was not published on or before current_week_ending"

    P_mat, D = run()
    res = deliverables(P_mat)
    qtiles = {}
    for m in res:
        qtiles[m] = {
            "unreported_this_week": {0: np.percentile(res[m]["unreported_this_week"], QLEVELS)},
            "late_report_fraction": {k + 1: np.percentile(res[m]["late"][:, k], QLEVELS)
                                     for k in range(4)},
            "still_unreported_fraction": {k + 1: np.percentile(res[m]["still"][:, k], QLEVELS)
                                          for k in range(4)},
        }

    # ---- write the CSV
    cwe = dt.date.fromisoformat(con["current_week_ending"])
    rows = [HEADER]
    for m in ("cases", "deaths"):
        for quantity in ("unreported_this_week", "late_report_fraction",
                         "still_unreported_fraction"):
            for k, vals in sorted(qtiles[m][quantity].items()):
                hz = "0" if quantity == "unreported_this_week" else f"+{k}"
                hwe = (cwe + dt.timedelta(days=7 * k)).isoformat()
                vals = np.clip(np.maximum.accumulate(vals), 0.0, 1.0)   # ascending, in [0,1]
                rows.append(",".join([
                    con["forecast_date"], anc["anchor_date"], con["current_week_ending"],
                    "DRC", m, quantity, hz, hwe] + [f"{v:.3f}" for v in vals]))
    os.makedirs(os.path.dirname(CSV), exist_ok=True)
    open(CSV, "w").write("\n".join(rows) + "\n")
    print("wrote", CSV, f"({len(rows) - 1} rows)")

    # ---- diagnostics
    cat = lambda k: np.concatenate([d[k] for d in D])
    g, s1 = cat("g"), cat("s1_med")
    live_mu, live_s = cat("live_mu"), cat("live_s")
    pmc_mu, pmc_s = cat("pmc_mu"), cat("pmc_s")
    cte_mu, cte_s = cat("cte_mu"), cat("cte_s")
    pm_mu, pm_s = cat("pm_mu"), cat("pm_s")
    w_pm, w_cte = cat("w_pm"), cat("w_cte")

    grid = [0.5, 1.5, 2.5, 3.5, 5.5, 7.5, 10.5, 14.5, 21.5, 28.5]

    def marginal(mu_a, s_a, mu_b, s_b, w_b):
        cdf = {t: float(np.mean((1 - w_b) * lncdf(t, mu_a, s_a) + w_b * lncdf(t, mu_b, s_b)))
               for t in grid}
        mean = float(np.mean((1 - w_b) * np.exp(mu_a + 0.5 * s_a ** 2) +
                             w_b * np.exp(mu_b + 0.5 * s_b ** 2)))
        lo, hi = 0.01, 400.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if np.mean((1 - w_b) * lncdf(mid, mu_a, s_a) + w_b * lncdf(mid, mu_b, s_b)) < 0.5:
                lo = mid
            else:
                hi = mid
        return {"cdf": cdf, "mean_days": round(mean, 3), "median_days": round(0.5 * (lo + hi), 3)}

    marg_cases = marginal(live_mu, live_s, pmc_mu, pmc_s, w_pm)
    marg_deaths = marginal(pm_mu, pm_s, cte_mu, cte_s, w_cte)

    # ---- calibration 1: NEJM onset -> specimen
    od_proxy = np.exp(pmc_mu)       # median of onset -> post-mortem result
    nejm = {
        "living_channel_onset_to_specimen_median_days": round(float(np.median(s1)), 3),
        "pooled_onset_to_specimen_median_days": round(
            float(np.median((1 - w_pm) * s1 + w_pm * od_proxy)), 3),
        "nejm_point_median_days": 4.8, "nejm_median_95CrI_days": [3.5, 7.8],
        "nejm_mean_days": 7.4,
    }

    # ---- calibration 2: the only direct onset -> REPORT measurement for this outbreak.
    ebengo = GammaDist(5.335, scale=1.0 / 0.620)
    ebengo_cal = {
        "source": ("Ebengo DM et al., 'Early epidemiological and spatial assessment of the "
                   "Bundibugyo Ebola virus outbreak 2026', Epidemiological.org, posted "
                   "2026-06-12; in-repo data/web_research/flexible_summary.json"),
        "anchor_family": "Gamma(shape=5.335, rate=0.620) onset -> first result, n=313, "
                         "onsets 5-25 May 2026 (early phase)",
        "anchor_mean_days": round(float(ebengo.mean()), 3),
        "anchor_median_days": round(float(ebengo.median()), 3),
        "anchor_sd_days": round(float(ebengo.std()), 3),
        "anchor_cdf": {t: round(float(ebengo.cdf(t)), 4) for t in grid},
        "model_case_marginal_median_days": marg_cases["median_days"],
        "model_case_marginal_mean_days": marg_cases["mean_days"],
        "model_case_marginal_cdf": {t: round(v, 4) for t, v in marg_cases["cdf"].items()},
    }

    diagnostics = {
        "tag": TAG, "seed": SEED, "n_draws": N_DRAWS,
        "cuts_days_after_cohort_monday": CUTS,
        "frame_echo": {"forecast_date": con["forecast_date"], "anchor_date": anc["anchor_date"],
                       "anchor_cases": anc["cumulative_confirmed_cases"],
                       "anchor_deaths": anc["cumulative_confirmed_deaths"],
                       "current_week_ending": con["current_week_ending"],
                       "cohort_monday": con["cohort_monday"],
                       "horizon_week_endings": con["horizon_week_endings"],
                       "cut0_data_day": con["cut_data_days"]["0"],
                       "cut0_data_day_is_anchor": con["cut0_data_day_is_anchor"],
                       "cohort_week_fully_observed": con["cohort_week_fully_observed"]},
        "p_k_median": {m: [round(float(np.median(res[m]["p"][:, k])), 4) for k in range(5)]
                       for m in res},
        "conditional_weekly_delay_pmf_median": {
            m: {"lag0": round(float(np.median(res[m]["p"][:, 0])), 4),
                **{f"+{k + 1}": round(float(np.median(res[m]["late"][:, k])), 4) for k in range(4)},
                ">+4": round(float(np.median(res[m]["still"][:, 3])), 4)}
            for m in res},
        "marginal_routine_delay": {"cases": marg_cases, "deaths": marg_deaths},
        "regime_factor": {"median": round(float(np.median(g)), 4),
                          "q05": round(float(np.percentile(g, 5)), 4),
                          "q95": round(float(np.percentile(g, 95)), 4)},
        "nejm_calibration": nejm,
        "ebengo_onset_to_report_calibration": ebengo_cal,
        "headline": {m: {"unreported_this_week_median":
                         round(float(np.median(res[m]["unreported_this_week"])), 4),
                         "unreported_this_week_90pct":
                         [round(float(np.percentile(res[m]["unreported_this_week"], 5)), 4),
                          round(float(np.percentile(res[m]["unreported_this_week"], 95)), 4)],
                         "still_plus4_median": round(float(np.median(res[m]["still"][:, 3])), 4),
                         "still_plus4_90pct":
                         [round(float(np.percentile(res[m]["still"][:, 3], 5)), 4),
                          round(float(np.percentile(res[m]["still"][:, 3], 95)), 4)]}
                     for m in res},
        "median_identity_residuals": {
            m: round(float(sum(np.median(res[m]["late"][:, k]) for k in range(4))
                           + np.median(res[m]["still"][:, 3])
                           - np.median(res[m]["unreported_this_week"])), 4) for m in res},
        "params": {k: {kk: (vv.tolist() if isinstance(vv, np.ndarray) else vv)
                       for kk, vv in v.items()} for k, v in PARAMS.items()},
    }
    json.dump(diagnostics, open(DIAG, "w"), indent=1, default=float)
    print("wrote", DIAG)
    print(json.dumps({k: diagnostics[k] for k in
                      ["p_k_median", "conditional_weekly_delay_pmf_median",
                       "marginal_routine_delay", "regime_factor", "nejm_calibration",
                       "median_identity_residuals"]},
                     indent=1, default=float))

    for m in ("cases", "deaths"):
        u = res[m]["unreported_this_week"]
        s4 = res[m]["still"][:, 3]
        print(f"{m:7s} unreported_this_week median {np.median(u):.3f} "
              f"[90% {np.percentile(u, 5):.3f}-{np.percentile(u, 95):.3f}]   "
              f"still_+4 median {np.median(s4):.3f} "
              f"[{np.percentile(s4, 5):.3f}-{np.percentile(s4, 95):.3f}]")
        lm = [np.median(res[m]["late"][:, k]) for k in range(4)]
        print(f"        late +1..+4 medians {['%.3f' % x for x in lm]}  "
              f"sum+still4 = {sum(lm) + np.median(s4):.3f}")


if __name__ == "__main__":
    main()
