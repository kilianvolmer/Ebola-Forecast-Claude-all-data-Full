#!/usr/bin/env python3
"""Monte-Carlo regime classifier for the DRC BDBV-2026 turning-point forecast.

forecast_date 2026-09-29 | anchor 2026-09-26 | horizons 2026-10-04/11/18/25

Structure
---------
Two transmission blocs whose composition is shifting:
  A = the DECLINING bloc (Ituri + Haut-Uele), currently ~62% of new confirmed cases
  B = the GROWING bloc  (North Kivu-led, + Tshopo / Bas-Uele / Sud Ubangi)
Their mix reproduces the observed national anchor rate r0 exactly at t=0 and lets the
national rate drift as bloc B gains share. On top of that sit (i) a weekly random walk
on each bloc's growth rate, (ii) a response-trajectory drift mixture per bloc,
(iii) a sticky three-state reporting/ascertainment regime, and (iv) weekly observation
noise taken from the series' own residual spread.

The DEATHS series is the case curve delayed by DEATH_LAG_DAYS with a constant
series-specific rate offset drawn so that its anchor rate matches the observed one,
plus an independent death-backfill shock.

Every current-outbreak number enters through
  reasoning/code/2026-09-29_turning-point-forecast-full_fit.json
which is produced from data/processed/DRC_numerical_data_daily.csv only.

Writes reasoning/code/2026-09-29_turning-point-forecast-full_sim.json
"""
import json
import math
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT = f"{REPO}/reasoning/code/2026-09-29_turning-point-forecast-full_fit.json"
OUT = f"{REPO}/reasoning/code/2026-09-29_turning-point-forecast-full_sim.json"

SEED = 20260929
N_PATHS = 300_000

