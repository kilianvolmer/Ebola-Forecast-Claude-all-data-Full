#!/usr/bin/env python3
"""
2026-10-06 combined five-deliverable BDBV forecast -- STAGE 1: data fit.

Pure standard library.  Reads the in-repo DRC daily national series, checks its
integrity, builds day-of-week factors, and fits negative-binomial log-linear
trends to interval increments over a family of nested trailing windows.
Writes reasoning/code/2026-10-06_all-forecast-full_fit.json for stage 2.

Every number this script produces comes from
  data/processed/DRC_numerical_data_daily.csv
(plus daily community/intra-CTE death splits and laboratory volumes typed in
from data/spread-summaries/spread_summary.json and
data/context-summaries/context_summary.json, both in-repo, see SPLITS / LAB).
"""
import csv, json, math, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
OUT = os.path.join(ROOT, "reasoning", "code", "2026-10-06_all-forecast-full_fit.json")

# ---------------------------------------------------------------- frame
FORECAST_DATE = dt.date(2026, 10, 6)
CUTOFF = "2026-10-06T01:00Z"

# ---------------------------------------------------------------- load
def load():
    rows = []
    with open(SERIES, newline="") as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            rows.append((d, int(c) if c else None, int(k) if k else None))
    rows.sort(key=lambda x: x[0])
    return rows

rows = load()
# anchor = latest date on/before cutoff with EITHER metric reported
anchor_date = max(d for d, c, k in rows if (c is not None or k is not None)
                  and d <= FORECAST_DATE)
cases = {d: c for d, c, k in rows if c is not None}
deaths = {d: k for d, c, k in rows if k is not None}
anchor_cases = cases[anchor_date]
anchor_deaths = deaths[anchor_date]

# integrity: strict monotonicity
def nonmono(series):
    ds = sorted(series)
    bad = []
    for a, b in zip(ds, ds[1:]):
        if series[b] < series[a]:
            bad.append((str(a), str(b), series[a], series[b]))
    return bad

integrity = {"cases_nonmonotone": nonmono(cases), "deaths_nonmonotone": nonmono(deaths),
             "cases_days": len(cases), "deaths_days": len(deaths),
             "first_date": str(min(cases)), "last_date": str(max(cases))}

# ---------------------------------------------------------------- increments
def increments(series):
    """list of (prev_date, date, gap_days, increment)"""
    ds = sorted(series)
    out = []
    for a, b in zip(ds, ds[1:]):
        out.append((a, b, (b - a).days, series[b] - series[a]))
    return out

inc_c = increments(cases)
inc_d = increments(deaths)

# the single documented reconciliation interval (2026-07-21 -> 2026-07-22,
# +369 cases / +236 deaths in one day) is excluded from every trend window
BATCH = (dt.date(2026, 7, 21), dt.date(2026, 7, 22))

# ---------------------------------------------------------------- day-of-week factors
def dow_factors(inc, start, shrink=0.5):
    """Empirical-Bayes day-of-week factors from SINGLE-day intervals only."""
    tot = {i: 0.0 for i in range(7)}
    n = {i: 0 for i in range(7)}
    for a, b, g, v in inc:
        if g != 1 or b < start or (a, b) == BATCH:
            continue
        tot[b.weekday()] += v
        n[b.weekday()] += 1
    mean = {i: (tot[i] / n[i] if n[i] else None) for i in range(7)}
    present = [i for i in range(7) if mean[i] is not None]
    gm = sum(mean[i] for i in present) / len(present)
    raw = {i: (mean[i] / gm if mean[i] is not None else 1.0) for i in range(7)}
    sh = {i: 1.0 + shrink * (raw[i] - 1.0) for i in range(7)}
    s = sum(sh.values())
    return {i: sh[i] * 7.0 / s for i in range(7)}, {i: n[i] for i in range(7)}

DOW_START = dt.date(2026, 8, 1)
dowC, dowCn = dow_factors(inc_c, DOW_START)
dowD, dowDn = dow_factors(inc_d, DOW_START)

