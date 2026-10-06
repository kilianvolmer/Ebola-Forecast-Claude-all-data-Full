#!/usr/bin/env python3
"""
Reporting-delay / backfill nowcast for the most recent reporting week of the
2026 Bundibugyo virus disease outbreak, DRC.  Vintage 2026-10-06.

Denominator: the cohort of DRC cases with SYMPTOM ONSET (deaths with DATE OF
DEATH) in the 7 days ending current_week_ending THAT WILL EVENTUALLY BE REPORTED
AS CONFIRMED.  Occurrences that are never reported are excluded here; they are
the subject of the separate permanent under-reporting task.

Estimator, per metric and per Monte-Carlo draw:

    p_k = (1 - q) * E_u[ F_routine(cut_k - u + 0.5) ]  +  q * Hcum_k

    unreported_this_week    = 1 - p_0
    late_report_fraction_+k = p_k - p_{k-1}
    still_unreported_+k     = 1 - p_k

so the coherence identities hold EXACTLY on every draw; the published numbers are
marginal quantiles of that joint distribution.

Every judgement call is a named entry of PARAMS carrying its own justification
string and the in-repo file or citation it rests on.  Run the frame builder first.
"""
import datetime as dt
import json
import os

import numpy as np
from scipy.stats import norm

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-06_future-underreporting-full"
FRAME = os.path.join(CODE, f"{TAG}_frame.json")
DIAG = os.path.join(CODE, f"{TAG}_diagnostics.json")
CSV = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-06_full.csv")

N_DRAWS = 400_000
SEED = 20261006
CHUNK = 50_000

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

