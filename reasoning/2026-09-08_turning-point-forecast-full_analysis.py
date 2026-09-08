#!/usr/bin/env python3
"""
Turning-point / regime-change forecast, 2026 Bundibugyo virus disease outbreak.
Round: forecast_date 2026-09-08.

Dynamics analysis for DR Congo (and the Uganda quiescent-chain read).

Every outbreak figure used here traces to an in-repo file:
  data/processed/DRC_numerical_data_daily.csv         (INSP daily cumulative, mirror of
                                                       github.com/INRB-UMIE/BDBV2026-Data)
  data/processed/uganda/numerical_data_uganda_*.csv   (Uganda MoH dashboard scrape)
  data/spread-summaries/spread_summary.json           (provincial daily confirmations, INSP N°095-N°114)
  data/npi-summaries/npi_summary.json                 (daily laboratory throughput / positivity)
  data/context-summaries/context_summary.json         (surveillance-effort indicators)

Methods taken from the literature (no current-outbreak numbers from the web):
  * Generation/serial interval for EVD, gamma mean 15.3 d, sd 9.3 d
    - WHO Ebola Response Team, NEJM 2014;371:1481-95
      https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
  * r -> R conversion, Wallinga & Lipsitch 2007 Proc R Soc B 274:599-604
    (for a gamma GI with shape a, rate b: R = (1 + r/b)^a)
  * Renewal-equation (instantaneous) Rt, Cori et al. 2013 Am J Epidemiol 178:1505-12
    https://academic.oup.com/aje/article/178/9/1505/89262
  * Single-break piecewise log-linear change-point scan with an F test,
    in the spirit of Texier et al. 2016 BMC Med Inform Decis Mak 16:38
    https://bmcmedinformdecismak.biomedcentral.com/articles/10.1186/s12911-016-0271-x
"""

import csv
import json
import math
import datetime as dt
from pathlib import Path

REPO = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
OUT = REPO / "reasoning" / "2026-09-08_turning-point-forecast-full_frame.json"

FORECAST_DATE = dt.date(2026, 9, 8)

# ----------------------------------------------------------------------------
# 1. Load the DRC daily cumulative series
# ----------------------------------------------------------------------------
cases, deaths, recov, iso = {}, {}, {}, {}
with open(REPO / "data/processed/DRC_numerical_data_daily.csv") as fh:
    for r in csv.DictReader(fh):
        d = dt.date.fromisoformat(r["date"])
        if r["national_cumulative_confirmed_cases"]:
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"]:
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
        if r["national_cumulative_recovered_cases"]:
            recov[d] = int(r["national_cumulative_recovered_cases"])
        if r["national_suspected_cases_in_isolation"]:
            iso[d] = int(r["national_suspected_cases_in_isolation"])

anchor = max(cases)
assert anchor == max(deaths)


def linfill(series):
    """Linear interpolation of the cumulative series across the few missing days."""
    ds = sorted(series)
    out = {}
    for i in range(len(ds) - 1):
        a, b = ds[i], ds[i + 1]
        n = (b - a).days
        for k in range(n):
            out[a + dt.timedelta(days=k)] = series[a] + (series[b] - series[a]) * k / n
    out[ds[-1]] = float(series[ds[-1]])
    return out


CF, DF = linfill(cases), linfill(deaths)


def daily(cum):
    ds = sorted(cum)
    return {ds[i]: cum[ds[i]] - cum[ds[i - 1]] for i in range(1, len(ds))}


dc, dd = daily(CF), daily(DF)

# ----------------------------------------------------------------------------
# 2. Weekly incidence, week ending Sunday (the outbreak's reporting week)
# ----------------------------------------------------------------------------
def week_total(cum, end):
    s = end - dt.timedelta(days=7)
    if s not in cum or end not in cum:
        return None
    return cum[end] - cum[s]


sundays = []
d = dt.date(2026, 7, 5)
while d <= anchor:
    if d.weekday() == 6:
        sundays.append(d)
    d += dt.timedelta(days=1)

weekly = []
for s in sundays:
    wc, wd = week_total(CF, s), week_total(DF, s)
    if wc is not None:
        weekly.append((s, wc, wd))

# matched partial week (Mon..anchor) versus the same weekdays a week earlier
last_sun = max(s for s in sundays)
n_part = (anchor - last_sun).days                      # days of the running week observed
part_now = CF[anchor] - CF[last_sun]
part_prev = CF[last_sun] - CF[last_sun - dt.timedelta(days=n_part)]
partd_now = DF[anchor] - DF[last_sun]
partd_prev = DF[last_sun] - DF[last_sun - dt.timedelta(days=n_part)]

