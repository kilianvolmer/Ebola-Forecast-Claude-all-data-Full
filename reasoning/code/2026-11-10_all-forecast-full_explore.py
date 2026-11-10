#!/usr/bin/env python3
"""2026-11-10 combined forecast -- STEP 0: first read of the in-repo DRC series.

Prints the gap/null audit, the daily increments, the anchor-aligned weekly
windows and the death:case ratio.  No forecast value is produced here.

NOTE vs the 2026-11-03 version: the 2026-10-30 deaths value has since been
filled, so cases and deaths share an observation grid again (167 obs each), but
2026-11-02 now carries NO ROW AT ALL, so the 11-01 -> 11-03 interval is a 2-day
exposure interval.  Every series is still handled on its own date index.
"""
import csv, math, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SER = f"{ROOT}/data/processed/DRC_numerical_data_daily.csv"
CUTOFF = dt.date(2026, 11, 10)

rows = list(csv.DictReader(open(SER)))
cases, deaths, rec, iso = {}, {}, {}, {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    if d >= CUTOFF:
        continue
    for col, store in (("national_cumulative_confirmed_cases", cases),
                       ("national_cumulative_confirmed_deaths", deaths),
                       ("national_cumulative_recovered_cases", rec),
                       ("national_suspected_cases_in_isolation", iso)):
        v = r[col].strip()
        if v:
            store[d] = int(v)

print("rows in file:", len(rows))
print("case obs:", len(cases), min(cases), "->", max(cases))
print("death obs:", len(deaths), min(deaths), "->", max(deaths))
anchor = max(max(cases), max(deaths))
print("ANCHOR", anchor, anchor.strftime('%A'),
      "cases", cases.get(anchor), "deaths", deaths.get(anchor),
      "recovered", rec.get(anchor), "susp.isolation", iso.get(anchor))

all_days = [min(cases) + dt.timedelta(i) for i in range((anchor - min(cases)).days + 1)]
present = {dt.date.fromisoformat(r["date"]) for r in rows}
print("\ncalendar days with NO ROW:", [str(d) for d in all_days if d not in present])
print("rows present but NULL cases:",
      [r["date"] for r in rows if dt.date.fromisoformat(r["date"]) <= anchor
       and not r["national_cumulative_confirmed_cases"].strip()])
print("rows present but NULL deaths:",
      [r["date"] for r in rows if dt.date.fromisoformat(r["date"]) <= anchor
       and not r["national_cumulative_confirmed_deaths"].strip()])

for nm, s in (("cases", cases), ("deaths", deaths)):
    ds = sorted(s)
    print(f"\n--- {nm}: last 22 observed intervals ---")
    for a, b in list(zip(ds, ds[1:]))[-22:]:
        n = (b - a).days
        print(f"  {a} -> {b}  {n}d  d={s[b]-s[a]:>5}  per-day {(s[b]-s[a])/n:6.1f}  ({b.strftime('%a')})")

print("\n--- 7-day windows ending on the anchor weekday (%s) ---" % anchor.strftime('%A'))
print(f"{'week ending':<14}{'cases':>8}{'deaths':>8}{'d:c':>8}{'recov':>8}")
wk = []
for i in range(16, 0, -1):
    end = anchor - dt.timedelta(7 * (i - 1)); start = end - dt.timedelta(7)
    if start in cases and end in cases and start in deaths and end in deaths:
        c = cases[end] - cases[start]; d = deaths[end] - deaths[start]
        rr = (rec[end] - rec[start]) if (start in rec and end in rec) else -1
        wk.append((end, c, d))
        print(f"{str(end):<14}{c:>8}{d:>8}{d/c:>8.3f}{rr:>8}")
    else:
        print(f"{str(end):<14}  (incomplete: deaths/cases missing at an endpoint)")

for name, idx in (("cases", 1), ("deaths", 2)):
    for n in (3, 4, 5, 8, 10):
        if len(wk) < n:
            continue
        y = [math.log(w[idx]) for w in wk[-n:]]
        x = list(range(n))
        mx = sum(x) / n; my = sum(y) / n
        sl = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sum((xi - mx) ** 2 for xi in x)
        print(f"{name:<7} {n}-week log slope {100*sl:+7.2f} %/wk   (mean {sum(w[idx] for w in wk[-n:])/n:7.1f})")

print("\n--- day-of-week-neutral per-day rates at the anchor (cases) ---")
for back in (7, 14, 21, 28):
    s0 = anchor - dt.timedelta(back)
    if s0 in cases:
        print(f"  last {back:>2}d: {(cases[anchor]-cases[s0])/back:6.2f} cases/day")
print("--- deaths (own grid; last death obs %s) ---" % max(deaths))
ad = max(deaths)
for back in (7, 14, 21, 28):
    s0 = ad - dt.timedelta(back)
    if s0 in deaths:
        print(f"  last {back:>2}d: {(deaths[ad]-deaths[s0])/back:6.2f} deaths/day")

print("\n--- suspected cases in isolation, last 20 obs ---")
for d in sorted(iso)[-20:]:
    print(" ", d, iso[d])
