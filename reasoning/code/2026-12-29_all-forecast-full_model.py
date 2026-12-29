"""Deliverables 3.1 (Numbers) and 3.2 (Turning points) for the 2026-12-29 combined forecast.

ONE simulation of daily reported confirmed cases and deaths over 2026-12-26 .. 2027-01-24.
Cumulative = anchor + cumulative sum of the window increments ON EVERY PATH, so the joint
distribution is one object and both CSVs are read off it.  Turning-point probabilities are
path weights in regime bins, never a classification of the median.

Every judgment call is a named constant below with its warrant in the comment.

Run with /usr/local/bin/python3.13   (numpy 2.5.3; scipy is not installed and is not used)
"""
import csv, json, math, datetime as dt
import numpy as np
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
F = json.load(open(ROOT / "reasoning/code/2026-12-29_all-forecast-full_frame.json"))
OUT_NUM = ROOT / "forecasts/all/numbers/2026-12-29_full.csv"
OUT_TP = ROOT / "forecasts/all/turning_points/2026-12-29_full.csv"
OUT_JSON = ROOT / "reasoning/code/2026-12-29_all-forecast-full_sim.json"

SEED = 20261229
N_PATHS = int(__import__("os").environ.get("N_PATHS", 400_000))
VARIANT = __import__("os").environ.get("VARIANT", "")        # used by _sensitivity.py
WRITE = __import__("os").environ.get("WRITE", "1") == "1"

ANCHOR = dt.date.fromisoformat(F["anchor_date"])
A_C, A_D = F["anchor_cases"], F["anchor_deaths"]
HZ = [dt.date.fromisoformat(d) for d in F["horizon_dates"]]
DFA = F["days_from_anchor"]
EXP_C = F["exposure_windows_cases"]            # day-of-week exposure of each window
EXP_D = F["exposure_windows_deaths"]
OBS = F["post_anchor_obs"]                     # 2026-12-26 and 2026-12-27, observed daily
N_OBS = len(OBS)
OBS_C = [p["new_cases"] for p in OBS]
OBS_D = [p["new_deaths"] for p in OBS]
EXP_OBS_C, EXP_OBS_D = F["exposure_obs_cases"], F["exposure_obs_deaths"]

# =====================================================================================
# 1. TREND
# =====================================================================================
# Weight on the BMA/level estimators computed WITH the two post-anchor observed days.
# Level: the days are real reported counts, so they are nearly fully used.
W_POST_LEVEL = 0.80
# Slope: the same two days sit inside a measured reporting-degradation episode (national
# contact follow-up 80.0% -> 71.2%; Ituri's Bunia, Mandima, Mambasa and Nia-Nia transmitted
# no follow-up data on 27 Dec; Ituri point-of-entry completeness 100% -> 75.8%), so their
# contribution to a TREND estimate is contaminated and is down-weighted.
W_POST_SLOPE = 0.45

b_bma_c = (1 - W_POST_SLOPE) * F["bma_cases"]["b"] + W_POST_SLOPE * F["bma_cases_plus"]["b"]
b_bma_d = (1 - W_POST_SLOPE) * F["bma_deaths"]["b"] + W_POST_SLOPE * F["bma_deaths_plus"]["b"]
sd_bma_c = (1 - W_POST_SLOPE) * F["bma_cases"]["sd"] + W_POST_SLOPE * F["bma_cases_plus"]["sd"]

# Mixture of three growth sources (log change per week)
W_BMA, W_EPI, W_FLAT = 0.68, 0.12, 0.20
# epiforecasts BVDOutbreakSize development build, page last updated 2026-12-22, data as of
# 2026-12-18 (7 days before the anchor - the freshest this external anchor has been for six
# rounds; the stable build is still frozen at 2026-11-24 and is not used).  Latest growth
# rate -0.011 .. +0.001 per day (30% CrI), -0.031 .. +0.022 (90%).
EPI_CENTRE_WK = -0.005 * 7                      # 30% CrI centre, per week
EPI_SD_WK = (0.006 / 0.3853) * 7                # 30% CrI half-width -> sd, per week
FLAT_SD_WK = 0.040
# Calibration response (_score_prior.py): post-block regression of log(obs/median) on weeks
# gives cases -0.0261/wk over 30 windows (pooled -0.0099) and deaths +0.0082/wk (pooled
# +0.0212).  A partial shift is applied to cases only, shrunk to about a quarter of the
# post-block slope because the pooled slope is four times smaller and the pre-block rounds
# had the opposite sign.  Deaths are held at zero and the offset below keeps them there.
CALIB_GROWTH_SHIFT_CASES_WK = -0.006
RHO_CALIB_OFFSET_WK = +0.006                    # cancels the case shift on the death path
# Growth-uncertainty scaling.  Cases 90% coverage over all 46 scored windows is 1.000
# (bands too wide), deaths 0.891 (slightly narrow), so the two scales now differ.
SD_SCALE_CASES, SD_SCALE_DEATHS = 1.20, 1.30

# One-sided named effects, each a probability x a size in log/week
P_CONTROL, CONTROL_EFFECT = 0.38, -0.015
P_RESURGENCE, RESURGE_EFFECT = 0.62, +0.015
PHARMA_GROWTH_EFFECT_WK = 0.0                   # assessed, not assumed - see the reasoning file

# =====================================================================================
# 2. LEVEL
# =====================================================================================
LEVEL_W_BMA, LEVEL_W_7D, LEVEL_W_14D = 0.35, 0.35, 0.30
def blend_level(a, b):                          # anchor-only, with-post
    return (1 - W_POST_LEVEL) * a + W_POST_LEVEL * b

