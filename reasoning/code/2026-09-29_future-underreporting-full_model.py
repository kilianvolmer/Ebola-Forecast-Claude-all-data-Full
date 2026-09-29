#!/usr/bin/env python3
"""
DRC late-reporting (backfill) nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak.

forecast_date         2026-09-29
current_week_ending   2026-09-27   (ISO week 2026-W39, Mon 09-21 -> Sun 09-27)
anchor_date           2026-09-26   (8,067 confirmed cases / 3,901 confirmed deaths)

WHAT IS ESTIMATED -------------------------------------------------------------
For the cohort of DRC cases with symptom ONSET (and deaths with DATE OF DEATH)
inside 2026-W39 *that will eventually be reported as confirmed*:

  unreported_this_week (h 0)  = 1 - p_0
  late_report_fraction  (+k)  = p_k - p_{k-1}
  still_unreported      (+k)  = 1 - p_k

where p_k is the share of that cohort already in the national totals published
by horizon_week_ending +k.  The DENOMINATOR IS THE EVENTUALLY-REPORTED COHORT:
occurrences that are never reported are excluded here and are the subject of the
separate permanent-underreporting task.  p_k therefore tends to 1, not to an
ascertainment ceiling.  (This is the one structural difference from the
2026-09-22 vintage, whose fractions were of TRUE occurrences and were multiplied
by an imported ascertainment ceiling alpha; see the reasoning note, section 8.)

ESTIMATOR ---------------------------------------------------------------------
  p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * H_k

  u        occurrence day inside the cohort week, 0 = Mon 2026-09-21 .. 6 = Sun
           2026-09-27, weighted by exp(r*u)
  cut_k    5 + 7k days after the cohort Monday.  cut_0 = 5 is the SitRep data day
           Saturday 2026-09-26, published Sunday 2026-09-27 = current_week_ending
           (INSP publishes the SitRep for data day D on D+1).  cut_1..cut_4 are
           the data days 10-03, 10-10, 10-17, 10-24, published on 10-04, 10-11,
           10-18, 10-25 = the horizon week-endings.
  +0.5     double-interval-censoring continuity correction (Park/Charniga et al.)
  F_routine  occurrence -> appearance in the national cumulative, as a mixture
           over the ascertainment channels actually observed in week 39
  q, H_k   the discrete national harmonisation / batch-reconciliation channel:
           share q of the eventually-reported cohort reaches the national total
           only through DHIS2 cleaning and provincial reconciliation, delivered
           in weekly lumps H (Dirichlet over +1,+2,+3,+4,>+4).

All fractions are computed per Monte-Carlo draw, so the coherence identities
hold exactly on every draw and the reported quantiles are read off the joint
distribution.
"""
import csv
import datetime as dt
import json
import os

import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
TAG = "2026-09-29_future-underreporting-full"
FRAME = os.path.join(ROOT, "reasoning", "code", TAG + "_frame.json")
DIAG = os.path.join(ROOT, "reasoning", "code", TAG + "_diagnostics.json")
CSV_OUT = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-09-29_full.csv")

N = 400_000
SEED = 20260929
CUT0 = 5                      # days after the cohort Monday; see docstring
NU = 7                        # occurrence days in the cohort week

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]


