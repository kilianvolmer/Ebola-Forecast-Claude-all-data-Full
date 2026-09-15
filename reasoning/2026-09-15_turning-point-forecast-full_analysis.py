#!/usr/bin/env python3
"""
Turning-point / regime-change forecast, 2026 Bundibugyo outbreak (DRC + cross-border Uganda).
forecast_date = 2026-09-15.

STEP 1 of 3: evidence extraction and dynamics read.
  - loads the in-repo DRC daily cumulative series and the Uganda daily case series
  - validates monotonicity, gaps, right-truncation
  - builds weekly incidence (week ending Sunday), day-of-week profile, nowcast for the running week
  - matched-block ratios that avoid any imputation
  - log-linear growth rate r with CIs, doubling/halving times
  - Rt via Wallinga-Lipsitch r->R for a gamma generation interval, and via the Cori renewal equation
  - single-break change-point scan (Texier et al. 2016 style piecewise log-linear fit)
  - provincial and laboratory decomposition (hand-entered from the in-repo qualitative summaries,
    each value traceable to an INSP sitrep number recorded in data/spread-summaries or data/npi-summaries)

Method sources (web-researched; no current-outbreak figures taken from the web):
  * gamma serial interval / generation time mean 15.3 d, sd 9.3 d
    WHO Ebola Response Team, NEJM 2014;371:1481-95
    https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
  * r -> R for a gamma GI with shape a and rate b:  R = (1 + r/b)^a
    Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604
  * instantaneous (renewal-equation) Rt on sliding windows
    Cori, Ferguson, Fraser & Cauchemez, Am J Epidemiol 2013;178:1505-12
    https://academic.oup.com/aje/article/178/9/1505/89262
  * single-break change-point detection in a surveillance series
    Texier et al., BMC Med Inform Decis Mak 2016;16:38
    https://bmcmedinformdecismak.biomedcentral.com/articles/10.1186/s12911-016-0271-x
  * multi-phase / oscillating behaviour of EVD epidemics in conflict settings
    Roosa et al., J R Soc Interface 2020;17:20200447
    https://royalsocietypublishing.org/rsif/article/17/169/20200447

Outputs: reasoning/2026-09-15_turning-point-forecast-full_frame.json  (+ console report)
"""
import csv, json, math, os
from datetime import date, timedelta

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FORECAST_DATE = date(2026, 9, 15)
OUT_JSON = os.path.join(REPO, "reasoning", "2026-09-15_turning-point-forecast-full_frame.json")

# ---------------------------------------------------------------- series load
def load_drc():
    path = os.path.join(REPO, "data/processed/DRC_numerical_data_daily.csv")
    rows = []
    with open(path) as f:
        for r in csv.DictReader(f):
            if not r.get("date"):
                continue
            d = date.fromisoformat(r["date"])
            def g(k):
                v = (r.get(k) or "").strip()
                return int(v) if v else None
            rows.append({"date": d,
                         "cases": g("national_cumulative_confirmed_cases"),
                         "deaths": g("national_cumulative_confirmed_deaths"),
                         "rec": g("national_cumulative_recovered_cases"),
                         "iso": g("national_suspected_cases_in_isolation")})
    rows = [r for r in rows if r["cases"] is not None]
    rows.sort(key=lambda r: r["date"])
    return rows

def load_uganda():
    path = os.path.join(REPO, "data/processed/uganda/numerical_data_uganda_cases.csv")
    rows = []
    with open(path) as f:
        for r in csv.DictReader(f):
            rows.append({"date": date.fromisoformat(r["date"]),
                         "new": int(r["new_confirmed_cases"]),
                         "cum": int(r["cumulative_confirmed_cases"])})
    rows.sort(key=lambda r: r["date"])
    return rows

drc = load_drc()
uga = load_uganda()

# ---------------------------------------------------------------- validation
def validate(rows, key):
    bad = [(rows[i]["date"].isoformat(), rows[i-1][key], rows[i][key])
           for i in range(1, len(rows)) if rows[i][key] is not None and rows[i-1][key] is not None
           and rows[i][key] < rows[i-1][key]]
    gaps = []
    for i in range(1, len(rows)):
        dd = (rows[i]["date"] - rows[i-1]["date"]).days
        if dd > 1:
            gaps.append((rows[i-1]["date"].isoformat(), rows[i]["date"].isoformat(), dd - 1))
    return bad, gaps