# =====================================================================
# PARAMETERS.  Each entry: value, what it is, and what it rests on.
# =====================================================================
PARAMS = {

    # ---------------------------------------------------------------- shared
    "occurrence_tilt_r_mean": {
        "value": 0.008,
        "unit": "log change per day in the occurrence intensity across the cohort week",
        "why": (
            "Report-date evidence (frame.truncation): the 5-day observed cohort week scales to a "
            "7-day-equivalent 448.6 cases / 222.3 deaths against W39's realised 383 / 192, i.e. "
            "+17.1% / +15.8% per week = +0.0226 / +0.0210 log per day. That is halved and shrunk "
            "because (a) report-date growth overstates occurrence growth when ascertainment is "
            "contracting - part of W40's reported rise is catch-up of earlier occurrences - and "
            "(b) W39 was itself a dip, so the base is low. +0.008/day = +5.7%/week."),
    },
    "occurrence_tilt_r_sd": {
        "value": 0.022,
        "unit": "log per day",
        "why": ("+-2 sd spans -0.036 to +0.052 per day = -22% to +43% per week, which covers both "
                "a renewed decline like W38->W39 (-19.4%) and a genuine resurgence."),
    },
    "regime_log_mean": {
        "value": 0.02,
        "unit": "log multiplier on every reporting-side median",
        "why": ("A small slow-side shift (+2% on all reporting medians). The cohort week shows a "
                "contraction signature (frame.testing: 448.8 -> 391.4 samples/day, pooled "
                "positivity 13.76% -> 16.66%), a strike of the IPC teams at Bunia on 2 Oct, safe- "
                "burial teams without transport at Kilo/Nia-Nia/Mandima/Damas/Fataki, IPC and safe "
                "burial suspended at Nizi for insecurity on 28 Sep, Haut-Uele's alert table all "
                "zeros on 29 Sep and South Kivu transmitting nothing on 2 Oct."),
    },
    "regime_log_sd": {
        "value": 0.155,
        "unit": "log",
        "why": ("Widened from 0.14. The delay distribution is CONSTRUCTED, not fitted (no reporting "
                "triangle exists, frame.lab_identity_check / section 4 of the note), and the "
                "external anchors disagree by a factor of ~3: epiforecasts' BVDOutbreakSize puts "
                "the onset-to-report mean at about 4 d (2012 Isiro line-list reanalysis) while "
                "Tariq et al. 2019 give 1.7 weeks (~11.9 d) for a mature DRC-EVD response and the "
                "North Kivu 2018-2020 estimate is 11.6 d."),
    },
    "regime_clip": {"value": [0.68, 1.50], "unit": "multiplier",
                    "why": "Lower clip opened to 0.68 so draws can reach the epiforecasts ~4 d anchor."},

    # ---------------------------------------------------------------- cases
    "w_pm_mean": {
        "value": 0.325,
        "unit": "share of case confirmations that are post-mortem",
        "why": ("Observed community post-mortem deaths / new confirmations: cohort week (Mon-Fri) "
                "108/326 = 0.3313, W39 123/383 = 0.3211, W38 136/475 = 0.2863 "
                "(frame.composition). Pooled over the three weeks 367/1184 = 0.3100; the series is "
                "rising, so the mean is set between the cohort value and the pooled value, leaning "
                "to the cohort. Raised from 0.305 at the 2026-09-29 vintage."),
    },
    "w_pm_conc": {"value": 30, "unit": "Beta concentration",
                  "why": "sd ~0.084; the week-to-week spread of the observed share is about 0.02-0.05."},

    "case_onset_to_specimen_median_logmean": {
        "value": np.log(4.6), "unit": "log days",
        "why": ("NEJM correspondence 'Clinical Characteristics of Patients Infected with "
                "Bundibugyo Virus, DRC 2026' (doi 10.1056/NEJMc2608070): among 129 patients who "
                "tested positive and had both dates recorded, onset -> sample collection had "
                "median 4.8 d (95% CrI 3.5-7.8) and mean 7.4 d (5.3-13.5). ONLY this "
                "population-level surveillance-delay statistic was taken. Centred slightly below "
                "4.8 because that sample also contains post-mortem confirmations, modelled "
                "separately below."),
    },
    "case_onset_to_specimen_median_logsd": {"value": 0.19, "unit": "log days",
                                            "why": "Matches the NEJM 95% CrI 3.5-7.8 on the median."},
    "case_onset_to_specimen_median_clip": {"value": [3.0, 7.8], "unit": "days",
                                           "why": "The NEJM credible interval on the median."},
    "case_onset_to_specimen_sdlog": {
        "value": [0.72, 1.05], "unit": "log, Uniform",
        "why": ("Chosen so the component mean sits near the NEJM mean of 7.4 d given a median near "
                "4.8 d (mean/median = exp(s^2/2) => s ~ 0.93 at the centre)."),
    },
    "case_specimen_to_count_median": {
        "value": [0.6, 1.9], "unit": "days, Uniform",
        "why": ("Short because the national series IS a result-date series: new confirmed cases "
                "equal that day's national positives on 5 of 5 cohort-week days and 9 of 9 days "
                "with a published denominator (frame.lab_identity_check), so there is no national "
                "aggregation step after the result. WHO (20 Sep 2026): 26 active laboratories, "
                ">4700 samples/day capacity against ~391/day analysed, so no queue. The upper "
                "bound carries the named transport constraints and the 30 Sep verification "
                "collapse."),
    },
    "case_specimen_to_count_sdlog": {"value": [0.50, 0.95], "unit": "log, Uniform",
                                     "why": "Unimodal, effectively zero beyond ~2 weeks."},

    "onset_to_death_median": {
        "value": [7.2, 9.6], "unit": "days, Uniform",
        "why": ("WHO, 2 August 2026, on the 1 052 deaths analysed: median interval from symptom "
                "onset to death of eight days, almost half of deaths within the first week "
                "(context_summary.json). Pooled literature estimate 9.3 d (95% CI 8.5-10.1) "
                "(flexible_summary.json). NOT scaled by the regime factor: it is biological."),
    },
    "onset_to_death_sdlog": {"value": [0.45, 0.75], "unit": "log, Uniform",
                             "why": "Consistent with 'almost half of deaths within the first week'."},

    "death_to_pm_result_median": {
        "value": [1.5, 3.6], "unit": "days, Uniform",
        "why": ("The burial pillar's own operations inside the cohort week (frame.burial_"
                "operations): Ituri recorded 80.2 safe-burial alerts/day of which 6.0/day "
                "(7.5%) were carried over from the previous day, with 62-73% of alerts acted on; "
                "North Kivu swabbed 43 of 45 alerts (95.6%) on 30 Sep and 51 of 51 (100%) on "
                "2 Oct. Most bodies are swabbed within the day, a minority slip one or more days. "
                "Upper bound raised from 3.4 to 3.6 for the 2 Oct transport failures at Kilo, "
                "Nia-Nia, Mandima, Damas and Fataki and Bas-Uele's day with no safe burial at all."),
    },
    "death_to_pm_result_sdlog": {"value": [0.65, 1.05], "unit": "log, Uniform",
                                 "why": "Fat enough for the carried-over and resistance tail."},

    # ---------------------------------------------------------------- deaths
    "w_cte_mean": {
        "value": 0.312,
        "unit": "share of confirmed deaths that occur inside a treatment centre",
        "why": ("Observed intra-CTE deaths / all confirmed deaths: cohort week 48/156 = 0.3077, "
                "W39 69/192 = 0.3594, W38 86/222 = 0.3874 (frame.composition) - a FALLING series, "
                "reversing the rise seen up to the 2026-09-29 vintage, which used 0.36. Set just "
                "above the cohort value (the three-week pooled share is 0.3561) and then nudged "
                "down because some intra-CTE deaths are of patients confirmed only at or after "
                "death and so inherit the post-mortem step."),
    },
    "w_cte_conc": {"value": 25, "unit": "Beta concentration", "why": "sd ~0.091."},
    "cte_death_to_report_median": {
        "value": [0.35, 1.00], "unit": "days, Uniform",
        "why": ("INSP's SitRep for data day D lists the confirmed deaths OF THAT DAY and the two "
                "death channels close exactly on 5 of 5 cohort-week days "
                "(frame.composition.split_closes), so this is same-day to next-day."),
    },
    "cte_death_to_report_sdlog": {"value": [0.50, 0.95], "unit": "log, Uniform",
                                  "why": "Short, unimodal."},

    # ------------------------------------------- harmonisation / batch channel
    "q_cases_mean": {
        "value": 0.150,
        "unit": "share of the eventually-reported cohort that reaches the national total only "
                "through DHIS2 cleaning / provincial reconciliation",
        "why": ("RAISED from 0.110 at the 2026-09-29 vintage, which had lowered it on an "
                "ascertainment signal that has now reversed. (1) Contraction signature returned: "
                "national samples analysed fell from 448.8/day over the four W39 days with a "
                "published denominator to 391.4/day in the cohort week (-12.8%) while pooled "
                "positivity rose from 13.76% to 16.66% (+21% relative) and confirmations rose 27% "
                "Mon-Fri on Mon-Fri - testing not keeping pace. (2) A quantified one-day backlog "
                "inside the cohort week: on 30 September 2 688 alerts were raised and only 1 556 "
                "(57.9%) verified, the lowest verification share of the series, leaving 1 132 "
                "unverified; at the week's own conversion rates (~19% of verified alerts validated "
                "as suspected cases, ~15.5% of validated suspects confirmed) that defers about 33 "
                "confirmations, ~7.4% of the 7-day-equivalent cohort. (3) Province-level outages: "
                "Haut-Uele's entire alert table zero on 29 Sep while still reporting 4 confirmed "
                "cases; South Kivu transmitting no alert data at all on 2 Oct; North Kivu "
                "community-alert notification 39.8/42.6/39.4% on 29 Sep-1 Oct; Ituri community "
                "engagement covering 8-9 of 28 affected health zones all week. (4) INSP's own "
                "words: the figures 'restent evolutives et peuvent etre ajustees apres "
                "consolidation, validation et harmonisation' (actualite.cd, 2 Oct 2026) and are "
                "'reactualisees apres nettoyage et harmonisation de la base DHIS2' (beto.cd, "
                "9 Jul 2026). UPPER anchor: WHO's reconciliation week to 26 July 2026, 272 of 839 "
                "added cases = 32.4% (context_summary.json) - an exceptional, non-recurring dump."),
    },
    "q_cases_conc": {"value": 26, "unit": "Beta concentration",
                     "why": "sd ~0.068; 90% of the mass runs roughly 0.05-0.27, well inside the "
                            "32.4% upper anchor."},
    "q_deaths_mean": {
        "value": 0.175,
        "unit": "same, for deaths",
        "why": ("Higher than cases, as at every previous vintage: WHO's same reconciliation split "
                "174 of 470 added deaths = 37.0%, and retrospective DEATH corrections recur in the "
                "INSP record. Raised from 0.155 for the same four reasons as q_cases plus the "
                "cohort week's own death-ascertainment slippage: Ituri left 19/15/-/27/10 bodies "
                "unswabbed on the five days 'for want of inputs and of teams at Mandima or "
                "following refusals by the families', and in Bas-Uele on 2 Oct two of three death "
                "alerts produced one swab and NO safe burial at all."),
    },
    "q_deaths_conc": {"value": 23, "unit": "Beta concentration", "why": "sd ~0.076."},

    "H_cases": {
        "value": [0.28, 0.25, 0.17, 0.11, 0.19], "scale": 13,
        "unit": "Dirichlet mean over (+1, +2, +3, +4, >+4); H_0 = 0 by construction",
        "why": ("Front-loaded slightly more than the 2026-09-29 vintage because the one quantified "
                "backlog of the cohort week - the 30 September verification collapse - CLEARED "
                "WITHIN A DAY (99.6% on 1 Oct, 99.9% on 2 Oct), and because there is no laboratory "
                "queue to drain. About a fifth of the batch mass is left beyond +4 for the zones "
                "with no working upward flow (Pawa and Boma Mangbetu 'weak data reporting' on 28, "
                "30 Sep, 1 and 2 Oct; South Kivu silent; 2 of 7 provincial health divisions "
                "reporting safeguarding on 2 Oct)."),
    },
    "H_deaths": {
        "value": [0.22, 0.22, 0.18, 0.13, 0.25], "scale": 12,
        "unit": "same, for deaths",
        "why": ("Slower and with a fatter beyond-+4 bucket: retrospective death ATTRIBUTION is "
                "intrinsically slower than case confirmation, and the cohort week added an IPC/"
                "safe-burial strike at Bunia (2 Oct) and named transport failures to the standing "
                "constraints."),
    },

    # ---------------------------------------------------------------- cut convention
    "cut0_offset_days": {
        "value": 5,
        "unit": "days after the cohort Monday (2026-09-28)",
        "why": ("INSP publishes the SitRep for data day D on D+1: the lag is 1 day on every SitRep "
                "N°130-N°141, data days 2026-09-20 to 2026-10-02, INCLUDING weekends (data day "
                "Sat 26 Sep published Sun 27 Sep; data day Sun 27 Sep published Mon 28 Sep) "
                "(frame.insp_publication_lag). The 2026-09-29 vintage flagged a possible skipped "
                "Sunday data day; the corpus now shows there was none - it was corpus lag. So the "
                "last SitRep published on or before current_week_ending Sun 2026-10-04 is the one "
                "for data day Sat 2026-10-03 = cohort Monday + 5. NOTE this is one day BEYOND the "
                "anchor (Fri 2026-10-02), unlike the 2026-09-29 vintage where cut_0 was the anchor "
                "row itself. Cross-check on the other side: wire copy of 2 Oct 2026 carried the "
                "2026-09-30 data-day totals (8 300 / 4 018), and Nyman (2026) puts the median lag "
                "from data date to public availability at two days, so if anything cut_0 is "
                "generous and unreported_this_week is understated."),
    },
}

