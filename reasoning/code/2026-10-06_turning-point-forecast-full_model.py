#!/usr/bin/env python3
"""Monte-Carlo regime model for the 2026-10-06 DRC turning-point forecast.

Simulates the LATENT reported 7-day incidence curve of new confirmed cases and new
confirmed deaths forward from the anchor, then classifies each path at each horizon by
the NET change in growth versus the anchor regime.  Outputs the regime probabilities.

All current-outbreak inputs come from ..._fit.json (which reads only in-repo files).
Every judgement call is a named entry of P below.

Writes reasoning/code/2026-10-06_turning-point-forecast-full_sim.json
"""
import json, math, os, sys
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT = os.path.join(ROOT, "reasoning/code/2026-10-06_turning-point-forecast-full_fit.json")
OUT = os.path.join(ROOT, "reasoning/code/2026-10-06_turning-point-forecast-full_sim.json")

SEED = 20261006
NPATH = 300_000
NPATH_SENS = 80_000

P = dict(
    # ---- anchor regime -----------------------------------------------------
    # r0 and its sd come from ..._fit.py (random-effects blend of NB log-linear fits
    # over 14/21/28/42/56-day trailing windows).  SD_MODE: the uncertainty about "the
    # current rate" is taken as sqrt(se_RE^2 + tau^2) -- estimation error plus genuine
    # window-to-window disagreement.
    R0_SD_MODE="se_plus_tau",
    R0_SD_INFLATE=1.4,   # the five trailing-window fits (14/21/28/42/56 d) span 0.037/day
                         # for cases (+0.0210 to -0.0159) -- far more than their individual
                         # standard errors.  sqrt(se_RE^2 + tau^2) understates how unsure we
                         # are about "the current rate", and over-confidence in a single
                         # short-window r0 is exactly how the 2026-09-29 round went wrong,
                         # so the drawn anchor-rate sd is inflated by this factor.
    # B0 (the smoothed "now"): equal-weighted geometric mean of the last three 7-day
    # totals carried forward to the anchor at r0.  The equal-weight 3-week variant
    # minimised the rolling-origin dispersion of (m - r0) at every horizon in
    # ..._backtest.py ("variants"), so it is the estimator used.
    B0_WEIGHTS=(1 / 3, 1 / 3, 1 / 3),

    # ---- two-bloc structure (in-repo provincial laboratory positives) -------
    # bloc A = Ituri + Haut-Uele + Tshopo (declining / flat), bloc B = North Kivu +
    # Bas-Uele + Sud Ubangi (growing).  Shares and the differential are measured in
    # ..._fit.py from the per-province daily positives parsed out of npi_summary.json.
    S_A_MEAN=0.664, S_A_SD=0.050,          # bloc-A share of the anchor week (453 -> 301/152)
    DELTA_MEAN=0.016, DELTA_SD=0.011,      # r_B - r_A per day.  In-repo 14-day estimate
                                           # 0.0126; WHO's 21-day block to 23 Sep implied
                                           # 0.040 (Ituri -26%, North Kivu +73%).  Centred
                                           # just above the newer, narrower estimate.

    # ---- rate dynamics -----------------------------------------------------
    RW_SD=0.0055,        # random-walk sd of each bloc's rate, per day-rate per week.
                         # Scaled to the rolling-origin estimate of genuine 30-day regime
                         # drift (sigma_r ~ 0.005/day over the whole outbreak, ~0.001/day
                         # over the stable post-15-Aug stretch) and to the Rt preprint's
                         # "zones reverse within two to three weeks".
    P_A_IMPROVE=0.55, A_DRIFT_DOWN=-0.0012, A_DRIFT_UP=+0.0010,
    P_B_IMPROVE=0.45, B_DRIFT_DOWN=-0.0035, B_DRIFT_UP=+0.0020,
                         # drift of each bloc's rate, per day-rate per week.

    # ---- a new front opening ------------------------------------------------
    P_FLARE=0.28, FLARE_R=+0.020, FLARE_WEEKS=3,
                         # Alimbongo (new HZ, 2 Oct), Fluvial Corridor / Sud Ubangi /
                         # Dungu preparedness calls repeated daily by INSP.

    # ---- sticky reporting-artefact regime (bends the reported curve) --------
    REG_UP=+0.18, REG_DOWN=-0.13,
    P_ENTER_UP=0.10, P_ENTER_DOWN=0.07, P_REG_PERSIST=0.55,   # per week.  Asymmetric: the
                         # declared national capacity is >4,700 samples/day against 323-474
                         # actually analysed, and 1,132 of the 2,688 alerts raised on
                         # 30 Sep went unverified, so an upward backlog unwind is the more
                         # available artefact.

    # ---- the anchor week's own catch-up component ---------------------------
    P_ANCHOR_CATCHUP=0.35, ANCHOR_CATCHUP=0.07, CATCHUP_UNWIND_DAYS=10,
                         # roll7 fell to 375 on 25 Sep then rebounded to 453 on 2 Oct
                         # while alert verification collapsed to 57.9% on 30 Sep and
                         # recovered to 99.6% the next day.

    # ---- week-level reporting noise that is carried into the CLASSIFICATION -
    SIGMA_W=0.22,        # log-sd of a 7-day reported total about its latent value.  The
                         # rolling-origin decomposition in ..._backtest.py puts it at 0.17
                         # (post-15-Aug anchors) to 0.29 (whole outbreak, inflated by the
                         # 22-25 July backlog dump); in-sample weekly residual sd is 0.125.
    W_PERSIST=0.05,      # share of that VARIANCE carried into the CLASSIFICATION.  A single
                         # week's print landing off-trend and reverting is not a change in
                         # the dynamics ("paths that rise then fall back ... net to plateau");
                         # only the multi-week component bends the curve, and the big
                         # curve-bending artefacts are modelled explicitly above (sticky
                         # regime + anchor catch-up).  Sensitivity: 0.00 / 0.20 / 0.45.
    B0_LOG_SD_CLASS=0.035,
                         # residual uncertainty about WHERE "now" IS after the three-week
                         # smoothing and after the explicit catch-up term.  Enters the
                         # classification only (the path starts at the perturbed level and
                         # is scored against the filed B0), so it is symmetric and unbiased.

    # ---- deaths -------------------------------------------------------------
    DEATH_LAG=9,         # onset-to-death ~9.3 d (Nash et al., Lancet Infect Dis 2024)
    W_LAG=1.00,          # deaths follow the lagged case LEVEL one-for-one; all independent
                         # death movement is carried by the deaths/cases ratio terms below.
                         # High because the weekly deaths/cases ratio has sat in 0.46-0.56 for
                         # nine weeks (0.50 in the anchor week), so deaths track cases with a
                         # lag rather than moving independently.
    RHO_CD=0.75,         # correlation of the drawn case / death anchor rates
    RATIO_RW_SD=0.050,   # random-walk log-sd per week of the weekly deaths/cases ratio.
                         # Observed weekly ratio over the last 8 weeks: .561 .543 .526 .471
                         # .513 .477 .469 .503 -> log-sd 0.066; roughly half of that is the
                         # week-level noise already modelled, the rest is treated as drift.
    RATIO_DRIFT_SD=0.0015,  # per-day drift in the log ratio: post-mortem swabbing coverage
                         # is a policy variable (22 of 38 confirmed deaths on 2 Oct, 57.9%,
                         # were community deaths found by post-mortem swab).
    P_DEATH_BACKFILL=0.12, DEATH_BACKFILL=+0.15,

    # ---- classification archetypes (per-day growth rates) -------------------
    # nearest-archetype (midpoint) partition of the net rate m = ln(L(t)/B0)/t.
    ARCH_PLAT=0.0,       # "incidence has levelled off relative to now"
    PEAK_DROP=0.021,     # peak_decline archetype = r0 - PEAK_DROP.  0.021/day is the
                         # change in r corresponding to dRt ~= -0.30 under the GI used by
                         # this outbreak's own Rt preprint (gamma, mean 15.3 d, sd 9.3 d).
    ARCH_REACC=+0.0165,  # reacceleration archetype: doubling 42 d (dRt ~= +0.35 from r0)
    GI_MEAN=15.3, GI_SD=9.3,
)


