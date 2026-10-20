#!/usr/bin/env python3
"""
2026-10-20 combined forecast -- deliverables 3.4 (present-state underreporting
nowcast at the anchor) and 3.5 (recent-week late reporting / backfill).

3.4 triangulates several signals into ONE reporting-rate distribution per metric
    and reports three monotone transforms of it.
3.5 draws a delay distribution (onset -> reported-as-confirmed, death -> reported)
    and computes the cohort fractions on every scenario, so the identities hold
    path-wise.

Writes reasoning/code/2026-10-20_all-forecast-full_underreporting.json
"""
import csv, json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SER  = f"{ROOT}/data/processed/DRC_numerical_data_daily.csv"
FIT  = f"{ROOT}/reasoning/code/2026-10-20_all-forecast-full_fit.json"
OUT  = f"{ROOT}/reasoning/code/2026-10-20_all-forecast-full_underreporting.json"

RNG = np.random.default_rng(1020)
N   = 400_000
QL  = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

# ===========================================================================
# 3.4  NAMED JUDGMENT CALLS
# ===========================================================================
# --- deaths -----------------------------------------------------------------
# f_f = share of TRUE deaths that occur in care (ETC / health facility).  IOM
# (plan revised Sep 2026) records "nearly three-quarters of reported deaths
# occurring within communities" at 1 Sep 2026; Africa CDC (6 Oct 2026, via AP)
# puts deaths outside treatment centres at ">=60%"; INSP single-day Ituri
# snapshots have run 74%-97%.  Because facility deaths are nearly all confirmed
# and community deaths are not, the TRUE facility share is lower than the
# reported facility share (~0.27).
FF_MEAN, FF_SD       = 0.160, 0.040     # truncated to [0.07, 0.30]
# q_f = probability a death in care is reported as a CONFIRMED death.
QF_MEAN, QF_SD       = 0.930, 0.040
# Observed share of REPORTED deaths that are community deaths (the datum the
# draw is re-weighted against).
S_COMM_OBS, S_COMM_SD = 0.720, 0.055
# q_c prior: community death -> post-mortem swab -> laboratory confirmation.
# INSP early-October: 20.8%-32.3% of post-mortem sampling attempts defeated by
# resistance; North Kivu notified 41.4% then 60.9% of expected community alerts
# and carried 37-51 bodies over; Bas-Uele has no functioning alert network.
QC_MEAN, QC_SD       = 0.430, 0.150     # truncated to [0.10, 0.90]

# --- cases ------------------------------------------------------------------
# True population case-fatality for BDBV in this setting.  Historical benchmark
# 25%-51% (BMC Infect Dis scoping review, 9 Jul 2026) and 25%-50% (CDC MMWR,
# 11 Jun 2026); this outbreak presents severely (displacement-setting CFR >80%
# per IOM; North Kivu reported 57-58%), but the true denominator includes
# milder, never-ascertained infections.
CFR_TRUE_MEAN, CFR_TRUE_SD = 0.390, 0.055   # truncated to [0.25, 0.55]
# Lag (days) used to convert the reported crude ratio into an "eventual reported
# CFR among reported cases": deaths(anchor) / cases(anchor - L).
CFR_LAG_LO, CFR_LAG_HI     = 8, 16
# Direct statements used as a likelihood on the case reporting rate:
#   AP via PBS News, 13 Oct 2026 - officials say confirmed cases are "only about
#   a third of all cases";  Africa CDC (21 Aug / 2 Sep 2026) 30-40% detected,
#   true size ~3x;  WHO (22-25 Jul 2026) 2-4x official figures.
RC_STATEMENT_MEAN, RC_STATEMENT_SD = 0.333, 0.075
RC_STATEMENT_WEIGHT = 1.0          # relative weight of that likelihood term
# soft box 2x-4x  ->  reporting rate in [0.25, 0.50]
RC_BOX_LO, RC_BOX_HI, RC_BOX_SOFT = 0.25, 0.50, 0.055
RC_BOX_WEIGHT = 0.6