lev_bma_c = blend_level(F["bma_cases"]["intercept_per_day"], F["bma_cases_plus"]["intercept_per_day"])
lev_7_c = blend_level(F["rates_cases"]["7"], F["rates_cases_plus"]["7"])
lev_14_c = blend_level(F["rates_cases"]["14"], F["rates_cases_plus"]["14"])
L0_C = LEVEL_W_BMA * lev_bma_c + LEVEL_W_7D * lev_7_c + LEVEL_W_14D * lev_14_c

lev_bma_d = blend_level(F["bma_deaths"]["intercept_per_day"], F["bma_deaths_plus"]["intercept_per_day"])
lev_7_d = blend_level(F["rates_deaths"]["7"], F["rates_deaths_plus"]["7"])
lev_14_d = blend_level(F["rates_deaths"]["14"], F["rates_deaths_plus"]["14"])
L0_D = LEVEL_W_BMA * lev_bma_d + LEVEL_W_7D * lev_7_d + LEVEL_W_14D * lev_14_d
RHO0 = L0_D / L0_C

# LEVEL_LOG_SD is derived, not typed: a base plus the spread of the six level estimators
# (three anchor-only, three with the post-anchor days) in quadrature.
LEVEL_BASE_SD = 0.055
_ests = [F["bma_cases"]["intercept_per_day"], F["rates_cases"]["7"], F["rates_cases"]["14"],
         F["bma_cases_plus"]["intercept_per_day"], F["rates_cases_plus"]["7"],
         F["rates_cases_plus"]["14"]]
_lg = np.log(np.array(_ests))
LEVEL_SPREAD_SD = float(_lg.std(ddof=1))
LEVEL_LOG_SD = math.sqrt(LEVEL_BASE_SD ** 2 + LEVEL_SPREAD_SD ** 2)

# =====================================================================================
# 3. DEATH:CASE RATIO (OU target)
# =====================================================================================
# Province split of the anchor week's confirmed cases, from the in-repo INSP daily province
# counts quoted in data/context-summaries and data/spread-summaries for 21-27 December:
#   North Kivu 35+47+28+50+35+37+46 = 278, Tshopo 3+1 = 4, Haut-Uele 3+1 = 4,
#   Ituri = 398 - 278 - 4 - 4 = 112   (398 = the series' own 21-27 December increment)
PROV_CASES = {"Nord-Kivu": 278, "Ituri": 112, "Tshopo": 4, "Haut-Uele": 4}
_tot = sum(PROV_CASES.values())
PROV_SPLIT = {k: v / _tot for k, v in PROV_CASES.items()}
# Province death:case ratios: two-week pooled province increments from the ECDC event
# register (2026-12-02 -> 2026-12-15), the last published province decomposition.
PROV_RATIO = {"Ituri": 0.627, "Nord-Kivu": 0.6025, "Haut-Uele": 0.167, "Tshopo": 0.50}
RHO_MIX = sum(PROV_SPLIT[k] * PROV_RATIO[k] for k in PROV_SPLIT)
# the same calculation on the previous week's split (epiforecasts build, data to 2026-12-18:
# Ituri 122, Nord-Kivu 276, Haut-Uele 9, Nord-Ubangi 1 -> 408 confirmed in that week)
_prev = {"Nord-Kivu": 276, "Ituri": 122, "Haut-Uele": 9, "Tshopo": 1}
_pt = sum(_prev.values())
RHO_MIX_PREV = sum((_prev[k] / _pt) * PROV_RATIO[k] for k in _prev)
RHO_DRIFT_DAMP = 0.30
RHO_DRIFT_FROM_MIX = RHO_DRIFT_DAMP * math.log(RHO_MIX / RHO_MIX_PREV)

# The mix weight is raised (0.35 -> 0.40) and the backward-looking EWMA cut
# (0.20 -> 0.15) on the SSRN decomposition of 2026-12-23, which attributes the rise in
# the reported CFR to a compositional shift of cases towards the high-CFR North Kivu
# zones (Beni, Katwa, Butembo; their share of new cases 12% -> 33%) rather than to
# worsening within-area survival - and North Kivu's share has risen again this week.
RHO_W_REALISED, RHO_W_MIX, RHO_W_EWMA = 0.45, 0.40, 0.15
RHO_BAR = math.exp(RHO_W_REALISED * math.log(F["rho_last4wk"])
                   + RHO_W_MIX * math.log(RHO_MIX)
                   + RHO_W_EWMA * math.log(F["rho_bar_ewma"]))
_sp = np.array([math.log(F["rho_last4wk"]), math.log(RHO_MIX), math.log(F["rho_bar_ewma"])])
RHO_SPREAD_SD = float(_sp.std(ddof=1))
RHO_WEEKLY_DISP = F["rho_log_sd"] / math.sqrt(len(F["ratios"]))
RHO_BAR_SD_RAW = math.sqrt(RHO_SPREAD_SD ** 2 + RHO_WEEKLY_DISP ** 2)
# widened for the sub-nominal deaths 90% coverage (0.891 over 46 scored windows)
RHO_BAR_SD = max(0.055, RHO_BAR_SD_RAW * 1.05)
RHO_PHI_LO, RHO_PHI_HI = 0.30, 1.50

# =====================================================================================
# 4. PATH NOISE
# =====================================================================================
GROWTH_RW_SD_DAY = 0.0075
P_REGIME_STEP, REGIME_STEP_SD_DAY = 0.33, 0.085 / 7
ASCERT_DRIFT_MEAN_DAY = 0.0                     # stable ascertainment assumed in the mean
ASCERT_DRIFT_SD_DAY = 0.0028
REPORT_ACTIVITY_LOG_SD = 0.055                  # shared daily multiplier on both metrics
K_C, K_D = F["k_cases"], F["k_deaths"]

