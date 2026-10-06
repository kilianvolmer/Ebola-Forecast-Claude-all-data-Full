#!/usr/bin/env python3
"""
2026-10-06 combined five-deliverable forecast -- STEP 1/3: evidence and trend fit.

Reads ONLY in-repo current-outbreak data:
  data/processed/DRC_numerical_data_daily.csv   (INSP SitRep national cumulative
                                                 confirmed cases / deaths)
Writes: reasoning/code/2026-10-06_all-forecast-full_fit.json

Pure standard library (no numpy in this environment).

What it does
------------
1. Series integrity: monotonicity, gaps, batch artefacts.
2. Shared frame: anchor, horizons, current_week_ending.
3. Day-of-week factors (empirical-Bayes shrunk) on single-day intervals since 1 Aug.
4. Negative-binomial log-linear trend fits of the interval increments over eight
   nested trailing windows, with the day-of-week-factor sum as exposure and the
   documented 2026-07-22 reconciliation interval excluded.
5. growth -> R via Wallinga & Lipsitch with a gamma generation interval.
6. Provincial decomposition and community-death / lab indicators are supplied as
   literal in-repo readings (see the reasoning file for their source sentences);
   they are recorded here so the model script can use them without re-parsing the
   large JSON summaries.
"""
import csv, json, math, datetime as dt, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
OUT = os.path.join(ROOT, "reasoning", "code", "2026-10-06_all-forecast-full_fit.json")

FORECAST_DATE = dt.date(2026, 10, 6)
CUTOFF = dt.date(2026, 10, 6)           # information cutoff 2026-10-06T00:00:00Z
BATCH_DAY = dt.date(2026, 7, 22)        # documented reconciliation batch (+369/+236)

