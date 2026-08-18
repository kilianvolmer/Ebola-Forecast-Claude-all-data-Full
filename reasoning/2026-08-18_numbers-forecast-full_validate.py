#!/usr/bin/env python3
"""
Independent validation of forecasts/numbers/2026-08-18_full.csv.

Re-reads the written CSV from disk and re-derives the anchors from the in-repo data
WITHOUT importing the model script, then checks every rule in the brief:
  header, 16 rows per country, no duplicate keys, quantile ordering, non-negative
  integers, horizon dates are Sundays on/after forecast_date, days_from_anchor
  consistency, intervals non-narrowing with the horizon, cumulative >= anchor at
  every quantile, cumulative median == anchor + running sum of the new medians,
  implied CFR inside a data-supported band, and anchors traceable to in-repo files.

Prints VALIDATION PASS / FAIL.
"""
import csv, json, os, sys, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSVP = os.path.join(ROOT, "forecasts/numbers/2026-08-18_full.csv")
D    = lambda s: dt.date.fromisoformat(s)
FC   = D("2026-08-18")

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]

fails = []
def chk(cond, msg):
    if not cond:
        fails.append(msg)

# ---------------------------------------------------------------- anchors, re-derived
# DRC: the CSV row for the latest data day.  (The 2026-08-12/13/14 rows carry the
# deaths and recovered columns transposed and 2026-08-06 is a mis-parse, but the
# 2026-08-15 row is intact, so the anchor can be read straight off it.)
drc = {}
with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as f:
    for r in csv.DictReader(f):
        c = r["national_cumulative_confirmed_cases"].strip()
        d = r["national_cumulative_confirmed_deaths"].strip()
        if c and d:
            drc[D(r["date"])] = (int(c), int(d))
A_DATE = max(drc)
A_C, A_D = drc[A_DATE]
chk(A_DATE == D("2026-08-15"), f"latest DRC CSV data day is {A_DATE}, expected 2026-08-15")
chk((A_C, A_D) == (4945, 2325), f"DRC anchor from CSV is {(A_C, A_D)}, expected (4945, 2325)")

# corroborate against the metadata's INSP fallback for the same data day
meta = json.load(open(os.path.join(ROOT,
                 "data/processed/DRC_numerical_data_daily_metadata.json")))
fb = meta["insp_fallback"]
chk(fb["date"] == "2026-08-15"
    and fb["values"]["national_cumulative_confirmed_cases"] == "4945"
    and fb["values"]["national_cumulative_confirmed_deaths"] == "2325",
    "metadata insp_fallback does not corroborate the DRC anchor")
chk("sitrep-n093" in fb["post_url"], "metadata insp_fallback post_url is not sitrep n093")

# corroborate against the INSP sitrep quoted in the spread summary
spread = json.load(open(os.path.join(ROOT, "data/spread-summaries/spread_summary.json")))
drc_rec = [e for e in spread if e.get("location") == "DRC"
           and e.get("location_level") == "country"][0]
txt = drc_rec["spread_description"]
chk("4 945 cumulative confirmed cases and 2 325 confirmed deaths" in txt
    or "4,945 cumulative confirmed cases and 2,325 confirmed deaths" in txt,
    "spread_summary does not quote 4,945 / 2,325 for the anchor day")
chk(drc_rec["status"] == "active", "DRC status is not active")
chk(drc_rec["last_confirmed_case_date"] == "2026-08-15",
    f"DRC last_confirmed_case_date is {drc_rec['last_confirmed_case_date']}")

# Uganda
with open(os.path.join(ROOT,
          "data/processed/uganda/numerical_data_uganda_numerical_values.csv")) as f:
    ug_rows = list(csv.DictReader(f))
u = ug_rows[-1]
U_DATE = D(u["date"]); U_C = int(u["cumulative_confirmed_cases"]); U_D = int(u["cumulative_deaths"])
chk((U_DATE, U_C, U_D) == (D("2026-07-28"), 20, 2),
    f"Uganda anchor is {(U_DATE, U_C, U_D)}, expected (2026-07-28, 20, 2)")

ANCHOR = {"DRC": (A_DATE, A_C, A_D), "Uganda": (U_DATE, U_C, U_D)}

# ---------------------------------------------------------------- read the forecast CSV
with open(CSVP) as f:
    rd = csv.reader(f)
    hdr = next(rd)
    raw_rows = [r for r in rd]
chk(hdr == HEADER, f"header mismatch: {hdr}")

rows = []
for r in raw_rows:
    d = dict(zip(HEADER, r))
    for k in ("median", "lo50", "hi50", "lo90", "hi90", "days_from_anchor"):
        chk(d[k].lstrip("-").isdigit(), f"non-integer field {k}={d[k]}")
        d[k] = int(d[k])
    for k in ("forecast_date", "anchor_date", "horizon_date"):
        d[k] = D(d[k])
    rows.append(d)

chk(len(rows) == 32, f"row count {len(rows)} != 32")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r["country"] == c) == 16, f"{c} does not have 16 rows")

