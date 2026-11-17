#!/usr/bin/env python3
"""
2026-11-17 combined forecast — self-check on the five written CSVs.

Checks: exact headers, row counts, shared-frame columns identical across files,
interval ordering, Numbers identities, turning-point identities, spillover monotonicity
and ANY bounds, underreporting transforms, late-reporting monotonicity, and the
cross-deliverable relationships of Step 4 that are arithmetic.
"""
import csv, json, os, sys, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "reasoning", "code")
FRAME = json.load(open(os.path.join(CODE, "2026-11-17_all-forecast-full_frame.json")))
FD = FRAME["forecast_date"]
AN = FRAME["anchor_date"]
CWE = FRAME["current_week_ending"]
HOR = {h["horizon"]: h for h in FRAME["horizons"]}

QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10",
      "median","hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]

HEADERS = {
 "numbers": ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
             "horizon_date," + ",".join(QL)),
 "turning_points": ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
                    "horizon_date,probability"),
 "spread": ("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
            "event,horizon,horizon_date,probability"),
 "underreporting": "forecast_date,anchor_date,country,metric,quantity," + ",".join(QL),
 "future_underreporting": ("forecast_date,anchor_date,current_week_ending,country,metric,"
                           "quantity,horizon,horizon_week_ending," + ",".join(QL)),
}
NROWS = dict(numbers=16, turning_points=40, spread=80, underreporting=6,
             future_underreporting=18)

fails, notes = [], []
def ck(cond, msg):
    (notes if cond else fails).append(("OK  " if cond else "FAIL") + "  " + msg)

def load(sub):
    p = os.path.join(ROOT, "forecasts", "all", sub, f"{FD}_full.csv")
    with open(p) as f:
        head = f.readline().rstrip("\n")
        rows = list(csv.DictReader(f, fieldnames=head.split(",")))
    return head, rows, p

data = {}
for sub in HEADERS:
    head, rows, p = load(sub)
    data[sub] = rows
    ck(head == HEADERS[sub], f"{sub}: header exact")
    ck(len(rows) == NROWS[sub], f"{sub}: {len(rows)} rows (expected {NROWS[sub]})")

# ---- shared-frame columns identical everywhere
for sub, rows in data.items():
    ck(all(r["forecast_date"] == FD for r in rows), f"{sub}: forecast_date == {FD}")
    ck(all(r["anchor_date"] == AN for r in rows), f"{sub}: anchor_date == {AN}")
    if "days_from_anchor" in rows[0]:
        ck(all(int(r["days_from_anchor"]) == HOR[r["horizon"]]["days_from_anchor"] for r in rows),
           f"{sub}: days_from_anchor matches the frame")
    if "horizon_date" in rows[0]:
        ck(all(r["horizon_date"] == HOR[r["horizon"]]["horizon_date"] for r in rows),
           f"{sub}: horizon_date matches the frame")
for r in data["future_underreporting"]:
    pass
ck(all(r["current_week_ending"] == CWE for r in data["future_underreporting"]),
   f"future_underreporting: current_week_ending == {CWE}")
ck(all(r["horizon_week_ending"] == (CWE if r["horizon"] == "0" else HOR[r["horizon"]]["horizon_date"])
       for r in data["future_underreporting"]),
   "future_underreporting: horizon_week_ending == horizon_date at the same +k")

# ---- interval ordering everywhere
def ordered(r):
    v = [float(r[q]) for q in QL]
    return all(a <= b + 1e-12 for a, b in zip(v, v[1:]))
for sub in ("numbers", "underreporting", "future_underreporting"):
    ck(all(ordered(r) for r in data[sub]), f"{sub}: lo90<=...<=median<=...<=hi90 on every row")

