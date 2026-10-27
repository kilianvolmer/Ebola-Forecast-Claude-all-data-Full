#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/2026-10-27_full.csv.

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
TAG = "2026-10-27_future-underreporting-full"
CSVP = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-27_full.csv")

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
FD = dt.date(2026, 10, 27)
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
cohort_monday = cwe - dt.timedelta(days=6)

ck(cwe.weekday() == 6, "current_week_ending is not a Sunday")
ck(cwe == dt.date(2026, 10, 25), f"current_week_ending {cwe}")
ck(anchor_date == dt.date(2026, 10, 24), f"anchor_date {anchor_date}")
ck(anchor_date <= FD, "anchor_date after forecast_date")
ck((anchor_cases, anchor_deaths) == (9964, 4841), f"anchor {anchor_cases}/{anchor_deaths}")
ck((anchor_date - cohort_monday).days == 5, "cut_0 offset from the cohort Monday is not 5")

# series: no backward revision of the previous vintage's anchor
d2 = {d: (c, k) for d, c, k in rows}
ck(d2[dt.date(2026, 10, 18)] == ("9552", "4602"), "2026-10-18 restated since the 2026-10-20 vintage")
ck(d2[dt.date(2026, 10, 11)] == ("9066", "4381"), "2026-10-11 restated")
cum = [(d, int(c)) for d, c, k in rows if c]
ck(all(cum[i][1] >= cum[i - 1][1] for i in range(1, len(cum))), "cumulative cases not monotone")
cumd = [(d, int(k)) for d, c, k in rows if k]
ck(all(cumd[i][1] >= cumd[i - 1][1] for i in range(1, len(cumd))), "cumulative deaths not monotone")
# the two reporting-gap days flagged by the pipeline
for g in (dt.date(2026, 10, 7), dt.date(2026, 10, 8)):
    ck(d2[g] == ("", ""), f"{g} unexpectedly carries a cumulative value")
ck(int(d2[dt.date(2026, 10, 11)][0]) - int(d2[dt.date(2026, 10, 4)][0]) == 463,
   "week-41 total across the 10-07/10-08 gap")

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
    ck(r["forecast_date"] == "2026-10-27", "forecast_date")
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
    if k:
        ck((dt.date.fromisoformat(r["horizon_week_ending"]) - anchor_date).days == 1 + 7 * k,
           f"days_from_anchor at +{k}")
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

# row ordering must mirror the 2026-10-20 deliverable exactly
order = [(r["metric"], r["quantity"], r["horizon"]) for r in recs]
prev_csv = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-20_full.csv")
prev_order = [(r["metric"], r["quantity"], r["horizon"])
              for r in csv.DictReader(open(prev_csv).read().rstrip("\n").split("\n"))]
ck(order == prev_order, "row ordering differs from the 2026-10-20 deliverable")
ck(open(prev_csv).read().split("\n")[0] == HEADER, "previous vintage header differs")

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
ck(con["cohort_monday"] == cohort_monday.isoformat(), "frame cohort_monday")
ck(frame["anchor"]["cumulative_confirmed_cases"] == anchor_cases, "frame anchor cases")
ck(frame["anchor"]["cumulative_confirmed_deaths"] == anchor_deaths, "frame anchor deaths")
ck(con["cut0_data_day_is_anchor"], "cut_0 data day is the anchor")
ck(not con["cohort_week_fully_observed"], "cohort report week is not complete this vintage")
ck(frame["right_truncation"]["n_observed"] == 6, "6 of 7 cohort report-days observed")
ck(frame["right_truncation"]["cohort_report_days_missing"] == ["2026-10-25"], "missing report day")
ck(frame["insp_publication_lag"]["anchor_data_day_published"] <= cwe.isoformat(),
   "the anchor's SitRep was published after current_week_ending")

obs = [d for d in frame["cohort_week_daily"] if d <= anchor_date.isoformat()]
ck(len(obs) == 6, "6 parsed SitRep narratives")
ck(sum(1 for d in obs if frame["cohort_week_daily"][d]["death_split_closes_on_narrative"]) == 6,
   "death split closes 6/6 against INSP's own day total")
