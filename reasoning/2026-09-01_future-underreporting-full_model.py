#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT reporting week of the
2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda).

forecast_date        : 2026-09-01
current_week_ending  : 2026-08-30  (ISO week 35, Mon 2026-08-24 -> Sun 2026-08-30)
anchor_date          : DRC 2026-08-30 (last reporting day present in the repo =
                       INSP SitRep N deg 108, reporting day 2026-08-30, published
                       2026-08-31: 6 100 confirmed cases / 2 950 confirmed
                       deaths);
                       Uganda 2026-07-28 (dashboard as-of date, frozen)

WHAT CHANGED STRUCTURALLY THIS VINTAGE
--------------------------------------
For the first time in this series of runs the current reporting week is
COMPLETE: all seven of its report-days (INSP SitReps N deg 102-108, reporting
days 24-30 August) are in the repo, so cut_0 = 6 rather than the cut_0 = 5 of the
four previous vintages.  Horizon 0 is therefore NOT directly comparable with the
previous vintages' horizon 0; the +4 residual is (it is invariant to the
convention).  The previous run's own sensitivity table gives the cut_0 = 6
counterfactual for week 34: 0.943 (cases) / 0.818 (deaths).

WHAT THIS ESTIMATES
-------------------
For the cohort of TRUE occurrences (symptom onset for cases; date of death for
deaths) falling in the week ending 2026-08-30:

  unreported_this_week      (horizon 0)       = 1 - (share reported by the anchor)
  late_report_fraction      (horizons +1..+4) = INCREMENTAL share arriving as late
                                                reports in each following week
  still_unreported_fraction (horizons +1..+4) = CUMULATIVE share still unreported

All quantities are fractions of the week's TRUE occurrences, in [0, 1].
The +4 value of still_unreported_fraction is the residual expected to remain
missing after four weeks of backfill - the bridge to the separately estimated
PERMANENT undercount, not a restatement of it.

MODEL
-----
Standard nowcasting decomposition (occurrence-time intensity x reporting-delay
PMF; NobBS, McGough et al. PLOS Comput Biol 2020, re-verified 2026-09-01),
applied analytically to a single occurrence week rather than fitted to a
triangle: the in-repo DRC data are national cumulative daily totals with no line
list, and INSP publishes a REPORT-DATE cumulative that only moves forward, so no
reporting triangle is observable (baselinenowcast / chain-ladder methods need
exactly that triangle) and the delay PMF must be specified from documented
in-repo evidence plus cited literature.  Parameter uncertainty is propagated by
Monte Carlo.

For horizon k with cut-off cut_k days after Monday 2026-08-24
(cut_0 = last observed report-day index = 6, Sunday 2026-08-30;
 cut_k = 6 + 7k for k = 1..4):

    p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

    unreported_this_week    = 1 - p_0
    late_report_+k          = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

alpha  : fraction of true occurrences EVER reported - imported from the
         separately estimated permanent undercount
         (forecasts/underreporting/2026-09-01_full.csv): the SAME-DAY,
         same-pipeline estimate, whose anchors (DRC 2026-08-30,
         Uganda 2026-07-28) match this run's exactly.
q      : share of ever-reported occurrences that arrive ONLY through database
         harmonisation / batch reporting.
F_routine : routine occurrence -> national-report delay CDF.
H_k    : cumulative harmonisation delivery by horizon k (Dirichlet on weekly
         shares).

