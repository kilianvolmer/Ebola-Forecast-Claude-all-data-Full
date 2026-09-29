#!/usr/bin/env python3
"""
2026-09-29 DRC reported-numbers forecast -- STAGE 2: joint predictive simulation and CSV.

Every judgement call is a NAMED, DOCUMENTED parameter below.  No forecast value is typed in:
the CSV is the set of marginal quantiles of one joint Monte-Carlo predictive distribution over the
four blocks, and cumulative counts are formed path-by-path as anchor + cumsum(new).

Structure (damped sub-epidemic mixture, Chowell/Roosa family; Monte-Carlo percentile intervals
after Worden et al. 2019; ensemble parameter uncertainty after Chowell 2017):

  * five provincial components, each with its own anchor level, weekly log growth rate and
    geometric damping of that rate toward zero;
  * a persistent common national rate shock shared by all components (response financing,
    security, workforce, reporting policy) so the components stay positively coupled;
  * per-block common and per-component multiplicative process noise;
  * four explicit reporting-artefact processes (§ARTEFACTS);
  * deaths as a province-weighted case-fatality ratio applied to a lagged mixture of the current
    and previous block case rates, with its own common / per-component / random-walk noise;
  * Poisson observation noise on every block count.

Inputs : reasoning/code/2026-09-29_numbers-forecast-full_frame.json  (written by ..._fit.py)
Outputs: forecasts/numbers/2026-09-29_full.csv
         reasoning/code/2026-09-29_numbers-forecast-full_sim.json  (diagnostics)

Run: python3 reasoning/code/2026-09-29_numbers-forecast-full_model.py
"""
import csv
import datetime as dt
import json
import math
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FRAME = os.path.join(ROOT, "reasoning", "code", "2026-09-29_numbers-forecast-full_frame.json")
CSV_OUT = os.path.join(ROOT, "forecasts", "numbers", "2026-09-29_full.csv")
SIM_OUT = os.path.join(ROOT, "reasoning", "code", "2026-09-29_numbers-forecast-full_sim.json")

RNG_SEED = 20260929
N_PATHS = 400_000

# =============================================================================================
# PARAMETERS -- every one of these is a judgement call, justified in the reasoning markdown.
# =============================================================================================

# --- component structure ---------------------------------------------------------------------
# lam0_week : observed confirmed cases in the anchor week 2026-09-20..26 (in-repo, from the frame)
# r         : central weekly log growth rate of the notification rate at the anchor
# r_sd      : sd of that rate across the ensemble (parameter uncertainty about the trend)
# r_lo/r_hi : truncation of the rate draw
# phi       : geometric damping applied to r each week (r -> r * phi^dt), so rates decay to zero
# lvl_sd    : log-sd on the component's anchor level (the observed week is itself a noisy read)
# proc_sd   : per-block multiplicative process-noise log-sd, component specific
COMPONENTS = {
    # Ituri: 298 -> 242 (-18.8%) on +14.1% samples/day and positivity 23.09% -> 16.53%
    # (-6.56 pp). Crosses the positivity threshold and not the volume threshold, so the fall reads
    # as transmission, not detection. 3-week net -0.127/wk; WHO ESR 19's independent 21-day grid
    # gives Ituri -25.8% = -0.099/wk. Central rate set at -0.105, between the two.
    "Ituri":      dict(lam0_week=242.0, r=-0.105, r_sd=0.105, r_lo=-0.50, r_hi=+0.30,
                       phi=0.90, phi_sd=0.08, lvl_sd=0.055, proc_sd=0.055),
    # North Kivu: 172 -> 261 -> 133 -> 121. Two surges then two falls; 3-week net -0.117/wk, last
    # week -0.094/wk, positivity -2.33 pp on +12.6% volume (crosses NEITHER threshold, so the
    # fall is only weakly corroborated). WHO's 21-day grid to 20 Sep still shows +72.7%.
    # Central rate shrunk hard toward zero to -0.070 with the widest rate sd in the model.
    "North Kivu": dict(lam0_week=121.0, r=-0.070, r_sd=0.200, r_lo=-0.62, r_hi=+0.55,
                       phi=0.88, phi_sd=0.10, lvl_sd=0.090, proc_sd=0.095),
    # Haut-Uele: 28 -> 24 raw, but samples/day fell 36.9% while positivity rose 6.41 pp -- crosses
    # BOTH thresholds in opposite directions, i.e. detection-limited; the Chiu index is +7.9%
    # against a reported -14.3%. Central rate therefore set near flat, not at the raw -0.106/wk.
    "Haut-Uele":  dict(lam0_week=24.0,  r=-0.020, r_sd=0.190, r_lo=-0.80, r_hi=+0.70,
                       phi=0.90, phi_sd=0.14, lvl_sd=0.150, proc_sd=0.160),
    # Tshopo: 6 -> 11 -> 4 with positivity 22.9% -> 8.5% on flat volume. Real fall, but a level of
    # 4 is one week of a single-digit series in a province with an active response crisis
    # (physician death 24 Sep, Ervebo stock-out). Central rate mean-reverting upward.
    "Tshopo":     dict(lam0_week=4.0,   r=+0.120, r_sd=0.280, r_lo=-0.85, r_hi=+0.85,
                       phi=0.85, phi_sd=0.16, lvl_sd=0.260, proc_sd=0.250),
    # Bas-Uele (3) + Sud Ubangi (1): sporadic notification, no treatment/transit centre and no
    # ambulance in Bas-Uele on 26 Sep. Near-flat central rate, dominated by its own sd.
    "Other":      dict(lam0_week=4.0,   r=+0.030, r_sd=0.330, r_lo=-0.95, r_hi=+0.95,
                       phi=0.90, phi_sd=0.16, lvl_sd=0.280, proc_sd=0.250),
}

