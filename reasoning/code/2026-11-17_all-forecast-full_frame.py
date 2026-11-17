#!/usr/bin/env python3
"""
2026-11-17 combined forecast — shared frame and current-state diagnostics.

Derives ONCE, for reuse by every deliverable:
  forecast_date, anchor_date, anchors, horizon dates, days_from_anchor,
  current_week_ending, weekly windows, growth diagnostics, day-of-week factors,
  negative-binomial dispersion, death:case ratio statistics.

Writes reasoning/code/2026-11-17_all-forecast-full_frame.json
"""
import csv, json, math, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
OUT = os.path.join(ROOT, "reasoning", "code", "2026-11-17_all-forecast-full_frame.json")

FORECAST_DATE = dt.date(2026, 11, 17)          # pipeline runtime contract (UTC)
COUNTRY = "DRC"

# ----------------------------------------------------------------- load the series
cases, deaths, recov = {}, {}, {}
with open(SERIES) as f:
    for r in csv.DictReader(f):
        d = dt.date.fromisoformat(r["date"])
        if r["national_cumulative_confirmed_cases"]:
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"]:
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
        if r["national_cumulative_recovered_cases"]:
            recov[d] = int(r["national_cumulative_recovered_cases"])

# anchor = latest date <= cutoff reporting either cumulative metric
ANCHOR = max(d for d in set(cases) | set(deaths) if d <= FORECAST_DATE)
A_CASES, A_DEATHS = cases[ANCHOR], deaths[ANCHOR]

# horizons = first four Sundays strictly after forecast_date
def next_sundays(after, n):
    out, d = [], after + dt.timedelta(days=1)
    while len(out) < n:
        if d.weekday() == 6:
            out.append(d)
        d += dt.timedelta(days=1)
    return out

HORIZONS = next_sundays(FORECAST_DATE, 4)
DFA = [(h - ANCHOR).days for h in HORIZONS]
# latest Sunday on or before forecast_date
CWE = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)

# ------------------------------------------------------- weekly anchor-aligned windows
def cum(series, d):
    return series.get(d)

weeks = []
for i in range(18, -1, -1):
    e = ANCHOR - dt.timedelta(days=7 * i)
    s = e - dt.timedelta(days=7)
    if s in cases and e in cases and s in deaths and e in deaths:
        wc, wd = cases[e] - cases[s], deaths[e] - deaths[s]
        weeks.append(dict(week_ending=str(e), cases=wc, deaths=wd,
                          ratio=round(wd / wc, 4) if wc else None))

def logslope(vals):
    """OLS slope of log(vals) on index (per step)."""
    n = len(vals)
    if n < 2:
        return None
    ys = [math.log(v) for v in vals]
    mx, my = (n - 1) / 2.0, sum(ys) / n
    sxy = sum((i - mx) * (ys[i] - my) for i in range(n))
    sxx = sum((i - mx) ** 2 for i in range(n))
    return sxy / sxx

slopes = {}
for w in (3, 4, 5, 6, 8, 10, 13):
    if len(weeks) >= w:
        slopes[f"{w}wk"] = dict(
            cases=round(logslope([x["cases"] for x in weeks[-w:]]), 5),
            deaths=round(logslope([x["deaths"] for x in weeks[-w:]]), 5))

# day-of-week-neutral rolling rates at the anchor
def rate_over(series, days):
    s = ANCHOR - dt.timedelta(days=days)
    if s not in series:
        return None
    return (series[ANCHOR] - series[s]) / days

rates = {f"{d}d": dict(cases=round(rate_over(cases, d), 3) if rate_over(cases, d) else None,
                       deaths=round(rate_over(deaths, d), 3) if rate_over(deaths, d) else None)
         for d in (7, 14, 21, 28, 35)}