Run:  python3 2026-09-01_future-underreporting-full_model.py
Writes forecasts/future_underreporting/2026-09-01_full.csv
"""

import csv
import os
from datetime import date, timedelta

import numpy as np
from scipy.stats import beta as betadist
from scipy.stats import norm

SEED = 20260901
N = 400_000
rng = np.random.default_rng(SEED)

FORECAST_DATE = "2026-09-01"
CURRENT_WEEK_ENDING = date(2026, 8, 30)         # ISO week 35, Sunday
WEEK_START = date(2026, 8, 24)                  # Monday, occurrence-day index 0
HORIZON_WEEK_ENDING = {
    0: CURRENT_WEEK_ENDING,
    1: CURRENT_WEEK_ENDING + timedelta(days=7),   # 2026-09-06
    2: CURRENT_WEEK_ENDING + timedelta(days=14),  # 2026-09-13
    3: CURRENT_WEEK_ENDING + timedelta(days=21),  # 2026-09-20
    4: CURRENT_WEEK_ENDING + timedelta(days=28),  # 2026-09-27
}

CLIP_LO, CLIP_HI = 0.005, 0.995

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_CSV = os.path.join(REPO, "forecasts", "future_underreporting",
                       f"{FORECAST_DATE}_full.csv")

# Reported flow of the current week (ISO week 35, Mon 08-24 .. Sun 08-30), all
# seven report-days observed.  data/processed/DRC_numerical_data_daily.csv is
# defective for four of the week's rows (08-27 carries the death value 2 824 in
# the CASE column with no case value; 08-29 carries deaths 2 911 in the case
# column; 08-30 carries the cumulative CASE value 6 100 in the RECOVERED column
# and the day's 39 new deaths in the case column; the metadata's
# insp_gap_fallbacks block shows the parser assigning the grid values it found in
# fixed column order), so the authoritative SitRep values are taken from
# data/spread-summaries/spread_summary.json (INSP SitReps N deg 101-108) - the
# source document rather than an aggregator:
#   08-23 5584/2680 | 08-24 5656/2715 | 08-25 5713/2744 | 08-26 5794/2786
#   08-27 5863/2824 | 08-28 5945/2862 | 08-29 6041/2911 | 08-30 6100/2950
# Both metrics reconcile exactly against the announced daily totals:
#   cases  72+57+81+69+82+96+59 = 516 = 6100 - 5584
#   deaths 35+29+42+38+38+49+39 = 270 = 2950 - 2680
WK35_CASES_7D, WK35_DEATHS_7D = 516, 270


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def lognorm_cdf(x, median, sigma):
    """CDF of a lognormal with the given median and log-sd, elementwise."""
    x = np.maximum(x, 1e-9)
    return norm.cdf(np.log(x / median) / sigma)


def beta_from_mean_conc(mean, conc, size):
    """Beta draws with the given mean and concentration (a + b = conc)."""
    return rng.beta(mean * conc, (1.0 - mean) * conc, size=size)


def lognormal_from_quantiles(med, q05, q95, size, clip):
    """
    Lognormal draws whose median is `med` and whose 5%/95% points approximate
    q05/q95 (log-sd taken as the average of the two implied half-widths).
    """
    s = 0.5 * (np.log(med / q05) + np.log(q95 / med)) / 1.6448536269514722
    out = med * np.exp(s * rng.standard_normal(size))
    return np.clip(out, clip[0], clip[1])


def dirichlet_shares(mean_shares, conc, size):
    """Dirichlet draws on weekly harmonisation-delivery shares."""
    alpha = np.asarray(mean_shares, dtype=float) * conc
    return rng.dirichlet(alpha, size=size)


def beta_from_quantiles(median, q05, q95, size, widen=1.0, clip=(0.0, 1.0)):
    """
    Beta draws whose MEDIAN is `median` and whose 5%/95% points reproduce
    q05/q95. The concentration is solved from the target sd (then divided by
    `widen`, >1 widening the spread) and the Beta mean is then solved so that
    the distribution's median lands on the imported median.
    """
    target_sd = (q95 - q05) / (2.0 * 1.6448536269514722)
    conc = max(median * (1.0 - median) / target_sd ** 2 - 1.0, 2.0) / widen
    lo, hi = 1e-3, 1.0 - 1e-3
    for _ in range(60):                       # bisect on the Beta mean
        mid = 0.5 * (lo + hi)
        if betadist.ppf(0.5, mid * conc, (1.0 - mid) * conc) < median:
            lo = mid
        else:
            hi = mid
    mean = 0.5 * (lo + hi)
    return np.clip(rng.beta(mean * conc, (1.0 - mean) * conc, size=size),
                   clip[0], clip[1])


# ----------------------------------------------------------------------------
# occurrence-day weights over Mon 2026-08-24 .. Sun 2026-08-30
# ----------------------------------------------------------------------------
DAYS = np.arange(7)  # u = 0 (Mon) .. 6 (Sun)


def day_weights(r):
    """Weights proportional to exp(r * u); shape (N, 7), rows normalised."""
    w = np.exp(np.outer(r, DAYS))
    return w / w.sum(axis=1, keepdims=True)


# ----------------------------------------------------------------------------
# alpha (ultimate ascertainment), imported - NOT estimated here
# ----------------------------------------------------------------------------
# forecasts/underreporting/2026-09-01_full.csv (forecast_date 2026-09-01;
# anchors DRC 2026-08-30, Uganda 2026-07-28 - IDENTICAL to this run's):
#   DRC    cases  reporting_rate 0.420 (90% 0.317-0.549)  [factor 2.38]
#   DRC    deaths reporting_rate 0.645 (90% 0.535-0.757)  [factor 1.55]
#   Uganda cases  reporting_rate 0.872 (90% 0.717-0.956)  [factor 1.15]
#   Uganda deaths reporting_rate 0.664 (90% 0.483-0.802)  [factor 1.51]
# Because the import is same-day and same-anchor, WIDEN stays at the 1.06 of the
# previous runs: the small allowance for a CUMULATIVE-outbreak ascertainment
# being applied here to a single recent week's cohort, whose ascertainment could
# differ in either direction.  The medians are NOT this note's estimate.
# Vintage history of the imported figures: DRC cases 0.400 -> 0.434 -> 0.440 ->
# 0.439 -> 0.420 -> 0.420 (flat this week); DRC deaths 0.550 -> 0.621 -> 0.625 ->
# 0.640 -> 0.639 -> 0.645 (+0.006).  External cross-checks are unchanged since
# 21 August (Africa CDC's Yap Boum: only 30-40% of cases detected, AP / The
# Canadian Press 21 Aug; WHO's "two to four times official figures").
WIDEN = 1.06


def alpha_drc_cases():
    return beta_from_quantiles(0.420, 0.317, 0.549, N, widen=WIDEN,
                               clip=(0.12, 0.92))


def alpha_drc_deaths():
    return beta_from_quantiles(0.645, 0.535, 0.757, N, widen=WIDEN,
                               clip=(0.25, 0.96))


def alpha_uga_cases():
    return beta_from_quantiles(0.872, 0.717, 0.956, N, widen=WIDEN,
                               clip=(0.25, 0.98))


def alpha_uga_deaths():
    return beta_from_quantiles(0.664, 0.483, 0.802, N, widen=WIDEN,
                               clip=(0.20, 0.96))


def routine_cdf_single(cut, wts, med, sig):
    """E_u[ F(cut - u + 0.5) ] for a single lognormal routine channel."""
    avail = cut[:, None] - DAYS[None, :] + 0.5
    F = lognorm_cdf(avail, med[:, None], sig[:, None])
    return (F * wts).sum(axis=1)


def routine_cdf_mixture(cut, wts, w_fast, med_f, sig_f, med_s, sig_s):
    """E_u[ F(cut - u + 0.5) ] for a 2-component (fast/slow) mixture."""
    avail = cut[:, None] - DAYS[None, :] + 0.5
    Ff = lognorm_cdf(avail, med_f[:, None], sig_f[:, None])
    Fs = lognorm_cdf(avail, med_s[:, None], sig_s[:, None])
    F = w_fast[:, None] * Ff + (1.0 - w_fast[:, None]) * Fs
    return (F * wts).sum(axis=1)


def build_p(country, metric, cut0_override=None):
    """Return the (N, 5) matrix of p_k, k = 0..4, plus a diagnostics dict."""
    if country == "DRC":
        # THE WEEK IS COMPLETE.  INSP SitReps N deg 102 (24 Aug) ... N deg 108
        # (30 Aug) are all present in data/spread-summaries/spread_summary.json,
        # and pharma_summary.json states the publication convention explicitly
        # ("INSP reported for 30 August 2026 (reported 31 August 2026)").  So all
        # seven report-days of ISO week 35 are in hand: cut_0 = 6, against
        # cut_0 = 5 in each of the four previous vintages.
        cut0 = np.full(N, 6.0)
        # Growth of true occurrences within the cohort week.  The reported flow
        # has now fallen for two consecutive FULL weeks - 640 (wk33) -> 563
        # (wk34, x0.880) -> 516 (wk35, x0.917) for cases and 367 -> 302 (x0.823)
        # -> 270 (x0.894) for deaths - and last week's truncation arithmetic was
        # validated ex post (it projected wk34 at ~560 cases / 308 deaths; the
        # week closed at 563 / 302).  The centre is nevertheless kept ABOVE the
        # observed decline, at -0.007/day = x0.953/week (90% approx x0.83-x1.09),
        # because (i) WHO's last published assessment (external situation report
        # 14, data as of 16 Aug - report 15 is absent from this snapshot) states
        # transmission "has not yet entered a clear declining phase" with North
        # Kivu +72.4%, Haut-Uele +156.4% and Tshopo +80% on 21 days against Ituri
        # -4.8%; (ii) three more health zones became affected inside week 35
        # (Ganga, Bas-Uele, 24 Aug; Biena and Manguredjipa, North Kivu, 26 Aug),
        # taking the national count 57 -> 60; and (iii) the deceased-at-
        # confirmation share ROSE, which mechanically lengthens delays and so
        # depresses the apparent current-week flow.
        r = rng.normal(-0.007, 0.015, N)
    else:
        # Uganda: in-repo evidence is frozen at 2026-07-28 (dashboard as-of date,
        # the day the Ministry of Health declared the outbreak over) - 27 days
        # BEFORE week 35 began, and nothing has been published since
        # ("Updated 35 days ago", a five-week lapse against four last week).
        # Unlike the previous vintage, NO retroactive edit is observed this run:
        # latest_total_persons_tested is 3 525 in both vintages (it had moved
        # 2 482 -> 3 525 a week ago), so the only direct evidence that the frozen
        # dashboard still backfills is now one vintage old.  WHO declared Uganda
        # Ebola-free on 27 August 2026 (Euronews and AFP/Medical Xpress, both
        # 27 Aug; data/web_research/other_findings_summary.json record 10), i.e.
        # INSIDE the cohort week - which raises post-declaration surveillance
        # attention but does not restart the dashboard.  The U{1,...,5} window of
        # the previous runs is retained with the probability of cut_0 = 0
        # (nothing at all appearing inside the cohort week) raised 0.10 -> 0.15
        # for the five-week publication lapse.
        cut0 = np.where(rng.random(N) < 0.15, 0.0,
                        rng.integers(1, 6, N).astype(float))
        r = np.zeros(N)

    if cut0_override is not None:
        cut0 = np.full(N, float(cut0_override))

    wts = day_weights(r)
    cuts = [cut0] + [np.full(N, 6.0 + 7.0 * k) for k in range(1, 5)]

    if country == "DRC" and metric == "cases":
        alpha = alpha_drc_cases()
        # q recalibrated on the same two authoritative measurements of the batch
        # channel (the ONLY ones in the record), divided by the CURRENT weekly
        # reporting volumes - weeks 32-35 = 2 298 cases, weeks 31-35 = 2 838:
        #   WHO wk30 batch cases 272 -> q = 0.118 (4wk) / 0.096 (5wk)
        #   INSP 22-Jul dump    369 -> q = 0.161 (4wk) / 0.130 (5wk)
        # Centre 0.128, essentially unchanged from last week's 0.130 (the
        # denominators grew as the pending pool deepened), but the concentration
        # is LOOSENED 45 -> 40: a FIFTH consecutive clean week is now on record,
        # and it is genuinely ambiguous whether that means a very large pending
        # backlog or that INSP's continuous DHIS2 cleaning has replaced the
        # episodic dump altogether.
        q = np.clip(beta_from_mean_conc(0.128, 40.0, N), 0.02, 0.45)
        # Routine onset -> national-report delay.  Median 9.4 d, log-sd
        # 0.70-1.15.  Nudged UP 0.3 d from last week's 9.1 d - the first upward
        # move of the series - because the composition of confirmations shifted
        # toward the slowest ascertainment channel:
        #   deceased-at-confirmation share of Ituri + North Kivu confirmations
        #   wk34 (17-22 Aug): (102 + 46) / (350 + 107) = 148/457 = 32.4%
        #   wk35 (26-30 Aug): ( 92 + 47) / (266 +  83) = 139/349 = 39.8%
        # (Ituri alone 29.1% -> 34.6%; North Kivu 43.0% -> 56.6%).  Cases first
        # ascertained at death carry by construction the longest onset->report
        # delays.  Reinforcing that: North Kivu treatment-centre occupancy went
        # from 103.9% (26 Aug) to 128.2% (30 Aug) over-saturation; North Kivu
        # decontamination of confirmed cases' places of stay collapsed (2 of 22
        # identified households on 27 Aug, 4 of 14 on 30 Aug, with "decontamination
        # teams lacking in the newly affected health zones" on 26 Aug); Haut-Uele
        # positivity ran 32.0% on only 103 samples across 26-30 Aug; five to six
        # Haut-Uele points of control stayed closed by an unpaid-provider strike
        # all week; only 1 of Ituri's 11 strategic crossings functioned without
        # interruption on every day of the week; and three more health zones
        # became affected.  The move is held to 0.3 d because the back end
        # genuinely improved: national alert volume rose (1 628-2 371/day, mean
        # ~1 959, against 1 164-1 904, mean ~1 621, in week 34), Ituri
        # decontamination coverage of identified households rose from
        # 356/503 = 70.8% (wk34) to 762/926 = 82.3% (wk35), Ituri
        # positivity edged down 19.8% -> 18.3% and North Kivu's 13.5% -> 9.1% on
        # a higher sample volume (mean 132 -> 182 samples/day), and Tshopo's
        # IMBOLO laboratory was installed with Bas-Uele now testing at Buta.
        # The EWARS evaluation (Ilunga Kalenga et al., Emerg Infect Dis 2021)
        # is why the back-end gains are discounted: investigation began within
        # 2 h for 96.6% of 194 000 alerts and the median alert-to-team-arrival
        # was 11 minutes, while "approximately 92% of our alerts did not meet the
        # suspected case definition because of a time lag of days between symptom
        # onset ... and the symptoms that were actually present" - the binding
        # delay is the onset->alert front end, not the laboratory back end.
        # Marginal anchors: Chowell et al. Epidemics 2019 mature-response Weibull
        # mean 11.7 d (95% CI 11.6-11.7), sd 7.0 d (6.9-7.1); Tariq et al.
        # Epidemics 2019 last four epidemic weeks 1.7 wk (1.6-1.9) after an 81.1%
        # decline; Mizumoto et al. Eurosurveillance 2019 25.7 d (17.4-36.04)
        # falling to 11.02 d (10.28-11.8); floored by Vossler et al. Sci Rep 2022
        # onset->removal 6.0 d (wave 1) -> 4.6 d (wave 3).
        med = lognormal_from_quantiles(9.4, 6.5, 13.6, N, clip=(5.0, 20.0))
        sig = rng.uniform(0.70, 1.15, N)
        routine = [routine_cdf_single(c, wts, med, sig) for c in cuts]
        # Harmonisation delivery.  Week 35 is the FIFTH consecutive clean week:
        # the announced daily new confirmations sum to 516, exactly the
        # cumulative advance 5 584 -> 6 100, with NO retrospective addition
        # anywhere in the week (week 34 still had two: Tshopo 19 Aug and
        # Haut-Uele 22 Aug).  The observed consolidation cadence (28 May,
        # 16 June, 22 July - roughly 4-5 weeks) is now 39 days overdue at the
        # anchor and 41 days at the forecast date; last week's note put the next
        # reconciliation in 26 Aug - 5 Sep and 26-30 Aug passed without it, so
        # the window is now ~31 Aug - 10 Sep, straddling +1 (week ending 09-06)
        # and +2 (09-13) of THIS cohort.  Mass is kept peaked at +2 rather than
        # +1 because a consolidation only a week after the occurrence week can
        # capture only the part of the cohort already sitting in the provincial
        # databases.
        H = dirichlet_shares([0.19, 0.26, 0.20, 0.13, 0.22], 13.0, N)
        diag = dict(alpha=alpha, q=q, med=med, sig=sig)

    elif country == "DRC" and metric == "deaths":
        alpha = alpha_drc_deaths()
        #   weeks 32-35 = 1 243 deaths, weeks 31-35 = 1 513
        #   WHO wk30 batch deaths 174 -> q = 0.140 (4wk) / 0.115 (5wk)
        #   INSP 22-Jul dump      236 -> q = 0.190 (4wk) / 0.156 (5wk)
        q = np.clip(beta_from_mean_conc(0.152, 38.0, N), 0.03, 0.50)
        # FAST channel: death of an already-confirmed patient inside a treatment
        # or transit centre, published the same day in the patient-movement
        # table.  INSP's daily community-vs-treatment-centre split of week 35's
        # announced confirmed deaths (24-30 Aug): 17/35, 18/29, 7/42, 15/38,
        # 14/38, 8/49, 20/39 - pooled 99/270 = 36.7%, DOWN from week 34's
        # 131/302 = 43.4% on the matched full-week basis.  w_fast is moved
        # 0.35 -> 0.30, keeping the same ~0.07 gap below the observed share that
        # the previous vintages used (most treatment-centre deaths are of newly
        # confirmed cases, so they inherit the whole case-confirmation delay),
        # and because the Ituri treatment-centre deaths still awaiting allocation
        # by health zone grew again - 233 (22 Aug) -> 280 (25 Aug) -> 314
        # (29 Aug) -> 329 (30 Aug), i.e. +96 across 23-30 Aug against ~121
        # treatment-centre deaths announced over the same days.
        w_fast = np.clip(beta_from_mean_conc(0.30, 22.0, N), 0.05, 0.75)
        med_f = lognormal_from_quantiles(1.8, 1.2, 2.7, N, clip=(0.8, 4.5))
        sig_f = rng.uniform(0.45, 0.80, N)
        # SLOW channel: community death -> alert -> post-mortem swab ->
        # laboratory -> attribution.  Ituri's post-mortem swab coverage improved:
        # 71 of 86 death alerts (82.6%) on 25 Aug, 65 of 87 (74.7%) on 26 Aug,
        # 66 of 98 (67.3%) on 27 Aug and 48 of 83 (57.8%) on 30 Aug - pooled
        # 250/354 = 70.6% against week 34's 281/445 = 63.1%.  Median nudged
        # 9.8 -> 9.6 d on that.  The tail is kept heavy: two bodies intercepted
        # at Zunguluka could not be swabbed for security reasons (23 Aug), one at
        # Mangina (24 Aug), only one of three intercepted bodies was swabbed
        # (25 Aug), the body intercepted at Magambe was released by security
        # before swabbing (0% on 26 Aug), nine bodies could not be swabbed
        # through community resistance on 30 Aug, and the Bundji cemetery road in
        # Beni remained impassable all week.
        med_s = lognormal_from_quantiles(9.6, 6.8, 13.9, N, clip=(5.0, 22.0))
        sig_s = rng.uniform(0.75, 1.20, N)
        routine = [routine_cdf_mixture(c, wts, w_fast, med_f, sig_f, med_s, sig_s)
                   for c in cuts]
        # Slightly more front-loaded than cases: provincial death reclassification
        # is continuous work-in-progress.  As in week 34, the announced daily
        # deaths reconcile EXACTLY with the cumulative advance (270 = 2 950 -
        # 2 680), so there is no visible in-week national drip; the pending
        # attribution work is instead accumulating in the unallocated Ituri
        # treatment-centre pool (233 -> 329 across the week).
        H = dirichlet_shares([0.20, 0.26, 0.19, 0.13, 0.22], 13.0, N)
        diag = dict(alpha=alpha, q=q, w_fast=w_fast, med_f=med_f, med_s=med_s)

    elif country == "Uganda" and metric == "cases":
        alpha = alpha_uga_cases()
        # Small but non-zero consolidation channel: WHO carries 21 cases
        # (20 confirmed + 1 probable) and 3 deaths against the national
        # dashboard's 20 and 2; The Independent (Uganda) reports 20 confirmed
        # cases split 15 imported / 5 local where the dashboard's snapshot
        # carries 15 imported / 5 local but 2 deaths against WHO's 3; the frozen
        # 2026-07-28 dashboard row was directly observed to backfill denominators
        # in the previous vintage (2 482 -> 3 525 persons tested).  No new
        # retroactive edit is observed this run, so the concentration is loosened
        # 40 -> 36 rather than the mean being moved.
        q = np.clip(beta_from_mean_conc(0.08, 36.0, N), 0.01, 0.30)
        # Uganda's own last case: onset 15 June, entered Uganda 19 June,
        # isolated 20 June, confirmed 21 June = 6-day onset -> confirmation.
        # Two border mobile laboratories (Bwera, Arua) with <24 h turnaround plus
        # CPHL Wandegeya and UVRI Entebbe, but with zero contacts under follow-up
        # detection is purely passive / point-of-entry.  Unchanged - the Ugandan
        # evidence base is unchanged.
        med = lognormal_from_quantiles(6.0, 3.6, 10.0, N, clip=(2.0, 16.0))
        sig = rng.uniform(0.55, 1.00, N)
        routine = [routine_cdf_single(c, wts, med, sig) for c in cuts]
        H = dirichlet_shares([0.45, 0.30, 0.13, 0.07, 0.05], 13.0, N)
        diag = dict(alpha=alpha, q=q, med=med, sig=sig)

    else:  # Uganda deaths
        alpha = alpha_uga_deaths()
        q = np.clip(beta_from_mean_conc(0.10, 32.0, N), 0.01, 0.35)
        med = lognormal_from_quantiles(7.5, 4.5, 12.5, N, clip=(2.5, 20.0))
        sig = rng.uniform(0.60, 1.05, N)
        routine = [routine_cdf_single(c, wts, med, sig) for c in cuts]
        H = dirichlet_shares([0.45, 0.30, 0.13, 0.07, 0.05], 13.0, N)
        diag = dict(alpha=alpha, q=q, med=med, sig=sig)

    Hcum = np.concatenate([np.zeros((N, 1)), np.cumsum(H[:, :4], axis=1)], axis=1)
    p = np.empty((N, 5))
    for k in range(5):
        p[:, k] = alpha * ((1.0 - q) * routine[k] + q * Hcum[:, k])
    # monotone in k within every draw (guards against numerical noise)
    p = np.maximum.accumulate(p, axis=1)
    p = np.clip(p, 1e-6, 1.0 - 1e-6)
    diag["routine_cond"] = np.array([np.median(x) for x in routine])
    diag["H_mean"] = H.mean(axis=0)
    diag["p_med"] = np.median(p, axis=0)
    return p, diag


# ----------------------------------------------------------------------------
# quantiles + coherence enforcement
# ----------------------------------------------------------------------------
QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def qrow(x):
    lo90, lo50, med, hi50, hi90 = np.quantile(x, QS)
    v = np.clip([med, lo50, hi50, lo90, hi90], CLIP_LO, CLIP_HI)
    med, lo50, hi50, lo90, hi90 = v
    lo50 = min(lo50, med)
    hi50 = max(hi50, med)
    lo90 = min(lo90, lo50)
    hi90 = max(hi90, hi50)
    return [med, lo50, hi50, lo90, hi90]


ANCHORS = {"DRC": "2026-08-30", "Uganda": "2026-07-28"}
rows = []
summary = {}

for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        p, diag = build_p(country, metric)

        unrep = 1.0 - p[:, 0]                       # horizon 0
        still = 1.0 - p[:, 1:]                      # horizons +1..+4
        late = np.diff(p, axis=1)                   # horizons +1..+4

        u = qrow(unrep)
        st = [qrow(still[:, k]) for k in range(4)]

        # Medians of late_report are set to the differences of the
        # still_unreported medians so the coherence identities hold exactly -
        # and the differencing is done on the ROUNDED (3-dp) chain that is
        # actually written to the CSV, so the identities hold exactly as
        # published, not merely to within rounding.  Intervals are the empirical
        # quantiles of the increments, widened where needed to contain that
        # median.
        med_chain = [round(u[0], 3)] + [round(s[0], 3) for s in st]
        lt = []
        for k in range(4):
            emp = qrow(late[:, k])
            m = round(max(CLIP_LO, min(CLIP_HI,
                                       med_chain[k] - med_chain[k + 1])), 3)
            lo50 = min(emp[1], m)
            hi50 = max(emp[2], m)
            lo90 = min(emp[3], lo50)
            hi90 = max(emp[4], hi50)
            lt.append([m, lo50, hi50, lo90, hi90])

        def add(quantity, horizon, vals):
            rows.append([
                FORECAST_DATE, ANCHORS[country], CURRENT_WEEK_ENDING.isoformat(),
                country, metric, quantity,
                ("0" if horizon == 0 else f"+{horizon}"),
                HORIZON_WEEK_ENDING[horizon].isoformat(),
            ] + [f"{v:.3f}" for v in vals])

        add("unreported_this_week", 0, u)
        for k in range(4):
            add("late_report_fraction", k + 1, lt[k])
        for k in range(4):
            add("still_unreported_fraction", k + 1, st[k])

        summary[(country, metric)] = dict(
            unrep=u, late=[x[0] for x in lt], still=[s[0] for s in st],
            alpha_med=float(np.median(diag["alpha"])),
            q_med=float(np.median(diag["q"])),
            routine_cond=diag["routine_cond"], H_mean=diag["H_mean"],
        )

os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "current_week_ending", "country",
                "metric", "quantity", "horizon", "horizon_week_ending",
                "median", "lo50", "hi50", "lo90", "hi90"])
    w.writerows(rows)

# ----------------------------------------------------------------------------
# console diagnostics
# ----------------------------------------------------------------------------
print(f"wrote {OUT_CSV}  ({len(rows)} data rows)")
pmfs = {}
for (country, metric), s in summary.items():
    a, q = s["alpha_med"], s["q_med"]
    rc = s["routine_cond"]
    print("=" * 78)
    print(f"{country} / {metric}:  alpha={a:.3f}  q={q:.3f}")
    print(f"  unreported_this_week  {s['unrep'][0]:.3f} "
          f"(50% {s['unrep'][1]:.3f}-{s['unrep'][2]:.3f}; "
          f"90% {s['unrep'][3]:.3f}-{s['unrep'][4]:.3f})")
    print("  late      +1..+4 : " + " ".join(f"{v:.3f}" for v in s["late"]))
    print("  still     +1..+4 : " + " ".join(f"{v:.3f}" for v in s["still"]))
    print(f"  sum(late)={sum(s['late']):.3f}  "
          f"sum(late)+still+4={sum(s['late']) + s['still'][3]:.3f}  "
          f"(vs unreported {s['unrep'][0]:.3f})")
    print("  median routine CDF at cuts 0..+4 : "
          + " ".join(f"{v:.3f}" for v in rc))
    print("  mean harmonisation weekly shares (+1,+2,+3,+4,>+4) : "
          + " ".join(f"{v:.3f}" for v in s["H_mean"]))
    cond = np.array([1.0 - s["unrep"][0]] + [s["late"][k] for k in range(4)]) / a
    pmfs[(country, metric)] = cond
    print("  implied conditional PMF (lag 0,+1,+2,+3,+4 | ever reported) : "
          + " ".join(f"{v:.3f}" for v in cond)
          + f"  ; >+4 tail {1.0 - cond.sum():.3f}")

# ----------------------------------------------------------------------------
# sensitivity: horizon 0 under the neighbouring anchor conventions
#   cut_0 = 5 : the convention of the four previous vintages (6 of 7 days)
#   cut_0 = 7 : one notional report-day beyond the week's end
# ----------------------------------------------------------------------------
print("=" * 78)
for c0 in (5.0, 7.0):
    print(f"SENSITIVITY - horizon 0 with cut_0 = {c0:.0f}:")
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            p6, _ = build_p(country, metric, cut0_override=c0)
            print(f"  {country:7s} {metric:6s} unreported_this_week = "
                  f"{np.median(1.0 - p6[:, 0]):.3f}   "
                  f"still_+4 = {np.median(1.0 - p6[:, 4]):.3f}")

# ----------------------------------------------------------------------------
# implied late COUNTS for the DRC week-35 cohort (context only)
# ----------------------------------------------------------------------------
print("=" * 78)
G = float(np.exp(-0.007 * 7))   # weekly growth of true occurrences
print(f"steady-state weekly growth used for the count context: G = {G:.3f}")
for metric, obs7 in (("cases", WK35_CASES_7D), ("deaths", WK35_DEATHS_7D)):
    cond = pmfs[("DRC", metric)]
    tail = 1.0 - cond.sum()
    lags = np.arange(6)
    cvec = np.concatenate([cond, [tail]])
    denom = float((cvec / G ** lags).sum())
    share_cohort = float(cond[0] / denom)
    on_time = obs7 * share_cohort
    s = summary[("DRC", metric)]
    n_true = on_time / max(1e-9, 1.0 - s["unrep"][0])
    print(f"DRC {metric}: reported in wk35 {obs7} in 7 days; cohort share of the "
          f"week's reports {share_cohort:.3f} -> ~{on_time:.0f} on-time; implied "
          f"TRUE cohort ~{n_true:.0f}")
    late_counts = [n_true * v for v in s["late"]]
    print("   implied late counts +1..+4 : "
          + " ".join(f"{v:.0f}" for v in late_counts)
          + f"  (sum {sum(late_counts):.0f}); still missing at +4 "
          f"~{n_true * s['still'][3]:.0f}")
    print(f"   plain-multiplier cross-check (no growth correction): "
          f"{obs7 / s['alpha_med']:.0f}")
