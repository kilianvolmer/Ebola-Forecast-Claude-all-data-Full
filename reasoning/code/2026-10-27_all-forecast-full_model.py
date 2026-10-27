#!/usr/bin/env python3
"""
2026-10-27 combined forecast -- STEP 3: joint Monte-Carlo predictive model for
reported CONFIRMED cases and deaths in DRC, 2026-10-25 .. 2026-11-22.

ONE joint distribution of daily reported counts serves BOTH deliverable 3.1
(Numbers) and deliverable 3.2 (Turning points): the regime probabilities are
obtained by classifying every simulated path, never the median.

STRUCTURAL CHANGE THIS ROUND.  Deaths are no longer given their own free
log-linear trend.  They are generated as  lambda_D = lambda_C x rho , where rho
is the reported death:case ratio following a mean-reverting (Ornstein-Uhlenbeck)
path in log space.  Reason: on the 13 anchor-aligned weeks to 2026-10-24 the
weekly log ratio has an AR(1) coefficient of ~0.02 and a log sd of 0.079, which
is what pure counting noise on ~500 cases and ~250 deaths a week already
produces -- i.e. the ratio is a constant ~0.505 plus noise, with no persistence.
Extrapolating the deaths series' own +8 to +11 %/week short-window slope would
be extrapolating that noise.

CALIBRATION.  The corrected rolling-origin score of the four previous published
rounds (_score_prior.py, _calibration.py) shows a persistent WITHIN-ROUND growth
bias: their medians fell short of what was observed by +5.0 %/week for cases and
+13.9 %/week for deaths (round fixed effects, R2 0.95 / 0.87).  The case growth
and the death:case drift carry the shrunk, capped corrections computed there.

Outputs reasoning/code/2026-10-27_all-forecast-full_draws.json
"""
import json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT  = f"{ROOT}/reasoning/code/2026-10-27_all-forecast-full_fit.json"
CAL  = f"{ROOT}/reasoning/code/2026-10-27_all-forecast-full_calibration.json"
OUT  = f"{ROOT}/reasoning/code/2026-10-27_all-forecast-full_draws.json"

RNG = np.random.default_rng(20261027)
NDRAW = 400_000

# ===========================================================================
# NAMED JUDGMENT CALLS  (each documented with the evidence it rests on)
# ===========================================================================

# --- growth of REPORTED confirmed cases -----------------------------------
# Prior sd on the true weekly log-growth.  A mature filovirus outbreak running
# ~500 confirmed cases/week does not plausibly change its sustained weekly
# growth by more than ~+/-12%/wk; tau = 0.06 puts that at 2 sd.  It is also the
# regulariser that stops the 14-day window (-8.1%/wk, driven by the 10-11/10-12
# pair sitting at its left edge) and the 35-day window (+4.8%/wk) from
# dominating.
GROWTH_PRIOR_SD_WK = 0.060
# Structural inflation of each window's posterior sd: the seven windows disagree
# about sign, and the rolling-origin evaluation of this outbreak (medRxiv,
# 30 Jul 2026) found published 80% intervals covering only 41-67%.
GROWTH_SE_INFLATE  = 1.45
# Day-to-day random walk on the growth rate (per day, log scale).
# Widened from 0.0065: the +4 horizon of the previous rounds covered only
# 1 of 2 scored observations inside its 90% band.
GROWTH_RW_SD_DAY   = 0.0075
# One-off regime step somewhere in the window (probability, size sd per week).
P_REGIME_STEP      = 0.33
REGIME_STEP_SD_WK  = 0.075

# --- level ----------------------------------------------------------------
# Blend of three day-of-week-neutral per-day estimators at the anchor:
# the BMA intercept of the log-linear fits, the 7-day rate and the 14-day rate.
LEVEL_W_BMA, LEVEL_W_7D, LEVEL_W_14D = 0.40, 0.35, 0.25
# Multiplicative uncertainty on the anchor level (log sd).  The three case
# estimators span 67.8-72.7/day (7%), so this covers both estimator
# disagreement and the risk that the last week is unrepresentative.
LEVEL_LOG_SD       = 0.055