# ===========================================================================
# 3.5  NAMED JUDGMENT CALLS  (delay from event to appearance as confirmed)
# ===========================================================================
# CASES, three-component mixture of onset -> reported-as-confirmed:
#  fast  : the case was already a listed contact under follow-up.  Africa CDC
#          (6 Oct 2026): >70% of new cases arise OUTSIDE known contacts, so this
#          share is ~0.30; follow-up of listed contacts ran ~80% in mid-October.
#  mid   : self-presentation / alert from the community, then sampling and lab.
#          National laboratory throughput is 455 samples/day at ~15% positivity
#          with results entering the same day's sitrep.
#  slow  : detected only at or after death, or retrospectively in an
#          investigation (late presentation, self-medication, fear of hospitals).
C_SHARE_FAST, C_SHARE_FAST_SD = 0.30, 0.07
C_SHARE_SLOW, C_SHARE_SLOW_SD = 0.25, 0.07
C_MEAN_FAST, C_SD_FAST = 4.5, 2.5
C_MEAN_MID,  C_SD_MID  = 8.0, 4.0
C_MEAN_SLOW, C_SD_SLOW = 15.0, 8.0
#  recon : added only at a later data reconciliation (precedent: +369 cases and
#          +236 deaths entered the national series on a single day, 2026-07-22;
#          Africa CDC described a backlog of unrecorded cases and deaths on
#          30 July 2026).
C_SHARE_RECON = 0.05
C_MEAN_RECON, C_SD_RECON = 26.0, 14.0
# uncertainty multiplier on each component mean (log sd)
DELAY_MEAN_LOG_SD = 0.22

# DEATHS, two-component mixture of date-of-death -> reported confirmed death:
#  fast : the person was already a confirmed case / died in an ETC -> same or
#         next sitrep.
#  slow : community death requiring post-mortem swab, transport and laboratory
#         confirmation; North Kivu carried 37-51 bodies over day to day.
D_SHARE_FAST, D_SHARE_FAST_SD = 0.33, 0.08
D_MEAN_FAST, D_SD_FAST = 1.5, 1.2
D_MEAN_SLOW, D_SD_SLOW = 5.5, 3.5
D_SHARE_RECON = 0.06
D_MEAN_RECON, D_SD_RECON = 26.0, 14.0

# Never-reported cases/deaths belong to 3.4, so 3.5 conditions on EVENTUAL
# reporting: the delay distribution above is the distribution among those that
# are eventually reported.

def trunc_normal(mean, sd, lo, hi, n):
    x = RNG.normal(mean, sd, size=n)
    return np.clip(x, lo, hi)

def gamma_cdf(x, mean, sd):
    """Gamma CDF with the given mean/sd, vectorised over draws and x."""
    from scipy.stats import gamma
    shape = (mean / sd) ** 2
    scale = sd ** 2 / mean
    return gamma.cdf(x, a=shape, scale=scale)

