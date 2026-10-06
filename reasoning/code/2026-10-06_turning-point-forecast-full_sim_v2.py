#!/usr/bin/env python3
"""
Turning-point / regime-probability forecast - DRC, 2026 Bundibugyo virus disease outbreak
STAGE 2 of 3: SIMULATE AND CLASSIFY.  forecast_date = 2026-10-06.

Reads reasoning/code/2026-10-06_turning-point-forecast-full_fit.json (stage 1)
and writes reasoning/code/2026-10-06_turning-point-forecast-full_sim.json.

Every judgement call is a NAMED parameter in `P` below with the evidence it
rests on written next to it.  No probability is typed anywhere: all CSV values
come out of the classified Monte-Carlo fractions (stage 3 only rounds them).

Model, in one paragraph.  New reported confirmed cases are the Bundibugyo-positive
results among the samples INSP's laboratories actually analyse that day (the
in-repo national daily increments reproduce INSP's reported daily positives
exactly for 22 Sep - 2 Oct).  The reported curve is therefore the product of a
transmission process and a laboratory/reporting-throughput process, and the task
definition says reporting artefacts are themselves a legitimate way for the
regime to change.  So each path propagates (i) two transmission blocs - bloc A =
Ituri + Haut-Uele + the river-corridor provinces, bloc B = North Kivu and the
new fronts - whose share-weighted rate reproduces the measured anchor rate r0 at
t = 0, each with its own control/deterioration drift and random walk; and
(ii) a mean-reverting reporting multiplier with occasional surge (backlog
unwind) and collapse (throughput/access loss) regimes.  Deaths are the case
process lagged 9 days times a drifting confirmed-death-per-case ratio with its
own reporting process and backfill.
"""
import json, math, os, random, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT = os.path.join(ROOT, "reasoning/code/2026-10-06_turning-point-forecast-full_fit.json")
OUT = os.path.join(ROOT, "reasoning/code/2026-10-06_turning-point-forecast-full_sim.json")

SEED = 20261006
NPATH = 300_000
NPATH_SENS = 80_000

