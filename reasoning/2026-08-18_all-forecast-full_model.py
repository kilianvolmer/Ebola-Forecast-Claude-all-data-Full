#!/usr/bin/env python3
"""
2026-08-18 combined BDBV2026 forecast set -- STEP 2: ONE Monte Carlo, FIVE CSVs.

All five deliverables come out of a single set of draws, so they cannot disagree:

  * numbers and turning points read the SAME underlying organic mean path mu(t);
  * the under-reporting nowcast and the late-reporting file read the SAME
    reporting-rate arrays rr (so a draw with a severe permanent undercount also
    carries a high still_unreported);
  * Uganda's re-introduction hazard draws drive BOTH its spillover probabilities
    and its rows in the numbers / turning-point files.

Input : reasoning/2026-08-18_all-forecast-full_fit.json
Output: forecasts/all/{numbers,turning_points,spread,underreporting,
        future_underreporting}/2026-08-18_full.csv
"""
import csv, json, math, os
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full/"
FIT = json.load(open(ROOT + "reasoning/2026-08-18_all-forecast-full_fit.json"))
P = FIT["params"]
rng = np.random.default_rng(20260818)
N = 200_000

FORECAST_DATE = FIT["forecast_date"]        # 2026-08-18
ANCHOR_DATE = FIT["anchor_date"]            # 2026-08-15  (INSP SitRep N.093)
HORIZ = FIT["horizons"]                     # 08-23, 08-30, 09-06, 09-13 (Sundays)
DFA = FIT["days_from_anchor"]               # 8, 15, 22, 29
HLAB = ["+1", "+2", "+3", "+4"]
CUR_WEEK_END = FIT["current_week_ending"]   # 2026-08-16
A_C = FIT["anchor"]["DRC"]["cases"]         # 4945
A_D = FIT["anchor"]["DRC"]["deaths"]        # 2325
U_C = FIT["anchor"]["Uganda"]["cases"]      # 20
U_D = FIT["anchor"]["Uganda"]["deaths"]     # 2
SRC = ";".join(FIT["affected_countries"])   # "DRC"
QS = [0.05, 0.25, 0.50, 0.75, 0.95]


def q(a, axis=0):
    """(lo90, lo50, median, hi50, hi90) along `axis`."""
    p5, p25, p50, p75, p95 = np.quantile(a, QS, axis=axis)
    return p5, p25, p50, p75, p95


def asc(lo90, lo50, med, hi50, hi90):
    """Force ascending order lo90 <= lo50 <= median <= hi50 <= hi90."""
    lo50 = np.minimum(lo50, med)
    lo90 = np.minimum(lo90, lo50)
    hi50 = np.maximum(hi50, med)
    hi90 = np.maximum(hi90, hi50)
    return lo90, lo50, med, hi50, hi90


# =========================================================================== #
# 1.  DRC epidemic path  (organic mean intensity, daily, offsets 1..29)        #
# =========================================================================== #
NDAYS = DFA[-1]                                    # 29
L0 = np.maximum(rng.normal(P["L0_mean"], P["L0_mean"] * P["L0_sd_frac"], N), 60.0)
r_now = rng.normal(P["r_now"], P["r_now_sd"], N)
r_inf = rng.normal(P["r_inf"], P["r_inf_sd"], N)

NW = 5                                             # weeks 1..5 cover days 1..29
w_idx = np.arange(1, NW + 1)
r_week = (P["phi"] ** w_idx)[None, :] * r_now[:, None] \
    + (1.0 - (P["phi"] ** w_idx))[None, :] * r_inf[:, None]

# regime shocks: an up shock (a new provincial epicentre igniting) and a down
# shock (the Ituri turn generalising), each starting uniformly at week 1/2/3.
up_on = rng.random(N) < P["p_up"]
up_mag = rng.uniform(P["up_lo"], P["up_hi"], N)
up_start = rng.integers(1, 4, N)
dn_on = rng.random(N) < P["p_dn"]
dn_mag = rng.uniform(P["dn_lo"], P["dn_hi"], N)
dn_start = rng.integers(1, 4, N)
for w in range(1, NW + 1):
    r_week[:, w - 1] += np.where(up_on & (up_start <= w), up_mag, 0.0)
    r_week[:, w - 1] += np.where(dn_on & (dn_start <= w), dn_mag, 0.0)

