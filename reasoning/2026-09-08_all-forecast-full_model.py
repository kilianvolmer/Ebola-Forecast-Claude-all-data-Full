#!/usr/bin/env python3
"""
2026 BDBV outbreak - combined five-deliverable forecast, forecast_date 2026-09-08.
STAGE 2: one shared Monte Carlo producing all five deliverables from the same paths
and the same reporting-rate draws, so the Step-4 coherence relations hold structurally.

Writes  reasoning/2026-09-08_all-forecast-full_draws.json  and  ..._frame.json.
Seed 20260908.

Method sources (web; method / parameter only - no outbreak figure from the web):
  Wallinga & Lipsitch, Proc R Soc B 274:599 (2007)   r -> R, gamma generation interval
    https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754
  WHO Ebola Response Team, NEJM 371:1481 (2014)      serial interval 15.3 d (sd 9.3)
  Nash et al., Lancet Infect Dis, 7 Aug 2024         pooled SI 15.4 d, onset-to-death 9.3 d
    https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract
  Althaus, Lancet Infect Dis 15:507 (2015)           EVD offspring NB dispersion k = 0.18
    https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext
  Hoehle & an der Heiden, Biometrics 70:993 (2014)   reporting-triangle nowcast under
    https://pubmed.ncbi.nlm.nih.gov/24930473/        right truncation (3.5 rho_k structure)
  CDC, Emerg Infect Dis 21(8) 2015                   branching-process outbreak risk after
    https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article   an EVD introduction
"""
import json, math, os
from datetime import date, timedelta

import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT = json.load(open(os.path.join(ROOT, "reasoning/2026-09-08_all-forecast-full_fit.json")))

RNG = np.random.default_rng(20260908)
NP = 200_000                      # paths

# ----------------------------------------------------------------- 1. shared frame
FORECAST_DATE = date(2026, 9, 8)          # run context (Tuesday)
ANCHOR_DATE = date(2026, 9, 5)            # latest reliable reporting day, INSP SitRep n.114
HORIZ = [date(2026, 9, 13), date(2026, 9, 20), date(2026, 9, 27), date(2026, 10, 4)]
DAYS = [(h - ANCHOR_DATE).days for h in HORIZ]           # 8, 15, 22, 29
CURRENT_WEEK_ENDING = date(2026, 9, 6)    # most recent (just-closed) Sunday reporting week
assert all(h.weekday() == 6 for h in HORIZ), "horizons must be Sundays"
assert CURRENT_WEEK_ENDING.weekday() == 6
assert all(h >= FORECAST_DATE for h in HORIZ)

ANCHOR = FIT["anchor"]
A_C, A_D = ANCHOR["DRC"]["cases"], ANCHOR["DRC"]["deaths"]
U_C, U_D = ANCHOR["Uganda"]["cases"], ANCHOR["Uganda"]["deaths"]
NDAY = DAYS[-1]                                            # 29

