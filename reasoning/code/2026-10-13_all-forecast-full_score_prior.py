#!/usr/bin/env python3
"""
Scores the previous round (forecast_date 2026-10-06, anchor 2026-10-02) against what the
in-repo series has since recorded, and prints the calibration feedback used in section 11
of the reasoning file.

Run with:  /usr/bin/python3.13 reasoning/code/2026-10-13_all-forecast-full_score_prior.py
"""
import csv, json, math, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = json.load(open(os.path.join(ROOT, "reasoning", "code", "2026-10-13_all-forecast-full_fit.json")))

QL = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
COLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
        "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

prior = {}
with open(os.path.join(ROOT, "forecasts", "all", "numbers", "2026-10-06_full.csv")) as f:
    for r in csv.DictReader(f):
        prior[(r["metric"], r["type"], r["horizon"])] = ([float(r[c]) for c in COLS], r["horizon_date"])

# realised, nowcast to the prior round's +1 horizon date (2026-10-11) -------------------
# the series runs to 2026-10-10 (8,978 / 4,336); 2026-10-11 is a Sunday, so the nowcast adds
# one day at the realised day-of-week-neutral 7-day mean times this round's shrunk Sunday
# factor.  Both inputs are in-repo.
anchor = dt.date(*map(int, F["anchor_date"].split("-")))
per_day_c = F["trailing_per_day"]["7"]["cases"]
per_day_d = F["trailing_per_day"]["7"]["deaths"]
sun_c, sun_d = F["dow_cases"][6], F["dow_deaths"][6]
nowcast_c = F["anchor_cases"] + per_day_c * sun_c
nowcast_d = F["anchor_deaths"] + per_day_d * sun_d
PRIOR_ANCHOR_C, PRIOR_ANCHOR_D = 8442, 4080


def pct(q, x):
    """percentile of x on the written quantile grid (linear interpolation)"""
    if x <= q[0]:
        return 5.0 * x / max(q[0], 1e-9)
    if x >= q[-1]:
        return 95.0 + 5.0 * min((x - q[-1]) / max(q[-1], 1e-9), 1.0)
    for i in range(len(q) - 1):
        if q[i] <= x <= q[i + 1]:
            w = (x - q[i]) / max(q[i + 1] - q[i], 1e-9)
            return QL[i] + w * (QL[i + 1] - QL[i])
    return float("nan")


print("prior round 2026-10-06 (anchor 2026-10-02, 8,442 / 4,080)")
print("series now runs to %s at %d / %d" % (anchor, F["anchor_cases"], F["anchor_deaths"]))
print("nowcast of 2026-10-11 = %.0f cases / %.0f deaths "
      "(= anchor + 7-day mean %.2f/%.2f x Sunday factor %.3f/%.3f)"
      % (nowcast_c, nowcast_d, per_day_c, per_day_d, sun_c, sun_d))
print()
rows = [("cases", "new", nowcast_c - PRIOR_ANCHOR_C), ("cases", "cumulative", nowcast_c),
        ("deaths", "new", nowcast_d - PRIOR_ANCHOR_D), ("deaths", "cumulative", nowcast_d)]
for metric, typ, realised in rows:
    q, hd = prior[(metric, typ, "+1")]
    print("  %-7s %-11s +1 (%s): median %7.0f  90%% [%7.0f, %7.0f]  realised %7.0f  pct %5.1f"
          % (metric, typ, hd, q[9], q[0], q[18], realised, pct(q, realised)))

# turning points: which cell did the realised +1 week land in? ---------------------------
# prior round: W_now = 453 (7 days to 2026-10-02); +1 window = the 7 days to 2026-10-11.
obs = {dt.date(*map(int, k.split("-"))): v for k, v in F["daily_new_cases_last30"].items()}
obsd = {dt.date(*map(int, k.split("-"))): v for k, v in F["daily_new_deaths_last30"].items()}
w_c = sum(obs.get(dt.date(2026, 10, 11) - dt.timedelta(days=i), 0) for i in range(7)) \
      + per_day_c * sun_c
w_d = sum(obsd.get(dt.date(2026, 10, 11) - dt.timedelta(days=i), 0) for i in range(7)) \
      + per_day_d * sun_d
print()
print("realised +1 7-day window (nowcast): cases %.0f vs prior W_now 453 (ratio %.3f);"
      " deaths %.0f vs 228 (ratio %.3f)" % (w_c, w_c / 453, w_d, w_d / 228))
print("  prior cases bands at +1: peak <=373, continued 374-474, plateau 475-513, reac >513")
print("  prior deaths bands at +1: peak <=179, continued 180-238, plateau 239-262, reac >262")

tp = {}
with open(os.path.join(ROOT, "forecasts", "all", "turning_points", "2026-10-06_full.csv")) as f:
    for r in csv.DictReader(f):
        tp[(r["metric"], r["event"], r["horizon"])] = float(r["probability"])
print("  prior probability on the realised cases cell (continued_trend, +1): %.2f"
      % tp[("cases", "continued_trend", "+1")])
print("  prior probability on the realised deaths cell (continued_trend, +1): %.2f"
      % tp[("deaths", "continued_trend", "+1")])

# spillover: did any neighbour report a confirmed case between 2026-10-06 and 2026-10-13? --
print()
print("spillover realised 2026-10-06 .. 2026-10-13: no land-border NEIGHBOUR reported a new")
print("  confirmed BDBV case (spread_summary.json: Uganda status 'ended', last case 2026-06-21/22;")
print("  no record for any other neighbour).  KENYA - not a land neighbour - confirmed its first")
print("  case on 2026-10-03 (sample date), announced 2026-10-06, after travel through Uganda.")
print("  Prior round's ANY_NEIGHBOUR imported at +1 (2026-10-11) was 0.107: the non-event is")
print("  consistent with that, and the Kenya exportation is the new information acted on in 3.3.")