day_week = np.ceil(np.arange(1, NDAYS + 1) / 7.0).astype(int) - 1   # 0-based week per day
r_day = r_week[:, day_week] / 7.0                                   # (N, 29)
cumlog = np.cumsum(r_day, axis=1)                                   # log growth by day
lam_c = (L0[:, None] / 7.0) * np.exp(cumlog)                        # organic daily cases

# deaths: CFR_eff(u) * lambda_c(u - lag); pre-anchor case intensity extrapolated
LAG = P["lag_days"]
cfr0 = np.clip(rng.normal(P["cfr_eff0"], P["cfr_eff0_sd"], N),
               P["cfr_eff_lo"], P["cfr_eff_hi"])
cfr_drift = rng.normal(P["cfr_drift"], P["cfr_drift_sd"], N)
u = np.arange(1, NDAYS + 1)
cfr_u = np.clip(cfr0[:, None] + cfr_drift[:, None] * (u / 7.0)[None, :],
                P["cfr_eff_lo"], P["cfr_eff_hi"])
lam_c_lag = np.empty_like(lam_c)
pre = u - LAG <= 0
lam_c_lag[:, pre] = (L0[:, None] / 7.0) * np.exp(r_now[:, None] * ((u[pre] - LAG) / 7.0)[None, :])
lam_c_lag[:, ~pre] = lam_c[:, (u[~pre] - LAG) - 1]
lam_d = cfr_u * lam_c_lag

# ---- window sums (the +1 window is DFA[0] = 8 days long) ------------------- #
bounds = [(0, DFA[0])] + [(DFA[i - 1], DFA[i]) for i in range(1, 4)]
org_c = np.stack([lam_c[:, a:b].sum(axis=1) for a, b in bounds], axis=1)   # (N,4)
org_d = np.stack([lam_d[:, a:b].sum(axis=1) for a, b in bounds], axis=1)

# ---- reported = organic + retrospective reconciliation inflow, then NB ----- #
batch = rng.uniform(P["batch_lo"], P["batch_hi"], (N, 4))
lump = (rng.random((N, 4)) < P["batch_lump_p"]) * \
    rng.lognormal(math.log(P["batch_lump_med"]), 0.45, (N, 4))
mu_c = org_c * (1.0 + batch + lump)
mu_d = org_d * (1.0 + batch + lump)


def nbinom(mu, size):
    """Negative binomial with mean mu and dispersion `size` (var = mu + mu^2/size)."""
    p = size / (size + mu)
    return rng.negative_binomial(size, p)


new_c = nbinom(mu_c, P["nb_size_cases"]).astype(np.int64)
new_d = nbinom(mu_d, P["nb_size_deaths"]).astype(np.int64)
cum_c = A_C + np.cumsum(new_c, axis=1)
cum_d = A_D + np.cumsum(new_d, axis=1)

# =========================================================================== #
# 2.  Under-reporting nowcast (present state, keyed to the anchor)             #
#     Nishiura-type ascertainment deconvolution:                               #
#         rr_cases = rr_deaths * CFR_true / CFR_obs                            #
# =========================================================================== #
cfr_obs = np.clip(rng.normal(P["cfr_obs_mean"], P["cfr_obs_sd"], N),
                  P["cfr_obs_lo"], P["cfr_obs_hi"])
cfr_true = rng.beta(P["cfr_true_a"], P["cfr_true_b"], N)
rr_d_drc = rng.beta(P["rr_deaths_a"], P["rr_deaths_b"], N)
rr_c_drc = np.clip(rr_d_drc * cfr_true / cfr_obs, 0.05, 0.995)

