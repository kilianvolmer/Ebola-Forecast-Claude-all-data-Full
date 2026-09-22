#!/usr/bin/env python3
"""
2026 BDBV - combined five-deliverable forecast, forecast_date 2026-09-22.
STEP 2/3: ONE shared Monte Carlo (200,000 paths) producing all five deliverables.

Every deliverable is read off the SAME simulated paths and the SAME reporting-rate draws,
so the Step-4 coherence relations hold structurally rather than by hand adjustment.

METHOD / PARAMETER SOURCES (web; method or parameter only):
  Wallinga & Lipsitch, Proc R Soc B 274:599 (2007)   growth -> R
  WHO Ebola Response Team, NEJM 371:1481 (2014)      serial interval 15.3 d (sd 9.3)
  Nash et al., Lancet Infect Dis, 7 Aug 2024         pooled EVD SI 15.4 d; onset-to-death 9.3 d
  Lloyd-Smith et al., Nature 438:355 (2005)          NB offspring law
  Althaus, Lancet Infect Dis 15:507 (2015)           EVD offspring dispersion k = 0.18
  Kucharski et al., Emerg Infect Dis 21(8) 2015      branching-process risk after introduction
  Hoehle & an der Heiden, Biometrics 70:993 (2014)   nowcasting the reporting triangle
  Chamla et al., Lancet Infect Dis, 25 Jun 2026      importation-hazard STRUCTURE only

Writes reasoning/2026-09-22_all-forecast-full_draws.json and ..._frame.json
"""
import json, math, os, datetime as dt
import numpy as np
from scipy import stats

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT = json.load(open(os.path.join(ROOT, "reasoning", "2026-09-22_all-forecast-full_fit.json")))
RNG = np.random.default_rng(20260922)
N = 200_000

FORECAST_DATE = dt.date(2026, 9, 22)
ANCHOR = dt.date(2026, 9, 19)
HOR = [dt.date(2026, 9, 27), dt.date(2026, 10, 4), dt.date(2026, 10, 11), dt.date(2026, 10, 18)]
DAYS = [(h - ANCHOR).days for h in HOR]                      # 8, 15, 22, 29
CURRENT_WEEK_ENDING = dt.date(2026, 9, 20)
HOR_WEEK = [dt.date(2026, 9, 27), dt.date(2026, 10, 4), dt.date(2026, 10, 11), dt.date(2026, 10, 18)]
assert all(h.weekday() == 6 for h in HOR + [CURRENT_WEEK_ENDING]), "horizons must be Sundays"
assert DAYS == [8, 15, 22, 29]

A_CASES = FIT["anchor"]["DRC"]["cases"]         # 7672
A_DEATHS = FIT["anchor"]["DRC"]["deaths"]       # 3699
UG_CASES, UG_DEATHS = 20, 2
HMAX = 29

# ---------------------------------------------------------------- BMA over nested windows
# Weights: long windows guard against over-reading one week; the 5-week 08-17 window is the
# only one bracketing the mid-August level, the early-September rebound and the new fall;
# the two shortest windows carry the new turn but are contaminated by the Ituri
# testing-volume contraction (294 -> 211 -> 151 samples/day with positivity 10.2 -> 20.9 ->
# 25.2%), so they are deliberately not dominant.
WSTART = ["2026-07-13", "2026-07-27", "2026-08-03", "2026-08-10",
          "2026-08-17", "2026-08-24", "2026-08-31", "2026-09-07"]
WW = np.array([0.10, 0.09, 0.12, 0.14, 0.17, 0.13, 0.16, 0.09])
assert abs(WW.sum() - 1) < 1e-12

fc = FIT["fits"]["cases"]
a_hat = np.array([fc[w]["a"] for w in WSTART])
b_hat = np.array([fc[w]["b"] for w in WSTART])
phi_w = np.array([fc[w]["phi"] for w in WSTART])
cov_w = [np.array(fc[w]["cov"]) for w in WSTART]

bma_b = float(WW @ b_hat)
bma_level = float(WW @ np.exp(a_hat))
print("BMA log-growth/day %.6f  (%.2f%%/week)   BMA level %.2f/day"
      % (bma_b, 100 * math.expm1(bma_b * 7), bma_level))

