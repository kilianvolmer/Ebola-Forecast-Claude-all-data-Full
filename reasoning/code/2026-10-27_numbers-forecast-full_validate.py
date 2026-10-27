#!/usr/bin/env python3
"""
2026-10-27 numbers forecast -- STEP 3: INDEPENDENT VALIDATION.

Re-derives the anchor, the horizons, the weekly blocks and the deterministic central path
FROM THE RAW CSV AND THE PUBLISHED PARAMETERS ALONE (not from the frame), then runs the
full self-check on forecasts/numbers/2026-10-27_full.csv.
"""
import csv, json, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SER  = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
OUTC = os.path.join(ROOT, "forecasts/numbers/2026-10-27_full.csv")
SIM  = json.load(open(os.path.join(ROOT, "reasoning/code/2026-10-27_numbers-forecast-full_sim.json")))
FRM  = json.load(open(os.path.join(ROOT, "reasoning/code/2026-10-27_numbers-forecast-full_frame.json")))

ok, bad = 0, []
def chk(cond, msg):
    global ok
    if cond: ok += 1
    else: bad.append(msg)

# ---- 1. raw series ---------------------------------------------------------------
cases, deaths = {}, {}
for r in csv.DictReader(open(SER)):
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"]: cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]: deaths[d] = int(r["national_cumulative_confirmed_deaths"])

CUT = dt.date(2026, 10, 27)
anchor = max(d for d in set(cases) | set(deaths) if d <= CUT)
chk(anchor == dt.date(2026, 10, 24), f"anchor re-derived as {anchor}")
chk(cases[anchor] == 9964, f"anchor cases {cases[anchor]}")
chk(deaths[anchor] == 4841, f"anchor deaths {deaths[anchor]}")
chk(anchor.strftime("%A") == "Saturday", "anchor weekday")

fd = dt.date(2026, 10, 27)
exp = [fd + dt.timedelta(days=(6 - fd.weekday()) % 7 or 7) + dt.timedelta(days=7 * k) for k in range(4)]
chk([d.isoformat() for d in exp] == ["2026-11-01","2026-11-08","2026-11-15","2026-11-22"],
    "horizon dates")
chk(all(d.strftime("%A") == "Sunday" for d in exp), "all horizons are Sundays")
chk(all(d > fd for d in exp), "all horizons strictly after forecast_date")
chk([(d - anchor).days for d in exp] == [8, 15, 22, 29], "days_from_anchor")

# ---- 2. weekly blocks re-derived -------------------------------------------------
def blk(series, end, days=7):
    s = end - dt.timedelta(days=days)
    return series[end] - series[s] if (s in series and end in series) else None
wc = [blk(cases,  anchor - dt.timedelta(days=7 * i)) for i in (2, 1, 0)]
wd = [blk(deaths, anchor - dt.timedelta(days=7 * i)) for i in (2, 1, 0)]
chk(wc == [434, 477, 509], f"weekly case blocks {wc}")
chk(wd == [222, 225, 280], f"weekly death blocks {wd}")
chk(SIM["national_blocks"] == wc, "frame national blocks == re-derived")

# ---- 3. central path recomputed from the published parameters alone --------------
P = SIM["parameters"]
PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]
CB = SIM["component_blocks"]; TW = P["TREND_WEIGHTS"]; R = P["CENTRAL_R"]
# component blocks must reproduce the national block exactly (shares x CSV level)
for i in range(3):
    chk(abs(sum(CB[p][i] for p in PROVS) - wc[i]) < 1e-6,
        f"component blocks sum to the national block at index {i}")
# the rate derivation rule
for p in PROVS:
    rp = SIM["rate_derivation"][p]
    s2 = math.log(CB[p][2] / CB[p][0]) / 2.0
    chk(abs(s2 - rp["two_block_slope"]) < 1e-9, f"{p} 2-block slope")
    rhat = 0.5 * rp["two_block_slope"] + 0.5 * rp["alignment_free"]
    chk(abs(rhat - rp["r_hat"]) < 1e-9, f"{p} r_hat blend")
    want = rp["shrink"] * rhat
    if p == "Other":
        want = max(want, P["OTHER_RATE_FLOOR"])
    chk(abs(want - R[p]) < 1e-9, f"{p} shrunk rate")

