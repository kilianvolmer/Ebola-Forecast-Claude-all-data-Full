#!/usr/bin/env python3
"""
2026-10-20 combined forecast -- STEP 1/2: shared frame, data preparation, trend fit.

Reads ONLY the in-repo national series for current-outbreak counts:
    data/processed/DRC_numerical_data_daily.csv
(columns national_cumulative_confirmed_cases / national_cumulative_confirmed_deaths)

Writes reasoning/code/2026-10-20_all-forecast-full_fit.json

Every judgment call is a named module-level parameter with a comment giving the
evidence it rests on.  Nothing numeric in the output CSVs is typed by hand.
"""
import csv, json, math, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = f"{ROOT}/data/processed/DRC_numerical_data_daily.csv"
OUT    = f"{ROOT}/reasoning/code/2026-10-20_all-forecast-full_fit.json"

# ----------------------------------------------------------------------------
# Shared frame (pipeline runtime contract)
# ----------------------------------------------------------------------------
FORECAST_DATE = dt.date(2026, 10, 20)        # current UTC date from the contract
CUTOFF        = dt.datetime(2026, 10, 20, 0, 0)   # information cutoff 2026-10-20T00:00Z

# ----------------------------------------------------------------------------
# Named judgment calls for the fit
# ----------------------------------------------------------------------------
# Day-of-week factors are estimated from the stretch of complete daily reporting.
# INSP reporting became daily and dense from 2026-08-06 onward (the only break
# since then is 2026-10-07/08, handled as an exposure interval).
DOW_WINDOW_START   = dt.date(2026, 8, 6)
# Shrink the raw DOW factors toward 1: the weekday pattern is a reporting
# artefact that drifts, so it is only partly carried forward.
DOW_SHRINK         = 0.70
# Trend windows (days back from the anchor) entering the Bayesian model average.
TREND_WINDOWS      = [14, 21, 28, 35, 42, 56, 70]
# The 2026-07-22 interval is a documented one-day reconciliation
# (+369 cases, +236 deaths in a single day) -- excluded from every trend window.
RECONCILIATION_DATES = {dt.date(2026, 7, 22)}
# Weight rule: half equal weight, half a softmax of each window's
# log-likelihood on the most recent LOCAL_LL_DAYS days (a local-fit score).
WEIGHT_EQUAL_SHARE = 0.50
LOCAL_LL_DAYS      = 21
SOFTMAX_TEMP       = 1.0

# ----------------------------------------------------------------------------
def load_series():
    rows = list(csv.DictReader(open(SERIES)))
    cases, deaths = {}, {}
    for r in rows:
        d = dt.date.fromisoformat(r["date"])
        if dt.datetime.combine(d, dt.time()) >= CUTOFF:   # respect the cutoff
            continue
        for col, store in (("national_cumulative_confirmed_cases", cases),
                           ("national_cumulative_confirmed_deaths", deaths)):
            v = r[col].strip()
            if v:
                store[d] = int(v)
    return cases, deaths


def increments(cum):
    """Interval increments: list of (start_exclusive, end_inclusive, count)."""
    ds = sorted(cum)
    out = []
    for a, b in zip(ds, ds[1:]):
        out.append((a, b, cum[b] - cum[a]))
    return out


def dow_factors(incs, shrink):
    """Multiplicative day-of-week factors from 1-day increments only."""
    daily = [(b, c) for a, b, c in incs
             if (b - a).days == 1 and b >= DOW_WINDOW_START and b not in RECONCILIATION_DATES]
    tot = sum(c for _, c in daily)
    n = len(daily)
    if n == 0:
        return [1.0] * 7
    base = tot / n
    f = []
    for w in range(7):
        xs = [c for d, c in daily if d.weekday() == w]
        f.append((sum(xs) / len(xs)) / base if xs else 1.0)
    # renormalise to mean 1, then shrink toward 1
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


def nb_loglik(y, mu, k):
    """Negative-binomial log-likelihood (mean mu, dispersion k: var = mu + mu^2/k)."""
    from scipy.special import gammaln
    y = np.asarray(y, float); mu = np.asarray(mu, float)
    return float(np.sum(gammaln(y + k) - gammaln(k) - gammaln(y + 1)
                        + k * np.log(k / (k + mu)) + y * np.log(mu / (k + mu))))