CUTS = {k: PARAMS["cut0_offset_days"]["value"] + 7 * k for k in range(5)}


# =====================================================================
# helpers
# =====================================================================
def beta_from_mean_conc(rng, mean, conc, size):
    return rng.beta(mean * conc, (1.0 - mean) * conc, size=size)


def fenton_wilkinson(mu1, s1, mu2, s2):
    """Lognormal approximation to the sum of two independent lognormals.
    Moment matching (Fenton 1960 / Wilkinson); keeps the component unimodal in
    delay and effectively zero at a maximum delay, as van de Kassteele et al.
    (2019) require of a nowcast delay density."""
    m = np.exp(mu1 + 0.5 * s1 ** 2) + np.exp(mu2 + 0.5 * s2 ** 2)
    v = ((np.exp(s1 ** 2) - 1.0) * np.exp(2 * mu1 + s1 ** 2) +
         (np.exp(s2 ** 2) - 1.0) * np.exp(2 * mu2 + s2 ** 2))
    s2_ = np.log1p(v / m ** 2)
    return np.log(m) - 0.5 * s2_, np.sqrt(s2_)


def lncdf(t, mu, s):
    """P(delay <= t) for a lognormal; zero for non-positive t."""
    if t <= 0:
        return np.zeros_like(mu)
    return norm.cdf((np.log(t) - mu) / s)


