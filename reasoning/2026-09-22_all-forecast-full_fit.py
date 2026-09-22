#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease (BDBV) - combined five-deliverable forecast, forecast_date 2026-09-22.

STEP 1/3: series integrity, weekly aggregation, day-of-week factors, negative-binomial
log-linear trend fits over nested windows, growth -> Rt, provincial decomposition,
community-death share, laboratory-positivity / ascertainment diagnostics.

OUTBREAK DATA: IN-REPO ONLY
  data/processed/DRC_numerical_data_daily.csv    INSP SitRep daily national cumulatives -> 2026-09-18
  data/spread-summaries/spread_summary.json      INSP SitRep N.128 (reporting day 2026-09-19) + provincial splits
  data/processed/uganda/*                        Uganda MoH dashboard (as of 2026-07-28)

METHOD / PARAMETER SOURCES (web; method or parameter only, never outbreak figures):
  Wallinga & Lipsitch, Proc R Soc B 274:599 (2007)  R = (1 + r*Tg/kappa)^kappa, gamma GI
    https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754
  WHO Ebola Response Team, NEJM 371:1481 (2014)    serial interval mean 15.3 d, sd 9.3 d
    https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
  Nash et al., Lancet Infect Dis (7 Aug 2024)      pooled EVD SI 15.4 d; onset-to-death 9.3 d
    https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract

Writes reasoning/2026-09-22_all-forecast-full_fit.json
"""
import csv, json, math, os, datetime as dt
import numpy as np
from scipy import optimize, stats

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(ROOT, "reasoning", "2026-09-22_all-forecast-full_fit.json")

FORECAST_DATE = dt.date(2026, 9, 22)
ANCHOR = dt.date(2026, 9, 19)           # INSP SitRep N.128, reporting day 19 Sep (Saturday)
BATCH_ARTEFACT = dt.date(2026, 7, 22)   # WHO-quantified data-reconciliation batch, excluded from fits

# ---- extension of the daily CSV by one reporting day, from the in-repo spread summary ----
# data/spread-summaries/spread_summary.json, DRC country record:
#   "INSP's situation report N.128 for the reporting day of 19 September 2026 records 58 new
#    confirmed cases nationally ... taking the cumulative national total to 7,672 confirmed
#    cases and 3,699 confirmed deaths"
EXT = {dt.date(2026, 9, 19): (7672, 3699)}

def load_drc():
    path = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
    rows = []
    with open(path) as fh:
        for r in csv.DictReader(fh):
            if r["national_cumulative_confirmed_cases"]:
                rows.append((dt.date.fromisoformat(r["date"]),
                             int(r["national_cumulative_confirmed_cases"]),
                             int(r["national_cumulative_confirmed_deaths"])))
    for d, (c, k) in EXT.items():
        rows.append((d, c, k))
    rows.sort()
    return rows

series = load_drc()
assert series[-1][0] == ANCHOR, series[-1]
anchor_cases, anchor_deaths = series[-1][1], series[-1][2]
csv_last = [r for r in series if r[0] == dt.date(2026, 9, 18)][0]

non_mono = [(str(b[0]), a[1], b[1], a[2], b[2])
            for a, b in zip(series, series[1:]) if b[1] < a[1] or b[2] < a[2]]
cum = {d: (c, k) for d, c, k in series}

# ---------------------------------------------------------------- weekly (Sunday-ending)
def weekly(metric_idx):
    out = []
    d = dt.date(2026, 7, 19)
    while d <= dt.date(2026, 9, 13):
        prev = d - dt.timedelta(days=7)
        if prev in cum and d in cum:
            out.append((str(d), cum[d][metric_idx] - cum[prev][metric_idx]))
        d += dt.timedelta(days=7)
    return out

weeks_cases = weekly(0)
weeks_deaths = weekly(1)
# current (right-truncated) reporting week: Mon 2026-09-14 -> Sun 2026-09-20, 6 of 7 days published
cur_week_cases = cum[ANCHOR][0] - cum[dt.date(2026, 9, 13)][0]
cur_week_deaths = cum[ANCHOR][1] - cum[dt.date(2026, 9, 13)][1]

# ---------------------------------------------------------------- increments with exposure
def increments(first, metric_idx):
    pts = [(d, v[metric_idx]) for d, v in sorted(cum.items()) if d >= first - dt.timedelta(days=14)]
    inc = []
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        if d1 < first:
            continue
        expo = (d1 - d0).days
        inc.append({"date": d1, "y": v1 - v0, "expo": expo,
                    "t": (d1 - ANCHOR).days, "dow": d1.weekday()})
    return inc

# ---------------------------------------------------------------- NB log-linear fit
def nb_fit(inc, drop_batch=True):
    rows = [r for r in inc if not (drop_batch and r["date"] == BATCH_ARTEFACT)]
    y = np.array([r["y"] for r in rows], float)
    t = np.array([r["t"] for r in rows], float)
    off = np.log(np.array([r["expo"] for r in rows], float))

    def nll(p):
        a, b, lphi = p
        phi = math.exp(lphi)
        mu = np.exp(a + b * t + off)
        mu = np.clip(mu, 1e-9, None)
        return -np.sum(stats.nbinom.logpmf(y, phi, phi / (phi + mu)))

    p0 = np.array([math.log(max(y.mean(), 1.0)), 0.0, math.log(20.0)])
    res = optimize.minimize(nll, p0, method="Nelder-Mead",
                            options={"maxiter": 20000, "xatol": 1e-8, "fatol": 1e-8})
    res = optimize.minimize(nll, res.x, method="Nelder-Mead",
                            options={"maxiter": 20000, "xatol": 1e-10, "fatol": 1e-10})
    a, b, lphi = res.x
    # numerical Hessian -> asymptotic covariance of (a, b)
    h = 1e-4
    H = np.zeros((2, 2))
    base = np.array([a, b, lphi])
    for i in range(2):
        for j in range(2):
            pp, pm, mp, mm = base.copy(), base.copy(), base.copy(), base.copy()
            pp[i] += h; pp[j] += h
            pm[i] += h; pm[j] -= h
            mp[i] -= h; mp[j] += h
            mm[i] -= h; mm[j] -= h
            H[i, j] = (nll(pp) - nll(pm) - nll(mp) + nll(mm)) / (4 * h * h)
    try:
        cov = np.linalg.inv(H)
    except np.linalg.LinAlgError:
        cov = np.diag([0.01, 1e-5])
    return {"n": len(rows), "a": a, "b": b, "phi": math.exp(lphi),
            "level_at_anchor": math.exp(a), "growth_per_week": math.expm1(b * 7),
            "cov": cov.tolist(), "se_a": float(np.sqrt(max(cov[0, 0], 1e-12))),
            "se_b": float(np.sqrt(max(cov[1, 1], 1e-12)))}

WINDOW_STARTS = [dt.date(2026, 7, 13), dt.date(2026, 7, 27), dt.date(2026, 8, 3),
                 dt.date(2026, 8, 10), dt.date(2026, 8, 17), dt.date(2026, 8, 24),
                 dt.date(2026, 8, 31), dt.date(2026, 9, 7)]

fits = {"cases": {}, "deaths": {}}
for mi, name in [(0, "cases"), (1, "deaths")]:
    for w in WINDOW_STARTS:
        fits[name][str(w)] = nb_fit(increments(w, mi))

# ---------------------------------------------------------------- growth -> R (Wallinga-Lipsitch)
TG_MEAN, TG_SD = 15.3, 9.3           # WHO Ebola Response Team, NEJM 2014
KAPPA = (TG_MEAN / TG_SD) ** 2       # gamma shape

def r_to_R(r):
    x = 1.0 + r * TG_MEAN / KAPPA
    return x ** KAPPA if x > 0 else float("nan")

for name in fits:
    for k, f in fits[name].items():
        f["Rt"] = r_to_R(f["b"])
        f["doubling_days"] = (math.log(2) / f["b"]) if f["b"] > 0 else None

# ---------------------------------------------------------------- day-of-week factors
sing = [r for r in increments(dt.date(2026, 8, 1), 0) if r["expo"] == 1 and r["date"] != BATCH_ARTEFACT]
tt = np.array([r["t"] for r in sing], float)
yy = np.array([r["y"] for r in sing], float)
A = np.vstack([np.ones_like(tt), tt]).T
coef, *_ = np.linalg.lstsq(A, np.log(np.clip(yy, 1, None)), rcond=None)
resid = np.log(np.clip(yy, 1, None)) - A @ coef
dow_raw = {}
for r, e in zip(sing, resid):
    dow_raw.setdefault(r["dow"], []).append(e)
dow = {}
for k, v in dow_raw.items():
    m = float(np.mean(v))
    dow[k] = math.exp(0.5 * m)           # empirical-Bayes shrinkage 0.5 toward 1
s = sum(dow.values()) / 7.0
dow = {k: v / s for k, v in dow.items()}
mon_sat = sum(dow[k] for k in range(0, 6))

# ---------------------------------------------------------------- provincial decomposition
# All provincial cumulatives below are read from data/spread-summaries/spread_summary.json
# (INSP SitRep N.121-N.128 province records) - in-repo, no web figure.
prov_cum = {
    "Ituri":      {"2026-09-12": 5615, "2026-09-13": 5659, "2026-09-19": 5913},
    "North Kivu": {"2026-09-12": 1269, "2026-09-13": 1281, "2026-09-19": 1402},
}
# daily new by province, reporting days 13-19 Sep (SitRep N.122-N.128, national record)
prov_daily = {
    "Ituri":      [44, 57, 35, 41, 37, 46, 38],
    "North Kivu": [12, 21, 21, 27, 20, 18, 14],
    "Haut-Uele":  [2, 9, 0, 2, 4, 6, 5],
    "Tshopo":     [0, 0, 1, 1, 5, 3, 1],
    "Bas-Uele":   [0, 0, 2, 0, 0, 0, 0],
}
prov_week_now = {k: sum(v) for k, v in prov_daily.items()}
prov_prev = {"Ituri": 250 / 6 * 7, "North Kivu": 230 / 6 * 7}   # 6 published days 7-12 Sep, SitRep N.116-121

# community-death share (post-mortem swab), reporting days 13-19 Sep, SitRep N.122-N.128
comm = [23, 26, 16, 18, 16, 25, 13]
cte = [12, 9, 16, 10, 18, 12, 10]
comm_share_7d = sum(comm) / (sum(comm) + sum(cte))
comm14 = comm + [28, 32, 31, 29, 19, 31]           # 7-12 Sep from SitRep N.116-N.121
cte14 = cte + [10, 7, 18, 10, 24, 10]
comm_share_14d = sum(comm14) / (sum(comm14) + sum(cte14))

# ---------------------------------------------------------------- trailing rates
def trailing(days, mi):
    d1, d0 = ANCHOR, ANCHOR - dt.timedelta(days=days)
    return (cum[d1][mi] - cum[d0][mi]) / days

trail = {f"{d}d": {"cases": trailing(d, 0), "deaths": trailing(d, 1)} for d in (7, 14, 21, 28)}
prev7 = {"cases": (cum[ANCHOR - dt.timedelta(days=7)][0] - cum[ANCHOR - dt.timedelta(days=14)][0]) / 7,
         "deaths": (cum[ANCHOR - dt.timedelta(days=7)][1] - cum[ANCHOR - dt.timedelta(days=14)][1]) / 7}

# incident death:case ratios
inc_ratio_7 = trail["7d"]["deaths"] / trail["7d"]["cases"]
inc_ratio_14 = trail["14d"]["deaths"] / trail["14d"]["cases"]

out = {
    "forecast_date": str(FORECAST_DATE), "anchor_date": str(ANCHOR),
    "anchor": {"DRC": {"cases": anchor_cases, "deaths": anchor_deaths},
               "Uganda": {"cases": 20, "deaths": 2}},
    "csv_last_day": {"date": str(csv_last[0]), "cases": csv_last[1], "deaths": csv_last[2]},
    "non_monotone": non_mono,
    "weeks_cases": weeks_cases, "weeks_deaths": weeks_deaths,
    "current_week_partial": {"week_ending": "2026-09-20", "days_published": 6,
                             "cases": cur_week_cases, "deaths": cur_week_deaths},
    "trailing": trail, "prev7": prev7,
    "incident_ratio_7d": inc_ratio_7, "incident_ratio_14d": inc_ratio_14,
    "cum_CFR": anchor_deaths / anchor_cases,
    "dow": {str(k): v for k, v in dow.items()}, "dow_mon_sat_sum": mon_sat,
    "fits": {m: {k: {kk: vv for kk, vv in f.items()} for k, f in fits[m].items()} for m in fits},
    "prov_week_now": prov_week_now, "prov_prev_week_equiv": prov_prev,
    "prov_cum": prov_cum,
    "community_death_share_7d": comm_share_7d, "community_death_share_14d": comm_share_14d,
    "Tg_mean": TG_MEAN, "Tg_sd": TG_SD, "kappa": KAPPA,
}
with open(OUT, "w") as fh:
    json.dump(out, fh, indent=1, default=str)

# ---------------------------------------------------------------- report
print("anchor", ANCHOR, anchor_cases, "cases /", anchor_deaths, "deaths ; CSV last day",
      csv_last[0], csv_last[1], csv_last[2])
print("non-monotone steps:", non_mono)
print("\nweekly cases (Sunday-ending):", weeks_cases)
print("weekly deaths:", weeks_deaths)
print("current partial week (to 2026-09-20, 6 d):", cur_week_cases, "cases /", cur_week_deaths, "deaths")
print("  full-week equivalent (Mon-Sat dow sum %.3f of 7): %.1f cases / %.1f deaths"
      % (mon_sat, cur_week_cases / mon_sat * 7, cur_week_deaths / mon_sat * 7))
print("\ntrailing per-day:", json.dumps(trail, indent=1))
print("previous 7 d:", prev7)
print("incident death:case  7d %.3f  14d %.3f ; cumulative CFR %.4f"
      % (inc_ratio_7, inc_ratio_14, anchor_deaths / anchor_cases))
print("community-death share  7d %.3f  14d %.3f" % (comm_share_7d, comm_share_14d))
print("\nday-of-week factors:", {k: round(v, 3) for k, v in sorted(dow.items())})
print("\n%-12s %4s %10s %12s %8s %10s" % ("window", "n", "level/day", "growth/week", "Rt", "phi"))
for m in ("cases", "deaths"):
    print(" --", m)
    for w in WINDOW_STARTS:
        f = fits[m][str(w)]
        print("%-12s %4d %10.1f %11.2f%% %8.3f %10.1f"
              % (str(w), f["n"], f["level_at_anchor"], 100 * f["growth_per_week"], f["Rt"], f["phi"]))
print("\nprovincial new cases, 7 d to 2026-09-19:", prov_week_now)
print("previous-week equivalents:", {k: round(v, 1) for k, v in prov_prev.items()})
