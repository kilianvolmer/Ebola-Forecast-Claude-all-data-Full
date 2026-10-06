#!/usr/bin/env python3
"""
2026-10-06 DRC numbers forecast -- STAGE 2: joint predictive simulation and CSV writer.

Reads ONLY reasoning/code/2026-10-06_numbers-forecast-full_frame.json for outbreak numbers
(the frame is produced by ..._fit.py straight from the in-repo files).  Every value written to
forecasts/numbers/2026-10-06_full.csv is produced here; none is typed in.

Model
-----
A damped-rate sub-epidemic mixture over five provincial components of REPORTED CONFIRMED cases,
with deaths carried as a lagged ratio kappa of reported confirmed deaths to reported confirmed
cases.  Sub-epidemic decomposition: Chowell, Tariq & Hyman, BMC Medicine 2019;17:164.
Damped (rather than saturating) growth: Roosa et al., J R Soc Interface 2020;17:20200447.
Monte-Carlo percentile intervals: Worden et al., PLoS Negl Trop Dis 2019;13(8):e0007512.

Each judgment call is a named module-level parameter below, documented in
reasoning/2026-10-06_numbers-forecast-full.md.

Run:  python3 reasoning/code/2026-10-06_numbers-forecast-full_model.py
"""
import csv
import datetime as dt
import json
import math
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FRAME = os.path.join(ROOT, "reasoning", "code", "2026-10-06_numbers-forecast-full_frame.json")
SIMOUT = os.path.join(ROOT, "reasoning", "code", "2026-10-06_numbers-forecast-full_sim.json")
CSVOUT = os.path.join(ROOT, "forecasts", "numbers", "2026-10-06_full.csv")

# =============================================================================== parameters
N_PATHS = 400_000
SEED = 20261006

# ---- component order: the five provincial components of the mixture -----------------------
COMPONENTS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]
# "Other" pools Bas-Uele + Sud Ubangi (+ South Kivu, which has notified nothing recently).
OTHER_MEMBERS = ["Bas-Uele", "Sud Ubangi"]

# ---- LEVEL: how the anchor level of each component is set ---------------------------------
# The weekly series oscillates: the residuals around an 8-week log-linear trend have a NEGATIVE
# lag-1 autocorrelation (-0.17 cases, -0.27 deaths), i.e. a high week tends to be followed by a
# lower one and vice versa.  The anchor week (453) is a local HIGH, 5.6% above the 8-week trend
# level (428.8); last week's run anchored on a local LOW (375) and under-forecast.  So the level
# is an exponentially weighted geometric mean of the last three COMPLETE provincial weekly
# blocks, each detrended forward to the anchor week at that component's own central rate.
# The middle block (ending 2026-09-25) is down-weighted relative to a plain 0.20/0.30/0.50 ramp
# because it is the week in which the downward reporting artefact this model carries as A1
# demonstrably occurred: the Beni responder stoppage from 21 September over unpaid bonuses, the
# fatal clash at a Beni burial on 24 September, and 19 of Ituri's 104 death alerts left unswabbed
# on 22 September.  It would be inconsistent to carry A1 as a forecast risk while treating the
# week it struck as a clean reading of the level.
TREND_WEIGHTS = (0.18, 0.22, 0.60)        # oldest -> anchor block
N_TREND_BLOCKS = 3

# Half-week calibration: an observed weekly TOTAL is the integral of the rate over the preceding
# week, lambda_A*(1-e^-r)/r, not the rate at the week's end.  Back lambda_A out properly.
HALFWEEK_CALIBRATION = True