# ----------------------------------------------------------------- parameters
# Every judgement call below is a named parameter with its evidence.  "in-repo"
# means data/processed/DRC_numerical_data_daily.csv, data/spread-summaries/,
# data/context-summaries/ (all INSP / WHO / Africa CDC), read through
# reasoning/2026-09-29_future-underreporting-full_frame.py.
PARAMS = {
 # ---- cases: composition of the week's confirmations -------------------------
 "w_pm_mean": (0.305, "Deceased-at-confirmation share of new confirmations "
               "(community post-mortem swabs).  In-repo W39 Mon-Sat 105/334 = 0.314, "
               "W38 136/475 = 0.286, W37 193/572 = 0.337.  Centred between them."),
 "w_pm_conc": (30, "Beta concentration; +/- ~0.08 at 90%, spanning the three observed weeks."),

 # ---- cases: living-at-confirmation channel ----------------------------------
 "m_live_med": (4.6, "Median days symptom onset -> specimen collection for cases alive at "
                "confirmation.  Anchor: NEJM 2026 (NEJMc2608070) reports, for 129 DRC "
                "patients who tested positive and had both dates recorded, a MEDIAN "
                "onset->sample delay of 4.8 d (95% CrI 3.5-7.8) and a mean of 7.4 d "
                "(5.3-13.5).  That sample mixes in some post-mortem confirmations, which "
                "are modelled separately here, so the living-only median is centred a "
                "little below 4.8."),
 "m_live_logsd": (0.19, "Lognormal spread of the drawn median, giving a 90% range of about "
                  "3.4-6.3 d, i.e. roughly the NEJM credible interval on the median."),
 "m_live_clip": ((3.0, 7.8), "Hard clip on the drawn median, at the NEJM credible-interval "
                 "upper limit."),
 "s_live_lo": (0.72, "Lower bound on the within-channel lognormal sdlog.  NEJM mean/median "
               "= 7.4/4.8 implies sdlog = sqrt(2 ln(7.4/4.8)) = 0.93 for the pooled sample; "
               "splitting out the post-mortem cases leaves the living channel tighter."),
 "s_live_hi": (1.05, "Upper bound: keeps draws in which the living channel is as dispersed "
               "as the pooled NEJM sample or more, for the peripheral provinces where INSP "
               "reports weak upward data flow."),

 # ---- cases: sample -> appearance in the national cumulative -----------------
 "m_lab_lo": (0.6, "Median days from specimen collection to the day the result enters the "
              "national cumulative.  In-repo identity check: on every one of the seven "
              "cohort-period data days for which INSP publishes both, the daily rise in "
              "national cumulative confirmed cases EQUALS the number of samples testing "
              "positive that same day (19, 20, 21, 23, 24, 25, 26 Sep: 58, 61, 40, 70, 56, "
              "43, 78).  The national series is a laboratory-RESULT-date series, so this "
              "step is only collection -> receipt/analysis, with no aggregation lag."),
 "m_lab_hi": (1.9, "Upper bound: 26 active laboratories and >4,700 samples/day of capacity "
              "(WHO, 20 Sep 2026) against ~420-475 samples/day actually analysed, so no "
              "queue; but transport from Kilo, Nia-Nia, Mandima, Fataki and Damas is "
              "explicitly constrained (INSP, 22-26 Sep: insufficient means of transport for "
              "the burial and IPC teams of those zones)."),
 "s_lab": ((0.50, 0.95), "sdlog range for the collection->result step."),

 # ---- cases: deceased-at-confirmation channel --------------------------------
 "m_onsetdeath": ((7.2, 9.6), "Median days symptom onset -> death.  WHO (in-repo, 2 Aug 2026, "
                  "on 1,052 deaths analysed): median interval of 8 days, almost half of "
                  "deaths in the first week of illness.  Pooled literature estimate in-repo "
                  "(data/web_research/flexible_summary.json): 9.3 d (95% CI 8.5-10.1)."),
 "s_onsetdeath": ((0.45, 0.75), "sdlog for onset->death."),

 # ---- shared channel: death -> post-mortem confirmation ----------------------
 # This is ONE physical channel and is drawn ONCE, then used both as the tail of
 # the case post-mortem channel and as the community component of the death delay.
 "m_death_pm": ((1.5, 3.4), "Median days from a community death to the post-mortem swab "
                "result entering the national totals.  In-repo: burial pillars clear most "
                "alerts within the day but carry some over (Ituri 24 Sep: 72 safe-burial "
                "alerts INCLUDING 11 CARRIED OVER from the previous day; 54 burials done, "
                "52 bodies swabbed, 9 swab failures), 19 of Ituri's 104 death alerts left "
                "unswabbed on 22 Sep (18.3%), 4 swab failures at Beni on 25 Sep after the "
                "Katula cemetery incident, and samples are 'received and analysed' the same "
                "day.  Centred on ~2.4 d."),
 "s_death_pm": ((0.65, 1.05), "sdlog for death -> post-mortem confirmation."),

 # ---- deaths: intra-treatment-centre channel ---------------------------------
 "w_cte_mean": (0.36, "Share of the week's deaths occurring inside a treatment centre.  "
                "In-repo W39 Mon-Sat 64/169 = 0.379, W38 86/222 = 0.387, W37 0.320 (WHO's "
                "own weekly split gives 0.320 for W37 and 0.250 for W36 - a rising trend).  "
                "Set a little below the two most recent weeks because some intra-CTE deaths "
                "are of patients confirmed only at or after death and so inherit the "
                "post-mortem confirmation step."),
 "w_cte_conc": (25, "Beta concentration."),
 "m_cte": ((0.35, 1.00), "Median days from an intra-treatment-centre death to the national "
           "total.  INSP's SitRep for data day D lists the confirmed deaths OF THAT DAY, and "
           "the daily series is indexed by data day, so this is essentially same-day to "
           "next-day reporting."),
 "s_cte": ((0.50, 0.95), "sdlog for the intra-CTE channel."),

 # ---- the national harmonisation / batch channel -----------------------------
 "q_cases_mean": (0.11, "Share of eventually-reported W39 CASES that reach the national "
                  "total only through DHIS2 cleaning / provincial reconciliation rather than "
                  "the routine laboratory channel.  Upper anchor: WHO quantified the one "
                  "large reconciliation week of this outbreak (week to 26 Jul 2026) at 272 "
                  "of 839 added cases = 32.4% from retrospective batch reporting; that was "
                  "an exceptional dump and has not recurred (largest W39 daily rise is 78 "
                  "cases against a 2026-08-01..09-26 mean of 76.8 and sd 15.5).  Since "
                  "mid-August the visible retrospective additions are single cases (Tshopo "
                  "+1 on 19 Aug, Haut-Uele +1 on 22 Aug).  Held well below the dump-week "
                  "share but above zero because reconciliation is periodic (WHO DON, 26 Aug "
                  "2026: 'periodic data backlog reconciliation')."),
 "q_cases_conc": (28, "Beta concentration; 90% range about 0.06-0.17."),
 "q_deaths_mean": (0.155, "Same channel for DEATHS, set higher than for cases.  WHO's "
                   "reconciliation week split 174 of 470 added deaths = 37.0% against 32.4% "
                   "of cases; in-repo INSP shows repeated retrospective DEATH corrections "
                   "(Katwa +14 and Butembo +2 deaths on 2 Aug, Haut-Uele 30 -> 34 on 2 Aug, "
                   "North Kivu +11 on 27 Jul) and an Ituri block of treatment-centre deaths "
                   "carried as 'to be allocated' by health zone (130 on 18 Aug rising to 408 "
                   "on 8 Sep), a direct indicator that provincial death registers lag."),
 "q_deaths_conc": (25, "Beta concentration."),
 "H_cases": ([0.26, 0.25, 0.17, 0.12, 0.20],
             "Dirichlet mean of the harmonisation delivery over (+1, +2, +3, +4, >+4).  "
             "Front-loaded because there is no laboratory queue to drain, but a fifth of the "
             "batch mass sits beyond four weeks for the zones that transmit irregularly "
             "(INSP 25 Sep: only three of Haut-Uele's seven health zones transmit their "
             "reports regularly; Ituri's community-engagement reporting covered 9-10 of 28 "
             "health zones all week; Avakubi point of control closed for insecurity 23-26 Sep)."),
 "H_cases_conc": (14, "Dirichlet concentration multiplier."),
 "H_deaths": ([0.22, 0.23, 0.18, 0.13, 0.24],
              "As above but slower: retrospective death ATTRIBUTION (community deaths never "
              "alerted at the time, provincial death registers, the 'to be allocated' block) "
              "is intrinsically slower than case confirmation."),
 "H_deaths_conc": (13, "Dirichlet concentration multiplier."),

 # ---- occurrence-day tilt inside the cohort week -----------------------------
 "r_mean": (-0.010, "Daily log-growth of occurrences inside the cohort week, ~ -6.8%/week.  "
            "In-repo reported volumes: W37 572 cases / 284 deaths, W38 475 / 222, W39 "
            "7-day-equivalent 380 / 198 (Sunday shares 0.1212 / 0.1452, means of the five "
            "full weeks ending 2026-08-16..2026-09-20), i.e. -17.0% and -21.8% then -20.0% "
            "and -10.9%.  Those are report-date declines of a convolved series; WHO's 21-day "
            "comparison to 6 Sep was milder (-5.3% cases, -9.9% deaths).  Centred between "
            "them and conservatively close to flat, because the tilt only reweights the "
            "seven occurrence days."),
 "r_sd": (0.020, "Daily sd, i.e. +/- ~14%/week at one sd - comfortably spans renewed growth."),

 # ---- system-wide timeliness regime ------------------------------------------
 "regime_logsd": (0.14, "A single multiplicative factor applied to every REPORTING-side "
                  "delay median (onset->specimen, specimen->result, death->post-mortem "
                  "result, intra-CTE death->report), not to the biological onset->death "
                  "interval.  It prices the fact that the delay distribution here is "
                  "CONSTRUCTED from the observed ascertainment channels rather than fitted "
                  "to a reporting triangle, which this outbreak does not publish, and that "
                  "the individual-level anchor (NEJM, 129 patients) is an EARLY-PHASE "
                  "measurement.  The two forces since then point in opposite directions: 26 "
                  "laboratories with ~10x headroom and rising throughput (292 samples "
                  "analysed on 19 Sep to 422-474 on 23-26 Sep) shorten it, while expansion "
                  "into Haut-Uele, Tshopo, Bas-Uele and Sud Ubangi, where INSP reports weak "
                  "DHIS2 alert entry and irregular transmission of reports, lengthens it."),
 "regime_clip": ((0.70, 1.45), "Hard clip on the regime factor."),
}


