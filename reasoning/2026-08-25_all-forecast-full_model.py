"""
2026-08-25 combined BDBV forecast -- ONE Monte Carlo, five coherent deliverables.

Shared frame (identical in every CSV that carries the column)
  forecast_date        2026-08-25 (Tue)
  anchor_date          2026-08-22 (Sat)   DRC 5,514 confirmed cases / 2,642 confirmed
                                          deaths (INSP SitRep n0100, reporting day
                                          2026-08-22); Uganda 20 / 2 (MoH dashboard)
  horizons +1..+4      Sunday week-endings 2026-08-30, 09-06, 09-13, 09-20
  days_from_anchor     8, 15, 22, 29
  current_week_ending  2026-08-23
  affected set         DRC; Uganda
  neighbour set        Republic of the Congo, Central African Republic, South Sudan,
                       Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya

Every deliverable is derived from the SAME simulated paths and the SAME
reporting-rate draws, so the Step-4 coherence relations hold by construction.

--- Outbreak data: in-repo only -------------------------------------------------
  data/processed/DRC_numerical_data_daily.csv (+ _metadata.json)   INSP SitRep daily
  data/spread-summaries/spread_summary.json                        INSP SitRep narrative
  data/context-summaries/context_summary.json                      surveillance quality
  data/npi-summaries/npi_summary.json                              PoE / contact tracing
  data/pharma-summaries/pharma_summary.json                        Ervebo arrival
  data/web_research/{effectiveness,acceptance,other_findings}_summary.json
  data/raw/bdbv2026_mobility_data/                                 PoE passenger volumes
  data/processed/uganda/*.csv                                      Uganda MoH

--- Methods / parameters: web (cited; no outbreak figures taken from the web) -----
  WHO Ebola Response Team, NEJM 2014 -- generation interval gamma mean 15.3 d sd 9.3 d
      https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
  Wallinga & Lipsitch 2007 -- R = (1 + r*Tg/kappa)^kappa for a gamma generation interval
  Althaus, Lancet Infect Dis 2015 -- EVD offspring NB dispersion k = 0.18 (0.10-0.26)
      https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext
  CDC EID 21(8) 2015 -- branching-process outbreak risk after an EVD introduction,
      controlled Rc 0.1-0.3   https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article
  Hoehle & an der Heiden, Biometrics 2014; Lawless 1994 -- nowcasting the reporting
      triangle under right truncation
      https://staff.math.su.se/hoehle/pubs/hoehle_anderheiden2014-preprint.pdf
  CDC MMWR Suppl 63(3) 2014 -- 2.5x underreporting correction factor, West Africa
      https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm
  Dalziel et al., PLOS NTD 2018 -- spatiotemporally varying EVD reporting rates
      https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161
  Chamla et al., Lancet Infect Dis 2026 -- spillover METHOD (daily Poisson importation
      hazard = infectious prevalence x cross-border mobility x PoE detection
      x travel-while-infectious).  Method only; no numeric output of that study used.
      https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext
  Bundibugyo historical CFR ~25% (Uganda 2007) and ~36-58% (DRC/Isiro 2012)
      https://www.cdc.gov/ebola/faq/index.html
"""
import json, math, os, csv, datetime
import numpy as np
from scipy.stats import gamma as gammad

rng = np.random.default_rng(20260825)
N = 300_000
ROOT = '/home/user/Ebola-Forecast-Claude-all-data-Full'
FIT  = json.load(open(os.path.join(ROOT, 'reasoning/2026-08-25_all-forecast-full_fit.json')))

FORECAST_DATE, ANCHOR_DATE, CUR_WEEK_END = '2026-08-25', '2026-08-22', '2026-08-23'
HORIZ = [('+1', '2026-08-30', 8), ('+2', '2026-09-06', 15),
         ('+3', '2026-09-13', 22), ('+4', '2026-09-20', 29)]
HD = np.array([h[2] for h in HORIZ])
A_C, A_D = FIT['anchor_cases'], FIT['anchor_deaths']       # 5514, 2642
U_C, U_D = 20, 2
LAST7_C, LAST7_D = FIT['last7']['cases'], FIT['last7']['deaths']   # 569, 317
DOW = 1 + 0.5 * (np.array(FIT['dow_cases']) - 1)           # empirical-Bayes shrunk 50%
H = 29

