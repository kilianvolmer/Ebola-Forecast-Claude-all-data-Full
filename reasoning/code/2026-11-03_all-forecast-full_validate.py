#!/usr/bin/env python3
"""Self-check for the 2026-11-03 combined BDBV forecast set (forecasts/all/).

The repository's scripts/bdbv2026_validate_all.py is hard-wired to the
2026-07-28 round (forecast_date, anchor, a two-country spec with 12/36-row
underreporting files and Kenya in the neighbour list) and therefore does not
apply to this round; it is reproduced here against this round's spec.
"""
import csv, json, math, sys, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
OUT  = ROOT / "forecasts" / "all"
FD, AD, CWE = "2026-11-03", "2026-10-31", "2026-11-01"
HD  = {"+1": "2026-11-08", "+2": "2026-11-15", "+3": "2026-11-22", "+4": "2026-11-29"}
DFA = {"+1": "8", "+2": "15", "+3": "22", "+4": "29"}
ANCH = {"cases": 10467, "deaths": 5103}
NB = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
      "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
QN = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
ok = True


def chk(cond, msg):
    global ok
    if not cond:
        ok = False
        print("  FAIL:", msg)


def rd(sub):
    f = OUT / sub / f"{FD}_full.csv"
    rows = list(csv.DictReader(open(f)))
    header = open(f).readline().strip()
    return f, rows, header


def asc(r, label, cast=float):
    v = [cast(r[q]) for q in QN]
    for i in range(1, len(v)):
        chk(v[i] >= v[i - 1] - 1e-12, f"{label}: interval not ascending at {QN[i]} ({v})")
    return v


# ------------------------------------------------------------------ anchor
ser = {}
for r in csv.DictReader(open(ROOT / "data/processed/DRC_numerical_data_daily.csv")):
    if r["date"] == AD:
        ser = {"cases": int(r["national_cumulative_confirmed_cases"]),
               "deaths": int(r["national_cumulative_confirmed_deaths"])}
chk(ser == ANCH, f"anchor values do not match the in-repo series: {ser} vs {ANCH}")
print(f"[anchor] {AD}: confirmed cases {ser['cases']}, confirmed deaths {ser['deaths']}"
      "  (data/processed/DRC_numerical_data_daily.csv)")

# ---------------------------------------------------------------- 3.1 numbers
f, rows, hdr = rd("numbers")
chk(hdr == "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
           "horizon_date," + ",".join(QN), "numbers header")
chk(len(rows) == 16, f"numbers rows {len(rows)} != 16")
newq, cumq = {}, {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "numbers frame")
    chk(r["horizon_date"] == HD[r["horizon"]] and r["days_from_anchor"] == DFA[r["horizon"]],
        "numbers horizon mapping")
    chk(r["country"] == "DRC", "numbers country")
    v = asc(r, f"numbers {r['metric']}/{r['type']}/{r['horizon']}", int)
    chk(all(x >= 0 for x in v), "numbers negative")
    (newq if r["type"] == "new" else cumq)[(r["metric"], r["horizon"])] = v
for m in ("cases", "deaths"):
    for i, h in enumerate(["+1", "+2", "+3", "+4"]):
        chk(all(x >= ANCH[m] for x in cumq[(m, h)]), f"cumulative {m} {h} below anchor")
        if i:
            prev = cumq[(m, ["+1", "+2", "+3", "+4"][i - 1])]
            chk(all(a >= b for a, b in zip(cumq[(m, h)], prev)),
                f"cumulative {m} {h} not non-decreasing")
    chk(cumq[(m, "+1")] == [ANCH[m] + x for x in newq[(m, "+1")]],
        f"+1 cumulative != anchor + +1 new at every quantile ({m})")
print(f"[numbers] {f}  {len(rows)} rows")
for m in ("cases", "deaths"):
    print(f"    {m:<7} new medians  " + " ".join(f"{newq[(m,h)][9]:>6}" for h in HD)
          + "   cumulative medians " + " ".join(f"{cumq[(m,h)][9]:>6}" for h in HD))

# ---------------------------------------------------------- 3.2 turning points
f, rows, hdr = rd("turning_points")
chk(hdr == "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
           "horizon_date,probability", "turning_points header")