# ----------------------------------------------------------------------------
# 3. Matched n-day blocks ending at the anchor (immune to week-boundary effects)
# ----------------------------------------------------------------------------
def block(cum, end, n):
    a = end - dt.timedelta(days=n)
    b = end - dt.timedelta(days=2 * n)
    return cum[end] - cum[a], cum[a] - cum[b]


blocks = {}
for n in (6, 7, 14, 21):
    c1, c0 = block(CF, anchor, n)
    d1, d0 = block(DF, anchor, n)
    blocks[n] = dict(cases_now=c1, cases_prev=c0, cases_ratio=c1 / c0,
                     deaths_now=d1, deaths_prev=d0, deaths_ratio=d1 / d0)

# ----------------------------------------------------------------------------
# 4. Day-of-week adjustment, then log-linear r, Wallinga-Lipsitch Rt
# ----------------------------------------------------------------------------
def dow_factors(series, end, span=56):
    tot = {i: [] for i in range(7)}
    for k in range(span):
        day = end - dt.timedelta(days=k)
        if day in series and series[day] > 0:
            tot[day.weekday()].append(series[day])
    gm = sum(sum(v) for v in tot.values()) / sum(len(v) for v in tot.values())
    f = {}
    for i in range(7):
        f[i] = (sum(tot[i]) / len(tot[i]) / gm) if tot[i] else 1.0
    m = sum(f.values()) / 7
    return {i: f[i] / m for i in range(7)}


FC, FD = dow_factors(dc, anchor), dow_factors(dd, anchor)


def adjusted(series, fac):
    return {d: v / fac[d.weekday()] for d, v in series.items() if v > 0}


AC, AD = adjusted(dc, FC), adjusted(dd, FD)


def loglin(series, end, window):
    xs, ys = [], []
    for k in range(window):
        day = end - dt.timedelta(days=k)
        if day in series and series[day] > 0:
            xs.append(-k)
            ys.append(math.log(series[day]))
    n = len(xs)
    if n < 4:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    resid = [y - (a + b * x) for x, y in zip(xs, ys)]
    s2 = sum(e * e for e in resid) / (n - 2)
    se = math.sqrt(s2 / sxx)
    return dict(r=b, se=se, lo=b - 1.96 * se, hi=b + 1.96 * se, n=n)


def wl_R(r, mean=15.3, sd=9.3):
    """Wallinga-Lipsitch (2007) for a gamma generation interval."""
    a = (mean / sd) ** 2
    b = mean / sd ** 2
    v = 1 + r / b
    return v ** a if v > 0 else float("nan")


growth = {}
for label, series in (("cases", AC), ("deaths", AD)):
    growth[label] = {}
    for w in (10, 14, 21, 28, 35, 42):
        f = loglin(series, anchor, w)
        if not f:
            continue
        growth[label][w] = dict(
            r=f["r"], ci=[f["lo"], f["hi"]],
            Td=(math.log(2) / f["r"] if f["r"] != 0 else None),
            Rt=wl_R(f["r"]), Rt_lo=wl_R(f["lo"]), Rt_hi=wl_R(f["hi"]),
            Rt_alt_14_9=wl_R(f["r"], 14.0, 9.0),
            Rt_alt_12_5=wl_R(f["r"], 12.0, 5.2),
        )

# ----------------------------------------------------------------------------
# 5. Renewal-equation (Cori) Rt on 7-day windows
# ----------------------------------------------------------------------------
def gamma_si(mean=15.3, sd=9.3, kmax=60):
    a = (mean / sd) ** 2
    b = mean / sd ** 2

    def cdf(x):
        # regularised lower incomplete gamma via series/continued fraction
        if x <= 0:
            return 0.0
        s, term, n = 1.0 / a, 1.0 / a, 0
        while True:
            n += 1
            term *= x * b / (a + n)
            s += term
            if term < 1e-12 * s or n > 10000:
                break
        return s * math.exp(-b * x + a * math.log(b * x) - math.lgamma(a))

    w = [max(cdf(k + 0.5) - cdf(k - 0.5), 0.0) for k in range(kmax + 1)]
    w[0] = 0.0
    tot = sum(w)
    return [x / tot for x in w]


WSI = gamma_si()


