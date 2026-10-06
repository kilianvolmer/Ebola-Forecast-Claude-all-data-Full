#!/usr/bin/env python3
"""
DRC late-reporting (backfill) nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak.

forecast_date         2026-10-06
information cutoff    2026-10-06T01:00Z
current_week_ending   2026-10-04   (ISO week 2026-W40, Mon 09-28 -> Sun 10-04)
anchor_date           2026-10-02   (8,442 confirmed cases / 4,080 confirmed deaths)

WHAT IS ESTIMATED -------------------------------------------------------------
For the cohort of DRC cases with symptom ONSET (and deaths with DATE OF DEATH)
inside 2026-W40 *that will eventually be reported as confirmed*:

  unreported_this_week (h 0)  = 1 - p_0
  late_report_fraction  (+k)  = p_k - p_{k-1}
  still_unreported      (+k)  = 1 - p_k

where p_k is the share of that cohort already in the national totals published
by horizon_week_ending +k.  The DENOMINATOR IS THE EVENTUALLY-REPORTED COHORT:
occurrences that are never reported are excluded here and are the subject of the
separate permanent-underreporting task.  p_k therefore tends to 1, not to an
ascertainment ceiling.

ESTIMATOR ---------------------------------------------------------------------
  p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * H_k

  u        occurrence day inside the cohort week, 0 = Mon 2026-09-28 .. 6 = Sun
           2026-10-04, weighted by exp(r*u)
  cut_k    5 + 7k days after the cohort Monday.  cut_0 = 5 is the SitRep data day
           Saturday 2026-10-03, published Sunday 2026-10-04 = current_week_ending
           (INSP publishes the SitRep for data day D on D+1: in-repo, every
           report_history entry from 2026-09-26 to 2026-10-02 pairs
           date_report = D+1 with file "<D>_INSP_report.pdf", and Africa CDC's
           brief of 2026-10-02 already cites "national situation report No. 141
           of 2 October 2026").  cut_1..cut_4 are the data days 10-10, 10-17,
           10-24, 10-31, published on 10-11, 10-18, 10-25, 11-01 = the horizon
           week-endings given by the pipeline runtime contract.
  +0.5     double-interval-censoring continuity correction (Park/Charniga et al.)
  F_routine  occurrence -> appearance in the national cumulative, as a mixture
           over the ascertainment channels actually observed in week 40
  q, H_k   the discrete national harmonisation / batch-reconciliation channel

NOTE ON THE ANCHOR.  Unlike the 2026-09-29 vintage, the anchor row (data day
2026-10-02, SitRep N°141) is NOT the cut_0 data day: the corpus assembled at the
cutoff runs two days short of the Saturday 2026-10-03 SitRep that will have been
published inside the cohort week.  That affects only the context counts of
_implied_counts.py, not the delay fractions, but it is one reason the regime
spread is wider here than a week ago.

Run order:
  python3 ..._frame.py && python3 ..._model.py && python3 ..._implied_counts.py
  && python3 ..._sensitivity.py && python3 ..._check.py
"""
import csv
import datetime as dt
import json
import os

import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
TAG = "2026-10-06_future-underreporting-full"
FRAME = os.path.join(ROOT, "reasoning", "code", TAG + "_frame.json")
DIAG = os.path.join(ROOT, "reasoning", "code", TAG + "_diagnostics.json")
CSV_OUT = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-06_full.csv")

N = 400_000
SEED = 20261006
CUT0 = 5                      # days after the cohort Monday; see docstring
NU = 7                        # occurrence days in the cohort week

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90").split(",")
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]


