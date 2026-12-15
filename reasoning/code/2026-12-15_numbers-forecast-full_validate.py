#!/usr/bin/env python3
"""
2026-12-15 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 3: SELF-CHECK.

Re-derives from the raw CSV everything the forecast claims, and checks every condition
in the task's self-check list against forecasts/numbers/2026-12-15_full.csv.

Run: /usr/bin/python3 -I reasoning/code/2026-12-15_numbers-forecast-full_validate.py
"""
import csv, json, math, os
import datetime as dt

ROOT   = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
CSVO   = os.path.join(ROOT, "forecasts/numbers/2026-12-15_full.csv")
SIM    = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_sim.json")
OUT    = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_validate.json")

FORECAST_DATE = "2026-12-15"
CUTOFF        = dt.date(2026, 12, 15)
QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
HEADER = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
          "horizon","horizon_date"] + QL

fail, note = [], []

# ------------------------------------------------- 1. anchor, independently re-derived
C, D = {}, {}
for r in csv.DictReader(open(SERIES)):
    if r["nom"] != "DRC":
        continue
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF:
        continue
    if r["national_cumulative_confirmed_cases"]:
        C[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        D[d] = int(r["national_cumulative_confirmed_deaths"])
ANCHOR_DATE = max(max(C), max(D))
AC, AD = C[ANCHOR_DATE], D[ANCHOR_DATE]
note.append("anchor re-derived from the CSV: %s cases=%d deaths=%d" % (ANCHOR_DATE, AC, AD))
if ANCHOR_DATE != dt.date(2026, 12, 12):
    fail.append("anchor date is %s, not 2026-12-12" % ANCHOR_DATE)

gaps = [(ANCHOR_DATE - dt.timedelta(days=k)) for k in range(70, -1, -1)
        if (ANCHOR_DATE - dt.timedelta(days=k)) not in C
        and (ANCHOR_DATE - dt.timedelta(days=k)) not in D]
note.append("calendar gaps in the last 10 weeks: %s" % [g.isoformat() for g in gaps])

# ------------------------------- 2. weekly blocks + the national residual sd quoted in
#                                    BLOCK_NOISE_COMMON's comment
blocks = []
for i in range(11, -1, -1):
    e = ANCHOR_DATE - dt.timedelta(days=7 * i); s = e - dt.timedelta(days=7)
    if s in C and e in C and s in D and e in D:
        blocks.append((e, C[e] - C[s], D[e] - D[s]))
last8 = [b[1] for b in blocks[-8:]]
n = len(last8); xs = list(range(n)); xb = (n - 1) / 2
ys = [math.log(v) for v in last8]; yb = sum(ys) / n
slope = sum((x - xb) * (y - yb) for x, y in zip(xs, ys)) / sum((x - xb) ** 2 for x in xs)
resid = [y - (yb + slope * (x - xb)) for x, y in zip(xs, ys)]
resid_sd = math.sqrt(sum(r * r for r in resid) / (n - 2))
note.append("last 8 weekly case blocks %s ; log-linear slope %+.5f/week ; residual sd %.4f"
            % (last8, slope, resid_sd))

# ------------------------------------------------------- 3. the published CSV itself
rows = list(csv.DictReader(open(CSVO)))
with open(CSVO) as f:
    hdr = f.readline().rstrip("\n").split(",")
if hdr != HEADER:
    fail.append("header mismatch")
if len(rows) != 16:
    fail.append("row count %d, expected 16" % len(rows))

want_h = {"+1": ("2026-12-20", 8), "+2": ("2026-12-27", 15),
          "+3": ("2027-01-03", 22), "+4": ("2027-01-10", 29)}
seen = set()
for r in rows:
    key = (r["metric"], r["type"], r["horizon"])
    if key in seen:
        fail.append("duplicate row %s" % (key,))
    seen.add(key)
    if r["country"] != "DRC":
        fail.append("country != DRC")
    if r["forecast_date"] != FORECAST_DATE:
        fail.append("forecast_date %s" % r["forecast_date"])
    if r["anchor_date"] != ANCHOR_DATE.isoformat():
        fail.append("anchor_date %s" % r["anchor_date"])
    hd, dfa = want_h[r["horizon"]]
    if r["horizon_date"] != hd:
        fail.append("%s horizon_date %s != %s" % (key, r["horizon_date"], hd))
    if int(r["days_from_anchor"]) != dfa:
        fail.append("%s days_from_anchor %s != %d" % (key, r["days_from_anchor"], dfa))
    if dt.date.fromisoformat(hd).weekday() != 6:
        fail.append("%s is not a Sunday" % hd)
    if (dt.date.fromisoformat(hd) - ANCHOR_DATE).days != dfa:
        fail.append("%s days_from_anchor inconsistent with the dates" % (key,))
    v = [int(r[q]) for q in QL]
    if any(x < 0 for x in v):
        fail.append("%s has a negative value" % (key,))
    if any(v[i] > v[i + 1] for i in range(len(v) - 1)):
        fail.append("%s quantiles not ascending" % (key,))
if len(seen) != 16:
    fail.append("expected 16 distinct metric x type x horizon combinations, got %d" % len(seen))

idx = {(r["metric"], r["type"], r["horizon"]): r for r in rows}

# +1 cumulative == anchor + +1 new, at EVERY quantile
for metric, anchor in (("cases", AC), ("deaths", AD)):
    for q in QL:
        a = int(idx[(metric, "cumulative", "+1")][q])
        b = anchor + int(idx[(metric, "new", "+1")][q])
        if a != b:
            fail.append("%s +1 cumulative %s: %d != anchor+new %d" % (metric, q, a, b))

# cumulative >= anchor and non-decreasing across horizons at every quantile
for metric, anchor in (("cases", AC), ("deaths", AD)):
    for q in QL:
        prev = anchor
        for h in ("+1", "+2", "+3", "+4"):
            x = int(idx[(metric, "cumulative", h)][q])
            if x < prev:
                fail.append("%s cumulative %s decreases at %s" % (metric, q, h))
            prev = x

# the implied weekly pace and CFR, for the reasoning file
S = json.load(open(SIM))
imp = {}
for metric in ("cases", "deaths"):
    med = [int(idx[(metric, "new", h)]["median"]) for h in ("+1", "+2", "+3", "+4")]
    imp[metric] = {"median_new": med,
                   # BLOCK LENGTHS THIS ROUND: +1 is EIGHT days (Sun 6 Dec .. Sun 13 Dec,
                   # because the anchor is a Saturday), +2..+4 are seven.
                   "block_days": [8, 7, 7, 7],
                   "weekly_equivalent": [round(x * 7.0 / d, 1)
                                         for x, d in zip(med, [8, 7, 7, 7])],
                   "median_cumulative": [int(idx[(metric, "cumulative", h)]["median"])
                                         for h in ("+1", "+2", "+3", "+4")]}
imp["implied_cumulative_cfr"] = [round(d / c, 4) for c, d in
                                 zip(imp["cases"]["median_cumulative"],
                                     imp["deaths"]["median_cumulative"])]
imp["anchor_cumulative_cfr"] = round(AD / AC, 4)
imp["anchor_week"] = {"cases": blocks[-1][1], "deaths": blocks[-1][2],
                      "kappa": round(blocks[-1][2] / blocks[-1][1], 4)}
imp["published_median_over_central_path"] = {
    "cases": [round(m / c, 4) for m, c in zip(imp["cases"]["median_new"],
                                              S["central_path_new_cases"])],
    "deaths": [round(m / c, 4) for m, c in zip(imp["deaths"]["median_new"],
                                               S["central_path_new_deaths"])]}
# interval widths as log ratios, for the width discussion
imp["log_interval_halfwidth_90"] = {
    m: [round(0.5 * math.log(int(idx[(m, "new", h)]["hi90"]) /
                             int(idx[(m, "new", h)]["lo90"])), 4)
        for h in ("+1", "+2", "+3", "+4")] for m in ("cases", "deaths")}

json.dump({"generated_by": os.path.basename(__file__), "failures": fail, "notes": note,
           "weekly_blocks": [(b[0].isoformat(), b[1], b[2]) for b in blocks],
           "last8_loglinear_slope": slope, "last8_residual_sd": resid_sd,
           "implied": imp}, open(OUT, "w"), indent=1)

for s_ in note:
    print("note:", s_)
print()
print("implied median new        cases :", imp["cases"]["median_new"])
print("                          deaths:", imp["deaths"]["median_new"])
print("weekly-equivalent         cases :", imp["cases"]["weekly_equivalent"])
print("published median / central path  :", imp["published_median_over_central_path"])
print("90% interval half-width (log)    :", imp["log_interval_halfwidth_90"])
print("implied cumulative CFR           :", imp["implied_cumulative_cfr"],
      " (anchor %.4f)" % imp["anchor_cumulative_cfr"])
print()
if fail:
    print("FAILURES (%d):" % len(fail))
    for f_ in fail:
        print("  -", f_)
else:
    print("ALL CHECKS PASSED: 16 rows, header exact, quantiles ascending and non-negative,")
    print("+1 cumulative == anchor + +1 new at every quantile, cumulative >= anchor and")
    print("non-decreasing across horizons, horizon dates are Sundays with the stated")
    print("days_from_anchor.")
print("\nwrote", OUT)
