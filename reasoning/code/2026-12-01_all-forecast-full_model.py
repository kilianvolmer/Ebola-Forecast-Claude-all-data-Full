#!/usr/bin/env python3
"""
2026-12-01 combined forecast — Deliverables 3.1 (Numbers) and 3.2 (Turning points).

ONE predictive distribution produces both: N paths of daily reported confirmed cases and
deaths over 2026-11-30 .. 2026-12-27.  The Numbers quantiles AND the regime probabilities
are read off the SAME paths; the median is never classified on its own.

Run with /usr/local/bin/python3.13 (numpy).

Outputs
  forecasts/all/numbers/2026-12-01_full.csv
  forecasts/all/turning_points/2026-12-01_full.csv
  reasoning/code/2026-12-01_all-forecast-full_sim.json
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-01_all-forecast-full"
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
#  NAMED JUDGMENT CALLS  (every one is documented in reasoning/2026-12-01_all-forecast-full.md)
# =====================================================================================
SEED            = 20261201
N_PATHS         = int(os.environ.get("N_PATHS_OVERRIDE", 400_000))
SENS            = os.environ.get("SENS", "BASE")

P = dict(
    # ---- trend: a mixture of three sources (§4.1) --------------------------------
    W_BMA            = 0.65,     # BMA over seven look-back windows on the in-repo series
    W_EPIFORECASTS   = 0.20,     # epiforecasts BVDOutbreakSize latest growth rate
    W_FLAT           = 0.15,     # flat anchor: eight weeks of oscillation about a plateau
    EPIF_B_WK        = -0.0105,  # -0.0015/day centre of its 30% CrI (-0.006 .. +0.003 /day),
                                 #   snapshot of 2026-11-27, data to 2026-11-24
    EPIF_SD_WK       = 0.075,    # trimmed from its 90% CrI (implied 0.100/wk), because it
                                 #   fits the same series; trimmed less than last round because
                                 #   its joint fit now passes its convergence checks with warnings
    FLAT_SD_WK       = 0.040,
    GROWTH_SE_INFLATE= 1.30,     # inflation of the BMA's own posterior sd
    CALIB_GROWTH_SHIFT_WK = 0.0, # §2: the calibration record has no sign-stable bias

    # ---- named one-sided effects (§4.1) ------------------------------------------
    P_CONTROL        = 0.42, CONTROL_EFFECT_WK    = -0.015,
    P_RESURGENCE     = 0.52, RESURGENCE_EFFECT_WK = +0.015,
    PHARMA_GROWTH_EFFECT_WK = 0.0,   # assessed and set to zero (§4.6)

    # ---- level (§4.2) --------------------------------------------------------------
    W_LEVEL_BMA = 0.35, W_LEVEL_7D = 0.40, W_LEVEL_14D = 0.25,
    LEVEL_LOG_SD = 0.060,

    # ---- path dynamics (§4.3) ------------------------------------------------------
    GROWTH_RW_SD_DAY  = 0.0075,
    P_REGIME_STEP     = 0.33, REGIME_STEP_SD_WK = 0.075,
    SHARED_DAY_LOG_SD = 0.055,
    ASCERT_DRIFT_MEAN_DAY = 0.0, ASCERT_DRIFT_SD_DAY = 0.0024,

    # ---- death:case ratio, mean-reverting (§4.4) -----------------------------------
    RHO_BAR_HALFLIFE_WK = 6.0,   # EWMA half-life for the OU target
    RHO_BAR_SD          = 0.035,
    RHO_PHI_LO = 0.35, RHO_PHI_HI = 1.60,
    RHO_DRIFT_MEAN_WK = 0.0, RHO_DRIFT_SD_WK = 0.015,

    # ---- reporting-layer events (§4.5) ---------------------------------------------
    P_DISRUPT = 0.55,            # strikes + armed-access denial + province reporting gaps;
                                 #   cut from 0.65 because the Butembo/Katwa/Musienene dry
                                 #   strike, the largest single stoppage of the 11-24 round,
                                 #   is reported settled (Radio Moto, 2026-11-25)
    DISRUPT_LOSS_MEAN = 0.045, DISRUPT_LOSS_SD = 0.028,
    DISRUPT_LOSS_CAP = 0.15,
    P_DISRUPT_PERSIST = 0.55,
    DISRUPT_CATCHUP = 0.45,
    CATCHUP_WEIGHTS = (0.45, 0.35, 0.20),
    P_BACKLOG = 0.17, BACKLOG_MEAN = 0.10, BACKLOG_SD = 0.05,
    P_HARMON_STEP = 0.09, HARMON_SIZE = 314.0, HARMON_LOG_SD = 0.30,

    # ---- turning-point bands (§5.2) -------------------------------------------------
    BAND_A = 0.105, BAND_B = 0.022,     # b_k = max(BAND_A + BAND_B*k, 0.90*U)
    THETA_A = 0.115, THETA_B = 0.027,   # theta_k = max(THETA_A + THETA_B*k, 0.90*U)
    U_FLOOR_FRAC = 0.90,
)

# ---- sensitivity variants (one judgment call at a time) -------------------------------
VARIANTS = {
    "BMA_ONLY":        dict(W_BMA=1.0, W_EPIFORECASTS=0.0, W_FLAT=0.0),
    "NO_EPIF":         dict(W_BMA=0.80, W_EPIFORECASTS=0.0, W_FLAT=0.20),
    "EPIF_DOUBLE":     dict(W_BMA=0.50, W_EPIFORECASTS=0.40, W_FLAT=0.10),
    "CALIB_POSTBLOCK": dict(CALIB_GROWTH_SHIFT_WK=-0.0173),
    "CALIB_ALLROUNDS": dict(CALIB_GROWTH_SHIFT_WK=+0.008),
    "LEVEL_PRIOR_WTS": dict(W_LEVEL_BMA=0.40, W_LEVEL_7D=0.35, W_LEVEL_14D=0.25),
    "SE_INFLATE_1":    dict(GROWTH_SE_INFLATE=1.00),
    "SE_INFLATE_16":   dict(GROWTH_SE_INFLATE=1.60),
    "LEVEL_ALL_7D":    dict(W_LEVEL_BMA=0.0, W_LEVEL_7D=1.0, W_LEVEL_14D=0.0),
    "LEVEL_ALL_BMA":   dict(W_LEVEL_BMA=1.0, W_LEVEL_7D=0.0, W_LEVEL_14D=0.0),
    "NO_CONTROL":      dict(P_CONTROL=0.0),
    "CONTROL_CERTAIN": dict(P_CONTROL=1.0, CONTROL_EFFECT_WK=-0.030),
    "EFFECTS_BALANCED":dict(P_CONTROL=0.50, P_RESURGENCE=0.42),
    "NO_RESURGENCE":   dict(P_RESURGENCE=0.0),
    "RESURGE_CERTAIN": dict(P_RESURGENCE=1.0, RESURGENCE_EFFECT_WK=+0.030),
    "NO_DISRUPT":      dict(P_DISRUPT=0.0),
    "DISRUPT_DEEP":    dict(P_DISRUPT=1.0, DISRUPT_LOSS_MEAN=0.120),
    "NO_BACKLOG":      dict(P_BACKLOG=0.0),
    "BACKLOG_2X":      dict(P_BACKLOG=0.36),
    "NO_HARMON":       dict(P_HARMON_STEP=0.0),
    "HARMON_018":      dict(P_HARMON_STEP=0.18),
    "HARMON_CERTAIN":  dict(P_HARMON_STEP=1.0),
    "RHO_DRIFT_UP":    dict(RHO_DRIFT_MEAN_WK=+0.020),
    "RHO_DRIFT_DOWN":  dict(RHO_DRIFT_MEAN_WK=-0.020),
    "NO_REGIME_STEP":  dict(P_REGIME_STEP=0.0),
    "ASCERT_SD_2X":    dict(ASCERT_DRIFT_SD_DAY=0.0048),
    "PHARMA_M2":       dict(PHARMA_GROWTH_EFFECT_WK=-0.020),
    "RHO_BAR_FLAT13":  dict(RHO_BAR_HALFLIFE_WK=1e6),
    "RHO_BAR_SHORT":   dict(RHO_BAR_HALFLIFE_WK=3.0),
    "NO_RHO_REVERSION":dict(RHO_BAR_HALFLIFE_WK=0.25),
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

# OU target: EWMA geometric mean of the 13 weekly death:case ratios, half-life 6 weeks
ratios = FRAME["ratios"]
hl = P["RHO_BAR_HALFLIFE_WK"]
wts = [0.5 ** ((len(ratios) - 1 - i) / hl) for i in range(len(ratios))]
rho_bar = math.exp(sum(w * math.log(r) for w, r in zip(wts, ratios)) / sum(wts))

K_C, K_D = FRAME["k_cases"], FRAME["k_deaths"]
U_C, U_D = FRAME["U_cases"], FRAME["U_deaths"]

NDAYS = DFA[-1]                                   # 30
day_dates = [dt.date.fromisoformat(ANCHOR_DATE) + dt.timedelta(days=i + 1) for i in range(NDAYS)]
dowc = np.array([DOW_C[d.weekday()] for d in day_dates])
dowd = np.array([DOW_D[d.weekday()] for d in day_dates])
bounds = np.cumsum([0] + WIN_DAYS)                # [0, 9, 16, 23, 30]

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

bk_on  = rng.random(N) < P["P_BACKLOG"]
bk_sz  = np.clip(rng.normal(P["BACKLOG_MEAN"], P["BACKLOG_SD"], N), 0.0, None) * bk_on
bk_wk  = rng.integers(0, 4, N)
bk_mult = np.ones((N, 4))
bk_mult[np.arange(N), bk_wk] += bk_sz

rep_mult = dis_mult * bk_mult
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

anchor_week_centre = dt.date.fromisoformat(ANCHOR_DATE) - dt.timedelta(days=3)   # 11-17
win_centres = []
a0 = dt.date.fromisoformat(ANCHOR_DATE)
for i in range(4):
    s = a0 + dt.timedelta(days=int(bounds[i]) + 1)
    e = a0 + dt.timedelta(days=int(bounds[i + 1]))
    c = s + dt.timedelta(days=(e - s).days / 2)
    win_centres.append((c - anchor_week_centre).days / 7.0)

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