# =============================================================================
#  NAMED JUDGEMENT PARAMETERS
# =============================================================================
P = dict(

    # --- parameter uncertainty on the anchor rate -----------------------------
    # The six growth-rate estimators share the same data, so the weighted spread
    # (stage 1 `sd_r0`) understates how uncertain the current rate really is;
    # the apparent 2-week rate moved from -0.029/day (2026-09-26 anchor) to
    # -0.007/day (2026-10-02 anchor) on one extra week of data.  Inflate x2.
    R0_SD_INFLATE=2.0,

    # --- two-bloc structure ---------------------------------------------------
    # Bloc B share = North Kivu's share of the weekly window ending 2026-10-02,
    # 151/453 = 0.327 on the reconstructed provincial series (stage 1 `bloc`).
    # External corroboration: North Kivu supplied 33 of the 66 confirmed cases of
    # 2 Oct (ECDC page updated 2026-10-05), and its share has risen from ~24% at
    # end-August.  SD covers the 21-day-block value (36.6%) and the day value.
    S_B_MEAN=0.327, S_B_SD=0.055,
    # Growth differential r_B - r_A.  Measured: 5-week OLS on the reconstructed
    # provincial weeklies gives North Kivu -0.00512/day and Ituri -0.01086/day,
    # so delta = +0.0057/day.  SD 0.012 spans both the opposite sign seen on the
    # latest 2-week window (-0.014) and the much larger gap implied by the Rt
    # preprint for late August (Nord-Kivu 1.10 vs Ituri 0.79 on a 15.3 d GI,
    # ~ +0.022/day).
    DELTA_MEAN=0.0057, DELTA_SD=0.0120,

    # --- how each bloc's rate moves over the window ---------------------------
    # Health zones "reverse between growing and declining within two to three
    # weeks" (Verheyden & Nzanzu Mudogo, medRxiv v2, 11 Sep 2026): a random walk
    # with this weekly sd moves a bloc's rate by ~0.011/day over 4 weeks.
    RW_SD=0.0055,
    # Bloc A (Ituri-led, 64% of cases).  For control: 5-week decline -0.0109/day;
    # ring opening recovered to 61-71%; free-care project in the four priority
    # zones; frontline vaccination launched at Bunia 19-20 Sep.  Against: ERVEBO
    # stock-out halted Ituri vaccination on 30 Sep; contact follow-up 73-83% and
    # falling on 2 Oct; ~half of investigated suspects not transferred; Ituri
    # sample positivity still 16-27%.  Near-even, tilted slightly to control.
    P_A_CONTROL=0.55, A_DRIFT_DOWN=-0.0011, A_DRIFT_UP=+0.0012,
    # Bloc B (North Kivu + new fronts).  For deterioration: Rt 1.10 late Aug with
    # Butembo 1.36 and Katwa 1.09; share up from ~24% to ~33-40%; new health zone
    # Alimbongo on 2 Oct (4 cases, 2 community deaths) taking North Kivu to 17/34
    # zones; 28.4% sample positivity on 2 Oct, the highest of any province; CFR
    # 59.1% above the national 48.3%; 16 of its 21 confirmed deaths of 2 Oct were
    # community deaths; armed attacks on a point-of-control screener (26 Sep) and
    # a Beni burial team (24 Sep); Africa CDC repeating a call for more CTE/CT
    # capacity in North Kivu on 1 and 2 Oct.  For control: beds 228 -> 354 with
    # occupancy 95.6% -> 63.0%; ITAV and Matanda handed over 21 Sep; the Mabalako
    # CTE validated 2 Oct; its own 5-week weekly series is still drifting down.
    P_B_CONTROL=0.42, B_DRIFT_DOWN=-0.0030, B_DRIFT_UP=+0.0032,

    # --- laboratory / reporting throughput -----------------------------------
    # Reported confirmed cases == daily laboratory positives.  National samples
    # analysed over 22 Sep - 2 Oct: 328, 453, 446, 474, 422, 270, 380, 328, 474,
    # 452, 323 (mean 390, log-sd ~0.17 day to day, no trend), with national
    # positivity swinging 9.1% -> 18.5% in one day and 13.5% -> 17.1% between the
    # two most recent weeks.  RHO_REP/REP_SD reproduce that persistence and
    # amplitude; REP_SD is set by the calibration in `calibrate_rep_sd()` so the
    # simulated weekly log-sd matches the measured 0.137 (cases).
    RHO_REP=0.80, REP_SD=None,            # filled by calibration
    # Surge = a confirmation-backlog unwind or a step up in sampling, against a
    # declared national capacity of >4 700 samples/day (WHO, 20 Sep) versus ~390
    # actually run: this is exactly what produced the 2026-07-22 (+369) print.
    P_SURGE_WK=0.10, REP_SURGE=+0.22, SURGE_LEN=7,
    # Collapse = loss of sampling or access.  Africa CDC's Wessam Mankoula
    # attributes the apparent fall in weekly confirmations to "a surveillance
    # breakdown - driven by insecurity and community resistance - rather than
    # genuine control"; Bas-Uele and Sud-Ubangi have repeatedly reported no alert
    # data at all; contact follow-up fell from 81.3% to 73.1% on 2 Oct.
    P_COLLAPSE_WK=0.12, REP_COLLAPSE=-0.25, COLLAPSE_LEN=10,
    # Daily count overdispersion, from the stage-1 quasi-Poisson fit (phi 2.57
    # cases / 1.77 deaths).  Used as a negative-binomial dispersion on each day.
    NB_PHI_CASES=2.574, NB_PHI_DEATHS=1.774,

    # --- the anchor week itself -----------------------------------------------
    # B0 is a 3-week weighted smooth (417.7 cases/wk, 204.4 deaths/wk).  The
    # anchor week (453) rebounded 21% off a trough week (375) and both Ituri and
    # North Kivu rebounded by almost the same factor (1.22 and 1.28), which is
    # the signature of a common national reporting fluctuation rather than
    # province-specific epidemiology, so B0 is kept but given level uncertainty.
    B0_LOG_SD=0.055,

    # --- deaths ---------------------------------------------------------------
    DEATH_LAG_DAYS=9,                      # onset-to-death ~9.3 d (Nash 2024)
    # Confirmed deaths per confirmed case, weekly, over the last 10 windows:
    # .45 .55 .56 .54 .53 .47 .51 .48 .47 .50 - flat, so deaths track cases with
    # a lag rather than moving independently.  Small daily drift allows them to
    # separate; the sd is set so the ratio moves by ~+-0.05 over four weeks.
    CFR_DRIFT_SD=0.0018,
    # Death-specific reporting: 16 of North Kivu's 21 confirmed deaths of 2 Oct
    # and 5 of Ituri's 15 were community deaths confirmed by post-mortem swab,
    # so the reported death curve is exposed to swabbing-coverage swings and to
    # reclassification backfill on top of the case-side reporting process.
    REP_D_SD=0.030, RHO_REP_D=0.80,
    P_DEATH_BACKFILL_WK=0.09, DEATH_BACKFILL=+0.20, DEATH_BACKFILL_LEN=7,

    # --- classification thresholds -------------------------------------------
    # DX: how far the horizon week must sit off the pure-continuation path for
    # the change to be "substantial".  Measured weekly observation log-sd is
    # 0.137 (cases) / 0.151 (deaths), so 0.25 is ~1.8 sd - big enough that a
    # single noisy print is not read as a regime change, small enough that a
    # genuine stop-or-turn is caught.
    DX=0.25,
    # DG: how far the 14-day growth state at the endpoint must move away from
    # what pure continuation would have produced.  0.008/day turns the current
    # 67-day halving into either a 35-day halving or a flat-to-rising curve.
    DG=0.008,
    # A path only counts as `reacceleration` if it is also absolutely growing,
    # and as `peak_decline` only if it is declining decisively faster than now.
    G_UP_ABS=+0.003, G_DOWN_MARGIN=0.004,
)