rr_c_uga = np.clip(rng.beta(P["uga_rr_cases_a"], P["uga_rr_cases_b"], N), 0.05, 0.995)
rr_d_uga = np.clip(rng.beta(P["uga_rr_deaths_a"], P["uga_rr_deaths_b"], N), 0.05, 0.995)
# Uganda's under-reporting must not exceed the DRC's, per draw
rr_c_uga = np.maximum(rr_c_uga, rr_c_drc)
rr_d_uga = np.maximum(rr_d_uga, rr_d_drc)

RR = {("DRC", "cases"): rr_c_drc, ("DRC", "deaths"): rr_d_drc,
      ("Uganda", "cases"): rr_c_uga, ("Uganda", "deaths"): rr_d_uga}

# =========================================================================== #
# 3.  Late reporting (cohort = the week ending CUR_WEEK_END)                   #
#     F_now measured: 6 of 7 reporting days in hand at the anchor.             #
# =========================================================================== #
def beta_from(mean_, kappa):
    return rng.beta(mean_ * kappa, (1.0 - mean_) * kappa, N)


FNOW = {("DRC", "cases"): beta_from(P["Fnow_c_mean"], P["Fnow_c_kappa"]),
        ("DRC", "deaths"): beta_from(P["Fnow_d_mean"], P["Fnow_d_kappa"]),
        ("Uganda", "cases"): beta_from(P["uga_Fnow_c"], 60.0),
        ("Uganda", "deaths"): beta_from(P["uga_Fnow_d"], 60.0)}
RHO = {("DRC", "cases"): beta_from(P["rho_c"], P["rho_kappa"]),
       ("DRC", "deaths"): beta_from(P["rho_d"], P["rho_kappa"]),
       ("Uganda", "cases"): beta_from(P["uga_rho_c"], P["rho_kappa"]),
       ("Uganda", "deaths"): beta_from(P["uga_rho_d"], P["rho_kappa"])}

LATE = {}
for key in RR:
    rr, Fn, rho = RR[key], FNOW[key], RHO[key]
    Fmax = P["F_max"]
    Fn = np.minimum(Fn, Fmax - 1e-6)
    unrep = 1.0 - rr * Fn
    F_prev = Fn.copy()
    late, still = [], []
    for k in range(1, 5):
        F_k = Fn + (Fmax - Fn) * (1.0 - (1.0 - rho) ** k)
        late.append(rr * (F_k - F_prev))
        still.append(1.0 - rr * F_k)
        F_prev = F_k
    LATE[key] = dict(unrep=unrep, late=late, still=still)

# =========================================================================== #
# 4.  Spillover hazards                                                        #
#     P(imported by +k) = E[1 - exp(-lambda * t_k)],  lambda ~ Gamma(shape)    #
#     which is exactly 1 - (1 + scale*t_k)^(-shape).                           #
# =========================================================================== #
SHAPE = P["hazard_shape"]
T = [d / 7.0 for d in DFA]
LAM = {}
for cty, m in P["lam_mean"].items():
    LAM[cty] = rng.gamma(SHAPE, m / SHAPE, N)


def p_import(cty, k):
    scale = P["lam_mean"][cty] / SHAPE
    return 1.0 - (1.0 + scale * T[k]) ** (-SHAPE)


NEIGH = list(P["lam_mean"].keys())
P_IMP = {c: [p_import(c, k) for k in range(4)] for c in NEIGH}
P_LOC = {c: [P["p_local_given_import"][c] * P_IMP[c][k] for k in range(4)] for c in NEIGH}
ANY_IMP = [1.0 - math.prod(1.0 - P_IMP[c][k] for c in NEIGH) for k in range(4)]
ANY_LOC = [1.0 - math.prod(1.0 - P_LOC[c][k] for c in NEIGH) for k in range(4)]

# =========================================================================== #
# 5.  Uganda re-introduction simulation (same lambda draws as the spillover)   #
# =========================================================================== #
lam_u = LAM["Uganda"]
n_imp = rng.poisson(lam_u * (NDAYS / 7.0))
max_imp = int(n_imp.max())
uga_new = np.zeros((N, 4), dtype=np.int64)
uga_dth = np.zeros((N, 4), dtype=np.int64)
p_die_u = rng.beta(2.4, 9.6, N)          # Uganda confirmed CFR 2/20; WHO 3/21 with probables
edges = np.array([0] + DFA)


