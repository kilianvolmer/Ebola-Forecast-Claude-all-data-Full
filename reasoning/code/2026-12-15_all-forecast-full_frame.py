"""Shared frame + current-state diagnostics for the 2026-12-15 combined BDBV forecast.

forecast_date 2026-12-15, information cutoff 2026-12-15T01:07Z.

Reads ONLY the in-repo DRC national series. Writes _frame.json.
Every number used downstream is produced here, not typed in.
"""
import csv, json, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
SERIES = ROOT / "data/processed/DRC_numerical_data_daily.csv"
OUT = ROOT / "reasoning/code/2026-12-15_all-forecast-full_frame.json"

FORECAST_DATE = dt.date(2026, 12, 15)          # pipeline runtime contract
CUTOFF        = dt.date(2026, 12, 15)          # shared issue time

# ---------------------------------------------------------------- load
rows = list(csv.DictReader(open(SERIES)))
cases, deaths, iso = {}, {}, {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF:
        continue
    if r["national_cumulative_confirmed_cases"]:
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    if r["national_suspected_cases_in_isolation"]:
        iso[d] = int(r["national_suspected_cases_in_isolation"])

anchor_date = max(max(cases), max(deaths))
A_C, A_D = cases[anchor_date], deaths[anchor_date]

# ---------------------------------------------------------------- horizons
hz = []
d = FORECAST_DATE + dt.timedelta(days=1)
while len(hz) < 4:
    if d.weekday() == 6:                        # Sunday
        hz.append(d)
    d += dt.timedelta(days=1)
days_from_anchor = [(h - anchor_date).days for h in hz]
current_week_ending = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)

# ---------------------------------------------------------------- increments
def increments(series):
    """(end_date, days, count) for every consecutive pair of reported cumulatives."""
    ks = sorted(series)
    out = []
    for a, b in zip(ks, ks[1:]):
        out.append((b, (b - a).days, series[b] - series[a]))
    return out

inc_c, inc_d = increments(cases), increments(deaths)

# 2026-07-22 national reconciliation (+369 cases / +236 deaths in one day): excluded
RECON = dt.date(2026, 7, 22)

# ---------------------------------------------------------------- day-of-week factors
def dow_factors(inc, since=dt.date(2026, 8, 6), shrink=0.70):
    tot = [0.0] * 7
    n = [0] * 7
    for end, days, cnt in inc:
        if days != 1 or end < since or end == RECON:
            continue
        tot[end.weekday()] += cnt
        n[end.weekday()] += 1
    mean = [tot[i] / n[i] if n[i] else None for i in range(7)]
    grand = sum(tot) / sum(n)
    f = [(mean[i] / grand if mean[i] else 1.0) for i in range(7)]
    return [1.0 + (1.0 - shrink) * (x - 1.0) for x in f], n

dowc, nc = dow_factors(inc_c)
dowd, nd = dow_factors(inc_d)

def exposure(d0, d1, dow):
    """day-of-week-weighted exposure over (d0, d1]"""
    e, x = 0.0, d0 + dt.timedelta(days=1)
    while x <= d1:
        e += dow[x.weekday()]
        x += dt.timedelta(days=1)
    return e

# ---------------------------------------------------------------- weekly windows ending on the anchor weekday
def window(series, end, days=7):
    if end in series and (end - dt.timedelta(days=days)) in series:
        return series[end] - series[end - dt.timedelta(days=days)]
    return None

weeks = []
for k in range(12, -1, -1):
    e = anchor_date - dt.timedelta(days=7 * k)
    wc, wd = window(cases, e), window(deaths, e)
    if wc is not None and wd is not None:
        weeks.append({"week_ending": e.isoformat(), "cases": wc, "deaths": wd,
                      "ratio": round(wd / wc, 4)})

# ---------------------------------------------------------------- dow-neutral rates
def neutral_rate(series, dow, ndays):
    end, start = anchor_date, anchor_date - dt.timedelta(days=ndays)
    if start not in series:
        ks = [k for k in series if k <= start]
        start = max(ks)
    cnt = series[end] - series[start]
    return cnt / exposure(start, end, dow)

rates_c = {n: neutral_rate(cases, dowc, n) for n in (7, 14, 21, 28, 35)}
rates_d = {n: neutral_rate(deaths, dowd, n) for n in (7, 14, 21, 28, 35)}