AFFECTED = ["DRC", "Uganda"]
NEIGHBOURS = ["Republic of the Congo", "Central African Republic", "South Sudan",
              "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

# ------------------------------------------------------- 2. trend mixture (cases)
# Bayesian model averaging over six NB log-linear windows fitted in stage 1.
# Weights (documented in the reasoning file):
#   0.18 long window 07-13  - spans the whole post-peak period, anchors against
#                             over-reading either the late-August dip or the rebound
#   0.14 / 0.12 / 0.10      - 07-27 / 08-03 / 08-10, the windows that carry the dip
#   0.31 08-17              - three weeks, brackets dip AND rebound: best balanced
#   0.15 08-24              - most recent, but only 13 intervals and contaminated by a
#                             North Kivu level step, so deliberately not dominant
WIN = ["2026-07-13", "2026-07-27", "2026-08-03", "2026-08-10", "2026-08-17", "2026-08-24"]
WGT = np.array([0.18, 0.14, 0.12, 0.10, 0.31, 0.15])
assert abs(WGT.sum() - 1) < 1e-12

fa, fb, fsa, fsb, fcov, fphi = [], [], [], [], [], []
for w in WIN:
    f = FIT["fits"][w + "|cases"]
    fa.append(f["a"]); fb.append(f["b"]); fsa.append(f["se_a"])
    fsb.append(f["se_b"]); fcov.append(f["cov_ab"]); fphi.append(f["phi"])
fa, fb, fsa, fsb, fcov, fphi = map(np.asarray, (fa, fb, fsa, fsb, fcov, fphi))

wsel = RNG.choice(len(WIN), size=NP, p=WGT)
# joint normal draw from each window's asymptotic posterior
z1, z2 = RNG.standard_normal(NP), RNG.standard_normal(NP)
sa, sb, cab = fsa[wsel], fsb[wsel], fcov[wsel]
rho = np.clip(cab / (sa * sb), -0.999, 0.999)
alpha = fa[wsel] + sa * z1
beta = fb[wsel] + sb * (rho * z1 + np.sqrt(1 - rho ** 2) * z2)
phi = fphi[wsel]

# extra level uncertainty: the last two weeks disagree (516 then ~582 DOW-adjusted),
# the model-averaged anchor level is 81.6/day against a trailing-7d 80.4/day
alpha = alpha + RNG.normal(0.0, 0.045, NP)

# right-truncation / backfill slope correction.  Small and positive: the DRC series is a
# publication-date cumulative so there is little strict right truncation, but ~17% of a
# cohort's eventual reports still arrive after its week closes (3.5), which biases a
# window slope downward.  Much smaller than the 2026-09-01 round because the newest six
# days are the highest of the last three weeks - there is no visible recent dip to correct.
beta = beta + RNG.normal(0.0008, 0.0010, NP)

TG_MEAN, TG_SD = FIT["tg"]["mean"], FIT["tg"]["sd"]
KAPPA = FIT["tg"]["kappa"]
b_hat = float(np.average(fb, weights=WGT)) + 0.0008
g_week = math.exp(b_hat * 7) - 1
Rt_hat = (1 + b_hat * TG_MEAN / KAPPA) ** KAPPA
print("central beta %.6f /day = %+.2f%%/week, Rt = %.3f, level %.2f/day"
      % (b_hat, 100 * g_week, Rt_hat, math.exp(float(np.average(fa, weights=WGT)))))

# damping of the fitted exponential (a 4-week straight extrapolation of a 2-3 week window
# overshoots; here the specific mechanisms are the US$1.3bn 180-day operational reset
# launched 4 Sep 2026 and the fact that a 77% one-week jump in North Kivu is partly a
# case-finding level step, not sustainable transmission)
TDAMP = 42.0
t = np.arange(1, NDAY + 1)
tau = TDAMP * (1 - np.exp(-t / TDAMP))
tau_lag = TDAMP * (1 - np.exp(-(t - 3) / TDAMP))          # for the 3-day death lag

# latent random walk
RW_SD = 0.020
rw = np.cumsum(RNG.normal(0, RW_SD, (NP, NDAY)), axis=1)

# regime break: control gain, a new-focus flare, or the North Kivu surge taking off
P_STEP, STEP_SD = 0.22, 0.015
has_step = RNG.random(NP) < P_STEP
step_day = RNG.integers(5, 26, NP)
step_rate = RNG.normal(0, STEP_SD, NP) * has_step
step = np.maximum(t[None, :] - step_day[:, None], 0) * step_rate[:, None]

# ascertainment drift (reported path only; NOT in the latent path used for 3.2).
# Mean ~0: laboratory positivity has risen (Ituri 14.7%->~17%, North Kivu 10.1%->16-32%)
# which argues against improving detection, while alert volume and lab capacity are up.
d_asc = RNG.normal(0.0000, 0.0050, NP)

log_lat = alpha[:, None] + beta[:, None] * tau[None, :] + rw + step
lat = np.exp(log_lat)                                     # latent daily new cases
log_rep = log_lat + d_asc[:, None] * t[None, :]
rep_mu = np.exp(log_rep)

# day-of-week factor (empirical-Bayes shrunk, stage 1)
dow = np.asarray(FIT["dow_shrunk"])
dates = [ANCHOR_DATE + timedelta(days=int(x)) for x in t]
dowf = np.asarray([dow[d.weekday()] for d in dates])
rep_mu = rep_mu * dowf[None, :]

# batch reconciliation / harmonisation, applied by reporting week
week_idx = np.asarray([min((d - ANCHOR_DATE).days // 7, 4) for d in dates])
for wk in range(5):
    m = week_idx == wk
    up = RNG.random(NP) < 0.15
    upmag = np.exp(RNG.normal(math.log(0.13), 0.55, NP)) * up
    dn = RNG.random(NP) < 0.06
    dnmag = np.exp(RNG.normal(math.log(0.055), 0.45, NP)) * dn
    fac = (1 + upmag - dnmag)[:, None]
    rep_mu[:, m] = rep_mu[:, m] * fac

# negative-binomial observation on reported daily new confirmed cases
def nb(mu, k):
    k = np.broadcast_to(k, mu.shape)
    lam = RNG.gamma(shape=k, scale=mu / np.maximum(k, 1e-9))
    return RNG.poisson(lam)


cases_new = nb(rep_mu, phi[:, None])

# ------------------------------------------------------------------------- deaths
# 76.0% of confirmed deaths in the week 31 Aug-5 Sep were community deaths confirmed by
# post-mortem swab (171/225): for those the death IS the detection event, so the
# case->death reporting lag is short.  3 days, as in the previous round.
# cfr_inc centred on the lag-deconvolved recent incident death:case ratio:
#   trailing 7 d 0.469 -> 0.469 * exp(+g*3) = 0.472
CFR0 = RNG.normal(0.472, 0.045, NP)
CFR0 = np.clip(CFR0, 0.35, 0.63)
cfr_rw = np.cumsum(RNG.normal(0, 0.005, (NP, NDAY)), axis=1)
cfr = CFR0[:, None] * np.exp(cfr_rw)
cfr = np.clip(cfr, 0.30, 0.70)

# deaths are driven by the LATENT case path (deaths are far better ascertained than
# cases, so they must not inherit the case ascertainment drift) lagged 3 days
lat_lag = np.exp(alpha[:, None] + beta[:, None] * tau_lag[None, :]
                 + np.concatenate([np.zeros((NP, 3)), rw[:, :-3]], axis=1)
                 + np.concatenate([np.zeros((NP, 3)), step[:, :-3]], axis=1))
deaths_mu = cfr * lat_lag
deaths_new = nb(deaths_mu, np.full((NP, NDAY), 30.0))

cases_cum = A_C + np.cumsum(cases_new, axis=1)
deaths_cum = A_D + np.cumsum(deaths_new, axis=1)

# ------------------------------------------------------------- 3. Uganda simulation
# Uganda's chain is closed (last confirmed case 2026-06-21; MoH declaration 2026-07-28;
# WHO end-of-outbreak declaration 2026-08-25 after the full 42 days, ECDC CDTR wk 35).
# It is retained in the affected set by the task frame, so the DRC->Uganda re-importation
# hazard is carried here (and in 3.2), not in the spillover file.
# Zero re-importations in the 76 days (10.86 weeks) since 2026-06-21 under the
# closed-border / screened-entry-point regime -> Jeffreys Gamma(0.5, 10.86) per week,
# uplifted x1.55 because the North Kivu surge sits exactly on the Uganda-facing corridors
# (Mutwanga/Mpondwe 1,047 daily passengers, affected since 21 Aug with a new case 31 Aug;
#  Kamango/Busunga 1,308 daily passengers, Beni active with new cases on 5 Sep).
UG_WEEKS = (ANCHOR_DATE - date(2026, 6, 21)).days / 7.0
UG_SCALE = (1.0 / UG_WEEKS) * 1.55
ug_lam = RNG.gamma(0.5, UG_SCALE, NP)                      # per week
ug_daily = ug_lam / 7.0
ug_arr = RNG.poisson(ug_daily[:, None] * np.ones((1, NDAY)))
# each importation seeds a small chain: Rc 0.35 (Uganda's 7-1-7 response), k = 0.18
UG_RC, KDISP = 0.35, 0.18
ug_cases = np.zeros((NP, NDAY), dtype=np.int64)
ug_deaths = np.zeros((NP, NDAY), dtype=np.int64)
imp_rows, imp_days = np.nonzero(ug_arr)
if len(imp_rows):
    n_imp = ug_arr[imp_rows, imp_days]
    for rep in range(int(n_imp.max())):
        sel = n_imp > rep
        r_, d_ = imp_rows[sel], imp_days[sel]
        ug_cases[r_, d_] += 1
        # secondary cases (negative binomial offspring, one generation kept)
        sec = RNG.negative_binomial(KDISP, KDISP / (KDISP + UG_RC), size=len(r_))
        gap = RNG.gamma((TG_MEAN / TG_SD) ** 2, TG_SD ** 2 / TG_MEAN, size=len(r_))
        d2 = np.minimum(d_ + gap.astype(int), NDAY - 1)
        ok = (d_ + gap) < NDAY
        np.add.at(ug_cases, (r_[ok], d2[ok]), sec[ok])
        # deaths: CFR 0.30 (Uganda realised 2/20 confirmed but 1 probable death on
        # 21 total cases; historical BDBV 25-51%), onset-to-death 9.3 d (Nash 2024)
        died = RNG.random(len(r_)) < 0.30
        dd = np.minimum(d_ + RNG.gamma(4.0, 9.3 / 4.0, len(r_)).astype(int), NDAY - 1)
        okd = died & ((d_ + 9) < NDAY + 6)
        np.add.at(ug_deaths, (r_[okd], dd[okd]), 1)
ug_cases_cum = U_C + np.cumsum(ug_cases, axis=1)
ug_deaths_cum = U_D + np.cumsum(ug_deaths, axis=1)
print("Uganda P(>=1 new case by +k):",
      [round(float((ug_cases_cum[:, d - 1] > U_C).mean()), 4) for d in DAYS])
print("Uganda P(>=1 new death by +k):",
      [round(float((ug_deaths_cum[:, d - 1] > U_D).mean()), 4) for d in DAYS])

# ------------------------------------------------ 4. reporting rates (3.4 and 3.5)
# ---- DRC cases -------------------------------------------------------------------
# WHO 2nd IHR Emergency Committee report (meeting 18 Aug 2026, transmitted 28 Aug 2026):
#   "the true size of the epidemic is 3 to 4 times larger than reflected by surveillance
#    data"  -> r_C in [0.25, 0.333]
# Africa CDC (Yap Boum, 21 Aug 2026, AP): only 30-40% of cases detected -> [0.30, 0.40];
# Africa CDC restated on 2 Sep 2026 (AP/ABC) that the true number may be 3x recorded.
# Pushing lower this round: US CDC (2 Sep) says up to 80% of new cases occur outside known
# contacts; only ~20% of cases found through listed contacts and ~40% ever linked to a
# chain (IHR EC); health-service use down >40%; and the epidemic's centre of gravity is
# moving to North Kivu, whose reported CFR of 65.9% (1,000 cases / 659 deaths on 5 Sep)
# implies materially worse live-case ascertainment than Ituri's 45.0%.
r_C = np.exp(RNG.normal(math.log(0.300), 0.30, NP))
r_C = np.clip(r_C, 0.08, 0.90)

# ---- DRC deaths ------------------------------------------------------------------
# With s = share of confirmed deaths that are community deaths confirmed by post-mortem
# swab, D_f facility deaths fully ascertained and a_c the ascertainment of community
# deaths:  reported community deaths = s/(1-s) * D_f  regardless of a_c, and
#          r_D = a_c / (a_c*(1-s) + s).
# s: 171/225 = 0.760 in the week 31 Aug-5 Sep, 342/495 = 0.691 over the fortnight;
#    RFI (1 and 4 Sep 2026) "more than seven deaths in ten in the preceding week".
# swab yield: Ituri death-alert operations 18-21 Aug, bodies swabbed / death alerts
#    56/103, 62/82, 45/82, 60/93 -> 0.624.
# alert capture: lowered again this round - 42 bodies in Ituri could not be tested
#    because communities refused sampling (early Sep), refusals documented in North Kivu.
s_sh = np.clip(RNG.normal(0.720, 0.035, NP), 0.45, 0.90)
yield_ = np.clip(RNG.normal(0.624, 0.070, NP), 0.25, 0.95)
capture = RNG.beta(8.5, 5.5, NP)
a_c = np.clip(capture * yield_, 0.05, 0.95)
r_D = a_c / (a_c * (1 - s_sh) + s_sh)
r_D = np.clip(r_D, 0.10, 0.95)

# ---- joint reweighting on a plausible true CFR ------------------------------------
# reported cumulative CFR 3175/6604 = 0.4808;  true CFR = 0.4808 * r_C / r_D
# prior: logNormal(median 0.335, sigma 0.30) truncated to [0.18, 0.62], spanning the
# 25-51% historical BDBV range (BMC Infect Dis scoping review 9 Jul 2026; CDC MMWR
# 11 Jun 2026 cites 25-50%) with an uplift for very poor care access.
rep_cfr = A_D / A_C
true_cfr = rep_cfr * r_C / r_D
lw = np.exp(-0.5 * ((np.log(true_cfr) - math.log(0.335)) / 0.30) ** 2)
lw = np.where((true_cfr >= 0.18) & (true_cfr <= 0.62), lw, 0.0)
lw = lw / lw.sum()
idx = RNG.choice(NP, size=NP, p=lw)
r_C, r_D = r_C[idx], r_D[idx]
true_cfr = true_cfr[idx]
print("DRC r_C median %.3f  r_D median %.3f  true CFR median %.3f"
      % (np.median(r_C), np.median(r_D), np.median(true_cfr)))

# ---- Uganda ----------------------------------------------------------------------
# WHO weekly external situation report 12 (data to 2 Aug 2026) records 20 confirmed cases
# and 2 confirmed deaths PLUS 1 probable case and 1 probable death - 21 cases, 3 deaths.
# So the confirmed counts already fall short of the officially recognised burden by at
# least one case and one death: r_C <= 20/21 = 0.952, r_D <= 2/3 = 0.667.
H = RNG.gamma(1.1, 1.7, NP)
ug_cfr_true = np.clip(RNG.normal(0.26, 0.09, NP), 0.05, 0.60)
ug_rC = 20.0 / (21.0 + H)
ug_rD = 2.0 / (3.0 + H * ug_cfr_true)
ug_rC, ug_rD = np.clip(ug_rC, 0.05, 0.98), np.clip(ug_rD, 0.05, 0.98)

# --------------------------------------------------- 5. late reporting (3.5) rho_k
# Cohort = the OCCURRENCE week ending 2026-09-06 (the just-closed reporting week).
# rho_0 = share of that cohort's eventual reports already in the published national
# stream at the anchor (2026-09-05).  Materially lower than the 2026-09-01 round's 0.780
# because one of the cohort's seven days (Sunday 2026-09-06) is not yet published at all:
#   0.86 (six of seven days) x ~0.81 (onset-to-confirmation and reconciliation) ~ 0.70.
RHO0 = dict(DRC_cases=(0.700, 0.085), DRC_deaths=(0.675, 0.095),
            Uganda_cases=(0.880, 0.060), Uganda_deaths=(0.855, 0.070))
# The weekly catch-up hazard is itself uncertain - the deliverable asks explicitly to
# weigh "fast lab catch-up vs dragged backlog".  Drawn per path from a Beta with
# concentration 8 (sd ~0.17), so the late_report increments carry real spread.
CATCH = dict(DRC_cases=0.55, DRC_deaths=0.48, Uganda_cases=0.60, Uganda_deaths=0.55)
CATCH_CONC = 8.0


def rho_path(key):
    m, s = RHO0[key]
    r0 = np.clip(RNG.normal(m, s, NP), 0.25, 0.97)
    resid = RNG.beta(2, 60, NP)                # a residual that never closes
    ceil = np.maximum(1 - resid, r0)           # rho can never fall below where it starts
    hm = CATCH[key]
    h = RNG.beta(hm * CATCH_CONC, (1 - hm) * CATCH_CONC, NP)
    out = [r0]
    cur = r0
    for k in range(4):
        cur = cur + np.maximum(ceil - cur, 0.0) * h * math.exp(-0.35 * k)
        cur = np.minimum(cur, ceil)
        out.append(cur.copy())
    return out                                  # rho_0 .. rho_4, non-decreasing


# ------------------------------------------------------ 6. spillover (3.3) hazards
# Structure after Chamla et al., Lancet Infect Dis, 25 Jun 2026 (structure only): a daily
# Poisson importation hazard proportional to DRC infectious prevalence, weighted per
# neighbour by proximity of active transmission x movement corridor x control.
# Total calibration: zero land-border exportations to any of the nine in the whole
# outbreak (the only realised land-border spillover was to Uganda in May-June; the two
# other exportations were a medevac to Germany and an air traveller to France).
#   current-week-equivalent exposure = 6,604 / 588 = 11.2 current-weeks
#   Jeffreys Gamma(0.5, 11.2) on the combined weekly hazard -> 29-day P(any) ~ 0.145
# Uplift to Lambda = 0.290 for the 29 days, because that historical zero accumulated
# mostly before the outbreak reached the frontier provinces, because WHO's 2nd IHR EC
# report (28 Aug) calls the risk to land-border States "significant" and highest for
# South Sudan, and because national incidence is now rising rather than falling.
LAMBDA29 = 0.290
W = {  # share of Lambda
    "South Sudan": 0.400, "Rwanda": 0.165, "Central African Republic": 0.105,
    "Republic of the Congo": 0.100, "Kenya": 0.065, "Burundi": 0.060,
    "Tanzania": 0.050, "Zambia": 0.028, "Angola": 0.027,
}
assert abs(sum(W.values()) - 1) < 1e-9
RC = {  # controlled reproduction number after an importation
    "South Sudan": 0.80, "Rwanda": 0.25, "Central African Republic": 0.90,
    "Republic of the Congo": 0.60, "Kenya": 0.30, "Burundi": 0.65,
    "Tanzania": 0.50, "Zambia": 0.40, "Angola": 0.45,
}

# path-specific hazard profile: proportional to TRUE latent incidence  lat / r_C
true_inc = lat / r_C[:, None]
prof = true_inc / true_inc.sum(axis=1, keepdims=True)      # shape (NP, NDAY)
scale = true_inc.sum(axis=1) / np.mean(true_inc.sum(axis=1))
lam_tot = LAMBDA29 * scale                                  # per path, 29-day total
lam_daily = lam_tot[:, None] * prof                         # (NP, NDAY)

# generation-interval CDF for the "first of m offspring" delay
GA_SHAPE = (TG_MEAN / TG_SD) ** 2
GA_SCALE = TG_SD ** 2 / TG_MEAN


def gamma_cdf(x, shape, scale):
    from math import lgamma
    x = np.asarray(x, float) / scale
    out = np.zeros_like(x)
    m = x > 0
    xs = x[m]
    # regularised lower incomplete gamma by series / continued fraction
    a = shape
    res = np.empty_like(xs)
    ser_mask = xs < a + 1
    if ser_mask.any():
        xx = xs[ser_mask]
        ap = a
        s = np.ones_like(xx) / a
        dl = s.copy()
        for _ in range(300):
            ap += 1
            dl = dl * xx / ap
            s = s + dl
            if np.all(np.abs(dl) < np.abs(s) * 1e-12):
                break
        res[ser_mask] = s * np.exp(-xx + a * np.log(xx) - lgamma(a))
    cf_mask = ~ser_mask
    if cf_mask.any():
        xx = xs[cf_mask]
        b = xx + 1 - a
        c = np.full_like(xx, 1e300)
        d = 1.0 / b
        h = d.copy()
        for i in range(1, 300):
            an = -i * (i - a)
            b = b + 2
            d = an * d + b
            d = np.where(np.abs(d) < 1e-300, 1e-300, d)
            c = b + an / c
            c = np.where(np.abs(c) < 1e-300, 1e-300, c)
            d = 1.0 / d
            de = d * c
            h = h * de
            if np.all(np.abs(de - 1) < 1e-12):
                break
        res[cf_mask] = 1 - h * np.exp(-xx + a * np.log(xx) - lgamma(a))
    out[m] = res
    return out


spill = {}
for nb_name in NEIGHBOURS:
    rc = RC[nb_name]
    q = 1 - (1 + rc / KDISP) ** (-KDISP)                  # P(>=1 onward | importation)
    m_off = rc / q                                        # mean offspring given >=1
    lam_i = lam_daily * W[nb_name]
    cum_imp, cum_loc = [], []
    for d in DAYS:
        Li = lam_i[:, :d].sum(axis=1)
        cum_imp.append(float(np.mean(1 - np.exp(-Li))))
        # local: importation at day j, first onward infection by day d
        jj = np.arange(1, d + 1)
        Fd = gamma_cdf(d - jj, GA_SHAPE, GA_SCALE)
        Ffirst = 1 - (1 - Fd) ** m_off
        Ll = (lam_i[:, :d] * (q * Ffirst)[None, :]).sum(axis=1)
        cum_loc.append(float(np.mean(1 - np.exp(-Ll))))
    spill[nb_name] = dict(imported=cum_imp, local=cum_loc)

for ev in ("imported", "local"):
    any_ = []
    for i in range(4):
        prod = 1.0
        for nb_name in NEIGHBOURS:
            prod *= (1 - spill[nb_name][ev][i])
        any_.append(1 - prod)
    spill.setdefault("ANY_NEIGHBOUR", {})[ev] = any_
print("spillover per neighbour, imported / local at +1..+4:")
for nb_name in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    print("  %-26s imp %s  loc %s" % (nb_name,
          [round(x, 4) for x in spill[nb_name]["imported"]],
          [round(x, 4) for x in spill[nb_name]["local"]]))
for i in range(4):
    mx = max(spill[n]["imported"][i] for n in NEIGHBOURS)
    sm = sum(spill[n]["imported"][i] for n in NEIGHBOURS)
    print("  bounds +%d imported: max %.4f <= ANY %.4f <= sum %.4f"
          % (i + 1, mx, spill["ANY_NEIGHBOUR"]["imported"][i], sm))

# --------------------------------------------------------- 7. turning points (3.2)
# Regimes are classified on the LATENT transmission path (day-of-week factors, NB
# observation noise, batch reconciliation and ascertainment drift all removed), because
# the deliverable asks to separate reporting artefacts from real turns.
#   W_k    = latent incidence over the 7 days ending at horizon k
#   W_now  = 7 * exp(alpha)   (same path, so level uncertainty cancels)
#   x_k    = ln(W_k / W_now)
#   m_k    = central-regime log change = b_hat * tau(d_k)
# Bands (see reasoning file): the current regime is MILD GROWTH (Rt ~ 1.05), so
#   peak_decline     x_k <= -U            net decline of more than 5%: turned over
#   plateau          -U < x_k <= m_k - w  growth stops, no net decline: flattening
#   continued_trend  m_k - w < x_k <= m_k + w
#   reacceleration   x_k > m_k + w
# with U = ln(1.05) and w_k = 0.85*(m_k + U), which keeps all four regimes
# non-degenerate for a near-flat regime while letting continued_trend absorb ordinary
# regime-estimation uncertainty.
U = math.log(1.05)
W_now = 7.0 * np.exp(alpha)


def latent_week(dend):
    return lat[:, dend - 7:dend].sum(axis=1)


# latent weekly deaths (same latent path, 3-day lag, slow CFR drift, no observation noise)
lat_d = cfr * lat_lag
D_now = 7.0 * np.exp(alpha) * CFR0 * math.exp(b_hat * (-3))


def latent_week_d(dend):
    return lat_d[:, dend - 7:dend].sum(axis=1)


C_TOL = 0.60          # continued_trend tolerance, chosen in ..._bands.py (see reasoning)


def regimes(x, m):
    w = C_TOL * (m + U)
    pd_ = x <= -U
    pl_ = (~pd_) & (x <= m - w)
    re_ = x > m + w
    ct_ = ~(pd_ | pl_ | re_)
    return (float(ct_.mean()), float(re_.mean()), float(pl_.mean()), float(pd_.mean()))


tp = {"DRC": {"cases": [], "deaths": []}}
for i, d in enumerate(DAYS):
    m_k = b_hat * (TDAMP * (1 - math.exp(-d / TDAMP)))
    x = np.log(latent_week(d) / W_now)
    tp["DRC"]["cases"].append(regimes(x, m_k))
    m_kd = b_hat * (TDAMP * (1 - math.exp(-(d - 3) / TDAMP)))
    xd = np.log(latent_week_d(d) / D_now)
    tp["DRC"]["deaths"].append(regimes(xd, m_kd))

# Uganda: zero current incidence, so the regime taxonomy is applied structurally -
#   reacceleration = a confirmed case falls inside the 14 days (one generation interval)
#                    ending at +k;
#   plateau        = a cluster appeared and had ended by +k (the spec's up-then-down rule);
#   peak_decline   = definitionally unreachable from zero -> interior floor.
tp["Uganda"] = {"cases": [], "deaths": []}
for i, d in enumerate(DAYS):
    lo = max(d - 14, 0)
    win_c = ug_cases[:, lo:d].sum(axis=1) > 0
    ended = (ug_cases[:, :d].sum(axis=1) > 0) & (~win_c)
    re_ = float(win_c.mean())
    pl_ = float(ended.mean())
    tp["Uganda"]["cases"].append((1 - re_ - pl_ - 0.01, re_, pl_, 0.01))
    win_d = ug_deaths[:, lo:d].sum(axis=1) > 0
    ended_d = (ug_deaths[:, :d].sum(axis=1) > 0) & (~win_d)
    re_d = float(win_d.mean())
    pl_d = float(ended_d.mean())
    tp["Uganda"]["deaths"].append((1 - re_d - pl_d - 0.01, re_d, pl_d, 0.01))

print("DRC turning points (ct, reaccel, plateau, peak_decline):")
for i in range(4):
    print("  +%d cases  %s" % (i + 1, np.round(tp["DRC"]["cases"][i], 3)))
    print("  +%d deaths %s" % (i + 1, np.round(tp["DRC"]["deaths"][i], 3)))

# ------------------------------------------------------------------ 8. collect draws
Q = [5, 25, 50, 75, 95]


def qs(a):
    return [float(x) for x in np.percentile(a, Q)]


out = dict(
    frame=dict(forecast_date=FORECAST_DATE.isoformat(),
               anchor_date=ANCHOR_DATE.isoformat(),
               current_week_ending=CURRENT_WEEK_ENDING.isoformat(),
               horizon_dates=[h.isoformat() for h in HORIZ], days=DAYS,
               affected=AFFECTED, neighbours=NEIGHBOURS,
               anchor=ANCHOR, b_hat=b_hat, g_week=g_week, Rt_hat=Rt_hat,
               lambda29=LAMBDA29, weights=W, Rc=RC,
               uganda_reimport=[float((ug_cases_cum[:, d - 1] > U_C).mean()) for d in DAYS],
               uganda_data_as_of="2026-07-28",
               drc_data_as_of="2026-09-05"),
    numbers=dict(), turning_points=tp, spread=spill,
    underreporting=dict(), future_underreporting=dict(),
)

for name, cum, new in (("DRC_cases", cases_cum, cases_new),
                       ("DRC_deaths", deaths_cum, deaths_new),
                       ("Uganda_cases", ug_cases_cum, ug_cases),
                       ("Uganda_deaths", ug_deaths_cum, ug_deaths)):
    rows = []
    prev = 0
    for i, d in enumerate(DAYS):
        lo = 0 if i == 0 else DAYS[i - 1]
        rows.append(dict(horizon=i + 1, days=d,
                         cum=qs(cum[:, d - 1]),
                         new=qs(new[:, lo:d].sum(axis=1))))
    out["numbers"][name] = rows

out["underreporting"] = dict(
    DRC_cases=qs(r_C), DRC_deaths=qs(r_D),
    Uganda_cases=qs(ug_rC), Uganda_deaths=qs(ug_rD),
    DRC_true_cfr=qs(true_cfr),
    DRC_true_cases=qs(A_C / r_C), DRC_true_deaths=qs(A_D / r_D),
)

for key, r in (("DRC_cases", r_C), ("DRC_deaths", r_D),
               ("Uganda_cases", ug_rC), ("Uganda_deaths", ug_rD)):
    rho = rho_path(key)
    unrep = 1 - rho[0] * r
    still = [1 - rho[k] * r for k in range(1, 5)]
    late = [(rho[k] - rho[k - 1]) * r for k in range(1, 5)]
    out["future_underreporting"][key] = dict(
        unreported_this_week=qs(unrep),
        late=[qs(x) for x in late],
        still=[qs(x) for x in still],
    )

with open(os.path.join(ROOT, "reasoning/2026-09-08_all-forecast-full_draws.json"), "w") as fh:
    json.dump(out, fh, indent=1)
with open(os.path.join(ROOT, "reasoning/2026-09-08_all-forecast-full_frame.json"), "w") as fh:
    json.dump(out["frame"], fh, indent=1)

print("\nDRC cumulative cases medians :", [int(out["numbers"]["DRC_cases"][i]["cum"][2]) for i in range(4)])
print("DRC cumulative deaths medians:", [int(out["numbers"]["DRC_deaths"][i]["cum"][2]) for i in range(4)])
print("DRC weekly-new cases medians :", [int(out["numbers"]["DRC_cases"][i]["new"][2]) for i in range(4)])
print("DRC weekly-new deaths medians:", [int(out["numbers"]["DRC_deaths"][i]["new"][2]) for i in range(4)])
print("wrote draws + frame")
