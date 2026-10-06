#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/2026-10-06_full.csv."""
import csv, datetime as dt, json, os, sys

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSV = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-06_full.csv")
FRAME = os.path.join(ROOT, "reasoning", "code",
                     "2026-10-06_future-underreporting-full_frame.json")
HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = HEADER.split(",")[8:]
fails = []


def ok(cond, msg):
    (print("  ok   " + msg) if cond else fails.append(msg))
    if not cond:
        print("  FAIL " + msg)


raw = open(CSV).read().rstrip("\n").split("\n")
ok(raw[0] == HEADER, "header matches exactly")
rows = list(csv.DictReader(raw))
ok(len(rows) == 18, f"18 rows (got {len(rows)})")

frame = json.load(open(FRAME))
cwe = dt.date.fromisoformat(frame["current_week_ending"])
ok(all(r["forecast_date"] == "2026-10-06" for r in rows), "forecast_date = 2026-10-06 on every row")
ok(all(r["anchor_date"] == frame["anchor_date"] for r in rows),
   f"anchor_date = {frame['anchor_date']} (from the series) on every row")
ok(all(r["current_week_ending"] == frame["current_week_ending"] for r in rows),
   f"current_week_ending = {frame['current_week_ending']} on every row")
ok(all(r["country"] == "DRC" for r in rows), "country = DRC on every row")
ok(frame["anchor_date"] == frame["series_last_date"], "anchor_date is the last date of the series")
ok(cwe.weekday() == 6 and cwe <= dt.date(2026, 10, 6) and cwe > dt.date(2026, 9, 27),
   "current_week_ending is the latest Sunday on or before forecast_date")

want = {("cases", "unreported_this_week", "0"), ("deaths", "unreported_this_week", "0")}
for m in ("cases", "deaths"):
    for q in ("late_report_fraction", "still_unreported_fraction"):
        for k in range(1, 5):
            want.add((m, q, f"+{k}"))
got = {(r["metric"], r["quantity"], r["horizon"]) for r in rows}
ok(got == want, "exactly the 18 required (metric, quantity, horizon) keys, no duplicates")

for r in rows:
    k = 0 if r["horizon"] == "0" else int(r["horizon"][1:])
    ok(r["horizon_week_ending"] == (cwe + dt.timedelta(days=7 * k)).isoformat(),
       f"horizon_week_ending for {r['metric']}/{r['quantity']}/{r['horizon']}")

ok(all(len(r[c].split(".")[1]) == 3 for r in rows for c in QCOLS), "every value has 3 decimals")
ok(all(0.0 <= float(r[c]) <= 1.0 for r in rows for c in QCOLS), "every value in [0,1]")
for r in rows:
    v = [float(r[c]) for c in QCOLS]
    ok(all(a <= b + 1e-12 for a, b in zip(v, v[1:])),
       f"ascending lo90<=...<=hi90 for {r['metric']}/{r['quantity']}/{r['horizon']}")

idx = {(r["metric"], r["quantity"], r["horizon"]): r for r in rows}
for m in ("cases", "deaths"):
    u = idx[(m, "unreported_this_week", "0")]
    for c in QCOLS:
        s = [float(idx[(m, "still_unreported_fraction", f"+{k}")][c]) for k in range(1, 5)]
        ok(all(a >= b - 1e-12 for a, b in zip(s, s[1:])),
           f"{m}: still_unreported non-increasing in k at {c}")
        ok(s[0] <= float(u[c]) + 1e-12,
           f"{m}: still_unreported_+1 <= unreported_this_week at {c}")
    lm = sum(float(idx[(m, "late_report_fraction", f"+{k}")]["median"]) for k in range(1, 5))
    s4 = float(idx[(m, "still_unreported_fraction", "+4")]["median"])
    resid = float(u["median"]) - (lm + s4)
    ok(abs(resid) <= 0.03,
       f"{m}: median identity  unreported({float(u['median']):.3f}) ~ "
       f"sum(late)({lm:.3f}) + still_+4({s4:.3f}); residual {resid:+.3f}")
    for k in range(1, 5):
        lhs = float(idx[(m, "still_unreported_fraction", f"+{k}")]["median"])
        rhs = float(u["median"]) - sum(
            float(idx[(m, "late_report_fraction", f"+{j}")]["median"]) for j in range(1, k + 1))
        ok(abs(lhs - rhs) <= 0.03, f"{m}: median identity for still_+{k}; residual {lhs - rhs:+.3f}")

print()
print("FAILED" if fails else "PASSED", f"({len(fails)} failures)")
sys.exit(1 if fails else 0)