bad_c, gaps = validate(drc, "cases")
bad_d, _ = validate(drc, "deaths")
anchor = drc[-1]
ANCHOR_DATE = anchor["date"]

print("=" * 78)
print("SERIES VALIDATION  (DRC)")
print("=" * 78)
print(f"rows={len(drc)}  first={drc[0]['date']}  anchor={ANCHOR_DATE}  "
      f"cases={anchor['cases']}  deaths={anchor['deaths']}  recovered={anchor['rec']}")
print(f"monotonicity violations: cases={len(bad_c)} deaths={len(bad_d)}")
print(f"date gaps ({len(gaps)}): " + ", ".join(f"{a}->{b} (+{n}d)" for a, b, n in gaps))
lastgap = max((date.fromisoformat(b) for a, b, n in gaps), default=None)
print(f"last gap ends {lastgap}; days present without gap since then: "
      f"{(ANCHOR_DATE - lastgap).days if lastgap else 'n/a'}")

# daily incidence, linearly interpolating the (pre-30-July) gaps
def daily(rows, key):
    out = {}
    for i in range(1, len(rows)):
        d0, d1 = rows[i-1]["date"], rows[i]["date"]
        v0, v1 = rows[i-1][key], rows[i][key]
        if v0 is None or v1 is None:
            continue
        n = (d1 - d0).days
        inc = (v1 - v0) / n
        for k in range(n):
            out[d0 + timedelta(days=k + 1)] = inc
    return out

inc_c = daily(drc, "cases")
inc_d = daily(drc, "deaths")

# ---------------------------------------------------------------- weekly (week ending Sunday)
def week_end(d):                       # Sunday-ending week containing d
    return d + timedelta(days=(6 - d.weekday()) % 7)

def weekly(inc, upto):
    w = {}
    for d, v in inc.items():
        if d > upto:
            continue
        w.setdefault(week_end(d), [0.0, 0])
        w[week_end(d)][0] += v
        w[week_end(d)][1] += 1
    return dict(sorted(w.items()))

wc = weekly(inc_c, ANCHOR_DATE)
wd = weekly(inc_d, ANCHOR_DATE)

print()
print("=" * 78)
print("WEEKLY CONFIRMED CASES / DEATHS  (week ending Sunday)")
print("=" * 78)
print(f"{'w/e':<12}{'cases':>8}{'WoW':>8}{'deaths':>9}{'WoW':>8}{'days':>6}")
keys = list(wc.keys())
for i, k in enumerate(keys):
    c, nc = wc[k]
    d_, nd = wd.get(k, (0, 0))
    rc = f"{c/wc[keys[i-1]][0]:.3f}" if i and wc[keys[i-1]][0] and nc == 7 and wc[keys[i-1]][1] == 7 else "-"
    rd = f"{d_/wd[keys[i-1]][0]:.3f}" if i and wd[keys[i-1]][0] and nd == 7 and wd[keys[i-1]][1] == 7 else "-"
    print(f"{k.isoformat():<12}{c:8.0f}{rc:>8}{d_:9.0f}{rd:>8}{nc:6d}")

# ---------------------------------------------------------------- day-of-week profile & nowcast
def dow_factors(inc, upto, ndays=56):
    lo = upto - timedelta(days=ndays - 1)
    tot = [0.0] * 7
    cnt = [0] * 7
    for d, v in inc.items():
        if lo <= d <= upto:
            tot[d.weekday()] += v
            cnt[d.weekday()] += 1
    mean = [tot[i] / cnt[i] if cnt[i] else 0 for i in range(7)]
    m = sum(mean) / 7
    return [x / m for x in mean]