def window_of(day):
    """Which of the four windows a day (1..29) falls in; -1 if beyond."""
    w = np.searchsorted(edges, day, side="left") - 1
    return np.where(day > NDAYS, -1, w)


for j in range(max_imp):
    act = n_imp > j
    if not act.any():
        continue
    idx = np.flatnonzero(act)
    t_imp = np.ceil(rng.uniform(0.0, NDAYS, idx.size)).astype(int)   # day 1..29
    w_imp = window_of(t_imp)
    np.add.at(uga_new, (idx, w_imp), 1)
    d1 = rng.random(idx.size) < p_die_u[idx]
    np.add.at(uga_dth, (idx, w_imp), d1.astype(np.int64))
    # onward transmission: P(local | imported) = 0.30, one generation ~14 d later
    loc = rng.random(idx.size) < P["p_local_given_import"]["Uganda"]
    sec = np.where(loc, rng.negative_binomial(0.6, 0.6 / (0.6 + 4.0), idx.size), 0)
    t_sec = t_imp + 14
    ok = (sec > 0) & (t_sec <= NDAYS)
    if ok.any():
        w_sec = window_of(t_sec[ok])
        np.add.at(uga_new, (idx[ok], w_sec), sec[ok])
        dd = rng.binomial(sec[ok], p_die_u[idx[ok]])
        np.add.at(uga_dth, (idx[ok], w_sec), dd)
uga_cum_c = U_C + np.cumsum(uga_new, axis=1)
uga_cum_d = U_D + np.cumsum(uga_dth, axis=1)

# =========================================================================== #
# 6.  Turning points                                                           #
# =========================================================================== #
def regimes(logratio_at_horizon):
    """logratio_at_horizon: (N,4) net log change of the 7-day mean intensity at
    the END of horizon +k versus the anchor.  Returns dict of (4,) probabilities."""
    out = {e: np.zeros(4) for e in
           ("continued_trend", "plateau", "peak_decline", "reacceleration")}
    for k in range(4):
        keff = DFA[k] / 7.0
        g = logratio_at_horizon[:, k] / keff
        thr_up = P["band_reaccel_base"] + math.log(P["band_reaccel_factor"]) / keff
        re = g > thr_up
        pd = (~re) & (g < P["band_plateau_lo"])
        pl = (~re) & (~pd) & (g <= P["band_plateau_hi"])
        ct = ~(re | pd | pl)
        out["reacceleration"][k] = re.mean()
        out["peak_decline"][k] = pd.mean()
        out["plateau"][k] = pl.mean()
        out["continued_trend"][k] = ct.mean()
    return out


lr_c = cumlog[:, np.array(DFA) - 1]                                    # cases
lam_d0 = cfr0 * (L0 / 7.0) * np.exp(r_now * (-LAG / 7.0))
lr_d = np.log(lam_d[:, np.array(DFA) - 1] / lam_d0[:, None])           # deaths
REG_C = regimes(lr_c)
REG_D = regimes(lr_d)

# Uganda regimes, from the same importation draws:
#   continued_trend  = no confirmed case anywhere in [anchor, +k]
#   plateau          = exactly one isolated imported case in the window, no onward
#   reacceleration   = >= 2 cases in the window (an established chain)
#   peak_decline     = a cluster arose earlier in the window set and is extinct at +k
uga_cum_by_k = np.cumsum(uga_new, axis=1)
UREG = {e: np.zeros(4) for e in
        ("continued_trend", "plateau", "peak_decline", "reacceleration")}