# --- national coupling and noise ---------------------------------------------------------------
COMMON_RATE_SD = 0.085   # persistent national rate shock added to every component's rate
COMMON_PROC_SD = 0.070   # per-block common multiplicative process noise (log-sd)

# Back out the instantaneous notification rate at the anchor DATE from the anchor WEEK total.
# A weekly total is the integral over [-1,0] weeks, i.e. lam_A*(1-e^{-r})/r, so using the weekly
# total directly as the end-of-week rate over-states the level by ~e^{|r|/2} (+4.4% at r=-0.086).
HALFWEEK_CALIBRATION = True

# --- deaths ------------------------------------------------------------------------------------
# New deaths in a block = kappa * (lagged mixture of the block's and the previous block's weekly
# case rate) * block length in weeks. Weights reflect a short case-to-reported-death lag: median
# onset-to-death 8 days (Bah et al., NEJM 2014) against a mean generation time of 15.3 days
# (WHO Ebola Response Team, NEJM 2014), and 62.9% of the anchor week's confirmed deaths were
# community post-mortem swabs, i.e. ascertained AT death rather than after a CTE stay.
W_CUR, W_PREV = 0.65, 0.35
# Relative provincial case-fatality weights. North Kivu's confirmed-case fatality ran 62.2%
# against a national 48.4% on 13 September (context_summary.json); Ituri 45.4-45.6% in the same
# series -> ratio 1.367. Used purely as a RELATIVE ascertainment/severity weight; the level is
# pinned so the mixture reproduces the anchor week's 202 deaths exactly.
KAPPA_REL = {"Ituri": 1.000, "North Kivu": 1.367, "Haut-Uele": 0.950,
             "Tshopo": 1.070, "Other": 1.070}
KAPPA_COMMON_SD = 0.075     # common national log-sd on kappa
KAPPA_COMP_SD = {"Ituri": 0.11, "North Kivu": 0.15, "Haut-Uele": 0.28,
                 "Tshopo": 0.35, "Other": 0.35}
KAPPA_RW_SD = 0.042         # per-block random walk on kappa
KAPPA_MIX_LO, KAPPA_MIX_HI = 0.33, 0.68   # truncation of the realised mixture kappa

