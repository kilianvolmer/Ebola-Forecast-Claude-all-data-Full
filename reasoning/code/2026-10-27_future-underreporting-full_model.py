#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak, DRC.  Vintage 2026-10-27.

Denominator: the cohort of DRC cases with SYMPTOM ONSET (deaths with DATE OF
DEATH) in the 7 days ending current_week_ending (Mon 2026-10-19 .. Sun
2026-10-25, ISO week 2026-W43) THAT WILL EVENTUALLY BE REPORTED AS CONFIRMED.
Occurrences that are NEVER reported are excluded here; they belong to the
separate permanent under-reporting task.

Estimator, per metric and per Monte-Carlo draw:

    p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

    unreported_this_week    = 1 - p_0
    late_report_fraction_+k = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

so the coherence identities hold EXACTLY on every draw; the published numbers
are marginal quantiles of that joint distribution.

The architecture is deliberately identical to the 2026-10-20 vintage, so that
the `ALL_as_prev` scenario of the sensitivity script reproduces that vintage's
published medians; every movement in this week's numbers is attributable to the
named parameter updates below.  Every judgement call is a named entry of PARAMS
carrying its own justification string, its 2026-10-20 value, and the in-repo
file or citation it rests on.  Run the frame builder first.
"""
import datetime as dt
import json
import os

import numpy as np
from scipy.stats import norm, gamma as gamma_dist

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-27_future-underreporting-full"
FRAME = os.path.join(CODE, f"{TAG}_frame.json")
DIAG = os.path.join(CODE, f"{TAG}_diagnostics.json")
CSV = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-27_full.csv")

N_DRAWS = 400_000
SEED = 20261027
CHUNK = 50_000

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

# =====================================================================
# PARAMETERS.  Each entry: value, what it is, what it rests on, and its
# 2026-10-20 value.  Frame references are keys of
# reasoning/code/2026-10-27_future-underreporting-full_frame.json.
# =====================================================================
PARAMS = {

    # ---------------------------------------------------------------- shared
    "occurrence_tilt_r_mean": {
        "value": 0.010,
        "unit": "log change per day in the occurrence intensity across the cohort week",
        "prev_vintage": 0.001,
        "why": (
            "RAISED, and the two metrics disagree sharply this week, which is why it is a "
            "compromise with a widened sd. The cohort week is the first since 2026-10-13 that is "
            "NOT complete on the report side (six of seven report-days observed, "
            "frame.right_truncation), so the complete-week series cannot be extended to W43 and "
            "the honest like-for-like comparison is Mon-Sat against Mon-Sat "
            "(frame.cohort_week_partial_from_series vs frame.previous_week_mon_sat_from_series): "
            "cases 389 -> 412 (+5.9% per week, log +0.0574/week = +0.0082/day) and deaths "
            "180 -> 239 (+32.8%, log +0.0404/day). The last three COMPLETE weeks are 487, 463, "
            "486 cases and 224, 233, 221 deaths, i.e. flat. +0.010/day = +7.3% per week sits just "
            "above the case reading and far below the death reading; the death reading is "
            "deliberately shrunk because a single Mon-Sat comparison on 180 deaths is noisy and "
            "because a positive tilt RAISES unreported_this_week (more cohort mass on the later "
            "days of the week, which have less delay available), so shrinking is the conservative "
            "direction only in the sense of not over-claiming. The sensitivity shows the effect is "
            "nil to three decimals either way."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.030, "unit": "log per day", "prev_vintage": 0.022,
        "why": ("WIDENED from 0.022, because the two metrics' own Mon-Sat readings this week "
                "(+0.0082/day for cases, +0.0404/day for deaths) are 0.032 apart and a single "
                "shared tilt has to span both. +-2 sd now runs -0.050 to +0.070 per day = -30% to "
                "+63% per week."),
    },
    "regime_log_mean": {
        "value": 0.020, "unit": "log multiplier on every reporting-side median",
        "prev_vintage": 0.00,
        "why": (
            "MOVED OFF NEUTRAL for the first time in this series of vintages, by a small, measured "
            "amount, because the national detection chain acquired a measurable SHORT deferral "
            "this week that acts inside the routine channel rather than through the batch channel. "
            "Measured: of the 3 124 alerts validated as suspected cases across the six observed "
            "cohort days, 232 (7.4%) were left UNINVESTIGATED on the day - 23, 7, 12, 41, 100 and "
            "49 (frame.investigation, frame.case_side_deferral) - against 81 of 3 654 (2.2%) over "
            "the seven days of W42. The daily counts do not accumulate monotonically (they fall "
            "back to 49 after 100), so most of that deferral clears within a day or two: a >=1-day "
            "push on 7.4% of the flow is about +0.07 to +0.15 d on a ~4.4 d onset-to-specimen "
            "median, i.e. +1.6% to +3.4%. The national investigation rate itself fell 97.5% "
            "(21 Oct) -> 90.9% (22) -> 81.8% (23) -> 88.4% (24). Alert VERIFICATION also fell to "
            "84.2% on 23 October (3 427 of 4 068 verified), with North Kivu carrying 626 "
            "unverified of 2 074 INCLUDING 972 alerts carried over from the previous day "
            "(frame.national_alerts) - an explicit, named queue, worse than W42's single 90.5% "
            "day. Acting in the same direction on both metrics: North Kivu, about a quarter of "
            "cumulative cases, has been under a package of provincial movement restrictions since "
            "19 October (ban on gatherings and concerts; a four-passenger rule that raised fares "
            "33-67% on routes out of Butembo - Radio Moto 21 and 22 October 2026, in-repo "
            "data/web_research/other_findings_summary.json), which lengthens care-seeking and the "
            "movement of teams and specimens. OFFSETTING, and the reason the move is only +2%: "
            "testing throughput rose again, 449.6 -> 510.5 samples analysed per day (+13.5%, a "
            "six-day mean against a seven-day mean), pooled positivity fell 15.41% -> 13.78% "
            "(frame.testing), WHO for 19 October reports 26 active laboratories and combined "
            "capacity of over 5 000 samples a day against 510.5 actually analysed, and the "
            "national series is still a laboratory-result-date series on five of six cohort days "
            "(frame.lab_identity_check). The PERSISTENT part of the backlog - the provinces with "
            "no working upward flow - is priced separately in q, not here."),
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
        "value": 0.320,
        "unit": "share of case confirmations that are post-mortem",
        "prev_vintage": 0.300,
        "why": ("RAISED, reversing last week's fall. Observed community post-mortem deaths / new "
                "confirmations (frame.composition, frame.composition_pooled): cohort week W43 "
                "144/422 = 0.3412 on its six observed days, against W42 (complete) 135/487 = "
                "0.2772, W41 157/463 = 0.3391 and W40 131/385 = 0.3403. W42's 0.277 now looks "
                "like the outlier of the four weeks rather than a new level. Two-week pooled "
                "(W42 complete + W43 observed) = 279/909 = 0.3069. Following the standing rule - "
                "do not chase a single week, and especially not a PARTIAL one - the mean is set "
                "BETWEEN the cohort value (0.341) and the two-week pooled value (0.307), shaded "
                "toward the pooled value because the cohort week is six days: 0.320. Raising w_pm "
                "moves the CASE channel SLOWER, because post-mortem confirmations carry the whole "
                "onset-to-death interval before any reporting step."),
    },
    "w_pm_conc": {"value": 25, "unit": "Beta concentration", "prev_vintage": 27,
                  "why": ("Widened again (sd 0.088 -> 0.092): the observed share has now gone "
                          "0.339 -> 0.277 -> 0.341 in three weeks, i.e. it reversed a 6-point "
                          "move within one week, and this week's reading rests on six days.")},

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
                "The week's measured short deferral is carried by the regime factor instead, so "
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
        "why": ("Unchanged. The national series is still a result-date series: new confirmed "
                "cases equal that day's national positives on FIVE of the six observed cohort "
                "days exactly (frame.lab_identity_check). The sixth, 21 October, is a BREAK IN "
                "THE OTHER DIRECTION: INSP's SitRep N°160 states 71 new confirmations and 71 of "
                "580 samples positive, while the national cumulative total rises by only 61 "
                "(9 704 -> 9 765), and the same day's stated 41 deaths meet a series increment of "
                "40. Nothing catches up on 22, 23 or 24 October (51/51, 60/60, 88/88), so those "
                "10 positives were removed from, not deferred into, the national count - the "
                "signature of repeat positives on already-confirmed cases, not of an aggregation "
                "lag. Laboratory head-room is larger than a week ago (WHO, 19 Oct 2026: 26 active "
                "laboratories, combined capacity over 5 000 samples/day, newest laboratory at "
                "Biakato in Mandima, against 510.5 samples/day actually analysed). The alternative "
                "reading of 21 October - a genuine one-day aggregation lag - is priced in the "
                "`lab_lag` sensitivity scenario, not in the base case."),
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
        "value": [1.85, 4.40], "unit": "days, Uniform", "prev_vintage": [1.8, 4.1],
        "why": ("RAISED - last vintage's explicit hold is released, because the two levers that "
                "offset a week ago both moved the SAME way this week. (1) The queue GREW. INSP's "
                "own safe-burial tables (frame.burial_queue) give North Kivu 50 safe and dignified "
                "burials carried over to the following day at the cut (24 October), explicitly "
                "'for lack of agreement of the families', against 40 at the W42 cut, with 44, 57 "
                "and 45 earlier in the week; Little's law on the two provinces that publish the "
                "queue gives North Kivu 50/60.3 = 0.83 d (0.73 d a week ago), Ituri 9.4/58.4 = "
                "0.16 d (0.14 d) and a swab-weighted national 59.4/118.7 = 0.50 d against 0.40 d, "
                "i.e. +25%. (2) The refusal TAIL also grew: Ituri could not swab 18 of 104, 18 of "
                "71 and 20 of 70 bodies on 19-21 October, its burial completion ran 58.6-73.9%, "
                "and resistance is recorded at Bambu, Mangala, Fataki and Mandima on the cut day "
                "itself; in Tshopo five of six burials could not be carried out in the absence of "
                "the families on 19 October, nine bodies could not be swabbed on 20 October and a "
                "family recovered a body before the burial; Haut-Uele records refusals at Isiro "
                "(19 Oct) and community resistance at Boma Mangbetu and Legu (22 Oct); Bas-Uele "
                "carried out no safe burial at all on its alerts of 19 and 20 October, with the "
                "weak upward reporting of its community-death alerts listed again. The lower "
                "bound moves only 1.8 -> 1.85 and the upper 4.1 -> 4.40, so the central "
                "anchor rises 2.95 -> 3.125 d (+5.9%), of which the +2% regime factor supplies "
                "part: the increment SPECIFIC to the burial channel is about +3.9%, against a "
                "measured +25% queue growth on a queue that is itself ~0.5 d of a ~3 d interval "
                "(+3.3%). The asymmetric widening prices the fatter refusal tail."),
    },
    "death_to_pm_result_sdlog": {"value": [0.70, 1.12], "unit": "log, Uniform",
                                 "prev_vintage": [0.68, 1.08],
                                 "why": ("Widened for the fatter refusal tail named above, and "
                                         "for the killing of a nurse by a machete-wielding mob at "
                                         "Bafwasende (Tshopo) on 24 October 2026 - the cut day - "
                                         "after which responders are sheltering at the general "
                                         "hospital under police guard (Reuters/ThePrint and Al "
                                         "Jazeera, both 26 October 2026; Radio Okapi, 25 October "
                                         "2026; in-repo data/web_research/"
                                         "other_findings_summary.json), which bears on the "
                                         "right tail of body swabbing in that province.")},

    # ---------------------------------------------------------------- deaths
    "w_cte_mean": {
        "value": 0.390,
        "unit": "share of confirmed deaths that occur inside a treatment centre",
        "prev_vintage": 0.370,
        "why": ("RAISED for the second week running, and for the first time on a THREE-WEEK TREND "
                "rather than a one-week swing. Observed intra-treatment-centre deaths / all "
                "confirmed deaths (frame.composition, frame.composition_pooled): cohort week W43 "
                "96/240 = 0.4000 on its six observed days, W42 (complete) 86/221 = 0.3891, W41 "
                "76/233 = 0.3262, W40 59/190 = 0.3105. Two-week pooled (W42+W43) 182/461 = "
                "0.3948. The share has now risen in three consecutive weeks, which the previous "
                "vintage could not say (it recorded 0.359 -> 0.311 -> 0.326 -> 0.389, i.e. no "
                "trend), and the direction is consistent with WHO's report for 19 October of "
                "1 539 beds nationally at 66.9% occupancy and 1 029 patients in isolation or "
                "treatment. The mean is set between the LAST COMPLETE week (0.3891) and the "
                "partial cohort week (0.4000), at 0.390, rather than at the cohort value, because "
                "the 2026-10-20 vintage showed that a six-day reading of this very share can be "
                "3.5 points out in either direction once the Sunday lands. Raising w_cte moves "
                "the DEATH channel FASTER, because intra-treatment-centre deaths enter the same "
                "day's national table."),
    },
    "w_cte_conc": {"value": 18, "unit": "Beta concentration", "prev_vintage": 22,
                   "why": ("WIDENED (sd 0.100 -> 0.112) purely for the partial-week risk: this "
                           "vintage reads the share off six days, and the one measured instance "
                           "of that error (2026-10-13's 0.3617 from six days against the complete "
                           "0.3262) was 3.5 points.")},
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform", "prev_vintage": [0.35, 1.00],
        "why": ("Unchanged. INSP's SitRep for data day D lists the confirmed deaths OF THAT DAY, "
                "and the community / intra-treatment-centre split closes exactly against INSP's "
                "own stated day total on 6 of 6 observed cohort days, and against the series "
                "increment on 5 of 6 (frame.narrative_vs_series), so this is same-day to "
                "next-day."),
    },
    "cte_death_to_report_sdlog": {"value": [0.50, 0.95], "unit": "log, Uniform",
                                  "prev_vintage": [0.50, 0.95], "why": "Unchanged. Short, unimodal."},

    # ------------------------------------------- harmonisation / batch channel
    "q_cases_mean": {
        "value": 0.150,
        "unit": "share of the eventually-reported cohort that reaches the national total only "
                "through DHIS2 cleaning / provincial reconciliation",
        "prev_vintage": 0.140,
        "why": ("RAISED by twice last week's step, on the PERSISTENT part of a backlog that last "
                "vintage priced at +0.005 and expected might clear. It did not clear: it tripled "
                "and spread out of Ituri. (a) 232 validated suspected cases were left "
                "UNINVESTIGATED across the six observed cohort days against 81 across the seven "
                "days of W42 (frame.case_side_deferral); at the week's own confirmation yield of "
                "422 confirmations per 3 124 validated suspects (13.51%) that is about 31.3 "
                "deferred confirmations, 7.6% of the 412-case observed cohort, against 10.8 and "
                "2.2% a week ago. The SHORT, clearing part of that deferral is priced in the "
                "regime factor; what is priced here is the part that sits in provinces with no "
                "working upward flow - on 23 October 85 of the 100 uninvestigated suspects were "
                "in North Kivu and on 24 October 34 of 49, alongside 972 alerts carried over "
                "unverified in that province. (b) The provincial alert table SHRANK through the "
                "week, from seven provinces reporting on 20 October to five on 21-23 October and "
                "four on 24 October, with Bas-Uele, Sud-Ubangi and Tshopo all carrying every "
                "alert indicator as 'not available' on the cut day (frame.reporting_outages). "
                "(c) 213 of the 3 856 alerts notified on 20 October carried no definitive "
                "classification, 210 of them in the newly affected Nord-Ubangi, whose samples "
                "must in any case be shipped out of the province to the Gbadolite laboratory. "
                "(d) A STRIKE of the community-engagement actors in the Bunia health zone - the "
                "epicentre's largest urban zone - is named by INSP as a cause of Ituri's "
                "community-engagement reporting covering only 9 to 13 of its 28 affected health "
                "zones through the week. (Correction made at verification: an earlier draft of "
                "this string described the providers of the PK12 Isiro point of control in "
                "Bas-Uele as 'on strike for non-payment'. The in-repo record "
                "(data/context-summaries/context_summary.json) says they RESIGNED after two "
                "months of unpaid wages, reported for data day 2026-10-12, i.e. BEFORE the cohort "
                "week; it is standing context for Bas-Uele's weak upward flow, not a cohort-week "
                "event, and it is not counted as new evidence here.) (e) Haut-Uele's "
                "case-management data did "
                "not reach the national report on 20 and 24 October; North Kivu's case-management "
                "completeness ran 86%, 93% and 79%. DOWN-weighting: no backlog dump "
                "(frame.backlog_dump_screen - zero daily increments above mean+2sd on either "
                "metric); throughput up 13.5% with positivity down; the laboratory identity "
                "holding on five of six days; national contact follow-up IMPROVING across the "
                "week (77.8%, 79.7%, 84.8%, 89.1%, 88.4%, 87.1%) against 76.9-81.8% in W42; and "
                "alert verification at 100.0% on 19 October. UPPER anchor unchanged: WHO's "
                "reconciliation week to 26 July 2026, 272 of 839 added cases = 32.4%."),
    },
    "q_cases_conc": {"value": 26, "unit": "Beta concentration", "prev_vintage": 26,
                     "why": "Unchanged; sd ~0.069, 90% of the mass runs roughly 0.05-0.27, inside "
                            "the 32.4% upper anchor."},
    "q_deaths_mean": {
        "value": 0.180, "unit": "same, for deaths", "prev_vintage": 0.165,
        "why": ("RAISED - last vintage's explicit hold is released. Still higher than cases for "
                "the standing reason: WHO's same reconciliation split gives 174 of 470 added "
                "deaths = 37.0%, and retrospective death corrections recur in the INSP record. "
                "UP this week, all three of the components that were offsetting a week ago now "
                "point the same way. (a) The burial queue GREW rather than shrank: 59.4 bodies "
                "estimated in the queue at the cut (50 stated for North Kivu, 9.4 for Ituri on "
                "the province's own mean carry-in, which INSP does not state for 24 October) "
                "against 50 a week ago, worth about 13.2 expected confirmed community deaths at "
                "the week's 22.18% confirmation rate per body swabbed, i.e. 5.5% of the 239-death "
                "observed cohort against 3.8% a week ago (frame.burial_queue). (b) The refusal "
                "tail grew across four provinces (see death_to_pm_result_median). (c) A nurse was "
                "killed by a machete-wielding mob at Bafwasende, Tshopo, on the cut day itself, "
                "24 October 2026, with responders now sheltering at the general hospital under "
                "police guard and the army briefly deployed (Reuters/ThePrint and Al Jazeera, "
                "26 October 2026; Radio Okapi, 25 October 2026; actualite.cd, 26 October 2026; "
                "in-repo data/web_research/other_findings_summary.json) - the same health zone "
                "whose swabbing refusals and blocked investigations were already in last "
                "vintage's evidence. Tshopo in addition transmitted NO alert data at all for "
                "24 October. (d) The Ituri health-zone table's 493 confirmed deaths still 'to be "
                "allocated' is the newest such figure in the corpus but dates from data day "
                "2 October (SitRep N°141), so it adds no NEW information this week and is carried "
                "qualitatively only. DOWN: the intra-treatment-centre share of deaths rose again, "
                "but that is priced in w_cte, not here."),
    },
    "q_deaths_conc": {"value": 23, "unit": "Beta concentration", "prev_vintage": 23,
                      "why": "Unchanged; sd ~0.078."},

    "H_cases": {
        "value": [0.25, 0.27, 0.17, 0.11, 0.20], "scale": 13,
        "prev_vintage": [0.27, 0.26, 0.17, 0.11, 0.19],
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("0.02 of mass moved from +1 to +2 and 0.01 more left beyond +4. Last week's "
                "equivalent shift was 0.01, for a ONE-DAY event (the 19 October 'Stop Ebola' "
                "day). This week the reporting environment of week +1 is degraded for the whole "
                "week rather than for a day: North Kivu's provincial package of 19 October bans "
                "gatherings and concerts and limits vehicles to four passengers, with fares up "
                "33-67% on the Butembo routes (Radio Moto, 21 and 22 October 2026); three "
                "provinces transmitted no alert line at all on the cut day; and the Bafwasende "
                "killing of 24 October has withdrawn responders in that health zone. The extra "
                "0.01 beyond +4 is for the zones with no working upward flow - Sud-Ubangi and "
                "Bas-Uele silent again, Nord-Ubangi dependent on out-of-province sample "
                "transport, Ituri's community-engagement reporting at 9-13 of 28 health zones."),
    },
    "H_deaths": {
        "value": [0.18, 0.22, 0.19, 0.13, 0.28], "scale": 12,
        "prev_vintage": [0.19, 0.23, 0.19, 0.13, 0.26],
        "unit": "same, for deaths",
        "why": ("0.01 off +1 and 0.01 off +2, both into >+4. Retrospective death ATTRIBUTION "
                "remains intrinsically slower than case confirmation, and this week the slow tail "
                "is better evidenced than the near end: the standing burial queue GREW to 50 "
                "bodies in North Kivu at the cut and is explicitly attributed to families' "
                "refusal of agreement, which is not a queue that clears on a fixed service rate; "
                "Tshopo's swabbing was already being refused before the 24 October killing at "
                "Bafwasende; and Bas-Uele, whose community-death alert reporting INSP again calls "
                "weak, transmitted no alert data on the cut day."),
    },

    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 5, "unit": "days after the cohort Monday (2026-10-19)", "prev_vintage": 6,
        "why": ("BACK TO 5, and this week - unusually - the two defensible readings AGREE, so the "
                "ambiguity that dominated the 2026-10-20 vintage does not arise. (1) "
                "Anchor-based reading, the convention used in every vintage of this note: the "
                "latest date on or before the cutoff carrying a cumulative confirmed total is "
                "2026-10-24, a SATURDAY, anchoring 9 964 / 4 841 from INSP SitRep N°163 "
                "(frame.anchor), which is day 5 of the cohort week Mon 2026-10-19 - Sun "
                "2026-10-25. (2) Publication-based reading, 'reported by current_week_ending': "
                "INSP publishes the SitRep for data day D on D+1 - the lag is 1 day on 32 of the "
                "33 SitReps for data days from 2026-09-20 to 2026-10-24, the single exception "
                "being data day Sunday 2026-10-11 published on Tuesday 2026-10-13 "
                "(frame.insp_publication_lag) - and the SitRep for data day 2026-10-24 was "
                "published on Sunday 2026-10-25 (frame.insp_publication_lag."
                "anchor_data_day_published), while the SitRep for data day 2026-10-25 appears on "
                "26 October, AFTER current_week_ending. So the last SitRep published on or before "
                "the Sunday also carries data day 2026-10-24: cut_0 = 5 on both readings. The "
                "cohort REPORT week is therefore six of seven days observed (right_truncation), "
                "and the spec-literal 'state of the data at the end of Sunday 2026-10-25' reading "
                "(cut_0 = 6) is published as the `cut0_6` sensitivity scenario. This also makes "
                "this week's headline DIRECTLY comparable with the 2026-10-20 vintage's `cut0_5` "
                "counterfactual (cases 0.892, deaths 0.567) and with the 2026-10-13 published "
                "headline (0.894 / 0.572)."),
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
