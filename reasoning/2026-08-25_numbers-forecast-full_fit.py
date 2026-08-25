"""
2026-08-25 numbers forecast -- evidence assembly and growth/CFR diagnostics.

Rebuilds the DRC confirmed-case / confirmed-death daily cumulative series from
  data/processed/DRC_numerical_data_daily.csv
with repairs sourced *in-repo* from
  data/processed/DRC_numerical_data_daily_metadata.json  (insp_fallback / insp_gap_fallbacks)
  data/spread-summaries/spread_summary.json              (INSP sitreps quoted verbatim, n.077-n.100)
then prints the diagnostics used in reasoning/2026-08-25_numbers-forecast-full.md.
No web figures. No remembered numbers.
"""
import csv, json, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
D = dt.date.fromisoformat

# ---------------------------------------------------------------- raw CSV ----
raw = {}
with open(ROOT / "data/processed/DRC_numerical_data_daily.csv") as f:
    for row in csv.DictReader(f):
        d = D(row["date"])
        def g(k):
            v = row[k].strip()
            return int(v) if v else None
        raw[d] = dict(
            cases=g("national_cumulative_confirmed_cases"),
            deaths=g("national_cumulative_confirmed_deaths"),
            rec=g("national_cumulative_recovered_cases"),
        )

# ------------------------------------------------------------- repairs -------
# Each repair is justified in the write-up; value + in-repo source recorded here.
REPAIRS = {
    # date          cases  deaths   source (INSP sitrep no., quoted in spread_summary.json)
    D("2026-08-05"): (4053, 1850, "n083 (insp_gap_fallbacks only parsed col. 'under investigation')"),
    D("2026-08-06"): (4120, 1887, "n084 (grid mis-parse gave 5/53/3)"),
    D("2026-08-07"): (4209, 1916, "n085 - CSV mis-dates this row to 08-08"),
    D("2026-08-08"): (4294, 1960, "n086 - data day absent from CSV"),
    D("2026-08-12"): (4665, 2184, "n090 - deaths/recovered transposed in CSV"),
    D("2026-08-13"): (4727, 2214, "n091 - idem"),
    D("2026-08-14"): (4843, 2272, "n092 - idem"),
    D("2026-08-16"): (5021, 2378, "n094 - deaths blank in CSV; WHO ESR14 + AfricaCDC 91 concur"),
    D("2026-08-18"): (5208, 2476, "n096 - deaths landed in the 'recovered' column"),
    D("2026-08-21"): (5458, 2606, "n099 - cases/deaths landed in the wrong columns"),
    D("2026-08-22"): (5514, 2642, "n100 - CSV carries only 2642 (deaths) + 1200 (recovered); cases 5514 from sitrep"),
}
# The CSV row dated 2026-08-08 is really the 2026-08-07 report; drop it, the
# repair table supplies both days.
series = {}
for d, v in raw.items():
    if d == D("2026-08-08"):
        continue
    if v["cases"] is not None and v["deaths"] is not None and d not in REPAIRS:
        series[d] = (v["cases"], v["deaths"])
for d, (c, k, _s) in REPAIRS.items():
    series[d] = (c, k)

days = sorted(series)
print(f"reconciled report-days: {len(days)}  {days[0]} .. {days[-1]}")

# monotonicity check
bad = [(a, b) for a, b in zip(days, days[1:])
       if series[b][0] < series[a][0] or series[b][1] < series[a][1]]
print("non-monotone pairs:", bad if bad else "none")

# --------------------------------------------- daily new, gaps spread --------
# Build a day-indexed 'new' array; multi-day gaps are spread evenly.
first, last = days[0], days[-1]
newC, newD = {}, {}
for a, b in zip(days, days[1:]):
    n = (b - a).days
    dc = (series[b][0] - series[a][0]) / n
    dk = (series[b][1] - series[a][1]) / n
    for i in range(n):
        day = a + dt.timedelta(days=i + 1)
        newC[day] = dc
        newD[day] = dk

# ------------------------------------------- 22 July harmonisation lump ------
# context_summary.json: cumulative cases 2536->2905 and deaths 1033->1269 in one
# day, INSP footnoting integration of harmonised provincial databases; WHO
# quantified the batch component as 272 cases / 174 deaths (= 369-97, 236-62).
LUMP_DAY, LUMP_C, LUMP_D = D("2026-07-22"), 272, 174
orgC = dict(newC); orgD = dict(newD)
orgC[LUMP_DAY] -= LUMP_C
orgD[LUMP_DAY] -= LUMP_D

