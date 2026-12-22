#!/usr/bin/env python3 -I
"""
Model + simulation for the 2026-12-22 DRC reported-numbers forecast.

Reads reasoning/code/2026-12-22_numbers-forecast-full_frame.json (built by
..._fit.py from the repository data only) and writes

    forecasts/numbers/2026-12-22_full.csv
    reasoning/code/2026-12-22_numbers-forecast-full_sim.json

Every judgement is a named constant in the PARAMETERS block below; nothing in
the published CSV is typed by hand.
"""
import csv, json, math, os, random, statistics, datetime, sys

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-12-22_numbers-forecast-full_frame.json")
OUTCSV = os.path.join(ROOT, "forecasts/numbers/2026-12-22_full.csv")
OUTSIM = os.path.join(ROOT, "reasoning/code/2026-12-22_numbers-forecast-full_sim.json")
RATECHECK = os.path.join(ROOT, "reasoning/code/2026-12-22_numbers-forecast-full_ratecheck.json")

# ================================================================= PARAMETERS
N_PATHS = 400_000
SEED    = 20261222

# --- trend ------------------------------------------------------------------
RATE_SHRINK   = 0.15      # fraction of mean r-hat carried (standing rule, §3)
DAMP_PHI      = 0.90      # r <- r * phi^(d/7) after a block of d days
DOW_SHRINK    = 0.50      # shrinkage of the day-of-week correction toward 1

# --- dispersion (bases; the three scalars below are SOLVED, not chosen) -----
SIGMA_RATE_BASE  = 0.040  # /week, sd of the weekly log-growth draw at scale 1
SIGMA_NOISE_BASE = 0.085  # /week, per-block case process noise at scale 1
SIGMA_DNOISE_BASE = 0.085 # /week, per-block DEATH reporting noise at scale 1
RATE_SCALE_GRID  = [x / 200 for x in range(0, 601)]    # 0.000 .. 3.000
KAPPA_SCALE_GRID = [x / 400 for x in range(0, 1201)]
DNOISE_SCALE_GRID = [x / 200 for x in range(0, 601)]
NOISE_SCALE_GRID = [x / 200 for x in range(0, 601)]
# The named artefact stack (A1..A11) is itself a structured decomposition of the
# week-to-week churn the residual measures, so the symmetric process-noise term
# only has to carry what the stack does not.  It is therefore SOLVED, but floored
# at NOISE_SCALE_FLOOR_FRACTION of the raw residual scale so that the symmetric
# churn can never collapse to zero (an unsolved two-scalar fit drives it there).
NOISE_SCALE_FROM_RESIDUAL   = True     # defines the scale "1.0"
NOISE_SCALE_FLOOR_FRACTION  = 0.40
NOISE_SCALE_CEIL_FRACTION   = 2.00

# --- deaths -----------------------------------------------------------------
SAME_BLOCK_CENTRE_FRACTION = 0.40   # treatment-centre deaths landing in-block

# --- the 19 December reporting day, already published ----------------------
USE_OBSERVED_DAY1 = True    # in-repo: spread_summary.json + metadata fallback
P_DAY1_CORRECT    = 1.00    # both in-repo routes agree and reconcile with the CSV

# --- conditional-reversion correction of the level --------------------------
# The anchor block sits at 0.878 of its own EWMA.  In the six past blocks that
# were in the same configuration the EWMA predictor ran hot by 5.2 % on the next
# block (..._ratecheck.py).  That bias is smaller than its own sampling error,
# so only the shrinkage weight w = b^2/(b^2+se^2) of it is applied.
APPLY_CONDITIONAL_LEVEL_ADJUST = True

# --- holidays in the central path -------------------------------------------
# Christmas falls inside +1, New Year inside +2, Martyrs' Day (4 Jan) at the
# start of +3 and Lumumba Day (17 Jan) on the last day of +4.  Neither DRC public
# holiday this outbreak has lived through dipped the series (30 Jun 2026 printed
# 1.78x the surrounding daily mean, 1 Aug 2026 0.95x), so the published median is
# NOT moved by the year end; the possibility lives in A10's left tail only.
HOLIDAY_CENTRAL = (1.0, 1.0, 1.0, 1.0)

# --- re-centring ------------------------------------------------------------
RECENTRE_TO_CENTRAL_PATH = True