fc = dow_factors(inc_c, ANCHOR_DATE)
fd = dow_factors(inc_d, ANCHOR_DATE)
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
print()
print("day-of-week factors over the 56 d to the anchor (mean 1):")
print("  cases : " + "  ".join(f"{n} {v:.3f}" for n, v in zip(names, fc)))
print("  deaths: " + "  ".join(f"{n} {v:.3f}" for n, v in zip(names, fd)))

run_we = week_end(ANCHOR_DATE)
obs_days = [run_we - timedelta(days=6 - i) for i in range(7)]
obs_days = [d for d in obs_days if d <= ANCHOR_DATE]
share_c = sum(fc[d.weekday()] for d in obs_days) / 7
share_d = sum(fd[d.weekday()] for d in obs_days) / 7
run_c_obs, nobs = wc[run_we]
run_d_obs, _ = wd[run_we]
now_c = run_c_obs / share_c
now_d = run_d_obs / share_d
print()
print(f"running week ending {run_we} has {nobs}/7 observed days "
      f"({obs_days[0]}..{obs_days[-1]})")
print(f"  observed cases  {run_c_obs:.0f}, dow share {share_c:.4f} -> NOWCAST {now_c:.1f}"
      f"  (naive 7/{nobs} scale-up would give {run_c_obs*7/nobs:.1f})")
print(f"  observed deaths {run_d_obs:.0f}, dow share {share_d:.4f} -> NOWCAST {now_d:.1f}"
      f"  (naive {run_d_obs*7/nobs:.1f})")
prev_we = run_we - timedelta(days=7)
print(f"  implied WoW vs {prev_we}: cases {now_c/wc[prev_we][0]:.3f}, deaths {now_d/wd[prev_we][0]:.3f}")

# ---------------------------------------------------------------- matched blocks (no imputation)
def block(inc, end, n):
    return sum(inc.get(end - timedelta(days=i), 0.0) for i in range(n))

print()
print("=" * 78)
print("MATCHED BLOCK RATIOS ending at the anchor (imputation-free)")
print("=" * 78)
print(f"{'block':<34}{'cases':>22}{'deaths':>22}")
# comparison blocks are offset by whole weeks so the weekdays match exactly
for n, off, lab in [(6, 7, "6-day Mon-Sat vs Mon-Sat"), (7, 7, "7-day"), (14, 14, "14-day"),
                    (21, 21, "21-day"), (28, 28, "28-day")]:
    a_c, b_c = block(inc_c, ANCHOR_DATE, n), block(inc_c, ANCHOR_DATE - timedelta(days=off), n)
    a_d, b_d = block(inc_d, ANCHOR_DATE, n), block(inc_d, ANCHOR_DATE - timedelta(days=off), n)
    print(f"{lab:<34}{f'{a_c:.0f} vs {b_c:.0f} -> {a_c/b_c:.3f}':>22}"
          f"{f'{a_d:.0f} vs {b_d:.0f} -> {a_d/b_d:.3f}':>22}")

# rolling 7-day totals
print()
print("rolling-7 totals (cases/deaths), last 24 days to the anchor:")
roll = []
for i in range(23, -1, -1):
    e = ANCHOR_DATE - timedelta(days=i)
    roll.append((e, block(inc_c, e, 7), block(inc_d, e, 7)))
print("  " + "  ".join(f"{e.strftime('%d%b')}:{c:.0f}/{d_:.0f}" for e, c, d_ in roll))
# post-dump maxima (the 22 July harmonisation dump contaminates earlier rolling maxima)
post = [(e, block(inc_c, e, 7), block(inc_d, e, 7))
        for e in (date(2026, 8, 1) + timedelta(days=i) for i in range((ANCHOR_DATE - date(2026, 8, 1)).days + 1))]
maxc = max(post, key=lambda t: t[1]); maxd = max(post, key=lambda t: t[2])
minc = min(post, key=lambda t: t[1]); mind = min(post, key=lambda t: t[2])
print(f"  post-dump (from 1 Aug) rolling-7 maximum cases {maxc[1]:.0f} on {maxc[0]}, "
      f"deaths {maxd[2]:.0f} on {maxd[0]}")