# realised 5-week log sd of weekly counts (the U floor used by the turning-point bands)
def logsd(vals):
    ys = [math.log(v) for v in vals]
    m = sum(ys) / len(ys)
    return math.sqrt(sum((y - m) ** 2 for y in ys) / (len(ys) - 1))

U_cases = logsd([x["cases"] for x in weeks[-5:]])
U_deaths = logsd([x["deaths"] for x in weeks[-5:]])

# death:case ratio: 13 anchor-aligned clean weeks (the 2026-07-22 reconciliation week out)
clean = [w for w in weeks[-14:] if w["week_ending"] != "2026-07-25"]
rho_logs = [math.log(w["ratio"]) for w in clean]
rho_bar = math.exp(sum(rho_logs) / len(rho_logs))
rho_logsd = math.sqrt(sum((x - math.log(rho_bar)) ** 2 for x in rho_logs) / (len(rho_logs) - 1))

# ------------------------------------------------------- interval increments for fitting
dates_c = sorted(cases)
dates_d = sorted(deaths)
EXCLUDE_END = dt.date(2026, 7, 22)      # national reconciliation day (+369 cases, +236 deaths)

def increments(series):
    ds = sorted(series)
    out = []
    for a, b in zip(ds, ds[1:]):
        if b == EXCLUDE_END:
            continue
        out.append(dict(start=a, end=b, days=(b - a).days, y=series[b] - series[a]))
    return out

INC_C, INC_D = increments(cases), increments(deaths)

# day-of-week factors from 1-day increments since 2026-08-06, shrunk 70% toward 1
def dow_factors(inc, since=dt.date(2026, 8, 6)):
    by = {k: [] for k in range(7)}
    for r in inc:
        if r["days"] == 1 and r["end"] >= since:
            by[r["end"].weekday()].append(r["y"])
    gm = sum(sum(v) for v in by.values()) / sum(len(v) for v in by.values())
    f = {}
    for k, v in by.items():
        raw = (sum(v) / len(v)) / gm if v else 1.0
        f[k] = 1.0 + 0.30 * (raw - 1.0)          # 70% shrink toward 1
    m = sum(f.values()) / 7.0
    return {k: round(f[k] / m, 5) for k in f}

DOW_C, DOW_D = dow_factors(INC_C), dow_factors(INC_D)

# negative-binomial dispersion k on 1-day increments of the last 56 days
def nb_k(inc, dow, since):
    pts = [r for r in inc if r["days"] == 1 and r["end"] >= since]
    mu = sum(r["y"] for r in pts) / len(pts)
    # expected = mu * dow factor
    num = 0.0
    for r in pts:
        e = mu * dow[r["end"].weekday()]
        num += (r["y"] - e) ** 2 - e
    extra = max(num / len(pts), 1e-9)
    return mu * mu / extra

K_C = nb_k(INC_C, DOW_C, ANCHOR - dt.timedelta(days=56))
K_D = nb_k(INC_D, DOW_D, ANCHOR - dt.timedelta(days=56))

