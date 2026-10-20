#!/usr/bin/env python3
"""Self-check for the five 2026-10-20 CSVs."""
import csv, json, sys, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FD   = "2026-10-20"
QN   = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
        "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
AD   = "2026-10-18"; CWE = "2026-10-18"
HD   = ["2026-10-25","2026-11-01","2026-11-08","2026-11-15"]
DFA  = ["7","14","21","28"]
ANCH = {"cases": 9552, "deaths": 4602}
NEIGH = ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
         "South Sudan","Tanzania","Uganda","Zambia"]
fails, notes = [], []
def ck(cond, msg):
    (notes if cond else fails).append(("OK  " if cond else "FAIL") + "  " + msg)

def rd(sub):
    p = f"{ROOT}/forecasts/all/{sub}/{FD}_full.csv"
    rows = list(csv.DictReader(open(p)))
    hdr = open(p).readline().strip()
    return rows, hdr, p

# ---------------- headers ----------------
EXP = {
 "numbers": "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date," + ",".join(QN),
 "turning_points": "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability",
 "spread": "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability",
 "underreporting": "forecast_date,anchor_date,country,metric,quantity," + ",".join(QN),
 "future_underreporting": "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending," + ",".join(QN),
}
data = {}
for sub, exp in EXP.items():
    rows, hdr, p = rd(sub); data[sub] = rows
    ck(hdr == exp, f"{sub}: header exact")

# ---------------- row counts ----------------
for sub, n in (("numbers",16),("turning_points",40),("spread",80),
               ("underreporting",6),("future_underreporting",18)):
    ck(len(data[sub]) == n, f"{sub}: {len(data[sub])} rows (expected {n})")

# ---------------- shared frame identical ----------------
for sub in EXP:
    ck(all(r["forecast_date"] == FD for r in data[sub]), f"{sub}: forecast_date = {FD}")
    ck(all(r["anchor_date"] == AD for r in data[sub]), f"{sub}: anchor_date = {AD}")
for sub in ("numbers","turning_points","spread"):
    ck(all(r["days_from_anchor"] == DFA[HD.index(r["horizon_date"])] for r in data[sub]),
       f"{sub}: days_from_anchor matches horizon_date")
    ck(all(r["horizon_date"] in HD for r in data[sub]), f"{sub}: horizon_date in {HD}")
    ck(all(HD[int(r['horizon'][1:])-1] == r["horizon_date"] for r in data[sub]),
       f"{sub}: horizon label matches horizon_date")
ck(all(r["current_week_ending"] == CWE for r in data["future_underreporting"]),
   "future_underreporting: current_week_ending = " + CWE)
for r in data["future_underreporting"]:
    if r["horizon"] == "0":
        ck(r["horizon_week_ending"] == CWE, "late reporting: horizon 0 week = current_week_ending")
    else:
        ck(r["horizon_week_ending"] == HD[int(r["horizon"][1:])-1],
           f"late reporting: {r['quantity']} {r['horizon']} week ending matches")

# ---------------- interval ordering ----------------
def ordered(r):
    v = [float(r[q]) for q in QN]
    return all(v[i] <= v[i+1] + 1e-12 for i in range(len(v)-1))
for sub in ("numbers","underreporting","future_underreporting"):
    bad = [r for r in data[sub] if not ordered(r)]
    ck(not bad, f"{sub}: all 19 quantiles ascending ({len(data[sub])} rows)")

# ---------------- numbers ----------------
num = {(r["metric"], r["type"], r["horizon"]): r for r in data["numbers"]}
for m in ("cases","deaths"):
    for q in QN:
        ck(float(num[(m,'cumulative','+1')][q]) == ANCH[m] + float(num[(m,'new','+1')][q]),
           f"numbers {m}: +1 cumulative = anchor + +1 new at {q}")
    for q in QN:
        vals = [float(num[(m,'cumulative',h)][q]) for h in ("+1","+2","+3","+4")]
        ck(all(vals[i] <= vals[i+1] for i in range(3)) and vals[0] >= ANCH[m],
           f"numbers {m}: cumulative non-decreasing and >= anchor at {q}")
    ck(all(float(num[(m,t,h)][q]) >= 0 and float(num[(m,t,h)][q]).is_integer()
           for t in ("new","cumulative") for h in ("+1","+2","+3","+4") for q in QN),
       f"numbers {m}: non-negative integers")
# interval width grows with horizon (new)
for m in ("cases","deaths"):
    wds = [float(num[(m,'new',h)]["hi90"]) - float(num[(m,'new',h)]["lo90"]) for h in ("+1","+2","+3","+4")]
    ck(all(wds[i] <= wds[i+1] for i in range(3)), f"numbers {m}: 90% width of 'new' widens with horizon {wds}")

# ---------------- turning points ----------------
tp = {}
for r in data["turning_points"]:
    tp.setdefault((r["metric"], r["horizon"]), {})[r["event"]] = float(r["probability"])
