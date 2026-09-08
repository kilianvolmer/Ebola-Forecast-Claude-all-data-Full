#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease (BDBV) outbreak - combined five-deliverable forecast.
STAGE 1: series preparation, weekly aggregation, day-of-week factors, negative-binomial
log-linear trend fits, growth -> Rt conversion.

Forecast date 2026-09-08.  Writes reasoning/2026-09-08_all-forecast-full_fit.json.

Data source (in-repo, authoritative):
  data/processed/DRC_numerical_data_daily.csv          (INSP SitRep daily national cumulatives,
                                                        provenance: INRB-UMIE/BDBV2026-Data
                                                        per-indicator GitHub CSVs to 2026-09-05)
  data/processed/uganda/numerical_data_uganda_cases.csv (Uganda MoH dashboard, to 2026-07-28)

Method sources (web; method/parameter only):
  Wallinga & Lipsitch, Proc R Soc B 274:599 (2007)  r -> R with gamma generation interval
  Nash et al., Lancet Infect Dis (7 Aug 2024)       pooled EVD serial interval 15.4 d (13.2-17.5),
                                                    onset-to-death 9.3 d
  WHO Ebola Response Team, NEJM 371:1481 (2014)     serial interval mean 15.3 d, sd 9.3 d
"""
import json, math, os, sys
from datetime import date, timedelta

import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(ROOT, "reasoning", "2026-09-08_all-forecast-full_fit.json")

FORECAST_DATE = date(2026, 9, 8)
ANCHOR_DATE = date(2026, 9, 5)     # latest reliable DRC reporting day (SitRep n.114)

# ----------------------------------------------------------------------------- load
def load_drc():
    path = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
    rows = []
    with open(path) as fh:
        hdr = fh.readline().rstrip("\n").split(",")
        ic, idt = hdr.index("national_cumulative_confirmed_cases"), hdr.index("date")
        idd = hdr.index("national_cumulative_confirmed_deaths")
        for line in fh:
            line = line.rstrip("\n")
            if not line:
                continue
            f = line.split(",")
            d = date.fromisoformat(f[idt])
            c = f[ic].strip()
            k = f[idd].strip()
            if c == "" or k == "":
                continue
            rows.append((d, int(c), int(k)))
    rows.sort()
    return rows


DRC = load_drc()
assert DRC[-1][0] == ANCHOR_DATE, DRC[-1]
ANCHOR_CASES, ANCHOR_DEATHS = DRC[-1][1], DRC[-1][2]

# monotonicity check
bad = [(a, b) for a, b in zip(DRC, DRC[1:]) if b[1] < a[1] or b[2] < a[2]]
print("non-monotone steps:", bad)

# ------------------------------------------------------------------- weekly (Sunday)
def week_end(d):
    """Sunday-ending epi week containing d."""
    return d + timedelta(days=(6 - d.weekday()) % 7)


cum = {d: (c, k) for d, c, k in DRC}


def cum_at(d):
    """cumulative on/at d, using the last observation on or before d."""
    best = None
    for dd, c, k in DRC:
        if dd <= d:
            best = (dd, c, k)
    return best


weeks = []
w = date(2026, 6, 7)
while w <= date(2026, 9, 6):
    a = cum_at(w - timedelta(days=7))
    b = cum_at(w)
    if a and b:
        weeks.append(
            dict(week_ending=w.isoformat(), obs_to=b[0].isoformat(),
                 cases=b[1] - a[1], deaths=b[2] - a[2],
                 days=(b[0] - a[0]).days)
        )
    w += timedelta(days=7)
print("\nweekly (Sunday-ending) reported new confirmed:")
for r in weeks:
    print("  %s  obs_to %s  cases %4d  deaths %4d  (%d d)  d/c %.3f"
          % (r["week_ending"], r["obs_to"], r["cases"], r["deaths"], r["days"],
             r["deaths"] / max(r["cases"], 1)))

# partial current week (2026-08-31 .. 2026-09-05, 6 days of the week ending 2026-09-06)
part_cases = ANCHOR_CASES - cum_at(date(2026, 8, 30))[1]
part_deaths = ANCHOR_DEATHS - cum_at(date(2026, 8, 30))[2]
print("\npartial week 08-31..09-05 (6 d): cases %d (%.2f/d)  deaths %d (%.2f/d)"
      % (part_cases, part_cases / 6, part_deaths, part_deaths / 6))

# ------------------------------------------------------------------ interval records
# increments between consecutive observed reporting days, with exposure = interval length
recs = []
for (d0, c0, k0), (d1, c1, k1) in zip(DRC, DRC[1:]):
    n = (d1 - d0).days
    recs.append(dict(date=d1, prev=d0, days=n, cases=c1 - c0, deaths=k1 - k0))

# documented retrospective batch: 2026-07-22 (+369 cases, +236 deaths in one day).
# WHO quantified 272/839 cases (32.4%) and 174/470 deaths (37.0%) of the week ending
# 2026-07-26 as data reconciliation, not new infections.  Excluded from every trend fit.
BATCH = {date(2026, 7, 22)}


def fit_nb(records, t0, metric, tmin):
    """Negative-binomial log-linear fit  log E[y] = log(exposure) + a + b*t ,
    t = days relative to t0 (anchor).  IRLS for the mean, method-of-moments for phi.
    Returns (a, b, phi, n, se_a, se_b)."""
    X, Y, E = [], [], []
    for r in records:
        if r["date"] in BATCH or r["prev"] in BATCH:
            continue
        if r["date"] < tmin:
            continue
        y = r[metric]
        if y < 0:
            continue
        X.append((r["date"] - t0).days)
        Y.append(y)
        E.append(r["days"])
    X = np.asarray(X, float)
    Y = np.asarray(Y, float)
    E = np.asarray(E, float)
    n = len(Y)
    if n < 6:
        return None
    a, b = math.log(max(Y.sum() / E.sum(), 1e-6)), 0.0
    phi = 10.0
    for _ in range(200):
        eta = np.log(E) + a + b * X
        mu = np.exp(eta)
        wv = mu / (1.0 + mu / phi)                       # NB2 IRLS weight
        z = eta - np.log(E) + (Y - mu) / np.maximum(mu, 1e-9)
        S = np.array([[wv.sum(), (wv * X).sum()],
                      [(wv * X).sum(), (wv * X * X).sum()]])
        rhs = np.array([(wv * z).sum(), (wv * X * z).sum()])
        try:
            a_new, b_new = np.linalg.solve(S, rhs)
        except np.linalg.LinAlgError:
            break
        if abs(a_new - a) < 1e-10 and abs(b_new - b) < 1e-12:
            a, b = a_new, b_new
            break
        a, b = a_new, b_new
        mu = np.exp(np.log(E) + a + b * X)
        # method-of-moments phi from Pearson chi2
        lo, hi = 0.2, 500.0
        for _ in range(80):
            mid = math.sqrt(lo * hi)
            chi2 = (((Y - mu) ** 2) / (mu + mu * mu / mid)).sum()
            # chi2 is increasing in phi (phi -> inf is Poisson).  Solve chi2 = n-2.
            if chi2 > max(n - 2, 1):
                hi = mid
            else:
                lo = mid
        phi = math.sqrt(lo * hi)
    mu = np.exp(np.log(E) + a + b * X)
    wv = mu / (1.0 + mu / phi)
    S = np.array([[wv.sum(), (wv * X).sum()],
                  [(wv * X).sum(), (wv * X * X).sum()]])
    C = np.linalg.inv(S)
    return dict(a=a, b=b, phi=phi, n=n, se_a=math.sqrt(C[0, 0]), se_b=math.sqrt(C[1, 1]),
                cov_ab=C[0, 1])


# -------------------------------------------------------------- r -> R (Wallinga 2007)
TG_MEAN, TG_SD = 15.3, 9.3          # WHO Ebola Response Team NEJM 2014 / Nash 2024 (15.4)
KAPPA = (TG_MEAN / TG_SD) ** 2      # gamma shape


def r_to_R(r):
    x = 1.0 + r * TG_MEAN / KAPPA
    return x ** KAPPA if x > 0 else float("nan")


WINDOWS = [date(2026, 7, 13), date(2026, 7, 27), date(2026, 8, 3),
           date(2026, 8, 10), date(2026, 8, 17), date(2026, 8, 24)]

fits = {}
print("\nNB log-linear fits (t=0 at anchor %s), exposure-weighted interval increments"
      % ANCHOR_DATE)
print("%-12s %-7s %4s %10s %10s %8s %8s" %
      ("window", "metric", "n", "level/day", "growth/wk", "Rt", "phi"))
for wstart in WINDOWS:
    for metric in ("cases", "deaths"):
        f = fit_nb(recs, ANCHOR_DATE, metric, wstart)
        if f is None:
            continue
        lvl = math.exp(f["a"])
        gwk = math.exp(f["b"] * 7) - 1.0
        fits["%s|%s" % (wstart.isoformat(), metric)] = dict(
            start=wstart.isoformat(), metric=metric, **f,
            level_per_day=lvl, growth_per_week=gwk, Rt=r_to_R(f["b"]))
        print("%-12s %-7s %4d %10.2f %9.2f%% %8.3f %8.1f" %
              (wstart.isoformat(), metric, f["n"], lvl, 100 * gwk, r_to_R(f["b"]), f["phi"]))

# ------------------------------------------------------------------ day-of-week factor
# empirical-Bayes shrunk multiplicative day-of-week factors on daily new cases,
# estimated on single-day intervals since 2026-07-13.
dow_num = np.zeros(7)
dow_den = np.zeros(7)
for r in recs:
    if r["days"] != 1 or r["date"] in BATCH or r["date"] < date(2026, 7, 13):
        continue
    dow_num[r["date"].weekday()] += r["cases"]
    dow_den[r["date"].weekday()] += 1
raw = dow_num / np.maximum(dow_den, 1)
fac = raw / raw.mean()
fac_shrunk = 1.0 + 0.5 * (fac - 1.0)          # shrink halfway to 1
print("\nday-of-week factors (Mon..Sun), raw / shrunk:")
print("  raw   ", np.round(fac, 3).tolist())
print("  shrunk", np.round(fac_shrunk, 3).tolist())

# ------------------------------------------------------ provincial split (from SitReps)
# INSP SitRep daily provincial new-confirmed counts (spread_summary.json, DRC entry),
# transcribed for the two most recent weeks.
PROV = {
    # date: (Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele)
    "2026-08-24": (61, 7, 3, 0, 1), "2026-08-25": (34, 18, 5, 0, 0),
    "2026-08-26": (52, 22, 5, 2, 0), "2026-08-27": (43, 13, 11, 2, 0),
    "2026-08-28": (66, 12, 4, 0, 0), "2026-08-29": (61, 28, 7, 0, 0),
    "2026-08-30": (44, 8, 6, 0, 1),
    "2026-08-31": (49, 32, 5, 0, 0), "2026-09-01": (39, 20, 4, 1, 0),
    "2026-09-02": (60, 25, 5, 2, 0), "2026-09-03": (60, 25, 9, 0, 0),
    "2026-09-04": (53, 31, 2, 0, 0), "2026-09-05": (49, 31, 2, 0, 0),
}
wk1 = [v for k, v in PROV.items() if k <= "2026-08-30"]
wk2 = [v for k, v in PROV.items() if k > "2026-08-30"]
s1 = np.sum(wk1, axis=0)
s2 = np.sum(wk2, axis=0)
print("\nprovincial new confirmed, week to 08-30 (7 d) vs 08-31..09-05 (6 d):")
for i, name in enumerate(["Ituri", "NorthKivu", "Haut-Uele", "Tshopo", "Bas-Uele"]):
    print("  %-10s %4d (%.2f/d) -> %4d (%.2f/d)  %+.1f%%"
          % (name, s1[i], s1[i] / 7, s2[i], s2[i] / 6,
             100 * ((s2[i] / 6) / max(s1[i] / 7, 1e-9) - 1)))
print("  total      %4d (%.2f/d) -> %4d (%.2f/d)  %+.1f%%"
      % (s1.sum(), s1.sum() / 7, s2.sum(), s2.sum() / 6,
         100 * ((s2.sum() / 6) / (s1.sum() / 7) - 1)))

# --------------------------------------------------- community-death share (deaths CFR)
# community (post-mortem swab) vs intra-CTE confirmed deaths, from the SitRep narrative.
COMM = {  # date: (community, CTE)
    "2026-08-24": (18, 17), "2026-08-25": (11, 18), "2026-08-26": (35, 7),
    "2026-08-27": (23, 15), "2026-08-28": (24, 14), "2026-08-29": (41, 8),
    "2026-08-30": (19, 20),
    "2026-08-31": (43, 14), "2026-09-01": (25, 7), "2026-09-02": (24, 9),
    "2026-09-03": (17, 6), "2026-09-04": (30, 9), "2026-09-05": (32, 9),
}
c1 = np.sum([v for k, v in COMM.items() if k <= "2026-08-30"], axis=0)
c2 = np.sum([v for k, v in COMM.items() if k > "2026-08-30"], axis=0)
print("\ncommunity-death share: week to 08-30 %d/%d = %.3f ; 08-31..09-05 %d/%d = %.3f"
      % (c1[0], c1.sum(), c1[0] / c1.sum(), c2[0], c2.sum(), c2[0] / c2.sum()))

# ------------------------------------------------------------------ trailing case level
for nd in (7, 10, 14, 21, 28):
    a = cum_at(ANCHOR_DATE - timedelta(days=nd))
    print("trailing %2d d: cases %5.2f/day  deaths %5.2f/day"
          % (nd, (ANCHOR_CASES - a[1]) / nd, (ANCHOR_DEATHS - a[2]) / nd))

# incident death:case ratio over recent windows
for nd in (7, 14, 21, 28):
    a = cum_at(ANCHOR_DATE - timedelta(days=nd))
    dc = (ANCHOR_DEATHS - a[2]) / max(ANCHOR_CASES - a[1], 1)
    print("trailing %2d d death:case %.3f" % (nd, dc))

# ------------------------------------------------------------------------------ output
out = dict(
    forecast_date=FORECAST_DATE.isoformat(),
    anchor_date=ANCHOR_DATE.isoformat(),
    anchor=dict(DRC=dict(cases=ANCHOR_CASES, deaths=ANCHOR_DEATHS),
                Uganda=dict(cases=20, deaths=2)),
    weeks=weeks,
    partial_week=dict(days=6, cases=part_cases, deaths=part_deaths),
    fits=fits,
    dow_shrunk=fac_shrunk.tolist(),
    tg=dict(mean=TG_MEAN, sd=TG_SD, kappa=KAPPA),
    provincial=dict(week_to_0830=[int(x) for x in s1], part_0831_0905=[int(x) for x in s2]),
    community_death_share=dict(week_to_0830=float(c1[0] / c1.sum()),
                               part_0831_0905=float(c2[0] / c2.sum())),
)
with open(OUT, "w") as fh:
    json.dump(out, fh, indent=1)
print("\nwrote", OUT)
