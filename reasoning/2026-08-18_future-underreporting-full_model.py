#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT reporting week of the
2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda).

forecast_date        : 2026-08-18
current_week_ending  : 2026-08-16  (ISO week 33, Mon 2026-08-10 -> Sun 2026-08-16)
anchor_date          : DRC 2026-08-15 (last row of
                       data/processed/DRC_numerical_data_daily.csv = INSP SitRep
                       N deg 093, reporting day 2026-08-15, published 2026-08-16:
                       4 945 confirmed cases / 2 325 confirmed deaths /
                       1 040 recoveries);
                       Uganda 2026-07-28 (dashboard as-of date, frozen)

WHAT THIS ESTIMATES
-------------------
For the cohort of TRUE occurrences (symptom onset for cases; date of death for
deaths) falling in the week ending 2026-08-16:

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
national cumulative daily totals with no line list, and INSP never revises a past
report-date value (verified across the 2026-07-28 / 2026-08-04 / 2026-08-11 /
2026-08-18 git vintages of DRC_numerical_data_daily.csv), so no reporting
triangle is observable and the delay PMF must be specified from documented
in-repo evidence plus cited literature.  Parameter uncertainty is propagated by
Monte Carlo.

For horizon k with cut-off cut_k days after Monday 2026-08-10
(cut_0 = last observed report-day index = 5, Saturday 2026-08-15;
 cut_k = 6 + 7k for k = 1..4):

    p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

    unreported_this_week    = 1 - p_0
    late_report_+k          = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

alpha  : fraction of true occurrences EVER reported - imported from the
         separately estimated permanent undercount
         (forecasts/underreporting/2026-08-11_full.csv; anchors DRC 2026-08-08 /
         Uganda 2026-07-28), so that the +4 residual is a genuine bridge and not
         a second independent claim.  One week stale this run (no 2026-08-18
         vintage exists yet), hence a slightly larger WIDEN than last run.
q      : share of ever-reported occurrences that arrive ONLY through database
         harmonisation / batch reporting (recalibrated on WHO's week-30
         measurement and the INSP 22-July dump, divided by the CURRENT weekly
         reporting volumes, which have grown again).
F_routine : routine occurrence -> national-report delay CDF.
         cases  - single lognormal (DRC EVD onset->report anchors, all re-verified
                  on 2026-08-18: Chowell et al. Epidemics 2019 Weibull mean 11.7 d
                  (95% CI 11.6-11.7), sd 7.0 d (6.9-7.1) in a mature North Kivu
                  response; Tariq et al. Epidemics 2019 last 4 epidemic weeks
                  1.7 weeks (1.6-1.9) after an 81.1% decline; Mizumoto et al.
                  Eurosurveillance 2019 25.7 d (17.4-36.0) falling to 11.0 d
                  (10.3-11.8) during an active wave)
         deaths - explicit 2-component mixture: FAST (death of an already
                  confirmed patient in a treatment/transit centre, appearing in
                  the same day's patient-movement table) and SLOW (community
                  death -> alert -> post-mortem swab -> laboratory ->
                  attribution).
H_k    : cumulative harmonisation delivery by horizon k (Dirichlet on weekly
         shares).

