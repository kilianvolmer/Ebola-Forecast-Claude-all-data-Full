#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo + Uganda.

forecast_date      : 2026-07-28
current_week_ending: 2026-07-26 (ISO week 30, Mon 2026-07-20 .. Sun 2026-07-26)
anchor_date        : DRC 2026-07-25 (INSP SitRep N deg 72) ; Uganda 2026-07-21
                     (last as-of of the in-repo Uganda dashboard series /
                      last Uganda-specific Africa CDC tabulation in repo)

Target quantity: for the cohort of TRUE cases (resp. deaths) whose occurrence
(symptom onset, resp. date of death) falls in the current week, what fraction
was NOT in that week's report, what fraction arrives as LATE reports in each of
the following four weeks, and what fraction is still missing at +4 weeks (the
bridge to the separately-estimated permanent undercount).

Model (Monte-Carlo over the parameters of a two-channel discrete reporting-delay
mixture; the structure follows the standard nowcasting decomposition of
Hoehle & an der Heiden 2014 / McGough et al. 2020 PLOS Comput Biol "NobBS":
occurrence-time intensity x reporting-delay PMF, here applied analytically to a
single occurrence week rather than fitted to a reporting triangle, because the
in-repo data are national cumulative daily totals with no line list and hence no
observable reporting triangle):

  p_k = alpha_inf * [ (1-q) * E_u[ F_lognorm(cut_k - u + 0.5 ; m, s) ]
                      + q   * H_k ]

  alpha_inf : fraction of true occurrences EVER captured by the official count
              (1 / true-to-reported multiplier)
  q         : share of ultimately-reported occurrences that reach the national
              cumulative count only through episodic database harmonisation
              (the "backlog dump" channel), rather than the routine daily
              alert -> sample -> lab -> SitRep pipeline
  m, s      : median (days) and log-sd of the routine onset -> national-report
              delay (lognormal)
  H_k       : cumulative share of the harmonisation channel delivered by the end
              of week +k (H_0 = 0)
  u         : occurrence day within the week (0 = Mon 2026-07-20 .. 6 = Sun
              2026-07-26), weighted by exp(r*u) for epidemic growth r
  cut_k     : days from Monday of the current week to the end of horizon k
              cut_0 = anchor day index; cut_k = 6 + 7k for k = 1..4