# ---------------------------------------------------------------- structural parameters
EPS_LEVEL_MU, EPS_LEVEL_SD = -0.045, 0.065   # level shrinkage toward the realised last week; wide
TRUNC_MU, TRUNC_SD = 0.0003, 0.0010          # right-truncation / reconciliation slope correction
ASC_MU, ASC_SD = 0.0008, 0.0050              # future ascertainment drift (reported path only)
ASCLAT_MU, ASCLAT_SD = 0.0010, 0.0012        # latent > reported decline: ascertainment is falling
STEP_P, STEP_SD = 0.25, 0.016                # regime break
RW_SD = 0.020                                # latent random walk
TDAMP = 60.0                                 # damping time-scale
CFR0_MU, CFR0_SD = 0.478, 0.042              # incident death:case at the anchor
CFR_RW, MIX_MU, MIX_SD = 0.005, 0.0000, 0.0006
DELAY_MEAN, DELAY_SD, DELAY_MAX = 3.8, 2.6, 9   # case->confirmed-death detection delay

TG_MEAN, TG_SD = FIT["Tg_mean"], FIT["Tg_sd"]
KAPPA = FIT["kappa"]
def r_to_R(r):
    return np.where(1 + r * TG_MEAN / KAPPA > 0, (1 + r * TG_MEAN / KAPPA) ** KAPPA, np.nan)

dow = {int(k): v for k, v in FIT["dow"].items()}
dow_vec = np.array([dow[(ANCHOR + dt.timedelta(days=t)).weekday()] for t in range(1, HMAX + 1)])

# ---------------------------------------------------------------- simulate
idx = RNG.choice(len(WSTART), size=N, p=WW)
ab = np.empty((N, 2))
for j in range(len(WSTART)):
    m = idx == j
    n = int(m.sum())
    if n:
        ab[m] = RNG.multivariate_normal([a_hat[j], b_hat[j]], cov_w[j], size=n)
a = ab[:, 0] + RNG.normal(EPS_LEVEL_MU, EPS_LEVEL_SD, N)
b = ab[:, 1]
phi = phi_w[idx]
phi = np.clip(phi, 5.0, 200.0)

trunc = RNG.normal(TRUNC_MU, TRUNC_SD, N)
asc = RNG.normal(ASC_MU, ASC_SD, N)
asclat = RNG.normal(ASCLAT_MU, ASCLAT_SD, N)

b_lat = b + trunc + asclat        # latent transmission regime
b_rep = b + trunc + asc           # reported-count regime

has_step = RNG.random(N) < STEP_P
step_size = RNG.normal(0, STEP_SD, N) * has_step
step_day = RNG.integers(5, 26, N)

# extended grid t = -12 .. +29 so the "now" window and horizon windows share construction
TS = np.arange(-12, HMAX + 1)
tau = np.where(TS >= 0, TDAMP * (1 - np.exp(-np.clip(TS, 0, None) / TDAMP)), TS.astype(float))
step_eff = np.maximum(TS[None, :] - step_day[:, None], 0) * step_size[:, None]

rw = np.zeros((N, len(TS)))
inc_rw = RNG.normal(0, RW_SD, (N, len(TS)))
z = int(np.where(TS == 0)[0][0])
rw[:, z] = 0.0
for j in range(z + 1, len(TS)):
    rw[:, j] = rw[:, j - 1] + inc_rw[:, j]
for j in range(z - 1, -1, -1):
    rw[:, j] = rw[:, j + 1] - inc_rw[:, j + 1]

log_lat = a[:, None] + b_lat[:, None] * tau[None, :] + step_eff + rw
LAT = np.exp(np.clip(log_lat, -20, 12))                          # latent daily reported-equivalent

fut = TS >= 1
log_mu = log_lat[:, fut] + asc[:, None] * TS[None, fut] + np.log(dow_vec)[None, :]
MU = np.exp(np.clip(log_mu, -20, 12))