# ---------------------------------------------------------------- NB log-linear fit
def nb_fit(inc, dow, start, anchor, max_iter=400):
    """
    y_i ~ NB(mu_i, phi), log mu_i = a + b*tbar_i + log E_i
    E_i = sum of day-of-week factors over the interval's days (exposure),
    tbar_i = exposure-weighted mean day offset relative to the anchor.
    Newton / IRLS-ish coordinate ascent on (a,b) with phi by moment matching.
    Returns dict with a, b, phi, n, cov(a,b).
    """
    obs = []
    for a_, b_, g, v in inc:
        if b_ < start or b_ > anchor or (a_, b_) == BATCH:
            continue
        days = [a_ + dt.timedelta(days=j) for j in range(1, g + 1)]
        E = sum(dow[d.weekday()] for d in days)
        tb = sum(dow[d.weekday()] * (d - anchor).days for d in days) / E
        obs.append((v, E, tb))
    n = len(obs)
    if n < 4:
        return None
    a, b, phi = math.log(max(1e-6, sum(o[0] for o in obs) / sum(o[1] for o in obs))), 0.0, 20.0
    for _ in range(max_iter):
        # score & hessian for NB2 with known phi
        g0 = g1 = h00 = h01 = h11 = 0.0
        for v, E, tb in obs:
            mu = math.exp(a + b * tb + math.log(E))
            w = mu / (1.0 + mu / phi)            # NB2 IRLS weight
            r = (v - mu) / (1.0 + mu / phi)
            g0 += r; g1 += r * tb
            h00 += w; h01 += w * tb; h11 += w * tb * tb
        det = h00 * h11 - h01 * h01
        if abs(det) < 1e-14:
            break
        da = (h11 * g0 - h01 * g1) / det
        db = (h00 * g1 - h01 * g0) / det
        a += da; b += db
        if abs(da) < 1e-11 and abs(db) < 1e-11:
            break
    # phi by Pearson chi-square moment matching
    for _ in range(80):
        num = 0.0
        for v, E, tb in obs:
            mu = math.exp(a + b * tb + math.log(E))
            num += (v - mu) ** 2 / (mu * (1.0 + mu / phi))
        scale = num / max(1, n - 2)
        if abs(scale - 1.0) < 1e-6:
            break
        phi = max(1.0, min(400.0, phi / scale ** 0.9))
    # asymptotic covariance
    h00 = h01 = h11 = 0.0
    for v, E, tb in obs:
        mu = math.exp(a + b * tb + math.log(E))
        w = mu / (1.0 + mu / phi)
        h00 += w; h01 += w * tb; h11 += w * tb * tb
    det = h00 * h11 - h01 * h01
    cov = [[h11 / det, -h01 / det], [-h01 / det, h00 / det]]
    return {"a": a, "b": b, "phi": phi, "n": n, "cov": cov,
            "level_per_day": math.exp(a), "growth_per_week": math.exp(7 * b) - 1.0}

# generation interval: WHO Ebola Response Team NEJM 2014 serial interval
TG, SD = 15.3, 9.3
KAPPA = (TG / SD) ** 2

def r_to_R(r):
    return (1.0 + r * TG / KAPPA) ** KAPPA

WINDOWS = [dt.date(2026, 7, 13), dt.date(2026, 7, 27), dt.date(2026, 8, 3),
           dt.date(2026, 8, 10), dt.date(2026, 8, 17), dt.date(2026, 8, 24),
           dt.date(2026, 8, 31), dt.date(2026, 9, 7), dt.date(2026, 9, 14)]

fits = {"cases": {}, "deaths": {}}
for w in WINDOWS:
    fc = nb_fit(inc_c, dowC, w, anchor_date)
    fd = nb_fit(inc_d, dowD, w, anchor_date)
    if fc: fc["Rt"] = r_to_R(fc["b"])
    if fd: fd["Rt"] = r_to_R(fd["b"])
    fits["cases"][str(w)] = fc
    fits["deaths"][str(w)] = fd

# ---------------------------------------------------------------- trailing rates / weekly
def cum_at(series, d):
    ds = [x for x in sorted(series) if x <= d]
    return series[ds[-1]] if ds else None

def trailing(series, anchor, days):
    base = anchor - dt.timedelta(days=days)
    if base not in series:
        return None
    return series[anchor] - series[base]

trail = {}
for m, s in (("cases", cases), ("deaths", deaths)):
    trail[m] = {}
    for dd in (7, 14, 21, 28, 35, 42):
        v = trailing(s, anchor_date, dd)
        trail[m][dd] = {"total": v, "per_day": (v / dd if v is not None else None)}

# weekly blocks of 7 days ending at the anchor, going back
weekly = {"cases": [], "deaths": [], "week_end": []}
for k in range(8, -1, -1):
    e = anchor_date - dt.timedelta(days=7 * k)
    b = e - dt.timedelta(days=7)
    if b in cases and e in cases:
        weekly["week_end"].append(str(e))
        weekly["cases"].append(cases[e] - cases[b])
        weekly["deaths"].append(deaths[e] - deaths[b])