L = {}
for p in PROVS:
    lv = sum(w * (math.log(v) + R[p] * k) for w, v, k in zip(TW, CB[p], (2, 1, 0)))
    L[p] = math.exp(lv)
    chk(abs(L[p] - SIM["levels_L"][p]) < 1e-6, f"level L[{p}]")
Lt = sum(L.values())
chk(abs(Lt - SIM["L_total"]) < 1e-6, "L_total")
mix = sum(L[p] * R[p] for p in PROVS) / Lt
chk(abs(mix - SIM["mixture_r"]) < 1e-9, "mixture rate")

lam = {p: L[p] / ((1 - math.exp(-R[p])) / R[p]) for p in PROVS}
rr  = dict(R); BD = SIM["block_days"]; DM = SIM["dow_multiplier"]
cen = []
for h, bd in enumerate(BD):
    dw = bd / 7.0
    tot = 0.0
    for p in PROVS:
        v = lam[p] * (math.exp(rr[p] * dw) - 1) / rr[p] * DM[h]
        tot += v
        lam[p] *= math.exp(rr[p] * dw)
        rr[p]  *= P["PHI"][p] ** dw
    cen.append(tot)
for h in range(4):
    chk(abs(cen[h] - SIM["central_path_cases"][h]) < 1e-6,
        f"central path block {h+1}: {cen[h]:.4f} vs {SIM['central_path_cases'][h]:.4f}")

# day-of-week multiplier: full weeks exactly 1, the 8-day block carries a second Sunday
chk(abs(DM[1] - 1.0) < 1e-12 and abs(DM[2] - 1.0) < 1e-12 and abs(DM[3] - 1.0) < 1e-12,
    "DOW multiplier is exactly 1 on the three full-week blocks")
chk(DM[0] > 1.0, "DOW multiplier > 1 on the 8-day block (two Sundays)")

# kappa
K = SIM["kappa"]
chk(abs(K["lagged_anchor"] - 280 / (0.8 * 509 + 0.2 * 477)) < 1e-9, "kappa lagged anchor")
chk(abs(K["trailing_28d"] - 940 / 1897) < 1e-9, "kappa 28-day trailing")
kb = (0.30 * K["lagged_anchor"] + 0.35 * K["trailing_28d"] + 0.35 * K["mean_last5_blocks"])
chk(abs(kb - K["base"]) < 1e-9, "kappa base blend")

# ---- 4. the CSV itself -----------------------------------------------------------
QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
HEADER = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
          "horizon","horizon_date"] + QL
rows = list(csv.DictReader(open(OUTC)))
chk(open(OUTC).readline().strip() == ",".join(HEADER), "header matches the schema exactly")
chk(len(rows) == 16, f"16 data rows (got {len(rows)})")
chk(all(r["country"] == "DRC" for r in rows), "country == DRC everywhere")
chk(all(r["forecast_date"] == "2026-10-27" for r in rows), "forecast_date")
chk(all(r["anchor_date"] == "2026-10-24" for r in rows), "anchor_date")
chk(sorted({(r["metric"], r["type"], r["horizon"]) for r in rows}) ==
    sorted([(m, t, f"+{k}") for m in ("cases","deaths") for t in ("new","cumulative")
            for k in (1,2,3,4)]), "one row per metric x type x horizon")
dmap = {"+1": 8, "+2": 15, "+3": 22, "+4": 29}
hmap = {"+1": "2026-11-01", "+2": "2026-11-08", "+3": "2026-11-15", "+4": "2026-11-22"}
for r in rows:
    chk(int(r["days_from_anchor"]) == dmap[r["horizon"]], f"days_from_anchor {r['horizon']}")
    chk(r["horizon_date"] == hmap[r["horizon"]], f"horizon_date {r['horizon']}")
    v = [int(r[q]) for q in QL]
    chk(all(x >= 0 for x in v), f"non-negative {r['metric']}/{r['type']}/{r['horizon']}")
    chk(all(v[i] <= v[i+1] for i in range(len(v)-1)),
        f"ascending quantiles {r['metric']}/{r['type']}/{r['horizon']}")
    chk(all(str(int(r[q])) == r[q] for q in QL),
        f"integers {r['metric']}/{r['type']}/{r['horizon']}")