# --- death:case ratio (replaces the independent death trend) ---------------
# rho_0: the ratio at the anchor, a log-blend of the same three estimators used
# for the level (BMA-intercept ratio, 7-day ratio, 14-day ratio).
RHO0_W_BMA, RHO0_W_7D, RHO0_W_14D = 0.40, 0.35, 0.25
# Uncertainty on rho_0 itself (log sd).  Smaller than the single-week log sd of
# 0.079 because rho_0 pools three windows.
RHO0_LOG_SD        = 0.045
# rho_bar: the long-run mean, drawn around the 13-week anchor-aligned geometric
# mean (0.5048).  Its standard error is 0.079/sqrt(13) = 0.022; inflated to
# 0.030 to allow the mean itself to move with the provincial mix (North Kivu,
# whose reported case fatality is the highest in the country, is now ~43% of
# weekly notifications against 24% at end-August -- MSF via Al Jazeera,
# 11 Oct 2026).
RHOBAR_LOG_SD      = 0.035
# Reversion rate of log rho toward log rho_bar, per week.  The empirical AR(1)
# of the weekly log ratio over the 13 clean anchor-aligned weeks is 0.022,
# i.e. essentially complete reversion inside one week (phi = -ln(0.022) ~ 3.8);
# with only 13 points that estimate is very noisy, so the draw is deliberately
# much slower and spread over half a week to two weeks of memory.
# Slowed from (0.50, 2.00): a faster snap back to rho_bar is what produced
# the deaths miss of the 2026-10-20 round in the opposite direction.
PHI_LO, PHI_HI     = 0.35, 1.60
# A genuine drift in the ratio is still allowed, in either direction: upward if
# North Kivu's severity share keeps rising and if post-mortem confirmation
# improves faster than case finding, downward if treatment access improves.
# Centred at zero because the 13-week series shows no trend (first 7 weeks mean
# 0.524, last 7 weeks 0.496).
# The MEAN is no longer zero: it carries the capped, halved calibration
# correction computed in _calibration.py (dc_ratio_drift_per_week).
DC_DRIFT_SD_WK = 0.015

# --- shared reporting activity --------------------------------------------
# A shared daily multiplier applied to BOTH metrics; it is what reproduces the
# observed same-day co-movement of cases and deaths on the INSP sitrep.
SHARED_DAY_LOG_SD  = 0.055

