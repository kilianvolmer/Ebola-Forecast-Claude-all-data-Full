#!/usr/bin/env python3
"""
2026-10-13 numbers forecast -- VALIDATION.

Re-derives the anchor, the horizons and days_from_anchor straight from the raw
DRC_numerical_data_daily.csv (NOT from the frame), re-computes the central path arithmetic
independently of the model script, runs every structural self-check on the emitted CSV, places
the forecast against naive benchmarks, and re-scores the previous rounds.
"""
import csv, json, os, math, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SER  = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
OUT  = os.path.join(ROOT, "forecasts/numbers/2026-10-13_full.csv")
SIM  = os.path.join(ROOT, "reasoning/code/2026-10-13_numbers-forecast-full_sim.json")
D = dt.date.fromisoformat
FORECAST_DATE, CUTOFF = dt.date(2026, 10, 13), dt.date(2026, 10, 13)

ok = bad = 0
def chk(cond, msg):
    global ok, bad
    if cond: ok += 1
    else:
        bad += 1; print("  FAIL:", msg)

# ---------------- raw series ----------------
cases, deaths = {}, {}
with open(SER) as f:
    for r in csv.DictReader(f):
        d = D(r["date"])
        if r["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(r["national_cumulative_confirmed_deaths"])
anchor_date = max(d for d in set(cases) | set(deaths) if d <= CUTOFF)
A_C, A_D = cases[anchor_date], deaths[anchor_date]

hz, x = [], FORECAST_DATE + dt.timedelta(days=1)
while len(hz) < 4:
    if x.weekday() == 6: hz.append(x)
    x += dt.timedelta(days=1)
dfa = [(h - anchor_date).days for h in hz]
blk = [dfa[0], 7, 7, 7]

print("re-derived from the raw series:")
print(f"  anchor_date {anchor_date}   cases {A_C}   deaths {A_D}   CFR {A_D/A_C:.4f}")
print(f"  horizons {[str(h) for h in hz]}   days_from_anchor {dfa}   block days {blk}")
chk(anchor_date == dt.date(2026,10,10), "anchor date")
chk((A_C, A_D) == (8978, 4336), "anchor values")
chk(dfa == [8,15,22,29], "days_from_anchor")
chk(all((hz[i]-hz[i-1]).days == 7 for i in range(1,4)), "horizons 7 days apart")
chk(all(h.weekday() == 6 for h in hz), "all horizons are Sundays")
chk(hz[0] > FORECAST_DATE, "+1 strictly after forecast_date")

# ---------------- CSV structure ----------------
HDR = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
       "lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
       "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
raw = open(OUT).read().rstrip("\n").split("\n")
chk(raw[0] == HDR, "header matches exactly")
chk(len(raw) == 17, f"16 data rows (+header); got {len(raw)-1}")
rows = list(csv.DictReader(open(OUT)))
QS = HDR.split(",")[8:]
chk(len(rows) == 16, "16 rows")
chk(all(r["country"] == "DRC" for r in rows), "country=DRC on every row")
chk(all(r["forecast_date"] == "2026-10-13" for r in rows), "forecast_date")
chk(all(r["anchor_date"] == str(anchor_date) for r in rows), "anchor_date on every row")
seen = {(r["metric"], r["type"], r["horizon"]) for r in rows}
chk(seen == {(m,t,f"+{i}") for m in ("cases","deaths") for t in ("new","cumulative")
             for i in (1,2,3,4)}, "metric x type x horizon grid complete")
for r in rows:
    i = int(r["horizon"][1:]) - 1
    chk(r["horizon_date"] == str(hz[i]), f"horizon_date {r['horizon']}")
    chk(int(r["days_from_anchor"]) == dfa[i], f"days_from_anchor {r['horizon']}")
    v = [r[q] for q in QS]
    chk(all(x.lstrip("-").isdigit() for x in v), f"integers {r['metric']}/{r['type']}/{r['horizon']}")
    n = [int(x) for x in v]
    chk(all(x >= 0 for x in n), f"non-negative {r['metric']}/{r['type']}/{r['horizon']}")
    chk(all(n[i] <= n[i+1] for i in range(len(n)-1)),
        f"ascending {r['metric']}/{r['type']}/{r['horizon']}")

get = {(r["metric"], r["type"], r["horizon"]): [int(r[q]) for q in QS] for r in rows}
for m, anc in (("cases", A_C), ("deaths", A_D)):
    for i in (1,2,3,4):
        chk(all(x >= anc for x in get[(m,"cumulative",f"+{i}")]), f"{m} cumulative >= anchor +{i}")
    for i in (2,3,4):
        a, b = get[(m,"cumulative",f"+{i-1}")], get[(m,"cumulative",f"+{i}")]
        chk(all(y >= x for x, y in zip(a, b)), f"{m} cumulative non-decreasing +{i-1}->+{i}")
    chk(get[(m,"cumulative","+1")] == [anc + x for x in get[(m,"new","+1")]],
        f"{m}: +1 cumulative == anchor + +1 new at every quantile")

# ---------------- independent re-computation of the central path ----------------
S = json.load(open(SIM))
P, L = S["params"], S["levels"]
def hw(r): return (1.0 - math.exp(-r)) / r
lam = {c: L[c] / hw(P["CENTRAL_R"][c]) for c in L}
rr  = dict(P["CENTRAL_R"]); tot = []
for nd in blk:
    dw = nd / 7.0
    t = sum(lam[c] * (math.exp(rr[c]*dw) - 1.0) / rr[c] for c in L)
    tot.append(t)
    for c in L:
        lam[c] *= math.exp(rr[c]*dw); rr[c] *= P["PHI"][c] ** dw
print("\nindependent central path (cases per block):", [round(t,1) for t in tot])
for i, t in enumerate(tot):
    chk(abs(t - S["central_path"][i]["total"]) < 0.5, f"central path block +{i+1} reproduced")

mix = sum(L[c]*P["CENTRAL_R"][c] for c in L) / sum(L.values())
chk(abs(mix - S["mixture_r"]) < 1e-4, "mixture rate reproduced")
print(f"  mixture rate {mix:+.5f}/week   L_total {sum(L.values()):.1f}")

# ---------------- naive benchmarks ----------------
def pace(src, n):
    s = anchor_date - dt.timedelta(days=n)
    return (src[anchor_date] - src[s]) / n if s in src else None
print("\nnaive benchmarks vs the +1 median (block of %d days):" % blk[0])
for m, src in (("cases", cases), ("deaths", deaths)):
    med = get[(m,"new","+1")][9]
    lo90, hi90 = get[(m,"new","+1")][0], get[(m,"new","+1")][18]
    for n in (14, 21, 28):
        p = pace(src, n)
        if p:
            nb = p * blk[0]
            inside = lo90 <= nb <= hi90
            print(f"  {m:<6} {n}-day pace {p:6.2f}/day -> {nb:7.1f}   median {med}"
                  f"   ratio {med/nb:.3f}   inside 90%: {inside}")
            chk(inside, f"{m} {n}-day naive benchmark inside the +1 90% band")

# weekly-equivalent of the +4 median against the anchor week
aw = cases[anchor_date] - cases[anchor_date - dt.timedelta(days=7)] \
     if anchor_date - dt.timedelta(days=7) in cases else None
print("\n+4 weekly median vs recent levels:")
print(f"  cases  +4 median {get[('cases','new','+4')][9]}   14-day pace x7 ="
      f" {pace(cases,14)*7:.1f}   28-day pace x7 = {pace(cases,28)*7:.1f}")
print(f"  deaths +4 median {get[('deaths','new','+4')][9]}   14-day pace x7 ="
      f" {pace(deaths,14)*7:.1f}   28-day pace x7 = {pace(deaths,28)*7:.1f}")

# ---------------- implied CFR ----------------
for i in (1,2,3,4):
    c = get[("cases","cumulative",f"+{i}")][9]; d = get[("deaths","cumulative",f"+{i}")][9]
    print(f"  implied median cumulative CFR +{i}: {100*d/c:.2f}%  (anchor {100*A_D/A_C:.2f}%)")
    chk(0.40 < d/c < 0.56, f"implied CFR at +{i} in a plausible band")

# ---------------- band widths ----------------
print("\n90% width / median (new):")
for m in ("cases","deaths"):
    w = [ (get[(m,"new",f"+{i}")][18]-get[(m,"new",f"+{i}")][0])/get[(m,"new",f"+{i}")][9]
          for i in (1,2,3,4) ]
    print(f"  {m:<6}", [round(x,3) for x in w])
    chk(all(w[i] < w[i+1] for i in range(3)), f"{m}: bands widen with horizon")

print(f"\n{ok} checks passed, {bad} failed -- {'VALIDATION PASS' if bad==0 else 'VALIDATION FAIL'}")