# ---------------------------------------------------------------------------
# NAMED JUDGEMENT PARAMETERS  (every one of these is a decision, documented in
# reasoning/2026-09-29_turning-point-forecast-full.md)
# ---------------------------------------------------------------------------
P = dict(
    # --- composition of current incidence -------------------------------------
    # Share of current NEW confirmed cases in the declining bloc (Ituri + Haut-Uele).
    # WHO 21-day block to 23 Sep: Ituri 868 of a national 1,548 (56.1%); INSP daily
    # key messages 24/25/26 Sep put Ituri alone at 62.5% / 72.1% / 73.1% of the day's
    # new confirmations. Centre between the block average and the latest days.
    S_A_MEAN=0.62, S_A_SD=0.06, S_A_LO=0.45, S_A_HI=0.80,

    # Differential daily growth between bloc B and bloc A.
    # WHO 21-day comparison to 23 Sep: Ituri -26% -> ln(0.74)/21 = -0.01434/day;
    # North Kivu +73% -> ln(1.73)/21 = +0.02610/day.  Delta = 0.0404/day.
    DELTA_MEAN=0.0404, DELTA_SD=0.0120, DELTA_LO=0.005, DELTA_HI=0.090,

    # --- volatility -----------------------------------------------------------
    # Weekly random walk sd on each bloc's growth rate. Anchored on the in-repo /
    # cited finding that health zones "reverse between growing and declining within
    # two to three weeks" (Verheyden & Nzanzu Mudogo, medRxiv v2, 11 Sep 2026).
    RW_SD=0.0060,

    # --- response-trajectory drift, per bloc, per week ------------------------
    # Bloc A (Ituri-led): consolidation vs degradation.
    # For: laboratory throughput recovered (292 samples/day 19 Sep -> 422-474/day
    #   23-26 Sep) while national positivity fell (19.9% -> 9.1-18.5%); suspected
    #   cases in isolation fell 885 (22 Sep) -> 453/446/474 (23-25 Sep).
    # Against: contact follow-up 83.4% (23 Sep) -> 79.2 -> 77.8 -> 74.7% (26 Sep);
    #   Ituri ring opening 59.3% (24 Sep); Mandima flare on 26 Sep (9 -> 25 cases).
    P_A_CONTROL=0.55, A_DRIFT_CONTROL=-0.0010, A_DRIFT_DEGRADE=+0.0012,
    # Bloc B (North Kivu-led): capacity relief vs continued amplification.
    # For: standardised beds 228 -> 354 with occupancy 95.6% (19 Sep) -> 63.0%
    #   (26 Sep); share cared for outside standards 42.0% -> 32.0%; ITAV (Butembo)
    #   and Matanda (Katwa) treatment centres handed over 21 Sep.
    # Against: armed attack killed a screening provider at Vulemba/Butuhe PoC
    #   (26 Sep); Beni burial-team attack (24 Sep); IPC scorecard mean 30.4%;
    #   frontline vaccination still not started in North Kivu; new zones (Katwa,
    #   Beni, Kyondo, Butembo) notifying.
    P_B_CONTROL=0.55, B_DRIFT_CONTROL=-0.0045, B_DRIFT_AMPLIFY=+0.0015,

    # Late-flare hazard in bloc A. INSP's key messages for 26 Sep 2026 record an
    # 83.9% rise in Ituri notifications, very marked at Mandima (25 confirmed cases
    # against nine, +177.8%), which concentrated 43.9% of the province's new
    # confirmations and 74.1% of its community deaths. If that is a genuine new
    # local amplification rather than a batch, bloc A's rate is lifted for ~3 weeks.
    P_LATE_FLARE=0.28, LATE_FLARE_R=+0.020, LATE_FLARE_WEEKS=3,

    # Hard clamps on bloc growth rates (per day).
    R_LO=-0.120, R_HI=+0.060,

    # --- reporting / ascertainment regime (sticky 3-state, weekly) ------------
    # National samples analysed swung 292/day (19 Sep) -> 453/446/474 (23-25 Sep)
    # -> 422 (26 Sep); national positivity 9.1% -> 18.5% in one day; PoE and
    # community-alert reporting completeness swing by tens of points day to day.
    REG_UP=0.18, REG_DOWN=-0.16, P_ENTER_UP=0.09, P_ENTER_DOWN=0.08, P_STAY=0.60,

    # --- observation noise ----------------------------------------------------
    # Residual weekly log sd around the anchor fit, inflated for in-sample bias.
    NOISE_INFLATE=1.15,

    # --- anchor level ---------------------------------------------------------
    # Anchor-week level uncertainty, and the chance that the anchor week is
    # understated by the 21-22 Sep reporting trough (40 and 47 confirmations).
    B0_LOG_SD=0.05, P_ANCHOR_DIP=0.30, ANCHOR_DIP_UPLIFT=0.08,

    # --- deaths ---------------------------------------------------------------
    # Onset-to-death 9.3 d (Nash et al., Lancet Infect Dis 2024) used as the lag of
    # the reported-death curve behind the reported-case curve.
    DEATH_LAG_DAYS=9,
    # Correlation between the drawn case and death anchor growth rates (same
    # epidemic, different reporting pathway). The death series' own anchor rate is
    # drawn from its own fit and the lag offset is then set so the model reproduces
    # it exactly at t = 0.
    RHO_CD=0.70,
    # Independent weekly death-backfill shock (community-death reclassification:
    # 34 of 49 confirmed deaths on 26 Sep were community deaths). Kept small
    # because the weekly observation sd already absorbs ordinary backfill.
    P_DEATH_BACKFILL=0.08, DEATH_BACKFILL=0.18,

    # --- classification thresholds -------------------------------------------
    # "excess" = ln(observed horizon week / the level the CURRENT regime predicts).
    EXCESS_UP=0.25,      # clearly above the continuation path
    EXCESS_DOWN=-0.25,   # clearly below the continuation path
    G_RISING=0.002,      # endpoint 2-week rate at which the curve counts as rising
    G_FLAT=0.008,        # |endpoint rate| below which the curve counts as flat
    G_STEEPER=0.010,     # how much steeper than r0 a decline must be to "break down"
    # Definitional hedge: probability that an evaluator reads a maintained clear
    # sustained decline as `peak_decline` rather than as `continued_trend`.
    P_PEAK_READING_INCLUSIVE=0.15,
    PEAK_INCLUSIVE_LEVEL=0.80,   # ... and only if the level has fallen this far
)

fit = json.load(open(FIT))
MC = fit["metrics"]["cases"]
MD = fit["metrics"]["deaths"]
R0_C, R0_C_SD = MC["r0_blend_per_day"], MC["r0_blend_sd"]
R0_D, R0_D_SD = MD["r0_blend_per_day"], MD["r0_blend_sd"]
B0_C, B0_D = MC["B0_blend_level"], MD["B0_blend_level"]
SD_C = MC["obs_log_sd"] * P["NOISE_INFLATE"]
SD_D = MD["obs_log_sd"] * P["NOISE_INFLATE"]
HORIZ = [(h["horizon"], h["horizon_date"], h["days_from_anchor"]) for h in fit["horizons"]]
TMAX = max(h[2] for h in HORIZ)