# =====================================================================
# one chunk of draws
# =====================================================================
def draw_chunk(rng, n):
    P = {k: v.get("value") for k, v in PARAMS.items()}

    # ---- system-wide timeliness regime (reporting side only)
    g = np.exp(rng.normal(P["regime_log_mean"], P["regime_log_sd"], n))
    g = np.clip(g, P["regime_clip"][0], P["regime_clip"][1])

    # ---- occurrence-day weights, exp(r*u) normalised, u = 0 (Mon) .. 6 (Sun)
    r = rng.normal(P["occurrence_tilt_r_mean"], P["occurrence_tilt_r_sd"], n)[:, None]
    u = np.arange(7)[None, :]
    w_u = np.exp(r * u)
    w_u = w_u / w_u.sum(axis=1, keepdims=True)

    # ---- shared physical channel: death -> post-mortem result
    pm_med = rng.uniform(*P["death_to_pm_result_median"], n) * g
    pm_s = rng.uniform(*P["death_to_pm_result_sdlog"], n)
    pm_mu = np.log(pm_med)

    # ================= CASES =================
    # living channel: onset -> specimen, then specimen -> national count
    s1_med = np.exp(rng.normal(P["case_onset_to_specimen_median_logmean"],
                               P["case_onset_to_specimen_median_logsd"], n))
    s1_med = np.clip(s1_med, *P["case_onset_to_specimen_median_clip"]) * g
    s1_s = rng.uniform(*P["case_onset_to_specimen_sdlog"], n)
    s2_med = rng.uniform(*P["case_specimen_to_count_median"], n) * g
    s2_s = rng.uniform(*P["case_specimen_to_count_sdlog"], n)
    live_mu, live_s = fenton_wilkinson(np.log(s1_med), s1_s, np.log(s2_med), s2_s)

    # post-mortem channel: onset -> death (biological, NOT scaled), then death -> result
    od_med = rng.uniform(*P["onset_to_death_median"], n)          # no g
    od_s = rng.uniform(*P["onset_to_death_sdlog"], n)
    pmc_mu, pmc_s = fenton_wilkinson(np.log(od_med), od_s, pm_mu, pm_s)

    w_pm = beta_from_mean_conc(rng, P["w_pm_mean"], P["w_pm_conc"], n)

    # ================= DEATHS =================
    cte_med = rng.uniform(*P["cte_death_to_report_median"], n) * g
    cte_s = rng.uniform(*P["cte_death_to_report_sdlog"], n)
    cte_mu = np.log(cte_med)
    w_cte = beta_from_mean_conc(rng, P["w_cte_mean"], P["w_cte_conc"], n)

    # ================= harmonisation channel =================
    q_c = beta_from_mean_conc(rng, P["q_cases_mean"], P["q_cases_conc"], n)
    q_d = beta_from_mean_conc(rng, P["q_deaths_mean"], P["q_deaths_conc"], n)
    Hc = rng.dirichlet(np.array(PARAMS["H_cases"]["value"]) * PARAMS["H_cases"]["scale"], n)
    Hd = rng.dirichlet(np.array(PARAMS["H_deaths"]["value"]) * PARAMS["H_deaths"]["scale"], n)
    Hc_cum = np.cumsum(Hc[:, :4], axis=1)      # cumulative over +1..+4; >+4 is the remainder
    Hd_cum = np.cumsum(Hd[:, :4], axis=1)

    out = {}
    for metric in ("cases", "deaths"):
        p = np.zeros((n, 5))
        for k in range(5):
            acc = np.zeros(n)
            for j in range(7):
                t = CUTS[k] - j + 0.5
                if metric == "cases":
                    F = (1.0 - w_pm) * lncdf(t, live_mu, live_s) + w_pm * lncdf(t, pmc_mu, pmc_s)
                else:
                    F = w_cte * lncdf(t, cte_mu, cte_s) + (1.0 - w_cte) * lncdf(t, pm_mu, pm_s)
                acc += w_u[:, j] * F
            q = q_c if metric == "cases" else q_d
            Hcum = np.zeros(n) if k == 0 else (Hc_cum if metric == "cases" else Hd_cum)[:, k - 1]
            p[:, k] = (1.0 - q) * acc + q * Hcum
        out[metric] = p

    diag = {
        "g": g, "w_pm": w_pm, "w_cte": w_cte, "q_cases": q_c, "q_deaths": q_d,
        "live_mu": live_mu, "live_s": live_s, "pmc_mu": pmc_mu, "pmc_s": pmc_s,
        "cte_mu": cte_mu, "cte_s": cte_s, "pm_mu": pm_mu, "pm_s": pm_s,
        "s1_med": s1_med, "Hc": Hc, "Hd": Hd, "r": r[:, 0],
    }
    return out, diag


