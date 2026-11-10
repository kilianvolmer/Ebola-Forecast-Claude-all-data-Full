#!/usr/bin/env python3
"""
2026-11-10 combined forecast -- turns the rolling-origin score of the five
previously published rounds into an explicit calibration correction for this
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

Writes reasoning/code/2026-11-10_all-forecast-full_calibration.json
"""
import csv, json
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SCORE = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_score_prior.json"
OUT   = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_calibration.json"
ROUNDS = ["2026-09-29", "2026-10-06", "2026-10-13", "2026-10-20", "2026-10-27",
          "2026-11-03"]
# The 2026-10-27 round is the FIRST whose published medians already carry an
# empirical growth recalibration (+2.265 %/wk).  Its residual is therefore a
# post-correction residual and must NOT be pooled into the estimate of the
# correction still needed.  The applied slope is estimated on the four
# PRE-correction rounds; the full five-round fit is reported alongside.
ROUNDS_UNCORRECTED = ["2026-09-29", "2026-10-06", "2026-10-13", "2026-10-20"]
ROUNDS_CORRECTED   = ["2026-10-27", "2026-11-03"]
# What each corrected round already carried, per week.
ALREADY_APPLIED = {"2026-10-27": 0.02265, "2026-11-03": 0.01539}

# Shrinkage of the fitted bias toward zero.  CUT 0.35 -> 0.12 this round.
# The decisive new evidence is that the SIGN of the bias has reversed in the two
# most recent rounds, which are also the only two that carried a correction:
#   2026-10-27 round, +2 window (7 d to 2026-11-08, 86% elapsed):
#        cases obs/median 0.880 (percentile 18.6), deaths 0.864 (18.3);
#   2026-11-03 round, +1 window (bridge to 2026-11-08, 88% elapsed):
#        cases obs/median 0.924 (percentile 23.8), deaths 0.833 (percentile 8.0).
# Every one of those four observations landed BELOW the published median, after
# five rounds in which almost every observation landed above it.  The measured
# upward bias of the four pre-correction rounds was accumulated while the series
# was recovering from the 2026-09-26 trough (395 cases/week) back to ~505/week;
# it is a property of that EPISODE, not a stable property of the estimator, and
# the series has now turned down (503 -> 453 confirmed cases in the week to the
# anchor, 262 -> 220 confirmed deaths).  Adding growth on top of a fit that is
# already reading a decline would repeat, with the sign flipped, exactly the
# error the correction was built to remove.
# The correction is therefore (a) estimated from BOTH blocks of rounds, the
# corrected block entering as "already applied + residual still needed", and
# (b) shrunk hard.
CALIB_SHRINK = 0.12
# Weight on the post-correction block when the two estimates of the total
# correction needed are combined.  0.55 rather than a count-weighted 6/34
# because those six windows are the ONLY evidence about the corrected estimator
# and the only evidence drawn from the current (post-recovery) regime.
POST_BLOCK_WEIGHT = 0.55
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

# --- fixed-effects fit on the PRE-correction rounds only (the applied one) ---
res["fixed_effects_uncorrected"] = {}
for metric in ("cases", "deaths"):
    sub = [r for r in res["rows"]
           if r["metric"] == metric and r["round"] in ROUNDS_UNCORRECTED]
    x = np.array([r["t_centre_wk"] for r in sub]); y = np.array([r["log_ratio"] for r in sub])
    rounds = sorted({r["round"] for r in sub})
    X = np.array([[1.0 if r["round"] == q else 0.0 for q in rounds] + [r["t_centre_wk"]]
                  for r in sub])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    yhat = X @ beta
    res["fixed_effects_uncorrected"][metric] = {
        "n": len(sub), "rounds": rounds, "intercepts": [float(v) for v in beta[:-1]],
        "b_within_round_per_week": float(beta[-1]),
        "r2": float(1 - np.sum((y - yhat) ** 2) / np.sum((y - y.mean()) ** 2))}

# post-correction residual of the one round that already carried the correction
res["post_correction_residual"] = [
    {"metric": r["metric"], "h": r["h"], "ratio": r["ratio"], "pctile": r["pctile"],
     "log_ratio": r["log_ratio"], "t_centre_wk": r["t_centre_wk"]}
    for r in res["rows"] if r["round"] == "2026-10-27"]
res["ALREADY_APPLIED"] = ALREADY_APPLIED

