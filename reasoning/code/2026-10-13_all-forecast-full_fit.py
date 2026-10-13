#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease (DRC) - combined five-deliverable forecast, forecast_date 2026-10-13.

STAGE 1 of 4: series integrity, shared frame, day-of-week factors, negative-binomial
log-linear trend fits over nested windows, growth -> R, weekly aggregation, provincial
decomposition, CFR deconvolution, laboratory / response indicators.

Writes  reasoning/code/2026-10-13_all-forecast-full_fit.json

ALL current-outbreak numbers come from files under data/ in this repository:
  * data/processed/DRC_numerical_data_daily.csv      (the reference national series)
  * data/spread-summaries/spread_summary.json        (INSP SitRep daily totals, used ONLY to
                                                      fill the three days on which the daily
                                                      CSV carries no cumulative value, and for
                                                      the provincial / community-death splits)
Run with:  /usr/bin/python3.13 reasoning/code/2026-10-13_all-forecast-full_fit.py
"""
import csv, json, math, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.environ.get("FIT_OUT") or os.path.join(ROOT, "reasoning", "code", "2026-10-13_all-forecast-full_fit.json")

# ----------------------------------------------------------------------------------
# 0. Shared frame (Step 2 of the brief) - derived, never typed
# ----------------------------------------------------------------------------------
FORECAST_DATE = dt.date(2026, 10, 13)          # pipeline runtime contract (current UTC date)
CUTOFF = dt.datetime(2026, 10, 13, 0, 0, 0)    # information cutoff = shared issue time


def d(s):
    return dt.date(*map(int, s.split("-")))


# ----------------------------------------------------------------------------------
# 1. The reference national series
# ----------------------------------------------------------------------------------
series = {}          # date -> (cum_cases, cum_deaths)  as published in the daily CSV
with open(os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")) as f:
    for row in csv.DictReader(f):
        day = d(row["date"])
        if day > FORECAST_DATE:
            continue
        c = row["national_cumulative_confirmed_cases"].strip()
        k = row["national_cumulative_confirmed_deaths"].strip()
        if c and k:
            series[day] = (int(c), int(k))

anchor_date = max(series)
anchor_cases, anchor_deaths = series[anchor_date]

# --- in-repo SitRep fills for the three days the daily CSV leaves without a value -------
# SitRep N 143 (reporting day 2026-10-04) gives cumulative 8,603 / 4,148 AND 59 new cases /
# 34 new deaths of the day, which fixes 2026-10-03 by subtraction.  SitRep N 146 and N 147
# give 2026-10-07 and 2026-10-08 directly.  All three are read out of
# data/spread-summaries/spread_summary.json (the DRC country record).
SITREP_FILL = {
    d("2026-10-03"): (8603 - 59, 4148 - 34),   # N 143 for 2026-10-04: 59 new cases, 23+11 deaths
    d("2026-10-07"): (8787, 4242),             # N 146
    d("2026-10-08"): (8845, 4275),             # N 147
}
full = dict(series)
for k, v in SITREP_FILL.items():
    if k not in full and k <= anchor_date:
        full[k] = v

days = sorted(full)
first_day = days[0]

# series integrity -------------------------------------------------------------------
nonmono_c = [str(b) for a, b in zip(days, days[1:]) if full[b][0] < full[a][0]]
nonmono_d = [str(b) for a, b in zip(days, days[1:]) if full[b][1] < full[a][1]]

# daily increments over each published interval
intervals = []        # (end_date, gap_days, dcases, ddeaths)
for a, b in zip(days, days[1:]):
    intervals.append((b, (b - a).days, full[b][0] - full[a][0], full[b][1] - full[a][1]))

# the single documented reconciliation batch (2026-07-22: +369 cases / +236 deaths in one day)
BATCH_EXCLUDE = d("2026-07-22")
# sensitivity switch: treat 2026-10-03 (the +102 day, on which no SitRep is in the repo)
# as a reconciliation batch and drop it from the trend fits.
EXCLUDE_1003 = os.environ.get("FIT_EXCLUDE_1003") == "1"

# ----------------------------------------------------------------------------------
# 2. Daily series on a complete grid (linear interpolation inside the remaining gaps)
# ----------------------------------------------------------------------------------
grid = []
cur = first_day
while cur <= anchor_date:
    grid.append(cur)
    cur += dt.timedelta(days=1)

cumC, cumD = {}, {}
for i, day in enumerate(grid):
    if day in full:
        cumC[day], cumD[day] = full[day]
for day in grid:                      # interpolate the remaining multi-day gaps
    if day in cumC:
        continue
    prev = max(x for x in full if x < day)
    nxt = min(x for x in full if x > day)
    w = (day - prev).days / (nxt - prev).days
    cumC[day] = full[prev][0] + w * (full[nxt][0] - full[prev][0])
    cumD[day] = full[prev][1] + w * (full[nxt][1] - full[prev][1])

newC = {grid[i]: cumC[grid[i]] - cumC[grid[i - 1]] for i in range(1, len(grid))}
newD = {grid[i]: cumD[grid[i]] - cumD[grid[i - 1]] for i in range(1, len(grid))}


def window_sum(series_map, end, n):
    """sum over the n days ending `end` (inclusive)"""
    tot = 0.0
    for i in range(n):
        day = end - dt.timedelta(days=i)
        tot += series_map.get(day, 0.0)
    return tot


# weekly totals, 7-day windows ending on the anchor weekday, back 10 weeks
weekly = []
for k in range(10, -1, -1):
    end = anchor_date - dt.timedelta(days=7 * k)
    if end - dt.timedelta(days=6) < first_day:
        continue
    weekly.append({
        "week_ending": str(end),
        "cases": round(window_sum(newC, end, 7), 1),
        "deaths": round(window_sum(newD, end, 7), 1),
    })

# trailing per-day rates
trail = {}
for n in (7, 14, 21, 28):
    trail[n] = {"cases": window_sum(newC, anchor_date, n) / n,
                "deaths": window_sum(newD, anchor_date, n) / n}

# ----------------------------------------------------------------------------------
# 3. Day-of-week factors (empirical-Bayes shrunk, single-day intervals from 2026-08-01)
# ----------------------------------------------------------------------------------
DOW_FROM = d("2026-08-01")
SHRINK = 0.5


def dow_factors(series_map):
    tot = [0.0] * 7
    cnt = [0] * 7
    for day, v in series_map.items():
        if day < DOW_FROM or day == BATCH_EXCLUDE:
            continue
        prev = day - dt.timedelta(days=1)
        if prev not in full or day not in full:   # only genuine single-day published steps
            continue
        tot[day.weekday()] += v
        cnt[day.weekday()] += 1
    mean = sum(tot) / max(sum(cnt), 1)
    raw = [(tot[i] / cnt[i]) / mean if cnt[i] else 1.0 for i in range(7)]
    shr = [1.0 + SHRINK * (r - 1.0) for r in raw]
    s = sum(shr)
    return [7.0 * x / s for x in shr]            # normalised to sum to 7


dowC = dow_factors(newC)
dowD = dow_factors(newD)

# ----------------------------------------------------------------------------------
# 4. Negative-binomial log-linear trend fits over nested windows
#    mu_i = E_i * exp(a + b * t_i),  E_i = sum of dow factors over the interval
#    t = 0 at the anchor.  NB2 likelihood, phi estimated by moment matching, (a,b) by IRLS.
# ----------------------------------------------------------------------------------
def fit_window(start, series_map, dow):
    obs = []
    for (end, gap, dc, dd) in intervals:
        y = dc if series_map is newC else dd
        if end < start or end > anchor_date or end == BATCH_EXCLUDE:
            continue
        if EXCLUDE_1003 and end == d("2026-10-03"):
            continue
        E = sum(dow[(end - dt.timedelta(days=j)).weekday()] for j in range(gap))
        t = (end - anchor_date).days - (gap - 1) / 2.0     # interval mid-point
        obs.append((t, E, float(y)))
    n = len(obs)
    if n < 6:
        return None
    a, b = math.log(max(sum(o[2] for o in obs) / sum(o[1] for o in obs), 1e-6)), 0.0
    phi = 20.0
    for _ in range(80):
        S11 = S12 = S22 = 0.0
        g1 = g2 = 0.0
        for (t, E, y) in obs:
            mu = E * math.exp(a + b * t)
            w = mu / (1.0 + mu / phi)
            r = (y - mu) / mu
            g1 += w * r
            g2 += w * r * t
            S11 += w
            S12 += w * t
            S22 += w * t * t
        det = S11 * S22 - S12 * S12
        if abs(det) < 1e-12:
            break
        da = (S22 * g1 - S12 * g2) / det
        db = (-S12 * g1 + S11 * g2) / det
        a += da
        b += db
        # moment-matched dispersion
        num = 0.0
        for (t, E, y) in obs:
            mu = E * math.exp(a + b * t)
            num += (y - mu) ** 2 / mu
        chi = num / max(n - 2, 1)
        phi = max(mu_mean_phi(obs, a, b, chi), 2.0)
        if abs(da) < 1e-10 and abs(db) < 1e-10:
            break
    # asymptotic covariance of (a, b)
    S11 = S12 = S22 = 0.0
    for (t, E, y) in obs:
        mu = E * math.exp(a + b * t)
        w = mu / (1.0 + mu / phi)
        S11 += w
        S12 += w * t
        S22 += w * t * t
    det = S11 * S22 - S12 * S12
    cov = [[S22 / det, -S12 / det], [-S12 / det, S11 / det]]
    return {"start": str(start), "n": n, "a": a, "b": b, "phi": phi,
            "level": math.exp(a), "growth_per_week": math.exp(7 * b) - 1.0,
            "cov": cov}


def mu_mean_phi(obs, a, b, chi):
    """phi such that Var = mu + mu^2/phi reproduces the observed Pearson dispersion"""
    mbar = sum(math.exp(a + b * t) * E for (t, E, y) in obs) / len(obs)
    excess = max(chi - 1.0, 1e-6)
    return mbar / excess


# generation interval: WHO Ebola Response Team NEJM 2014 / Nash et al. LID 2024
TG, SD_G = 15.3, 9.3
KAPPA = (TG / SD_G) ** 2


def r_to_R(b):
    return (1.0 + b * TG / KAPPA) ** KAPPA


WINDOW_STARTS = ["2026-07-20", "2026-08-03", "2026-08-10", "2026-08-17",
                 "2026-08-24", "2026-08-31", "2026-09-07", "2026-09-14"]
fitsC, fitsD = [], []
for s in WINDOW_STARTS:
    fc = fit_window(d(s), newC, dowC)
    fd = fit_window(d(s), newD, dowD)
    if fc:
        fc["R"] = r_to_R(fc["b"])
        fitsC.append(fc)
    if fd:
        fd["R"] = r_to_R(fd["b"])
        fitsD.append(fd)

# two short "local" level+trend fits used to triangulate the current level
localC = {str(n): fit_window(anchor_date - dt.timedelta(days=n - 1), newC, dowC) for n in (14, 21)}
localD = {str(n): fit_window(anchor_date - dt.timedelta(days=n - 1), newD, dowD) for n in (14, 21)}
for v in list(localC.values()) + list(localD.values()):
    if v:
        v["R"] = r_to_R(v["b"])

# ----------------------------------------------------------------------------------
# 5. CFR deconvolution: cfr_inc = sum(deaths) / sum(kernel (*) cases) over trailing windows
#    kernel = discretised gamma over lags 0..9 (case-confirmation -> death-confirmation)
# ----------------------------------------------------------------------------------
def gamma_kernel(mean, sd, lmax=9):
    k = (mean / sd) ** 2
    th = sd ** 2 / mean
    w = []
    for l in range(lmax + 1):
        a, b = l, l + 1
        w.append(max(gamma_cdf(b, k, th) - gamma_cdf(a, k, th), 0.0))
    s = sum(w)
    return [x / s for x in w]


def gamma_cdf(x, k, th):
    if x <= 0:
        return 0.0
    return lower_gamma(k, x / th) / math.gamma(k)


def lower_gamma(s, x):
    if x < s + 1:
        term = 1.0 / s
        tot = term
        n = 1
        while n < 500:
            term *= x / (s + n)
            tot += term
            if abs(term) < 1e-14 * abs(tot):
                break
            n += 1
        return tot * math.exp(-x + s * math.log(x))
    # continued fraction for the upper incomplete gamma
    tiny = 1e-300
    b = x + 1 - s
    c = 1 / tiny
    dd = 1 / b
    h = dd
    for i in range(1, 500):
        an = -i * (i - s)
        b += 2
        dd = an * dd + b
        if abs(dd) < tiny:
            dd = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        dd = 1 / dd
        delta = dd * c
        h *= delta
        if abs(delta - 1) < 1e-14:
            break
    return math.gamma(s) - math.exp(-x + s * math.log(x)) * h


KER_MEAN, KER_SD = 3.6, 2.9      # see reasoning section 5 (community-death share driven)
KER = gamma_kernel(KER_MEAN, KER_SD)

# day-of-week-neutral observed daily cases (used both here and as the model's latent history)
neutralC = {day: newC[day] / dowC[day.weekday()] for day in newC}

cfr_windows = {}
for n in (7, 14, 21, 28):
    dsum = window_sum(newD, anchor_date, n)
    csum = 0.0
    for i in range(n):
        day = anchor_date - dt.timedelta(days=i)
        conv = 0.0
        for l, wgt in enumerate(KER):
            src = day - dt.timedelta(days=l)
            conv += wgt * neutralC.get(src, trail[28]["cases"])
        csum += conv * dowD[day.weekday()]
    cfr_windows[str(n)] = dsum / csum

# observed lagged death:case ratio by week (diagnostic)
lagged_ratio = []
for k in range(4, -1, -1):
    end = anchor_date - dt.timedelta(days=7 * k)
    dsum = window_sum(newD, end, 7)
    csum = 0.0
    for i in range(7):
        day = end - dt.timedelta(days=i)
        conv = sum(w * neutralC.get(day - dt.timedelta(days=l), trail[28]["cases"])
                   for l, w in enumerate(KER))
        csum += conv * dowD[day.weekday()]
    lagged_ratio.append({"week_ending": str(end), "ratio": dsum / csum})

# ----------------------------------------------------------------------------------
# 6. residual sd of log weekly new counts about a log-linear trend (the regime band U)
# ----------------------------------------------------------------------------------
def weekly_resid_sd(key, nweeks=8):
    pts = []
    for k in range(nweeks - 1, -1, -1):
        end = anchor_date - dt.timedelta(days=7 * k)
        pts.append((float(nweeks - 1 - k), math.log(max(window_sum(newC if key == "cases" else newD, end, 7), 1.0))))
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
    b = sxy / sxx
    a = my - b * mx
    resid = [p[1] - (a + b * p[0]) for p in pts]
    sd = math.sqrt(sum(r * r for r in resid) / (n - 2))
    return {"slope_per_week": b, "growth_per_week": math.exp(b) - 1.0, "resid_sd": sd}


U_cases = weekly_resid_sd("cases")
U_deaths = weekly_resid_sd("deaths")

# week-on-week log-ratio sd since 2026-08-01 (sanity check on U)
wk = [w for w in weekly]
ratios = [math.log(wk[i]["cases"] / wk[i - 1]["cases"]) for i in range(1, len(wk))]
ratio_sd = math.sqrt(sum((r - sum(ratios) / len(ratios)) ** 2 for r in ratios) / (len(ratios) - 1))

# ----------------------------------------------------------------------------------
# 7. Provincial decomposition and community-death share (in-repo, SitRep-derived)
#    Values transcribed from data/spread-summaries/spread_summary.json province records.
# ----------------------------------------------------------------------------------
PROV_CUM = {   # province -> {date: (cum_cases, cum_deaths)}
    "Ituri":       {"2026-09-08": (5461, None), "2026-10-02": (6370, 2932), "2026-10-10": (6639, 3074)},
    "North Kivu":  {"2026-09-20": (1425, None), "2026-10-02": (1657, 979), "2026-10-10": (1883, 1075)},
    "Haut-Uele":   {"2026-09-20": (311, None), "2026-10-02": (357, 146), "2026-10-10": (379, 159)},
    "Tshopo":      {"2026-10-02": (48, 16), "2026-10-10": (59, 22)},
    "Bas-Uele":    {"2026-10-02": (10, 4), "2026-10-09": (13, 4)},
    "Sud Ubangi":  {"2026-09-22": (2, 1), "2026-10-10": (2, 1)},
    "South Kivu":  {"2026-10-10": (3, 1)},
}
# daily provincial new confirmed cases, SitRep N 143..149 (reporting days 2026-10-04..10-10)
PROV_DAILY = {
    "2026-10-04": {"Ituri": 23, "North Kivu": 33, "Haut-Uele": 2, "Tshopo": 1},
    "2026-10-05": {"Ituri": 30, "North Kivu": 26, "Haut-Uele": 5, "Tshopo": 1},
    "2026-10-06": {"Ituri": 33, "North Kivu": 30},
    "2026-10-07": {"Ituri": 29, "North Kivu": 26, "Haut-Uele": 4},
    "2026-10-08": {"Ituri": 20, "North Kivu": 30, "Tshopo": 4, "Haut-Uele": 3, "Bas-Uele": 1},
    "2026-10-09": {"Ituri": 47, "North Kivu": 17, "Tshopo": 2, "Bas-Uele": 2, "Haut-Uele": 1},
    "2026-10-10": {"Ituri": 30, "North Kivu": 25, "Haut-Uele": 7, "Tshopo": 2},
}
prov_week = {}
for day, m in PROV_DAILY.items():
    for p, v in m.items():
        prov_week[p] = prov_week.get(p, 0) + v

# community deaths / total confirmed deaths of the day, SitRep N 143..149
COMMUNITY_DEATHS = {"2026-10-04": (23, 34), "2026-10-05": (20, 30), "2026-10-06": (17, 27),
                    "2026-10-07": (26, 37), "2026-10-08": (14, 33), "2026-10-09": (30, 40),
                    "2026-10-10": (13, 21)}
cd7 = sum(v[0] for v in COMMUNITY_DEATHS.values())
td7 = sum(v[1] for v in COMMUNITY_DEATHS.values())

# prior fortnight (SitRep N 138..141 + N 143), for the 14-day comparator
COMMUNITY_DEATHS_PREV = {"2026-09-29": (22, 28), "2026-09-30": (28, 36),
                         "2026-10-01": (19, 24), "2026-10-02": (22, 38)}

# laboratory volume / positivity, INSP daily (data/context-summaries/context_summary.json)
LAB = {"2026-09-26": (422, 78), "2026-09-27": (270, 49), "2026-09-28": (380, 55),
       "2026-09-29": (328, 53), "2026-09-30": (474, 76), "2026-10-01": (452, 76),
       "2026-10-02": (323, 66), "2026-10-04": (331, 59), "2026-10-05": (311, 62),
       "2026-10-06": (523, 63), "2026-10-07": (393, 59), "2026-10-08": (390, 58),
       "2026-10-09": (431, 69), "2026-10-10": (445, 64)}
lab_cur = [v for k, v in LAB.items() if k >= "2026-10-04"]
lab_prev = [v for k, v in LAB.items() if k <= "2026-10-02"]

# ----------------------------------------------------------------------------------
# 8. Horizons
# ----------------------------------------------------------------------------------
hz = []
x = FORECAST_DATE + dt.timedelta(days=1)
while len(hz) < 4:
    if x.weekday() == 6:
        hz.append(x)
    x += dt.timedelta(days=1)
cwe = FORECAST_DATE
while cwe.weekday() != 6:
    cwe -= dt.timedelta(days=1)

out = {
    "forecast_date": str(FORECAST_DATE),
    "cutoff": CUTOFF.isoformat() + "Z",
    "anchor_date": str(anchor_date),
    "anchor_cases": anchor_cases,
    "anchor_deaths": anchor_deaths,
    "cumulative_cfr": anchor_deaths / anchor_cases,
    "current_week_ending": str(cwe),
    "horizons": [{"h": "+%d" % (i + 1), "date": str(hd), "days_from_anchor": (hd - anchor_date).days}
                 for i, hd in enumerate(hz)],
    "series": {"first": str(first_day), "last": str(anchor_date), "n_published": len(series),
               "nonmonotone_cases": nonmono_c, "nonmonotone_deaths": nonmono_d,
               "sitrep_fill": {str(k): v for k, v in SITREP_FILL.items()},
               "max_daily_increment_since_0901": max(
                   (newC[day] for day in newC if day >= d("2026-09-01")), default=0),
               "max_daily_death_increment_since_0901": max(
                   (newD[day] for day in newD if day >= d("2026-09-01")), default=0)},
    "weekly": weekly,
    "trailing_per_day": {str(k): v for k, v in trail.items()},
    "dow_cases": dowC,
    "dow_deaths": dowD,
    "fits_cases": fitsC,
    "fits_deaths": fitsD,
    "local_cases": {k: v for k, v in localC.items()},
    "local_deaths": {k: v for k, v in localD.items()},
    "generation_interval": {"mean": TG, "sd": SD_G, "kappa": KAPPA},
    "cfr_kernel": {"mean": KER_MEAN, "sd": KER_SD, "weights": KER},
    "cfr_deconvolved": cfr_windows,
    "lagged_death_case_ratio": lagged_ratio,
    "U_cases": U_cases,
    "U_deaths": U_deaths,
    "weekly_logratio_sd": ratio_sd,
    "province_week_to_anchor": prov_week,
    "province_cumulative": PROV_CUM,
    "community_death_share_7d": {"community": cd7, "total": td7, "share": cd7 / td7},
    "lab": {"current_week": {"samples_per_day": sum(v[0] for v in lab_cur) / len(lab_cur),
                             "positivity": sum(v[1] for v in lab_cur) / sum(v[0] for v in lab_cur)},
            "previous_week": {"samples_per_day": sum(v[0] for v in lab_prev) / len(lab_prev),
                              "positivity": sum(v[1] for v in lab_prev) / sum(v[0] for v in lab_prev)}},
    "neutral_daily_cases": {str(k): v for k, v in sorted(neutralC.items()) if k >= anchor_date - dt.timedelta(days=40)},
    "daily_new_cases_last30": {str(k): newC[k] for k in sorted(newC) if k >= anchor_date - dt.timedelta(days=29)},
    "daily_new_deaths_last30": {str(k): newD[k] for k in sorted(newD) if k >= anchor_date - dt.timedelta(days=29)},
}

with open(OUT, "w") as f:
    json.dump(out, f, indent=1)

# ---- console summary ---------------------------------------------------------------
print("anchor", anchor_date, anchor_cases, anchor_deaths, "CFR %.4f" % (anchor_deaths / anchor_cases))
print("non-monotone steps:", nonmono_c, nonmono_d)
print("horizons:", [(h["h"], h["date"], h["days_from_anchor"]) for h in out["horizons"]])
print("current_week_ending", cwe)
print("\nweekly (7d windows ending anchor weekday):")
for w in weekly:
    print("   ", w["week_ending"], "cases %7.1f  deaths %7.1f  d:c %.3f"
          % (w["cases"], w["deaths"], w["deaths"] / w["cases"]))
print("\ntrailing per-day:", {k: (round(v["cases"], 2), round(v["deaths"], 2)) for k, v in trail.items()})
print("\ndow cases ", [round(x, 3) for x in dowC])
print("dow deaths", [round(x, 3) for x in dowD])
print("\nfits cases:")
for f_ in fitsC:
    print("   %s n=%2d level %6.2f growth/wk %+7.2f%%  R %.3f  phi %5.1f"
          % (f_["start"], f_["n"], f_["level"], 100 * f_["growth_per_week"], f_["R"], f_["phi"]))
print("fits deaths:")
for f_ in fitsD:
    print("   %s n=%2d level %6.2f growth/wk %+7.2f%%  R %.3f  phi %5.1f"
          % (f_["start"], f_["n"], f_["level"], 100 * f_["growth_per_week"], f_["R"], f_["phi"]))
print("\nlocal cases:", {k: (round(v["level"], 2), round(100 * v["growth_per_week"], 2)) for k, v in localC.items() if v})
print("local deaths:", {k: (round(v["level"], 2), round(100 * v["growth_per_week"], 2)) for k, v in localD.items() if v})
print("\ncfr deconvolved:", {k: round(v, 4) for k, v in cfr_windows.items()})
print("lagged d:c by week:", [(x["week_ending"], round(x["ratio"], 3)) for x in lagged_ratio])
print("U cases ", {k: round(v, 4) for k, v in U_cases.items()})
print("U deaths", {k: round(v, 4) for k, v in U_deaths.items()})
print("weekly logratio sd %.4f" % ratio_sd)
print("\nprovince week to anchor:", prov_week, "sum", sum(prov_week.values()))
print("community death share 7d: %d/%d = %.4f" % (cd7, td7, cd7 / td7))
print("lab:", json.dumps(out["lab"], indent=1))
print("\nwrote", OUT)
