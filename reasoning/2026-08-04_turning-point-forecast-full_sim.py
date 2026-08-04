#!/usr/bin/env python3
"""
Monte-Carlo regime-classification simulation for the DRC arm of the 2026
Bundibugyo virus disease outbreak.  forecast_date = 2026-08-04, anchor
2026-08-02 (data/processed/DRC_numerical_data_daily.csv).

Purpose: discipline the turning-point probabilities, NOT to forecast counts.

Process (weekly, on the log scale)
  g_{t+1} = mu_t + phi (g_t - mu_t) + eps ,  eps ~ N(0, sigma)
  mu_t    = mu0 + delta * t                 (delta = uncertain control drift)
plus two reporting-artifact hazards per week
  * retrospective harmonisation / backfill  -> positive step in the reported week
    (INSP integrated the harmonised Ituri + North Kivu provincial databases on
     22 Jul 2026: +369 cases and +236 deaths in one day, of which ~298 / ~198
     excess; Haut-Uele deaths integrated 30 Jul; North Kivu +9 and Haut-Uele +4
     retrospective deaths on 2 Aug)
  * operational disruption / reporting blackout -> negative step
    (Mongbwalu hospital entrance blocked by unpaid responders 3 Aug 2026;
     Butembo/Beni burial-team and ambulance obstruction 31 Jul - 1 Aug;
     Haut-Uele and Tshopo transmitted no alert/laboratory decks 1-2 Aug)

Deaths are a lagged convolution of cases (lags 1/2/3 weeks, weights .45/.35/.20)
times a drifting reported-CFR, so the case-to-death lag is structural
(onset-to-death 9.3 d, Nash RK et al., Lancet Infect Dis 2024;24(12):e762-e773).

Endpoint classification on the smoothed 2-week weekly log-growth g_hat:
  plateau         : -0.07 <= g_hat <= +0.07
  peak_decline    : g_hat < -0.07 AND endpoint below the running maximum
  reacceleration  : g_hat >= +0.25
  continued_trend : otherwise (+0.07 < g_hat < +0.25)
"""
import numpy as np

rng = np.random.default_rng(20260804)
N = 300_000
H = 4

# ---- observed adjusted weekly series (from the analysis script) -------------
# allocation A: 22-Jul harmonisation excess removed (neighbour-mean replacement)
# allocation B: excess redistributed backward over the 4 weeks ending 19 Jul
# allocation C: raw series (excess left where published)
WEEKS = {
    "A": dict(
        cases=[240.0, 255.5, 320.5, 339.0, 460.0, 540.8, 540.0],
        deaths=[75.0, 112.5, 141.5, 198.0, 248.0, 273.8, 239.0],
        w=0.45,
    ),
    "B": dict(
        cases=[240.0, 310.9, 390.0, 412.5, 559.8, 540.8, 540.0],
        deaths=[75.0, 144.4, 181.6, 254.1, 318.2, 271.8, 270.0],
        w=0.40,
    ),
    "C": dict(
        cases=[240.0, 255.5, 320.5, 339.0, 460.0, 839.0, 540.0],
        deaths=[75.0, 112.5, 141.5, 198.0, 248.0, 470.0, 270.0],
        w=0.15,
    ),
}

PHI = 0.35
LO, HI, REACC = -0.07, 0.07, 0.25


def classify(w_path, w_hist_max, mode="smoothed"):
    """w_path: (N, H+2) weekly incidence, cols 0,1 = the two observed weeks.

    mode='smoothed': g_hat = mean of the endpoint week's growth and the previous
      week's growth.  At +1 the previous week is the *observed* anchor week, so
      the anchor's own (flat/negative) growth enters the classification -- this
      is the variant that treats the observed flat week as part of the signal.
    mode='forward': g_hat uses only simulated (post-anchor) weeks, so the
      classification is driven purely by what happens after the anchor.
    """
    g = np.log(w_path[:, 1:] / w_path[:, :-1])          # (N, H+1); col 0 = anchor week
    out = np.empty((w_path.shape[0], H), dtype="U16")
    running_max = np.maximum.accumulate(
        np.concatenate([np.full((w_path.shape[0], 1), w_hist_max), w_path[:, 2:]], axis=1),
        axis=1,
    )
    for k in range(H):
        if mode == "smoothed" or k == 0:
            ghat = 0.5 * (g[:, k] + g[:, k + 1]) if mode == "smoothed" else g[:, 1]
        else:
            ghat = 0.5 * (g[:, k] + g[:, k + 1])
        below = w_path[:, k + 2] < running_max[:, k]
        lab = np.where(ghat >= REACC, "reacceleration",
              np.where((ghat < LO) & below, "peak_decline",
              np.where(ghat <= HI, "plateau", "continued_trend")))
        out[:, k] = lab
    return out