# ---------------------------------------------------------------- NB log-linear fits per look-back window
def nb_fit(inc, dow, W, k_disp):
    """E[y] = exp(a + b*t) * exposure ; t in weeks from anchor. IRLS on NB."""
    pts = []
    for end, days, cnt in inc:
        start = end - dt.timedelta(days=days)
        if end > anchor_date or start < anchor_date - dt.timedelta(days=W):
            continue
        if end == RECON or start < RECON <= end:
            continue
        E = exposure(start, end, dow)
        tmid = ((start + dt.timedelta(days=days / 2)) - anchor_date).days / 7.0
        pts.append((tmid, cnt, E))
    if len(pts) < 4:
        return None
    a, b = math.log(max(sum(p[1] for p in pts), 1) / sum(p[2] for p in pts)), 0.0
    for _ in range(80):
        S = [[0.0, 0.0], [0.0, 0.0]]
        g = [0.0, 0.0]
        for t, y, E in pts:
            mu = math.exp(a + b * t) * E
            w = mu / (1.0 + mu / k_disp)
            z = (y - mu) / mu
            x = (1.0, t)
            for i in range(2):
                g[i] += w * z * x[i]
                for j in range(2):
                    S[i][j] += w * x[i] * x[j]
        det = S[0][0] * S[1][1] - S[0][1] * S[1][0]
        if abs(det) < 1e-12:
            break
        da = (S[1][1] * g[0] - S[0][1] * g[1]) / det
        db = (-S[1][0] * g[0] + S[0][0] * g[1]) / det
        a += da; b += db
        if abs(da) + abs(db) < 1e-11:
            break
    det = S[0][0] * S[1][1] - S[0][1] * S[1][0]
    se_b = math.sqrt(S[0][0] / det) if det > 0 else float("nan")
    return {"W": W, "a": a, "b": b, "se_b": se_b, "n": len(pts),
            "intercept_per_day": math.exp(a), "pct_per_wk": 100 * (math.exp(b) - 1),
            "se_pct_per_wk": 100 * se_b, "pts": pts}

def nb_dispersion(inc, dow, W=56):
    """method-of-moments NB k on 1-day increments of the last W days vs a local mean"""
    pts = [(e, c) for e, days, c in inc
           if days == 1 and e > anchor_date - dt.timedelta(days=W) and e <= anchor_date and e != RECON]
    if len(pts) < 10:
        return 30.0
    mu = sum(c for _, c in pts) / len(pts)
    var = sum((c - mu) ** 2 for _, c in pts) / (len(pts) - 1)
    if var <= mu:
        return 200.0
    return mu * mu / (var - mu)

K_C = nb_dispersion(inc_c, dowc)
K_D = nb_dispersion(inc_d, dowd)

WINDOWS = [14, 21, 28, 35, 42, 56, 70]
fits_c = [nb_fit(inc_c, dowc, W, K_C) for W in WINDOWS]
fits_d = [nb_fit(inc_d, dowd, W, K_D) for W in WINDOWS]
fits_c = [f for f in fits_c if f]
fits_d = [f for f in fits_d if f]

# ---------------- BMA: shrink each slope toward flat, weight half equal / half by common-set LL
GROWTH_PRIOR_SD_WK = 0.055
COMMON_DAYS = 21

def loglik_common(f, inc, dow, k_disp):
    ll = 0.0
    for end, days, cnt in inc:
        start = end - dt.timedelta(days=days)
        if end > anchor_date or start < anchor_date - dt.timedelta(days=COMMON_DAYS):
            continue
        if end == RECON or start < RECON <= end:
            continue
        E = exposure(start, end, dow)
        t = ((start + dt.timedelta(days=days / 2)) - anchor_date).days / 7.0
        mu = math.exp(f["a"] + f["b"] * t) * E
        p = k_disp / (k_disp + mu)
        ll += (math.lgamma(cnt + k_disp) - math.lgamma(k_disp) - math.lgamma(cnt + 1)
               + k_disp * math.log(p) + cnt * math.log1p(-p) if p < 1 else 0.0)
    return ll