# ----------------------------------------------------------------- load series
def load():
    C, D = {}, {}
    with open(SERIES) as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            if d > CUTOFF:
                continue
            if r["national_cumulative_confirmed_cases"]:
                C[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"]:
                D[d] = int(r["national_cumulative_confirmed_deaths"])
    return C, D

C, D = load()
dates_C = sorted(C)
dates_D = sorted(D)
anchor_date = max(dates_C[-1], dates_D[-1])
anchor_cases = C[dates_C[-1]]
anchor_deaths = D[dates_D[-1]]

nonmono_C = [str(a) for a, b in zip(dates_C, dates_C[1:]) if C[b] < C[a]]
nonmono_D = [str(a) for a, b in zip(dates_D, dates_D[1:]) if D[b] < D[a]]
gaps = [(str(a), str(b), (b - a).days) for a, b in zip(dates_C, dates_C[1:]) if (b - a).days > 1]

# ------------------------------------------------------------- shared frame
def next_sundays(d, n):
    out, x = [], d + dt.timedelta(days=1)
    while len(out) < n:
        if x.weekday() == 6:
            out.append(x)
        x += dt.timedelta(days=1)
    return out

horizons = next_sundays(FORECAST_DATE, 4)
days_from_anchor = [(h - anchor_date).days for h in horizons]
cwe = FORECAST_DATE
while cwe.weekday() != 6:
    cwe -= dt.timedelta(days=1)

# ------------------------------------------------- day-of-week factors (EB)
DOW_START = dt.date(2026, 8, 1)
def dow_factors(S, dates):
    num = [0.0] * 7
    den = [0.0] * 7
    tot_n, tot_v = 0.0, 0.0
    for a, b in zip(dates, dates[1:]):
        if (b - a).days != 1 or b <= DOW_START or b == BATCH_DAY:
            continue
        v = S[b] - S[a]
        num[b.weekday()] += v
        den[b.weekday()] += 1
        tot_v += v
        tot_n += 1
    mean = tot_v / tot_n
    raw = [(num[i] / den[i]) / mean if den[i] else 1.0 for i in range(7)]
    SH = 0.5                      # shrinkage toward 1
    f = [1.0 + SH * (x - 1.0) for x in raw]
    s = sum(f) / 7.0
    return [x / s for x in f], int(tot_n)

dowC, nC_dow = dow_factors(C, dates_C)
dowD, nD_dow = dow_factors(D, dates_D)

# --------------------------------------------------- NB log-linear trend fit
def nb_loglik(y, mu, phi):
    ll = 0.0
    for yi, mi in zip(y, mu):
        ll += (math.lgamma(yi + phi) - math.lgamma(phi) - math.lgamma(yi + 1.0)
               + phi * math.log(phi / (phi + mi)) + yi * math.log(mi / (phi + mi)) if mi > 0 else 0.0)
    return ll

def fit_window(S, dates, dow, start, anchor):
    """log mu_i = a + b * t_i + log(E_i); t = interval midpoint relative to anchor
       (days, negative in the past); E_i = sum of dow factors over the interval."""
    obs = []
    for a, b in zip(dates, dates[1:]):
        if b <= start or b > anchor or b == BATCH_DAY:
            continue
        y = S[b] - S[a]
        E = sum(dow[(a + dt.timedelta(days=k + 1)).weekday()] for k in range((b - a).days))
        tmid = ((a - anchor).days + (b - anchor).days) / 2.0
        obs.append((y, E, tmid))
    if len(obs) < 6:
        return None
    y = [o[0] for o in obs]
    E = [o[1] for o in obs]
    t = [o[2] for o in obs]

    # IRLS-ish: Poisson-style Newton on (a, b) then moment-match phi; iterate.
    a, b = math.log(sum(y) / sum(E)), 0.0
    phi = 40.0
    for _ in range(80):
        g = [0.0, 0.0]
        H = [[0.0, 0.0], [0.0, 0.0]]
        for yi, Ei, ti in zip(y, E, t):
            mu = Ei * math.exp(a + b * ti)
            w = mu * phi / (mu + phi)          # NB weight
            r = (yi - mu) * phi / (mu + phi)
            g[0] += r
            g[1] += r * ti
            H[0][0] += w
            H[0][1] += w * ti
            H[1][1] += w * ti * ti
        H[1][0] = H[0][1]
        det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
        if det == 0:
            break
        da = (H[1][1] * g[0] - H[0][1] * g[1]) / det
        db = (-H[1][0] * g[0] + H[0][0] * g[1]) / det
        a += da
        b += db
        # phi by method of moments on Pearson residuals
        num = 0.0
        for yi, Ei, ti in zip(y, E, t):
            mu = Ei * math.exp(a + b * ti)
            num += (yi - mu) ** 2 / mu if mu > 0 else 0.0
        n = len(y)
        chi = num / max(n - 2, 1)
        if chi > 1.0001:
            mubar = sum(Ei * math.exp(a + b * ti) for Ei, ti in zip(E, t)) / n
            phi = max(3.0, mubar / (chi - 1.0))
        else:
            phi = 200.0
        if abs(da) < 1e-10 and abs(db) < 1e-10:
            break
    # asymptotic covariance of (a, b)
    H = [[0.0, 0.0], [0.0, 0.0]]
    for yi, Ei, ti in zip(y, E, t):
        mu = Ei * math.exp(a + b * ti)
        w = mu * phi / (mu + phi)
        H[0][0] += w
        H[0][1] += w * ti
        H[1][1] += w * ti * ti
    H[1][0] = H[0][1]
    det = H[0][0] * H[1][1] - H[0][1] * H[1][0]
    cov = [[H[1][1] / det, -H[0][1] / det], [-H[1][0] / det, H[0][0] / det]]
    ll = 0.0
    for yi, Ei, ti in zip(y, E, t):
        mu = Ei * math.exp(a + b * ti)
        ll += (math.lgamma(yi + phi) - math.lgamma(phi) - math.lgamma(yi + 1.0)
               + phi * math.log(phi / (phi + mu)) + yi * math.log(mu / (phi + mu)))
    return {"n": len(y), "a": a, "b": b, "phi": phi, "cov": cov, "loglik": ll,
            "level_per_day": math.exp(a), "growth_per_week": math.exp(b * 7) - 1.0}

# generation interval (Wallinga & Lipsitch with gamma GI)
TG, SDG = 15.3, 9.3
KAPPA = (TG / SDG) ** 2
def r_to_R(r):
    v = 1.0 + r * TG / KAPPA
    return v ** KAPPA if v > 0 else float("nan")

WINDOW_STARTS = [dt.date(2026, 7, 13), dt.date(2026, 7, 27), dt.date(2026, 8, 3),
                 dt.date(2026, 8, 10), dt.date(2026, 8, 17), dt.date(2026, 8, 24),
                 dt.date(2026, 8, 31), dt.date(2026, 9, 7)]

# Short "local" windows, NOT part of the BMA: used only as a third, trend-aware
# estimator of the LEVEL at the anchor (a 14-day and a 21-day local log-linear fit).
LOCAL_STARTS = [dt.date(2026, 9, 18), dt.date(2026, 9, 11)]
local_fits = {"cases": [], "deaths": []}
for ws in LOCAL_STARTS:
    for key, S, D_, dw in (("cases", C, dates_C, dowC), ("deaths", D, dates_D, dowD)):
        f = fit_window(S, D_, dw, ws, anchor_date)
        if f:
            f["window_start"] = str(ws)
            f["R"] = r_to_R(f["b"])
            local_fits[key].append(f)

fits = {"cases": [], "deaths": []}
for ws in WINDOW_STARTS:
    fc = fit_window(C, dates_C, dowC, ws, anchor_date)
    fd = fit_window(D, dates_D, dowD, ws, anchor_date)
    for key, f in (("cases", fc), ("deaths", fd)):
        if f:
            f["window_start"] = str(ws)
            f["R"] = r_to_R(f["b"])
            fits[key].append(f)

# ------------------------------------------------------- weekly aggregation
def interp(S):
    ks = sorted(S)
    out = {}
    for a, b in zip(ks, ks[1:]):
        n = (b - a).days
        for j in range(n):
            out[a + dt.timedelta(days=j)] = S[a] + (S[b] - S[a]) * j / n
    out[ks[-1]] = S[ks[-1]]
    return out

Ci, Di = interp(C), interp(D)
def win(S, end, k=7):
    s = end - dt.timedelta(days=k)
    return S[end] - S[s] if s in S and end in S else None

weekly = []
for i in range(10):
    e = anchor_date - dt.timedelta(days=7 * i)
    wc, wd = win(Ci, e), win(Di, e)
    if wc is None:
        break
    weekly.append({"end": str(e), "cases": round(wc, 1), "deaths": round(wd, 1)})

trailing = {}
for k in (7, 14, 21, 28):
    trailing[k] = {"cases_per_day": round(win(Ci, anchor_date, k) / k, 3),
                   "deaths_per_day": round(win(Di, anchor_date, k) / k, 3)}

# day-of-week-neutral realised 7-day mean at the anchor (divide each day by its factor)
def dow_neutral_mean(S, dow, end, k=7):
    tot, w = 0.0, 0.0
    for j in range(k):
        d = end - dt.timedelta(days=j)
        p = d - dt.timedelta(days=1)
        if d in S and p in S:
            tot += S[d] - S[p]
            w += dow[d.weekday()]
    return tot / w if w else None

neutralC = dow_neutral_mean(C, dowC, anchor_date)
neutralD = dow_neutral_mean(D, dowD, anchor_date)

# ---------------------------------------------- in-repo qualitative readings
# Daily provincial splits and community/intra-CTE death splits read from
# data/spread-summaries/spread_summary.json (INSP SitRep N deg 129-141) and
# data/context-summaries/context_summary.json.  Recorded literally so the model
# script does not have to re-parse ~2 MB of JSON.
DAILY = [  # date, national new cases, Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele,
           # Sud Ubangi, community deaths, intra-CTE deaths
    ("2026-09-20", 61, 34, 23, 4, 0, 0, 0, 22, 11),
    ("2026-09-21", 40, 19, 13, 5, 3, 0, 0, 14, 13),
    ("2026-09-22", 47, 35, 11, 0, 0, 0, 1, 13, 7),
    ("2026-09-23", 70, 31, 31, 6, 1, 1, 0, 11, 9),
    ("2026-09-24", 56, 35, 17, 3, 0, 1, 0, 23, 11),
    ("2026-09-25", 43, 31, 9, 3, 0, 0, 0, 10, 9),
    ("2026-09-26", 78, 57, 17, 3, 0, 1, 0, 34, 15),
    ("2026-09-27", 49, 27, 18, 4, 0, 0, 0, 18, 5),
    ("2026-09-28", 55, 36, 12, 5, 2, 0, 0, 17, 13),
    ("2026-09-29", 53, 32, 17, 4, 0, 0, 0, 22, 6),
    ("2026-09-30", 76, 43, 31, 2, 0, 0, 0, 28, 8),
    ("2026-10-01", 76, 49, 23, 3, 1, 0, 0, 19, 5),
    ("2026-10-02", 66, 28, 33, 3, 2, 0, 0, 22, 16),
]
LAB = [  # date, national samples analysed, national positives
    ("2026-09-26", 422, 78), ("2026-09-27", 270, 49), ("2026-09-28", 380, 55),
    ("2026-09-29", 328, 53), ("2026-09-30", 474, 76), ("2026-10-01", 452, 76),
    ("2026-10-02", 323, 66),
]
LAB_PREV_WEEK_MEAN_SAMPLES = 429.0   # 2026-09-20..26, from the 2026-09-29 round
LAB_PREV_WEEK_POSITIVITY = 0.135

# Provincial cumulative confirmed cases on INSP reporting days, read from the
# province records of data/spread-summaries/spread_summary.json ("taking the
# province to N cumulative confirmed cases").  Used for an independent,
# sawtooth-robust bottom-up estimate of the current national level.
PROV_CUM = {
    "Ituri":      {"2026-08-13": 4020, "2026-08-31": 5065, "2026-09-08": 5461,
                   "2026-09-28": 6218, "2026-09-29": 6250, "2026-09-30": 6293,
                   "2026-10-01": 6342, "2026-10-02": 6370},
    "NorthKivu":  {"2026-08-14":  588, "2026-08-31":  868, "2026-09-08": 1093,
                   "2026-09-20": 1425, "2026-09-23": 1480, "2026-09-28": 1553,
                   "2026-09-29": 1570, "2026-09-30": 1601, "2026-10-01": 1624,
                   "2026-10-02": 1657},
    "HautUele":   {"2026-08-14":  135, "2026-08-31":  227, "2026-09-08":  258,
                   "2026-09-20":  311, "2026-09-23":  322, "2026-09-30":  346,
                   "2026-10-01":  349, "2026-10-02":  352},
    "Tshopo":     {"2026-09-02":   22, "2026-09-21":   42, "2026-09-23":   43,
                   "2026-09-28":   45, "2026-10-01":   46, "2026-10-02":   48},
}
# Window used for each province's "current level" (start, end); chosen as the
# most recent span of >= 4 days with published end-points on both ends.
PROV_WINDOW = {"Ituri": ("2026-09-28", "2026-10-02"),
               "NorthKivu": ("2026-09-23", "2026-10-02"),
               "HautUele": ("2026-09-23", "2026-10-02"),
               "Tshopo": ("2026-09-21", "2026-10-02")}

prov7 = {}
for col, name in [(2, "Ituri"), (3, "NorthKivu"), (4, "HautUele"), (5, "Tshopo"),
                  (6, "BasUele"), (7, "SudUbangi")]:
    prov7[name] = {
        "last7_2026-09-26_to_10-02": sum(r[col] for r in DAILY if r[0] >= "2026-09-26"),
        "prev7_2026-09-20_to_09-26": sum(r[col] for r in DAILY if "2026-09-20" <= r[0] <= "2026-09-26"),
        "last6_2026-09-27_to_10-02": sum(r[col] for r in DAILY if r[0] >= "2026-09-27"),
    }
comm7 = sum(r[8] for r in DAILY if r[0] >= "2026-09-26")
cte7 = sum(r[9] for r in DAILY if r[0] >= "2026-09-26")
comm14 = sum(r[8] for r in DAILY)
cte14 = sum(r[9] for r in DAILY)

# bottom-up current national level from the provincial cumulative series
bottom_up = {}
for p, (s, e) in PROV_WINDOW.items():
    n = (dt.date.fromisoformat(e) - dt.date.fromisoformat(s)).days
    bottom_up[p] = round((PROV_CUM[p][e] - PROV_CUM[p][s]) / n, 4)
# Bas-Uele + Sud Ubangi: observed 7-day confirmed-case totals from DAILY
bottom_up["BasUele_SudUbangi"] = round(
    (prov7["BasUele"]["last7_2026-09-26_to_10-02"]
     + prov7["SudUbangi"]["last7_2026-09-26_to_10-02"]) / 7.0, 4)
bottom_up_total = round(sum(bottom_up.values()), 4)

# U: residual sd of log weekly new counts about a log-linear trend, last 8 weeks
def resid_sd(vals):
    n = len(vals)
    x = list(range(n))
    y = [math.log(v) for v in vals]
    mx = sum(x) / n
    my = sum(y) / n
    b = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sum((xi - mx) ** 2 for xi in x)
    a = my - b * mx
    ss = sum((yi - (a + b * xi)) ** 2 for xi, yi in zip(x, y))
    return math.sqrt(ss / (n - 2)), b

w8c = [w["cases"] for w in reversed(weekly[:8])]
w8d = [w["deaths"] for w in reversed(weekly[:8])]
sdc, bc = resid_sd(w8c)
sdd, bd = resid_sd(w8d)

out = {
    "bottom_up_level": bottom_up,
    "bottom_up_total_per_day": bottom_up_total,
    "weekly8_cases": w8c, "weekly8_deaths": w8d,
    "weekly_resid_sd": {"cases": round(sdc, 4), "deaths": round(sdd, 4),
                        "slope_per_week_cases": round(bc, 4),
                        "slope_per_week_deaths": round(bd, 4)},
    "prov_cum": PROV_CUM, "prov_window": PROV_WINDOW,
    "frame": {
        "forecast_date": str(FORECAST_DATE),
        "information_cutoff": "2026-10-06T00:00:00Z",
        "anchor_date": str(anchor_date),
        "anchor_cases": anchor_cases,
        "anchor_deaths": anchor_deaths,
        "cumulative_cfr": round(anchor_deaths / anchor_cases, 4),
        "horizons": [str(h) for h in horizons],
        "days_from_anchor": days_from_anchor,
        "current_week_ending": str(cwe),
        "series_first": str(dates_C[0]),
        "series_last": str(dates_C[-1]),
    },
    "integrity": {"nonmonotone_cases": nonmono_C, "nonmonotone_deaths": nonmono_D,
                  "gaps": gaps, "batch_excluded": str(BATCH_DAY),
                  "max_daily_increment_since_sep1_cases":
                      max(C[b] - C[a] for a, b in zip(dates_C, dates_C[1:])
                          if b >= dt.date(2026, 9, 1) and (b - a).days == 1),
                  "max_daily_increment_since_sep1_deaths":
                      max(D[b] - D[a] for a, b in zip(dates_D, dates_D[1:])
                          if b >= dt.date(2026, 9, 1) and (b - a).days == 1)},
    "dow": {"cases": [round(x, 4) for x in dowC], "deaths": [round(x, 4) for x in dowD],
            "n_single_day_intervals": [nC_dow, nD_dow],
            "order": "Mon Tue Wed Thu Fri Sat Sun"},
    "fits": fits,
    "local_fits": local_fits,
    "weekly_7d_windows_ending_anchor_weekday": weekly,
    "trailing_per_day": trailing,
    "dow_neutral_7d_mean": {"cases": round(neutralC, 4), "deaths": round(neutralD, 4)},
    "generation_interval": {"mean": TG, "sd": SDG, "kappa": round(KAPPA, 4)},
    "provincial": prov7,
    "deaths_split": {"community_7d": comm7, "cte_7d": cte7,
                     "community_share_7d": round(comm7 / (comm7 + cte7), 4),
                     "community_14d": comm14, "cte_14d": cte14,
                     "community_share_14d": round(comm14 / (comm14 + cte14), 4)},
    "lab": {"daily": LAB,
            "mean_samples_7d": round(sum(r[1] for r in LAB) / len(LAB), 1),
            "positivity_7d": round(sum(r[2] for r in LAB) / sum(r[1] for r in LAB), 4),
            "prev_week_mean_samples": LAB_PREV_WEEK_MEAN_SAMPLES,
            "prev_week_positivity": LAB_PREV_WEEK_POSITIVITY},
    "daily_table": DAILY,
}

with open(OUT, "w") as fh:
    json.dump(out, fh, indent=1)

# ------------------------------------------------------------------- report
print("anchor", anchor_date, anchor_cases, anchor_deaths, "cumCFR",
      round(anchor_deaths / anchor_cases, 4))
print("horizons", [str(h) for h in horizons], "days", days_from_anchor,
      "current_week_ending", cwe)
print("non-monotone steps:", nonmono_C, nonmono_D)
print("dow cases", [round(x, 3) for x in dowC])
print("dow deaths", [round(x, 3) for x in dowD])
print("\nweekly (7d windows ending", anchor_date, "and back):")
for w in weekly:
    print("  ", w["end"], w["cases"], w["deaths"])
print("\ntrailing per-day:", trailing)
print("dow-neutral 7d mean  cases %.2f  deaths %.2f" % (neutralC, neutralD))
print("\nlocal (level-only) fits:")
for m in ("cases", "deaths"):
    for f in local_fits[m]:
        print("   %-6s %s n=%2d level/day %7.2f growth/wk %+7.2f%%" % (m, f["window_start"], f["n"], f["level_per_day"], 100*f["growth_per_week"]))
print("\nfits:")
for m in ("cases", "deaths"):
    print(" ", m)
    for f in fits[m]:
        print("   %s n=%2d level/day %7.2f growth/wk %+7.2f%%  R %.3f  phi %5.1f  se_b %.5f"
              % (f["window_start"], f["n"], f["level_per_day"],
                 100 * f["growth_per_week"], f["R"], f["phi"], math.sqrt(f["cov"][1][1])))
print("\nbottom-up level per day:", json.dumps(bottom_up), "total", bottom_up_total)
print("weekly8 cases", w8c, "resid sd %.4f slope/wk %+.4f" % (sdc, bc))
print("weekly8 deaths", w8d, "resid sd %.4f slope/wk %+.4f" % (sdd, bd))
print("\nprovincial 7d:", json.dumps(prov7))
print("deaths split:", json.dumps(out["deaths_split"]))
print("lab:", out["lab"]["mean_samples_7d"], out["lab"]["positivity_7d"],
      "prev", LAB_PREV_WEEK_MEAN_SAMPLES, LAB_PREV_WEEK_POSITIVITY)
print("\nwrote", OUT)