seen = set()
for r in rows:
    key = (r["country"], r["metric"], r["type"], r["horizon"])
    chk(key not in seen, f"duplicate key {key}"); seen.add(key)
    chk(r["forecast_date"] == FC, "forecast_date != 2026-08-18")
    chk(r["metric"] in ("cases", "deaths") and r["type"] in ("new", "cumulative"),
        "bad metric/type")
    chk(r["horizon"] in ("+1", "+2", "+3", "+4"), "bad horizon tag")
    chk(r["lo90"] <= r["lo50"] <= r["median"] <= r["hi50"] <= r["hi90"],
        f"ordering violated: {key} {[r['lo90'], r['lo50'], r['median'], r['hi50'], r['hi90']]}")
    chk(r["lo90"] >= 0, f"negative value at {key}")
    chk(r["horizon_date"].weekday() == 6, f"horizon_date {r['horizon_date']} is not a Sunday")
    chk(r["horizon_date"] >= FC, "horizon_date before forecast_date")
    ad, _, _ = ANCHOR[r["country"]]
    chk(r["anchor_date"] == ad, f"anchor_date {r['anchor_date']} != {ad} for {r['country']}")
    chk((r["horizon_date"] - r["anchor_date"]).days == r["days_from_anchor"],
        f"days_from_anchor wrong at {key}")

# the four horizon dates must be the next four Sundays on/after forecast_date
want, d = [], FC
while d.weekday() != 6:
    d += dt.timedelta(days=1)
for _ in range(4):
    want.append(d); d += dt.timedelta(days=7)
got = sorted({r["horizon_date"] for r in rows})
chk(got == want, f"horizon dates {got} != {want}")

# intervals must not narrow with the horizon
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for t in ("new", "cumulative"):
            sel = sorted([r for r in rows if r["country"] == c and r["metric"] == m
                          and r["type"] == t], key=lambda x: x["horizon"])
            for hi, lo in (("hi90", "lo90"), ("hi50", "lo50")):
                w = [r[hi] - r[lo] for r in sel]
                chk(all(w[i] <= w[i + 1] for i in range(3)),
                    f"{hi} width narrows: {c}/{m}/{t} {w}")

# cumulative consistency
for c in ("DRC", "Uganda"):
    ad, c0, d0 = ANCHOR[c]
    for m, base in (("cases", c0), ("deaths", d0)):
        nw = sorted([r for r in rows if r["country"] == c and r["metric"] == m
                     and r["type"] == "new"], key=lambda x: x["horizon"])
        cu = sorted([r for r in rows if r["country"] == c and r["metric"] == m
                     and r["type"] == "cumulative"], key=lambda x: x["horizon"])
        run = base
        for i in range(4):
            run += nw[i]["median"]
            chk(cu[i]["median"] == run,
                f"cumulative median != anchor + sum(new): {c}/{m}/+{i+1} "
                f"{cu[i]['median']} vs {run}")
            for q in ("lo90", "lo50", "median", "hi50", "hi90"):
                chk(cu[i][q] >= base, f"cumulative {q} < anchor: {c}/{m}/+{i+1}")

# implied cumulative CFR from the written medians and band corners
print("Implied cumulative CFR from the written CSV (DRC).  The 'corner range' pairs the\n"
      "opposite extremes of two marginal bands and is NOT a joint interval - the\n"
      "path-consistent CFR percentiles are printed by the model script:")
cc = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
             and r["type"] == "cumulative"], key=lambda x: x["horizon"])
dd = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
             and r["type"] == "cumulative"], key=lambda x: x["horizon"])
for i in range(4):
    med = dd[i]["median"] / cc[i]["median"]
    lo  = dd[i]["lo90"] / cc[i]["hi90"]          # most pessimistic corner (lowest CFR)
    hi  = dd[i]["hi90"] / cc[i]["lo90"]          # most optimistic corner (highest CFR)
    print(f"  +{i+1} {cc[i]['horizon_date']}  median {med:.1%}   corner range {lo:.1%}-{hi:.1%}")
    chk(0.38 <= med <= 0.56, f"median implied CFR {med:.1%} outside 38-56% at +{i+1}")

# marginal deaths per case in each block
print("Implied marginal deaths per new case, median path (DRC):")
nc = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "cases"
             and r["type"] == "new"], key=lambda x: x["horizon"])
nd = sorted([r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths"
             and r["type"] == "new"], key=lambda x: x["horizon"])
for i in range(4):
    k = nd[i]["median"] / nc[i]["median"]
    print(f"  +{i+1}  {nd[i]['median']}/{nc[i]['median']} = {k:.3f}")
    chk(0.40 <= k <= 0.72, f"marginal kappa {k:.3f} outside 0.40-0.72 at +{i+1}")

# weekly-equivalent medians, for the record
print("Weekly-equivalent new-case medians (DRC):")
prev = ANCHOR["DRC"][0]
for i in range(4):
    bd = (nc[i]["horizon_date"] - prev).days
    print(f"  +{i+1}  {nc[i]['median']} over {bd} d = {nc[i]['median']*7/bd:.1f}/week")
    prev = nc[i]["horizon_date"]

print()
if fails:
    print("VALIDATION FAIL")
    for m in fails:
        print("  -", m)
    sys.exit(1)
print("VALIDATION PASS")