EVENTS = ["continued_trend", "plateau", "peak_decline", "reacceleration"]

# `g`, the growth state AT the horizon, is read off a 14-day endpoint slope
# (less noise-driven than a 7-day one, and it is what a reader of the smoothed
# reported curve would see). Where the 14-day baseline falls on or before the
# anchor it is the OBSERVED 7-day window from the in-repo series, not a simulation.
G_BASE_DAYS = 14

import csv as _csv
import datetime as _dt

_ANCHOR = _dt.date.fromisoformat(fit["anchor_date"])
_COLS = {"cases": "national_cumulative_confirmed_cases",
         "deaths": "national_cumulative_confirmed_deaths"}
_CUM = {m: {} for m in _COLS}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as _fh:
    for _r in _csv.DictReader(_fh):
        _d = _dt.date.fromisoformat(_r["date"])
        if _d > _ANCHOR:
            continue
        for _m, _c in _COLS.items():
            if _r[_c].strip():
                _CUM[_m][_d] = int(_r[_c])


def _cum_at(metric, d):
    s = _CUM[metric]
    if d in s:
        return float(s[d])
    ks = sorted(s)
    a = max(k for k in ks if k < d)
    b = min(k for k in ks if k > d)
    return s[a] + (d - a).days / (b - a).days * (s[b] - s[a])


def observed_week(metric, t):
    """Observed 7-day new-count window ending t days from the anchor (t <= 0),
    read straight from data/processed/DRC_numerical_data_daily.csv."""
    end = _ANCHOR + _dt.timedelta(days=t)
    return _cum_at(metric, end) - _cum_at(metric, end - _dt.timedelta(days=7))


def clip(x, lo, hi):
    return lo if x < lo else (hi if x > hi else x)


def rate_path(rng, r0):
    """Daily national latent growth rate from day -(lag+8) to +TMAX, two-bloc mix."""
    sA = clip(rng.gauss(P["S_A_MEAN"], P["S_A_SD"]), P["S_A_LO"], P["S_A_HI"])
    sB = 1.0 - sA
    delta = clip(rng.gauss(P["DELTA_MEAN"], P["DELTA_SD"]), P["DELTA_LO"], P["DELTA_HI"])
    rA = r0 - sB * delta
    rB = r0 + sA * delta
    dA = P["A_DRIFT_CONTROL"] if rng.random() < P["P_A_CONTROL"] else P["A_DRIFT_DEGRADE"]
    dB = P["B_DRIFT_CONTROL"] if rng.random() < P["P_B_CONTROL"] else P["B_DRIFT_AMPLIFY"]

    back = P["DEATH_LAG_DAYS"] + 8
    # log-size of each bloc, indexed from day -back
    lA, lB = math.log(sA), math.log(sB)
    rates = {}
    # run backwards from t=0 to t=-back holding the anchor bloc rates fixed
    a, b = lA, lB
    for t in range(0, -back - 1, -1):
        tot_r = (math.exp(a) * rA + math.exp(b) * rB) / (math.exp(a) + math.exp(b))
        rates[t] = tot_r
        a -= rA
        b -= rB
    # run forwards with random walk + drift, resampled weekly
    a, b = lA, lB
    cA, cB = rA, rB
    flare = P["LATE_FLARE_R"] if rng.random() < P["P_LATE_FLARE"] else 0.0
    for t in range(1, TMAX + 1):
        if (t - 1) % 7 == 0:
            cA = clip(cA + dA + rng.gauss(0, P["RW_SD"]), P["R_LO"], P["R_HI"])
            cB = clip(cB + dB + rng.gauss(0, P["RW_SD"]), P["R_LO"], P["R_HI"])
        fa = cA + (flare if t <= 7 * P["LATE_FLARE_WEEKS"] else 0.0)
        a += fa
        b += cB
        rates[t] = (math.exp(a) * fa + math.exp(b) * cB) / (math.exp(a) + math.exp(b))
    return rates


