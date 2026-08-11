#!/usr/bin/env python3
"""
2026-08-11 combined BDBV2026 forecast set -- STEP 2: ONE Monte Carlo, FIVE CSVs.

All five deliverables are produced from a single set of draws so that they cannot
disagree with each other:
  * the numbers file and the turning-point file read the SAME underlying weekly
    mean path mu(t);
  * the under-reporting file and the late-reporting file read the SAME reporting-
    rate arrays rr;
  * Uganda's spillover probabilities and Uganda's numbers rows come from the SAME
    re-introduction draws.

Inputs (produced by reasoning/2026-08-11_all-forecast-full_fit.py, which traces
every figure to an in-repo file):
    reasoning/2026-08-11_all-forecast-full_fit.json

Outputs:
    forecasts/all/numbers/2026-08-11_full.csv
    forecasts/all/turning_points/2026-08-11_full.csv
    forecasts/all/spread/2026-08-11_full.csv
    forecasts/all/underreporting/2026-08-11_full.csv
    forecasts/all/future_underreporting/2026-08-11_full.csv
"""
import json, os, csv, math, datetime as dt
import numpy as np
from scipy import optimize, stats

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full/"
FIT = json.load(open(ROOT + "reasoning/2026-08-11_all-forecast-full_fit.json"))
rng = np.random.default_rng(20260811)
N = 200_000

# ------------------------------------------------------------ shared frame ---
FORECAST_DATE = FIT["forecast_date"]          # 2026-08-11
ANCHOR_DATE   = FIT["anchor_date"]            # 2026-08-07  (INSP SitRep N.085)
HORIZ         = FIT["horizons"]               # 08-16, 08-23, 08-30, 09-06 (Sundays)
DFA           = FIT["days_from_anchor"]       # 9, 16, 23, 30
HLAB          = ["+1", "+2", "+3", "+4"]
CUR_WEEK_END  = "2026-08-09"                  # most recent reporting week (Mon-Sun)
DRC_C0, DRC_D0 = FIT["cum_cases"], FIT["cum_deaths"]        # 4209 / 1916
UG_C0,  UG_D0  = FIT["uganda_cum_cases"], FIT["uganda_cum_deaths"]   # 20 / 2
TMAX = DFA[-1]
KEFF = np.array(DFA) / 7.0                    # 1.286, 2.286, 3.286, 4.286 weeks

# =============================================================== 1. DRC path ==
# organic 7-day case rate at the anchor: week-32 nowcast, batch-stripped
L0_MED = FIT["weekly_organic_cases"][-1]      # 554.4
# SD 55 = 10 %: the Monday-Friday scaling SD (0.053 over three weeks) plus batch
# uncertainty.  This is the numbers <-> late-reporting link: unreported_this_week is
# large (~0.70 of the week's true cases), so the near-term level is genuinely uncertain.
L0 = np.clip(rng.normal(L0_MED, 55.0, N), 120, None)

R_NOW = rng.normal(0.030, 0.095, N)   # windows: 5wk +0.114, 4wk +0.051, 3wk -0.011,
                                      # 2wk +0.026, province-share-weighted +0.029
R_INF = rng.normal(-0.020, 0.060, N)  # damped-growth deceleration
PHI   = 0.75                          # per-week damping

# two regime shocks, each starting uniformly at week 1/2/3 of the horizon
def shock(p, lo, hi):
    on = rng.random(N) < p
    start = rng.integers(1, 4, N)                 # weeks
    mag = rng.uniform(lo, hi, N) * on
    return start, mag
UP_S, UP_M = shock(0.11, 0.10, 0.30)   # a new provincial epicentre igniting
DN_S, DN_M = shock(0.11, -0.25, -0.08) # the Ituri turn generalising