# --- ARTEFACTS: four reporting processes, each one-sided and each evidenced -----------------------
# (A1) Haut-Uele detection recovery. The province's fall came on 36.9% less testing with positivity
#      up 6.41 pp; if sampling is restored the reported count steps back up. One-sided, never
#      given back, applied to the Haut-Uele component only.
A1_HU_RECOVERY_P = 0.30
A1_HU_RECOVERY_LO, A1_HU_RECOVERY_HI = 1.05, 1.30
# (A2) Reporting suppression from a responder stoppage or an access/security incident. Evidence in
#      the anchor week: Beni responder strike from 21 Sep suspending community engagement,
#      psychosocial and community-relay work; a fatal clash at a Beni burial on 24 Sep followed by
#      four swab failures; bodies left unswabbed at Fataki and Mandima for want of inputs and
#      teams; Ituri safe-burial completion 60.4-80.9%; WHO (28 Sep) reporting the country running
#      out of health workers. Transient (one block), NOT given back, because a community death not
#      swabbed at the time is never confirmed later.
A2_SUPPRESS_P = 0.22
A2_SUPPRESS_LO, A2_SUPPRESS_HI = 0.80, 0.95
# (A3) Backlog / harmonisation lump. The 22 July harmonisation added ~369 confirmed cases and ~236
#      confirmed deaths on one day. Nine weeks have passed with no repeat, so the per-block
#      probability is low; the size is drawn from the one observed event scaled down.
A3_LUMP_P = 0.06
A3_LUMP_LO, A3_LUMP_HI = 60.0, 320.0
A3_LUMP_DEATH_SHARE = 0.55       # deaths per case in the 22 July lump was 236/369 = 0.64; 0.55 used
# (A4) National ascertainment catch-up. 26 active laboratories with >4,700 samples/day stated
#      capacity are running at ~415 samples/day; national samples analysed rose ~10% in the anchor
#      week; WHO/IHR triangulation puts the true epidemic at 3-4x surveillance. If testing scales
#      further, the REPORTED count rises for detection reasons alone. One-sided, persistent.
A4_CATCHUP_P = 0.18
A4_CATCHUP_LO, A4_CATCHUP_HI = 1.03, 1.15

# Re-centre the ensemble so the simulated median reproduces the deterministic central mixture
# exactly (a pure location shift per block and metric; band shapes unchanged). Printed below.
RECENTER_MEDIAN = True

QLEVELS = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
          "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]


# =============================================================================================
def block_factor(r, delta):
    """Integral of e^{rt} over [0, delta] divided by delta-free: (e^{r*delta} - 1) / r."""
    small = np.abs(r) < 1e-9
    safe = np.where(small, 1.0, r)
    return np.where(small, delta, (np.exp(safe * delta) - 1.0) / safe)


def anchor_level(week_total, r):
    """Instantaneous rate at the anchor date implied by an observed anchor-WEEK total."""
    if not HALFWEEK_CALIBRATION:
        return np.full_like(r, week_total, dtype=float)
    small = np.abs(r) < 1e-9
    safe = np.where(small, 1.0, r)
    integ = np.where(small, 1.0, (1.0 - np.exp(-safe)) / safe)   # = (1-e^{-r})/r
    return week_total / integ


def tnorm(rng, mu, sd, lo, hi, n):
    """Normal draw truncated by rejection-free clipping of the tail mass onto the bounds."""
    x = rng.normal(mu, sd, n)
    return np.clip(x, lo, hi)


