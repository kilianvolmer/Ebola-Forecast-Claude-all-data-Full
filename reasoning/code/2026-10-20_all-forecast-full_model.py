#!/usr/bin/env python3
"""
2026-10-20 combined forecast -- STEP 3: joint Monte-Carlo predictive model for
reported CONFIRMED cases and deaths in DRC, 2026-10-19 .. 2026-11-15.

One joint distribution of daily reported counts serves BOTH deliverable 3.1
(Numbers) and deliverable 3.2 (Turning points): the regime probabilities are
obtained by classifying each simulated path, never the median.

Outputs reasoning/code/2026-10-20_all-forecast-full_draws.json
"""
import json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT  = f"{ROOT}/reasoning/code/2026-10-20_all-forecast-full_fit.json"
OUT  = f"{ROOT}/reasoning/code/2026-10-20_all-forecast-full_draws.json"

RNG = np.random.default_rng(20261020)
NDRAW = 400_000

# ===========================================================================
# NAMED JUDGMENT CALLS  (each one is documented with the evidence it rests on)
# ===========================================================================

# --- growth ---------------------------------------------------------------
# Prior sd on the true weekly log-growth of REPORTED confirmed counts.  A mature
# filovirus outbreak at ~480 confirmed cases/week does not plausibly change its
# weekly growth by more than ~+/-12%/wk sustained; tau=0.06 puts that at 2 sd.
# It is also the regulariser that stops a short window whose first week happens
# to be a trough (w/e 2026-09-27 = 383) from being extrapolated at +7.9%/wk.
GROWTH_PRIOR_SD_WK = 0.060
# Extra structural inflation of each window's posterior sd: the windows disagree
# about sign, and the 2026 rolling-origin evaluation of this outbreak
# (medRxiv 2026-07-30) found published 80% intervals covering only 41-67%.
GROWTH_SE_INFLATE  = 1.45
# Day-to-day random walk on the growth rate (per day, log scale): lets the
# regime drift inside the window; calibrated so the +4 weekly log-sd from drift
# alone is ~0.09.
GROWTH_RW_SD_DAY   = 0.0065
# One-off regime step somewhere in the window (probability, and its size sd/wk).
P_REGIME_STEP      = 0.33
REGIME_STEP_SD_WK  = 0.075

# --- level ----------------------------------------------------------------
# Blend of three anchor-level estimators (per-day, day-of-week neutral):
#   BMA intercept of the log-linear fits, the 7-day rate, the 14-day rate.
LEVEL_W_BMA, LEVEL_W_7D, LEVEL_W_14D = 0.40, 0.35, 0.25
# Multiplicative uncertainty on the anchor level (log sd).  The three estimators
# for cases span 67.8-69.5/day (<2.5%), so this is dominated by the risk that the
# last week is itself unrepresentative rather than by estimator disagreement.
LEVEL_LOG_SD       = 0.055

# --- death/case coupling --------------------------------------------------
# Deaths follow the same latent reported-activity path; their growth differs by
# Delta, whose mean is the BMA difference shrunk toward 0 (the two metrics are
# co-reported on the same INSP sitrep day, and the weekly death:case ratio has
# been range-bound 0.455-0.503 for eight weeks).
DC_GROWTH_SHRINK   = 0.50
# sd of the weekly log death:case ratio around its own trend -> Delta spread.
DC_DELTA_SD_WK     = 0.022
# Correlation of the case and death anchor-level errors (same sitrep, same day).
DC_LEVEL_CORR      = 0.65
# Shared daily "reporting activity" multiplier (log sd) applied to BOTH metrics:
# produces the observed same-day co-movement of cases and deaths.
SHARED_DAY_LOG_SD  = 0.055