def cori_rt(series, end, tau=7):
    ds = sorted(series)
    idx = {d: i for i, d in enumerate(ds)}
    if end not in idx:
        return None
    out = {}
    for k in range(0, 8):
        t_end = end - dt.timedelta(days=7 * k)
        if t_end not in idx:
            continue
        num = 0.0
        den = 0.0
        for j in range(tau):
            t = t_end - dt.timedelta(days=j)
            if t not in series:
                continue
            num += series[t]
            lam = 0.0
            for s in range(1, len(WSI)):
                u = t - dt.timedelta(days=s)
                if u in series:
                    lam += WSI[s] * series[u]
            den += lam
        if den > 0:
            out[t_end] = num / den
    return out


rt_cases = cori_rt(AC, anchor)
rt_deaths = cori_rt(AD, anchor)

# ----------------------------------------------------------------------------
# 6. Single-break piecewise log-linear change-point scan (F test)
# ----------------------------------------------------------------------------
def changepoint(series, end, window, minseg=7):
    pts = []
    for k in range(window - 1, -1, -1):
        day = end - dt.timedelta(days=k)
        if day in series and series[day] > 0:
            pts.append((day, math.log(series[day])))
    n = len(pts)
    if n < 2 * minseg + 4:
        return None
    xs = [(p[0] - pts[0][0]).days for p in pts]
    ys = [p[1] for p in pts]

    def sse_line(X, Y):
        m = len(X)
        mx, my = sum(X) / m, sum(Y) / m
        sxx = sum((x - mx) ** 2 for x in X)
        if sxx == 0:
            return sum((y - my) ** 2 for y in Y), 0.0
        b = sum((x - mx) * (y - my) for x, y in zip(X, Y)) / sxx
        a = my - b * mx
        return sum((y - (a + b * x)) ** 2 for x, y in zip(X, Y)), b

    sse0, r0 = sse_line(xs, ys)
    best = None
    for i in range(minseg, n - minseg):
        s1, b1 = sse_line(xs[:i], ys[:i])
        s2, b2 = sse_line(xs[i:], ys[i:])
        tot = s1 + s2
        if best is None or tot < best[0]:
            best = (tot, pts[i][0], b1, b2)
    sse1, brk, b1, b2 = best
    df1, df2 = 2, n - 4
    F = ((sse0 - sse1) / df1) / (sse1 / df2) if sse1 > 0 else float("inf")
    return dict(single_r=r0, brk=str(brk), r_before=b1, r_after=b2, F=F, n=n)


cps = {"cases": {}, "deaths": {}}
for lab, ser in (("cases", AC), ("deaths", AD)):
    for w in (21, 28, 35, 42, 49):
        c = changepoint(ser, anchor, w)
        if c:
            cps[lab][w] = c

# ----------------------------------------------------------------------------
# 7. Rolling 7-day totals and drawdown from the outbreak maximum
# ----------------------------------------------------------------------------
roll = []
d = anchor - dt.timedelta(days=34)
while d <= anchor:
    if (d - dt.timedelta(days=7)) in CF:
        roll.append((str(d), CF[d] - CF[d - dt.timedelta(days=7)],
                     DF[d] - DF[d - dt.timedelta(days=7)]))
    d += dt.timedelta(days=1)

allroll_c, allroll_d = [], []
d = min(CF) + dt.timedelta(days=7)
while d <= anchor:
    allroll_c.append((d, CF[d] - CF[d - dt.timedelta(days=7)]))
    allroll_d.append((d, DF[d] - DF[d - dt.timedelta(days=7)]))
    d += dt.timedelta(days=1)
maxc = max(allroll_c, key=lambda t: t[1])
maxd = max(allroll_d, key=lambda t: t[1])