# Trust in the two post-anchor observed days.  Over 2026-12-20..12-25 the INSP sitrep
# "new of the day" cells reproduced the series increment exactly on 6 of 6 days for cases
# and 5 of 6 for deaths (24 Dec: series 47 against INSP 43), hence the lower death trust.
P_TRUST_POST_CASES, P_TRUST_POST_DEATHS = 0.95, 0.90

# =====================================================================================
# 5. REPORTING-LAYER EVENTS (window multipliers and additive blocks)
# =====================================================================================
# HOLIDAY: the +1 window contains 1 January and the New Year weekend; 4 January (Martyrs'
# Day) falls at the start of +2.  Measured, not judged: Flowminder puts 10.5% of affected-
# zone subscribers away daily from 23 December to 4 January against 9.4% ordinarily, and the
# in-repo INSP record already shows the notification machinery degrading over 26-27 December.
P_HOLIDAY = 0.55
HOLIDAY_LOSS_MEAN, HOLIDAY_LOSS_SD, HOLIDAY_CAP = 0.045, 0.028, 0.15
HOLIDAY_W2 = 0.40                               # share of the loss that also hits +2
HOLIDAY_CATCHUP = 0.60

# DISRUPT: response-capacity loss.  Dated and quantified this round: health checkpoints at
# the entry/exit of Beni and Oicha abandoned from about 25 December over unpaid bonuses
# (Radio Okapi 2026-12-28); Oicha surveillance pillar 72-hour strike ultimatum (26 Dec);
# Biena/Lubero agents decide to strike over eight months of arrears (27 Dec); Bas-Uele
# infection-prevention supervisors on strike; 'timid' strike of the Oicha decontamination
# team; Tshopo five months of PECH arrears and a community-engagement strike; CODECO attacks
# on Drodro 18 and 22 December suspending seven humanitarian organisations; burial-team
# attacks at Teturi (18 Dec) and Lwemba (25 Dec); arson at a Beni health centre (26 Dec).
P_DISRUPT = 0.60
DISRUPT_LOSS_MEAN, DISRUPT_LOSS_SD, DISRUPT_CAP = 0.050, 0.030, 0.18
DISRUPT_PERSIST = 0.60
DISRUPT_CATCHUP = 0.45
DISRUPT_CATCHUP_W = (0.45, 0.35, 0.20)

# BACKLOG: a one-window catch-up of the holiday/strike notification deficit.
P_BACKLOG = 0.32
BACKLOG_MEAN, BACKLOG_SD = 0.09, 0.05
BACKLOG_ARRIVAL = (0.45, 0.30, 0.15, 0.10)

# MOBILITY -> transmission: the Flowminder end-of-year surge (starts ~20 Dec, peaks 28 Dec,
# over in the first week of January) plus the measured relaxation of barrier measures in
# Bunia (Radio Okapi 2026-12-27: crowded markets, overloaded transport).  Carried forward by
# one mean generation (15.3 d) and a reporting delay, so it reaches CONFIRMED cases mainly
# in +3 and +4 and only partly in +2.
P_MOBILITY = 0.50
MOBILITY_MEAN, MOBILITY_SD, MOBILITY_CAP = 0.035, 0.025, 0.15
MOBILITY_W = (0.0, 0.5, 1.0, 1.0)               # per window, cases
MOBILITY_W_DEATHS = (0.0, 0.0, 0.5, 0.5)

# KISANGA: a dated, quantified pending block.  INSP's own 27 December report records the
# confirmation of Ebola on the island of Kisanga (Makiso-Kisangani, Tshopo) announced on
# 26 December after "more than 30 community deaths" since late November, "without the number
# of cases being communicated", and states the extent "is not reflected in the province's
# published figures".  Post-mortem sampling was widely refused, so only part of the cluster
# can ever become confirmed.
P_KISANGA = 0.55
KISANGA_CASES_MEAN, KISANGA_CASES_SD, KISANGA_CASES_CAP = 25.0, 12.0, 70.0
KISANGA_DRATIO_LO, KISANGA_DRATIO_HI = 0.50, 0.85
KISANGA_ARRIVAL = (0.40, 0.32, 0.18, 0.10)

# RECONCILE_NK: Reuters (2026-12-24) reports health authorities in rebel-held eastern DRC
# recording 44 cases and 24 deaths against 11 and 7 in the national figures for the same
# areas, documented in late November, still absent three weeks later; WHO says it is working
# with the government to reconcile.  The gap is 33 cases / 17 deaths.
P_RECONCILE_NK = 0.25
RECON_CASES_MEAN, RECON_CASES_SD = 33.0, 15.0
RECON_DEATHS_MEAN, RECON_DEATHS_SD = 17.0, 8.0
RECON_ARRIVAL = (0.25, 0.30, 0.25, 0.20)

# HARMON (deaths only): the standing Ituri/Tshopo "to be allocated" reconciliation, with the
# 2026-07-22 national reconciliation (+369 cases / +236 deaths in one day) as the precedent.
P_HARMON = 0.08
HARMON_SIZE, HARMON_LOGSD = 200.0, 0.35
HARMON_ARRIVAL = (0.30, 0.27, 0.23, 0.20)

