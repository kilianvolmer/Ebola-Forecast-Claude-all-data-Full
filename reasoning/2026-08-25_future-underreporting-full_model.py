#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT reporting week of the
2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda).

forecast_date        : 2026-08-25
current_week_ending  : 2026-08-23  (ISO week 34, Mon 2026-08-17 -> Sun 2026-08-23)
anchor_date          : DRC 2026-08-22 (last reporting day present in the repo =
                       INSP SitRep N deg 0100, reporting day 2026-08-22,
                       published 2026-08-23: 5 514 confirmed cases /
                       2 642 confirmed deaths / 1 200 recoveries);
                       Uganda 2026-07-28 (dashboard as-of date, frozen)

WHAT THIS ESTIMATES
-------------------
For the cohort of TRUE occurrences (symptom onset for cases; date of death for
deaths) falling in the week ending 2026-08-23:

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
PMF; NobBS, McGough et al. PLOS Comput Biol 2020), applied analytically to a
single occurrence week rather than fitted to a triangle: the in-repo DRC data are
national cumulative daily totals with no line list, and INSP publishes a
REPORT-DATE cumulative that only moves forward, so no reporting triangle is
observable (baselinenowcast / chain-ladder methods need exactly that triangle)
and the delay PMF must be specified from documented in-repo evidence plus cited
literature.  Parameter uncertainty is propagated by Monte Carlo.

For horizon k with cut-off cut_k days after Monday 2026-08-17
(cut_0 = last observed report-day index = 5, Saturday 2026-08-22;
 cut_k = 6 + 7k for k = 1..4):

    p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

    unreported_this_week    = 1 - p_0
    late_report_+k          = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

alpha  : fraction of true occurrences EVER reported - imported from the
         separately estimated permanent undercount
         (forecasts/underreporting/2026-08-25_full.csv), so that the +4 residual
         is a genuine bridge and not a second independent claim.  Same-day and
         same-anchor this run (DRC 2026-08-22, Uganda 2026-07-28).
q      : share of ever-reported occurrences that arrive ONLY through database
         harmonisation / batch reporting (recalibrated on WHO's week-30
         measurement and the INSP 22-July dump, divided by the CURRENT weekly
         reporting volumes).
F_routine : routine occurrence -> national-report delay CDF.
         cases  - single lognormal (DRC EVD onset->report anchors, all re-verified
                  on 2026-08-25: Chowell et al. Epidemics 2019 Weibull mean 11.7 d
                  (95% CI 11.6-11.7), sd 7.0 d (6.9-7.1) in a mature North Kivu
                  response; Tariq et al. Epidemics 2019 last 4 epidemic weeks
                  1.7 weeks (1.6-1.9) after an 81.1% decline; Mizumoto et al.
                  Eurosurveillance 2019 25.7 d (17.4-36.0) falling to 11.0 d
                  (10.3-11.8) during an active wave; Vossler et al. Sci Rep 2022
                  onset->removal 6.0 d falling to 4.6 d across the three waves of
                  the 2018-20 DRC outbreak, which floors the front end)
         deaths - explicit 2-component mixture: FAST (death of an already
                  confirmed patient in a treatment/transit centre, appearing in
                  the same day's patient-movement table) and SLOW (community
                  death -> alert -> post-mortem swab -> laboratory ->
                  attribution).
H_k    : cumulative harmonisation delivery by horizon k (Dirichlet on weekly
         shares).

