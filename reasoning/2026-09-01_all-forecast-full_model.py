#!/usr/bin/env python3
"""
2026-09-01 combined five-deliverable BDBV forecast -- STEP 2: one shared Monte Carlo.

All five deliverables are drawn from the SAME simulated paths and the SAME
reporting-rate draws, so the Step-4 coherence relations hold structurally.

Inputs : reasoning/2026-09-01_all-forecast-full_fit.json  (series repair + NB trend fits)
Outputs: reasoning/2026-09-01_all-forecast-full_draws.json (all quantiles)
         reasoning/2026-09-01_all-forecast-full_frame.json (shared frame)
Seed   : 20260901
"""
import json, math, os
import numpy as np
from datetime import date, timedelta

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT = json.load(open(os.path.join(ROOT, "reasoning/2026-09-01_all-forecast-full_fit.json")))
RNG = np.random.default_rng(20260901)
N = 200_000

# ============================================================ SHARED FRAME
FORECAST_DATE = date(2026, 9, 1)
ANCHOR_DATE = date(2026, 8, 30)          # INSP SitRep n.108, reporting day 30 Aug 2026
CURRENT_WEEK_ENDING = date(2026, 8, 30)  # reporting week ends Sunday; 30 Aug is a Sunday
HORIZON_DATES = [date(2026, 9, 6), date(2026, 9, 13), date(2026, 9, 20), date(2026, 9, 27)]
DAYS = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]           # 7,14,21,28
assert DAYS == [7, 14, 21, 28]
assert all(h.weekday() == 6 for h in HORIZON_DATES + [ANCHOR_DATE])
AFFECTED = ["DRC", "Uganda"]
NEIGHBOURS = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
              "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

A_CASES = FIT["anchor_cases"]      # 6100
A_DEATHS = FIT["anchor_deaths"]    # 2950
UG_CASES, UG_DEATHS = 20, 2

# ============================================================ 1. TREND MIXTURE
# Window weights: the three short windows all agree on ~-10%/week and are corroborated
# by the death series and by falling laboratory positivity; the long window guards
# against reading a truncation artefact as a turn.
WIN_W = {"2026-07-13": 0.14, "2026-07-27": 0.20, "2026-08-03": 0.22,
         "2026-08-09": 0.22, "2026-08-16": 0.22}
wins = list(WIN_W)
wts = np.array([WIN_W[w] for w in wins]); wts /= wts.sum()
idx = RNG.choice(len(wins), size=N, p=wts)

alpha = np.empty(N); beta = np.empty(N); phi = np.empty(N)
for i, w in enumerate(wins):
    f = FIT["fits_cases"][w]
    m = idx == i
    n = int(m.sum())
    cov = np.array(f["cov"], float)
    cov = cov + np.diag([1e-6, 1e-10])
    draws = RNG.multivariate_normal([f["alpha"], f["beta"]], cov, size=n)
    alpha[m] = draws[:, 0]
    beta[m] = draws[:, 1]
    phi[m] = f["phi"]
phi = np.clip(phi, 6.0, 60.0)

# right-truncation slope correction: the last ~3 reporting days of the anchor week are
# still incomplete, which biases an OLS/NB slope over a 3-week window down by about
# 1.2%/week (see reasoning note); correct roughly half to three-quarters of it.
trunc_corr = RNG.normal(0.0015, 0.0010, N)
beta = beta + trunc_corr

# level uncertainty at the anchor (trailing-7d 73.7/day, model-average 73.1, trailing-14d 77.1)
alpha = alpha + RNG.normal(0.0, 0.040, N)

G_HAT = float(np.average([FIT["fits_cases"][w]["beta"] for w in wins], weights=wts) + 0.0015)

# damping of the fitted exponential: a 4-week straight extrapolation of a 3-week window
# over-shoots.  tau(t) = T (1 - e^{-t/T}); T = 42 d (six weeks).
T_DAMP = 42.0
tt = np.arange(0, 29, dtype=float)
TAU = T_DAMP * (1.0 - np.exp(-tt / T_DAMP))

# regime break (control gain or new-focus flare -- both have happened in this outbreak)
has_step = RNG.random(N) < 0.16
step_day = RNG.integers(5, 26, N)
step_size = RNG.normal(0.0, 0.030, N) * has_step     # per-day growth-rate step

# latent random walk on the log rate
sig_rw = 0.020
rw = np.cumsum(RNG.normal(0.0, sig_rw, size=(N, 28)), axis=1)
rw = np.concatenate([np.zeros((N, 1)), rw], axis=1)

# ascertainment drift -- reported only, NOT in the latent regime path used for 3.2.
# small positive tilt: laboratory positivity fell (Ituri 38-63% mid-July -> 14.7% on
# 25 Aug), alert volume roughly doubled since mid-July, 21 laboratories now testing.
d_asc = RNG.normal(0.0005, 0.0045, N)

