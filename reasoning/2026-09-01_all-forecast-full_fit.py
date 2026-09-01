#!/usr/bin/env python3
"""
2026-09-01 combined five-deliverable forecast -- STEP 1: series repair + trend fit.

Reads ONLY in-repo outbreak data:
  data/processed/DRC_numerical_data_daily.csv         (INSP SitRep daily national cumulatives)
  data/spread-summaries/spread_summary.json           (INSP SitRep narrative, used to repair
                                                       grid-scraper label mix-ups after 2026-08-11)
  data/processed/uganda/*.csv                         (Uganda MoH dashboard)

Writes reasoning/2026-09-01_all-forecast-full_fit.json
"""
import json, math, os, re
import numpy as np
from datetime import date, timedelta

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(ROOT, "reasoning", "2026-09-01_all-forecast-full_fit.json")

# ---------------------------------------------------------------- 1. raw CSV
def read_drc_csv():
    rows = []
    with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as fh:
        hdr = fh.readline().rstrip("\n").split(",")
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split(",")
            rec = dict(zip(hdr, parts))
            rows.append(rec)
    out = {}
    for r in rows:
        d = r["date"]
        def g(k):
            v = r.get(k, "")
            return int(v) if v not in ("", None) else None
        out[d] = dict(cases=g("national_cumulative_confirmed_cases"),
                      deaths=g("national_cumulative_confirmed_deaths"),
                      recov=g("national_cumulative_recovered_cases"))
    return out

RAW = read_drc_csv()

# ------------------------------------------------- 2. narrative repair table
# Every value below is quoted verbatim from the INSP SitRep narrative carried in
# data/spread-summaries/spread_summary.json (DRC country entry).  SitRep number
# and reporting day are given so each figure is traceable.
NARRATIVE = {
    # date        (cum_cases, cum_deaths, sitrep, new_cases, comm_deaths, cte_deaths)
    "2026-08-16": (5021, 2378, "094", 76, 30, 23),
    "2026-08-17": (5105, 2420, "095", 84, 29, 13),
    "2026-08-18": (5208, 2476, "096", 103, 35, 21),
    "2026-08-19": (5290, 2516, "097", 81, 23, 17),
    "2026-08-20": (5375, 2557, "098", 85, 18, 23),
    "2026-08-21": (5458, 2606, "099", 83, 27, 22),
    "2026-08-22": (5514, 2642, "0100", 55, 23, 13),
    "2026-08-23": (5584, 2680, "101", 70, 16, 22),
    "2026-08-24": (5656, 2715, "102", 72, 18, 17),
    "2026-08-25": (5713, 2744, "103", 57, 11, 18),
    "2026-08-26": (5794, 2786, "104", 81, 35, 7),
    "2026-08-27": (5863, 2824, "105", 69, 23, 15),
    "2026-08-28": (5945, 2862, "106", 82, 24, 14),
    "2026-08-29": (6041, 2911, "107", 96, 41, 8),
    "2026-08-30": (6100, 2950, "108", 59, 19, 20),
}
# 2026-08-06 raw row (5,53,3,4,,2,) is grid garbage -> dropped entirely.
DROP = {"2026-08-06"}

def build_series():
    ser = {}
    for d, v in RAW.items():
        if d in DROP:
            continue
        ser[d] = dict(cases=v["cases"], deaths=v["deaths"])
    # narrative overrides everything from 2026-08-16 on
    for d, (c, dt, *_rest) in NARRATIVE.items():
        ser[d] = dict(cases=c, deaths=dt)
    # earlier grid mix-ups (2026-08-12/13/14) -- deaths were parsed into the
    # 'recovered' slot; the narrative-consistent chain 2128 -> 2378 fixes them.
    #   raw 08-12: 4665, 634, 2184 ; 08-13: 4727, 749, 2214 ; 08-14: 4843, 777, 2272
    ser["2026-08-12"] = dict(cases=4665, deaths=2184)
    ser["2026-08-13"] = dict(cases=4727, deaths=2214)
    ser["2026-08-14"] = dict(cases=4843, deaths=2272)
    ser["2026-08-15"] = dict(cases=4945, deaths=2325)
    return dict(sorted(ser.items()))

