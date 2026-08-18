#!/usr/bin/env python3
"""
Turning-point / regime-change analysis for the 2026 Bundibugyo virus disease outbreak.
forecast_date = 2026-08-18.

EVERY outbreak figure used here traces to an in-repo file:
  - data/processed/DRC_numerical_data_daily.csv            (INSP sitrep GitHub mirror, INRB-UMIE/BDBV2026-Data
                                                            + INSP-PDF fallback rows for 12-15 Aug)
  - data/processed/DRC_numerical_data_daily_metadata.json  (provenance; exposes the bad 2026-08-06 row and the
                                                            column mis-assignment on the 12-14 Aug fallback rows)
  - data/spread-summaries/spread_summary.json              (data-dated INSP sitrep N.082-093 and Africa CDC
                                                            executive brief 79-85 national totals)
  - data/web_research/other_findings_summary.json          (DRC Ministry of Communication 28-Jul situation point;
                                                            WHO record-week 579 cases / 304 deaths via AP 17 Aug)
  - data/processed/uganda/numerical_data_uganda_cases.csv  (Uganda MoH dashboard)

Methods taken from the web (URLs + access dates in the reasoning .md):
  - Wallinga & Lipsitch 2007, Proc R Soc B 274(1609):599-604  ->  R = (1 + r/b)^a, gamma generation interval
  - Nash et al. 2024, Lancet Infect Dis 24(12):e762-e773      ->  serial interval 15.4 d, onset-to-death 9.3 d
  - Parag & Donnelly 2022, PLoS Comput Biol 18(4):e1010004    ->  upward (resurgence) R-changes are 5-10x slower
                                                                  to detect than downward ones
  - Chow-type single-changepoint scan: piecewise log-linear fit + F test on the SSE reduction
"""
import csv, json, math, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
D = dt.date.fromisoformat

# ------------------------------------------------------------------ 1. load & repair
def load_csv():
    out = []
    with open(f"{ROOT}/data/processed/DRC_numerical_data_daily.csv") as fh:
        for r in csv.DictReader(fh):
            c = r["national_cumulative_confirmed_cases"]
            d = r["national_cumulative_confirmed_deaths"]
            rec = r["national_cumulative_recovered_cases"]
            out.append((D(r["date"]),
                        int(c) if c else None,
                        int(d) if d else None,
                        int(rec) if rec else None))
    return out

raw = load_csv()

# (a) The row labelled 2026-08-06 (5 cases / 53 deaths / 3 recovered) is a mis-scrape from the INSP-PDF
#     fallback (metadata insp_gap_fallbacks, post_url sitrep-n084-mvebdb-06-08-2026): a cumulative count
#     cannot fall from 3,973 to 5.  It is the "new in 24 h" panel.  Dropped.
# (b) The row labelled 2026-08-05 carries only suspected-cases-under-investigation.  No case/death data.
BAD_ROWS = {D("2026-08-06"), D("2026-08-05")}

# (c) The row labelled 2026-08-08 carries 4,209 / 1,916 == INSP sitrep N.085 for the *reporting day of
#     7 August 2026* (spread_summary.json; Africa CDC brief 82, same reporting date).  Confirmed by the
#     arithmetic 4,209 - 3,973 = 236 = 80 (5 Aug) + 67 (6 Aug) + 89 (7 Aug).  Re-dated to 2026-08-07.
#     All later rows (09-15 Aug) carry TRUE data dates - verified figure-by-figure against
#     spread_summary.json (INSP N.087-N.093 / Africa CDC 84-85).  Only this one row is publication-dated.
REDATE = {D("2026-08-08"): D("2026-08-07")}

# (d) On the INSP-PDF fallback rows for 12, 13 and 14 August the grid scraper swapped the death and
#     recovery indicators: it reports deaths 634/749/777 and "recovered" 2,184/2,214/2,272.  The second
#     triple is the death series (2,128 on 11 Aug -> 2,325 on 15 Aug, both from unambiguous sources) and
#     is exactly what INSP N.090/091/092 publish (spread_summary.json).  Deaths corrected; the true
#     recovery values for those three days are unrecoverable and are not used.
DEATH_FIX = {D("2026-08-12"): 2184, D("2026-08-13"): 2214, D("2026-08-14"): 2272}

series = {}
for d0, c, dd, rec in raw:
    if d0 in BAD_ROWS:
        continue
    d0 = REDATE.get(d0, d0)
    if d0 in DEATH_FIX:
        dd = DEATH_FIX[d0]
    if c is not None or dd is not None:
        series[d0] = (c, dd)