def fit_loglinear(points, anchor, fac, k_disp):
    """
    NB log-linear fit  E[y_i] = exp(a + b * t_i) * E_i
    t_i = midpoint of the interval in days relative to the anchor (<= 0).
    Returns (a, b, se_b, fitted list).  IRLS on the Poisson/NB score.
    """
    t = np.array([((a_ - anchor).days + (b_ - anchor).days) / 2.0 for a_, b_, _ in points])
    y = np.array([c for _, _, c in points], float)
    E = np.array([exposure(a_, b_, fac) for a_, b_, _ in points])
    beta = np.array([math.log(max(y.sum(), 1) / max(E.sum(), 1e-9)), 0.0])
    X = np.column_stack([np.ones_like(t), t])
    for _ in range(80):
        eta = X @ beta + np.log(E)
        mu = np.exp(np.clip(eta, -20, 20))
        # NB working weights
        w = mu / (1.0 + mu / k_disp)
        z = (y - mu) / np.maximum(mu, 1e-9)
        WX = X * w[:, None]
        A = X.T @ WX
        g = X.T @ (w * z)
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
    A = X.T @ (X * w[:, None])
    cov = np.linalg.inv(A)
    return float(beta[0]), float(beta[1]), float(math.sqrt(max(cov[1, 1], 1e-12))), mu, y, t, E


def estimate_dispersion(points, anchor, fac):
    """Crude NB dispersion from a 56-day log-linear Poisson fit's Pearson residuals."""
    k = 50.0
    for _ in range(25):
        a, b, se, mu, y, t, E = fit_loglinear(points, anchor, fac, k)
        resid2 = (y - mu) ** 2
        # method-of-moments: var = mu + mu^2/k
        num = float(np.sum(np.maximum(resid2 - mu, 0.0)))
        den = float(np.sum(mu ** 2))
        k_new = den / num if num > 0 else 500.0
        k_new = min(max(k_new, 2.0), 500.0)
        if abs(k_new - k) < 1e-6:
            k = k_new; break
        k = 0.5 * k + 0.5 * k_new
    return k


def weekly_table(cum, anchor, nweeks=12):
    """DOW-aligned 7-day windows ending on the anchor weekday."""
    out = []
    for i in range(nweeks, 0, -1):
        end = anchor - dt.timedelta(7 * (i - 1))
        start = end - dt.timedelta(7)
        if start in cum and end in cum:
            out.append((end, cum[end] - cum[start]))
    return out


