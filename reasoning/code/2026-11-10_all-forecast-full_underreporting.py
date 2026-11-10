#!/usr/bin/env python3
"""
2026-11-10 combined forecast -- deliverables 3.4 (present-state underreporting
nowcast at the anchor 2026-11-07) and 3.5 (late reporting / backfill of the
cohort week 2026-11-02 .. 2026-11-08).

3.4 triangulates several signals into ONE reporting-rate distribution per metric
    and reports three monotone transforms of it.
3.5 draws a delay distribution (onset -> reported as confirmed; date of death ->
    reported as a confirmed death) and computes the cohort fractions on every
    scenario, so the identities hold path-wise.

3.4 and 3.5 PARTITION the missing reports: 3.4 is what never arrives, 3.5 is the
delay among what does.  The 3.5 delay distribution is conditional on eventual
reporting.

Writes reasoning/code/2026-11-10_all-forecast-full_underreporting.json

scipy is not available in this environment, so the regularised lower
incomplete gamma function is implemented here in numpy (series for
x < a+1, Lentz continued fraction otherwise) and unit-tested against the
closed forms P(1,x) = 1-exp(-x) and P(2,x) = 1-(1+x)exp(-x).
"""
import csv, json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SER  = f"{ROOT}/data/processed/DRC_numerical_data_daily.csv"
FIT  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_fit.json"
OUT  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_underreporting.json"

RNG = np.random.default_rng(1110)
N   = 400_000
QL  = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

# ===========================================================================
# 3.4  NAMED JUDGMENT CALLS
# ===========================================================================
# --- deaths ---------------------------------------------------------------
# f_f = share of TRUE deaths occurring in care (ETC / health facility).
# CUT 0.185 -> 0.175.  The REPORTED facility share of confirmed deaths fell this
# week: INSP's own daily split for the six reported days 1-7 November 2026
# (SitReps N(171), N(173)-N(177)) gives 65 deaths of confirmed cases inside
# treatment centres out of 182 confirmed deaths = 35.7%, against 39.2% over
# 28-31 October.  Facility capacity also came under strain inside the cutoff --
# the emergency department of the Mambowa general referral hospital (Biena,
# North Kivu) is closed with 18 agents in quarantine and no alternative, only
# two of Haut-Uele's eight treatment centres meet standards, and a family at
# Bolebole (Wamba) is opposing the transfer of a confirmed patient.  The TRUE
# facility share must still sit well below the reported one, because facility
# deaths are nearly all confirmed and community deaths are not.
FF_MEAN, FF_SD       = 0.175, 0.045     # truncated to [0.08, 0.34]
# q_f = probability a death in care is reported as a CONFIRMED death.
QF_MEAN, QF_SD       = 0.930, 0.040
# Observed share of REPORTED deaths that are community deaths -- the datum the
# draws are re-weighted against.  INSP's own daily split of confirmed deaths
# into community deaths confirmed by post-mortem swab and deaths of confirmed
# cases inside treatment centres, for the six reported days of the anchor week
# (data/spread-summaries/spread_summary.json, SitReps N(171), N(173)-N(177);
# 2 November has no SitRep in the repository):
#   1 Nov 20/23, 3 Nov 18/34, 4 Nov 23/32, 5 Nov 22/37, 6 Nov 22/35, 7 Nov 12/21
#   -> 117 of 182 = 0.643  (it was 87 of 143 = 0.608 at the previous anchor).
# That is exactly the quantity s_model, so it is the datum.  The sd is kept at
# 0.060: the three public statements inside the cutoff still diverge (AP/CBS19
# 27 Oct "at least half of recorded deaths occurred among people not admitted to
# treatment centres", AP/NBC 31 Oct and Manila Times 1 Nov quoting WHO's Patrick
# Otim at "about one third ... outside treatment centres, before testing",
# Actualite.cd 2 Nov relaying WHO's 16 July "about two thirds in communities"),
# and the six-day sample itself is small and swings 0.53-0.87 day to day.
S_COMM_OBS, S_COMM_SD = 0.643, 0.060
# q_c = probability a community death becomes a CONFIRMED death (alert raised
# AND body swabbed AND result returned).  CUT 0.420 -> 0.405 on the INSP record
# for 3-5 November 2026, which is worse than the record a week earlier:
#   - Ituri 4 Nov: 53 safe and dignified burials carried out of 90 alerts
#     (58.9%, against 72.5% on 30-31 Oct), 49 bodies swabbed and 22 POST-MORTEM
#     SWAB FAILURES recorded; 5 Nov: 69 of 102 alerts (67.6%), 75 of 84 bodies
#     swabbed, 16 further swab failures;
#   - North Kivu 4 Nov: 71 burials of 100 alerts with 25 postponed, 69 swabbed;
#     5 Nov: 64 burials, 61 swabbed;
#   - Tshopo: seven bodies NOT swabbed on 3 Nov for want of application of the
#     provincial decree, then two burials/two swabs on 4 Nov and one/one on
#     5 Nov; young people invaded the Meteo treatment centre at Kabondo on
#     4 Nov to seize a body by force, and tried again at Bafwasende on 5 Nov;
#   - Bas-Uele 4 Nov: two swabs carried out but two complete safe burials could
#     NOT be realised;
#   - South Kivu 4 Nov: the only lifeless body notified in the province, at the
#     Kavimvira point of entry, was not swabbed;
#   - Haut-Uele: no ring could be opened at Isiro on 4 or 5 Nov because of
#     community resistance (9 of 10 burial alerts handled with only six bodies
#     swabbed on 4 Nov).
QC_MEAN, QC_SD       = 0.405, 0.150     # truncated to [0.10, 0.90]

