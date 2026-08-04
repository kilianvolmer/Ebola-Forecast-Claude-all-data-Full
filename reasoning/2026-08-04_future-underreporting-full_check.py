#!/usr/bin/env python3
"""
Self-check for forecasts/future_underreporting/2026-08-04_full.csv, plus the
week-31 arithmetic and the illustrative implied late counts quoted in
reasoning/2026-08-04_future-underreporting-full.md.

Run: python3 2026-08-04_future-underreporting-full_check.py
"""
import csv
import os
from collections import defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(REPO, "forecasts", "future_underreporting",
                        "2026-08-04_full.csv")
DAILY = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

HEADER = ["forecast_date", "anchor_date", "current_week_ending", "country",
          "metric", "quantity", "horizon", "horizon_week_ending",
          "median", "lo50", "hi50", "lo90", "hi90"]

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


# ---------------------------------------------------------------- CSV checks
with open(CSV_PATH) as fh:
    rd = csv.reader(fh)
    hdr = next(rd)
    rows = [r for r in rd]

check(hdr == HEADER, f"header mismatch: {hdr}")

by = defaultdict(dict)
for r in rows:
    (fd, anc, cwe, country, metric, quantity, horizon, hwe,
     med, lo50, hi50, lo90, hi90) = r
    vals = [float(x) for x in (med, lo50, hi50, lo90, hi90)]
    for v in vals:
        check(0.0 <= v <= 1.0, f"out of [0,1]: {r}")
    m, l50, h50, l90, h90 = vals
    check(l90 <= l50 <= m <= h50 <= h90,
          f"quantile ordering violated: {country}/{metric}/{quantity}/{horizon} -> {vals}")
    check(len(med.split(".")[1]) == 3, f"not 3 dp: {r}")
    by[(country, metric)][(quantity, horizon)] = m

counts = defaultdict(int)
for r in rows:
    counts[r[3]] += 1
for c, n in counts.items():
    check(n == 18, f"{c} has {n} rows, expected 18")
check(len(rows) == 18 * len(counts), f"{len(rows)} rows total")

for key, d in by.items():
    u = d[("unreported_this_week", "0")]
    late = [d[("late_report_fraction", f"+{k}")] for k in range(1, 5)]
    still = [d[("still_unreported_fraction", f"+{k}")] for k in range(1, 5)]
    check(abs(u - (sum(late) + still[3])) <= 0.0015,
          f"{key}: u={u:.3f} vs sum(late)+still+4={sum(late)+still[3]:.3f}")
    run = u
    for k in range(4):
        run -= late[k]
        check(abs(run - still[k]) <= 0.0015,
              f"{key}: still_+{k+1} identity: {still[k]:.3f} vs {run:.3f}")
    check(all(still[i] >= still[i + 1] - 1e-9 for i in range(3)),
          f"{key}: still_unreported not non-increasing: {still}")

print("CSV self-check:", "FAILED" if fails else "PASSED")
for f in fails:
    print("  !", f)

# ------------------------------------------------- week-31 arithmetic (repo)
cum = {}
with open(DAILY) as fh:
    for r in csv.DictReader(fh):
        if r["national_cumulative_confirmed_cases"]:
            cum[r["date"]] = (int(r["national_cumulative_confirmed_cases"]),
                              int(r["national_cumulative_confirmed_deaths"]))

weeks = {  # (last report of previous week, last report of this week)
    "wk27 06-29..07-05": ("2026-06-27", "2026-07-05"),
    "wk28 07-06..07-12": ("2026-07-05", "2026-07-12"),
    "wk29 07-13..07-19": ("2026-07-12", "2026-07-19"),
    "wk30 07-20..07-26": ("2026-07-19", "2026-07-26"),
    "wk31 07-27..08-02": ("2026-07-26", "2026-08-02"),
}
print("\nDRC weekly reported increments (from data/processed/DRC_numerical_data_daily.csv):")
for label, (a, b) in weeks.items():
    dc = cum[b][0] - cum[a][0]
    dd = cum[b][1] - cum[a][1]
    print(f"  {label}: +{dc} cases, +{dd} deaths, deaths/cases {dd/dc:.3f}")