# --- reporting-layer events in the window ---------------------------------
# (1) North Kivu package in force from Mon 2026-10-19: one-week ban on travellers
#     from Ituri, passenger limits, gatherings/nightclubs/competitions suspended,
#     funerals capped at 20, public administrations on minimum service for ONE
#     MONTH, preceded by the one-day 'Stop Ebola' shutdown of 19 October.
#     North Kivu is ~40% of national notifications (MSF, 5 Oct, via Al Jazeera
#     11 Oct 2026).  Reporting effect: a transient notification dip with catch-up.
P_NPI_REPORT_DIP   = 0.55
NPI_DIP_MEAN       = 0.030      # mean fractional loss of week +1 notifications
NPI_DIP_SD         = 0.030
NPI_CATCHUP_SHARE  = 0.60       # share of the lost notifications recovered in +2
# (2) Transmission effect of the same package.  Funeral caps and movement limits
#     plausibly cut transmission, but the entry ban is one week only, adherence
#     is reported as inconsistent (Actualite.cd 19 Oct) and the reported-case
#     effect lags ~2 generations, so it can only show from week +3.
P_NPI_TRANSMISSION = 0.45
NPI_GROWTH_EFFECT  = 0.015      # per-week reduction in growth, from week +3
# (3) Health-worker strike notice of 15 Oct (Beni-Butembo-Lubero), 14 days'
#     notice -> earliest action ~29 Oct, i.e. week +2/+3.
P_STRIKE           = 0.35
STRIKE_LOSS_MEAN   = 0.10       # fractional loss of notifications while on
STRIKE_LOSS_SD     = 0.05
STRIKE_CATCHUP     = 0.50
# (4) Backlog/reconciliation release (precedent: +369 cases in one day on
#     2026-07-22; Africa CDC backlog statement of 30 July 2026).
P_BACKLOG          = 0.15
BACKLOG_MEAN       = 0.12
BACKLOG_SD         = 0.06
# (5) Pharmaceutical effect inside the window: assessed and set to ZERO mean.
#     Ervebo is compassionate/research use only (WHO SAGE, 19 Aug 2026);
#     coverage at the anchor is 322/7,105 in Beni (4.5%) and ~857-900/20,000 in
#     the Ituri BRAVO study (~4%); the Tumaini ring trial was still 'not yet
#     recruiting' at its 20 Oct estimated start.  Frontline workers are a small
#     share of cases and no efficacy against BDBV is established.
PHARMA_GROWTH_EFFECT = 0.0

# --- ascertainment drift --------------------------------------------------
# Numbers forecast REPORTED counts, so case ascertainment enters only as DRIFT.
# National samples analysed/day rose 403.4 (wk to 10-10) -> 454.7 (10-13..10-18)
# at essentially unchanged positivity (15.4% -> 14.8%), i.e. testing is not
# contracting.  Central assumption: STABLE ascertainment (drift mean 0), with
# a symmetric uncertainty band.
ASCERT_DRIFT_MEAN_DAY = 0.0
ASCERT_DRIFT_SD_DAY   = 0.0020

# --- turning-point classification ----------------------------------------
# Band half-widths on the net weekly log change at +k.
#   b_k  : "the current regime persisted" band around the extrapolated trend.
#   th_k : "net change is near zero" band around 0.
# b_k floors at 0.90*U where U is the realised 5-week log sd of weekly counts,
# so that an ordinary sawtooth week is not scored as a change of dynamics.
TP_B_BASE, TP_B_STEP   = 0.105, 0.022
TP_TH_BASE, TP_TH_STEP = 0.115, 0.027
TP_U_FLOOR_MULT        = 0.90

QLEVELS = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
QNAMES  = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
           "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]


def shrunk_growth(fits, tau):
    """Normal-normal shrinkage of each window's slope toward 0, in per-week units."""
    out = []
    for f in fits:
        g  = f["growth_per_week"]
        se = f["se_b_per_day"] * 7.0
        shr = tau**2 / (tau**2 + se**2)
        post_sd = math.sqrt(tau**2 * se**2 / (tau**2 + se**2))
        out.append({"window_days": f["window_days"], "weight": f["weight"],
                    "g_raw": g, "se": se, "shrink": shr,
                    "g_post": g * shr, "sd_post": post_sd * GROWTH_SE_INFLATE})
    return out