# =============================================================================


def load():
    return json.load(open(FIT))


def build(fit):
    an = dt.date.fromisoformat(fit["anchor_date"])
    hz = [(h["h"], dt.date.fromisoformat(h["date"]), h["days_from_anchor"])
          for h in fit["horizons"]]
    c, d = fit["series"]["cases"], fit["series"]["deaths"]
    # observed weekly windows ending on dates at or before the anchor, keyed by
    # offset from the anchor in days (0 = window ending on the anchor).
    obs = {}
    for key, s in (("cases", c), ("deaths", d)):
        m = {}
        for end, v in zip(s["window_end"], s["new"]):
            off = (dt.date.fromisoformat(end) - an).days
            m[off] = v
        obs[key] = m
    return an, hz, c, d, obs


def rep_path(rng, n, rho, sd, p_surge_wk, surge, surge_len,
             p_coll_wk, coll, coll_len):
    """Daily log reporting multiplier: AR(1) plus at most one surge and one
    collapse episode over the window."""
    x = 0.0
    out = []
    p_surge_day = 1 - (1 - p_surge_wk) ** (1 / 7)
    p_coll_day = 1 - (1 - p_coll_wk) ** (1 / 7)
    surge_left = coll_left = 0
    for _ in range(n):
        x = rho * x + rng.gauss(0.0, sd)
        if surge_left == 0 and rng.random() < p_surge_day:
            surge_left = surge_len
        if coll_left == 0 and rng.random() < p_coll_day:
            coll_left = coll_len
        add = 0.0
        if surge_left > 0:
            add += surge
            surge_left -= 1
        if coll_left > 0:
            add += coll
            coll_left -= 1
        out.append(x + add)
    return out


def nb_draw(rng, mu, phi):
    """Negative binomial with mean mu and variance phi*mu (phi>1)."""
    if mu <= 0:
        return 0.0
    if phi <= 1.0001:
        return float(rng.gauss(mu, math.sqrt(mu)))
    r = mu / (phi - 1.0)                       # gamma shape
    lam = rng.gammavariate(r, (phi - 1.0))     # mean mu, var mu*(phi-1)+mu
    return float(lam)