# (e) Fills for data days absent from the processed CSV, every one from an in-repo qualitative extraction
#     of the same authoritative sitrep (data/spread-summaries/spread_summary.json, DRC country record):
FILLS = {
    D("2026-07-28"): (3442, 1521),   # DRC Ministry of Communication & Media situation point (other_findings)
    D("2026-08-05"): (4053, 1850),   # INSP N.083 / Africa CDC brief 80, reporting day 5 Aug
    D("2026-08-06"): (4120, 1887),   # INSP N.084 / Africa CDC brief 81, reporting day 6 Aug
    D("2026-08-08"): (4294, 1960),   # INSP N.086 / Africa CDC brief 83, reporting day 8 Aug
}
for k, v in FILLS.items():
    series.setdefault(k, v)

days = sorted(series)
ANCHOR = days[-1]

# ------------------------------------------------------------------ 2. daily increments (gaps spread evenly)
def daily(idx):
    """idx 0 = cases, 1 = deaths.  Returns {date: new_on_that_day} with gap increments spread evenly."""
    pts = [(d, series[d][idx]) for d in days if series[d][idx] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1 - d0).days
        per = (v1 - v0) / n
        for k in range(1, n + 1):
            out[d0 + dt.timedelta(days=k)] = per
    return out

cases_d_raw = daily(0)
deaths_d_raw = daily(1)

# ------------------------------------------------------------------ 3. harmonisation-excess allocations
# INSP integrated the harmonised Ituri + North Kivu provincial databases on 22 July 2026 and footnoted that
# the increase "does not reflect only the notifications of the last 24 hours" (context_summary.json).
# Raw 22 Jul increment: +369 cases / +236 deaths.  Neighbour mean of 20, 21, 23, 24 Jul: 70.8 / 37.8.
HARM = D("2026-07-22")

def neighbour_mean(dd, d0):
    ns = [d0 - dt.timedelta(days=2), d0 - dt.timedelta(days=1),
          d0 + dt.timedelta(days=1), d0 + dt.timedelta(days=2)]
    v = [dd[n] for n in ns if n in dd]
    return sum(v) / len(v)

def allocate(dd, mode):
    out = dict(dd)
    if HARM not in out:
        return out
    nm = neighbour_mean(dd, HARM)
    excess = out[HARM] - nm
    if mode == "A":                       # excess removed
        out[HARM] = nm
    elif mode == "B":                     # excess spread back over the 4 weeks ending 19 Jul
        out[HARM] = nm
        win = [d for d in out if D("2026-06-22") <= d <= D("2026-07-19")]
        tot = sum(out[d] for d in win)
        for d in win:
            out[d] += excess * out[d] / tot
    return out                             # mode "C" = raw

ALLOC = {}
for m in ("A", "B", "C"):
    ALLOC[m] = (allocate(cases_d_raw, m), allocate(deaths_d_raw, m))

WEIGHT = {"A": 0.45, "B": 0.40, "C": 0.15}

# ------------------------------------------------------------------ 4. weekly incidence, week ending Sunday
def week_end(d0):
    return d0 + dt.timedelta(days=(6 - d0.weekday()) % 7)

def weekly(dd):
    w = {}
    for d0, v in dd.items():
        w.setdefault(week_end(d0), [0.0, 0])
        w[week_end(d0)][0] += v
        w[week_end(d0)][1] += 1
    return {k: (round(v[0], 1), v[1]) for k, v in sorted(w.items())}

print("=" * 92)
print("1. RECONSTRUCTED SERIES")
print("=" * 92)
print(f"reporting days: {len(days)}   first {days[0]}   ANCHOR {ANCHOR}  "
      f"cases {series[ANCHOR][0]}  deaths {series[ANCHOR][1]}")
gaps = [(a, b, (b - a).days) for a, b in zip(days, days[1:]) if (b - a).days > 1]
print("gaps (interpolated):", ", ".join(f"{a}->{b} ({n}d)" for a, b, n in gaps))

print()
print("Published daily increments, data-dated (allocation A), last 28 days:")
for d0 in sorted(ALLOC["A"][0]):
    if d0 >= ANCHOR - dt.timedelta(days=27):
        print(f"   {d0} {d0.strftime('%a')}  cases {ALLOC['A'][0][d0]:6.1f}   deaths {ALLOC['A'][1][d0]:6.1f}")

print()
print("=" * 92)
print("2. WEEKLY INCIDENCE (week ending Sunday) AND WEEK-OVER-WEEK RATIOS")
print("=" * 92)
for metric, i in (("CASES", 0), ("DEATHS", 1)):
    print(f"\n-- {metric} --")
    hdr = f"{'week ending':<13}"
    for m in ("A", "B", "C"):
        hdr += f"{m:>9} {'/day':>7} {'WoW':>6}"
    print(hdr + f"{'days':>6}")
    wks = {m: weekly(ALLOC[m][i]) for m in ("A", "B", "C")}
    keys = sorted(wks["A"])
    for j, k in enumerate(keys):
        if k < D("2026-06-21"):
            continue
        line = f"{str(k):<13}"
        ndays = wks["A"][k][1]
        for m in ("A", "B", "C"):
            tot, n = wks[m][k]
            rate = tot / n
            if j > 0 and keys[j - 1] in wks[m]:
                pt, pn = wks[m][keys[j - 1]]
                wow = rate / (pt / pn)
            else:
                wow = float("nan")
            line += f"{tot:>9.1f} {rate:>7.1f} {wow:>6.3f}"
        print(line + f"{ndays:>6}")