print(f"  post-dump rolling-7 minimum cases {minc[1]:.0f} on {minc[0]}, deaths {mind[2]:.0f} on {mind[0]}")
cur_c, cur_d = block(inc_c, ANCHOR_DATE, 7), block(inc_d, ANCHOR_DATE, 7)
print(f"  anchor rolling-7 cases {cur_c:.0f} ({100*(cur_c/maxc[1]-1):+.1f}% vs max, "
      f"{100*(cur_c/minc[1]-1):+.1f}% vs min); deaths {cur_d:.0f} "
      f"({100*(cur_d/maxd[2]-1):+.1f}% vs max, {100*(cur_d/mind[2]-1):+.1f}% vs min)")

# ---------------------------------------------------------------- growth rate r, Rt
def adj_series(inc, fac, end, n):
    """day-of-week-adjusted daily incidence over the n days ending at `end`."""
    out = []
    for i in range(n - 1, -1, -1):
        d = end - timedelta(days=i)
        v = inc.get(d, 0.0)
        out.append((n - 1 - i, max(v / fac[d.weekday()], 0.25)))
    return out

def loglin(pts):
    n = len(pts)
    xs = [p[0] for p in pts]; ys = [math.log(p[1]) for p in pts]
    mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    r = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - r * mx
    resid = [y - (a + r * x) for x, y in zip(xs, ys)]
    s2 = sum(e * e for e in resid) / (n - 2)
    se = math.sqrt(s2 / sxx)
    return r, se, a

def r_to_R(r, mean=15.3, sd=9.3):
    a = (mean / sd) ** 2
    b = mean / sd ** 2
    base = 1 + r / b
    return base ** a if base > 0 else float("nan")

print()
print("=" * 78)
print("LOG-LINEAR GROWTH RATE r  (day-of-week-adjusted; windows end at the anchor)")
print("=" * 78)
print(f"{'metric':<8}{'win':>5}{'r/day':>10}{'95% CI':>22}{'Td/Th':>12}"
      f"{'Rt 15.3/9.3':>13}{'Rt 14/9':>9}{'Rt 12/5.2':>11}")
rtab = {}
for metric, inc, fac in (("cases", inc_c, fc), ("deaths", inc_d, fd)):
    for n in (10, 14, 21, 28, 35, 42):
        r, se, _ = loglin(adj_series(inc, fac, ANCHOR_DATE, n))
        lo, hi = r - 1.96 * se, r + 1.96 * se
        t = abs(math.log(2) / r) if r else float("inf")
        lab = f"{t:.1f}d {'doub' if r > 0 else 'halv'}" if abs(r) > 1e-4 else "flat"
        print(f"{metric:<8}{n:>5}{r:>10.4f}{f'{lo:.4f} .. {hi:.4f}':>22}{lab:>12}"
              f"{r_to_R(r):>13.2f}{r_to_R(r,14,9):>9.2f}{r_to_R(r,12,5.2):>11.2f}")
        rtab[(metric, n)] = (r, lo, hi, r_to_R(r))

# ---- Cori renewal-equation Rt on 7-day windows
def gamma_si_weights(mean=15.3, sd=9.3, kmax=45):
    a = (mean / sd) ** 2
    b = mean / sd ** 2
    # discretised gamma pmf via the CDF difference (Cori 2013 appendix uses a refined form;
    # the plain difference is adequate at a 1-day step for a mean of 15 d)
    def gcdf(x):
        if x <= 0:
            return 0.0
        # regularised lower incomplete gamma by series/continued fraction
        s, ax = a, b * x
        if ax < s + 1:
            term = 1.0 / s; tot = term; nn = s
            for _ in range(500):
                nn += 1; term *= ax / nn; tot += term
                if abs(term) < abs(tot) * 1e-12:
                    break
            return tot * math.exp(-ax + s * math.log(ax) - math.lgamma(s))
        b0 = ax + 1 - s; c0 = 1e300; d0 = 1 / b0; h = d0
        for i in range(1, 500):
            an = -i * (i - s); b0 += 2
            d0 = an * d0 + b0
            if abs(d0) < 1e-300: d0 = 1e-300
            c0 = b0 + an / c0
            if abs(c0) < 1e-300: c0 = 1e-300
            d0 = 1 / d0; de = d0 * c0; h *= de
            if abs(de - 1) < 1e-12:
                break
        return 1 - math.exp(-ax + s * math.log(ax) - math.lgamma(s)) * h
    w = [gcdf(k) - gcdf(k - 1) for k in range(1, kmax + 1)]
    tot = sum(w)
    return [x / tot for x in w]