def bma(fits, inc, dow, k_disp):
    lls = [loglik_common(f, inc, dow, k_disp) for f in fits]
    m = max(lls)
    sm = [math.exp(l - m) for l in lls]
    s = sum(sm)
    wsm = [x / s for x in sm]
    n = len(fits)
    w = [0.5 / n + 0.5 * wsm[i] for i in range(n)]
    out = []
    for f, wi in zip(fits, w):
        se = f["se_b"] if f["se_b"] == f["se_b"] else 0.20
        prec = 1.0 / se ** 2 + 1.0 / GROWTH_PRIOR_SD_WK ** 2
        b_sh = (f["b"] / se ** 2) / prec
        sd_sh = math.sqrt(1.0 / prec)
        out.append({"W": f["W"], "raw_pct_wk": f["pct_per_wk"], "se_pct_wk": f["se_pct_per_wk"],
                    "weight": wi, "shrunk_pct_wk": 100 * (math.exp(b_sh) - 1),
                    "b_shrunk": b_sh, "sd_shrunk": sd_sh,
                    "intercept_per_day": f["intercept_per_day"], "n": f["n"]})
    b_bar = sum(o["weight"] * o["b_shrunk"] for o in out)
    var = (sum(o["weight"] * o["sd_shrunk"] ** 2 for o in out)
           + sum(o["weight"] * (o["b_shrunk"] - b_bar) ** 2 for o in out))
    icpt = sum(o["weight"] * o["intercept_per_day"] for o in out)
    return out, b_bar, math.sqrt(var), icpt

tab_c, b_c, sd_c, icpt_c = bma(fits_c, inc_c, dowc, K_C)
tab_d, b_d, sd_d, icpt_d = bma(fits_d, inc_d, dowd, K_D)

# ---------------------------------------------------------------- log-slopes of the weekly series
def slope_weeks(n, key):
    ws = weeks[-n:]
    if len(ws) < n:
        return None
    ys = [math.log(w[key]) for w in ws]
    xs = list(range(len(ys)))
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return 100 * (math.exp(b) - 1)

slopes = {f"{n}wk": {"cases": slope_weeks(n, "cases"), "deaths": slope_weeks(n, "deaths")}
          for n in (3, 4, 5, 6, 8, 10, 13)}

# realised 5-week log sd of the weekly counts
def logsd(n, key):
    ys = [math.log(w[key]) for w in weeks[-n:]]
    m = sum(ys) / len(ys)
    return math.sqrt(sum((y - m) ** 2 for y in ys) / (len(ys) - 1))

U_C, U_D = logsd(5, "cases"), logsd(5, "deaths")

# ---------------------------------------------------------------- death:case ratio
ratios = [w["ratio"] for w in weeks]
lr = [math.log(r) for r in ratios]
rho_bar_flat = math.exp(sum(lr) / len(lr))
rho_sd = math.sqrt(sum((x - sum(lr) / len(lr)) ** 2 for x in lr) / (len(lr) - 1))
# EWMA geometric mean of the weekly ratios, 6-week half-life (kept from the 2026-11-24 round)
RHO_EWMA_HALFLIFE_WK = 6.0
_lam = 0.5 ** (1.0 / RHO_EWMA_HALFLIFE_WK)
_w = [_lam ** (len(lr) - 1 - i) for i in range(len(lr))]
rho_bar = math.exp(sum(wi * x for wi, x in zip(_w, lr)) / sum(_w))

# ---------------------------------------------------------------- recent daily increments & isolation census
recent = []
for end, days, cnt in inc_c:
    if end >= anchor_date - dt.timedelta(days=13):
        dd = next((c for e, dy, c in inc_d if e == end), None)
        recent.append({"end": end.isoformat(), "days": days, "cases": cnt, "deaths": dd,
                       "dow": end.strftime("%a"), "iso": iso.get(end)})

iso_recent = {d.isoformat(): v for d, v in sorted(iso.items()) if d >= dt.date(2026, 10, 25)}
iso_7 = [v for d, v in sorted(iso.items()) if anchor_date - dt.timedelta(days=7) < d <= anchor_date]
iso_prev7 = [v for d, v in sorted(iso.items())
             if anchor_date - dt.timedelta(days=14) < d <= anchor_date - dt.timedelta(days=7)]

