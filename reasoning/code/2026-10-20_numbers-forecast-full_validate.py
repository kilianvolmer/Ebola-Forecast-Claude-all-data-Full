#!/usr/bin/env python3
"""
2026-10-20 numbers forecast -- STEP 4: INDEPENDENT VALIDATION.

Re-derives the anchor, the horizons and days_from_anchor straight from the raw
DRC_numerical_data_daily.csv (NOT from the frame), recomputes the deterministic central
path from the parameters alone, and runs the full self-check over the published CSV.
"""
import csv, json, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSVO = os.path.join(ROOT, "forecasts/numbers/2026-10-20_full.csv")
SIM  = json.load(open(os.path.join(ROOT, "reasoning/code/2026-10-20_numbers-forecast-full_sim.json")))
FRM  = json.load(open(os.path.join(ROOT, "reasoning/code/2026-10-20_numbers-forecast-full_frame.json")))

FORECAST_DATE = dt.date(2026, 10, 20)
CUTOFF = dt.date(2026, 10, 20)
ok = fail = 0
def chk(cond, msg):
    global ok, fail
    if cond: ok += 1
    else:
        fail += 1
        print("  FAIL:", msg)

# ---- 1. anchor & horizons re-derived from the raw series --------------------------
cases, deaths = {}, {}
for r in csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))):
    if r["nom"] != "DRC":
        continue
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF:
        continue
    if r["national_cumulative_confirmed_cases"].strip():
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip():
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
A = max(set(cases) | set(deaths))
AC, AD = cases[A], deaths[A]
hz, d = [], FORECAST_DATE + dt.timedelta(days=1)
while len(hz) < 4:
    if d.weekday() == 6: hz.append(d)
    d += dt.timedelta(days=1)
dfa = [(h - A).days for h in hz]
blk = [dfa[0]] + [7, 7, 7]

print("independent re-derivation:")
print(f"  anchor {A} ({A.strftime('%A')}) cases={AC} deaths={AD}")
print(f"  horizons {[h.isoformat() for h in hz]}  days_from_anchor {dfa}  block days {blk}")
chk(A == dt.date(2026, 10, 18), "anchor date")
chk((AC, AD) == (9552, 4602), "anchor values")
chk(all(h.weekday() == 6 for h in hz), "all horizons are Sundays")
chk(all(h > FORECAST_DATE for h in hz), "all horizons strictly after forecast_date")
chk(dfa == [7, 14, 21, 28], "days_from_anchor")

# ---- 2. the published CSV ---------------------------------------------------------
QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
HEADER = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
          "horizon","horizon_date"] + QL
with open(CSVO) as f:
    rdr = csv.reader(f); head = next(rdr)
rows = list(csv.DictReader(open(CSVO)))
chk(head == HEADER, f"header exactly matches schema ({head})")
chk(len(rows) == 16, f"16 data rows (got {len(rows)})")
chk(all(r["country"] == "DRC" for r in rows), "country=DRC on every row")
chk(all(r["forecast_date"] == "2026-10-20" for r in rows), "forecast_date")
chk(all(r["anchor_date"] == A.isoformat() for r in rows), "anchor_date on every row")
combos = {(r["metric"], r["type"], r["horizon"]) for r in rows}
chk(combos == {(m, t, f"+{i}") for m in ("cases","deaths") for t in ("new","cumulative")
               for i in (1,2,3,4)}, "all 16 metric x type x horizon combinations present")

for r in rows:
    i = int(r["horizon"][1:]) - 1
    chk(r["horizon_date"] == hz[i].isoformat(), f"horizon_date {r['horizon']}")
    chk(int(r["days_from_anchor"]) == dfa[i], f"days_from_anchor {r['horizon']}")
    v = [int(r[q]) for q in QL]
    chk(all(x >= 0 for x in v), f"non-negative {r['metric']}/{r['type']}/{r['horizon']}")
    chk(all(str(int(r[q])) == r[q] for q in QL), f"integers {r['metric']}/{r['type']}/{r['horizon']}")
    chk(all(v[k] <= v[k+1] for k in range(len(v)-1)),
        f"ascending ladder {r['metric']}/{r['type']}/{r['horizon']}")

# `new` block lengths: +1 is the bridging interval, +2..+4 are 7 days
chk(blk == [7, 7, 7, 7], "block lengths (+1 bridging interval is 7 days this round)")

