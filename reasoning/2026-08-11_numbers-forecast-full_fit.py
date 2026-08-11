#!/usr/bin/env python3
"""
Fit diagnostics for the 2026-08-11 four-week-ahead numbers forecast
(2026 Bundibugyo virus disease outbreak, DR Congo + Uganda).

Reads ONLY in-repo data:
  data/processed/DRC_numerical_data_daily.csv           (INSP mirror, daily cumulative)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance)
  data/spread-summaries/spread_summary.json             (INSP sitrep n082-n085 quoted figures)
  data/processed/uganda/*.csv

Prints, does not write. Feeds 2026-08-11_numbers-forecast-full_model.py.
"""
import csv, json, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
D = lambda s: dt.date.fromisoformat(s)

# ---------------------------------------------------------------- 1. load CSV
raw = {}
with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
    for r in csv.DictReader(f):
        c = r["national_cumulative_confirmed_cases"].strip()
        d = r["national_cumulative_confirmed_deaths"].strip()
        if c and d:
            raw[D(r["date"])] = (int(c), int(d))

# ------------------------------------------- 2. reconcile the last week
# The 2026-08-06 CSV row (cases=5, deaths=53) is a PDF-grid mis-parse: cumulative
# cannot fall from 3,973 to 5.  data/processed/DRC_numerical_data_daily_metadata.json
# shows it came from an INSP fallback on https://insp.cd/sitrep-n084-mvebdb-06-08-2026/.
# The same sitrep is quoted in data/spread-summaries/spread_summary.json (DRC country
# record) as 4,120 / 1,887.  Drop the artefact row, take the quoted INSP values.
DROP = [D("2026-08-06")]
for k in DROP:
    raw.pop(k, None)

# The CSV row labelled 2026-08-08 (4,209 / 1,916 / 828 recovered) is INSP sitrep n085,
# whose *reporting day* is 2026-08-07 (spread_summary.json: "situation report N085 for
# the reporting day of 7 August 2026 records 4,209 cumulative confirmed cases and 1,916
# confirmed deaths ... 89 new confirmed cases"; report_history carries it as
# date_report 2026-08-08 / file_name 2026-08-07_INSP_report.pdf, i.e. published 8 Aug).
# Africa CDC brief 82 "for the reporting date of 7 August 2026" gives the same triplet
# (4,209 / 1,916 / 828 recoveries).  Re-date to the data day.
if D("2026-08-08") in raw:
    raw[D("2026-08-07")] = raw.pop(D("2026-08-08"))

# Fill the two INSP data days the CSV pipeline missed, from the quoted sitreps.
# n083 (data day 5 Aug): 4,053 cases / 1,850 deaths (1,851 in the provincial table).
# n084 (data day 6 Aug): 4,120 cases / 1,887 deaths.
raw.setdefault(D("2026-08-05"), (4053, 1850))
raw.setdefault(D("2026-08-06"), (4120, 1887))

dates = sorted(raw)
ANCHOR = dates[-1]
A_C, A_D = raw[ANCHOR]
print(f"anchor {ANCHOR} ({ANCHOR.strftime('%A')})  cases={A_C}  deaths={A_D}  "
      f"cum CFR={A_D/A_C:.3%}")
print(f"series {dates[0]} -> {dates[-1]}, {len(dates)} report days\n")

# ------------------------------------- 3. daily increments, gaps spread, lump out
# 22 July 2026 provincial-database harmonisation: cumulative jumped +369 cases /
# +236 deaths, of which INSP's own 24-hour notifications were 97 cases / 62 deaths
# (spread_summary.json); WHO quantified the batch component for the week to 26 July
# as 272 cases and 174 deaths (context_summary.json) = exactly 369-97 / 236-62.
LUMP_DAY, LUMP_C, LUMP_D = D("2026-07-22"), 272, 174

daily = {}           # date -> (organic new cases, organic new deaths)
for i in range(1, len(dates)):
    d0, d1 = dates[i - 1], dates[i]
    n = (d1 - d0).days
    dc = raw[d1][0] - raw[d0][0]
    dd = raw[d1][1] - raw[d0][1]
    if d1 == LUMP_DAY:
        dc -= LUMP_C
        dd -= LUMP_D
    for k in range(n):                       # spread multi-day gaps evenly
        daily[d0 + dt.timedelta(days=k + 1)] = (dc / n, dd / n)