for k in range(4):
    tot = uga_cum_by_k[:, k]
    in_last = uga_new[:, k]
    none = tot == 0
    two_plus = tot >= 2
    # extinct at +k: cases occurred earlier in the window set but none in the last
    # window and no ongoing chain (a single importation that resolved)
    extinct = (~none) & (~two_plus) & (in_last == 0)
    single = (~none) & (~two_plus) & (in_last > 0)
    UREG["continued_trend"][k] = none.mean()
    UREG["reacceleration"][k] = two_plus.mean()
    UREG["peak_decline"][k] = extinct.mean()
    UREG["plateau"][k] = single.mean()

FLOOR = 0.01


def tidy(reg):
    """Floor every regime at 0.01, renormalise the three change regimes so that
    continued_trend + any_substantial_change = 1 exactly at 2 dp."""
    out = {}
    for k in range(4):
        v = {e: max(reg[e][k], FLOOR) for e in reg}
        s = sum(v.values())
        v = {e: v[e] / s for e in v}
        out[k] = v
    return out


REG_C_T, REG_D_T, UREG_T = tidy(REG_C), tidy(REG_D), tidy(UREG)


def cap_deaths(case_t, death_t):
    """A death regime change may not exceed the case regime change at the same
    horizon: scale the three death change-regimes down if needed."""
    for k in range(4):
        anyc = 1.0 - case_t[k]["continued_trend"]
        anyd = 1.0 - death_t[k]["continued_trend"]
        if anyd > anyc:
            f = anyc / anyd
            for e in ("plateau", "peak_decline", "reacceleration"):
                death_t[k][e] *= f
            death_t[k]["continued_trend"] = 1.0 - sum(
                death_t[k][e] for e in ("plateau", "peak_decline", "reacceleration"))
    return death_t


REG_D_T = cap_deaths(REG_C_T, REG_D_T)
UREG_D = tidy({e: np.array([UREG[e][k] for k in range(4)]) for e in UREG})
# Uganda deaths: a re-introduction only changes the death regime if it kills;
# scale the change mass by the probability that at least one case in the window
# is fatal, then cap by the case regime.
uga_death_change = np.zeros(4)
for k in range(4):
    uga_death_change[k] = (uga_cum_d[:, k] > U_D).mean()
for k in range(4):
    anyc = 1.0 - UREG_T[k]["continued_trend"]
    target = min(uga_death_change[k], anyc)
    cur = sum(UREG_D[k][e] for e in ("plateau", "peak_decline", "reacceleration"))
    f = target / cur if cur > 0 else 0.0
    for e in ("plateau", "peak_decline", "reacceleration"):
        UREG_D[k][e] = max(UREG_D[k][e] * f, FLOOR)
    UREG_D[k]["continued_trend"] = 1.0 - sum(
        UREG_D[k][e] for e in ("plateau", "peak_decline", "reacceleration"))

# =========================================================================== #
# 7.  Write the five CSVs                                                      #
# =========================================================================== #
def wr(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    return path


# ------------------------------- 7.1 numbers -------------------------------- #
NUM_H = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
         "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
num_rows = []


def number_block(country, metric, new_arr, cum_arr, anchor, floor_hi=None):
    """Emit the eight rows for one country x metric, enforcing
    cumulative median = anchor + running sum of the weekly-new medians."""
    rows = []
    new_med = []
    for k in range(4):
        lo90, lo50, med, hi50, hi90 = asc(*q(new_arr[:, k]))
        med = int(round(med))
        new_med.append(med)
        vals = [med, int(round(lo50)), int(round(hi50)), int(round(lo90)), int(round(hi90))]
        vals = [max(0, v) for v in vals]
        if floor_hi is not None:                    # never a degenerate zero interval
            vals[4] = max(vals[4], floor_hi)
        # columns are [median, lo50, hi50, lo90, hi90]
        vals[1] = min(vals[1], vals[0]); vals[3] = min(vals[3], vals[1])
        vals[2] = max(vals[2], vals[0]); vals[4] = max(vals[4], vals[2])
        rows.append(("new", k, vals))
    run = anchor
    for k in range(4):
        run += new_med[k]
        lo90, lo50, med, hi50, hi90 = asc(*q(cum_arr[:, k]))
        med_c = run                                  # additivity, enforced
        vals = [med_c, int(round(lo50)), int(round(hi50)), int(round(lo90)), int(round(hi90))]
        vals = [max(anchor, v) for v in vals]
        if floor_hi is not None:
            vals[4] = max(vals[4], anchor + floor_hi)
        # columns are [median, lo50, hi50, lo90, hi90]
        vals[1] = min(vals[1], vals[0]); vals[3] = min(vals[3], vals[1])
        vals[2] = max(vals[2], vals[0]); vals[4] = max(vals[4], vals[2])
        rows.append(("cumulative", k, vals))
    for typ, k, v in rows:
        num_rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], country, metric, typ,
                         HLAB[k], HORIZ[k], v[0], v[1], v[2], v[3], v[4]])