# ---- RATE: central weekly log growth rate of each component -------------------------------
# Set from each component's own 2-week and 4-week slopes over complete weekly blocks, adjusted
# by the laboratory-denominator test (see the reasoning file, section 3).
CENTRAL_R = {
    "Ituri":      -0.055,   # 2wk -0.056, 4wk -0.074, 5wk -0.044; positivity +3.60 pp on flat volume
    "North Kivu": -0.010,   # 2wk -0.016, 4wk -0.028, 5wk +0.078; positivity +4.43 pp on -11.1% volume
    "Haut-Uele":  -0.050,   # 2wk -0.040, 4wk -0.115, 5wk -0.102; positivity -3.34 pp on +7.3% volume
    "Tshopo":      0.000,   # 13 -> 5 -> 5; INSP describes a lull 1-2 Oct; single digits, sd dominates
    "Other":      +0.020,   # Bas-Uele 3 of 11 zones affected, Sud Ubangi seeded; single digits
}
R_SD = {"Ituri": 0.105, "North Kivu": 0.195, "Haut-Uele": 0.200, "Tshopo": 0.280, "Other": 0.330}
R_TRUNC = {"Ituri": (-0.45, 0.28), "North Kivu": (-0.55, 0.50), "Haut-Uele": (-0.75, 0.65),
           "Tshopo": (-0.85, 0.85), "Other": (-0.95, 0.95)}

# Damping: r <- r * PHI**delta_weeks, so each component's rate decays geometrically toward zero
# instead of being held constant over a 30-day horizon.
PHI = {"Ituri": 0.90, "North Kivu": 0.90, "Haut-Uele": 0.90, "Tshopo": 0.85, "Other": 0.85}
PHI_SD = {"Ituri": 0.08, "North Kivu": 0.10, "Haut-Uele": 0.14, "Tshopo": 0.16, "Other": 0.16}

# Persistent common national rate shock, added to every component's rate on a path, so the
# provinces stay positively coupled through national financing, workforce, security, reporting.
COMMON_R_SD = 0.095

# Summing five components whose rates vary INDEPENDENTLY makes the national total right-skewed,
# so the simulated median of the sum sits above the sum evaluated at the central rates (a pure
# mixture artefact: a common rate shock alone leaves the median exactly on the central path --
# verified by switching the component rate sds off).  Left uncorrected it would drag the median
# national path to flat, away from every empirical estimator of the national rate.  The case
# paths are therefore rescaled by a per-horizon factor so the simulated median reproduces the
# documented deterministic central path exactly; only the SHAPE of the distribution around it
# comes from the simulation.  The factors are printed and stored in ..._sim.json.
RECENTRE_TO_CENTRAL_PATH = True

# ---- NOISE -------------------------------------------------------------------------------
# Widths are set against the realised calibration of this repo's own past runs, scored in
# ..._validate.py: 60 DRC "new" points, 50% coverage 0.53 and 90% coverage 0.90 overall, at mean
# 90%-interval widths of 0.86 / 1.21 / 1.61 / 2.07 times the median at +1 / +2 / +3 / +4.
COMMON_LEVEL_LOGSD = 0.070          # one draw per path, applied to every component's level
LEVEL_LOGSD = {"Ituri": 0.055, "North Kivu": 0.085, "Haut-Uele": 0.150,
               "Tshopo": 0.260, "Other": 0.280}
COMMON_PROCESS_LOGSD = 0.075        # per block, shared across components, scaled by sqrt(days/7)
PROCESS_LOGSD = {"Ituri": 0.060, "North Kivu": 0.095, "Haut-Uele": 0.165,
                 "Tshopo": 0.250, "Other": 0.250}

# ---- REPORTING ARTEFACTS (named, each with its own probability and magnitude) --------------
# A1 reporting suppression: a responder stoppage or an access/security incident.  Transient (one
#    block) and NOT given back, because a community death not swabbed at the time is never
#    confirmed later.  Evidence: WHO "the country is running out of health workers" and repeated
#    strikes over delayed pay (AP via ABC/NBC, 28 Sep 2026); fatal clash at a Beni burial 24 Sep.
A1_P, A1_LO, A1_HI = 0.20, 0.80, 0.95
# A2 backlog / harmonisation lump: additive one-off.  The single observed event is 22 July 2026
#    (+369 confirmed cases and +236 confirmed deaths on one day, deaths/cases 0.64).  Ten weeks
#    with no repeat.
A2_P, A2_LO, A2_HI, A2_DEATH_FRAC = 0.05, 60.0, 320.0, 0.55
# A3 North Kivu detection catch-up: persistent (a level shift).  NK samples/day fell 11.1% while
#    its positivity rose 4.43 pp, so its reported count is the one most likely to be detection-
#    limited; Butembo's MSF treatment centre is reported full.
A3_P, A3_LO, A3_HI = 0.12, 1.05, 1.20
# A4 national ascertainment catch-up: persistent.  National matched samples fell 2,771 -> 2,642
#    in the anchor week while the community post-mortem share of confirmed deaths rose
#    60.8% -> 70.4%; declared laboratory capacity is far above the realised run rate.
A4_P, A4_LO, A4_HI = 0.07, 1.03, 1.15