W = gamma_si_weights()

def cori_rt(inc, fac, end, tau=7):
    lo = end - timedelta(days=tau - 1)
    num = 0.0; den = 0.0
    d = lo
    while d <= end:
        I = inc.get(d, 0.0) / fac[d.weekday()]
        lam = sum(W[k - 1] * (inc.get(d - timedelta(days=k), 0.0) / fac[(d - timedelta(days=k)).weekday()])
                  for k in range(1, len(W) + 1))
        num += I; den += lam
        d += timedelta(days=1)
    return num / den if den else float("nan")

print()
print("renewal-equation Rt (Cori 2013, 7-day windows, gamma GI 15.3/9.3, dow-adjusted):")
print(f"  {'window ending':<16}{'Rt cases':>10}{'Rt deaths':>11}")
w_end = run_we - timedelta(days=7 * 6)
while w_end <= ANCHOR_DATE:
    if w_end >= date(2026, 8, 1):
        print(f"  {w_end.isoformat():<16}{cori_rt(inc_c, fc, w_end):>10.2f}{cori_rt(inc_d, fd, w_end):>11.2f}")
    w_end += timedelta(days=7)
if (ANCHOR_DATE - w_end).days != 0:
    print(f"  {ANCHOR_DATE.isoformat():<16}{cori_rt(inc_c, fc, ANCHOR_DATE):>10.2f}"
          f"{cori_rt(inc_d, fd, ANCHOR_DATE):>11.2f}   <- anchor")

# ---------------------------------------------------------------- change-point scan
print()
print("=" * 78)
print("SINGLE-BREAK CHANGE-POINT SCAN (Texier et al. 2016 style, min segment 7 d)")
print("=" * 78)
print(f"{'metric':<8}{'win':>5}{'single r':>11}{'best break':>14}{'r before':>11}{'r after':>11}{'F':>8}")
cps = {}
for metric, inc, fac in (("cases", inc_c, fc), ("deaths", inc_d, fd)):
    for n in (21, 28, 35, 42, 49):
        pts = adj_series(inc, fac, ANCHOR_DATE, n)
        r1, _, a1 = loglin(pts)
        ys = [math.log(p[1]) for p in pts]
        rss1 = sum((y - (a1 + r1 * x)) ** 2 for (x, _), y in zip(pts, ys))
        best = None
        for k in range(7, n - 7 + 1):
            p1, p2 = pts[:k], pts[k:]
            rA, _, aA = loglin(p1); rB, _, aB = loglin(p2)
            rss = (sum((math.log(v) - (aA + rA * x)) ** 2 for x, v in p1)
                   + sum((math.log(v) - (aB + rB * x)) ** 2 for x, v in p2))
            if best is None or rss < best[0]:
                best = (rss, k, rA, rB)
        rss2, k, rA, rB = best
        F = ((rss1 - rss2) / 2) / (rss2 / (n - 4))
        bd = ANCHOR_DATE - timedelta(days=n - 1 - k)
        print(f"{metric:<8}{n:>5}{r1:>11.4f}{bd.isoformat():>14}{rA:>11.4f}{rB:>11.4f}{F:>8.2f}")
        cps[(metric, n)] = (bd.isoformat(), rA, rB, F)

# ---------------------------------------------------------------- horizons
def next_sundays(start, k=4):
    d = start
    while d.weekday() != 6:
        d += timedelta(days=1)
    return [d + timedelta(days=7 * i) for i in range(k)]

hor = next_sundays(FORECAST_DATE, 4)
UGA_ANCHOR = uga[-1]["date"]
print()
print("=" * 78)
print("FRAME")
print("=" * 78)
print(f"forecast_date {FORECAST_DATE} ({FORECAST_DATE.strftime('%A')})")
print(f"DRC anchor    {ANCHOR_DATE} ({ANCHOR_DATE.strftime('%A')})  "
      f"cases {anchor['cases']}  deaths {anchor['deaths']}")