# ----------------------------------------------------------------- parameters
# Every judgement call below is a named parameter carrying its evidence.
# "in-repo" means data/processed/DRC_numerical_data_daily.csv,
# data/spread-summaries/spread_summary.json, data/context-summaries/
# context_summary.json (all INSP / WHO / Africa CDC), read through
# reasoning/code/2026-10-06_future-underreporting-full_frame.py.
PARAMS = {
 # ---- cases: composition of the week's confirmations -------------------------
 "w_pm_mean": (0.325, "Deceased-at-confirmation share of new confirmations (community "
               "post-mortem swabs).  In-repo, from the INSP national daily split "
               "(SitReps N°137-N°141, the five observed cohort-week data days "
               "2026-09-28..10-02): 108 community post-mortem confirmations out of 326 "
               "new confirmations = 0.331.  Comparators: W39 123/383 = 0.321, W38 "
               "136/475 = 0.286, W37 193/572 = 0.337.  Centred just below the observed "
               "cohort value because the two unobserved cohort days (Sat 10-03, Sun "
               "10-04) are weekend days, on which burial-team throughput has historically "
               "been lower."),
 "w_pm_conc": (30, "Beta concentration; about +/- 0.08 at 90%, spanning the four observed weeks."),

 # ---- cases: living-at-confirmation channel ----------------------------------
 "m_live_med": (4.6, "Median days symptom onset -> specimen collection for cases alive at "
                "confirmation.  Anchor: NEJM 2026 (NEJMc2608070) reports, for 129 DRC "
                "patients who tested positive and had both dates recorded, a MEDIAN "
                "onset->sample delay of 4.8 d (95% CrI 3.5-7.8) and a mean of 7.4 d "
                "(5.3-13.5).  That sample mixes in some post-mortem confirmations, which "
                "are modelled separately here, so the living-only median is centred a "
                "little below 4.8.  Unchanged from the 2026-09-29 vintage: no new "
                "individual-level delay measurement was published before the cutoff."),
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
              "national cumulative.  In-repo identity check, now extended through the whole "
              "cohort week: on EVERY ONE of the eight data days 2026-09-25..2026-10-02 for "
              "which INSP/Africa CDC publish both numbers, the daily rise in national "
              "cumulative confirmed cases EQUALS the number of samples testing positive that "
              "same day (43, 78, 49, 55, 53, 76, 76, 66 - 8/8).  The national series is a "
              "laboratory-RESULT-date series, so this step is only collection -> "
              "receipt/analysis, with no national aggregation lag."),
 "m_lab_hi": (2.0, "Upper bound.  Laboratory capacity is not the constraint (26 active "
              "laboratories, >4,700 samples/day against 323-474 analysed), but national "
              "throughput FELL inside the cohort week while positivity rose (see q_cases), "
              "which is the signature of alerts reaching the laboratory more slowly.  Raised "
              "marginally from 1.9 a week ago for that reason."),
 "s_lab": ((0.50, 0.95), "sdlog range for the collection->result step."),

 # ---- cases: deceased-at-confirmation channel --------------------------------
 "m_onsetdeath": ((7.2, 9.6), "Median days symptom onset -> death.  WHO (in-repo, 2 Aug 2026, "
                  "on 1,052 deaths analysed): median interval of 8 days, almost half of "
                  "deaths in the first week of illness.  Pooled literature estimate in-repo "
                  "(data/web_research/flexible_summary.json): 9.3 d (95% CI 8.5-10.1).  This "
                  "is the one BIOLOGICAL interval in the model and is NOT scaled by the "
                  "reporting-regime factor."),
 "s_onsetdeath": ((0.45, 0.75), "sdlog for onset->death."),

 # ---- shared channel: death -> post-mortem confirmation ----------------------
 # ONE physical channel, drawn ONCE, used both as the tail of the case
 # post-mortem channel and as the community component of the death delay.  A week
 # in which bodies are swabbed slowly is a week in which both post-mortem case
 # confirmations and community-death reports are slow.
 "m_death_pm": ((1.5, 3.6), "Median days from a community death to the post-mortem swab "
                "result entering the national totals.  In-repo burial-pillar evidence: most "
                "alerts are cleared within the day and samples are 'received and analysed' "
                "the same day, but alerts are carried over and swabs fail.  Upper bound "
                "raised from 3.4 to 3.6 because the cohort week adds a further alert-handling "
                "discrepancy (INSP 1 Oct 2026: the surveillance section reports 2,402 alerts "
                "raised while the provincial alert table of the SAME report totals 2,441)."),
 "s_death_pm": ((0.65, 1.05), "sdlog for death -> post-mortem confirmation."),

 # ---- deaths: intra-treatment-centre channel ---------------------------------
 "w_cte_mean": (0.300, "Share of the week's deaths occurring inside a treatment centre.  "
                "In-repo cohort week (SitReps N°137-N°141, 2026-09-28..10-02): 48 intra-CTE "
                "deaths of 156 confirmed deaths = 0.308.  The share has turned DOWN: W36 "
                "0.250, W37 0.320, W38 0.387, W39 69/192 = 0.359, W40 (observed days) 0.308. "
                "Set a little below the observed cohort value for the same reason as a week "
                "ago - some intra-CTE deaths are of patients confirmed only at or after "
                "death and so inherit the post-mortem confirmation step.  This is the single "
                "largest reason the death headline is SLOWER than the 2026-09-29 vintage."),
 "w_cte_conc": (25, "Beta concentration."),
 "m_cte": ((0.35, 1.00), "Median days from an intra-treatment-centre death to the national "
           "total.  INSP's SitRep for data day D lists the confirmed deaths OF THAT DAY, and "
           "the daily series is indexed by data day, so this is essentially same-day to "
           "next-day reporting.  Confirmed again this week: the narrative split pm + cte "
           "equals the daily rise of the cumulative death column on all six transcribed days."),
 "s_cte": ((0.50, 0.95), "sdlog for the intra-CTE channel."),

 # ---- the national harmonisation / batch channel -----------------------------
 "q_cases_mean": (0.135, "Share of eventually-reported W40 CASES that reach the national "
                  "total only through DHIS2 cleaning / provincial reconciliation rather than "
                  "the routine laboratory channel.  RAISED from 0.110 a week ago because the "
                  "ascertainment signature reversed back towards contraction inside the "
                  "cohort week: national samples analysed 380, 328, 474, 452, 323 (mean "
                  "391) against W39's 453, 446, 474, 422, 270 (mean 413), while national "
                  "positivity ROSE to 14.5, 16.2, 16.0, 16.8, 20.4% (mean 16.8%) from W39's "
                  "9.1-18.5%.  Africa CDC's brief lists high laboratory positivity among the "
                  "operational risks, stating that testing is reaching only a fraction of "
                  "the infections occurring.  Fewer samples with a higher positive fraction "
                  "means alerts are reaching the laboratory more slowly, so more of the "
                  "cohort will arrive through later reconciliation.  Upper anchor unchanged: "
                  "WHO quantified the one large reconciliation week of this outbreak (week to "
                  "26 Jul 2026) at 272 of 839 added cases = 32.4% from retrospective batch "
                  "reporting; that was exceptional and has not recurred."),
 "q_cases_conc": (28, "Beta concentration; 90% range about 0.08-0.20."),
 "q_deaths_mean": (0.170, "Same channel for DEATHS, set higher than for cases.  WHO's "
                   "reconciliation week split 174 of 470 added deaths = 37.0% against 32.4% "
                   "of cases; in-repo INSP shows repeated retrospective DEATH corrections and "
                   "an Ituri block of treatment-centre deaths carried as 'to be allocated' by "
                   "health zone.  Raised from 0.155 on the same cohort-week evidence as "
                   "q_cases, and because the intra-CTE share of deaths - the channel that "
                   "bypasses reconciliation entirely - fell this week."),
 "q_deaths_conc": (25, "Beta concentration."),
 "H_cases": ([0.25, 0.24, 0.17, 0.12, 0.22],
             "Dirichlet mean of the harmonisation delivery over (+1, +2, +3, +4, >+4).  Still "
             "front-loaded because there is no laboratory queue to drain, but slightly more "
             "mass beyond four weeks than a week ago (0.20 -> 0.22): inside the cohort week "
             "the national situation report itself degraded - Africa CDC records that the "
             "count of active health zones was not supplied by report N°136 of 27 Sep and was "
             "again absent from N°140 of 1 Oct (so the brief carries forward the value from "
             "N°138 of 29 Sep), that the cumulative number of infected health-care workers "
             "was not reported at all in N°141 of 2 Oct, and that the provincial "
             "point-of-entry components of 27 Sep do not reconcile with the global total "
             "published in the same report."),
 "H_cases_conc": (14, "Dirichlet concentration multiplier."),
 "H_deaths": ([0.21, 0.22, 0.18, 0.13, 0.26],
              "As above but slower: retrospective death ATTRIBUTION (community deaths never "
              "alerted at the time, provincial death registers, the 'to be allocated' block) "
              "is intrinsically slower than case confirmation."),
 "H_deaths_conc": (13, "Dirichlet concentration multiplier."),

 # ---- occurrence-day tilt inside the cohort week -----------------------------
 "r_mean": (0.005, "Daily log-growth of occurrences inside the cohort week, ~ +3.6%/week.  "
            "SIGN FLIPPED from the 2026-09-29 vintage (-0.010).  In-repo report-date "
            "volumes: W38 475 cases / 222 deaths, W39 383 / 192 (-19.4% / -13.5%), then the "
            "cohort week's five observed days give 326 cases / 156 deaths against W39's "
            "same five weekdays 256 / 120, i.e. +27% and +30%; completing W40 with the "
            "Mon-Fri share of a full week observed on the complete weeks (the frame script "
            "recomputes this; on W38/W39 it is about 0.71 for cases and 0.69 for deaths) "
            "gives a 7-day-equivalent of roughly 460 cases / 227 deaths, about +20% on W39 "
            "and back to the W38 level.  The cohort week is therefore re-accelerating on a "
            "report-date basis.  Kept close to flat, and much smaller than that +20%, "
            "because a report-date rise in a convolved series is partly catch-up rather "
            "than occurrence growth, and because the tilt only reweights seven occurrence "
            "days."),
 "r_sd": (0.022, "Daily sd, i.e. about +/- 16%/week at one sd - spans both a continued "
          "decline and renewed growth."),

 # ---- system-wide timeliness regime ------------------------------------------
 "regime_logsd": (0.16, "A single multiplicative factor applied to every REPORTING-side "
                  "delay median (onset->specimen, specimen->result, death->post-mortem "
                  "result, intra-CTE death->report), NOT to the biological onset->death "
                  "interval.  It prices the fact that the delay distribution here is "
                  "CONSTRUCTED from the observed ascertainment channels rather than fitted "
                  "to a reporting triangle, which this outbreak does not publish, and that "
                  "the only individual-level anchor (NEJM, 129 patients) is an EARLY-PHASE "
                  "measurement.  WIDENED from 0.14 because this vintage carries two extra "
                  "unknowns a week ago did not: (a) the anchor row is two days short of the "
                  "cut_0 data day rather than equal to it, and (b) INSP's publication cadence "
                  "slipped inside the cohort week - the corpus holds data day 2026-10-01 "
                  "published twice (date_report 10-02 and again, tagged n141, 10-03) and no "
                  "SitRep at all for data days 10-03..10-05 at the cutoff."),
 "regime_clip": ((0.68, 1.50), "Hard clip on the regime factor."),
}