for metric, na, ca, anc in (("cases", new_c, cum_c, A_C), ("deaths", new_d, cum_d, A_D)):
    number_block("DRC", metric, na, ca, anc)
for metric, na, ca, anc in (("cases", uga_new, uga_cum_c, U_C),
                            ("deaths", uga_dth, uga_cum_d, U_D)):
    number_block("Uganda", metric, na, ca, anc, floor_hi=1)

# reorder so each country's rows read cases-new/cum by horizon then deaths
order = {("DRC", "cases"): 0, ("DRC", "deaths"): 1,
         ("Uganda", "cases"): 2, ("Uganda", "deaths"): 3}
num_rows.sort(key=lambda r: (order[(r[3], r[4])], HLAB.index(r[6]), r[5] == "cumulative"))
p_numbers = wr(ROOT + f"forecasts/all/numbers/{FORECAST_DATE}_full.csv", NUM_H, num_rows)

# --------------------------- 7.2 turning points ----------------------------- #
TP_H = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
        "event", "horizon", "horizon_date", "probability"]
tp_rows = []
EVENTS = ["continued_trend", "any_substantial_change", "plateau", "peak_decline",
          "reacceleration"]


def tp_block(country, metric, tab):
    for ev in EVENTS:
        for k in range(4):
            if ev == "any_substantial_change":
                p = 1.0 - tab[k]["continued_trend"]
            else:
                p = tab[k][ev]
            p = min(max(p, FLOOR), 1.0 - FLOOR)
            tp_rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], country, metric, ev,
                            HLAB[k], HORIZ[k], f"{p:.2f}"])


# make continued_trend and any_substantial_change sum to exactly 1 at 2 dp
def normalise_2dp(tab):
    for k in range(4):
        vals = {e: round(tab[k][e], 2) for e in
                ("plateau", "peak_decline", "reacceleration")}
        for e in vals:
            vals[e] = min(max(vals[e], FLOOR), 0.97)
        s = sum(vals.values())
        ct = round(1.0 - s, 2)
        ct = min(max(ct, FLOOR), 1.0 - FLOOR)
        # absorb any 2-dp rounding residue into the largest change regime
        resid = round(1.0 - ct - sum(vals.values()), 2)
        if abs(resid) >= 0.005:
            big = max(vals, key=lambda e: vals[e])
            vals[big] = round(vals[big] + resid, 2)
        tab[k] = dict(continued_trend=ct, **vals)
    return tab


REG_C_T = normalise_2dp(REG_C_T)
REG_D_T = normalise_2dp(REG_D_T)
UREG_T = normalise_2dp(UREG_T)
UREG_D = normalise_2dp(UREG_D)
# re-apply the death <= case cap after 2-dp rounding
for tabs in ((REG_C_T, REG_D_T), (UREG_T, UREG_D)):
    ct_case, ct_death = tabs
    for k in range(4):
        anyc = round(1.0 - ct_case[k]["continued_trend"], 2)
        anyd = round(1.0 - ct_death[k]["continued_trend"], 2)
        while anyd > anyc + 1e-9:
            big = max(("plateau", "peak_decline", "reacceleration"),
                      key=lambda e: ct_death[k][e])
            ct_death[k][big] = round(ct_death[k][big] - 0.01, 2)
            ct_death[k]["continued_trend"] = round(ct_death[k]["continued_trend"] + 0.01, 2)
            anyd = round(1.0 - ct_death[k]["continued_trend"], 2)