def blocktot(end, n, src):
    return sum(src[end - dt.timedelta(days=i)] for i in range(n))

ANCHOR = last
print(f"\nANCHOR {ANCHOR} ({ANCHOR.strftime('%A')}): "
      f"{series[ANCHOR][0]} cases / {series[ANCHOR][1]} deaths  "
      f"cum CFR {series[ANCHOR][1]/series[ANCHOR][0]:.4f}")

# ------------------------------------------------- Sunday week-endings -------
print("\n--- Sunday week-ending series (reported and organic) ---")
sun = [d for d in sorted(set(list(newC))) if d.weekday() == 6]
prev = None
for s in sun:
    if s < D("2026-06-14"):
        continue
    if prev is None:
        prev = s; continue
    rc = sum(newC[prev + dt.timedelta(days=i+1)] for i in range((s-prev).days))
    rd = sum(newD[prev + dt.timedelta(days=i+1)] for i in range((s-prev).days))
    oc = sum(orgC[prev + dt.timedelta(days=i+1)] for i in range((s-prev).days))
    od = sum(orgD[prev + dt.timedelta(days=i+1)] for i in range((s-prev).days))
    print(f"  week ending {s}  reported C {rc:7.1f}  D {rd:6.1f} | organic C {oc:7.1f} D {od:6.1f} "
          f"| kappa {od/oc:.3f}")
    prev = s
# partial current week
part_days = (ANCHOR - prev).days
pc = sum(newC[prev + dt.timedelta(days=i+1)] for i in range(part_days))
pd_ = sum(newD[prev + dt.timedelta(days=i+1)] for i in range(part_days))
print(f"  partial week {prev}..{ANCHOR} ({part_days} d): C {pc:.0f} D {pd_:.0f} "
      f"-> 7-day equivalent C {pc*7/part_days:.0f} D {pd_*7/part_days:.0f}")

# -------------------------------------- anchor-aligned 7-day blocks ----------
print("\n--- anchor-aligned non-overlapping 7-day blocks (organic) ---")
ends = [ANCHOR - dt.timedelta(days=7*k) for k in range(8)][::-1]
prevc = prevd = None
for e in ends:
    if e - dt.timedelta(days=6) < first + dt.timedelta(days=1):
        continue
    c = blocktot(e, 7, orgC); k = blocktot(e, 7, orgD)
    rc = blocktot(e, 7, newC)
    rr = f"{c/prevc:.3f}" if prevc else "  -  "
    dr = f"{k/prevd:.3f}" if prevd else "  -  "
    print(f"  block ending {e}: organic C {c:7.1f} (reported {rc:7.1f})  D {k:6.1f}  "
          f"ratio C {rr} D {dr}  kappa {k/c:.3f}")
    prevc, prevd = c, k

# -------------------------------------------- rolling 7-day windows ----------
print("\n--- rolling 7-day organic totals, windows ending 26 Jul .. anchor ---")
w = D("2026-07-26")
rc_list, rd_list = [], []
while w <= ANCHOR:
    rc_list.append(blocktot(w, 7, orgC)); rd_list.append(blocktot(w, 7, orgD)); w += dt.timedelta(days=1)
print("  cases :", " ".join(f"{v:.0f}" for v in rc_list))
print("  deaths:", " ".join(f"{v:.0f}" for v in rd_list))
print(f"  peak cases {max(rc_list):.0f} at "
      f"{D('2026-07-26')+dt.timedelta(days=rc_list.index(max(rc_list)))}; "
      f"anchor window {rc_list[-1]:.0f}")
print(f"  peak deaths {max(rd_list):.0f} at "
      f"{D('2026-07-26')+dt.timedelta(days=rd_list.index(max(rd_list)))}; "
      f"anchor window {rd_list[-1]:.0f}")

# ----------------------------------------------- day-of-week multipliers -----
print("\n--- day-of-week multipliers (organic new cases, last 35 d to anchor) ---")
win = [ANCHOR - dt.timedelta(days=i) for i in range(35)]
mean = sum(orgC[d] for d in win) / 35
dow = {}
for d in win:
    dow.setdefault(d.weekday(), []).append(orgC[d] / mean)