def cum_log(rates, t, shift=0):
    """integral of r from 0 to t, with the whole curve delayed by `shift` days."""
    s = 0.0
    step = 1 if t >= 0 else -1
    for u in range(0, t, step):
        s += step * rates[(u if step > 0 else u - 1) - shift]
    return s


def regime_walk(rng, n_weeks):
    """Sticky 3-state reporting regime; returns a multiplier per week index 1..n."""
    state = 0
    out = []
    for _ in range(n_weeks):
        if state == 0:
            u = rng.random()
            state = 1 if u < P["P_ENTER_UP"] else (-1 if u < P["P_ENTER_UP"] + P["P_ENTER_DOWN"] else 0)
        else:
            if rng.random() > P["P_STAY"]:
                state = 0
        out.append(1.0 + (P["REG_UP"] if state == 1 else (P["REG_DOWN"] if state == -1 else 0.0)))
    return out


def classify(excess, g, r0, level_ratio, inclusive):
    if excess >= P["EXCESS_UP"] and g >= P["G_RISING"]:
        return "reacceleration"
    if excess <= P["EXCESS_DOWN"] and g <= r0 - P["G_STEEPER"]:
        return "peak_decline"
    if abs(g) <= P["G_FLAT"] and excess >= 0.10:
        return "plateau"
    if excess >= P["EXCESS_UP"]:          # came back up but not currently rising
        return "plateau"
    if inclusive and level_ratio <= P["PEAK_INCLUSIVE_LEVEL"] and g <= r0 + 0.004:
        return "peak_decline"
    return "continued_trend"


