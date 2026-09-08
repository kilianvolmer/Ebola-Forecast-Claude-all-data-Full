#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak (DR Congo; Uganda conditional).

forecast_date        2026-09-08
current_week_ending  2026-09-06   (ISO week 36, Mon 2026-08-31 -> Sun 2026-09-06)
anchor               DRC 2026-09-05 (INSP SitRep N.114) / Uganda 2026-07-28 (frozen dashboard)

Structure = the standard nowcasting decomposition (occurrence intensity x
reporting-delay PMF; NobBS / chain-ladder), applied ANALYTICALLY to a single
occurrence week because no reporting triangle is observable for this outbreak
(the INSP report-date cumulative is never revised backwards, so realised
backfill of an occurrence week cannot be read off the series).

For horizon k, with cut_k = number of days after Monday 2026-08-31 covered by
the reports available at that horizon:

    p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

    unreported_this_week    = 1 - p_0
    late_report_fraction_+k = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

alpha  = fraction of true occurrences EVER reported (permanent ascertainment),
         imported from forecasts/underreporting/2026-09-01_full.csv.
q      = share of ever-reported occurrences that arrive only via database
         harmonisation / batch reconciliation.
H_k    = cumulative harmonisation delivery by horizon k (Dirichlet weekly shares).
F_rout = routine occurrence -> national-report delay CDF (days), a mixture whose
         components mirror the ascertainment channels observed in week 36.
u      = occurrence-day offset in the week (0 = Mon 08-31 ... 6 = Sun 09-06),
         weighted by exp(r*u); the +0.5 day is the double-interval-censoring
         continuity correction (Charniga et al. 2024).