# --- reporting-layer events in the window ---------------------------------
# (1) North Kivu package in force since Mon 2026-10-19 (13 measures: gatherings,
#     concerts, nightclubs, sports and political demonstrations suspended,
#     funerals capped, four passengers per vehicle -- Radio Moto 21-22 Oct 2026;
#     fares on Butembo routes up 33-67%).  The package is open-ended in the
#     reporting, not the one-week measure assumed last round.  North Kivu is
#     ~43% of national notifications.  The REPORTING dip that the previous round
#     priced for week +1 did not occur (the anchor week reported 509 confirmed
#     cases, up from 477), so no dip is carried forward; only the TRANSMISSION
#     effect remains, and it can only show in reported cases after ~2 generation
#     intervals, i.e. from about 2026-11-07 (day 14 after the anchor).
P_NPI_TRANSMISSION = 0.45
NPI_GROWTH_EFFECT  = 0.015      # per-week reduction in growth, from day 14
NPI_EFFECT_START_D = 14
# (2) Response disruption: the Bunia provider strike over unpaid September
#     salaries (work stoppage 14 Oct, community-engagement reporting at 13 of 28
#     Ituri health zones on 20 Oct), the PK12 Isiro point-of-control strike
#     (18 Oct), the Beni-Butembo-Lubero health-worker strike notice of 15 Oct
#     whose 14 days expire ~29 Oct (inside week +1), and the Bafwasende machete
#     attack of 24 Oct that killed a nurse and put responders under police guard.
#     NEW inside this cutoff: field providers at Nia-Nia (Mambasa territory,
#     Ituri) began an open-ended "greve seche" on Friday 23 Oct that suspends
#     epidemiological surveillance, RCCE and IPC in the zone outright (Radio
#     Okapi 24 Oct, Actualite.cd 25 Oct), with a parallel 48-hour ultimatum at
#     Rwampara.  Nia-Nia/Mandima/Mambasa is the fastest-growing axis in WHO's
#     19 Oct trend analysis, so a strike already RUNNING at the anchor is the
#     central case for week +1, not a possible future event.
#     The loss is scaled to what is actually struck: Nia-Nia is one health zone
#     of Mambasa territory and the Bunia stoppage is of the community-engagement
#     pillar only, not of the laboratory, whose national throughput rose to
#     484.5 samples/day over 19-24 Oct at 15.4% positivity.  The previous round
#     priced a week-+1 reporting dip that did NOT occur (the anchor week
#     reported 509 confirmed cases against 477), so the central loss is kept
#     small and is not allowed to dominate the horizon.
P_STRIKE_RUNNING   = 0.60       # a strike is already suppressing week +1
P_STRIKE_NEW_LATER = 0.25       # an additional, later stoppage somewhere
STRIKE_LOSS_MEAN   = 0.060      # fractional loss of notifications while on
STRIKE_LOSS_SD     = 0.035
STRIKE_CATCHUP     = 0.50
# (3) Backlog / reconciliation release (precedent: +369 cases and +236 deaths
#     entered the series on a single day, 2026-07-22; Africa CDC backlog
#     statement, 30 Jul 2026).
P_BACKLOG          = 0.15
BACKLOG_MEAN       = 0.12
BACKLOG_SD         = 0.06
# (4) Pharmaceutical effect inside the window: ASSESSED and set to ZERO mean.
#     Ervebo remains compassionate/research use only (WHO SAGE, 19 Aug 2026).
#     At the anchor, Beni had vaccinated 600 of a 7 105 zonal target (8.4%) and
#     held ZERO doses in stock (INSP, 20 Oct); Ituri's frontline campaign was
#     suspended 19 Oct pending national research-committee validation and
#     resumed 24 Oct at a cumulative 1 613 people; Bas-Uele's vaccines, funds
#     and ultra-cold chain were still insufficient on 22-24 Oct.  The Tumaini
#     ring trial (NCT07842107) was still in team training on 19-23 Oct against a
#     20 Oct estimated start.  No efficacy against Bundibugyo virus is
#     established and coverage is a few per cent of a frontline-only target.
PHARMA_GROWTH_EFFECT = 0.0

# --- ascertainment drift --------------------------------------------------
# The Numbers forecast REPORTED counts, so ascertainment enters only as DRIFT.
# Central assumption: STABLE ascertainment.  Upward: national samples analysed
# rose from 454.7/day (13-18 Oct) to 484.5/day (19-24 Oct, the four days INSP
# reports) at essentially unchanged positivity (14.8% -> 15.4%); contacts under
# follow-up rose 30 130 (20 Oct) -> 37 552 (24 Oct) and the follow-up rate
# 79.7% -> 87.1%.  Downward: 72 of 97 implementing structures barred from field
# operations (15-16 Oct), the Bunia and Isiro strikes, Bafwasende responders
# withdrawn, Bas-Uele's point-of-entry network still non-functional, Nord-Ubangi
# samples shipped out of province for analysis.  Mean 0, symmetric band.
ASCERT_DRIFT_MEAN_DAY = 0.0
ASCERT_DRIFT_SD_DAY   = 0.0020