# ---------------------------------- negative-binomial log-linear BMA over look-back windows
def fit_window(inc, dow, W, k):
    """IRLS Poisson/NB fit of log E[y] = a + b*t + log(exposure), t in weeks from anchor."""
    pts = []
    for r in inc:
        if r["end"] <= ANCHOR and r["end"] > ANCHOR - dt.timedelta(days=W):
            expo = sum(dow[(r["start"] + dt.timedelta(days=i + 1)).weekday()] for i in range(r["days"]))
            tmid = ((r["start"] + dt.timedelta(days=r["days"] / 2.0)) - ANCHOR).days / 7.0
            pts.append((tmid, r["y"], expo))
    if len(pts) < 4:
        return None
    a, b = math.log(max(sum(p[1] for p in pts) / max(sum(p[2] for p in pts), 1e-9), 1e-6)), 0.0
    for _ in range(60):
        s11 = s12 = s22 = g1 = g2 = 0.0
        for t, y, e in pts:
            mu = math.exp(a + b * t) * e
            w = mu / (1.0 + mu / k)             # NB working weight
            z = (y - mu) / max(mu, 1e-9)
            g1 += w * z; g2 += w * z * t
            s11 += w; s12 += w * t; s22 += w * t * t
        det = s11 * s22 - s12 * s12
        if abs(det) < 1e-12:
            break
        da = (s22 * g1 - s12 * g2) / det
        db = (s11 * g2 - s12 * g1) / det
        a += da; b += db
        if abs(da) < 1e-10 and abs(db) < 1e-10:
            break
    s11 = s12 = s22 = 0.0
    for t, y, e in pts:
        mu = math.exp(a + b * t) * e
        w = mu / (1.0 + mu / k)
        s11 += w; s12 += w * t; s22 += w * t * t
    det = s11 * s22 - s12 * s12
    se_b = math.sqrt(s11 / det) if det > 0 else 1.0
    return dict(W=W, a=a, b=b, se_b=se_b, n=len(pts),
                intercept_per_day=math.exp(a), growth_wk=math.exp(b) - 1.0)

def eval_ll(fit, inc, dow, k, eval_days=21):
    """Out-of-window-neutral comparison: every fit is scored on the SAME evaluation set,
    the increments ending in the last `eval_days` days."""
    ll = 0.0
    for r in inc:
        if r["end"] <= ANCHOR and r["end"] > ANCHOR - dt.timedelta(days=eval_days):
            expo = sum(dow[(r["start"] + dt.timedelta(days=i + 1)).weekday()] for i in range(r["days"]))
            t = ((r["start"] + dt.timedelta(days=r["days"] / 2.0)) - ANCHOR).days / 7.0
            mu = math.exp(fit["a"] + fit["b"] * t) * expo
            y = r["y"]
            ll += (math.lgamma(y + k) - math.lgamma(k) - math.lgamma(y + 1)
                   + k * math.log(k / (k + mu)) + y * math.log(mu / (k + mu)))
    return ll

WINDOWS = [14, 21, 28, 35, 42, 56, 70]
GROWTH_PRIOR_SD_WK = 0.055       # normal-normal shrinkage of each window's slope toward flat

def bma(inc, dow, k):
    fits = [fit_window(inc, dow, W, k) for W in WINDOWS]
    fits = [f for f in fits if f]
    for f in fits:
        f["ll"] = eval_ll(f, inc, dow, k)
    mll = max(f["ll"] for f in fits)
    sm = [math.exp(f["ll"] - mll) for f in fits]
    ssm = sum(sm)
    out = []
    for f, s in zip(fits, sm):
        w = 0.5 / len(fits) + 0.5 * s / ssm
        prior_sd = math.log(1 + GROWTH_PRIOR_SD_WK)
        post = f["b"] * (prior_sd ** 2) / (prior_sd ** 2 + f["se_b"] ** 2)
        post_sd = math.sqrt((prior_sd ** 2 * f["se_b"] ** 2) / (prior_sd ** 2 + f["se_b"] ** 2))
        out.append(dict(W=f["W"], raw_growth_wk=round(f["growth_wk"], 5),
                        se_wk=round(f["se_b"], 5), weight=round(w, 4),
                        shrunk_b=post, shrunk_sd=post_sd,
                        shrunk_growth_wk=round(math.exp(post) - 1, 5),
                        intercept_per_day=round(f["intercept_per_day"], 4)))
    mean_b = sum(f["weight"] * f["shrunk_b"] for f in out) / sum(f["weight"] for f in out)
    inter = sum(f["weight"] * f["intercept_per_day"] for f in out) / sum(f["weight"] for f in out)
    return out, mean_b, inter

BMA_C, B_C, INTER_C = bma(INC_C, DOW_C, K_C)
BMA_D, B_D, INTER_D = bma(INC_D, DOW_D, K_D)