days = np.arange(-6, TMAX + 1)                       # -6..30 (pre-anchor for the death lag)
lam_c = np.empty((N, days.size))
logl = np.log(L0 / 7.0)
cum = np.zeros(N)
for j, u in enumerate(days):
    w = u / 7.0
    r = PHI ** max(w, 0.0) * R_NOW + (1 - PHI ** max(w, 0.0)) * R_INF
    r = r + UP_M * (w >= UP_S) + DN_M * (w >= DN_S)
    lam_c[:, j] = np.exp(logl + r * w)               # daily organic case intensity

def win(j0, j1):                                     # inclusive day-offset window
    a = np.searchsorted(days, j0); b = np.searchsorted(days, j1)
    return slice(a, b + 1)

WINS = [win(1, DFA[0])] + [win(DFA[k - 1] + 1, DFA[k]) for k in (1, 2, 3)]
Mc = np.stack([lam_c[:, w].sum(axis=1) for w in WINS], axis=1)     # organic means

# ---- deaths: 4-day report lag reproduces the fitted 0.55/0.45 weekly functional
CFR0 = np.clip(rng.normal(0.505, 0.055, N), 0.35, 0.68)   # fitted last-3-wk mean 0.518
CFR_DRIFT = rng.normal(-0.004, 0.014, N)
lam_d = np.empty_like(lam_c)
for j, u in enumerate(days):
    src = np.searchsorted(days, u - 4)
    cfr = np.clip(CFR0 + CFR_DRIFT * (u / 7.0), 0.30, 0.72)
    lam_d[:, j] = cfr * lam_c[:, max(src, 0)]
Md = np.stack([lam_d[:, w].sum(axis=1) for w in WINS], axis=1)

# ---- observation model: retrospective-reconciliation inflow + neg. binomial --
def batch(nwin):
    routine = rng.uniform(0.02, 0.07, (N, nwin)) * (np.array(DFA_W) / 7.0)
    lump = (rng.random((N, nwin)) < 0.10 * np.array(DFA_W) / 7.0) * \
           rng.lognormal(math.log(0.28), 0.55, (N, nwin))
    return 1.0 + routine + lump
DFA_W = [DFA[0]] + [DFA[k] - DFA[k - 1] for k in (1, 2, 3)]
BC, BD = batch(4), batch(4)

def nbinom(mean, size):
    p = size / (size + mean)
    return rng.negative_binomial(size, p)

new_c = nbinom(Mc * BC, 90.0)
new_d = nbinom(Md * BD, 70.0)
cum_c = DRC_C0 + np.cumsum(new_c, axis=1)
cum_d = DRC_D0 + np.cumsum(new_d, axis=1)

# ============================================== 2. Uganda re-introduction ======
# hazard: Jeffreys posterior on 0 importations in the 7.00 weeks since the last
# detected importation (mean 0.0714/wk), nudged to 0.078 for the structural upward
# pressure (4 357 Uganda-bound PoE passengers/day; Mahagi/Aru/Ariwara/Tchomia active;
# WHO's standing "high risk of re-introduction").
LAM_U = rng.gamma(1.6, 0.049, N)                       # mean 0.0784, sd 0.062
imp = rng.poisson(LAM_U[:, None] * np.array(DFA_W)[None, :] / 7.0)
seeds = rng.random((N, 4)) < 0.30                      # P(local transmission | importation)
local = np.where((imp > 0) & seeds, 1 + rng.poisson(2.5, (N, 4)), 0)
ug_new_c = imp + local
ug_pdeath = rng.beta(2.0, 8.0, N)[:, None]             # mean 0.20 (realised 2/20 = 0.10)
ug_new_d = rng.binomial(ug_new_c, np.broadcast_to(ug_pdeath, ug_new_c.shape))
ug_cum_c = UG_C0 + np.cumsum(ug_new_c, axis=1)
ug_cum_d = UG_D0 + np.cumsum(ug_new_d, axis=1)

# ================================================= 3. quantiles / CSV 3.1 =====
QS = [5, 25, 50, 75, 95]
def q(a):
    v = np.percentile(a, QS).round().astype(int)
    v = np.maximum.accumulate(v)
    return dict(lo90=int(v[0]), lo50=int(v[1]), median=int(v[2]),
                hi50=int(v[3]), hi90=int(v[4]))