tp_block("DRC", "cases", REG_C_T)
tp_block("DRC", "deaths", REG_D_T)
tp_block("Uganda", "cases", UREG_T)
tp_block("Uganda", "deaths", UREG_D)
p_tp = wr(ROOT + f"forecasts/all/turning_points/{FORECAST_DATE}_full.csv", TP_H, tp_rows)

# ------------------------------- 7.3 spread --------------------------------- #
SP_H = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
        "neighbour_country", "event", "horizon", "horizon_date", "probability"]
sp_rows = []
order_n = sorted(NEIGH, key=lambda c: -P_IMP[c][3])
for cty in order_n + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for k in range(4):
            if cty == "ANY_NEIGHBOUR":
                p = ANY_IMP[k] if ev == "imported_case" else ANY_LOC[k]
            else:
                p = P_IMP[cty][k] if ev == "imported_case" else P_LOC[cty][k]
            p = min(max(p, 0.0005), 0.9995)
            sp_rows.append([FORECAST_DATE, ANCHOR_DATE, DFA[k], SRC, cty, ev,
                            HLAB[k], HORIZ[k], f"{p:.4f}"])
p_spread = wr(ROOT + f"forecasts/all/spread/{FORECAST_DATE}_full.csv", SP_H, sp_rows)

# --------------------------- 7.4 under-reporting ---------------------------- #
UR_H = ["forecast_date", "anchor_date", "country", "metric", "quantity",
        "median", "lo50", "hi50", "lo90", "hi90"]
ur_rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        rr = RR[(country, metric)]
        for quantity, arr, nd in (("reporting_rate", rr, 3),
                                  ("underreporting_rate", 1.0 - rr, 3),
                                  ("underreporting_factor", 1.0 / rr, 2)):
            lo90, lo50, med, hi50, hi90 = asc(*q(arr))
            ur_rows.append([FORECAST_DATE, ANCHOR_DATE, country, metric, quantity,
                            f"{med:.{nd}f}", f"{lo50:.{nd}f}", f"{hi50:.{nd}f}",
                            f"{lo90:.{nd}f}", f"{hi90:.{nd}f}"])
p_ur = wr(ROOT + f"forecasts/all/underreporting/{FORECAST_DATE}_full.csv", UR_H, ur_rows)

# --------------------------- 7.5 late reporting ----------------------------- #
FU_H = ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
        "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
        "lo90", "hi90"]
fu_rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        L = LATE[(country, metric)]
        lo90, lo50, med, hi50, hi90 = asc(*q(L["unrep"]))
        unrep_med = med
        fu_rows.append([FORECAST_DATE, ANCHOR_DATE, CUR_WEEK_END, country, metric,
                        "unreported_this_week", "0", CUR_WEEK_END,
                        f"{med:.3f}", f"{lo50:.3f}", f"{hi50:.3f}",
                        f"{lo90:.3f}", f"{hi90:.3f}"])
        late_meds = []
        for k in range(4):
            lo90, lo50, med, hi50, hi90 = asc(*q(L["late"][k]))
            late_meds.append(med)
            fu_rows.append([FORECAST_DATE, ANCHOR_DATE, CUR_WEEK_END, country, metric,
                            "late_report_fraction", HLAB[k], HORIZ[k],
                            f"{med:.3f}", f"{lo50:.3f}", f"{hi50:.3f}",
                            f"{lo90:.3f}", f"{hi90:.3f}"])
        run = unrep_med
        for k in range(4):
            lo90, lo50, med, hi50, hi90 = asc(*q(L["still"][k]))
            run = run - late_meds[k]                 # identity, enforced at the median
            med = max(min(run, 1.0), 0.0)
            lo50 = min(lo50, med); lo90 = min(lo90, lo50)
            hi50 = max(hi50, med); hi90 = max(hi90, hi50)
            fu_rows.append([FORECAST_DATE, ANCHOR_DATE, CUR_WEEK_END, country, metric,
                            "still_unreported_fraction", HLAB[k], HORIZ[k],
                            f"{med:.3f}", f"{lo50:.3f}", f"{hi50:.3f}",
                            f"{lo90:.3f}", f"{hi90:.3f}"])