# =============================================================================
# 1  DRC reported-incidence paths -- Bayesian averaging over five current-regime
#    estimators of the DOW-adjusted NB log-linear fit to daily reported new
#    confirmed cases (gap intervals merged with their catch-up day).
# =============================================================================
#     label                     alpha(level/day)  beta/day   se_a    se_b   phi    weight
WIN = [
    ('long 07-13, 07-22 batch out', 90.74,  0.00635, 0.0774, 0.00357, 23.48, 0.12),
    ('27 d from 07-27',             88.53,  0.00557, 0.0802, 0.00636, 36.53, 0.23),
    ('22 d from 07-31',             88.64,  0.00576, 0.0868, 0.00758, 33.10, 0.23),
    ('18 d from 08-04',             81.99, -0.00801, 0.0989, 0.01225, 36.43, 0.19),
    ('local level, trailing 7 d',   LAST7_C / 7.0, 0.0, 0.1000, 0.00900, 30.00, 0.23),
]
wts = np.array([x[6] for x in WIN]); wts /= wts.sum()
pk = rng.choice(len(WIN), size=N, p=wts)
alpha = np.log(np.array([WIN[i][1] for i in pk])) + rng.normal(0, 1, N) * np.array([WIN[i][3] for i in pk])
beta  = np.array([WIN[i][2] for i in pk]) + rng.normal(0, 1, N) * np.array([WIN[i][4] for i in pk])
phi   = np.array([WIN[i][5] for i in pk])
print('model-averaged current level %.2f/day (weekly %.0f), growth %+.2f%%/week'
      % (sum(w * x[1] for w, x in zip(wts, WIN)),
         7 * sum(w * x[1] for w, x in zip(wts, WIN)),
         100 * (math.exp(7 * sum(w * x[2] for w, x in zip(wts, WIN))) - 1)))

DAMP_TAU, SIG_W = 40.0, 0.020
t = np.arange(1, H + 1)
damp = DAMP_TAU * (1 - np.exp(-t / DAMP_TAU))
# regime-break component: with prob 0.10 the growth rate steps (control gains or a
# new-focus flare) part-way through the window -- history shows both (07-22 batch and
# the 07-26 -> 08-02 fall, the mid-August Nizi/Kasenyi strike, two new health zones
# in the last week).
brk_p = rng.random(N) < 0.14
brk_day = rng.integers(7, 26, N)
brk_mag = rng.normal(0, 0.026, N) * brk_p
step = np.clip(t[None, :] - brk_day[:, None], 0, None) * brk_mag[:, None]
# The random walk is LATENT process noise (real week-to-week movement in
# transmission and in detection effort: new health zones, responder strikes, lab
# decentralisation), so it belongs to the trend, not to the reporting artifacts.
log_mu_lat = alpha[:, None] + beta[:, None] * damp[None, :] + step \
           + np.cumsum(rng.normal(0, SIG_W, size=(N, H)), axis=1)
# Ascertainment drift: a change in DETECTION moves reported counts without moving
# transmission (Ituri test positivity has fallen from 38-63% in mid-July to 16-27%
# now as proximity laboratories come on line; conversely responder strikes and
# non-transmitting health zones cut detection).  It belongs to the REPORTED path,
# not to the transmission regime used for turning-point classification.
asc = rng.normal(0.0, 0.004, N)
log_mu = log_mu_lat + asc[:, None] * t[None, :]
dowf = np.array([DOW[(datetime.date.fromisoformat(ANCHOR_DATE) + datetime.timedelta(days=int(d))).weekday()]
                 for d in t])
mu_c = np.clip(np.exp(log_mu) * dowf[None, :], 1e-3, None)
new_c = rng.negative_binomial(phi[:, None] * np.ones_like(mu_c),
                              phi[:, None] / (phi[:, None] + mu_c)).astype(float)

