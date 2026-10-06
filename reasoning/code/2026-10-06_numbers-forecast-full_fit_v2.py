"""Trend diagnostics for the 2026-10-06 DRC BDBV reported-numbers forecast.

Reads ONLY the in-repo national series (data/processed/DRC_numerical_data_daily.csv)
plus provincial daily splits parsed out of data/spread-summaries/spread_summary.json.
Prints every quantity the reasoning file quotes.  No forecast values are typed in.
"""
import csv, json, re, math, datetime as dt, collections, os

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CUTOFF = dt.date(2026, 10, 6)          # information cutoff 2026-10-06T01:00Z

# ---------------------------------------------------------------- national series
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
cases, deaths, isol = {}, {}, {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF:
        continue
    if r["national_cumulative_confirmed_cases"]:
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    if r["national_suspected_cases_in_isolation"]:
        isol[d] = int(r["national_suspected_cases_in_isolation"])

ANCHOR = max(set(cases) | set(deaths))
print("anchor_date", ANCHOR, "cases", cases[ANCHOR], "deaths", deaths[ANCHOR])

def daily(cum):
    """Daily increments; a reporting gap of k days is spread evenly over the k days."""
    ds = sorted(cum)
    out = {}
    for a, b in zip(ds, ds[1:]):
        gap = (b - a).days
        inc = cum[b] - cum[a]
        for k in range(gap):
            out[a + dt.timedelta(days=k + 1)] = inc / gap
    return out

dc, dd = daily(cases), daily(deaths)

def block(series, end, n=7):
    return sum(series.get(end - dt.timedelta(days=i), 0.0) for i in range(n))

WEEKS = [ANCHOR - dt.timedelta(days=7 * k) for k in range(8, -1, -1)]
print("\n7-day blocks ending Friday (day-of-week balanced):")
print(f"{'ending':>12} {'cases':>7} {'xprev':>7} {'deaths':>7} {'xprev':>7} {'kappa':>7}")
cw, dw = [], []
for i, e in enumerate(WEEKS):
    c, k = block(dc, e), block(dd, e)
    cw.append(c); dw.append(k)
    rc = c / cw[i - 1] if i else float("nan")
    rd = k / dw[i - 1] if i else float("nan")
    print(f"{str(e):>12} {c:7.0f} {rc:7.3f} {k:7.0f} {rd:7.3f} {k/c:7.3f}")

def loglin(y):
    n = len(y); xb = (n - 1) / 2
    ly = [math.log(v) for v in y]; yb = sum(ly) / n
    sxy = sum((i - xb) * (ly[i] - yb) for i in range(n))
    sxx = sum((i - xb) ** 2 for i in range(n))
    return sxy / sxx

print("\nlog-linear slope per week over the last N weekly blocks:")
for n in (3, 4, 5, 6, 8, 9):
    print(f"  last {n}: cases {loglin(cw[-n:]):+.4f}  deaths {loglin(dw[-n:]):+.4f}")

print("\nbalanced window-vs-window (WHO-style) rates per week:")
for w in (2, 3, 4):
    a, b = sum(cw[-w:]), sum(cw[-2 * w:-w])
    ad, bd = sum(dw[-w:]), sum(dw[-2 * w:-w])
    print(f"  {7*w}d vs previous {7*w}d: cases {math.log(a/b)/w:+.4f} ({a:.0f} vs {b:.0f})"
          f"   deaths {math.log(ad/bd)/w:+.4f} ({ad:.0f} vs {bd:.0f})")

def sd(x):
    m = sum(x) / len(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))

lrc = [math.log(cw[i] / cw[i - 1]) for i in range(1, len(cw))]
lrd = [math.log(dw[i] / dw[i - 1]) for i in range(1, len(dw))]
print(f"\nsd of weekly log ratio (8 transitions): cases {sd(lrc):.4f}  deaths {sd(lrd):.4f}")
print(f"mean of weekly log ratio             : cases {sum(lrc)/len(lrc):+.4f}  deaths {sum(lrd)/len(lrd):+.4f}")

print("\ntrailing kappa = deaths/cases over trailing windows:")
for n in (14, 21, 28, 42):
    c = block(dc, ANCHOR, n); k = block(dd, ANCHOR, n)
    print(f"  {n}d: {k/c:.4f}  ({k:.0f}/{c:.0f})")

# lag-adjusted kappa: deaths_t = kappa * (w*cases_t + (1-w)*cases_{t-1wk})
for W in (0.60, 0.65, 0.70):
    num = sum(dw[-4:])
    den = sum(W * cw[-4:][i] + (1 - W) * cw[-5:-1][i] for i in range(4))
    print(f"  lag-adjusted kappa over last 28d, w={W:.2f}: {num/den:.4f}")

print("\npatients in isolation, weekly means:")
for e in WEEKS[-4:]:
    vals = [isol[e - dt.timedelta(days=i)] for i in range(7) if (e - dt.timedelta(days=i)) in isol]
    if vals:
        print(f"  week ending {e}: {sum(vals)/len(vals):7.1f}  (n={len(vals)})")

# ---------------------------------------------------------------- provincial splits
MON = {"May": 5, "June": 6, "July": 7, "August": 8, "September": 9, "October": 10}
prov = collections.defaultdict(dict)
sp = json.load(open(os.path.join(ROOT, "data/spread-summaries/spread_summary.json")))
for e in sp:
    txt = ""
    for k in e:
        if k.endswith("description"):
            txt = e[k]
    for m in re.finditer(r"for the reporting day of (\d{1,2}) (\w+) 2026 records ([\d,]+) new confirmed "
                         r"cases[^.]{0,250}? in ([A-ZÉ][A-Za-zé\- ]+?) Province", txt):
        mon = MON.get(m.group(2))
        if not mon:
            continue
        prov[dt.date(2026, mon, int(m.group(1)))][m.group(4).strip()] = int(m.group(3).replace(",", ""))

print("\nparsed provincial daily confirmed cases (anchor week), vs national series:")
tot = collections.Counter()
for i in range(7):
    d = ANCHOR - dt.timedelta(days=6 - i)
    p = prov.get(d, {})
    tot.update(p)
    print(f"  {d} {d.strftime('%a')}  national {dc.get(d,0):4.0f}   {p}  sum {sum(p.values())}")
print("  anchor-week provincial totals:", dict(tot), " residual(other) =",
      round(block(dc, ANCHOR) - sum(tot.values())))
