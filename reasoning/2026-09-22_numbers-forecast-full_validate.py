#!/usr/bin/env python3
"""
Independent validator for forecasts/numbers/2026-09-22_full.csv.

Re-derives both anchors, the anchor week, the horizon dates and the INSP
reconciliation straight from the repository, without importing the fit or
model scripts, and re-checks every rule in the task's self-check.
"""
import csv, json, math, re, datetime, os, sys

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSVP = os.path.join(ROOT, "forecasts/numbers/2026-09-22_full.csv")
FD   = datetime.date(2026, 9, 22)
fail = []
def need(c, m):
    if not c: fail.append(m)

# ---- 1. re-derive the DRC anchor from the repository -----------------------
ser = {}
for r in csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))):
    if r["national_cumulative_confirmed_cases"] and r["national_cumulative_confirmed_deaths"]:
        ser[datetime.date.fromisoformat(r["date"])] = (int(r["national_cumulative_confirmed_cases"]),
                                                       int(r["national_cumulative_confirmed_deaths"]))
tail = max(ser)
desc = [x for x in json.load(open(os.path.join(ROOT, "data/spread-summaries/spread_summary.json")))
        if x.get("location") == "DRC" and x.get("location_level") == "country"][0]["spread_description"]
m = re.search(r"situation report N.0?128 for the reporting day of 19 September 2026(.{0,600})", desc, re.S)
need(m is not None, "SitRep n°128 not found in the narration")
blk = m.group(1)
cm = re.search(r"national total to ([\d,]+) confirmed cases and ([\d,]+) confirmed deaths", blk)
need(cm is not None, "n°128 cumulative pair not parsed")
A_C = int(cm.group(1).replace(",", "")); A_D = int(cm.group(2).replace(",", ""))
nc  = int(re.search(r"records (\d+) new confirmed cases", blk).group(1))
dc, dd = [int(x) for x in re.findall(r"including (\d+) community deaths", blk)] + \
         [int(x) for x in re.findall(r"together with (\d+) confirmed intra-CTE deaths", blk)]
AD = datetime.date(2026, 9, 19)
print(f"anchor re-derived: DRC {AD} SitRep n°128 -> {A_C} confirmed cases / {A_D} confirmed deaths")
print(f"  CSV tail {tail} = {ser[tail]};  {ser[tail][0]} + {nc} = {ser[tail][0]+nc};  "
      f"{ser[tail][1]} + {dc} + {dd} = {ser[tail][1]+dc+dd}")
need(ser[tail][0] + nc == A_C, "narrated new cases do not close the cumulative")
need(ser[tail][1] + dc + dd == A_D, "narrated deaths do not close the cumulative")
need(tail == datetime.date(2026, 9, 18), f"unexpected CSV tail {tail}")

anchor_week = (A_C - ser[datetime.date(2026, 9, 12)][0], A_D - ser[datetime.date(2026, 9, 12)][1])
print(f"  anchor week 13-19 Sep: {anchor_week[0]} cases / {anchor_week[1]} deaths, "
      f"kappa {anchor_week[1]/anchor_week[0]:.4f}; previous week "
      f"{ser[datetime.date(2026,9,12)][0]-ser[datetime.date(2026,9,5)][0]} cases")
need(anchor_week == (472, 224), "anchor week not 472/224")

# ---- 2. Uganda anchor ------------------------------------------------------
ugv = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv"))))
UGD = datetime.date.fromisoformat(ugv[-1]["date"])
UG_C, UG_D = int(ugv[-1]["cumulative_confirmed_cases"]), int(ugv[-1]["cumulative_deaths"])
print(f"anchor re-derived: Uganda {UGD} -> {UG_C} confirmed cases / {UG_D} confirmed deaths")
need((UGD, UG_C, UG_D) == (datetime.date(2026, 7, 28), 20, 2), "Uganda anchor mismatch")

# ---- 3. horizons -----------------------------------------------------------
d = FD
while d.weekday() != 6: d += datetime.timedelta(days=1)
H = [d + datetime.timedelta(days=7*i) for i in range(4)]
print("horizons:", [f"+{i+1} {h} ({h.strftime('%a')}) DRC {(h-AD).days}d Uganda {(h-UGD).days}d"
                    for i, h in enumerate(H)])
need(H[0] == datetime.date(2026, 9, 27) and H[-1] == datetime.date(2026, 10, 18), "horizon dates wrong")
need((H[0]-AD).days == 8, "the +1 DRC block is not 8 days")

# ---- 4. the written CSV ----------------------------------------------------
HDR = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
       "horizon","horizon_date","median","lo50","hi50","lo90","hi90"]