# ---- DEATHS: kappa = reported confirmed deaths / reported confirmed cases ------------------
# 70.4% of the anchor week's confirmed deaths were community post-mortem swabs, i.e. the death
# and the case are confirmed on the SAME reporting day and carry no lag at all; only the
# intra-CTE stream lags the case confirmation, and by days.  Hence a short lag.
LAG_W_CURRENT, LAG_W_PREV = 0.82, 0.18
# kappa_base is a blend of three estimators, so that neither the anchor week alone nor the long
# trailing average alone sets the level.
KAPPA_BLEND = {"lagged_anchor": 0.40, "trailing28": 0.35, "mean_last5_blocks": 0.25}
KAPPA_COMMON_LOGSD = 0.075          # one draw per path
KAPPA_RW_LOGSD = 0.045              # random walk per block; NO drift is imposed
KAPPA_MIN, KAPPA_MAX = 0.33, 0.68

QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]


# ================================================================================ helpers
def anchor_level(total, r):
    """Back the end-of-week rate lambda_A out of an observed weekly total at log growth rate r."""
    if not HALFWEEK_CALIBRATION:
        return total
    r = np.asarray(r, dtype=float)
    f = np.where(np.abs(r) < 1e-9, 1.0, (1.0 - np.exp(-r)) / np.where(np.abs(r) < 1e-9, 1.0, r))
    return total / f


def block_integral(lam, r, delta):
    """Cases contributed over `delta` weeks by a component at rate lam growing at r per week."""
    small = np.abs(r) < 1e-9
    safe = np.where(small, 1.0, r)
    return lam * np.where(small, delta, (np.exp(safe * delta) - 1.0) / safe)


def trunc_normal(rng, mean, sd, lo, hi, n):
    """Normal draws resampled until inside [lo, hi] (a few passes are always enough here)."""
    x = rng.normal(mean, sd, n)
    for _ in range(40):
        bad = (x < lo) | (x > hi)
        if not bad.any():
            break
        x[bad] = rng.normal(mean, sd, int(bad.sum()))
    return np.clip(x, lo, hi)