# cumulative >= anchor, non-decreasing, and +1 cumulative = anchor + +1 new at EVERY level
for metric, anchor in (("cases", AC), ("deaths", AD)):
    cum = sorted([r for r in rows if r["metric"]==metric and r["type"]=="cumulative"],
                 key=lambda r: r["horizon"])
    new = sorted([r for r in rows if r["metric"]==metric and r["type"]=="new"],
                 key=lambda r: r["horizon"])
    for q in QL:
        chk(all(int(r[q]) >= anchor for r in cum), f"{metric} cumulative >= anchor at {q}")
        vals = [int(r[q]) for r in cum]
        chk(all(vals[i] <= vals[i+1] for i in range(len(vals)-1)),
            f"{metric} cumulative non-decreasing across horizons at {q}")
        chk(int(cum[0][q]) == anchor + int(new[0][q]),
            f"{metric} +1 cumulative = anchor + +1 new at {q}")

# ---- 3. the central path recomputed from the parameters alone ---------------------
P = SIM["parameters"]; PROVS = list(P["CENTRAL_R"])
COMP = SIM["component_blocks"]
L, lam = {}, {}
for p in PROVS:
    r = P["CENTRAL_R"][p]
    lv = sum(w*(math.log(v)+r*k) for w,v,k in zip(P["TREND_WEIGHTS"], COMP[p], (2,1,0)))
    L[p] = math.exp(lv); lam[p] = L[p]/((1-math.exp(-r))/r)
path, rr = [], dict(P["CENTRAL_R"])
for bd in blk:
    dw = bd/7.0; tot = 0.0
    for p in PROVS:
        r = rr[p]; tot += lam[p]*(math.exp(r*dw)-1)/r
        lam[p] *= math.exp(r*dw); rr[p] *= P["PHI"][p]**dw
    path.append(tot)
chk(all(abs(a-b) < 0.05 for a, b in zip(path, SIM["central_path_cases"])),
    f"central path reproduced {[round(x,1) for x in path]} vs {[round(x,1) for x in SIM['central_path_cases']]}")
mix = sum(L[p]*P["CENTRAL_R"][p] for p in PROVS)/sum(L.values())
chk(abs(mix - SIM["mixture_r"]) < 1e-9, "mixture rate reproduced")
chk(abs(sum(L.values()) - SIM["L_total"]) < 1e-6, "total level reproduced")
print(f"  recomputed central path {[round(x,1) for x in path]}  L={sum(L.values()):.2f}  mixture r={mix:+.5f}")

# ---- 4. weekly blocks re-derived straight from the series -------------------------
wb = []
for i in range(10, 0, -1):
    b = A - dt.timedelta(days=7*i); a = A - dt.timedelta(days=7*(i-1))
    wb.append((a.isoformat(), cases[a]-cases[b], deaths[a]-deaths[b]))
chk([x[1] for x in wb] == [b["value"] for b in FRM["case_blocks"][-10:]], "case blocks")
chk([x[2] for x in wb] == [b["value"] for b in FRM["death_blocks"][-10:]], "death blocks")
print("  weekly blocks:", [(x[0], x[1], x[2]) for x in wb[-4:]])

# ---- 5. naive benchmarks inside the +1 90% band ------------------------------------
m1 = [r for r in rows if r["metric"]=="cases"  and r["type"]=="new" and r["horizon"]=="+1"][0]
d1 = [r for r in rows if r["metric"]=="deaths" and r["type"]=="new" and r["horizon"]=="+1"][0]
for n in (14, 21, 28):
    bc = (cases[A]-cases[A-dt.timedelta(days=n)])/n*7
    bd_ = (deaths[A]-deaths[A-dt.timedelta(days=n)])/n*7
    chk(int(m1["lo90"]) <= bc <= int(m1["hi90"]), f"{n}-day case pace inside +1 90%")
    chk(int(d1["lo90"]) <= bd_ <= int(d1["hi90"]), f"{n}-day death pace inside +1 90%")

# ---- 6. implied cumulative CFR stays plausible -------------------------------------
cc = {r["horizon"]: int(r["median"]) for r in rows if r["metric"]=="cases" and r["type"]=="cumulative"}
dd = {r["horizon"]: int(r["median"]) for r in rows if r["metric"]=="deaths" and r["type"]=="cumulative"}
print(f"  anchor CFR {AD/AC*100:.2f}% ->", " ".join(f"{h} {dd[h]/cc[h]*100:.2f}%" for h in ("+1","+2","+3","+4")))
for h in cc:
    chk(0.40 <= dd[h]/cc[h] <= 0.56, f"implied cumulative CFR plausible at {h}")

# ---- 7. bands widen monotonically with horizon --------------------------------------
for metric in ("cases","deaths"):
    for typ in ("new","cumulative"):
        sel = sorted([r for r in rows if r["metric"]==metric and r["type"]==typ],
                     key=lambda r: r["horizon"])
        w = [int(r["hi90"])-int(r["lo90"]) for r in sel]
        chk(all(w[i] <= w[i+1] for i in range(len(w)-1)), f"{metric}/{typ} 90% band widens with horizon")

print(f"\n{ok} checks passed, {fail} failed -- {'VALIDATION PASS' if fail==0 else 'VALIDATION FAIL'}")
