#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak, DRC.  Vintage 2026-10-13.

Denominator: the cohort of DRC cases with SYMPTOM ONSET (deaths with DATE OF
DEATH) in the 7 days ending current_week_ending (Mon 2026-10-05 .. Sun
2026-10-11, ISO week 2026-W41) THAT WILL EVENTUALLY BE REPORTED AS CONFIRMED.
Occurrences that are NEVER reported are excluded here; they are the subject of
the separate permanent under-reporting task.

Estimator, per metric and per Monte-Carlo draw:

    p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

    unreported_this_week    = 1 - p_0
    late_report_fraction_+k = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

so the coherence identities hold EXACTLY on every draw; the published numbers are
marginal quantiles of that joint distribution.

The architecture is deliberately identical to the 2026-10-06 vintage so that the
`ALL_as_prev` scenario of the sensitivity script reproduces that vintage's
published medians exactly; EVERY movement in this week's numbers is attributable
to the named parameter updates below.  Every judgement call is a named entry of
PARAMS carrying its own justification string and the in-repo file or citation it
rests on.  Run the frame builder first.
"""
import datetime as dt
import json
import os

import numpy as np
from scipy.stats import norm, gamma as gamma_dist

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-13_future-underreporting-full"
FRAME = os.path.join(CODE, f"{TAG}_frame.json")
DIAG = os.path.join(CODE, f"{TAG}_diagnostics.json")
CSV = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-13_full.csv")

N_DRAWS = 400_000
SEED = 20261013
CHUNK = 50_000

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

# =====================================================================
# PARAMETERS.  Each entry: value, what it is, and what it rests on.
# Frame references are keys of 2026-10-13_..._frame.json.
# =====================================================================
PARAMS = {

    # ---------------------------------------------------------------- shared
    "occurrence_tilt_r_mean": {
        "value": -0.002,
        "unit": "log change per day in the occurrence intensity across the cohort week",
        "prev_vintage": 0.008,
        "why": (
            "Report-date evidence (frame.right_truncation): the 6-day observed cohort week "
            "(375 cases / 188 deaths) scales to a 7-day-equivalent 427.2 / 220.0 against W40's "
            "realised 487 / 224, i.e. -12.3% / -1.8% on the week. But W40 is a contaminated base: "
            "the corpus holds no SitRep for data day 2026-10-03, so that week's Sat+Sun carried "
            "161 cases (80.5/day) against a Mon-Fri mean of 65.2/day. A log-linear fit through the "
            "last four weekly report-date totals (475, 383, 487, 427.2) gives -0.0078 per WEEK = "
            "-0.0011 per day, i.e. essentially flat. Set to -0.002/day = -1.4%/week: the sign "
            "flips back from the 2026-10-06 vintage's +0.008 but the magnitude is near zero, "
            "which is the honest reading of a series oscillating +-15% week on week."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.022, "unit": "log per day", "prev_vintage": 0.022,
        "why": ("Unchanged. +-2 sd spans -0.046 to +0.042 per day = -27% to +34% per week, which "
                "covers both a renewed decline like W38->W39 (-19.4%) and the W39->W40 rebound "
                "(+27.2%) actually observed in the series."),
    },
    "regime_log_mean": {
        "value": 0.00, "unit": "log multiplier on every reporting-side median",
        "prev_vintage": 0.02,
        "why": (
            "Back to NEUTRAL from the +2% slow-side shift of 2026-10-06, because every signal that "
            "justified that shift reversed inside the cohort week. (a) Alert verification: 100% on "
            "6 and 7 Oct, 100% on 8 Oct, 97.1% on 9 Oct and 97.6% on 10 Oct (frame.national_"
            "alerts), against the 57.9% collapse of 30 September that drove the previous shift. "
            "(b) Testing throughput ROSE 381.3 -> 415.5 samples/day (+9.0%) while pooled "
            "positivity FELL 16.83% -> 15.04% (-10.6% relative) and confirmations/day were flat "
            "(-2.7%) (frame.testing) - specimen collection keeping pace, the mirror image of the "
            "contraction signature of the previous week. (c) Contact follow-up 80.0-83.5% across "
            "the cohort week against 73.1-82.0% the week before. (d) The result day is still the "
            "report day: new confirmed cases equal that day's national positives on 6 of 6 cohort "
            "days and 14 of 14 days with a published denominator (frame.lab_identity_check). "
            "Offsetting slow-side items (Ituri absent from the national alert table on 8 and 10 "
            "Oct; Sud-Ubangi absent 8-10 Oct; the North Kivu burial queue) are priced in q and in "
            "death_to_pm_result rather than here, so the system-wide factor is left neutral."),
    },
    "regime_log_sd": {
        "value": 0.150, "unit": "log", "prev_vintage": 0.155,
        "why": (
            "Narrowed very slightly. The delay distribution is still CONSTRUCTED, not fitted (no "
            "reporting triangle exists), but the corpus now carries a DIRECT onset-to-REPORT "
            "measurement for THIS outbreak: Ebengo et al., 'Early epidemiological and spatial "
            "assessment of the Bundibugyo Ebola virus outbreak 2026' (Epidemiological.org, posted "
            "12 June 2026; in-repo at data/web_research/flexible_summary.json, accessed "
            "2026-10-13) report onset -> first result as Gamma(shape 5.335, rate 0.620), mean "
            "8.6 d, n=313, and onset -> sample as Weibull(1.157, 4.859), mean 4.6 d, n=249. That "
            "sits between the two external anchors that disagreed by a factor of three "
            "(epiforecasts' ~4 d Isiro-based prior vs Akhmetzhanov et al. 2019's 11.6 d for North "
            "Kivu 2018-19), so the spread the regime factor has to span is a little smaller."),
    },
    "regime_clip": {"value": [0.68, 1.50], "unit": "multiplier", "prev_vintage": [0.68, 1.50],
                    "why": "Unchanged; the lower clip keeps the epiforecasts ~4 d anchor reachable."},

    # ---------------------------------------------------------------- cases
    "w_pm_mean": {
        "value": 0.322,
        "unit": "share of case confirmations that are post-mortem",
        "prev_vintage": 0.325,
        "why": ("Observed community post-mortem deaths / new confirmations (frame.composition): "
                "cohort week W41 120/375 = 0.3200, W40 131/385 = 0.3403, W39 123/383 = 0.3211, "
                "W38 136/475 = 0.2863; three-week pooled (W39-W41) 374/1143 = 0.3272. The series "
                "is no longer monotonically rising, so the mean is set at the cohort value nudged "
                "a hair towards the pooled value rather than above both."),
    },
    "w_pm_conc": {"value": 30, "unit": "Beta concentration", "prev_vintage": 30,
                  "why": "sd ~0.084; the week-to-week spread of the observed share is 0.02-0.05."},

    "case_onset_to_specimen_median_logmean": {
        "value": float(np.log(4.4)), "unit": "log days", "prev_vintage": float(np.log(4.6)),
        "why": ("TWO population-level anchors, both for this outbreak and both early-phase. "
                "(1) NEJM correspondence 'Clinical Characteristics of Patients Infected with "
                "Bundibugyo Virus, DRC 2026' (doi 10.1056/NEJMc2608070): among 129 patients who "
                "tested positive and had both dates recorded, onset -> sample collection had "
                "median 4.8 d (95% CrI 3.5-7.8), mean 7.4 d (5.3-13.5). (2) Ebengo et al. 2026 "
                "(Epidemiological.org, 12 Jun 2026, in-repo flexible_summary.json): onset -> "
                "sample Weibull(shape 1.157, scale 4.859) on n=249, mean 4.6 d, hence median "
                "4.859*(ln2)^(1/1.157) = 3.54 d. ONLY these population-level surveillance-delay "
                "statistics were taken from either source. The living-channel median is centred "
                "between them, below NEJM's 4.8 (whose sample also contains post-mortem "
                "confirmations, modelled separately) and above Ebengo's early-phase 3.54 (whose "
                "geography was three health zones, against 64 now)."),
    },
    "case_onset_to_specimen_median_logsd": {"value": 0.19, "unit": "log days", "prev_vintage": 0.19,
                                            "why": "Matches the NEJM 95% CrI 3.5-7.8 on the median."},
    "case_onset_to_specimen_median_clip": {"value": [3.0, 7.8], "unit": "days",
                                           "prev_vintage": [3.0, 7.8],
                                           "why": "The NEJM credible interval on the median."},
    "case_onset_to_specimen_sdlog": {
        "value": [0.72, 1.05], "unit": "log, Uniform", "prev_vintage": [0.72, 1.05],
        "why": ("Chosen so the component mean sits near the NEJM mean of 7.4 d given a median near "
                "4.8 d (mean/median = exp(s^2/2) => s ~ 0.93 at the centre)."),
    },
    "case_specimen_to_count_median": {
        "value": [0.55, 1.80], "unit": "days, Uniform", "prev_vintage": [0.6, 1.9],
        "why": ("Shortened marginally. The national series IS a result-date series: new confirmed "
                "cases equal that day's national positives on 6 of 6 cohort-week days and 14 of 14 "
                "days with a published denominator (frame.lab_identity_check), so there is no "
                "national aggregation step after the result. WHO (20 Sep 2026): 26 active "
                "laboratories, >4700 samples/day capacity against 415.5/day actually analysed "
                "(frame.testing) - an order of magnitude of headroom, and throughput rose this "
                "week. The upper bound is cut from 1.9 to 1.8 because the one-day verification "
                "collapse that justified it has not recurred."),
    },
    "case_specimen_to_count_sdlog": {"value": [0.50, 0.95], "unit": "log, Uniform",
                                     "prev_vintage": [0.50, 0.95],
                                     "why": "Unimodal, effectively zero beyond ~2 weeks."},

    "onset_to_death_median": {
        "value": [7.2, 9.6], "unit": "days, Uniform", "prev_vintage": [7.2, 9.6],
        "why": ("Unchanged - biological, and NOT scaled by the regime factor. WHO, 2 August 2026, "
                "on the 1 052 deaths analysed: median interval from symptom onset to death of "
                "eight days, almost half of deaths within the first week (context_summary.json). "
                "Pooled literature estimate 9.3 d (95% CI 8.5-10.1) and the IDM spatial model's "
                "input mean of 12 d (flexible_summary.json) bracket it from above."),
    },
    "onset_to_death_sdlog": {"value": [0.45, 0.75], "unit": "log, Uniform",
                             "prev_vintage": [0.45, 0.75],
                             "why": "Consistent with 'almost half of deaths within the first week'."},

    "death_to_pm_result_median": {
        "value": [1.8, 4.1], "unit": "days, Uniform", "prev_vintage": [1.5, 3.6],
        "why": ("RAISED ~0.3-0.5 d: the single clearest new slow-side signal of the week, and it "
                "is measured, not asserted (frame.burial_queue). North Kivu's safe-burial pillar, "
                "which swabbed 43 of 45 alerts (95.6%) on 30 Sep and 51 of 51 (100%) on 2 Oct, "
                "now carries a standing queue of bodies: 51 carried over to the following day on "
                "8 Oct, 37 on 9 Oct and 48 on 10 Oct, with only 50 of 87 expected burials carried "
                "out on 9 Oct (64.9%) and 53 of 101 on 10 Oct (52.5%), against a mean 50.75 swabs "
                "per day - Little's law gives 48/50.75 = 0.95 d of queue. Ituri carries 8.0 "
                "alerts/day over against 69.2 swabs/day = 0.12 d. Swab-weighted nationally the "
                "queue is 0.467 d against about 0.05 d a week ago. Ituri also recorded 22-32% "
                "burial failures on four of the six days, with resistance at Bambu, Mangala, "
                "Mandima, Komanda, Nyankunde, Mongbwalu, Nia-Nia and Fataki."),
    },
    "death_to_pm_result_sdlog": {"value": [0.68, 1.08], "unit": "log, Uniform",
                                 "prev_vintage": [0.65, 1.05],
                                 "why": ("Marginally fatter for the refusal/resistance tail: 26 "
                                         "and 23 recorded instances of resistance to safe burial "
                                         "in Ituri on 9 and 10 Oct, and Tshopo swabbed only 3 of "
                                         "8 expected bodies (37.5%) on 7 Oct.")},

    # ---------------------------------------------------------------- deaths
    "w_cte_mean": {
        "value": 0.350,
        "unit": "share of confirmed deaths that occur inside a treatment centre",
        "prev_vintage": 0.312,
        "why": ("RAISED. Observed intra-CTE deaths / all confirmed deaths (frame.composition): "
                "cohort week W41 68/188 = 0.3617, W40 59/190 = 0.3105, W39 69/192 = 0.3594, "
                "W38 86/222 = 0.3874; three-week pooled (W39-W41) 196/570 = 0.3439. The share has "
                "now moved in both directions within four weeks, so the mean is set between the "
                "cohort value and the three-week pooled value rather than at the cohort value. "
                "This is the single largest contributor to the deaths headline, and it moves the "
                "death channel FASTER because intra-CTE deaths enter the same day's table."),
    },
    "w_cte_conc": {"value": 22, "unit": "Beta concentration", "prev_vintage": 25,
                   "why": ("Widened (sd 0.091 -> 0.100) because the observed share has oscillated "
                           "0.387 -> 0.359 -> 0.311 -> 0.362 over four weeks with no trend, so a "
                           "single week pins it only loosely.")},
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform", "prev_vintage": [0.35, 1.00],
        "why": ("Unchanged. INSP's SitRep for data day D lists the confirmed deaths OF THAT DAY, "
                "and the community/intra-CTE split closes exactly on 6 of 6 cohort-week days "
                "(frame.cohort_week_narrative.split_closes), so this is same-day to next-day."),
    },
    "cte_death_to_report_sdlog": {"value": [0.50, 0.95], "unit": "log, Uniform",
                                  "prev_vintage": [0.50, 0.95], "why": "Short, unimodal."},

    # ------------------------------------------- harmonisation / batch channel
    "q_cases_mean": {
        "value": 0.135,
        "unit": "share of the eventually-reported cohort that reaches the national total only "
                "through DHIS2 cleaning / provincial reconciliation",
        "prev_vintage": 0.150,
        "why": ("LOWERED, but only modestly - the 2026-10-06 vintage's own lesson was that one "
                "week's throughput/positivity signature does not justify a large swing in either "
                "direction. Down-weighting evidence, all inside the cohort week: (a) the "
                "quantified one-day alert backlog that drove the previous rise did not recur - "
                "verification was 100% (6, 7, 8 Oct), 97.1% (9 Oct) and 97.6% (10 Oct) "
                "(frame.national_alerts); (b) the contraction signature reversed - samples/day "
                "381.3 -> 415.5 (+9.0%), pooled positivity 16.83% -> 15.04% (-10.6% relative), "
                "confirmations/day flat (frame.testing); (c) contact follow-up 80.0-83.5% against "
                "73.1-82.0%; (d) no backlog dump - the largest cohort-week daily increments are 69 "
                "cases and 40 deaths against mean+2sd thresholds of 108.5 and 59.8 "
                "(frame.backlog_dump_screen), zero exceedances. Holding it up: Ituri, with about "
                "74% of cumulative cases, transmitted NO alert data at all for 8 October and no "
                "updated alert or contact data for 10 October; Sud-Ubangi transmitted nothing on "
                "8, 9 and 10 October; South Kivu nothing on 4 and 6 October; Ituri's community-"
                "engagement reporting covered 10-11 of its 28 affected health zones (36-39.3%) "
                "all week; WHO records only 201 of 750 expected community alerts reported on "
                "4 October (26.8%); the outbreak reached 64 health zones in seven provinces with "
                "Alimbongo newly affected (WHO AFRO external situation report 21, data as of "
                "4 Oct, in-repo spread_summary.json); and INSP reports for 10 October that "
                "retrospective entry of Haut-Uele data into the DHIS2 Tracker had only just "
                "started (pharma_summary.json) - the harmonisation channel is demonstrably live. "
                "UPPER anchor unchanged: WHO's reconciliation week to 26 July 2026, 272 of 839 "
                "added cases = 32.4%."),
    },
    "q_cases_conc": {"value": 26, "unit": "Beta concentration", "prev_vintage": 26,
                     "why": "sd ~0.065; 90% of the mass runs roughly 0.04-0.25, inside the 32.4% "
                            "upper anchor."},
    "q_deaths_mean": {
        "value": 0.165, "unit": "same, for deaths", "prev_vintage": 0.175,
        "why": ("Lowered LESS than q_cases, so the case/death gap widens. Higher than cases for "
                "the standing reason - WHO's same reconciliation split gives 174 of 470 added "
                "deaths = 37.0%, and retrospective DEATH corrections recur in the INSP record - "
                "and held up further this week by two death-specific findings: (a) the measured "
                "North Kivu burial queue, 48 bodies carried over at the cut against a 19.42% "
                "post-mortem confirmation rate = about 10.9 expected confirmed community deaths "
                "deferred past 10 October, i.e. 5.0% of the 7-day-equivalent death cohort of "
                "220.0 (frame.burial_queue); and (b) INSP's explicit statement for 5, 6 and "
                "7 October that 'the upward reporting of community-death alerts in Bas-Uele "
                "remains weak and late, so deaths occurring in the community continue to be "
                "ascertained incompletely and with delay' (context_summary.json)."),
    },
    "q_deaths_conc": {"value": 23, "unit": "Beta concentration", "prev_vintage": 23,
                      "why": "sd ~0.075."},

    "H_cases": {
        "value": [0.29, 0.25, 0.17, 0.11, 0.18], "scale": 13,
        "prev_vintage": [0.28, 0.25, 0.17, 0.11, 0.19],
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("Front-loaded a shade further. The cohort week's reporting interruptions were "
                "single-day province-level outages, not a queue: Ituri's alert table was blank for "
                "8 October and the national alert stream was back at 3 149 alerts with 97.1% "
                "verification on 9 October; there is no laboratory queue to drain (26 laboratories "
                ">4700 samples/day against 415.5 analysed). About 18% of the batch mass is still "
                "left beyond +4 for the zones with no working upward flow (Pawa and Boma Mangbetu "
                "'weak data reporting' on 5, 6, 7-10 Oct; Sud-Ubangi silent for three days; South "
                "Kivu point-of-entry completeness 55.6%)."),
    },
    "H_deaths": {
        "value": [0.20, 0.22, 0.19, 0.13, 0.26], "scale": 12,
        "prev_vintage": [0.22, 0.22, 0.18, 0.13, 0.25],
        "unit": "same, for deaths",
        "why": ("Shifted slightly LATER with a fatter beyond-+4 bucket, the opposite direction to "
                "cases. Retrospective death ATTRIBUTION is intrinsically slower than case "
                "confirmation, and this week the death side acquired a PERSISTENT rather than "
                "one-day backlog: North Kivu's carried-over bodies stood at 51, 37 and 48 on three "
                "consecutive days (frame.burial_queue), Bas-Uele's community-death alert reporting "
                "is described by INSP as 'weak and late' on three days, and Bas-Uele's "
                "continuity-of-care pillar transmitted nothing at all on 9 and 10 October."),
    },

    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 5, "unit": "days after the cohort Monday (2026-10-05)", "prev_vintage": 5,
        "why": ("INSP publishes the SitRep for data day D on D+1: the lag is exactly 1 day on all "
                "20 SitReps for data days 2026-09-20 to 2026-10-10, INCLUDING weekends "
                "(frame.insp_publication_lag; the one 2-day row is the known N°141 filename "
                "quirk, not a publication delay). So the last SitRep published on or before "
                "current_week_ending Sun 2026-10-11 carries data day Sat 2026-10-10 = cohort "
                "Monday + 5. THIS VINTAGE'S IMPROVEMENT OVER 2026-10-06: that SitRep is in the "
                "corpus (N°149, date_report 2026-10-11, frame.contract."
                "cut0_sitrep_published_in_corpus = true) and its data day IS the anchor "
                "(frame.contract.cut0_data_day_is_anchor = true), so cut_0 is an observed "
                "publication rather than an assumption. A week ago cut_0 sat one day beyond the "
                "anchor and was the largest single lever in the sensitivity analysis."),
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
    return norm.cdf((np.log(t) - mu) / s)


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

    # ---- calibration 1: NEJM onset -> specimen (the 2026-10-06 anchor, re-run)
    od_proxy = np.exp(pmc_mu)       # median of onset -> post-mortem result
    nejm = {
        "living_channel_onset_to_specimen_median_days": round(float(np.median(s1)), 3),
        "pooled_onset_to_specimen_median_days": round(
            float(np.median((1 - w_pm) * s1 + w_pm * od_proxy)), 3),
        "nejm_point_median_days": 4.8, "nejm_median_95CrI_days": [3.5, 7.8],
        "nejm_mean_days": 7.4,
    }

    # ---- calibration 2 (NEW): the only direct onset -> REPORT measurement for this
    # outbreak.  Ebengo et al. 2026, Gamma(shape 5.335, rate 0.620), mean 8.6 d, n=313.
    # Under the frame's laboratory identity (result day = national report day) this is
    # the quantity the model's case marginal estimates, for the early phase.
    ebengo = gamma_dist(5.335, scale=1.0 / 0.620)
    ebengo_cal = {
        "source": ("Ebengo DM et al., 'Early epidemiological and spatial assessment of the "
                   "Bundibugyo Ebola virus outbreak 2026', Epidemiological.org, posted "
                   "2026-06-12; in-repo data/web_research/flexible_summary.json, accessed "
                   "2026-10-13"),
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
                       "cut0_data_day_is_anchor": con["cut0_data_day_is_anchor"]},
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
        "params": {k: {kk: (vv.tolist() if isinstance(vv, np.ndarray) else vv)
                       for kk, vv in v.items()} for k, v in PARAMS.items()},
    }
    json.dump(diagnostics, open(DIAG, "w"), indent=1, default=float)
    print("wrote", DIAG)
    print(json.dumps({k: diagnostics[k] for k in
                      ["p_k_median", "conditional_weekly_delay_pmf_median",
                       "marginal_routine_delay", "regime_factor", "nejm_calibration",
                       "ebengo_onset_to_report_calibration"]}, indent=1, default=float))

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