def val(k):
    return PARAMS[k][0]


# ----------------------------------------------------------------- utilities
def lognorm_cdf(x, med, s):
    """P(LN(log med, s) <= x), x may be <= 0."""
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(np.broadcast_arrays(x, med)[0], dtype=float)
    pos = x > 0
    z = np.zeros_like(out)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(pos, np.log(np.where(pos, x, 1.0) / med) / s, -np.inf)
    out = 0.5 * (1.0 + np_erf(z / np.sqrt(2.0)))
    return np.where(pos, out, 0.0)


def np_erf(x):
    # vectorised erf without scipy (Abramowitz & Stegun 7.1.26, |eps| < 1.5e-7)
    sign = np.sign(x)
    x = np.abs(x)
    t = 1.0 / (1.0 + 0.3275911 * x)
    y = 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t
                - 0.284496736) * t + 0.254829592) * t * np.exp(-x * x)
    return sign * y


def fenton_wilkinson(med1, s1, med2, s2):
    """Approximate the sum of two independent lognormals by a lognormal, matching
    the first two moments (Fenton-Wilkinson).  Used for onset->sample + sample->
    result, and onset->death + death->post-mortem-confirmation."""
    m1, m2 = np.log(med1), np.log(med2)
    e = np.exp(m1 + s1 ** 2 / 2) + np.exp(m2 + s2 ** 2 / 2)
    v = ((np.exp(s1 ** 2) - 1) * np.exp(2 * m1 + s1 ** 2)
         + (np.exp(s2 ** 2) - 1) * np.exp(2 * m2 + s2 ** 2))
    s2_ = np.log1p(v / e ** 2)
    mu = np.log(e) - s2_ / 2
    return np.exp(mu), np.sqrt(s2_)          # (median, sdlog)


