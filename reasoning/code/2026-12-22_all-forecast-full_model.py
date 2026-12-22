#!/usr/bin/env python3
"""
2026-12-22 combined forecast — Deliverables 3.1 (Numbers) and 3.2 (Turning points).

ONE predictive distribution produces both: N paths of daily reported confirmed cases and
deaths over 2026-12-19 .. 2027-01-17.  The Numbers quantiles AND the regime probabilities are
read off the SAME paths; the median is never classified on its own.

Run with /usr/local/bin/python3.13 (numpy).

Outputs
  forecasts/all/numbers/2026-12-22_full.csv
  forecasts/all/turning_points/2026-12-22_full.csv
  reasoning/code/2026-12-22_all-forecast-full_sim.json
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-22_all-forecast-full"
FRAME = json.load(open(os.path.join(CODE, TAG + "_frame.json")))
EXT   = json.load(open(os.path.join(CODE, TAG + "_externals.json")))

FORECAST_DATE = FRAME["forecast_date"]
ANCHOR_DATE   = FRAME["anchor_date"]
ANCHOR        = {"cases": FRAME["anchor_cases"], "deaths": FRAME["anchor_deaths"]}
HZ            = FRAME["horizon_dates"]
DFA           = FRAME["days_from_anchor"]
WIN_DAYS      = FRAME["window_days"]                       # [9, 7, 7, 7]
EXP_C         = FRAME["exposure_windows_cases"]
EXP_D         = FRAME["exposure_windows_deaths"]
DOW_C         = FRAME["dow_factors_cases"]
DOW_D         = FRAME["dow_factors_deaths"]
PA            = FRAME["post_anchor_obs"]                   # 2026-12-19: 71 cases, 43 deaths

# =====================================================================================
#  NAMED JUDGMENT CALLS  (every one is documented in reasoning/2026-12-22_all-forecast-full.md)
# =====================================================================================
SEED            = 20261222
N_PATHS         = int(os.environ.get("N_PATHS_OVERRIDE", 400_000))
SENS            = os.environ.get("SENS", "BASE")

P = dict(
    # ---- the 2026-12-19 post-anchor day (section 3.2) ----------------------------
    # The combined CSV leaves 2026-12-19's cumulative cells blank because the INSP fallback
    # parser read the sitrep grid's "new of the day" cell.  71 and 43 are therefore the NEW
    # confirmed cases and deaths of 2026-12-19 - day 1 of the 9-day +1 window.  Both are
    # corroborated INDEPENDENTLY inside the repo: the INSP community-death line states
    # "28 of the 43 confirmed deaths of 19 December" and the psychosocial line states
    # "17 new confirmed cases in Ituri and 53 confirmed cases of the day in North Kivu"
    # (= 70, against 71 nationally).  Used in two places, each with its own weight.
    W_1219           = 0.75,     # weight on the trend/level estimators that include the day
    P_TRUST_1219     = 0.85,     # P(day 1 of the simulation is CONDITIONED on 71 / 43)

    # ---- trend: a mixture of three sources (section 4.1) -------------------------
    W_BMA            = 0.70,     # BMA over seven look-back windows on the in-repo series
    W_EPIFORECASTS   = 0.07,     # epiforecasts BVDOutbreakSize; cut AGAIN 0.10 -> 0.07: the
                                 #   page is STILL at data of 2026-11-24 (page updated
                                 #   2026-11-27), now 24 days before this anchor
    W_FLAT           = 0.23,     # flat anchor, raised 0.20 -> 0.23: fourteen weekly windows
                                 #   now oscillate about a plateau with NO trend (13-week
                                 #   log-slope +0.03%/wk) and the calibration record keeps
                                 #   punishing rounds that trusted a short slope
    EPIF_SD_WK       = 0.095,    # trimmed from the 0.100/wk its 90% CrI implies, trimmed
                                 #   LESS again (0.090 -> 0.095) for the extra staleness
    FLAT_SD_WK       = 0.040,
    GROWTH_SE_INFLATE= 1.30,     # inflation of the BMA's own posterior sd
    CALIB_GROWTH_SHIFT_WK = 0.0, # section 2: the case calibration slopes still straddle zero
                                 #   (pooled +0.0050/wk, post-block -0.0123/wk)

    # ---- named one-sided effects (section 4.1) -----------------------------------
    P_CONTROL        = 0.42, CONTROL_EFFECT_WK    = -0.015,
    P_RESURGENCE     = 0.56, RESURGENCE_EFFECT_WK = +0.015,
    PHARMA_GROWTH_EFFECT_WK = 0.0,   # assessed and set to zero (section 4.6)

    # ---- level (section 4.2) -----------------------------------------------------
    # 7-day weight CUT 0.40 -> 0.33 and 14-day RAISED 0.25 -> 0.32.  The anchor week is 408
    # confirmed cases against a 14-day rate of 64.1/day, a 10% dip, while the prevalent
    # caseload in isolation ROSE over the same week (7-day mean 1 105 against 1 042), and the
    # first post-anchor day rebounded to 71.  The dip therefore reads partly as pending
    # confirmation rather than as a fall in incidence.
    W_LEVEL_BMA = 0.35, W_LEVEL_7D = 0.33, W_LEVEL_14D = 0.32,
    LEVEL_BASE_LOG_SD = 0.055,   # the estimator spread is ADDED in quadrature, in code

    # ---- path dynamics (section 4.3) ---------------------------------------------
    GROWTH_RW_SD_DAY  = 0.0075,
    P_REGIME_STEP     = 0.33, REGIME_STEP_SD_WK = 0.085,
    SHARED_DAY_LOG_SD = 0.055,
    ASCERT_DRIFT_MEAN_DAY = 0.0, ASCERT_DRIFT_SD_DAY = 0.0028,

    # ---- death:case ratio, mean-reverting (section 4.4) --------------------------
    RHO_BAR_W_REALISED4 = 0.45,
    RHO_BAR_W_MIX       = 0.40,
    RHO_BAR_W_EWMA      = 0.15,
    RHO_BAR_HALFLIFE_WK = 6.0,
    RHO_BAR_SD          = 0.055, # computed in code; held at 0.055 because the deaths 90%
                                 #   coverage over all scored rounds is still 0.881
    RHO_PHI_LO = 0.30, RHO_PHI_HI = 1.50,
    # The province-mix drift is now MEASURED AT ZERO (+0.0004 log/wk against +0.0205 last
    # round): Ituri's and Nord-Kivu's two-week death:case ratios have converged (0.627 and
    # 0.603), so a further shift of incidence towards Nord-Kivu no longer moves the national
    # ratio.  The damping is irrelevant at this size and is kept only for the sensitivity run.
    RHO_DRIFT_FROM_MIX = True, RHO_DRIFT_MIX_DAMPING = 0.30,
    RHO_DRIFT_MEAN_WK = 0.0, RHO_DRIFT_SD_WK = 0.022,

    # ---- reporting-layer events (section 4.5) ------------------------------------
    P_DISRUPT = 0.58,            # cut 0.62 -> 0.58.  The Ituri cut-off WHO described on
                                 #   2026-12-08 as lasting "about two weeks" should be ending
                                 #   inside this window; Haut-Uele's point-of-entry report
                                 #   completeness recovered 29% -> 76% by 2026-12-19 and
                                 #   Ituri's contact follow-up stands at 89.1% (507 of 4 658
                                 #   unseen, 2026-12-16).  Against that: three petrol-bomb
                                 #   attacks on health facilities in Beni on 2026-12-16 (the
                                 #   third on the MSF treatment centre in 40 days), six burial
                                 #   workers attacked in Ituri in the week to 2026-12-21, a
                                 #   119-of-131 contact displacement in Rungu (Haut-Uele), and
                                 #   seven months of unpaid responder bonuses in Beni.
    DISRUPT_LOSS_MEAN = 0.050, DISRUPT_LOSS_SD = 0.030,
    DISRUPT_LOSS_CAP = 0.18,
    P_DISRUPT_PERSIST = 0.55,
    DISRUPT_CATCHUP = 0.45,
    CATCHUP_WEIGHTS = (0.45, 0.35, 0.20),
    # BACKLOG raised 0.22 -> 0.28 and its arrival moved to the FRONT of the window, because
    # this round the queue is dated and measured.  A strike of the North Kivu response
    # providers depressed case-finding across the anchor week and was lifted on 17 December:
    # INSP attributes the province's contact-follow-up recovery to 72.9% on 18 December,
    # "against 67.6%", to "the day after the lifting of the strike of the response providers",
    # and reports it recovering further to 75.7% on 19 December, with the Beni health zone
    # rising 32% -> 43% -> 55%.  The national rate moved 77.8% -> 78.9%.  The two reported days
    # that follow the lifting are the two largest of the fortnight (73 confirmed cases on
    # 18 December, +52.1% on the previous day in INSP's own words, and 71 on 19 December).
    # Seven points of control at Beni, Oicha and Mabalako remain on strike since 14 December
    # over more than three months of arrears, so the recovery is partial.
    P_BACKLOG = 0.28, BACKLOG_MEAN = 0.10, BACKLOG_SD = 0.05,
    BACKLOG_WEIGHTS = (0.40, 0.30, 0.18, 0.12),
    # END-OF-YEAR notification gap.  RAISED 0.30 -> 0.45 and the loss 3.0% -> 4.0%, and it is
    # no longer purely judged: Flowminder's Vodacom-based brief of 2026-12-18 measures the
    # end-of-year absence in the 71 affected health zones (about 10.5% of subscribers away on
    # a given day from 23 December to 4 January against 9.4% ordinarily, +11% and +13% in the
    # two analysed years; Mandima 13.6% -> 22.7%, +67%), the rise starting about 20 December
    # and ending in the first week of January.  25 December falls in +1 and 1 January in +2.
    P_HOLIDAY = 0.45, HOLIDAY_LOSS_MEAN = 0.040, HOLIDAY_LOSS_SD = 0.025,
    HOLIDAY_WINDOWS = (0, 1), HOLIDAY_CATCHUP = 0.60,
    # END-OF-YEAR MOBILITY -> TRANSMISSION, new this round.  The same Flowminder brief is the
    # only measured mixing signal available.  With a 15.3-day mean generation time, extra
    # mixing from about 20 December can only show in CONFIRMED cases from the second week of
    # January, i.e. in +3 and +4, and in deaths later still, so the deaths share is half and
    # falls in +4 only.
    P_MOBILITY = 0.45, MOBILITY_UPLIFT_MEAN = 0.035, MOBILITY_UPLIFT_SD = 0.025,
    MOBILITY_WINDOWS_CASES = (2, 3), MOBILITY_DEATH_FRACTION = 0.5,
    # retrospective MORTALITY reconciliation step (deaths only).  HELD at 0.09: INSP's
    # data-management pillar is still reconciling the Ituri and Tshopo series with the
    # national base (highlights of 6 and 7 December), 493 Ituri deaths are still carried on a
    # separate "to be allocated" line, and INSP's own 13 and 16 December annotations show the
    # burial and post-mortem indicators not reconciling between the deck and the health-zone
    # tables.  ECDC repeats on 2026-12-17 that DRC case and death data are "under continuous
    # review and harmonisation".
    P_HARMON_STEP = 0.09, HARMON_SIZE = 220.0, HARMON_LOG_SD = 0.35,

    # ---- turning-point bands (section 5.2) ---------------------------------------
    BAND_A = 0.105, BAND_B = 0.022,     # b_k = max(BAND_A + BAND_B*k, U_FLOOR_FRAC*U)
    THETA_A = 0.115, THETA_B = 0.027,   # theta_k = max(THETA_A + THETA_B*k, U_FLOOR_FRAC*U)
    U_FLOOR_FRAC = 0.90,
)

VARIANTS = {
    "NO_1219":         dict(W_1219=0.0, P_TRUST_1219=0.0),
    "FULL_1219":       dict(W_1219=1.0, P_TRUST_1219=1.0),
    "BMA_ONLY":        dict(W_BMA=1.0, W_EPIFORECASTS=0.0, W_FLAT=0.0),
    "NO_EPIF":         dict(W_BMA=0.75, W_EPIFORECASTS=0.0, W_FLAT=0.25),
    "EPIF_PREV_WT":    dict(W_BMA=0.70, W_EPIFORECASTS=0.10, W_FLAT=0.20),
    "CALIB_POSTBLOCK_C": dict(CALIB_GROWTH_SHIFT_WK=-0.01229),
    "CALIB_ALLROUNDS_C": dict(CALIB_GROWTH_SHIFT_WK=+0.00498),
    "LEVEL_ALL_7D":    dict(W_LEVEL_BMA=0.0, W_LEVEL_7D=1.0, W_LEVEL_14D=0.0),
    "LEVEL_ALL_BMA":   dict(W_LEVEL_BMA=1.0, W_LEVEL_7D=0.0, W_LEVEL_14D=0.0),
    "LEVEL_ALL_14D":   dict(W_LEVEL_BMA=0.0, W_LEVEL_7D=0.0, W_LEVEL_14D=1.0),
    "LEVEL_PREV_WTS":  dict(W_LEVEL_BMA=0.35, W_LEVEL_7D=0.40, W_LEVEL_14D=0.25),
    "SE_INFLATE_1":    dict(GROWTH_SE_INFLATE=1.00),
    "SE_INFLATE_16":   dict(GROWTH_SE_INFLATE=1.60),
    "NO_CONTROL":      dict(P_CONTROL=0.0),
    "CONTROL_CERTAIN": dict(P_CONTROL=1.0, CONTROL_EFFECT_WK=-0.030),
    "EFFECTS_PREV":    dict(P_CONTROL=0.40, P_RESURGENCE=0.55),
    "EFFECTS_NEUTRAL": dict(P_CONTROL=0.50, P_RESURGENCE=0.50),
    "NO_RESURGENCE":   dict(P_RESURGENCE=0.0),
    "RESURGE_CERTAIN": dict(P_RESURGENCE=1.0, RESURGENCE_EFFECT_WK=+0.030),
    "NO_DISRUPT":      dict(P_DISRUPT=0.0),
    "DISRUPT_PREV":    dict(P_DISRUPT=0.62, DISRUPT_LOSS_MEAN=0.055),
    "DISRUPT_DEEP":    dict(P_DISRUPT=1.0, DISRUPT_LOSS_MEAN=0.140),
    "NO_HOLIDAY":      dict(P_HOLIDAY=0.0),
    "HOLIDAY_PREV":    dict(P_HOLIDAY=0.30, HOLIDAY_LOSS_MEAN=0.030, HOLIDAY_LOSS_SD=0.020),
    "HOLIDAY_CERTAIN": dict(P_HOLIDAY=1.0, HOLIDAY_LOSS_MEAN=0.070),
    "NO_MOBILITY":     dict(P_MOBILITY=0.0),
    "MOBILITY_CERTAIN":dict(P_MOBILITY=1.0, MOBILITY_UPLIFT_MEAN=0.060),
    "NO_BACKLOG":      dict(P_BACKLOG=0.0),
    "BACKLOG_2X":      dict(P_BACKLOG=0.56),
    "BACKLOG_PREV":    dict(P_BACKLOG=0.22, BACKLOG_WEIGHTS=(0.25, 0.25, 0.25, 0.25)),
    "BACKLOG_UNIFORM": dict(BACKLOG_WEIGHTS=(0.25, 0.25, 0.25, 0.25)),
    "NO_HARMON":       dict(P_HARMON_STEP=0.0),
    "HARMON_CERTAIN":  dict(P_HARMON_STEP=1.0),
    "RHO_BAR_EWMA_ONLY": dict(RHO_BAR_W_REALISED4=0.0, RHO_BAR_W_MIX=0.0, RHO_BAR_W_EWMA=1.0),
    "RHO_BAR_MIX_ONLY":  dict(RHO_BAR_W_REALISED4=0.0, RHO_BAR_W_MIX=1.0, RHO_BAR_W_EWMA=0.0),
    "RHO_BAR_REAL_ONLY": dict(RHO_BAR_W_REALISED4=1.0, RHO_BAR_W_MIX=0.0, RHO_BAR_W_EWMA=0.0),
    "RHO_SD_COMPUTED": dict(RHO_BAR_SD=None),     # filled in code with the computed value
    "RHO_SD_WIDE":     dict(RHO_BAR_SD=0.070),
    "RHO_DRIFT_UP":    dict(RHO_DRIFT_FROM_MIX=False, RHO_DRIFT_MEAN_WK=+0.020),
    "RHO_DRIFT_DOWN":  dict(RHO_DRIFT_FROM_MIX=False, RHO_DRIFT_MEAN_WK=-0.020),
    "RHO_FAST_REVERT": dict(RHO_PHI_LO=0.35, RHO_PHI_HI=1.60),
    "NO_RHO_REVERSION":dict(RHO_PHI_LO=0.02, RHO_PHI_HI=0.10),
    "NO_REGIME_STEP":  dict(P_REGIME_STEP=0.0),
    "ASCERT_SD_2X":    dict(ASCERT_DRIFT_SD_DAY=0.0056),
    "PHARMA_M2":       dict(PHARMA_GROWTH_EFFECT_WK=-0.020),
    "STEP_SD_PREV":    dict(REGIME_STEP_SD_WK=0.075),
    "BASE2":           dict(),
}
if SENS != "BASE":
    P.update({k: v for k, v in VARIANTS[SENS].items() if v is not None})

# =====================================================================================
#  Derived inputs from the frame
# =====================================================================================
w19 = P["W_1219"]

def blend(a, b):
    return (1.0 - w19) * a + w19 * b

b_bma    = blend(FRAME["bma_cases"]["b"], FRAME["bma_cases_plus1219"]["b"])
sd_bma   = blend(FRAME["bma_cases"]["sd"], FRAME["bma_cases_plus1219"]["sd"]) * P["GROWTH_SE_INFLATE"]
icpt_bma = blend(FRAME["bma_cases"]["intercept_per_day"],
                 FRAME["bma_cases_plus1219"]["intercept_per_day"])
r7  = blend(FRAME["rates_cases"]["7"],  FRAME["rates_cases_plus1219"]["7"])
r14 = blend(FRAME["rates_cases"]["14"], FRAME["rates_cases_plus1219"]["14"])

d_icpt = blend(FRAME["bma_deaths"]["intercept_per_day"],
               FRAME["bma_deaths_plus1219"]["intercept_per_day"])
d_r7   = blend(FRAME["rates_deaths"]["7"],  FRAME["rates_deaths_plus1219"]["7"])
d_r14  = blend(FRAME["rates_deaths"]["14"], FRAME["rates_deaths_plus1219"]["14"])

L0 = P["W_LEVEL_BMA"] * icpt_bma + P["W_LEVEL_7D"] * r7 + P["W_LEVEL_14D"] * r14
rho0 = math.exp(P["W_LEVEL_BMA"] * math.log(d_icpt / icpt_bma)
                + P["W_LEVEL_7D"] * math.log(d_r7 / r7)
                + P["W_LEVEL_14D"] * math.log(d_r14 / r14))

# LEVEL_LOG_SD is DERIVED: the base sd plus the spread of the three level estimators
_lw = [P["W_LEVEL_BMA"], P["W_LEVEL_7D"], P["W_LEVEL_14D"]]
_le = [math.log(icpt_bma), math.log(r7), math.log(r14)]
_lm = sum(w * x for w, x in zip(_lw, _le))
LEVEL_SPREAD_SD = math.sqrt(sum(w * (x - _lm) ** 2 for w, x in zip(_lw, _le)))
LEVEL_LOG_SD = math.sqrt(P["LEVEL_BASE_LOG_SD"] ** 2 + LEVEL_SPREAD_SD ** 2)

# ---- OU target rho_bar: a geometric blend of THREE estimators (section 4.4) ----------
ratios = FRAME["ratios"]
hl = P["RHO_BAR_HALFLIFE_WK"]
wts = [0.5 ** ((len(ratios) - 1 - i) / hl) for i in range(len(ratios))]
rho_ewma = math.exp(sum(w * math.log(r) for w, r in zip(wts, ratios)) / sum(wts))

weeks4 = FRAME["weeks"][-4:]
rho_real4 = sum(w["deaths"] for w in weeks4) / sum(w["cases"] for w in weeks4)
rho_mix = EXT["mix_implied_death_case_ratio"]

_wsum = P["RHO_BAR_W_REALISED4"] + P["RHO_BAR_W_MIX"] + P["RHO_BAR_W_EWMA"]
rho_bar = math.exp((P["RHO_BAR_W_REALISED4"] * math.log(rho_real4)
                    + P["RHO_BAR_W_MIX"] * math.log(rho_mix)
                    + P["RHO_BAR_W_EWMA"] * math.log(rho_ewma)) / _wsum)

_wsp = [P["RHO_BAR_W_REALISED4"], P["RHO_BAR_W_MIX"], P["RHO_BAR_W_EWMA"]]
_est = [math.log(rho_real4), math.log(rho_mix), math.log(rho_ewma)]
_m = sum(w * x for w, x in zip(_wsp, _est)) / _wsum
RHO_ESTIMATOR_SPREAD_SD = math.sqrt(sum(w * (x - _m) ** 2 for w, x in zip(_wsp, _est)) / _wsum)
RHO_IMPLIED_WEEKLY_SD = math.sqrt(max(FRAME["U_deaths"] ** 2 - FRAME["U_cases"] ** 2, 0.0))
RHO_BAR_SD_COMPUTED = math.sqrt(RHO_ESTIMATOR_SPREAD_SD ** 2 + RHO_IMPLIED_WEEKLY_SD ** 2)
if P["RHO_BAR_SD"] is None:
    P["RHO_BAR_SD"] = RHO_BAR_SD_COMPUTED

rho_drift_mix = EXT["mix_shift_log_per_week"] * P["RHO_DRIFT_MIX_DAMPING"]
if P["RHO_DRIFT_FROM_MIX"]:
    P["RHO_DRIFT_MEAN_WK"] = P["RHO_DRIFT_MEAN_WK"] + rho_drift_mix

K_C, K_D = FRAME["k_cases"], FRAME["k_deaths"]
U_C, U_D = FRAME["U_cases"], FRAME["U_deaths"]

NDAYS = DFA[-1]                                   # 30 this round
day_dates = [dt.date.fromisoformat(ANCHOR_DATE) + dt.timedelta(days=i + 1) for i in range(NDAYS)]
dowc = np.array([DOW_C[d.weekday()] for d in day_dates])
dowd = np.array([DOW_D[d.weekday()] for d in day_dates])
bounds = np.cumsum([0] + WIN_DAYS)                # [0, 9, 16, 23, 30]

g_mix = (P["W_BMA"] * b_bma
         + P["W_EPIFORECASTS"] * EXT["epiforecasts"]["growth_centre_per_week"]
         + P["W_FLAT"] * 0.0)
g_central = (g_mix + P["CALIB_GROWTH_SHIFT_WK"]
             + P["P_CONTROL"] * P["CONTROL_EFFECT_WK"]
             + P["P_RESURGENCE"] * P["RESURGENCE_EFFECT_WK"]
             + P["PHARMA_GROWTH_EFFECT_WK"])

# =====================================================================================
#  Simulation
# =====================================================================================
rng = np.random.default_rng(SEED)
N = N_PATHS

u = rng.random(N)
b = np.empty(N)
src = np.zeros(N, dtype=np.int8)
cut1, cut2 = P["W_BMA"], P["W_BMA"] + P["W_EPIFORECASTS"]
m1 = u < cut1
m2 = (u >= cut1) & (u < cut2)
m3 = u >= cut2
b[m1] = rng.normal(b_bma, sd_bma, m1.sum())
b[m2] = rng.normal(EXT["epiforecasts"]["growth_centre_per_week"], P["EPIF_SD_WK"], m2.sum())
b[m3] = rng.normal(0.0, P["FLAT_SD_WK"], m3.sum())
src[m2] = 1; src[m3] = 2
b += P["CALIB_GROWTH_SHIFT_WK"] + P["PHARMA_GROWTH_EFFECT_WK"]
b += np.where(rng.random(N) < P["P_CONTROL"], P["CONTROL_EFFECT_WK"], 0.0)
b += np.where(rng.random(N) < P["P_RESURGENCE"], P["RESURGENCE_EFFECT_WK"], 0.0)

L = L0 * np.exp(rng.normal(0.0, LEVEL_LOG_SD, N))

g_day = b / 7.0
rw = rng.normal(0.0, P["GROWTH_RW_SD_DAY"], (N, NDAYS)).cumsum(axis=1)
step_on = rng.random(N) < P["P_REGIME_STEP"]
step_sz = rng.normal(0.0, P["REGIME_STEP_SD_WK"] / 7.0, N) * step_on
step_day = rng.integers(1, NDAYS, N)
step_mask = (np.arange(NDAYS)[None, :] >= step_day[:, None]).astype(np.float64)
asc = rng.normal(P["ASCERT_DRIFT_MEAN_DAY"], P["ASCERT_DRIFT_SD_DAY"], N)

t = np.arange(1, NDAYS + 1)[None, :]
log_lam_c = (np.log(L)[:, None] + g_day[:, None] * t + rw
             + step_sz[:, None] * step_mask * (t - step_day[:, None]).clip(min=0)
             + asc[:, None] * t)
lam_c = np.exp(log_lam_c) * dowc[None, :]

rb  = rho_bar * np.exp(rng.normal(0.0, P["RHO_BAR_SD"], N))
phi = rng.uniform(P["RHO_PHI_LO"], P["RHO_PHI_HI"], N)
dlt = rng.normal(P["RHO_DRIFT_MEAN_WK"], P["RHO_DRIFT_SD_WK"], N)
wk  = t / 7.0
log_rho = (np.log(rb)[:, None]
           + (np.log(rho0) - np.log(rb))[:, None] * np.exp(-phi[:, None] * wk)
           + dlt[:, None] * wk)
lam_d = lam_c / dowc[None, :] * np.exp(log_rho) * dowd[None, :]

shared = np.exp(rng.normal(-0.5 * P["SHARED_DAY_LOG_SD"] ** 2, P["SHARED_DAY_LOG_SD"], (N, NDAYS)))
lam_c *= shared
lam_d *= shared

def nb(lam, k):
    g = rng.gamma(k, 1.0 / k, lam.shape)
    return rng.poisson(lam * g)

yc = nb(lam_c, K_C).astype(np.float64)
yd = nb(lam_d, K_D).astype(np.float64)

# ---- condition day 1 (2026-12-19) on the observed increment where it is trusted ------
trust = rng.random(N) < P["P_TRUST_1219"]
yc[trust, 0] = PA["new_cases"]
yd[trust, 0] = PA["new_deaths"]

def wsum(y):
    return np.stack([y[:, bounds[i]:bounds[i + 1]].sum(axis=1) for i in range(4)], axis=1)

wc = wsum(yc)
wd = wsum(yd)

# =====================================================================================
#  Reporting-layer events, applied on the window sums
# =====================================================================================
def disruption(n):
    mult = np.ones((n, 4))
    on = rng.random(n) < P["P_DISRUPT"]
    loss = np.clip(rng.normal(P["DISRUPT_LOSS_MEAN"], P["DISRUPT_LOSS_SD"], n),
                   0.0, P["DISRUPT_LOSS_CAP"]) * on
    persist = (rng.random(n) < P["P_DISRUPT_PERSIST"]) & on
    mult[:, 0] -= loss
    mult[:, 1] -= loss * persist
    back = (loss + loss * persist) * P["DISRUPT_CATCHUP"]
    cw = P["CATCHUP_WEIGHTS"]
    end1 = (~persist) & on
    end2 = persist
    for j, wgt in enumerate(cw):
        if 1 + j <= 3:
            mult[:, 1 + j] += np.where(end1, back * wgt, 0.0)
        if 2 + j <= 3:
            mult[:, 2 + j] += np.where(end2, back * wgt, 0.0)
    return mult, on, loss

dis_mult, dis_on, dis_loss = disruption(N)

hol_mult = np.ones((N, 4))
hol_on = rng.random(N) < P["P_HOLIDAY"]
hol_loss = np.clip(rng.normal(P["HOLIDAY_LOSS_MEAN"], P["HOLIDAY_LOSS_SD"], N), 0.0, 0.14) * hol_on
for wj in P["HOLIDAY_WINDOWS"]:
    hol_mult[:, wj] -= hol_loss
    if wj + 1 <= 3:
        hol_mult[:, wj + 1] += hol_loss * P["HOLIDAY_CATCHUP"]

bk_on  = rng.random(N) < P["P_BACKLOG"]
bk_sz  = np.clip(rng.normal(P["BACKLOG_MEAN"], P["BACKLOG_SD"], N), 0.0, None) * bk_on
bk_wk  = rng.choice(4, N, p=np.array(P["BACKLOG_WEIGHTS"]) / sum(P["BACKLOG_WEIGHTS"]))
bk_mult = np.ones((N, 4))
bk_mult[np.arange(N), bk_wk] += bk_sz

rep_mult = dis_mult * hol_mult * bk_mult
wc_adj = wc * rep_mult
wd_adj = wd * rep_mult

# ---- end-of-year mobility -> transmission uplift (incidence, not reporting) ----------
mob_on = rng.random(N) < P["P_MOBILITY"]
mob_u = np.clip(rng.normal(P["MOBILITY_UPLIFT_MEAN"], P["MOBILITY_UPLIFT_SD"], N), 0.0, 0.15) * mob_on
mob_c = np.ones((N, 4))
for wj in P["MOBILITY_WINDOWS_CASES"]:
    mob_c[:, wj] += mob_u
mob_d = np.ones((N, 4))
mob_d[:, 3] += mob_u * P["MOBILITY_DEATH_FRACTION"]
wc_adj = wc_adj * mob_c
wd_adj = wd_adj * mob_d

# ---- Ituri mortality harmonisation step (deaths only), one week, arrival weights -----
harm_on = rng.random(N) < P["P_HARMON_STEP"]
harm_sz = P["HARMON_SIZE"] * np.exp(rng.normal(0.0, P["HARMON_LOG_SD"], N)) * harm_on
aw = np.array([0.30, 0.27, 0.23, 0.20])
harm_wk = rng.choice(4, N, p=aw)
harm_add = np.zeros((N, 4))
harm_add[np.arange(N), harm_wk] = harm_sz
wd_adj = wd_adj + harm_add

wc_adj = np.rint(np.clip(wc_adj, 0, None))
wd_adj = np.rint(np.clip(wd_adj, 0, None))

cum_c = ANCHOR["cases"] + np.cumsum(wc_adj, axis=1)
cum_d = ANCHOR["deaths"] + np.cumsum(wd_adj, axis=1)

# =====================================================================================
#  Deliverable 3.1 — quantiles
# =====================================================================================
QP = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]

def qrow(x):
    return [int(round(v)) for v in np.percentile(x, QP)]

numbers = {}
for metric, new_, cum_ in (("cases", wc_adj, cum_c), ("deaths", wd_adj, cum_d)):
    for k in range(4):
        numbers[(metric, "new", k)] = qrow(new_[:, k])
        numbers[(metric, "cumulative", k)] = qrow(cum_[:, k])

for metric in ("cases", "deaths"):
    a = ANCHOR[metric]
    numbers[(metric, "cumulative", 0)] = [a + v for v in numbers[(metric, "new", 0)]]
    for k in range(4):
        for key in ("new", "cumulative"):
            row = numbers[(metric, key, k)]
            for i in range(1, len(row)):
                row[i] = max(row[i], row[i - 1])
        numbers[(metric, "cumulative", k)] = [max(v, a) for v in numbers[(metric, "cumulative", k)]]
    for k in range(1, 4):
        prev = numbers[(metric, "cumulative", k - 1)]
        cur = numbers[(metric, "cumulative", k)]
        numbers[(metric, "cumulative", k)] = [max(c, p) for c, p in zip(cur, prev)]

# =====================================================================================
#  Deliverable 3.2 — regimes, from the SAME paths
# =====================================================================================
W_now_c = L0 * 7.0
W_now_d = W_now_c * rho0

expc = np.array(EXP_C); expd = np.array(EXP_D)
rate_c = wc_adj / expc[None, :] * 7.0
rate_d = wd_adj / expd[None, :] * 7.0

# window centres in weeks from the centre of the anchor week (the 7 days ending at the anchor,
# centre 3 days before the anchor)
ANCHOR_WEEK_CENTRE_OFFSET_DAYS = -3.0
win_centres = []
for i in range(4):
    s_off = int(bounds[i]) + 1
    e_off = int(bounds[i + 1])
    c_off = 0.5 * (s_off + e_off)
    win_centres.append((c_off - ANCHOR_WEEK_CENTRE_OFFSET_DAYS) / 7.0)

phi_bar = 0.5 * (P["RHO_PHI_LO"] + P["RHO_PHI_HI"])
mob_mean_c = [P["P_MOBILITY"] * P["MOBILITY_UPLIFT_MEAN"] if k in P["MOBILITY_WINDOWS_CASES"] else 0.0
              for k in range(4)]
mob_mean_d = [P["P_MOBILITY"] * P["MOBILITY_UPLIFT_MEAN"] * P["MOBILITY_DEATH_FRACTION"]
              if k == 3 else 0.0 for k in range(4)]
mu_c, mu_d = [], []
for k, ck in enumerate(win_centres):
    mu_c.append(g_central * ck + math.log1p(mob_mean_c[k]))
    log_rho_k = (math.log(rho_bar) + (math.log(rho0) - math.log(rho_bar)) * math.exp(-phi_bar * ck)
                 + P["RHO_DRIFT_MEAN_WK"] * ck)
    mu_d.append(g_central * ck + (log_rho_k - math.log(rho0)) + math.log1p(mob_mean_d[k]))

def regimes(rate, W_now, mu, U):
    out = []
    for k in range(4):
        r = np.log(np.maximum(rate[:, k], 0.5) / W_now)
        bk = max(P["BAND_A"] + P["BAND_B"] * (k + 1), P["U_FLOOR_FRAC"] * U)
        th = max(P["THETA_A"] + P["THETA_B"] * (k + 1), P["U_FLOOR_FRAC"] * U)
        cont = np.abs(r - mu[k]) <= bk
        reacc = (~cont) & (r > mu[k] + bk) & (r > th)
        peak = (~cont) & (r < mu[k] - bk) & (r < -th)
        plat = ~(cont | reacc | peak)
        out.append(dict(k=k + 1, b=bk, theta=th, mu=mu[k],
                        continued_trend=float(cont.mean()),
                        reacceleration=float(reacc.mean()),
                        peak_decline=float(peak.mean()),
                        plateau=float(plat.mean()),
                        median_ratio=float(np.median(rate[:, k]) / W_now),
                        p_above_now=float((rate[:, k] > W_now).mean())))
    return out

reg_c = regimes(rate_c, W_now_c, mu_c, U_C)
reg_d = regimes(rate_d, W_now_d, mu_d, U_D)

def round_regimes(rg):
    out = []
    for r in rg:
        p = {k: r[k] for k in ("continued_trend", "reacceleration", "peak_decline", "plateau")}
        rd = {k: round(v, 2) for k, v in p.items()}
        rd["continued_trend"] = round(p["continued_trend"], 2)
        chg = ["plateau", "peak_decline", "reacceleration"]
        big = max(chg, key=lambda c: rd[c])
        target = round(1.0 - rd["continued_trend"], 2)
        rd[big] = round(target - sum(rd[c] for c in chg if c != big), 2)
        if rd[big] < 0:
            rd[big] = 0.0
            rd["continued_trend"] = round(1.0 - sum(rd[c] for c in chg), 2)
        rd["any_substantial_change"] = round(sum(rd[c] for c in chg), 2)
        out.append(rd)
    return out

rc, rdd = round_regimes(reg_c), round_regimes(reg_d)
reg_d_nohar = regimes(rate_d[~harm_on], W_now_d, mu_d, U_D)

# =====================================================================================
#  Write the two CSVs
# =====================================================================================
if SENS == "BASE":
    npath = os.path.join(ROOT, "forecasts/all/numbers", FORECAST_DATE + "_full.csv")
    os.makedirs(os.path.dirname(npath), exist_ok=True)
    with open(npath, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["forecast_date","anchor_date","days_from_anchor","country","metric","type",
                    "horizon","horizon_date"] + QL)
        for metric in ("cases", "deaths"):
            for typ in ("new", "cumulative"):
                for k in range(4):
                    w.writerow([FORECAST_DATE, ANCHOR_DATE, DFA[k], "DRC", metric, typ,
                                "+%d" % (k + 1), HZ[k]] + numbers[(metric, typ, k)])

    tpath = os.path.join(ROOT, "forecasts/all/turning_points", FORECAST_DATE + "_full.csv")
    os.makedirs(os.path.dirname(tpath), exist_ok=True)
    EVENTS = ["continued_trend","any_substantial_change","plateau","peak_decline","reacceleration"]
    with open(tpath, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["forecast_date","anchor_date","days_from_anchor","country","metric","event",
                    "horizon","horizon_date","probability"])
        for metric, rg in (("cases", rc), ("deaths", rdd)):
            for ev in EVENTS:
                for k in range(4):
                    w.writerow([FORECAST_DATE, ANCHOR_DATE, DFA[k], "DRC", metric, ev,
                                "+%d" % (k + 1), HZ[k], "%.2f" % rg[k][ev]])

# =====================================================================================
#  Diagnostics
# =====================================================================================
diag = dict(
    variant=SENS, seed=SEED, n_paths=N, params={k: v for k, v in P.items()},
    frame=dict(anchor_date=ANCHOR_DATE, anchor=ANCHOR, horizons=HZ, days_from_anchor=DFA,
               window_days=WIN_DAYS, exposure_cases=EXP_C, exposure_deaths=EXP_D,
               post_anchor_obs=PA),
    level=dict(L0_per_day=L0, W_now_cases=W_now_c, W_now_deaths=W_now_d,
               bma_intercept=icpt_bma, rate7=r7, rate14=r14,
               level_spread_sd=LEVEL_SPREAD_SD, level_log_sd=LEVEL_LOG_SD),
    growth=dict(b_bma_log_wk=b_bma, bma_pct_wk=100 * math.expm1(b_bma), sd_bma=sd_bma,
                g_mixture_log_wk=g_mix, g_central_log_wk=g_central,
                g_central_pct_wk=100 * math.expm1(g_central),
                Rt_proxy_Tg15_3=math.exp(g_central / 7.0 * 15.3)),
    ratio=dict(rho0=rho0, rho_bar=rho_bar, rho_ewma=rho_ewma, rho_realised_4wk=rho_real4,
               rho_mix_implied=rho_mix,
               implied_weekly_rho_log_sd=RHO_IMPLIED_WEEKLY_SD,
               rho_estimator_spread_sd=RHO_ESTIMATOR_SPREAD_SD,
               rho_bar_sd_computed=RHO_BAR_SD_COMPUTED, rho_bar_sd_used=P["RHO_BAR_SD"],
               rho_drift_from_mix_log_per_wk=rho_drift_mix,
               rho_drift_mean_used_log_per_wk=P["RHO_DRIFT_MEAN_WK"], weekly_ratios=ratios),
    dispersion=dict(k_cases=K_C, k_deaths=K_D), realised_log_sd=dict(U_cases=U_C, U_deaths=U_D),
    reporting_multiplier_mean=[float(rep_mult[:, k].mean()) for k in range(4)],
    mobility_multiplier_mean=dict(cases=[float(mob_c[:, k].mean()) for k in range(4)],
                                  deaths=[float(mob_d[:, k].mean()) for k in range(4)]),
    harmonisation=dict(p=P["P_HARMON_STEP"],
                       p_by_horizon=[float(((harm_wk <= k) & harm_on).mean()) for k in range(4)]),
    window_centres_weeks=win_centres, mu_cases=mu_c, mu_deaths=mu_d,
    medians=dict(
        cases_new=[int(np.median(wc_adj[:, k])) for k in range(4)],
        deaths_new=[int(np.median(wd_adj[:, k])) for k in range(4)],
        cases_weekly_equiv=[float(np.median(rate_c[:, k])) for k in range(4)],
        deaths_weekly_equiv=[float(np.median(rate_d[:, k])) for k in range(4)],
        reported_death_case=[float(np.median(wd_adj[:, k] / np.maximum(wc_adj[:, k], 1)))
                             for k in range(4)]),
    width90_over_median=dict(
        cases=[float((np.percentile(wc_adj[:, k], 95) - np.percentile(wc_adj[:, k], 5))
                     / np.median(wc_adj[:, k])) for k in range(4)],
        deaths=[float((np.percentile(wd_adj[:, k], 95) - np.percentile(wd_adj[:, k], 5))
                      / np.median(wd_adj[:, k])) for k in range(4)]),
    regimes_cases=reg_c, regimes_deaths=reg_d,
    regimes_cases_rounded=rc, regimes_deaths_rounded=rdd,
    regimes_deaths_no_harmonisation=reg_d_nohar,
    numbers={f"{m}|{t}|+{k+1}": numbers[(m, t, k)]
             for m in ("cases", "deaths") for t in ("new", "cumulative") for k in range(4)},
)
if SENS == "BASE":
    json.dump(diag, open(os.path.join(CODE, TAG + "_sim.json"), "w"), indent=1)

print("variant", SENS)
print("L0 %.3f/day  W_now cases %.1f  deaths %.1f  rho0 %.4f  rho_bar %.4f"
      % (L0, W_now_c, W_now_d, rho0, rho_bar))
print("level estimators: BMA %.2f  7d %.2f  14d %.2f ; spread sd %.4f -> LEVEL_LOG_SD %.4f"
      % (icpt_bma, r7, r14, LEVEL_SPREAD_SD, LEVEL_LOG_SD))
print("rho_bar blend: realised4 %.4f  mix %.4f  ewma %.4f ; rho drift %+.5f/wk"
      % (rho_real4, rho_mix, rho_ewma, P["RHO_DRIFT_MEAN_WK"]))
print("RHO_BAR_SD: estimator spread %.4f (+) implied weekly %.4f = computed %.4f ; used %.4f"
      % (RHO_ESTIMATOR_SPREAD_SD, RHO_IMPLIED_WEEKLY_SD, RHO_BAR_SD_COMPUTED, P["RHO_BAR_SD"]))
print("BMA %.3f%%/wk -> mixture %.3f%%/wk -> central %.3f%%/wk ; Rt(Tg=15.3d) %.4f"
      % (100 * math.expm1(b_bma), 100 * math.expm1(g_mix), 100 * math.expm1(g_central),
         math.exp(g_central / 7.0 * 15.3)))
print("window centres (wk)", [round(c, 3) for c in win_centres])
print("mu_cases ", [round(m, 4) for m in mu_c])
print("mu_deaths", [round(m, 4) for m in mu_d])
print("reporting multiplier means", [round(float(rep_mult[:, k].mean()), 4) for k in range(4)])
print("mobility multiplier means  C", [round(float(mob_c[:, k].mean()), 4) for k in range(4)],
      " D", [round(float(mob_d[:, k].mean()), 4) for k in range(4)])
print("\nmedians  cases new", diag["medians"]["cases_new"], " deaths new", diag["medians"]["deaths_new"])
print("weekly-equivalent cases", [round(x, 1) for x in diag["medians"]["cases_weekly_equiv"]],
      " deaths", [round(x, 1) for x in diag["medians"]["deaths_weekly_equiv"]])
print("reported death:case", [round(x, 3) for x in diag["medians"]["reported_death_case"]])
print("90% width / median  cases", [round(x, 3) for x in diag["width90_over_median"]["cases"]],
      " deaths", [round(x, 3) for x in diag["width90_over_median"]["deaths"]])
if SENS == "BASE":
    for m, t in [("cases","new"),("cases","cumulative"),("deaths","new"),("deaths","cumulative")]:
        print(m, t, [numbers[(m,t,k)][9] for k in range(4)],
              "  lo90", [numbers[(m,t,k)][0] for k in range(4)],
              "  hi90", [numbers[(m,t,k)][18] for k in range(4)])
    print("\nregimes cases :", rc)
    print("regimes deaths:", rdd)
    print("bands cases   :", [(round(r["b"],4), round(r["theta"],4), round(r["mu"],4)) for r in reg_c])
    print("bands deaths  :", [(round(r["b"],4), round(r["theta"],4), round(r["mu"],4)) for r in reg_d])
    print("median rate/W_now cases", [round(r["median_ratio"], 3) for r in reg_c],
          " P(>now)", [round(r["p_above_now"], 2) for r in reg_c])
    print("median rate/W_now deaths", [round(r["median_ratio"], 3) for r in reg_d],
          " P(>now)", [round(r["p_above_now"], 2) for r in reg_d])
    print("deaths regimes w/o harmonisation:",
          [(round(r["continued_trend"],3), round(r["reacceleration"],3)) for r in reg_d_nohar])