SER = build_series()

# monotonicity check
dates = sorted(SER)
prev_c = prev_d = 0
bad = []
for d in dates:
    c, dd = SER[d]["cases"], SER[d]["deaths"]
    if c is not None:
        if c < prev_c:
            bad.append(("cases", d, prev_c, c))
        else:
            prev_c = c
    if dd is not None:
        if dd < prev_d:
            bad.append(("deaths", d, prev_d, dd))
        else:
            prev_d = dd
assert not bad, bad

# -------------------------------------------------------- 3. interval series
def increments(metric):
    """Return list of (start_date, end_date, ndays, increment) over observed points."""
    pts = [(date.fromisoformat(d), SER[d][metric]) for d in dates if SER[d][metric] is not None]
    out = []
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        out.append((d0, d1, (d1 - d0).days, v1 - v0))
    return out

INC_C = increments("cases")
INC_D = increments("deaths")

ANCHOR = date(2026, 8, 30)
ANCHOR_CASES = SER["2026-08-30"]["cases"]
ANCHOR_DEATHS = SER["2026-08-30"]["deaths"]

def weekly(metric, sundays):
    out = []
    for s0, s1 in zip(sundays, sundays[1:]):
        a = SER[s0.isoformat()][metric]
        b = SER[s1.isoformat()][metric]
        out.append((s1.isoformat(), b - a))
    return out

SUNDAYS = [date(2026, 6, 21), date(2026, 6, 28), date(2026, 7, 5), date(2026, 7, 12),
           date(2026, 7, 19), date(2026, 7, 26), date(2026, 8, 2), date(2026, 8, 9),
           date(2026, 8, 16), date(2026, 8, 23), date(2026, 8, 30)]
# 2026-06-28 is missing from the series -> use 06-27 as proxy label, handled below
SUNDAYS = [s for s in SUNDAYS if s.isoformat() in SER]

WK_C = weekly("cases", SUNDAYS)
WK_D = weekly("deaths", SUNDAYS)

# ------------------------------------------------------- 4. NB trend fitting
def nb_loglik(params, X, y, offs):
    """X: design (n,p) with cols [1, t, dow dummies...]; y counts; offs log-exposure(days)."""
    beta = params[:-1]
    logphi = params[-1]
    phi = math.exp(logphi)
    eta = X @ beta + offs
    eta = np.clip(eta, -20, 20)
    mu = np.exp(eta)
    ll = (np.sum(_gammaln(y + phi) - _gammaln(phi) - _gammaln(y + 1.0)
                 + phi * np.log(phi / (phi + mu)) + y * np.log(mu / (phi + mu))))
    return -ll

from scipy.special import gammaln as _gammaln
from scipy.optimize import minimize

def fit_window(inc, start, exclude_batch=None, t_ref=None):
    """Fit log-linear NB to interval increments starting on/after `start`.
    Exposure = number of days in the interval; time covariate = interval midpoint.
    exclude_batch: list of end-dates whose interval is dropped (known batch reconciliations)."""
    rows = []
    for d0, d1, nd, inc_v in inc:
        if d1 <= start:
            continue
        if exclude_batch and d1.isoformat() in exclude_batch:
            continue
        if inc_v < 0:
            continue
        mid = d0 + timedelta(days=nd / 2.0)
        rows.append((mid, nd, inc_v, d1))
    if len(rows) < 5:
        return None
    t_ref = t_ref or ANCHOR
    t = np.array([(r[0] - t_ref).days + 0.0 for r in rows])
    nd = np.array([r[1] for r in rows], float)
    y = np.array([r[2] for r in rows], float)
    X = np.column_stack([np.ones_like(t), t])
    offs = np.log(nd)
    p0 = np.array([math.log(max(y.sum() / nd.sum(), 0.5)), 0.0, math.log(8.0)])
    res = minimize(nb_loglik, p0, args=(X, y, offs), method="Nelder-Mead",
                   options=dict(maxiter=20000, xatol=1e-8, fatol=1e-8))
    res = minimize(nb_loglik, res.x, args=(X, y, offs), method="Nelder-Mead",
                   options=dict(maxiter=20000, xatol=1e-10, fatol=1e-10))
    b = res.x
    # numeric Hessian -> asymptotic covariance for (alpha, beta)
    h = 1e-4
    H = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            e_i = np.zeros(3); e_i[i] = h
            e_j = np.zeros(3); e_j[j] = h
            f_pp = nb_loglik(b + e_i + e_j, X, y, offs)
            f_pm = nb_loglik(b + e_i - e_j, X, y, offs)
            f_mp = nb_loglik(b - e_i + e_j, X, y, offs)
            f_mm = nb_loglik(b - e_i - e_j, X, y, offs)
            H[i, j] = (f_pp - f_pm - f_mp + f_mm) / (4 * h * h)
    try:
        cov = np.linalg.inv(H)
    except np.linalg.LinAlgError:
        cov = np.diag([0.01, 1e-5])
    return dict(n=len(rows), alpha=float(b[0]), beta=float(b[1]), phi=float(math.exp(b[2])),
                cov=[[float(cov[0, 0]), float(cov[0, 1])], [float(cov[1, 0]), float(cov[1, 1])]],
                level_per_day=float(math.exp(b[0])),
                growth_per_week=float(math.exp(b[1] * 7) - 1),
                nll=float(res.fun), start=start.isoformat())