# ------------------------------------------------------------------ 5. log-linear growth rate r
def loglin(dd, end, ndays):
    xs, ys = [], []
    for k in range(ndays):
        d0 = end - dt.timedelta(days=ndays - 1 - k)
        v = dd.get(d0)
        if v is not None and v > 0:
            xs.append(float(k)); ys.append(math.log(v))
    n = len(xs)
    if n < 4:
        return None
    mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    sse = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    se = math.sqrt(sse / (n - 2) / sxx)
    return b, b - 1.96 * se, b + 1.96 * se, n

def rt_proxy(r, mean, sd):
    a = (mean / sd) ** 2
    b = mean / sd ** 2
    base = 1 + r / b
    return base ** a if base > 0 else float("nan")

print()
print("=" * 92)
print("3. LOG-LINEAR GROWTH RATE r, DOUBLING TIME, Rt PROXY (Wallinga-Lipsitch)")
print("=" * 92)
GI = [(14.0, 9.0), (15.4, 9.3), (12.0, 5.2)]
for metric, i in (("cases", 0), ("deaths", 1)):
    print(f"\n-- {metric} (window ends at anchor {ANCHOR}) --")
    print(f"{'win':>4} {'alloc':>6} {'r/day':>9} {'95% CI':>21} {'Td(d)':>9}   Rt(14/9) Rt(15.4/9.3) Rt(12/5.2)")
    for w in (10, 14, 21, 28, 35):
        for m in ("A", "B", "C"):
            res = loglin(ALLOC[m][i], ANCHOR, w)
            if res is None:
                continue
            r, lo, hi, n = res
            td = math.log(2) / r if abs(r) > 1e-9 else float("inf")
            rts = "  ".join(f"{rt_proxy(r, *g):8.2f}" for g in GI)
            print(f"{w:>4} {m:>6} {r:>+9.4f} [{lo:>+8.4f},{hi:>+8.4f}] {td:>9.1f}   {rts}")
        print()

# CI on Rt for the headline window
for w in (14, 21):
    res = loglin(ALLOC["A"][0], ANCHOR, w)
    r, lo, hi, n = res
    print(f"cases {w}d alloc A: Rt(15.4/9.3) = {rt_proxy(r,15.4,9.3):.2f} "
          f"[{rt_proxy(lo,15.4,9.3):.2f}, {rt_proxy(hi,15.4,9.3):.2f}]")

# ------------------------------------------------------------------ 6. changepoint scan
def changepoint(dd, end, ndays, minseg=5):
    pts = []
    for k in range(ndays):
        d0 = end - dt.timedelta(days=ndays - 1 - k)
        v = dd.get(d0)
        if v is not None and v > 0:
            pts.append((float(k), math.log(v), d0))
    n = len(pts)
    if n < 2 * minseg + 2:
        return None

    def fit(sub):
        m = len(sub)
        mx = sum(p[0] for p in sub) / m; my = sum(p[1] for p in sub) / m
        sxx = sum((p[0] - mx) ** 2 for p in sub)
        if sxx == 0:
            return 0.0, sum((p[1] - my) ** 2 for p in sub)
        b = sum((p[0] - mx) * (p[1] - my) for p in sub) / sxx
        a = my - b * mx
        return b, sum((p[1] - (a + b * p[0])) ** 2 for p in sub)

    b0, sse0 = fit(pts)
    best = None
    for s in range(minseg, n - minseg):
        b1, e1 = fit(pts[:s]); b2, e2 = fit(pts[s:])
        sse = e1 + e2
        if best is None or sse < best[0]:
            best = (sse, pts[s][2], b1, b2)
    sse, brk, b1, b2 = best
    df2 = n - 4
    F = ((sse0 - sse) / 2) / (sse / df2) if sse > 0 and df2 > 0 else float("nan")
    return b0, brk, b1, b2, F, n