names = "Mon Tue Wed Thu Fri Sat Sun".split()
mult = {k: sum(v)/len(v) for k, v in dow.items()}
print("  " + "  ".join(f"{names[k]} {mult[k]:.3f}" for k in range(7)))

# ------------------------------------------------------ log-linear fits ------
def loglinfit(src, ndays, adjust):
    xs, ys = [], []
    for i in range(ndays):
        d = ANCHOR - dt.timedelta(days=i)
        v = src[d]
        if adjust:
            v = v / mult[d.weekday()]
        if v <= 0:
            continue
        xs.append(-i / 7.0); ys.append(math.log(v))
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    b = sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / sum((x-mx)**2 for x in xs)
    a = my - b*mx
    return b, math.exp(a)*7.0   # r per week, fitted level per week at anchor

print("\n--- log-linear fits of the daily organic notification rate (to anchor) ---")
print("  window |  cases r/wk raw  DOWadj  level(adj)/wk |  deaths r/wk raw  level/wk")
for nd in (7, 10, 14, 21, 28):
    rcr, lcr = loglinfit(orgC, nd, False)
    rca, lca = loglinfit(orgC, nd, True)
    rdr, ldr = loglinfit(orgD, nd, False)
    print(f"   {nd:2d} d  |    {rcr:+.3f}       {rca:+.3f}   {lca:6.0f}        |    {rdr:+.3f}      {ldr:6.0f}")

# --------------------------------------------- generalized growth model ------
print("\n--- generalized-growth p = d log(I) / d log(C)  (Viboud/Chowell 2016) ---")
for nd in (14, 21, 28, 42, 60, 90):
    xs, ys = [], []
    for i in range(nd):
        d = ANCHOR - dt.timedelta(days=i)
        if d not in orgC or orgC[d] <= 0:
            continue
        cum = series[max(x for x in days if x <= d)][0]
        xs.append(math.log(cum)); ys.append(math.log(orgC[d]))
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    p = sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / sum((x-mx)**2 for x in xs)
    print(f"  {nd:3d} d window: p = {p:.2f}")

# --------------------------------------------------------------- kappa -------
print("\n--- marginal deaths per notified case (organic) ---")
for nd in (7, 14, 21, 28, 35):
    c = blocktot(ANCHOR, nd, orgC); k = blocktot(ANCHOR, nd, orgD)
    print(f"  trailing {nd:2d} d: kappa = {k/c:.3f}   (C {c:.0f}, D {k:.0f})")
c14 = blocktot(ANCHOR, 14, orgC); c14p = blocktot(ANCHOR - dt.timedelta(days=14), 14, orgC)
d14 = blocktot(ANCHOR, 14, orgD)
print(f"  lagged (deaths last 14 d / cases prior 14 d): {d14/c14p:.3f}")

# --------------------------------------------------- weekly log ratios -------
print("\n--- sd of log weekly ratios (Sunday weeks, organic) ---")
rat = []
prev = None
for s in sun:
    if s < D("2026-06-14"):
        continue
    if prev is None:
        prev = s; continue
    oc = sum(orgC[prev + dt.timedelta(days=i+1)] for i in range((s-prev).days))
    rat.append(oc); prev = s
lr = [math.log(b/a) for a, b in zip(rat, rat[1:])]
m = sum(lr)/len(lr)
print("  case log-ratios:", " ".join(f"{v:+.3f}" for v in lr))
print(f"  sd = {math.sqrt(sum((v-m)**2 for v in lr)/(len(lr)-1)):.3f}")

# --------------------------------------------------------------- horizons ----
FDATE = D("2026-08-25")
h = FDATE
hs = []
while len(hs) < 4:
    if h.weekday() == 6 and h >= FDATE:
        hs.append(h)
    h += dt.timedelta(days=1)
print("\n--- horizons ---")
for i, hd in enumerate(hs, 1):
    print(f"  +{i}  {hd}  {hd.strftime('%A')}  days_from_DRC_anchor {(hd-ANCHOR).days}"
          f"  days_from_UGA_anchor {(hd-D('2026-07-28')).days}")

json.dump({"anchor": str(ANCHOR), "cases": series[ANCHOR][0], "deaths": series[ANCHOR][1],
           "horizons": [str(x) for x in hs],
           "dow": {names[k]: round(mult[k], 4) for k in range(7)}},
          open(ROOT / "reasoning/2026-08-25_numbers-forecast-full_frame.json", "w"), indent=1)
