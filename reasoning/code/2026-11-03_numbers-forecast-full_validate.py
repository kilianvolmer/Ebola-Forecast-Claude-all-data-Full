#!/usr/bin/env python3
"""
2026-11-03 numbers forecast -- INDEPENDENT validator.

Re-derives the anchor, the horizons and the weekly blocks straight from the raw CSV
(not from the frame), re-computes the deterministic central path from the published
parameters alone, and runs the full schema / ordering / coherence self-check on the
published CSV.  Prints PASS/FAIL and a failure count.
"""
import csv, json, math, os, sys
import datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SER  = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
OUT  = os.path.join(ROOT, "forecasts/numbers/2026-11-03_full.csv")
F = json.load(open(os.path.join(ROOT, "reasoning/code/2026-11-03_numbers-forecast-full_frame.json")))
S = json.load(open(os.path.join(ROOT, "reasoning/code/2026-11-03_numbers-forecast-full_sim.json")))
K = json.load(open(os.path.join(ROOT, "reasoning/code/2026-11-03_numbers-forecast-full_kappacheck.json")))

fails, n = [], 0
def chk(cond, msg):
    global n
    n += 1
    if not cond:
        fails.append(msg)

# ---------------------------------------------------------------- raw re-derivation
C, D = {}, {}
for r in csv.DictReader(open(SER)):
    if r["nom"] != "DRC":
        continue
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        C[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        D[d] = int(r["national_cumulative_confirmed_deaths"])
anchor = max(max(C), max(D))
chk(anchor == dt.date(2026, 10, 31), "anchor date")
chk(C[anchor] == 10467, "anchor cases from raw CSV")
chk(D[anchor] == 5103, "anchor deaths from raw CSV")
chk(F["anchor"]["date"] == anchor.isoformat(), "frame anchor date")
chk(F["anchor"]["cases"] == C[anchor] and F["anchor"]["deaths"] == D[anchor], "frame anchor values")
chk(anchor.strftime("%A") == "Saturday", "anchor weekday")

HD = ["2026-11-08", "2026-11-15", "2026-11-22", "2026-11-29"]
for i, h in enumerate(HD):
    d = dt.date.fromisoformat(h)
    chk(d.weekday() == 6, "horizon %s is a Sunday" % h)
    chk((d - anchor).days == [8, 15, 22, 29][i], "days_from_anchor %s" % h)
chk(dt.date.fromisoformat(HD[0]) > dt.date(2026, 11, 3), "+1 strictly after forecast_date")

# weekly Saturday-ending blocks, straight from the raw CSV
for i, (end, cs, ds) in enumerate([("2026-10-31", 503, 262), ("2026-10-24", 509, 280),
                                   ("2026-10-17", 477, 225), ("2026-10-10", 434, 222)]):
    e = dt.date.fromisoformat(end); s = e - dt.timedelta(days=7)
    chk(C[e] - C[s] == cs, "raw case block to %s" % end)
    chk(D[e] - D[s] == ds, "raw death block to %s" % end)
wb = {b["end"]: b for b in F["weekly_blocks"]}
for end in ("2026-10-31", "2026-10-24", "2026-10-17", "2026-10-10"):
    e = dt.date.fromisoformat(end); s = e - dt.timedelta(days=7)
    chk(wb[end]["cases"] == C[e] - C[s], "frame block cases %s" % end)
    chk(wb[end]["deaths"] == D[e] - D[s], "frame block deaths %s" % end)

# the 2026-10-30 confirmed-deaths cell really is absent (artefact A5's in-repo basis)
chk(dt.date(2026, 10, 30) in C and dt.date(2026, 10, 30) not in D, "30 Oct deaths cell blank")

# provincial narrative blocks reconcile with the CSV to within the documented gap
for b in [x for x in F["prov_blocks"] if x["components"]]:
    e = dt.date.fromisoformat(b["end"]); s = e - dt.timedelta(days=7)
    chk(b["national_block"] == C[e] - C[s], "prov block national total %s" % b["end"])
    chk(abs(sum(b["components"].values()) - b["national_block"]) < 1e-6,
        "prov components rescale to the CSV block %s" % b["end"])
    chk(abs(b["narr_total"] - b["national_block"]) / b["national_block"] < 0.03,
        "narrative within 3%% of CSV block %s" % b["end"])

# ------------------------------------------- deterministic central path, recomputed
PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]
TW = (0.08, 0.15, 0.27, 0.50)
SH = {"Ituri": 0.55, "North Kivu": 0.45, "Haut-Uele": 0.45, "Tshopo": 0.20, "Other": 0.00}
PHI = {"Ituri": 0.90, "North Kivu": 0.86, "Haut-Uele": 0.85, "Tshopo": 0.85, "Other": 0.85}
BD = [8, 7, 7, 7]
CB = S["component_blocks"]; AF = F["alignment_free_rate"]
def ols(v):
    nn = len(v); xb = (nn - 1) / 2.0
    ys = [math.log(x) for x in v]; yb = sum(ys) / nn
    return sum((i - xb) * (y - yb) for i, y in enumerate(ys)) / sum((i - xb) ** 2 for i in range(nn))