def rt_proxy(r, mu=15.3, sd=9.3):
    k = (mu / sd) ** 2
    v = 1.0 + r * mu / k
    return float(v ** k) if v > 0 else float("nan")


def boundaries(r0, p):
    """Midpoints between adjacent archetypes -> the three class boundaries."""
    arch_peak = r0 - p["PEAK_DROP"]
    return dict(peak_cont=0.5 * (arch_peak + r0),
                cont_plat=0.5 * (r0 + p["ARCH_PLAT"]),
                plat_reacc=0.5 * (p["ARCH_PLAT"] + p["ARCH_REACC"]),
                arch_peak=arch_peak)


def b0_from_fit(fit, metric, r0, weights):
    wk = fit["weekly"][metric][-3:]          # oldest -> newest, ending at the anchor
    acc = 0.0
    for i, w in enumerate(wk):               # i=0 is 14 d before the anchor
        lag = 7 * (len(wk) - 1 - i)
        acc += weights[i] * (math.log(w["new"]) + r0 * lag)
    return math.exp(acc / sum(weights))


def simulate(p, fit, npath, seed, horizons):
    rng = np.random.default_rng(seed)
    T = max(horizons)
    r0c = fit["fits"]["cases"]["r0_random_effects"]
    r0d = fit["fits"]["deaths"]["r0_random_effects"]
    sdc = math.hypot(fit["fits"]["cases"]["se_r0"], fit["fits"]["cases"]["tau"]) * p["R0_SD_INFLATE"]
    sdd = math.hypot(fit["fits"]["deaths"]["se_r0"], fit["fits"]["deaths"]["tau"]) * p["R0_SD_INFLATE"]
    B0c = b0_from_fit(fit, "cases", r0c, p["B0_WEIGHTS"])
    B0d = b0_from_fit(fit, "deaths", r0d, p["B0_WEIGHTS"])

    N = npath
    # --- anchor rates, correlated ---
    z1 = rng.standard_normal(N); z2 = rng.standard_normal(N)
    rc0 = r0c + sdc * z1
    rd0 = r0d + sdd * (p["RHO_CD"] * z1 + math.sqrt(1 - p["RHO_CD"] ** 2) * z2)

    sA = np.clip(rng.normal(p["S_A_MEAN"], p["S_A_SD"], N), 0.40, 0.88)
    dl = rng.normal(p["DELTA_MEAN"], p["DELTA_SD"], N)
    rA = rc0 - (1 - sA) * dl
    rB = rc0 + sA * dl

    dA = np.where(rng.random(N) < p["P_A_IMPROVE"], p["A_DRIFT_DOWN"], p["A_DRIFT_UP"]) / 7.0
    dB = np.where(rng.random(N) < p["P_B_IMPROVE"], p["B_DRIFT_DOWN"], p["B_DRIFT_UP"]) / 7.0
    flare = rng.random(N) < p["P_FLARE"]
    rw = p["RW_SD"] / math.sqrt(7.0)

    # the latent "now" is only known up to B0_LOG_SD_CLASS; the path starts there and is
    # scored against the FILED B0 (B0c / B0d), so this is where "where is now" enters.
    b0pert = np.exp(p["B0_LOG_SD_CLASS"] * rng.standard_normal(N))
    LA = sA * B0c * b0pert
    LB = (1 - sA) * B0c * b0pert
    # death "own" component: an independent log-level path at the death anchor rate
    lnB0d = math.log(B0d) + np.log(b0pert)
    dCFR = rd0 - rc0                      # calibrating drift so rD(0) == r0_deaths
    ratio = np.zeros(N)                   # log deaths/cases ratio deviation, random walk
    ratio_drift = rng.normal(0.0, p["RATIO_DRIFT_SD"], N)
    ratio_rw = p["RATIO_RW_SD"] / math.sqrt(7.0)

    # sticky artefact regime, shared by cases and deaths
    reg = np.zeros(N)                       # current log shift
    state = np.zeros(N, dtype=np.int8)      # -1 / 0 / +1
    pu = p["P_ENTER_UP"] / 7.0; pd = p["P_ENTER_DOWN"] / 7.0
    pexit = (1 - p["P_REG_PERSIST"]) / 7.0

    catch = np.where(rng.random(N) < p["P_ANCHOR_CATCHUP"], p["ANCHOR_CATCHUP"], 0.0)
    dbf = np.where(rng.random(N) < p["P_DEATH_BACKFILL"], p["DEATH_BACKFILL"], 0.0)

    # latent case LOG-LEVEL history: deaths are modelled as a lagged multiple of the case
    # LEVEL (D(t) ~ kappa * C(t - LAG)), not as a lagged mixture of case RATES -- the level
    # form is what a ~9-day onset-to-death lag actually implies and it is far more
    # responsive, which is why deaths can inherit a case turn one lag later.
    lc_hist = np.zeros((T + 1, N), dtype=np.float32)
    lc0 = np.log(sA * B0c * b0pert + (1 - sA) * B0c * b0pert)
    lc_hist[0] = lc0
    outC, outD, outRC = {}, {}, {}

    for t in range(1, T + 1):
        rA = rA + dA + rw * rng.standard_normal(N)
        rB = rB + dB + rw * rng.standard_normal(N)
        fl = flare & (t <= 7 * p["FLARE_WEEKS"])
        LA = LA * np.exp(rA)
        LB = LB * np.exp(rB + np.where(fl, p["FLARE_R"], 0.0))
        tot = LA + LB
        lc_hist[t] = np.log(tot)
        rc_t = lc_hist[t] - lc_hist[t - 1]

        # deaths: W_LAG on the lagged case LEVEL, (1-W_LAG) on an own path at r0_deaths.
        lag_i = t - p["DEATH_LAG"]
        if lag_i >= 0:
            lcl = lc_hist[lag_i]
        else:
            lcl = lc0 + rc0 * lag_i                      # pre-anchor extrapolation at rc0
        ln_lagged = lnB0d + (lcl - (lc0 - rc0 * p["DEATH_LAG"])) + dCFR * t
        ratio = ratio + ratio_drift + ratio_rw * rng.standard_normal(N)
        LD = np.exp(ln_lagged + ratio)

        # artefact regime transitions
        u = rng.random(N)
        new0 = (state == 0)
        state = np.where(new0 & (u < pu), 1, np.where(new0 & (u < pu + pd), -1, state))
        v = rng.random(N)
        state = np.where((state != 0) & (v < pexit), 0, state)
        reg = np.where(state == 1, p["REG_UP"], np.where(state == -1, p["REG_DOWN"], 0.0))

        if t in horizons:
            unw = np.exp(-catch * min(1.0, t / p["CATCHUP_UNWIND_DAYS"]))
            noise_sd = math.sqrt(p["W_PERSIST"]) * p["SIGMA_W"]
            nC = np.exp(noise_sd * rng.standard_normal(N))
            nD = np.exp(noise_sd * rng.standard_normal(N))
            dbf_t = np.exp(dbf * min(1.0, t / 14.0))
            outC[t] = tot * np.exp(reg) * unw * nC
            outD[t] = LD * np.exp(reg) * unw * dbf_t * nD
            outRC[t] = rc_t

    res = {"B0_cases": B0c, "B0_deaths": B0d, "r0_cases": r0c, "r0_deaths": r0d,
           "sd_r0_cases": sdc, "sd_r0_deaths": sdd,
           "rt_proxy_cases": rt_proxy(r0c, p["GI_MEAN"], p["GI_SD"]),
           "rt_proxy_deaths": rt_proxy(r0d, p["GI_MEAN"], p["GI_SD"]),
           "npath": N, "seed": seed, "classes": {}, "bands": {}, "quantiles": {}}

    for metric, B0, r0, out in (("cases", B0c, r0c, outC), ("deaths", B0d, r0d, outD)):
        b = boundaries(r0, p)
        res["bands"][metric] = {k: float(v) for k, v in b.items()}
        res["classes"][metric] = {}
        res["quantiles"][metric] = {}
        for t in horizons:
            m = np.log(out[t] / B0) / t
            cls = np.where(m <= b["peak_cont"], 0,
                  np.where(m <= b["cont_plat"], 1,
                  np.where(m < b["plat_reacc"], 2, 3)))
            f = [float(np.mean(cls == i)) for i in range(4)]
            res["classes"][metric][str(t)] = {
                "peak_decline": f[0], "continued_trend": f[1],
                "plateau": f[2], "reacceleration": f[3],
                "any_substantial_change": 1 - f[1],
                "m_mean": float(np.mean(m)), "m_sd": float(np.std(m)),
            }
            q = np.percentile(out[t], [5, 25, 50, 75, 95])
            res["quantiles"][metric][str(t)] = [float(x) for x in q]
    return res


