#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak (DR Congo; Uganda conditional).

forecast_date        2026-09-15
current_week_ending  2026-09-13   (ISO week 37, Mon 2026-09-07 -> Sun 2026-09-13)
anchor               DRC 2026-09-12 (INSP SitRep N.121, published 2026-09-13)
                     Uganda 2026-07-28 (dashboard frozen 49 days)

Structure = the standard nowcasting decomposition (occurrence intensity x
reporting-delay PMF; NobBS, McGough et al. 2020; chain ladder, baselinenowcast),
applied ANALYTICALLY to a single occurrence week because no reporting triangle
is observable for this outbreak: the INSP report-date cumulative only ever moves
forward and no past date is revised in place, so the n_{t,d} array that NobBS and
the chain ladder require cannot be formed, and realised backfill of an occurrence
week cannot be read off the series.

For horizon k, with cut_k = days after Monday 2026-09-07 of the last DATA day
whose SitRep has been PUBLISHED by horizon_week_ending(k):

    p_k = alpha * [ (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ] + q * H_k ]

    unreported_this_week    = 1 - p_0
    late_report_fraction_+k = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

alpha  = fraction of true occurrences EVER reported (permanent ascertainment),
         IMPORTED from forecasts/underreporting/2026-09-08_full.csv (the newest
         vintage in the repo; seven days stale, hence a wider concentration
         divisor).  Not re-estimated here.
q      = share of ever-reported occurrences that arrive only through database
         harmonisation / batch reconciliation.
H_k    = cumulative harmonisation delivery by horizon k (Dirichlet weekly shares).
F_rout = routine occurrence -> national-report delay CDF (days); a mixture whose
         components are the ascertainment channels actually observed in week 37.
u      = occurrence-day offset in the cohort week (0 = Mon 09-07 ... 6 = Sun
         09-13), weighted by exp(r*u).  The +0.5 day is the double-interval-
         censoring continuity correction (Charniga et al. 2024).  Per Charniga
         et al. the growth tilt is applied ONLY to the occurrence-day weights,
         never jointly with the truncation correction.