# residual sd of log weekly cases about a log-linear trend (turning-point band U)
def resid_sd_log(vals):
    n = len(vals)
    xs = list(range(n))
    ys = [math.log(v) for v in vals]
    mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx; a = my - b * mx
    res = [y - (a + b * x) for x, y in zip(xs, ys)]
    s2 = sum(r * r for r in res) / (n - 2)
    return math.sqrt(s2), b

U_cases, slopeW_cases = resid_sd_log(weekly["cases"][-8:])
U_deaths, slopeW_deaths = resid_sd_log(weekly["deaths"][-8:])

# ---------------------------------------------------------------- in-repo daily splits
# SPLITS: INSP SitRep N deg 136-141 daily community(post-mortem swab) / intra-CTE
# confirmed-death split, taken verbatim from data/spread-summaries/spread_summary.json
# (country record "DRC"); earlier days from the same record.
SPLITS = {          # date : (community deaths, intra-CTE deaths)
    "2026-09-20": (22, 11), "2026-09-21": (14, 13), "2026-09-22": (13, 7),
    "2026-09-23": (11, 9),  "2026-09-24": (23, 11), "2026-09-25": (10, 9),
    "2026-09-26": (34, 15), "2026-09-27": (18, 5),  "2026-09-28": (17, 13),
    "2026-09-29": (22, 6),  "2026-09-30": (28, 8),  "2026-10-01": (19, 5),
    "2026-10-02": (22, 16),
}
# LAB: national samples analysed / positives, same in-repo sources
LAB = {             # date : (samples, positives)
    "2026-09-19": (292, 58), "2026-09-20": (395, 61), "2026-09-21": (384, 40),
    "2026-09-23": (453, 70), "2026-09-24": (446, 56), "2026-09-25": (474, 43),
    "2026-09-26": (422, 78), "2026-09-27": (270, 49), "2026-09-28": (380, 55),
    "2026-09-29": (328, 53), "2026-09-30": (474, 76), "2026-10-01": (452, 76),
    "2026-10-02": (323, 66),
}
# PROV: new confirmed cases by province, INSP daily, reporting days 09-26..10-02
PROV = {
    "2026-09-26": {"Ituri": 57, "North Kivu": 17, "Haut-Uele": 3, "Bas-Uele": 1},
    "2026-09-27": {"Ituri": 27, "North Kivu": 18, "Haut-Uele": 4},
    "2026-09-28": {"Ituri": 36, "North Kivu": 12, "Haut-Uele": 5, "Tshopo": 2},
    "2026-09-29": {"Ituri": 32, "North Kivu": 17, "Haut-Uele": 4},
    "2026-09-30": {"Ituri": 43, "North Kivu": 31, "Haut-Uele": 2},
    "2026-10-01": {"Ituri": 49, "North Kivu": 23, "Haut-Uele": 3, "Tshopo": 1},
    "2026-10-02": {"North Kivu": 33, "Ituri": 28, "Haut-Uele": 3, "Tshopo": 2},
}
PROV_PREV = {   # the preceding 7 reporting days 09-19..09-25
    "2026-09-19": {"Ituri": 40, "North Kivu": 15, "Haut-Uele": 3},
    "2026-09-20": {"Ituri": 41, "North Kivu": 16, "Haut-Uele": 4},
    "2026-09-21": {"Ituri": 25, "North Kivu": 12, "Haut-Uele": 3},
    "2026-09-22": {"Ituri": 35, "North Kivu": 11, "Sud Ubangi": 1},
    "2026-09-23": {"Ituri": 31, "North Kivu": 31, "Haut-Uele": 6, "Bas-Uele": 1, "Tshopo": 1},
    "2026-09-24": {"Ituri": 35, "North Kivu": 17, "Haut-Uele": 3, "Bas-Uele": 1},
    "2026-09-25": {"Ituri": 31, "North Kivu": 9, "Haut-Uele": 3},
}
def prov_tot(d):
    out = {}
    for day, m in d.items():
        for p, v in m.items():
            out[p] = out.get(p, 0) + v
    return out
prov_now, prov_prev = prov_tot(PROV), prov_tot(PROV_PREV)