# =====================================================================
def main():
    frame = json.load(open(FRAME))
    assert frame["cut_offsets_from_cohort_monday"]["0"] == PARAMS["cut0_offset_days"]["value"], \
        "frame and model disagree on cut_0"

    rng = np.random.default_rng(SEED)
    P = {m: [] for m in ("cases", "deaths")}
    D = []
    done = 0
    while done < N_DRAWS:
        n = min(CHUNK, N_DRAWS - done)
        o, d = draw_chunk(rng, n)
        for m in P:
            P[m].append(o[m])
        D.append(d)
        done += n
    P = {m: np.vstack(v) for m, v in P.items()}

    # ---- per-draw deliverable quantities (identities exact by construction)
    res, qtiles = {}, {}
    for m, p in P.items():
        assert np.all(p >= -1e-12) and np.all(p <= 1 + 1e-12), m
        p = np.clip(p, 0.0, 1.0)
        # enforce monotone non-decreasing p_k draw by draw (true by construction up to fp noise)
        p = np.maximum.accumulate(p, axis=1)
        unrep = 1.0 - p[:, 0]
        late = np.diff(p, axis=1)                       # (n,4) : +1..+4
        still = 1.0 - p[:, 1:]                          # (n,4) : +1..+4
        # exact coherence on every draw
        assert np.allclose(unrep, late.sum(axis=1) + still[:, 3], atol=1e-9)
        for k in range(4):
            assert np.allclose(still[:, k], unrep - late[:, :k + 1].sum(axis=1), atol=1e-9)
        assert np.all(np.diff(still, axis=1) <= 1e-9)
        assert np.all(still[:, 0] <= unrep + 1e-9)
        res[m] = {"p": p, "unreported_this_week": unrep, "late": late, "still": still}
        qtiles[m] = {
            "unreported_this_week": {0: np.percentile(unrep, QLEVELS)},
            "late_report_fraction": {k + 1: np.percentile(late[:, k], QLEVELS) for k in range(4)},
            "still_unreported_fraction": {k + 1: np.percentile(still[:, k], QLEVELS) for k in range(4)},
        }

    # ---- write the CSV
    cwe = dt.date.fromisoformat(frame["current_week_ending"])
    rows = [HEADER]
    for m in ("cases", "deaths"):
        for quantity in ("unreported_this_week", "late_report_fraction", "still_unreported_fraction"):
            for k, vals in sorted(qtiles[m][quantity].items()):
                hz = "0" if quantity == "unreported_this_week" else f"+{k}"
                hwe = (cwe + dt.timedelta(days=7 * k)).isoformat()
                vals = np.clip(np.maximum.accumulate(vals), 0.0, 1.0)   # ascending, in [0,1]
                rows.append(",".join([
                    frame["forecast_date"], frame["anchor_date"], frame["current_week_ending"],
                    "DRC", m, quantity, hz, hwe] + [f"{v:.3f}" for v in vals]))
    os.makedirs(os.path.dirname(CSV), exist_ok=True)
    open(CSV, "w").write("\n".join(rows) + "\n")
    print("wrote", CSV, f"({len(rows) - 1} rows)")

    # ---- diagnostics
    g = np.concatenate([d["g"] for d in D])
    s1 = np.concatenate([d["s1_med"] for d in D])
    live_mu = np.concatenate([d["live_mu"] for d in D]); live_s = np.concatenate([d["live_s"] for d in D])
    pmc_mu = np.concatenate([d["pmc_mu"] for d in D]); pmc_s = np.concatenate([d["pmc_s"] for d in D])
    cte_mu = np.concatenate([d["cte_mu"] for d in D]); cte_s = np.concatenate([d["cte_s"] for d in D])
    pm_mu = np.concatenate([d["pm_mu"] for d in D]); pm_s = np.concatenate([d["pm_s"] for d in D])
    w_pm = np.concatenate([d["w_pm"] for d in D]); w_cte = np.concatenate([d["w_cte"] for d in D])

    grid = [0.5, 1.5, 2.5, 3.5, 5.5, 7.5, 10.5, 14.5, 21.5, 28.5]

    def marginal(mu_a, s_a, mu_b, s_b, w_b):
        cdf = {t: float(np.mean((1 - w_b) * lncdf(t, mu_a, s_a) + w_b * lncdf(t, mu_b, s_b)))
               for t in grid}
        # median / mean of the mixture, by draw-averaged moments
        mean = float(np.mean((1 - w_b) * np.exp(mu_a + 0.5 * s_a ** 2) +
                             w_b * np.exp(mu_b + 0.5 * s_b ** 2)))
        lo, hi = 0.01, 400.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if np.mean((1 - w_b) * lncdf(mid, mu_a, s_a) + w_b * lncdf(mid, mu_b, s_b)) < 0.5:
                lo = mid
            else:
                hi = mid
        return {"cdf": cdf, "mean_days": round(mean, 3), "median_days": round(0.5 * (lo + hi), 3)}

    # Calibration against the only individual-level anchor for this outbreak.
    # For the post-mortem channel the "specimen" is the post-mortem swab, so the
    # comparable quantity is onset -> post-mortem result.
    od_proxy = np.exp(pmc_mu)      # median of onset -> post-mortem result
    nejm = {
        "living_channel_onset_to_specimen_median_days": round(float(np.median(s1)), 3),
        "pooled_onset_to_specimen_median_days": round(
            float(np.median((1 - w_pm) * s1 + w_pm * od_proxy)), 3),
        "nejm_median_95CrI_days": [3.5, 7.8], "nejm_point_median_days": 4.8,
        "nejm_mean_days": 7.4,
    }

    diagnostics = {
        "tag": TAG, "seed": SEED, "n_draws": N_DRAWS,
        "cuts_days_after_cohort_monday": CUTS,
        "frame_echo": {k: frame[k] for k in
                       ["forecast_date", "anchor_date", "anchor_cases", "anchor_deaths",
                        "current_week_ending", "cohort_monday", "horizon_week_endings"]},
        "p_k_median": {m: [round(float(np.median(res[m]["p"][:, k])), 4) for k in range(5)]
                       for m in res},
        "conditional_weekly_delay_pmf_median": {
            m: {"lag0": round(float(np.median(res[m]["p"][:, 0])), 4),
                **{f"+{k + 1}": round(float(np.median(res[m]["late"][:, k])), 4) for k in range(4)},
                ">+4": round(float(np.median(res[m]["still"][:, 3])), 4)}
            for m in res},
        "marginal_routine_delay": {
            "cases": marginal(live_mu, live_s, pmc_mu, pmc_s, w_pm),
            "deaths": marginal(pm_mu, pm_s, cte_mu, cte_s, w_cte),
        },
        "regime_factor": {"median": round(float(np.median(g)), 4),
                          "q05": round(float(np.percentile(g, 5)), 4),
                          "q95": round(float(np.percentile(g, 95)), 4)},
        "nejm_calibration": nejm,
        "params": {k: {kk: (vv.tolist() if isinstance(vv, np.ndarray) else vv)
                       for kk, vv in v.items()} for k, v in PARAMS.items()},
    }
    json.dump(diagnostics, open(DIAG, "w"), indent=1, default=float)
    print("wrote", DIAG)
    print(json.dumps({k: diagnostics[k] for k in
                      ["p_k_median", "conditional_weekly_delay_pmf_median",
                       "marginal_routine_delay", "regime_factor", "nejm_calibration"]},
                     indent=1, default=float))

    # headline summary
    for m in ("cases", "deaths"):
        u = res[m]["unreported_this_week"]
        s4 = res[m]["still"][:, 3]
        print(f"{m:7s} unreported_this_week median {np.median(u):.3f} "
              f"[90% {np.percentile(u, 5):.3f}-{np.percentile(u, 95):.3f}]   "
              f"still_+4 median {np.median(s4):.3f} "
              f"[{np.percentile(s4, 5):.3f}-{np.percentile(s4, 95):.3f}]")
        lm = [np.median(res[m]["late"][:, k]) for k in range(4)]
        print(f"        late +1..+4 medians {['%.3f' % x for x in lm]}  "
              f"sum+still4 = {sum(lm) + np.median(s4):.3f}")


if __name__ == "__main__":
    main()
