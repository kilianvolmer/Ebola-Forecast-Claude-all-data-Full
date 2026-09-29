#!/usr/bin/env python3
"""Turn the simulated regime distributions into the filed CSV, and self-check it.

Post-processing applied to the raw simulation (both steps are named judgements,
documented in reasoning/2026-09-29_turning-point-forecast-full.md):

1. DEATH LAG-SHIFT BLEND. The reported-death curve is the reported-case curve
   delayed by ~9 days (onset-to-death 9.3 d, Nash et al. 2024). The regime of the
   death series at a horizon `t` days out is therefore largely determined by case
   dynamics already observed at `t - 9` days. The raw classifier does not use that,
   because it re-estimates the death series' own anchor rate with its own
   uncertainty. The filed death distribution is a weighted blend of the raw death
   simulation and the case distribution evaluated at the lag-shifted lead.

2. ROUNDING WITH COHERENCE REPAIR. Probabilities are rounded to 2 dp and the
   largest component is adjusted so that
     plateau + peak_decline + reacceleration = any_substantial_change
     continued_trend + any_substantial_change = 1
   hold exactly at 2 dp.

Writes forecasts/turning_points/2026-09-29_full.csv (+ _v2/_v3... if it exists).
"""
import json
import os

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SIM = f"{REPO}/reasoning/code/2026-09-29_turning-point-forecast-full_sim.json"
OUTDIR = f"{REPO}/forecasts/turning_points"
FORECAST_DATE = "2026-09-29"
COUNTRY = "DRC"
CHANGE = ["plateau", "peak_decline", "reacceleration"]

# --- named post-processing parameters ---------------------------------------
W_DEATH_LAGSHIFT = 0.40   # weight on the lag-shifted case distribution
DEATH_LAG_DAYS = 9
ANY_AT_LEAD0 = 0.05       # P(regime differs from the current read) at zero lead
LEAD0_MIX = {"plateau": 0.60, "peak_decline": 0.20, "reacceleration": 0.20}

sim = json.load(open(SIM))
base = sim["base"]
anchor_date = sim["anchor_date"]
HOR = [("+1", "2026-10-04", 8), ("+2", "2026-10-11", 15),
       ("+3", "2026-10-18", 22), ("+4", "2026-10-25", 29)]
leads = [t for _h, _d, t in HOR]


def case_dist_at_lead(L):
    """Case regime distribution at an arbitrary lead in days, by linear
    interpolation across the simulated horizons, with a lead-0 anchor point."""
    pts = [(0.0, {e: ANY_AT_LEAD0 * LEAD0_MIX[e] for e in CHANGE})]
    for (h, _d, t) in HOR:
        pts.append((float(t), {e: base["cases"][h][e] for e in CHANGE}))
    L = max(0.0, min(L, pts[-1][0]))
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        if L <= x1:
            f = 0.0 if x1 == x0 else (L - x0) / (x1 - x0)
            return {e: y0[e] * (1 - f) + y1[e] * f for e in CHANGE}
    return pts[-1][1]


rows = []
report = {}
for metric in ("cases", "deaths"):
    for (h, hd, t) in HOR:
        raw = {e: base[metric][h][e] for e in CHANGE}
        if metric == "deaths":
            shifted = case_dist_at_lead(t - DEATH_LAG_DAYS)
            blended = {e: (1 - W_DEATH_LAGSHIFT) * raw[e] + W_DEATH_LAGSHIFT * shifted[e]
                       for e in CHANGE}
        else:
            blended = dict(raw)

        # round to 2 dp, repair coherence on the largest component
        r = {e: round(blended[e], 2) for e in CHANGE}
        anyc = round(sum(blended[e] for e in CHANGE), 2)
        drift = round(anyc - sum(r.values()), 2)
        if abs(drift) >= 0.005:
            big = max(r, key=lambda e: r[e])
            r[big] = round(r[big] + drift, 2)
        ct = round(1.0 - anyc, 2)

        report[(metric, h)] = dict(r, any_substantial_change=anyc,
                                   continued_trend=ct, raw_any=round(sum(raw.values()), 3))
        for ev, p in (("continued_trend", ct), ("any_substantial_change", anyc),
                      ("plateau", r["plateau"]), ("peak_decline", r["peak_decline"]),
                      ("reacceleration", r["reacceleration"])):
            rows.append([FORECAST_DATE, anchor_date, t, COUNTRY, metric, ev, h, hd,
                         f"{p:.2f}"])

path = f"{OUTDIR}/{FORECAST_DATE}_full.csv"
v = 1
while os.path.exists(path):
    v += 1
    path = f"{OUTDIR}/{FORECAST_DATE}_full_v{v}.csv"

os.makedirs(OUTDIR, exist_ok=True)
header = ("forecast_date,anchor_date,days_from_anchor,country,metric,event,"
          "horizon,horizon_date,probability")
with open(path, "w") as fh:
    fh.write(header + "\n")
    for r in rows:
        fh.write(",".join(str(x) for x in r) + "\n")

# ------------------------------- self-check --------------------------------
ok = True
lines = open(path).read().strip().split("\n")
assert lines[0] == header, "header mismatch"
data = [l.split(",") for l in lines[1:]]
print(f"rows = {len(data)} (expect 40)")
ok &= len(data) == 40
for (metric, h), d in report.items():
    s = round(d["plateau"] + d["peak_decline"] + d["reacceleration"], 4)
    c1 = abs(s - d["any_substantial_change"]) <= 0.0101
    c2 = abs(d["continued_trend"] + d["any_substantial_change"] - 1.0) <= 0.0101
    c3 = all(0.0 <= d[e] <= 1.0 for e in
             CHANGE + ["any_substantial_change", "continued_trend"])
    ok &= c1 and c2 and c3
    print(f"{metric:<7}{h}  ct={d['continued_trend']:.2f} any={d['any_substantial_change']:.2f} "
          f"pl={d['plateau']:.2f} pk={d['peak_decline']:.2f} re={d['reacceleration']:.2f} "
          f"| sum={s:.2f} raw_any={d['raw_any']:.3f} "
          f"{'OK' if (c1 and c2 and c3) else 'FAIL'}")
print("SELF-CHECK:", "PASS" if ok else "FAIL")
print("written:", path)