# ----------------------------------------------------------------------------
# 8. Provincial daily confirmations, INSP N°095-N°114 (data/spread-summaries)
#    and laboratory throughput/positivity (data/npi-summaries)
# ----------------------------------------------------------------------------
# Values transcribed from the in-repo narrative summaries; the national daily
# totals reproduce the processed CSV increments exactly (checked below).
prov = {  # date: (Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele)
    "2026-08-24": (61, 7, 3, 0, 1),
    "2026-08-25": (34, 18, 5, 0, 0),
    "2026-08-26": (52, 22, 5, 2, 0),
    "2026-08-27": (43, 13, 11, 2, 0),
    "2026-08-28": (66, 12, 4, 0, 0),
    "2026-08-29": (61, 28, 7, 0, 0),
    "2026-08-30": (44, 8, 6, 0, 1),
    "2026-08-31": (49, 32, 5, 0, 0),
    "2026-09-01": (39, 20, 4, 1, 0),
    "2026-09-02": (60, 25, 5, 2, 0),
    "2026-09-03": (60, 25, 9, 0, 0),
    "2026-09-04": (53, 31, 2, 0, 0),
    "2026-09-05": (49, 31, 2, 0, 0),
}
lab = {  # date: {province: (positives, samples analysed)}
    "2026-08-25": {"Ituri": (34, 231), "NK": (18, 178), "HU": (5, 18)},
    "2026-08-26": {"Ituri": (52, 152), "NK": (22, 185), "HU": (5, 21)},
    "2026-08-27": {"Ituri": (43, 292), "NK": (13, 185), "HU": (11, 11)},
    "2026-08-28": {"Ituri": (66, 358), "NK": (12, 185), "HU": (4, 23)},
    "2026-08-29": {"Ituri": (61, 342), "NK": (28, 157), "HU": (7, 31)},
    "2026-08-30": {"Ituri": (44, 311), "NK": (8, 199), "HU": (6, 17)},
    "2026-08-31": {"Ituri": (49, 255), "NK": (32, 224), "HU": (5, 18)},
    "2026-09-01": {"Ituri": (39, 347), "NK": (20, 110), "HU": (4, 26)},
    "2026-09-02": {"Ituri": (60, 267), "NK": (25, 110), "HU": (5, 21)},
    "2026-09-03": {"Ituri": (60, 287), "NK": (25, 176), "HU": (9, 37)},
    "2026-09-04": {"Ituri": (53, 341), "NK": (31, 189), "HU": (2, 37)},
    "2026-09-05": {"Ituri": (49, 292), "NK": (31, 96), "HU": (2, 8)},
}
# post-mortem (community, swab-confirmed) vs intra-CTE confirmed deaths of the day
deathsplit = {  # date: (community swab-confirmed, intra-CTE)
    "2026-08-24": (18, 17), "2026-08-25": (11, 18), "2026-08-26": (35, 7),
    "2026-08-27": (23, 15), "2026-08-28": (24, 14), "2026-08-29": (41, 8),
    "2026-08-30": (19, 20), "2026-08-31": (43, 14), "2026-09-01": (25, 7),
    "2026-09-02": (24, 9), "2026-09-03": (17, 6), "2026-09-04": (30, 9),
    "2026-09-05": (32, 9),
}

# check provincial totals against the CSV increments
prov_check = []
for k, v in prov.items():
    day = dt.date.fromisoformat(k)
    if day in dc:
        prov_check.append((k, sum(v), round(dc[day])))
prov_mismatch = [t for t in prov_check if t[1] != t[2]]

def agg(dates, table, key=None):
    if key:
        p = sum(table[d][key][0] for d in dates if d in table and key in table[d])
        s = sum(table[d][key][1] for d in dates if d in table and key in table[d])
        return p, s, (p / s if s else float("nan"))
    return sum(table[d] for d in dates if d in table)


wk_now = [str(anchor - dt.timedelta(days=k)) for k in range(6)][::-1]      # Mon..Sat 31 Aug - 5 Sep
wk_prev = [str(anchor - dt.timedelta(days=7 + k)) for k in range(6)][::-1]  # Mon..Sat 24 - 29 Aug
# laboratory data are only available from 25 Aug, so the lab comparison uses the two
# adjacent complete 6-day blocks 25-30 Aug and 31 Aug - 5 Sep
lab_now = [str(anchor - dt.timedelta(days=k)) for k in range(6)][::-1]
lab_prev = [str(anchor - dt.timedelta(days=6 + k)) for k in range(6)][::-1]

lab_summary = {}
for key in ("Ituri", "NK", "HU"):
    lab_summary[key] = dict(
        now=agg(lab_now, lab, key), prev=agg(lab_prev, lab, key))

prov_summary = {}
names = ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele"]
for i, nm in enumerate(names):
    a = sum(prov[d][i] for d in wk_now if d in prov)
    b = sum(prov[d][i] for d in wk_prev if d in prov)
    prov_summary[nm] = dict(now=a, prev=b, ratio=(a / b if b else None))

ds_now = (sum(deathsplit[d][0] for d in wk_now if d in deathsplit),
          sum(deathsplit[d][1] for d in wk_now if d in deathsplit))