frame = dict(
    forecast_date=str(FORECAST_DATE),
    anchor_date=str(ANCHOR),
    anchor_cases=A_CASES, anchor_deaths=A_DEATHS,
    anchor_recovered=recov.get(ANCHOR),
    horizons=[dict(horizon=f"+{i+1}", horizon_date=str(HORIZONS[i]), days_from_anchor=DFA[i])
              for i in range(4)],
    current_week_ending=str(CWE),
    window_days=[DFA[0]] + [7, 7, 7],
    weeks=weeks,
    slopes=slopes,
    rates=rates,
    U_cases=round(U_cases, 4), U_deaths=round(U_deaths, 4),
    rho_bar=round(rho_bar, 5), rho_logsd=round(rho_logsd, 5),
    rho_7d=round((A_DEATHS - deaths[ANCHOR - dt.timedelta(days=7)]) /
                 (A_CASES - cases[ANCHOR - dt.timedelta(days=7)]), 5),
    rho_14d=round((A_DEATHS - deaths[ANCHOR - dt.timedelta(days=14)]) /
                  (A_CASES - cases[ANCHOR - dt.timedelta(days=14)]), 5),
    dow_cases={str(k): v for k, v in DOW_C.items()},
    dow_deaths={str(k): v for k, v in DOW_D.items()},
    nb_k_cases=round(K_C, 2), nb_k_deaths=round(K_D, 2),
    bma_cases=BMA_C, bma_deaths=BMA_D,
    bma_mean_growth_cases_wk=round(math.exp(B_C) - 1, 5),
    bma_mean_growth_deaths_wk=round(math.exp(B_D) - 1, 5),
    bma_intercept_cases_per_day=round(INTER_C, 4),
    bma_intercept_deaths_per_day=round(INTER_D, 4),
)

with open(OUT, "w") as f:
    json.dump(frame, f, indent=1)

print("forecast_date", FORECAST_DATE, "anchor", ANCHOR, "cases", A_CASES, "deaths", A_DEATHS)
print("horizons", [(h["horizon"], h["horizon_date"], h["days_from_anchor"]) for h in frame["horizons"]])
print("current_week_ending", CWE, " window days", frame["window_days"])
print("\nweekly (last 10):")
for w in weeks[-10:]:
    print("  ", w)
print("\nslopes (%/wk):")
for k, v in slopes.items():
    print("  ", k, "cases", round(100*(math.exp(v['cases'])-1), 2), " deaths", round(100*(math.exp(v['deaths'])-1), 2))
print("\nrates per day:", rates)
print("U_cases", round(U_cases, 4), "U_deaths", round(U_deaths, 4))
print("rho_bar", round(rho_bar, 4), "logsd", round(rho_logsd, 4), "rho_7d", frame["rho_7d"], "rho_14d", frame["rho_14d"])
print("nb k:", round(K_C, 1), round(K_D, 1))
print("\nBMA cases:")
for f_ in BMA_C:
    print("  W", f_["W"], "raw %/wk", round(100*f_["raw_growth_wk"],2), "se", round(100*f_["se_wk"],2),
          "w", f_["weight"], "shrunk %/wk", round(100*f_["shrunk_growth_wk"],2), "intercept/day", f_["intercept_per_day"])
print("  BMA mean growth %/wk", round(100*(math.exp(B_C)-1), 3), "intercept/day", round(INTER_C,3))
print("\nBMA deaths:")
for f_ in BMA_D:
    print("  W", f_["W"], "raw %/wk", round(100*f_["raw_growth_wk"],2), "se", round(100*f_["se_wk"],2),
          "w", f_["weight"], "shrunk %/wk", round(100*f_["shrunk_growth_wk"],2), "intercept/day", f_["intercept_per_day"])
print("  BMA mean growth %/wk", round(100*(math.exp(B_D)-1), 3), "intercept/day", round(INTER_D,3))