# latent log daily rate, days 0..28
lat = alpha[:, None] + beta[:, None] * TAU[None, :] + rw
stepmat = np.clip(tt[None, :] - step_day[:, None], 0, None) * step_size[:, None]
lat = lat + stepmat
rep_log = lat + d_asc[:, None] * tt[None, :]

# ============================================================ 2. OBSERVATION LAYER
dow = FIT["dow"]
dow_fac = np.array([dow[str((ANCHOR_DATE + timedelta(days=int(t))).weekday())]
                    if str((ANCHOR_DATE + timedelta(days=int(t))).weekday()) in dow
                    else dow[(ANCHOR_DATE + timedelta(days=int(t))).weekday()]
                    for t in tt])
mu_rep = np.exp(np.clip(rep_log, -5, 9)) * dow_fac[None, :]
mu_rep_f = mu_rep[:, 1:]                                   # days 1..28

def nb_draw(mu, size):
    """Negative binomial with mean mu and dispersion `size` (var = mu + mu^2/size)."""
    p = size[:, None] / (size[:, None] + mu)
    return RNG.negative_binomial(size[:, None] * np.ones_like(mu), p)

cases_d = nb_draw(mu_rep_f, phi).astype(float)

# retrospective batch reconciliation / downward harmonisation, weekly
week_of = np.repeat(np.arange(4), 7)
base_wk = np.stack([mu_rep_f[:, week_of == k].sum(axis=1) for k in range(4)], axis=1)
up = (RNG.random((N, 4)) < 0.15) * np.exp(RNG.normal(math.log(0.13), 0.55, (N, 4)))
dn = (RNG.random((N, 4)) < 0.06) * np.exp(RNG.normal(math.log(0.055), 0.45, (N, 4)))
adj_wk = np.rint(base_wk * (up - dn))

wk_cases = np.stack([cases_d[:, week_of == k].sum(axis=1) for k in range(4)], axis=1) + adj_wk
wk_cases = np.clip(wk_cases, 0, None)

# ---- deaths: incident death:case ratio applied to the reported case rate lagged 3 days.
# ~60% of confirmed deaths ARE the detection event (community deaths confirmed by
# post-mortem swab: 171 of 270 in the week to 30 Aug), so the lag is short.
cfr_inc = np.clip(RNG.normal(0.510, 0.045, N), 0.40, 0.66)
cfr_rw = np.cumsum(RNG.normal(0.0, 0.005, size=(N, 28)), axis=1)
cfr_path = cfr_inc[:, None] * np.exp(cfr_rw)
cfr_path = np.clip(cfr_path, 0.33, 0.72)

SERIES = FIT["daily_series"]
obs_daily = []
for k in range(1, 5):
    d0 = (ANCHOR_DATE - timedelta(days=k)).isoformat()
    d1 = (ANCHOR_DATE - timedelta(days=k - 1)).isoformat()
    obs_daily.append(SERIES[d1]["cases"] - SERIES[d0]["cases"])   # k=1 -> 30 Aug, etc.
obs_daily = obs_daily[::-1]     # [27,28,29,30 Aug] = [69, 82, 96, 59]
OBS_SMOOTH = float(np.mean(obs_daily[-3:]))   # 28-30 Aug mean, 79.0/day

mu_lag = np.empty_like(mu_rep_f)
for j in range(28):
    src = j - 3
    if src >= 0:
        mu_lag[:, j] = mu_rep_f[:, src]
    else:
        mu_lag[:, j] = OBS_SMOOTH
mu_deaths = mu_lag * cfr_path
phi_d = np.clip(phi * 1.3, 8.0, 80.0)
deaths_d = nb_draw(mu_deaths, phi_d).astype(float)
base_wk_d = np.stack([mu_deaths[:, week_of == k].sum(axis=1) for k in range(4)], axis=1)
adj_wk_d = np.rint(base_wk_d * (up - dn))       # same reconciliation events as cases
wk_deaths = np.clip(np.stack([deaths_d[:, week_of == k].sum(axis=1) for k in range(4)],
                             axis=1) + adj_wk_d, 0, None)

cum_cases = A_CASES + np.cumsum(wk_cases, axis=1)
cum_deaths = A_DEATHS + np.cumsum(wk_deaths, axis=1)

# ============================================================ 3. UNDERREPORTING (3.4)
# --- DRC cases.  Authoritative in-repo anchor: WHO IHR Emergency Committee 2nd meeting
# report (28 Aug 2026, data to 12 Aug): "true size of the epidemic is 3 to 4 times larger
# than reflected by surveillance data" -> r_C in [0.25, 0.333].  Africa CDC (Yap Boum,
# 21 Aug): only 30-40% of cases detected -> [0.30, 0.40].  Since 12 Aug the ascertainment
# signals have improved (positivity down, alerts up, 21 laboratories), so the prior is
# centred slightly above the IHR-EC midpoint.
rC_raw = np.exp(RNG.normal(math.log(0.305), 0.30, N))
# --- DRC deaths: community-death arithmetic.  r_D = a_c / (a_c(1-s) + s).
s_comm = np.clip(RNG.normal(FIT["community_death_share_7d"] * 0.5
                            + FIT["community_death_share_14d"] * 0.5, 0.030, N), 0.45, 0.75)
