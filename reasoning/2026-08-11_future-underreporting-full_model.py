#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the MOST RECENT reporting week of the
2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda).

forecast_date        : 2026-08-11
current_week_ending  : 2026-08-09  (ISO week 32, Mon 2026-08-03 -> Sun 2026-08-09)
anchor_date          : DRC 2026-08-08 (last row of data/processed/DRC_numerical_data_daily.csv
                       = INSP SitRep N deg 085, reporting day 2026-08-07: 4 209 cases /
                       1 916 deaths); Uganda 2026-07-28 (dashboard as-of date)

WHAT THIS ESTIMATES
-------------------
For the cohort of TRUE occurrences (symptom onset for cases; date of death for
deaths) falling in the week ending 2026-08-09:

  unreported_this_week      (horizon 0)       = 1 - (share reported by the anchor)
  late_report_fraction      (horizons +1..+4) = INCREMENTAL share arriving as late
                                                reports in each following week
  still_unreported_fraction (horizons +1..+4) = CUMULATIVE share still unreported

All quantities are fractions of the week's TRUE occurrences, in [0, 1].
The +4 value of still_unreported_fraction is the residual expected to remain
missing after backfill has run its course - the bridge to the separately
estimated PERMANENT undercount, not a restatement of it.

MODEL
-----
Standard nowcasting decomposition (occurrence-time intensity x reporting-delay
PMF; NobBS / Hoehle & an der Heiden reporting triangle), applied analytically to
a single occurrence week rather than fitted to a triangle: the in-repo DRC data
are national cumulative daily totals with no line list and INSP never revises a
past report-date value (verified across the 2026-07-28 / 2026-08-04 / 2026-08-11
git vintages of DRC_numerical_data_daily.csv), so no reporting triangle is
observable and the delay PMF must be specified from documented evidence plus
cited literature.  Parameter uncertainty is propagated by Monte Carlo.

For horizon k with cut-off cut_k days after Monday 2026-08-03
(cut_0 = last observed report-day index, 4 or 5; cut_k = 6 + 7k for k = 1..4):

    p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

    unreported_this_week    = 1 - p_0
    late_report_+k          = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

alpha  : fraction of true occurrences EVER reported - imported from the
         separately estimated permanent undercount
         (forecasts/underreporting/2026-08-11_full.csv, the same-day estimate of
         the same pipeline, anchors DRC 2026-08-08 / Uganda 2026-07-28) so that
         the +4 residual is a genuine bridge and not a second independent claim.
q      : share of ever-reported occurrences that arrive ONLY through database
         harmonisation / batch reporting (recalibrated on WHO's week-30
         measurement and the INSP 22-July dump, divided by the CURRENT weekly
         reporting volumes).
F_routine : routine occurrence -> national-report delay CDF.
         cases  - single lognormal (DRC EVD onset->report anchors: Chowell et al.
                  Weibull mean 11.7 d / sd 7.0 d in a mature North Kivu response;
                  Tariq et al. 1.7 weeks for the last 4 weeks; Mizumoto et al.
                  25.7 d during an active wave falling to 11.0 d)
         deaths - explicit 2-component mixture: FAST (death of an already
                  confirmed patient in a treatment/transit centre, in the same
                  day's patient-movement table) and SLOW (community death ->
                  alert -> post-mortem swab -> laboratory -> attribution).
H_k    : cumulative harmonisation delivery by horizon k (Dirichlet on weekly
         shares).

