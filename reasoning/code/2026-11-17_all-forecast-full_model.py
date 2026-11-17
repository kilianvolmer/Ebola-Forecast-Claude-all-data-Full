#!/usr/bin/env python3
"""
2026-11-17 combined forecast — Deliverables 3.1 (Numbers) and 3.2 (Turning points).

ONE predictive distribution produces both: N paths of daily reported confirmed cases and
deaths from 2026-11-15 to 2026-12-13.  The Numbers quantiles and the regime probabilities
are read off the SAME paths (the median is never classified on its own).

Run with /usr/local/bin/python3.13 (numpy).

Outputs
  forecasts/all/numbers/2026-11-17_full.csv
  forecasts/all/turning_points/2026-11-17_full.csv
  reasoning/code/2026-11-17_all-forecast-full_sim.json   (diagnostics + counterfactuals)
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "reasoning", "code")
FRAME = json.load(open(os.path.join(CODE, "2026-11-17_all-forecast-full_frame.json")))

SEED = 20261117
N_PATHS = 400_000

# =============================================================================
# JUDGMENT CALLS — every one is a named parameter, documented in the reasoning file
# =============================================================================

# --- trend -------------------------------------------------------------------
# The BMA over seven look-back windows (frame) is blended with two external anchors.
# They are averaged as a MIXTURE, not a linear blend, so disagreement between the three
# sources widens the predictive distribution instead of narrowing it.
W_BMA            = 0.65   # in-repo reported-confirmed-case series, NB log-linear BMA
W_EPIFORECASTS   = 0.20   # epiforecasts BVDOutbreakSize stable report, data to 2026-11-01
W_PLATEAU        = 0.15   # a flat anchor: the series has oscillated about a plateau for 8 wk
EPIFORECASTS_GROWTH_WK = 0.0141   # +0.002/day central of its 30% CrI (-0.002 .. +0.006/day)
EPIFORECASTS_SD_WK     = 0.070    # trimmed from its 90% CrI (-0.019..+0.025/day): it is fitted to the same series
PLATEAU_SD_WK          = 0.040    # how tightly "flat" is meant (cf. realised U_cases 0.054)
CALIB_GROWTH_SHIFT_WK  = 0.0      # NO empirical growth recalibration this round (see §2)

GROWTH_SE_INFLATE = 1.30  # posterior sds of the BMA slopes are inflated by this
GROWTH_RW_SD_DAY  = 0.0075

# --- one-off regime moves inside the window ----------------------------------
P_REGIME_STEP     = 0.33      # an unmodelled step somewhere in the window
REGIME_STEP_SD_WK = 0.075

# Named, evidence-tied, one-sided effects (they almost cancel in the mean and widen the band)
P_CONTROL_EFFECT   = 0.45     # WHO/INSP 12-16 Nov: Mongbwalu, Nyankunde, Nizi, Rwampara,
CONTROL_EFFECT_WK  = -0.012   #   Butembo controlled; Katwa 15 -> 2-3 cases/day; Tshopo 42 d
P_RESURGENCE       = 0.40     # Mandima 75 cases in the anchor week, Mambasa ~20/wk rising
RESURGENCE_WK      = +0.012   #   3 wk, Watsa + Nord-Ubangi new foci, >1000 contacts lost
PHARMA_GROWTH_EFFECT = 0.0    # assessed and set to zero — see §4.6 of the reasoning file

# --- level -------------------------------------------------------------------
LEVEL_W_BMA = 0.40
LEVEL_W_7D  = 0.35
LEVEL_W_14D = 0.25
LEVEL_LOG_SD = 0.055

# --- observation / reporting layer -------------------------------------------
SHARED_DAY_LOG_SD = 0.055     # common daily reporting-activity multiplier (both metrics)
ASCERT_DRIFT_MEAN_DAY = 0.0   # stable ascertainment assumed
ASCERT_DRIFT_SD_DAY   = 0.0020

P_STRIKE          = 0.45      # Butembo+Katwa CTE strike (from ~13 Nov), Kasenyi CTE strike,
STRIKE_LOSS_MEAN  = 0.040     #   Yakoma laboratory non-operational (51 samples pending)
STRIKE_LOSS_SD    = 0.030
STRIKE_LOSS_CLIP  = (0.0, 0.14)
P_STRIKE_PERSIST  = 0.50      # ... into the following week
STRIKE_CATCHUP    = 0.45      # share of suppressed notifications recovered when it ends

P_BACKLOG         = 0.15      # a reconciliation / backlog release in one week
BACKLOG_MEAN      = 0.10
BACKLOG_SD        = 0.05

P_HARMON_STEP     = 0.12      # Ituri +314 mortality harmonisation of 2026-10-29, still
HARMON_SIZE       = 314       #   unbanked after 16 further SitReps
HARMON_LOG_SD     = 0.30
HARMON_WEIGHTS    = (0.30, 0.27, 0.23, 0.20)

# --- deaths: cases x a mean-reverting death:case ratio ------------------------
RHO_PHI_RANGE  = (0.35, 1.60)
RHO_BAR_SD     = 0.035
RHO_DRIFT_MEAN = 0.0          # deaths-specific calibration need ~0 this round
RHO_DRIFT_SD   = 0.015

# --- turning-point classification bands --------------------------------------
def band_b(k, U):  return max(0.105 + 0.022 * k, 0.90 * U)
def band_th(k, U): return max(0.115 + 0.027 * k, 0.90 * U)

# =============================================================================
rng = np.random.default_rng(SEED)

ANCHOR = dt.date.fromisoformat(FRAME["anchor_date"])
FDATE = FRAME["forecast_date"]
HOR = FRAME["horizons"]
WINDOW_DAYS = FRAME["window_days"]          # [8, 7, 7, 7]
assert WINDOW_DAYS == [8, 7, 7, 7], WINDOW_DAYS
N_DAYS = sum(WINDOW_DAYS)                   # 29
A_CASES, A_DEATHS = FRAME["anchor_cases"], FRAME["anchor_deaths"]

DOW_C = {int(k): v for k, v in FRAME["dow_cases"].items()}
DOW_D = {int(k): v for k, v in FRAME["dow_deaths"].items()}
K_C, K_D = FRAME["nb_k_cases"], FRAME["nb_k_deaths"]

days = [ANCHOR + dt.timedelta(days=i + 1) for i in range(N_DAYS)]
dowc = np.array([DOW_C[d.weekday()] for d in days])
dowd = np.array([DOW_D[d.weekday()] for d in days])
# window index of each day: 0 -> +1 (8 d), 1 -> +2, 2 -> +3, 3 -> +4
widx = np.concatenate([np.full(n, i) for i, n in enumerate(WINDOW_DAYS)])
# exposure (sum of day-of-week factors) per window — makes the 8-day window comparable
expo_c = np.array([dowc[widx == i].sum() for i in range(4)])
expo_d = np.array([dowd[widx == i].sum() for i in range(4)])

# ---------------------------------------------------------------- trend draws
bma = FRAME["bma_cases"]
wts = np.array([f["weight"] for f in bma]); wts = wts / wts.sum()
mus = np.array([f["shrunk_b"] for f in bma])
sds = np.array([f["shrunk_sd"] for f in bma]) * GROWTH_SE_INFLATE
comp = rng.choice(len(bma), size=N_PATHS, p=wts)
g_bma = rng.normal(mus[comp], sds[comp])                    # log growth per week
bma_mean_b = float((wts * mus).sum())

g_epi_mu = math.log(1.0 + EPIFORECASTS_GROWTH_WK)
g_epi = rng.normal(g_epi_mu, EPIFORECASTS_SD_WK, N_PATHS)
g_flat = rng.normal(0.0, PLATEAU_SD_WK, N_PATHS)
src = rng.choice(3, size=N_PATHS, p=[W_BMA, W_EPIFORECASTS, W_PLATEAU])
g0 = np.where(src == 0, g_bma, np.where(src == 1, g_epi, g_flat)) + CALIB_GROWTH_SHIFT_WK

# named one-sided effects
g0 = g0 + (rng.random(N_PATHS) < P_CONTROL_EFFECT) * math.log(1 + CONTROL_EFFECT_WK)
g0 = g0 + (rng.random(N_PATHS) < P_RESURGENCE) * math.log(1 + RESURGENCE_WK)
g0 = g0 + math.log(1 + PHARMA_GROWTH_EFFECT)

central_growth_wk = math.exp(float(np.mean(g0))) - 1.0

# ---------------------------------------------------------------- level draws
L0_point = (LEVEL_W_BMA * FRAME["bma_intercept_cases_per_day"]
            + LEVEL_W_7D * FRAME["rates"]["7d"]["cases"]
            + LEVEL_W_14D * FRAME["rates"]["14d"]["cases"])
L0 = L0_point * np.exp(rng.normal(0.0, LEVEL_LOG_SD, N_PATHS))

# ---------------------------------------------------- daily log-intensity paths
t_wk = (np.arange(1, N_DAYS + 1) - 0.0) / 7.0            # weeks from the anchor

# growth random walk (cumulative), shared regime step, ascertainment drift
rw = np.cumsum(rng.normal(0.0, GROWTH_RW_SD_DAY, size=(N_PATHS, N_DAYS)), axis=1)
step_on = rng.random(N_PATHS) < P_REGIME_STEP
step_sz = rng.normal(0.0, math.log(1 + REGIME_STEP_SD_WK), N_PATHS) * step_on
step_day = rng.integers(3, N_DAYS - 3, N_PATHS)
# the step's growth change acts from step_day onward, in weeks elapsed since then
weeks_since_step = np.maximum(0.0, (np.arange(N_DAYS)[None, :] - step_day[:, None]) / 7.0)

asc = rng.normal(ASCERT_DRIFT_MEAN_DAY, ASCERT_DRIFT_SD_DAY, N_PATHS)

log_lam_c = (np.log(L0)[:, None]
             + g0[:, None] * t_wk[None, :]
             + step_sz[:, None] * weeks_since_step
             + rw
             + asc[:, None] * np.arange(1, N_DAYS + 1)[None, :]
             + np.log(dowc)[None, :])

# shared daily reporting-activity multiplier (same realisation for cases and deaths)
shared = rng.normal(0.0, SHARED_DAY_LOG_SD, size=(N_PATHS, N_DAYS))
log_lam_c = log_lam_c + shared

# ------------------------------------------------- death:case ratio (OU path)
rho0 = math.exp(
    LEVEL_W_BMA * math.log(FRAME["bma_intercept_deaths_per_day"] / FRAME["bma_intercept_cases_per_day"])
    + LEVEL_W_7D * math.log(FRAME["rho_7d"])
    + LEVEL_W_14D * math.log(FRAME["rho_14d"]))
rho_bar = FRAME["rho_bar"] * np.exp(rng.normal(0.0, RHO_BAR_SD, N_PATHS))
phi = rng.uniform(*RHO_PHI_RANGE, N_PATHS)
delta = rng.normal(RHO_DRIFT_MEAN, RHO_DRIFT_SD, N_PATHS)
dd = np.arange(1, N_DAYS + 1)[None, :]
log_rho = (np.log(rho_bar)[:, None]
           + (math.log(rho0) - np.log(rho_bar))[:, None] * np.exp(-phi[:, None] * dd / 7.0)
           + delta[:, None] * dd / 7.0)

log_lam_d = log_lam_c - np.log(dowc)[None, :] + np.log(dowd)[None, :] + log_rho

lam_c = np.exp(log_lam_c)
lam_d = np.exp(log_lam_d)

# ------------------------------------------------- negative-binomial observation noise
def nb_draw(lam, k):
    g = rng.gamma(shape=k, scale=lam / k)
    return rng.poisson(g)

new_c_day = nb_draw(lam_c, K_C).astype(np.int64)
new_d_day = nb_draw(lam_d, K_D).astype(np.int64)

# per-window raw sums
def window_sums(x):
    return np.stack([x[:, widx == i].sum(axis=1) for i in range(4)], axis=1)

wc = window_sums(new_c_day).astype(float)
wd = window_sums(new_d_day).astype(float)

# ------------------------------------------------- reporting-layer events (week level)
strike_on = rng.random(N_PATHS) < P_STRIKE
loss = np.clip(rng.normal(STRIKE_LOSS_MEAN, STRIKE_LOSS_SD, N_PATHS), *STRIKE_LOSS_CLIP) * strike_on
persist = (rng.random(N_PATHS) < P_STRIKE_PERSIST) & strike_on

mult = np.ones((N_PATHS, 4))
add = np.zeros((N_PATHS, 4))
# week +1 suppressed on every strike path; week +2 as well on persisting paths
mult[:, 0] -= loss
mult[:, 1] -= loss * persist
# catch-up: STRIKE_CATCHUP of everything suppressed, arriving over the two weeks after
# the suppression ends (60% in the first, 40% in the second), so no single week spikes
supp_total = loss * (1.0 + persist.astype(float))
end_wk = persist.astype(int)                      # last suppressed window index (0 or 1)
for e in (0, 1):
    sel = (end_wk == e)
    if e + 1 <= 3:
        add[:, e + 1] += STRIKE_CATCHUP * 0.60 * supp_total * sel
    if e + 2 <= 3:
        add[:, e + 2] += STRIKE_CATCHUP * 0.40 * supp_total * sel

backlog_on = rng.random(N_PATHS) < P_BACKLOG
backlog_wk = rng.integers(0, 4, N_PATHS)
backlog_sz = np.clip(rng.normal(BACKLOG_MEAN, BACKLOG_SD, N_PATHS), 0.0, 0.35) * backlog_on
for i in range(4):
    mult[:, i] += backlog_sz * (backlog_wk == i)

# apply: the additive catch-up is expressed as a share of that window's own flow
wc_adj = wc * mult + wc * add
wd_adj = wd * mult + wd * add

# deaths-only: the Ituri +314 harmonisation step
harm_on = rng.random(N_PATHS) < P_HARMON_STEP
harm_wk = rng.choice(4, size=N_PATHS, p=np.array(HARMON_WEIGHTS) / sum(HARMON_WEIGHTS))
harm_sz = HARMON_SIZE * np.exp(rng.normal(0.0, HARMON_LOG_SD, N_PATHS)) * harm_on
wd_no_harm = wd_adj.copy()
for i in range(4):
    wd_adj[:, i] += harm_sz * (harm_wk == i)

wc_adj = np.maximum(np.rint(wc_adj), 0).astype(np.int64)
wd_adj = np.maximum(np.rint(wd_adj), 0).astype(np.int64)
wd_no_harm = np.maximum(np.rint(wd_no_harm), 0).astype(np.int64)

cum_c = A_CASES + np.cumsum(wc_adj, axis=1)
cum_d = A_DEATHS + np.cumsum(wd_adj, axis=1)
cum_d_no_harm = A_DEATHS + np.cumsum(wd_no_harm, axis=1)

# ---------------------------------------------------------------- quantiles
QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10",
      "median","hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = np.array([5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95], dtype=float)

def qrow(x):
    q = np.percentile(x, QP, method="linear")
    q = np.maximum.accumulate(q)                 # enforce ascending ordering
    return [int(round(v)) for v in q]

rows_numbers = []
for mi, (metric, neww, cumm) in enumerate((("cases", wc_adj, cum_c), ("deaths", wd_adj, cum_d))):
    for typ, arr in (("new", neww), ("cumulative", cumm)):
        for k in range(4):
            q = qrow(arr[:, k])
            if typ == "cumulative":
                q = [max(v, A_CASES if metric == "cases" else A_DEATHS) for v in q]
            rows_numbers.append(dict(metric=metric, type=typ, k=k, q=q))

# cumulative must be non-decreasing across horizons at every level
for metric in ("cases", "deaths"):
    sel = [r for r in rows_numbers if r["metric"] == metric and r["type"] == "cumulative"]
    sel.sort(key=lambda r: r["k"])
    for a, b in zip(sel, sel[1:]):
        b["q"] = [max(x, y) for x, y in zip(b["q"], a["q"])]

# --------------------------------------------------------- turning points
# day-of-week-neutral weekly rate of each window, against the anchor-week rate W_now
W_now_c = L0_point * 7.0
W_now_d = W_now_c * rho0

rate_c = wc_adj / expo_c[None, :]           # per day-of-week-neutral day
rate_d = wd_adj / expo_d[None, :]
centre_k = np.array([1.071, 2.143, 3.143, 4.143])

m_c = math.log(1.0 + central_growth_wk)
# The deaths regime that "persists" is the case regime carried through the death:case
# ratio's own estimated mean reversion (rho0 -> rho_bar at the mean OU rate), because that
# reversion is a property of the deaths series itself, not a turning point in it.
PHI_BAR = sum(RHO_PHI_RANGE) / 2.0
rho_shift = [math.log(FRAME["rho_bar"]) + (math.log(rho0) - math.log(FRAME["rho_bar"]))
             * math.exp(-PHI_BAR * c) - math.log(rho0) for c in centre_k]
MU_C = [m_c * centre_k[k] for k in range(4)]
MU_D = [m_c * centre_k[k] + rho_shift[k] for k in range(4)]

def regimes(rate, W_now, mus_k, U):
    out = {}
    for k in range(4):
        r = np.log(np.maximum(rate[:, k] * 7.0, 0.5) / W_now)
        mu = mus_k[k]
        b = band_b(k + 1, U); th = band_th(k + 1, U)
        cont = np.abs(r - mu) <= b
        reacc = (~cont) & (r > mu + b) & (r > th)
        peak = (~cont) & (r < mu - b) & (r < -th)
        plat = ~(cont | reacc | peak)
        out[k] = dict(continued=float(cont.mean()), reacceleration=float(reacc.mean()),
                      peak_decline=float(peak.mean()), plateau=float(plat.mean()),
                      mu=mu, b=b, th=th,
                      median_rate_ratio=float(np.median(rate[:, k] * 7.0) / W_now),
                      p_above_now=float((rate[:, k] * 7.0 > W_now).mean()))
    return out

TP_C = regimes(rate_c, W_now_c, MU_C, FRAME["U_cases"])
TP_D = regimes(rate_d, W_now_d, MU_D, FRAME["U_deaths"])
TP_D_NOHARM = regimes(wd_no_harm / expo_d[None, :], W_now_d, MU_D, FRAME["U_deaths"])

def round2(tp):
    """Round to 2 dp so that continued + any = 1 and any = plat+peak+reacc exactly."""
    out = {}
    for k, v in tp.items():
        p = {e: v[e] for e in ("plateau", "peak_decline", "reacceleration")}
        r = {e: round(p[e], 2) for e in p}
        # fix rounding drift on the largest of the three
        tgt = round(sum(p.values()), 2)
        diff = round(tgt - sum(r.values()), 2)
        if abs(diff) >= 0.005:
            big = max(r, key=lambda e: r[e])
            r[big] = round(r[big] + diff, 2)
        anyc = round(sum(r.values()), 2)
        out[k] = dict(continued_trend=round(1.0 - anyc, 2), any_substantial_change=anyc, **r)
    return out

TP_C_R, TP_D_R = round2(TP_C), round2(TP_D)

# ---------------------------------------------------------------- write CSVs
HEAD_N = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
          + ",".join(QL))
HEAD_T = ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,"
          "probability")

def outpath(sub):
    d = os.path.join(ROOT, "forecasts", "all", sub)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{FDATE}_full.csv")

with open(outpath("numbers"), "w", newline="") as f:
    f.write(HEAD_N + "\n")
    for metric in ("cases", "deaths"):
        for typ in ("new", "cumulative"):
            for k in range(4):
                r = next(x for x in rows_numbers if x["metric"] == metric and x["type"] == typ and x["k"] == k)
                h = HOR[k]
                f.write(",".join([FDATE, FRAME["anchor_date"], str(h["days_from_anchor"]), "DRC",
                                  metric, typ, h["horizon"], h["horizon_date"]]
                                 + [str(v) for v in r["q"]]) + "\n")

EVENTS = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
with open(outpath("turning_points"), "w", newline="") as f:
    f.write(HEAD_T + "\n")
    for metric, tp in (("cases", TP_C_R), ("deaths", TP_D_R)):
        for k in range(4):
            h = HOR[k]
            for e in EVENTS:
                f.write(",".join([FDATE, FRAME["anchor_date"], str(h["days_from_anchor"]), "DRC",
                                  metric, e, h["horizon"], h["horizon_date"],
                                  f"{tp[k][e]:.2f}"]) + "\n")

# ---------------------------------------------------------------- diagnostics
diag = dict(
    seed=SEED, n_paths=N_PATHS,
    bma_mean_growth_wk=round(math.exp(bma_mean_b) - 1, 5),
    blended_central_growth_wk=round(central_growth_wk, 5),
    L0_per_day=round(L0_point, 4), W_now_cases=round(W_now_c, 1),
    rho0=round(rho0, 5), rho_bar=FRAME["rho_bar"], W_now_deaths=round(W_now_d, 1),
    exposure_cases=[round(float(x), 4) for x in expo_c],
    exposure_deaths=[round(float(x), 4) for x in expo_d],
    median_new_cases=[int(np.median(wc_adj[:, k])) for k in range(4)],
    median_new_deaths=[int(np.median(wd_adj[:, k])) for k in range(4)],
    median_new_deaths_no_harm=[int(np.median(wd_no_harm[:, k])) for k in range(4)],
    median_cum_cases=[int(np.median(cum_c[:, k])) for k in range(4)],
    median_cum_deaths=[int(np.median(cum_d[:, k])) for k in range(4)],
    median_cum_deaths_no_harm=[int(np.median(cum_d_no_harm[:, k])) for k in range(4)],
    median_weekly_equiv_cases=[round(float(np.median(rate_c[:, k])) * 7, 1) for k in range(4)],
    median_weekly_equiv_deaths=[round(float(np.median(rate_d[:, k])) * 7, 1) for k in range(4)],
    median_death_case_ratio=[round(float(np.median(wd_adj[:, k] / np.maximum(wc_adj[:, k], 1))), 4)
                             for k in range(4)],
    mean_reporting_multiplier=[round(float(np.mean(mult[:, k] + add[:, k])), 4) for k in range(4)],
    p_harmon_by_k=[round(float((harm_on & (harm_wk <= k)).mean()), 4) for k in range(4)],
    turning_points_cases={f"+{k+1}": TP_C[k] for k in range(4)},
    turning_points_deaths={f"+{k+1}": TP_D[k] for k in range(4)},
    turning_points_deaths_no_harmon={f"+{k+1}": TP_D_NOHARM[k] for k in range(4)},
    turning_points_cases_rounded={f"+{k+1}": TP_C_R[k] for k in range(4)},
    turning_points_deaths_rounded={f"+{k+1}": TP_D_R[k] for k in range(4)},
    params=dict(W_BMA=W_BMA, W_EPIFORECASTS=W_EPIFORECASTS, W_PLATEAU=W_PLATEAU,
                EPIFORECASTS_GROWTH_WK=EPIFORECASTS_GROWTH_WK, EPIFORECASTS_SD_WK=EPIFORECASTS_SD_WK,
                PLATEAU_SD_WK=PLATEAU_SD_WK,
                CALIB_GROWTH_SHIFT_WK=CALIB_GROWTH_SHIFT_WK,
                GROWTH_SE_INFLATE=GROWTH_SE_INFLATE, GROWTH_RW_SD_DAY=GROWTH_RW_SD_DAY,
                P_REGIME_STEP=P_REGIME_STEP, REGIME_STEP_SD_WK=REGIME_STEP_SD_WK,
                P_CONTROL_EFFECT=P_CONTROL_EFFECT, CONTROL_EFFECT_WK=CONTROL_EFFECT_WK,
                P_RESURGENCE=P_RESURGENCE, RESURGENCE_WK=RESURGENCE_WK,
                PHARMA_GROWTH_EFFECT=PHARMA_GROWTH_EFFECT,
                LEVEL_LOG_SD=LEVEL_LOG_SD, SHARED_DAY_LOG_SD=SHARED_DAY_LOG_SD,
                ASCERT_DRIFT_SD_DAY=ASCERT_DRIFT_SD_DAY,
                P_STRIKE=P_STRIKE, STRIKE_LOSS_MEAN=STRIKE_LOSS_MEAN,
                P_STRIKE_PERSIST=P_STRIKE_PERSIST, STRIKE_CATCHUP=STRIKE_CATCHUP,
                P_BACKLOG=P_BACKLOG, P_HARMON_STEP=P_HARMON_STEP, HARMON_SIZE=HARMON_SIZE,
                RHO_DRIFT_MEAN=RHO_DRIFT_MEAN, RHO_DRIFT_SD=RHO_DRIFT_SD),
)
with open(os.path.join(CODE, "2026-11-17_all-forecast-full_sim.json"), "w") as f:
    json.dump(diag, f, indent=1)

print("BMA growth %/wk", round(100*diag['bma_mean_growth_wk'],3),
      "-> blended central %/wk", round(100*central_growth_wk, 3))
print("L0", round(L0_point,2), "/day  W_now cases", round(W_now_c,1), " deaths", round(W_now_d,1))
print("rho0", round(rho0,4), "rho_bar", FRAME["rho_bar"])
print("median new cases", diag["median_new_cases"], " weekly-equiv", diag["median_weekly_equiv_cases"])
print("median new deaths", diag["median_new_deaths"], " weekly-equiv", diag["median_weekly_equiv_deaths"])
print("median cum cases", diag["median_cum_cases"])
print("median cum deaths", diag["median_cum_deaths"])
print("death:case by horizon", diag["median_death_case_ratio"])
print("mean reporting multiplier", diag["mean_reporting_multiplier"])
print("P(harmonisation by +k)", diag["p_harmon_by_k"])
print("\nturning points cases:")
for k in range(4):
    print("  +%d" % (k+1), TP_C_R[k], " mu", round(TP_C[k]["mu"],4), "b", round(TP_C[k]["b"],3),
          "medrate/Wnow", round(TP_C[k]["median_rate_ratio"],3), "P(>now)", round(TP_C[k]["p_above_now"],2))
print("turning points deaths:")
for k in range(4):
    print("  +%d" % (k+1), TP_D_R[k], " mu", round(TP_D[k]["mu"],4), "b", round(TP_D[k]["b"],3),
          "medrate/Wnow", round(TP_D[k]["median_rate_ratio"],3), "P(>now)", round(TP_D[k]["p_above_now"],2))
print("\nwrote", outpath("numbers"))
print("wrote", outpath("turning_points"))