os.makedirs(ROOT + "forecasts/all/numbers", exist_ok=True)
rows = []
for ctry, nc, nd, cc, cd, c0, d0 in (
        ("DRC", new_c, new_d, cum_c, cum_d, DRC_C0, DRC_D0),
        ("Uganda", ug_new_c, ug_new_d, ug_cum_c, ug_cum_d, UG_C0, UG_D0)):
    for metric, arr_new, arr_cum, base in (("cases", nc, cc, c0), ("deaths", nd, cd, d0)):
        run = base
        for k in range(4):
            snew = q(arr_new[:, k])
            if snew["median"] == 0:                 # never collapse a ~0 upper bound to zero
                snew["hi90"] = max(snew["hi90"], 1)
            run += snew["median"]                   # cumulative median == anchor + sum(new)
            scum = q(arr_cum[:, k])
            scum["median"] = run
            scum["lo50"] = min(scum["lo50"], run); scum["hi50"] = max(scum["hi50"], run)
            for key in scum:
                scum[key] = max(scum[key], base)    # cumulative can never fall below anchor
            if scum["median"] == base:
                scum["hi90"] = max(scum["hi90"], base + 1)
            scum["lo90"] = min(scum["lo90"], scum["lo50"])
            scum["hi90"] = max(scum["hi90"], scum["hi50"])
            for typ, s in (("new", snew), ("cumulative", scum)):
                rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], ctry, metric, typ,
                             HLAB[k], HORIZ[k], s["median"], s["lo50"], s["hi50"],
                             s["lo90"], s["hi90"]])
with open(ROOT + "forecasts/all/numbers/2026-08-11_full.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"])
    w.writerows(rows)
print("numbers rows:", len(rows))

# ================================================== 4. CSV 3.2 turning points =
# net change at the END of +k vs now, on the UNDERLYING (organic mean) path, so
# reporting noise and harmonisation lumps are not mistaken for changes in dynamics.
def trail7(j_end):
    return lam_c[:, win(j_end - 6, j_end)].sum(axis=1)
base7_c = trail7(0)
base7_d = lam_d[:, win(-6, 0)].sum(axis=1)

def regimes(trail_fn, base):
    out = {}
    for k in range(4):
        g = np.log(trail_fn(DFA[k]) / base) / KEFF[k]     # net average weekly log-growth
        up_thr = 0.05 + math.log(1.35) / KEFF[k]          # reacceleration band
        rea = g > up_thr
        pkd = (~rea) & (g < -0.06)                        # sustained net decline >=6 %/wk
        plt = (~rea) & (~pkd) & (g >= -0.06) & (g <= 0.02)
        con = ~(rea | pkd | plt)
        out[k] = dict(reacceleration=rea.mean(), peak_decline=pkd.mean(),
                      plateau=plt.mean(), continued_trend=con.mean())
    return out
drc_case_reg = regimes(trail7, base7_c)
drc_death_reg = regimes(lambda j: lam_d[:, win(j - 6, j)].sum(axis=1), base7_d)

# Uganda: baseline is zero incidence.  Endpoint state at +k = new confirmed cases
# in the window ending at +k.
ug_reg = {}
for k in range(4):
    nk = ug_new_c[:, k]
    prior_any = ug_new_c[:, :k].sum(axis=1) > 0 if k else np.zeros(N, bool)
    rea = nk >= 2                                        # >=2 cases in the week / chain
    plt = nk == 1                                        # single isolated importation
    pkd = (nk == 0) & prior_any                          # cluster arose earlier, extinct by +k
    con = (nk == 0) & (~prior_any)                       # still no transmission
    ug_reg[k] = dict(reacceleration=rea.mean(), plateau=plt.mean(),
                     peak_decline=pkd.mean(), continued_trend=con.mean())