# NB observation + batch reconciliation / harmonisation
p = phi[:, None] / (phi[:, None] + MU)
cases_daily = RNG.negative_binomial(phi[:, None], p).astype(np.float64)
for wk in range(5):
    lo, hi = wk * 7 + 1, min(wk * 7 + 7, HMAX)
    if lo > HMAX:
        break
    sl = slice(lo - 1, hi)
    up = RNG.random(N) < 0.10
    dn = RNG.random(N) < 0.06
    base = cases_daily[:, sl].sum(axis=1)
    addf = np.exp(RNG.normal(math.log(0.08), 0.50, N)) * up
    subf = np.exp(RNG.normal(math.log(0.05), 0.45, N)) * dn
    day = RNG.integers(lo - 1, hi, N)
    cases_daily[np.arange(N), day] += np.round(base * addf)
    cases_daily[np.arange(N), day] -= np.round(base * subf)
cases_daily = np.clip(cases_daily, 0, None)

# ---- deaths: incident CFR on the LATENT case path, convolved with the detection-delay kernel
k = np.arange(0, DELAY_MAX + 1)
sh = (DELAY_MEAN / DELAY_SD) ** 2
sc = DELAY_SD ** 2 / DELAY_MEAN
pdf = stats.gamma.cdf(k + 0.5, sh, scale=sc) - stats.gamma.cdf(np.maximum(k - 0.5, 0), sh, scale=sc)
pdf = pdf / pdf.sum()

lat_conv = np.zeros((N, HMAX))
first = np.where(TS >= 1)[0][0]
for lag, wgt in enumerate(pdf):
    src = LAT[:, first - lag: first - lag + HMAX]
    lat_conv += wgt * src

cfr0 = np.clip(RNG.normal(CFR0_MU, CFR0_SD, N), 0.36, 0.64)
mix = RNG.normal(MIX_MU, MIX_SD, N)
cfr_rw = np.cumsum(RNG.normal(0, CFR_RW, (N, HMAX)), axis=1)
tgrid = np.arange(1, HMAX + 1)
cfr_t = np.clip(cfr0[:, None] * np.exp(cfr_rw + mix[:, None] * tgrid[None, :]), 0.30, 0.70)
mu_d = np.clip(cfr_t * lat_conv, 1e-6, None)
phi_d = np.clip(phi * 0.85, 5.0, 150.0)
p_d = phi_d[:, None] / (phi_d[:, None] + mu_d)
deaths_daily = RNG.negative_binomial(phi_d[:, None], p_d).astype(np.float64)

cases_cum = np.cumsum(cases_daily, axis=1)
deaths_cum = np.cumsum(deaths_daily, axis=1)
CIDX = [d - 1 for d in DAYS]

# ---------------------------------------------------------------- 3.4 reporting rates
# DRC cases: WHO 2nd IHR EC (28 Aug 2026) "true size 3 to 4 times larger" -> r in [0.25, 0.333];
# Africa CDC 2 Sep restatement "3x"; Africa CDC 21 Aug "detection 30-40%".
# Shaded below that centre this round: Ituri testing volume halved with positivity rising,
# alert verification 89.4% -> 82.9%, ECG 16 Sep "actual [contact-tracing] rate ... less than 25%",
# MSF 20 Sep "undetected transmission chains ... already established in the main hotspots".
rC = np.exp(RNG.normal(math.log(0.295), 0.30, N))
rC = np.clip(rC, 0.10, 0.85)
s_comm = np.clip(RNG.normal(0.625, 0.035, N), 0.45, 0.80)     # community-death share, 7d 0.612 / 14d 0.649
yield_ = np.clip(RNG.normal(0.600, 0.080, N), 0.25, 0.92)     # post-mortem swab yield
capture = RNG.beta(8.5, 5.5, N)                               # death-alert capture
a_c = np.clip(capture * yield_, 0.05, 0.95)
rD = a_c / (a_c * (1 - s_comm) + s_comm)
rD = np.clip(rD, 0.12, 0.95)

# joint reweighting by a BDBV true-CFR prior (EClinicalMedicine 3 Sep 2026 pooled 32.8%,
# 95% CI 25.8-40.2, n=1,593; BMC Infect Dis 25-51%; CDC MMWR 25-50%;
# EID 16 Sep 2026 reanalysis of Uganda 2007: adjusted CFR 31.4% pre- / 25.1% post-intervention)
cfr_true = (A_DEATHS / A_CASES) * rC / rD
lw = stats.lognorm.logpdf(cfr_true, 0.25, scale=0.330)
lw = np.where((cfr_true > 0.20) & (cfr_true < 0.60), lw, -np.inf)
w = np.exp(lw - lw.max())
w = np.where(np.isfinite(w), w, 0.0)
w = w / w.sum()
keep = RNG.choice(N, size=N, p=w)          # importance resample to the joint posterior
rC, rD = rC[keep], rD[keep]
s_comm = s_comm[keep]