# Retrospective batch reconciliation.  WHO quantified one episode: of the 839
# confirmed cases added in the week to 26 July, 272 (32.4%) and of the 470 deaths
# 174 (37.0%) came from retrospective reconciliation rather than new infections.
batch_day = np.zeros((N, H), bool)
for wk in range(5):
    lo, hi = wk * 7, min(wk * 7 + 7, H)
    if lo >= H: break
    hit = rng.random(N) < 0.12
    frac = np.exp(rng.normal(math.log(0.22), 0.55, N))
    day = rng.integers(lo, hi, N)
    new_c[np.arange(N), day] += hit * frac * new_c[:, lo:hi].sum(axis=1)
    batch_day[np.arange(N), day] |= hit
    # downward harmonisation (INSP has removed cases/deaths on reconciliation:
    # North Kivu 44 -> 40 on 11 June, two Katwa deaths removed on 26 July)
    neg = rng.random(N) < 0.06
    nfrac = np.clip(rng.normal(0.07, 0.03, N), 0.0, 0.20)
    dayn = rng.integers(lo, hi, N)
    new_c[np.arange(N), dayn] -= neg * nfrac * new_c[:, lo:hi].sum(axis=1)
new_c = np.clip(new_c, 0, None)

# deaths: 3-day-lagged incident CFR (most deaths ARE the detection event -- ~58%
# of confirmed deaths are community deaths confirmed by post-mortem swab)
LAG = 3
cfr_inc = np.clip(rng.normal(0.545, 0.045, N), 0.42, 0.66)
pre = np.repeat(np.exp(alpha)[:, None], LAG, axis=1)       # each path's own current level
lagged = np.concatenate([pre, new_c[:, :H - LAG]], axis=1)
# incident-CFR drift: care access, community-death detection and the mix of
# post-mortem vs in-centre confirmations all move slowly -> small random walk
cfr_path = cfr_inc[:, None] * np.exp(np.cumsum(rng.normal(0, 0.005, size=(N, H)), axis=1))
cfr_path = np.clip(cfr_path, 0.35, 0.72)
phi_d = 55.0
new_d = rng.negative_binomial(phi_d, phi_d / (phi_d + np.clip(cfr_path * lagged, 1e-3, None))).astype(float)

cum_c, cum_d = np.cumsum(new_c, axis=1), np.cumsum(new_d, axis=1)

# =============================================================================
# 2  Uganda -- chain closed 2026-07-28; re-importation hazard only
# =============================================================================
K_OFF = 0.18                                        # Althaus 2015
lam_U = rng.gamma(0.5, 1.6 / 9.0, N)                # per week; Jeffreys on 0/9 weeks x1.6
RC_UG = np.clip(rng.normal(0.55, 0.18, N), 0.05, 1.6)
def total_cluster(n0, Rc):
    tot = np.zeros(len(n0)); cur = n0.astype(float).copy()
    for _ in range(12):
        a = cur > 0
        if not a.any(): break
        tot[a] += cur[a]
        nxt = np.zeros(len(cur))
        nxt[a] = rng.negative_binomial(K_OFF * cur[a], K_OFF / (K_OFF + Rc[a]))
        cur = np.minimum(nxt, 300)
    return tot
ug_new_c = np.zeros((N, H))
imp = rng.poisson(lam_U[:, None] / 7.0 * np.ones((1, H)))
for d in range(H):
    who = np.where(imp[:, d] > 0)[0]
    if not len(who): continue
    sz = total_cluster(imp[who, d], RC_UG[who]).astype(int)
    nd = min(14, H - d)
    pv = np.full(nd, 1.0 / nd)
    spread = rng.multinomial(1, pv, size=(len(who),)) * 0
    for j, s in enumerate(sz):                        # exact multinomial per path
        if s > 0:
            spread[j] = rng.multinomial(int(s), pv)
    ug_new_c[np.ix_(who, np.arange(d, d + nd))] += spread
cfr_ug = np.clip(rng.beta(2.2, 7.8, N), 0.02, 0.75)   # Uganda realized 2/20
ug_new_d = rng.binomial(ug_new_c.astype(int), cfr_ug[:, None]).astype(float)
ug_cum_c, ug_cum_d = np.cumsum(ug_new_c, axis=1), np.cumsum(ug_new_d, axis=1)
print('Uganda P(>=1 re-imported confirmed case) by +1/+2/+3/+4 = '
      + ' '.join(f'{(ug_cum_c[:, d-1] > 0).mean():.4f}' for d in HD))