ug_death_reg = {}
for k in range(4):
    nk = ug_new_d[:, k]
    prior_any = ug_new_d[:, :k].sum(axis=1) > 0 if k else np.zeros(N, bool)
    ug_death_reg[k] = dict(reacceleration=(nk >= 2).mean(), plateau=(nk == 1).mean(),
                           peak_decline=((nk == 0) & prior_any).mean(),
                           continued_trend=((nk == 0) & (~prior_any)).mean())

def finish(reg, cap=None):
    """floor at 0.01, cap the death regime change at the case one, sum to 1.00."""
    out = {}
    for k, d in reg.items():
        v = {e: max(0.01, min(0.97, d[e])) for e in
             ("plateau", "peak_decline", "reacceleration")}
        ch = sum(v.values())
        if cap is not None:
            ch_max = cap[k]
            if ch > ch_max:
                sc = (ch_max - 0.03) / (ch - 0.03) if ch > 0.03 else 0.0
                v = {e: 0.01 + (v[e] - 0.01) * sc for e in v}
                ch = sum(v.values())
        v = {e: round(x, 2) for e, x in v.items()}
        ch = round(sum(v.values()), 2)
        if ch >= 1.0:                                    # keep interior
            sc = 0.97 / ch
            v = {e: round(x * sc, 2) for e, x in v.items()}
            ch = round(sum(v.values()), 2)
        out[k] = dict(v, any_substantial_change=ch, continued_trend=round(1.0 - ch, 2))
    return out
drc_c_fin = finish(drc_case_reg)
drc_d_fin = finish(drc_death_reg, cap=[drc_c_fin[k]["any_substantial_change"] for k in range(4)])
ug_c_fin = finish(ug_reg)
ug_d_fin = finish(ug_death_reg, cap=[ug_c_fin[k]["any_substantial_change"] for k in range(4)])

EV = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
os.makedirs(ROOT + "forecasts/all/turning_points", exist_ok=True)
rows = []
for ctry, cf, df in (("DRC", drc_c_fin, drc_d_fin), ("Uganda", ug_c_fin, ug_d_fin)):
    for metric, fin in (("cases", cf), ("deaths", df)):
        for ev in EV:
            for k in range(4):
                rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], ctry, metric, ev,
                             HLAB[k], HORIZ[k], f"{fin[k][ev]:.2f}"])
with open(ROOT + "forecasts/all/turning_points/2026-08-11_full.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                "event", "horizon", "horizon_date", "probability"])
    w.writerows(rows)
print("turning_point rows:", len(rows))

# ========================================================= 5. CSV 3.3 spread ==
# Weekly Poisson importation hazard per neighbour, cumulated as
# P(imported by +k) = 1 - exp(-lambda * t_k);  P(local by +k) = q_local * P(imported).
# Only Uganda's hazard is estimated from data (its own realised precedent, read out
# of the SAME draws that produce Uganda's numbers rows).  The other nine are
# STRUCTURAL PRIORS: the in-repo mobility mirror contains no movement measurement
# for any non-Uganda neighbour.
NB = [  # neighbour, lambda/wk, P(local|imported), basis
    ("South Sudan",              0.0320, 0.45),
    ("Rwanda",                   0.0105, 0.15),
    ("Central African Republic", 0.0070, 0.50),
    ("Kenya",                    0.0052, 0.20),
    ("Burundi",                  0.0050, 0.35),
    ("Republic of the Congo",    0.0045, 0.35),
    ("Tanzania",                 0.0038, 0.30),
    ("Zambia",                   0.0024, 0.30),
    ("Angola",                   0.0024, 0.30),
]
ug_imp_cum = np.cumsum(imp, axis=1) > 0
ug_loc_cum = np.cumsum(local, axis=1) > 0
p_ug = {"imported_case": ug_imp_cum.mean(axis=0), "local_transmission": ug_loc_cum.mean(axis=0)}

P = {"Uganda": p_ug}
for name, lam, qloc in NB:
    pi = 1.0 - np.exp(-lam * KEFF)
    P[name] = {"imported_case": pi, "local_transmission": qloc * pi}
order = ["Uganda"] + [n for n, _, _ in NB]
ANY = {}
for ev in ("imported_case", "local_transmission"):
    pr = np.ones(4)
    for n in order:
        pr *= (1.0 - P[n][ev])
    ANY[ev] = 1.0 - pr
P["ANY_NEIGHBOUR"] = ANY

os.makedirs(ROOT + "forecasts/all/spread", exist_ok=True)
rows = []
for n in order + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        v = np.maximum.accumulate(np.clip(P[n][ev], 0.0002, 0.98))
        for k in range(4):
            rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], "DRC", n, ev,
                         HLAB[k], HORIZ[k], f"{v[k]:.4f}"])