# alert capture = P(an EVD community death raises a death alert at all).  Beta(8,4),
# mean 0.667: health-service use is down >40% in transmission areas, burial refusals are
# documented in nine health zones, and WHO states some affected areas remain outside
# government control with insecurity limiting surveillance.
alert_capture = RNG.beta(9, 5, N)                     # mean 0.643
swab_yield = np.clip(RNG.normal(0.624, 0.070, N), 0.25, 0.88)   # Ituri death alerts 18-21 Aug
a_c = alert_capture * swab_yield
rD_raw = a_c / (a_c * (1 - s_comm) + s_comm)
rD_raw = np.clip(rD_raw, 0.20, 0.97)

# --- joint reweighting by the requirement that the implied TRUE CFR is plausible for BDBV
# (25-51% historical range: BMC Infect Dis systematic scoping review 9 July 2026;
#  CDC MMWR 11 June 2026 cites 25-50%), with an uplift for very poor care access.
rep_cfr = A_DEATHS / A_CASES                          # 0.4836
true_cfr = rep_cfr * rC_raw / rD_raw
lp = -0.5 * ((np.log(true_cfr) - math.log(0.345)) / 0.30) ** 2
lp = np.where((true_cfr > 0.18) & (true_cfr < 0.62), lp, -1e9)
w = np.exp(lp - lp.max()); w /= w.sum()
sel = RNG.choice(N, size=N, p=w)
rC = rC_raw[sel]; rD = rD_raw[sel]
true_cfr_post = rep_cfr * rC / rD

# --- Uganda.  WHO weekly external situation report 12 (data to 2 Aug 2026, in-repo):
# 20 confirmed cases + 1 PROBABLE case, 2 confirmed deaths + 1 PROBABLE death
# (21 total cases, 3 total deaths).  So true cases >= 21 and true deaths >= 3 already
# on the official record; hidden chains add to that.
H_ug = RNG.gamma(1.1, 1.7, N)                      # further hidden cases beyond the probable
rC_ug = 20.0 / (21.0 + H_ug)
cfr_ug_true = np.clip(RNG.normal(0.26, 0.09, N), 0.05, 0.60)
rD_ug = 2.0 / (3.0 + H_ug * cfr_ug_true)
rC_ug = np.clip(rC_ug, 0.30, 0.952)
rD_ug = np.clip(rD_ug, 0.20, 0.667)

# ============================================================ 4. LATE REPORTING (3.5)
# rho_0 = share of the cohort week's EVENTUAL reports already published.  The whole
# week to 30 Aug is published (SitRep n.108 covers reporting day 30 Aug), so the only
# recoverable delay is retrospective reconciliation and laboratory catch-up -- much
# smaller than in rounds where the 7th day was still missing.
# The cohort is the OCCURRENCE week (cases that truly became cases in the week to
# 30 Aug), not the publication week -- the only reading under which "that week's TRUE
# cases" is meaningful.  rho_0 therefore also absorbs onset-to-confirmation delay, not
# just publication completeness.
rho0_c = np.clip(RNG.normal(0.780, 0.080, N), 0.45, 0.975)
rho0_d = np.clip(RNG.normal(0.755, 0.090, N), 0.40, 0.975)
resid_c = RNG.beta(2, 60, N)                     # never-closing residual of the cohort
resid_d = RNG.beta(2, 55, N)
rho_inf_c = np.clip(1.0 - resid_c, rho0_c + 0.005, 1.0)
rho_inf_d = np.clip(1.0 - resid_d, rho0_d + 0.005, 1.0)
h_c = np.clip(RNG.normal(0.55, 0.12, N), 0.15, 0.90)   # weekly catch-up hazard, cases
h_d = np.clip(RNG.normal(0.48, 0.12, N), 0.12, 0.88)   # deaths drag (post-mortem swabs)

def rho_path(rho0, rho_inf, h):
    out = [rho0]
    cur = rho0
    for _ in range(4):
        cur = cur + h * (rho_inf - cur)
        out.append(cur)
    return out

RHO_C = rho_path(rho0_c, rho_inf_c, h_c)
RHO_D = rho_path(rho0_d, rho_inf_d, h_d)

rho0_c_ug = np.clip(RNG.normal(0.900, 0.055, N), 0.62, 0.985)
rho0_d_ug = np.clip(RNG.normal(0.875, 0.065, N), 0.58, 0.985)
RHO_C_UG = rho_path(rho0_c_ug, np.clip(1 - RNG.beta(2, 80, N), rho0_c_ug + 0.004, 1.0),
                    np.clip(RNG.normal(0.62, 0.12, N), 0.2, 0.92))