Run:  python3 2026-08-11_future-underreporting-full_model.py
Writes forecasts/future_underreporting/2026-08-11_full.csv
"""

import csv
import os
from datetime import date, timedelta

import numpy as np
from scipy.stats import beta as betadist
from scipy.stats import norm

SEED = 20260811
N = 400_000
rng = np.random.default_rng(SEED)

FORECAST_DATE = "2026-08-11"
CURRENT_WEEK_ENDING = date(2026, 8, 9)          # ISO week 32, Sunday
WEEK_START = date(2026, 8, 3)                   # Monday, occurrence-day index 0
HORIZON_WEEK_ENDING = {
    0: CURRENT_WEEK_ENDING,
    1: CURRENT_WEEK_ENDING + timedelta(days=7),   # 2026-08-16
    2: CURRENT_WEEK_ENDING + timedelta(days=14),  # 2026-08-23
    3: CURRENT_WEEK_ENDING + timedelta(days=21),  # 2026-08-30
    4: CURRENT_WEEK_ENDING + timedelta(days=28),  # 2026-09-06
}

CLIP_LO, CLIP_HI = 0.005, 0.995

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_CSV = os.path.join(REPO, "forecasts", "future_underreporting",
                       f"{FORECAST_DATE}_full.csv")

# Reported flow of the current week, from data/processed/DRC_numerical_data_daily.csv
# (2026-08-05/06/07 cumulative values recovered from data/spread-summaries/
# spread_summary.json, INSP SitReps N deg 083/084/085, because the CSV row for
# 08-05 carries only suspected cases, the 08-06 row is a mis-parsed grid and
# 08-07 has no row):
#   08-02 3802/1707 | 08-03 3874/1751 | 08-04 3973/1801 | 08-05 4053/1850
#   08-06 4120/1887 | 08-07 4209/1916
WK32_CASES_5D, WK32_DEATHS_5D = 407, 209        # 5 report-days observed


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
# occurrence-day weights over Mon 2026-08-03 .. Sun 2026-08-09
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
# permanent undercount, forecasts/underreporting/2026-08-11_full.csv - the
# SAME-DAY, same-pipeline estimate, whose anchors (DRC 2026-08-08,
# Uganda 2026-07-28) match this run's EXACTLY, so no staleness adjustment is
# needed:
#   DRC    cases  reporting_rate 0.440 (90% 0.329-0.581)  [factor 2.27]
#   DRC    deaths reporting_rate 0.625 (90% 0.518-0.740)  [factor 1.60]
#   Uganda cases  reporting_rate 0.853 (90% 0.685-0.950)  [factor 1.17]
#   Uganda deaths reporting_rate 0.651 (90% 0.454-0.793)  [factor 1.54]
# (previous vintage, for reference: 0.434 / 0.621 / 0.845 / 0.637 at anchors
# DRC 2026-08-02, Uganda 2026-07-28.)
# WIDEN is the same small allowance as the 2026-08-04 run for the imported
# figure being a CUMULATIVE-outbreak ascertainment applied here to a single
# recent week's cohort, whose ascertainment could differ in either direction.
WIDEN = 1.06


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
        # The last in-repo data point is INSP SitRep N deg 085, whose REPORTING
        # DAY is Friday 2026-08-07 (day index 4) but which the INRB-UMIE
        # processed series dates 2026-08-08 (day index 5).  cut_0 is drawn from
        # {4, 5} to carry that one-day dating ambiguity honestly.  Either way
        # only 5-6 of the week's 7 report-days are represented, against 7 of 7
        # in the 2026-08-04 vintage - the single largest mechanical driver of the
        # change in horizon 0.
        cut0 = rng.choice(np.array([4.0, 5.0]), size=N)
        # de-batched weekly flow 460 (wk29) -> 567 (wk30) -> ~535 (wk31); week 32
        # runs 407 cases / 209 deaths in its first 5 report-days = 81.4/day vs
        # week 31's 77.1/day, i.e. about x1.05/week, and the within-week daily
        # series (72, 99, 80, 67, 89) has no trend => centre lower than the
        # previous run's 0.013, keep it wide.
        r = rng.normal(0.007, 0.016, N)
    else:
        # Uganda: in-repo evidence is frozen at 2026-07-28 (dashboard as-of date,
        # the day the Ministry of Health declared the outbreak over) - 6 days
        # BEFORE week 32 even began, and nothing has been published since.  A
        # re-introduction inside the post-declaration monitoring window would
        # enter the public record within a day or two of confirmation, but the
        # routine publication cadence has lapsed, so the effective in-week window
        # is short and very uncertain: cut_0 ~ U{1,...,5}.
        cut0 = rng.integers(1, 6, N).astype(float)
        r = np.zeros(N)

    if cut0_override is not None:
        cut0 = np.full(N, float(cut0_override))

    wts = day_weights(r)
    cuts = [cut0] + [np.full(N, 6.0 + 7.0 * k) for k in range(1, 5)]

    if country == "DRC" and metric == "cases":
        alpha = alpha_drc_cases()
        # q recalibrated on the same two authoritative measurements of the batch
        # channel as the previous run, but divided by the CURRENT (larger) weekly
        # reporting volumes: weeks 28-31 = 2 178 cases, weeks 27-31 = 2 528.
        #   WHO wk30 batch cases 272 -> q = 0.125 (4wk) / 0.108 (5wk)
        #   INSP 22-Jul dump    369 -> q = 0.169 (4wk) / 0.146 (5wk)
        q = np.clip(beta_from_mean_conc(0.145, 45.0, N), 0.02, 0.45)
        # Routine onset -> national-report delay. Median 9.5 d, log-sd 0.70-1.10
        # => mean ~13-14 d, i.e. just above Chowell et al.'s mature North Kivu
        # Weibull mean of 11.7 d (sd 7.0) and Tariq et al.'s 1.7 weeks, and well
        # below the active-wave 23-26 d of Tariq/Mizumoto.  Nudged up from the
        # previous run's 9.0 d because the epicentre's 24-hour alert
        # investigation deteriorated inside week 32 (Ituri 61.9% on 3 Aug, 49.0%
        # on 4 Aug, 76.9% on 5 Aug; national 68.8% of validated suspects
        # investigated on 7 Aug) even as laboratory capacity improved.
        med = lognormal_from_quantiles(9.5, 6.6, 13.6, N, clip=(5.0, 19.0))
        sig = rng.uniform(0.70, 1.10, N)
        routine = [routine_cdf_single(c, wts, med, sig) for c in cuts]
        # Harmonisation delivery.  The large Ituri + North Kivu integration fired
        # on 22 July and WHO states explicitly that no comparable reconciliation
        # recurred in the week to 2 August; week 32 likewise shows no dump.  The
        # historical cadence (28 May, 16 June, 22 July) puts the next national
        # consolidation about 19-26 August, i.e. inside +2/+3 for this cohort
        # (weeks ending 08-23 and 08-30).  Small near-term mini-harmonisations
        # keep +1 non-zero (Wanie-Rukula still awaiting integration on 5-7 Aug;
        # Haut-Uele's +13 cases on 6 Aug reported without a zone breakdown).
        H = dirichlet_shares([0.12, 0.24, 0.24, 0.18, 0.22], 14.0, N)
        diag = dict(alpha=alpha, q=q, med=med, sig=sig)

    elif country == "DRC" and metric == "deaths":
        alpha = alpha_drc_deaths()
        #   WHO wk30 batch deaths 174 -> q = 0.147 (4wk, 1 186 deaths) / 0.129 (5wk)
        #   INSP 22-Jul dump      236 -> q = 0.199 (4wk) / 0.175 (5wk)
        q = np.clip(beta_from_mean_conc(0.17, 42.0, N), 0.03, 0.50)
        # FAST channel: death of an already-confirmed patient inside a treatment
        # or transit centre.  Week-32 breakdowns give treatment-centre deaths as
        # 14/44 (3 Aug), 15/52 (4 Aug), 16/49 (5 Aug) and 8/29 (7 Aug), i.e.
        # ~28-33%, below WHO's 37.2% for week 30; and part of those still need a
        # post-mortem swab, so the fast weight sits at the bottom of that range.
        w_fast = np.clip(beta_from_mean_conc(0.29, 22.0, N), 0.05, 0.70)
        med_f = lognormal_from_quantiles(1.8, 1.2, 2.7, N, clip=(0.8, 4.5))
        sig_f = rng.uniform(0.45, 0.80, N)
        # SLOW channel: community death -> alert -> post-mortem swab ->
        # laboratory -> attribution.  Community deaths were 30/44 (66.7%) of the
        # confirmed deaths of 3 Aug, 37/52 (71.2%) on 4 Aug and 33/49 (67.3%) on
        # 5 Aug - above WHO's 62.8% for week 30.  Ituri swabbed 63 of 83 death
        # alerts (75.9%) on 4 Aug and 53 of 69 (76.8%) on 5 Aug but only 44 of 74
        # (59.5%) on 7 Aug, with burial reporting from 10 of 29 health zones.
        med_s = lognormal_from_quantiles(10.0, 7.0, 14.5, N, clip=(5.0, 22.0))
        sig_s = rng.uniform(0.75, 1.20, N)
        routine = [routine_cdf_mixture(c, wts, w_fast, med_f, sig_f, med_s, sig_s)
                   for c in cuts]
        # More front-loaded than cases: retrospective death attribution is
        # continuous and visible inside week 32 itself (North Kivu -2 absorbed on
        # 4 Aug when the national cumulative advanced 50 against 52 reported
        # deaths; the 6 Aug report announced 15 new deaths on its cover and 42 in
        # its key messages against a cumulative advance of 37; Haut-Uele +3).
        H = dirichlet_shares([0.16, 0.24, 0.20, 0.16, 0.24], 14.0, N)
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


ANCHORS = {"DRC": "2026-08-08", "Uganda": "2026-07-28"}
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
# sensitivity: horizon 0 if the whole week's seven report-days were in hand
# (the convention the 2026-08-04 vintage could use, its anchor being a Sunday)
# ----------------------------------------------------------------------------
print("=" * 78)
print("SENSITIVITY - horizon 0 with cut_0 = 6 (all 7 report-days of week 32):")
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        p6, _ = build_p(country, metric, cut0_override=6.0)
        print(f"  {country:7s} {metric:6s} unreported_this_week = "
              f"{np.median(1.0 - p6[:, 0]):.3f}")

# ----------------------------------------------------------------------------
# implied late COUNTS for the DRC week-32 cohort (context only)
# ----------------------------------------------------------------------------
print("=" * 78)
G = 1.045   # weekly growth of true occurrences implied by r = 0.007/day
for metric, obs5 in (("cases", WK32_CASES_5D), ("deaths", WK32_DEATHS_5D)):
    cond = pmfs[("DRC", metric)]
    tail = 1.0 - cond.sum()
    # steady-state convolution: reports in week t = sum_j N(t-j) * alpha * c_j
    lags = np.arange(6)
    cvec = np.concatenate([cond, [tail]])
    denom = float((cvec / G ** lags).sum())
    share_cohort = float(cond[0] / denom)     # share of this week's REPORTS that
    #                                           belong to this week's cohort
    obs7 = obs5 * 7.0 / 5.0                   # 7-day equivalent of the 5 observed days
    on_time = obs7 * share_cohort             # cohort occurrences already reported
    s = summary[("DRC", metric)]
    n_true = on_time / max(1e-9, 1.0 - s["unrep"][0])
    print(f"DRC {metric}: reported in wk32 so far {obs5} in 5 days "
          f"(7-day equivalent {obs7:.0f}); cohort share of week's reports "
          f"{share_cohort:.3f} -> ~{on_time:.0f} on-time; implied TRUE cohort "
          f"~{n_true:.0f}")
    late_counts = [n_true * v for v in s["late"]]
    print("   implied late counts +1..+4 : "
          + " ".join(f"{v:.0f}" for v in late_counts)
          + f"  (sum {sum(late_counts):.0f}); still missing at +4 "
          f"~{n_true * s['still'][3]:.0f}")