chk(len(rows) == 40, f"turning_points rows {len(rows)} != 40")
tp = {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "tp frame")
    chk(r["horizon_date"] == HD[r["horizon"]] and r["days_from_anchor"] == DFA[r["horizon"]],
        "tp horizon mapping")
    chk(r["country"] == "DRC", "tp country")
    p = float(r["probability"])
    chk(0.0 <= p <= 1.0, "tp probability range")
    chk(len(r["probability"].split(".")[1]) == 2, "tp not 2 dp")
    tp[(r["metric"], r["event"], r["horizon"])] = p
for m in ("cases", "deaths"):
    for h in HD:
        s = tp[(m, "plateau", h)] + tp[(m, "peak_decline", h)] + tp[(m, "reacceleration", h)]
        chk(abs(s - tp[(m, "any_substantial_change", h)]) < 1e-9,
            f"any != plateau+peak+reaccel ({m} {h})")
        chk(abs(tp[(m, "continued_trend", h)] + tp[(m, "any_substantial_change", h)] - 1.0) < 1e-9,
            f"continued + any != 1 ({m} {h})")
print(f"[turning_points] {f}  {len(rows)} rows")
for m in ("cases", "deaths"):
    print(f"    {m:<7} continued " + " ".join(f"{tp[(m,'continued_trend',h)]:.2f}" for h in HD)
          + " | any " + " ".join(f"{tp[(m,'any_substantial_change',h)]:.2f}" for h in HD)
          + " | plateau " + " ".join(f"{tp[(m,'plateau',h)]:.2f}" for h in HD)
          + " | peak " + " ".join(f"{tp[(m,'peak_decline',h)]:.2f}" for h in HD)
          + " | reaccel " + " ".join(f"{tp[(m,'reacceleration',h)]:.2f}" for h in HD))

# ----------------------------------------------------------------- 3.3 spread
f, rows, hdr = rd("spread")
chk(hdr == "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
           "event,horizon,horizon_date,probability", "spread header")
chk(len(rows) == 80, f"spread rows {len(rows)} != 80")
sp = {}
for r in rows:
    chk(r["source_countries"] == "DRC", "spread source country")
    chk(r["neighbour_country"] != "DRC", "DRC appears as a neighbour row")
    chk(r["horizon_date"] == HD[r["horizon"]] and r["days_from_anchor"] == DFA[r["horizon"]],
        "spread horizon mapping")
    chk(len(r["probability"].split(".")[1]) == 3, "spread not 3 dp")
    sp[(r["neighbour_country"], r["event"], r["horizon"])] = float(r["probability"])
names = sorted({r["neighbour_country"] for r in rows})
chk(names == sorted(NB + ["ANY_NEIGHBOUR"]), f"neighbour set mismatch: {names}")
for n in NB + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        v = [sp[(n, ev, h)] for h in ["+1", "+2", "+3", "+4"]]
        chk(all(b >= a for a, b in zip(v, v[1:])), f"{n}/{ev} not non-decreasing: {v}")
        chk(all(0 <= x <= 1 for x in v), f"{n}/{ev} out of range")
    for h in HD:
        chk(sp[(n, "local_transmission", h)] <= sp[(n, "imported_case", h)] + 1e-12,
            f"{n} local > imported at {h}")
for ev in ("imported_case", "local_transmission"):
    for h in HD:
        mx = max(sp[(n, ev, h)] for n in NB)
        sm = min(1.0, sum(sp[(n, ev, h)] for n in NB))
        a = sp[("ANY_NEIGHBOUR", ev, h)]
        chk(mx - 1e-12 <= a <= sm + 1e-12, f"ANY bound violated {ev} {h}: {mx} {a} {sm}")
print(f"[spread] {f}  {len(rows)} rows")
print("    ANY imported " + " ".join(f"{sp[('ANY_NEIGHBOUR','imported_case',h)]:.3f}" for h in HD)
      + " | ANY local " + " ".join(f"{sp[('ANY_NEIGHBOUR','local_transmission',h)]:.3f}" for h in HD)
      + " | Uganda imported " + " ".join(f"{sp[('Uganda','imported_case',h)]:.3f}" for h in HD))

# --------------------------------------------------------- 3.4 underreporting
f, rows, hdr = rd("underreporting")
chk(hdr == "forecast_date,anchor_date,country,metric,quantity," + ",".join(QN),
    "underreporting header")