RHO_D_UG = rho_path(rho0_d_ug, np.clip(1 - RNG.beta(2, 75, N), rho0_d_ug + 0.004, 1.0),
                    np.clip(RNG.normal(0.58, 0.12, N), 0.2, 0.92))

# ============================================================ 5. TURNING POINTS (3.2)
# Regimes are classified on the LATENT transmission path (day-of-week factors, NB noise,
# batch reconciliation and ascertainment drift removed) -- the deliverable asks to
# separate reporting artefacts from real turns.
lat_wk = np.stack([np.exp(lat[:, 1:][:, week_of == k]).sum(axis=1) for k in range(4)], axis=1)
W_now = 7.0 * np.exp(alpha + RNG.normal(0.0, 0.040, N))
x_c = np.log(lat_wk / W_now[:, None])

lat_d = np.empty_like(mu_rep_f)
lat_rate = np.exp(np.clip(lat[:, 1:], -5, 9))
back = np.exp(alpha)[:, None] * np.exp(beta[:, None] * np.array([[-3.0, -2.0, -1.0]]))
for j in range(28):
    src = j - 3
    lat_d[:, j] = lat_rate[:, src] if src >= 0 else back[:, 3 + src]
lat_d = lat_d * cfr_path
lat_dwk = np.stack([lat_d[:, week_of == k].sum(axis=1) for k in range(4)], axis=1)
D_now = 7.0 * np.exp(alpha + RNG.normal(0.0, 0.040, N)) * cfr_inc
x_d = np.log(lat_dwk / D_now[:, None])

MU_K = np.array([G_HAT * T_DAMP * (1 - math.exp(-d / T_DAMP)) for d in DAYS])
DELTA = math.log(1.15)
UP = math.log(1.05)

FLOOR = 0.010     # calibration floor: no regime is ruled out (unmodelled discontinuities)

def regimes(x, floor=FLOOR):
    ct = np.abs(x - MU_K[None, :]) <= DELTA
    re = (~ct) & (x >= UP)
    pd_ = (~ct) & (~re) & (x <= MU_K[None, :] - DELTA)
    pl = (~ct) & (~re) & (~pd_)
    raw = dict(continued_trend=ct.mean(axis=0), reacceleration=re.mean(axis=0),
               peak_decline=pd_.mean(axis=0), plateau=pl.mean(axis=0))
    # floor every regime, take the mass out of continued_trend, renormalise
    out = {}
    for k in ("reacceleration", "peak_decline", "plateau"):
        out[k] = np.maximum(raw[k], floor)
    out["continued_trend"] = np.maximum(
        1.0 - (out["reacceleration"] + out["peak_decline"] + out["plateau"]), floor)
    tot = sum(out.values())
    return {k: v / tot for k, v in out.items()}

REG_C = regimes(x_c)
REG_D = regimes(x_d)
# deaths are the case path lagged 3 days plus a slow CFR drift, so |x_d| < |x_c|;
# enforce the required ordering (death regime change <= case regime change) explicitly.
for k in range(4):
    asc_c = 1.0 - REG_C["continued_trend"][k]
    asc_d = 1.0 - REG_D["continued_trend"][k]
    if asc_d > asc_c - 0.005:
        target = max(asc_c - 0.010, 3 * FLOOR)
        sc = target / asc_d
        for e in ("reacceleration", "peak_decline", "plateau"):
            REG_D[e][k] = max(REG_D[e][k] * sc, FLOOR)
        REG_D["continued_trend"][k] = 1.0 - (REG_D["reacceleration"][k]
                                             + REG_D["peak_decline"][k] + REG_D["plateau"][k])

# ============================================================ 6. SPILLOVER (3.3)
# Method after Chamla et al., Lancet Infect Dis 2026 (structure only, no numeric output
# of that study is used): daily Poisson importation hazard proportional to DRC infectious
# prevalence x per-neighbour corridor weight x control/preparedness.
# Total calibration: ZERO land-border exportations to any of the nine in the whole
# outbreak.  Exposure = 6,100 / 516 = 11.8 current-week equivalents -> Jeffreys
# Gamma(0.5, 11.8) posterior on the combined weekly hazard, then uplifted because the
# outbreak has since reached the northern frontier (Haut-Uele, Bas-Uele) and damped
# because national incidence is now falling.
EXPOSURE_WEEKS = A_CASES / (FIT["weekly_cases"][-1][1])
JEFF_SHAPE, JEFF_SCALE = 0.5, 1.0 / EXPOSURE_WEEKS
UPLIFT = 6.5          # frontier reach (Haut-Uele since late June, Bas-Uele since 1 Aug)
LAMBDA_28 = 0.275     # combined 28-day hazard actually used (see reasoning note)

W_NB = {"South Sudan": 0.440, "Rwanda": 0.125, "Central African Republic": 0.115,
        "Republic of the Congo": 0.100, "Burundi": 0.060, "Kenya": 0.060,
        "Tanzania": 0.050, "Zambia": 0.028, "Angola": 0.022}