# Uganda: WHO weekly external situation reports 12-17 record 20 confirmed cases and
# 2 confirmed deaths PLUS 1 probable case and 1 probable death -> hard caps 20/21 and 2/3.
H = RNG.gamma(1.1, 1.7, N)
rC_ug = 20.0 / (21.0 + H)
cfr_ug = np.clip(RNG.normal(0.26, 0.09, N), 0.05, 0.60)
rD_ug = 2.0 / (3.0 + H * cfr_ug)
rC_ug = np.clip(rC_ug, 0.30, 0.952)
rD_ug = np.clip(rD_ug, 0.15, 0.667)

# ---------------------------------------------------------------- 3.5 late reporting
RHO0 = {"DRC_cases": (0.690, 0.090), "DRC_deaths": (0.668, 0.095),
        "UGA_cases": (0.875, 0.055), "UGA_deaths": (0.850, 0.065)}
CATCH = {"DRC_cases": 0.55, "DRC_deaths": 0.47, "UGA_cases": 0.60, "UGA_deaths": 0.52}

def late_draws(key, r):
    mu, sd = RHO0[key]
    rho0 = np.clip(RNG.normal(mu, sd, N), 0.30, 0.985)
    m = CATCH[key]
    h = RNG.beta(m * 8, (1 - m) * 8, N)
    resid = RNG.beta(2, 60, N)
    rho = [rho0]
    for _ in range(4):
        gap = np.clip(1 - resid - rho[-1], 0, None)
        rho.append(rho[-1] + gap * h)
    rho = np.array(rho)                                   # (5, N)
    unrep = 1 - rho[0] * r
    still = 1 - rho[1:] * r
    late = (rho[1:] - rho[:-1]) * r
    return unrep, late, still

# ---------------------------------------------------------------- 3.3 spillover
# base hazard: zero land-border exportation in the whole outbreak. Current-week-equivalent
# exposure = cumulative cases / current weekly rate. Jeffreys Gamma(0.5, E) on the combined
# weekly hazard; then an evidence-based uplift for the new cross-border fronts.
cur_week_equiv = FIT["current_week_partial"]["cases"] / FIT["dow_mon_sat_sum"] * 7
E_weeks = A_CASES / cur_week_equiv
jeff_rate = 0.5 / E_weeks
LAMBDA29_BASE = 1 - math.exp(-jeff_rate * 29 / 7)
LAMBDA29 = 0.26          # uplifted; see the reasoning file, section 7
print("current-week equivalent %.1f ; exposure %.2f current-weeks ; Jeffreys P(any,29d) %.4f -> uplifted Lambda %.3f"
      % (cur_week_equiv, E_weeks, LAMBDA29_BASE, LAMBDA29))

NEIGH = [("South Sudan", 0.400, 0.80), ("Rwanda", 0.135, 0.25), ("Republic of the Congo", 0.145, 0.60),
         ("Central African Republic", 0.125, 0.90), ("Kenya", 0.060, 0.30), ("Burundi", 0.055, 0.65),
         ("Tanzania", 0.045, 0.50), ("Zambia", 0.022, 0.40), ("Angola", 0.018, 0.45)]
wsum = sum(x[1] for x in NEIGH)
NEIGH = [(n, w / wsum, rc) for n, w, rc in NEIGH]

# path-dependent relative true prevalence: latent reported incidence / reporting rate
true_inc = LAT[:, first:first + HMAX] / rC[:, None]
ref = np.exp(a) / rC                                    # true incidence at the anchor, same path
rel = true_inc / ref[:, None]
rel_cum = np.cumsum(rel, axis=1)
rel_tot = rel_cum[:, -1]
# Lambda29 is the combined 29-day hazard AT ANCHOR PREVALENCE; a declining path lowers its own
# hazard, a reaccelerating or less-well-ascertained path raises it.
h_day = (LAMBDA29 / 29.0) * rel

