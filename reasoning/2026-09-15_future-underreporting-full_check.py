#!/usr/bin/env python3
"""Self-check for forecasts/future_underreporting/2026-09-15_full.csv.

Asserts (a) the CSV contract, (b) the coherence identities, (c) that every
outbreak figure quoted in the reasoning note is recomputable from the in-repo
numerical series, and (d) that the +4 residual is a valid bridge to the
separately estimated permanent undercount.

Run:  python3 reasoning/2026-09-15_future-underreporting-full_check.py
"""

import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSVP = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-09-15_full.csv")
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
raw = open(CSVP).read().strip().split("\n")
check(raw[0] == HEADER, f"header mismatch: {raw[0]}")
rows = list(csv.DictReader(open(CSVP)))
check(len(rows) == 36, f"expected 36 rows, got {len(rows)}")

WEEK_END = {"0": "2026-09-13", "+1": "2026-09-20", "+2": "2026-09-27",
            "+3": "2026-10-04", "+4": "2026-10-11"}
ANCHOR = {"DRC": "2026-09-12", "Uganda": "2026-07-28"}

for r in rows:
    tag = f"{r['country']}/{r['metric']}/{r['quantity']}/{r['horizon']}"
    check(r["forecast_date"] == "2026-09-15", f"{tag}: forecast_date")
    check(r["current_week_ending"] == "2026-09-13", f"{tag}: current_week_ending")
    check(r["anchor_date"] == ANCHOR[r["country"]], f"{tag}: anchor_date")
    check(r["horizon_week_ending"] == WEEK_END[r["horizon"]], f"{tag}: horizon_week_ending")
    check(r["country"] in ("DRC", "Uganda"), f"{tag}: unexpected country")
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

# --------------------------------- 4. week-37 arithmetic from the daily series
d = {r["date"]: r for r in csv.DictReader(open(DAILY))}


def ci(day, col):
    return int(d[day][col])


WEEK37 = ["2026-09-07", "2026-09-08", "2026-09-09", "2026-09-10", "2026-09-11", "2026-09-12"]
check(all(x in d for x in WEEK37), "week-37 report days missing from the daily CSV")
check("2026-09-13" not in d, "2026-09-13 unexpectedly present -> cut_0 would be 6, not 5")
c_open = ci("2026-09-06", "national_cumulative_confirmed_cases")
d_open = ci("2026-09-06", "national_cumulative_confirmed_deaths")
c_close = ci("2026-09-12", "national_cumulative_confirmed_cases")
d_close = ci("2026-09-12", "national_cumulative_confirmed_deaths")
check((c_open, d_open) == (6686, 3226), "week-36 closing cumulative not 6686/3226")
check((c_close, d_close) == (7200, 3475), "week-37 partial closing cumulative not 7200/3475")
check(c_close - c_open == 514, f"week-37 case increment {c_close - c_open} != 514")
check(d_close - d_open == 249, f"week-37 death increment {d_close - d_open} != 249")

# daily announcements from spread_summary reconcile exactly to the cumulative advance
new_cases = [71, 86, 99, 80, 91, 87]
new_deaths = [41, 43, 39, 49, 39, 38]
check(sum(new_cases) == 514, "announced daily new cases do not sum to 514")
check(sum(new_deaths) == 249, "announced daily new deaths do not sum to 249")
for i, day in enumerate(WEEK37):
    prev = "2026-09-06" if i == 0 else WEEK37[i - 1]
    check(ci(day, "national_cumulative_confirmed_cases")
          - ci(prev, "national_cumulative_confirmed_cases") == new_cases[i],
          f"{day}: announced new cases do not match the cumulative advance")
    check(ci(day, "national_cumulative_confirmed_deaths")
          - ci(prev, "national_cumulative_confirmed_deaths") == new_deaths[i],
          f"{day}: announced new deaths do not match the cumulative advance")
cte = [10, 24, 10, 18, 7, 10]
comm = [31, 19, 29, 31, 32, 28]
check(all(cte[i] + comm[i] == new_deaths[i] for i in range(6)),
      "community + intra-CTE deaths do not reconcile day by day")