# =================================================================================== main
def main():
    frame = json.load(open(FRAME))
    rng = np.random.default_rng(SEED)

    anchor_date = dt.date.fromisoformat(frame["anchor_date"])
    anchor_cases = frame["anchor_cases"]
    anchor_deaths = frame["anchor_deaths"]
    horizons = frame["horizons"]
    deltas_days = np.array([h["days_from_anchor"] for h in horizons], dtype=float)
    block_days = np.diff(np.concatenate([[0.0], deltas_days]))     # 9, 7, 7, 7
    block_weeks = block_days / 7.0

    # ---------------------------------------------------------------- component anchor levels
    pblocks = [b for b in frame["provincial_blocks"] if b["complete"]][-N_TREND_BLOCKS:]
    assert len(pblocks) == N_TREND_BLOCKS, "need three complete provincial weekly blocks"

    def comp_series(name):
        out = []
        for b in pblocks:
            c = b["counts"]
            out.append(sum(c.get(m, 0) for m in OTHER_MEMBERS) if name == "Other" else c.get(name, 0))
        return out

    levels, series = {}, {}
    for name in COMPONENTS:
        v = comp_series(name)
        series[name] = v
        r = CENTRAL_R[name]
        # detrend each older block forward to the anchor week at the component's own rate,
        # then take the exponentially weighted geometric mean
        logs = [math.log(max(v[i], 0.5)) + r * (len(v) - 1 - i) for i in range(len(v))]
        levels[name] = math.exp(sum(w * x for w, x in zip(TREND_WEIGHTS, logs)))

    observed_anchor_block = frame["blocks"][-1]["cases"]
    level_total = sum(levels.values())
    r_mix = sum(levels[n] * CENTRAL_R[n] for n in COMPONENTS) / level_total

    # ----------------------------------------------------------------------------- kappa base
    kb = frame["blocks"]
    prev_block_cases = kb[-2]["cases"]
    kappa_lagged_anchor = kb[-1]["deaths"] / (LAG_W_CURRENT * kb[-1]["cases"]
                                              + LAG_W_PREV * prev_block_cases)
    kappa_trail28 = frame["kappa_trailing"]["28d"]
    kappa_last5 = sum(b["kappa"] for b in kb[-5:]) / 5.0
    kappa_base = (KAPPA_BLEND["lagged_anchor"] * kappa_lagged_anchor
                  + KAPPA_BLEND["trailing28"] * kappa_trail28
                  + KAPPA_BLEND["mean_last5_blocks"] * kappa_last5)

    # ------------------------------------------------------------------- deterministic path
    det_blocks, det_detail = [], []
    lam_d = {n: anchor_level(levels[n], CENTRAL_R[n]) for n in COMPONENTS}
    r_d = dict(CENTRAL_R)
    for i, dw in enumerate(block_weeks):
        row = {}
        for n in COMPONENTS:
            row[n] = float(block_integral(lam_d[n], r_d[n], dw))
            lam_d[n] = lam_d[n] * math.exp(r_d[n] * dw)
            r_d[n] = r_d[n] * (PHI[n] ** dw)
        row["total"] = sum(row[n] for n in COMPONENTS)
        row["weekly_equivalent"] = row["total"] / dw
        det_detail.append(row)
        det_blocks.append(row["total"])

    det_cases_weekly = [r["weekly_equivalent"] for r in det_detail]
    det_deaths = []
    prev_weekly = float(observed_anchor_block)
    for i, dw in enumerate(block_weeks):
        lagged = LAG_W_CURRENT * det_cases_weekly[i] + LAG_W_PREV * prev_weekly
        det_deaths.append(kappa_base * lagged * dw)
        prev_weekly = det_cases_weekly[i]

    # ==================================================================== Monte-Carlo paths
    n = N_PATHS
    common_r = rng.normal(0.0, COMMON_R_SD, n)
    common_level = rng.normal(0.0, COMMON_LEVEL_LOGSD, n)
    kappa_common = rng.normal(0.0, KAPPA_COMMON_LOGSD, n)

    lam = {}
    r = {}
    phi = {}
    for name in COMPONENTS:
        rr = trunc_normal(rng, CENTRAL_R[name], R_SD[name], *R_TRUNC[name], n) + common_r
        rr = np.clip(rr, R_TRUNC[name][0], R_TRUNC[name][1])
        r[name] = rr
        lvl = levels[name] * np.exp(rng.normal(0.0, LEVEL_LOGSD[name], n) + common_level)
        lam[name] = anchor_level(lvl, rr)
        phi[name] = np.clip(rng.normal(PHI[name], PHI_SD[name], n), 0.55, 1.05)

    a3_mult = np.ones(n)      # persistent, North Kivu only
    a4_mult = np.ones(n)      # persistent, all components

    # ---- pass 1: the transmission-and-reporting part of the case paths --------------------
    smooth = np.zeros((4, n))     # everything except the additive backlog lump
    lumps = np.zeros((4, n))      # the additive backlog lump, kept out of the re-centring
    for i in range(4):
        dw = block_weeks[i]
        sqrt_scale = math.sqrt(dw)

        # persistent one-sided ascertainment artefacts (level shifts, never given back)
        a3_mult = a3_mult * np.where(rng.random(n) < A3_P, rng.uniform(A3_LO, A3_HI, n), 1.0)
        a4_mult = a4_mult * np.where(rng.random(n) < A4_P, rng.uniform(A4_LO, A4_HI, n), 1.0)
        # transient suppression (this block only)
        a1 = np.where(rng.random(n) < A1_P, rng.uniform(A1_LO, A1_HI, n), 1.0)
        # additive backlog lump (this block only); a lump is a reporting event whose size does
        # not scale with the level, so it is added after the re-centring
        lumps[i] = np.where(rng.random(n) < A2_P, rng.uniform(A2_LO, A2_HI, n), 0.0)

        common_proc = rng.normal(0.0, COMMON_PROCESS_LOGSD * sqrt_scale, n)
        total = np.zeros(n)
        for name in COMPONENTS:
            blk = block_integral(lam[name], r[name], dw)
            blk = blk * np.exp(rng.normal(0.0, PROCESS_LOGSD[name] * sqrt_scale, n) + common_proc)
            if name == "North Kivu":
                blk = blk * a3_mult
            total += blk
            lam[name] = lam[name] * np.exp(r[name] * dw)
            r[name] = r[name] * (phi[name] ** dw)
        smooth[i] = np.maximum(total * a4_mult * a1, 0.0)

    # ---- re-centring: pin the simulated median onto the deterministic central path ---------
    recentre = []
    for i in range(4):
        med_raw = float(np.median(smooth[i] + lumps[i]))
        f = (det_blocks[i] / med_raw) if (RECENTRE_TO_CENTRAL_PATH and med_raw > 0) else 1.0
        recentre.append(f)
        smooth[i] = smooth[i] * f
    new_cases = np.maximum(smooth + lumps, 0.0)

    # ---- pass 2: deaths, derived from the re-centred case paths ----------------------------
    new_deaths = np.zeros((4, n))
    kappa_path = kappa_base * np.exp(kappa_common)
    prev_weekly_cases = np.full(n, float(observed_anchor_block))
    for i in range(4):
        dw = block_weeks[i]
        sqrt_scale = math.sqrt(dw)
        weekly_equiv = new_cases[i] / dw
        lagged = LAG_W_CURRENT * weekly_equiv + LAG_W_PREV * prev_weekly_cases
        if i > 0:
            kappa_path = kappa_path * np.exp(rng.normal(0.0, KAPPA_RW_LOGSD * sqrt_scale, n))
        kappa_eff = np.clip(kappa_path, KAPPA_MIN, KAPPA_MAX)
        d = kappa_eff * lagged * dw
        # the backlog lump carries deaths at A2_DEATH_FRAC of the case lump, so top up the part
        # kappa has not already produced
        d = d + np.maximum(A2_DEATH_FRAC - kappa_eff, 0.0) * lumps[i]
        new_deaths[i] = np.maximum(d, 0.0)
        prev_weekly_cases = weekly_equiv

    cum_cases = anchor_cases + np.cumsum(new_cases, axis=0)
    cum_deaths = anchor_deaths + np.cumsum(new_deaths, axis=0)

    # ======================================================================= quantiles -> CSV
    def q(arr):
        return np.percentile(arr, QLEVELS)

    rows = []
    store = {}
    for metric, newarr, cumarr, anch in (("cases", new_cases, cum_cases, anchor_cases),
                                         ("deaths", new_deaths, cum_deaths, anchor_deaths)):
        new_q = [np.rint(q(newarr[i])).astype(int) for i in range(4)]
        cum_q = [np.rint(q(cumarr[i])).astype(int) for i in range(4)]
        for i in range(4):
            new_q[i] = np.maximum.accumulate(np.maximum(new_q[i], 0))
            cum_q[i] = np.maximum.accumulate(np.maximum(cum_q[i], anch))
        # +1 cumulative must equal anchor + +1 new at EVERY quantile (a monotone shift)
        cum_q[0] = anch + new_q[0]
        # cumulative must not decrease across horizons at any quantile level
        for i in range(1, 4):
            cum_q[i] = np.maximum(cum_q[i], cum_q[i - 1])
        store[metric] = {"new": new_q, "cum": cum_q}
        for typ, qq in (("new", new_q), ("cumulative", cum_q)):
            for i, h in enumerate(horizons):
                rows.append(["2026-10-06", frame["anchor_date"], h["days_from_anchor"], "DRC",
                             metric, typ, h["horizon"], h["date"]] + [int(v) for v in qq[i]])

    os.makedirs(os.path.dirname(CSVOUT), exist_ok=True)
    with open(CSVOUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                    "type", "horizon", "horizon_date"] + QCOLS)
        w.writerows(rows)

    # ================================================================== self-check + sim dump
    ok = True
    msgs = []
    if len(rows) != 16:
        ok = False; msgs.append(f"row count {len(rows)} != 16")
    for rw in rows:
        vals = rw[8:]
        if any(v < 0 for v in vals):
            ok = False; msgs.append(f"negative in {rw[4]}/{rw[5]}/{rw[6]}")
        if any(vals[i] > vals[i + 1] for i in range(len(vals) - 1)):
            ok = False; msgs.append(f"non-ascending in {rw[4]}/{rw[5]}/{rw[6]}")
    for metric, anch in (("cases", anchor_cases), ("deaths", anchor_deaths)):
        nq, cq = store[metric]["new"], store[metric]["cum"]
        if not np.array_equal(cq[0], anch + nq[0]):
            ok = False; msgs.append(f"{metric}: +1 cumulative != anchor + +1 new")
        for i in range(4):
            if (cq[i] < anch).any():
                ok = False; msgs.append(f"{metric}: cumulative below anchor at +{i+1}")
            if i and (cq[i] < cq[i - 1]).any():
                ok = False; msgs.append(f"{metric}: cumulative decreasing at +{i+1}")
    expected = [9.0, 7.0, 7.0, 7.0]
    if list(block_days) != expected:
        ok = False; msgs.append(f"block days {list(block_days)} != {expected}")

    sim = {
        "forecast_date": "2026-10-06", "seed": SEED, "n_paths": N_PATHS,
        "anchor": {"date": frame["anchor_date"], "cases": anchor_cases, "deaths": anchor_deaths},
        "horizons": horizons, "block_days": list(block_days),
        "component_weekly_blocks_used": {n_: series[n_] for n_ in COMPONENTS},
        "component_block_ends": [b["end"] for b in pblocks],
        "trend_weights": list(TREND_WEIGHTS),
        "component_levels": {k: round(v, 2) for k, v in levels.items()},
        "level_total": round(level_total, 2),
        "observed_anchor_week_cases": observed_anchor_block,
        "level_shrinkage_vs_observed_pct": round(100 * (level_total / observed_anchor_block - 1), 2),
        "central_r": CENTRAL_R, "mixture_r_per_week": round(r_mix, 5),
        "phi": PHI,
        "recentring_factors": [round(f, 4) for f in recentre],
        "kappa": {"lagged_anchor": round(kappa_lagged_anchor, 4),
                  "trailing28": round(kappa_trail28, 4),
                  "mean_last5_blocks": round(kappa_last5, 4),
                  "blend_weights": KAPPA_BLEND, "base": round(kappa_base, 4),
                  "lag_weights": [LAG_W_CURRENT, LAG_W_PREV]},
        "deterministic_blocks": [{"horizon": horizons[i]["horizon"],
                                  "date": horizons[i]["date"],
                                  "days": block_days[i],
                                  **{k: round(v, 2) for k, v in det_detail[i].items()},
                                  "deaths": round(det_deaths[i], 2)} for i in range(4)],
        "deterministic_cumulative_cases": [round(anchor_cases + sum(det_blocks[:i + 1]), 1)
                                           for i in range(4)],
        "deterministic_cumulative_deaths": [round(anchor_deaths + sum(det_deaths[:i + 1]), 1)
                                            for i in range(4)],
        "artefacts": {"A1_suppression": [A1_P, A1_LO, A1_HI],
                      "A2_backlog_lump": [A2_P, A2_LO, A2_HI, A2_DEATH_FRAC],
                      "A3_NK_detection_catchup": [A3_P, A3_LO, A3_HI],
                      "A4_national_ascertainment_catchup": [A4_P, A4_LO, A4_HI]},
        "noise": {"common_r_sd": COMMON_R_SD, "r_sd": R_SD,
                  "common_level_logsd": COMMON_LEVEL_LOGSD, "level_logsd": LEVEL_LOGSD,
                  "common_process_logsd": COMMON_PROCESS_LOGSD, "process_logsd": PROCESS_LOGSD,
                  "kappa_common_logsd": KAPPA_COMMON_LOGSD, "kappa_rw_logsd": KAPPA_RW_LOGSD},
        "quantiles": {m: {t: [[int(v) for v in store[m][k][i]] for i in range(4)]}
                      for m in store for t, k in (("new", "new"), ("cumulative", "cum"))},
        "implied_cfr_path_consistent_pct": [
            round(float(x), 2) for x in np.percentile(100 * cum_deaths[3] / cum_cases[3],
                                                      [5, 25, 50, 75, 95])],
        "self_check": "PASS" if ok else "FAIL: " + "; ".join(msgs),
    }
    # rebuild the quantile dump properly (the comprehension above keeps only the last key)
    sim["quantiles"] = {m: {"new": [[int(v) for v in store[m]["new"][i]] for i in range(4)],
                            "cumulative": [[int(v) for v in store[m]["cum"][i]] for i in range(4)]}
                        for m in store}
    json.dump(sim, open(SIMOUT, "w"), indent=1)

    # ------------------------------------------------------------------------ console report
    print(f"anchor {frame['anchor_date']}  cases {anchor_cases}  deaths {anchor_deaths}  "
          f"cumCFR {100*anchor_deaths/anchor_cases:.2f}%")
    print(f"block days (bridging +1 first): {list(block_days)}")
    print("\ncomponent weekly blocks used (ends "
          f"{', '.join(b['end'] for b in pblocks)}):")
    for nm in COMPONENTS:
        print(f"  {nm:11s} {series[nm]}  -> EWMA level {levels[nm]:7.2f}   r0 {CENTRAL_R[nm]:+.3f}")
    print(f"  TOTAL level {level_total:.2f} vs observed anchor week {observed_anchor_block} "
          f"({100*(level_total/observed_anchor_block-1):+.2f}%);  mixture r = {r_mix:+.4f}/week")
    print(f"\nkappa: lagged_anchor {kappa_lagged_anchor:.4f}, trailing28 {kappa_trail28:.4f}, "
          f"mean_last5 {kappa_last5:.4f} -> base {kappa_base:.4f}")
    print("\ndeterministic central path")
    print("  horizon  date        days   " + "  ".join(f"{n_:>10s}" for n_ in COMPONENTS)
          + "      total   wk-equiv   x prev wk    deaths")
    prev_we = float(observed_anchor_block)
    for i in range(4):
        d = det_detail[i]
        print(f"  {horizons[i]['horizon']:>7s}  {horizons[i]['date']}  {block_days[i]:4.0f}   "
              + "  ".join(f"{d[n_]:10.2f}" for n_ in COMPONENTS)
              + f"  {d['total']:9.2f}  {d['weekly_equivalent']:9.2f}  "
                f"{d['weekly_equivalent']/prev_we:9.3f}  {det_deaths[i]:8.2f}")
        prev_we = d["weekly_equivalent"]
    print("  deterministic cumulative cases :", sim["deterministic_cumulative_cases"])
    print("  deterministic cumulative deaths:", sim["deterministic_cumulative_deaths"])
    print("\nre-centring factors (central path / raw simulated median), by horizon:",
          [round(f, 4) for f in recentre])
    print("\nsimulated marginals")
    for m in ("cases", "deaths"):
        for t in ("new", "cumulative"):
            for i in range(4):
                v = store[m]["new" if t == "new" else "cum"][i]
                print(f"  {m:6s} {t:10s} {horizons[i]['horizon']} {horizons[i]['date']}  "
                      f"lo90 {v[0]:6d}  lo50 {v[4]:6d}  median {v[9]:6d}  hi50 {v[14]:6d}  hi90 {v[18]:6d}")
    print("\npath-consistent implied cumulative CFR at +4 (5/25/50/75/95 pct): "
          f"{sim['implied_cfr_path_consistent_pct']}%  (anchor {100*anchor_deaths/anchor_cases:.2f}%)")
    print("\nself-check:", sim["self_check"])
    print("CSV  ->", CSVOUT)
    print("sim  ->", SIMOUT)


if __name__ == "__main__":
    main()