# --- cases ----------------------------------------------------------------
# True population case fatality for BDBV in this setting.  WIDENED this round to
# span the two literature anchors held in data/web_research/flexible_summary.json,
# which pull in opposite directions:
#  LOW  -- EClinicalMedicine, 'Bundibugyo virus disease evidence map', published
#          3 Sep 2026 (PMC13571551): meta-analysed CFR 32.8% (95% CI 25.8-40.2)
#          over 29 primary studies and 1 593 probable or confirmed BVD cases.
#          That is an ASCERTAINED CFR, so it is an upper bound on a TRUE
#          population CFR whose denominator also holds the milder infections
#          that never reach surveillance.
#  HIGH -- medRxiv 2026.09.29.26364338 (Institute for Disease Modeling, posted
#          5 Oct 2026): posterior median infection fatality ratio 0.46 from a
#          spatial branching process calibrated to the INSP series.
#  Plus this outbreak's own severe presentation in the ascertained population
#  (North Kivu reported 57-58%; >80% in displacement settings per IOM).
# Centre kept near the previous round's 0.390; the sd is raised from 0.055 to
# 0.070 and the upper truncation from 0.55 to 0.58 so the posterior is not
# falsely sharp between anchors that disagree by 13 percentage points.
CFR_TRUE_MEAN, CFR_TRUE_SD = 0.395, 0.070   # truncated to [0.25, 0.58]
# Lag (days) converting the crude ratio into an "eventual reported CFR among
# reported cases": deaths(anchor) / cases(anchor - L).  The crude same-day ratio
# 4 841/9 964 = 0.486 understates it (deaths still pending among recent cases);
# the resolved-case ratio 4 841/(4 841+2 670) = 0.645 overstates it (recoveries
# are reported late).
CFR_LAG_LO, CFR_LAG_HI     = 8, 16
# Direct statements used as a likelihood on the CASE reporting rate:
#   AP via PBS News, 13 Oct 2026 - officials say confirmed cases are "only about
#   a third of all cases";  Africa CDC 21 Aug / 2 Sep 2026 - 30-40% detected,
#   true size ~3x;  WHO 22-25 Jul 2026 - 2-4x official figures;  Geographical,
#   26 Oct 2026 - an (unverified, single-clinician) "three to four times".
RC_STATEMENT_MEAN, RC_STATEMENT_SD = 0.333, 0.075
RC_STATEMENT_WEIGHT = 1.0
RC_BOX_LO, RC_BOX_HI, RC_BOX_SOFT = 0.25, 0.50, 0.055   # soft box = 2x-4x
RC_BOX_WEIGHT = 0.6