R, L, lam = {}, {}, {}
for p in PROVS:
    v = CB[p]
    rhat = (math.log(v[3] / v[1]) / 2.0 + ols(v) + AF[p]["log_per_week"]) / 3.0
    r = SH[p] * rhat
    if p == "Other":
        r = max(r, 0.020)
    R[p] = r
    chk(abs(r - S["central_r"][p]) < 1e-12, "recomputed rate %s" % p)
    lv = sum(w * (math.log(x) + r * k) for w, x, k in zip(TW, v, (3, 2, 1, 0)))
    L[p] = math.exp(lv)
    chk(abs(L[p] - S["levels"][p]) < 1e-9, "recomputed level %s" % p)
    lam[p] = L[p] / ((1 - math.exp(-r)) / r)
cen, rr = [], dict(R)
for h in range(4):
    dw = BD[h] / 7.0
    tot = sum((lam[p] * (math.exp(rr[p] * dw) - 1) / rr[p]) * S["dow_multiplier"][h] for p in PROVS)
    cen.append(tot)
    for p in PROVS:
        lam[p] *= math.exp(rr[p] * dw); rr[p] *= PHI[p] ** dw
for h in range(4):
    chk(abs(cen[h] - S["central_path_new_cases"][h]) < 1e-9, "recomputed central path +%d" % (h + 1))

kappa = K["summary"]["published_hedge"]["value_now"]
chk(abs(kappa - S["kappa_base"]) < 1e-12, "kappa matches the backtest winner")
we = [cen[h] * 7.0 / BD[h] for h in range(4)]
dc, prev = [], float(wb["2026-10-31"]["cases"])
for h in range(4):
    dc.append(kappa * (0.80 * we[h] + 0.20 * prev) * BD[h] / 7.0); prev = we[h]
for h in range(4):
    chk(abs(dc[h] - S["central_path_new_deaths"][h]) < 1e-9, "recomputed death path +%d" % (h + 1))

# ------------------------------------------------------------ published CSV checks
QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
HEADER = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
          "horizon","horizon_date"] + QL
raw = open(OUT).read().strip().split("\n")
chk(raw[0] == ",".join(HEADER), "CSV header matches exactly")
rows = list(csv.DictReader(open(OUT)))
chk(len(rows) == 16, "16 rows")
chk(len(raw) == 17, "17 lines incl. header")
seen = set()
for r in rows:
    chk(r["forecast_date"] == "2026-11-03", "forecast_date")
    chk(r["anchor_date"] == "2026-10-31", "anchor_date")
    chk(r["country"] == "DRC", "country")
    chk(r["metric"] in ("cases", "deaths"), "metric")
    chk(r["type"] in ("new", "cumulative"), "type")
    chk(r["horizon"] in ("+1", "+2", "+3", "+4"), "horizon")
    i = int(r["horizon"][1]) - 1
    chk(r["horizon_date"] == HD[i], "horizon_date for %s" % r["horizon"])
    chk(int(r["days_from_anchor"]) == [8, 15, 22, 29][i], "days_from_anchor row")
    seen.add((r["metric"], r["type"], r["horizon"]))
    vals = [r[q] for q in QL]
    for q, v in zip(QL, vals):
        chk(v.isdigit() and int(v) >= 0,
            "non-negative integer %s %s %s %s" % (r["metric"], r["type"], r["horizon"], q))
    nums = [int(v) for v in vals]
    chk(all(nums[j] <= nums[j + 1] for j in range(len(nums) - 1)),
        "ascending quantiles %s %s %s" % (r["metric"], r["type"], r["horizon"]))
chk(len(seen) == 16, "16 distinct metric x type x horizon combinations")

idx = {(r["metric"], r["type"], r["horizon"]): r for r in rows}
ANC = {"cases": 10467, "deaths": 5103}
for m in ("cases", "deaths"):
    for q in QL:
        chk(int(idx[(m, "cumulative", "+1")][q]) == ANC[m] + int(idx[(m, "new", "+1")][q]),
            "+1 cumulative = anchor + +1 new at %s (%s)" % (q, m))
        prev = ANC[m]
        for hh in ("+1", "+2", "+3", "+4"):
            v = int(idx[(m, "cumulative", hh)][q])
            chk(v >= ANC[m], "cumulative >= anchor %s %s %s" % (m, hh, q))
            chk(v >= prev, "cumulative non-decreasing %s %s %s" % (m, hh, q))
            prev = v
# the cumulative median must exceed anchor + sum of the new medians only slightly
for m in ("cases", "deaths"):
    s = ANC[m] + sum(int(idx[(m, "new", h)]["median"]) for h in ("+1", "+2", "+3", "+4"))
    v = int(idx[(m, "cumulative", "+4")]["median"])
    chk(0 <= (v - s) / s < 0.02, "median-of-sum >= sum-of-medians, small gap (%s: %d vs %d)" % (m, v, s))

# benchmark sanity: the +1 medians sit in a defensible band around persistence
aw_c, aw_d = 503, 262
chk(0.90 <= int(idx[("cases", "new", "+1")]["median"]) / (aw_c * 8 / 7) <= 1.12,
    "+1 case median within 10-12% of 8/7 x anchor-week persistence")
chk(0.88 <= int(idx[("deaths", "new", "+1")]["median"]) / (aw_d * 8 / 7) <= 1.15,
    "+1 death median within band of 8/7 x anchor-week persistence")
cfr4 = int(idx[("deaths", "cumulative", "+4")]["median"]) / int(idx[("cases", "cumulative", "+4")]["median"])
chk(0.485 <= cfr4 <= 0.505, "implied cumulative CFR at +4 stays near the anchor's 48.75%%")

print("checks run :", n)
print("failures   :", len(fails))
for f in fails:
    print("   FAIL:", f)
print("VALIDATION", "PASS" if not fails else "FAIL")
sys.exit(0 if not fails else 1)