def simulate(series, mu0, g0, delta_mu, delta_sd, sigma,
             p_backfill, p_disrupt, hist_max, cfr_mode=False, cases_path=None):
    delta = rng.normal(delta_mu, delta_sd, N)
    g = np.full(N, g0)
    w = np.full(N, series[-1], dtype=float)
    path = np.empty((N, H + 2))
    path[:, 0] = series[-2]
    path[:, 1] = series[-1]
    for k in range(H):
        mu = mu0 + delta * (k + 1)
        g = mu + PHI * (g - mu) + rng.normal(0.0, sigma, N)
        step = g.copy()
        # reporting artifacts
        bf = rng.random(N) < p_backfill
        step += bf * rng.uniform(0.18, 0.50, N)
        ds = rng.random(N) < p_disrupt
        step -= ds * rng.uniform(0.12, 0.35, N)
        w = w * np.exp(step)
        path[:, k + 2] = w
    return path


def summarise(labels, weight, acc):
    for k in range(H):
        vals, cnt = np.unique(labels[:, k], return_counts=True)
        for v, c in zip(vals, cnt):
            acc[k][v] = acc[k].get(v, 0.0) + weight * c / labels.shape[0]


def run(tag, mu0_shift=0.0, delta_mu=-0.035, delta_sd=0.045,
        p_backfill=0.15, p_disrupt=0.15, mode="smoothed", weights=None):
    acc_c = [dict() for _ in range(H)]
    acc_d = [dict() for _ in range(H)]
    for name, cfg in WEEKS.items():
        cs, ds = cfg["cases"], cfg["deaths"]
        wt = cfg["w"] if weights is None else weights[name]
        lg = np.diff(np.log(cs))
        mu0 = float(np.mean(lg[-4:])) + mu0_shift
        g0 = float(lg[-1])
        sigma = float(np.std(lg, ddof=1)) * np.sqrt(1 - PHI**2)
        pc = simulate(cs, mu0, g0, delta_mu, delta_sd, sigma,
                      p_backfill, p_disrupt, max(cs))
        summarise(classify(pc, max(cs), mode), wt, acc_c)

        # deaths: lagged convolution of the case path x drifting reported CFR
        lgd = np.diff(np.log(ds))
        sigd = float(np.std(lgd, ddof=1)) * np.sqrt(1 - PHI**2)
        full = np.concatenate([np.tile(cs[-3:-1], (N, 1)), pc[:, 1:]], axis=1)
        # weights .45/.35/.20 at lags 1/2/3 weeks
        conv = (0.45 * full[:, 2:-1] + 0.35 * full[:, 1:-2] + 0.20 * full[:, :-3])
        cfr0 = ds[-1] / (0.45 * cs[-2] + 0.35 * cs[-3] + 0.20 * cs[-4])
        noise = rng.normal(0.0, sigd * 0.8, (N, conv.shape[1])).cumsum(axis=1) * 0.5
        cfr_drift = rng.normal(-0.01, 0.03, (N, 1)) * np.arange(1, conv.shape[1] + 1)
        dp = conv * cfr0 * np.exp(noise + cfr_drift)
        # retrospective death attachment / swab-throughput artifacts
        bf = rng.random(dp.shape) < 0.20
        dp = dp * np.exp(bf * rng.uniform(0.10, 0.40, dp.shape))
        ds_ = rng.random(dp.shape) < 0.18
        dp = dp * np.exp(-1.0 * ds_ * rng.uniform(0.10, 0.30, dp.shape))
        dpath = np.concatenate([np.tile([ds[-2], ds[-1]], (N, 1)), dp[:, -H:]], axis=1)
        summarise(classify(dpath, max(ds), mode), wt, acc_d)

    print(f"\n=== {tag} ===")
    for nm, acc in (("cases", acc_c), ("deaths", acc_d)):
        print(f"  {nm}:")
        for k in range(H):
            a = acc[k]
            ct = a.get("continued_trend", 0.0)
            pl = a.get("plateau", 0.0)
            pk = a.get("peak_decline", 0.0)
            re = a.get("reacceleration", 0.0)
            print(f"    +{k+1}  cont {ct:.3f}  plat {pl:.3f}  peak {pk:.3f} "
                  f" reacc {re:.3f}  | any {pl+pk+re:.3f}")


run("BASE  (control drift -0.035/wk, artifacts on)")
run("BASE, FORWARD-ONLY classifier", mode="forward")
run("FORWARD-ONLY, alloc A only", mode="forward", weights=dict(A=1.0, B=0.0, C=0.0))
run("FORWARD-ONLY, alloc B only", mode="forward", weights=dict(A=0.0, B=1.0, C=0.0))
run("SMOOTHED, drop alloc C", weights=dict(A=0.53, B=0.47, C=0.0))
run("NO CONTROL DRIFT", delta_mu=0.0, delta_sd=0.045)
run("STRONG CONTROL  (-0.07/wk)", delta_mu=-0.070, delta_sd=0.045)
run("ARTIFACTS OFF", p_backfill=0.0, p_disrupt=0.0)
run("ARTIFACTS HIGH (0.25/0.25)", p_backfill=0.25, p_disrupt=0.25)
run("HIGHER BASE GROWTH (+0.05 shift)", mu0_shift=0.05)