def simulate(fit, par, npath, seed, collect_paths=False):
    an, hz, cs, ds, obs = build(fit)
    rng = random.Random(seed)
    HMAX = max(h[2] for h in hz)                 # 30 days
    LAG = par["DEATH_LAG_DAYS"]

    r0c, B0c = cs["r0"], cs["B0"]
    r0d, B0d = ds["r0"], ds["B0"]
    sd_r0c = cs["sd_r0"] * par["R0_SD_INFLATE"]
    # confirmed deaths per confirmed case implied by the two anchors and the lag
    cfr0 = B0d / (B0c * math.exp(-LAG * r0c))

    def continuation(B0, r0, t):
        return B0 * math.exp(r0 * t)

    def ref_window(metric, t):
        """weekly total 14 days before the horizon under pure continuation;
        observed when that window ends at or before the anchor."""
        off = t - 14
        if off <= 0:
            o = obs[metric]
            if off in o and o[off]:
                return float(o[off]), True
            # fall back to the fitted trend
        B0, r0 = (B0c, r0c) if metric == "cases" else (B0d, r0d)
        return continuation(B0, r0, off), False

    counts = {m: {h[0]: {"continued_trend": 0, "plateau": 0,
                         "peak_decline": 0, "reacceleration": 0}
                  for h in hz} for m in ("cases", "deaths")}
    acc = {m: {h[0]: [] for h in hz} for m in ("cases", "deaths")}

    for _ in range(npath):
        # ---- transmission ----------------------------------------------------
        r0_i = rng.gauss(r0c, sd_r0c)
        sB = min(max(rng.gauss(par["S_B_MEAN"], par["S_B_SD"]), 0.10), 0.60)
        delta = rng.gauss(par["DELTA_MEAN"], par["DELTA_SD"])
        rA = r0_i - sB * delta
        rB = r0_i + (1.0 - sB) * delta
        dA = (par["A_DRIFT_DOWN"] if rng.random() < par["P_A_CONTROL"]
              else par["A_DRIFT_UP"])
        dB = (par["B_DRIFT_DOWN"] if rng.random() < par["P_B_CONTROL"]
              else par["B_DRIFT_UP"])
        wA = par["RW_SD"] / math.sqrt(7.0)
        wB = par["RW_SD"] / math.sqrt(7.0)

        b0_i = B0c * math.exp(rng.gauss(0.0, par["B0_LOG_SD"]))
        lA = (1.0 - sB) * b0_i / 7.0           # daily level, bloc A
        lB = sB * b0_i / 7.0

        repc = rep_path(rng, HMAX + 1, par["RHO_REP"], par["REP_SD"],
                        par["P_SURGE_WK"], par["REP_SURGE"], par["SURGE_LEN"],
                        par["P_COLLAPSE_WK"], par["REP_COLLAPSE"],
                        par["COLLAPSE_LEN"])
        repd = rep_path(rng, HMAX + 1, par["RHO_REP_D"], par["REP_D_SD"],
                        par["P_DEATH_BACKFILL_WK"], par["DEATH_BACKFILL"],
                        par["DEATH_BACKFILL_LEN"], 0.0, 0.0, 1)

        cfr = cfr0
        cases_rep = [0.0] * (HMAX + 1)
        deaths_rep = [0.0] * (HMAX + 1)
        latent_hist = {}                        # t -> latent daily case level
        for t in range(1, HMAX + 1):
            rA += dA / 7.0 + rng.gauss(0.0, wA)
            rB += dB / 7.0 + rng.gauss(0.0, wB)
            lA *= math.exp(rA)
            lB *= math.exp(rB)
            lat = lA + lB
            latent_hist[t] = lat
            mu = lat * math.exp(repc[t])
            cases_rep[t] = nb_draw(rng, mu, par["NB_PHI_CASES"])

            cfr *= math.exp(rng.gauss(0.0, par["CFR_DRIFT_SD"]))
            src = t - LAG
            if src >= 1:
                lat_src = latent_hist[src]
            else:
                # before the anchor: the fitted pre-anchor trend
                lat_src = (b0_i / 7.0) * math.exp(r0_i * src)
            mud = cfr * lat_src * math.exp(repd[t])
            deaths_rep[t] = nb_draw(rng, mud, par["NB_PHI_DEATHS"])

        # ---- classify --------------------------------------------------------
        for metric, rep, B0, r0 in (("cases", cases_rep, B0c, r0c),
                                    ("deaths", deaths_rep, B0d, r0d)):
            for name, _hd, t in hz:
                L = sum(rep[t - 6:t + 1])
                if L <= 0:
                    L = 0.5
                cont = continuation(B0, r0, t)
                excess = math.log(L / cont)
                off = t - 14
                if off <= 0:
                    W14 = obs[metric].get(off)
                    if not W14:
                        W14 = continuation(B0, r0, off)
                    W14s = W14
                    ref = continuation(B0, r0, off)   # same baseline for g_cont
                else:
                    W14s = sum(rep[off - 6:off + 1])
                    if W14s <= 0:
                        W14s = 0.5
                    ref = continuation(B0, r0, off)
                g_end = math.log(L / W14s) / 14.0
                g_cont = math.log(cont / ref) / 14.0
                dg = g_end - g_cont

                substantial = (abs(excess) >= par["DX"]) and (abs(dg) >= par["DG"])
                if not substantial:
                    cls = "continued_trend"
                elif excess > 0 and g_end >= par["G_UP_ABS"]:
                    cls = "reacceleration"
                elif excess < 0 and g_end <= r0 - par["G_DOWN_MARGIN"]:
                    cls = "peak_decline"
                else:
                    cls = "plateau"
                counts[metric][name][cls] += 1
                if collect_paths:
                    acc[metric][name].append((L, excess, dg, g_end))

    out = {m: {} for m in counts}
    for m in counts:
        for h in counts[m]:
            tot = sum(counts[m][h].values())
            out[m][h] = {k: v / tot for k, v in counts[m][h].items()}
            out[m][h]["any_substantial_change"] = 1.0 - out[m][h]["continued_trend"]
    diag = {}
    if collect_paths:
        for m in acc:
            diag[m] = {}
            for h in acc[m]:
                xs = sorted(a[0] for a in acc[m][h])
                n = len(xs)
                diag[m][h] = {"median_weekly": xs[n // 2],
                              "p10": xs[int(0.10 * n)], "p90": xs[int(0.90 * n)],
                              "continuation_weekly": continuation(
                                  B0c if m == "cases" else B0d,
                                  r0c if m == "cases" else r0d,
                                  dict((x[0], x[2]) for x in hz)[h])}
    return out, diag, cfr0


def calibrate_rep_sd(fit, par, target, seed=777):
    """Pick REP_SD so the simulated weekly log-sd of reported cases over the
    first week matches the measured weekly observation log-sd."""
    an, hz, cs, ds, obs = build(fit)
    lo, hi = 0.0, 0.16
    best = 0.05
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        rng = random.Random(seed)
        vals = []
        for _k in range(4000):
            rep = rep_path(rng, 8, par["RHO_REP"], mid,
                           par["P_SURGE_WK"], par["REP_SURGE"], par["SURGE_LEN"],
                           par["P_COLLAPSE_WK"], par["REP_COLLAPSE"],
                           par["COLLAPSE_LEN"])
            lat = cs["B0"] / 7.0
            tot = 0.0
            for t in range(1, 8):
                tot += nb_draw(rng, lat * math.exp(rep[t]), par["NB_PHI_CASES"])
            vals.append(math.log(max(tot, 1.0)))
        m = sum(vals) / len(vals)
        sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (len(vals) - 1))
        best = mid
        if sd < target:
            lo = mid
        else:
            hi = mid
    return best


