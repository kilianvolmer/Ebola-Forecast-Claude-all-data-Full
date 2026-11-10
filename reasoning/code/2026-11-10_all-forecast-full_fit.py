#!/usr/bin/env python3
"""
2026-11-10 combined forecast -- STEP 1/2: shared frame, data preparation,
trend fit for reported CONFIRMED cases, and the reported death:case ratio.

Current-outbreak counts come ONLY from the in-repo national series
    data/processed/DRC_numerical_data_daily.csv
(columns national_cumulative_confirmed_cases / national_cumulative_confirmed_deaths).

Writes reasoning/code/2026-11-10_all-forecast-full_fit.json

Every judgment call is a named module-level parameter carrying the evidence it
rests on in its comment.  Nothing numeric in the output CSVs is typed by hand.
"""
import csv, json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = f"{ROOT}/data/processed/DRC_numerical_data_daily.csv"
OUT    = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_fit.json"

# ----------------------------------------------------------------------------
# Shared frame (pipeline runtime contract)
# ----------------------------------------------------------------------------
FORECAST_DATE = dt.date(2026, 11, 10)               # current UTC date
CUTOFF        = dt.datetime(2026, 11, 10, 0, 0)     # information cutoff 2026-11-10T00:00Z

# ----------------------------------------------------------------------------
# Named judgment calls for the fit
# ----------------------------------------------------------------------------
# Day-of-week factors are estimated on the stretch of dense daily reporting.
# INSP reporting became daily from 2026-08-06; the only break since then is
# 2026-10-07/08, which is handled as an exposure interval, never interpolated.
DOW_WINDOW_START   = dt.date(2026, 8, 6)
# The weekday pattern is a reporting artefact that drifts, so it is only partly
# carried forward.
DOW_SHRINK         = 0.70
# Trend windows (days back from the anchor) entering the Bayesian model average.
TREND_WINDOWS      = [14, 21, 28, 35, 42, 56, 70]
# 2026-07-22 is a documented one-day reconciliation (+369 cases, +236 deaths in
# a single day) -- excluded from every trend window and from the ratio stats.
RECONCILIATION_DATES = {dt.date(2026, 7, 22)}
# Weight rule: half equal weight, half a softmax of each window's
# log-likelihood on the most recent LOCAL_LL_DAYS days (a local-fit score).
WEIGHT_EQUAL_SHARE = 0.50
LOCAL_LL_DAYS      = 21
SOFTMAX_TEMP       = 1.0
# Number of anchor-aligned weeks used for the long-run death:case ratio mean.
DC_RATIO_WEEKS     = 13


def load_series():
    """Returns (cases, deaths, dated_rows).  Nothing is interpolated: a day with
    no row at all, and a row whose value is blank, are both simply absent from
    the dict and therefore enter the fit as a LONGER exposure interval."""
    rows = list(csv.DictReader(open(SERIES)))
    cases, deaths, dated = {}, {}, []
    for r in rows:
        d = dt.date.fromisoformat(r["date"])
        if dt.datetime.combine(d, dt.time()) >= CUTOFF:      # respect the cutoff
            continue
        dated.append(d)
        for col, store in (("national_cumulative_confirmed_cases", cases),
                           ("national_cumulative_confirmed_deaths", deaths)):
            v = r[col].strip()
            if v:
                store[d] = int(v)
    return cases, deaths, dated


def increments(cum):
    """Interval increments: list of (start_exclusive, end_inclusive, count)."""
    ds = sorted(cum)
    return [(a, b, cum[b] - cum[a]) for a, b in zip(ds, ds[1:])]