check(abs(sum(cte) / sum(new_deaths) - 0.317) < 0.001,
      f"intra-CTE share {sum(cte)/sum(new_deaths):.3f} != 0.317")
check(abs(sum(comm) / sum(new_cases) - 0.331) < 0.001,
      f"post-mortem-ascertained share {sum(comm)/sum(new_cases):.3f} != 0.331")
check(sum(cte) == 79 and sum(comm) == 170, "intra-CTE / community PM totals wrong")

# week 33-36 comparators quoted in the note
for day, val in [("2026-08-16", 5021), ("2026-08-23", 5584), ("2026-08-30", 6100),
                 ("2026-09-06", 6686)]:
    check(ci(day, "national_cumulative_confirmed_cases") == val, f"{day} cumulative cases != {val}")
check(ci("2026-09-06", "national_cumulative_confirmed_cases")
      - ci("2026-08-30", "national_cumulative_confirmed_cases") == 586, "wk36 cases != 586")
check(ci("2026-09-06", "national_cumulative_confirmed_deaths")
      - ci("2026-08-30", "national_cumulative_confirmed_deaths") == 276, "wk36 deaths != 276")
check(ci("2026-08-30", "national_cumulative_confirmed_cases")
      - ci("2026-08-23", "national_cumulative_confirmed_cases") == 516, "wk35 cases != 516")
check(ci("2026-07-26", "national_cumulative_confirmed_cases")
      - ci("2026-07-19", "national_cumulative_confirmed_cases") == 839, "wk30 cases != 839")
check(ci("2026-07-26", "national_cumulative_confirmed_deaths")
      - ci("2026-07-19", "national_cumulative_confirmed_deaths") == 470, "wk30 deaths != 470")
check(ci("2026-07-22", "national_cumulative_confirmed_cases")
      - ci("2026-07-21", "national_cumulative_confirmed_cases") == 369, "22-Jul dump cases != 369")
check(ci("2026-07-22", "national_cumulative_confirmed_deaths")
      - ci("2026-07-21", "national_cumulative_confirmed_deaths") == 236, "22-Jul dump deaths != 236")

# WHO external SitRep 17 cross-check: 586/276 since report 16 and 1 665 cases in 21 days
check(ci("2026-09-06", "national_cumulative_confirmed_cases")
      - ci("2026-08-16", "national_cumulative_confirmed_cases") == 1665,
      "WHO SitRep 17's 1 665 cases over 17 Aug - 6 Sep does not match the repo")

# Sunday-share truncation adjustment quoted in the note
sun_c, sun_d = [], []
for start, sat, sun in [("2026-08-09", "2026-08-15", "2026-08-16"),
                        ("2026-08-16", "2026-08-22", "2026-08-23"),
                        ("2026-08-23", "2026-08-29", "2026-08-30"),
                        ("2026-08-30", "2026-09-05", "2026-09-06")]:
    sun_c.append((ci(sun, "national_cumulative_confirmed_cases")
                  - ci(sat, "national_cumulative_confirmed_cases"))
                 / (ci(sun, "national_cumulative_confirmed_cases")
                    - ci(start, "national_cumulative_confirmed_cases")))
    sun_d.append((ci(sun, "national_cumulative_confirmed_deaths")
                  - ci(sat, "national_cumulative_confirmed_deaths"))
                 / (ci(sun, "national_cumulative_confirmed_deaths")
                    - ci(start, "national_cumulative_confirmed_deaths")))
sc, sd = sum(sun_c) / 4, sum(sun_d) / 4
check(abs(sc - 0.1243) < 0.0005, f"case Sunday share {sc:.4f} != 0.1243")
check(abs(sd - 0.1499) < 0.0005, f"death Sunday share {sd:.4f} != 0.1499")
check(abs(514 / (1 - sc) - 587.0) < 1.0, "week-37 7-day case equivalent != ~587")
check(abs(249 / (1 - sd) - 292.9) < 1.0, "week-37 7-day death equivalent != ~293")