def main():
    fit = json.load(open(FIT))
    horizons = [h["days_from_anchor"] for h in fit["horizons"]]
    res = simulate(P, fit, NPATH, SEED, horizons)
    res["params"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in P.items()}
    res["horizons"] = fit["horizons"]

    # -------------------- sensitivity variants --------------------
    variants = {
        "W_PERSIST=0.05": dict(W_PERSIST=0.05),
        "W_PERSIST=0.45": dict(W_PERSIST=0.45),
        "r0 shallower (+0.004)": dict(R0_SHIFT=+0.004),
        "r0 steeper (-0.004)": dict(R0_SHIFT=-0.004),
        "DELTA=0.008": dict(DELTA_MEAN=0.008),
        "DELTA=0.030": dict(DELTA_MEAN=0.030),
        "RW_SD=0.0075": dict(RW_SD=0.0075),
        "RW_SD=0.0025": dict(RW_SD=0.0025),
        "artefact regime off": dict(P_ENTER_UP=0.0, P_ENTER_DOWN=0.0),
        "artefact regime x2": dict(P_ENTER_UP=0.16, P_ENTER_DOWN=0.14),
        "P_B_IMPROVE=0.25": dict(P_B_IMPROVE=0.25),
        "P_B_IMPROVE=0.70": dict(P_B_IMPROVE=0.70),
        "no anchor catch-up": dict(P_ANCHOR_CATCHUP=0.0),
        "catch-up 0.60/0.12": dict(P_ANCHOR_CATCHUP=0.60, ANCHOR_CATCHUP=0.12),
        "P_FLARE=0.45": dict(P_FLARE=0.45),
        "substantial-band classifier": dict(CLASSIFIER="band"),
    }
    res["sensitivity"] = {}
    for name, over in variants.items():
        p2 = dict(P)
        shift = over.pop("R0_SHIFT", 0.0)
        clf = over.pop("CLASSIFIER", None)
        p2.update(over)
        f2 = json.loads(json.dumps(fit))
        if shift:
            for m in ("cases", "deaths"):
                f2["fits"][m]["r0_random_effects"] += shift
        if clf == "band":
            # continued_trend = |m - r0| <= HALF (dRt ~ 0.12); plateau = above that but
            # below the reacceleration archetype midpoint; peak_decline = below it.
            HALF = 0.0085
            p2["PEAK_DROP"] = 2 * HALF
            p2["ARCH_PLAT"] = 2 * HALF + f2["fits"]["cases"]["r0_random_effects"]
        r2 = simulate(p2, f2, NPATH_SENS, SEED + 7, horizons)
        res["sensitivity"][name] = {
            m: {str(t): {k: round(r2["classes"][m][str(t)][k], 3)
                         for k in ("continued_trend", "plateau", "peak_decline",
                                   "reacceleration", "any_substantial_change")}
                for t in horizons} for m in ("cases", "deaths")}

    json.dump(res, open(OUT, "w"), indent=1)

    print(f"anchor r0 cases {res['r0_cases']:+.5f}/d (sd {res['sd_r0_cases']:.5f}) "
          f"Rt~{res['rt_proxy_cases']:.2f}  B0={res['B0_cases']:.1f}/wk")
    print(f"anchor r0 deaths {res['r0_deaths']:+.5f}/d (sd {res['sd_r0_deaths']:.5f}) "
          f"Rt~{res['rt_proxy_deaths']:.2f}  B0={res['B0_deaths']:.1f}/wk")
    for m in ("cases", "deaths"):
        b = res["bands"][m]
        print(f"\n{m}: bands  peak<= {b['peak_cont']:+.5f} < continued <= {b['cont_plat']:+.5f} "
              f"< plateau < {b['plat_reacc']:+.5f} <= reacceleration")
        for h in res["horizons"]:
            t = str(h["days_from_anchor"])
            c = res["classes"][m][t]
            q = res["quantiles"][m][t]
            print(f"  {h['horizon']} {h['horizon_date']} (t={t}d) cont={c['continued_trend']:.3f} "
                  f"plat={c['plateau']:.3f} peak={c['peak_decline']:.3f} "
                  f"reacc={c['reacceleration']:.3f} ANY={c['any_substantial_change']:.3f} "
                  f"| wk count q05/50/95 = {q[0]:.0f}/{q[2]:.0f}/{q[4]:.0f}")
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
