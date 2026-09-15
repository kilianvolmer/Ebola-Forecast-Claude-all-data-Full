#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease — combined five-deliverable forecast, forecast_date 2026-09-15.

STEP 2 of 3: ONE shared Monte Carlo (200,000 paths) from which all five deliverables are
drawn, so the Step-4 coherence relations hold structurally rather than by hand-adjustment:

  3.1 numbers              reported weekly-new / cumulative confirmed cases and deaths
  3.2 turning points       regimes classified on the LATENT transmission path
  3.3 spillover            Poisson importation hazard  ∝ simulated latent prevalence / r_C
  3.4 underreporting       joint (r_C, r_D) reweighted by a BDBV true-CFR prior
  3.5 late reporting       reporting-triangle rho_k applied to the SAME r draws as 3.4

Method / parameter sources (web — method and parameter only, no outbreak figures):
  Wallinga & Lipsitch, Proc R Soc B 274:599 (2007)   growth -> R with gamma generation interval
      https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754
  WHO Ebola Response Team, NEJM 371:1481 (2014)      serial interval 15.3 d (sd 9.3)
      https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
  Nash et al., Lancet Infect Dis (7 Aug 2024)        pooled SI 15.4 d, incubation 8.5 d,
      onset-to-death 9.3 d   https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract
  Lloyd-Smith et al., Nature 438:355 (2005)          NB offspring law; P(no onward case)
      = (1+R/k)^-k          https://www.nature.com/articles/nature04153
  Althaus, Lancet Infect Dis 15:507 (2015)           EVD offspring dispersion k = 0.18 (0.10-0.26)
      https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext
  Kucharski et al., Emerg Infect Dis 21(8) 2015      branching-process outbreak risk after an
      EVD introduction      https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article
  Höhle & an der Heiden, Biometrics 70:993 (2014)    Bayesian nowcasting of the reporting
      triangle under right truncation (rho_k structure)
      https://academic.oup.com/biometrics/article-abstract/70/4/993/7419962