assert abs(sum(W_NB.values()) - 1.0) < 1e-9
# controlled reproduction number after an importation, from the BVD-specific readiness
# scores in the 2nd IHR EC report (28 Aug 2026) plus the medRxiv readiness-gap ranking.
RC_NB = {"Central African Republic": 0.90, "South Sudan": 0.80, "Burundi": 0.65,
         "Republic of the Congo": 0.60, "Tanzania": 0.50, "Angola": 0.45,
         "Zambia": 0.40, "Kenya": 0.30, "Rwanda": 0.25}
K_DISP = 0.18          # Althaus, Lancet Infect Dis 2015

# hazard time profile follows simulated true prevalence (reported/r_C, 10-day trailing)
prev = np.exp(np.clip(lat[:, 1:], -5, 9))
prev_wk = np.stack([prev[:, week_of == k].mean(axis=1) for k in range(4)], axis=1)
prev_wk = prev_wk / np.exp(alpha)[:, None]
prof = prev_wk.mean(axis=0)
prof = prof / prof.sum()
CUMPROF = np.cumsum(prof)

def p_onward(rc):
    return 1.0 - (1.0 + rc / K_DISP) ** (-K_DISP)

# delay: an importation on day u produces a CONFIRMED secondary case by day D only if
# the first offspring infection + a detection delay lands inside the window.
from scipy.stats import gamma as _gam
TG, SDG = FIT["Tg"], FIT["sd_g"]
shape_g = (TG / SDG) ** 2
scale_g = SDG ** 2 / TG
DET_DELAY = 1.0        # the event is "an onward generation OCCURS by +k", so only a
                       # nominal allowance is applied (not a full confirmation delay)

def frac_local(rc, D):
    """Fraction of the 0..D importation hazard that can yield a confirmed onward case by D."""
    m = max(rc / p_onward(rc), 1.0)      # expected offspring given >=1
    us = np.linspace(0.0, D, 200)
    avail = np.clip(D - us - DET_DELAY, 0, None)
    F = _gam.cdf(avail, shape_g, scale=scale_g)
    first = 1.0 - (1.0 - F) ** m
    wgt = np.interp(us, [0, 7, 14, 21, 28], np.concatenate([[0.0], np.cumsum(prof)]))
    dens = np.gradient(wgt, us)
    dens = np.clip(dens, 0, None)
    if dens.sum() == 0:
        return 0.0
    return float(np.trapezoid(first * dens, us) / np.trapezoid(dens, us))

SPREAD = {}
for nb in NEIGHBOURS:
    lam_tot = LAMBDA_28 * W_NB[nb]
    imp = [1.0 - math.exp(-lam_tot * CUMPROF[k]) for k in range(4)]
    po = p_onward(RC_NB[nb])
    loc = []
    for k in range(4):
        fl = frac_local(RC_NB[nb], DAYS[k])
        loc.append(1.0 - math.exp(-lam_tot * CUMPROF[k] * po * fl))
    SPREAD[nb] = dict(imported=imp, local=loc)

ANY_IMP = [1.0 - np.prod([1.0 - SPREAD[nb]["imported"][k] for nb in NEIGHBOURS])
           for k in range(4)]
ANY_LOC = [1.0 - np.prod([1.0 - SPREAD[nb]["local"][k] for nb in NEIGHBOURS])
           for k in range(4)]

# ---- Uganda re-importation (Uganda is INSIDE the affected set, so this does not appear
# in the spread CSV; it drives Uganda's numbers upside and its reacceleration probability)
WEEKS_ZERO = (ANCHOR_DATE - date(2026, 6, 21)).days / 7.0
UG_UPLIFT = 1.30      # Mutwanga (Mpondwe corridor, 1,047 daily passengers) affected 21 Aug,
                      # damped because DRC incidence is now falling and Uganda keeps
                      # screening at 31 entry points
ug_scale = UG_UPLIFT / WEEKS_ZERO
ug_lam = RNG.gamma(0.5, ug_scale, N)                       # per week
ug_imp_cum = [1.0 - float(np.mean(np.exp(-ug_lam * (d / 7.0)))) for d in DAYS]

# ---- Uganda numbers: explicit branching process from re-importations.
# Every re-imported case is a confirmed case (Uganda confirms and announces immediately,
# as it did for all 20 cases in May-June); offspring per Althaus NB(Rc, k=0.18);
# generation interval gamma(15.3, 9.3); confirmation delay 3 d; onset-to-death 9 d.
MAXI = 3
ug_case_t = [[] for _ in range(MAXI + 1)]      # confirmation times per path (ragged -> arrays)
n_imp = np.minimum(RNG.poisson(ug_lam * 4.0), MAXI)
ug_new_c = np.zeros((N, 4)); ug_new_d = np.zeros((N, 4))
ug_ct = np.full((N, 12), np.inf)      # confirmation times of up to 12 cases per path
ug_dt = np.full((N, 12), np.inf)      # death times (inf = survives / no case)
slot = np.zeros(N, dtype=int)
rc_ug_p = np.clip(RNG.normal(0.55, 0.20, N), 0.02, 1.6)
cfr_u = np.clip(RNG.normal(0.22, 0.10, N), 0.02, 0.65)