# ===========================================================================
# 3.5  NAMED JUDGMENT CALLS  (delay from event to appearance as confirmed)
# ===========================================================================
# CASES, four-component mixture of onset -> reported as confirmed:
#  fast  : already a listed contact under follow-up.  Africa CDC (6 Oct 2026):
#          >70% of new cases arise OUTSIDE known contacts, so this share is
#          ~0.30; follow-up of LISTED contacts rose to 87.1% on 24 Oct
#          (32 697 of 37 552), against 79.7% on 20 Oct.
#  mid   : community alert -> sampling -> laboratory.  National throughput was
#          484.5 samples/day over 19-24 Oct at 15.4% positivity, with results
#          entering the same day's sitrep (the daily positives reproduce the
#          daily new confirmed cases exactly: 85, 67, 60, 88 on 19, 20, 23, 24
#          October).
#  slow  : detected only at or after death, or retrospectively (late
#          presentation, self-medication, concealment -- five hidden patients
#          found by village committees at Bakanja, Wamba, on 23 Oct).
#  recon : added only at a later reconciliation (+369 cases and +236 deaths
#          entered the series on a single day, 2026-07-22).
# fast share CUT 0.30 -> 0.26 and the mid mean RAISED 8.0 -> 8.5 days.  The
# "fast" component is a case already under contact follow-up when it falls ill,
# and national contact follow-up collapsed inside the cohort week: 84.0%
# (1 Nov), 83.9% (3 Nov), 82.7% (4 Nov), 82.6% (5 Nov), 75.4% (6 Nov) and 69.8%
# on the data of 7 Nov (ECDC, 9 Nov 2026), with Tshopo at 46-52% and
# Bafwasende's data unavailable because its response activities are stopped;
# none of Kayna's 141, Vuhovi's 587, Lubero's 301 or Mangala's 659 contacts was
# seen on the days INSP names them.  Africa CDC's standing finding that more
# than 70% of new cases arise OUTSIDE known contacts already capped this share.
# The mid mean lengthens because the bottleneck legs got worse, not the
# laboratory one: WHO reports only 53.1% of investigated suspected cases
# isolated and transferred over 26 Oct-1 Nov, and point-of-entry transfer of
# validated live alerts ran 50% on 3 and 4 November.
C_SHARE_FAST, C_SHARE_FAST_SD = 0.26, 0.07
C_SHARE_SLOW, C_SHARE_SLOW_SD = 0.25, 0.07
C_MEAN_FAST, C_SD_FAST = 4.5, 2.5
C_MEAN_MID,  C_SD_MID  = 8.5, 4.0
C_MEAN_SLOW, C_SD_SLOW = 15.0, 8.0
C_SHARE_RECON = 0.05
C_MEAN_RECON, C_SD_RECON = 26.0, 14.0
DELAY_MEAN_LOG_SD = 0.22      # uncertainty multiplier on each component mean