def val(k):
    return PARAMS[k][0]


# ----------------------------------------------------------------- utilities
def np_erf(x):
    # vectorised erf without scipy (Abramowitz & Stegun 7.1.26, |eps| < 1.5e-7)
    sign = np.sign(x)
    x = np.abs(x)
    t = 1.0 / (1.0 + 0.3275911 * x)
    y = 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t
                - 0.284496736) * t + 0.254829592) * t * np.exp(-x * x)
    return sign * y


def lognorm_cdf(x, med, s):
    """P(LN(log med, s) <= x), x may be <= 0."""
    x = np.asarray(x, dtype=float)
    out = np.zeros_like(np.broadcast_arrays(x, med)[0], dtype=float)
    pos = x > 0
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(pos, np.log(np.where(pos, x, 1.0) / med) / s, -np.inf)
    out = 0.5 * (1.0 + np_erf(z / np.sqrt(2.0)))
    return np.where(pos, out, 0.0)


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


def draw(rng, overrides=None):
    """All Monte-Carlo draws.  `overrides` lets _sensitivity.py re-run scenarios
    without duplicating the model."""
    o = overrides or {}

    def v(k):
        return o[k] if k in o else val(k)

    w_pm = beta_from_mean_conc(rng, v("w_pm_mean"), v("w_pm_conc"), N)
    lo, hi = v("m_live_clip")
    m_live = np.clip(
        np.exp(np.log(v("m_live_med")) + v("m_live_logsd") * rng.standard_normal(N)), lo, hi)
    s_live = rng.uniform(v("s_live_lo"), v("s_live_hi"), N)
    m_lab = rng.uniform(v("m_lab_lo"), v("m_lab_hi"), N)
    s_lab = rng.uniform(*v("s_lab"), N)
    m_od = rng.uniform(*v("m_onsetdeath"), N)
    s_od = rng.uniform(*v("s_onsetdeath"), N)
    m_dpm = rng.uniform(*v("m_death_pm"), N)
    s_dpm = rng.uniform(*v("s_death_pm"), N)

    w_cte = beta_from_mean_conc(rng, v("w_cte_mean"), v("w_cte_conc"), N)
    m_cte = rng.uniform(*v("m_cte"), N)
    s_cte = rng.uniform(*v("s_cte"), N)

    q_c = beta_from_mean_conc(rng, v("q_cases_mean"), v("q_cases_conc"), N)
    q_d = beta_from_mean_conc(rng, v("q_deaths_mean"), v("q_deaths_conc"), N)
    H_c = rng.dirichlet(np.array(v("H_cases")) * v("H_cases_conc"), size=N)
    H_d = rng.dirichlet(np.array(v("H_deaths")) * v("H_deaths_conc"), size=N)

    r = v("r_mean") + v("r_sd") * rng.standard_normal(N)

    rlo, rhi = v("regime_clip")
    regime = np.clip(np.exp(v("regime_logsd") * rng.standard_normal(N)), rlo, rhi)
    # the regime factor scales every REPORTING-side median, never onset->death
    m_live = m_live * regime
    m_lab = m_lab * regime
    m_dpm = m_dpm * regime
    m_cte = m_cte * regime

    return dict(w_pm=w_pm, m_live=m_live, s_live=s_live, m_lab=m_lab, s_lab=s_lab,
                m_od=m_od, s_od=s_od, m_dpm=m_dpm, s_dpm=s_dpm,
                w_cte=w_cte, m_cte=m_cte, s_cte=s_cte,
                q_c=q_c, q_d=q_d, H_c=H_c, H_d=H_d, r=r, regime=regime)