# --- named reporting artefacts ---------------------------------------------
# A1  transient suppression that is never given back            (per block)
A1_P      = 0.33
A1_RANGE  = (0.82, 0.97)
# A2  additive backlog / harmonisation lump                     (per block)
A2_P      = (0.07, 0.09, 0.06, 0.06)
A2_RANGE  = (60, 320)
# A3  persistent DETECTION catch-up (ratchet)                   (per block)
A3_P      = 0.09
A3_RANGE  = (1.03, 1.15)
# A4  persistent ASCERTAINMENT catch-up (ratchet)               (per block)
A4_P      = 0.07
A4_RANGE  = (1.03, 1.12)
# A5  reporting-calendar slippage across a block boundary       (per block)
A5_P      = (0.12, 0.12, 0.08, 0.08)
# A6  Ituri suppression, acting through Ituri's share           (persistent)
A6_P          = 0.55
A6_RANGE      = (0.86, 1.00)
A6_CONTINUE   = (0.55, 0.30)   # P(continues) at +2, then at +3/+4
# A7  Haut-Uele suppression, through its share                  (persistent)
A7_P      = 0.55
A7_RANGE  = (0.80, 1.00)
# A8  control degradation -> MORE reported cases, 1-2 generations later
A8_P      = 0.34
A8_RANGE  = (1.03, 1.20)
A8_EXP    = (0.0, 1.0, 1.5, 1.9)
# A9  geographic frontier re-opening, additive, +2..+4
A9_P      = 0.10
A9_RANGE  = (5, 40)
# A10 year-end holiday reporting slowdown                       (per block)
A10_P     = (0.30, 0.30, 0.15, 0.10)
A10_RANGE = (0.88, 1.00)
# A11 organised 'ville morte' shutdown, through North Kivu's share
A11_P     = 0.20
A11_RANGE = (0.94, 1.00)

# --- width targets ----------------------------------------------------------
WIDTH_RECENT_WEIGHT = 0.50     # target = sqrt(w*recent^2 + (1-w)*all^2)
WIDTH_MIN_STEP      = 0.025    # minimum growth of the log sd per horizon

# --- provincial shares -----------------------------------------------------
# Taken from the anchor week's INSP provincial lines (frame["provincial"]).
# That parse recovers 398 of the week's 408 national confirmations, so the
# shares are good to about a percentage point; the fallbacks below are used only
# if a province is missing from the parse.  Haut-Uele printed 1 of the week's
# 408 confirmations, which the provincial parse does not recover, so its share
# is set from the national sentence instead.
SHARE_HAUTUELE_FALLBACK = 1.0 / 408
# ===========================================================================

QNAMES = [("lo90", 0.05), ("lo80", 0.10), ("lo70", 0.15), ("lo60", 0.20),
          ("lo50", 0.25), ("lo40", 0.30), ("lo30", 0.35), ("lo20", 0.40),
          ("lo10", 0.45), ("median", 0.50), ("hi10", 0.55), ("hi20", 0.60),
          ("hi30", 0.65), ("hi40", 0.70), ("hi50", 0.75), ("hi60", 0.80),
          ("hi70", 0.85), ("hi80", 0.90), ("hi90", 0.95)]


