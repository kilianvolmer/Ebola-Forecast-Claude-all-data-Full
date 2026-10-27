#!/usr/bin/env python3
"""
2026-10-27 combined forecast -- turns the CORRECTED rolling-origin score of the
four previous published rounds into an explicit calibration correction for this
round's predictive distribution.

For every scored row the published median predicts the count in a window whose
CENTRE sits t_k weeks after that round's anchor.  Two regressions of
log(observed / published median) are run per metric:

  (A) pooled            log r = a + b t
  (B) round fixed effects   log r = a_round + b t
(B) is the one used: it separates the LEVEL bias of each round (a_round, which
depends on where that round's anchor week happened to sit) from the WITHIN-ROUND
GROWTH bias b, which is the bias in the shape of the forecast across horizons
and is the part that carries over to a new round with a new anchor.

What is applied, and why:
  * GROWTH.  b is real and persistent for both metrics, so the case growth is
    raised by CALIB_SHRINK x b_cases.
  * LEVEL.   NOT applied.  The case round intercepts fall monotonically
    (+0.185, +0.104, +0.082, -0.025): the level estimator has already been
    corrected and the most recent round's level was, if anything, slightly high.
    For deaths the most recent intercept (+0.187) rests on a single six-day
    observation of an unusually high death:case week, and this round's rho_0
    already starts from that week, so adding a level shift would double-count.
  * DEATHS beyond cases.  b_deaths - b_cases is carried as a drift of the
    reported death:case ratio, but CAPPED at DC_DRIFT_CAP_WK, the ratio drift
    actually realised in the series (weekly deaths/cases grew +1.9 %/wk over the
    last four anchor-aligned weeks and +2.0 %/wk over the last eight), and then
    halved again by DC_DRIFT_HALVING because the 2026-10-20 round's deaths miss
    was mostly an anchor-week artefact of the SAME mean-reverting structure
    (it anchored on a 0.455 ratio week, this round anchors on a 0.550 week), a
    symmetric error the reversion itself already handles.

Writes reasoning/code/2026-10-27_all-forecast-full_calibration.json
"""
import csv, json
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SCORE = f"{ROOT}/reasoning/code/2026-10-27_all-forecast-full_score_prior.json"
OUT   = f"{ROOT}/reasoning/code/2026-10-27_all-forecast-full_calibration.json"
ROUNDS = ["2026-09-29", "2026-10-06", "2026-10-13", "2026-10-20"]

# Shrinkage of the fitted bias toward zero: the four rounds share observation
# weeks (the week to 2026-10-25 is scored in all four), so the effective sample
# is ~4-6 independent window-metric pairs, not 20; and the most recent case call
# landed exactly on its median.  A half-weight shrink is the conventional
# treatment of a noisy bias estimate; 0.45 is used.
CALIB_SHRINK = 0.45
# Hard caps, so a small overlapping sample can never move the centre far.
MAX_GROWTH_CORR_WK = 0.045
DC_DRIFT_CAP_WK    = 0.020      # realised ratio drift, 4-week and 8-week
DC_DRIFT_HALVING   = 0.50       # symmetric-anchor argument above

HOR = {}
for rd in ROUNDS:
    for r in csv.DictReader(open(f"{ROOT}/forecasts/all/numbers/{rd}_full.csv")):
        if r["type"] == "new":
            dfa = int(r["days_from_anchor"])
            HOR[(rd, r["horizon"])] = (dfa, dfa if r["horizon"] == "+1" else 7)

sc = json.load(open(SCORE))
res = {"CALIB_SHRINK": CALIB_SHRINK, "rows": [], "pooled": {}, "fixed_effects": {}}
for row in sc["rows"]:
    dfa, wl = HOR[(row["round"], row["h"])]
    res["rows"].append({**row, "t_centre_wk": (dfa - wl / 2.0) / 7.0,
                        "log_ratio": float(np.log(row["ratio"]))})

for metric in ("cases", "deaths"):
    sub = [r for r in res["rows"] if r["metric"] == metric]
    x = np.array([r["t_centre_wk"] for r in sub]); y = np.array([r["log_ratio"] for r in sub])
    b, a = np.polyfit(x, y, 1)
    res["pooled"][metric] = {"n": len(sub), "a": float(a), "b_per_week": float(b),
                             "mean_log_ratio": float(y.mean())}
    rounds = sorted({r["round"] for r in sub})
    X = np.array([[1.0 if r["round"] == q else 0.0 for q in rounds] + [r["t_centre_wk"]]
                  for r in sub])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    yhat = X @ beta
    res["fixed_effects"][metric] = {
        "rounds": rounds, "intercepts": [float(v) for v in beta[:-1]],
        "b_within_round_per_week": float(beta[-1]),
        "resid_sd": float(np.std(y - yhat, ddof=len(beta))),
        "r2": float(1 - np.sum((y - yhat) ** 2) / np.sum((y - y.mean()) ** 2)),
    }

bC = res["fixed_effects"]["cases"]["b_within_round_per_week"]
bD = res["fixed_effects"]["deaths"]["b_within_round_per_week"]
g_corr = float(np.clip(CALIB_SHRINK * bC, -MAX_GROWTH_CORR_WK, MAX_GROWTH_CORR_WK))
dc_raw = CALIB_SHRINK * (bD - bC)
dc_corr = float(DC_DRIFT_HALVING * min(max(dc_raw, 0.0), DC_DRIFT_CAP_WK))
res["applied"] = {
    "cases_growth_shift_per_week": g_corr,
    "cases_level_log_shift": 0.0,
    "dc_ratio_drift_per_week": dc_corr,
    "dc_drift_uncapped": float(dc_raw),
}
json.dump(res, open(OUT, "w"), indent=1)

print("Rolling-origin bias of the four previous rounds (corrected windows)")
print(f"{'metric':<8}{'n':>3}{'pooled a':>11}{'pooled b/wk':>13}"
      f"{'within-round b/wk':>20}{'R2(FE)':>8}")
for m in ("cases", "deaths"):
    p = res["pooled"][m]; f = res["fixed_effects"][m]
    print(f"{m:<8}{p['n']:>3}{p['a']:>11.4f}{p['b_per_week']:>13.4f}"
          f"{f['b_within_round_per_week']:>20.4f}{f['r2']:>8.2f}")
    print("         round level intercepts: "
          + ", ".join(f"{q} {v:+.3f}" for q, v in zip(f["rounds"], f["intercepts"])))
print("\nApplied (shrink %.2f):" % CALIB_SHRINK)
for k, v in res["applied"].items():
    print(f"  {k:<30} {v:+.4f}")
print("\nwrote", OUT)