def _place(rows, times):
    """record a confirmation (and possible death) at `times` for the given path rows"""
    if len(rows) == 0:
        return
    s = slot[rows]
    ok = s < 12
    rows, times, s = rows[ok], times[ok], s[ok]
    ug_ct[rows, s] = times
    died = RNG.random(len(rows)) < cfr_u[rows]
    dtim = times + 6.3 + RNG.normal(0, 3.0, len(rows))   # onset-to-death 9.3 d,
    #                                                      confirmation already at onset+3
    ug_dt[rows, s] = np.where(died, dtim, np.inf)
    slot[rows] = s + 1

for m in range(1, MAXI + 1):
    rows = np.where(n_imp >= m)[0]
    if len(rows) == 0:
        continue
    t0 = RNG.uniform(0, 28, len(rows)) + 3.0     # importation + confirmation delay
    _place(rows, t0)
    # generation 1
    off = RNG.negative_binomial(K_DISP, K_DISP / (K_DISP + rc_ug_p[rows]))
    off = np.minimum(off, 4)
    for j in range(1, 5):
        r2 = rows[off >= j]
        if len(r2) == 0:
            continue
        t1 = t0[off >= j] + RNG.gamma(shape_g, scale_g, len(r2)) + 3.0
        _place(r2, t1)
        # generation 2 (one offspring at most, keeps the tail honest without exploding)
        off2 = RNG.negative_binomial(K_DISP, K_DISP / (K_DISP + rc_ug_p[r2]))
        r3 = r2[off2 >= 1]
        if len(r3):
            t2 = t1[off2 >= 1] + RNG.gamma(shape_g, scale_g, len(r3)) + 3.0
            _place(r3, t2)

for k, D in enumerate(DAYS):
    cum_c = (ug_ct <= D).sum(axis=1)
    cum_d = (ug_dt <= D).sum(axis=1)
    prev_c = (ug_ct <= (DAYS[k - 1] if k else 0)).sum(axis=1)
    prev_d = (ug_dt <= (DAYS[k - 1] if k else 0)).sum(axis=1)
    ug_new_c[:, k] = cum_c - prev_c
    ug_new_d[:, k] = cum_d - prev_d
ug_cum_c = UG_CASES + np.cumsum(ug_new_c, axis=1)
ug_cum_d = UG_DEATHS + np.cumsum(ug_new_d, axis=1)

# ---- Uganda turning points.  Uganda's incidence is zero, so `reacceleration` is
# "renewed transmission is running at +k" (a confirmed case inside the 14 days ending at
# +k -- one generation interval), `plateau` is "a cluster appeared and had ended by +k"
# (the spec's up-then-down rule) and `peak_decline` is definitionally unreachable from
# zero and sits at the interior floor.
ug_active = np.zeros((N, 4)); ug_ended = np.zeros((N, 4))
ug_active_d = np.zeros((N, 4)); ug_ended_d = np.zeros((N, 4))
for k, D in enumerate(DAYS):
    lo = max(D - 14.0, 0.0)
    rec = ((ug_ct > lo) & (ug_ct <= D)).any(axis=1)
    ever = (ug_ct <= D).any(axis=1)
    ug_active[:, k] = rec
    ug_ended[:, k] = ever & (~rec)
    recd = ((ug_dt > lo) & (ug_dt <= D)).any(axis=1)
    everd = (ug_dt <= D).any(axis=1)
    ug_active_d[:, k] = recd
    ug_ended_d[:, k] = everd & (~recd)

def ug_reg(active, ended, pdfloor):
    out = dict(reacceleration=np.maximum(active.mean(axis=0), FLOOR),
               plateau=np.maximum(ended.mean(axis=0), FLOOR),
               peak_decline=np.full(4, pdfloor))
    out["continued_trend"] = 1.0 - (out["reacceleration"] + out["plateau"] + out["peak_decline"])
    return out

UG_REG_C = ug_reg(ug_active, ug_ended, 0.010)
UG_REG_D = ug_reg(ug_active_d, ug_ended_d, 0.010)
for k in range(4):
    asc_c = 1.0 - UG_REG_C["continued_trend"][k]
    asc_d = 1.0 - UG_REG_D["continued_trend"][k]
    if asc_d > asc_c - 0.005:
        sc = max(asc_c - 0.010, 3 * FLOOR) / asc_d
        for e in ("reacceleration", "peak_decline", "plateau"):
            UG_REG_D[e][k] = max(UG_REG_D[e][k] * sc, FLOOR)
        UG_REG_D["continued_trend"][k] = 1.0 - (UG_REG_D["reacceleration"][k]
                                                + UG_REG_D["peak_decline"][k]
                                                + UG_REG_D["plateau"][k])