# DEATHS, three-component mixture of date of death -> reported confirmed death:
#  fast : the person was already a confirmed case / died in an ETC -> same or
#         next sitrep.  RAISED from 0.33 to 0.36 because deaths in treatment
#         facilities are now 38.9% of reported deaths (WHO 12-18 Oct) against
#         ~28% in early September.
#  slow : community death requiring post-mortem swab, transport and laboratory
#         confirmation; North Kivu carried 50 of 61 burials over on 24 Oct.
#  recon: later reconciliation.  RAISED 0.06 -> 0.07 this round on direct new
#         evidence that retrospective death reconciliation is active and large:
#         the Ituri harmonisation of 29 October 2026 moved the province's
#         cumulative deaths 3 436 -> 3 750 across 97% of its health zones.  That
#         particular +314 is a backfill of OLD cohorts, so it does not itself
#         belong to this cohort week; what it updates is the probability that
#         any given confirmed death reaches the national series only through a
#         later reconciliation rather than through the daily flow.
# CUT 0.36 -> 0.34: deaths inside treatment centres are 35.7% of reported
# confirmed deaths over the anchor week (65 of 182) against 38.9% for WHO's
# 12-18 October week, so fewer deaths are of people already confirmed.
D_SHARE_FAST, D_SHARE_FAST_SD = 0.34, 0.08
D_MEAN_FAST, D_SD_FAST = 1.5, 1.2
D_MEAN_SLOW, D_SD_SLOW = 5.5, 3.5
D_SHARE_RECON = 0.07
D_MEAN_RECON, D_SD_RECON = 26.0, 14.0


def trunc_normal(mean, sd, lo, hi, n):
    return np.clip(RNG.normal(mean, sd, size=n), lo, hi)


_LGAMMA = np.vectorize(math.lgamma, otypes=[float])


def gammainc_P(a, x, iters=240):
    """Regularised lower incomplete gamma P(a, x), vectorised, no scipy.

    Series expansion where x < a + 1, Lentz continued fraction for Q elsewhere.
    """
    a = np.asarray(a, float); x = np.broadcast_to(np.asarray(x, float), a.shape).copy()
    out = np.zeros_like(a)
    pos = x > 0
    lg = _LGAMMA(a)
    # --- series branch -------------------------------------------------------
    m_ser = pos & (x < a + 1.0)
    if m_ser.any():
        aa = a[m_ser]; xx = x[m_ser]
        ap = aa.copy(); term = 1.0 / aa; summ = term.copy()
        for _ in range(iters):
            ap = ap + 1.0
            term = term * xx / ap
            summ = summ + term
        out[m_ser] = summ * np.exp(-xx + aa * np.log(xx) - lg[m_ser])
    # --- continued-fraction branch ------------------------------------------
    m_cf = pos & ~m_ser
    if m_cf.any():
        aa = a[m_cf]; xx = x[m_cf]
        tiny = 1e-300
        b = xx + 1.0 - aa
        c = np.full_like(b, 1.0 / tiny)
        d = 1.0 / np.where(np.abs(b) < tiny, tiny, b)
        h = d.copy()
        for i in range(1, iters + 1):
            an = -i * (i - aa)
            b = b + 2.0
            d = an * d + b
            d = np.where(np.abs(d) < tiny, tiny, d)
            c = b + an / c
            c = np.where(np.abs(c) < tiny, tiny, c)
            d = 1.0 / d
            h = h * (d * c)
        q = np.exp(-xx + aa * np.log(xx) - lg[m_cf]) * h
        out[m_cf] = 1.0 - q
    return np.clip(out, 0.0, 1.0)


def _test_gammainc():
    xs = np.array([0.1, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 34.0])
    p1 = gammainc_P(np.ones_like(xs), xs)
    p2 = gammainc_P(np.full_like(xs, 2.0), xs)
    e1 = 1.0 - np.exp(-xs)
    e2 = 1.0 - (1.0 + xs) * np.exp(-xs)
    err = max(float(np.max(np.abs(p1 - e1))), float(np.max(np.abs(p2 - e2))))
    assert err < 1e-10, err
    return err


def gamma_cdf(x, mean, sd):
    """CDF of a gamma with the given mean and sd, evaluated at scalar x."""
    shape = (mean / sd) ** 2
    scale = sd ** 2 / mean
    return gammainc_P(shape, np.asarray(x, float) / scale)