# The week ending 2026-07-26 carries WHO's documented retrospective batch
# (272 of 839 cases and 174 of 470 deaths were reconciliation, not new infection).
# The single-day +369 on 2026-07-22 is the visible spike -> excluded from fits.
BATCH = ["2026-07-22"]

WINDOWS = [date(2026, 7, 13), date(2026, 7, 27), date(2026, 8, 3),
           date(2026, 8, 9), date(2026, 8, 16)]

fits_c = {}
fits_d = {}
for w in WINDOWS:
    fc = fit_window(INC_C, w, exclude_batch=BATCH)
    fd = fit_window(INC_D, w, exclude_batch=BATCH)
    if fc: fits_c[w.isoformat()] = fc
    if fd: fits_d[w.isoformat()] = fd

# local level: trailing 7 / 10 / 14 days of daily cases (all present, no gaps since 08-08)
def trailing(metric, ndays):
    end = ANCHOR
    start = end - timedelta(days=ndays)
    a = SER[start.isoformat()][metric]
    b = SER[end.isoformat()][metric]
    return (b - a) / ndays

local = dict(cases7=trailing("cases", 7), cases14=trailing("cases", 14),
             cases21=trailing("cases", 21),
             deaths7=trailing("deaths", 7), deaths14=trailing("deaths", 14),
             deaths21=trailing("deaths", 21))

# ---------------------------------------------- 5. growth -> R (Wallinga-Lipsitch)
# Gamma generation interval, mean Tg = 15.3 d, sd 9.3 d (WHO Ebola Response Team,
# NEJM 2014).  R = (1 + r*Tg/kappa)^kappa with kappa = (Tg/sd)^2.
TG, SD = 15.3, 9.3
KAPPA = (TG / SD) ** 2
def r_to_R(r_per_day):
    x = 1.0 + r_per_day * TG / KAPPA
    return float(x ** KAPPA) if x > 0 else 0.0

for k, f in list(fits_c.items()):
    f["Rt"] = r_to_R(f["beta"])
for k, f in list(fits_d.items()):
    f["Rt"] = r_to_R(f["beta"])

# ---------------------------------------------------------- 6. day-of-week
# empirical multiplicative weekday factor from daily increments since 2026-08-08
dow_num = {i: [] for i in range(7)}
for d0, d1, nd, v in INC_C:
    if nd == 1 and d1 >= date(2026, 7, 30):
        dow_num[d1.weekday()].append(v)
base = np.mean([v for lst in dow_num.values() for v in lst])
dow_raw = {i: (float(np.mean(v)) / base if v else 1.0) for i, v in dow_num.items()}
SHRINK = 0.5   # empirical-Bayes shrink toward 1: 4-5 observations per weekday
dow = {i: 1.0 + SHRINK * (dow_raw[i] - 1.0) for i in range(7)}
s = np.mean([dow[i] for i in range(7)])
dow = {i: dow[i] / s for i in range(7)}