sp_c = sum(v[0] for v in SPLITS.values() if v)
# community-death share over the 7 days ending at the anchor
days7 = [(anchor_date - dt.timedelta(days=i)).isoformat() for i in range(7)]
com7 = sum(SPLITS[d][0] for d in days7 if d in SPLITS)
tot7 = sum(sum(SPLITS[d]) for d in days7 if d in SPLITS)
days13 = [(anchor_date - dt.timedelta(days=i)).isoformat() for i in range(13)]
com13 = sum(SPLITS[d][0] for d in days13 if d in SPLITS)
tot13 = sum(sum(SPLITS[d]) for d in days13 if d in SPLITS)

lab7 = [LAB[d] for d in days7 if d in LAB]
labprev = [LAB[d] for d in
           [(anchor_date - dt.timedelta(days=i)).isoformat() for i in range(7, 14)] if d in LAB]

# ---------------------------------------------------------------- CFR deconvolution
# incident reported death : case ratio, deconvolved with a short detection kernel.
# gamma(mean 3.8 d, sd 3.0 d) discretised over lags 0..9 -- short because most
# confirmed deaths are community deaths confirmed by post-mortem swab, for which
# the death IS the detection event.
def gamma_kernel(mean, sd, lmax):
    k = (mean / sd) ** 2
    th = mean / k
    def cdf(x):
        if x <= 0: return 0.0
        # regularised lower incomplete gamma by series/continued fraction
        a, xx = k, x / th
        if xx < a + 1:
            s, term, n = 1.0 / a, 1.0 / a, 0
            while n < 500:
                n += 1
                term *= xx / (a + n)
                s += term
                if abs(term) < abs(s) * 1e-14: break
            return s * math.exp(-xx + a * math.log(xx) - math.lgamma(a))
        else:
            tiny = 1e-300
            b, c, d0, h = xx + 1 - a, 1 / tiny, 1 / (xx + 1 - a), 1 / (xx + 1 - a)
            for i in range(1, 500):
                an = -i * (i - a)
                b += 2
                d0 = an * d0 + b
                if abs(d0) < tiny: d0 = tiny
                c = b + an / c
                if abs(c) < tiny: c = tiny
                d0 = 1 / d0
                de = d0 * c
                h *= de
                if abs(de - 1) < 1e-14: break
            return 1.0 - math.exp(-xx + a * math.log(xx) - math.lgamma(a)) * h
    w = [cdf(i + 1) - cdf(i) for i in range(lmax + 1)]
    s = sum(w)
    return [x / s for x in w]

# Detection kernel: lag from a case's CONFIRMATION day to the day its death is
# reported as a confirmed death.  It is NOT a free parameter -- it is a mixture
# fixed by the in-repo community-death share s (post-mortem-swab confirmations,
# for which the case and the death are confirmed on the SAME published day, lag 0)
# and the intra-CTE deaths, which follow an earlier case confirmation.
def death_kernel(s, mean_cte=7.5, sd_cte=4.5, lmax=14):
    g = gamma_kernel(mean_cte, sd_cte, lmax)
    w = [s * (1.0 if i == 0 else 0.0) + (1.0 - s) * g[i] for i in range(lmax + 1)]
    t = sum(w)
    return [x / t for x in w]

def daily_series(series):
    ds = sorted(series)
    out = {}
    for a_, b_ in zip(ds, ds[1:]):
        g = (b_ - a_).days
        v = series[b_] - series[a_]
        for j in range(1, g + 1):
            out[a_ + dt.timedelta(days=j)] = v / g     # spread gaps evenly
    return out

dc = daily_series(cases)
dd = daily_series(deaths)

COM_SHARE_13D = com13 / tot13
KER = death_kernel(COM_SHARE_13D)

def cfr_window(days):
    num = den = 0.0
    for i in range(days):
        day = anchor_date - dt.timedelta(days=i)
        if day not in dd: continue
        exp = 0.0
        for l, w in enumerate(KER):
            s = day - dt.timedelta(days=l)
            if s in dc: exp += w * dc[s]
        num += dd[day]; den += exp
    return num / den if den else None

cfr = {w: cfr_window(w) for w in (7, 14, 21, 28)}
# CFR_BLEND_W: recency weights on the four trailing deconvolution windows.
# Leaning less on the 7-day window than the 2026-09-29 round (0.40 -> 0.30),
# because with only ~228 deaths in it the 7-day value is the noisiest and the
# week straddles a sharp turn in the case curve.
CFR_BLEND_W = (0.30, 0.30, 0.25, 0.15)
CFR0 = (CFR_BLEND_W[0] * cfr[7] + CFR_BLEND_W[1] * cfr[14]
        + CFR_BLEND_W[2] * cfr[21] + CFR_BLEND_W[3] * cfr[28])