# ---------------- sensitivity variants (one named judgment call at a time) -------------
V = VARIANT
if V == "NO_POST":       W_POST_SLOPE, W_POST_LEVEL = 0.0, 0.0
elif V == "FULL_POST":   W_POST_SLOPE, W_POST_LEVEL = 1.0, 1.0
elif V == "NO_CALIB":    CALIB_GROWTH_SHIFT_CASES_WK, RHO_CALIB_OFFSET_WK = 0.0, 0.0
elif V == "CALIB_FULL":  CALIB_GROWTH_SHIFT_CASES_WK, RHO_CALIB_OFFSET_WK = -0.0261, +0.0261
elif V == "CONTROL_CERTAIN":  P_CONTROL, P_RESURGENCE = 1.0, 0.0
elif V == "RESURGE_CERTAIN":  P_CONTROL, P_RESURGENCE = 0.0, 1.0
elif V == "NO_CONTROL":       P_CONTROL = 0.0
elif V == "NO_RESURGENCE":    P_RESURGENCE = 0.0
elif V == "PHARMA_M2":        PHARMA_GROWTH_EFFECT_WK = -0.02
elif V == "BMA_ONLY":         W_BMA, W_EPI, W_FLAT = 1.0, 0.0, 0.0
elif V == "NO_EPI":           W_BMA, W_EPI, W_FLAT = 0.78, 0.0, 0.22
elif V == "EPI_DOUBLE":       W_BMA, W_EPI, W_FLAT = 0.56, 0.24, 0.20
elif V == "FLAT_HEAVY":       W_BMA, W_EPI, W_FLAT = 0.50, 0.10, 0.40
elif V == "LEVEL_ALL_7D":     LEVEL_W_BMA, LEVEL_W_7D, LEVEL_W_14D = 0.0, 1.0, 0.0
elif V == "LEVEL_ALL_14D":    LEVEL_W_BMA, LEVEL_W_7D, LEVEL_W_14D = 0.0, 0.0, 1.0
elif V == "RHO_REALISED_ONLY": RHO_W_REALISED, RHO_W_MIX, RHO_W_EWMA = 1.0, 0.0, 0.0
elif V == "RHO_EWMA_ONLY":     RHO_W_REALISED, RHO_W_MIX, RHO_W_EWMA = 0.0, 0.0, 1.0
elif V == "RHO_MIX_ONLY":      RHO_W_REALISED, RHO_W_MIX, RHO_W_EWMA = 0.0, 1.0, 0.0
elif V == "RHO_DRIFT_UP":      RHO_DRIFT_FROM_MIX = +0.020
elif V == "RHO_DRIFT_DOWN":    RHO_DRIFT_FROM_MIX = -0.020
elif V == "NO_HOLIDAY":        P_HOLIDAY = 0.0
elif V == "HOLIDAY_CERTAIN":   P_HOLIDAY = 1.0
elif V == "NO_DISRUPT":        P_DISRUPT = 0.0
elif V == "DISRUPT_DEEP":      DISRUPT_LOSS_MEAN, DISRUPT_CAP = 0.095, 0.28
elif V == "NO_BACKLOG":        P_BACKLOG = 0.0
elif V == "BACKLOG_CERTAIN":   P_BACKLOG = 1.0
elif V == "NO_MOBILITY":       P_MOBILITY = 0.0
elif V == "MOBILITY_CERTAIN":  P_MOBILITY = 1.0
elif V == "NO_KISANGA":        P_KISANGA = 0.0
elif V == "KISANGA_CERTAIN":   P_KISANGA = 1.0
elif V == "KISANGA_BIG":       KISANGA_CASES_MEAN, KISANGA_CASES_CAP = 60.0, 160.0
elif V == "NO_RECONCILE":      P_RECONCILE_NK = 0.0
elif V == "HARMON_CERTAIN":    P_HARMON = 1.0
elif V == "NO_HARMON":         P_HARMON = 0.0
elif V == "NO_TRUST_POST":     P_TRUST_POST_CASES, P_TRUST_POST_DEATHS = 0.0, 0.0
elif V == "ASCERT_DRIFT_2X":   ASCERT_DRIFT_SD_DAY = 0.0056
elif V == "SD_SCALE_OLD":      SD_SCALE_CASES = 1.30
elif V == "WIDE_LEVEL":        LEVEL_LOG_SD = LEVEL_LOG_SD * 1.5
elif V == "NO_REGIME_STEP":    P_REGIME_STEP = 0.0

# recompute derived quantities after a variant may have changed their inputs
b_bma_c = (1 - W_POST_SLOPE) * F["bma_cases"]["b"] + W_POST_SLOPE * F["bma_cases_plus"]["b"]
b_bma_d = (1 - W_POST_SLOPE) * F["bma_deaths"]["b"] + W_POST_SLOPE * F["bma_deaths_plus"]["b"]
sd_bma_c = (1 - W_POST_SLOPE) * F["bma_cases"]["sd"] + W_POST_SLOPE * F["bma_cases_plus"]["sd"]
lev_bma_c = blend_level(F["bma_cases"]["intercept_per_day"], F["bma_cases_plus"]["intercept_per_day"])
lev_7_c = blend_level(F["rates_cases"]["7"], F["rates_cases_plus"]["7"])
lev_14_c = blend_level(F["rates_cases"]["14"], F["rates_cases_plus"]["14"])
L0_C = LEVEL_W_BMA * lev_bma_c + LEVEL_W_7D * lev_7_c + LEVEL_W_14D * lev_14_c
lev_bma_d = blend_level(F["bma_deaths"]["intercept_per_day"], F["bma_deaths_plus"]["intercept_per_day"])
lev_7_d = blend_level(F["rates_deaths"]["7"], F["rates_deaths_plus"]["7"])
lev_14_d = blend_level(F["rates_deaths"]["14"], F["rates_deaths_plus"]["14"])
L0_D = LEVEL_W_BMA * lev_bma_d + LEVEL_W_7D * lev_7_d + LEVEL_W_14D * lev_14_d
RHO0 = L0_D / L0_C
RHO_BAR = math.exp(RHO_W_REALISED * math.log(F["rho_last4wk"])
                   + RHO_W_MIX * math.log(RHO_MIX)
                   + RHO_W_EWMA * math.log(F["rho_bar_ewma"]))