print(f"UGA anchor    {UGA_ANCHOR} cum cases {uga[-1]['cum']}")
for i, h in enumerate(hor, 1):
    print(f"  +{i}  {h} ({h.strftime('%A')})   DRC days_from_anchor={(h-ANCHOR_DATE).days}"
          f"   UGA days_from_anchor={(h-UGA_ANCHOR).days}")

# Uganda quiescence
zero_run = 0
for r in reversed(uga):
    if r["new"] == 0:
        zero_run += 1
    else:
        last_case = r["date"]
        break
print(f"\nUganda: last confirmed case {last_case}; {zero_run} consecutive reported zero days to "
      f"{UGA_ANCHOR}; {(FORECAST_DATE-last_case).days} days from last case to forecast_date; "
      f"dashboard stale by {(FORECAST_DATE-UGA_ANCHOR).days} days")

# ---------------------------------------------------------------- provincial / laboratory blocks
# Every figure below is transcribed from the in-repo qualitative summaries; the INSP situation
# report number is given so each traces to a real source.
#   spread: data/spread-summaries/spread_summary.json (DRC country record + Ituri/North Kivu records)
#   lab   : data/npi-summaries/npi_summary.json entry 5 ("national (DRC)" laboratory testing)
prov_new = {  # reporting day -> {province: new confirmed cases}, INSP sitreps N-109..N-121
    "2026-08-31": {"Ituri": 49, "NorthKivu": 32, "HautUele": 5},                          # N109
    "2026-09-01": {"Ituri": 39, "NorthKivu": 20, "HautUele": 4, "Tshopo": 1},             # N110
    "2026-09-02": {"Ituri": 60, "NorthKivu": 25, "HautUele": 5, "Tshopo": 2},             # N111
    "2026-09-03": {"Ituri": 60, "NorthKivu": 25, "HautUele": 9},                          # N112
    "2026-09-04": {"Ituri": 53, "NorthKivu": 31, "HautUele": 2},                          # N113
    "2026-09-05": {"Ituri": 49, "NorthKivu": 31, "HautUele": 2},                          # N114
    "2026-09-07": {"Ituri": 41, "NorthKivu": 27, "HautUele": 3},                          # N116
    "2026-09-08": {"Ituri": 55, "NorthKivu": 27, "HautUele": 2, "Tshopo": 2},             # N117
    "2026-09-09": {"Ituri": 47, "NorthKivu": 46, "HautUele": 6},                          # N118
    "2026-09-10": {"Ituri": 30, "NorthKivu": 43, "HautUele": 6, "SudUbangi": 1},          # N119
    "2026-09-11": {"Ituri": 33, "NorthKivu": 50, "HautUele": 6, "Tshopo": 1, "BasUele": 1},  # N120
    "2026-09-12": {"Ituri": 44, "NorthKivu": 37, "HautUele": 3, "Tshopo": 3},             # N121
}
death_split = {  # reporting day -> (community post-mortem swab deaths, intra-CTE deaths)
    "2026-08-31": (43, 14), "2026-09-01": (25, 7), "2026-09-02": (24, 9),
    "2026-09-03": (17, 6), "2026-09-04": (30, 9), "2026-09-05": (32, 9),
    "2026-09-07": (31, 10), "2026-09-08": (19, 24), "2026-09-09": (29, 10),
    "2026-09-10": (31, 18), "2026-09-11": (32, 7), "2026-09-12": (28, 10),
}
lab = {  # reporting day -> {province: (samples analysed, positives)}
    "2026-08-31": {"Ituri": (255, 49), "NorthKivu": (224, 32), "HautUele": (18, 5)},
    "2026-09-01": {"Ituri": (347, 39), "NorthKivu": (110, 20), "HautUele": (26, 4)},
    "2026-09-02": {"Ituri": (267, 60), "NorthKivu": (110, 25), "HautUele": (21, 5), "Tshopo": (6, 2)},
    "2026-09-03": {"Ituri": (287, 60), "NorthKivu": (176, 25), "HautUele": (37, 9)},
    "2026-09-04": {"Ituri": (341, 53), "NorthKivu": (189, 31), "HautUele": (37, 2)},
    "2026-09-05": {"Ituri": (292, 49), "NorthKivu": (96, 31), "HautUele": (8, 2)},
    "2026-09-07": {"Ituri": (279, 41), "NorthKivu": (174, 27), "HautUele": (19, 3)},
    "2026-09-08": {"Ituri": (338, 55), "NorthKivu": (137, 27), "HautUele": (3, 2), "Tshopo": (27, 2)},
    "2026-09-09": {"Ituri": (312, 47), "NorthKivu": (139, 46), "HautUele": (21, 6)},
    "2026-09-10": {"Ituri": (294, 30), "NorthKivu": (136, 43), "HautUele": (236, 6)},
}
A = [f"2026-09-{d:02d}" for d in (7, 8, 9, 10, 11, 12)]          # Mon-Sat, anchor week
B = ["2026-08-31"] + [f"2026-09-{d:02d}" for d in (1, 2, 3, 4, 5)]  # Mon-Sat, previous week
# matched weekdays only: keep a day in A iff its counterpart seven days earlier is also reported
from datetime import date as _date
_pair = {a: b for a, b in zip(A, B)}
LA = [d for d in A if d in lab and _pair[d] in lab]
LB = [_pair[d] for d in LA]

