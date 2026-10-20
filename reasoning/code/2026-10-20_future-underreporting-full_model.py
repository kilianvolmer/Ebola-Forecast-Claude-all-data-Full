#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak, DRC.  Vintage 2026-10-20.

Denominator: the cohort of DRC cases with SYMPTOM ONSET (deaths with DATE OF
DEATH) in the 7 days ending current_week_ending (Mon 2026-10-12 .. Sun
2026-10-18, ISO week 2026-W42) THAT WILL EVENTUALLY BE REPORTED AS CONFIRMED.
Occurrences that are NEVER reported are excluded here; they belong to the
separate permanent under-reporting task.

Estimator, per metric and per Monte-Carlo draw:

    p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

    unreported_this_week    = 1 - p_0
    late_report_fraction_+k = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

so the coherence identities hold EXACTLY on every draw; the published numbers
are marginal quantiles of that joint distribution.

The architecture is deliberately identical to the 2026-10-13 vintage, so that
the `ALL_as_prev` scenario of the sensitivity script reproduces that vintage's
published medians; every movement in this week's numbers is attributable to the
named parameter updates below.  Every judgement call is a named entry of PARAMS
carrying its own justification string, its 2026-10-13 value, and the in-repo
file or citation it rests on.  Run the frame builder first.
"""
import datetime as dt
import json
import os

import numpy as np
from scipy.stats import norm, gamma as gamma_dist

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-20_future-underreporting-full"
FRAME = os.path.join(CODE, f"{TAG}_frame.json")
DIAG = os.path.join(CODE, f"{TAG}_diagnostics.json")
CSV = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-20_full.csv")

N_DRAWS = 400_000
SEED = 20261020
CHUNK = 50_000

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

# =====================================================================
# PARAMETERS.  Each entry: value, what it is, what it rests on, and its
# 2026-10-13 value.  Frame references are keys of
# reasoning/code/2026-10-20_future-underreporting-full_frame.json.
# =====================================================================
PARAMS = {

    # ---------------------------------------------------------------- shared
    "occurrence_tilt_r_mean": {
        "value": 0.001,
        "unit": "log change per day in the occurrence intensity across the cohort week",
        "prev_vintage": -0.002,
        "why": (
            "Sign flips back, magnitude still ~0. The report-date weekly totals from the series "
            "(frame.weekly_totals_from_series) are 383 (W39), 487 (W40), 463 (W41) and 486 (W42) "
            "cases and 192, 224, 233, 221 deaths. The cohort week is the FIRST since 2026-09-01 "
            "with all seven report-days observed, so no 7-day-equivalent scaling is needed and "
            "W41 is now known complete at 463/233 - against the 427.2/220.0 the 2026-10-13 "
            "vintage projected from its six observed days (it under-projected by 7.7% / 5.6%). "
            "A log-linear fit through the last three complete weeks (487, 463, 486) gives "
            "about -0.001 per WEEK, i.e. flat; through the last four (383, 487, 463, 486) "
            "+0.066 per week, but that fit is dominated by W39's dip. +0.001 per day = +0.7% per "
            "week is the honest reading of a flat series with +-5% week-on-week noise. A POSITIVE "
            "tilt puts marginally more cohort mass on the later days of the week, which have less "
            "delay available, so it marginally RAISES unreported_this_week; the sensitivity shows "
            "the effect is nil to three decimals."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.022, "unit": "log per day", "prev_vintage": 0.022,
        "why": ("Unchanged. +-2 sd spans -0.043 to +0.045 per day = -26% to +37% per week, which "
                "still covers both the W38->W39 fall (-19.4%) and the W39->W40 rebound (+27.2%) "
                "actually observed in the series."),
    },
    "regime_log_mean": {
        "value": 0.00, "unit": "log multiplier on every reporting-side median",
        "prev_vintage": 0.00,
        "why": (
            "HELD NEUTRAL, deliberately, because this week's operational signals point both ways "
            "and roughly cancel. FAST side: testing throughput rose again, 416.6 -> 449.6 samples "
            "per day (+7.9%) on a full seven-day comparison, with pooled positivity essentially "
            "flat, 15.88% -> 15.41% (frame.testing); national alert verification was 98.3%, "
            "98.1%, 98.5%, 99.1%, 99.7% and 99.9% on six of the seven cohort days "
            "(frame.national_alerts); and the national series is still a laboratory-result-date "
            "series - new confirmed cases equal that day's national positives on 6 of 7 cohort "
            "days exactly and the seventh (16 Oct) differs by exactly the two confirmations of "
            "Nord-Ubangi, the newly affected eighth province, which is not in the national "
            "positivity line (frame.lab_identity_check). SLOW side: alert verification fell to "
            "90.5% on 15 October (358 alerts unverified); validated suspected cases were left "
            "UNINVESTIGATED in Ituri on six of the seven cohort days (26, 7, 0, 17, 17, 8, 6 = 81 "
            "for the week, frame.case_side_deferral), a channel that did not exist a week ago; "
            "national contact follow-up slipped to 76.9-81.8% against 80.0-83.5% the week before, "
            "with Ituri at 69.9% on 16 and 18 October and Bunia at 24.9-27.7%; and the outbreak "
            "added an eighth province. Both sets are priced where they act - the throughput in "
            "nothing (it is already head-room), the Ituri investigation queue and the new "
            "geography in q_cases - so the system-wide factor is left neutral rather than moved "
            "twice over."),
    },
    "regime_log_sd": {
        "value": 0.150, "unit": "log", "prev_vintage": 0.150,
        "why": (
            "Unchanged. The delay distribution is still CONSTRUCTED, not fitted - the report-date "
            "series never revises backwards, so no reporting triangle exists - and the spread the "
            "factor has to span is the same as a week ago: this outbreak's own direct "
            "onset-to-report measurement (Ebengo et al. 2026, Gamma mean 8.6 d) sits between "
            "epiforecasts' ~4 d Isiro-based prior and Akhmetzhanov et al. 2019's 11.6 d for North "
            "Kivu 2018-19."),
    },
    "regime_clip": {"value": [0.68, 1.50], "unit": "multiplier", "prev_vintage": [0.68, 1.50],
                    "why": "Unchanged; the lower clip keeps the epiforecasts ~4 d anchor reachable."},

    # ---------------------------------------------------------------- cases
    "w_pm_mean": {
        "value": 0.300,
        "unit": "share of case confirmations that are post-mortem",
        "prev_vintage": 0.322,
        "why": ("LOWERED. Observed community post-mortem deaths / new confirmations "
                "(frame.composition): cohort week W42 135/487 = 0.2772, W41 157/463 = 0.3391 "
                "(now complete, where the 2026-10-13 vintage had only its six observed days at "
                "0.3200), W40 131/385 = 0.3403, W39 123/383 = 0.3211. The W42 value is the lowest "
                "of the four weeks. Following the rule adopted last vintage - do not chase a "
                "single week - the mean is set BETWEEN the cohort value (0.277) and the two-week "
                "pooled value (292/950 = 0.3074), at 0.300. Lowering w_pm moves the CASE channel "
                "faster, because post-mortem confirmations carry the whole onset->death interval "
                "before any reporting step."),
    },
    "w_pm_conc": {"value": 27, "unit": "Beta concentration", "prev_vintage": 30,
                  "why": ("Widened (sd 0.084 -> 0.088): the observed share has now moved 0.340 -> "
                          "0.339 -> 0.277 in three weeks, a larger one-week step than any "
                          "previous vintage had to absorb.")},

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
                "The living-channel median stays centred between them."),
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
        "why": ("Unchanged. The national series IS a result-date series: new confirmed cases "
                "equal that day's national positives on 6 of 7 cohort days exactly, the seventh "
                "differing by exactly the two Nord-Ubangi confirmations absent from the national "
                "positivity line (frame.lab_identity_check), so there is no national aggregation "
                "step after the result. Laboratory head-room is unchanged and large (WHO, 20 Sep "
                "2026: 26 active laboratories, >4 700 samples/day capacity against 449.6/day "
                "actually analysed). The Ituri investigation queue of this week sits UPSTREAM of "
                "the specimen, not here, and is priced in q_cases."),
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
        "value": [1.8, 4.1], "unit": "days, Uniform", "prev_vintage": [1.8, 4.1],
        "why": ("HELD, as an explicit no-move with both sides named - last vintage's own lesson "
                "was that the deaths headline rests on two offsetting levers and should not be "
                "whipsawed. The measured queue is marginally SMALLER: North Kivu states 40 bodies "
                "carried over to the following day at the cut (18 Oct) against 48 a week ago, "
                "with 44 and 47 on the two preceding days, i.e. a persistent but no longer "
                "growing queue; Little's law on the two provinces that publish it gives North "
                "Kivu 40/54.5 = 0.73 d (0.95 d last week) and Ituri 10.0/69.7 = 0.14 d, a "
                "swab-weighted national 50/124.2 = 0.40 d against 0.467 d (frame.burial_queue). "
                "The refusal TAIL is marginally FATTER: Ituri could not swab 119 of the 607 "
                "bodies it handled across the cohort week (19.6%), with 32 recorded resistances "
                "at Bambu, Nia-Nia, Tchomia, Mangala and Mandima on 13 October alone; a body was "
                "forcibly taken from a burial team at Bafwasende (Tshopo) on 14 October and "
                "swabbing refusals there continued on 16-18 October; and INSP repeats on 13, 14, "
                "15, 16, 17 and 18 October - six consecutive days, against three a week ago - "
                "that the upward reporting of community death alerts in Bas-Uele remains weak. "
                "The two movements are of the same order and opposite sign, so the interval is "
                "left where it is."),
    },
    "death_to_pm_result_sdlog": {"value": [0.68, 1.08], "unit": "log, Uniform",
                                 "prev_vintage": [0.68, 1.08],
                                 "why": "Held for the same reason; the refusal tail is unchanged "
                                        "in kind and slightly larger in count."},

    # ---------------------------------------------------------------- deaths
    "w_cte_mean": {
        "value": 0.370,
        "unit": "share of confirmed deaths that occur inside a treatment centre",
        "prev_vintage": 0.350,
        "why": ("RAISED. Observed intra-treatment-centre deaths / all confirmed deaths "
                "(frame.composition): cohort week W42 86/221 = 0.3891 - the highest of the four "
                "weeks - against W41 76/233 = 0.3262 (now complete; the 2026-10-13 vintage had "
                "0.3617 from its six observed days), W40 59/190 = 0.3105 and W39 69/192 = 0.3594. "
                "Two-week pooled (W41+W42) 162/454 = 0.3568. The share has moved in both "
                "directions in each of the last four weeks, so the mean is again set BETWEEN the "
                "cohort value (0.389) and the pooled value (0.357), at 0.370. Raising w_cte moves "
                "the DEATH channel faster, because intra-treatment-centre deaths enter the same "
                "day's national table."),
    },
    "w_cte_conc": {"value": 22, "unit": "Beta concentration", "prev_vintage": 22,
                   "why": ("Unchanged and deliberately wide (sd ~0.100): the observed share has "
                           "now run 0.359 -> 0.311 -> 0.326 -> 0.389 over four weeks with no "
                           "trend, so a single week pins it only loosely.")},
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform", "prev_vintage": [0.35, 1.00],
        "why": ("Unchanged. INSP's SitRep for data day D lists the confirmed deaths OF THAT DAY, "
                "and the community / intra-treatment-centre split closes exactly on 7 of 7 "
                "cohort-week days, each day's narrative total equalling the series increment "
                "(frame.cohort_week_daily), so this is same-day to next-day."),
    },
    "cte_death_to_report_sdlog": {"value": [0.50, 0.95], "unit": "log, Uniform",
                                  "prev_vintage": [0.50, 0.95], "why": "Unchanged. Short, unimodal."},

    # ------------------------------------------- harmonisation / batch channel
    "q_cases_mean": {
        "value": 0.140,
        "unit": "share of the eventually-reported cohort that reaches the national total only "
                "through DHIS2 cleaning / provincial reconciliation",
        "prev_vintage": 0.135,
        "why": ("RAISED a third of last week's step size, on three NEW up-weighting findings "
                "inside the cohort week, against down-weighting evidence that is mostly the same "
                "as the evidence already priced a week ago. UP: (a) a case-side deferral channel "
                "that did not exist a week ago - validated suspected cases left UNINVESTIGATED in "
                "Ituri on six of the seven cohort days (26, 7, 0, 17, 17, 8, 6 = 81 for the "
                "week); at the week's own confirmation yield of 487 confirmations per 3 654 "
                "validated suspects (13.33%) that is about 10.8 deferred confirmations, 2.2% of "
                "the 486-case cohort (frame.case_side_deferral); (b) the outbreak added an EIGHTH "
                "province on 16 October - Nord-Ubangi, through Wapinda health zone - re-basing "
                "the national count to 66 of 178 health zones; a province reporting for the first "
                "time has no working upward data flow, exactly the Sud-Ubangi and Bas-Uele "
                "pattern of September; (c) national alert verification fell to 90.5% on "
                "15 October, 358 alerts unverified, after six weeks in which only one day had "
                "fallen below 95%. Also holding it up: South Kivu transmitted nothing on 13, 14, "
                "15 and 16 October and Sud-Ubangi nothing on 12, 16, 17 and 18 October; Ituri's "
                "community-engagement reporting again covered only 10 of its 28 affected health "
                "zones (35.7-36%) on every day of the week; national contact follow-up slipped to "
                "76.9-81.8%. DOWN: no backlog dump (frame.backlog_dump_screen - zero daily "
                "increments above mean+2sd); verification >=98% on six of seven days; throughput "
                "up 7.9%; the laboratory identity still holds. UPPER anchor unchanged: WHO's "
                "reconciliation week to 26 July 2026, 272 of 839 added cases = 32.4%."),
    },
    "q_cases_conc": {"value": 26, "unit": "Beta concentration", "prev_vintage": 26,
                     "why": "Unchanged; sd ~0.066, 90% of the mass runs roughly 0.05-0.26, inside "
                            "the 32.4% upper anchor."},
    "q_deaths_mean": {
        "value": 0.165, "unit": "same, for deaths", "prev_vintage": 0.165,
        "why": ("HELD, an explicit no-move with both sides named. Still higher than cases for the "
                "standing reason - WHO's same reconciliation split gives 174 of 470 added deaths "
                "= 37.0%, and retrospective death corrections recur in the INSP record. UP this "
                "week: INSP repeats on SIX consecutive days (13-18 Oct), against three a week "
                "ago, that the upward reporting of community death alerts in Bas-Uele remains "
                "weak, so community deaths there continue to be ascertained incompletely and "
                "late; Tshopo's swabbing was refused at Bafwasende and a body was forcibly taken "
                "from a burial team there on 14 October, with investigations around its confirmed "
                "cases 65-70 blocked on 16, 17 and 18 October; and Ituri's health-zone table of "
                "16 October carries 493 confirmed deaths as still 'to be allocated' against 223 "
                "and 233 in late August - a growing death-ATTRIBUTION backlog (sub-national "
                "allocation, so it does not by itself move the national total, but it is a direct "
                "measure of how far behind death attribution runs). DOWN: the measured burial "
                "queue is slightly smaller - 40 bodies carried over at the cut against 48 a week "
                "ago, worth about 8.3 expected confirmed community deaths at the week's 16.56% "
                "confirmation rate per body swabbed, i.e. 3.8% of the 221-death cohort against "
                "4.9% a week ago (frame.burial_queue) - and the intra-treatment-centre share of "
                "deaths rose to a four-week high, which is priced in w_cte."),
    },
    "q_deaths_conc": {"value": 23, "unit": "Beta concentration", "prev_vintage": 23,
                      "why": "Unchanged; sd ~0.076."},

    "H_cases": {
        "value": [0.27, 0.26, 0.17, 0.11, 0.19], "scale": 13,
        "prev_vintage": [0.29, 0.25, 0.17, 0.11, 0.18],
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("A small shift of mass from +1 to +2 and a hair more beyond +4. Two reasons, both "
                "published before the cutoff. (1) North Kivu - about a quarter of cumulative "
                "cases - held a province-wide 'Stop Ebola' day on Monday 19 October, the first "
                "day of reporting week +1: Radio Okapi and Radio Moto (both 19 October 2026, "
                "French; in-repo data/web_research/other_findings_summary.json) report markets, "
                "shops, filling stations and schools closed and motorcycle taxis scarce across "
                "Beni, Butembo, Oicha, Lubero-centre and Kasindi-Lubiriha. Whether that slows or "
                "raises notification is genuinely ambiguous - response teams kept military escort "
                "- so the shift is deliberately small. (2) The eighth province (Nord-Ubangi, "
                "16 Oct) and the four silent days each of South Kivu and Sud-Ubangi leave a "
                "little more of the batch mass beyond +4, for the zones with no working upward "
                "flow."),
    },
    "H_deaths": {
        "value": [0.19, 0.23, 0.19, 0.13, 0.26], "scale": 12,
        "prev_vintage": [0.20, 0.22, 0.19, 0.13, 0.26],
        "unit": "same, for deaths",
        "why": ("The same 0.01 shift from +1 to +2 for the 'Stop Ebola' day, otherwise unchanged: "
                "retrospective death ATTRIBUTION remains intrinsically slower than case "
                "confirmation, and the two findings that justified the later weighting a week ago "
                "both persisted or worsened - North Kivu carried 44, 47 and 40 bodies over on the "
                "last three days of the cohort week, and Bas-Uele's community-death alert "
                "reporting is described as weak on six consecutive days."),
    },

    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 6, "unit": "days after the cohort Monday (2026-10-12)", "prev_vintage": 5,
        "why": ("CHANGED, and this is the single largest arithmetic difference from the "
                "2026-10-13 vintage. Horizon 0 is measured AS OF THE ANCHOR, the convention used "
                "in every vintage of this note; what changed is that the anchor now coincides "
                "with the week's end. The latest date on or before the cutoff carrying a "
                "cumulative confirmed total is 2026-10-18 - Sunday, i.e. current_week_ending "
                "itself - anchoring 9 552 / 4 602 from INSP SitRep N°157 (frame.anchor), so "
                "cut_0 = Monday + 6 and the cohort REPORT week is complete for the first time "
                "since the 2026-09-01 vintage, which faced the same configuration (anchor "
                "2026-08-30 = current_week_ending) and likewise set cut_0 = 6. The model refuses "
                "to run unless the frame confirms that cut_0's data day IS the anchor AND is "
                "current_week_ending. NOTE for vintage comparison: INSP publishes the SitRep for "
                "data day D on D+1 (26 of 28 SitReps for data days 2026-09-20 to 2026-10-18; the "
                "two 2-day rows are the N°141 filename quirk and the Sunday 11 October report, "
                "which skipped Monday), so the SitRep for data day 18 October appeared on "
                "Monday 19 October. A reader who prefers 'published on or before "
                "current_week_ending' should use the cut0_5 scenario of the sensitivity file, "
                "which is the number directly comparable with the 2026-10-13 headline. A complete "
                "report week is NOT a complete occurrence week: an occurrence on Sunday "
                "18 October still has only 0.5 days of delay available at cut_0."),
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
    assert con["cut0_data_day_is_current_week_ending"], \
        "cut_0 data day is not current_week_ending this vintage"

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
    ebengo = gamma_dist(5.335, scale=1.0 / 0.620)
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
                       "ebengo_onset_to_report_calibration", "median_identity_residuals"]},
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