G_MIX = W_BMA * b_bma_c + W_EPI * EPI_CENTRE_WK + W_FLAT * 0.0
G_CENTRAL = (G_MIX + P_CONTROL * CONTROL_EFFECT + P_RESURGENCE * RESURGE_EFFECT
             + PHARMA_GROWTH_EFFECT_WK + CALIB_GROWTH_SHIFT_CASES_WK)

# =====================================================================================
# 6. SIMULATION
# =====================================================================================
rng = np.random.default_rng(SEED)
N = N_PATHS
DAYS = DFA[-1]                                   # 30 days, 2026-12-26 .. 2027-01-24
dates = [ANCHOR + dt.timedelta(days=i + 1) for i in range(DAYS)]
dowc = np.array([F["dow_factors_cases"][d.weekday()] for d in dates])
dowd = np.array([F["dow_factors_deaths"][d.weekday()] for d in dates])

# -- growth draw per path (log change per week)
u = rng.random(N)
b = np.empty(N)
m1 = u < W_BMA
m2 = (u >= W_BMA) & (u < W_BMA + W_EPI)
m3 = u >= W_BMA + W_EPI
b[m1] = b_bma_c + rng.normal(0, sd_bma_c * SD_SCALE_CASES, m1.sum())
b[m2] = EPI_CENTRE_WK + rng.normal(0, EPI_SD_WK, m2.sum())
b[m3] = 0.0 + rng.normal(0, FLAT_SD_WK, m3.sum())
b += (rng.random(N) < P_CONTROL) * CONTROL_EFFECT
b += (rng.random(N) < P_RESURGENCE) * RESURGE_EFFECT
b += PHARMA_GROWTH_EFFECT_WK + CALIB_GROWTH_SHIFT_CASES_WK

# -- level draw per path
L0 = L0_C * np.exp(rng.normal(0, LEVEL_LOG_SD, N))

# -- daily log-growth path
drift = np.repeat((b / 7.0)[:, None], DAYS, axis=1)
rw = rng.normal(0, GROWTH_RW_SD_DAY, (N, DAYS))
step_on = rng.random(N) < P_REGIME_STEP
step_day = rng.integers(0, DAYS, N)
step_size = rng.normal(0, REGIME_STEP_SD_DAY, N) * step_on
step = (np.arange(DAYS)[None, :] >= step_day[:, None]) * step_size[:, None]
ascert = rng.normal(ASCERT_DRIFT_MEAN_DAY, ASCERT_DRIFT_SD_DAY, (N, DAYS))
log_rate = np.log(L0)[:, None] + np.cumsum(drift + rw + step + ascert, axis=1)

# -- shared daily reporting-activity multiplier
act = rng.normal(0, REPORT_ACTIVITY_LOG_SD, (N, DAYS))
mu_c = np.exp(log_rate + act) * dowc[None, :]

# -- death:case ratio, Ornstein-Uhlenbeck in log toward RHO_BAR
rho_bar_p = RHO_BAR * np.exp(rng.normal(0, RHO_BAR_SD, N))
phi = rng.uniform(RHO_PHI_LO, RHO_PHI_HI, N) / 7.0           # per day
lr = np.empty((N, DAYS))
cur = np.full(N, math.log(RHO0))
drift_rho = (RHO_DRIFT_FROM_MIX + RHO_CALIB_OFFSET_WK) / 7.0
rho_noise = rng.normal(0, 0.022 / math.sqrt(7), (N, DAYS))
lbar = np.log(rho_bar_p)
for t in range(DAYS):
    cur = cur + phi * (lbar - cur) + drift_rho + rho_noise[:, t]
    lr[:, t] = cur
mu_d = mu_c * np.exp(lr) * (dowd[None, :] / dowc[None, :])

# -- negative-binomial observation noise
def nb(mu, k):
    lam = rng.gamma(k, mu / k)
    return rng.poisson(lam)

y_c = nb(mu_c, K_C).astype(np.float64)
y_d = nb(mu_d, K_D).astype(np.float64)

# -- the two observed post-anchor days
trust_c = rng.random(N) < P_TRUST_POST_CASES
trust_d = rng.random(N) < P_TRUST_POST_DEATHS
for i in range(N_OBS):
    y_c[trust_c, i] = OBS_C[i]
    y_d[trust_d, i] = OBS_D[i]

# -- aggregate into the four windows; the +1 window's first N_OBS days are the observed part
edges = [0] + DFA
win_c = np.stack([y_c[:, edges[k]:edges[k + 1]].sum(axis=1) for k in range(4)], axis=1)
win_d = np.stack([y_d[:, edges[k]:edges[k + 1]].sum(axis=1) for k in range(4)], axis=1)
obs_part_c = y_c[:, :N_OBS].sum(axis=1)
obs_part_d = y_d[:, :N_OBS].sum(axis=1)
sim_c = win_c.copy(); sim_c[:, 0] -= obs_part_c       # the forecastable part of +1
sim_d = win_d.copy(); sim_d[:, 0] -= obs_part_d

# =====================================================================================
# 7. REPORTING-LAYER EVENTS applied to the forecastable part of each window
# =====================================================================================
mult = np.ones((N, 4))