with open(ROOT + "forecasts/all/spread/2026-08-11_full.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
                "neighbour_country", "event", "horizon", "horizon_date", "probability"])
    w.writerows(rows)
print("spread rows:", len(rows))

# ================================================ 6. CSV 3.4 under-reporting ==
def fit_beta(med, lo, hi):
    """Beta with the requested median and 5th/95th percentiles (least squares)."""
    def loss(p):
        a, b = np.exp(p)
        d = stats.beta(a, b)
        return ((d.median() - med) ** 2 + (d.ppf(0.05) - lo) ** 2 + (d.ppf(0.95) - hi) ** 2)
    r = optimize.minimize(loss, np.log([5.0, 5.0]), method="Nelder-Mead",
                          options=dict(xatol=1e-8, fatol=1e-12, maxiter=20000))
    return stats.beta(*np.exp(r.x))

# (1) deaths are the better-ascertained metric (systematic post-mortem swabbing;
#     100 % of bodies intercepted at points of control swabbed) but incomplete:
#     Ituri buried 56 of 74 death alerts on 7 Aug with only 34 % of health zones
#     reporting; six burials refused; Haut-Uele has never notified a PoE alert.
RR_D_DRC = fit_beta(0.585, 0.400, 0.755).rvs(N, random_state=11)
# (2) cases from the CFR-deconvolution identity rr_cases = rr_deaths*CFR_true/CFR_obs
#     (Nishiura-type, as implemented in epiverse-trace/cfr).
CFR_OBS  = rng.normal(0.480, 0.033, N)          # between 1916/4209 = .455 (unlagged)
                                                # and 1916/3802 = .504 (~5-day-lagged)
CFR_TRUE = fit_beta(0.340, 0.250, 0.470).rvs(N, random_state=12)   # BDBV history
RR_C_DRC = np.clip(RR_D_DRC * CFR_TRUE / np.clip(CFR_OBS, 0.28, 0.72), 0.05, 0.99)
# (3) Uganda: 2 482 persons tested for 20 confirmed (0.81 % positivity), all 831
#     listed contacts closed out, enhanced non-trauma-death swabbing; WHO's extra
#     1 probable case / 1 probable death give 20/21 = .952 and 2/3 = .667.
RR_C_UG = fit_beta(0.885, 0.740, 0.965).rvs(N, random_state=13)
RR_D_UG = fit_beta(0.790, 0.600, 0.930).rvs(N, random_state=14)
RR_C_UG = np.maximum(RR_C_UG, RR_C_DRC)         # Uganda <= DRC under-reporting, per draw
RR_D_UG = np.maximum(RR_D_UG, RR_D_DRC)

def urows(ctry, metric, rr):
    o = []
    for quantity, arr, dp in (("reporting_rate", rr, 3),
                              ("underreporting_rate", 1.0 - rr, 3),
                              ("underreporting_factor", 1.0 / rr, 2)):
        v = np.percentile(arr, QS)
        v = np.maximum.accumulate(v)
        o.append([FORECAST_DATE, ANCHOR_DATE, ctry, metric, quantity,
                  f"{v[2]:.{dp}f}", f"{v[1]:.{dp}f}", f"{v[3]:.{dp}f}",
                  f"{v[0]:.{dp}f}", f"{v[4]:.{dp}f}"])
    return o