Run:  python3 reasoning/2026-09-15_future-underreporting-full_model.py
"""

import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FRAME = json.load(open(os.path.join(HERE, "2026-09-15_future-underreporting-full_frame.json")))

SEED = FRAME["seed"]
N = FRAME["draws"]
FORECAST_DATE = FRAME["forecast_date"]
CURRENT_WEEK_ENDING = FRAME["current_week_ending"]
HORIZON_WEEK_ENDING = FRAME["horizon_week_endings"]
DP = FRAME["delay_params"]

rng = np.random.default_rng(SEED)

# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------

from scipy.special import erf as _erf
from scipy.stats import beta as _beta_dist


def ncdf(x):
    return 0.5 * (1.0 + _erf(np.asarray(x, dtype=float) / math.sqrt(2.0)))


def lognorm_cdf(t, med, s):
    """CDF of a lognormal with the given median and log-sd. t scalar; med, s vectors."""
    t = float(t)
    if t <= 0.0:
        return np.zeros_like(med)
    return ncdf(np.log(t / med) / s)


def beta_from_median_ci(med, lo90, hi90, conc_divisor=1.0):
    """Beta(a, b) with mean = med and a 90% interval as close as possible to
    (lo90, hi90); concentration is then divided by conc_divisor (widening)."""
    lo, hi = 2.0, 5000.0
    target = hi90 - lo90
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        a, b = med * mid, (1.0 - med) * mid
        w = _beta_dist.ppf(0.95, a, b) - _beta_dist.ppf(0.05, a, b)
        if w > target:
            lo = mid
        else:
            hi = mid
    conc = math.sqrt(lo * hi) / conc_divisor
    return med * conc, (1.0 - med) * conc


def draw_median(centre, log_sd, lo, hi, n):
    """Per-draw delay median around `centre` with lognormal jitter, clipped."""
    return np.clip(centre * np.exp(rng.normal(0.0, log_sd, n)), lo, hi)


# ----------------------------------------------------------------------------
# routine delay CDFs
# ----------------------------------------------------------------------------


def make_drc_cases(n):
    """Two components, mirroring the ascertainment channels observed in week 37.

    Living at confirmation (66.9% of week-37 confirmations): onset -> care-seeking
      / removal (Vossler et al. 2022, onset->removal 4.6-6.0 d) + sampling,
      laboratory and national aggregation -> median ~7.0 d.
    Deceased at confirmation / post-mortem swab (33.1% = 170 of 514 week-37
      confirmations): onset -> death (WHO 2026-08-02: median 8 d) + burial alert,
      swab, laboratory, report -> median ~10.8 d with a heavy tail for the bodies
      never swabbed, the peripheral provinces (Bas-Uele, Haut-Uele, Tshopo) and
      now Sud Ubangi, whose index case had left South Kivu on 2026-07-10 and was
      confirmed post-mortem only on 2026-09-10.
    """
    P = DP["DRC_cases"]
    wd = P["w_deceased_at_confirmation"]
    w_dec = rng.beta(wd["mean"] * wd["conc"], (1 - wd["mean"]) * wd["conc"], n)
    L, D = P["living"], P["deceased"]
    m_liv = draw_median(L["median_d"], L["log_sd"], L["clip"][0], L["clip"][1], n)
    s_liv = rng.uniform(*L["s_range"], n)
    m_dec = draw_median(D["median_d"], D["log_sd"], D["clip"][0], D["clip"][1], n)
    s_dec = rng.uniform(*D["s_range"], n)

    def F(t):
        return (1 - w_dec) * lognorm_cdf(t, m_liv, s_liv) + w_dec * lognorm_cdf(t, m_dec, s_dec)

    return F


def make_drc_deaths(n):
    """Three components, indexed by DATE OF DEATH.

    fast   - death of an already-confirmed patient inside a treatment/transit
             centre: appears in the same day's patient-movement table.  Observed
             intra-CTE share of announced deaths, week 37 = 79/249 = 31.7%
             (24.0% in week 36, 36.7% in week 35).  w_fast is set BELOW the
             observed share because many intra-CTE deaths are of patients only
             just confirmed and so inherit the case-confirmation delay.
    medium - community death -> safe-and-dignified-burial alert -> post-mortem
             swab -> laboratory -> report.  INSP's daily "community deaths
             confirmed by swab" is that day's deceased-positive laboratory
             output; the burial pillars clear alerts within the day with only
             ~19-24 files carried over in North Kivu, so ~4 d.
    slow   - deaths never alerted at the time, surfaced by later community-death
             investigation, record review or re-sampling.  Trimmed 0.20 -> 0.19
             on Ituri post-mortem swab coverage 58.6% -> 66.9% and North Kivu
             burial swabbing at 287/296 = 97.0% in week 37.
    """
    P = DP["DRC_deaths"]
    wf, ws = P["w_fast"], P["w_slow"]
    w_fast = rng.beta(wf["mean"] * wf["conc"], (1 - wf["mean"]) * wf["conc"], n)
    w_slow = rng.beta(ws["mean"] * ws["conc"], (1 - ws["mean"]) * ws["conc"], n)
    tot = w_fast + w_slow
    over = tot > 0.85
    if np.any(over):
        scale = 0.85 / tot[over]
        w_fast[over] *= scale
        w_slow[over] *= scale
    w_med = 1.0 - w_fast - w_slow

    def comp(key):
        c = P[key]
        return (draw_median(c["median_d"], c["log_sd"], c["clip"][0], c["clip"][1], n),
                rng.uniform(*c["s_range"], n))

    m_f, s_f = comp("fast")
    m_m, s_m = comp("medium")
    m_s, s_s = comp("slow")

    def F(t):
        return (w_fast * lognorm_cdf(t, m_f, s_f)
                + w_med * lognorm_cdf(t, m_m, s_m)
                + w_slow * lognorm_cdf(t, m_s, s_s))

    return F


def make_uganda(n, key):
    P = DP[key]
    m = draw_median(P["median_d"], P["log_sd"], P["clip"][0], P["clip"][1], n)
    s = rng.uniform(*P["s_range"], n)

    def F(t):
        return lognorm_cdf(t, m, s)

    return F


# ----------------------------------------------------------------------------
# per-series configuration
# ----------------------------------------------------------------------------

SERIES = [("DRC", "cases"), ("DRC", "deaths"), ("Uganda", "cases"), ("Uganda", "deaths")]

ALPHA = FRAME["alpha"]
QB = FRAME["q_batch"]
HS = FRAME["H_weekly_shares"]
GROWTH = FRAME["growth_r_per_day"]


def cdf_at(F, t):
    """Evaluate a mixture CDF at a per-draw time vector t (t may be negative)."""
    t = np.asarray(t, dtype=float)
    if t.ndim == 0:
        return F(float(t))
    uniq = np.unique(t)
    if uniq.size == 1:
        return F(float(uniq[0]))
    out = np.zeros_like(t)
    for v in uniq:
        m = t == v
        full = F(float(v))
        out[m] = full[m] if np.ndim(full) else full
    return out


def marginal_delay_summary(F, label):
    """Report the marginal routine-delay CDF at the literature anchor points."""
    grid = np.arange(0.25, 120.0, 0.25)
    cdf = np.array([float(np.mean(F(t))) for t in grid])
    pdf = np.diff(np.concatenate([[0.0], cdf]))
    mean = float(np.sum(grid * pdf) + (1.0 - cdf[-1]) * 120.0)
    med = float(grid[np.searchsorted(cdf, 0.5)])
    return {
        "label": label,
        "median_d": round(med, 2),
        "mean_d": round(mean, 2),
        "F2": round(float(np.mean(F(2.0))), 3),
        "F7": round(float(np.mean(F(7.0))), 3),
        "F14": round(float(np.mean(F(14.0))), 3),
        "F21": round(float(np.mean(F(21.0))), 3),
        "F28": round(float(np.mean(F(28.0))), 3),
    }


def run_series(country, metric, cut0_drc=5, collect_delay=None):
    key = f"{country}_{metric}"
    n = N

    # --- alpha: permanent ascertainment, imported and widened ----------------
    a = ALPHA[key]
    aa, bb = beta_from_median_ci(a["median"], a["lo90"], a["hi90"], FRAME["alpha_conc_divisor"])
    alpha = rng.beta(aa, bb, n)

    # --- q: batch / harmonisation channel ------------------------------------
    qm, qc = QB[key]
    q = rng.beta(qm * qc, (1 - qm) * qc, n)

    # --- H: cumulative harmonisation delivery --------------------------------
    shares = np.array(HS[key], dtype=float)
    H = rng.dirichlet(shares * HS["conc"], n)          # (n, 5): +1,+2,+3,+4,>+4
    Hcum = np.cumsum(H[:, :4], axis=1)

    # --- routine delay CDF ----------------------------------------------------
    if country == "DRC" and metric == "cases":
        F = make_drc_cases(n)
    elif country == "DRC" and metric == "deaths":
        F = make_drc_deaths(n)
    else:
        F = make_uganda(n, key)
    if collect_delay is not None:
        collect_delay[key] = marginal_delay_summary(F, key)

    # --- cut_0 ----------------------------------------------------------------
    if country == "DRC":
        cut0 = np.full(n, float(cut0_drc))             # 5 = data day Sat 2026-09-12
    else:
        # Uganda's outbreak is closed (WHO SitRep 17: status 'ended') and its
        # dashboard has been frozen 49 days, so the publication channel is itself
        # the dominant uncertainty:
        #   0.35  a re-introduction after a formal end-of-outbreak declaration is
        #         announced nationally the same day               (cut0 = 6)
        #   0.50  it reaches the record only through a lagged bulletin (U{1..5})
        #   0.15  nothing is published inside the cohort week at all (cut0 = 0)
        u = rng.random(n)
        lagged = rng.integers(1, 6, n).astype(float)
        cut0 = np.where(u < 0.35, 6.0, np.where(u < 0.85, lagged, 0.0))

    # --- occurrence-day weights ----------------------------------------------
    rmu, rsd = GROWTH[country]
    r = rng.normal(rmu, rsd, n) if rsd > 0 else np.zeros(n)
    days = np.arange(7)[None, :]                        # 0 = Mon 09-07 ... 6 = Sun 09-13
    w = np.exp(r[:, None] * days)
    w = w / w.sum(axis=1, keepdims=True)

    # --- p_k ------------------------------------------------------------------
    p = np.zeros((n, 5))
    for k in range(5):
        cut = cut0 + 7.0 * k
        Fbar = np.zeros(n)
        for j in range(7):
            Fbar += w[:, j] * cdf_at(F, cut - j + 0.5)
        Hk = np.zeros(n) if k == 0 else Hcum[:, k - 1]
        p[:, k] = alpha * ((1.0 - q) * Fbar + q * Hk)

    p = np.clip(p, 0.0, 1.0)
    p = np.maximum.accumulate(p, axis=1)                # monotone within each draw
    return p


QUANTS = [0.05, 0.25, 0.50, 0.75, 0.95]


def summarise(p):
    unrep = 1.0 - p[:, 0]
    still = 1.0 - p[:, 1:]
    late = p[:, 1:] - p[:, :-1]

    def qs(x):
        lo90, lo50, med, hi50, hi90 = np.quantile(x, QUANTS)
        return dict(median=med, lo50=lo50, hi50=hi50, lo90=lo90, hi90=hi90)

    return {"unreported_this_week": qs(unrep),
            "still": [qs(still[:, k]) for k in range(4)],
            "late": [qs(late[:, k]) for k in range(4)]}


def clip3(v):
    return min(0.995, max(0.005, round(float(v), 3)))


def main():
    global rng
    rows = []
    diag = {}
    delays = {}
    for country, metric in SERIES:
        p = run_series(country, metric, collect_delay=delays)
        s = summarise(p)

        # ---- medians made exactly coherent -----------------------------------
        unrep_med = clip3(s["unreported_this_week"]["median"])
        still_med = [clip3(s["still"][k]["median"]) for k in range(4)]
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

        # ---- diagnostics: implied conditional weekly delay PMF ---------------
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
            "routine_delay_marginal": delays[f"{country}_{metric}"],
        }

    # ---- vintage-comparability counterfactual (separate RNG stream) ----------
    rng = np.random.default_rng(SEED + 1)
    for country, metric in SERIES:
        if country != "DRC":
            continue
        p6 = run_series(country, metric, cut0_drc=6)
        diag[f"{country}_{metric}"]["unreported_this_week_if_cut0_6"] = round(
            float(np.median(1.0 - p6[:, 0])), 3)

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