chk(len(rows) == 6, f"underreporting rows {len(rows)} != 6")
U = {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
        "underreporting frame")
    U[(r["metric"], r["quantity"])] = asc(r, f"underreporting {r['metric']}/{r['quantity']}")
for m in ("cases", "deaths"):
    rr, ur, uf = U[(m, "reporting_rate")], U[(m, "underreporting_rate")], U[(m, "underreporting_factor")]
    chk(all(0 < x <= 1 for x in rr), f"reporting_rate out of (0,1] ({m})")
    for i in range(19):
        chk(abs(ur[i] - (1 - rr[18 - i])) < 1.5e-3,
            f"underreporting_rate != 1 - reporting_rate (mirrored) ({m}, q{i})")
        chk(abs(uf[i] - 1.0 / rr[18 - i]) < 1.5e-2,
            f"underreporting_factor != 1/reporting_rate (mirrored) ({m}, q{i})")
print(f"[underreporting] {f}  {len(rows)} rows")
for m in ("cases", "deaths"):
    print(f"    {m:<7} reporting_rate median {U[(m,'reporting_rate')][9]:.3f} "
          f"[90% {U[(m,'reporting_rate')][0]:.3f}-{U[(m,'reporting_rate')][18]:.3f}]  "
          f"factor median {U[(m,'underreporting_factor')][9]:.2f}")

# ------------------------------------------------------- 3.5 late reporting
f, rows, hdr = rd("future_underreporting")
chk(hdr == "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
           "horizon_week_ending," + ",".join(QN), "future_underreporting header")
chk(len(rows) == 18, f"future_underreporting rows {len(rows)} != 18")
L = {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["current_week_ending"] == CWE,
        "late-reporting frame")
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "h0 week ending")
    else:
        chk(r["horizon_week_ending"] == HD[r["horizon"]], "late-reporting horizon mapping")
    v = asc(r, f"late {r['metric']}/{r['quantity']}/{r['horizon']}")
    chk(all(0 <= x <= 1 for x in v), "late-reporting fraction out of [0,1]")
    L[(r["metric"], r["quantity"], r["horizon"])] = v
for m in ("cases", "deaths"):
    u = L[(m, "unreported_this_week", "0")]
    prev = u
    for h in ["+1", "+2", "+3", "+4"]:
        s = L[(m, "still_unreported_fraction", h)]
        chk(all(a <= b + 1e-12 for a, b in zip(s, prev)),
            f"still_unreported not non-increasing ({m} {h})")
        chk(all(a <= b + 1e-12 for a, b in zip(s, u)),
            f"still_unreported > unreported_this_week ({m} {h})")
        prev = s
    med_sum = sum(L[(m, "late_report_fraction", h)][9] for h in ["+1", "+2", "+3", "+4"]) \
        + L[(m, "still_unreported_fraction", "+4")][9]
    print(f"    {m:<7} unreported_this_week median {u[9]:.3f}; "
          f"sum(late medians)+still_+4 median = {med_sum:.3f} "
          f"(median-level residual {u[9]-med_sum:+.3f}; path-wise identity exact)")
    chk(abs(u[9] - med_sum) < 0.05, f"median-level late-reporting identity off by >0.05 ({m})")
print(f"[future_underreporting] {f}  {len(rows)} rows")

# -------------------------------------------- shared frame across all five
cols = {}
for sub in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    for r in csv.DictReader(open(OUT / sub / f"{FD}_full.csv")):
        cols.setdefault("forecast_date", set()).add(r["forecast_date"])
        cols.setdefault("anchor_date", set()).add(r["anchor_date"])
        if "horizon_date" in r:
            cols.setdefault(("dfa", r["horizon"]), set()).add(r["days_from_anchor"])
            cols.setdefault(("hd", r["horizon"]), set()).add(r["horizon_date"])
chk(cols["forecast_date"] == {FD}, "forecast_date differs across CSVs")
chk(cols["anchor_date"] == {AD}, "anchor_date differs across CSVs")
for h in HD:
    chk(cols[("dfa", h)] == {DFA[h]}, f"days_from_anchor differs across CSVs at {h}")
    chk(cols[("hd", h)] == {HD[h]}, f"horizon_date differs across CSVs at {h}")
print("[frame] forecast_date, anchor_date, days_from_anchor and horizon_date identical "
      "across every CSV that carries them")

print("\nALL CHECKS PASSED" if ok else "\nCHECKS FAILED")
sys.exit(0 if ok else 1)