def block(end, days):
    """organic new (cases, deaths) over the `days` days ending on `end` inclusive"""
    c = d = 0.0
    for k in range(days):
        day = end - dt.timedelta(days=k)
        if day in daily:
            c += daily[day][0]; d += daily[day][1]
    return c, d

# --------------------------------------------- 4. Sunday week-ending series
print("Sunday week-ending series (reported cumulative; organic new = lump removed)")
print(f"{'week end':12s} {'cum cases':>9s} {'cum deaths':>10s} {'rep new C':>9s} "
      f"{'org new C':>9s} {'ratio':>6s} {'org new D':>9s} {'ratio':>6s} {'D/C':>5s} {'cumCFR':>7s}")
sun, prevC, prevD = [], None, None
d = D("2026-06-21")
while d <= D("2026-08-02"):
    if d in raw:
        cc, dd = raw[d]
        tag = ""
    else:                                     # 28 Jun: no sitrep, linear interpolation
        lo = max(x for x in dates if x < d); hi = min(x for x in dates if x > d)
        w = (d - lo).days / (hi - lo).days
        cc = raw[lo][0] + w * (raw[hi][0] - raw[lo][0])
        dd = raw[lo][1] + w * (raw[hi][1] - raw[lo][1])
        tag = "*"
    oc, od = block(d, 7)
    repc = (cc - prevC) if prevC is not None else float("nan")
    rc = oc / sun[-1][0] if sun else float("nan")
    rd = od / sun[-1][1] if sun else float("nan")
    print(f"{str(d)+tag:12s} {cc:9.1f} {dd:10.1f} {repc:9.1f} {oc:9.1f} {rc:6.3f} "
          f"{od:9.1f} {rd:6.3f} {od/oc:5.2f} {dd/cc:6.1%}")
    sun.append((oc, od)); prevC, prevD = cc, dd
    d += dt.timedelta(days=7)

lr = [math.log(sun[i][0] / sun[i - 1][0]) for i in range(1, len(sun))]
ld = [math.log(sun[i][1] / sun[i - 1][1]) for i in range(1, len(sun))]
sd = lambda v: math.sqrt(sum((x - sum(v) / len(v)) ** 2 for x in v) / (len(v) - 1))
print(f"\nsd(log weekly case ratio) = {sd(lr):.3f}   sd(log weekly death ratio) = {sd(ld):.3f}")

# ------------------------------- 5. anchor-aligned non-overlapping 7-day blocks
print("\nNon-overlapping 7-day blocks ending at the anchor (organic)")
prev = None
for k in range(4, -1, -1):
    end = ANCHOR - dt.timedelta(days=7 * k)
    c, dd = block(end, 7)
    r = f"{c/prev[0]:.3f}/{dd/prev[1]:.3f}" if prev else "   -"
    print(f"  {end - dt.timedelta(days=6)} .. {end}  cases {c:6.1f}  deaths {dd:6.1f}  "
          f"ratio(C/D) {r}   kappa={dd/c:.3f}")
    prev = (c, dd)

# --------------------------------------------- 6. 7-day rolling totals
print("\n7-day rolling organic totals, windows ending:")
d = ANCHOR - dt.timedelta(days=13)
while d <= ANCHOR:
    c, dd = block(d, 7)
    print(f"  {d}  cases {c:6.1f}  deaths {dd:6.1f}")
    d += dt.timedelta(days=1)

# ------------------- 7. count-weighted (Poisson) log-linear fits to the anchor
def poisson_loglin(end, days, idx):
    """weighted least squares of log(count) on day index, weights = count
       (a Poisson-GLM-like fit); returns growth rate per week and fitted weekly level"""
    xs, ys, ws = [], [], []
    for k in range(days):
        day = end - dt.timedelta(days=k)
        if day not in daily:
            continue
        v = daily[day][idx]
        if v <= 0:
            continue
        xs.append(-k); ys.append(math.log(v)); ws.append(v)
    W = sum(ws)
    mx = sum(w * x for w, x in zip(ws, xs)) / W
    my = sum(w * y for w, y in zip(ws, ys)) / W
    sxx = sum(w * (x - mx) ** 2 for w, x in zip(ws, xs))
    sxy = sum(w * (x - mx) * (y - my) for w, x, y in zip(ws, xs, ys))
    b = sxy / sxx
    a = my - b * mx
    return b * 7, 7 * math.exp(a)            # r/week, fitted daily level x7