Writes reasoning/2026-09-15_all-forecast-full_draws.json and ..._frame.json
"""
import json, math, os, datetime as dt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIT = json.load(open(os.path.join(ROOT, "reasoning", "2026-09-15_all-forecast-full_fit.json")))

RNG = np.random.default_rng(20260915)
N = 200_000

# ----------------------------------------------------------------- shared frame (Step 2)
FORECAST_DATE = dt.date(2026, 9, 15)
ANCHOR_DATE = dt.date(2026, 9, 12)
CURRENT_WEEK_ENDING = dt.date(2026, 9, 13)
HORIZON_DATES = [dt.date(2026, 9, 20), dt.date(2026, 9, 27), dt.date(2026, 10, 4), dt.date(2026, 10, 11)]
DAYS = [(h - ANCHOR_DATE).days for h in HORIZON_DATES]          # 8, 15, 22, 29
assert all(h.weekday() == 6 for h in HORIZON_DATES + [CURRENT_WEEK_ENDING])
assert DAYS == [8, 15, 22, 29]

AFFECTED = ["DRC", "Uganda"]
NEIGHBOURS = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
              "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
ANCHOR = {"DRC": dict(cases=FIT["anchor"]["DRC"]["cases"], deaths=FIT["anchor"]["DRC"]["deaths"]),
          "Uganda": dict(cases=20, deaths=2)}

DOW = np.array(FIT["dow_shrunk"])                # Mon..Sun
BMA = FIT["bma"]
TG_MEAN, TG_SD, KAPPA = FIT["tg"]["mean"], FIT["tg"]["sd"], FIT["tg"]["kappa"]
NDAYS = DAYS[-1]

# ----------------------------------------------------------------- 1. latent + reported DRC path
keys = list(BMA.keys())
wts = np.array([BMA[k] for k in keys])
pick = RNG.choice(len(keys), size=N, p=wts / wts.sum())

a_draw = np.empty(N); b_draw = np.empty(N); phi_draw = np.empty(N)
for i, k in enumerate(keys):
    f = FIT["fits"][f"{k}|cases"]
    m = pick == i
    n = int(m.sum())
    if n == 0:
        continue
    cov = np.array([[f["se_a"] ** 2, f["cov_ab"]], [f["cov_ab"], f["se_b"] ** 2]])
    d = RNG.multivariate_normal([f["a"], f["b"]], cov, size=n)
    a_draw[m] = d[:, 0]; b_draw[m] = d[:, 1]; phi_draw[m] = f["phi"]

# Level uncertainty beyond the within-window standard error.  Widened relative to the fitted
# se because the cohort week ending 2026-09-13 is right-truncated (only six of its seven days
# are published at the anchor) and ~22% of that cohort's eventual reports are still to arrive
# (§9) — the explicit Step-4 late-reporting -> numbers channel.
EPS_LEVEL = 0.055
a_draw = a_draw + RNG.normal(0.0, EPS_LEVEL, N)
b_draw = b_draw + RNG.normal(FIT["trunc_corr"]["mean"], FIT["trunc_corr"]["sd"], N)

# damping of the fitted exponential: tau(t) = T (1 - e^{-t/T}), T = 60 d  (§5)
T_DAMP = 60.0
t_grid = np.arange(1, NDAYS + 1)
tau = T_DAMP * (1.0 - np.exp(-t_grid / T_DAMP))

# regime break: a one-off step in the growth rate somewhere in days 5..25
P_STEP, STEP_SD = 0.24, 0.016
has_step = RNG.random(N) < P_STEP
step_day = RNG.integers(5, 26, N)
step_size = RNG.normal(0.0, STEP_SD, N) * has_step

# latent random walk
RW_SD = 0.020
rw = np.cumsum(RNG.normal(0.0, RW_SD, size=(N, NDAYS)), axis=1)

# ascertainment drift — in the REPORTED path only, never in the latent regime path
ASC_SD = 0.0050
d_asc = RNG.normal(0.0, ASC_SD, N)

step_extra = np.where(t_grid[None, :] >= step_day[:, None],
                      step_size[:, None] * (t_grid[None, :] - step_day[:, None]), 0.0)

log_latent = a_draw[:, None] + b_draw[:, None] * tau[None, :] + step_extra + rw
latent = np.exp(log_latent)                                  # latent daily incidence, day 1..29
log_reported_mu = log_latent + d_asc[:, None] * t_grid[None, :]

dow_idx = [((ANCHOR_DATE + dt.timedelta(days=int(t))).weekday()) for t in t_grid]
dow_vec = DOW[dow_idx]
mu_rep = np.exp(log_reported_mu) * dow_vec[None, :]

# negative-binomial observation noise, window-specific phi
shape = phi_draw[:, None]
gam = RNG.gamma(shape, mu_rep / shape)
cases_daily = RNG.poisson(gam).astype(np.int64)

# batch reconciliation / downward harmonisation, once per horizon week
WEEK_SLICES = [(0, 8), (8, 15), (15, 22), (22, 29)]
for lo, hi in WEEK_SLICES:
    base = cases_daily[:, lo:hi].sum(axis=1)
    up = RNG.random(N) < 0.15
    upsize = np.exp(RNG.normal(math.log(0.13), 0.55, N))
    dn = RNG.random(N) < 0.06
    dnsize = np.exp(RNG.normal(math.log(0.055), 0.45, N))
    adj = np.round(base * (up * upsize - dn * dnsize)).astype(np.int64)
    # put the whole adjustment on the last day of that horizon week
    cases_daily[:, hi - 1] = np.maximum(cases_daily[:, hi - 1] + adj, 0)

# ----------------------------------------------------------------- deaths
CFR_INC0_MEAN, CFR_INC0_SD = 0.500, 0.045
CFR_LO, CFR_HI = 0.36, 0.64
cfr0 = np.clip(RNG.normal(CFR_INC0_MEAN, CFR_INC0_SD, N), CFR_LO, CFR_HI)
# case-mix drift: transmission is moving from Ituri (incident ratio 0.557) to North Kivu
# (0.472), which lowers the national incident death:case ratio (§5)
delta_mix = RNG.normal(0.0010, 0.0007, N)
cfr_rw = np.cumsum(RNG.normal(0.0, 0.005, size=(N, NDAYS)), axis=1)
cfr_t = np.clip(cfr0[:, None] * np.exp(-delta_mix[:, None] * t_grid[None, :] + cfr_rw), CFR_LO, CFR_HI)

LAG = 3     # 68-72% of confirmed deaths are community deaths confirmed by post-mortem swab:
            # for those the death IS the detection event, so the case->death reporting lag is short
lat_lag = np.empty_like(latent)
lat_lag[:, LAG:] = latent[:, :-LAG]
lat_lag[:, :LAG] = latent[:, [0]] * np.exp(-b_draw[:, None] * np.arange(LAG, 0, -1)[None, :])
mu_d = cfr_t * lat_lag * dow_vec[None, :]
gd = RNG.gamma(shape, mu_d / shape)
deaths_daily = RNG.poisson(gd).astype(np.int64)
for lo, hi in WEEK_SLICES:
    base = deaths_daily[:, lo:hi].sum(axis=1)
    up = RNG.random(N) < 0.13
    upsize = np.exp(RNG.normal(math.log(0.12), 0.55, N))
    dn = RNG.random(N) < 0.05
    dnsize = np.exp(RNG.normal(math.log(0.05), 0.45, N))
    adj = np.round(base * (up * upsize - dn * dnsize)).astype(np.int64)
    deaths_daily[:, hi - 1] = np.maximum(deaths_daily[:, hi - 1] + adj, 0)

drc_new_cases = np.stack([cases_daily[:, lo:hi].sum(axis=1) for lo, hi in WEEK_SLICES], axis=1)
drc_new_deaths = np.stack([deaths_daily[:, lo:hi].sum(axis=1) for lo, hi in WEEK_SLICES], axis=1)
drc_cum_cases = ANCHOR["DRC"]["cases"] + np.cumsum(drc_new_cases, axis=1)
drc_cum_deaths = ANCHOR["DRC"]["deaths"] + np.cumsum(drc_new_deaths, axis=1)

# ----------------------------------------------------------------- 2. Uganda (re-introduction only)
# Uganda's chain closed 2026-06-21; MoH declared the outbreak over 2026-07-28 and WHO's weekly
# external situation report 17 (data to 2026-09-06) still lists the status as ended.  Uganda is
# kept in the affected set because the task frame fixes it there and because re-importation from
# an active DRC outbreak next door is a live risk.  Zero re-importations in the 83 days since
# 2026-06-21 -> Jeffreys Gamma(0.5, 83/7 weeks), uplifted x1.65 because Beni and Mutwanga — the
# two largest Uganda-bound corridors in the in-repo cross-border file — are now among North
# Kivu's top-reporting health zones.
UG_WEEKS_ZERO = 83 / 7.0
UG_UPLIFT = 1.65
ug_lambda = RNG.gamma(0.5, UG_UPLIFT / UG_WEEKS_ZERO, N)          # per week
ug_new_cases = np.zeros((N, 4), dtype=np.int64)
ug_new_deaths = np.zeros((N, 4), dtype=np.int64)
# importation times over the 29-day window, then a small cluster size
n_imp = RNG.poisson(ug_lambda[:, None] * np.array([8, 7, 7, 7]) / 7.0)
clust = 1 + RNG.poisson(0.55, size=(N, 4))                        # index + a few secondary
ug_new_cases = n_imp * clust
ug_cfr = np.clip(RNG.normal(0.30, 0.12, size=(N, 4)), 0.0, 0.9)   # Uganda CFR was 2/20 = 10%,
                                                                  # but a missed chain would be worse
ug_new_deaths = RNG.binomial(ug_new_cases, ug_cfr)
ug_cum_cases = ANCHOR["Uganda"]["cases"] + np.cumsum(ug_new_cases, axis=1)
ug_cum_deaths = ANCHOR["Uganda"]["deaths"] + np.cumsum(ug_new_deaths, axis=1)
ug_p_case = [(ug_cum_cases[:, k] > ANCHOR["Uganda"]["cases"]).mean() for k in range(4)]
ug_p_death = [(ug_cum_deaths[:, k] > ANCHOR["Uganda"]["deaths"]).mean() for k in range(4)]

# ----------------------------------------------------------------- 3. turning points (latent)
# Regimes are classified on the LATENT transmission path — day-of-week factors, NB observation
# noise, batch reconciliation and ascertainment drift all removed — because the deliverable asks
# to separate reporting artefacts from real turns.
# Build the latent path on an extended grid t = -PRE..NDAYS so that the "now" 7-day window and
# the lagged death path use the SAME construction and level uncertainty cancels exactly.
PRE = 12
t_full = np.arange(-PRE, NDAYS + 1)                       # -12 .. 29
tau_full = T_DAMP * (1.0 - np.exp(-t_full / T_DAMP))
step_full = np.where(t_full[None, :] >= step_day[:, None],
                     step_size[:, None] * (t_full[None, :] - step_day[:, None]), 0.0)
rw_full = np.zeros((N, t_full.size))
rw_full[:, PRE + 1:] = rw                                  # random walk only forward of the anchor
lat_full = np.exp(a_draw[:, None] + b_draw[:, None] * tau_full[None, :] + step_full + rw_full)

def win(d):
    """7-day latent window ending at day d (d = 0 is the anchor)."""
    j = PRE + d
    return lat_full[:, j - 6:j + 1].sum(axis=1)

W_now = win(0)
W = {k: win(DAYS[k]) for k in range(4)}
x = {k: np.log(W[k] / W_now) for k in range(4)}
m_k = np.array([FIT["b_used"] * (T_DAMP * (1 - math.exp(-d / T_DAMP))) for d in DAYS])
U = math.log(1.05)
C_TOL = 0.60
w_k = C_TOL * (m_k + U)

def regimes(xk, mk, wk):
    peak = xk <= -U
    plateau = (~peak) & (xk <= mk - wk)
    cont = (~peak) & (~plateau) & (xk <= mk + wk)
    reacc = ~(peak | plateau | cont)
    return dict(peak_decline=peak.mean(), plateau=plateau.mean(),
                continued_trend=cont.mean(), reacceleration=reacc.mean())

tp_cases = [regimes(x[k], m_k[k], w_k[k]) for k in range(4)]

# Deaths ride the SAME latent path, convolved with the case->death detection-delay distribution:
# a discretised gamma over lags 0-8 d with mean 3.5 d, the mixture of community deaths confirmed
# by post-mortem swab (the death IS the detection event, lag ~0) and treatment-centre deaths a
# few days after confirmation.  The convolution both lags and SMOOTHS the path, which is why the
# death regime change comes out below the case one at every horizon.
DL_MEAN, DL_SD = 3.5, 2.5
dl_sh, dl_sc = (DL_MEAN / DL_SD) ** 2, DL_SD ** 2 / DL_MEAN
dl_w = np.array([math.exp(-(l + 0.5) / dl_sc) * ((l + 0.5) / dl_sc) ** (dl_sh - 1) for l in range(9)])
dl_w /= dl_w.sum()
lat_death_full = np.zeros_like(lat_full)
for l, wl in enumerate(dl_w):
    lat_death_full[:, l:] += wl * lat_full[:, :lat_full.shape[1] - l]
    lat_death_full[:, :l] += wl * lat_full[:, [0]] * np.exp(-b_draw[:, None])

def wind(d):
    j = PRE + d
    return lat_death_full[:, j - 6:j + 1].sum(axis=1)

Wd_now = wind(0)
Wd = {k: wind(DAYS[k]) for k in range(4)}
xd = {k: np.log(Wd[k] / Wd_now) for k in range(4)}
md_k = np.array([FIT["b_used"] * (T_DAMP * (1 - math.exp(-max(d - DL_MEAN, 0.0) / T_DAMP)))
                 for d in DAYS])
tp_deaths = [regimes(xd[k], md_k[k], w_k[k]) for k in range(4)]

# Uganda: incidence is zero, so
#   reacceleration = P(a confirmed case falls inside the 14 d (one generation interval) ending at +k)
#   plateau        = P(a cluster appeared and had ended by +k)   [the spec's up-then-down rule]
#   peak_decline   = definitionally unreachable from zero -> interior floor
ug_imp_time = []
for _ in range(1):
    pass
ug_any_by = np.array([1.0 - np.mean(np.exp(-ug_lambda * d / 7.0)) for d in DAYS])
ug_in_window = []
for k, d in enumerate(DAYS):
    lo = max(d - 14, 0)
    ug_in_window.append(float(np.mean(1.0 - np.exp(-ug_lambda * (d - lo) / 7.0))))
ug_tp_cases = []
for k in range(4):
    reacc = ug_in_window[k]
    plateau = max(ug_any_by[k] - reacc, 0.0)
    ug_tp_cases.append(dict(reacceleration=reacc, plateau=plateau,
                            peak_decline=0.0, continued_trend=1.0 - reacc - plateau))
ug_tp_deaths = []
for k in range(4):
    f = float(np.mean(ug_cfr[:, k]))
    reacc = ug_tp_cases[k]["reacceleration"] * f
    plateau = ug_tp_cases[k]["plateau"] * f
    ug_tp_deaths.append(dict(reacceleration=reacc, plateau=plateau,
                             peak_decline=0.0, continued_trend=1.0 - reacc - plateau))

# ----------------------------------------------------------------- 4. underreporting (nowcast)
# DRC cases.  WHO 2nd IHR EC report (meeting 18 Aug 2026, transmitted 28 Aug): triangulation
# across multiple methods estimates the true epidemic 3-4x larger than surveillance -> r_C in
# [0.25, 0.333].  Africa CDC (2 Sep, AP/ABC): true number may be 3x recorded -> 0.333.
# Yap Boum (21 Aug): 30-40% of cases detected -> [0.30, 0.40].
R_C_MED, R_C_SIG = 0.298, 0.30
r_C = np.exp(RNG.normal(math.log(R_C_MED), R_C_SIG, N))

# DRC deaths, community-death arithmetic.  With s the share of confirmed deaths that are
# community deaths confirmed by post-mortem swab and a_c the ascertainment of community deaths,
#     r_D = a_c / (a_c (1-s) + s).
S_MEAN, S_SD = 0.695, 0.035          # 170/249 = 0.683 over the six days to 09-12; 0.702 over 14 d
s = np.clip(RNG.normal(S_MEAN, S_SD, N), 0.35, 0.92)
yield_swab = np.clip(RNG.normal(0.600, 0.080, N), 0.2, 0.95)    # bodies swabbed / death alerts
capture = RNG.beta(8.5, 5.5, N)                                  # community deaths generating an alert
a_c = np.clip(capture * yield_swab, 0.02, 0.98)
r_D = a_c / (a_c * (1 - s) + s)

# joint reweighting by a BDBV true-CFR prior.  EClinicalMedicine 3 Sep 2026 evidence map:
# meta-analysed BDBV CFR 32.8% (95% CI 25.8-40.2) over 1,593 cases; BMC Infect Dis scoping
# review 25-51%; CDC MMWR 25-50%.  Uplift for very poor care access.
REPORTED_CFR = ANCHOR["DRC"]["deaths"] / ANCHOR["DRC"]["cases"]
true_cfr = REPORTED_CFR * r_C / r_D
lp = -0.5 * ((np.log(true_cfr) - math.log(0.340)) / 0.25) ** 2
lp = np.where((true_cfr > 0.20) & (true_cfr < 0.60), lp, -np.inf)
wgt = np.exp(lp - lp.max())
wgt = np.where(np.isfinite(wgt), wgt, 0.0)
sel = RNG.choice(N, size=N, p=wgt / wgt.sum())
r_C = np.clip(r_C[sel], 0.02, 0.999)
r_D = np.clip(r_D[sel], 0.02, 0.999)
true_cfr = true_cfr[sel]

# Uganda.  WHO weekly external situation report 12 records 20 confirmed cases and 2 confirmed
# deaths PLUS 1 probable case and 1 probable death -> 21 cases, 3 deaths.  So the confirmed
# counts already fall short of the officially recognised burden: r_C <= 20/21, r_D <= 2/3.
H = RNG.gamma(1.1, 1.7, N)                       # further hidden cases
ug_true_cfr = np.clip(RNG.normal(0.26, 0.09, N), 0.05, 0.75)
ug_r_C = np.clip(20.0 / (21.0 + H), 0.02, 0.9524)
ug_r_D = np.clip(2.0 / (3.0 + H * ug_true_cfr), 0.02, 0.6667)

# ----------------------------------------------------------------- 5. late reporting (backfill)
# Cohort = the OCCURRENCE week ending 2026-09-13 (7-13 September).  rho_k = share of that
# cohort's eventual reports in the published national stream by the end of horizon k.
#   unreported_this_week = 1 - rho_0 * r ; still_unreported_+k = 1 - rho_k * r
#   late_report_+k       = (rho_k - rho_{k-1}) * r
# r is the SAME reporting-rate draw as 3.4, which is why 3.4 and 3.5 cannot double-count and why
# still_unreported_+4 -> underreporting_rate by construction.
RHO0 = dict(DRC_cases=(0.700, 0.085), DRC_deaths=(0.672, 0.095),
            Uganda_cases=(0.880, 0.075), Uganda_deaths=(0.855, 0.090))
HAZ = dict(DRC_cases=(0.55, 8.0), DRC_deaths=(0.47, 8.0),
           Uganda_cases=(0.60, 8.0), Uganda_deaths=(0.55, 8.0))
resid = RNG.beta(2.0, 60.0, N)                                  # never-closing residual

late = {}
for key, (m0, s0) in RHO0.items():
    rho0 = np.clip(RNG.normal(m0, s0, N), 0.05, 0.99)
    hm, hc = HAZ[key]
    h = RNG.beta(hm * hc, (1 - hm) * hc, N)
    rho_inf = np.clip(1.0 - resid, rho0 + 1e-6, 1.0)
    rhos = [rho0]
    for k in range(4):
        rhos.append(rho_inf - (rho_inf - rhos[-1]) * (1 - h))
    country, metric = key.split("_")
    r = {("DRC", "cases"): r_C, ("DRC", "deaths"): r_D,
         ("Uganda", "cases"): ug_r_C, ("Uganda", "deaths"): ug_r_D}[(country, metric)]
    unrep = 1.0 - rhos[0] * r
    still = [1.0 - rhos[k + 1] * r for k in range(4)]
    lat_rep = [(rhos[k + 1] - rhos[k]) * r for k in range(4)]
    late[key] = dict(unreported=unrep, still=still, late=lat_rep)

# ----------------------------------------------------------------- 6. spillover
# Daily Poisson importation hazard proportional to DRC infectious prevalence, weighted per
# neighbour by proximity of active transmission x movement corridor x control/preparedness
# (structure after Chamla et al., Lancet Infect Dis 25 Jun 2026, in-repo record; levels are
# re-derived here, not taken from that paper).
LAMBDA_29D = 0.315
WEIGHTS = {"South Sudan": 0.355, "Rwanda": 0.165, "Republic of the Congo": 0.150,
           "Central African Republic": 0.120, "Kenya": 0.060, "Burundi": 0.058,
           "Tanzania": 0.047, "Zambia": 0.025, "Angola": 0.020}
assert abs(sum(WEIGHTS.values()) - 1.0) < 1e-9
RC = {"Central African Republic": 0.90, "South Sudan": 0.80, "Burundi": 0.65,
      "Republic of the Congo": 0.60, "Tanzania": 0.50, "Angola": 0.45,
      "Zambia": 0.40, "Kenya": 0.30, "Rwanda": 0.25}

# path-specific relative exposure: simulated latent prevalence / r_C, normalised to its mean,
# so a path that reaccelerates — or that has a lower reporting rate and therefore a larger true
# prevalence — raises its own importation probabilities.
prev_daily = latent / r_C[:, None]
rel = prev_daily / prev_daily.mean()
cum_rel = np.cumsum(rel, axis=1)
frac_by_h = np.array([cum_rel[:, d - 1].mean() for d in DAYS]) / cum_rel[:, NDAYS - 1].mean()

K_DISP = 0.18
def p_onward(rc):
    return 1.0 - (1.0 + rc / K_DISP) ** (-K_DISP)

# generation-interval gamma (mean 15.3, sd 9.3) — an importation must occur early enough for a
# secondary infection to land inside the horizon
gi_shape = (TG_MEAN / TG_SD) ** 2
gi_scale = TG_SD ** 2 / TG_MEAN
from math import lgamma
def gamma_cdf(t, shape, scale):
    if t <= 0:
        return 0.0
    x = t / scale
    s = 0.0; term = 1.0 / shape; k = 0
    while k < 400:
        s += term
        k += 1
        term *= x / (shape + k)
        if term < 1e-14 * max(s, 1e-30):
            break
    return math.exp(-x + shape * math.log(x) - lgamma(shape)) * s

spill = {}
for nb in NEIGHBOURS:
    lam_tot = LAMBDA_29D * WEIGHTS[nb]
    imp = []
    loc = []
    for k, d in enumerate(DAYS):
        lam_k = lam_tot * frac_by_h[k]
        imp.append(1.0 - math.exp(-lam_k))
        rc = RC[nb]
        p1 = p_onward(rc)
        m = rc / p1                      # expected offspring among those who have any
        # integrate importation time uniformly over the exposure profile within the window
        steps = 60
        acc = 0.0
        for j in range(steps):
            frac = (j + 0.5) / steps
            t_rem = d * (1 - frac)
            F = gamma_cdf(t_rem, gi_shape, gi_scale)
            acc += (1.0 - (1.0 - F) ** m)
        acc /= steps
        loc.append(imp[-1] * p1 * acc)
    spill[nb] = dict(imported=imp, local_transmission=loc)

any_imp = [1.0 - np.prod([1.0 - spill[nb]["imported"][k] for nb in NEIGHBOURS]) for k in range(4)]
any_loc = [1.0 - np.prod([1.0 - spill[nb]["local_transmission"][k] for nb in NEIGHBOURS]) for k in range(4)]
spill["ANY_NEIGHBOUR"] = dict(imported=any_imp, local_transmission=any_loc)

# ----------------------------------------------------------------- quantiles
QS = [5, 25, 50, 75, 95]
def q(a, axis=None):
    return np.percentile(a, QS, axis=axis)

draws = dict(
    frame=dict(forecast_date=str(FORECAST_DATE), anchor_date=str(ANCHOR_DATE),
               current_week_ending=str(CURRENT_WEEK_ENDING),
               horizon_dates=[str(h) for h in HORIZON_DATES], days=DAYS,
               affected=AFFECTED, neighbours=NEIGHBOURS, anchor=ANCHOR),
    numbers=dict(
        DRC=dict(cases_new=q(drc_new_cases, 0).tolist(), cases_cum=q(drc_cum_cases, 0).tolist(),
                 deaths_new=q(drc_new_deaths, 0).tolist(), deaths_cum=q(drc_cum_deaths, 0).tolist()),
        Uganda=dict(cases_new=q(ug_new_cases, 0).tolist(), cases_cum=q(ug_cum_cases, 0).tolist(),
                    deaths_new=q(ug_new_deaths, 0).tolist(), deaths_cum=q(ug_cum_deaths, 0).tolist(),
                    p_any_case=ug_p_case, p_any_death=ug_p_death)),
    turning_points=dict(DRC=dict(cases=tp_cases, deaths=tp_deaths),
                        Uganda=dict(cases=ug_tp_cases, deaths=ug_tp_deaths)),
    spillover=spill,
    spillover_meta=dict(LAMBDA_29D=LAMBDA_29D, weights=WEIGHTS, Rc=RC,
                        frac_by_h=frac_by_h.tolist(),
                        uganda_reimport=[float(1.0 - np.mean(np.exp(-ug_lambda * d / 7.0))) for d in DAYS]),
    underreporting=dict(
        DRC=dict(cases=q(r_C).tolist(), deaths=q(r_D).tolist(),
                 true_cfr=q(true_cfr).tolist(),
                 true_cases=q(ANCHOR["DRC"]["cases"] / r_C).tolist(),
                 true_deaths=q(ANCHOR["DRC"]["deaths"] / r_D).tolist()),
        Uganda=dict(cases=q(ug_r_C).tolist(), deaths=q(ug_r_D).tolist())),
    late_reporting={k: dict(unreported=q(v["unreported"]).tolist(),
                            still=[q(s_).tolist() for s_ in v["still"]],
                            late=[q(l_).tolist() for l_ in v["late"]],
                            med_unreported=float(np.median(v["unreported"])),
                            med_still=[float(np.median(s_)) for s_ in v["still"]],
                            med_late=[float(np.median(l_)) for l_ in v["late"]])
                    for k, v in late.items()},
    model=dict(N=N, seed=20260915, eps_level=EPS_LEVEL, T_damp=T_DAMP, p_step=P_STEP,
               step_sd=STEP_SD, rw_sd=RW_SD, asc_sd=ASC_SD, lag=LAG,
               cfr_inc0=[CFR_INC0_MEAN, CFR_INC0_SD], cfr_bounds=[CFR_LO, CFR_HI],
               r_C_prior=[R_C_MED, R_C_SIG], s_prior=[S_MEAN, S_SD],
               true_cfr_prior=[0.340, 0.25, 0.20, 0.60], rho0=RHO0, haz=HAZ,
               C_TOL=C_TOL, U=U, m_k=m_k.tolist(), w_k=w_k.tolist(),
               ug_weeks_zero=UG_WEEKS_ZERO, ug_uplift=UG_UPLIFT),
)

with open(os.path.join(ROOT, "reasoning", "2026-09-15_all-forecast-full_draws.json"), "w") as fh:
    json.dump(draws, fh, indent=1)
with open(os.path.join(ROOT, "reasoning", "2026-09-15_all-forecast-full_frame.json"), "w") as fh:
    json.dump(draws["frame"] | dict(b_used=FIT["b_used"], g_week=FIT["g_week"], Rt=FIT["Rt_hat"],
                                    lambda29=LAMBDA_29D, weights=WEIGHTS, Rc=RC,
                                    uganda_reimport=draws["spillover_meta"]["uganda_reimport"],
                                    uganda_data_as_of=FIT["uganda"]["dashboard_as_of"],
                                    drc_data_as_of=str(ANCHOR_DATE)), fh, indent=1)

# ----------------------------------------------------------------- console report
print("frame:", FORECAST_DATE, "anchor", ANCHOR_DATE, ANCHOR, "days", DAYS)
print("\nDRC medians (new / cum):")
for k in range(4):
    print("  +%d %s  cases %5d -> %6d [%5d-%6d]   deaths %4d -> %5d [%5d-%5d]"
          % (k + 1, HORIZON_DATES[k],
             np.median(drc_new_cases[:, k]), np.median(drc_cum_cases[:, k]),
             np.percentile(drc_cum_cases[:, k], 5), np.percentile(drc_cum_cases[:, k], 95),
             np.median(drc_new_deaths[:, k]), np.median(drc_cum_deaths[:, k]),
             np.percentile(drc_cum_deaths[:, k], 5), np.percentile(drc_cum_deaths[:, k], 95)))
print("  implied cumulative CFR:", [round(float(np.median(drc_cum_deaths[:, k]) / np.median(drc_cum_cases[:, k])), 4) for k in range(4)])
print("  implied incident ratio:", [round(float(np.median(drc_new_deaths[:, k]) / np.median(drc_new_cases[:, k])), 3) for k in range(4)])
print("\nUganda P(>=1 new case) ", [round(p, 3) for p in ug_p_case],
      " P(>=1 new death)", [round(p, 3) for p in ug_p_death])
print("\nturning points DRC cases:")
for k in range(4):
    print("  +%d" % (k + 1), {a: round(b, 3) for a, b in tp_cases[k].items()})
print("turning points DRC deaths:")
for k in range(4):
    print("  +%d" % (k + 1), {a: round(b, 3) for a, b in tp_deaths[k].items()})
print("turning points Uganda cases:")
for k in range(4):
    print("  +%d" % (k + 1), {a: round(b, 3) for a, b in ug_tp_cases[k].items()})
print("\nunderreporting DRC cases r_C", [round(v, 3) for v in np.percentile(r_C, QS)])
print("underreporting DRC deaths r_D", [round(v, 3) for v in np.percentile(r_D, QS)])
print("true CFR", [round(v, 3) for v in np.percentile(true_cfr, QS)])
print("Uganda r_C", [round(v, 3) for v in np.percentile(ug_r_C, QS)],
      " r_D", [round(v, 3) for v in np.percentile(ug_r_D, QS)])
print("\nlate reporting medians")
for k, v in late.items():
    print("  %-14s unrep %.3f late %s still+4 %.3f"
          % (k, np.median(v["unreported"]), [round(float(np.median(l)), 3) for l in v["late"]],
             np.median(v["still"][3])))
print("\nspillover (+4 imported / local):")
for nb in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    print("  %-26s %.4f  %.4f" % (nb, spill[nb]["imported"][3], spill[nb]["local_transmission"][3]))
print("  Uganda re-importation shadow:", [round(v, 4) for v in draws["spillover_meta"]["uganda_reimport"]])
print("\nwrote draws + frame json")
