#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-10-13_full.csv.
Validates the schema, the frame, every ordering and range rule, and the
coherence identities (approximately on the published medians, exactly on the
underlying draws - the latter is asserted inside the model script itself).
"""
import csv
import datetime as dt
import json
import os
import sys

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-10-13_future-underreporting-full"
CSV = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-13_full.csv")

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


frame = json.load(open(os.path.join(CODE, f"{TAG}_frame.json")))
con, anc = frame["contract"], frame["anchor"]

raw = open(CSV).read().rstrip("\n").split("\n")
ck(raw[0] == HEADER, "header does not match exactly")
rows = list(csv.DictReader(open(CSV)))
ck(len(rows) == 18, f"expected 18 rows, got {len(rows)}")

# ---- frame facts, independently recomputed from the processed series
import csv as _csv
cases, deaths = {}, {}
for r in _csv.DictReader(open(os.path.join(ROOT, "data", "processed",
                                            "DRC_numerical_data_daily.csv"))):
    if r["nom"] != "DRC":
        continue
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"].strip():
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip():
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
anchor_date = max(max(cases), max(deaths))
fd = dt.date.fromisoformat(con["forecast_date"])
cwe = fd - dt.timedelta(days=(fd.weekday() + 1) % 7)
ck(fd == dt.date(2026, 10, 13), "forecast_date is not the runtime-contract date")
ck(anchor_date == dt.date(2026, 10, 10), f"anchor_date recomputed as {anchor_date}")
ck(cwe == dt.date(2026, 10, 11), f"current_week_ending recomputed as {cwe}")
ck(cwe.weekday() == 6, "current_week_ending is not a Sunday")
ck(anchor_date <= fd, "anchor_date is after forecast_date")
ck(anc["cumulative_confirmed_cases"] == cases[anchor_date] == 8978, "anchor cases mismatch")
ck(anc["cumulative_confirmed_deaths"] == deaths[anchor_date] == 4336, "anchor deaths mismatch")
ck(frame["observed_cohort_volume"]["narrative_matches_csv"],
   "narrative reconstruction does not reconcile with the processed series")
ck(all(r["match_cases"] and r["match_deaths"]
       for r in frame["narrative_series_reconciliation"]),
   "narrative cumulatives disagree with the CSV on a day the CSV reports")
ck(frame["lab_identity_check"]["cohort_matches"] ==
   frame["lab_identity_check"]["cohort_rows"] == 6, "laboratory identity does not hold 6/6")
ck(con["cut0_data_day_is_anchor"] and con["cut0_sitrep_published_in_corpus"],
   "cut_0 is not an observed publication coinciding with the anchor")
ck(frame["backlog_dump_screen"]["cases"]["exceedances_in_cohort_week"] == 0
   and frame["backlog_dump_screen"]["deaths"]["exceedances_in_cohort_week"] == 0,
   "backlog-dump exceedance inside the cohort week")

# ---- row-level schema
want = {("cases", "unreported_this_week", "0"), ("deaths", "unreported_this_week", "0")}
for m in ("cases", "deaths"):
    for q in ("late_report_fraction", "still_unreported_fraction"):
        for k in range(1, 5):
            want.add((m, q, f"+{k}"))
seen = set()
for r in rows:
    ck(r["forecast_date"] == "2026-10-13", "bad forecast_date")
    ck(r["anchor_date"] == "2026-10-10", "bad anchor_date")
    ck(r["current_week_ending"] == "2026-10-11", "bad current_week_ending")
    ck(r["country"] == "DRC", "country is not DRC")
    ck(r["metric"] in ("cases", "deaths"), "bad metric")
    key = (r["metric"], r["quantity"], r["horizon"])
    ck(key not in seen, f"duplicate row {key}")
    seen.add(key)
    k = 0 if r["horizon"] == "0" else int(r["horizon"])
    ck((r["horizon"] == "0") == (r["quantity"] == "unreported_this_week"),
       f"horizon/quantity mismatch {key}")
    ck(r["horizon_week_ending"] == (cwe + dt.timedelta(days=7 * k)).isoformat(),
       f"bad horizon_week_ending {key}")
    vals = [r[c] for c in QCOLS]
    ck(all(len(v.split(".")[1]) == 3 for v in vals), f"not 3 decimals {key}")
    fv = [float(v) for v in vals]
    ck(all(0.0 <= v <= 1.0 for v in fv), f"value outside [0,1] {key}")
    ck(all(a <= b + 1e-12 for a, b in zip(fv, fv[1:])), f"quantiles not ascending {key}")
ck(seen == want, "row key set does not match the required 18 keys")

# ---- coherence
tab = {(r["metric"], r["quantity"], r["horizon"]): {c: float(r[c]) for c in QCOLS} for r in rows}
resid = {}
for m in ("cases", "deaths"):
    u = tab[(m, "unreported_this_week", "0")]["median"]
    lates = [tab[(m, "late_report_fraction", f"+{k}")]["median"] for k in range(1, 5)]
    s4 = tab[(m, "still_unreported_fraction", "+4")]["median"]
    resid[m] = {"identity_A_residual": round(u - (sum(lates) + s4), 4)}
    ck(abs(resid[m]["identity_A_residual"]) < 0.05,
       f"{m}: sum of late medians + still_+4 differs from unreported_this_week by "
       f"{resid[m]['identity_A_residual']:+.3f}")
    for k in range(1, 5):
        s = tab[(m, "still_unreported_fraction", f"+{k}")]["median"]
        r2 = u - sum(lates[:k]) - s
        resid[m][f"identity_B_residual_+{k}"] = round(r2, 4)
        ck(abs(r2) < 0.05, f"{m}: still_+{k} identity residual {r2:+.3f}")
    # monotone and bounded at EVERY quantile level
    for c in QCOLS:
        prev = tab[(m, "unreported_this_week", "0")][c]
        for k in range(1, 5):
            v = tab[(m, "still_unreported_fraction", f"+{k}")][c]
            ck(v <= prev + 1e-12,
               f"{m}: still_+{k} > still_+{k - 1} (or > unreported) at {c}")
            prev = v

print(f"checks run: {checks}")
print("median identity residuals:", json.dumps(resid))
if fails:
    print(f"FAILED ({len(fails)}):")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("PASSED (0 failures)")