out = {
    "forecast_date": str(FORECAST_DATE), "cutoff": CUTOFF,
    "anchor_date": str(anchor_date),
    "anchor_cases": anchor_cases, "anchor_deaths": anchor_deaths,
    "cumulative_cfr": anchor_deaths / anchor_cases,
    "integrity": integrity,
    "dow_cases": {str(k): v for k, v in dowC.items()},
    "dow_deaths": {str(k): v for k, v in dowD.items()},
    "dow_n_cases": {str(k): v for k, v in dowCn.items()},
    "fits": fits, "trailing": trail, "weekly": weekly,
    "U_cases": U_cases, "U_deaths": U_deaths,
    "weekly_log_slope_cases": slopeW_cases, "weekly_log_slope_deaths": slopeW_deaths,
    "community_share_7d": com7 / tot7, "community_n_7d": [com7, tot7],
    "community_share_13d": com13 / tot13, "community_n_13d": [com13, tot13],
    "lab_7d_samples_per_day": sum(x[0] for x in lab7) / len(lab7),
    "lab_7d_positivity": sum(x[1] for x in lab7) / sum(x[0] for x in lab7),
    "lab_prev_samples_per_day": sum(x[0] for x in labprev) / len(labprev),
    "lab_prev_positivity": sum(x[1] for x in labprev) / sum(x[0] for x in labprev),
    "prov_now": prov_now, "prov_prev": prov_prev,
    "cfr_windows": cfr, "CFR0": CFR0,
    "kernel": KER, "cfr_blend_w": list(CFR_BLEND_W),
    "kernel_mean_lag": sum(i * w for i, w in enumerate(KER)),
    "daily_last21": {str(anchor_date - dt.timedelta(days=i)):
                     [dc.get(anchor_date - dt.timedelta(days=i)),
                      dd.get(anchor_date - dt.timedelta(days=i))] for i in range(21)},
}
with open(OUT, "w") as fh:
    json.dump(out, fh, indent=1, default=str)

# -------------------------------------------------------------- stdout report
print("anchor", anchor_date, anchor_cases, anchor_deaths, "cumCFR %.4f" % out["cumulative_cfr"])
print("non-monotone steps:", integrity["cases_nonmonotone"], integrity["deaths_nonmonotone"])
print("weekly (7-day blocks back from anchor):")
for e, c, k in zip(weekly["week_end"], weekly["cases"], weekly["deaths"]):
    print("   %s  cases %4d  deaths %4d  d/c %.3f" % (e, c, k, k / c))
print("trailing per-day cases/deaths:", {d: (round(trail['cases'][d]['per_day'] or 0, 2),
      round(trail['deaths'][d]['per_day'] or 0, 2)) for d in (7, 14, 21, 28, 35, 42)})
print("dow cases", {k: round(v, 3) for k, v in dowC.items()})
print("dow deaths", {k: round(v, 3) for k, v in dowD.items()})
print("U_cases %.4f (ln %.3f)  U_deaths %.4f  weekly log slope c %.4f d %.4f"
      % (U_cases, math.exp(U_cases), U_deaths, slopeW_cases, slopeW_deaths))
print("\nwindow      n   cases lvl/d  gr/wk     Rt   | deaths lvl/d  gr/wk     Rt")
for w in WINDOWS:
    fc = fits["cases"][str(w)]; fd = fits["deaths"][str(w)]
    if not fc or not fd: continue
    print("%s %3d  %10.2f %+7.2f%% %6.3f | %10.2f %+7.2f%% %6.3f" % (
        w, fc["n"], fc["level_per_day"], 100 * fc["growth_per_week"], fc["Rt"],
        fd["level_per_day"], 100 * fd["growth_per_week"], fd["Rt"]))
print("\ncommunity death share 7d %.4f (%d/%d), 13d %.4f (%d/%d)"
      % (out["community_share_7d"], com7, tot7, out["community_share_13d"], com13, tot13))
print("lab 7d  %.1f samples/day, positivity %.3f | prev 7d %.1f, %.3f"
      % (out["lab_7d_samples_per_day"], out["lab_7d_positivity"],
         out["lab_prev_samples_per_day"], out["lab_prev_positivity"]))
print("provincial now", prov_now, "\nprovincial prev", prov_prev)
print("cfr windows", {k: round(v, 4) for k, v in cfr.items()}, "CFR0 %.4f" % CFR0)