K_DISP = 0.18            # Althaus 2015
def p_onward(rc):
    return 1 - (1 + rc / K_DISP) ** (-K_DISP)

gi = stats.gamma((TG_MEAN / TG_SD) ** 2, scale=TG_SD ** 2 / TG_MEAN)
def f_first(t, rc):
    m = rc / p_onward(rc)
    return 1 - (1 - gi.cdf(np.maximum(t, 0))) ** m

spill = {}
for name, wgt, rc in NEIGH:
    h = wgt * h_day
    imp, loc = [], []
    po = p_onward(rc)
    for d in DAYS:
        cum_h = h[:, :d].sum(axis=1)
        imp.append(float(np.mean(1 - np.exp(-cum_h))))
        ff = f_first(np.arange(d, 0, -1), rc)             # time remaining after each importation day
        cum_l = (h[:, :d] * po * ff[None, :]).sum(axis=1)
        loc.append(float(np.mean(1 - np.exp(-cum_l))))
    spill[name] = {"imported": imp, "local": loc, "w": wgt, "Rc": rc}

# Uganda re-importation shadow (Uganda is inside the affected set, so outside the spread CSV)
days_since = (ANCHOR - dt.date(2026, 6, 21)).days
weeks_since = days_since / 7.0
UPLIFT = 1.35
lam_scale = UPLIFT / weeks_since
Q_DEATH = 0.30      # P(confirmed death | re-imported confirmed case) in Uganda:
                    # between Uganda's own realised 2/20 (3/21 with the probable pair) and the
                    # BDBV pooled CFR 32.8%; EID 16 Sep 2026 puts post-intervention BDBV CFR at 25.1%
def surv(theta, weeks):
    return (1 + theta * weeks) ** -0.5

def uganda_regimes(theta):
    out = []
    for d in DAYS:
        wk = d / 7.0
        L = min(2.0, wk)                # 14 days = one generation interval
        E = wk - L
        re_ = 1 - surv(theta, L)
        pl = surv(theta, L) - surv(theta, wk)
        ct = surv(theta, wk)
        out.append({"continued_trend": ct, "plateau": pl,
                    "reacceleration": re_, "peak_decline": 0.0})
    return out

ug_p = [float(1 - surv(lam_scale, d / 7.0)) for d in DAYS]
ug_pd = [float(1 - surv(lam_scale * Q_DEATH, d / 7.0)) for d in DAYS]
ug_reg_c = uganda_regimes(lam_scale)
ug_reg_d = uganda_regimes(lam_scale * Q_DEATH)
print("Uganda re-importation shadow P(>=1 case by +k):", [round(x, 4) for x in ug_p])
print("Uganda P(>=1 death by +k):", [round(x, 4) for x in ug_pd])

# ---------------------------------------------------------------- 3.2 turning points
U = math.log(1.05)
W_NOW = LAT[:, np.where((TS >= -6) & (TS <= 0))[0]].sum(axis=1)
m_k = None

def det_centres(convolve):
    """m_k for a metric: the log change the CURRENT regime alone delivers, on a noise-free
    latent path (convolved with the detection-delay kernel for deaths)."""
    det = np.exp(float(np.mean(a)) + float(np.mean(b_lat)) * tau)
    if convolve:
        c = np.zeros_like(det)
        for lag, wgt in enumerate(pdf):
            if lag == 0:
                c += wgt * det
            else:
                c[lag:] += wgt * det[:-lag]
        det = c
    now = det[(TS >= -6) & (TS <= 0)].sum()
    mk = np.array([math.log(det[(TS >= d - 6) & (TS <= d)].sum() / now) for d in DAYS])
    return mk, 0.60 * (np.abs(mk) + U)