# HOLIDAY
hol_on = rng.random(N) < P_HOLIDAY
hol_loss = np.clip(rng.normal(HOLIDAY_LOSS_MEAN, HOLIDAY_LOSS_SD, N), 0, HOLIDAY_CAP) * hol_on
mult[:, 0] *= (1 - hol_loss)
mult[:, 1] *= (1 - HOLIDAY_W2 * hol_loss)
recov = HOLIDAY_CATCHUP * (hol_loss + HOLIDAY_W2 * hol_loss)
mult[:, 2] *= (1 + 0.6 * recov)
mult[:, 3] *= (1 + 0.4 * recov)

# DISRUPT
dis_on = rng.random(N) < P_DISRUPT
dis_loss = np.clip(rng.normal(DISRUPT_LOSS_MEAN, DISRUPT_LOSS_SD, N), 0, DISRUPT_CAP) * dis_on
persist = (rng.random(N) < DISRUPT_PERSIST) * dis_loss
mult[:, 0] *= (1 - dis_loss)
mult[:, 1] *= (1 - persist)
back = DISRUPT_CATCHUP * (dis_loss + persist)              # catch-up starts at +3
mult[:, 2] *= (1 + DISRUPT_CATCHUP_W[0] * back)
mult[:, 3] *= (1 + DISRUPT_CATCHUP_W[1] * back)

# BACKLOG (one window, chosen by the arrival weights)
bk_on = rng.random(N) < P_BACKLOG
bk_size = np.clip(rng.normal(BACKLOG_MEAN, BACKLOG_SD, N), 0, None) * bk_on
bk_win = rng.choice(4, N, p=np.array(BACKLOG_ARRIVAL))
for k in range(4):
    mult[:, k] *= (1 + bk_size * (bk_win == k))

# MOBILITY -> transmission
mob_on = rng.random(N) < P_MOBILITY
mob = np.clip(rng.normal(MOBILITY_MEAN, MOBILITY_SD, N), 0, MOBILITY_CAP) * mob_on
mult_c = mult * (1 + mob[:, None] * np.array(MOBILITY_W)[None, :])
mult_d = mult * (1 + mob[:, None] * np.array(MOBILITY_W_DEATHS)[None, :])

sim_c = sim_c * mult_c
sim_d = sim_d * mult_d

# additive pending blocks
add_c = np.zeros((N, 4)); add_d = np.zeros((N, 4))

kis_on = rng.random(N) < P_KISANGA
kis_c = np.clip(rng.normal(KISANGA_CASES_MEAN, KISANGA_CASES_SD, N), 0, KISANGA_CASES_CAP) * kis_on
kis_d = kis_c * rng.uniform(KISANGA_DRATIO_LO, KISANGA_DRATIO_HI, N)
kis_win = rng.choice(4, N, p=np.array(KISANGA_ARRIVAL))
for k in range(4):
    add_c[:, k] += kis_c * (kis_win == k)
    add_d[:, k] += kis_d * (kis_win == k)

rec_on = rng.random(N) < P_RECONCILE_NK
rec_c = np.clip(rng.normal(RECON_CASES_MEAN, RECON_CASES_SD, N), 0, None) * rec_on
rec_d = np.clip(rng.normal(RECON_DEATHS_MEAN, RECON_DEATHS_SD, N), 0, None) * rec_on
rec_win = rng.choice(4, N, p=np.array(RECON_ARRIVAL))
for k in range(4):
    add_c[:, k] += rec_c * (rec_win == k)
    add_d[:, k] += rec_d * (rec_win == k)

har_on = rng.random(N) < P_HARMON
har = HARMON_SIZE * np.exp(rng.normal(0, HARMON_LOGSD, N)) * har_on
har_win = rng.choice(4, N, p=np.array(HARMON_ARRIVAL))
for k in range(4):
    add_d[:, k] += har * (har_win == k)

new_c = np.maximum(0, np.round(sim_c + add_c))
new_d = np.maximum(0, np.round(sim_d + add_d))
new_c[:, 0] += obs_part_c
new_d[:, 0] += obs_part_d

cum_c = A_C + np.cumsum(new_c, axis=1)
cum_d = A_D + np.cumsum(new_d, axis=1)

# =====================================================================================
# 8. QUANTILES  ->  forecasts/all/numbers
# =====================================================================================
QL = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
HEAD = (["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
         "horizon", "horizon_date"] + QCOLS)

def q(a):
    return [int(round(x)) for x in np.percentile(a, QL)]

num_rows = []
for metric, arr_new, arr_cum in (("cases", new_c, cum_c), ("deaths", new_d, cum_d)):
    for typ, arr in (("new", arr_new), ("cumulative", arr_cum)):
        for k in range(4):
            num_rows.append([F["forecast_date"], F["anchor_date"], DFA[k], "DRC", metric,
                             typ, "+%d" % (k + 1), HZ[k].isoformat()] + q(arr[:, k]))

# enforce the two structural identities exactly on the written numbers
def row(metric, typ, k):
    for r in num_rows:
        if r[4] == metric and r[5] == typ and r[6] == "+%d" % (k + 1):
            return r
for metric, A in (("cases", A_C), ("deaths", A_D)):
    r_new1, r_cum1 = row(metric, "new", 0), row(metric, "cumulative", 0)
    for i in range(19):                                   # +1 cumulative = anchor + +1 new
        r_cum1[8 + i] = A + r_new1[8 + i]
    for k in range(1, 4):                                  # monotone, >= anchor
        prev, cur = row(metric, "cumulative", k - 1), row(metric, "cumulative", k)
        for i in range(19):
            cur[8 + i] = max(cur[8 + i], prev[8 + i], A)
    for typ in ("new", "cumulative"):                      # ascending ladder
        for k in range(4):
            r = row(metric, typ, k)
            for i in range(1, 19):
                r[8 + i] = max(r[8 + i], r[8 + i - 1])

