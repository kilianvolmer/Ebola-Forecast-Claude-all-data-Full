#!/usr/bin/env python3
"""
Score the previous round (forecasts/all/*/2026-09-29_full.csv, anchor 2026-09-26)
against what the repository series has since recorded (now runs to 2026-10-02).

The prior round's +1 horizon was 2026-10-04, two days past the end of the current
series, so the comparison is made on a NOWCAST of 2026-10-04 built from the
observed increments to 2026-10-02 plus two days at the realised day-of-week-neutral
7-day mean times this round's shrunk day-of-week factors.
"""
import csv, json, math, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIT = json.load(open(os.path.join(ROOT, "reasoning", "code",
                                  "2026-10-06_all-forecast-full_fit.json")))
QN = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
      "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
QP = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

C, D = {}, {}
with open(os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    for r in csv.DictReader(fh):
        d = dt.date.fromisoformat(r["date"])
        if r["national_cumulative_confirmed_cases"]:
            C[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"]:
            D[d] = int(r["national_cumulative_confirmed_deaths"])

PA = dt.date(2026, 9, 26)          # prior anchor
LAST = dt.date(2026, 10, 2)        # current end of series
TGT = dt.date(2026, 10, 4)         # prior +1 horizon
dowC, dowD = FIT["dow"]["cases"], FIT["dow"]["deaths"]
mC = FIT["dow_neutral_7d_mean"]["cases"]
mD = FIT["dow_neutral_7d_mean"]["deaths"]

addC = sum(mC * dowC[(LAST + dt.timedelta(days=j)).weekday()] for j in (1, 2))
addD = sum(mD * dowD[(LAST + dt.timedelta(days=j)).weekday()] for j in (1, 2))
nowC = C[LAST] + addC
nowD = D[LAST] + addD
incC = nowC - C[PA]
incD = nowD - D[PA]

rows = list(csv.DictReader(open(os.path.join(
    ROOT, "forecasts", "all", "numbers", "2026-09-29_full.csv"))))


def pct(v, q):
    """interpolated percentile of value v in the 19-point quantile grid q"""
    if v <= q[0]:
        return 5.0 * v / q[0] if q[0] else 0.0
    if v >= q[-1]:
        return 95.0 + 5.0 * min(1.0, (v - q[-1]) / max(q[-1], 1))
    for i in range(18):
        if q[i] <= v <= q[i + 1]:
            f = (v - q[i]) / (q[i + 1] - q[i]) if q[i + 1] > q[i] else 0.0
            return QP[i] + f * (QP[i + 1] - QP[i])
    return float("nan")


print("prior anchor 2026-09-26: %d cases / %d deaths" % (C[PA], D[PA]))
print("observed 2026-10-02    : %d / %d  (+%d / +%d over 6 days)"
      % (C[LAST], D[LAST], C[LAST] - C[PA], D[LAST] - D[PA]))
print("nowcast  2026-10-04    : %.0f / %.0f  (+%.0f / +%.0f over 8 days)"
      % (nowC, nowD, incC, incD))
print()
for r in rows:
    if r["horizon"] != "+1":
        continue
    q = [float(r[x]) for x in QN]
    v = incC if r["metric"] == "cases" else incD
    if r["type"] == "cumulative":
        v = nowC if r["metric"] == "cases" else nowD
    print("prior %-6s %-10s +1 median %7.0f  90%% [%7.0f - %7.0f]  realised %7.0f"
          "  -> percentile %.1f" % (r["metric"], r["type"], q[9], q[0], q[18], v, pct(v, q)))

# prior +2 horizon = 2026-10-11 = THIS round's +1 horizon: compare the two medians
print()
for r in rows:
    if r["horizon"] == "+2" and r["type"] == "cumulative":
        print("prior +2 (2026-10-11) %s cumulative median %s  90%% [%s - %s]"
              % (r["metric"], r["median"], r["lo90"], r["hi90"]))
new = list(csv.DictReader(open(os.path.join(
    ROOT, "forecasts", "all", "numbers", "2026-10-06_full.csv"))))
for r in new:
    if r["horizon"] == "+1" and r["type"] == "cumulative":
        print("this  +1 (2026-10-11) %s cumulative median %s  90%% [%s - %s]"
              % (r["metric"], r["median"], r["lo90"], r["hi90"]))

# turning-point realisation for the prior round's +1
w = sum(C[LAST - dt.timedelta(days=j)] - C[LAST - dt.timedelta(days=j + 1)]
        for j in range(0, 5)) + addC          # 7 days 2026-09-28 .. 2026-10-04
wnow_prior = C[PA] - C[PA - dt.timedelta(days=7)]
print()
print("prior round W_now (week to 2026-09-26) = %d ; realised week to 2026-10-04 "
      "= %.0f  (ratio %.3f)" % (wnow_prior, w, w / wnow_prior))
print("prior +1 bands: peak<=334, continued 335-414, plateau 415-445, reaccel>445"
      "  -> realised regime: %s"
      % ("reacceleration" if w > 445 else "plateau" if w > 414 else "continued_trend"))
tp = list(csv.DictReader(open(os.path.join(
    ROOT, "forecasts", "all", "turning_points", "2026-09-29_full.csv"))))
for r in tp:
    if r["metric"] == "cases" and r["horizon"] == "+1":
        print("   prior P(%s) = %s" % (r["event"], r["probability"]))