Run:  python3 2026-08-18_future-underreporting-full_model.py
Writes forecasts/future_underreporting/2026-08-18_full.csv
"""

import csv
import os
from datetime import date, timedelta

import numpy as np
from scipy.stats import beta as betadist
from scipy.stats import norm

SEED = 20260818
N = 400_000
rng = np.random.default_rng(SEED)

FORECAST_DATE = "2026-08-18"
CURRENT_WEEK_ENDING = date(2026, 8, 16)         # ISO week 33, Sunday
WEEK_START = date(2026, 8, 10)                  # Monday, occurrence-day index 0
HORIZON_WEEK_ENDING = {
    0: CURRENT_WEEK_ENDING,
    1: CURRENT_WEEK_ENDING + timedelta(days=7),   # 2026-08-23
    2: CURRENT_WEEK_ENDING + timedelta(days=14),  # 2026-08-30
    3: CURRENT_WEEK_ENDING + timedelta(days=21),  # 2026-09-06
    4: CURRENT_WEEK_ENDING + timedelta(days=28),  # 2026-09-13
}

CLIP_LO, CLIP_HI = 0.005, 0.995

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_CSV = os.path.join(REPO, "forecasts", "future_underreporting",
                       f"{FORECAST_DATE}_full.csv")

# Reported flow of the current week (ISO week 33), from
# data/processed/DRC_numerical_data_daily.csv, with the confirmed-death values of
# 2026-08-12/13/14 taken from data/spread-summaries/spread_summary.json (INSP
# SitReps N deg 090/091/092) because the CSV's death column for those three rows
# is mis-mapped (it carries 634 / 749 / 777, while the deaths 2 184 / 2 214 /
# 2 272 sit in the recovered-cases column):
#   08-09 4381/2011 | 08-10 4449/2061 | 08-11 4566/2128 | 08-12 4665/2184
#   08-13 4727/2214 | 08-14 4843/2272 | 08-15 4945/2325
WK33_CASES_6D, WK33_DEATHS_6D = 564, 314        # 6 report-days observed (Mon-Sat)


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
# occurrence-day weights over Mon 2026-08-10 .. Sun 2026-08-16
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
# permanent undercount, forecasts/underreporting/2026-08-11_full.csv - the most
# recent same-pipeline estimate (no 2026-08-18 vintage exists at run time):
#   DRC    cases  reporting_rate 0.440 (90% 0.329-0.581)  [factor 2.27]
#   DRC    deaths reporting_rate 0.625 (90% 0.518-0.740)  [factor 1.60]
#   Uganda cases  reporting_rate 0.853 (90% 0.685-0.950)  [factor 1.17]
#   Uganda deaths reporting_rate 0.651 (90% 0.454-0.793)  [factor 1.54]
# (vintage history: DRC cases 0.400 -> 0.434 -> 0.440; DRC deaths 0.550 ->
#  0.621 -> 0.625.)
# WIDEN carries (i) the allowance used by the previous two runs for the imported
# figure being a CUMULATIVE-outbreak ascertainment applied here to a single
# recent week's cohort, and (ii) this run's extra one-week staleness of the
# imported anchor (DRC 2026-08-08 against this run's 2026-08-15).
WIDEN = 1.15


def alpha_drc_cases():
    return beta_from_quantiles(0.440, 0.329, 0.581, N, widen=WIDEN,
                               clip=(0.12, 0.92))


def alpha_drc_deaths():
    return beta_from_quantiles(0.625, 0.518, 0.740, N, widen=WIDEN,
                               clip=(0.25, 0.96))


def alpha_uga_cases():
    return beta_from_quantiles(0.853, 0.685, 0.950, N, widen=WIDEN,
                               clip=(0.25, 0.98))


def alpha_uga_deaths():
    return beta_from_quantiles(0.651, 0.454, 0.793, N, widen=WIDEN,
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
        # The last in-repo data point is INSP SitRep N deg 093, whose REPORTING
        # DAY is Saturday 2026-08-15 (occurrence-day index 5) - unambiguous this
        # week: the metadata's insp_fallback entry, the post URL
        # (sitrep-n093-mvebdb-15-08-2026) and spread_summary.json all date it to
        # the reporting day of 15 August, and the CSV rows 08-10 ... 08-15 match
        # the SitRep reporting days one-for-one.  So 6 of the week's 7
        # report-days are in hand (only Sunday 16 August is missing), against
        # 5 of 7 in the 2026-08-11 vintage.
        cut0 = np.full(N, 5.0)
        # Growth of true occurrences within the cohort week.  Reported flow:
        # wk31 540 cases / 270 deaths, wk32 579 / 304 (7 days), wk33 564 / 314 in
        # its first 6 report-days = 94.0 cases/day against week 32's 82.7/day
        # (x1.14 week-on-week) and 52.3 deaths/day against 43.4 (x1.20), with no
        # batch dump in either week.  The within-week daily series
        # (68, 117, 99, 62, 116, 102) has no trend, so the centre is put below
        # the week-on-week ratio and kept wide.
        r = rng.normal(0.015, 0.016, N)
    else:
        # Uganda: in-repo evidence is frozen at 2026-07-28 (dashboard as-of date,
        # the day the Ministry of Health declared the outbreak over) - 13 days
        # BEFORE week 33 began, and nothing has been published since
        # ("Updated 21 days ago").  A re-introduction inside the post-declaration
        # monitoring window would enter the public record within a day or two of
        # confirmation, but the routine publication cadence has lapsed, so the
        # effective in-week window is short and very uncertain: cut_0 ~ U{1,..,5}.
        cut0 = rng.integers(1, 6, N).astype(float)
        r = np.zeros(N)

    if cut0_override is not None:
        cut0 = np.full(N, float(cut0_override))

    wts = day_weights(r)
    cuts = [cut0] + [np.full(N, 6.0 + 7.0 * k) for k in range(1, 5)]

    if country == "DRC" and metric == "cases":
        alpha = alpha_drc_cases()
        # q recalibrated on the same two authoritative measurements of the batch
        # channel as the previous runs, divided by the CURRENT (larger) weekly
        # reporting volumes: weeks 29-32 = 2 418 cases, weeks 28-32 = 2 757.
        #   WHO wk30 batch cases 272 -> q = 0.113 (4wk) / 0.099 (5wk)
        #   INSP 22-Jul dump    369 -> q = 0.153 (4wk) / 0.134 (5wk)
        q = np.clip(beta_from_mean_conc(0.125, 45.0, N), 0.02, 0.45)
        # Routine onset -> national-report delay. Median 9.3 d, log-sd 0.70-1.10
        # => mean ~13 d, i.e. just above Chowell et al.'s mature North Kivu
        # Weibull mean of 11.7 d (sd 7.0) and Tariq et al.'s 1.7 weeks, and well
        # below the active-wave 23-26 d of Tariq / Mizumoto.  Nudged DOWN a
        # fraction of a day from the previous run's 9.5 d because the front end
        # recovered inside week 33 - 100%, 99.7%, 87.2%, 94.5%, 82.9% and 80.5%
        # of validated suspected cases investigated on 10-15 Aug (mean ~89%)
        # against the 68.8% national low of 7 August that was the last figure
        # available to the previous vintage; national laboratory throughput
        # 376-516 samples/day against 326-400; alert volumes 1 531-1 730/day
        # against 1 141-1 318; Ituri bed capacity up from 833 to 991 with 55.3%
        # occupancy - but held close to 9.5 d because Ituri's test positivity is
        # flat, not falling (32.1%, 20.1%, 27.7%, 30.9% on 12-15 Aug against
        # 20.8-36.8% in week 32), only 23 of 115 rings could be opened on
        # 14 August and 21 of 171 on 15 August, Tshopo transmitted no alert data
        # on 13-15 August, the newly affected Bas-Uele has never reported, and
        # non-payment strikes cut reporting at the Kasenyi CTE (12 Aug) and at
        # six Haut-Uele points of control (15 Aug).
        med = lognormal_from_quantiles(9.3, 6.5, 13.3, N, clip=(5.0, 19.0))
        sig = rng.uniform(0.70, 1.10, N)
        routine = [routine_cdf_single(c, wts, med, sig) for c in cuts]
        # Harmonisation delivery.  Weeks 31, 32 and 33 all show NO national
        # reconciliation dump for cases (identifiable retrospective content in
        # week 33 is the Haut-Uele cumulative harmonisation of 12 August, which
        # NET REMOVED about two cases, and the single Makiso-Kisangani case of
        # 14 August restored on 15 August).  The consolidation cadence
        # (28 May, 16 June, 22 July - about 4-5 weeks) places the next national
        # reconciliation about 19-26 August, i.e. inside +1/+2 for THIS cohort
        # (weeks ending 08-23 and 08-30), one week earlier in cohort time than
        # for the week-32 cohort; mass is moved accordingly but stays spread,
        # because a consolidation only a week after the occurrence week captures
        # only the part of the cohort already in the provincial databases.
        H = dirichlet_shares([0.16, 0.24, 0.22, 0.16, 0.22], 14.0, N)
        diag = dict(alpha=alpha, q=q, med=med, sig=sig)

    elif country == "DRC" and metric == "deaths":
        alpha = alpha_drc_deaths()
        #   WHO wk30 batch deaths 174 -> q = 0.135 (4wk, 1 292 deaths) / 0.117 (5wk)
        #   INSP 22-Jul dump      236 -> q = 0.183 (4wk) / 0.158 (5wk)
        q = np.clip(beta_from_mean_conc(0.15, 42.0, N), 0.03, 0.50)
        # FAST channel: death of an already-confirmed patient inside a treatment
        # or transit centre, published the same day in the patient-movement
        # table.  Week-33 breakdowns give treatment-centre deaths as 25/53
        # (47.2%) on 12 Aug, 16/30 (53.3%) on 13 Aug and 20/58 (34.5%) on 14 Aug
        # (and 33 of the 53 deaths of 15 Aug named as community deaths, implying
        # ~37.7%), i.e. ~34-53% against the ~28-33% of week 32 and WHO's 37.2%
        # for week 30.  The weight is set BELOW that observed mean because North
        # Kivu's published split shows most treatment-centre-associated deaths
        # were of NEWLY confirmed cases (they inherit the whole case-confirmation
        # delay) and because 130 Ituri treatment-centre deaths were still
        # awaiting allocation by health zone on 15 August (84 on 12 Aug, 98 on
        # 13 Aug) - the national count moves before the attribution does.
        w_fast = np.clip(beta_from_mean_conc(0.35, 22.0, N), 0.05, 0.75)
        med_f = lognormal_from_quantiles(1.8, 1.2, 2.7, N, clip=(0.8, 4.5))
        sig_f = rng.uniform(0.45, 0.80, N)
        # SLOW channel: community death -> alert -> post-mortem swab ->
        # laboratory -> attribution.  Ituri swabbed 52 of 92 death alerts (56.5%)
        # on 10 Aug, 42 of 64 (65.6%) on 11 Aug, 50 of 88 (56.8%) on 12 Aug,
        # 40 of 77 (51.9%) on 13 Aug and 69 of 95 (72.6%, including 23 alerts
        # carried over from the previous day) on 14 Aug - slightly weaker than
        # week 32's 59.5-76.8% - with safe-burial completion 65-92% and repeated
        # community refusals at Mangala, Komanda, Rwampara, Nia-Nia and Tchomia.
        med_s = lognormal_from_quantiles(10.0, 7.0, 14.5, N, clip=(5.0, 22.0))
        sig_s = rng.uniform(0.75, 1.20, N)
        routine = [routine_cdf_mixture(c, wts, w_fast, med_f, sig_f, med_s, sig_s)
                   for c in cuts]
        # More front-loaded than cases: retrospective death attribution is
        # continuous and visible inside week 33 itself (the cumulative advanced
        # by 44 on 8 August against 29 new deaths announced; by 56 on 12 August
        # against 53 announced, Haut-Uele's harmonisation adding 3; 130 Ituri
        # treatment-centre deaths pending zone allocation on 15 August).
        H = dirichlet_shares([0.20, 0.24, 0.20, 0.14, 0.22], 14.0, N)
        diag = dict(alpha=alpha, q=q, w_fast=w_fast, med_f=med_f, med_s=med_s)

    elif country == "Uganda" and metric == "cases":
        alpha = alpha_uga_cases()
        # Small but non-zero consolidation channel: WHO carries 21 cases
        # (20 confirmed + 1 probable) and 3 deaths against the national
        # dashboard's 20 and 2; the affected-health-worker count was revised
        # 5 -> 4; the date of last case was revised 5 June -> 21 June; the
        # 42-day countdown start is reported inconsistently (16 June vs 16 July).
        q = np.clip(beta_from_mean_conc(0.08, 40.0, N), 0.01, 0.30)
        # Uganda's own last case: onset 15 June, entered Uganda 19 June,
        # isolated 20 June, confirmed 21 June = 6-day onset -> confirmation.
        # Two border mobile laboratories with <24 h turnaround plus CPHL and
        # UVRI, but with zero contacts under follow-up detection is now purely
        # passive / point-of-entry, which lengthens the front end (case 2 was
        # treated for suspected malaria first).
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


ANCHORS = {"DRC": "2026-08-15", "Uganda": "2026-07-28"}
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
        # still_unreported medians so the coherence identities hold exactly;
        # intervals are the empirical quantiles of the increments, widened where
        # needed to contain that median.
        med_chain = [u[0]] + [s[0] for s in st]
        lt = []
        for k in range(4):
            emp = qrow(late[:, k])
            m = max(CLIP_LO, min(CLIP_HI, med_chain[k] - med_chain[k + 1]))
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
#   cut_0 = 6 : all seven report-days of week 33 credited (as-of-week-end)
#   cut_0 = 4 : one report-day fewer (the 2026-08-11 vintage's lower branch)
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
# implied late COUNTS for the DRC week-33 cohort (context only)
# ----------------------------------------------------------------------------
print("=" * 78)
G = 1.11   # weekly growth of true occurrences implied by r = 0.015/day
for metric, obs6 in (("cases", WK33_CASES_6D), ("deaths", WK33_DEATHS_6D)):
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
    print(f"DRC {metric}: reported in wk33 so far {obs6} in 6 days "
          f"(7-day equivalent {obs7:.0f}); cohort share of week's reports "
          f"{share_cohort:.3f} -> ~{on_time:.0f} on-time; implied TRUE cohort "
          f"~{n_true:.0f}")
    late_counts = [n_true * v for v in s["late"]]
    print("   implied late counts +1..+4 : "
          + " ".join(f"{v:.0f}" for v in late_counts)
          + f"  (sum {sum(late_counts):.0f}); still missing at +4 "
          f"~{n_true * s['still'][3]:.0f}")
