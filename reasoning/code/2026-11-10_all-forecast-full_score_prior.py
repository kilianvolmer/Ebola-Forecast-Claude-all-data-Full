#!/usr/bin/env python3
"""
2026-11-10 combined forecast -- scores the previous rounds' published Numbers
and turning-point calls against the in-repo DRC series as it now stands
(observations to 2026-10-31).

CORRECTION relative to the first draft of this script (which was written before
the container restart and is superseded here): the published `type=new` row at
horizon +k>=2 is the increase over the SEVEN DAYS ENDING on horizon_date, not
the increase from the anchor.  The earlier version compared the 7-day quantiles
with the whole anchor-to-horizon increment, which inflated every observation at
+2..+4 and produced a spurious "90% coverage 0.35 / mean percentile 92" read.
Only the +1 row is an anchor-to-horizon bridging interval.

Partial windows (horizon beyond the last observation) are scored by scaling the
published quantiles by the day-of-week-neutral share of the window elapsed,
using the day-of-week factors re-estimated in the fit step, rather than by the
crude day count.
"""
import csv, json, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SER  = f"{ROOT}/data/processed/DRC_numerical_data_daily.csv"
FIT  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_fit.json"
OUT  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_score_prior.json"
QL   = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
QN   = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
        "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
ROUNDS = ["2026-09-29", "2026-10-06", "2026-10-13", "2026-10-20", "2026-10-27",
          "2026-11-03"]
# A partial window is scored only if at least this share of its DOW-neutral
# exposure has elapsed; below it the scaling is too speculative to be evidence.
MIN_ELAPSED = 0.80

cases, deaths = {}, {}
for r in csv.DictReader(open(SER)):
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"].strip():
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"].strip():
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
LAST_C = max(cases); LAST_D = max(deaths); LAST = min(LAST_C, LAST_D)
fit = json.load(open(FIT))
DOW = {"cases": np.array(fit["dow_cases"]), "deaths": np.array(fit["dow_deaths"])}


def expo(a, b, metric):
    """DOW-neutral exposure of the half-open interval (a, b]."""
    s, d = 0.0, a + dt.timedelta(1)
    while d <= b:
        s += DOW[metric][d.weekday()]
        d += dt.timedelta(1)
    return s


def pct_of(qs, x):
    v = np.array(qs, float)
    if x <= v[0]:
        return 5.0 if x == v[0] else 0.0
    if x >= v[-1]:
        return 95.0 if x == v[-1] else 100.0
    return float(np.interp(x, v, QL))


rows = []
print("series runs to", LAST, " cases", cases[LAST], " deaths", deaths[LAST])
print(f"\n{'round':<12}{'anchor':<12}{'h':<4}{'horizon':<12}{'metric':<8}"
      f"{'median':>8}{'obs':>8}{'ratio':>7}{'pctile':>8}{'90%':>6}  note")
for rd in ROUNDS:
    for r in csv.DictReader(open(f"{ROOT}/forecasts/all/numbers/{rd}_full.csv")):
        if r["type"] != "new":
            continue
        m = r["metric"]; cum = cases if m == "cases" else deaths
        a = dt.date.fromisoformat(r["anchor_date"])
        h = dt.date.fromisoformat(r["horizon_date"])
        # window the published `new` row actually refers to
        start = a if r["horizon"] == "+1" else h - dt.timedelta(7)
        if start not in cum:
            continue
        qs = [int(r[n]) for n in QN]
        if h in cum:
            obs = cum[h] - cum[start]; note = "full window"
        else:
            if LAST <= start:
                continue
            frac = expo(start, LAST, m) / expo(start, h, m)
            if frac < MIN_ELAPSED:
                continue
            obs = cum[LAST] - cum[start]
            qs = [int(round(q * frac)) for q in qs]
            note = f"partial {frac:.2f} of window (DOW-neutral)"
        pc = pct_of(qs, obs)
        cov = "in" if qs[0] <= obs <= qs[-1] else "OUT"
        print(f"{rd:<12}{r['anchor_date']:<12}{r['horizon']:<4}{r['horizon_date']:<12}"
              f"{m:<8}{qs[9]:>8}{obs:>8}{obs/max(qs[9],1):>7.3f}{pc:>8.1f}{cov:>6}  {note}")
        rows.append({"round": rd, "h": r["horizon"], "metric": m, "median": qs[9],
                     "obs": obs, "ratio": obs / max(qs[9], 1), "pctile": pc,
                     "covered": cov == "in", "note": note})

summ = {}
pcs = [x["pctile"] for x in rows]
summ["all"] = {"n": len(rows), "mean_pctile": float(np.mean(pcs)),
               "median_pctile": float(np.median(pcs)),
               "cov90": float(np.mean([x["covered"] for x in rows])),
               "median_ratio": float(np.median([x["ratio"] for x in rows]))}
print(f"\nall {len(pcs)} scored horizons: mean percentile {np.mean(pcs):.1f}, "
      f"median {np.median(pcs):.1f}, 90% coverage {np.mean([x['covered'] for x in rows]):.2f}, "
      f"median obs/median-forecast {np.median([x['ratio'] for x in rows]):.3f}")