def main():
    fit = load()
    par = dict(P)
    target = fit["series"]["cases"]["weekly_obs_log_sd"]
    par["REP_SD"] = calibrate_rep_sd(fit, par, target)
    print(f"calibrated REP_SD = {par['REP_SD']:.4f} "
          f"(target weekly log-sd {target:.4f})")

    base, diag, cfr0 = simulate(fit, par, NPATH, SEED, collect_paths=True)
    print(f"implied confirmed-deaths-per-confirmed-case at the anchor: {cfr0:.4f}")
    for m in ("cases", "deaths"):
        print(f"\n== {m} ==")
        for h in ("+1", "+2", "+3", "+4"):
            r = base[m][h]
            print(f"  {h}  cont {r['continued_trend']:.3f}  any "
                  f"{r['any_substantial_change']:.3f}  "
                  f"plat {r['plateau']:.3f}  peak {r['peak_decline']:.3f}  "
                  f"reacc {r['reacceleration']:.3f}   "
                  f"median wk {diag[m][h]['median_weekly']:.0f} "
                  f"[{diag[m][h]['p10']:.0f}-{diag[m][h]['p90']:.0f}] "
                  f"vs cont {diag[m][h]['continuation_weekly']:.0f}")

    # ------------------------------------------------------------ sensitivities
    variants = {
        "DX=0.20": {"DX": 0.20},
        "DX=0.30": {"DX": 0.30},
        "DG=0.006": {"DG": 0.006},
        "DG=0.010": {"DG": 0.010},
        "r0 flat (-0.004)": {"_R0C": -0.004},
        "r0 steep (-0.018)": {"_R0C": -0.018},
        "B control 0.25": {"P_B_CONTROL": 0.25},
        "B control 0.60": {"P_B_CONTROL": 0.60},
        "A control 0.35": {"P_A_CONTROL": 0.35},
        "A control 0.75": {"P_A_CONTROL": 0.75},
        "delta 0.000": {"DELTA_MEAN": 0.0},
        "delta 0.015": {"DELTA_MEAN": 0.015},
        "no reporting regimes": {"P_SURGE_WK": 0.0, "P_COLLAPSE_WK": 0.0},
        "reporting regimes x2": {"P_SURGE_WK": 0.20, "P_COLLAPSE_WK": 0.24},
        "volatility 0.009": {"RW_SD": 0.009},
        "s_B 0.25": {"S_B_MEAN": 0.25},
        "s_B 0.42": {"S_B_MEAN": 0.42},
    }
    sens = {}
    for name, over in variants.items():
        p2 = dict(par)
        f2 = fit
        if "_R0C" in over:
            f2 = json.loads(json.dumps(fit))
            f2["series"]["cases"]["r0"] = over["_R0C"]
            f2["series"]["deaths"]["r0"] = over["_R0C"]
            over = {k: v for k, v in over.items() if k != "_R0C"}
        p2.update(over)
        r, _, _ = simulate(f2, p2, NPATH_SENS, SEED + 1)
        sens[name] = r
        print(f"  [{name:22s}] cases any "
              + " ".join(f"{r['cases'][h]['any_substantial_change']:.2f}"
                         for h in ("+1", "+2", "+3", "+4"))
              + "   deaths any "
              + " ".join(f"{r['deaths'][h]['any_substantial_change']:.2f}"
                         for h in ("+1", "+2", "+3", "+4")))

    env = {}
    for m in ("cases", "deaths"):
        env[m] = {}
        for h in ("+1", "+2", "+3", "+4"):
            for ev in ("continued_trend", "any_substantial_change",
                       "plateau", "peak_decline", "reacceleration"):
                vals = [sens[v][m][h][ev] for v in sens] + [base[m][h][ev]]
                env[m].setdefault(h, {})[ev] = [min(vals), max(vals)]

    json.dump({"params": {k: v for k, v in par.items()},
               "seed": SEED, "npath": NPATH,
               "cfr_anchor": cfr0,
               "base": base, "diagnostics": diag,
               "sensitivities": sens, "envelope": env},
              open(OUT, "w"), indent=1)
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
