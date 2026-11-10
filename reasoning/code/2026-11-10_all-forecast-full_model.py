#!/usr/bin/env python3
"""
2026-11-10 combined forecast -- STEP 3: joint Monte-Carlo predictive model for
reported CONFIRMED cases and deaths in DRC, 2026-11-08 .. 2026-12-06.

ONE joint distribution of daily reported counts serves BOTH deliverable 3.1
(Numbers) and deliverable 3.2 (Turning points): the regime probabilities are
obtained by classifying every simulated path, never the median.

DEATHS STRUCTURE (unchanged from 2026-10-27).  Deaths are not given their own free
log-linear trend.  They are generated as  lambda_D = lambda_C x rho , where rho
is the reported death:case ratio following a mean-reverting (Ornstein-Uhlenbeck)
path in log space.  Reason: on the 13 anchor-aligned weeks to 2026-10-24 the
weekly log ratio has an AR(1) coefficient near zero and a log sd of 0.074, which
is what pure counting noise on ~500 cases and ~260 deaths a week already
produces -- i.e. the ratio is a constant ~0.510 plus noise, with no persistence.
Extrapolating the deaths series' own +8 to +11 %/week short-window slope would
be extrapolating that noise.

CALIBRATION.  The rolling-origin score of the SIX previously published rounds
(_score_prior.py, _calibration.py) now has a sign reversal in it: the four
pre-correction rounds show a within-round growth bias of +2.4 %/week (cases)
and +5.4 %/week (deaths), but the two rounds that CARRIED a correction both
over-predicted -- 2026-10-27 at +2 came in at percentile 18.6 (cases) and 18.3
(deaths), and 2026-11-03 at +1 at 23.8 and 8.0.  The two blocks are combined and
the result shrunk hard (CALIB_SHRINK 0.35 -> 0.12), giving a SMALL NEGATIVE
growth shift this round.

NEW THIS ROUND -- the anchor-week notification dip.  Confirmed cases fell
503 -> 453 and confirmed deaths 262 -> 220 in the week to the anchor, and the
evidence is genuinely two-sided.  REAL: national samples analysed ran 461/day
over the six reported days of the week against 443/day the week before, at a
LOWER positivity (13.6% against 15.3%), so the fall is not a testing-volume
artefact; the North Kivu package of 13 measures has been in force since 19 Oct
and its reported-curve effect is due now.  REPORTING: national contact
follow-up collapsed from 86.6% (31 Oct) through 75.4% (6 Nov, INSP) to 69.8%
(8 Nov, ECDC), Tshopo running 46-52% with Bafwasende's response activities
stopped for insecurity, the providers' strike spread into Haut-Uele (the
Magambe point of control at a standstill, five of 12 points of control not
reporting), bodies were seized by force at Kabondo and Bafwasende, and an ADF
attack on the night of 5-6 Nov emptied an observation site of high-risk
contacts in Beni territory.  The model therefore prices an explicit, two-sided
anchor-week SUPPRESSION with persistence and partial catch-up, instead of
assuming the whole fall is transmission or the whole fall is reporting.

THE ITURI MORTALITY HARMONISATION is retained but cut.  INSP SitRep N(169)
(data of 30 Oct) published a national cumulative of 5 372 confirmed deaths,
incorporating a harmonisation that raised Ituri's cumulative deaths from 3 436
to 3 750 (+314); N(170) reverted to the pre-harmonisation basis.  A further
seven SitReps (N(171) to N(177)) have now been published on the un-harmonised
basis, and ECDC's event updates of 3, 6 and 9 November 2026 state explicitly
that the 314 deaths "were not reflected" in the later reports, while repeating
that DRC's data are "under continuous review and harmonisation".  P is cut
0.30 -> 0.18 and the step size is set to the +314 actually announced.

Outputs reasoning/code/2026-11-10_all-forecast-full_draws.json
"""
import json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_fit.json"
CAL  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_calibration.json"
OUT  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_draws.json"