p_fu = wr(ROOT + f"forecasts/all/future_underreporting/{FORECAST_DATE}_full.csv",
          FU_H, fu_rows)

# =========================================================================== #
# 8.  Console summary                                                          #
# =========================================================================== #
if __name__ == "__main__":
    print(f"forecast_date {FORECAST_DATE}  anchor {ANCHOR_DATE} "
          f"({A_C} cases / {A_D} deaths, cum CFR {A_D/A_C:.4f})")
    print(f"horizons {HORIZ}  days_from_anchor {DFA}  current_week_ending {CUR_WEEK_END}")
    print("\nDRC medians (reported confirmed):")
    med_c = [int(round(np.median(new_c[:, k]))) for k in range(4)]
    med_d = [int(round(np.median(new_d[:, k]))) for k in range(4)]
    for k in range(4):
        print(f"  {HLAB[k]} {HORIZ[k]} ({DFA[k]}d)  new cases {med_c[k]:5d}  "
              f"7d-norm {med_c[k]*7/(DFA[k]-(DFA[k-1] if k else 0)):6.0f}  "
              f"new deaths {med_d[k]:5d}  "
              f"cum {A_C+sum(med_c[:k+1]):6d}/{A_D+sum(med_d[:k+1]):6d}  "
              f"cum CFR {(A_D+sum(med_d[:k+1]))/(A_C+sum(med_c[:k+1])):.4f}")
    print("\nDRC turning points (cases):")
    for e in EVENTS:
        vals = [(1 - REG_C_T[k]['continued_trend']) if e == 'any_substantial_change'
                else REG_C_T[k][e] for k in range(4)]
        print(f"  {e:24s} " + " ".join(f"{v:.2f}" for v in vals))
    print("\nunder-reporting medians:")
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            rr = RR[(country, metric)]
            print(f"  {country:7s} {metric:6s} rr {np.median(rr):.3f} "
                  f"[{np.quantile(rr,0.25):.3f}-{np.quantile(rr,0.75):.3f}] "
                  f"[{np.quantile(rr,0.05):.3f}-{np.quantile(rr,0.95):.3f}]  "
                  f"factor {np.median(1/rr):.2f}")
    print("\nlate reporting (medians):")
    for country in ("DRC", "Uganda"):
        for metric in ("cases", "deaths"):
            L = LATE[(country, metric)]
            print(f"  {country:7s} {metric:6s} unrep {np.median(L['unrep']):.3f}  "
                  f"late " + " ".join(f"{np.median(x):.3f}" for x in L["late"]) +
                  f"  still+4 {np.median(L['still'][3]):.3f}  "
                  f"(1-rr {1-np.median(RR[(country,metric)]):.3f})")
    print("\nspillover (imported_case, +1 / +4):")
    for c in order_n:
        print(f"  {c:26s} lam {P['lam_mean'][c]:.4f}/wk  "
              f"{P_IMP[c][0]:.4f} / {P_IMP[c][3]:.4f}   local+4 {P_LOC[c][3]:.4f}")
    print(f"  {'ANY_NEIGHBOUR':26s}              {ANY_IMP[0]:.4f} / {ANY_IMP[3]:.4f}"
          f"   local+4 {ANY_LOC[3]:.4f}")
    print(f"  bounds +4: max {max(P_IMP[c][3] for c in NEIGH):.4f} <= ANY {ANY_IMP[3]:.4f}"
          f" <= sum {sum(P_IMP[c][3] for c in NEIGH):.4f}")
    print("\nwrote:")
    for p in (p_numbers, p_tp, p_spread, p_ur, p_fu):
        print("  " + p)
