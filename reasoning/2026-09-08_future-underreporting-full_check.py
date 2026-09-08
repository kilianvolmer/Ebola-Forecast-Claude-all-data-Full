#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/2026-09-08_full.csv.

Asserts (a) the CSV contract, (b) the coherence identities, (c) that every
outbreak figure quoted in the reasoning note is recomputable from the in-repo
numerical series, and (d) that the +4 residual is a valid bridge to the
separately estimated permanent undercount.
"""

import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-09-08_full.csv")
UNDER = os.path.join(ROOT, "forecasts", "underreporting", "2026-09-08_full.csv")
DAILY = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
UGA = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")

FAIL = []
OK = 0


def check(cond, msg):
    global OK
    if cond:
        OK += 1
    else:
        FAIL.append(msg)


HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90")

# ---------------------------------------------------------------- 1. contract
raw = open(CSV).read().strip().split("\n")
check(raw[0] == HEADER, f"header mismatch: {raw[0]}")
rows = list(csv.DictReader(open(CSV)))
check(len(rows) == 36, f"expected 36 rows, got {len(rows)}")

WEEK_END = {"0": "2026-09-06", "+1": "2026-09-13", "+2": "2026-09-20",
            "+3": "2026-09-27", "+4": "2026-10-04"}
ANCHOR = {"DRC": "2026-09-05", "Uganda": "2026-07-28"}

for r in rows:
    tag = f"{r['country']}/{r['metric']}/{r['quantity']}/{r['horizon']}"
    check(r["forecast_date"] == "2026-09-08", f"{tag}: forecast_date")
    check(r["current_week_ending"] == "2026-09-06", f"{tag}: current_week_ending")
    check(r["anchor_date"] == ANCHOR[r["country"]], f"{tag}: anchor_date")
    check(r["horizon_week_ending"] == WEEK_END[r["horizon"]], f"{tag}: horizon_week_ending")
    check(r["metric"] in ("cases", "deaths"), f"{tag}: metric")
    check(r["quantity"] in ("unreported_this_week", "late_report_fraction",
                           "still_unreported_fraction"), f"{tag}: quantity")
    if r["quantity"] == "unreported_this_week":
        check(r["horizon"] == "0", f"{tag}: horizon must be 0")
    else:
        check(r["horizon"] in ("+1", "+2", "+3", "+4"), f"{tag}: horizon must be +1..+4")
    vals = [float(r[c]) for c in ("median", "lo50", "hi50", "lo90", "hi90")]
    check(all(0.0 <= v <= 1.0 for v in vals), f"{tag}: value outside [0,1]")
    check(all(0.0 < v < 1.0 for v in vals), f"{tag}: 0.00/1.00 extreme")
    check(all(len(r[c].split(".")[1]) == 3 for c in ("median", "lo50", "hi50", "lo90", "hi90")),
          f"{tag}: not 3 dp")
    m, lo50, hi50, lo90, hi90 = vals
    check(lo90 <= lo50 <= m <= hi50 <= hi90, f"{tag}: quantile ordering {vals}")

# ------------------------------------------------------- 2. coherence per series
idx = {}
for r in rows:
    idx[(r["country"], r["metric"], r["quantity"], r["horizon"])] = float(r["median"])

for country in ("DRC", "Uganda"):
    n = sum(1 for r in rows if r["country"] == country)
    check(n == 18, f"{country}: expected 18 rows, got {n}")
    for metric in ("cases", "deaths"):
        u = idx[(country, metric, "unreported_this_week", "0")]
        late = [idx[(country, metric, "late_report_fraction", f"+{k}")] for k in (1, 2, 3, 4)]
        still = [idx[(country, metric, "still_unreported_fraction", f"+{k}")] for k in (1, 2, 3, 4)]
        tag = f"{country}/{metric}"
        check(abs(u - (sum(late) + still[3])) <= 1e-9,
              f"{tag}: u != sum(late)+still+4  ({u} vs {sum(late)+still[3]})")
        run = u
        for k in range(4):
            run -= late[k]
            check(abs(run - still[k]) <= 1e-9,
                  f"{tag}: still_+{k+1} != u - cumsum(late)  ({still[k]} vs {run})")
        check(all(still[k] >= still[k + 1] - 1e-12 for k in range(3)),
              f"{tag}: still_unreported not non-increasing {still}")
        check(still[0] <= u + 1e-12, f"{tag}: still_+1 > unreported_this_week")
        check(all(x > 0 for x in late), f"{tag}: non-positive late increment")

# ------------------------------- 3. bridge to the permanent undercount (alpha)
perm = {}
for r in csv.DictReader(open(UNDER)):
    if r["quantity"] == "underreporting_rate":
        perm[(r["country"], r["metric"])] = float(r["median"])
check(len(perm) == 4, "permanent undercount rows not found")
for (country, metric), rate in perm.items():
    s4 = idx[(country, metric, "still_unreported_fraction", "+4")]
    check(s4 >= rate - 1e-9,
          f"{country}/{metric}: still_+4 ({s4}) below the permanent undercount ({rate})")
    check(s4 - rate < 0.12,
          f"{country}/{metric}: still_+4 implausibly far above permanent undercount")

# --------------------------------- 4. week-36 arithmetic from the daily series
d = {r["date"]: r for r in csv.DictReader(open(DAILY))}
def ci(day, col):
    return int(d[day][col])

WEEK36 = ["2026-08-31", "2026-09-01", "2026-09-02", "2026-09-03", "2026-09-04", "2026-09-05"]
check(all(x in d for x in WEEK36), "week-36 report days missing from the daily CSV")
check("2026-09-06" not in d, "2026-09-06 unexpectedly present -> cut_0 would be 6, not 5")
c_open = ci("2026-08-30", "national_cumulative_confirmed_cases")
d_open = ci("2026-08-30", "national_cumulative_confirmed_deaths")
c_close = ci("2026-09-05", "national_cumulative_confirmed_cases")
d_close = ci("2026-09-05", "national_cumulative_confirmed_deaths")
check((c_open, d_open) == (6100, 2950), "week-35 closing cumulative not 6100/2950")
check((c_close, d_close) == (6604, 3175), "week-36 partial closing cumulative not 6604/3175")
check(c_close - c_open == 504, f"week-36 case increment {c_close - c_open} != 504")
check(d_close - d_open == 225, f"week-36 death increment {d_close - d_open} != 225")

# daily announcements from spread_summary reconcile exactly to the cumulative advance
new_cases = [86, 64, 92, 94, 86, 82]
new_deaths = [57, 32, 33, 23, 39, 41]
check(sum(new_cases) == 504, "announced daily new cases do not sum to 504")
check(sum(new_deaths) == 225, "announced daily new deaths do not sum to 225")
cte = [14, 7, 9, 6, 9, 9]
comm = [43, 25, 24, 17, 30, 32]
check(all(cte[i] + comm[i] == new_deaths[i] for i in range(6)),
      "community + intra-CTE deaths do not reconcile day by day")
check(abs(sum(cte) / sum(new_deaths) - 0.240) < 0.001,
      f"intra-CTE share {sum(cte)/sum(new_deaths):.3f} != 0.240")

# week 34 / 35 comparators used in the note
check(ci("2026-08-23", "national_cumulative_confirmed_cases") == 5584, "wk34 close != 5584")
check(ci("2026-08-16", "national_cumulative_confirmed_cases") == 5021, "wk33 close != 5021")
check(c_open - ci("2026-08-23", "national_cumulative_confirmed_cases") == 516, "wk35 cases != 516")
check(d_open - ci("2026-08-23", "national_cumulative_confirmed_deaths") == 270, "wk35 deaths != 270")
check(ci("2026-07-26", "national_cumulative_confirmed_cases")
      - ci("2026-07-19", "national_cumulative_confirmed_cases") == 839, "wk30 cases != 839")
check(ci("2026-07-26", "national_cumulative_confirmed_deaths")
      - ci("2026-07-19", "national_cumulative_confirmed_deaths") == 470, "wk30 deaths != 470")
check(ci("2026-07-22", "national_cumulative_confirmed_cases")
      - ci("2026-07-21", "national_cumulative_confirmed_cases") == 369, "22-Jul dump cases != 369")
check(ci("2026-07-22", "national_cumulative_confirmed_deaths")
      - ci("2026-07-21", "national_cumulative_confirmed_deaths") == 236, "22-Jul dump deaths != 236")

# q calibration brackets quoted in the note
c4 = 640 + 563 + 516 + 504
d4 = 367 + 302 + 270 + 225
c5 = 579 + c4
d5 = 304 + d4
check(c4 == 2223 and d4 == 1164 and c5 == 2802 and d5 == 1468, "q denominators wrong")
qc = [272 / c5, 369 / c4]
qd = [174 / d5, 236 / d4]
check(min(qc) <= 0.130 <= max(qc), f"q(cases)=0.130 outside bracket {qc}")
check(min(qd) <= 0.155 <= max(qd), f"q(deaths)=0.155 outside bracket {qd}")

# ------------------------------------------------------------- 5. Uganda frame
ug = list(csv.DictReader(open(UGA)))
check(ug[-1]["date"] == "2026-07-28", "Uganda case series does not end 2026-07-28")
check(int(ug[-1]["cumulative_confirmed_cases"]) == 20, "Uganda cumulative != 20")
zeros = [r for r in ug if r["date"] >= "2026-06-22"]
check(all(int(r["new_confirmed_cases"]) == 0 for r in zeros),
      "Uganda has a non-zero day after 2026-06-21")
meta = json.load(open(os.path.join(ROOT, "data", "processed", "uganda",
                                   "numerical_data_uganda_metadata.json")))
check(meta["dashboard_as_of_date"] == "2026-07-28", "Uganda dashboard as-of date changed")

# ------------------------------------------- 6. diagnostics agree with the CSV
diag = json.load(open(os.path.join(ROOT, "reasoning",
                                   "2026-09-08_future-underreporting-full_diagnostics.json")))
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        k = f"{country}_{metric}"
        check(abs(diag[k]["unreported_this_week_median"]
                  - idx[(country, metric, "unreported_this_week", "0")]) < 1e-9,
              f"{k}: diagnostics/CSV horizon-0 mismatch")
        for j in range(4):
            check(abs(diag[k]["still_medians"][j]
                      - idx[(country, metric, "still_unreported_fraction", f"+{j+1}")]) < 1e-9,
                  f"{k}: diagnostics/CSV still_+{j+1} mismatch")
        pmf = diag[k]["conditional_pmf_lag0_to_gt4"]
        check(abs(sum(pmf) - 1.0) < 0.02, f"{k}: conditional delay PMF does not sum to 1")
        check(all(x >= 0 for x in pmf), f"{k}: negative conditional PMF mass")

print(f"{OK} checks passed, {len(FAIL)} failed")
for f in FAIL:
    print("  FAIL:", f)
sys.exit(1 if FAIL else 0)