frame = {
    "forecast_date": FORECAST_DATE.isoformat(),
    "information_cutoff": CUTOFF.isoformat(),
    "anchor_date": anchor_date.isoformat(),
    "anchor_cases": A_C, "anchor_deaths": A_D,
    "anchor_recovered": None,
    "horizon_dates": [h.isoformat() for h in hz],
    "days_from_anchor": days_from_anchor,
    "current_week_ending": current_week_ending.isoformat(),
    "window_days": [days_from_anchor[0]] + [7, 7, 7],
    "dow_factors_cases": dowc, "dow_factors_deaths": dowd,
    "dow_n_cases": nc, "dow_n_deaths": nd,
    "weeks": weeks,
    "rates_cases": rates_c, "rates_deaths": rates_d,
    "k_cases": K_C, "k_deaths": K_D,
    "bma_cases": {"table": tab_c, "b": b_c, "pct_per_wk": 100 * (math.exp(b_c) - 1),
                  "sd": sd_c, "intercept_per_day": icpt_c},
    "bma_deaths": {"table": tab_d, "b": b_d, "pct_per_wk": 100 * (math.exp(b_d) - 1),
                   "sd": sd_d, "intercept_per_day": icpt_d},
    "slopes": slopes, "U_cases": U_C, "U_deaths": U_D,
    "rho_bar": rho_bar, "rho_bar_flat": rho_bar_flat, "rho_log_sd": rho_sd, "ratios": ratios,
    "recent_increments": recent,
    "isolation_census": iso_recent,
    "iso_mean_last7": sum(iso_7) / len(iso_7) if iso_7 else None,
    "iso_mean_prev7": sum(iso_prev7) / len(iso_prev7) if iso_prev7 else None,
    "exposure_windows_cases": None, "exposure_windows_deaths": None,
}

# exposures for the four forecast windows
bounds = [anchor_date] + hz
frame["exposure_windows_cases"] = [exposure(bounds[i], bounds[i + 1], dowc) for i in range(4)]
frame["exposure_windows_deaths"] = [exposure(bounds[i], bounds[i + 1], dowd) for i in range(4)]

OUT.write_text(json.dumps(frame, indent=1, default=str))

# ---------------------------------------------------------------- print
print("anchor", anchor_date, A_C, A_D, "| horizons", [h.isoformat() for h in hz],
      "| days_from_anchor", days_from_anchor, "| current_week_ending", current_week_ending)
print("window days", frame["window_days"], "exposures C", [round(x,3) for x in frame['exposure_windows_cases']],
      "D", [round(x,3) for x in frame['exposure_windows_deaths']])
print("\nweekly windows ending", anchor_date.strftime('%a'))
for w in weeks:
    print(" ", w["week_ending"], w["cases"], w["deaths"], w["ratio"])
print("\ndow factors cases", [round(x, 3) for x in dowc], nc)
print("dow factors deaths", [round(x, 3) for x in dowd], nd)
print("\nrates cases", {k: round(v, 2) for k, v in rates_c.items()})
print("rates deaths", {k: round(v, 2) for k, v in rates_d.items()})
print("dispersion k_cases %.1f k_deaths %.1f" % (K_C, K_D))
print("\nBMA cases: %.3f %%/wk (sd %.4f log), intercept %.2f/day" % (frame['bma_cases']['pct_per_wk'], sd_c, icpt_c))
for o in tab_c:
    print("   W=%2d raw %+7.2f se %5.2f w %.3f shrunk %+6.2f icpt %.2f n=%d"
          % (o["W"], o["raw_pct_wk"], o["se_pct_wk"], o["weight"], o["shrunk_pct_wk"], o["intercept_per_day"], o["n"]))
print("BMA deaths: %.3f %%/wk (sd %.4f log), intercept %.2f/day" % (frame['bma_deaths']['pct_per_wk'], sd_d, icpt_d))
for o in tab_d:
    print("   W=%2d raw %+7.2f se %5.2f w %.3f shrunk %+6.2f icpt %.2f n=%d"
          % (o["W"], o["raw_pct_wk"], o["se_pct_wk"], o["weight"], o["shrunk_pct_wk"], o["intercept_per_day"], o["n"]))
print("\nslopes", json.dumps({k: {m: (round(v, 2) if v else None) for m, v in d.items()} for k, d in slopes.items()}))
print("U_cases %.4f U_deaths %.4f" % (U_C, U_D))
print("rho_bar(EWMA 6wk hl) %.4f  rho_bar(flat) %.4f  log sd %.4f\n  ratios %s" % (rho_bar, rho_bar_flat, rho_sd, [round(r, 3) for r in ratios]))
print("\nrecent increments:")
for r in recent:
    print("  ", r["end"], r["dow"], "d=%d" % r["days"], "C", r["cases"], "D", r["deaths"], "iso", r["iso"])
print("iso mean last7 %.0f prev7 %.0f" % (frame["iso_mean_last7"], frame["iso_mean_prev7"]))