# WHO external situation report 11 (data as of 2026-07-26), via
# data/spread-summaries/spread_summary.json and context_summary.json
WK30_CASES, WK30_DEATHS = 839, 470
WK30_BATCH_CASES, WK30_BATCH_DEATHS = 272, 174
print(f"\nWHO wk30 batch share: cases {WK30_BATCH_CASES}/{WK30_CASES} = "
      f"{WK30_BATCH_CASES/WK30_CASES:.3f}; deaths "
      f"{WK30_BATCH_DEATHS}/{WK30_DEATHS} = {WK30_BATCH_DEATHS/WK30_DEATHS:.3f}")
print(f"  de-batched wk30 flow: {WK30_CASES-WK30_BATCH_CASES} cases, "
      f"{WK30_DEATHS-WK30_BATCH_DEATHS} deaths "
      f"(deaths/cases {(WK30_DEATHS-WK30_BATCH_DEATHS)/(WK30_CASES-WK30_BATCH_CASES):.3f})")

# q from the accumulation window since the previous national consolidation
print("\nq (harmonisation share of ever-reported) by assumed accumulation window:")
for wk, (start, end) in {4: ("2026-06-23", "2026-07-21"),
                         5: ("2026-06-14", "2026-07-21"),
                         6: ("2026-06-08", "2026-07-21")}.items():
    rc = cum[end][0] - cum[start][0]
    rd_ = cum[end][1] - cum[start][1]
    for label, (bc, bd) in {"WHO 272/174": (272, 174),
                            "INSP dump 369/236": (369, 236)}.items():
        print(f"  {wk}wk ({rc} cases, {rd_} deaths reported)  {label}: "
              f"q_cases={bc/(rc+bc):.3f}  q_deaths={bd/(rd_+bd):.3f}")

# ------------------------------------------- implied late counts (context)
G = 1.0953  # median weekly growth of true occurrences, exp(0.013 * 7)
WK31_CASES, WK31_DEATHS = 540, 270


def implied(name, cond_pmf, tail, unrep, sum_late, still4, reported):
    """cond_pmf = lags 0..+4 shares of EVENTUALLY-reported; tail = >+4 share."""
    denom = sum(f / G ** k for k, f in enumerate(cond_pmf)) + tail / G ** 5.5
    share = cond_pmf[0] / denom
    on_time = share * reported
    true_cohort = on_time / (1.0 - unrep)
    print(f"\n{name}: cohort supplies {share:.3f} of the week's {reported} reports "
          f"=> ~{on_time:.0f} on-time")
    print(f"  implied TRUE week-31 cohort ~{true_cohort:.0f}")
    print(f"  late over +1..+4 ~{sum_late*true_cohort:.0f} "
          f"({sum_late/(1-unrep):.1f} late per on-time report)")
    print(f"  still missing at +4 ~{still4*true_cohort:.0f}")
    return true_cohort


tc = implied("DRC cases", [0.122, 0.357, 0.208, 0.123, 0.082], 0.108,
             0.947, 0.334, 0.613, WK31_CASES)
td = implied("DRC deaths", [0.254, 0.305, 0.146, 0.101, 0.073], 0.121,
             0.842, 0.388, 0.454, WK31_DEATHS)
print(f"\nimplied TRUE week-31 CFR {td/tc:.3f} vs reported "
      f"{WK31_DEATHS/WK31_CASES:.3f} (ratio alpha_deaths/alpha_cases "
      f"= 0.621/0.434 = {0.621/0.434:.2f})")
print("Uganda: week-31 true cohort is 0 (outbreak declared over 2026-07-28), "
      "so implied late counts are 0; the fractions are conditional.")