os.makedirs(ROOT + "forecasts/all/underreporting", exist_ok=True)
rows = (urows("DRC", "cases", RR_C_DRC) + urows("DRC", "deaths", RR_D_DRC) +
        urows("Uganda", "cases", RR_C_UG) + urows("Uganda", "deaths", RR_D_UG))
with open(ROOT + "forecasts/all/underreporting/2026-08-11_full.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity",
                "median", "lo50", "hi50", "lo90", "hi90"])
    w.writerows(rows)
print("underreporting rows:", len(rows))

# ============================================= 7. CSV 3.5 late reporting ======
# Cohort = the reporting week ending 2026-08-09, of which only the five days
# 2026-08-03..07 are in hand at the anchor.  Fractions are of that week's TRUE
# cases/deaths, so with rr the permanent reporting rate of section 3.4 and F_k the
# share of the week's EVENTUALLY-REPORTED events already reported by the end of +k:
#     unreported_this_week    = 1 - rr*F_now
#     still_unreported_+k     = 1 - rr*F_k
#     late_report_fraction_+k = rr*(F_k - F_{k-1})
# so  sum(late_+k) + still_+4 = unreported_this_week  and
#     still_+k = unreported_now - sum_{j<=k} late_+j   hold PER DRAW, exactly.
# F_k = F_now + (1-F_now)*(1-(1-rho)^k): geometric catch-up (chain-ladder /
# occurred-but-not-yet-reported structure).
# F_now is anchored on the measured Monday-Friday share of a complete reporting
# week (cases 0.719, deaths 0.715 over weeks 28/29/31) and widened downward for
# the provinces that transmit nothing (Tshopo sent no laboratory or IPC data on
# 7 Aug; Haut-Uele decks intermittent).
LATE = {
    # rho is high because horizon +1 (2026-08-16) is a full week after the cohort week
    # ended: the two missing reporting days (08-08, 08-09) are mechanically certain to
    # be published, and Ituri/North Kivu laboratory turnaround is ~1 day with the
    # North Kivu backlog cleared.  Deaths drag more (documented retrospective death
    # attachments: 9 units on 2 Aug, Haut-Uele 30->34, the 6 Aug cover/key-message split).
    ("DRC", "cases"):     (RR_C_DRC, (0.715, 0.575, 0.825), (0.85, 0.66, 0.95)),
    ("DRC", "deaths"):    (RR_D_DRC, (0.705, 0.555, 0.820), (0.78, 0.57, 0.92)),
    ("Uganda", "cases"):  (RR_C_UG,  (0.800, 0.660, 0.905), (0.88, 0.72, 0.96)),
    ("Uganda", "deaths"): (RR_D_UG,  (0.820, 0.680, 0.915), (0.88, 0.72, 0.96)),
}
os.makedirs(ROOT + "forecasts/all/future_underreporting", exist_ok=True)
rows = []
for (ctry, metric), (rr, fn, rh) in LATE.items():
    F0 = fit_beta(*fn).rvs(N, random_state=21)
    RHO = fit_beta(*rh).rvs(N, random_state=22)
    Fk = [F0 + (1 - F0) * (1 - (1 - RHO) ** k) for k in range(1, 5)]
    unrep = 1 - rr * F0
    still = [1 - rr * f for f in Fk]
    latef = [rr * (Fk[0] - F0)] + [rr * (Fk[k] - Fk[k - 1]) for k in (1, 2, 3)]
    def pct(arr):
        return np.maximum.accumulate(np.clip(np.percentile(arr, QS), 0.0, 1.0))
    def emit(quantity, v, hz, hwe):
        rows.append([FORECAST_DATE, ANCHOR_DATE, CUR_WEEK_END, ctry, metric, quantity,
                     hz, hwe, f"{v[2]:.3f}", f"{v[1]:.3f}", f"{v[3]:.3f}",
                     f"{v[0]:.3f}", f"{v[4]:.3f}"])
    # The three coherence identities hold EXACTLY per draw, but the median of a
    # difference is not the difference of medians, so the reported still_unreported
    # medians are set by the identity (median(unreported) - cumsum(median(late)))
    # rather than read off independently; their 50 %/90 % bounds stay the simulated
    # quantiles, clipped only to preserve lo90<=lo50<=median<=hi50<=hi90.
    v_un = pct(unrep)
    v_late = [pct(x) for x in latef]
    emit("unreported_this_week", v_un, "0", CUR_WEEK_END)
    for k in range(4):
        emit("late_report_fraction", v_late[k], HLAB[k], HORIZ[k])
    run = v_un[2]
    for k in range(4):
        v = pct(still[k])
        run -= v_late[k][2]
        v[2] = run
        v[1] = min(v[1], run); v[3] = max(v[3], run)
        v[0] = min(v[0], v[1]); v[4] = max(v[4], v[3])
        emit("still_unreported_fraction", v, HLAB[k], HORIZ[k])