print()
print("=" * 78)
print("PROVINCIAL AND LABORATORY DECOMPOSITION  (matched Mon-Sat blocks)")
print("=" * 78)
print(f"  block A = {A[0]}..{A[-1]}   block B = {B[0]}..{B[-1]}")
provs = ["Ituri", "NorthKivu", "HautUele", "Tshopo", "BasUele", "SudUbangi"]
print(f"{'province':<12}{'A cases':>9}{'B cases':>9}{'ratio':>8}{'A share':>9}{'B share':>9}")
totA = sum(sum(prov_new[d].values()) for d in A)
totB = sum(sum(prov_new[d].values()) for d in B)
prov_ratio = {}
for p in provs:
    a = sum(prov_new[d].get(p, 0) for d in A)
    b = sum(prov_new[d].get(p, 0) for d in B)
    prov_ratio[p] = (a, b, a / b if b else None)
    rr = f"{a/b:.3f}" if b else "n/a"
    print(f"{p:<12}{a:>9}{b:>9}{rr:>8}{a/totA:>9.1%}{b/totB if totB else 0:>9.1%}")
print(f"{'TOTAL':<12}{totA:>9}{totB:>9}{totA/totB:>8.3f}")
print(f"  cross-check against the CSV: A={block(inc_c, ANCHOR_DATE, 6):.0f}, "
      f"B={block(inc_c, ANCHOR_DATE-timedelta(days=7), 6):.0f}  "
      f"(mismatch A {totA-block(inc_c,ANCHOR_DATE,6):.0f}, B {totB-block(inc_c,ANCHOR_DATE-timedelta(days=7),6):.0f})")

print()
print(f"laboratory blocks (A has {len(LA)} reported days, B has {len(LB)}):")
print(f"{'province':<12}{'A samp':>8}{'A pos':>7}{'A pos%':>8}{'B samp':>8}{'B pos':>7}{'B pos%':>8}"
      f"{'samp ratio':>12}{'pos ratio':>11}")
labres = {}
for p in ["Ituri", "NorthKivu", "HautUele"]:
    sa = sum(lab[d].get(p, (0, 0))[0] for d in LA); pa = sum(lab[d].get(p, (0, 0))[1] for d in LA)
    sb = sum(lab[d].get(p, (0, 0))[0] for d in LB); pb = sum(lab[d].get(p, (0, 0))[1] for d in LB)
    labres[p] = dict(sa=sa, pa=pa, sb=sb, pb=pb)
    print(f"{p:<12}{sa:>8}{pa:>7}{pa/sa:>8.1%}{sb:>8}{pb:>7}{pb/sb:>8.1%}{sa/sb:>12.3f}{pa/pb:>11.3f}")