def main():
    print('gammainc_P unit test max |err| = %.2e' % _test_gammainc())
    fit = json.load(open(FIT))
    anchor = dt.date.fromisoformat(fit["anchor_date"])
    cwe = dt.date.fromisoformat(fit["current_week_ending"])
    cum_c, cum_d = {}, {}
    for r in csv.DictReader(open(SER)):
        d = dt.date.fromisoformat(r["date"])
        if d > anchor:
            continue
        if r["national_cumulative_confirmed_cases"].strip():
            cum_c[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            cum_d[d] = int(r["national_cumulative_confirmed_deaths"])
    A_C, A_D = cum_c[anchor], cum_d[anchor]
    res = {"anchor_date": anchor.isoformat(), "current_week_ending": cwe.isoformat(),
           "anchor_cases": A_C, "anchor_deaths": A_D,
           "crude_reported_cfr": A_D / A_C}

    # ---------------- 3.4 deaths -----------------------------------------
    ff = trunc_normal(FF_MEAN, FF_SD, 0.08, 0.34, N)
    qf = trunc_normal(QF_MEAN, QF_SD, 0.80, 0.99, N)
    qc = trunc_normal(QC_MEAN, QC_SD, 0.10, 0.90, N)
    rD = ff * qf + (1 - ff) * qc
    s_model = (1 - ff) * qc / rD
    wD = np.exp(-0.5 * ((s_model - S_COMM_OBS) / S_COMM_SD) ** 2)

    # ---------------- 3.4 cases ------------------------------------------
    lags = np.arange(CFR_LAG_LO, CFR_LAG_HI + 1)
    denom = []
    for L in lags:
        d = anchor - dt.timedelta(int(L))
        if d not in cum_c:                       # 2026-10-07/08 carry no value
            d = max(x for x in cum_c if x <= d)
        denom.append(cum_c[d])
    denom = np.array(denom, float)
    cfr_rep_grid = A_D / denom
    lag = RNG.integers(CFR_LAG_LO, CFR_LAG_HI + 1, size=N)
    cfr_rep = cfr_rep_grid[lag - CFR_LAG_LO]
    cfr_true = trunc_normal(CFR_TRUE_MEAN, CFR_TRUE_SD, 0.25, 0.58, N)
    rC = np.clip(rD * cfr_true / cfr_rep, 0.02, 1.0)

    w_state = np.exp(-0.5 * ((rC - RC_STATEMENT_MEAN) / RC_STATEMENT_SD) ** 2) ** RC_STATEMENT_WEIGHT
    below = np.clip(RC_BOX_LO - rC, 0, None) / RC_BOX_SOFT
    above = np.clip(rC - RC_BOX_HI, 0, None) / RC_BOX_SOFT
    w_box = np.exp(-0.5 * (below ** 2 + above ** 2)) ** RC_BOX_WEIGHT
    # ONE joint posterior: the community-death datum and the direct statements
    # are evidence about the SAME draw, so both metrics carry the same weights.
    wJ = wD * w_state * w_box
    wJ = wJ / wJ.sum()

    def wq(x, w, qs):
        o = np.argsort(x); xs = x[o]; ws = w[o]
        cw = np.cumsum(ws) - 0.5 * ws
        cw /= ws.sum()
        return np.interp(np.array(qs) / 100.0, cw, xs)

    out_rows = {}
    for metric, r in (("cases", rC), ("deaths", rD)):
        rr = wq(r, wJ, QL)
        out_rows[metric] = {
            "reporting_rate": [round(float(v), 3) for v in rr],
            "underreporting_rate": [round(float(1 - v), 3) for v in rr[::-1]],
            "underreporting_factor": [round(float(1.0 / v), 2) for v in rr[::-1]],
            "mean": float(np.average(r, weights=wJ)),
        }
    res["underreporting"] = out_rows
    res["cfr_rep_grid"] = {int(L): round(float(v), 4) for L, v in zip(lags, cfr_rep_grid)}
    res["weighted_cfr_rep_median"] = float(wq(cfr_rep, wJ, [50])[0])
    res["weighted_cfr_true_median"] = float(wq(cfr_true, wJ, [50])[0])
    res["weighted_qc_median"] = float(wq(qc, wJ, [50])[0])
    res["weighted_ff_median"] = float(wq(ff, wJ, [50])[0])
    res["weighted_s_comm_median"] = float(wq(s_model, wJ, [50])[0])
    res["implied_true_cases_median"] = float(A_C / out_rows["cases"]["reporting_rate"][9])
    res["implied_true_deaths_median"] = float(A_D / out_rows["deaths"]["reporting_rate"][9])
    res["implied_true_cfr_from_medians"] = float(
        (A_D / out_rows["deaths"]["reporting_rate"][9]) / (A_C / out_rows["cases"]["reporting_rate"][9]))

    # ---------------- 3.5 late reporting ----------------------------------
    M = 60_000
    ages = np.arange(0, 7)            # cohort days 2026-11-02 .. 2026-11-08
    horizons = [0, 7, 14, 21, 28]

    def mixture_cdf(shares, means, sds):
        res_ = []
        for h in horizons:
            F = np.zeros(M)
            for sh, mu, sd in zip(shares, means, sds):
                acc = np.zeros(M)
                for a in ages:
                    acc += gamma_cdf(a + h, mu, sd)
                F += sh * acc / len(ages)
            res_.append(F)
        return np.array(res_).T

    sf = np.clip(RNG.normal(C_SHARE_FAST, C_SHARE_FAST_SD, M), 0.10, 0.55)
    ss = np.clip(RNG.normal(C_SHARE_SLOW, C_SHARE_SLOW_SD, M), 0.05, 0.50)
    sr = np.clip(RNG.normal(C_SHARE_RECON, 0.025, M), 0.0, 0.15)
    sm = np.clip(1 - sf - ss - sr, 0.05, 0.85)
    tot = sf + ss + sm + sr; sf, ss, sm, sr = sf / tot, ss / tot, sm / tot, sr / tot
    mf = C_MEAN_FAST * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    mm = C_MEAN_MID * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    ms = C_MEAN_SLOW * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    mr = C_MEAN_RECON * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    FC = mixture_cdf([sf, sm, ss, sr], [mf, mm, ms, mr],
                     [C_SD_FAST * mf / C_MEAN_FAST, C_SD_MID * mm / C_MEAN_MID,
                      C_SD_SLOW * ms / C_MEAN_SLOW, C_SD_RECON * mr / C_MEAN_RECON])
    mean_delay_cases = sf * mf + sm * mm + ss * ms + sr * mr

    df = np.clip(RNG.normal(D_SHARE_FAST, D_SHARE_FAST_SD, M), 0.10, 0.60)
    dr = np.clip(RNG.normal(D_SHARE_RECON, 0.03, M), 0.0, 0.18)
    ds = np.clip(1 - df - dr, 0.05, 0.90)
    tot = df + ds + dr; df, ds, dr = df / tot, ds / tot, dr / tot
    dmf = D_MEAN_FAST * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    dms = D_MEAN_SLOW * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    dmr = D_MEAN_RECON * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    FD = mixture_cdf([df, ds, dr], [dmf, dms, dmr],
                     [D_SD_FAST * dmf / D_MEAN_FAST, D_SD_SLOW * dms / D_MEAN_SLOW,
                      D_SD_RECON * dmr / D_MEAN_RECON])
    mean_delay_deaths = df * dmf + ds * dms + dr * dmr

    late = {}
    for metric, F, md in (("cases", FC, mean_delay_cases), ("deaths", FD, mean_delay_deaths)):
        unrep = 1.0 - F[:, 0]
        lrf = [F[:, k + 1] - F[:, k] for k in range(4)]
        still = [1.0 - F[:, k + 1] for k in range(4)]
        ident = float(np.max(np.abs(unrep - (sum(lrf) + still[3]))))
        ident2 = float(max(np.max(np.abs(still[k] - (unrep - sum(lrf[:k + 1])))) for k in range(4)))
        late[metric] = {
            "unreported_this_week": [round(float(v), 3) for v in np.percentile(unrep, QL)],
            "late_report_fraction": [[round(float(v), 3) for v in np.percentile(x, QL)] for x in lrf],
            "still_unreported_fraction": [[round(float(v), 3) for v in np.percentile(x, QL)] for x in still],
            "max_pathwise_identity_error": ident,
            "max_pathwise_identity2_error": ident2,
            "median_mean_delay_days": float(np.median(md)),
            "median_unreported_this_week": float(np.median(unrep)),
            "median_late": [float(np.median(x)) for x in lrf],
            "median_still": [float(np.median(x)) for x in still],
        }
    res["late_reporting"] = late

    # ---- coherence: share of the cohort's TRUE events reported by +k -------
    coh = {}
    for metric, F in (("cases", FC), ("deaths", FD)):
        rr_med = out_rows[metric]["reporting_rate"][9]
        coh[metric] = {
            "reporting_rate_median": rr_med,
            "share_of_true_cohort_reported_by_plus_k":
                [round(rr_med * (1 - float(np.median(1 - F[:, k + 1]))), 4) for k in range(4)],
        }
    res["cohort_coherence"] = coh
    res["params"] = {k: v for k, v in globals().items()
                     if k.isupper() and isinstance(v, (int, float))}
    json.dump(res, open(OUT, "w"), indent=1)

    print("anchor", anchor, A_C, A_D, " crude reported CFR %.4f" % (A_D / A_C))
    print("lag-shifted reported CFR grid:", res["cfr_rep_grid"])
    for m in ("cases", "deaths"):
        rr = out_rows[m]["reporting_rate"]
        print(f"\n{m}: reporting_rate lo90 {rr[0]} lo50 {rr[4]} median {rr[9]} hi50 {rr[14]} hi90 {rr[18]}")
        print(f"      underreporting_rate median {out_rows[m]['underreporting_rate'][9]}"
              f"  factor median {out_rows[m]['underreporting_factor'][9]}")
    print("\nweighted medians: reported CFR %.4f  true CFR %.4f  q_c %.3f  f_f %.3f  s_comm %.3f"
          % (res["weighted_cfr_rep_median"], res["weighted_cfr_true_median"],
             res["weighted_qc_median"], res["weighted_ff_median"], res["weighted_s_comm_median"]))
    print("implied true cases %.0f, true deaths %.0f, implied true CFR %.3f"
          % (res["implied_true_cases_median"], res["implied_true_deaths_median"],
             res["implied_true_cfr_from_medians"]))
    for m in ("cases", "deaths"):
        L = late[m]
        print(f"\n{m} late reporting: median mean delay {L['median_mean_delay_days']:.2f} d")
        print("  unreported_this_week median", L["unreported_this_week"][9],
              " 90%", L["unreported_this_week"][0], L["unreported_this_week"][18])
        print("  late_report medians", [round(x, 3) for x in L["median_late"]])
        print("  still_unreported medians", [round(x, 3) for x in L["median_still"]])
        print("  identity residuals (path-wise) %.2e / %.2e"
              % (L["max_pathwise_identity_error"], L["max_pathwise_identity2_error"]))
        print("  median residual unreported - (sum late + still_+4) = %+.4f"
              % (L["median_unreported_this_week"] - (sum(L["median_late"]) + L["median_still"][3])))
    print("\ncohort coherence reporting_rate x (1 - still_unreported_+k):")
    for m in ("cases", "deaths"):
        print(" ", m, res["cohort_coherence"][m])


if __name__ == "__main__":
    main()