# q calibration brackets quoted in the note (4- and 5-week accumulation windows)
c4 = 563 + 516 + 586 + 587          # wk34..wk37 (wk37 = 7-day equivalent)
d4 = 302 + 270 + 276 + 293
c5, d5 = 640 + c4, 367 + d4          # wk33..wk37
check(c4 == 2252 and d4 == 1141 and c5 == 2892 and d5 == 1508, "q denominators wrong")
qc = sorted([272 / c5, 369 / c4])
qd = sorted([174 / d5, 236 / d4])
check(abs(qc[0] - 0.094) < 0.001 and abs(qc[1] - 0.164) < 0.001, f"q(cases) bracket {qc}")
check(abs(qd[0] - 0.115) < 0.001 and abs(qd[1] - 0.207) < 0.001, f"q(deaths) bracket {qd}")
check(qc[0] <= 0.128 <= qc[1], f"q(cases)=0.128 outside bracket {qc}")
check(qd[0] <= 0.152 <= qd[1], f"q(deaths)=0.152 outside bracket {qd}")

# --------- 4b. operational-indicator arithmetic quoted in the note (§3.5)
# Inputs are the per-day values transcribed from data/{context,npi}-summaries;
# the assertions below check that every aggregate printed in the note is the
# correct arithmetic on those per-day values.
def approx(a, b, tol=0.001):
    return abs(a - b) <= tol


w36_al, w36_ver = [2445, 1705, 2610, 1792, 2144, 1628], [2056, 1632, 2585, 1512, 1955, 1369]
w37_al, w37_ver = [1508, 2140, 1941, 2254, 1923, 1978], [1240, 1389, 1666, 1846, 1658, 1801]
check(sum(w36_al) == 12324 and sum(w37_al) == 11744, "alert totals wrong")
check(round(sum(w36_al) / 6) == 2054 and round(sum(w37_al) / 6) == 1957, "alert means wrong")
check(approx(sum(w36_ver) / sum(w36_al), 0.901) and approx(sum(w37_ver) / sum(w37_al), 0.817),
      "alert verification rates wrong")

w36_cf = [89.0, 86.5, 88.5, 86.0, 85.7]
w37_cf = [88.3, 86.5, 84.4, 87.6, 87.5, 91.3]
check(approx(sum(w36_cf) / 5, 87.14, 0.02) and approx(sum(w37_cf) / 6, 87.6, 0.02),
      "contact-follow-up means wrong")

w36_ia, w36_is = [93, 126, 91, 83, 80, 104], [61, 65, 56, 48, 52, 56]
w37_ia, w37_is = [92, 75, 96, 95, 82, 92], [67, 51, 65, 54, 56, 63]
check(sum(w36_ia) == 577 and sum(w36_is) == 338, "Ituri week-36 burial totals wrong")
check(sum(w37_ia) == 532 and sum(w37_is) == 356, "Ituri week-37 burial totals wrong")
check(approx(sum(w36_is) / sum(w36_ia), 0.586) and approx(sum(w37_is) / sum(w37_ia), 0.669),
      "Ituri post-mortem swab coverage wrong")
nk_al, nk_sw = [51, 42, 40, 54, 48, 61], [51, 42, 40, 51, 44, 59]
check(sum(nk_sw) == 287 and sum(nk_al) == 296 and approx(sum(nk_sw) / sum(nk_al), 0.970),
      "North Kivu week-37 burial swab coverage wrong")

w36_lab, w37_lab = [506, 484, 408, 514, 575, 404], [481, 507, 496, 673]
check(sum(w36_lab) == 2891 and sum(w37_lab) == 2157, "laboratory throughput totals wrong")
check(round(sum(w36_lab) / 6) == 482 and round(sum(w37_lab) / 4) == 539,
      "laboratory throughput per day wrong")
check(approx(504 / sum(w36_lab), 0.174) and approx(sum([71, 86, 99, 80]) / sum(w37_lab), 0.156),
      "national laboratory positivity wrong")