print("\nCount-weighted log-linear fits of the daily organic notification rate")
print(f"{'window':>7s} {'cases r/wk':>10s} {'x/wk':>6s} {'level C/wk':>10s} "
      f"{'deaths r/wk':>11s} {'x/wk':>6s} {'level D/wk':>10s}")
for w in (7, 10, 14, 21, 28):
    rc, lc = poisson_loglin(ANCHOR, w, 0)
    rd_, ld_ = poisson_loglin(ANCHOR, w, 1)
    print(f"{w:5d} d {rc:10.3f} {math.exp(rc):6.3f} {lc:10.1f} "
          f"{rd_:11.3f} {math.exp(rd_):6.3f} {ld_:10.1f}")

# ---------------------------------------------------- 8. kappa (deaths / cases)
print("\nMarginal organic deaths per notified case, trailing windows to the anchor")
for w in (14, 21, 28, 35):
    c, dd = block(ANCHOR, w)
    print(f"  {w:2d} d: kappa = {dd:7.1f} / {c:7.1f} = {dd/c:.3f}")
c14, d14 = block(ANCHOR, 14)
cprev, _ = block(ANCHOR - dt.timedelta(days=14), 14)
print(f"  lagged (deaths last 14 d / cases prior 14 d) = {d14:.1f}/{cprev:.1f} = {d14/cprev:.3f}")

# --------------------------------------------------- 9. day-of-week multipliers
print("\nDay-of-week multipliers, organic notified cases, last 35 days")
tot = {i: [0.0, 0] for i in range(7)}
for k in range(35):
    day = ANCHOR - dt.timedelta(days=k)
    if day in daily:
        tot[day.weekday()][0] += daily[day][0]; tot[day.weekday()][1] += 1
gm = sum(v[0] for v in tot.values()) / sum(v[1] for v in tot.values())
for i, nm in enumerate("Mon Tue Wed Thu Fri Sat Sun".split()):
    m = (tot[i][0] / tot[i][1]) / gm if tot[i][1] else float("nan")
    print(f"  {nm} {m:.3f}  (n={tot[i][1]})")

# ------------------------------------------------------------ 10. horizons
print("\nHorizons (Sunday week-endings on/after forecast_date 2026-08-11)")
FC = D("2026-08-11")
h, d = [], FC
while d.weekday() != 6:
    d += dt.timedelta(days=1)
prev = ANCHOR
for i in range(4):
    h.append((f"+{i+1}", d, (d - ANCHOR).days, (d - prev).days))
    prev = d; d += dt.timedelta(days=7)
for tag, hd, dfa, blk in h:
    print(f"  {tag}  {hd} ({hd.strftime('%A')})  days_from_anchor={dfa:2d}  block={blk} d")

# ------------------------------------------------------------ 11. Uganda
print("\nUganda")
with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv")) as f:
    ug = list(csv.DictReader(f))
last = [r for r in ug if int(r["new_confirmed_cases"]) > 0][-1]
print(f"  case series {ug[0]['date']} -> {ug[-1]['date']}, cumulative "
      f"{ug[-1]['cumulative_confirmed_cases']}, last new case {last['date']}")
with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv")) as f:
    rows = list(csv.DictReader(f))
r = rows[-1]
print(f"  snapshot {r['date']}: cases={r['cumulative_confirmed_cases']} deaths={r['cumulative_deaths']} "
      f"active_contacts={r['active_contacts_under_follow_up']} "
      f"completed_21d={r['contacts_completed_21_day_follow_up']}/{r['contacts_listed_all_time']} "
      f"tested={r['total_persons_tested']}")
zero_weeks = (D("2026-08-07") - D(last["date"])).days / 7
print(f"  weeks with zero new confirmed cases to 2026-08-07: {zero_weeks:.1f}")