# ---- Numbers
num = data["numbers"]
A_C, A_D = FRAME["anchor_cases"], FRAME["anchor_deaths"]
ck(all(r["country"] == "DRC" for r in num), "numbers: country == DRC")
for metric, anc in (("cases", A_C), ("deaths", A_D)):
    cums = sorted([r for r in num if r["metric"] == metric and r["type"] == "cumulative"],
                  key=lambda r: r["horizon"])
    ck(all(float(r[q]) >= anc for r in cums for q in QL), f"numbers/{metric}: cumulative >= anchor")
    for a, b in zip(cums, cums[1:]):
        ck(all(float(b[q]) >= float(a[q]) for q in QL),
           f"numbers/{metric}: cumulative non-decreasing {a['horizon']}->{b['horizon']}")
    n1 = next(r for r in num if r["metric"] == metric and r["type"] == "new" and r["horizon"] == "+1")
    c1 = next(r for r in num if r["metric"] == metric and r["type"] == "cumulative" and r["horizon"] == "+1")
    ck(all(abs(float(c1[q]) - (anc + float(n1[q]))) < 1e-9 for q in QL),
       f"numbers/{metric}: +1 cumulative == anchor + +1 new at all 19 levels")
ck(all(float(r[q]) >= 0 and float(r[q]) == int(float(r[q])) for r in num for q in QL),
   "numbers: non-negative integers")

# ---- Turning points
tp = data["turning_points"]
ck(set(r["metric"] for r in tp) == {"cases", "deaths"}, "turning_points: two metrics")
for metric in ("cases", "deaths"):
    for h in HOR:
        sel = {r["event"]: float(r["probability"]) for r in tp
               if r["metric"] == metric and r["horizon"] == h}
        ck(len(sel) == 5, f"tp/{metric}{h}: five events")
        ck(abs(sel["continued_trend"] + sel["any_substantial_change"] - 1.0) < 1e-9,
           f"tp/{metric}{h}: continued + any == 1")
        ck(abs(sel["any_substantial_change"]
               - (sel["plateau"] + sel["peak_decline"] + sel["reacceleration"])) < 1e-9,
           f"tp/{metric}{h}: any == plateau + peak_decline + reacceleration")
        ck(all(0.0 <= v <= 1.0 for v in sel.values()), f"tp/{metric}{h}: in [0,1]")
ck(all(len(r["probability"].split(".")[1]) == 2 for r in tp), "turning_points: 2 dp")

# ---- Spillover
sp = data["spread"]
NB = ["Angola","Burundi","Central African Republic","Republic of the Congo","Rwanda",
      "South Sudan","Tanzania","Uganda","Zambia"]
ck(set(r["neighbour_country"] for r in sp) == set(NB) | {"ANY_NEIGHBOUR"},
   "spread: neighbour set exactly the nine land-border neighbours + ANY_NEIGHBOUR")
ck(all(r["source_countries"] == "DRC" for r in sp), "spread: source_countries == DRC")
P = {}
for r in sp:
    P[(r["neighbour_country"], r["event"], r["horizon"])] = float(r["probability"])
for nb in NB + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        v = [P[(nb, ev, f"+{k}")] for k in range(1, 5)]
        ck(all(a <= b + 1e-12 for a, b in zip(v, v[1:])), f"spread/{nb}/{ev}: non-decreasing")
        ck(all(0.0 <= x <= 1.0 for x in v), f"spread/{nb}/{ev}: in [0,1]")
    for k in range(1, 5):
        ck(P[(nb, "local_transmission", f"+{k}")] <= P[(nb, "imported_case", f"+{k}")] + 1e-12,
           f"spread/{nb}+{k}: local <= imported")
for ev in ("imported_case", "local_transmission"):
    for k in range(1, 5):
        mx = max(P[(nb, ev, f"+{k}")] for nb in NB)
        sm = min(1.0, sum(P[(nb, ev, f"+{k}")] for nb in NB))
        a = P[("ANY_NEIGHBOUR", ev, f"+{k}")]
        ck(mx - 1e-12 <= a <= sm + 1e-12, f"spread/ANY/{ev}+{k}: {mx} <= {a} <= {round(sm,3)}")