def dow_factors(incs, shrink):
    """Multiplicative day-of-week factors from 1-day increments only."""
    daily = [(b, c) for a, b, c in incs
             if (b - a).days == 1 and b >= DOW_WINDOW_START and b not in RECONCILIATION_DATES]
    tot = sum(c for _, c in daily); n = len(daily)
    if n == 0:
        return [1.0] * 7
    base = tot / n
    f = []
    for w in range(7):
        xs = [c for d, c in daily if d.weekday() == w]
        f.append((sum(xs) / len(xs)) / base if xs else 1.0)
    m = sum(f) / 7.0
    f = [x / m for x in f]
    f = [1.0 + shrink * (x - 1.0) for x in f]
    m = sum(f) / 7.0
    return [x / m for x in f]


def exposure(a, b, fac):
    """Sum of DOW factors over the days (a, b] -- the interval's reporting exposure."""
    s, d = 0.0, a + dt.timedelta(1)
    while d <= b:
        s += fac[d.weekday()]
        d += dt.timedelta(1)
    return s


def gammaln(x):
    """Vectorised log-gamma (scipy is not available in this environment)."""
    return np.vectorize(math.lgamma, otypes=[float])(np.asarray(x, float))


def nb_loglik(y, mu, k):
    y = np.asarray(y, float); mu = np.asarray(mu, float)
    return float(np.sum(gammaln(y + k) - gammaln(k) - gammaln(y + 1)
                        + k * np.log(k / (k + mu)) + y * np.log(mu / (k + mu))))


def fit_loglinear(points, anchor, fac, k_disp):
    """NB log-linear fit  E[y_i] = exp(a + b t_i) E_i , IRLS."""
    t = np.array([((a_ - anchor).days + (b_ - anchor).days) / 2.0 for a_, b_, _ in points])
    y = np.array([c for _, _, c in points], float)
    E = np.array([exposure(a_, b_, fac) for a_, b_, _ in points])
    beta = np.array([math.log(max(y.sum(), 1) / max(E.sum(), 1e-9)), 0.0])
    X = np.column_stack([np.ones_like(t), t])
    for _ in range(80):
        eta = X @ beta + np.log(E)
        mu = np.exp(np.clip(eta, -20, 20))
        w = mu / (1.0 + mu / k_disp)
        z = (y - mu) / np.maximum(mu, 1e-9)
        A = X.T @ (X * w[:, None]); g = X.T @ (w * z)
        try:
            step = np.linalg.solve(A, g)
        except np.linalg.LinAlgError:
            break
        beta = beta + step
        if np.max(np.abs(step)) < 1e-10:
            break
    eta = X @ beta + np.log(E)
    mu = np.exp(np.clip(eta, -20, 20))
    w = mu / (1.0 + mu / k_disp)
    cov = np.linalg.inv(X.T @ (X * w[:, None]))
    return float(beta[0]), float(beta[1]), float(math.sqrt(max(cov[1, 1], 1e-12))), mu, y, t, E


def estimate_dispersion(points, anchor, fac):
    k = 50.0
    for _ in range(25):
        a, b, se, mu, y, t, E = fit_loglinear(points, anchor, fac, k)
        num = float(np.sum(np.maximum((y - mu) ** 2 - mu, 0.0)))
        den = float(np.sum(mu ** 2))
        k_new = min(max(den / num if num > 0 else 500.0, 2.0), 500.0)
        if abs(k_new - k) < 1e-6:
            return k_new
        k = 0.5 * k + 0.5 * k_new
    return k


def weekly_table(cum, anchor, nweeks=14):
    """7-day windows ending on the anchor weekday."""
    out = []
    for i in range(nweeks, 0, -1):
        end = anchor - dt.timedelta(7 * (i - 1)); start = end - dt.timedelta(7)
        if start in cum and end in cum:
            out.append((end, cum[end] - cum[start]))
    return out