ck(sum(1 for d in obs if frame["cohort_week_daily"][d]["deaths_narrative_equals_series"]) == 5,
   "deaths narrative equals series on 5/6")
ck(sum(1 for d in obs if frame["lab_identity_check"][d]["holds"]) == 5,
   "laboratory identity holds on 5/6")
ck(frame["lab_identity_check"]["2026-10-21"]["positives"]
   - frame["lab_identity_check"]["2026-10-21"]["series_increment"] == 10,
   "the 21 October identity break is 10 positives not entering the cumulative")
ck(frame["backlog_dump_screen"]["cases"]["high_exceedances_in_cohort_week"] == [],
   "no case backlog dump")
ck(frame["backlog_dump_screen"]["deaths"]["high_exceedances_in_cohort_week"] == [],
   "no death backlog dump")
ck(frame["cohort_week_partial_from_series"] == {"cases": 412, "deaths": 239, "days_observed": 6},
   "cohort week Mon-Sat total from the series")
ck(frame["who_cross_check"]["agrees_with_series"],
   "WHO external situation report 23 disagrees with the in-repo series")
ck(diag["cuts_days_after_cohort_monday"]["0"] == 5, "model cut_0")
ck(diag["cuts_days_after_cohort_monday"]["4"] == 33, "model cut_4")
ck(abs(diag["headline"]["cases"]["unreported_this_week_median"]
       - tab[("cases", "unreported_this_week", "0")][QCOLS.index("median")]) < 1e-3,
   "diagnostics vs CSV, cases")
ck(abs(diag["headline"]["deaths"]["unreported_this_week_median"]
       - tab[("deaths", "unreported_this_week", "0")][QCOLS.index("median")]) < 1e-3,
   "diagnostics vs CSV, deaths")

# every parameter carries a justification and its previous value
for k, v in diag["params"].items():
    ck(bool(v.get("why")), f"parameter {k} has no justification string")
    ck("prev_vintage" in v, f"parameter {k} does not record its 2026-10-20 value")

# the independent hand-check must reproduce every p_k from the tabulated delay
# CDF, the cut and q, by log-linear interpolation rather than the model's own
# lognormal evaluation
hc = json.load(open(os.path.join(CODE, f"{TAG}_handcheck.json")))
ck(hc["all_within_tolerance"], "hand-check outside its 0.02 tolerance")
for m in ("cases", "deaths"):
    for row in hc["metrics"][m]["p_k"]:
        ck(abs(row["difference"]) <= hc["tolerance"],
           f"hand-check {m} k={row['k']} differs by {row['difference']:+.4f}")
    ck(abs(hc["metrics"][m]["unreported_this_week_hand"]
           - tab[(m, "unreported_this_week", "0")][QCOLS.index("median")]) <= hc["tolerance"],
       f"hand-check {m} headline vs CSV")
ck(hc["structural_ceiling_on_p0"]["cohort_days_with_zero_delay_available"] == [6],
   "only the cohort Sunday has no delay available at cut_0")
ck(hc["inputs"]["cut0_days_after_cohort_monday"] == 5, "hand-check cut_0")

sens = json.load(open(os.path.join(CODE, f"{TAG}_sensitivity.json")))
for m, (u, s) in sens["_note"]["ALL_as_prev_target_2026_10_20_published"].items():
    ck(abs(sens["ALL_as_prev"][m]["unreported_this_week"] - u) <= 0.005,
       f"architecture check {m} unreported {sens['ALL_as_prev'][m]['unreported_this_week']} vs {u}")
    ck(abs(sens["ALL_as_prev"][m]["still_plus4"] - s) <= 0.005,
       f"architecture check {m} still_+4")
# still_unreported must be non-increasing in k inside every scenario too
for name, row in sens.items():
    if name.startswith("_"):
        continue
    for m in ("cases", "deaths"):
        if not row.get(m):
            continue
        ck(row[m]["still_plus4"] <= row[m]["unreported_this_week"] + 1e-9,
           f"{name}/{m}: still_+4 exceeds unreported_this_week")

print(f"\n{checks} checks, {'PASSED (0 failures)' if not fails else 'FAILED'}")
for f in fails:
    print("  FAIL:", f)
sys.exit(1 if fails else 0)