def run(seed=SEED, n=N_PATHS, over=None):
    p_backup = dict(P)
    if over:
        P.update(over)
    rng = random.Random(seed)
    counts = {m: {h[0]: {e: 0 for e in EVENTS} for h in HORIZ} for m in ("cases", "deaths")}
    lag = P["DEATH_LAG_DAYS"]
    n_weeks = TMAX // 7 + 2
    for _ in range(n):
        zc = rng.gauss(0, 1)
        r0c = R0_C + R0_C_SD * zc
        rho = P["RHO_CD"]
        zd = rho * zc + math.sqrt(1 - rho * rho) * rng.gauss(0, 1)
        r0d = R0_D + R0_D_SD * zd
        rates = rate_path(rng, r0c)
        # constant offset chosen so the lagged death curve has exactly rate r0d at t=0
        off = r0d - rates[-lag]

        b0c = B0_C * math.exp(rng.gauss(0, P["B0_LOG_SD"]))
        b0d = B0_D * math.exp(rng.gauss(0, P["B0_LOG_SD"]))
        if rng.random() < P["P_ANCHOR_DIP"]:
            b0c *= 1 + P["ANCHOR_DIP_UPLIFT"]
            b0d *= 1 + P["ANCHOR_DIP_UPLIFT"]

        reg = regime_walk(rng, n_weeks)
        inclusive = rng.random() < P["P_PEAK_READING_INCLUSIVE"]

        # one observation draw per (metric, reporting day) -- reused across horizons
        days = sorted({t for _n, _d, t in HORIZ}
                      | {t - G_BASE_DAYS for _n, _d, t in HORIZ if t - G_BASE_DAYS > 0})
        obs_c, obs_d = {}, {}
        for t in days:
            wk = max(1, (t + 6) // 7)
            rm = reg[min(wk, len(reg)) - 1]
            obs_c[t] = (b0c * math.exp(cum_log(rates, t)) * rm
                        * math.exp(rng.gauss(0, SD_C)))
            bf = 1 + P["DEATH_BACKFILL"] if rng.random() < P["P_DEATH_BACKFILL"] else 1.0
            obs_d[t] = (b0d * math.exp(cum_log(rates, t, shift=lag) + off * t) * rm * bf
                        * math.exp(rng.gauss(0, SD_D)))

        for metric, series_obs, r0m, b0m in (("cases", obs_c, r0c, b0c),
                                             ("deaths", obs_d, r0d, b0d)):
            for name, _d, t in HORIZ:
                tb = t - G_BASE_DAYS
                lt = series_obs[t]
                lprev = series_obs[tb] if tb > 0 else observed_week(metric, tb)
                g = math.log(lt / lprev) / float(G_BASE_DAYS)
                excess = math.log(lt / (b0m * math.exp(r0m * t)))
                counts[metric][name][classify(excess, g, r0m, lt / b0m, inclusive)] += 1

    P.clear()
    P.update(p_backup)
    return {m: {h: {e: counts[m][h][e] / n for e in EVENTS} for h in counts[m]} for m in counts}


def structural_projection():
    """Deterministic two-bloc path at the central parameters (no noise, no drift):
    the 'central structural projection' quoted in the reasoning file."""
    sA, sB = P["S_A_MEAN"], 1 - P["S_A_MEAN"]
    d = P["DELTA_MEAN"]
    rA, rB = R0_C - sB * d, R0_C + sA * d
    rows = []
    for _n, hd, t in HORIZ:
        a, b = sA * math.exp(rA * t), sB * math.exp(rB * t)
        tot = a + b
        rows.append({"horizon_date": hd, "days": t, "share_A": round(a / tot, 3),
                     "level_vs_now": round(tot, 3),
                     "r_national": round((a * rA + b * rB) / tot, 5),
                     "weekly_cases": round(B0_C * tot),
                     "continuation_weekly_cases": round(B0_C * math.exp(R0_C * t)),
                     "excess_vs_continuation": round(math.log(tot) - R0_C * t, 3)})
    cross = math.log(sA / sB) / d
    return {"r_A": round(rA, 5), "r_B": round(rB, 5),
            "bloc_crossover_days": round(cross, 1), "rows": rows}


if __name__ == "__main__":
    base = run()
    out = {"seed": SEED, "n_paths": N_PATHS, "params": P, "base": base,
           "structural_projection": structural_projection(),
           "anchor": fit["anchor"], "anchor_date": fit["anchor_date"],
           "r0": {"cases": R0_C, "deaths": R0_D}, "B0": {"cases": B0_C, "deaths": B0_D},
           "sensitivity": {}}

    variants = {
        "B_control_0.25": {"P_B_CONTROL": 0.25},
        "B_control_0.85": {"P_B_CONTROL": 0.85},
        "A_control_0.30": {"P_A_CONTROL": 0.30},
        "A_control_0.80": {"P_A_CONTROL": 0.80},
        "r0_shallow_-0.012": {},          # handled below
        "delta_low_0.020": {"DELTA_MEAN": 0.020},
        "delta_high_0.060": {"DELTA_MEAN": 0.060},
        "vol_high_0.0090": {"RW_SD": 0.0090},
        "no_artifact_regime": {"P_ENTER_UP": 0.0, "P_ENTER_DOWN": 0.0},
        "artifact_double": {"P_ENTER_UP": 0.18, "P_ENTER_DOWN": 0.16},
        "sA_0.50": {"S_A_MEAN": 0.50},
        "sA_0.74": {"S_A_MEAN": 0.74},
        "inclusive_peak_0.00": {"P_PEAK_READING_INCLUSIVE": 0.0},
        "inclusive_peak_0.35": {"P_PEAK_READING_INCLUSIVE": 0.35},
    }
    for k, v in variants.items():
        if k == "r0_shallow_-0.012":
            g = globals()
            keep = g["R0_C"], g["R0_D"]
            g["R0_C"], g["R0_D"] = -0.012, -0.010
            out["sensitivity"][k] = run(seed=SEED + 7, n=80_000)
            g["R0_C"], g["R0_D"] = keep
        else:
            out["sensitivity"][k] = run(seed=SEED + 7, n=80_000, over=v)

    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=2)

    def show(tag, res):
        for m in ("cases", "deaths"):
            row = []
            for h, _d, _t in HORIZ:
                r = res[m][h]
                anyc = r["plateau"] + r["peak_decline"] + r["reacceleration"]
                row.append(f"{h}: any={anyc:.2f} (pl {r['plateau']:.2f} / pk "
                           f"{r['peak_decline']:.2f} / re {r['reacceleration']:.2f})")
            print(f"  {tag:<22} {m:<7} " + " | ".join(row))

    print(f"anchor {fit['anchor_date']}  cases {fit['anchor']['cases']} deaths {fit['anchor']['deaths']}")
    print(f"r0 cases {R0_C:+.5f}/d (halving {math.log(2)/R0_C:.0f} d)  B0 {B0_C:.0f}/wk")
    print(f"r0 deaths {R0_D:+.5f}/d (halving {math.log(2)/R0_D:.0f} d)  B0 {B0_D:.0f}/wk")
    show("BASE", base)
    for k in variants:
        show(k, out["sensitivity"][k])