for m in ("cases", "deaths"):
    sub = [x for x in rows if x["metric"] == m]
    summ[m] = {"n": len(sub), "mean_pctile": float(np.mean([x["pctile"] for x in sub])),
               "cov90": float(np.mean([x["covered"] for x in sub])),
               "median_ratio": float(np.median([x["ratio"] for x in sub]))}
    print(f"  {m:<7}: n {len(sub):>2}  mean percentile {np.mean([x['pctile'] for x in sub]):5.1f}  "
          f"90% coverage {np.mean([x['covered'] for x in sub]):.2f}  "
          f"median obs/med {np.median([x['ratio'] for x in sub]):.3f}")
for hh in ("+1", "+2", "+3", "+4"):
    sub = [x for x in rows if x["h"] == hh]
    if sub:
        summ[hh] = {"n": len(sub), "mean_pctile": float(np.mean([x["pctile"] for x in sub])),
                    "cov90": float(np.mean([x["covered"] for x in sub])),
                    "median_ratio": float(np.median([x["ratio"] for x in sub]))}
        print(f"  {hh:<7}: n {len(sub):>2}  mean percentile {np.mean([x['pctile'] for x in sub]):5.1f}  "
              f"90% coverage {np.mean([x['covered'] for x in sub]):.2f}  "
              f"median obs/med {np.median([x['ratio'] for x in sub]):.3f}")

print("\n--- 2026-11-03 round only (the immediately preceding one) ---")
for x in rows:
    if x["round"] == "2026-11-03":
        print(f"  {x['metric']:<7} {x['h']}  median {x['median']:>5}  observed {x['obs']:>5}  "
              f"ratio {x['ratio']:5.3f}  percentile {x['pctile']:5.1f}  "
              f"{'in' if x['covered'] else 'OUT'}  ({x['note']})")

# ---- turning points of the 2026-10-20 round, +1 -----------------------------
print("\n--- 2026-11-03 turning points, +1: its W_now vs what the observed days imply ---")
tp = list(csv.DictReader(open(f"{ROOT}/forecasts/all/turning_points/2026-11-03_full.csv")))
a = dt.date(2026, 10, 31)   # the 2026-11-03 round's anchor
tpout = {}
for metric, cum in (("cases", cases), ("deaths", deaths)):
    wnow = cum[a] - cum[a - dt.timedelta(7)]
    obs = cum[LAST] - cum[a]
    wk_equiv = obs * expo(a, a + dt.timedelta(7), metric) / expo(a, LAST, metric)
    tpout[metric] = {"W_now_prior": wnow, "observed_6d": obs,
                     "week_equivalent_dow_neutral": wk_equiv, "ratio": wk_equiv / wnow,
                     "prior": {r["event"]: float(r["probability"]) for r in tp
                               if r["metric"] == metric and r["horizon"] == "+1"}}
    print(f"  {metric}: prior W_now (7 d to 10-24) = {wnow}; observed 7 d to 10-31 = {obs} "
          f"(DOW-neutral week equivalent {wk_equiv:.0f}); ratio {wk_equiv/wnow:.3f}")
    for e, v in tpout[metric]["prior"].items():
        print(f"      prior P({e:<24}) = {v}")

# ---- spillover realisation --------------------------------------------------
sp = {r["neighbour_country"] + "|" + r["event"] + "|" + r["horizon"]: float(r["probability"])
      for r in csv.DictReader(open(f"{ROOT}/forecasts/all/spread/2026-10-27_full.csv"))}
print("\n--- spillover realisation between the two cutoffs (2026-10-27 -> 2026-11-10) ---")
print("  Uganda cumulative confirmed cases (data/processed/uganda/numerical_data_uganda_cases.csv):"
      " unchanged at 20, last confirmed case 2026-06-21.")
print("  No land-border neighbour reported a new confirmed BDBV case in the week.")
print("  prior ANY_NEIGHBOUR imported_case +1 was %.3f, Uganda +1 was %.3f -> realised 0."
      % (sp["ANY_NEIGHBOUR|imported_case|+1"], sp["Uganda|imported_case|+1"]))
print("  Non-neighbour realisations in the week (data/spread-summaries/spread_summary.json;"
      " ECDC event 2026-EIP-00026 updates of 6 and 9 Nov 2026): Kenya still 9 confirmed"
      " cases, last case 20 Oct; Nigeria still a single imported case; a NEW exportation"
      " appears -- a confirmed frontline worker from Butembo (North Kivu) medevaced by"
      " private jet from Bunia to the UNITED KINGDOM, INSP SitReps N(175)/N(176) of 5-6 Nov"
      " 2026, and the United Kingdom is added as an affected country in spread_summary.json."
      " None of Kenya, Nigeria, Switzerland or the United Kingdom shares a land border with"
      " DRC, so none is a neighbour row.")
print("  Uganda: cumulative confirmed cases unchanged at 20, last confirmed case 2026-06-21,"
      " outbreak declared over 2026-07-28; its DRC-border travel measures remain in force"
      " (ECDC update of 9 Nov 2026).")
print("  Cross-border movement did NOT stop: INSP SitRep N(174) (4 Nov 2026) records the"
      " body of a 37-year-old man COMING FROM ARUA (UGANDA) intercepted at the Sans Plainte"
      " point of control (Ariwara, Ituri), validated and given a safe and dignified burial.")

json.dump({"rows": rows, "summary": summ, "turning_points_plus1": tpout,
           "prior_spread_plus1": {k: v for k, v in sp.items() if "|+1" in k}},
          open(OUT, "w"), indent=1)
print("\nwrote", OUT)