for key, d in tp.items():
    ck(abs(d["continued_trend"] + d["any_substantial_change"] - 1.0) < 1e-9,
       f"turning points {key}: continued + any_substantial = 1")
    ck(abs(d["any_substantial_change"] - (d["plateau"]+d["peak_decline"]+d["reacceleration"])) < 1e-9,
       f"turning points {key}: any_substantial = plateau+peak+reaccel")
    ck(all(0.0 <= v <= 1.0 for v in d.values()), f"turning points {key}: all in [0,1]")
    ck(all(len(f"{v:.2f}") and abs(v*100 - round(v*100)) < 1e-9 for v in d.values()),
       f"turning points {key}: 2 decimal places")
ck(len(tp) == 8, "turning points: 2 metrics x 4 horizons")

# ---------------- spread ----------------
sp = {}
for r in data["spread"]:
    sp.setdefault((r["neighbour_country"], r["event"]), {})[r["horizon"]] = float(r["probability"])
ck(sorted({r["neighbour_country"] for r in data["spread"]}) == sorted(NEIGH+["ANY_NEIGHBOUR"]),
   "spread: neighbour set exact")
ck(all(r["source_countries"] == "DRC" for r in data["spread"]), "spread: source_countries = DRC")
for (n, ev), d in sp.items():
    v = [d[h] for h in ("+1","+2","+3","+4")]
    ck(all(v[i] <= v[i+1] for i in range(3)), f"spread {n} {ev}: non-decreasing {v}")
    ck(all(0 <= x <= 1 for x in v), f"spread {n} {ev}: in [0,1]")
for n in NEIGH + ["ANY_NEIGHBOUR"]:
    for h in ("+1","+2","+3","+4"):
        ck(sp[(n,"local_transmission")][h] <= sp[(n,"imported_case")][h],
           f"spread {n} {h}: local <= imported")
for ev in ("imported_case","local_transmission"):
    for h in ("+1","+2","+3","+4"):
        mx = max(sp[(n,ev)][h] for n in NEIGH)
        sm = min(1.0, sum(sp[(n,ev)][h] for n in NEIGH))
        a  = sp[("ANY_NEIGHBOUR",ev)][h]
        ck(mx - 1e-9 <= a <= sm + 1e-9, f"spread ANY {ev} {h}: {mx} <= {a} <= {sm}")

# ---------------- underreporting ----------------
ur = {(r["metric"], r["quantity"]): r for r in data["underreporting"]}
for m in ("cases","deaths"):
    rr  = [float(ur[(m,"reporting_rate")][q]) for q in QN]
    urr = [float(ur[(m,"underreporting_rate")][q]) for q in QN]
    uf  = [float(ur[(m,"underreporting_factor")][q]) for q in QN]
    ck(all(0 < x <= 1 for x in rr), f"underreporting {m}: reporting_rate in (0,1]")
    ck(all(abs(urr[i] - (1 - rr[18-i])) <= 0.0011 for i in range(19)),
       f"underreporting {m}: underreporting_rate = 1 - reporting_rate (bounds swapped)")
    ck(all(abs(uf[i] - 1.0/rr[18-i]) <= 0.011 for i in range(19)),
       f"underreporting {m}: underreporting_factor = 1/reporting_rate (bounds swapped)")
    ck(abs(urr[9] - (1-rr[9])) <= 0.0011 and abs(uf[9] - 1/rr[9]) <= 0.011,
       f"underreporting {m}: medians map to medians")

# ---------------- late reporting ----------------
lr = {}
for r in data["future_underreporting"]:
    lr.setdefault((r["metric"], r["quantity"]), {})[r["horizon"]] = [float(r[q]) for q in QN]
for m in ("cases","deaths"):
    ck(set(lr[(m,"late_report_fraction")]) == {"+1","+2","+3","+4"}, f"late {m}: late_report at +1..+4")
    ck(set(lr[(m,"still_unreported_fraction")]) == {"+1","+2","+3","+4"}, f"late {m}: still at +1..+4")
    ck(set(lr[(m,"unreported_this_week")]) == {"0"}, f"late {m}: unreported_this_week at horizon 0")
    u = lr[(m,"unreported_this_week")]["0"]
    for qi in range(19):
        s = [lr[(m,"still_unreported_fraction")][h][qi] for h in ("+1","+2","+3","+4")]
        ck(all(s[i] >= s[i+1] - 1e-9 for i in range(3)), f"late {m}: still non-increasing at q{qi}")
        ck(s[0] <= u[qi] + 1e-9, f"late {m}: still_+1 <= unreported_this_week at q{qi}")
    allv = [v for q in lr if q[0]==m for h in lr[q] for v in lr[q][h]]
    ck(all(0 <= v <= 1 for v in allv), f"late {m}: all fractions in [0,1]")
    # median identity (approximate -- quantiles are derived from scenarios)
    med_id = u[9] - (sum(lr[(m,"late_report_fraction")][h][9] for h in ("+1","+2","+3","+4"))
                     + lr[(m,"still_unreported_fraction")]["+4"][9])
    notes.append(f"NOTE  late {m}: median identity residual = {med_id:+.4f} "
                 f"(exact on every scenario; medians need not add)")

print("\n".join(notes))
print()
if fails:
    print("\n".join(fails)); print(f"\n{len(fails)} FAILURES"); sys.exit(1)
print(f"ALL {len(notes)} CHECKS PASSED")