# =====================================================================================
# 9. TURNING POINTS  ->  forecasts/all/turning_points
# =====================================================================================
W_NOW_C = L0_C * 7.0
W_NOW_D = L0_D * 7.0
# weekly-equivalent rate of each window on each path
rate_c = new_c / np.array(EXP_C)[None, :] * 7.0
rate_d = new_d / np.array(EXP_D)[None, :] * 7.0

# mu_k: the model's own central log-change at the window centre, against "now" (the anchor
# week centre).  Window centres are measured from the centre of the week ending at the anchor.
centres = []
for k in range(4):
    d0 = ANCHOR if k == 0 else HZ[k - 1]
    centre_days = ((d0 - ANCHOR).days + (HZ[k] - ANCHOR).days) / 2.0
    centres.append((centre_days + 3.0) / 7.0)             # +3d: anchor week centre is 3d back
# mu_k is the CONTINUATION OF THE CURRENT GROWTH REGIME ONLY.  The one-off reporting and
# pending-block terms of section 7 are deliberately left out of it, so a holiday-driven
# reported dip counts as peak_decline and a backlog- or mobility-driven rebound counts as
# reacceleration - which is what the specification's "the regimes are defined on the
# reported series, so reporting artifacts can change them" requires.
MU_C = [G_CENTRAL * c for c in centres]
MU_D = [G_CENTRAL * c + (RHO_DRIFT_FROM_MIX + RHO_CALIB_OFFSET_WK) * c
        + math.log(RHO_BAR / RHO0) * min(1.0, 0.9 * c / 1.5)
        for c in centres]

U_C, U_D = F["U_cases"], F["U_deaths"]
def bands(U):
    b_ = [max(0.105 + 0.022 * (k + 1), 0.90 * U) for k in range(4)]
    th = [max(0.115 + 0.027 * (k + 1), 0.90 * U) for k in range(4)]
    return b_, th
B_C, TH_C = bands(U_C)
B_D, TH_D = bands(U_D)

def regimes(rate, W_now, MU, B, TH):
    out = []
    for k in range(4):
        r = np.log(np.maximum(rate[:, k], 1e-6) / W_now)
        cont = np.abs(r - MU[k]) <= B[k]
        reac = (~cont) & (r > MU[k] + B[k]) & (r > TH[k])
        peak = (~cont) & (r < MU[k] - B[k]) & (r < -TH[k])
        plat = ~(cont | reac | peak)
        n = len(r)
        out.append({"continued_trend": cont.mean(), "reacceleration": reac.mean(),
                    "peak_decline": peak.mean(), "plateau": plat.mean(),
                    "median_ratio": float(np.median(np.exp(r))),
                    "p_above_now": float((r > 0).mean())})
    return out

REG_C = regimes(rate_c, W_NOW_C, MU_C, B_C, TH_C)
REG_D = regimes(rate_d, W_NOW_D, MU_D, B_D, TH_D)

def tp_rows(metric, reg):
    rows = []
    for k in range(4):
        p = reg[k]
        vals = {e: round(p[e], 2) for e in
                ("continued_trend", "plateau", "peak_decline", "reacceleration")}
        # repair 2-dp rounding on the largest "change" bin so the two identities hold exactly
        chg = vals["plateau"] + vals["peak_decline"] + vals["reacceleration"]
        target = round(1.0 - vals["continued_trend"], 2)
        if abs(chg - target) > 1e-9:
            big = max(("plateau", "peak_decline", "reacceleration"), key=lambda e: vals[e])
            vals[big] = round(vals[big] + (target - chg), 2)
        vals["any_substantial_change"] = round(target, 2)
        for e in ("continued_trend", "any_substantial_change", "plateau", "peak_decline",
                  "reacceleration"):
            rows.append([F["forecast_date"], F["anchor_date"], DFA[k], "DRC", metric, e,
                         "+%d" % (k + 1), HZ[k].isoformat(), "%.2f" % vals[e]])
    return rows

tp = []
for metric, reg in (("cases", REG_C), ("deaths", REG_D)):
    by_event = {}
    for r in tp_rows(metric, reg):
        by_event.setdefault(r[5], []).append(r)
    for e in ("continued_trend", "any_substantial_change", "plateau", "peak_decline",
              "reacceleration"):
        tp.extend(by_event[e])

# =====================================================================================
# 10. WRITE
# =====================================================================================
if WRITE:
    with open(OUT_NUM, "w", newline="") as f:
        w = csv.writer(f); w.writerow(HEAD); w.writerows(num_rows)
    with open(OUT_TP, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                    "event", "horizon", "horizon_date", "probability"])
        w.writerows(tp)