# national excluding the 10-Sep Haut-Uele 236-sample anomaly
sa = sum(v[0] for d in LA for v in lab[d].values()); pa = sum(v[1] for d in LA for v in lab[d].values())
sb = sum(v[0] for d in LB for v in lab[d].values()); pb = sum(v[1] for d in LB for v in lab[d].values())
print(f"{'NATIONAL':<12}{sa:>8}{pa:>7}{pa/sa:>8.1%}{sb:>8}{pb:>7}{pb/sb:>8.1%}{sa/sb:>12.3f}{pa/pb:>11.3f}")
sa2 = sa - 236; pa2 = pa - 6
print(f"{'  ex HU 10Sep':<12}{sa2:>8}{pa2:>7}{pa2/sa2:>8.1%}{sb:>8}{pb:>7}{pb/sb:>8.1%}"
      f"{sa2/sb:>12.3f}{pa2/pb:>11.3f}")

comA = sum(death_split[d][0] for d in A); cteA = sum(death_split[d][1] for d in A)
comB = sum(death_split[d][0] for d in B); cteB = sum(death_split[d][1] for d in B)
print()
print(f"death split, matched Mon-Sat blocks:")
print(f"  community post-mortem swab  A {comA}  B {comB}  ratio {comA/comB:.3f}")
print(f"  intra-treatment-centre      A {cteA}  B {cteB}  ratio {cteA/cteB:.3f}")
print(f"  total (vs CSV {block(inc_d, ANCHOR_DATE, 6):.0f} / "
      f"{block(inc_d, ANCHOR_DATE-timedelta(days=6), 6):.0f})  A {comA+cteA}  B {comB+cteB}")

# ---------------------------------------------------------------- write frame
frame = {
    "forecast_date": FORECAST_DATE.isoformat(),
    "drc": {"anchor_date": ANCHOR_DATE.isoformat(), "cum_cases": anchor["cases"],
            "cum_deaths": anchor["deaths"], "cum_recovered": anchor["rec"],
            "weekly_cases": {k.isoformat(): [round(v[0], 1), v[1]] for k, v in wc.items()},
            "weekly_deaths": {k.isoformat(): [round(v[0], 1), v[1]] for k, v in wd.items()},
            "nowcast_running_week": {"week_ending": run_we.isoformat(), "observed_days": nobs,
                                     "cases_obs": run_c_obs, "cases_nowcast": round(now_c, 1),
                                     "deaths_obs": run_d_obs, "deaths_nowcast": round(now_d, 1)},
            "r": {f"{m}_{n}": {"r": round(v[0], 5), "lo": round(v[1], 5), "hi": round(v[2], 5),
                               "Rt": round(v[3], 3)} for (m, n), v in rtab.items()},
            "cori_rt_anchor": {"cases": round(cori_rt(inc_c, fc, ANCHOR_DATE), 3),
                               "deaths": round(cori_rt(inc_d, fd, ANCHOR_DATE), 3)},
            "changepoints": {f"{m}_{n}": v for (m, n), v in cps.items()},
            "rolling7_anchor": {"cases": round(cur_c, 1), "deaths": round(cur_d, 1)},
            "prov_ratio": prov_ratio, "lab": labres,
            "death_split": {"A": [comA, cteA], "B": [comB, cteB]}},
    "uganda": {"anchor_date": UGA_ANCHOR.isoformat(), "cum_cases": uga[-1]["cum"],
               "cum_deaths": 2, "last_confirmed_case": last_case.isoformat(),
               "zero_reported_days": zero_run,
               "days_since_last_case": (FORECAST_DATE - last_case).days},
    "horizons": [{"h": f"+{i}", "date": h.isoformat(),
                  "drc_days_from_anchor": (h - ANCHOR_DATE).days,
                  "uga_days_from_anchor": (h - UGA_ANCHOR).days}
                 for i, h in enumerate(hor, 1)],
}
with open(OUT_JSON, "w") as f:
    json.dump(frame, f, indent=1)
print(f"\nwrote {OUT_JSON}")