ds_prev = (sum(deathsplit[d][0] for d in wk_prev if d in deathsplit),
           sum(deathsplit[d][1] for d in wk_prev if d in deathsplit))

# ----------------------------------------------------------------------------
# 9. Horizons
# ----------------------------------------------------------------------------
h = []
d = FORECAST_DATE
while d.weekday() != 6:
    d += dt.timedelta(days=1)
for k in range(4):
    hd = d + dt.timedelta(days=7 * k)
    h.append(dict(horizon=f"+{k+1}", horizon_date=str(hd),
                  drc_days=(hd - anchor).days,
                  uga_days=(hd - dt.date(2026, 7, 28)).days))

# ----------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------
print("=" * 78)
print(f"ANCHOR {anchor} ({anchor:%A})   cases {cases[anchor]}   deaths {deaths[anchor]}"
      f"   CFR {deaths[anchor]/cases[anchor]:.3%}   recovered {recov[anchor]}")
print("=" * 78)

print("\n-- Weekly incidence, week ending Sunday --")
prevc = prevd = None
for s, wc, wd in weekly:
    rc = f"{wc/prevc:.3f}" if prevc else "  -  "
    rd = f"{wd/prevd:.3f}" if prevd else "  -  "
    print(f"  w/e {s}   cases {wc:7.1f} ({rc})   deaths {wd:6.1f} ({rd})")
    prevc, prevd = wc, wd
print(f"  running week to {anchor} ({n_part}/7 days):  cases {part_now} vs {part_prev} "
      f"same weekdays prior week  ratio {part_now/part_prev:.3f}")
print(f"                                              deaths {partd_now} vs {partd_prev} "
      f" ratio {partd_now/partd_prev:.3f}")
print(f"  7/{n_part} scale-up of running week: cases {part_now*7/n_part:.0f}, "
      f"deaths {partd_now*7/n_part:.0f}")

print("\n-- Matched blocks ending at the anchor --")
for n, b in blocks.items():
    print(f"  {n:2d} d: cases {b['cases_now']:7.1f} vs {b['cases_prev']:7.1f} "
          f"ratio {b['cases_ratio']:.3f}  r {math.log(b['cases_ratio'])/n:+.4f}/d  "
          f"Rt {wl_R(math.log(b['cases_ratio'])/n):.2f}   |   "
          f"deaths {b['deaths_now']:6.1f} vs {b['deaths_prev']:6.1f} "
          f"ratio {b['deaths_ratio']:.3f}  r {math.log(b['deaths_ratio'])/n:+.4f}/d  "
          f"Rt {wl_R(math.log(b['deaths_ratio'])/n):.2f}")

print("\n-- Day-of-week factors (56 d) --")
wd_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
print("  cases ", {wd_names[i]: round(FC[i], 3) for i in range(7)})
print("  deaths", {wd_names[i]: round(FD[i], 3) for i in range(7)})

print("\n-- Log-linear r (day-of-week adjusted), windows ending at the anchor --")
for lab_, g in growth.items():
    for w, v in g.items():
        td = f"{abs(v['Td']):.1f} d {'doubling' if v['r']>0 else 'halving'}" if v["r"] else "flat"
        print(f"  {lab_:6s} {w:2d} d  r {v['r']:+.4f} [{v['ci'][0]:+.4f},{v['ci'][1]:+.4f}]  "
              f"{td:22s} Rt {v['Rt']:.2f} [{v['Rt_lo']:.2f},{v['Rt_hi']:.2f}]  "
              f"(14/9 {v['Rt_alt_14_9']:.2f}; 12/5.2 {v['Rt_alt_12_5']:.2f})")

print("\n-- Renewal-equation Rt (Cori 2013, 7-day windows, GI 15.3/9.3) --")
for t in sorted(rt_cases):
    print(f"  window ending {t}: Rt cases {rt_cases[t]:.2f}"
          + (f"   Rt deaths {rt_deaths[t]:.2f}" if t in rt_deaths else ""))

print("\n-- Change-point scan (single break, min segment 7 d, DOW-adjusted) --")
for lab_ in ("cases", "deaths"):
    for w, c in cps[lab_].items():
        print(f"  {lab_:6s} {w:2d} d  single r {c['single_r']:+.4f}  break {c['brk']}  "
              f"r_before {c['r_before']:+.4f}  r_after {c['r_after']:+.4f}  F {c['F']:.2f} (n={c['n']})")