it36 = [(49, 255), (39, 347), (60, 267), (60, 287), (53, 341), (49, 292)]
it37 = [(41, 279), (55, 338), (47, 312), (30, 294)]
nk36 = [(32, 224), (20, 110), (25, 110), (25, 176), (31, 189), (31, 96)]
nk37 = [(27, 174), (27, 137), (46, 139), (43, 136)]
for lbl, x, want in [("Ituri wk36", it36, 0.173), ("Ituri wk37", it37, 0.141),
                     ("NK wk36", nk36, 0.181), ("NK wk37", nk37, 0.244)]:
    check(approx(sum(a for a, _ in x) / sum(b for _, b in x), want),
          f"{lbl} positivity != {want}")

# ------------------------------------------------------------- 5. Uganda frame
ug = list(csv.DictReader(open(UGA)))
check(ug[-1]["date"] == "2026-07-28", "Uganda case series does not end 2026-07-28")
check(int(ug[-1]["cumulative_confirmed_cases"]) == 20, "Uganda cumulative != 20")
check(all(int(r["new_confirmed_cases"]) == 0 for r in ug if r["date"] >= "2026-06-22"),
      "Uganda has a non-zero day after 2026-06-21")
meta = json.load(open(os.path.join(ROOT, "data", "processed", "uganda",
                                   "numerical_data_uganda_metadata.json")))
check(meta["dashboard_as_of_date"] == "2026-07-28", "Uganda dashboard as-of date changed")
check(meta["latest_total_persons_tested"] == "3525", "Uganda persons-tested changed")

# ---------------------------------------- 6. provenance of the DRC anchor row
dm = json.load(open(os.path.join(ROOT, "data", "processed",
                                 "DRC_numerical_data_daily_metadata.json")))
fb = dm["insp_fallback"]
check(fb["date"] == "2026-09-12", "INSP fallback anchor date is not 2026-09-12")
check(fb["report_number"] == "121", "INSP anchor is not SitRep N.121")
check(fb["values"]["national_cumulative_confirmed_cases"] == "7200", "anchor cases != 7200")
check(fb["values"]["national_cumulative_confirmed_deaths"] == "3475", "anchor deaths != 3475")
gh = dm["github"]["files"]["insp_sitrep__national_cumulative_confirmed_cases__daily.csv"]
check(gh["latest_date"] == "2026-09-10" and gh["latest_value"] == 7022,
      "GitHub mirror latest case point moved")

# ------------------------------------------- 7. diagnostics agree with the CSV
diag = json.load(open(os.path.join(ROOT, "reasoning",
                                   "2026-09-15_future-underreporting-full_diagnostics.json")))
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
            check(abs(diag[k]["late_medians"][j]
                      - idx[(country, metric, "late_report_fraction", f"+{j+1}")]) < 1e-9,
                  f"{k}: diagnostics/CSV late_+{j+1} mismatch")
        pmf = diag[k]["conditional_pmf_lag0_to_gt4"]
        check(abs(sum(pmf) - 1.0) < 0.02, f"{k}: conditional delay PMF does not sum to 1")
        check(all(x >= 0 for x in pmf), f"{k}: negative conditional PMF mass")

# marginal routine delays sit inside the literature envelope cited in the note
rd = diag["DRC_cases"]["routine_delay_marginal"]
check(7.4 <= rd["mean_d"] <= 25.7,
      f"DRC case delay mean {rd['mean_d']} outside the cited 7.4-25.7 d literature envelope")
check(6.0 <= rd["median_d"] <= 12.0, f"DRC case delay median {rd['median_d']} implausible")
rdd = diag["DRC_deaths"]["routine_delay_marginal"]
check(2.0 <= rdd["median_d"] <= 8.0, f"DRC death delay median {rdd['median_d']} implausible")
check(rdd["mean_d"] > rdd["median_d"], "DRC death delay mean not above median (no tail)")

print(f"{OK} checks passed, {len(FAIL)} failed")
for f in FAIL:
    print("  FAIL:", f)
sys.exit(1 if FAIL else 0)