# ============================================================ 7. QUANTILES
QS = [5, 25, 50, 75, 95]
def q(a):
    v = np.percentile(a, QS)
    return dict(lo90=float(v[0]), lo50=float(v[1]), median=float(v[2]),
                hi50=float(v[3]), hi90=float(v[4]))

OUT = dict(
    frame=dict(forecast_date=FORECAST_DATE.isoformat(), anchor_date=ANCHOR_DATE.isoformat(),
               current_week_ending=CURRENT_WEEK_ENDING.isoformat(),
               horizon_dates=[h.isoformat() for h in HORIZON_DATES], days=DAYS,
               affected=AFFECTED, neighbours=NEIGHBOURS,
               anchor=dict(DRC=dict(cases=A_CASES, deaths=A_DEATHS),
                           Uganda=dict(cases=UG_CASES, deaths=UG_DEATHS)),
               g_hat_per_day=G_HAT, g_hat_per_week=math.exp(G_HAT * 7) - 1,
               Rt_hat=float((1 + G_HAT * TG / ((TG / SDG) ** 2)) ** ((TG / SDG) ** 2)),
               exposure_weeks=EXPOSURE_WEEKS, lambda28=LAMBDA_28,
               mu_k=[float(m) for m in MU_K]),
    numbers=dict(
        DRC=dict(cases_new=[q(wk_cases[:, k]) for k in range(4)],
                 cases_cum=[q(cum_cases[:, k]) for k in range(4)],
                 deaths_new=[q(wk_deaths[:, k]) for k in range(4)],
                 deaths_cum=[q(cum_deaths[:, k]) for k in range(4)]),
        Uganda=dict(cases_new=[q(ug_new_c[:, k]) for k in range(4)],
                    cases_cum=[q(ug_cum_c[:, k]) for k in range(4)],
                    deaths_new=[q(ug_new_d[:, k]) for k in range(4)],
                    deaths_cum=[q(ug_cum_d[:, k]) for k in range(4)])),
    turning=dict(DRC=dict(cases={k: [float(x) for x in v] for k, v in REG_C.items()},
                          deaths={k: [float(x) for x in v] for k, v in REG_D.items()}),
                 Uganda=dict(cases={k: [float(x) for x in v] for k, v in UG_REG_C.items()},
                             deaths={k: [float(x) for x in v] for k, v in UG_REG_D.items()})),
    spread=dict(per_neighbour={nb: SPREAD[nb] for nb in NEIGHBOURS},
                any_imported=[float(x) for x in ANY_IMP],
                any_local=[float(x) for x in ANY_LOC],
                uganda_reimport_cum=ug_imp_cum),
    underreporting=dict(
        DRC=dict(cases=dict(rate=q(rC), under=q(1 - rC), factor=q(1.0 / rC)),
                 deaths=dict(rate=q(rD), under=q(1 - rD), factor=q(1.0 / rD))),
        Uganda=dict(cases=dict(rate=q(rC_ug), under=q(1 - rC_ug), factor=q(1.0 / rC_ug)),
                    deaths=dict(rate=q(rD_ug), under=q(1 - rD_ug), factor=q(1.0 / rD_ug))),
        implied=dict(true_cfr=q(true_cfr_post),
                     true_cases=q(A_CASES / rC), true_deaths=q(A_DEATHS / rD))),
    late=dict(),
)

def late_block(rho, r):
    unrep = 1.0 - rho[0] * r
    lates = [(rho[k + 1] - rho[k]) * r for k in range(4)]
    stills = [1.0 - rho[k + 1] * r for k in range(4)]
    return dict(unreported_this_week=q(np.clip(unrep, 0, 1)),
                late=[q(np.clip(l, 0, 1)) for l in lates],
                still=[q(np.clip(s, 0, 1)) for s in stills],
                med_unrep=float(np.median(unrep)),
                med_late=[float(np.median(l)) for l in lates],
                med_still=[float(np.median(s)) for s in stills])

OUT["late"]["DRC"] = dict(cases=late_block(RHO_C, rC), deaths=late_block(RHO_D, rD))
OUT["late"]["Uganda"] = dict(cases=late_block(RHO_C_UG, rC_ug),
                             deaths=late_block(RHO_D_UG, rD_ug))

with open(os.path.join(ROOT, "reasoning/2026-09-01_all-forecast-full_draws.json"), "w") as fh:
    json.dump(OUT, fh, indent=1)
with open(os.path.join(ROOT, "reasoning/2026-09-01_all-forecast-full_frame.json"), "w") as fh:
    json.dump(OUT["frame"], fh, indent=1)

# ============================================================ 8. REPORT
f = OUT["frame"]
print("frame: forecast %s anchor %s  DRC %d/%d  g_hat %+0.2f%%/wk  Rt %.3f"
      % (f["forecast_date"], f["anchor_date"], A_CASES, A_DEATHS,
         100 * f["g_hat_per_week"], f["Rt_hat"]))
