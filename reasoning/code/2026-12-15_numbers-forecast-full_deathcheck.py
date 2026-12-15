#!/usr/bin/env python3
"""
2026-12-08 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 1d: DEATHS
CROSS-CHECK.

The deaths side is where the previous round went wrong: its +1 deaths median of 249 was
beaten by an observed (day-of-week-completed) 288.2, a PIT of 82.6.  The anchor week has
since printed 276 confirmed deaths on 440 confirmed cases, kappa = 0.6273, the highest of
all 28 Saturday blocks.  This script asks three questions of the series alone, so the
raised kappa this round is checked rather than asserted:

 (Q1) Does the deaths series mean-revert the way the case series does?  (lag-1
      autocorrelation of the weekly log change.)
 (Q2) Does the kappa route (kappa x projected cases) agree with projecting the DEATHS
      blocks directly?  Two independent routes to the same number.
 (Q3) Which deaths projector would have scored best, walk-forward, one block ahead?

Reads : data/processed/DRC_numerical_data_daily.csv
Writes: reasoning/code/2026-12-15_numbers-forecast-full_deathcheck.json

Run: /usr/bin/python3 -I reasoning/code/2026-12-15_numbers-forecast-full_deathcheck.py
"""
import csv, json, math, os
import datetime as dt

ROOT   = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
OUT    = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_deathcheck.json")
ANCHOR = dt.date(2026, 12, 12)
CUTOFF = dt.date(2026, 12, 15)

C, D = {}, {}
for r in csv.DictReader(open(SERIES)):
    if r["nom"] != "DRC":
        continue
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF:
        continue
    if r["national_cumulative_confirmed_cases"]:
        C[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        D[d] = int(r["national_cumulative_confirmed_deaths"])

BLOCKS = []
for i in range(28, -1, -1):
    e = ANCHOR - dt.timedelta(days=7 * i); s = e - dt.timedelta(days=7)
    if s in C and e in C and s in D and e in D:
        BLOCKS.append({"end": e.isoformat(), "cases": C[e] - C[s], "deaths": D[e] - D[s]})
CA = [b["cases"] for b in BLOCKS]
DE = [b["deaths"] for b in BLOCKS]


def lag1_autocorr(v):
    ch = [math.log(v[i + 1] / v[i]) for i in range(len(v) - 1)]
    m = sum(ch) / len(ch)
    num = sum((ch[i] - m) * (ch[i + 1] - m) for i in range(len(ch) - 1))
    den = sum((x - m) ** 2 for x in ch)
    return num / den, len(ch)


Q1 = {"cases": lag1_autocorr(CA), "deaths": lag1_autocorr(DE)}

# ---------------------------------------------------------------- projectors
def ewma(v, lam=0.50, k=6):
    w, tot, acc = 1.0, 0.0, 0.0
    for x in reversed(v[-k:]):
        acc += w * math.log(x); tot += w; w *= (1 - lam)
    return math.exp(acc / tot)


PROJ = {
    "ewma6_0.50": lambda v: ewma(v, 0.50, 6),
    "ewma6_0.35": lambda v: ewma(v, 0.35, 6),
    "mean2":      lambda v: sum(v[-2:]) / 2,
    "mean3":      lambda v: sum(v[-3:]) / 3,
    "mean4":      lambda v: sum(v[-4:]) / 4,
    "mean6":      lambda v: sum(v[-6:]) / 6,
    "persistence": lambda v: v[-1],
}

# (Q3) walk-forward, one block ahead, on the DEATHS blocks directly
SCORES = {k: [] for k in PROJ}
for i in range(8, len(DE)):
    for k, f in PROJ.items():
        SCORES[k].append(math.log(DE[i] / f(DE[:i])))
Q3 = {k: {"n": len(v), "rms": math.sqrt(sum(x * x for x in v) / len(v)),
          "mae": sum(abs(x) for x in v) / len(v), "bias": sum(v) / len(v),
          "value_now": PROJ[k](DE)} for k, v in SCORES.items()}
BEST = min(Q3, key=lambda k: Q3[k]["rms"])

# (Q2) the two routes to next week's deaths
KAPPA_MEAN2 = (DE[-2] / CA[-2] + DE[-1] / CA[-1]) / 2
LEVEL_CASES = ewma(CA, 0.50, 6)
COMMUNITY_SHARE = 0.6232                 # anchor week, parsed in ..._kappacheck.py
LAG_W = COMMUNITY_SHARE + (1 - COMMUNITY_SHARE) * 0.40
ROUTE_KAPPA = KAPPA_MEAN2 * (LAG_W * LEVEL_CASES + (1 - LAG_W) * CA[-1])
ROUTE_DIRECT = ewma(DE, 0.50, 6)
Q2 = {"kappa_mean2": KAPPA_MEAN2, "level_cases_ewma": LEVEL_CASES,
      "lag_weight_current": LAG_W,
      "route_kappa_x_cases_per_week": ROUTE_KAPPA,
      "route_deaths_ewma_per_week": ROUTE_DIRECT,
      "ratio_kappa_over_direct": ROUTE_KAPPA / ROUTE_DIRECT,
      "anchor_week_deaths": DE[-1], "anchor_week_cases": CA[-1]}

# lag-adjusted kappa series: is the anchor week still an outlier once the block
# alignment is taken out?
KL = []
for i in range(1, len(BLOCKS)):
    lagged = LAG_W * CA[i] + (1 - LAG_W) * CA[i - 1]
    KL.append({"end": BLOCKS[i]["end"], "kappa_same_block": DE[i] / CA[i],
               "kappa_lag_adjusted": DE[i] / lagged})

json.dump({"generated_by": os.path.basename(__file__),
           "blocks": BLOCKS, "q1_lag1_autocorr_weekly_log_change": Q1,
           "q2_two_routes": Q2, "q3_deaths_projector_backtest": Q3, "q3_best": BEST,
           "kappa_lag_adjusted": KL}, open(OUT, "w"), indent=1)

print("Q1 lag-1 autocorrelation of the weekly log change:")
for k, (a, n) in Q1.items():
    print("   %-7s %+.4f  (n=%d changes)" % (k, a, n))
print("\nQ2 two independent routes to next week's confirmed deaths:")
print("   kappa(mean2)=%.5f x lag-weighted cases (%.1f) = %.1f per week"
      % (Q2["kappa_mean2"], LAG_W * LEVEL_CASES + (1 - LAG_W) * CA[-1], ROUTE_KAPPA))
print("   EWMA(0.50, 6) of the DEATHS blocks directly  = %.1f per week" % ROUTE_DIRECT)
print("   ratio %.4f ; anchor week printed %d deaths on %d cases"
      % (Q2["ratio_kappa_over_direct"], DE[-1], CA[-1]))
print("\nQ3 walk-forward one-block-ahead backtest on the DEATHS blocks (n=%d):" % Q3[BEST]["n"])
for k in sorted(Q3, key=lambda k: Q3[k]["rms"]):
    print("   %-12s rms %.4f  mae %.4f  bias %+.4f  value now %.1f"
          % (k, Q3[k]["rms"], Q3[k]["mae"], Q3[k]["bias"], Q3[k]["value_now"]))
print("\nkappa, same-block vs lag-adjusted, last 10 blocks:")
for r in KL[-10:]:
    print("   %s  same %.4f   lag-adjusted %.4f"
          % (r["end"], r["kappa_same_block"], r["kappa_lag_adjusted"]))
print("\nwrote", OUT)