ck(all(len(r["probability"].split(".")[1]) == 3 for r in sp), "spread: 3 dp")

# ---- Underreporting: coherent transforms
ur = data["underreporting"]
for metric in ("cases", "deaths"):
    rep = next(r for r in ur if r["metric"] == metric and r["quantity"] == "reporting_rate")
    und = next(r for r in ur if r["metric"] == metric and r["quantity"] == "underreporting_rate")
    fac = next(r for r in ur if r["metric"] == metric and r["quantity"] == "underreporting_factor")
    for i, q in enumerate(QL):
        qm = QL[len(QL) - 1 - i]              # mirrored level
        ck(abs(float(und[q]) - (1.0 - float(rep[qm]))) <= 0.0011,
           f"underreporting/{metric}: und[{q}] == 1 - rep[{qm}]")
        ck(abs(float(fac[q]) - 1.0 / float(rep[qm])) <= 0.011,
           f"underreporting/{metric}: fac[{q}] == 1/rep[{qm}]")
    ck(0 < float(rep["lo90"]) and float(rep["hi90"]) <= 1.0,
       f"underreporting/{metric}: reporting_rate in (0,1]")

# ---- Late reporting
fu = data["future_underreporting"]
for metric in ("cases", "deaths"):
    u0 = next(r for r in fu if r["metric"] == metric and r["quantity"] == "unreported_this_week")
    ck(u0["horizon"] == "0", f"late/{metric}: unreported_this_week at horizon 0")
    prev = None
    for k in range(1, 5):
        s = next(r for r in fu if r["metric"] == metric
                 and r["quantity"] == "still_unreported_fraction" and r["horizon"] == f"+{k}")
        ck(all(float(s[q]) <= float(u0[q]) + 1e-12 for q in QL),
           f"late/{metric}+{k}: still <= unreported_this_week at every level")
        if prev is not None:
            ck(all(float(s[q]) <= float(prev[q]) + 1e-12 for q in QL),
               f"late/{metric}+{k}: still non-increasing in k at every level")
        prev = s
    ck(all(0.0 <= float(r[q]) <= 1.0 for r in fu if r["metric"] == metric for q in QL),
       f"late/{metric}: fractions in [0,1]")
    # identity at the median (approximate by construction)
    lates = [float(next(r for r in fu if r["metric"] == metric
                        and r["quantity"] == "late_report_fraction"
                        and r["horizon"] == f"+{k}")["median"]) for k in range(1, 5)]
    s4 = float(next(r for r in fu if r["metric"] == metric
                    and r["quantity"] == "still_unreported_fraction"
                    and r["horizon"] == "+4")["median"])
    gap = float(u0["median"]) - (sum(lates) + s4)
    notes.append(f"NOTE  late/{metric}: median identity gap = {gap:+.4f} "
                 f"(exact on every scenario; quantiles of sums != sums of quantiles)")

# ---- Step-4 arithmetic that can be checked here
ud = json.load(open(os.path.join(CODE, "2026-11-17_all-forecast-full_underreporting.json")))
for metric in ("cases", "deaths"):
    rep_med = float(next(r for r in ur if r["metric"] == metric
                         and r["quantity"] == "reporting_rate")["median"])
    for k in range(1, 5):
        s = float(next(r for r in fu if r["metric"] == metric
                       and r["quantity"] == "still_unreported_fraction"
                       and r["horizon"] == f"+{k}")["median"])
        notes.append(f"NOTE  cohort {metric} reported by +{k}: "
                     f"{rep_med:.3f} x (1 - {s:.3f}) = {rep_med*(1-s):.3f} of true")

print("\n".join(notes))
print()
if fails:
    print("\n".join(fails))
    print(f"\n{len(fails)} CHECK(S) FAILED")
    sys.exit(1)
print(f"ALL {len(notes)} CHECKS PASSED (notes included)")