# =============================================================================
# 3  Underreporting nowcast (present state, keyed to anchor_date)
# =============================================================================
S_COMM = 185.0 / 317.0                                # community share of confirmed deaths, 08-16..22
alert_capture = np.clip(rng.beta(11, 4, N), 0.30, 0.98)
swab_yield    = np.clip(rng.normal(0.624, 0.09, N), 0.30, 0.95)   # 56/103,62/82,45/82,60/93
a_c = np.clip(alert_capture * swab_yield, 0.12, 0.95)
r_D = a_c / (a_c * (1 - S_COMM) + S_COMM)             # closed form (see reasoning .md)
r_C = np.clip(np.exp(rng.normal(math.log(0.365), 0.30, N)), 0.12, 0.88)
CFR_REP = A_D / A_C
lw = -0.5 * ((np.log(CFR_REP * r_C / r_D) - math.log(0.32)) / 0.35) ** 2   # BDBV true-CFR prior
lw -= lw.max(); wt = np.exp(lw); wt /= wt.sum()
keep = rng.choice(N, size=N, p=wt)
r_C, r_D, a_c = r_C[keep], r_D[keep], a_c[keep]
implied_cfr = CFR_REP * r_C / r_D
hidden_U = rng.gamma(1.25, 2.1, N)
r_C_U = U_C / (U_C + hidden_U)
r_D_U = U_D / (U_D + hidden_U * np.clip(rng.normal(0.30, 0.09, N), 0.08, 0.65))
print('reporting rate medians  DRC cases %.3f deaths %.3f | Uganda cases %.3f deaths %.3f'
      ' | implied true CFR %.3f' % (np.median(r_C), np.median(r_D),
                                    np.median(r_C_U), np.median(r_D_U), np.median(implied_cfr)))

# =============================================================================
# 4  Late reporting -- backfill of the cohort week ending 2026-08-23
# =============================================================================
def backfill(rho0_med, rho0_sd, r, decay):
    rho0 = np.clip(rng.normal(rho0_med, rho0_sd, N), 0.25, 0.97)
    rem = 1 - rho0
    sh = np.array([decay ** i for i in range(4)]); sh /= sh.sum()
    resid = np.clip(rng.beta(2.0, 60.0, N), 5e-4, 0.10)
    rho = np.zeros((N, 5)); rho[:, 0] = rho0
    for k in range(4):
        rho[:, k + 1] = rho[:, k] + rem * (1 - resid) * sh[k]
    return (1 - rho[:, 0] * r,
            np.stack([(rho[:, k + 1] - rho[:, k]) * r for k in range(4)], 1),
            np.stack([1 - rho[:, k + 1] * r for k in range(4)], 1))
LATE = {
    ('DRC', 'cases'):    backfill(0.700, 0.085, r_C,   0.60),
    ('DRC', 'deaths'):   backfill(0.690, 0.095, r_D,   0.55),
    ('Uganda', 'cases'): backfill(0.865, 0.070, r_C_U, 0.70),
    ('Uganda', 'deaths'):backfill(0.845, 0.080, r_D_U, 0.65),
}

# =============================================================================
# 5  Spillover to the nine land-border neighbours of {DRC, Uganda}
# =============================================================================
NEIGH = [   # name, exposure weight, controlled Rc for onward transmission
    ('South Sudan',              1.00, 0.90),
    ('Rwanda',                   0.45, 0.30),
    ('Central African Republic', 0.32, 0.90),
    ('Republic of the Congo',    0.30, 0.50),
    ('Burundi',                  0.16, 0.60),
    ('Kenya',                    0.15, 0.30),
    ('Tanzania',                 0.12, 0.50),
    ('Zambia',                   0.07, 0.40),
    ('Angola',                   0.07, 0.50),
]
H_TOTAL = 0.288                                        # combined 29-day hazard, all nine
wsum = sum(x[1] for x in NEIGH)
base_daily_true = (LAST7_C / 7.0) / r_C
true_inc = new_c / r_C[:, None]
prev = np.empty((N, H))
for d in range(H):
    lo = max(0, d - 9)
    prev[:, d] = (true_inc[:, lo:d + 1].sum(1) + (10 - (d - lo + 1)) * base_daily_true) / (10 * base_daily_true)
cum_prev = np.cumsum(prev, 1)
KAP, SCL = (15.3 / 9.3) ** 2, 9.3 ** 2 / 15.3
SI = gammad.cdf(np.arange(0, H + 1), KAP, scale=SCL)