def quantile(sorted_vals, p):
    n = len(sorted_vals)
    i = p * (n - 1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (i - lo) * (sorted_vals[hi] - sorted_vals[lo])


def log_sd(vals):
    """Width of a fan in log terms: (q95 - q05) / (2 * 1.6449)."""
    s = sorted(vals)
    a, b = quantile(s, 0.05), quantile(s, 0.95)
    if a <= 0:
        return None
    return (math.log(b) - math.log(a)) / (2 * 1.6448536)


def conditional_level_adjust():
    if not APPLY_CONDITIONAL_LEVEL_ADJUST or not os.path.exists(RATECHECK):
        return 1.0, None
    rc = json.load(open(RATECHECK))["conditional_reversion"]
    return rc["adjust_factor"], rc


class Model:
    def __init__(self, frame, **over):
        self.f = frame
        self.p = dict(
            RATE_SHRINK=RATE_SHRINK, DAMP_PHI=DAMP_PHI, DOW_SHRINK=DOW_SHRINK,
            SIGMA_RATE_BASE=SIGMA_RATE_BASE, SIGMA_NOISE_BASE=SIGMA_NOISE_BASE,
            SAME_BLOCK_CENTRE_FRACTION=SAME_BLOCK_CENTRE_FRACTION,
            USE_OBSERVED_DAY1=USE_OBSERVED_DAY1, P_DAY1_CORRECT=P_DAY1_CORRECT,
            RECENTRE=RECENTRE_TO_CENTRAL_PATH, HOLIDAY_CENTRAL=HOLIDAY_CENTRAL,
            A1_P=A1_P, A1_RANGE=A1_RANGE, A2_P=A2_P, A2_RANGE=A2_RANGE,
            A3_P=A3_P, A3_RANGE=A3_RANGE, A4_P=A4_P, A4_RANGE=A4_RANGE,
            A5_P=A5_P, A6_P=A6_P, A6_RANGE=A6_RANGE, A6_CONTINUE=A6_CONTINUE,
            A7_P=A7_P, A7_RANGE=A7_RANGE, A8_P=A8_P, A8_RANGE=A8_RANGE,
            A8_EXP=A8_EXP, A9_P=A9_P, A9_RANGE=A9_RANGE,
            A10_P=A10_P, A10_RANGE=A10_RANGE, A11_P=A11_P, A11_RANGE=A11_RANGE,
            KAPPA=frame["kappa"]["KAPPA"],
            LEVEL=frame["level"]["level"] * conditional_level_adjust()[0],
            LEVEL_RAW=frame["level"]["level"],
            LEVEL_ADJUST=conditional_level_adjust()[0],
            SIGMA_LEVEL=frame["level"]["SIGMA_LEVEL"],
            CARRIED_RATE=frame["rate"]["carried_rate_per_week"],
        )
        self.p.update(over)
        self._derive()

    # ------------------------------------------------------------- derived
    def _derive(self):
        f, p = self.f, self.p
        self.anchor_cases = f["anchor_cases"]
        self.anchor_deaths = f["anchor_deaths"]
        self.anchor_block_cases = f["blocks"][0]["cases"]
        self.anchor_block_deaths = f["blocks"][0]["deaths"]
        self.hz = f["horizons"]

        # the observed first day of the +1 bridging interval
        d1 = f["day1_observation"]
        self.obs_c = d1["new_cases"] if p["USE_OBSERVED_DAY1"] else 0
        self.obs_d = d1["new_deaths"] if p["USE_OBSERVED_DAY1"] else 0
        self.obs_days = 1 if p["USE_OBSERVED_DAY1"] else 0

        # block lengths actually MODELLED (the +1 block loses its observed day)
        self.days = [h["block_days"] for h in self.hz]
        self.model_days = list(self.days)
        self.model_days[0] -= self.obs_days

        # day-of-week factor for each modelled block
        fac = f["dow"]["factors_sun_first"]          # Sun, Mon, ... Sat
        start1 = datetime.date.fromisoformat(f["horizons"][0]["block_start"]) \
                 + datetime.timedelta(days=self.obs_days)
        end1 = datetime.date.fromisoformat(f["horizons"][0]["date"])
        tot, n = 0.0, 0
        cur = start1
        while cur <= end1:
            idx = (cur.weekday() + 1) % 7                     # Sunday -> 0
            tot += fac[idx]; n += 1
            cur += datetime.timedelta(days=1)
        raw = tot / n
        self.dow = [1.0 + (raw - 1.0) * p["DOW_SHRINK"], 1.0, 1.0, 1.0]
        self.dow_raw = raw

        # deaths lag weights, derived from the community-death share
        shares = [w["share"] for w in f["community_share"]
                  if w["share"] is not None and w["days_parsed"] >= 5]
        self.community_share = shares[0]
        self.lag_w_cur = (self.community_share +
                          (1 - self.community_share) * p["SAME_BLOCK_CENTRE_FRACTION"])
        self.lag_w_prev = 1.0 - self.lag_w_cur

        # kappa dispersion bases
        kb = f["kappa"]["blocks_newest_first"]
        self.kappa_sd_common = f["kappa"]["backtest"][f["kappa"]["selected_rule"]]["rms"]
        ch = [math.log(kb[i] / kb[i + 1]) for i in range(min(11, len(kb) - 1))]
        self.kappa_sd_walk = statistics.pstdev(ch)

        # provincial shares, from the anchor week's provincial lines
        sh = f.get("provincial", {}).get("anchor_week_shares", {})
        self.share_ituri = sh.get("Ituri", 0.306)
        self.share_nk = sh.get("North Kivu", 0.692)
        self.share_hu = sh.get("Haut-Uele") or SHARE_HAUTUELE_FALLBACK

        # ---------------- the deterministic central path ------------------
        r0 = p["CARRIED_RATE"]
        cal = (1 - math.exp(-r0)) / r0 if r0 else 1.0
        lam = p["LEVEL"] / cal
        self.central_cases_model, self.central_weekly = [], []
        rr = r0
        for h in range(4):
            d = self.model_days[h]
            integral = lam * (math.exp(rr * d / 7.0) - 1.0) / rr if rr else lam * d / 7.0
            blk = integral * self.dow[h] * p["HOLIDAY_CENTRAL"][h]
            self.central_cases_model.append(blk)
            self.central_weekly.append(blk * 7.0 / d)
            lam = lam * math.exp(rr * d / 7.0)
            rr = rr * (p["DAMP_PHI"] ** (d / 7.0))
        self.lam0, self.cal = p["LEVEL"] / cal, cal

        # central deaths: kappa on the lag-weighted weekly case rate
        prev_weekly = self.anchor_block_cases
        self.central_deaths_model = []
        for h in range(4):
            wk = self.lag_w_cur * self.central_weekly[h] + self.lag_w_prev * prev_weekly
            self.central_deaths_model.append(
                p["KAPPA"] * wk * self.model_days[h] / 7.0)
            prev_weekly = self.central_weekly[h]

    # ------------------------------------------------------------- simulate
    def simulate(self, n_paths, seed, rate_scale, noise_scale, kappa_scale,
                 dnoise_scale=0.0, recentre=None):
        p = self.p
        rnd = random.Random(seed)
        gauss, uni = rnd.gauss, rnd.uniform
        recentre = p["RECENTRE"] if recentre is None else recentre
        sig_rate = p["SIGMA_RATE_BASE"] * rate_scale
        sig_noise = p["SIGMA_NOISE_BASE"] * noise_scale
        sig_k_com = self.kappa_sd_common * kappa_scale
        sig_k_walk = self.kappa_sd_walk * kappa_scale
        sig_dnoise = SIGMA_DNOISE_BASE * dnoise_scale

        C = [[0.0] * n_paths for _ in range(4)]
        D = [[0.0] * n_paths for _ in range(4)]

        for i in range(n_paths):
            # ---- shared draws
            lvl = p["LEVEL"] * math.exp(gauss(0, p["SIGMA_LEVEL"]))
            r = p["CARRIED_RATE"] + (gauss(0, sig_rate) if sig_rate else 0.0)
            cal = (1 - math.exp(-r)) / r if r else 1.0
            lam = lvl / cal
            kap = p["KAPPA"] * math.exp(gauss(0, sig_k_com) if sig_k_com else 0.0)
            ratchet = 1.0
            a6_on = rnd.random() < p["A6_P"]
            a6_mul = uni(*p["A6_RANGE"]) if a6_on else 1.0
            a7_on = rnd.random() < p["A7_P"]
            a7_mul = uni(*p["A7_RANGE"]) if a7_on else 1.0
            a8_on = rnd.random() < p["A8_P"]
            a8_mul = uni(*p["A8_RANGE"]) if a8_on else 1.0
            a9_on = rnd.random() < p["A9_P"]
            a9_add = uni(*p["A9_RANGE"]) if a9_on else 0.0

            prev_weekly = self.anchor_block_cases
            carry = 0.0                       # A5: days shifted between blocks
            rr = r
            for h in range(4):
                d = self.model_days[h]
                integral = lam * (math.exp(rr * d / 7.0) - 1.0) / rr if rr \
                           else lam * d / 7.0
                blk = integral * self.dow[h] * p["HOLIDAY_CENTRAL"][h]

                # --- process noise
                if sig_noise:
                    blk *= math.exp(gauss(0, sig_noise * math.sqrt(d / 7.0)))

                # --- A1 transient suppression
                if rnd.random() < p["A1_P"]:
                    blk *= uni(*p["A1_RANGE"])
                # --- A6 / A7 provincial suppression (persistent, decaying)
                if a6_on and (h == 0 or rnd.random() <
                              (p["A6_CONTINUE"][0] if h == 1 else p["A6_CONTINUE"][1])):
                    blk *= (1 - self.share_ituri) + self.share_ituri * a6_mul
                if a7_on:
                    blk *= (1 - self.share_hu) + self.share_hu * a7_mul
                # --- A11 organised shutdown in North Kivu
                if rnd.random() < p["A11_P"]:
                    blk *= (1 - self.share_nk) + self.share_nk * uni(*p["A11_RANGE"])
                # --- A10 holiday slowdown
                if rnd.random() < p["A10_P"][h]:
                    blk *= uni(*p["A10_RANGE"])
                # --- A3 / A4 persistent catch-up ratchets
                if rnd.random() < p["A3_P"]:
                    ratchet *= uni(*p["A3_RANGE"])
                if rnd.random() < p["A4_P"]:
                    ratchet *= uni(*p["A4_RANGE"])
                blk *= ratchet
                # --- A8 control degradation (compounding, +2..+4)
                if a8_on and p["A8_EXP"][h] > 0:
                    blk *= a8_mul ** p["A8_EXP"][h]
                # --- A9 frontier re-opening (additive, +2..+4)
                if a9_on and h >= 1:
                    blk += a9_add * d / 7.0
                # --- A2 additive backlog lump
                lump = 0.0
                if rnd.random() < p["A2_P"][h]:
                    lump = uni(*p["A2_RANGE"])
                    blk += lump
                # --- A5 calendar slippage across the block boundary
                blk += carry
                carry = 0.0
                if rnd.random() < p["A5_P"][h]:
                    shift = blk / max(d, 1)
                    blk -= shift
                    carry = shift

                C[h][i] = blk

                # ---- deaths from the same path
                weekly = blk * 7.0 / d
                wk = self.lag_w_cur * weekly + self.lag_w_prev * prev_weekly
                dd = kap * wk * d / 7.0
                if sig_dnoise:
                    dd *= math.exp(gauss(0, sig_dnoise * math.sqrt(d / 7.0)))
                D[h][i] = dd
                prev_weekly = weekly

                lam = lam * math.exp(rr * d / 7.0)
                rr = rr * (p["DAMP_PHI"] ** (d / 7.0))
                if sig_k_walk:
                    kap *= math.exp(gauss(0, sig_k_walk))

        # ---------------- re-centring of the MODELLED part -----------------
        adj_c = adj_d = None
        if recentre:
            adj_c, adj_d = [], []
            for h in range(4):
                mc = statistics.median(C[h]); md = statistics.median(D[h])
                ac = self.central_cases_model[h] / mc if mc else 1.0
                ad = self.central_deaths_model[h] / md if md else 1.0
                adj_c.append(ac); adj_d.append(ad)
                C[h] = [x * ac for x in C[h]]
                D[h] = [x * ad for x in D[h]]

        # ---------------- add the observed 19 December day -----------------
        for i in range(n_paths):
            C[0][i] += self.obs_c
            D[0][i] += self.obs_d
        return C, D, {"recentre_cases": adj_c, "recentre_deaths": adj_d}


def width_targets(frame):
    s = frame["scored_record"]["summary"]
    out = {}
    for m in ("cases", "deaths"):
        prev = None
        row = []
        for h in ("+1", "+2", "+3", "+4"):
            e = s["%s%s" % (m, h)]
            t = math.sqrt(WIDTH_RECENT_WEIGHT * e["rms_recent"] ** 2 +
                          (1 - WIDTH_RECENT_WEIGHT) * e["rms_all"] ** 2)
            raw = t
            if prev is not None and t < prev + WIDTH_MIN_STEP:
                t = prev + WIDTH_MIN_STEP
            row.append({"horizon": h, "all": e["rms_all"], "recent": e["rms_recent"],
                        "n": e["n"], "n_recent": e["n_recent"],
                        "raw_target": raw, "target": t,
                        "min_step_binds": t > raw + 1e-12})
            prev = t
        out[m] = row
    return out


def main():
    frame = json.load(open(FRAME))
    mdl = Model(frame)
    tg = width_targets(frame)
    tc = [x["target"] for x in tg["cases"]]
    td = [x["target"] for x in tg["deaths"]]

    # -------- the process-noise scale: data-derived range, solved inside it -
    resid_scale = (frame["level"]["resid_sd"] / SIGMA_NOISE_BASE
                   if NOISE_SCALE_FROM_RESIDUAL else 1.0)
    ns_lo = NOISE_SCALE_FLOOR_FRACTION * resid_scale
    ns_hi = NOISE_SCALE_CEIL_FRACTION * resid_scale

    # -------- solve (rate_scale, noise_scale) against the four case targets -
    PROBE = 60_000
    probes = {}
    for name, (rs, ns) in {"base": (0.0, 0.0), "rate": (1.0, 0.0),
                           "noise": (0.0, 1.0)}.items():
        C, _, _ = mdl.simulate(PROBE, SEED + 11, rs, ns, 0.0, 0.0)
        probes[name] = [log_sd(C[h]) ** 2 for h in range(4)]
    v0 = probes["base"]
    vr = [probes["rate"][h] - v0[h] for h in range(4)]
    vn = [probes["noise"][h] - v0[h] for h in range(4)]

    best, bestloss = None, 1e18
    ns_grid = [x for x in NOISE_SCALE_GRID if ns_lo - 1e-9 <= x <= ns_hi + 1e-9]
    for rs in RATE_SCALE_GRID:
        for ns in ns_grid:
            pr = [math.sqrt(max(v0[h] + vr[h] * rs * rs + vn[h] * ns * ns, 1e-12))
                  for h in range(4)]
            loss = sum((pr[h] / tc[h] - 1) ** 2 for h in range(4))
            if loss < bestloss:
                bestloss, best = loss, (rs, ns)
    rate_scale, noise_scale = best

    # -------- solve (kappa_scale, dnoise_scale) against the death targets --
    # kappa churn and case churn are not independent, and deaths carry their own
    # reporting noise (swab capacity, burial backlogs); two probes identify each.
    kp = {}
    for tag, (ks, ds) in {"base": (0.0, 0.0), "kap": (1.0, 0.0),
                          "dn": (0.0, 1.0)}.items():
        _, Dd, _ = mdl.simulate(PROBE, SEED + 12, rate_scale, noise_scale, ks, ds)
        kp[tag] = [log_sd(Dd[h]) ** 2 for h in range(4)]
    dv0 = kp["base"]
    dvk = [kp["kap"][h] - dv0[h] for h in range(4)]
    dvn = [kp["dn"][h] - dv0[h] for h in range(4)]
    bestk, bestkloss = None, 1e18
    for ks in KAPPA_SCALE_GRID:
        for ds in DNOISE_SCALE_GRID:
            pr = [math.sqrt(max(dv0[h] + dvk[h] * ks * ks + dvn[h] * ds * ds, 1e-12))
                  for h in range(4)]
            loss = sum((pr[h] / td[h] - 1) ** 2 for h in range(4))
            if loss < bestkloss:
                bestkloss, bestk = loss, (ks, ds)
    kappa_scale, dnoise_scale = bestk

    # -------- the published run -------------------------------------------
    C, D, radj = mdl.simulate(N_PATHS, SEED, rate_scale, noise_scale,
                              kappa_scale, dnoise_scale)

    rows, diag = [], {}
    anchors = {"cases": mdl.anchor_cases, "deaths": mdl.anchor_deaths}
    series = {"cases": C, "deaths": D}
    for metric in ("cases", "deaths"):
        X = series[metric]
        cum = []
        running = [anchors[metric]] * N_PATHS
        for h in range(4):
            running = [running[i] + X[h][i] for i in range(N_PATHS)]
            cum.append(list(running))
        newq, cumq = [], []
        for h in range(4):
            sn = sorted(X[h]); sc = sorted(cum[h])
            qn = [max(0, int(round(quantile(sn, p)))) for _, p in QNAMES]
            qc = [max(0, int(round(quantile(sc, p)))) for _, p in QNAMES]
            newq.append(qn); cumq.append(qc)
        # exact identity at +1, then enforce monotone non-decreasing cumulative
        cumq[0] = [anchors[metric] + q for q in newq[0]]
        for h in range(1, 4):
            cumq[h] = [max(cumq[h][k], cumq[h - 1][k], anchors[metric])
                       for k in range(len(QNAMES))]
        for h in range(4):
            newq[h] = sorted(newq[h])
            cumq[h] = sorted(cumq[h])
        diag[metric] = {
            "new_log_sd": [log_sd(X[h]) for h in range(4)],
            "new_mean": [sum(X[h]) / N_PATHS for h in range(4)],
            "new_median": [statistics.median(X[h]) for h in range(4)],
        }
        for h in range(4):
            hz = mdl.hz[h]
            for typ, q in (("new", newq[h]), ("cumulative", cumq[h])):
                rows.append([frame["forecast_date"], frame["anchor_date"],
                             hz["days_from_anchor"], "DRC", metric, typ,
                             hz["h"], hz["date"]] + q)

    order = {("cases", "new"): 0, ("cases", "cumulative"): 1,
             ("deaths", "new"): 2, ("deaths", "cumulative"): 3}
    rows.sort(key=lambda r: (order[(r[4], r[5])], r[6]))
    header = ["forecast_date", "anchor_date", "days_from_anchor", "country",
              "metric", "type", "horizon", "horizon_date"] + [k for k, _ in QNAMES]
    with open(OUTCSV, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)

    out = {
        "scalars": {"rate_scale": rate_scale, "noise_scale": noise_scale,
                    "noise_scale_residual": resid_scale,
                    "noise_scale_bounds": [ns_lo, ns_hi],
                    "kappa_scale": kappa_scale, "dnoise_scale": dnoise_scale,
                    "implied_sigma_rate": SIGMA_RATE_BASE * rate_scale,
                    "implied_sigma_noise": SIGMA_NOISE_BASE * noise_scale,
                    "implied_sigma_death_noise": SIGMA_DNOISE_BASE * dnoise_scale,
                    "implied_kappa_sd_common": mdl.kappa_sd_common * kappa_scale,
                    "implied_kappa_sd_walk": mdl.kappa_sd_walk * kappa_scale,
                    "case_fit_loss": bestloss, "deaths_fit_loss": bestkloss},
        "width_targets": tg,
        "achieved_log_sd": {m: diag[m]["new_log_sd"] for m in diag},
        "central": {
            "lambda0": mdl.lam0, "halfweek_calibration": mdl.cal,
            "carried_rate": mdl.p["CARRIED_RATE"], "level": mdl.p["LEVEL"],
            "sigma_level": mdl.p["SIGMA_LEVEL"],
            "model_days": mdl.model_days, "block_days": mdl.days,
            "dow_raw": mdl.dow_raw, "dow_used": mdl.dow,
            "level_raw": mdl.p["LEVEL_RAW"],
            "level_conditional_adjust": mdl.p["LEVEL_ADJUST"],
            "central_cases_modelled": mdl.central_cases_model,
            "central_weekly_equivalent": mdl.central_weekly,
            "central_deaths_modelled": mdl.central_deaths_model,
            "observed_day1_cases": mdl.obs_c, "observed_day1_deaths": mdl.obs_d,
            "central_cases_total": [mdl.central_cases_model[0] + mdl.obs_c] +
                                   mdl.central_cases_model[1:],
            "central_deaths_total": [mdl.central_deaths_model[0] + mdl.obs_d] +
                                    mdl.central_deaths_model[1:],
            "kappa": mdl.p["KAPPA"], "kappa_rule": frame["kappa"]["selected_rule"],
            "community_share": mdl.community_share,
            "lag_w_current": mdl.lag_w_cur, "lag_w_prev": mdl.lag_w_prev,
            "kappa_sd_common_base": mdl.kappa_sd_common,
            "kappa_sd_walk_base": mdl.kappa_sd_walk,
            "shares": {"ituri": mdl.share_ituri, "north_kivu": mdl.share_nk,
                       "haut_uele": mdl.share_hu},
        },
        "recentre": radj,
        "diag": diag,
        "n_paths": N_PATHS, "seed": SEED,
    }
    json.dump(out, open(OUTSIM, "w"), indent=1, default=str)
    print("wrote", OUTCSV)
    print("scalars", out["scalars"])
    print("targets cases", [round(x, 4) for x in tc])
    print("achieved cases", [round(x, 4) for x in diag["cases"]["new_log_sd"]])
    print("targets deaths", [round(x, 4) for x in td])
    print("achieved deaths", [round(x, 4) for x in diag["deaths"]["new_log_sd"]])
    print("central cases (modelled)", [round(x, 1) for x in mdl.central_cases_model])
    print("central weekly-equiv    ", [round(x, 1) for x in mdl.central_weekly])
    print("central deaths(modelled)", [round(x, 1) for x in mdl.central_deaths_model])
    print("recentre", radj)
    for r in rows:
        print(r[4], r[5], r[6], r[7], "median", r[8 + 9], "| lo90", r[8], "hi90", r[-1])
    return out


if __name__ == "__main__":
    main()