def main():
    cases, deaths = load_series()
    anchor = max(d for d in cases if cases[d] is not None)
    assert anchor == max(deaths), (anchor, max(deaths))
    res = {
        "forecast_date": FORECAST_DATE.isoformat(),
        "cutoff": CUTOFF.isoformat() + "Z",
        "anchor_date": anchor.isoformat(),
        "anchor_cases": cases[anchor],
        "anchor_deaths": deaths[anchor],
        "series_first_date": min(cases).isoformat(),
        "series_last_date": anchor.isoformat(),
        "n_case_obs": len(cases),
        "params": {
            "DOW_WINDOW_START": DOW_WINDOW_START.isoformat(),
            "DOW_SHRINK": DOW_SHRINK,
            "TREND_WINDOWS": TREND_WINDOWS,
            "WEIGHT_EQUAL_SHARE": WEIGHT_EQUAL_SHARE,
            "LOCAL_LL_DAYS": LOCAL_LL_DAYS,
            "SOFTMAX_TEMP": SOFTMAX_TEMP,
        },
    }

    # horizons: first four Sundays strictly after the forecast date
    hs, d = [], FORECAST_DATE + dt.timedelta(1)
    while len(hs) < 4:
        if d.weekday() == 6:
            hs.append(d)
            d += dt.timedelta(7)
        else:
            d += dt.timedelta(1)
    res["horizon_dates"] = [h.isoformat() for h in hs]
    res["days_from_anchor"] = [(h - anchor).days for h in hs]
    # current_week_ending = latest Sunday on or before forecast_date
    cwe = FORECAST_DATE
    while cwe.weekday() != 6:
        cwe -= dt.timedelta(1)
    res["current_week_ending"] = cwe.isoformat()

    for name, cum in (("cases", cases), ("deaths", deaths)):
        incs = increments(cum)
        fac = dow_factors(incs, DOW_SHRINK)
        res[f"dow_{name}"] = fac
        pts_all = [(a, b, c) for a, b, c in incs if b not in RECONCILIATION_DATES]
        k_disp = estimate_dispersion([p for p in pts_all if (anchor - p[1]).days <= 56], anchor, fac)
        res[f"nb_k_{name}"] = k_disp

        fits = []
        for W in TREND_WINDOWS:
            pts = [(a, b, c) for a, b, c in pts_all if (anchor - b).days < W and a >= anchor - dt.timedelta(W + 3)]
            a_, b_, se_, mu, y, t, E = fit_loglinear(pts, anchor, fac, k_disp)
            # local score: log-lik of this fit on the last LOCAL_LL_DAYS days
            loc = [(aa, bb, cc) for aa, bb, cc in pts_all if (anchor - bb).days < LOCAL_LL_DAYS]
            tl = np.array([((aa - anchor).days + (bb - anchor).days) / 2.0 for aa, bb, _ in loc])
            yl = np.array([cc for _, _, cc in loc], float)
            El = np.array([exposure(aa, bb, fac) for aa, bb, _ in loc])
            mul = np.exp(a_ + b_ * tl) * El
            fits.append({
                "window_days": W, "n_points": len(pts),
                "log_level": a_, "b_per_day": b_, "se_b_per_day": se_,
                "growth_per_week": 7.0 * b_,
                "level_per_day_at_anchor": math.exp(a_),
                "local_loglik": nb_loglik(yl, mul, k_disp),
            })
        lls = np.array([f["local_loglik"] for f in fits])
        sm = np.exp((lls - lls.max()) / SOFTMAX_TEMP); sm /= sm.sum()
        eq = np.ones(len(fits)) / len(fits)
        wts = WEIGHT_EQUAL_SHARE * eq + (1 - WEIGHT_EQUAL_SHARE) * sm
        wts = wts / wts.sum()
        for f, w in zip(fits, wts):
            f["weight"] = float(w)
        res[f"fits_{name}"] = fits
        res[f"bma_growth_per_week_{name}"] = float(sum(f["weight"] * f["growth_per_week"] for f in fits))
        res[f"bma_level_per_day_{name}"]   = float(sum(f["weight"] * f["level_per_day_at_anchor"] for f in fits))

        # empirical level estimators at the anchor (DOW-neutral per-day rates)
        def downeutral_rate(ndays):
            end = anchor; start = anchor - dt.timedelta(ndays)
            if start not in cum:
                return None
            return (cum[end] - cum[start]) / exposure(start, end, fac)
        res[f"rate_7d_{name}"]  = downeutral_rate(7)
        res[f"rate_14d_{name}"] = downeutral_rate(14)
        res[f"rate_28d_{name}"] = downeutral_rate(28)
        res[f"weekly_{name}"] = [[d.isoformat(), v] for d, v in weekly_table(cum, anchor, 14)]

        wk = np.array([v for _, v in weekly_table(cum, anchor, 14)], float)
        # residual sd of log weekly counts around their own 5-week local mean (noise scale U)
        last5 = np.log(wk[-5:])
        res[f"U_weekly_log_sd_{name}"] = float(np.std(last5 - last5.mean(), ddof=1))
        # short-window slopes for documentation
        for n in (4, 5, 8):
            yv = np.log(wk[-n:]); xv = np.arange(n, dtype=float)
            sl = float(np.polyfit(xv, yv, 1)[0])
            res[f"slope_{n}wk_{name}"] = sl

    # death : case ratio, weekly
    wc = dict(weekly_table(cases, anchor, 14)); wd = dict(weekly_table(deaths, anchor, 14))
    res["weekly_dc_ratio"] = [[d.isoformat(), round(wd[d] / wc[d], 4)] for d in sorted(wc) if d in wd]

    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items()
                      if not k.startswith(("fits_", "weekly_"))}, indent=1))
    for nm in ("cases", "deaths"):
        print(f"\n--- {nm} weekly (7d windows ending anchor weekday) ---")
        print(res[f"weekly_{nm}"])
        print(f"--- {nm} fits ---")
        for f in res[f"fits_{nm}"]:
            print({kk: (round(vv, 5) if isinstance(vv, float) else vv) for kk, vv in f.items()})
    print("\nweekly death:case", res["weekly_dc_ratio"])


if __name__ == "__main__":
    main()