RNG = np.random.default_rng(20261110)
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
# Multiplicative uncertainty on the anchor level (log sd).  RAISED 0.055 ->
# 0.060: the three case estimators now span 63.4-68.3/day (7.7%, against 7.0%
# last round) and the anchor week is itself under suspicion of notification
# suppression (see P_DIP_SUPPRESSION), which the blend cannot resolve.
LEVEL_LOG_SD       = 0.060

# --- death:case ratio (replaces the independent death trend) ---------------
# rho_0: the ratio at the anchor, a log-blend of the same three estimators used
# for the level (BMA-intercept ratio, 7-day ratio, 14-day ratio).
RHO0_W_BMA, RHO0_W_7D, RHO0_W_14D = 0.40, 0.35, 0.25
# Uncertainty on rho_0 itself (log sd).  Smaller than the single-week log sd of
# 0.079 because rho_0 pools three windows.
RHO0_LOG_SD        = 0.045
# rho_bar: the long-run mean, drawn around the 13-week anchor-aligned geometric
# mean (0.5096 this round).  Its standard error is 0.079/sqrt(13) = 0.022; inflated to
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
# Kept at (0.35, 1.60): the 2026-10-27 round's deaths +1 call landed at
# percentile 57.0 with this setting, so it needs no further change.  rho_0 is
# 0.537 this round against rho_bar 0.510, a much smaller gap than last round.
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
# (1) North Kivu package of 13 measures, in force since Mon 2026-10-19
#     (gatherings, concerts, nightclubs, sports and political demonstrations
#     suspended, funerals capped, four passengers per vehicle).  Open-ended;
#     nothing inside this cutoff reports it lifted.  North Kivu carried 140 of
#     the 314 province-attributed new confirmations of 3-7 November (44.6%).
#     CHANGE THIS ROUND: the lag has now ELAPSED.  A transmission change on
#     19 October reaches the reported confirmed series after about one
#     generation interval (15.3 d, Virological.org phylodynamic analysis,
#     25 Oct 2026) plus the onset-to-report delay (median mean 9.9 d, section
#     3.5), i.e. from roughly 13 November -- but its leading edge is from about
#     4 November, inside the anchor week.  So part of any effect is ALREADY in
#     the fitted trend, which is now -2.8 %/week before calibration.  To avoid
#     counting it twice the per-week effect is cut 1.5% -> 1.0% and its
#     probability 0.45 -> 0.40, and it now runs from day 0 rather than day 7:
#     what is being priced is the continued deepening of an effect that has
#     begun, not its onset.
P_NPI_TRANSMISSION = 0.40
NPI_GROWTH_EFFECT  = 0.010      # per-week reduction in growth
NPI_EFFECT_START_D = 0
# (2) THE ANCHOR-WEEK NOTIFICATION DIP.  Confirmed cases fell 503 -> 453 and
#     confirmed deaths 262 -> 220 in the week to 2026-11-07.  Part of that is
#     almost certainly a loss of NOTIFICATIONS rather than of transmission, and
#     the loss is documented day by day in data/context-summaries and
#     data/npi-summaries (all INSP unless stated):
#       - national contact follow-up 86.6% (31 Oct) -> 84.0% (1 Nov) -> 83.9%
#         (3 Nov) -> 82.7% (4 Nov) -> 82.6% (5 Nov) -> 75.4% (6 Nov), a 7.2
#         point fall in one day, and 69.8% on the data of 7 Nov (ECDC event
#         2026-EIP-00026 update of 9 Nov 2026);
#       - Tshopo lowest in the country at 46.1% (5 Nov) and 52.0% (6 Nov), with
#         the data of Bafwasende unavailable because the response activities
#         there are STOPPED for insecurity; young people invaded the Meteo
#         treatment centre at Kabondo on 4 Nov to seize a body by force and
#         tried again at Bafwasende on 5 Nov, where a community relay's house
#         was burned down;
#       - the providers' strike spread into Haut-Uele: the Magambe point of
#         control at a standstill from 1 Nov and still stopped on 5 Nov, five
#         of the province's 12 points of control not reporting, and a strike
#         threat on its treatment centres from 3 Nov; the strike also disrupted
#         Ituri's Mangala activities on 5 Nov and closed five Bas-Uele points
#         of control (Viadana) on 3 Nov;
#       - an ADF attack in the Baswagha-Madiwe grouping (Beni territory) on the
#         night of 5-6 Nov emptied an observation site of high-risk contacts;
#       - point-of-entry alert yield was minimal all week (5, 6, 9, 4 alerts
#         nationally on 1, 3, 4 and 5 Nov for 256 000-324 000 travellers), with
#         reporting completeness 79.5-86.4% and Bas-Uele at 45-59%.
#     AGAINST reading the whole fall as reporting: national samples analysed
#     ran 464, 441, 526, 454, 456, 423 = 460.7/day over the six reported days
#     of the anchor week against 442.7/day the week before, at a LOWER
#     positivity (13.6% against 15.3%), and positivity fell to 9.7% on 7 Nov.
#     Testing did not contract, so a real fall in incidence is also in the data.
#     The model therefore treats the anchor week as suppressed by a fraction s
#     on a share of paths, carries that suppression forward with a persistence
#     probability, and releases part of it as catch-up when it ends.
P_DIP_SUPPRESSION  = 0.55       # P(the anchor week is partly suppressed)
DIP_SUPP_MEAN      = 0.055      # fractional notification loss, given a dip
DIP_SUPP_SD        = 0.035      # clipped to [0, 0.16]
# Share of the information in the L0 blend that comes from the suppressed week:
# the 7-day rate (weight 0.35) is wholly inside it, the 14-day rate (0.25) half
# inside, and the BMA intercept (0.40) is dominated by the recent windows but
# also fitted on up to 70 days.  0.55 is that weighted share.
DIP_LEVEL_SHARE    = 0.55
P_DIP_PERSIST_W1   = 0.70       # given a dip, the suppression still runs in +1
P_DIP_PERSIST_W2   = 0.35       # and, given that, also in +2
# Fraction of the suppressed notifications recovered in the week after the
# suppression ends.  The laboratory leg is NOT the bottleneck -- INSP's daily
# positives reproduce the daily new confirmed cases (62/441, 73/526, 62/454,
# 76/456, 41/423 on 3-7 Nov against series increments 62*, 73, 62, 75, 42) --
# so what is lost is case FINDING (contacts not seen, Bafwasende suspended),
# which is only partly recoverable: an unvisited contact may still surface
# later as a community case or a swabbed community death, but some never do.
DIP_CATCHUP        = 0.45
# (2b) A FURTHER, NEW stoppage later in the window, independent of the dip
#     already running: the strike threat on Haut-Uele's treatment centres
#     (3 Nov), the PK12 Isiro and PK25 Koteli control points still threatening,
#     and the unpaid September salaries of the point-of-entry providers.
P_STRIKE_NEW_LATER = 0.25
STRIKE_LOSS_MEAN   = 0.045
STRIKE_LOSS_SD     = 0.030
STRIKE_CATCHUP     = 0.50
# (3) Backlog / reconciliation release (precedent: +369 cases and +236 deaths
#     entered the series on a single day, 2026-07-22; Africa CDC backlog
#     statement, 30 Jul 2026).
P_BACKLOG          = 0.15
BACKLOG_MEAN       = 0.12
BACKLOG_SD         = 0.06
# (3b) DEATHS ONLY -- the Ituri mortality harmonisation of 29 October 2026.
#     INSP SitRep N(169) (data of 30 Oct) published a national cumulative of
#     5 372 confirmed deaths and a case fatality of 51.6%, stating that the
#     totals incorporate a retrospective harmonisation covering 97% of Ituri's
#     health zones that raised the province's cumulative deaths from 3 436 to
#     3 750 (+314).  SitRep N(170) reverted to the pre-harmonisation basis.
#     WHAT IS NEW THIS ROUND:  seven further SitReps, N(171) to N(177) for the
#     data of 1-7 November, have been published on the UN-harmonised basis, and
#     the in-repo series follows them (5 126, 5 164*, 5 198, 5 230, 5 267,
#     5 302, 5 323).  ECDC's event 2026-EIP-00026 updates of 3, 6 and 9 Nov
#     2026 state that the 314 deaths "were not reflected" in the later reports,
#     and ECDC's 9 Nov update puts Ituri at 3 594 cumulative deaths on the data
#     of 7 Nov -- i.e. 3 436 plus nine days of ordinary daily deaths, so the
#     +314 is still unbanked.  The prior round put P = 0.30 with arrival weight
#     0.40 on week +1; it did not arrive.  A pure Bayesian update of that prior
#     alone gives 0.30 x 0.60 / (1 - 0.30 x 0.40) = 0.205; the explicit ECDC
#     statements push a little further down, and ECDC's standing note that the
#     data are "under continuous review and harmonisation" keeps it well above
#     zero.  P = 0.18.
#     The SIZE is set to the +314 actually announced (the previous round used
#     269 = 5 372 - 5 103, which compared the harmonised 30-Oct total with the
#     31-Oct published total and so mixed two report days; +314 = 5 372 - 5 058
#     is the increment on a single basis and is the figure INSP itself states).
#     It is added to new deaths in the week it lands, AFTER the negative-
#     binomial draw, and never flows through rho: it is a reporting-basis
#     revision, not transmission and not a change in severity.
P_HARMON_STEP      = 0.18
HARMON_SIZE_MED    = 314.0
HARMON_SIZE_LOGSD  = 0.30
HARMON_WEEK_W      = (0.34, 0.28, 0.22, 0.16)   # flatter than last round: the
#     near-term arrival weight is the part the past week has already refuted.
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
# Central assumption: STABLE ascertainment, i.e. the LEVEL described in
# deliverable 3.4 persists across the window and the Numbers are not rescaled
# by it.  The two directions are both live and are deliberately left symmetric:
#  DOWN -- national contact follow-up 86.6% -> 75.4% (INSP, 6 Nov) and 69.8%
#    (ECDC, data of 7 Nov); Bafwasende's response activities stopped for
#    insecurity; Tshopo at 46-52%; the Haut-Uele strike halting the Magambe
#    point of control and five of 12 points of control not reporting; 36% of
#    travellers refusing screening at Bangwene; only 53.1% of investigated
#    suspected cases isolated and transferred nationally (WHO, 26 Oct-1 Nov);
#    Nord-Ubangi and Sud-Ubangi intermittently absent from the alert table.
#  UP -- samples analysed 460.7/day over the anchor week against 442.7/day the
#    week before; free-of-charge care running in four priority Ituri health
#    zones; Ituri's risk-communication teams facilitating 96.2% of expected safe
#    burials on 4 Nov and transferring 90-93% of suspected cases; Ituri ring
#    opening at 100% of the expected rings on 4 Nov.
# sd raised 0.0020 -> 0.0022 per day (a symmetric +/-1.5 %/week band at 1 sd)
# because the follow-up collapse is larger than anything priced before.
ASCERT_DRIFT_MEAN_DAY = 0.0
ASCERT_DRIFT_SD_DAY   = 0.0022

