#!/usr/bin/env python3
"""
2026-11-03 numbers forecast -- kappa (confirmed deaths per confirmed case) backtest.

Which estimator of kappa, computed from information available at the end of block t,
would best have predicted block t+1's confirmed deaths?  The test SUPPLIES block t+1's
actual confirmed cases, so it isolates the kappa choice from the case forecast.

Input : reasoning/code/2026-11-03_numbers-forecast-full_frame.json
Output: reasoning/code/2026-11-03_numbers-forecast-full_kappacheck.json
"""
import json, math, os
ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
F = json.load(open(os.path.join(ROOT, "reasoning/code/2026-11-03_numbers-forecast-full_frame.json")))
B = F["kappa_blocks"]
LAG_W_CURRENT, LAG_W_PREV = 0.80, 0.20

def est(i):
    """kappa estimators usable at the END of block i (predicting block i+1)."""
    k = {}
    k["anchor_block"]  = B[i]["kappa"]
    k["lagged_anchor"] = B[i]["deaths"] / (LAG_W_CURRENT * B[i]["cases"] + LAG_W_PREV * B[i - 1]["cases"])
    k["last5_mean"]    = sum(b["kappa"] for b in B[max(0, i - 4):i + 1]) / len(B[max(0, i - 4):i + 1])
    w4 = B[max(0, i - 3):i + 1]
    k["trailing_28d"]  = sum(b["deaths"] for b in w4) / sum(b["cases"] for b in w4)
    w2 = B[i - 1:i + 1]
    k["trailing_14d"]  = sum(b["deaths"] for b in w2) / sum(b["cases"] for b in w2)
    k["expanding_mean"]= sum(b["kappa"] for b in B[:i + 1]) / (i + 1)
    k["blend_30_35_35"]= 0.30 * k["lagged_anchor"] + 0.35 * k["trailing_28d"] + 0.35 * k["last5_mean"]
    k["blend_25_35_40"]= 0.25 * k["lagged_anchor"] + 0.35 * k["trailing_28d"] + 0.40 * k["last5_mean"]
    k["blend_40_30_30"]= 0.40 * k["lagged_anchor"] + 0.30 * k["trailing_28d"] + 0.30 * k["last5_mean"]
    # PUBLISHED estimator: a 50/50 hedge between the two best-performing families, the
    # 14-day trailing ratio and last round's three-way blend.  With only 11 one-block-ahead
    # tests the gap between them (rms 0.0717 vs 0.0741) is well inside sampling noise, so
    # the hedge is preferred to picking the nominal winner outright.
    k["published_hedge"] = 0.50 * k["trailing_14d"] + 0.50 * k["blend_30_35_35"]
    return k

NAMES = list(est(5).keys())
errs = {n: [] for n in NAMES}
rows = []
for i in range(4, len(B) - 1):
    k = est(i)
    nxt = B[i + 1]
    lagged_cases = LAG_W_CURRENT * nxt["cases"] + LAG_W_PREV * B[i]["cases"]
    row = {"predict_block_end": nxt["end"], "actual_deaths": nxt["deaths"],
           "actual_cases": nxt["cases"], "kappas": k, "pred": {}}
    for n in NAMES:
        pred = k[n] * lagged_cases
        row["pred"][n] = pred
        errs[n].append(math.log(nxt["deaths"] / pred))
    rows.append(row)

summary = {}
for n in NAMES:
    e = errs[n]
    summary[n] = {"n": len(e), "mean_log_err": sum(e) / len(e),
                  "rms_log_err": math.sqrt(sum(x * x for x in e) / len(e)),
                  "mean_abs_log_err": sum(abs(x) for x in e) / len(e),
                  "value_now": est(len(B) - 1)[n]}
best = min(summary, key=lambda n: summary[n]["rms_log_err"])

ks = [b["kappa"] for b in B]
m = sum(ks) / len(ks)
sd = math.sqrt(sum((x - m) ** 2 for x in ks) / (len(ks) - 1))
ac1 = (sum((ks[i] - m) * (ks[i + 1] - m) for i in range(len(ks) - 1)) / (len(ks) - 1)) / (sd * sd)

out = {"generated_by": "reasoning/code/2026-11-03_numbers-forecast-full_kappacheck.py",
       "n_one_block_ahead_tests": len(rows), "rows": rows, "summary": summary,
       "best_by_rms": best,
       "kappa_series": ks, "kappa_mean": m, "kappa_sd": sd, "kappa_lag1_autocorr": ac1}
json.dump(out, open(os.path.join(ROOT, "reasoning/code/2026-11-03_numbers-forecast-full_kappacheck.json"), "w"), indent=1)

print("one-block-ahead tests:", len(rows))
print("%-18s %8s %10s %10s %10s" % ("estimator", "now", "meanlog", "rmslog", "meanabs"))
for n in sorted(NAMES, key=lambda x: summary[x]["rms_log_err"]):
    s = summary[n]
    print("%-18s %8.4f %+10.4f %10.4f %10.4f" % (n, s["value_now"], s["mean_log_err"],
                                                 s["rms_log_err"], s["mean_abs_log_err"]))
print("\nBEST by rms:", best, "-> kappa now = %.5f" % summary[best]["value_now"])
print("kappa series:", " ".join("%.3f" % k for k in ks))
print("mean %.4f sd %.4f lag-1 autocorr %+.3f" % (m, sd, ac1))