Run:  python3 reasoning/2026-09-08_future-underreporting-full_model.py
"""

import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FRAME = json.load(open(os.path.join(HERE, "2026-09-08_future-underreporting-full_frame.json")))

SEED = FRAME["seed"]
N = FRAME["draws"]
FORECAST_DATE = FRAME["forecast_date"]
CURRENT_WEEK_ENDING = FRAME["current_week_ending"]
HORIZON_WEEK_ENDING = FRAME["horizon_week_endings"]

rng = np.random.default_rng(SEED)

# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------


from scipy.special import erf as _erf
from scipy.stats import beta as _beta_dist


def ncdf(x):
    return 0.5 * (1.0 + _erf(np.asarray(x, dtype=float) / math.sqrt(2.0)))


def lognorm_cdf(t, med, s):
    """CDF of a lognormal with the given median and log-sd, evaluated elementwise.
    t may be a scalar; med and s are draw vectors. t <= 0 -> 0."""
    t = float(t)
    if t <= 0.0:
        return np.zeros_like(med)
    return ncdf(np.log(t / med) / s)


def beta_from_median_ci(med, lo90, hi90, conc_divisor=1.0):
    """Beta(a, b) with mean = med and a 90% interval as close as possible to
    (lo90, hi90); concentration is then divided by conc_divisor (widening)."""
    from math import isfinite

    def q(conc, p):
        a = med * conc
        b = (1.0 - med) * conc
        # invert the Beta CDF by bisection on a fine grid
        xs = np.linspace(1e-6, 1 - 1e-6, 20001)
        cdf = beta_cdf(xs, a, b)
        return float(np.interp(p, cdf, xs))

    lo, hi = 2.0, 4000.0
    target = hi90 - lo90
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        w = q(mid, 0.95) - q(mid, 0.05)
        if not isfinite(w):
            break
        if w > target:
            lo = mid
        else:
            hi = mid
    conc = math.sqrt(lo * hi) / conc_divisor
    return med * conc, (1.0 - med) * conc


def beta_cdf(x, a, b):
    """Regularised incomplete beta via a continued fraction (vectorised over x)."""
    from math import lgamma

    x = np.asarray(x, dtype=float)
    out = np.zeros_like(x)
    lnbeta = lgamma(a) + lgamma(b) - lgamma(a + b)

    def betacf(xx, aa, bb):
        MAXIT, EPS, FPMIN = 300, 3e-14, 1e-300
        qab, qap, qam = aa + bb, aa + 1.0, aa - 1.0
        c = np.ones_like(xx)
        d = 1.0 - qab * xx / qap
        d = np.where(np.abs(d) < FPMIN, FPMIN, d)
        d = 1.0 / d
        h = d.copy()
        for m in range(1, MAXIT + 1):
            m2 = 2 * m
            aa1 = m * (bb - m) * xx / ((qam + m2) * (aa + m2))
            d = 1.0 + aa1 * d
            d = np.where(np.abs(d) < FPMIN, FPMIN, d)
            c = 1.0 + aa1 / c
            c = np.where(np.abs(c) < FPMIN, FPMIN, c)
            d = 1.0 / d
            h *= d * c
            aa2 = -(aa + m) * (qab + m) * xx / ((aa + m2) * (qap + m2))
            d = 1.0 + aa2 * d
            d = np.where(np.abs(d) < FPMIN, FPMIN, d)
            c = 1.0 + aa2 / c
            c = np.where(np.abs(c) < FPMIN, FPMIN, c)
            d = 1.0 / d
            de = d * c
            h *= de
            if np.all(np.abs(de - 1.0) < EPS):
                break
        return h

    lo = x < (a + 1.0) / (a + b + 2.0)
    if np.any(lo):
        xx = x[lo]
        front = np.exp(a * np.log(np.clip(xx, 1e-300, 1)) + b * np.log(np.clip(1 - xx, 1e-300, 1)) - lnbeta) / a
        out[lo] = front * betacf(xx, a, b)
    hi = ~lo
    if np.any(hi):
        xx = 1.0 - x[hi]
        front = np.exp(b * np.log(np.clip(xx, 1e-300, 1)) + a * np.log(np.clip(1 - xx, 1e-300, 1)) - lnbeta) / b
        out[hi] = 1.0 - front * betacf(xx, b, a)
    return np.clip(out, 0.0, 1.0)


def draw_median(centre, log_sd, lo, hi, n):
    """Draw a per-draw delay median around `centre` with lognormal jitter, clipped."""
    return np.clip(centre * np.exp(rng.normal(0.0, log_sd, n)), lo, hi)


# ----------------------------------------------------------------------------
# delay CDFs (routine channel) - one function per country/metric
# ----------------------------------------------------------------------------


def make_drc_cases(n):
    """Two-component mixture mirroring the observed ascertainment channels.

    Living-at-confirmation (64.3% of Ituri+North Kivu positives in week 36):
        onset -> care-seeking/removal (Vossler et al. 2022: 4.6-6.0 d) + sampling,
        laboratory and national aggregation -> median ~7.0 d.
    Deceased-at-confirmation / post-mortem swab (35.7%):
        onset -> death (WHO 2026-08-02: median 8 d) + swab, laboratory, report
        -> median ~10.5 d, heavier tail (bodies lost to resistance, periphery).

    Marginal mean ~11.4 d matches Akhmetzhanov/Chowell North Kivu 2018-19
    (Weibull mean 11.7 d, sd 7.0 d); marginal median ~8.0 d sits just above the
    Bundibugyo-2007 onset->confirmation mean of 7.4 d (range 2-16).
    """
    w_dec = rng.beta(0.357 * 30, (1 - 0.357) * 30, n)
    m_liv = draw_median(7.0, 0.18, 4.5, 11.0, n)
    s_liv = rng.uniform(0.60, 0.90, n)
    m_dec = draw_median(10.5, 0.18, 7.0, 16.0, n)
    s_dec = rng.uniform(0.70, 1.05, n)

    def F(t):
        return (1 - w_dec) * lognorm_cdf(t, m_liv, s_liv) + w_dec * lognorm_cdf(t, m_dec, s_dec)

    return F


def make_drc_deaths(n):
    """Three-component mixture, indexed by DATE OF DEATH.

    fast   - death of an already-confirmed patient inside a treatment/transit
             centre: appears in the same day's patient-movement table.
             Observed intra-CTE share of announced deaths in week 36 = 54/225 =
             24.0% (36.7% in week 35, 43.4% in week 34); w_fast is set below the
             observed share because many intra-CTE deaths are of patients only
             just confirmed and so inherit the case-confirmation delay.
    medium - community death -> safe-and-dignified-burial alert -> post-mortem
             swab -> laboratory -> report. INSP's daily "community deaths
             confirmed by swab" equals that day's deceased-positive laboratory
             output, and Ituri/North Kivu handle death alerts within 0-1 day
             with 6-21 files carried over, so this channel is short (~4 d).
    slow   - deaths never alerted at the time and surfaced only by later
             community-death investigation, record review or re-sampling.
    """
    w_fast = rng.beta(0.20 * 22, 0.80 * 22, n)
    w_slow = rng.beta(0.20 * 20, 0.80 * 20, n)
    tot = w_fast + w_slow
    over = tot > 0.85
    if np.any(over):
        scale = 0.85 / tot[over]
        w_fast[over] *= scale
        w_slow[over] *= scale
    w_med = 1.0 - w_fast - w_slow

    m_f = draw_median(1.6, 0.18, 0.8, 3.5, n)
    s_f = rng.uniform(0.45, 0.75, n)
    m_m = draw_median(4.0, 0.18, 2.2, 7.0, n)
    s_m = rng.uniform(0.70, 1.00, n)
    m_s = draw_median(16.0, 0.20, 9.0, 28.0, n)
    s_s = rng.uniform(0.85, 1.25, n)

    def F(t):
        return (w_fast * lognorm_cdf(t, m_f, s_f)
                + w_med * lognorm_cdf(t, m_m, s_m)
                + w_slow * lognorm_cdf(t, m_s, s_s))

    return F


def make_uganda(n, centre, lo, hi, s_lo, s_hi):
    m = draw_median(centre, 0.20, lo, hi, n)
    s = rng.uniform(s_lo, s_hi, n)

    def F(t):
        return lognorm_cdf(t, m, s)

    return F


# ----------------------------------------------------------------------------
# per-series configuration
# ----------------------------------------------------------------------------

SERIES = [
    ("DRC", "cases"),
    ("DRC", "deaths"),
    ("Uganda", "cases"),
    ("Uganda", "deaths"),
]

ALPHA = FRAME["alpha"]
QB = FRAME["q_batch"]
HS = FRAME["H_weekly_shares"]
GROWTH = FRAME["growth_r_per_day"]


def run_series(country, metric):
    key = f"{country}_{metric}"
    n = N

    # --- alpha: permanent ascertainment, imported and widened for staleness ---
    a_par = ALPHA[key]
    aa, bb = beta_from_median_ci(a_par["median"], a_par["lo90"], a_par["hi90"],
                                 FRAME["alpha_conc_divisor"])
    alpha = rng.beta(aa, bb, n)

    # --- q: batch / harmonisation channel -----------------------------------
    qm, qc = QB[key]
    q = rng.beta(qm * qc, (1 - qm) * qc, n)

    # --- H: cumulative harmonisation delivery -------------------------------
    shares = np.array(HS[key], dtype=float)
    H = rng.dirichlet(shares * HS["conc"], n)          # (n, 5): +1,+2,+3,+4,>+4
    Hcum = np.cumsum(H[:, :4], axis=1)                  # cumulative at +1..+4

    # --- routine delay CDF ---------------------------------------------------
    if country == "DRC" and metric == "cases":
        F = make_drc_cases(n)
    elif country == "DRC" and metric == "deaths":
        F = make_drc_deaths(n)
    elif country == "Uganda" and metric == "cases":
        F = make_uganda(n, 6.0, 2.0, 16.0, 0.55, 1.00)
    else:
        F = make_uganda(n, 7.5, 2.5, 20.0, 0.60, 1.05)

    # --- cut_0 ---------------------------------------------------------------
    if country == "DRC":
        cut0 = np.full(n, 5.0)                          # anchor Sat 2026-09-05
    else:
        # frozen dashboard: the publication window is itself uncertain
        u = rng.random(n)
        cut0 = np.where(u < 0.18, 0.0, rng.integers(1, 6, n).astype(float))

    # --- occurrence-day weights ---------------------------------------------
    rmu, rsd = GROWTH[country]
    r = rng.normal(rmu, rsd, n) if rsd > 0 else np.zeros(n)
    days = np.arange(7)[None, :]                        # 0=Mon 08-31 ... 6=Sun 09-06
    w = np.exp(r[:, None] * days)
    w = w / w.sum(axis=1, keepdims=True)

    # --- p_k -----------------------------------------------------------------
    p = np.zeros((n, 5))
    for k in range(5):
        cut = cut0 + 7.0 * k
        Fbar = np.zeros(n)
        for j in range(7):
            t = cut - j + 0.5
            # vectorise over draws: evaluate the mixture CDF at a per-draw t
            Fbar += w[:, j] * cdf_at(F, t)
        Hk = np.zeros(n) if k == 0 else Hcum[:, k - 1]
        p[:, k] = alpha * ((1.0 - q) * Fbar + q * Hk)

    p = np.clip(p, 0.0, 1.0)
    p = np.maximum.accumulate(p, axis=1)                # monotone within each draw
    return p


def cdf_at(F, t):
    """Evaluate a mixture CDF at a per-draw time vector t (t may be negative)."""
    t = np.asarray(t, dtype=float)
    if t.ndim == 0:
        return F(float(t))
    # all DRC draws share the same t; Uganda draws differ -> group by value
    uniq = np.unique(t)
    if uniq.size == 1:
        return F(float(uniq[0]))
    out = np.zeros_like(t)
    for v in uniq:
        m = t == v
        full = F(float(v))
        out[m] = full[m] if np.ndim(full) else full
    return out


QUANTS = [0.05, 0.25, 0.50, 0.75, 0.95]


def summarise(p):
    unrep = 1.0 - p[:, 0]
    still = 1.0 - p[:, 1:]                              # +1..+4
    late = p[:, 1:] - p[:, :-1]                         # +1..+4

    def qs(x):
        lo90, lo50, med, hi50, hi90 = np.quantile(x, QUANTS)
        return dict(median=med, lo50=lo50, hi50=hi50, lo90=lo90, hi90=hi90)

    out = {"unreported_this_week": qs(unrep),
           "still": [qs(still[:, k]) for k in range(4)],
           "late": [qs(late[:, k]) for k in range(4)]}
    return out


def clip3(v):
    return min(0.995, max(0.005, round(float(v), 3)))


def main():
    rows = []
    diag = {}
    for country, metric in SERIES:
        p = run_series(country, metric)
        s = summarise(p)

        # ---- medians made exactly coherent -------------------------------
        unrep_med = clip3(s["unreported_this_week"]["median"])
        still_med = [clip3(s["still"][k]["median"]) for k in range(4)]
        # enforce non-increasing and <= unrep
        prev = unrep_med
        for k in range(4):
            still_med[k] = min(still_med[k], prev)
            prev = still_med[k]
        late_med = []
        prev = unrep_med
        for k in range(4):
            late_med.append(round(prev - still_med[k], 3))
            prev = still_med[k]

        def band(d, med):
            lo90, lo50, hi50, hi90 = (clip3(d["lo90"]), clip3(d["lo50"]),
                                      clip3(d["hi50"]), clip3(d["hi90"]))
            lo50 = min(lo50, med)
            lo90 = min(lo90, lo50)
            hi50 = max(hi50, med)
            hi90 = max(hi90, hi50)
            return lo50, hi50, lo90, hi90

        lo50, hi50, lo90, hi90 = band(s["unreported_this_week"], unrep_med)
        rows.append([FORECAST_DATE, FRAME["anchor_date"][country], CURRENT_WEEK_ENDING,
                     country, metric, "unreported_this_week", "0",
                     HORIZON_WEEK_ENDING["0"], unrep_med, lo50, hi50, lo90, hi90])

        for k in range(4):
            h = f"+{k+1}"
            m = late_med[k]
            lo50, hi50, lo90, hi90 = band(s["late"][k], m)
            rows.append([FORECAST_DATE, FRAME["anchor_date"][country], CURRENT_WEEK_ENDING,
                         country, metric, "late_report_fraction", h,
                         HORIZON_WEEK_ENDING[h], m, lo50, hi50, lo90, hi90])

        for k in range(4):
            h = f"+{k+1}"
            m = still_med[k]
            lo50, hi50, lo90, hi90 = band(s["still"][k], m)
            rows.append([FORECAST_DATE, FRAME["anchor_date"][country], CURRENT_WEEK_ENDING,
                         country, metric, "still_unreported_fraction", h,
                         HORIZON_WEEK_ENDING[h], m, lo50, hi50, lo90, hi90])

        # ---- diagnostics: implied conditional weekly delay PMF -------------
        pm = np.median(p, axis=0)
        am = np.median(rng.beta(*beta_from_median_ci(
            ALPHA[f"{country}_{metric}"]["median"],
            ALPHA[f"{country}_{metric}"]["lo90"],
            ALPHA[f"{country}_{metric}"]["hi90"],
            FRAME["alpha_conc_divisor"]), 200000))
        diag[f"{country}_{metric}"] = {
            "p_k_median": [round(float(x), 4) for x in pm],
            "alpha_median": round(float(am), 4),
            "conditional_pmf_lag0_to_gt4": [round(float(x), 4) for x in (
                [pm[0] / am] + [(pm[k] - pm[k - 1]) / am for k in range(1, 5)]
                + [1.0 - pm[4] / am])],
            "unreported_this_week_median": unrep_med,
            "late_medians": late_med,
            "still_medians": still_med,
        }

    outdir = os.path.join(ROOT, "forecasts", "future_underreporting")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f"{FORECAST_DATE}_full.csv")
    header = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
              "horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90")
    with open(path, "w") as fh:
        fh.write(header + "\n")
        for r in rows:
            fh.write(",".join(f"{x:.3f}" if isinstance(x, float) else str(x) for x in r) + "\n")

    with open(os.path.join(HERE, f"{FORECAST_DATE}_future-underreporting-full_diagnostics.json"), "w") as fh:
        json.dump(diag, fh, indent=1)

    print(f"wrote {path} ({len(rows)} rows)")
    print(json.dumps(diag, indent=1))


if __name__ == "__main__":
    main()