# --- fixed-effects fit on the CORRECTED rounds (the residual still needed) ---
res["fixed_effects_corrected"] = {}
for metric in ("cases", "deaths"):
    sub = [r for r in res["rows"]
           if r["metric"] == metric and r["round"] in ROUNDS_CORRECTED]
    x = np.array([r["t_centre_wk"] for r in sub]); y = np.array([r["log_ratio"] for r in sub])
    rounds = sorted({r["round"] for r in sub})
    X = np.array([[1.0 if r["round"] == q else 0.0 for q in rounds] + [r["t_centre_wk"]]
                  for r in sub])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    applied_mean = float(np.mean([ALREADY_APPLIED[r["round"]] for r in sub]))
    res["fixed_effects_corrected"][metric] = {
        "n": len(sub), "rounds": rounds, "intercepts": [float(v) for v in beta[:-1]],
        "b_residual_per_week": float(beta[-1]),
        "already_applied_mean_per_week": applied_mean,
        "implied_total_need_per_week": applied_mean + float(beta[-1])}

need = {}
for metric in ("cases", "deaths"):
    pre  = res["fixed_effects_uncorrected"][metric]["b_within_round_per_week"]
    post = res["fixed_effects_corrected"][metric]["implied_total_need_per_week"]
    need[metric] = (1.0 - POST_BLOCK_WEIGHT) * pre + POST_BLOCK_WEIGHT * post
    res["fixed_effects_corrected"][metric]["need_pre_block"] = pre
    res["fixed_effects_corrected"][metric]["need_post_block"] = post
    res["fixed_effects_corrected"][metric]["need_combined"] = need[metric]
res["POST_BLOCK_WEIGHT"] = POST_BLOCK_WEIGHT

bC, bD = need["cases"], need["deaths"]
g_corr = float(np.clip(CALIB_SHRINK * bC, -MAX_GROWTH_CORR_WK, MAX_GROWTH_CORR_WK))
# The death:case drift is now allowed to be NEGATIVE as well as positive: the
# two most recent rounds over-predicted deaths MORE than cases (0.833/0.864
# against 0.924/0.880), the opposite of the September-October pattern, and the
# realised weekly death:case ratio fell 0.521 -> 0.486 in the anchor week.
dc_raw = CALIB_SHRINK * (bD - bC)
dc_corr = float(DC_DRIFT_HALVING * float(np.clip(dc_raw, -DC_DRIFT_CAP_WK, DC_DRIFT_CAP_WK)))
res["applied"] = {
    "cases_growth_shift_per_week": g_corr,
    "cases_level_log_shift": 0.0,
    "dc_ratio_drift_per_week": dc_corr,
    "dc_drift_uncapped": float(dc_raw),
}
json.dump(res, open(OUT, "w"), indent=1)

print("Rolling-origin bias of the five previous rounds (corrected windows)")
print(f"{'metric':<8}{'n':>3}{'pooled a':>11}{'pooled b/wk':>13}"
      f"{'within-round b/wk':>20}{'R2(FE)':>8}")
for m in ("cases", "deaths"):
    p = res["pooled"][m]; f = res["fixed_effects"][m]
    print(f"{m:<8}{p['n']:>3}{p['a']:>11.4f}{p['b_per_week']:>13.4f}"
          f"{f['b_within_round_per_week']:>20.4f}{f['r2']:>8.2f}")
    print("         round level intercepts: "
          + ", ".join(f"{q} {v:+.3f}" for q, v in zip(f["rounds"], f["intercepts"])))
print("\n-- pre-correction rounds only (used for the applied slope) --")
for m in ("cases", "deaths"):
    f = res["fixed_effects_uncorrected"][m]
    print(f"{m:<8}n {f['n']:>3}  within-round b/wk {f['b_within_round_per_week']:+.4f}  R2 {f['r2']:.2f}")
print("\n-- corrected rounds: residual still needed, and implied total need --")
for m in ("cases", "deaths"):
    f = res["fixed_effects_corrected"][m]
    print(f"{m:<8}n {f['n']:>3}  residual b/wk {f['b_residual_per_week']:+.4f}"
          f"  already applied {f['already_applied_mean_per_week']:+.4f}"
          f"  -> implied total need {f['implied_total_need_per_week']:+.4f}")
    print(f"         need_pre {f['need_pre_block']:+.4f}  need_post {f['need_post_block']:+.4f}"
          f"  -> combined (w_post={POST_BLOCK_WEIGHT}) {f['need_combined']:+.4f}")
print("-- post-correction residuals, row by row --")
for r in res["post_correction_residual"]:
    print(f"  {r['metric']:<7}{r['h']}  obs/median {r['ratio']:.3f}  percentile {r['pctile']:.1f}")
print("\nApplied (shrink %.2f):" % CALIB_SHRINK)
for k, v in res["applied"].items():
    print(f"  {k:<30} {v:+.4f}")
print("\nwrote", OUT)
