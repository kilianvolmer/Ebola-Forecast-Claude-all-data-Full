#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak (DR Congo; cross-border Uganda).

forecast_date        : 2026-08-04
current_week_ending  : 2026-08-02  (ISO week 31, Mon 2026-07-27 -> Sun 2026-08-02)
anchor_date          : DRC 2026-08-02 (INSP SitRep N deg 080); Uganda 2026-07-28

WHAT THIS ESTIMATES
-------------------
For the cohort of TRUE occurrences (symptom onset for cases; date of death for
deaths) falling in the week ending 2026-08-02:

  unreported_this_week      (horizon 0)      = 1 - (share reported by the anchor)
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
PMF; NobBS / Hoehle & an der Heiden), applied analytically to a single
occurrence week rather than fitted to a reporting triangle: the in-repo DRC data
are national cumulative daily totals with no line list, so no reporting triangle
is observable and the delay PMF must be specified from documented evidence.
Parameter uncertainty is propagated by Monte Carlo.

For horizon k with cut-off cut_k days after Monday 2026-07-27
(cut_0 = anchor day index; cut_k = 6 + 7k for k = 1..4):

    p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

    unreported_this_week    = 1 - p_0
    late_report_+k          = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

alpha  : fraction of true occurrences EVER reported - imported from the
         separately estimated permanent undercount
         (forecasts/underreporting/2026-07-28_full.csv) so that the +4 residual
         is a genuine bridge and not a second independent claim.
q      : share of ever-reported occurrences that arrive ONLY through database
         harmonisation / batch reporting (calibrated on WHO's week-30
         measurement and the INSP 22-July dump arithmetic).
F_routine : routine occurrence -> national-report delay CDF.
         cases  - single lognormal (Chowell-family DRC EVD onset->report anchor)
         deaths - explicit 2-component mixture: a FAST channel (death of an
                  already-confirmed patient in a treatment/transit centre,
                  reported within a day or two) and a SLOW channel (community
                  death requiring post-mortem swab + laboratory confirmation +
                  attribution).
H_k    : cumulative harmonisation delivery by horizon k (Dirichlet on weekly
         shares).