# --- turning-point classification ----------------------------------------
# Band half-widths on the net weekly log change at +k, per metric.
#   b_k  : "the current regime persisted" band around the extrapolated trend.
#   th_k : "net change is near zero" band around 0.
# b_k and th_k floor at TP_U_FLOOR_MULT x U, U being the realised 5-week log sd
# of weekly counts, so an ordinary sawtooth week is not scored as a change of
# dynamics.  U_cases = 0.099, U_deaths = 0.125 this round.
TP_B_BASE, TP_B_STEP   = 0.105, 0.022
TP_TH_BASE, TP_TH_STEP = 0.115, 0.027
TP_U_FLOOR_MULT        = 0.90

QLEVELS = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
QNAMES  = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
           "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]


def shrunk_growth(fits, tau):
    """Normal-normal shrinkage of each window's slope toward 0, per-week units."""
    out = []
    for f in fits:
        g = f["growth_per_week"]; se = f["se_b_per_day"] * 7.0
        shr = tau ** 2 / (tau ** 2 + se ** 2)
        out.append({"window_days": f["window_days"], "weight": f["weight"],
                    "g_raw": g, "se": se, "shrink": shr, "g_post": g * shr,
                    "sd_post": math.sqrt(tau ** 2 * se ** 2 / (tau ** 2 + se ** 2))
                               * GROWTH_SE_INFLATE})
    return out