def regimes(series_now, series_h, mk, wk, mk_ref=None):
    """Partition on the NET log change x_k of the metric's own latent 7-day window.
    Both metrics use the SAME thresholds measured as deviations from their own regime
    centre m_k, so the only thing that differs between cases and deaths is the predictive
    variance of the latent path - which is genuinely smaller for the lagged, smoothed death
    series. For cases mk_ref = mk and the rebound threshold is exactly U = ln(1.05)."""
    if mk_ref is None:
        mk_ref = mk
    x = np.log(np.maximum(series_h, 1e-9) / np.maximum(series_now, 1e-9)[:, None])
    out = {}
    for i, d in enumerate(DAYS):
        xi = x[:, i]
        up = mk[i] + (U - mk_ref[i])                # rebound threshold in regime-deviation space
        pk = xi <= mk[i] - wk[i]                    # decisively faster decline
        ct = (xi > mk[i] - wk[i]) & (xi <= mk[i] + wk[i])
        pl = (xi > mk[i] + wk[i]) & (xi <= up)      # decline stalls: net change near zero
        re = xi > up                                # net upward rebound
        out[d] = {"peak_decline": float(pk.mean()), "continued_trend": float(ct.mean()),
                  "plateau": float(pl.mean()), "reacceleration": float(re.mean())}
    return out

Wh = np.empty((N, 4))
for i, d in enumerate(DAYS):
    cols = np.where((TS >= d - 6) & (TS <= d))[0]
    Wh[:, i] = LAT[:, cols].sum(axis=1)
m_k, w_k = det_centres(False)
print("cases  m_k:", np.round(m_k, 4), " w_k:", np.round(w_k, 4))
tp_cases = regimes(W_NOW, Wh, m_k, w_k)

# deaths ride the SAME latent path convolved with the detection-delay kernel
LATD = np.zeros_like(LAT)
for lag, wgt in enumerate(pdf):
    if lag == 0:
        LATD += wgt * LAT
    else:
        LATD[:, lag:] += wgt * LAT[:, :-lag]
Wd_now = LATD[:, np.where((TS >= -6) & (TS <= 0))[0]].sum(axis=1)
Wdh = np.empty((N, 4))
for i, d in enumerate(DAYS):
    cols = np.where((TS >= d - 6) & (TS <= d))[0]
    Wdh[:, i] = LATD[:, cols].sum(axis=1)
m_kD, _ = det_centres(True)
w_kD = w_k
print("deaths m_k:", np.round(m_kD, 4), " w_k:", np.round(w_kD, 4))
tp_deaths = regimes(Wd_now, Wdh, m_kD, w_kD, m_k)

# ---------------------------------------------------------------- quantiles
QS = [5, 25, 50, 75, 95]
def q(arr):
    return [float(np.percentile(arr, x)) for x in QS]

draws = {
 "DRC": {
   "cases_cum": {str(d): q(A_CASES + cases_cum[:, i]) for d, i in zip(DAYS, CIDX)},
   "deaths_cum": {str(d): q(A_DEATHS + deaths_cum[:, i]) for d, i in zip(DAYS, CIDX)},
   "cases_new": {str(d): q(cases_cum[:, i] - (cases_cum[:, CIDX[j - 1]] if j else 0))
                 for j, (d, i) in enumerate(zip(DAYS, CIDX))},
   "deaths_new": {str(d): q(deaths_cum[:, i] - (deaths_cum[:, CIDX[j - 1]] if j else 0))
                  for j, (d, i) in enumerate(zip(DAYS, CIDX))},
   "cum_cfr_median": {str(d): float(np.median((A_DEATHS + deaths_cum[:, i]) / (A_CASES + cases_cum[:, i])))
                      for d, i in zip(DAYS, CIDX)},
 },
 "turning_points": {"cases": tp_cases, "deaths": tp_deaths},
 "spillover": spill, "uganda_shadow": {"cases": ug_p, "deaths": ug_pd},
 "underreporting": {
   "DRC": {"cases": q(rC), "deaths": q(rD)},
   "Uganda": {"cases": q(rC_ug), "deaths": q(rD_ug)},
   "true_cfr": q((A_DEATHS / A_CASES) * rC / rD),
   "implied_true_cases": q(A_CASES / rC), "implied_true_deaths": q(A_DEATHS / rD),
 },
 "late": {}, "meta": {
   "bma_b": bma_b, "bma_level": bma_level,
   "b_rep_mean": float(np.mean(b_rep)), "b_lat_mean": float(np.mean(b_lat)),
   "Rt_rep": float(r_to_R(np.mean(b_rep))), "Rt_lat": float(r_to_R(np.mean(b_lat))),
   "growth_rep_per_week": float(math.expm1(np.mean(b_rep) * 7)),
   "m_k": m_k.tolist(), "w_k": w_k.tolist(), "m_k_deaths": m_kD.tolist(), "w_k_deaths": w_kD.tolist(),
   "lambda29": LAMBDA29, "lambda29_jeffreys_base": LAMBDA29_BASE,
   "exposure_current_weeks": E_weeks, "current_week_equiv": cur_week_equiv,
   "uganda_uplift": UPLIFT, "weeks_since_uganda_case": weeks_since,
 }}