def pk(d, cut0=CUT0):
    """Cumulative reported share p_k of the cohort, per draw, k = 0..4."""
    mA, sA = fenton_wilkinson(d["m_live"], d["s_live"], d["m_lab"], d["s_lab"])
    mB, sB = fenton_wilkinson(d["m_od"], d["s_od"], d["m_dpm"], d["s_dpm"])

    u = np.arange(NU)[None, :]                        # 0 = Mon .. 6 = Sun
    W = np.exp(d["r"][:, None] * u)
    W = W / W.sum(axis=1, keepdims=True)

    def p_routine(meds, sds, weights, k):
        avail = (cut0 + 7 * k) - u + 0.5              # (1, NU) days available
        tot = np.zeros((N, NU))
        for med, sd, w in zip(meds, sds, weights):
            tot += w[:, None] * lognorm_cdf(np.broadcast_to(avail, (N, NU)),
                                            med[:, None], sd[:, None])
        return (tot * W).sum(axis=1)

    pc, pd = {}, {}
    for k in range(5):
        Fc = p_routine([mA, mB], [sA, sB], [1 - d["w_pm"], d["w_pm"]], k)
        Fd = p_routine([d["m_cte"], d["m_dpm"]], [d["s_cte"], d["s_dpm"]],
                       [d["w_cte"], 1 - d["w_cte"]], k)
        Hc = np.zeros(N) if k == 0 else d["H_c"][:, :k].sum(axis=1)
        Hd = np.zeros(N) if k == 0 else d["H_d"][:, :k].sum(axis=1)
        pc[k] = (1 - d["q_c"]) * Fc + d["q_c"] * Hc
        pd[k] = (1 - d["q_d"]) * Fd + d["q_d"] * Hd
    return pc, pd, (mA, sA, mB, sB)