spill, any_imp_free, any_loc_free = {}, np.zeros((N, H)), np.zeros((N, H))
for name, wi, rc in NEIGH:
    lam_day = (H_TOTAL * wi / wsum) / 29.0
    cumh = lam_day * cum_prev
    p_imp = 1 - np.exp(-cumh)
    p_onward = 1 - (1 + rc / K_OFF) ** (-K_OFF)
    m_off = rc / p_onward                              # E[offspring | >=1]
    lam_loc = np.zeros((N, H))
    for d in range(H):
        # P(first onward infection within d-s days) = 1-(1-F(d-s))^m  (min of m draws)
        kern = 1 - (1 - SI[:d + 1][::-1]) ** m_off
        lam_loc[:, d] = (lam_day * prev[:, :d + 1] * kern[None, :]).sum(1)
    p_loc = np.minimum(1 - np.exp(-lam_loc * p_onward), p_imp)
    spill[name] = (p_imp, p_loc)
    any_imp_free += -np.log(np.clip(1 - p_imp, 1e-12, None))
    any_loc_free += -np.log(np.clip(1 - p_loc, 1e-12, None))
spill['ANY_NEIGHBOUR'] = (1 - np.exp(-any_imp_free), 1 - np.exp(-any_loc_free))
for n, (a, b) in spill.items():
    print(f'  {n:26s} imp+4={a[:,28].mean():.4f}  loc+4={b[:,28].mean():.4f}')

# =============================================================================
# 6  Turning points -- endpoint regime classification on 7-day-equivalent weekly new
# =============================================================================
def roll7(x):
    c = np.cumsum(np.concatenate([np.zeros((x.shape[0], 1)), x], 1), 1)
    return c[:, 7:] - c[:, :-7]                        # window ending day 7..H -> idx 0..H-7
# Regimes are classified on the LATENT trend (DOW-neutral, NB-noise-free, batch-free)
# so that reporting artifacts -- weekday effects, the 08-22 single-day dip, batch
# reconciliation -- are not read as turns.  Ref: separating reporting artifacts from
# real turns is the explicit requirement of the turning-point deliverable.
lat_c = np.exp(log_mu_lat)
lat_d = np.concatenate([np.repeat(np.exp(alpha)[:, None], LAG, 1), lat_c[:, :H - LAG]], 1) * cfr_path
R7_C, R7_D = roll7(lat_c), roll7(lat_d)
# the reference level "now" is itself estimated from noisy data (last observed week
# 569, model-averaged level 601, 14-day rolling mean 628): +-4.5% reference noise
ref_eps = rng.normal(0, 0.045, N)
W_NOW_C = 7 * np.exp(alpha + ref_eps)                  # per path
W_NOW_D = W_NOW_C * cfr_inc
G_WK = 7 * sum(w * x[2] for w, x in zip(wts, WIN))     # log growth per week, current regime
DELTA = math.log(1.15)

def regimes(R7, W_now):
    out = {}
    run_max = np.maximum.accumulate(R7, axis=1)
    run_min = np.minimum.accumulate(R7, axis=1)
    for hz, hdate, dd in HORIZ:
        col = dd - 7
        x = np.log(R7[:, col] / W_now)
        M = np.log(run_max[:, col] / W_now)
        m = np.log(run_min[:, col] / W_now)
        mu = G_WK * dd / 7.0
        reac = x >= mu + DELTA
        peak = (~reac) & (x <= min(mu - DELTA, -math.log(1.12)))
        # a distinguishable turn inside the window that nets out flat
        plat = (~reac) & (~peak) & (np.abs(x) <= math.log(1.10)) & \
               ((M - x >= math.log(1.10)) | (x - m >= math.log(1.10)))
        cont = ~(reac | peak | plat)
        out[hz] = dict(reacceleration=reac.mean(), peak_decline=peak.mean(),
                       plateau=plat.mean(), continued_trend=cont.mean())
    return out
TP = {('DRC', 'cases'): regimes(R7_C, W_NOW_C), ('DRC', 'deaths'): regimes(R7_D, W_NOW_D)}
# deaths lag cases by 3 days, so a death-side regime change is always the case-side
# change seen 3 days earlier plus a slow CFR drift: enforce death <= case explicitly.
for hz, _, _ in HORIZ:
    ca = 1 - TP[('DRC', 'cases')][hz]['continued_trend']
    da = 1 - TP[('DRC', 'deaths')][hz]['continued_trend']
    if da > ca and da > 0:
        f = ca / da
        for e in ('reacceleration', 'peak_decline', 'plateau'):
            TP[('DRC', 'deaths')][hz][e] *= f
        TP[('DRC', 'deaths')][hz]['continued_trend'] = 1 - ca