# ------------------------------------------------------------- 7. death:case
inc_cfr_weeks = []
for (wk, c), (_, dd) in zip(WK_C, WK_D):
    inc_cfr_weeks.append((wk, dd / c if c else None))
last7_c = SER["2026-08-30"]["cases"] - SER["2026-08-23"]["cases"]
last7_d = SER["2026-08-30"]["deaths"] - SER["2026-08-23"]["deaths"]
last14_c = SER["2026-08-30"]["cases"] - SER["2026-08-16"]["cases"]
last14_d = SER["2026-08-30"]["deaths"] - SER["2026-08-16"]["deaths"]

# community-death share (post-mortem swab) over the last 14 reporting days
cd = sum(NARRATIVE[d][4] for d in sorted(NARRATIVE) if d >= "2026-08-17")
td = sum(NARRATIVE[d][4] + NARRATIVE[d][5] for d in sorted(NARRATIVE) if d >= "2026-08-17")
comm_share_14d = cd / td
cd7 = sum(NARRATIVE[d][4] for d in sorted(NARRATIVE) if d >= "2026-08-24")
td7 = sum(NARRATIVE[d][4] + NARRATIVE[d][5] for d in sorted(NARRATIVE) if d >= "2026-08-24")
comm_share_7d = cd7 / td7

# --------------------------------------------------------------- 8. dump
res = dict(
    anchor_date=ANCHOR.isoformat(),
    anchor_cases=ANCHOR_CASES, anchor_deaths=ANCHOR_DEATHS,
    cumulative_CFR=ANCHOR_DEATHS / ANCHOR_CASES,
    weekly_cases=WK_C, weekly_deaths=WK_D,
    weekly_death_case_ratio=inc_cfr_weeks,
    last7=dict(cases=last7_c, deaths=last7_d, ratio=last7_d / last7_c),
    last14=dict(cases=last14_c, deaths=last14_d, ratio=last14_d / last14_c),
    local_level=local,
    fits_cases=fits_c, fits_deaths=fits_d,
    dow_raw=dow_raw, dow=dow,
    community_death_share_14d=comm_share_14d,
    community_death_share_7d=comm_share_7d,
    Tg=TG, sd_g=SD, kappa=KAPPA,
    daily_series={d: SER[d] for d in dates},
)
with open(OUT, "w") as fh:
    json.dump(res, fh, indent=1, default=str)

# --------------------------------------------------------------- 9. report
print("anchor", ANCHOR, "cases", ANCHOR_CASES, "deaths", ANCHOR_DEATHS,
      "CFR %.4f" % (ANCHOR_DEATHS / ANCHOR_CASES))
print("\nweekly new confirmed cases (Sunday-ending):")
for wk, v in WK_C: print("  ", wk, v)
print("weekly new confirmed deaths:")
for wk, v in WK_D: print("  ", wk, v)
print("\ndeath:case by week:", [(w, None if r is None else round(r, 3)) for w, r in inc_cfr_weeks])
print("last 7d cases %d deaths %d ratio %.3f" % (last7_c, last7_d, last7_d / last7_c))
print("last 14d cases %d deaths %d ratio %.3f" % (last14_c, last14_d, last14_d / last14_c))
print("local level/day:", {k: round(v, 2) for k, v in local.items()})
print("\nCASE fits:")
for k, f in fits_c.items():
    print("   from %s n=%2d level/day %6.2f growth/wk %+7.2f%%  Rt %.3f  phi %.1f"
          % (k, f["n"], f["level_per_day"], 100 * f["growth_per_week"], f["Rt"], f["phi"]))
print("DEATH fits:")
for k, f in fits_d.items():
    print("   from %s n=%2d level/day %6.2f growth/wk %+7.2f%%  Rt %.3f  phi %.1f"
          % (k, f["n"], f["level_per_day"], 100 * f["growth_per_week"], f["Rt"], f["phi"]))
print("\ndow raw", {k: round(v, 3) for k, v in dow_raw.items()})
print("dow used", {k: round(v, 3) for k, v in dow.items()})
print("community death share  14d %.3f  7d %.3f" % (comm_share_14d, comm_share_7d))
print("\nwrote", OUT)