def main():
    fit = json.load(open(FIT))
    anchor = dt.date.fromisoformat(fit["anchor_date"])
    cwe = dt.date.fromisoformat(fit["current_week_ending"])
    cum_c, cum_d = {}, {}
    for r in csv.DictReader(open(SER)):
        d = dt.date.fromisoformat(r["date"])
        if r["national_cumulative_confirmed_cases"].strip():
            cum_c[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            cum_d[d] = int(r["national_cumulative_confirmed_deaths"])
    A_C, A_D = cum_c[anchor], cum_d[anchor]

    res = {"anchor_date": anchor.isoformat(), "current_week_ending": cwe.isoformat(),
           "anchor_cases": A_C, "anchor_deaths": A_D,
           "crude_reported_cfr": A_D / A_C, "params": {}}

    # ---------------- 3.4 deaths ----------------------------------------
    ff = trunc_normal(FF_MEAN, FF_SD, 0.07, 0.30, N)
    qf = trunc_normal(QF_MEAN, QF_SD, 0.80, 0.99, N)
    qc = trunc_normal(QC_MEAN, QC_SD, 0.10, 0.90, N)
    rD = ff * qf + (1 - ff) * qc
    s_model = (1 - ff) * qc / rD                      # modelled reported community share
    wD = np.exp(-0.5 * ((s_model - S_COMM_OBS) / S_COMM_SD) ** 2)
    wD = wD / wD.sum()

    # ---------------- 3.4 cases -----------------------------------------
    lag = RNG.integers(CFR_LAG_LO, CFR_LAG_HI + 1, size=N)
    denom = np.array([cum_c.get(anchor - dt.timedelta(int(L)),
                                cum_c[max(d for d in cum_c if d <= anchor - dt.timedelta(int(L)))])
                      for L in np.arange(CFR_LAG_LO, CFR_LAG_HI + 1)])
    cfr_rep_grid = A_D / denom
    cfr_rep = cfr_rep_grid[lag - CFR_LAG_LO]
    cfr_true = trunc_normal(CFR_TRUE_MEAN, CFR_TRUE_SD, 0.25, 0.55, N)
    rC = np.clip(rD * cfr_true / cfr_rep, 0.02, 1.0)

    # re-weight with the direct statements
    w_state = np.exp(-0.5 * ((rC - RC_STATEMENT_MEAN) / RC_STATEMENT_SD) ** 2) ** RC_STATEMENT_WEIGHT
    below = np.clip(RC_BOX_LO - rC, 0, None) / RC_BOX_SOFT
    above = np.clip(rC - RC_BOX_HI, 0, None) / RC_BOX_SOFT
    w_box = np.exp(-0.5 * (below ** 2 + above ** 2)) ** RC_BOX_WEIGHT
    wC = wD * w_state * w_box
    wC = wC / wC.sum()

    def wq(x, w, qs):
        o = np.argsort(x); xs = x[o]; ws = w[o]
        cw = np.cumsum(ws) - 0.5 * ws
        cw /= ws.sum()
        return np.interp(np.array(qs) / 100.0, cw, xs)

    # ONE joint posterior: the community-death datum and the direct statements
    # are evidence about the same draw, so both metrics use the same weights.
    out_rows = {}
    for metric, r, w in (("cases", rC, wC), ("deaths", rD, wC)):
        rr = wq(r, w, QL)
        out_rows[metric] = {
            "reporting_rate": [round(float(v), 3) for v in rr],
            "underreporting_rate": [round(float(1 - v), 3) for v in rr[::-1]],
            "underreporting_factor": [round(float(1.0 / v), 2) for v in rr[::-1]],
            "mean": float(np.average(r, weights=w)),
        }
    res["underreporting"] = out_rows
    res["cfr_rep_grid"] = {int(L): float(A_D / cum_c[anchor - dt.timedelta(int(L))])
                           for L in range(CFR_LAG_LO, CFR_LAG_HI + 1)
                           if anchor - dt.timedelta(int(L)) in cum_c}
    res["weighted_cfr_rep_median"] = float(wq(cfr_rep, wC, [50])[0])
    res["weighted_cfr_true_median"] = float(wq(cfr_true, wC, [50])[0])
    res["weighted_qc_median_deaths"] = float(wq(qc, wC, [50])[0])
    res["weighted_ff_median_deaths"] = float(wq(ff, wC, [50])[0])
    res["implied_true_cases_median"] = float(A_C / out_rows["cases"]["reporting_rate"][9])
    res["implied_true_deaths_median"] = float(A_D / out_rows["deaths"]["reporting_rate"][9])
    res["implied_true_cfr_median"] = float(wq(cfr_true, wC, [50])[0])

    # ---------------- 3.5 late reporting --------------------------------
    M = 60_000
    def mixture_tail(shares, means, sds, ages, horizons):
        """Return arrays (M, len(horizons)+1) of cohort-average CDF at age+7k."""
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

    ages = np.arange(0, 7)          # 2026-10-18 back to 2026-10-12
    horizons = [0, 7, 14, 21, 28]

    # cases
    sf = np.clip(RNG.normal(C_SHARE_FAST, C_SHARE_FAST_SD, M), 0.10, 0.55)
    ss = np.clip(RNG.normal(C_SHARE_SLOW, C_SHARE_SLOW_SD, M), 0.05, 0.50)
    sr = np.clip(RNG.normal(C_SHARE_RECON, 0.025, M), 0.0, 0.15)
    sm = np.clip(1 - sf - ss - sr, 0.05, 0.85)
    tot = sf + ss + sm + sr; sf, ss, sm, sr = sf/tot, ss/tot, sm/tot, sr/tot
    mf = C_MEAN_FAST * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    mm = C_MEAN_MID  * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    ms = C_MEAN_SLOW * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    mr = C_MEAN_RECON * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    FC = mixture_tail([sf, sm, ss, sr], [mf, mm, ms, mr],
                      [C_SD_FAST * mf / C_MEAN_FAST, C_SD_MID * mm / C_MEAN_MID,
                       C_SD_SLOW * ms / C_MEAN_SLOW, C_SD_RECON * mr / C_MEAN_RECON],
                      ages, horizons)
    mean_delay_cases = sf*mf + sm*mm + ss*ms + sr*mr

    # deaths
    df = np.clip(RNG.normal(D_SHARE_FAST, D_SHARE_FAST_SD, M), 0.10, 0.60)
    dr = np.clip(RNG.normal(D_SHARE_RECON, 0.03, M), 0.0, 0.18)
    ds = np.clip(1 - df - dr, 0.05, 0.90)
    tot = df + ds + dr; df, ds, dr = df/tot, ds/tot, dr/tot
    dmf = D_MEAN_FAST * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    dms = D_MEAN_SLOW * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    dmr = D_MEAN_RECON * np.exp(RNG.normal(0, DELAY_MEAN_LOG_SD, M))
    FD = mixture_tail([df, ds, dr], [dmf, dms, dmr],
                      [D_SD_FAST * dmf / D_MEAN_FAST, D_SD_SLOW * dms / D_MEAN_SLOW,
                       D_SD_RECON * dmr / D_MEAN_RECON], ages, horizons)
    mean_delay_deaths = df*dmf + ds*dms + dr*dmr

    late = {}
    for metric, F, md in (("cases", FC, mean_delay_cases), ("deaths", FD, mean_delay_deaths)):
        unrep = 1.0 - F[:, 0]                                  # horizon 0
        lrf   = [F[:, k+1] - F[:, k] for k in range(4)]        # incremental
        still = [1.0 - F[:, k+1] for k in range(4)]            # cumulative
        # path-wise identity check
        ident = np.max(np.abs(unrep - (sum(lrf) + still[3])))
        late[metric] = {
            "unreported_this_week": [round(float(v), 3) for v in np.percentile(unrep, QL)],
            "late_report_fraction": [[round(float(v), 3) for v in np.percentile(x, QL)] for x in lrf],
            "still_unreported_fraction": [[round(float(v), 3) for v in np.percentile(x, QL)] for x in still],
            "max_pathwise_identity_error": float(ident),
            "median_mean_delay_days": float(np.median(md)),
            "median_unreported_this_week": float(np.median(unrep)),
            "median_still": [float(np.median(x)) for x in still],
        }
    res["late_reporting"] = late

    # ---------------- coherence: share of the cohort's TRUE events reported ----
    coh = {}
    for metric, F in (("cases", FC), ("deaths", FD)):
        rr_med = out_rows[metric]["reporting_rate"][9]
        coh[metric] = {"reporting_rate_median": rr_med,
                       "share_of_true_cohort_reported_by_plus_k":
                       [round(rr_med * (1 - float(np.median(1 - F[:, k+1]))), 4) for k in range(4)]}
    res["cohort_coherence"] = coh

    res["params"] = {k: v for k, v in globals().items()
                     if k.isupper() and isinstance(v, (int, float))}
    json.dump(res, open(OUT, "w"), indent=1)

    print("anchor", anchor, A_C, A_D, " crude reported CFR %.4f" % (A_D/A_C))
    print("lag-shifted reported CFR grid:", {k: round(v,4) for k, v in res["cfr_rep_grid"].items()})
    for m in ("cases", "deaths"):
        rr = out_rows[m]["reporting_rate"]
        print(f"\n{m}: reporting_rate  lo90 {rr[0]} lo50 {rr[4]} median {rr[9]} hi50 {rr[14]} hi90 {rr[18]}")
        print(f"      underreporting_factor median {out_rows[m]['underreporting_factor'][9]}")
    print("\nmedian eventual reported CFR (weighted) %.4f ; median true CFR %.4f"
          % (res["weighted_cfr_rep_median"], res["weighted_cfr_true_median"]))
    print("median q_c (community death confirmed) %.3f ; median f_f %.3f"
          % (res["weighted_qc_median_deaths"], res["weighted_ff_median_deaths"]))
    for m in ("cases", "deaths"):
        L = late[m]
        print(f"\n{m} late reporting: mean delay {L['median_mean_delay_days']:.2f} d")
        print("  unreported_this_week median", L["unreported_this_week"][9],
              " 90%", L["unreported_this_week"][0], L["unreported_this_week"][18])
        print("  late_report medians", [x[9] for x in L["late_report_fraction"]])
        print("  still_unreported medians", [x[9] for x in L["still_unreported_fraction"]])
        print("  max path-wise identity error %.2e" % L["max_pathwise_identity_error"])
    print("\ncohort coherence (reporting_rate x (1-still_unreported_+k)):")
    for m in ("cases", "deaths"):
        print(" ", m, res["cohort_coherence"][m])


if __name__ == "__main__":
    main()