# Uganda: current regime is zero incidence (chain closed 2026-07-28)
ug_r7 = roll7(ug_new_c); ug_r7d = roll7(ug_new_d)
def regimes_zero(R7):
    run_max = np.maximum.accumulate(R7, axis=1); out = {}
    for hz, hdate, dd in HORIZ:
        col = dd - 7
        up = R7[:, col] > 0
        rebounded = (~up) & (run_max[:, col] > 0)
        out[hz] = dict(reacceleration=up.mean(), plateau=rebounded.mean(),
                       peak_decline=0.0, continued_trend=1 - up.mean() - rebounded.mean())
    return out
TP[('Uganda', 'cases')]  = regimes_zero(ug_r7)
TP[('Uganda', 'deaths')] = regimes_zero(ug_r7d)

json.dump(dict(W_NOW_C=float(np.mean(W_NOW_C)), W_NOW_D=float(np.mean(W_NOW_D)),
               G_WK=float(G_WK), level=float(sum(w * x[1] for w, x in zip(wts, WIN)))),
          open(os.path.join(ROOT, 'reasoning/2026-08-25_all-forecast-full_frame.json'), 'w'), indent=1)

# =============================================================================
# 7  Save everything for the CSV writer
# =============================================================================
np.savez_compressed('/tmp/bdbv_sim_2026-08-25.npz',
    drc_new_c=np.stack([cum_c[:, d - 1] - (cum_c[:, HD[i - 1] - 1] if i else 0)
                        for i, d in enumerate(HD)], 1),
    drc_new_d=np.stack([cum_d[:, d - 1] - (cum_d[:, HD[i - 1] - 1] if i else 0)
                        for i, d in enumerate(HD)], 1),
    drc_cum_c=np.stack([cum_c[:, d - 1] for d in HD], 1),
    drc_cum_d=np.stack([cum_d[:, d - 1] for d in HD], 1),
    ug_new_c=np.stack([ug_cum_c[:, d - 1] - (ug_cum_c[:, HD[i - 1] - 1] if i else 0)
                       for i, d in enumerate(HD)], 1),
    ug_new_d=np.stack([ug_cum_d[:, d - 1] - (ug_cum_d[:, HD[i - 1] - 1] if i else 0)
                       for i, d in enumerate(HD)], 1),
    ug_cum_c=np.stack([ug_cum_c[:, d - 1] for d in HD], 1),
    ug_cum_d=np.stack([ug_cum_d[:, d - 1] for d in HD], 1),
    r_C=r_C, r_D=r_D, r_C_U=r_C_U, r_D_U=r_D_U, implied_cfr=implied_cfr,
    **{f'late_{c}_{m}_{k}': v
       for (c, m), tup in LATE.items()
       for k, v in zip(('un0', 'late', 'still'), tup)},
    **{f'sp_imp_{n.replace(" ", "_")}': v[0][:, HD - 1] for n, v in spill.items()},
    **{f'sp_loc_{n.replace(" ", "_")}': v[1][:, HD - 1] for n, v in spill.items()},
)
json.dump({f'{c}|{m}': v for (c, m), v in TP.items()},
          open('/tmp/bdbv_tp_2026-08-25.json', 'w'), indent=1)

print('\n--- DRC cumulative (anchor + increment) ---')
for i, (hz, hd, dd) in enumerate(HORIZ):
    qc = np.percentile(cum_c[:, dd - 1], [5, 25, 50, 75, 95])
    qd = np.percentile(cum_d[:, dd - 1], [5, 25, 50, 75, 95])
    print(f'  {hz} {hd}: cases {(A_C+qc).round(0)}   deaths {(A_D+qd).round(0)}')
cfr4 = (A_D + cum_d[:, 28]) / (A_C + cum_c[:, 28])
print('  cumulative CFR at +4 (5/25/50/75/95):', np.percentile(cfr4, [5,25,50,75,95]).round(4))
print('\n--- turning points ---')
for k, v in TP.items():
    print(' ', k, {hz: {e: round(p, 3) for e, p in d.items()} for hz, d in v.items()})