print("\n-- Rolling 7-day totals (last 35 d) --")
print("  " + "  ".join(f"{d[5:]}:{c:.0f}/{dd_:.0f}" for d, c, dd_ in roll))
print(f"  outbreak max rolling-7 cases {maxc[1]:.0f} on {maxc[0]}; now "
      f"{roll[-1][1]:.0f} ({(roll[-1][1]/maxc[1]-1)*100:+.1f}%)")
print(f"  outbreak max rolling-7 deaths {maxd[1]:.0f} on {maxd[0]}; now "
      f"{roll[-1][2]:.0f} ({(roll[-1][2]/maxd[1]-1)*100:+.1f}%)")

print("\n-- Provincial daily confirmations, matched Mon-Sat blocks --")
print(f"  prev {wk_prev[0]}..{wk_prev[-1]}   now {wk_now[0]}..{wk_now[-1]}")
for nm, v in prov_summary.items():
    rr = f"{v['ratio']:.3f}" if v["ratio"] else "  n/a"
    print(f"  {nm:10s} prev {v['prev']:4d}  now {v['now']:4d}  ratio {rr}")
print(f"  provincial-vs-CSV daily mismatches: {prov_mismatch if prov_mismatch else 'none'}")

print(f"\n-- Laboratory throughput and positivity, adjacent 6-day blocks "
      f"({lab_prev[0]}..{lab_prev[-1]} vs {lab_now[0]}..{lab_now[-1]}) --")
for k, v in lab_summary.items():
    p0, s0, f0 = v["prev"]
    p1, s1, f1 = v["now"]
    print(f"  {k:6s} prev {p0:4d}/{s0:5d} = {f0:6.2%}   now {p1:4d}/{s1:5d} = {f1:6.2%}   "
          f"positives {p1/p0-1:+.1%}  samples {s1/s0-1:+.1%}")
tp0 = sum(v["prev"][0] for v in lab_summary.values())
ts0 = sum(v["prev"][1] for v in lab_summary.values())
tp1 = sum(v["now"][0] for v in lab_summary.values())
ts1 = sum(v["now"][1] for v in lab_summary.values())
print(f"  TOTAL  prev {tp0}/{ts0} = {tp0/ts0:.2%}   now {tp1}/{ts1} = {tp1/ts1:.2%}   "
      f"positives {tp1/tp0-1:+.1%}  samples {ts1/ts0-1:+.1%}")

print("\n-- Confirmed deaths of the day: community post-mortem swab vs intra-CTE --")
print(f"  prev block  community {ds_prev[0]}  intra-CTE {ds_prev[1]}  total {sum(ds_prev)}")
print(f"  now  block  community {ds_now[0]}  intra-CTE {ds_now[1]}  total {sum(ds_now)}")
print(f"  community ratio {ds_now[0]/ds_prev[0]:.3f}   intra-CTE ratio {ds_now[1]/ds_prev[1]:.3f}")

print("\n-- Suspected cases in isolation (national), last 14 d --")
print("  " + "  ".join(f"{str(d)[5:]}:{iso[d]}" for d in sorted(iso) if d >= anchor - dt.timedelta(days=13)))

print("\n-- Horizons --")
for x in h:
    print(f"  {x['horizon']}  {x['horizon_date']}  DRC +{x['drc_days']} d   Uganda +{x['uga_days']} d")

frame = dict(
    forecast_date=str(FORECAST_DATE),
    drc=dict(anchor_date=str(anchor), cases=cases[anchor], deaths=deaths[anchor],
             recovered=recov[anchor], cfr=deaths[anchor] / cases[anchor],
             weekly=[[str(s), wc, wd] for s, wc, wd in weekly],
             running_week=dict(days=n_part, cases=part_now, cases_prev_matched=part_prev,
                               deaths=partd_now, deaths_prev_matched=partd_prev),
             blocks={str(k): v for k, v in blocks.items()},
             growth=growth,
             rt_cases={str(k): v for k, v in rt_cases.items()},
             rt_deaths={str(k): v for k, v in rt_deaths.items()},
             changepoints=cps,
             rolling7=roll,
             rolling7_max_cases=[str(maxc[0]), maxc[1]],
             rolling7_max_deaths=[str(maxd[0]), maxd[1]],
             provincial=prov_summary,
             laboratory=lab_summary,
             death_split=dict(prev=ds_prev, now=ds_now)),
    uganda=dict(anchor_date="2026-07-28", cases=20, deaths=2),
    horizons=h,
)
OUT.write_text(json.dumps(frame, indent=1, default=str))
print(f"\nframe written -> {OUT}")