Run:  python3 2026-08-04_future-underreporting-full_model.py
Writes forecasts/future_underreporting/2026-08-04_full.csv
"""

import csv
import os
from datetime import date, timedelta

import numpy as np
from scipy.stats import beta as betadist
from scipy.stats import norm

SEED = 20260804
N = 400_000
rng = np.random.default_rng(SEED)

FORECAST_DATE = "2026-08-04"
CURRENT_WEEK_ENDING = date(2026, 8, 2)          # ISO week 31, Sunday
WEEK_START = date(2026, 7, 27)                  # Monday, occurrence-day index 0
HORIZON_WEEK_ENDING = {
    0: CURRENT_WEEK_ENDING,
    1: CURRENT_WEEK_ENDING + timedelta(days=7),   # 2026-08-09
    2: CURRENT_WEEK_ENDING + timedelta(days=14),  # 2026-08-16
    3: CURRENT_WEEK_ENDING + timedelta(days=21),  # 2026-08-23
    4: CURRENT_WEEK_ENDING + timedelta(days=28),  # 2026-08-30
}

CLIP_LO, CLIP_HI = 0.005, 0.995

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_CSV = os.path.join(REPO, "forecasts", "future_underreporting",
                       f"{FORECAST_DATE}_full.csv")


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
# occurrence-day weights over Mon 2026-07-27 .. Sun 2026-08-02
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
# permanent undercount, forecasts/underreporting/2026-08-04_full.csv - the
# SAME-DAY estimate, whose anchors (DRC 2026-08-02, Uganda 2026-07-28) match this
# run's exactly, so no staleness adjustment is needed:
#   DRC    cases  reporting_rate 0.434 (90% 0.325-0.569)  [factor 2.30]
#   DRC    deaths reporting_rate 0.621 (90% 0.515-0.723)  [factor 1.61]
#   Uganda cases  reporting_rate 0.845 (90% 0.599-0.938)  [factor 1.18]
#   Uganda deaths reporting_rate 0.637 (90% 0.434-0.780)  [factor 1.57]
# WIDEN is a small allowance for the fact that the imported figure is a
# CUMULATIVE-outbreak ascertainment applied here to a single recent week's
# cohort, whose ascertainment could differ in either direction.
WIDEN = 1.06


def alpha_drc_cases():
    return beta_from_quantiles(0.434, 0.325, 0.569, N, widen=WIDEN,
                               clip=(0.12, 0.92))


def alpha_drc_deaths():
    return beta_from_quantiles(0.621, 0.515, 0.723, N, widen=WIDEN,
                               clip=(0.25, 0.96))


def alpha_uga_cases():
    return beta_from_quantiles(0.845, 0.599, 0.938, N, widen=WIDEN,
                               clip=(0.25, 0.98))


def alpha_uga_deaths():
    return beta_from_quantiles(0.637, 0.434, 0.780, N, widen=WIDEN,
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


def build_p(country, metric):
    """Return the (N, 5) matrix of p_k, k = 0..4, plus a diagnostics dict."""
    if country == "DRC":
        # anchor 2026-08-02 = day 6 of the week (INSP SitRep N deg 080):
        # all seven report-days of ISO week 31 are represented.
        cut0 = np.full(N, 6.0)
        # de-batched weekly flow 460 (wk29) -> 567 (wk30) -> ~535 (wk31)
        # => ~x1.10/week central, wide.
        r = rng.normal(0.013, 0.018, N)
    else:
        # Uganda: in-repo evidence frozen at 2026-07-28 (day 1 of week 31); a
        # re-introduction inside the 42-day post-declaration monitoring window
        # would enter the public record within a day or two of confirmation, so
        # the effective in-week window is between day 1 and the DRC-equivalent
        # day 6. This ambiguity is why the Uganda horizon-0 interval is wide.
        cut0 = rng.integers(1, 7, N).astype(float)
        r = np.zeros(N)

    wts = day_weights(r)
    cuts = [cut0] + [np.full(N, 6.0 + 7.0 * k) for k in range(1, 5)]

    if country == "DRC" and metric == "cases":
        alpha = alpha_drc_cases()
        # q from two authoritative measurements of the batch channel, divided by
        # the 4-6 week accumulation window since the previous consolidation:
        #   WHO wk30 batch cases 272 -> q = 0.123 (6wk) / 0.136 (5wk) / 0.161 (4wk)
        #   INSP 22-Jul dump  369 -> q = 0.160 (6wk) / 0.176 (5wk) / 0.206 (4wk)
        q = np.clip(beta_from_mean_conc(0.16, 45.0, N), 0.02, 0.45)
        med = lognormal_from_quantiles(9.0, 6.4, 12.7, N, clip=(5.0, 18.0))
        sig = rng.uniform(0.65, 1.05, N)
        routine = [routine_cdf_single(c, wts, med, sig) for c in cuts]
        # Harmonisation delivery: the big Ituri+North Kivu integration fired on
        # 22 July; the historical cadence (28 May, 16 June, 22 July) puts the
        # next one about 19 Aug - 2 Sep, i.e. inside +3/+4. Near-term mini
        # harmonisations are already scheduled (Tshopo 3-Aug deadline;
        # Wanie-Rukula pending) so +1 is non-zero but small.
        H = dirichlet_shares([0.10, 0.16, 0.24, 0.24, 0.26], 14.0, N)
        diag = dict(alpha=alpha, q=q, med=med, sig=sig)

    elif country == "DRC" and metric == "deaths":
        alpha = alpha_drc_deaths()
        #   WHO wk30 batch deaths 174 -> q = 0.159 (6wk) / 0.171 (5wk) / 0.190 (4wk)
        #   INSP 22-Jul dump      236 -> q = 0.205 (6wk) / 0.219 (5wk) / 0.241 (4wk)
        q = np.clip(beta_from_mean_conc(0.20, 42.0, N), 0.03, 0.50)
        # FAST channel: death of an already-confirmed patient in a treatment or
        # transit centre. North Kivu, 2 Aug: of 14 confirmed deaths in 24 h,
        # 5 were in treatment/transit centres and 9 were among newly confirmed
        # cases (which inherit the case-confirmation delay), so the fast weight
        # sits well below the raw 41-54% "treatment-centre death" share.
        w_fast = np.clip(beta_from_mean_conc(0.33, 22.0, N), 0.05, 0.70)
        med_f = lognormal_from_quantiles(1.8, 1.2, 2.7, N, clip=(0.8, 4.5))
        sig_f = rng.uniform(0.45, 0.80, N)
        # SLOW channel: community death -> alert -> post-mortem swab ->
        # laboratory -> attribution. Ituri swabbed 34 of 71 death alerts
        # (47.9%) on 1 Aug and 60 of 99 (60.6%) on 2 Aug; nine burial refusals
        # persisted; INSP's first-ranked challenge states the impact as
        # "delayed confirmation, under-estimation of cases".
        med_s = lognormal_from_quantiles(10.0, 7.0, 14.5, N, clip=(5.0, 22.0))
        sig_s = rng.uniform(0.75, 1.20, N)
        routine = [routine_cdf_mixture(c, wts, w_fast, med_f, sig_f, med_s, sig_s)
                   for c in cuts]
        # More front-loaded than cases: provincial death reclassification is
        # continuous and already visible inside week 31 (North Kivu +11 deaths
        # 27 Jul, Haut-Uele +7 integrated 30 Jul, North Kivu +9 earlier deaths
        # and Haut-Uele +4 on 2 Aug = ~31 of the week's 270, 11.5%).
        H = dirichlet_shares([0.14, 0.18, 0.22, 0.20, 0.26], 14.0, N)
        diag = dict(alpha=alpha, q=q, w_fast=w_fast, med_f=med_f, med_s=med_s)

    elif country == "Uganda" and metric == "cases":
        alpha = alpha_uga_cases()
        # Small but non-zero consolidation channel: WHO carries 21 cases
        # (20 confirmed + 1 probable) against the national dashboard's 20; the
        # affected-health-worker count was revised 5 -> 4; the date of last case
        # was revised 5 June -> 21 June; the 42-day countdown start date is
        # itself reported inconsistently across outlets.
        q = np.clip(beta_from_mean_conc(0.08, 40.0, N), 0.01, 0.30)
        # Uganda's own last case: onset 15 June, entered Uganda 19 June,
        # isolated 20 June, confirmed 21 June = 6-day onset -> confirmation.
        # Four laboratories with <24 h turnaround, but with zero contacts under
        # follow-up detection is now purely passive / point-of-entry, which
        # lengthens the front end (case 2 was treated for suspected malaria
        # first).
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


ANCHORS = {"DRC": "2026-08-02", "Uganda": "2026-07-28"}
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
    print("  implied conditional PMF (lag 0,+1,+2,+3,+4 | ever reported) : "
          + " ".join(f"{v:.3f}" for v in cond)
          + f"  ; >+4 tail {1.0 - cond.sum():.3f}")