diag = {
    "n_paths": N, "seed": SEED, "variant": V,
    "W_POST_SLOPE": W_POST_SLOPE, "W_POST_LEVEL": W_POST_LEVEL,
    "b_bma_cases_pct_wk": 100 * (math.exp(b_bma_c) - 1),
    "b_bma_deaths_pct_wk": 100 * (math.exp(b_bma_d) - 1),
    "sd_bma_cases": sd_bma_c, "SD_SCALE_CASES": SD_SCALE_CASES,
    "EPI_CENTRE_WK": EPI_CENTRE_WK, "EPI_SD_WK": EPI_SD_WK,
    "weights": {"BMA": W_BMA, "EPI": W_EPI, "FLAT": W_FLAT},
    "CALIB_GROWTH_SHIFT_CASES_WK": CALIB_GROWTH_SHIFT_CASES_WK,
    "RHO_CALIB_OFFSET_WK": RHO_CALIB_OFFSET_WK,
    "G_MIX_pct_wk": 100 * (math.exp(G_MIX) - 1),
    "G_CENTRAL_pct_wk": 100 * (math.exp(G_CENTRAL) - 1),
    "Rt_proxy_gamma": (1 + (G_CENTRAL / 7) * (9.3 ** 2 / 15.3)) ** ((15.3 / 9.3) ** 2),
    "levels": {"bma": lev_bma_c, "d7": lev_7_c, "d14": lev_14_c, "L0_cases": L0_C,
               "bma_d": lev_bma_d, "d7_d": lev_7_d, "d14_d": lev_14_d, "L0_deaths": L0_D},
    "W_now_cases": W_NOW_C, "W_now_deaths": W_NOW_D,
    "LEVEL_LOG_SD": LEVEL_LOG_SD, "LEVEL_SPREAD_SD": LEVEL_SPREAD_SD,
    "RHO0": RHO0, "RHO_BAR": RHO_BAR, "RHO_MIX": RHO_MIX, "RHO_MIX_PREV": RHO_MIX_PREV,
    "RHO_DRIFT_FROM_MIX": RHO_DRIFT_FROM_MIX, "RHO_BAR_SD": RHO_BAR_SD,
    "RHO_BAR_SD_RAW": RHO_BAR_SD_RAW,
    "PROV_SPLIT": PROV_SPLIT, "PROV_CASES": PROV_CASES,
    "k_cases": K_C, "k_deaths": K_D,
    "mean_mult_cases": [float(x) for x in mult_c.mean(axis=0)],
    "mean_mult_deaths": [float(x) for x in mult_d.mean(axis=0)],
    "mean_add_cases": [float(x) for x in add_c.mean(axis=0)],
    "mean_add_deaths": [float(x) for x in add_d.mean(axis=0)],
    "medians": {"new_cases": [int(np.median(new_c[:, k])) for k in range(4)],
                "new_deaths": [int(np.median(new_d[:, k])) for k in range(4)],
                "cum_cases": [int(np.median(cum_c[:, k])) for k in range(4)],
                "cum_deaths": [int(np.median(cum_d[:, k])) for k in range(4)]},
    "weekly_equiv_cases": [float(np.median(rate_c[:, k])) for k in range(4)],
    "weekly_equiv_deaths": [float(np.median(rate_d[:, k])) for k in range(4)],
    "mu_cases": MU_C, "mu_deaths": MU_D, "b_cases": B_C, "theta_cases": TH_C,
    "b_deaths": B_D, "theta_deaths": TH_D, "centres_wk": centres,
    "regimes_cases": REG_C, "regimes_deaths": REG_D,
    "obs_part": {"cases": OBS_C, "deaths": OBS_D},
    "width90_over_median_cases": [float((np.percentile(new_c[:, k], 95) -
                                         np.percentile(new_c[:, k], 5)) / np.median(new_c[:, k]))
                                  for k in range(4)],
    "width90_over_median_deaths": [float((np.percentile(new_d[:, k], 95) -
                                          np.percentile(new_d[:, k], 5)) / np.median(new_d[:, k]))
                                   for k in range(4)],
}
if WRITE:
    OUT_JSON.write_text(json.dumps(diag, indent=1, default=float))

print("variant=%s  N=%d" % (V or "base", N))
print("b_bma cases %+.3f%%/wk  deaths %+.3f%%/wk | g_mix %+.3f%%/wk  g_central %+.3f%%/wk  Rt~%.3f"
      % (diag["b_bma_cases_pct_wk"], diag["b_bma_deaths_pct_wk"], diag["G_MIX_pct_wk"],
         diag["G_CENTRAL_pct_wk"], diag["Rt_proxy_gamma"]))
print("levels cases bma %.2f d7 %.2f d14 %.2f -> L0 %.2f/day (W_now %.1f/wk); "
      "deaths L0 %.2f/day (W_now %.1f/wk) rho0 %.4f"
      % (lev_bma_c, lev_7_c, lev_14_c, L0_C, W_NOW_C, L0_D, W_NOW_D, RHO0))
print("LEVEL_LOG_SD %.4f (spread %.4f) | rho_bar %.4f (mix %.4f prev %.4f drift %+.4f) sd %.4f"
      % (LEVEL_LOG_SD, LEVEL_SPREAD_SD, RHO_BAR, RHO_MIX, RHO_MIX_PREV,
         RHO_DRIFT_FROM_MIX, RHO_BAR_SD))
print("mean window multipliers cases ", [round(x, 4) for x in diag["mean_mult_cases"]],
      " deaths", [round(x, 4) for x in diag["mean_mult_deaths"]])
print("mean additive blocks cases ", [round(x, 1) for x in diag["mean_add_cases"]],
      " deaths", [round(x, 1) for x in diag["mean_add_deaths"]])
print("medians new  cases", diag["medians"]["new_cases"], " deaths", diag["medians"]["new_deaths"])
print("medians cum  cases", diag["medians"]["cum_cases"], " deaths", diag["medians"]["cum_deaths"])
print("weekly-equivalent cases", [round(x, 1) for x in diag["weekly_equiv_cases"]],
      " deaths", [round(x, 1) for x in diag["weekly_equiv_deaths"]])
print("90% width / median cases", [round(x, 3) for x in diag["width90_over_median_cases"]],
      " deaths", [round(x, 3) for x in diag["width90_over_median_deaths"]])
print("\nturning points")
for metric, reg in (("cases", REG_C), ("deaths", REG_D)):
    for k in range(4):
        p = reg[k]
        print("  %-6s +%d cont %.3f plat %.3f peak %.3f reac %.3f | med/now %.3f P(>now) %.2f"
              % (metric, k + 1, p["continued_trend"], p["plateau"], p["peak_decline"],
                 p["reacceleration"], p["median_ratio"], p["p_above_now"]))