def get(metric, typ, hz):
    return [x for x in rows if x["metric"] == metric and x["type"] == typ and x["horizon"] == hz][0]

for metric, a in (("cases", 9964), ("deaths", 4841)):
    n1, c1 = get(metric, "new", "+1"), get(metric, "cumulative", "+1")
    for q in QL:
        chk(int(c1[q]) == a + int(n1[q]),
            f"+1 cumulative == anchor + +1 new at {q} ({metric})")
    prev = {q: a for q in QL}
    for hz in ("+1", "+2", "+3", "+4"):
        c = get(metric, "cumulative", hz)
        for q in QL:
            chk(int(c[q]) >= a, f"cumulative >= anchor {metric} {hz} {q}")
            chk(int(c[q]) >= prev[q], f"cumulative non-decreasing {metric} {hz} {q}")
            prev[q] = int(c[q])

# cumulative medians consistent with anchor + the sum of the 'new' medians (quantiles do
# not add beyond +1, so only a tolerance band is checked at +2..+4)
for metric, a in (("cases", 9964), ("deaths", 4841)):
    s = a
    for hz in ("+1", "+2", "+3", "+4"):
        s += int(get(metric, "new", hz)["median"])
        m = int(get(metric, "cumulative", hz)["median"])
        tol = 0.0 if hz == "+1" else 0.015 * m
        chk(abs(m - s) <= tol + 1e-9,
            f"cumulative median vs summed new medians {metric} {hz}: {m} vs {s}")

# 90% bands widen with horizon
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        w = [int(get(metric, typ, h)["hi90"]) - int(get(metric, typ, h)["lo90"])
             for h in ("+1","+2","+3","+4")]
        chk(all(w[i] < w[i+1] for i in range(3)), f"90% width widens {metric}/{typ}: {w}")

# implied cumulative CFR stays in a plausible band
for hz in ("+1","+2","+3","+4"):
    cfr = int(get("deaths","cumulative",hz)["median"]) / int(get("cases","cumulative",hz)["median"])
    chk(0.47 <= cfr <= 0.51, f"implied cumulative CFR at {hz} = {cfr:.4f}")

# naive benchmarks must fall inside the +1 90% band
n1c, n1d = get("cases","new","+1"), get("deaths","new","+1")
bench = {"persistence(anchor week x 8/7)": 509 * 8 / 7, "14-day pace x 8": 986 / 14 * 8,
         "21-day pace x 8": 1420 / 21 * 8, "28-day pace x 8": 1897 / 28 * 8}
for k, v in bench.items():
    chk(int(n1c["lo90"]) <= v <= int(n1c["hi90"]), f"case benchmark inside +1 90%: {k} = {v:.1f}")
benchd = {"persistence": 280 * 8 / 7, "14-day": 505 / 14 * 8, "21-day": 727 / 21 * 8,
          "28-day": 940 / 28 * 8}
for k, v in benchd.items():
    chk(int(n1d["lo90"]) <= v <= int(n1d["hi90"]), f"death benchmark inside +1 90%: {k} = {v:.1f}")

print(f"{ok} checks passed, {len(bad)} failed")
for b in bad:
    print("  FAIL:", b)
print("VALIDATION " + ("PASS" if not bad else "FAIL"))

print("\n+1 benchmarks (8-day block):")
for k, v in bench.items():
    print(f"  cases  {k:30s} {v:7.1f}  median/benchmark = {int(n1c['median'])/v:.3f}")
for k, v in benchd.items():
    print(f"  deaths {k:30s} {v:7.1f}  median/benchmark = {int(n1d['median'])/v:.3f}")
print("\nimplied cumulative CFR:", {hz: round(int(get('deaths','cumulative',hz)['median'])
        / int(get('cases','cumulative',hz)['median']), 5) for hz in ("+1","+2","+3","+4")},
      " anchor", round(4841/9964, 5))