def main():
    cases, deaths, dated = load_series()
    anchor = max(cases)
    assert anchor == max(deaths), (anchor, max(deaths))
    # --- gap / null audit, computed from the file, never hard-coded ----------
    ds = set(dated)
    missing_rows, d = [], min(dated)
    while d <= max(dated):
        if d not in ds:
            missing_rows.append(d.isoformat())
        d += dt.timedelta(1)
    null_cases  = [d.isoformat() for d in dated if d not in cases]
    null_deaths = [d.isoformat() for d in dated if d not in deaths]
    res = {
        "forecast_date": FORECAST_DATE.isoformat(),
        "cutoff": CUTOFF.isoformat() + "Z",
        "anchor_date": anchor.isoformat(),
        "anchor_weekday": anchor.strftime("%A"),
        "anchor_cases": cases[anchor],
        "anchor_deaths": deaths[anchor],
        "series_first_date": min(cases).isoformat(),
        "n_case_obs": len(cases),
        "n_death_obs": len(deaths),
        "calendar_days_with_no_row": missing_rows,
        "null_rows_cases": null_cases,
        "null_rows_deaths": null_deaths,
        "params": {"DOW_WINDOW_START": DOW_WINDOW_START.isoformat(),
                   "DOW_SHRINK": DOW_SHRINK, "TREND_WINDOWS": TREND_WINDOWS,
                   "WEIGHT_EQUAL_SHARE": WEIGHT_EQUAL_SHARE,
                   "LOCAL_LL_DAYS": LOCAL_LL_DAYS, "SOFTMAX_TEMP": SOFTMAX_TEMP,
                   "DC_RATIO_WEEKS": DC_RATIO_WEEKS},
    }

    # horizons: the first four Sundays strictly after the forecast date
    hs, d = [], FORECAST_DATE + dt.timedelta(1)
    while len(hs) < 4:
        if d.weekday() == 6:
            hs.append(d); d += dt.timedelta(7)
        else:
            d += dt.timedelta(1)
    res["horizon_dates"] = [h.isoformat() for h in hs]
    res["days_from_anchor"] = [(h - anchor).days for h in hs]
    cwe = FORECAST_DATE
    while cwe.weekday() != 6:
        cwe -= dt.timedelta(1)
    res["current_week_ending"] = cwe.isoformat()          # latest Sunday <= forecast_date

    for name, cum in (("cases", cases), ("deaths", deaths)):
        incs = increments(cum)
        fac = dow_factors(incs, DOW_SHRINK)
        res[f"dow_{name}"] = fac
        pts_all = [(a, b, c) for a, b, c in incs if b not in RECONCILIATION_DATES]
        k_disp = estimate_dispersion([p for p in pts_all if (anchor - p[1]).days <= 56], anchor, fac)
        res[f"nb_k_{name}"] = k_disp

        fits = []
        for W in TREND_WINDOWS:
            pts = [(a, b, c) for a, b, c in pts_all
                   if (anchor - b).days < W and a >= anchor - dt.timedelta(W + 3)]
            a_, b_, se_, mu, y, t, E = fit_loglinear(pts, anchor, fac, k_disp)
            loc = [(aa, bb, cc) for aa, bb, cc in pts_all if (anchor - bb).days < LOCAL_LL_DAYS]
            tl = np.array([((aa - anchor).days + (bb - anchor).days) / 2.0 for aa, bb, _ in loc])
            yl = np.array([cc for _, _, cc in loc], float)
            El = np.array([exposure(aa, bb, fac) for aa, bb, _ in loc])
            fits.append({"window_days": W, "n_points": len(pts), "log_level": a_,
                         "b_per_day": b_, "se_b_per_day": se_, "growth_per_week": 7.0 * b_,
                         "level_per_day_at_anchor": math.exp(a_),
                         "local_loglik": nb_loglik(yl, np.exp(a_ + b_ * tl) * El, k_disp)})
        lls = np.array([f["local_loglik"] for f in fits])
        sm = np.exp((lls - lls.max()) / SOFTMAX_TEMP); sm /= sm.sum()
        wts = WEIGHT_EQUAL_SHARE * (np.ones(len(fits)) / len(fits)) + (1 - WEIGHT_EQUAL_SHARE) * sm
        wts = wts / wts.sum()
        for f, w in zip(fits, wts):
            f["weight"] = float(w)
        res[f"fits_{name}"] = fits
        res[f"bma_growth_per_week_{name}"] = float(sum(f["weight"] * f["growth_per_week"] for f in fits))
        res[f"bma_level_per_day_{name}"]   = float(sum(f["weight"] * f["level_per_day_at_anchor"] for f in fits))

        def downeutral_rate(nd):
            start = anchor - dt.timedelta(nd)
            return None if start not in cum else (cum[anchor] - cum[start]) / exposure(start, anchor, fac)
        res[f"rate_7d_{name}"]  = downeutral_rate(7)
        res[f"rate_14d_{name}"] = downeutral_rate(14)
        res[f"rate_28d_{name}"] = downeutral_rate(28)
        res[f"weekly_{name}"] = [[d.isoformat(), v] for d, v in weekly_table(cum, anchor, 14)]

        wk = np.array([v for _, v in weekly_table(cum, anchor, 14)], float)
        last5 = np.log(wk[-5:])
        res[f"U_weekly_log_sd_{name}"] = float(np.std(last5 - last5.mean(), ddof=1))
        for n in (3, 4, 5, 8, 10):
            yv = np.log(wk[-n:]); xv = np.arange(n, dtype=float)
            res[f"slope_{n}wk_{name}"] = float(np.polyfit(xv, yv, 1)[0])

    # ---- reported death:case ratio -----------------------------------------
    wc = dict(weekly_table(cases, anchor, 14)); wd = dict(weekly_table(deaths, anchor, 14))
    ratio_weeks = [(d, wd[d] / wc[d]) for d in sorted(wc) if d in wd]
    res["weekly_dc_ratio"] = [[d.isoformat(), round(v, 4)] for d, v in ratio_weeks]
    # Long-run mean: geometric mean over the last DC_RATIO_WEEKS anchor-aligned
    # weeks, dropping any week containing the 2026-07-22 reconciliation.
    clean = [(d, v) for d, v in ratio_weeks
             if not any((d - dt.timedelta(k)) in RECONCILIATION_DATES for k in range(7))]
    tail = clean[-DC_RATIO_WEEKS:]
    res["dc_ratio_longrun_geomean"] = float(np.exp(np.mean([math.log(v) for _, v in tail])))
    res["dc_ratio_longrun_logsd"]   = float(np.std([math.log(v) for _, v in tail], ddof=1))
    res["dc_ratio_weeks_used"] = [d.isoformat() for d, _ in tail]
    # Current level: DOW-neutral 7/14/28-day ratios of the two series.
    for nd in (7, 14, 28):
        res[f"dc_ratio_{nd}d"] = res[f"rate_{nd}d_deaths"] / res[f"rate_{nd}d_cases"]

    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items()
                      if not k.startswith(("fits_", "weekly_"))}, indent=1))
    for nm in ("cases", "deaths"):
        print(f"\n--- {nm} weekly (7d windows ending {anchor.strftime('%A')}) ---")
        print(res[f"weekly_{nm}"])
        print(f"--- {nm} fits ---")
        for f in res[f"fits_{nm}"]:
            print({kk: (round(vv, 5) if isinstance(vv, float) else vv) for kk, vv in f.items()})
    print("\nweekly death:case", res["weekly_dc_ratio"])
    print("long-run dc geomean %.4f (log sd %.4f) over %s"
          % (res["dc_ratio_longrun_geomean"], res["dc_ratio_longrun_logsd"],
             res["dc_ratio_weeks_used"][0] + ".." + res["dc_ratio_weeks_used"][-1]))
    print("current dc 7d %.4f  14d %.4f  28d %.4f"
          % (res["dc_ratio_7d"], res["dc_ratio_14d"], res["dc_ratio_28d"]))


if __name__ == "__main__":
    main()