# --- turning-point classification ----------------------------------------
# Band half-widths on the net weekly log change at +k, per metric.
#   b_k  : "the current regime persisted" band around the extrapolated trend.
#   th_k : "net change is near zero" band around 0.
# b_k and th_k floor at TP_U_FLOOR_MULT x U, U being the realised 5-week log sd
# of weekly counts, so an ordinary sawtooth week is not scored as a change of
# dynamics.  U_cases = 0.068, U_deaths = 0.111 this round.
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

    # ---- (A) the anchor-week notification dip ----------------------------
    # On a dip path the anchor week UNDER-STATES the underlying reported flow by
    # a fraction s.  Two things follow, and they pull in opposite directions:
    #   (i)  the LEVEL the forward paths start from is higher than the blend
    #        says, by 1 / (1 - DIP_LEVEL_SHARE * s) -- only the share of the
    #        blend that is informed by the suppressed week is corrected;
    #   (ii) if the suppression PERSISTS into +1 (and possibly +2) the reported
    #        counts in those weeks are multiplied by (1 - s) as well, and the
    #        catch-up arrives in the week AFTER it ends.
    # So a dip path is not simply "higher": it is higher in the long run and
    # lower while the suppression lasts, which is exactly the two-sided object
    # the evidence supports.
    dip_on = RNG.random(N) < P_DIP_SUPPRESSION
    s_dip = np.where(dip_on, np.clip(RNG.normal(DIP_SUPP_MEAN, DIP_SUPP_SD, size=N),
                                     0.0, 0.16), 0.0)
    level_uplift = 1.0 / (1.0 - DIP_LEVEL_SHARE * s_dip)
    # number of forward weeks (0, 1 or 2) over which the suppression persists
    u1 = RNG.random(N) < P_DIP_PERSIST_W1
    u2 = RNG.random(N) < P_DIP_PERSIST_W2
    dip_len = np.where(dip_on, np.where(u1, np.where(u2, 2, 1), 0), 0)

    # ---- weekly reporting-layer multipliers ------------------------------
    wkmult = np.ones((N, 4))
    for k in range(4):
        on = k < dip_len
        wkmult[:, k] = np.where(on, wkmult[:, k] * (1.0 - s_dip), wkmult[:, k])
        after = dip_on & (k == dip_len)
        wkmult[:, k] = np.where(after,
                                wkmult[:, k] * (1.0 + DIP_CATCHUP * s_dip * (dip_len + 1)),
                                wkmult[:, k])
    # (B) a further, NEW stoppage later in the window
    strike_on = RNG.random(N) < P_STRIKE_NEW_LATER
    strike_wk = RNG.integers(1, 3, size=N)           # first affected week index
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

    lamC = (L0c * level_uplift[:, None] * np.exp(epsC[:, None] + base + shared)
            * dowc[None, :] * wkm)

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

    # ---- the Ituri mortality harmonisation step (deaths only) ------------
    # An additive, one-off retrospective addition to the REPORTED confirmed
    # death series; it is not transmission and not a change in rho, so it is
    # added after the negative-binomial draw and kept out of the ratio.
    harm_on = RNG.random(N) < P_HARMON_STEP
    harm_wk = RNG.choice(4, size=N, p=np.array(HARMON_WEEK_W) / sum(HARMON_WEEK_W))
    harm_sz = np.round(HARMON_SIZE_MED * np.exp(RNG.normal(0.0, HARMON_SIZE_LOGSD, size=N)))
    for k in range(4):
        newD[:, k] += np.where(harm_on & (harm_wk == k), harm_sz, 0.0).astype(np.int64)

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

    def classify(new, expo, Wnow, m, U, subset=None):
        probs = {}
        for k in range(4):
            col = new[:, k] if subset is None else new[subset, k]
            rate_week = np.maximum(col, 1) * 7.0 / expo[k]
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
    # The regimes are defined on the REPORTED series, so the harmonisation step
    # legitimately moves the deaths regimes: a +269 addition in one week is a
    # substantial change in the reported curve of new confirmed deaths.  newD
    # already carries it.  The classification is run on the same newD array that
    # produced the Numbers quantiles -- no separate object.
    out["turning_points"]["deaths"] = classify(newD, expo_d, WnowD, mD, Ud)
    # Documentation only: what the deaths regimes would be WITHOUT the
    # harmonisation step, so its contribution can be read off directly.
    # (guarded: with P_HARMON_STEP = 1 the counterfactual subset is empty, which
    #  only happens in the sensitivity run, never in the published model)
    out["turning_points_deaths_no_harmon_step"] = (
        classify(newD, expo_d, WnowD, mD, Ud, subset=~harm_on)
        if (~harm_on).any() else None)
    out["diag"]["P_harmon_step_by_horizon"] = [
        float((harm_on & (harm_wk <= k)).mean()) for k in range(4)]
    out["diag"]["P_harmon_step_in_week"] = [
        float((harm_on & (harm_wk == k)).mean()) for k in range(4)]
    out["diag"]["median_new_deaths_no_step"] = (
        [float(np.median(newD[~harm_on, k])) for k in range(4)] if (~harm_on).any() else None)
    out["diag"]["median_cum_deaths_no_step"] = (
        [float(np.median(cumD[~harm_on, k])) for k in range(4)] if (~harm_on).any() else None)
    out["diag"]["median_cum_cases"] = [float(np.median(cumC[:, k])) for k in range(4)]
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