print()
print("=" * 92)
print("4. SINGLE-CHANGEPOINT SCAN (piecewise log-linear, Chow-type F test)")
print("=" * 92)
print(f"{'metric':>7} {'alloc':>6} {'win':>4} {'r_single':>10} {'break':>12} {'r_before':>10} {'r_after':>10} {'F':>7} {'n':>4}")
for metric, i in (("cases", 0), ("deaths", 1)):
    for m in ("A", "B", "C"):
        for w in (21, 28, 35, 42, 49):
            res = changepoint(ALLOC[m][i], ANCHOR, w)
            if res is None:
                continue
            b0, brk, b1, b2, F, n = res
            print(f"{metric:>7} {m:>6} {w:>4} {b0:>+10.4f} {str(brk):>12} {b1:>+10.4f} {b2:>+10.4f} {F:>7.2f} {n:>4}")
    print()

# ------------------------------------------------------------------ 7. day-of-week effect
print("=" * 92)
print("5. DAY-OF-WEEK EFFECT (cases, allocation A, from 2026-07-13; ratio to 7-day centred mean)")
print("=" * 92)
dd = ALLOC["A"][0]
ks = sorted(k for k in dd if k >= D("2026-07-13"))
dow = {}
for k in ks:
    win = [dd[k + dt.timedelta(days=j)] for j in range(-3, 4) if (k + dt.timedelta(days=j)) in dd]
    if len(win) == 7:
        dow.setdefault(k.weekday(), []).append(dd[k] / (sum(win) / 7))
for w in range(7):
    if w in dow:
        print(f"   {['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][w]}  n={len(dow[w]):2d}  ratio {sum(dow[w])/len(dow[w]):.3f}")

# ------------------------------------------------------------------ 8. ratios that matter for the classifier
print()
print("=" * 92)
print("6. ANCHOR-REGIME SUMMARY")
print("=" * 92)
for metric, i in (("cases", 0), ("deaths", 1)):
    d = ALLOC["A"][i]
    def mean_over(a, b):
        v = [d[k] for k in d if a <= k <= b]
        return sum(v) / len(v), len(v)
    m1, n1 = mean_over(D("2026-08-10"), ANCHOR)          # partial current week
    m2, n2 = mean_over(D("2026-08-03"), D("2026-08-09"))  # week ending 9 Aug
    m3, n3 = mean_over(D("2026-07-27"), D("2026-08-02"))  # week ending 2 Aug
    m4, n4 = mean_over(D("2026-07-20"), D("2026-07-26"))  # week ending 26 Jul
    print(f"\n-- {metric} --")
    print(f"   wk end 26 Jul  {m4:6.1f}/day (n={n4})")
    print(f"   wk end  2 Aug  {m3:6.1f}/day (n={n3})   WoW {m3/m4:.3f}")
    print(f"   wk end  9 Aug  {m2:6.1f}/day (n={n2})   WoW {m2/m3:.3f}")
    print(f"   10-15 Aug      {m1:6.1f}/day (n={n1})   WoW {m1/m2:.3f}  <- partial, 6 of 7 days")
    print(f"   14-day mean    {sum(d[k] for k in d if k > ANCHOR-dt.timedelta(days=14))/14:6.1f}/day")

# Uganda
print()
print("=" * 92)
print("7. UGANDA")
print("=" * 92)
ug = list(csv.DictReader(open(f"{ROOT}/data/processed/uganda/numerical_data_uganda_cases.csv")))
last = ug[-1]
zeros = 0
for r in reversed(ug):
    if int(r["new_confirmed_cases"]) == 0:
        zeros += 1
    else:
        break
print(f"   anchor {last['date']}  cumulative {last['cumulative_confirmed_cases']}  "
      f"consecutive reported zero-incidence days: {zeros}")
lastcase = D("2026-06-21")
fc = D("2026-08-18")
print(f"   last confirmed case {lastcase}; {(fc-lastcase).days} days to forecast_date {fc}")
T = zeros / 7.0
print(f"   Jeffreys Poisson weekly rate with 0 events in {T:.2f} weeks: 0.5/T = {0.5/T:.4f}/week "
      f"-> P(>=1 in a week) = {1-math.exp(-0.5/T):.4f}; rule-of-three 95% UB = {3.0/T/7*7:.3f}/week")

# ------------------------------------------------------------------ 9. horizons
print()
print("=" * 92)
print("8. HORIZONS")
print("=" * 92)
FC = D("2026-08-18")
h = []
d0 = FC
while d0.weekday() != 6:
    d0 += dt.timedelta(days=1)
for k in range(4):
    hd = d0 + dt.timedelta(days=7 * k)
    h.append(hd)
    print(f"   +{k+1}  {hd} ({hd.strftime('%A')})   DRC days_from_anchor={(hd-ANCHOR).days}   "
          f"Uganda days_from_anchor={(hd-D('2026-07-28')).days}")
json.dump({"anchor": str(ANCHOR), "horizons": [str(x) for x in h]},
          open(f"{ROOT}/reasoning/2026-08-18_turning-point-forecast-full_frame.json", "w"), indent=1)