Outputs (fractions of the week's TRUE occurrences):
  unreported_this_week     = 1 - p_0
  late_report_fraction_+k  = p_k - p_{k-1}
  still_unreported_+k      = 1 - p_k

Every parameter is sourced; see the companion reasoning file
reasoning/2026-07-28_future-underreporting-full.md
"""

import csv
import os

import numpy as np
from scipy import stats

SEED = 20260728
N = 400_000
rng = np.random.default_rng(SEED)

FORECAST_DATE = "2026-07-28"
CURRENT_WEEK_ENDING = "2026-07-26"
HORIZON_WEEK_ENDING = {1: "2026-08-02", 2: "2026-08-09", 3: "2026-08-16", 4: "2026-08-23"}
CUTS = {1: 13, 2: 20, 3: 27, 4: 34}  # days from Mon 2026-07-20 to end of week +k

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUTDIR = os.path.join(REPO, "forecasts", "future_underreporting")


def beta_from_mean_conc(mean, conc, size):
    return rng.beta(mean * conc, (1.0 - mean) * conc, size)


def lognorm_cdf(x, median, sigma):
    """P(delay <= x) for a lognormal with the given median and log-sd."""
    x = np.where(x > 0, x, 1e-9)
    return stats.norm.cdf((np.log(x) - np.log(median)) / sigma)


def run_block(cfg):
    """Return dict of per-draw arrays p_0..p_4 for one country x metric."""
    n = N
    # --- ultimate ascertainment -------------------------------------------
    if cfg["alpha_kind"] == "multiplier":
        M = rng.lognormal(np.log(cfg["mult_median"]), cfg["mult_logsd"], n)
        M = np.clip(M, cfg["mult_lo"], cfg["mult_hi"])
        alpha = 1.0 / M
    else:
        alpha = beta_from_mean_conc(cfg["alpha_mean"], cfg["alpha_conc"], n)
    alpha = np.clip(alpha, 0.02, 0.98)

    # --- harmonisation-channel share --------------------------------------
    q = beta_from_mean_conc(cfg["q_mean"], cfg["q_conc"], n)

    # --- routine delay ----------------------------------------------------
    m = rng.lognormal(np.log(cfg["m_median"]), cfg["m_logsd"], n)
    m = np.clip(m, cfg["m_lo"], cfg["m_hi"])
    s = rng.uniform(cfg["s_lo"], cfg["s_hi"], n)

    # --- harmonisation weekly PMF (weeks +1..+4, +5 or later) -------------
    hp = np.asarray(cfg["harm_pmf"], dtype=float)
    D = rng.dirichlet(cfg["harm_conc"] * hp, n)          # (n,5)
    H = np.cumsum(D[:, :4], axis=1)                       # H_1..H_4

    # --- occurrence-day weights -------------------------------------------
    r = rng.normal(cfg["growth_r"], cfg["growth_sd"], n)[:, None]
    u = np.arange(7)[None, :]
    w = np.exp(r * u)
    w = w / w.sum(axis=1, keepdims=True)                  # (n,7)

    # --- horizon-0 cutoff (anchor day index within the week) --------------
    cut0 = rng.choice(cfg["cut0_choices"], size=n, p=cfg["cut0_probs"]).astype(float)

    p = {}
    for k, cut in [(0, cut0)] + [(kk, float(CUTS[kk])) for kk in (1, 2, 3, 4)]:
        cutarr = cut if np.ndim(cut) else np.full(n, cut)
        arg = cutarr[:, None] - u + 0.5                   # (n,7)
        Frout = lognorm_cdf(arg, m[:, None], s[:, None])
        Frout = np.where(arg > 0, Frout, 0.0)
        routine = (w * Frout).sum(axis=1)
        harm = np.zeros(n) if k == 0 else H[:, k - 1]
        p[k] = np.clip(alpha * ((1.0 - q) * routine + q * harm), 0.0, 1.0)

    # enforce monotonicity in k draw-wise (guaranteed analytically, guard anyway)
    for k in (1, 2, 3, 4):
        p[k] = np.maximum(p[k], p[k - 1])

    p["_alpha"] = alpha
    p["_q"] = q
    p["_m"] = m
    return p


QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def qtl(x):
    lo90, lo50, med, hi50, hi90 = np.quantile(x, QS)
    return dict(median=med, lo50=lo50, hi50=hi50, lo90=lo90, hi90=hi90)


# ---------------------------------------------------------------------------
# Parameterisation.  Sources are documented in the reasoning file.
# ---------------------------------------------------------------------------
CONFIGS = {
    ("DRC", "cases"): dict(
        alpha_kind="multiplier",
        # ultimate ascertainment = the separately-estimated PERMANENT undercount,
        # forecasts/underreporting/2026-07-28_full.csv (same anchor 2026-07-25):
        # DRC cases underreporting_factor 2.62 (90% 1.97-3.53), consistent with
        # WHO's stated 2-4x true-to-official (STAT/AP 2026-07-22) and the WHO DG's
        # "more than double" (Al Jazeera 2026-07-25)
        mult_median=2.62, mult_logsd=0.19, mult_lo=1.50, mult_hi=5.0,
        # 22 Jul 2026 INSP harmonisation dump: +369 cases on a 5-week
        # consolidated base of 1728+369=2097 -> q ~ 0.176 (0.16-0.21 for 4-6wk)
        q_mean=0.18, q_conc=40,
        # NEJM 2019 DRC EVD: alert-of-onset -> official report as confirmed case
        # median 6.0 d (IQR 3-9); 2026: 16 labs but >4-day waits reported
        m_median=6.5, m_logsd=0.22, m_lo=3.5, m_hi=13.0,
        s_lo=0.65, s_hi=1.10,
        # next national harmonisation expected ~4-6 wk after 22 Jul
        harm_pmf=(0.08, 0.18, 0.24, 0.22, 0.28), harm_conc=14,
        growth_r=0.02, growth_sd=0.015,
        cut0_choices=[5], cut0_probs=[1.0],
    ),
    ("DRC", "deaths"): dict(
        alpha_kind="multiplier",
        # DRC deaths underreporting_factor 1.68 (90% 1.39-2.15), same source
        mult_median=1.68, mult_logsd=0.14, mult_lo=1.10, mult_hi=3.2,
        # 22 Jul dump: +236 deaths on 841+236=1077 (5-week base) -> 0.219
        q_mean=0.22, q_conc=40,
        # INSP footnote (from 25 May): deaths among confirmed cases under-counted
        # because diagnostic confirmation is late; ~2/3 of deaths in community
        m_median=8.5, m_logsd=0.25, m_lo=4.5, m_hi=18.0,
        s_lo=0.65, s_hi=1.15,
        harm_pmf=(0.07, 0.16, 0.23, 0.22, 0.32), harm_conc=14,
        growth_r=0.02, growth_sd=0.015,
        cut0_choices=[5], cut0_probs=[1.0],
    ),
    ("Uganda", "cases"): dict(
        alpha_kind="beta",
        # Uganda cases reporting_rate 0.775 (90% 0.566-0.896), same source file
        alpha_mean=0.775, alpha_conc=16,
        q_mean=0.10, q_conc=40,
        # truck-driver case: onset 15 Jun, isolated 20 Jun, confirmed 21 Jun
        # (6 d); <24 h lab turnaround at Bwera/Arua mobile labs
        m_median=6.0, m_logsd=0.35, m_lo=2.5, m_hi=16.0,
        s_lo=0.60, s_hi=1.10,
        harm_pmf=(0.45, 0.30, 0.13, 0.07, 0.05), harm_conc=14,
        growth_r=0.0, growth_sd=0.010,
        # evidence frozen at 21 Jul (day 1) but a confirmed case would enter the
        # public record within ~1-2 d of confirmation -> cutoff uniform on 1..5
        cut0_choices=[1, 2, 3, 4, 5], cut0_probs=[0.2] * 5,
    ),
    ("Uganda", "deaths"): dict(
        alpha_kind="beta",
        # Uganda deaths reporting_rate 0.886 (90% 0.753-0.954), same source file
        alpha_mean=0.886, alpha_conc=26,
        q_mean=0.12, q_conc=40,
        m_median=8.0, m_logsd=0.38, m_lo=3.0, m_hi=20.0,
        s_lo=0.60, s_hi=1.15,
        harm_pmf=(0.40, 0.30, 0.15, 0.09, 0.06), harm_conc=14,
        growth_r=0.0, growth_sd=0.010,
        cut0_choices=[1, 2, 3, 4, 5], cut0_probs=[0.2] * 5,
    ),
}

ANCHOR = {"DRC": "2026-07-25", "Uganda": "2026-07-21"}


def main():
    rows = []
    diag = []
    for (country, metric), cfg in CONFIGS.items():
        p = run_block(cfg)
        still = {k: 1.0 - p[k] for k in range(5)}          # still[0] == unreported_this_week
        Q = {k: qtl(still[k]) for k in range(5)}

        # medians of a draw-wise monotone family are monotone -> coherent by
        # construction; increments of the medians define the median late shares
        med_still = [Q[k]["median"] for k in range(5)]

        anchor = ANCHOR[country]

        def add(quantity, horizon, hwe, d):
            rows.append(dict(
                forecast_date=FORECAST_DATE, anchor_date=anchor,
                current_week_ending=CURRENT_WEEK_ENDING, country=country,
                metric=metric, quantity=quantity, horizon=horizon,
                horizon_week_ending=hwe,
                median=round(d["median"], 3), lo50=round(d["lo50"], 3),
                hi50=round(d["hi50"], 3), lo90=round(d["lo90"], 3),
                hi90=round(d["hi90"], 3)))

        add("unreported_this_week", "0", CURRENT_WEEK_ENDING, Q[0])

        for k in (1, 2, 3, 4):
            inc = still[k - 1] - still[k]                   # = p_k - p_{k-1}
            d = qtl(inc)
            d["median"] = med_still[k - 1] - med_still[k]   # coherence
            # keep the interval ordered around the substituted median
            d["lo50"] = min(d["lo50"], d["median"])
            d["hi50"] = max(d["hi50"], d["median"])
            d["lo90"] = min(d["lo90"], d["lo50"])
            d["hi90"] = max(d["hi90"], d["hi50"])
            add("late_report_fraction", f"+{k}", HORIZON_WEEK_ENDING[k], d)

        for k in (1, 2, 3, 4):
            add("still_unreported_fraction", f"+{k}", HORIZON_WEEK_ENDING[k], Q[k])

        diag.append((country, metric,
                     np.median(p["_alpha"]), np.median(p["_q"]), np.median(p["_m"]),
                     med_still[0], med_still[4]))

    # keep every reported fraction strictly inside (0,1)
    for r in rows:
        for c in ("median", "lo50", "hi50", "lo90", "hi90"):
            r[c] = round(min(max(r[c], 0.005), 0.995), 3)

    # rounding can break coherence at the 3rd dp -> repair on the rounded values
    out = []
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            blk = [r for r in rows if r["country"] == country and r["metric"] == metric]
            u0 = [r for r in blk if r["quantity"] == "unreported_this_week"][0]["median"]
            lates = [r for r in blk if r["quantity"] == "late_report_fraction"]
            stills = [r for r in blk if r["quantity"] == "still_unreported_fraction"]
            run = u0
            for k in range(4):
                run = round(run - lates[k]["median"], 3)
                stills[k]["median"] = run
                stills[k]["lo50"] = min(stills[k]["lo50"], run)
                stills[k]["hi50"] = max(stills[k]["hi50"], run)
                stills[k]["lo90"] = min(stills[k]["lo90"], stills[k]["lo50"])
                stills[k]["hi90"] = max(stills[k]["hi90"], stills[k]["hi50"])
            out.extend(blk)

    os.makedirs(OUTDIR, exist_ok=True)
    path = os.path.join(OUTDIR, f"{FORECAST_DATE}_full.csv")
    n = 2
    while os.path.exists(path):
        path = os.path.join(OUTDIR, f"{FORECAST_DATE}_full_v{n}.csv")
        n += 1
    cols = ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
            "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
            "lo90", "hi90"]
    with open(path, "w", newline="") as f:
        wtr = csv.DictWriter(f, fieldnames=cols)
        wtr.writeheader()
        for r in out:
            wtr.writerow({c: (f"{r[c]:.3f}" if c in ("median", "lo50", "hi50", "lo90", "hi90")
                              else r[c]) for c in cols})
    print("wrote", path, len(out), "rows")

    print("\n country  metric  alpha_inf  q     m(d)   unrep_wk0  still_+4")
    for c, mt, a, q, m, s0, s4 in diag:
        print(f" {c:8s} {mt:6s} {a:8.3f} {q:5.3f} {m:6.2f} {s0:9.3f} {s4:8.3f}")
    return path, out


if __name__ == "__main__":
    main()