def main():
    frame = json.load(open(FRAME))
    rng = np.random.default_rng(RNG_SEED)

    anchor_date = dt.date.fromisoformat(frame["anchor_date"])
    A_CASES, A_DEATHS = frame["anchor_cases"], frame["anchor_deaths"]
    horizons = frame["horizons"]
    deltas = []                      # block lengths in weeks
    prev_days = 0
    for h in horizons:
        deltas.append((h["days_from_anchor"] - prev_days) / 7.0)
        prev_days = h["days_from_anchor"]
    nb = len(deltas)

    # check the parameterised anchor-week levels against the parsed provincial split
    obs = frame["provincial_cases_anchor_week"]
    obs_other = obs.get("Bas-Uele", 0) + obs.get("Sud Ubangi", 0) + obs.get("South Kivu", 0)
    parm_sum = sum(c["lam0_week"] for c in COMPONENTS.values())
    assert abs(COMPONENTS["Ituri"]["lam0_week"] - obs["Ituri"]) < 1e-9
    assert abs(COMPONENTS["North Kivu"]["lam0_week"] - obs["North Kivu"]) < 1e-9
    assert abs(COMPONENTS["Haut-Uele"]["lam0_week"] - obs["Haut-Uele"]) < 1e-9
    assert abs(COMPONENTS["Tshopo"]["lam0_week"] - obs["Tshopo"]) < 1e-9
    assert abs(COMPONENTS["Other"]["lam0_week"] - obs_other) < 1e-9
    assert abs(parm_sum - frame["blocks"][-1]["cases"]) < 1e-9, (parm_sum, frame["blocks"][-1])

    prev_week = frame["provincial_cases_prev_week"]
    prev_other = prev_week.get("Bas-Uele", 0) + prev_week.get("Sud Ubangi", 0) + \
        prev_week.get("South Kivu", 0)
    prev_by_comp = {"Ituri": prev_week["Ituri"], "North Kivu": prev_week["North Kivu"],
                    "Haut-Uele": prev_week["Haut-Uele"], "Tshopo": prev_week["Tshopo"],
                    "Other": prev_other}

    # ---------------------------------------------------------------- pin the kappa level
    lagged_anchor = {k: W_CUR * COMPONENTS[k]["lam0_week"] + W_PREV * prev_by_comp[k]
                     for k in COMPONENTS}
    denom = sum(KAPPA_REL[k] * lagged_anchor[k] for k in COMPONENTS)
    kappa_base = frame["blocks"][-1]["deaths"] / denom      # kappa_Ituri, the pinned level
    KAPPA0 = {k: kappa_base * KAPPA_REL[k] for k in COMPONENTS}
    kappa_mix_anchor = frame["blocks"][-1]["deaths"] / sum(lagged_anchor.values())

    # =========================================================== deterministic central path
    det_cases, det_deaths, det_weekly, det_comp = [], [], [], []
    lam = {k: float(anchor_level(COMPONENTS[k]["lam0_week"], np.array([COMPONENTS[k]["r"]]))[0])
           for k in COMPONENTS}
    rr = {k: COMPONENTS[k]["r"] for k in COMPONENTS}
    cur_rate = {k: float(COMPONENTS[k]["lam0_week"]) for k in COMPONENTS}
    for b in range(nb):
        d = deltas[b]
        blk, comp = 0.0, {}
        newrate = {}
        for k, c in COMPONENTS.items():
            f = float(block_factor(np.array([rr[k]]), d)[0])
            x = lam[k] * f
            comp[k] = x
            blk += x
            newrate[k] = x / d
            lam[k] *= math.exp(rr[k] * d)
            rr[k] *= c["phi"] ** d
        dth = 0.0
        for k in COMPONENTS:
            dth += KAPPA0[k] * d * (W_CUR * newrate[k] + W_PREV * cur_rate[k])
        cur_rate = newrate
        det_cases.append(blk)
        det_deaths.append(dth)
        det_weekly.append(blk / d)
        det_comp.append({k: round(v, 1) for k, v in comp.items()})

    # ========================================================================== simulation
    N = N_PATHS
    common_rate = rng.normal(0.0, COMMON_RATE_SD, N)
    catchup_on = rng.random(N) < A4_CATCHUP_P
    catchup_mult = np.where(catchup_on, rng.uniform(A4_CATCHUP_LO, A4_CATCHUP_HI, N), 1.0)

    lam_s, r_s, phi_s = {}, {}, {}
    for k, c in COMPONENTS.items():
        r0 = tnorm(rng, c["r"], c["r_sd"], c["r_lo"], c["r_hi"], N) + common_rate
        r0 = np.clip(r0, c["r_lo"] - 0.15, c["r_hi"] + 0.15)
        r_s[k] = r0
        phi_s[k] = np.clip(rng.normal(c["phi"], c["phi_sd"], N), 0.45, 1.0)
        lvl = c["lam0_week"] * np.exp(rng.normal(0.0, c["lvl_sd"], N))
        lam_s[k] = anchor_level(1.0, r0) * lvl          # anchor_level is linear in the week total

    kappa_common = np.exp(rng.normal(0.0, KAPPA_COMMON_SD, N))
    kappa_comp = {k: np.exp(rng.normal(0.0, KAPPA_COMP_SD[k], N)) for k in COMPONENTS}
    kappa_rw = np.zeros(N)

    cur_rate_s = {k: np.full(N, float(COMPONENTS[k]["lam0_week"])) for k in COMPONENTS}

    new_cases = np.zeros((nb, N))
    new_deaths = np.zeros((nb, N))

    for b in range(nb):
        d = deltas[b]
        common_noise = np.exp(rng.normal(0.0, COMMON_PROC_SD * math.sqrt(d), N))
        suppress_on = rng.random(N) < A2_SUPPRESS_P
        suppress = np.where(suppress_on, rng.uniform(A2_SUPPRESS_LO, A2_SUPPRESS_HI, N), 1.0)
        hu_on = rng.random(N) < A1_HU_RECOVERY_P
        hu_mult = np.where(hu_on, rng.uniform(A1_HU_RECOVERY_LO, A1_HU_RECOVERY_HI, N), 1.0)

        blk_total = np.zeros(N)
        newrate_s = {}
        for k, c in COMPONENTS.items():
            f = block_factor(r_s[k], d)
            x = lam_s[k] * f
            x = x * np.exp(rng.normal(0.0, c["proc_sd"] * math.sqrt(d), N))
            if k == "Haut-Uele":
                lam_s[k] = lam_s[k] * hu_mult          # persistent level shift, never given back
                x = x * hu_mult
            x = x * common_noise * suppress * catchup_mult
            x = np.maximum(x, 0.0)
            newrate_s[k] = x / d
            blk_total += x
            lam_s[k] = lam_s[k] * np.exp(r_s[k] * d)
            r_s[k] = r_s[k] * phi_s[k] ** d

        kappa_rw = kappa_rw + rng.normal(0.0, KAPPA_RW_SD * math.sqrt(d), N)
        rwf = np.exp(kappa_rw)
        dth = np.zeros(N)
        lag_tot = np.zeros(N)
        for k in COMPONENTS:
            lagm = W_CUR * newrate_s[k] + W_PREV * cur_rate_s[k]
            dth += KAPPA0[k] * kappa_common * kappa_comp[k] * rwf * d * lagm
            lag_tot += d * lagm
        # truncate the realised mixture kappa
        with np.errstate(divide="ignore", invalid="ignore"):
            kmix = np.where(lag_tot > 0, dth / np.maximum(lag_tot, 1e-9), kappa_mix_anchor)
        kmix = np.clip(kmix, KAPPA_MIX_LO, KAPPA_MIX_HI)
        dth = kmix * lag_tot

        lump_on = rng.random(N) < A3_LUMP_P
        lump = np.where(lump_on, rng.uniform(A3_LUMP_LO, A3_LUMP_HI, N), 0.0)
        blk_total = blk_total + lump
        dth = dth + lump * A3_LUMP_DEATH_SHARE

        cur_rate_s = newrate_s
        new_cases[b] = blk_total
        new_deaths[b] = dth

    # ------------------------------------------------- median re-centring (location only)
    factors = {"cases": [], "deaths": []}
    if RECENTER_MEDIAN:
        for b in range(nb):
            fc = det_cases[b] / np.median(new_cases[b])
            fd = det_deaths[b] / np.median(new_deaths[b])
            new_cases[b] *= fc
            new_deaths[b] *= fd
            factors["cases"].append(round(float(fc), 4))
            factors["deaths"].append(round(float(fd), 4))

    # ---------------------------------------------------- observation noise -> integer counts
    new_cases_i = rng.poisson(np.maximum(new_cases, 0.0)).astype(np.int64)
    new_deaths_i = rng.poisson(np.maximum(new_deaths, 0.0)).astype(np.int64)
    # a block's confirmed deaths cannot exceed its confirmed cases plus the standing case pool;
    # cap at the block's cases plus the patients in isolation at the anchor (773 on 2026-09-26)
    new_deaths_i = np.minimum(new_deaths_i, new_cases_i + 773)

    cum_cases_i = A_CASES + np.cumsum(new_cases_i, axis=0)
    cum_deaths_i = A_DEATHS + np.cumsum(new_deaths_i, axis=0)

    # ------------------------------------------------------------------------------- output
    def q(arr):
        # 'nearest' returns an actual order statistic, so values stay integers and the identity
        # cumulative(+1) = anchor + new(+1) holds exactly at every quantile level.
        return [int(np.percentile(arr, p, method="nearest")) for p in QLEVELS]

    rows = []
    for metric, newa, cuma in (("cases", new_cases_i, cum_cases_i),
                               ("deaths", new_deaths_i, cum_deaths_i)):
        for typ, arr in (("new", newa), ("cumulative", cuma)):
            for b, h in enumerate(horizons):
                vals = q(arr[b])
                vals = list(np.maximum.accumulate(vals))      # enforce ascending (no-op normally)
                rows.append(dict(forecast_date=frame["forecast_date"],
                                 anchor_date=frame["anchor_date"],
                                 days_from_anchor=h["days_from_anchor"],
                                 country="DRC", metric=metric, type=typ,
                                 horizon=h["horizon"], horizon_date=h["date"],
                                 **dict(zip(QNAMES, [int(v) for v in vals]))))

    header = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
              "horizon", "horizon_date"] + QNAMES
    os.makedirs(os.path.dirname(CSV_OUT), exist_ok=True)
    with open(CSV_OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        for r in rows:
            w.writerow(r)

    # ------------------------------------------------------------------------ self-check
    ok = True

    def chk(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print("  FAIL:", msg)

    chk(len(rows) == 16, f"16 rows, got {len(rows)}")
    for r in rows:
        v = [r[n] for n in QNAMES]
        chk(all(v[i] <= v[i + 1] for i in range(len(v) - 1)),
            f"ordering {r['metric']}/{r['type']}/{r['horizon']}")
        chk(all(x >= 0 for x in v), f"non-negative {r['metric']}/{r['type']}/{r['horizon']}")
    idx = {(r["metric"], r["type"], r["horizon"]): r for r in rows}
    for metric, anc in (("cases", A_CASES), ("deaths", A_DEATHS)):
        for n in QNAMES:
            chk(idx[(metric, "cumulative", "+1")][n] == anc + idx[(metric, "new", "+1")][n],
                f"+1 cumulative identity {metric} {n}")
            seq = [idx[(metric, "cumulative", f"+{i}")][n] for i in range(1, 5)]
            chk(all(seq[i] <= seq[i + 1] for i in range(3)), f"cumulative monotone {metric} {n}")
            chk(all(s >= anc for s in seq), f"cumulative >= anchor {metric} {n}")
    dfa = [h["days_from_anchor"] for h in horizons]
    chk(dfa == [8, 15, 22, 29], f"days_from_anchor {dfa}")
    print("self-check:", "PASS" if ok else "FAIL")

    # ------------------------------------------------------------------------ diagnostics
    print(f"\nanchor {anchor_date}  cases={A_CASES}  deaths={A_DEATHS}  "
          f"cumulative CFR {100*A_DEATHS/A_CASES:.2f}%")
    print(f"block lengths (weeks): {[round(d,4) for d in deltas]}")
    wr = [COMPONENTS[k]["lam0_week"] * COMPONENTS[k]["r"] for k in COMPONENTS]
    print(f"weighted central national rate at anchor: "
          f"{sum(wr)/sum(c['lam0_week'] for c in COMPONENTS.values()):+.4f} /week")
    print(f"pinned kappa_Ituri = {kappa_base:.4f}; mixture kappa at anchor = "
          f"{kappa_mix_anchor:.4f} (= {frame['blocks'][-1]['deaths']}/"
          f"{sum(lagged_anchor.values()):.2f})")
    print(f"kappa by component: " + ", ".join(f"{k} {KAPPA0[k]:.3f}" for k in KAPPA0))
    print(f"median re-centring factors: {factors}")
    print("\ndeterministic central mixture (block totals / weekly-equivalent):")
    print(f"  anchor week          {frame['blocks'][-1]['cases']:7.1f} / "
          f"{frame['blocks'][-1]['cases']:7.1f}   deaths {frame['blocks'][-1]['deaths']:6.1f}")
    for b, h in enumerate(horizons):
        print(f"  {h['horizon']} {h['date']} ({deltas[b]*7:.0f}d) cases {det_cases[b]:7.1f} / "
              f"{det_weekly[b]:7.1f}   deaths {det_deaths[b]:6.1f} / "
              f"{det_deaths[b]/deltas[b]:6.1f}   {det_comp[b]}")
    print("\nCSV:")
    print("  " + ",".join(header))
    for r in rows:
        print("  " + ",".join(str(r[c]) for c in header))

    # multiplicative band widths, to show how uncertainty grows with horizon
    print("\n90% band as a multiple of the median (new counts):")
    for metric in ("cases", "deaths"):
        for i in range(1, 5):
            r = idx[(metric, "new", f"+{i}")]
            print(f"  {metric:6s} {r['horizon']}  x{r['lo90']/max(r['median'],1):.3f} .. "
                  f"x{r['hi90']/max(r['median'],1):.3f}   [50%: x{r['lo50']/max(r['median'],1):.3f}"
                  f" .. x{r['hi50']/max(r['median'],1):.3f}]")

    print("\nexceedance probabilities on the cumulative path:")
    for thr in (9000, 9500, 10000, 10500):
        print(f"  P(cumulative cases > {thr}) = " +
              "  ".join(f"+{i+1}:{100*np.mean(cum_cases_i[i] > thr):5.1f}%" for i in range(nb)))
    for thr in (4500, 5000):
        print(f"  P(cumulative deaths > {thr}) = " +
              "  ".join(f"+{i+1}:{100*np.mean(cum_deaths_i[i] > thr):5.1f}%" for i in range(nb)))
    print("  P(weekly new cases at +4 above the all-time weekly peak of 651) = "
          f"{100*np.mean(new_cases_i[3] > 651):.1f}%")
    print("  P(weekly new cases at +4 below half the anchor week, <198) = "
          f"{100*np.mean(new_cases_i[3] < 198):.1f}%")

    # cross-horizon and cross-metric dependence actually realised in the ensemble
    lc = np.log(np.maximum(new_cases_i, 1.0))
    ld = np.log(np.maximum(new_deaths_i, 1.0))
    print("\ncorrelation of log new counts across horizons (cases):")
    for i in range(nb):
        print("  +%d  " % (i + 1) + "  ".join(f"{np.corrcoef(lc[i], lc[j])[0,1]:5.2f}"
                                              for j in range(nb)))
    print("correlation of log new cases with log new deaths, same block: " +
          "  ".join(f"+{i+1}:{np.corrcoef(lc[i], ld[i])[0,1]:.2f}" for i in range(nb)))

    # path-consistent implied cumulative CFR
    print("\npath-consistent implied cumulative CFR (%):")
    for b, h in enumerate(horizons):
        cfr = 100.0 * cum_deaths_i[b] / cum_cases_i[b]
        pcts = np.percentile(cfr, [5, 25, 50, 75, 95])
        print(f"  {h['horizon']} {h['date']}  " + "  ".join(f"{p:.2f}" for p in pcts))

    json.dump({
        "parameters": {
            "components": COMPONENTS, "common_rate_sd": COMMON_RATE_SD,
            "common_proc_sd": COMMON_PROC_SD, "halfweek_calibration": HALFWEEK_CALIBRATION,
            "w_cur": W_CUR, "w_prev": W_PREV, "kappa_rel": KAPPA_REL,
            "kappa_common_sd": KAPPA_COMMON_SD, "kappa_comp_sd": KAPPA_COMP_SD,
            "kappa_rw_sd": KAPPA_RW_SD, "kappa_mix_bounds": [KAPPA_MIX_LO, KAPPA_MIX_HI],
            "artefacts": {
                "A1_haut_uele_recovery": [A1_HU_RECOVERY_P, A1_HU_RECOVERY_LO, A1_HU_RECOVERY_HI],
                "A2_suppression": [A2_SUPPRESS_P, A2_SUPPRESS_LO, A2_SUPPRESS_HI],
                "A3_lump": [A3_LUMP_P, A3_LUMP_LO, A3_LUMP_HI, A3_LUMP_DEATH_SHARE],
                "A4_catchup": [A4_CATCHUP_P, A4_CATCHUP_LO, A4_CATCHUP_HI]},
            "n_paths": N_PATHS, "seed": RNG_SEED, "recenter_median": RECENTER_MEDIAN,
        },
        "kappa_base": kappa_base, "kappa_mix_anchor": kappa_mix_anchor,
        "kappa0": KAPPA0, "recentre_factors": factors,
        "deterministic_cases": [round(v, 1) for v in det_cases],
        "deterministic_deaths": [round(v, 1) for v in det_deaths],
        "deterministic_weekly_equiv_cases": [round(v, 1) for v in det_weekly],
        "deterministic_components": det_comp,
        "rows": rows, "self_check": ok,
    }, open(SIM_OUT, "w"), indent=1)
    print(f"\nwrote {CSV_OUT}\nwrote {SIM_OUT}")


if __name__ == "__main__":
    main()
