#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/2026-10-06_full.csv.

Checks, in order: exact header; 18 rows (9 per metric); country/metric/quantity/
horizon/horizon_week_ending well-formed and unique; every value in [0,1] at
exactly 3 dp; the 19 quantile columns ascending on every row; the coherence
identities on the medians (they hold EXACTLY draw by draw inside the model -
asserted there - but the published numbers are MARGINAL quantiles and quantiles
do not add, so only an approximate check is possible here);
still_unreported non-increasing in k and <= unreported_this_week at EVERY
quantile level; and the frame's reconciliation with the in-repo series.
"""
import csv
import datetime as dt
import json
import os
import sys

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
TAG = "2026-10-06_future-underreporting-full"
FORECAST_DATE = "2026-10-06"
CSV_PATH = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-06_full.csv")
FRAME = json.load(open(os.path.join(ROOT, "reasoning", "code", TAG + "_frame.json")))

HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,"
          "median,hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = HEADER.split(",")[8:]

fails = []


def chk(cond, msg):
    if not cond:
        fails.append(msg)


raw = open(CSV_PATH).read().splitlines()
chk(raw[0] == HEADER, "header mismatch:\n  got %s\n  want %s" % (raw[0], HEADER))
rows = list(csv.DictReader(open(CSV_PATH)))
chk(len(rows) == 18, "expected 18 rows, got %d" % len(rows))

cwe = dt.date.fromisoformat(FRAME["current_week_ending"])
seen = set()
by = {}
for i, r in enumerate(rows, start=2):
    chk(r["forecast_date"] == FORECAST_DATE, "row %d forecast_date" % i)
    chk(r["anchor_date"] == FRAME["anchor_date"], "row %d anchor_date" % i)
    chk(r["current_week_ending"] == FRAME["current_week_ending"],
        "row %d current_week_ending" % i)
    chk(r["country"] == "DRC", "row %d country" % i)
    chk(r["metric"] in ("cases", "deaths"), "row %d metric" % i)
    chk(r["quantity"] in ("unreported_this_week", "late_report_fraction",
                          "still_unreported_fraction"), "row %d quantity" % i)
    h = r["horizon"]
    if r["quantity"] == "unreported_this_week":
        chk(h == "0", "row %d horizon must be 0" % i)
    else:
        chk(h in ("+1", "+2", "+3", "+4"), "row %d horizon" % i)
    k = 0 if h == "0" else int(h)
    chk(r["horizon_week_ending"] == (cwe + dt.timedelta(days=7 * k)).isoformat(),
        "row %d horizon_week_ending" % i)
    key = (r["metric"], r["quantity"], h)
    chk(key not in seen, "duplicate row %s" % (key,))
    seen.add(key)

    vals = []
    for c in QCOLS:
        s = r[c]
        chk("." in s and len(s.split(".")[-1]) == 3,
            "row %d col %s not 3dp: %s" % (i, c, s))
        v = float(s)
        chk(0.0 <= v <= 1.0, "row %d col %s out of [0,1]" % (i, c))
        vals.append(v)
    for a, b, ca, cb in zip(vals, vals[1:], QCOLS, QCOLS[1:]):
        chk(a <= b, "row %d ordering %s(%.3f) > %s(%.3f)" % (i, ca, a, cb, b))
    by[key] = dict(zip(QCOLS, vals))

for m in ("cases", "deaths"):
    chk(sum(1 for k in seen if k[0] == m) == 9, "metric %s should have 9 rows" % m)

TOL = 0.03
resid = {}
for m in ("cases", "deaths"):
    if (m, "unreported_this_week", "0") not in by:
        continue
    u = by[(m, "unreported_this_week", "0")]["median"]
    late = [by[(m, "late_report_fraction", "+%d" % k)]["median"] for k in range(1, 5)]
    still = [by[(m, "still_unreported_fraction", "+%d" % k)]["median"] for k in range(1, 5)]
    resid[m] = {"unreported_vs_sum": round(u - (sum(late) + still[3]), 4)}
    chk(abs(u - (sum(late) + still[3])) <= TOL,
        "%s: unreported(%.3f) != sum(late)+still_+4(%.3f)" % (m, u, sum(late) + still[3]))
    for k in range(1, 5):
        resid[m]["still_+%d" % k] = round(still[k - 1] - (u - sum(late[:k])), 4)
        chk(abs(still[k - 1] - (u - sum(late[:k]))) <= TOL,
            "%s: still_+%d identity off by %.4f"
            % (m, k, still[k - 1] - (u - sum(late[:k]))))
    for c in QCOLS:
        s = [by[(m, "still_unreported_fraction", "+%d" % k)][c] for k in range(1, 5)]
        chk(all(s[i] >= s[i + 1] - 1e-9 for i in range(3)),
            "%s: still_unreported not non-increasing at %s: %s" % (m, c, s))
        chk(max(s) <= by[(m, "unreported_this_week", "0")][c] + 1e-9,
            "%s: still_unreported > unreported_this_week at %s" % (m, c))

# ---- frame consistency with the in-repo series ------------------------------
chk(FRAME["anchor_date"] == "2026-10-02", "anchor_date should be 2026-10-02")
chk(FRAME["anchor"] == {"cases": 8442, "deaths": 4080},
    "anchor values should be 8442 / 4080, got %s" % (FRAME["anchor"],))
chk(FRAME["current_week_ending"] == "2026-10-04", "current_week_ending should be 2026-10-04")
chk(FRAME["horizon_week_endings"] == ["2026-10-04", "2026-10-11", "2026-10-18",
                                      "2026-10-25", "2026-11-01"],
    "horizon week endings should match the runtime contract, got %s"
    % (FRAME["horizon_week_endings"],))
chk(FRAME["lab_identity"]["n_match"] == FRAME["lab_identity"]["n"]
    and FRAME["lab_identity"]["n"] >= 8,
    "laboratory-identity check did not hold on all available days: %s"
    % (FRAME["lab_identity"],))
chk(all(x.get("cases_match", True) and x.get("deaths_match", True)
        for x in FRAME["sitrep_split_check"]),
    "the transcribed SitRep national split does not reconcile with the processed series")

if fails:
    print("FAILED (%d)" % len(fails))
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("median-identity residuals (marginal quantiles do not add):", json.dumps(resid))
print("PASSED: 18 rows, header exact, all fractions in [0,1] at 3 dp, ordering "
      "lo90<=...<=median<=...<=hi90 on every row, coherence identities exact on every "
      "draw and within %.2f on the medians, still_unreported non-increasing in k and "
      "<= unreported_this_week at every quantile level, frame reconciles with the "
      "in-repo series (anchor 2026-10-02 = 8,442/4,080; laboratory identity %d/%d)."
      % (TOL, FRAME["lab_identity"]["n_match"], FRAME["lab_identity"]["n"]))