for cty, key, r in [("DRC", "cases", rC), ("DRC", "deaths", rD),
                    ("Uganda", "cases", rC_ug), ("Uganda", "deaths", rD_ug)]:
    kk = ("DRC_" if cty == "DRC" else "UGA_") + key
    unrep, late, still = late_draws(kk, r)
    draws["late"].setdefault(cty, {})[key] = {
        "unreported_this_week": q(unrep),
        "late_report": {str(i + 1): q(late[i]) for i in range(4)},
        "still_unreported": {str(i + 1): q(still[i]) for i in range(4)},
    }

# Uganda numbers: exceedance-based, not a count model
draws["Uganda"] = {"p_case": ug_p, "p_death": ug_pd,
                   "regimes_cases": ug_reg_c, "regimes_deaths": ug_reg_d}

frame = {
 "forecast_date": str(FORECAST_DATE), "anchor_date": str(ANCHOR),
 "horizons": [{"horizon": "+%d" % (i + 1), "horizon_date": str(h), "days_from_anchor": d}
              for i, (h, d) in enumerate(zip(HOR, DAYS))],
 "current_week_ending": str(CURRENT_WEEK_ENDING),
 "horizon_week_endings": [str(h) for h in HOR_WEEK],
 "affected": ["DRC", "Uganda"],
 "neighbours": [n for n, _, _ in NEIGH],
 "anchors": {"DRC": {"cases": A_CASES, "deaths": A_DEATHS},
             "Uganda": {"cases": UG_CASES, "deaths": UG_DEATHS}},
 "uganda_data_as_of": "2026-07-28",
 "drc_csv_last_day": FIT["csv_last_day"],
}
json.dump(draws, open(os.path.join(ROOT, "reasoning", "2026-09-22_all-forecast-full_draws.json"), "w"),
          indent=1)
json.dump(frame, open(os.path.join(ROOT, "reasoning", "2026-09-22_all-forecast-full_frame.json"), "w"),
          indent=1)

det_rep = np.exp(float(np.mean(a)) + float(np.mean(b_rep)) * tau[TS >= 1])
print("\ndeterministic reported daily rate t=1,8,15,22,29:",
      [round(float(det_rep[i - 1]), 1) for i in (1, 8, 15, 22, 29)])
print("DRC cumulative cases medians:", [round(draws["DRC"]["cases_cum"][str(d)][2]) for d in DAYS])
print("DRC weekly-new cases medians:", [round(draws["DRC"]["cases_new"][str(d)][2]) for d in DAYS])
print("DRC cumulative deaths medians:", [round(draws["DRC"]["deaths_cum"][str(d)][2]) for d in DAYS])
print("DRC weekly-new deaths medians:", [round(draws["DRC"]["deaths_new"][str(d)][2]) for d in DAYS])
print("cumulative CFR path:", [round(draws["DRC"]["cum_cfr_median"][str(d)], 4) for d in DAYS])
print("\nturning points cases:", json.dumps({k: {kk: round(vv, 3) for kk, vv in v.items()}
                                            for k, v in tp_cases.items()}, indent=1))
print("turning points deaths:", json.dumps({k: {kk: round(vv, 3) for kk, vv in v.items()}
                                            for k, v in tp_deaths.items()}, indent=1))
print("\nunderreporting DRC cases q:", [round(x, 3) for x in draws["underreporting"]["DRC"]["cases"]])
print("underreporting DRC deaths q:", [round(x, 3) for x in draws["underreporting"]["DRC"]["deaths"]])
print("true CFR q:", [round(x, 3) for x in draws["underreporting"]["true_cfr"]])
print("implied true cases q:", [round(x) for x in draws["underreporting"]["implied_true_cases"]])
print("\nspillover imported +4:", {k: round(v["imported"][3], 4) for k, v in spill.items()})
print("spillover local +4:", {k: round(v["local"][3], 4) for k, v in spill.items()})