def quantities(p):
    """The three deliverable quantities, per draw, with the coherence identities
    asserted draw by draw."""
    unrep = 1.0 - p[0]
    late = {k: p[k] - p[k - 1] for k in range(1, 5)}
    still = {k: 1.0 - p[k] for k in range(1, 5)}
    assert np.allclose(unrep, sum(late.values()) + still[4], atol=1e-10)
    for k in range(1, 5):
        assert np.allclose(still[k], unrep - sum(late[j] for j in range(1, k + 1)),
                           atol=1e-10)
        assert np.all(still[k] <= unrep + 1e-12)
        assert np.all(late[k] >= -1e-12)
    for k in range(2, 5):
        assert np.all(still[k] <= still[k - 1] + 1e-12)
    return {"p": p, "unreported_this_week": unrep,
            "late_report_fraction": late, "still_unreported_fraction": still}


def main():
    frame = json.load(open(FRAME))
    rng = np.random.default_rng(SEED)

    d = draw(rng)
    pc, pd, (mA, sA, mB, sB) = pk(d)
    out = {"cases": quantities(pc), "deaths": quantities(pd)}

    # ---------------- CSV -----------------------------------------------------
    def qrow(sample):
        qs = np.percentile(sample, QLEVELS)
        qs = np.clip(qs, 0.0, 1.0)
        qs = np.maximum.accumulate(qs)                # numerical safety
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
            m: dict({"lag0": float(np.median(out[m]["p"][0]))},
                    **{f"+{k}": float(np.median(out[m]["p"][k] - out[m]["p"][k - 1]))
                       for k in range(1, 5)},
                    **{">+4": float(np.median(1 - out[m]["p"][4]))})
            for m in ("cases", "deaths")},
        "marginal_routine_delay": {},
        "deliverable_medians": {
            m: dict({"unreported_this_week": float(np.median(out[m]["unreported_this_week"]))},
                    **{f"late_+{k}": float(np.median(out[m]["late_report_fraction"][k]))
                       for k in range(1, 5)},
                    **{f"still_+{k}": float(np.median(out[m]["still_unreported_fraction"][k]))
                       for k in range(1, 5)})
            for m in ("cases", "deaths")},
    }

    # marginal routine delay CDFs, and the NEJM calibration check
    grid = [0.5, 1.5, 2.5, 3.5, 5.5, 7.5, 10.5, 14.5, 21.5, 28.5]
    for metric, comps in (("cases", ([mA, mB], [sA, sB], [1 - d["w_pm"], d["w_pm"]])),
                          ("deaths", ([d["m_cte"], d["m_dpm"]], [d["s_cte"], d["s_dpm"]],
                                      [d["w_cte"], 1 - d["w_cte"]]))):
        meds, sds, ws = comps
        cdf = {}
        for x in grid:
            tot = np.zeros(N)
            for med, sd, w in zip(meds, sds, ws):
                tot += w * lognorm_cdf(np.full(N, x), med, sd)
            cdf[f"F({x})"] = float(np.median(tot))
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

    # implied mixture median of onset -> SPECIMEN COLLECTION for cases, compared
    # with the NEJM anchor (median 4.8 d, 95% CrI 3.5-7.8)
    mB_coll, sB_coll = fenton_wilkinson(d["m_od"], d["s_od"], d["m_dpm"] * 0.55, d["s_dpm"])
    lo_, hi_ = 0.1, 40.0
    for _ in range(60):
        mid = 0.5 * (lo_ + hi_)
        f = np.median((1 - d["w_pm"]) * lognorm_cdf(np.full(N, mid), d["m_live"], d["s_live"])
                      + d["w_pm"] * lognorm_cdf(np.full(N, mid), mB_coll, sB_coll))
        lo_, hi_ = (mid, hi_) if f < 0.5 else (lo_, mid)
    diag["nejm_calibration"] = {
        "model_implied_median_onset_to_specimen_days": round(0.5 * (lo_ + hi_), 2),
        "nejm_median_days": 4.8, "nejm_95CrI": [3.5, 7.8],
        "note": ("Model-implied median of onset -> specimen collection over BOTH case "
                 "channels (the post-mortem channel's collection step taken as 55% of the "
                 "death -> result delay).  It must sit inside the NEJM credible interval on "
                 "the median for the constructed delay to be consistent with the only "
                 "individual-level delay measurement available for this outbreak.")}

    # coherence residuals on the MEDIANS (quantiles do not add; reported in the note)
    diag["median_coherence_residual"] = {}
    for m in ("cases", "deaths"):
        dm = diag["deliverable_medians"][m]
        s = sum(dm[f"late_+{k}"] for k in range(1, 5)) + dm["still_+4"]
        diag["median_coherence_residual"][m] = round(dm["unreported_this_week"] - s, 4)

    json.dump(diag, open(DIAG, "w"), indent=1)
    print("wrote", DIAG)
    print(json.dumps(diag["deliverable_medians"], indent=1))
    print("p_k medians:", {m: {k: round(v["median"], 3) for k, v in diag["p_k"][m].items()}
                           for m in ("cases", "deaths")})
    print("conditional weekly delay PMF:", json.dumps(diag["weekly_delay_pmf_median"], indent=1))
    print("marginal routine delay:", json.dumps(diag["marginal_routine_delay"], indent=1))
    print("NEJM calibration:",
          diag["nejm_calibration"]["model_implied_median_onset_to_specimen_days"])
    print("median coherence residuals:", diag["median_coherence_residual"])
    print("headline 90%:", {m: (round(float(np.percentile(out[m]["unreported_this_week"], 5)), 3),
                                round(float(np.median(out[m]["unreported_this_week"])), 3),
                                round(float(np.percentile(out[m]["unreported_this_week"], 95)), 3))
                            for m in ("cases", "deaths")})


if __name__ == "__main__":
    main()
