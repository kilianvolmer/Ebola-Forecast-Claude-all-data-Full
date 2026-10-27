#!/usr/bin/env python3
"""
2026-10-27 numbers forecast -- KAPPA BACKTEST.

The single biggest lever on the death forecast is KAPPA_BASE, the confirmed-deaths-per-
confirmed-case ratio carried forward from the anchor.  The anchor week (ending 2026-10-24)
printed kappa = 0.550, the highest of the last ten weekly blocks, against a last-5-block
mean of 0.498.  Carrying the anchor forward rather than the blend moves the +1 death
median by +8%.  This script decides the question empirically instead of by assertion:
it walks the in-repo weekly blocks and asks which estimator of kappa would have predicted
the NEXT block's confirmed deaths best, using exactly the lag structure the model uses.

Reads ONLY: reasoning/code/2026-10-27_numbers-forecast-full_frame.json (built from
data/processed/DRC_numerical_data_daily.csv).

Run: /usr/bin/python3 -I reasoning/code/2026-10-27_numbers-forecast-full_kappacheck.py
"""
import json, math, os, statistics as st

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-10-27_numbers-forecast-full_frame.json")
OUT   = os.path.join(ROOT, "reasoning/code/2026-10-27_numbers-forecast-full_kappacheck.json")

F  = json.load(open(FRAME))
WB = F["weekly_blocks"]                       # oldest -> anchor, Saturday-ending
LAG_W_CURRENT, LAG_W_PREV = 0.80, 0.20        # same lag split the model uses

kap = [w["kappa"] for w in WB]

# ---- 1. is kappa persistent at all? ---------------------------------------------
def acf1(x):
    m = st.mean(x); n = len(x)
    num = sum((x[i] - m) * (x[i + 1] - m) for i in range(n - 1))
    den = sum((v - m) ** 2 for v in x)
    return num / den

# ---- 2. walk-forward: predict block t+1's deaths from information up to block t ---
# estimators of kappa, all computable at time t
def est_anchor(i):       return kap[i]
def est_lagged(i):       return WB[i]["deaths"] / (LAG_W_CURRENT * WB[i]["cases"] + LAG_W_PREV * WB[i-1]["cases"])
def est_last5(i):        return st.mean(kap[max(0, i-4):i+1])
def est_last28(i):       return sum(w["deaths"] for w in WB[i-3:i+1]) / sum(w["cases"] for w in WB[i-3:i+1])
def est_blend(i):        return 0.30*est_lagged(i) + 0.35*est_last28(i) + 0.35*est_last5(i)
def est_allmean(i):      return st.mean(kap[:i+1])

ESTS = {"anchor block": est_anchor, "lagged anchor": est_lagged,
        "last-5 mean": est_last5, "28-day trailing": est_last28,
        "published blend": est_blend, "expanding mean": est_allmean}

rows, errs = [], {k: [] for k in ESTS}
start = 5                                   # need 5 prior blocks for last5/last28
for i in range(start, len(WB) - 1):
    # the model's death equation for the NEXT block, given that block's ACTUAL cases
    # (so the test isolates the kappa choice from the case forecast)
    lagged_cases = LAG_W_CURRENT * WB[i+1]["cases"] + LAG_W_PREV * WB[i]["cases"]
    actual = WB[i+1]["deaths"]
    row = {"predict_block_end": WB[i+1]["end"], "actual_deaths": actual}
    for name, f in ESTS.items():
        pred = f(i) * lagged_cases
        e = math.log(actual / pred)
        errs[name].append(e)
        row[name] = {"kappa": round(f(i), 4), "pred": round(pred, 1), "log_err": round(e, 4)}
    rows.append(row)

summary = {}
for name, e in errs.items():
    summary[name] = {"n": len(e), "mean_log_err": st.mean(e),
                     "rms_log_err": math.sqrt(sum(v*v for v in e) / len(e)),
                     "mean_abs_log_err": st.mean(abs(v) for v in e)}

best = min(summary, key=lambda k: summary[k]["rms_log_err"])

print(f"kappa series ({len(kap)} weekly blocks, {WB[0]['end']} .. {WB[-1]['end']}):")
print("  " + " ".join(f"{k:.3f}" for k in kap))
print(f"  mean {st.mean(kap):.4f}  sd {st.pstdev(kap):.4f}  lag-1 autocorrelation {acf1(kap):+.3f}")
print(f"  anchor block {kap[-1]:.4f} = {(kap[-1]-st.mean(kap))/st.pstdev(kap):+.2f} sd from the series mean")
print()
print(f"walk-forward test, {len(rows)} one-block-ahead predictions, actual next-block cases supplied:")
print(f"  {'estimator':18s} {'mean log err':>13s} {'rms log err':>12s} {'mean |log err|':>15s}")
for name in ESTS:
    s = summary[name]
    print(f"  {name:18s} {s['mean_log_err']:+13.4f} {s['rms_log_err']:12.4f} {s['mean_abs_log_err']:15.4f}")
print(f"\n  lowest rms: {best}")
print(f"\nwhat each estimator says about the block AFTER the anchor:")
i = len(WB) - 1
for name, f in ESTS.items():
    print(f"  {name:18s} kappa = {f(i):.4f}")

json.dump({"generated_by": "reasoning/code/2026-10-27_numbers-forecast-full_kappacheck.py",
           "kappa_series": kap, "lag1_autocorrelation": acf1(kap),
           "kappa_mean": st.mean(kap), "kappa_sd": st.pstdev(kap),
           "walk_forward": rows, "summary": summary, "lowest_rms": best,
           "kappa_for_next_block": {n: f(i) for n, f in ESTS.items()}},
          open(OUT, "w"), indent=1)
print(f"\nwrote {OUT}")