raw = list(csv.reader(open(CSVP)))
need(raw[0] == HDR, f"header mismatch: {raw[0]}")
rows = list(csv.DictReader(open(CSVP)))
need(len(rows) == 32, f"row count {len(rows)}")
seen = set()
for r in rows:
    key = (r["country"], r["metric"], r["type"], r["horizon"])
    need(key not in seen, f"duplicate row {key}"); seen.add(key)
    need(r["forecast_date"] == str(FD), "forecast_date")
    v = [int(r[k]) for k in ("lo90","lo50","median","hi50","hi90")]
    need(all(x >= 0 for x in v), f"negative {r}")
    need(v == sorted(v), f"ordering {r}")
    a = AD if r["country"] == "DRC" else UGD
    need(r["anchor_date"] == str(a), f"anchor_date {r}")
    h = H[int(r["horizon"][1:])-1]
    need(r["horizon_date"] == str(h), f"horizon_date {r}")
    need(int(r["days_from_anchor"]) == (h-a).days, f"days_from_anchor {r}")
for country, a_c, a_d in (("DRC", A_C, A_D), ("Uganda", UG_C, UG_D)):
    rs = [r for r in rows if r["country"] == country]
    need(len(rs) == 16, f"{country} has {len(rs)} rows")
    for metric, a0 in (("cases", a_c), ("deaths", a_d)):
        new = sorted([r for r in rs if r["metric"]==metric and r["type"]=="new"], key=lambda x: x["horizon"])
        cum = sorted([r for r in rs if r["metric"]==metric and r["type"]=="cumulative"], key=lambda x: x["horizon"])
        run = a0
        for nr, cr in zip(new, cum):
            run += int(nr["median"])
            need(int(cr["median"]) == run, f"{country} {metric}: cumulative median != anchor + sum(new)")
            need(int(cr["lo90"]) >= a0, f"{country} {metric}: cumulative lo90 < anchor")
        for i in range(1, 4):
            for lo, hi in (("lo50","hi50"), ("lo90","hi90")):
                need(int(cum[i][hi])-int(cum[i][lo]) >= int(cum[i-1][hi])-int(cum[i-1][lo]),
                     f"{country} {metric} cumulative {lo}-{hi} band narrows at {cum[i]['horizon']}")
            need(int(new[i]["hi90"])-int(new[i]["lo90"]) >= int(new[i-1]["hi90"])-int(new[i-1]["lo90"]),
                 f"{country} {metric} new 90% band narrows at {new[i]['horizon']}")
        for r in new+cum:
            need(int(r["hi90"])-int(r["lo90"]) >= int(r["hi50"])-int(r["lo50"]), f"90% narrower than 50%: {r}")

g = lambda c, m, t, h: [r for r in rows if r["country"]==c and r["metric"]==m and r["type"]==t and r["horizon"]==h][0]
print("\nDRC median path  cases:", [int(g("DRC","cases","cumulative",f"+{i}")["median"]) for i in (1,2,3,4)],
      " deaths:", [int(g("DRC","deaths","cumulative",f"+{i}")["median"]) for i in (1,2,3,4)])
for i in (1,2,3,4):
    cfr = int(g("DRC","deaths","cumulative",f"+{i}")["median"])/int(g("DRC","cases","cumulative",f"+{i}")["median"])
    k   = int(g("DRC","deaths","new",f"+{i}")["median"])/int(g("DRC","cases","new",f"+{i}")["median"])
    print(f"  +{i}: cumulative CFR {cfr*100:5.2f}%   marginal deaths per notified case {k:.3f}")
    need(0.40 <= cfr <= 0.55, f"+{i} cumulative CFR out of band")
    need(0.34 <= k <= 0.62, f"+{i} marginal kappa out of band")
wkeq = []
for i in (1,2,3,4):
    n = int(g("DRC","cases","new",f"+{i}")["median"]); D = (H[i-1]-(AD if i==1 else H[i-2])).days
    wkeq.append(round(n*7/D))
print("  weekly-equivalent new-case medians:", wkeq, "against 472 observed in the anchor week")
for i in (1,2,3,4):
    for m in ("cases","deaths"):
        need(int(g("Uganda",m,"new",f"+{i}")["hi90"]) >= 1, f"Uganda {m} new hi90 = 0 at +{i}")
        need(int(g("Uganda",m,"cumulative",f"+{i}")["hi90"]) > (UG_C if m=="cases" else UG_D),
             f"Uganda {m} cumulative hi90 has no upside at +{i}")

print("\nVALIDATION", "PASS" if not fail else "FAIL")
for f_ in fail: print("  -", f_)
sys.exit(1 if fail else 0)