with open(ROOT + "forecasts/all/future_underreporting/2026-08-11_full.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
                "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
                "lo90", "hi90"])
    w.writerows(rows)
print("future_underreporting rows:", len(rows))

# ---------------------------------------------------------------- diagnostics -
print("\n--- DRC medians (reported confirmed) --------------------------------")
for k in range(4):
    print(f"  {HLAB[k]} {HORIZ[k]} (d{DFA[k]:2d}): new cases {np.median(new_c[:,k]):6.0f}"
          f" cum {np.median(cum_c[:,k]):6.0f} | new deaths {np.median(new_d[:,k]):5.0f}"
          f" cum {np.median(cum_d[:,k]):6.0f} | cumCFR {np.median(cum_d[:,k])/np.median(cum_c[:,k]):.4f}"
          f" | organic mu {np.median(Mc[:,k]):6.0f}")
print("  P(organic 7-day rate at +4 < now) = %.3f" %
      (trail7(DFA[3]) < base7_c).mean())
print("\n--- Uganda -----------------------------------------------------------")
for k in range(4):
    print(f"  {HLAB[k]}: P(>=1 imported by +k) {p_ug['imported_case'][k]:.4f}"
          f"  P(local by +k) {p_ug['local_transmission'][k]:.4f}"
          f"  new-case q95 {np.percentile(ug_new_c[:,k],95):.0f}")
print("\n--- turning points, DRC cases ---------------------------------------")
for k in range(4):
    print("  ", HLAB[k], drc_c_fin[k])
print("--- turning points, DRC deaths --------------------------------------")
for k in range(4):
    print("  ", HLAB[k], drc_d_fin[k])
print("--- turning points, Uganda cases ------------------------------------")
for k in range(4):
    print("  ", HLAB[k], ug_c_fin[k])
print("\n--- under-reporting medians -----------------------------------------")
for nm, a in (("DRC cases", RR_C_DRC), ("DRC deaths", RR_D_DRC),
              ("UG cases", RR_C_UG), ("UG deaths", RR_D_UG)):
    v = np.percentile(a, QS)
    print(f"  {nm:11s} rr {v[2]:.3f} [{v[1]:.3f}-{v[3]:.3f}] [{v[0]:.3f}-{v[4]:.3f}]"
          f"  factor {1/v[2]:.2f}")
print("  implied true CFR (DRC) = 0.4552 * rr_c/rr_d = %.3f" %
      (0.4552 * np.median(RR_C_DRC) / np.median(RR_D_DRC)))
print("\n--- spillover at +4 -------------------------------------------------")
for n in order + ["ANY_NEIGHBOUR"]:
    print(f"  {n:26s} imported {P[n]['imported_case'][3]:.4f}"
          f"  local {P[n]['local_transmission'][3]:.4f}")
print("  bounds: max %.4f <= ANY %.4f <= sum %.4f" %
      (max(P[n]['imported_case'][3] for n in order), ANY['imported_case'][3],
       sum(P[n]['imported_case'][3] for n in order)))
