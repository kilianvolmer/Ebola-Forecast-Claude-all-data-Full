#!/usr/bin/env python3
"""
2026-12-15 combined forecast — Deliverables 3.1 (Numbers) and 3.2 (Turning points).

ONE predictive distribution produces both: N paths of daily reported confirmed cases and
deaths over 2026-12-13 .. 2027-01-10.  The Numbers quantiles AND the regime probabilities
are read off the SAME paths; the median is never classified on its own.

Run with /usr/local/bin/python3.13 (numpy).

Outputs
  forecasts/all/numbers/2026-12-15_full.csv
  forecasts/all/turning_points/2026-12-15_full.csv
  reasoning/code/2026-12-15_all-forecast-full_sim.json
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-15_all-forecast-full"
FRAME = json.load(open(os.path.join(CODE, TAG + "_frame.json")))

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

# =====================================================================================
#  NAMED JUDGMENT CALLS  (every one is documented in reasoning/2026-12-15_all-forecast-full.md)
# =====================================================================================
SEED            = 20261215
N_PATHS         = int(os.environ.get("N_PATHS_OVERRIDE", 400_000))
SENS            = os.environ.get("SENS", "BASE")

P = dict(
    # ---- trend: a mixture of three sources (section 4.1) -------------------------
    W_BMA            = 0.70,     # BMA over seven look-back windows on the in-repo series
    W_EPIFORECASTS   = 0.10,     # epiforecasts BVDOutbreakSize latest growth rate; cut again
                                 #   0.15 -> 0.10 because the page has STILL not been
                                 #   refreshed: data to 2026-11-24, 18 days before this anchor
    W_FLAT           = 0.20,     # flat anchor, raised 0.15 -> 0.20: thirteen weeks of
                                 #   oscillation about a plateau, and the calibration record
                                 #   shows every round that trusted a short slope was punished
    EPIF_B_WK        = -0.0105,  # -0.0015/day centre of its 30% CrI (-0.006 .. +0.003 /day),
                                 #   snapshot of 2026-11-27, data to 2026-11-24, re-read 12-15
    EPIF_SD_WK       = 0.090,    # trimmed from the 0.100/wk its 90% CrI implies, but trimmed
                                 #   LESS again (0.085 -> 0.090) for the extra staleness
    FLAT_SD_WK       = 0.040,
    GROWTH_SE_INFLATE= 1.30,     # inflation of the BMA's own posterior sd
    CALIB_GROWTH_SHIFT_WK = 0.0, # section 2: the case calibration slopes straddle zero
                                 #   (pooled +0.0040/wk, post-block -0.0143/wk)

    # ---- named one-sided effects (section 4.1) -----------------------------------
    #  The pair tilts UP this round, where last round it tilted down.
    P_CONTROL        = 0.40, CONTROL_EFFECT_WK    = -0.015,
    P_RESURGENCE     = 0.55, RESURGENCE_EFFECT_WK = +0.015,
    PHARMA_GROWTH_EFFECT_WK = 0.0,   # assessed and set to zero (section 4.6)

    # ---- level (section 4.2) -----------------------------------------------------
    W_LEVEL_BMA = 0.35, W_LEVEL_7D = 0.40, W_LEVEL_14D = 0.25,
    LEVEL_LOG_SD = 0.060,        # the three estimators now span only 1.3%, but the Ituri
                                 #   access cut-off makes the observed level a noisier read
                                 #   of the underlying one, so the standing 0.060 is kept

    # ---- path dynamics (section 4.3) ---------------------------------------------
    GROWTH_RW_SD_DAY  = 0.0075,
    P_REGIME_STEP     = 0.33, REGIME_STEP_SD_WK = 0.085,   # 0.075 -> 0.085: WHO states it
                                 #   expects "a surge in these areas that had previously come
                                 #   under control" (2026-12-08), a genuine step risk
    SHARED_DAY_LOG_SD = 0.055,
    ASCERT_DRIFT_MEAN_DAY = 0.0, ASCERT_DRIFT_SD_DAY = 0.0028,

    # ---- death:case ratio, mean-reverting (section 4.4) --------------------------
    RHO_BAR_W_REALISED4 = 0.45,  # realised death:case over the last four anchor-aligned weeks
    RHO_BAR_W_MIX       = 0.40,  # province-mix-implied ratio (ECDC province tables + the
                                 #   in-repo INSP laboratory line for the anchor week)
    RHO_BAR_W_EWMA      = 0.15,  # 13-week EWMA of the weekly ratios, 6-week half-life
    RHO_BAR_HALFLIFE_WK = 6.0,
    RHO_BAR_SD          = 0.055, # computed 0.0449 = sqrt(estimator spread^2 + implied weekly
                                 #   dispersion^2); widened to 0.055 because the deaths 90%
                                 #   coverage over all scored rounds is 0.881, below nominal
    RHO_PHI_LO = 0.30, RHO_PHI_HI = 1.50,
    # a POSITIVE mean drift on the ratio, derived (not typed) from the one-week province-mix
    # shift.  Damping cut 0.40 -> 0.30: the raw shift is nearly twice last round's (+2.05%/wk
    # against +1.11%/wk) and part of it is Ituri's case-finding being cut off rather than a
    # true epidemiological mix shift.
    RHO_DRIFT_FROM_MIX = True, RHO_DRIFT_MIX_DAMPING = 0.30,
    RHO_DRIFT_MEAN_WK = 0.0, RHO_DRIFT_SD_WK = 0.022,

    # ---- reporting-layer events (section 4.5) ------------------------------------
    P_DISRUPT = 0.62,            # raised 0.57 -> 0.62.  Seven Ituri health zones cut off from
                                 #   supplies and outside help for about two weeks with the
                                 #   laboratory receiving no samples, safe burials stopped and
                                 #   >1 000 contacts lost (WHO, 2026-12-08); 18 health
                                 #   facilities closed in the Nizi area with ~80% of the local
                                 #   population displaced; only 23 of Ituri's 36 health zones
                                 #   reported to surveillance on 2026-12-12; Haut-Uele's
                                 #   point-of-entry completeness 29.4% with no alert raised and
                                 #   3 of 13 laboratories covered; Tshopo 46 samples over
                                 #   7-11 Dec for ONE valid result and no complete burial on
                                 #   11 or 12 Dec; Bas-Uele 36 samples stuck in transit;
                                 #   South Kivu absent from the alert table on 8 and 9 Dec
    DISRUPT_LOSS_MEAN = 0.055, DISRUPT_LOSS_SD = 0.030,
    DISRUPT_LOSS_CAP = 0.18,
    P_DISRUPT_PERSIST = 0.55,
    DISRUPT_CATCHUP = 0.45,
    CATCHUP_WEIGHTS = (0.45, 0.35, 0.20),
    P_BACKLOG = 0.22, BACKLOG_MEAN = 0.10, BACKLOG_SD = 0.05,
    # END-OF-YEAR notification gap, new this round and specific to this window: 25 December
    # falls inside +2 (2026-12-21..12-27) and 1 January inside +3 (2026-12-28..2027-01-03).
    # DRC public holidays, with INSP already recording unpaid September/October bonuses and
    # "general demotivation" among response staff.  No in-repo precedent exists (the series
    # starts in May 2026), so the effect is kept small and is reported as judged, not measured.
    P_HOLIDAY = 0.30, HOLIDAY_LOSS_MEAN = 0.030, HOLIDAY_LOSS_SD = 0.020,
    HOLIDAY_WINDOWS = (1, 2), HOLIDAY_CATCHUP = 0.60,   # 0.17 -> 0.22: the blockage is
                                 #   reported as having lasted "two weeks", i.e. plausibly
                                 #   ending inside the window, and Tshopo's 45 unanalysed
                                 #   samples and Bas-Uele's 36 in transit are a literal queue
    # retrospective MORTALITY reconciliation step (deaths only).  Raised 0.07 -> 0.09 on a new,
    # dated and specific in-repo statement: INSP reports among the highlights of 10, 11 and
    # 12 December 2026 that "the harmonisation and the reconciliation of the data between the
    # team of the data-management pillar and the provinces of Ituri and Tshopo is under way"
    # and that a harmonisation meeting with the stakeholders will be held for validation, while
    # 493 deaths remain unattributed to any health zone in Ituri on all three days - so the
    # series published for those two provinces may still be revised.  ECDC restates on
    # 2026-12-10 that DRC case and death data are "under continuous review and harmonisation".
    # The precedent is the 2026-10-29 Ituri block (3 436 -> 3 750) and the 2026-07-22 national
    # reconciliation (+369 cases / +236 deaths) that is in the series itself.
    P_HARMON_STEP = 0.09, HARMON_SIZE = 220.0, HARMON_LOG_SD = 0.35,

    # ---- turning-point bands (section 5.2) ---------------------------------------
    BAND_A = 0.105, BAND_B = 0.022,     # b_k = max(BAND_A + BAND_B*k, 0.90*U)
    THETA_A = 0.115, THETA_B = 0.027,   # theta_k = max(THETA_A + THETA_B*k, 0.90*U)
    U_FLOOR_FRAC = 0.90,
)

# ---- sensitivity variants (one judgment call at a time) -------------------------------
VARIANTS = {
    "BMA_ONLY":        dict(W_BMA=1.0, W_EPIFORECASTS=0.0, W_FLAT=0.0),
    "NO_EPIF":         dict(W_BMA=0.80, W_EPIFORECASTS=0.0, W_FLAT=0.20),
    "EPIF_PREV_WT":    dict(W_BMA=0.70, W_EPIFORECASTS=0.15, W_FLAT=0.15),
    "CALIB_POSTBLOCK_C": dict(CALIB_GROWTH_SHIFT_WK=-0.01432),
    "CALIB_ALLROUNDS_C": dict(CALIB_GROWTH_SHIFT_WK=+0.00403),
    "LEVEL_ALL_7D":    dict(W_LEVEL_BMA=0.0, W_LEVEL_7D=1.0, W_LEVEL_14D=0.0),
    "LEVEL_ALL_BMA":   dict(W_LEVEL_BMA=1.0, W_LEVEL_7D=0.0, W_LEVEL_14D=0.0),
    "LEVEL_ALL_14D":   dict(W_LEVEL_BMA=0.0, W_LEVEL_7D=0.0, W_LEVEL_14D=1.0),
    "SE_INFLATE_1":    dict(GROWTH_SE_INFLATE=1.00),
    "SE_INFLATE_16":   dict(GROWTH_SE_INFLATE=1.60),
    "NO_CONTROL":      dict(P_CONTROL=0.0),
    "CONTROL_CERTAIN": dict(P_CONTROL=1.0, CONTROL_EFFECT_WK=-0.030),
    "EFFECTS_PREV":    dict(P_CONTROL=0.50, P_RESURGENCE=0.44),
    "NO_RESURGENCE":   dict(P_RESURGENCE=0.0),
    "RESURGE_CERTAIN": dict(P_RESURGENCE=1.0, RESURGENCE_EFFECT_WK=+0.030),
    "NO_DISRUPT":      dict(P_DISRUPT=0.0),
    "DISRUPT_DEEP":    dict(P_DISRUPT=1.0, DISRUPT_LOSS_MEAN=0.140),
    "NO_HOLIDAY":      dict(P_HOLIDAY=0.0),
    "HOLIDAY_CERTAIN": dict(P_HOLIDAY=1.0, HOLIDAY_LOSS_MEAN=0.060),
    "NO_BACKLOG":      dict(P_BACKLOG=0.0),
    "BACKLOG_2X":      dict(P_BACKLOG=0.44),
    "BACKLOG_PREV":    dict(P_BACKLOG=0.17),
    "NO_HARMON":       dict(P_HARMON_STEP=0.0),
    "HARMON_PREV":     dict(P_HARMON_STEP=0.07, HARMON_SIZE=220.0, HARMON_LOG_SD=0.35),
    "HARMON_CERTAIN":  dict(P_HARMON_STEP=1.0),
    "RHO_BAR_EWMA_ONLY": dict(RHO_BAR_W_REALISED4=0.0, RHO_BAR_W_MIX=0.0, RHO_BAR_W_EWMA=1.0),
    "RHO_BAR_MIX_ONLY":  dict(RHO_BAR_W_REALISED4=0.0, RHO_BAR_W_MIX=1.0, RHO_BAR_W_EWMA=0.0),
    "RHO_BAR_REAL_ONLY": dict(RHO_BAR_W_REALISED4=1.0, RHO_BAR_W_MIX=0.0, RHO_BAR_W_EWMA=0.0),
    "RHO_SD_PREV":     dict(RHO_BAR_SD=0.065),
    "RHO_SD_COMPUTED": dict(RHO_BAR_SD=0.0449),
    "RHO_NO_MIX_DRIFT":dict(RHO_DRIFT_FROM_MIX=False),
    "RHO_FULL_MIX_DRIFT": dict(RHO_DRIFT_MIX_DAMPING=1.00),
    "RHO_DRIFT_UP":    dict(RHO_DRIFT_FROM_MIX=False, RHO_DRIFT_MEAN_WK=+0.020),
    "RHO_DRIFT_DOWN":  dict(RHO_DRIFT_FROM_MIX=False, RHO_DRIFT_MEAN_WK=-0.020),
    "RHO_FAST_REVERT": dict(RHO_PHI_LO=0.35, RHO_PHI_HI=1.60),
    "RHO_DAMP_PREV":   dict(RHO_DRIFT_MIX_DAMPING=0.40),
    "NO_RHO_REVERSION":dict(RHO_PHI_LO=0.02, RHO_PHI_HI=0.10),
    "NO_REGIME_STEP":  dict(P_REGIME_STEP=0.0),
    "ASCERT_SD_2X":    dict(ASCERT_DRIFT_SD_DAY=0.0048),
    "PHARMA_M2":       dict(PHARMA_GROWTH_EFFECT_WK=-0.020),
    "LEVEL_SD_PREV":   dict(LEVEL_LOG_SD=0.065),
    "STEP_SD_PREV":    dict(REGIME_STEP_SD_WK=0.075),
    "BASE2":           dict(),
}
if SENS != "BASE":
    P.update(VARIANTS[SENS])

# =====================================================================================
#  Derived inputs from the frame
# =====================================================================================
b_bma      = FRAME["bma_cases"]["b"]
sd_bma     = FRAME["bma_cases"]["sd"] * P["GROWTH_SE_INFLATE"]
icpt_bma   = FRAME["bma_cases"]["intercept_per_day"]
r7         = FRAME["rates_cases"]["7"]
r14        = FRAME["rates_cases"]["14"]
L0 = P["W_LEVEL_BMA"] * icpt_bma + P["W_LEVEL_7D"] * r7 + P["W_LEVEL_14D"] * r14

d_icpt = FRAME["bma_deaths"]["intercept_per_day"]
d_r7   = FRAME["rates_deaths"]["7"]
d_r14  = FRAME["rates_deaths"]["14"]
rho0 = math.exp(P["W_LEVEL_BMA"] * math.log(d_icpt / icpt_bma)
                + P["W_LEVEL_7D"] * math.log(d_r7 / r7)
                + P["W_LEVEL_14D"] * math.log(d_r14 / r14))

# ---- OU target rho_bar: a geometric blend of THREE estimators (section 4.4) ----------
#   (a) the realised death:case ratio of the last four anchor-aligned weeks,
#   (b) the province-mix-implied ratio built in _externals.py from the ECDC province
#       tables (province-specific ratios pooled over two weeks x the latest week's case mix),
#   (c) the 13-week EWMA of the weekly ratios at a 6-week half-life (the previous rounds'
#       sole estimator).
# The blend replaces (c) alone because the backward-looking EWMA dragged the deaths forecast
# down through four consecutive rounds while the national ratio drifted up with North Kivu's
# rising share of incidence (section 2).
ratios = FRAME["ratios"]
hl = P["RHO_BAR_HALFLIFE_WK"]
wts = [0.5 ** ((len(ratios) - 1 - i) / hl) for i in range(len(ratios))]
rho_ewma = math.exp(sum(w * math.log(r) for w, r in zip(wts, ratios)) / sum(wts))

weeks4 = FRAME["weeks"][-4:]
rho_real4 = sum(w["deaths"] for w in weeks4) / sum(w["cases"] for w in weeks4)

EXT = json.load(open(os.path.join(CODE, TAG + "_externals.json")))
rho_mix = EXT["mix_implied_death_case_ratio"]

_wsum = P["RHO_BAR_W_REALISED4"] + P["RHO_BAR_W_MIX"] + P["RHO_BAR_W_EWMA"]
rho_bar = math.exp((P["RHO_BAR_W_REALISED4"] * math.log(rho_real4)
                    + P["RHO_BAR_W_MIX"] * math.log(rho_mix)
                    + P["RHO_BAR_W_EWMA"] * math.log(rho_ewma)) / _wsum)

# derived positive drift on log rho, from the one-week province-mix shift (section 4.4)
# --- the derivation behind RHO_BAR_SD, computed here rather than typed (section 4.4) ---
_wsp = [P["RHO_BAR_W_REALISED4"], P["RHO_BAR_W_MIX"], P["RHO_BAR_W_EWMA"]]
_est = [math.log(rho_real4), math.log(rho_mix), math.log(rho_ewma)]
_m = sum(w * x for w, x in zip(_wsp, _est)) / _wsum
RHO_ESTIMATOR_SPREAD_SD = math.sqrt(sum(w * (x - _m) ** 2 for w, x in zip(_wsp, _est)) / _wsum)
RHO_IMPLIED_WEEKLY_SD = math.sqrt(max(U_D_ := (FRAME["U_deaths"] ** 2 - FRAME["U_cases"] ** 2), 0.0))
RHO_BAR_SD_COMPUTED = math.sqrt(RHO_ESTIMATOR_SPREAD_SD ** 2 + RHO_IMPLIED_WEEKLY_SD ** 2)

rho_drift_mix = EXT["mix_shift_log_per_week"] * P["RHO_DRIFT_MIX_DAMPING"]
if P["RHO_DRIFT_FROM_MIX"]:
    P["RHO_DRIFT_MEAN_WK"] = P["RHO_DRIFT_MEAN_WK"] + rho_drift_mix

K_C, K_D = FRAME["k_cases"], FRAME["k_deaths"]
U_C, U_D = FRAME["U_cases"], FRAME["U_deaths"]

NDAYS = DFA[-1]                                   # 29 this round
day_dates = [dt.date.fromisoformat(ANCHOR_DATE) + dt.timedelta(days=i + 1) for i in range(NDAYS)]
dowc = np.array([DOW_C[d.weekday()] for d in day_dates])
dowd = np.array([DOW_D[d.weekday()] for d in day_dates])
bounds = np.cumsum([0] + WIN_DAYS)                # [0, 8, 15, 22, 29] this round

# central growth actually used (for the regime extrapolation in §5)
g_mix = (P["W_BMA"] * b_bma + P["W_EPIFORECASTS"] * P["EPIF_B_WK"] + P["W_FLAT"] * 0.0)
g_central = (g_mix + P["CALIB_GROWTH_SHIFT_WK"]
             + P["P_CONTROL"] * P["CONTROL_EFFECT_WK"]
             + P["P_RESURGENCE"] * P["RESURGENCE_EFFECT_WK"]
             + P["PHARMA_GROWTH_EFFECT_WK"])

# =====================================================================================
#  Simulation
# =====================================================================================
rng = np.random.default_rng(SEED)
N = N_PATHS

# --- trend: draw a source per path, then that source's growth
u = rng.random(N)
b = np.empty(N)
src = np.zeros(N, dtype=np.int8)
cut1, cut2 = P["W_BMA"], P["W_BMA"] + P["W_EPIFORECASTS"]
m1 = u < cut1
m2 = (u >= cut1) & (u < cut2)
m3 = u >= cut2
b[m1] = rng.normal(b_bma, sd_bma, m1.sum())
b[m2] = rng.normal(P["EPIF_B_WK"], P["EPIF_SD_WK"], m2.sum())
b[m3] = rng.normal(0.0, P["FLAT_SD_WK"], m3.sum())
src[m2] = 1; src[m3] = 2
b += P["CALIB_GROWTH_SHIFT_WK"] + P["PHARMA_GROWTH_EFFECT_WK"]
b += np.where(rng.random(N) < P["P_CONTROL"], P["CONTROL_EFFECT_WK"], 0.0)
b += np.where(rng.random(N) < P["P_RESURGENCE"], P["RESURGENCE_EFFECT_WK"], 0.0)

# --- level
L = L0 * np.exp(rng.normal(0.0, P["LEVEL_LOG_SD"], N))

# --- daily log-growth path: trend + random walk + one-off regime step + ascertainment drift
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

# --- death:case ratio, OU toward rho_bar
rb  = rho_bar * np.exp(rng.normal(0.0, P["RHO_BAR_SD"], N))
phi = rng.uniform(P["RHO_PHI_LO"], P["RHO_PHI_HI"], N)
dlt = rng.normal(P["RHO_DRIFT_MEAN_WK"], P["RHO_DRIFT_SD_WK"], N)
wk  = t / 7.0
log_rho = (np.log(rb)[:, None]
           + (np.log(rho0) - np.log(rb))[:, None] * np.exp(-phi[:, None] * wk)
           + dlt[:, None] * wk)
lam_d = lam_c / dowc[None, :] * np.exp(log_rho) * dowd[None, :]

# --- shared daily reporting-activity multiplier (same on both metrics)
shared = np.exp(rng.normal(-0.5 * P["SHARED_DAY_LOG_SD"] ** 2, P["SHARED_DAY_LOG_SD"], (N, NDAYS)))
lam_c *= shared
lam_d *= shared

# --- negative-binomial observation noise
def nb(lam, k):
    g = rng.gamma(k, 1.0 / k, lam.shape)
    return rng.poisson(lam * g)

yc = nb(lam_c, K_C).astype(np.float64)
yd = nb(lam_d, K_D).astype(np.float64)

# --- window sums
def wsum(y):
    return np.stack([y[:, bounds[i]:bounds[i + 1]].sum(axis=1) for i in range(4)], axis=1)

wc = wsum(yc)
wd = wsum(yd)

# =====================================================================================
#  Reporting-layer events, applied on the window sums
# =====================================================================================
def disruption(n):
    """Returns a (n,4) multiplier: a loss in +1, possibly persisting into +2, with catch-up."""
    mult = np.ones((n, 4))
    on = rng.random(n) < P["P_DISRUPT"]
    loss = np.clip(rng.normal(P["DISRUPT_LOSS_MEAN"], P["DISRUPT_LOSS_SD"], n),
                   0.0, P["DISRUPT_LOSS_CAP"]) * on
    persist = (rng.random(n) < P["P_DISRUPT_PERSIST"]) & on
    mult[:, 0] -= loss
    mult[:, 1] -= loss * persist
    lost_total = loss + loss * persist            # in units of one window's notifications
    back = lost_total * P["DISRUPT_CATCHUP"]
    # Catch-up decays over the windows that follow the end of the disruption, with weights
    # (0.45, 0.35, 0.20).  Weight that would fall past +4 is NOT renormalised: that part of
    # the recovery simply arrives after 2026-12-20 and is outside the forecast window.
    cw = P["CATCHUP_WEIGHTS"]
    end1 = (~persist) & on                        # ends after +1 -> catch-up in +2, +3, +4
    end2 = persist                                # ends after +2 -> catch-up in +3, +4
    for j, wgt in enumerate(cw):
        if 1 + j <= 3:
            mult[:, 1 + j] += np.where(end1, back * wgt, 0.0)
        if 2 + j <= 3:
            mult[:, 2 + j] += np.where(end2, back * wgt, 0.0)
    return mult, on, loss

dis_mult, dis_on, dis_loss = disruption(N)

# end-of-year notification gap in the windows that contain 25 Dec and 1 Jan, with catch-up
hol_mult = np.ones((N, 4))
hol_on = rng.random(N) < P["P_HOLIDAY"]
hol_loss = np.clip(rng.normal(P["HOLIDAY_LOSS_MEAN"], P["HOLIDAY_LOSS_SD"], N), 0.0, 0.12) * hol_on
for wj in P["HOLIDAY_WINDOWS"]:
    hol_mult[:, wj] -= hol_loss
    if wj + 1 <= 3:
        hol_mult[:, wj + 1] += hol_loss * P["HOLIDAY_CATCHUP"]

bk_on  = rng.random(N) < P["P_BACKLOG"]
bk_sz  = np.clip(rng.normal(P["BACKLOG_MEAN"], P["BACKLOG_SD"], N), 0.0, None) * bk_on
bk_wk  = rng.integers(0, 4, N)
bk_mult = np.ones((N, 4))
bk_mult[np.arange(N), bk_wk] += bk_sz

rep_mult = dis_mult * hol_mult * bk_mult
wc_adj = wc * rep_mult
wd_adj = wd * rep_mult

# --- Ituri mortality harmonisation step (deaths only), one week, arrival weights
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

# enforce the structural guarantees on the written grid
for metric in ("cases", "deaths"):
    a = ANCHOR[metric]
    # +1 cumulative == anchor + +1 new at every level (true path-wise; made exact after rounding)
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

# window centres in weeks from the centre of the anchor week (the 7 days ending at the
# anchor, whose centre is 3 days before the anchor).  Exact in days, because the +1 window
# is 8 days this round (the anchor 2026-12-05 is a Saturday and the horizons are Sundays).
ANCHOR_WEEK_CENTRE_OFFSET_DAYS = -3.0
win_centres = []
for i in range(4):
    s_off = int(bounds[i]) + 1
    e_off = int(bounds[i + 1])
    c_off = 0.5 * (s_off + e_off)
    win_centres.append((c_off - ANCHOR_WEEK_CENTRE_OFFSET_DAYS) / 7.0)

phi_bar = 0.5 * (P["RHO_PHI_LO"] + P["RHO_PHI_HI"])
mu_c, mu_d = [], []
for ck in win_centres:
    mu_c.append(g_central * ck)
    log_rho_k = (math.log(rho_bar) + (math.log(rho0) - math.log(rho_bar)) * math.exp(-phi_bar * ck)
                 + P["RHO_DRIFT_MEAN_WK"] * ck)
    mu_d.append(g_central * ck + (log_rho_k - math.log(rho0)))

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
    """2-dp rounding repaired on the largest change bin so the identities hold exactly."""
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

# counterfactual: the deaths regimes on paths with no harmonisation step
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
    variant=SENS,
    seed=SEED, n_paths=N, params={k: v for k, v in P.items()},
    frame=dict(anchor_date=ANCHOR_DATE, anchor=ANCHOR, horizons=HZ, days_from_anchor=DFA,
               window_days=WIN_DAYS, exposure_cases=EXP_C, exposure_deaths=EXP_D),
    level=dict(L0_per_day=L0, W_now_cases=W_now_c, W_now_deaths=W_now_d,
               bma_intercept=icpt_bma, rate7=r7, rate14=r14),
    growth=dict(b_bma_log_wk=b_bma, bma_pct_wk=100 * math.expm1(b_bma), sd_bma=sd_bma,
                g_mixture_log_wk=g_mix, g_central_log_wk=g_central,
                g_central_pct_wk=100 * math.expm1(g_central),
                Rt_proxy_Tg15_3=math.exp(g_central / 7.0 * 15.3)),
    ratio=dict(rho0=rho0, rho_bar=rho_bar, ewma_halflife_wk=P["RHO_BAR_HALFLIFE_WK"],
               rho_ewma=rho_ewma, rho_realised_4wk=rho_real4, rho_mix_implied=rho_mix,
               implied_weekly_rho_log_sd=RHO_IMPLIED_WEEKLY_SD,
               rho_estimator_spread_sd=RHO_ESTIMATOR_SPREAD_SD,
               rho_bar_sd_computed=RHO_BAR_SD_COMPUTED, rho_bar_sd_used=P["RHO_BAR_SD"],
               rho_drift_from_mix_log_per_wk=rho_drift_mix,
               rho_drift_mean_used_log_per_wk=P["RHO_DRIFT_MEAN_WK"],
               weekly_ratios=ratios),
    dispersion=dict(k_cases=K_C, k_deaths=K_D), realised_log_sd=dict(U_cases=U_C, U_deaths=U_D),
    reporting_multiplier_mean=[float(rep_mult[:, k].mean()) for k in range(4)],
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
    print("\nregimes cases :", [{k: v for k, v in r.items()} for r in rc])
    print("regimes deaths:", [{k: v for k, v in r.items()} for r in rdd])
    print("median rate/W_now cases", [round(r["median_ratio"], 3) for r in reg_c],
          " P(>now)", [round(r["p_above_now"], 2) for r in reg_c])
    print("median rate/W_now deaths", [round(r["median_ratio"], 3) for r in reg_d],
          " P(>now)", [round(r["p_above_now"], 2) for r in reg_d])
    print("deaths regimes w/o harmonisation:",
          [(round(r["continued_trend"],3), round(r["reacceleration"],3)) for r in reg_d_nohar])
