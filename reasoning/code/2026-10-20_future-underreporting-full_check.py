#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/2026-10-20_full.csv.

Re-derives the frame independently from data/processed/DRC_numerical_data_daily.csv
(it does not trust the frame JSON for the dates or the anchor) and asserts every
structural and coherence requirement of the deliverable.
"""
import csv
import datetime as dt
import json
import os
import sys

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-20_future-underreporting-full"
CSVP = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-20_full.csv")

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = HEADER.split(",")[8:]

fails, checks = [], 0


def ck(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)


# ---------------------------------------------------------------- independent frame
FD = dt.date(2026, 10, 20)
rows = []
with open(os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        rows.append((dt.date.fromisoformat(r["date"]),
                     r["national_cumulative_confirmed_cases"].strip(),
                     r["national_cumulative_confirmed_deaths"].strip()))
rows.sort()
cwe = FD - dt.timedelta(days=(FD.weekday() + 1) % 7)
anchor_date = max(d for d, c, k in rows if d <= FD and (c or k))
anchor_cases = [int(c) for d, c, k in rows if d <= anchor_date and c][-1]
anchor_deaths = [int(k) for d, c, k in rows if d <= anchor_date and k][-1]

ck(cwe.weekday() == 6, "current_week_ending is not a Sunday")
ck(cwe == dt.date(2026, 10, 18), f"current_week_ending {cwe}")
ck(anchor_date == dt.date(2026, 10, 18), f"anchor_date {anchor_date}")
ck(anchor_date <= FD, "anchor_date after forecast_date")
ck((anchor_cases, anchor_deaths) == (9552, 4602), f"anchor {anchor_cases}/{anchor_deaths}")

# ---------------------------------------------------------------- the CSV
text = open(CSVP).read().rstrip("\n").split("\n")
ck(text[0] == HEADER, "header mismatch")
ck(len(text) - 1 == 18, f"row count {len(text) - 1}")

recs = list(csv.DictReader(text))
seen = set()
for r in recs:
    key = (r["metric"], r["quantity"], r["horizon"])
    ck(key not in seen, f"duplicate row {key}")
    seen.add(key)
    ck(r["forecast_date"] == "2026-10-20", "forecast_date")
    ck(r["anchor_date"] == anchor_date.isoformat(), "anchor_date in CSV")
    ck(r["current_week_ending"] == cwe.isoformat(), "current_week_ending in CSV")
    ck(r["country"] == "DRC", "country")
    ck(r["metric"] in ("cases", "deaths"), "metric")
    ck(r["quantity"] in ("unreported_this_week", "late_report_fraction",
                         "still_unreported_fraction"), "quantity")
    if r["quantity"] == "unreported_this_week":
        ck(r["horizon"] == "0", "horizon of unreported_this_week")
        k = 0
    else:
        ck(r["horizon"] in ("+1", "+2", "+3", "+4"), "horizon")
        k = int(r["horizon"])
    ck(r["horizon_week_ending"] == (cwe + dt.timedelta(days=7 * k)).isoformat(),
       f"horizon_week_ending {r['horizon_week_ending']}")
    vals = []
    for c in QCOLS:
        s = r[c]
        ck(len(s.split(".")[-1]) == 3 and s.count(".") == 1, f"3dp formatting {c}={s}")
        v = float(s)
        ck(0.0 <= v <= 1.0, f"range {c}={s}")
        vals.append(v)
    ck(all(vals[i] <= vals[i + 1] + 1e-12 for i in range(len(vals) - 1)),
       f"quantile ordering on {key}")

expected = {(m, "unreported_this_week", "0") for m in ("cases", "deaths")}
for m in ("cases", "deaths"):
    for k in range(1, 5):
        expected.add((m, "late_report_fraction", f"+{k}"))
        expected.add((m, "still_unreported_fraction", f"+{k}"))
ck(seen == expected, "row key set")

# ---------------------------------------------------------------- coherence
tab = {(r["metric"], r["quantity"], r["horizon"]): [float(r[c]) for c in QCOLS] for r in recs}
for m in ("cases", "deaths"):
    u = tab[(m, "unreported_this_week", "0")]
    for qi in range(len(QCOLS)):
        prev = u[qi]
        for k in range(1, 5):
            s = tab[(m, "still_unreported_fraction", f"+{k}")][qi]
            ck(s <= prev + 1e-9,
               f"{m}: still_+{k} not <= previous at quantile {QCOLS[qi]}")
            prev = s
    med = QCOLS.index("median")
    lhs = u[med]
    rhs = sum(tab[(m, "late_report_fraction", f"+{k}")][med] for k in range(1, 5)) \
        + tab[(m, "still_unreported_fraction", "+4")][med]
    ck(abs(lhs - rhs) <= 0.03, f"{m}: median identity residual {rhs - lhs:+.4f}")
    print(f"{m:7s} median identity: unreported {lhs:.3f} vs sum(late)+still_+4 {rhs:.3f} "
          f"(residual {rhs - lhs:+.4f})")

# ---------------------------------------------------------------- frame / model agreement
frame = json.load(open(os.path.join(CODE, f"{TAG}_frame.json")))
diag = json.load(open(os.path.join(CODE, f"{TAG}_diagnostics.json")))
con = frame["contract"]
ck(con["current_week_ending"] == cwe.isoformat(), "frame current_week_ending")
ck(frame["anchor"]["cumulative_confirmed_cases"] == anchor_cases, "frame anchor cases")
ck(frame["anchor"]["cumulative_confirmed_deaths"] == anchor_deaths, "frame anchor deaths")
ck(con["cut0_data_day_is_anchor"], "cut_0 data day is the anchor")
ck(con["cut0_data_day_is_current_week_ending"], "cut_0 data day is current_week_ending")
ck(con["cohort_week_fully_observed"], "cohort report week fully observed")
ck(frame["right_truncation"]["observed_report_days_in_cohort_week"] == 7, "7 report days")
ck(sum(1 for v in frame["cohort_week_daily"].values() if v["death_split_closes"]) == 7,
   "death split closes 7/7")
ck(frame["lab_identity_check"]["n_identical"] == 6 and frame["lab_identity_check"]["n"] == 7,
   "laboratory identity 6/7 exact")
ck(max(v["difference"] for v in frame["lab_identity_check"]["days"].values()) == 2,
   "laboratory identity residual is the two Nord-Ubangi confirmations")
ck(frame["backlog_dump_screen"]["cases"]["high_exceedances"] == [], "no case backlog dump")
ck(frame["backlog_dump_screen"]["deaths"]["high_exceedances"] == [], "no death backlog dump")
ck(frame["cohort_week_total"] == {"cases": 486, "deaths": 221}, "cohort week total")
ck(diag["cuts_days_after_cohort_monday"]["0"] == 6, "model cut_0")
ck(abs(diag["headline"]["cases"]["unreported_this_week_median"]
       - tab[("cases", "unreported_this_week", "0")][QCOLS.index("median")]) < 1e-3,
   "diagnostics vs CSV, cases")
ck(abs(diag["headline"]["deaths"]["unreported_this_week_median"]
       - tab[("deaths", "unreported_this_week", "0")][QCOLS.index("median")]) < 1e-3,
   "diagnostics vs CSV, deaths")

sens = json.load(open(os.path.join(CODE, f"{TAG}_sensitivity.json")))
for m, (u, s) in sens["_notes"]["ALL_as_prev_target_2026_10_13_published"].items():
    ck(abs(sens["ALL_as_prev"][m]["unreported_this_week"] - u) <= 0.005,
       f"architecture check {m} unreported {sens['ALL_as_prev'][m]['unreported_this_week']} vs {u}")
    ck(abs(sens["ALL_as_prev"][m]["still_plus4"] - s) <= 0.005,
       f"architecture check {m} still_+4")

print(f"\n{checks} checks, {'PASSED (0 failures)' if not fails else 'FAILED'}")
for f in fails:
    print("  FAIL:", f)
sys.exit(1 if fails else 0)