def main():
    fit = json.load(open(FIT))
    anchor = dt.date.fromisoformat(fit["anchor_date"])
    horizons = [dt.date.fromisoformat(s) for s in fit["horizon_dates"]]
    NDAYS = (horizons[-1] - anchor).days            # 28 simulated days
    dow_c = np.array(fit["dow_cases"]); dow_d = np.array(fit["dow_deaths"])

    gc = shrunk_growth(fit["fits_cases"],  GROWTH_PRIOR_SD_WK)
    gd = shrunk_growth(fit["fits_deaths"], GROWTH_PRIOR_SD_WK)
    w  = np.array([x["weight"] for x in gc]); w = w / w.sum()
    gC_bma = float(sum(x["weight"] * x["g_post"] for x in gc))
    gD_bma = float(sum(x["weight"] * x["g_post"] for x in gd))
    delta_mean = DC_GROWTH_SHRINK * (gD_bma - gC_bma)

    L0c = (LEVEL_W_BMA * fit["bma_level_per_day_cases"]
           + LEVEL_W_7D * fit["rate_7d_cases"] + LEVEL_W_14D * fit["rate_14d_cases"])
    L0d = (LEVEL_W_BMA * fit["bma_level_per_day_deaths"]
           + LEVEL_W_7D * fit["rate_7d_deaths"] + LEVEL_W_14D * fit["rate_14d_deaths"])

    N = NDRAW
    # ---- draw the per-path parameters -----------------------------------
    j = RNG.choice(len(gc), size=N, p=w)
    gpost = np.array([x["g_post"] for x in gc]); sdpost = np.array([x["sd_post"] for x in gc])
    gC = RNG.normal(gpost[j], sdpost[j]) / 7.0                 # per day
    delta = RNG.normal(delta_mean, DC_DELTA_SD_WK, size=N) / 7.0
    gD = gC + delta

    z1 = RNG.standard_normal(N); z2 = RNG.standard_normal(N)
    epsC = LEVEL_LOG_SD * z1
    epsD = LEVEL_LOG_SD * (DC_LEVEL_CORR * z1 + math.sqrt(1 - DC_LEVEL_CORR**2) * z2)

    drift = RNG.normal(ASCERT_DRIFT_MEAN_DAY, ASCERT_DRIFT_SD_DAY, size=N)

    step_when = RNG.integers(3, NDAYS, size=N)
    step_size = np.where(RNG.random(N) < P_REGIME_STEP,
                         RNG.normal(0.0, REGIME_STEP_SD_WK, size=N) / 7.0, 0.0)

    npi_trans = np.where(RNG.random(N) < P_NPI_TRANSMISSION, -NPI_GROWTH_EFFECT / 7.0, 0.0)
    pharma = -PHARMA_GROWTH_EFFECT / 7.0

    rwC = RNG.normal(0.0, GROWTH_RW_SD_DAY, size=(N, NDAYS)).cumsum(axis=1)

    # ---- reporting-layer week multipliers --------------------------------
    wkmult = np.ones((N, 4))
    dip = np.where(RNG.random(N) < P_NPI_REPORT_DIP,
                   np.clip(RNG.normal(NPI_DIP_MEAN, NPI_DIP_SD, size=N), 0.0, 0.25), 0.0)
    wkmult[:, 0] *= (1.0 - dip)
    wkmult[:, 1] *= (1.0 + NPI_CATCHUP_SHARE * dip)   # the notifications lost in +1 reappear in +2

    strike_on = RNG.random(N) < P_STRIKE
    strike_wk = RNG.integers(1, 4, size=N)          # week index 1..3 (i.e. +2..+4)
    strike_len = RNG.integers(1, 3, size=N)         # 1 or 2 weeks
    sl = np.clip(RNG.normal(STRIKE_LOSS_MEAN, STRIKE_LOSS_SD, size=N), 0.0, 0.30)
    for k in range(4):
        on = strike_on & (k >= strike_wk) & (k < strike_wk + strike_len)
        wkmult[:, k] = np.where(on, wkmult[:, k] * (1.0 - sl), wkmult[:, k])
        after = strike_on & (k == strike_wk + strike_len)
        wkmult[:, k] = np.where(after, wkmult[:, k] * (1.0 + STRIKE_CATCHUP * sl * strike_len),
                                wkmult[:, k])

    back_on = RNG.random(N) < P_BACKLOG
    back_wk = RNG.integers(0, 4, size=N)
    bs = np.clip(RNG.normal(BACKLOG_MEAN, BACKLOG_SD, size=N), 0.0, 0.40)
    for k in range(4):
        wkmult[:, k] = np.where(back_on & (back_wk == k), wkmult[:, k] * (1.0 + bs), wkmult[:, k])

    # ---- build the daily mean paths --------------------------------------
    days = np.arange(1, NDAYS + 1)
    dates = [anchor + dt.timedelta(int(t)) for t in days]
    dowc = dow_c[[d.weekday() for d in dates]]
    dowd = dow_d[[d.weekday() for d in dates]]
    wk_of_day = np.array([(d - anchor).days - 1 for d in dates]) // 7   # 0..3

    stepcum = np.where(days[None, :] >= step_when[:, None], 1.0, 0.0) \
              * step_size[:, None] * (days[None, :] - step_when[:, None] + 1)
    npi_cum = np.where(days[None, :] > 14, 1.0, 0.0) * npi_trans[:, None] * (days[None, :] - 14)

    base = (gC[:, None] + drift[:, None] + pharma) * days[None, :] + rwC + stepcum + npi_cum
    baseD = (gD[:, None] + drift[:, None] + pharma) * days[None, :] + rwC + stepcum + npi_cum

    shared = RNG.normal(0.0, SHARED_DAY_LOG_SD, size=(N, NDAYS))
    wkm = wkmult[:, wk_of_day]

    lamC = L0c * np.exp(epsC[:, None] + base + shared) * dowc[None, :] * wkm
    lamD = L0d * np.exp(epsD[:, None] + baseD + shared) * dowd[None, :] * wkm

    kC = fit["nb_k_cases"]; kD = fit["nb_k_deaths"]
    # NB sampling (gamma-Poisson mixture), vectorised day by day to bound memory
    newC = np.zeros((N, 4), dtype=np.int64); newD = np.zeros((N, 4), dtype=np.int64)
    for t in range(NDAYS):
        gc_ = RNG.gamma(kC, lamC[:, t] / kC)
        gd_ = RNG.gamma(kD, lamD[:, t] / kD)
        newC[:, wk_of_day[t]] += RNG.poisson(gc_)
        newD[:, wk_of_day[t]] += RNG.poisson(gd_)

    cumC = fit["anchor_cases"] + np.cumsum(newC, axis=1)
    cumD = fit["anchor_deaths"] + np.cumsum(newD, axis=1)

    # ---- turning points ---------------------------------------------------
    WnowC = L0c * 7.0; WnowD = L0d * 7.0
    Uc = fit["U_weekly_log_sd_cases"]; Ud = fit["U_weekly_log_sd_deaths"]
    mC = gC_bma; mD = gD_bma                     # current regime (per week, log)

    def classify(new, Wnow, m, U):
        probs = {}
        for k in range(4):
            r = np.log(np.maximum(new[:, k], 1) / Wnow)
            mu = m * (k + 1)
            b  = max(TP_B_BASE + TP_B_STEP * k, TP_U_FLOOR_MULT * U)
            th = max(TP_TH_BASE + TP_TH_STEP * k, TP_U_FLOOR_MULT * U)
            cont = np.abs(r - mu) <= b
            up   = (~cont) & (r > mu + b) & (r > th)
            down = (~cont) & (r < mu - b) & (r < -th)
            plat = ~(cont | up | down)
            probs[k] = {"continued_trend": float(cont.mean()),
                        "reacceleration": float(up.mean()),
                        "peak_decline":   float(down.mean()),
                        "plateau":        float(plat.mean()),
                        "band_b": b, "band_th": th, "mu": mu,
                        "median_ratio": float(np.median(new[:, k]) / Wnow)}
        return probs

    out = {
        "frame": {"forecast_date": fit["forecast_date"], "anchor_date": fit["anchor_date"],
                  "horizon_dates": fit["horizon_dates"], "days_from_anchor": fit["days_from_anchor"],
                  "current_week_ending": fit["current_week_ending"],
                  "anchor_cases": fit["anchor_cases"], "anchor_deaths": fit["anchor_deaths"]},
        "params": {k: v for k, v in globals().items()
                   if k.isupper() and isinstance(v, (int, float)) and k not in ("NDRAW",)},
        "ndraw": N,
        "growth": {"gC_bma_per_week": gC_bma, "gD_bma_per_week": gD_bma,
                   "delta_mean_per_week": delta_mean,
                   "shrunk_cases": gc, "shrunk_deaths": gd},
        "level": {"L0_cases_per_day": L0c, "L0_deaths_per_day": L0d,
                  "W_now_cases": WnowC, "W_now_deaths": WnowD},
        "quantiles": {}, "turning_points": {},
        "diag": {},
    }
    for metric, new, cum in (("cases", newC, cumC), ("deaths", newD, cumD)):
        out["quantiles"][metric] = {"new": [], "cumulative": []}
        for k in range(4):
            qn = np.percentile(new[:, k], QLEVELS).round().astype(int).tolist()
            qc = np.percentile(cum[:, k], QLEVELS).round().astype(int).tolist()
            out["quantiles"][metric]["new"].append(qn)
            out["quantiles"][metric]["cumulative"].append(qc)
    out["turning_points"]["cases"]  = classify(newC, WnowC, mC, Uc)
    out["turning_points"]["deaths"] = classify(newD, WnowD, mD, Ud)
    out["diag"]["mean_weekly_mult"] = wkmult.mean(axis=0).tolist()
    out["diag"]["median_new_cases"] = np.median(newC, axis=0).tolist()
    out["diag"]["median_new_deaths"] = np.median(newD, axis=0).tolist()
    out["diag"]["median_dc_ratio"] = [float(np.median(newD[:, k] / np.maximum(newC[:, k], 1)))
                                      for k in range(4)]
    out["diag"]["P_cases_week_above_Wnow"] = [float((newC[:, k] > WnowC).mean()) for k in range(4)]
    json.dump(out, open(OUT, "w"), indent=1)

    print("anchor", fit["anchor_date"], fit["anchor_cases"], fit["anchor_deaths"])
    print("gC_bma %%/wk %.3f  gD_bma %%/wk %.3f  delta %.4f" % (100*gC_bma, 100*gD_bma, delta_mean))
    print("L0 cases/day %.2f (=%.0f/wk)  deaths/day %.2f (=%.0f/wk)" % (L0c, L0c*7, L0d, L0d*7))
    print("mean weekly reporting multiplier", [round(x,4) for x in out["diag"]["mean_weekly_mult"]])
    for m in ("cases", "deaths"):
        print("\n", m, "new medians", out["diag"]["median_new_"+m])
        for k in range(4):
            qn = out["quantiles"][m]["new"][k]; qc = out["quantiles"][m]["cumulative"][k]
            print("  +%d new  90%% [%d, %d]  80%% [%d, %d]  50%% [%d, %d]  med %d | cum med %d"
                  % (k+1, qn[0], qn[18], qn[1], qn[17], qn[4], qn[14], qn[9], qc[9]))
        print("  TP:", json.dumps({k+1: {kk: round(vv,3) for kk, vv in v.items()}
                                   for k, v in out["turning_points"][m].items()}))
    print("\ndeath:case median by horizon", [round(x,4) for x in out["diag"]["median_dc_ratio"]])


if __name__ == "__main__":
    main()