def main():
    fit = json.load(open(FIT))
    cal = json.load(open(CAL))["applied"]
    CALIB_GROWTH_WK  = cal["cases_growth_shift_per_week"]   # +0.0226 this round
    CALIB_LEVEL_LOG  = cal["cases_level_log_shift"]         # 0.0 this round
    DC_DRIFT_MEAN_WK = cal["dc_ratio_drift_per_week"]       # +0.0100 this round
    anchor = dt.date.fromisoformat(fit["anchor_date"])
    horizons = [dt.date.fromisoformat(s) for s in fit["horizon_dates"]]
    NDAYS = (horizons[-1] - anchor).days                     # 29 simulated days
    dow_c = np.array(fit["dow_cases"]); dow_d = np.array(fit["dow_deaths"])

    gc = shrunk_growth(fit["fits_cases"], GROWTH_PRIOR_SD_WK)
    gd_doc = shrunk_growth(fit["fits_deaths"], GROWTH_PRIOR_SD_WK)   # documentation only
    w = np.array([x["weight"] for x in gc]); w = w / w.sum()
    gC_bma = float(sum(x["weight"] * x["g_post"] for x in gc)) + CALIB_GROWTH_WK
    gD_own_bma = float(sum(x["weight"] * x["g_post"] for x in gd_doc))

    # ---- levels ----------------------------------------------------------
    L0c = (LEVEL_W_BMA * fit["bma_level_per_day_cases"]
           + LEVEL_W_7D * fit["rate_7d_cases"] + LEVEL_W_14D * fit["rate_14d_cases"])
    L0c *= math.exp(CALIB_LEVEL_LOG)
    rho_bma = fit["bma_level_per_day_deaths"] / fit["bma_level_per_day_cases"]
    log_rho0 = (RHO0_W_BMA * math.log(rho_bma)
                + RHO0_W_7D * math.log(fit["dc_ratio_7d"])
                + RHO0_W_14D * math.log(fit["dc_ratio_14d"]))
    rho0 = math.exp(log_rho0)
    L0d = L0c * rho0
    log_rhobar_c = math.log(fit["dc_ratio_longrun_geomean"])

    N = NDRAW
    # ---- per-path parameters --------------------------------------------
    j = RNG.choice(len(gc), size=N, p=w)
    gpost = np.array([x["g_post"] for x in gc]); sdpost = np.array([x["sd_post"] for x in gc])
    # The calibration correction is a shift of the TREND ITSELF, so it is added
    # to every simulated path, not only to the documented BMA centre.
    gC = (RNG.normal(gpost[j], sdpost[j]) + CALIB_GROWTH_WK) / 7.0          # per day

    epsC = RNG.normal(0.0, LEVEL_LOG_SD, size=N)               # case level error
    eps_rho = RNG.normal(0.0, RHO0_LOG_SD, size=N)             # ratio level error
    log_rho0_d = math.log(rho0) + eps_rho
    log_rhobar = log_rhobar_c + RNG.normal(0.0, RHOBAR_LOG_SD, size=N)
    phi = RNG.uniform(PHI_LO, PHI_HI, size=N)                  # per week
    ddrift = RNG.normal(DC_DRIFT_MEAN_WK, DC_DRIFT_SD_WK, size=N) / 7.0   # per day

    drift = RNG.normal(ASCERT_DRIFT_MEAN_DAY, ASCERT_DRIFT_SD_DAY, size=N)
    step_when = RNG.integers(3, NDAYS, size=N)
    step_size = np.where(RNG.random(N) < P_REGIME_STEP,
                         RNG.normal(0.0, REGIME_STEP_SD_WK, size=N) / 7.0, 0.0)
    npi_trans = np.where(RNG.random(N) < P_NPI_TRANSMISSION, -NPI_GROWTH_EFFECT / 7.0, 0.0)
    pharma = -PHARMA_GROWTH_EFFECT / 7.0
    rw = RNG.normal(0.0, GROWTH_RW_SD_DAY, size=(N, NDAYS)).cumsum(axis=1)

    # ---- weekly reporting-layer multipliers ------------------------------
    wkmult = np.ones((N, 4))
    for which, (pstrike, wk_lo, wk_hi) in enumerate(
            ((P_STRIKE_RUNNING, 0, 1), (P_STRIKE_NEW_LATER, 1, 3))):
        strike_on = RNG.random(N) < pstrike
        strike_wk = RNG.integers(wk_lo, wk_hi, size=N)   # first affected week index
        strike_len = RNG.integers(1, 3, size=N)          # 1 or 2 weeks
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

    # ---- daily mean paths -------------------------------------------------
    days = np.arange(1, NDAYS + 1)
    dates = [anchor + dt.timedelta(int(t)) for t in days]
    dowc = dow_c[[d.weekday() for d in dates]]
    dowd = dow_d[[d.weekday() for d in dates]]
    # +1 covers days 1..days_from_anchor[0] (an 8-day bridging interval this
    # round because the anchor is a Saturday); +2..+4 are the following 7-day
    # windows ending on each horizon Sunday.
    dfa = fit["days_from_anchor"]
    wk_of_day = np.array([0 if t <= dfa[0] else 1 + (t - dfa[0] - 1) // 7 for t in days])
    assert wk_of_day.max() == 3 and (np.bincount(wk_of_day) == [dfa[0], 7, 7, 7]).all()

    stepcum = (np.where(days[None, :] >= step_when[:, None], 1.0, 0.0)
               * step_size[:, None] * (days[None, :] - step_when[:, None] + 1))
    npi_cum = (np.where(days[None, :] > NPI_EFFECT_START_D, 1.0, 0.0)
               * npi_trans[:, None] * (days[None, :] - NPI_EFFECT_START_D))

    base = (gC[:, None] + drift[:, None] + pharma) * days[None, :] + rw + stepcum + npi_cum
    shared = RNG.normal(0.0, SHARED_DAY_LOG_SD, size=(N, NDAYS))
    wkm = wkmult[:, wk_of_day]

    lamC = L0c * np.exp(epsC[:, None] + base + shared) * dowc[None, :] * wkm

    # log rho(d) = log rhobar + (log rho0 - log rhobar) exp(-phi d/7) + drift*d
    decay = np.exp(-phi[:, None] * days[None, :] / 7.0)
    log_rho = (log_rhobar[:, None] + (log_rho0_d - log_rhobar)[:, None] * decay
               + ddrift[:, None] * days[None, :])
    lamD = lamC * np.exp(log_rho) * (dowd / dowc)[None, :]

    # the paths' mean weekly growth must equal the documented regime centre
    assert abs(float(np.mean(gC)) * 7.0 - gC_bma) < 2e-3, (float(np.mean(gC)) * 7.0, gC_bma)

    kC = fit["nb_k_cases"]; kD = fit["nb_k_deaths"]
    newC = np.zeros((N, 4), dtype=np.int64); newD = np.zeros((N, 4), dtype=np.int64)
    for t in range(NDAYS):
        newC[:, wk_of_day[t]] += RNG.poisson(RNG.gamma(kC, lamC[:, t] / kC))
        newD[:, wk_of_day[t]] += RNG.poisson(RNG.gamma(kD, lamD[:, t] / kD))

    cumC = fit["anchor_cases"] + np.cumsum(newC, axis=1)
    cumD = fit["anchor_deaths"] + np.cumsum(newD, axis=1)

    # ---- turning points ---------------------------------------------------
    # Classification is on the RATE (count / day-of-week exposure), so the 8-day
    # +1 bridging window is comparable with the 7-day anchor week.
    expo_c = np.array([dowc[wk_of_day == k].sum() for k in range(4)])
    expo_d = np.array([dowd[wk_of_day == k].sum() for k in range(4)])
    # weeks between the centre of the anchor week (day -3) and the centre of
    # window k, used to extrapolate the current regime
    centres = np.array([(days[wk_of_day == k].mean() + 3.0) / 7.0 for k in range(4)])
    WnowC = L0c * 7.0; WnowD = L0d * 7.0
    Uc = fit["U_weekly_log_sd_cases"]; Ud = fit["U_weekly_log_sd_deaths"]
    # The current regime of NEW deaths is the sustained growth the model carries
    # for them: the case regime plus the mean ratio drift (zero).  The initial
    # reversion of rho from 0.538 toward 0.505 is a transient, not a regime, and
    # is therefore a predicted CHANGE measured against W_now, not part of mu_k.
    mC = gC_bma
    mD = gC_bma + DC_DRIFT_MEAN_WK

    def classify(new, expo, Wnow, m, U):
        probs = {}
        for k in range(4):
            rate_week = np.maximum(new[:, k], 1) * 7.0 / expo[k]
            r = np.log(rate_week / Wnow)
            mu = m * centres[k]
            b = max(TP_B_BASE + TP_B_STEP * k, TP_U_FLOOR_MULT * U)
            th = max(TP_TH_BASE + TP_TH_STEP * k, TP_U_FLOOR_MULT * U)
            cont = np.abs(r - mu) <= b
            up = (~cont) & (r > mu + b) & (r > th)
            down = (~cont) & (r < mu - b) & (r < -th)
            plat = ~(cont | up | down)
            probs[k] = {"continued_trend": float(cont.mean()),
                        "reacceleration": float(up.mean()),
                        "peak_decline": float(down.mean()),
                        "plateau": float(plat.mean()),
                        "band_b": b, "band_th": th, "mu": float(mu),
                        "median_rate_ratio": float(np.median(rate_week) / Wnow),
                        "P_above_Wnow": float((rate_week > Wnow).mean())}
        return probs

    out = {
        "frame": {"forecast_date": fit["forecast_date"], "anchor_date": fit["anchor_date"],
                  "horizon_dates": fit["horizon_dates"], "days_from_anchor": dfa,
                  "current_week_ending": fit["current_week_ending"],
                  "anchor_cases": fit["anchor_cases"], "anchor_deaths": fit["anchor_deaths"]},
        "params": {k: v for k, v in globals().items()
                   if k.isupper() and isinstance(v, (int, float)) and k != "NDRAW"},
        "calibration_applied": cal,
        "ndraw": N,
        "growth": {"gC_bma_per_week": gC_bma, "gD_own_bma_per_week_documentation": gD_own_bma,
                   "shrunk_cases": gc, "shrunk_deaths_documentation": gd_doc},
        "level": {"L0_cases_per_day": L0c, "L0_deaths_per_day": L0d,
                  "rho0": rho0, "rho_bma": rho_bma,
                  "rho_bar_centre": fit["dc_ratio_longrun_geomean"],
                  "W_now_cases": WnowC, "W_now_deaths": WnowD,
                  "exposure_cases": expo_c.tolist(), "exposure_deaths": expo_d.tolist(),
                  "centres_weeks": centres.tolist()},
        "quantiles": {}, "turning_points": {}, "diag": {},
    }
    for metric, new, cum in (("cases", newC, cumC), ("deaths", newD, cumD)):
        out["quantiles"][metric] = {"new": [], "cumulative": []}
        for k in range(4):
            out["quantiles"][metric]["new"].append(
                np.percentile(new[:, k], QLEVELS).round().astype(int).tolist())
            out["quantiles"][metric]["cumulative"].append(
                np.percentile(cum[:, k], QLEVELS).round().astype(int).tolist())
    out["turning_points"]["cases"] = classify(newC, expo_c, WnowC, mC, Uc)
    out["turning_points"]["deaths"] = classify(newD, expo_d, WnowD, mD, Ud)
    out["diag"]["mean_weekly_mult"] = wkmult.mean(axis=0).tolist()
    out["diag"]["median_new_cases"] = np.median(newC, axis=0).tolist()
    out["diag"]["median_new_deaths"] = np.median(newD, axis=0).tolist()
    out["diag"]["median_dc_ratio"] = [float(np.median(newD[:, k] / np.maximum(newC[:, k], 1)))
                                      for k in range(4)]
    out["diag"]["weekly_logsd_new_cases"] = [float(np.std(np.log(np.maximum(newC[:, k], 1))))
                                             for k in range(4)]
    out["diag"]["weekly_logsd_new_deaths"] = [float(np.std(np.log(np.maximum(newD[:, k], 1))))
                                              for k in range(4)]
    json.dump(out, open(OUT, "w"), indent=1)

    print("anchor", fit["anchor_date"], fit["anchor_cases"], fit["anchor_deaths"])
    print("gC_bma %.3f %%/wk  (of which calibration %+.3f %%/wk; deaths' own BMA, "
          "not used for the trend: %.3f %%/wk)"
          % (100 * gC_bma, 100 * CALIB_GROWTH_WK, 100 * gD_own_bma))
    print("dc ratio drift applied %+.4f /wk" % DC_DRIFT_MEAN_WK)
    print("L0 cases/day %.2f (=%.0f/wk)   rho0 %.4f  rho_bar %.4f   L0 deaths/day %.2f (=%.0f/wk)"
          % (L0c, L0c * 7, rho0, fit["dc_ratio_longrun_geomean"], L0d, L0d * 7))
    print("window day-counts", np.bincount(wk_of_day).tolist(),
          " exposures C", np.round(expo_c, 3).tolist(), " centres(wk)", np.round(centres, 3).tolist())
    print("mean weekly reporting multiplier", [round(x, 4) for x in out["diag"]["mean_weekly_mult"]])
    for m in ("cases", "deaths"):
        print("\n", m, "new medians", out["diag"]["median_new_" + m],
              " log sd", [round(x, 3) for x in out["diag"]["weekly_logsd_new_" + m]])
        for k in range(4):
            qn = out["quantiles"][m]["new"][k]; qc = out["quantiles"][m]["cumulative"][k]
            print("  +%d new  90%% [%d, %d]  50%% [%d, %d]  med %d | cum med %d"
                  % (k + 1, qn[0], qn[18], qn[4], qn[14], qn[9], qc[9]))
        print("  TP:", json.dumps({k + 1: {kk: round(vv, 3) for kk, vv in v.items()}
                                   for k, v in out["turning_points"][m].items()}))
    print("\ndeath:case median by horizon", [round(x, 4) for x in out["diag"]["median_dc_ratio"]])


if __name__ == "__main__":
    main()