Run:  python3 2026-08-25_future-underreporting-full_model.py
Writes forecasts/future_underreporting/2026-08-25_full.csv
"""

import csv
import os
from datetime import date, timedelta

import numpy as np
from scipy.stats import beta as betadist
from scipy.stats import norm

SEED = 20260825
N = 400_000
rng = np.random.default_rng(SEED)

FORECAST_DATE = "2026-08-25"
CURRENT_WEEK_ENDING = date(2026, 8, 23)         # ISO week 34, Sunday
WEEK_START = date(2026, 8, 17)                  # Monday, occurrence-day index 0
HORIZON_WEEK_ENDING = {
    0: CURRENT_WEEK_ENDING,
    1: CURRENT_WEEK_ENDING + timedelta(days=7),   # 2026-08-30
    2: CURRENT_WEEK_ENDING + timedelta(days=14),  # 2026-09-06
    3: CURRENT_WEEK_ENDING + timedelta(days=21),  # 2026-09-13
    4: CURRENT_WEEK_ENDING + timedelta(days=28),  # 2026-09-20
}

CLIP_LO, CLIP_HI = 0.005, 0.995

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_CSV = os.path.join(REPO, "forecasts", "future_underreporting",
                       f"{FORECAST_DATE}_full.csv")

# Reported flow of the current week (ISO week 34).  The CSV
# data/processed/DRC_numerical_data_daily.csv is defective for three of the
# week's rows (2026-08-18 carries the confirmed-death value 2 476 in the
# recovered-cases column; 2026-08-21 has cases and deaths transposed, 2 606 under
# cases and 5 458 under recovered; 2026-08-22 carries deaths 2 642 under cases and
# recoveries 1 200 under recovered, with the cumulative CASE value absent), so the
# authoritative SitRep values are taken from data/spread-summaries/spread_summary.json
# (INSP SitReps N deg 094-0100) - the source document rather than an aggregator:
#   08-16 5021/2378 | 08-17 5105/2420 | 08-18 5208/2476 | 08-19 5290/2516
#   08-20 5375/2557 | 08-21 5458/2606 | 08-22 5514/2642
WK34_CASES_6D, WK34_DEATHS_6D = 493, 264        # 6 report-days observed (Mon-Sat)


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
    the distribution's median lands on the imported median - a Beta is skewed,
    so mean != median and the imported figure is a median.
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
# occurrence-day weights over Mon 2026-08-17 .. Sun 2026-08-23
# ----------------------------------------------------------------------------
DAYS = np.arange(7)  # u = 0 (Mon) .. 6 (Sun)


def day_weights(r):
    """
    Weights proportional to exp(r * u), r = daily exponential growth of true
    occurrences. Shape (N, 7), rows normalised.
    """
    w = np.exp(np.outer(r, DAYS))
    return w / w.sum(axis=1, keepdims=True)


# ----------------------------------------------------------------------------
# per-country / per-metric parameter blocks
# ----------------------------------------------------------------------------
# alpha (ultimate ascertainment) is imported from the separately estimated
# permanent undercount, forecasts/underreporting/2026-08-25_full.csv - the
# SAME-DAY, same-pipeline estimate, whose anchors (DRC 2026-08-22,
# Uganda 2026-07-28) match this run's exactly:
#   DRC    cases  reporting_rate 0.420 (90% 0.315-0.553)  [factor 2.38]
#   DRC    deaths reporting_rate 0.639 (90% 0.529-0.752)  [factor 1.56]
#   Uganda cases  reporting_rate 0.868 (90% 0.709-0.955)  [factor 1.15]
#   Uganda deaths reporting_rate 0.661 (90% 0.476-0.801)  [factor 1.51]
# (vintage history: DRC cases 0.400 -> 0.434 -> 0.440 -> 0.439 -> 0.420, this
#  week's one material move; DRC deaths 0.550 -> 0.621 -> 0.625 -> 0.640 ->
#  0.639, flat.)  The DRC case value now sits just above Africa CDC's Yap Boum,
#  quoted by AP/The Canadian Press on 21 August 2026, saying only 30-40% of cases
#  have been detected.
# WIDEN is the same small allowance as the previous runs for the imported figure
# being a CUMULATIVE-outbreak ascertainment applied here to a single recent
# week's cohort, whose ascertainment could differ in either direction.
WIDEN = 1.06


def alpha_drc_cases():
    return beta_from_quantiles(0.420, 0.315, 0.553, N, widen=WIDEN,
                               clip=(0.12, 0.92))


def alpha_drc_deaths():
    return beta_from_quantiles(0.639, 0.529, 0.752, N, widen=WIDEN,
                               clip=(0.25, 0.96))


def alpha_uga_cases():
    return beta_from_quantiles(0.868, 0.709, 0.955, N, widen=WIDEN,
                               clip=(0.25, 0.98))


def alpha_uga_deaths():
    return beta_from_quantiles(0.661, 0.476, 0.801, N, widen=WIDEN,
                               clip=(0.20, 0.96))


def routine_cdf_single(cut, wts, med, sig):
    """
    E_u[ F(cut - u + 0.5) ] for a single lognormal routine channel.
    med, sig, and cut are (N,) arrays; wts is (N, 7).
    """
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
        # The last in-repo reporting day is INSP SitRep N deg 0100, reporting day
        # Saturday 2026-08-22 (occurrence-day index 5), published 2026-08-23 -
        # unambiguous: the metadata's insp_fallback entry, the post URL
        # (sitrep-n0100-mvebdb-22-08-2026) and spread_summary.json all date it to
        # the reporting day of 22 August, and the CSV rows 08-17 ... 08-22 match
        # the SitRep reporting days one-for-one.  So 6 of the week's 7 report-days
        # are in hand (only Sunday 23 August is missing) - the same cut_0 = 5 as
        # the 2026-08-18 vintage, so the two vintages are directly comparable.
        cut0 = np.full(N, 5.0)
        # Growth of true occurrences within the cohort week.  On matched Mon-Sat
        # windows the reported flow FELL for the first time in this outbreak:
        # 493 cases in wk34 against 564 in wk33 (x0.874) and 264 deaths against
        # 314 (x0.841); WHO external situation report 14 (data as of 16 Aug)
        # independently records Ituri's last-21-day cases -4.8% and deaths -12.6%
        # against the preceding 21 days.  But WHO also states that transmission
        # "has not entered a clear declining phase", and part of the fall is a
        # reporting artefact of Saturday 22 August (alerts 1 164 against
        # 1 588-1 904 earlier in the week; Ituri samples 173 against 265-389;
        # eight Ituri health zones failed to transmit contact-follow-up data).
        # The centre is therefore put well ABOVE the observed decline and kept
        # wide: -0.006/day = x0.96/week, 90% approx x0.82 - x1.12.
        r = rng.normal(-0.006, 0.016, N)
    else:
        # Uganda: in-repo evidence is frozen at 2026-07-28 (dashboard as-of date,
        # the day the Ministry of Health declared the outbreak over) - 20 days
        # BEFORE week 34 began, and nothing has been published since
        # ("Updated 28 days ago", a four-week lapse against three last week).
        # A re-introduction inside the post-declaration monitoring window would
        # enter the public record within a day or two of confirmation, and the
        # dashboard is demonstrably still being EDITED (the frozen 2026-07-28 row
        # now carries 3 525 persons tested against 2 482 in the previous vintage),
        # so the U{1,...,5} window of the previous runs is retained - but a 10%
        # probability of cut_0 = 0 (nothing at all appearing inside the cohort
        # week) is added for the four-week lapse of the publication cadence.
        cut0 = np.where(rng.random(N) < 0.10, 0.0,
                        rng.integers(1, 6, N).astype(float))
        r = np.zeros(N)

    if cut0_override is not None:
        cut0 = np.full(N, float(cut0_override))

    wts = day_weights(r)
    cuts = [cut0] + [np.full(N, 6.0 + 7.0 * k) for k in range(1, 5)]

    if country == "DRC" and metric == "cases":
        alpha = alpha_drc_cases()
        # q recalibrated on the same two authoritative measurements of the batch
        # channel, divided by the CURRENT weekly reporting volumes:
        # weeks 31-34 = 2 334 cases (wk34 at its 7-day equivalent),
        # weeks 30-34 = 3 173.
        #   WHO wk30 batch cases 272 -> q = 0.117 (4wk) / 0.086 (5wk)
        #   INSP 22-Jul dump    369 -> q = 0.158 (4wk) / 0.116 (5wk)
        # Nudged UP from 0.125 to 0.130 because a FOURTH consecutive week has
        # passed with no national reconciliation, so the pending backlog per
        # cohort week is deeper than when the 272/369 measurements were made.
        q = np.clip(beta_from_mean_conc(0.130, 45.0, N), 0.02, 0.45)
        # Routine onset -> national-report delay.  Median 9.1 d, log-sd 0.70-1.10
        # => mean ~13 d, i.e. just above Chowell et al.'s mature North Kivu
        # Weibull mean of 11.7 d (sd 7.0) and Tariq et al.'s 1.7 weeks, well below
        # the active-wave 23-26 d of Tariq / Mizumoto, and comfortably above the
        # onset->removal floor of 4.6-6.0 d (Vossler et al.).  Nudged DOWN 0.2 d
        # from the previous run's 9.3 d on the cleanest ascertainment signal yet:
        # Ituri test positivity fell from ~27% (wk33: 32.1, 20.1, 27.7, 30.9,
        # 25.4%) to ~20% (wk34: 18.1, 26.7, 21.1, 18.3, 15.9, 20.2%) while Ituri
        # sample volume ROSE (mean 294/day against 281), WHO counts 19 testing
        # laboratories with decentralisation continuing, and Haut-Uele went from
        # NO standardised treatment capacity to 130 beds (Wamba/Isiro, 18 Aug).
        # Held to only 0.2 d because IPC ring opening collapsed to 7 of 152
        # (4.6%) on 17 August under a decontamination-workers' strike, alert
        # verification fell to 74.9% on 17 August, the post-mortem share of Ituri
        # confirmations stayed at ~29% (and North Kivu's at ~53%), two more health
        # zones were newly affected (Viadana 18 Aug, Mutwanga 21 Aug), 14 patients
        # absconded from Ituri centres on 21 August, and six Haut-Uele points of
        # control stayed on strike all week.
        med = lognormal_from_quantiles(9.1, 6.4, 13.0, N, clip=(5.0, 19.0))
        sig = rng.uniform(0.70, 1.10, N)
        routine = [routine_cdf_single(c, wts, med, sig) for c in cuts]
        # Harmonisation delivery.  Weeks 31, 32, 33 and 34 all show NO national
        # reconciliation dump for cases: the only identifiable retrospective case
        # content in week 34 is the Tshopo harmonisation of 19 August (+1 case,
        # 14 -> 15) and the Haut-Uele data correction of 22 August (+1 case, not
        # counted among the day's 55) - 2 of 493, i.e. 0.4%.  The consolidation
        # cadence (28 May, 16 June, 22 July - about 4-5 weeks) is now OVERDUE:
        # 34 days had passed by 25 August, so the next national reconciliation
        # falls in roughly 26 August - 5 September, i.e. inside +1 (week ending
        # 08-30) and +2 (09-06) of THIS cohort.  Mass moved forward accordingly
        # but kept spread, because a consolidation only a week after the
        # occurrence week captures only the part of the cohort already in the
        # provincial databases.
        H = dirichlet_shares([0.18, 0.26, 0.20, 0.14, 0.22], 14.0, N)
        diag = dict(alpha=alpha, q=q, med=med, sig=sig)

    elif country == "DRC" and metric == "deaths":
        alpha = alpha_drc_deaths()
        #   weeks 31-34 = 1 249 deaths, weeks 30-34 = 1 719
        #   WHO wk30 batch deaths 174 -> q = 0.139 (4wk) / 0.101 (5wk)
        #   INSP 22-Jul dump      236 -> q = 0.189 (4wk) / 0.137 (5wk)
        q = np.clip(beta_from_mean_conc(0.155, 42.0, N), 0.03, 0.50)
        # FAST channel: death of an already-confirmed patient inside a treatment
        # or transit centre, published the same day in the patient-movement
        # table.  INSP's daily community-vs-treatment-centre split of the week's
        # announced confirmed deaths: 13/42 (31.0%) on 17 Aug, 21/56 (37.5%) on
        # 18 Aug, 17/40 (42.5%) on 19 Aug, 23/41 (56.1%) on 20 Aug, 22/49 (44.9%)
        # on 21 Aug and 13/36 (36.1%) on 22 Aug - pooled 109/264 = 41.3%, against
        # week 33's ~43%.  The weight stays BELOW the observed mean because most
        # treatment-centre deaths are of newly confirmed cases (they inherit the
        # whole case-confirmation delay) and because the Ituri treatment-centre
        # deaths still awaiting allocation by health zone grew from 130 (15 Aug)
        # to 187 (19 Aug), 206 (20 Aug), 223 (21 Aug) and 233 (22 Aug): roughly
        # the entire week's treatment-centre mortality entered the national count
        # without being attributed, so the queue is not draining.
        w_fast = np.clip(beta_from_mean_conc(0.35, 22.0, N), 0.05, 0.75)
        med_f = lognormal_from_quantiles(1.8, 1.2, 2.7, N, clip=(0.8, 4.5))
        sig_f = rng.uniform(0.45, 0.80, N)
        # SLOW channel: community death -> alert -> post-mortem swab ->
        # laboratory -> attribution.  Ituri swabbed 58 of 85 death alerts (68.2%)
        # on 17 Aug, 56 of 103 (54.4%) on 18 Aug, 62 of 82 (75.6%) on 19 Aug,
        # 45 of 82 (54.9%) on 20 Aug and 60 of the 76 bodies handled (78.9%) on
        # 21 Aug - pooled 281/445 = 63.1% against week 33's 253/416 = 60.8% - and
        # North Kivu swabbed 43/44, 47, 53/54, 46/49, 44/44 and 33/34 (~96%).
        # Median nudged 10.0 -> 9.8 d on that modest improvement; the tail is kept
        # heavy for Bas-Uele (body removed by relatives 17 Aug; no swab and no
        # burial on 19 Aug through family opposition), the 12 Ituri swab failures
        # and machete incident of 22 August, and the impassable Bundji cemetery
        # road in Beni.
        med_s = lognormal_from_quantiles(9.8, 6.9, 14.2, N, clip=(5.0, 22.0))
        sig_s = rng.uniform(0.75, 1.20, N)
        routine = [routine_cdf_mixture(c, wts, w_fast, med_f, sig_f, med_s, sig_s)
                   for c in cuts]
        # More front-loaded than cases: retrospective death attribution is
        # continuous.  Note that in week 34 the announced daily deaths
        # (42+56+40+41+49+36 = 264) reconcile EXACTLY with the cumulative advance
        # 2 378 -> 2 642, so no in-week death drip is visible this week (week 33
        # had +44 against 29 announced on 8 Aug and +56 against 53 on 12 Aug);
        # the pending attribution work has instead accumulated in the unallocated
        # Ituri treatment-centre pool (130 -> 233 across the week).
        H = dirichlet_shares([0.20, 0.26, 0.19, 0.13, 0.22], 14.0, N)
        diag = dict(alpha=alpha, q=q, w_fast=w_fast, med_f=med_f, med_s=med_s)

    elif country == "Uganda" and metric == "cases":
        alpha = alpha_uga_cases()
        # Small but non-zero consolidation channel: WHO carries 21 cases
        # (20 confirmed + 1 probable) and 3 deaths against the national
        # dashboard's 20 and 2; the affected-health-worker count was revised
        # 5 -> 4; the date of last case was revised 5 June -> 21 June; the
        # 42-day countdown start is reported inconsistently (16 June vs 16 July).
        # Directly observed this run: the FROZEN 2026-07-28 dashboard row now
        # carries 3 525 persons tested where the same as-of date carried 2 482 in
        # the previous vintage (reasoning/2026-08-18_future-underreporting-full.md)
        # - Uganda's dashboard does backfill denominators retroactively even when
        # the as-of date does not move.
        q = np.clip(beta_from_mean_conc(0.08, 40.0, N), 0.01, 0.30)
        # Uganda's own last case: onset 15 June, entered Uganda 19 June,
        # isolated 20 June, confirmed 21 June = 6-day onset -> confirmation.
        # Two border mobile laboratories with <24 h turnaround plus CPHL and
        # UVRI, but with zero contacts under follow-up detection is now purely
        # passive / point-of-entry, which lengthens the front end (case 2 was
        # treated for suspected malaria first).  Unchanged - the Ugandan evidence
        # base is unchanged.
        med = lognormal_from_quantiles(6.0, 3.6, 10.0, N, clip=(2.0, 16.0))
        sig = rng.uniform(0.55, 1.00, N)
        routine = [routine_cdf_single(c, wts, med, sig) for c in cuts]
        H = dirichlet_shares([0.45, 0.30, 0.13, 0.07, 0.05], 14.0, N)
        diag = dict(alpha=alpha, q=q, med=med, sig=sig)

    else:  # Uganda deaths
        alpha = alpha_uga_deaths()
        q = np.clip(beta_from_mean_conc(0.10, 38.0, N), 0.01, 0.35)
        med = lognormal_from_quantiles(7.5, 4.5, 12.5, N, clip=(2.5, 20.0))
        sig = rng.uniform(0.60, 1.05, N)
        routine = [routine_cdf_single(c, wts, med, sig) for c in cuts]
        H = dirichlet_shares([0.45, 0.30, 0.13, 0.07, 0.05], 14.0, N)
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


ANCHORS = {"DRC": "2026-08-22", "Uganda": "2026-07-28"}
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
    # implied conditional weekly delay PMF (share of EVENTUALLY-reported)
    cond = np.array([1.0 - s["unrep"][0]] + [s["late"][k] for k in range(4)]) / a
    pmfs[(country, metric)] = cond
    print("  implied conditional PMF (lag 0,+1,+2,+3,+4 | ever reported) : "
          + " ".join(f"{v:.3f}" for v in cond)
          + f"  ; >+4 tail {1.0 - cond.sum():.3f}")

# ----------------------------------------------------------------------------
# sensitivity: horizon 0 under the neighbouring anchor conventions
#   cut_0 = 6 : all seven report-days of week 34 credited (as-of-week-end)
#   cut_0 = 4 : one report-day fewer
# ----------------------------------------------------------------------------
print("=" * 78)
for c0 in (6.0, 4.0):
    print(f"SENSITIVITY - horizon 0 with cut_0 = {c0:.0f}:")
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            p6, _ = build_p(country, metric, cut0_override=c0)
            print(f"  {country:7s} {metric:6s} unreported_this_week = "
                  f"{np.median(1.0 - p6[:, 0]):.3f}   "
                  f"still_+4 = {np.median(1.0 - p6[:, 4]):.3f}")

# ----------------------------------------------------------------------------
# implied late COUNTS for the DRC week-34 cohort (context only)
# ----------------------------------------------------------------------------
print("=" * 78)
G = float(np.exp(-0.006 * 7))   # weekly growth of true occurrences (r = -0.006/day)
print(f"steady-state weekly growth used for the count context: G = {G:.3f}")
for metric, obs6 in (("cases", WK34_CASES_6D), ("deaths", WK34_DEATHS_6D)):
    cond = pmfs[("DRC", metric)]
    tail = 1.0 - cond.sum()
    # steady-state convolution: reports in week t = sum_j N(t-j) * alpha * c_j
    lags = np.arange(6)
    cvec = np.concatenate([cond, [tail]])
    denom = float((cvec / G ** lags).sum())
    share_cohort = float(cond[0] / denom)     # share of this week's REPORTS that
    #                                           belong to this week's cohort
    obs7 = obs6 * 7.0 / 6.0                   # 7-day equivalent of the 6 observed days
    on_time = obs7 * share_cohort             # cohort occurrences already reported
    s = summary[("DRC", metric)]
    n_true = on_time / max(1e-9, 1.0 - s["unrep"][0])
    print(f"DRC {metric}: reported in wk34 so far {obs6} in 6 days "
          f"(7-day equivalent {obs7:.0f}); cohort share of week's reports "
          f"{share_cohort:.3f} -> ~{on_time:.0f} on-time; implied TRUE cohort "
          f"~{n_true:.0f}")
    late_counts = [n_true * v for v in s["late"]]
    print("   implied late counts +1..+4 : "
          + " ".join(f"{v:.0f}" for v in late_counts)
          + f"  (sum {sum(late_counts):.0f}); still missing at +4 "
          f"~{n_true * s['still'][3]:.0f}")
    print(f"   plain-multiplier cross-check (no growth correction): "
          f"{obs7 / s['alpha_med']:.0f}")