def beta_from_mean_conc(rng, mean, conc, n):
    return rng.beta(mean * conc, (1 - mean) * conc, size=n)


def main():
    frame = json.load(open(FRAME))
    rng = np.random.default_rng(SEED)

    # ---------------- draws ---------------------------------------------------
    w_pm = beta_from_mean_conc(rng, val("w_pm_mean"), val("w_pm_conc"), N)
    lo, hi = val("m_live_clip")
    m_live = np.clip(np.exp(np.log(val("m_live_med")) + val("m_live_logsd") * rng.standard_normal(N)),
                     lo, hi)
    s_live = rng.uniform(val("s_live_lo"), val("s_live_hi"), N)
    m_lab = rng.uniform(val("m_lab_lo"), val("m_lab_hi"), N)
    s_lab = rng.uniform(*val("s_lab"), N)
    m_od = rng.uniform(*val("m_onsetdeath"), N)
    s_od = rng.uniform(*val("s_onsetdeath"), N)
    # shared physical channel: community death -> post-mortem confirmation
    m_dpm = rng.uniform(*val("m_death_pm"), N)
    s_dpm = rng.uniform(*val("s_death_pm"), N)

    w_cte = beta_from_mean_conc(rng, val("w_cte_mean"), val("w_cte_conc"), N)
    m_cte = rng.uniform(*val("m_cte"), N)
    s_cte = rng.uniform(*val("s_cte"), N)

    q_c = beta_from_mean_conc(rng, val("q_cases_mean"), val("q_cases_conc"), N)
    q_d = beta_from_mean_conc(rng, val("q_deaths_mean"), val("q_deaths_conc"), N)
    H_c = rng.dirichlet(np.array(val("H_cases")) * val("H_cases_conc"), size=N)
    H_d = rng.dirichlet(np.array(val("H_deaths")) * val("H_deaths_conc"), size=N)

    r = val("r_mean") + val("r_sd") * rng.standard_normal(N)

    rlo, rhi = val("regime_clip")
    regime = np.clip(np.exp(val("regime_logsd") * rng.standard_normal(N)), rlo, rhi)
    m_live = m_live * regime
    m_lab = m_lab * regime
    m_dpm = m_dpm * regime
    m_cte = m_cte * regime

    # ---------------- composite routine delay distributions -------------------
    # cases, living at confirmation:  onset -> sample -> result
    mA, sA = fenton_wilkinson(m_live, s_live, m_lab, s_lab)
    # cases, deceased at confirmation: onset -> death -> post-mortem result
    mB, sB = fenton_wilkinson(m_od, s_od, m_dpm, s_dpm)

    # occurrence-day weights inside the cohort week
    u = np.arange(NU)[None, :]                       # 0 = Mon .. 6 = Sun
    W = np.exp(r[:, None] * u)
    W = W / W.sum(axis=1, keepdims=True)

    def p_routine(meds, sds, weights, k):
        """E_u[F_routine(cut_k - u + 0.5)] for a mixture of lognormal components."""
        avail = (CUT0 + 7 * k) - u + 0.5             # (1, NU) days available
        tot = np.zeros((N, NU))
        for med, sd, w in zip(meds, sds, weights):
            tot += w[:, None] * lognorm_cdf(np.broadcast_to(avail, (N, NU)),
                                            med[:, None], sd[:, None])
        return (tot * W).sum(axis=1)

    pc, pd = {}, {}
    for k in range(5):
        Fc = p_routine([mA, mB], [sA, sB], [1 - w_pm, w_pm], k)
        Fd = p_routine([m_cte, m_dpm], [s_cte, s_dpm], [w_cte, 1 - w_cte], k)
        Hc = np.zeros(N) if k == 0 else H_c[:, :k].sum(axis=1)
        Hd = np.zeros(N) if k == 0 else H_d[:, :k].sum(axis=1)
        pc[k] = (1 - q_c) * Fc + q_c * Hc
        pd[k] = (1 - q_d) * Fd + q_d * Hd

    # ---------------- deliverable quantities, per draw ------------------------
    out = {}
    for metric, p in (("cases", pc), ("deaths", pd)):
        unrep = 1.0 - p[0]
        late = {k: p[k] - p[k - 1] for k in range(1, 5)}
        still = {k: 1.0 - p[k] for k in range(1, 5)}
        # coherence on every draw
        assert np.allclose(unrep, sum(late.values()) + still[4], atol=1e-10)
        for k in range(1, 5):
            assert np.allclose(still[k], unrep - sum(late[j] for j in range(1, k + 1)),
                               atol=1e-10)
            assert np.all(still[k] <= unrep + 1e-12)
        out[metric] = {"p": p, "unreported_this_week": unrep,
                       "late_report_fraction": late, "still_unreported_fraction": still}

    # ---------------- CSV -----------------------------------------------------
    def qrow(sample):
        qs = np.percentile(sample, QLEVELS)
        qs = np.clip(qs, 0.0, 1.0)
        qs = np.maximum.accumulate(qs)               # numerical safety
        return [f"{v:.3f}" for v in qs]

    cwe = dt.date.fromisoformat(frame["current_week_ending"])
    rows = []
    for metric in ("cases", "deaths"):
        o = out[metric]
        rows.append([frame["forecast_date"], frame["anchor_date"], frame["current_week_ending"],
                     "DRC", metric, "unreported_this_week", "0",
                     frame["current_week_ending"]] + qrow(o["unreported_this_week"]))
        for qty in ("late_report_fraction", "still_unreported_fraction"):
            for k in range(1, 5):
                hwe = (cwe + dt.timedelta(days=7 * k)).isoformat()
                rows.append([frame["forecast_date"], frame["anchor_date"],
                             frame["current_week_ending"], "DRC", metric, qty,
                             f"+{k}", hwe] + qrow(o[qty][k]))

    os.makedirs(os.path.dirname(CSV_OUT), exist_ok=True)
    with open(CSV_OUT, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(HEADER)
        w.writerows(rows)
    print("wrote", CSV_OUT, len(rows), "rows")

    # ---------------- diagnostics --------------------------------------------
    def summ(x):
        return {"median": float(np.median(x)),
                "lo90": float(np.percentile(x, 5)), "hi90": float(np.percentile(x, 95))}

    diag = {
        "n_draws": N, "seed": SEED, "cut0_days_after_cohort_monday": CUT0,
        "frame": {k: frame[k] for k in ("forecast_date", "anchor_date", "anchor",
                                        "current_week_ending", "iso_week",
                                        "horizon_week_endings")},
        "parameters": {k: {"value": v[0], "justification": v[1]} for k, v in PARAMS.items()},
        "p_k": {m: {str(k): summ(out[m]["p"][k]) for k in range(5)} for m in ("cases", "deaths")},
        "weekly_delay_pmf_median": {
            m: {"lag0": float(np.median(out[m]["p"][0]))} |
               {f"+{k}": float(np.median(out[m]["p"][k] - out[m]["p"][k - 1])) for k in range(1, 5)} |
               {">+4": float(np.median(1 - out[m]["p"][4]))}
            for m in ("cases", "deaths")},
        "marginal_routine_delay": {},
        "deliverable_medians": {
            m: {"unreported_this_week": float(np.median(out[m]["unreported_this_week"]))} |
               {f"late_+{k}": float(np.median(out[m]["late_report_fraction"][k])) for k in range(1, 5)} |
               {f"still_+{k}": float(np.median(out[m]["still_unreported_fraction"][k])) for k in range(1, 5)}
            for m in ("cases", "deaths")},
    }

    # marginal routine delay CDFs, and the NEJM calibration check
    grid = [0.5, 1.5, 2.5, 3.5, 5.5, 7.5, 10.5, 14.5, 21.5, 28.5]
    for metric, comps in (("cases", ([mA, mB], [sA, sB], [1 - w_pm, w_pm])),
                          ("deaths", ([m_cte, m_dpm], [s_cte, s_dpm], [w_cte, 1 - w_cte]))):
        meds, sds, ws = comps
        cdf = {}
        for x in grid:
            tot = np.zeros(N)
            for med, sd, w in zip(meds, sds, ws):
                tot += w * lognorm_cdf(np.full(N, x), med, sd)
            cdf[f"F({x})"] = float(np.median(tot))
        # marginal mean and median of the routine delay mixture
        mean = np.zeros(N)
        for med, sd, w in zip(meds, sds, ws):
            mean += w * med * np.exp(sd ** 2 / 2)
        lo_, hi_ = 0.05, 80.0
        for _ in range(60):
            mid = 0.5 * (lo_ + hi_)
            tot = np.zeros(N)
            for med, sd, w in zip(meds, sds, ws):
                tot += w * lognorm_cdf(np.full(N, mid), med, sd)
            lo_, hi_ = (mid, hi_) if np.median(tot) < 0.5 else (lo_, mid)
        cdf["median_days"] = round(0.5 * (lo_ + hi_), 2)
        cdf["mean_days"] = round(float(np.median(mean)), 2)
        diag["marginal_routine_delay"][metric] = cdf

    # implied mixture median of onset -> SPECIMEN COLLECTION for cases, to compare
    # with the NEJM anchor (median 4.8 d, 95% CrI 3.5-7.8)
    mB_coll, sB_coll = fenton_wilkinson(m_od, s_od, m_dpm * 0.55, s_dpm)
    lo_, hi_ = 0.1, 40.0
    for _ in range(60):
        mid = 0.5 * (lo_ + hi_)
        f = np.median((1 - w_pm) * lognorm_cdf(np.full(N, mid), m_live, s_live)
                      + w_pm * lognorm_cdf(np.full(N, mid), mB_coll, sB_coll))
        lo_, hi_ = (mid, hi_) if f < 0.5 else (lo_, mid)
    diag["nejm_calibration"] = {
        "model_implied_median_onset_to_specimen_days": round(0.5 * (lo_ + hi_), 2),
        "nejm_median_days": 4.8, "nejm_95CrI": [3.5, 7.8],
        "note": ("Model-implied median of onset -> specimen collection over BOTH case "
                 "channels (the post-mortem channel's collection step taken as 55% of the "
                 "death -> result delay).  It must sit inside the NEJM credible interval on "
                 "the median for the constructed delay to be consistent with the only "
                 "individual-level delay measurement available for this outbreak.")}

    json.dump(diag, open(DIAG, "w"), indent=1)
    print("wrote", DIAG)
    print(json.dumps(diag["deliverable_medians"], indent=1))
    print("p_k medians:", {m: {k: round(v["median"], 3) for k, v in diag["p_k"][m].items()}
                           for m in ("cases", "deaths")})
    print("conditional weekly delay PMF:", json.dumps(diag["weekly_delay_pmf_median"], indent=1))
    print("NEJM calibration:", diag["nejm_calibration"]["model_implied_median_onset_to_specimen_days"])
    print("headline 90%:", {m: (round(np.percentile(out[m]["unreported_this_week"], 5), 3),
                                round(np.median(out[m]["unreported_this_week"]), 3),
                                round(np.percentile(out[m]["unreported_this_week"], 95), 3))
                            for m in ("cases", "deaths")})


if __name__ == "__main__":
    main()