print("mu_k (current-regime log change):", [round(m, 4) for m in f["mu_k"]])
print("\nDRC weekly-new cases   :", [round(OUT['numbers']['DRC']['cases_new'][k]['median']) for k in range(4)])
print("DRC cumulative cases   :", [round(OUT['numbers']['DRC']['cases_cum'][k]['median']) for k in range(4)])
print("DRC weekly-new deaths  :", [round(OUT['numbers']['DRC']['deaths_new'][k]['median']) for k in range(4)])
print("DRC cumulative deaths  :", [round(OUT['numbers']['DRC']['deaths_cum'][k]['median']) for k in range(4)])
print("Uganda cum cases q     :", OUT['numbers']['Uganda']['cases_cum'][3])
print("Uganda cum deaths q    :", OUT['numbers']['Uganda']['deaths_cum'][3])
print("\nDRC case regimes:")
for k, v in REG_C.items(): print("   %-20s" % k, [round(float(x), 3) for x in v])
print("DRC death regimes:")
for k, v in REG_D.items(): print("   %-20s" % k, [round(float(x), 3) for x in v])
print("UG case regimes:")
for k, v in UG_REG_C.items(): print("   %-20s" % k, [round(float(x), 3) for x in v])
print("\nspillover imported +4:", {nb: round(SPREAD[nb]['imported'][3], 4) for nb in NEIGHBOURS})
print("spillover local    +4:", {nb: round(SPREAD[nb]['local'][3], 4) for nb in NEIGHBOURS})
print("ANY imported:", [round(x, 4) for x in ANY_IMP], " ANY local:", [round(x, 4) for x in ANY_LOC])
print("Uganda re-import cum:", [round(x, 4) for x in ug_imp_cum])
print("\nunderreporting DRC cases ", {k: round(v, 3) for k, v in OUT['underreporting']['DRC']['cases']['rate'].items()})
print("underreporting DRC deaths", {k: round(v, 3) for k, v in OUT['underreporting']['DRC']['deaths']['rate'].items()})
print("underreporting UG  cases ", {k: round(v, 3) for k, v in OUT['underreporting']['Uganda']['cases']['rate'].items()})
print("underreporting UG  deaths", {k: round(v, 3) for k, v in OUT['underreporting']['Uganda']['deaths']['rate'].items()})
print("implied true CFR", {k: round(v, 3) for k, v in OUT['underreporting']['implied']['true_cfr'].items()})
print("implied true cases", {k: round(v) for k, v in OUT['underreporting']['implied']['true_cases'].items()})
print("\nlate DRC cases unrep %.3f  late %s  still %s"
      % (OUT['late']['DRC']['cases']['med_unrep'],
         [round(x, 3) for x in OUT['late']['DRC']['cases']['med_late']],
         [round(x, 3) for x in OUT['late']['DRC']['cases']['med_still']]))
print("late DRC deaths unrep %.3f  late %s  still %s"
      % (OUT['late']['DRC']['deaths']['med_unrep'],
         [round(x, 3) for x in OUT['late']['DRC']['deaths']['med_late']],
         [round(x, 3) for x in OUT['late']['DRC']['deaths']['med_still']]))
print("late UG cases unrep %.3f still4 %.3f | UG deaths unrep %.3f still4 %.3f"
      % (OUT['late']['Uganda']['cases']['med_unrep'], OUT['late']['Uganda']['cases']['med_still'][3],
         OUT['late']['Uganda']['deaths']['med_unrep'], OUT['late']['Uganda']['deaths']['med_still'][3]))

print("\nUganda weekly-new cases q:", [OUT['numbers']['Uganda']['cases_new'][k] for k in range(4)])
print("Uganda cum cases  all  :", [OUT['numbers']['Uganda']['cases_cum'][k]['hi90'] for k in range(4)])
print("Uganda cum deaths all  :", [OUT['numbers']['Uganda']['deaths_cum'][k]['hi90'] for k in range(4)])
print("P(>=1 UG case by +k) :", [float((ug_cum_c[:,k]>UG_CASES).mean()) for k in range(4)])
print("P(>=1 UG death by +k):", [float((ug_cum_d[:,k]>UG_DEATHS).mean()) for k in range(4)])
print("UG death regimes:", {k:[round(float(x),3) for x in v] for k,v in UG_REG_D.items()})
print("DRC cases +1 q:", OUT['numbers']['DRC']['cases_new'][0])
print("DRC cum cases +4 q:", OUT['numbers']['DRC']['cases_cum'][3])
print("DRC cum deaths +4 q:", OUT['numbers']['DRC']['deaths_cum'][3])
print("implied cum CFR path:", [round(OUT['numbers']['DRC']['deaths_cum'][k]['median']/OUT['numbers']['DRC']['cases_cum'][k]['median'],4) for k in range(4)])
print("implied inc CFR path:", [round(OUT['numbers']['DRC']['deaths_new'][k]['median']/OUT['numbers']['DRC']['cases_new'][k]['median'],4) for k in range(4)])

