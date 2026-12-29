#!/usr/bin/env python3 -I
"""
Model + simulation for the 2026-12-29 DRC reported-numbers forecast.

Reads reasoning/code/2026-12-29_numbers-forecast-full_frame.json and
          reasoning/code/2026-12-29_numbers-forecast-full_postanchor.json
(both built from the repository data only) and writes

    forecasts/numbers/2026-12-29_full.csv
    reasoning/code/2026-12-29_numbers-forecast-full_sim.json

Every judgement is a named constant in the PARAMETERS block below; nothing in
the published CSV is typed by hand.
"""
import csv, json, math, os, random, statistics, datetime

ROOT   = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME  = os.path.join(ROOT, "reasoning/code/2026-12-29_numbers-forecast-full_frame.json")
PAREG  = os.path.join(ROOT, "reasoning/code/2026-12-29_numbers-forecast-full_postanchor.json")
OUTCSV = os.path.join(ROOT, "forecasts/numbers/2026-12-29_full.csv")
OUTSIM = os.path.join(ROOT, "reasoning/code/2026-12-29_numbers-forecast-full_sim.json")

# ================================================================= PARAMETERS
N_PATHS = 400_000
SEED    = 20261229

# --- trend ------------------------------------------------------------------
DAMP_PHI      = 0.90      # r <- r * phi^(d/7) after a block of d days
DOW_SHRINK    = 0.50      # shrinkage of the day-of-week correction toward 1

# --- dispersion (bases; the four scalars below are SOLVED, not chosen) ------
SIGMA_RATE_BASE   = 0.040
SIGMA_NOISE_BASE  = 0.085
SIGMA_DNOISE_BASE = 0.085
RATE_SCALE_GRID   = [x / 200 for x in range(0, 601)]
KAPPA_SCALE_GRID  = [x / 400 for x in range(0, 1201)]
DNOISE_SCALE_GRID = [x / 200 for x in range(0, 601)]
NOISE_SCALE_GRID  = [x / 200 for x in range(0, 601)]
NOISE_SCALE_FROM_RESIDUAL  = True
NOISE_SCALE_FLOOR_FRACTION = 0.40
NOISE_SCALE_CEIL_FRACTION  = 2.00
# kappa is genuinely uncertain one block ahead: the selected rule's own
# walk-forward rms is the scale "1.0".  Left free, the two-scalar death solve
# drives its contribution to zero and lets an independent per-block noise carry
# everything, which would remove the correlation deaths inherit across horizons.
# It is therefore floored.  At 0.40 (the fraction used for the case process
# noise) the deaths +1 fan comes out 8.3 % below its target, because two of the
# nine days of the +1 block are already reported; at 0.25 the kappa walk
# survives at a quarter of its measured one-block-ahead scale and every deaths
# horizon lands within 6 % of its target.  0.00 and 0.40 are priced in the
# sensitivity table.
KAPPA_SCALE_FLOOR = 0.25

# --- deaths -----------------------------------------------------------------
SAME_BLOCK_CENTRE_FRACTION = 0.40   # treatment-centre deaths landing in-block

# --- the two reporting days after the anchor, already published -------------
# 26 and 27 December 2026 (INSP SitReps N°226 and N°227).  The CSV carries both
# rows with blank confirmed columns; both are recovered in-repo (spread summary
# national sentences, cross-checked against the metadata grid parse for 27 Dec
# and against the provincial lines).  Used as DATA, not forecast.
USE_OBSERVED_DAYS = True

# --- the 26 December reconciliation lump ------------------------------------
# On 26 December the national cumulative rose by 81 cases and 48 deaths while
# the sitrep's own "past 24 hours" line reported 47 and 34: a +34 / +14
# retrospective addition, located in North Kivu (its provincial cumulative rose
# 70 against 37 notified, and 43 against 29).  Across the 135 reporting days on
# which both numbers exist, only 13 diverge at all and only one other by as much
# as 10, so this lump is exceptional and is NOT treated as current-day pace.
#   - it stays inside the OBSERVED contribution to +1 (the series did move)
#   - it is stripped out of the post-anchor pace signal below
STRIP_LUMP_FROM_PACE_SIGNAL = True

# --- post-anchor pace adjustment (walk-forward regression, per horizon) -----
# ..._postanchor.py regresses, walk-forward over the Friday-ending blocks,
#   y_h = ln(target_h / EWMA_pred_h)  on  x = ln(first-2-days pace / block pace)
# at h = 1..4, with the first two days EXCLUDED from the h=1 target so that no
# mechanical 2/7 overlap enters the slope.  The fitted slope is shrunk by
# w = b^2/(b^2+se^2) before use.  APPLY_POST_ANCHOR = False prices "ignore the
# two observed days for the level" (§11).
APPLY_POST_ANCHOR = True
POST_ANCHOR_X_SOURCE = "stated_new"      # or "cumulative" (sensitivity)
POST_ANCHOR_EXTRA_SHRINK = 1.00          # further hedge on top of w (1 = none)
# The same regression run on the DEATHS blocks finds the signal at h = 1 only
# (shrunken slopes 0.188 / 0.027 / -0.009 / 0.008 against 0.280 / 0.147 / 0.126 /
# 0.114 for cases).  Carrying the CASE adjustment into deaths through kappa would
# impose on deaths a persistence the deaths data reject, so the deaths leg is
# multiplied by its own factor / the case factor.  The mechanism is in the
# series: 63.8 % of confirmed deaths are community deaths confirmed by
# post-mortem swab, a pipeline largely separate from living-case notification.
DEATHS_USE_OWN_POST_ANCHOR = True

# --- deaths lag: the week before the first MODELLED day --------------------
# The modelled part of +1 starts 28 Dec; the seven days before it are 21-27 Dec.
# Use the notified (lump-free) total for that week, consistent with the pace
# treatment above.
PREV_WEEK_USE_LUMP_FREE = True

# --- holidays in the central path -------------------------------------------
# New Year's Day (1 Jan) falls inside the +1 modelled week (day 5 of 7),
# Martyrs' Day (4 Jan) on the first day of +2, Lumumba Day (17 Jan) on the last
# day of +3.  Christmas Day 2026 printed 55 confirmations against the 19-25 Dec
# daily mean of 62.1 (0.89x) and Boxing Day 47 notified (0.76x) - a mild dip
# that the post-anchor adjustment above already takes into the level.  The
# published median is therefore not moved again for the year end; the residual
# possibility lives in A10's left tail.
HOLIDAY_CENTRAL = (1.0, 1.0, 1.0, 1.0)

# --- re-centring ------------------------------------------------------------
RECENTRE_TO_CENTRAL_PATH = True

# --- named reporting artefacts ---------------------------------------------
# A1  transient suppression that is never given back            (per block)
A1_P      = 0.33
A1_RANGE  = (0.84, 0.98)
# A2  additive backlog / harmonisation lump                     (per block)
#     RAISED: the 26 Dec lump is the largest of the outbreak on this measure;
#     North Kivu carried 30 samples in progress and 57-76 postponed burial
#     alerts on 27 Dec with 36 bodies held at the Beni morgue; and Ebola was
#     confirmed on Kisanga island (Kisangani, Tshopo) on 26 Dec after more than
#     30 community deaths with NO case count yet published.
A2_P      = (0.14, 0.16, 0.12, 0.10)
A2_RANGE  = (20, 120)
A2_CFR    = (0.35, 0.80)   # deaths per case inside a lump (the 26 Dec one: 0.41)
# A3  persistent DETECTION catch-up (ratchet)                   (per block)
A3_P      = 0.08
A3_RANGE  = (1.03, 1.14)
# A4  persistent ASCERTAINMENT catch-up (ratchet)               (per block)
#     LOWERED: the suspected-in-isolation pool and the validated-alert count
#     are both falling (1 058 -> 891/wk excl. the 26 Dec outlier; 585 -> 466 ->
#     361 validated suspects on 24/26/27 Dec).
A4_P      = 0.05
A4_RANGE  = (1.03, 1.12)
# A5  reporting-calendar slippage across a block boundary       (per block)
A5_P      = (0.10, 0.08, 0.08, 0.08)
# A6  Ituri suppression, acting through Ituri's share           (persistent)
A6_P          = 0.55
A6_RANGE      = (0.86, 1.00)
A6_CONTINUE   = (0.55, 0.30)
# A7  Haut-Uele suppression, through its share                  (persistent)
A7_P      = 0.55
A7_RANGE  = (0.80, 1.00)
# A8  control degradation -> MORE reported cases, 1-2 generations later
#     RAISED: national contact follow-up fell to 71.2% on 27 Dec (North Kivu
#     65.4%, Mutwanga 30.4%, Beni 60.1% with 1 107 contacts never seen) on an
#     influx of 1 137 new contacts; 26 of 75 rings opened; a decontamination
#     strike at Oicha; North Kivu first-sample positivity 16% -> 19.2% -> 21%;
#     and vaccination stopped in Haut-Uele (budget overrun), closed in Ituri
#     since 24 Dec at 79.5% of target, with 130 of 14 500 doses left in NK.
A8_P      = 0.40
A8_RANGE  = (1.03, 1.20)
A8_EXP    = (0.0, 1.0, 1.5, 1.9)
# A9  geographic frontier re-opening, additive, +2..+4
A9_P      = 0.14
A9_RANGE  = (5, 40)
# A10 year-end holiday reporting slowdown                       (per block)
A10_P     = (0.22, 0.12, 0.08, 0.08)
A10_RANGE = (0.90, 1.00)
# A11 organised 'ville morte' shutdown / strike, through North Kivu's share
A11_P     = 0.20
A11_RANGE = (0.94, 1.00)

# --- width targets ----------------------------------------------------------
WIDTH_RECENT_WEIGHT = 0.50
WIDTH_MIN_STEP      = 0.025

SHARE_HAUTUELE_FALLBACK = 1.0 / 435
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
    s = sorted(vals)
    a, b = quantile(s, 0.05), quantile(s, 0.95)
    if a <= 0:
        return None
    return (math.log(b) - math.log(a)) / (2 * 1.6448536)


def post_anchor_factors(frame, apply_it, x_source, extra_shrink, deaths_own):
    """Per-horizon multiplicative level factors from the walk-forward regression,
    for cases and (separately measured) for deaths."""
    if not apply_it:
        return [1.0] * 4, [1.0] * 4, {"applied": False}
    reg = json.load(open(PAREG))
    det = {}
    out = {}
    for metric in ("cases", "deaths"):
        pn = frame["post_anchor_now"][metric]
        x = pn["x_stated_new"] if x_source == "stated_new" else pn["x_cumulative"]
        fac, rows = [], []
        for h in range(1, 5):
            r = reg[metric][str(h)]
            w = r["shrink_weight"] * extra_shrink
            f = math.exp(w * r["slope"] * x)
            fac.append(f)
            rows.append({"h": h, "slope": r["slope"], "se": r["se_slope"],
                         "n": r["n"], "r2": r["r2"], "shrink_w": r["shrink_weight"],
                         "effective_slope": w * r["slope"], "factor": f})
        out[metric] = fac
        det[metric] = {"x": x, "rows": rows}
    if deaths_own:
        ratio = [out["deaths"][h] / out["cases"][h] for h in range(4)]
    else:
        ratio = [1.0] * 4
    det["deaths_over_cases_ratio"] = ratio
    det["applied"] = True
    det["x_source"] = x_source
    det["extra_shrink"] = extra_shrink
    det["deaths_use_own"] = deaths_own
    return out["cases"], ratio, det


class Model:
    def __init__(self, frame, **over):
        self.f = frame
        pa_fac, pa_dratio, pa_det = post_anchor_factors(
            frame,
            over.pop("APPLY_POST_ANCHOR", APPLY_POST_ANCHOR),
            over.pop("POST_ANCHOR_X_SOURCE", POST_ANCHOR_X_SOURCE),
            over.pop("POST_ANCHOR_EXTRA_SHRINK", POST_ANCHOR_EXTRA_SHRINK),
            over.pop("DEATHS_USE_OWN_POST_ANCHOR", DEATHS_USE_OWN_POST_ANCHOR))
        self.pa_detail = pa_det
        self.p = dict(
            DAMP_PHI=DAMP_PHI, DOW_SHRINK=DOW_SHRINK,
            SIGMA_RATE_BASE=SIGMA_RATE_BASE, SIGMA_NOISE_BASE=SIGMA_NOISE_BASE,
            SAME_BLOCK_CENTRE_FRACTION=SAME_BLOCK_CENTRE_FRACTION,
            USE_OBSERVED_DAYS=USE_OBSERVED_DAYS,
            STRIP_LUMP_FROM_PACE_SIGNAL=STRIP_LUMP_FROM_PACE_SIGNAL,
            PREV_WEEK_USE_LUMP_FREE=PREV_WEEK_USE_LUMP_FREE,
            RECENTRE=RECENTRE_TO_CENTRAL_PATH, HOLIDAY_CENTRAL=HOLIDAY_CENTRAL,
            POST_ANCHOR=tuple(pa_fac), POST_ANCHOR_DRATIO=tuple(pa_dratio),
            A1_P=A1_P, A1_RANGE=A1_RANGE, A2_P=A2_P, A2_RANGE=A2_RANGE,
            A2_CFR=A2_CFR, A3_P=A3_P, A3_RANGE=A3_RANGE, A4_P=A4_P,
            A4_RANGE=A4_RANGE, A5_P=A5_P, A6_P=A6_P, A6_RANGE=A6_RANGE,
            A6_CONTINUE=A6_CONTINUE, A7_P=A7_P, A7_RANGE=A7_RANGE,
            A8_P=A8_P, A8_RANGE=A8_RANGE, A8_EXP=A8_EXP, A9_P=A9_P,
            A9_RANGE=A9_RANGE, A10_P=A10_P, A10_RANGE=A10_RANGE,
            A11_P=A11_P, A11_RANGE=A11_RANGE,
            KAPPA=frame["kappa"]["KAPPA"],
            LEVEL=frame["level"]["level_raw"],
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

        ck = f["observed_after_anchor"]["checks"]
        self.obs_c = ck["observed_cases_2d"] if p["USE_OBSERVED_DAYS"] else 0
        self.obs_d = ck["observed_deaths_2d"] if p["USE_OBSERVED_DAYS"] else 0
        self.obs_days = 2 if p["USE_OBSERVED_DAYS"] else 0
        self.lump_c = ck["lump_cases_26dec"]
        self.lump_d = ck["lump_deaths_26dec"]

        self.days = [h["block_days"] for h in self.hz]
        self.model_days = list(self.days)
        self.model_days[0] -= self.obs_days

        # day-of-week factor for each modelled block
        fac = f["dow"]["factors_sun_first"]
        start1 = (datetime.date.fromisoformat(f["horizons"][0]["block_start"])
                  + datetime.timedelta(days=self.obs_days))
        end1 = datetime.date.fromisoformat(f["horizons"][0]["date"])
        tot, n = 0.0, 0
        cur = start1
        while cur <= end1:
            tot += fac[(cur.weekday() + 1) % 7]
            n += 1
            cur += datetime.timedelta(days=1)
        raw = tot / n
        self.dow = [1.0 + (raw - 1.0) * p["DOW_SHRINK"], 1.0, 1.0, 1.0]
        self.dow_raw = raw

        # deaths lag weights, derived from the community-death share
        shares = [w["share"] for w in f["community_share"]["weeks"]
                  if w["share"] is not None and w["days_parsed"] >= 5]
        self.community_share = shares[0]
        self.lag_w_cur = (self.community_share +
                          (1 - self.community_share) * p["SAME_BLOCK_CENTRE_FRACTION"])
        self.lag_w_prev = 1.0 - self.lag_w_cur

        # the seven days immediately before the first MODELLED day (21-27 Dec)
        inc = {r["date"]: r for r in f["daily_increments_recent"]}
        tot7 = sum(inc["2026-12-%02d" % d]["cases"] for d in range(21, 28))
        self.prev_week_cases = tot7 - (self.lump_c if p["PREV_WEEK_USE_LUMP_FREE"] else 0)

        # kappa dispersion bases
        kb = f["kappa"]["blocks_newest_first"]
        self.kappa_sd_common = f["kappa"]["backtest"][f["kappa"]["selected_rule"]]["rms"]
        ch = [math.log(kb[i] / kb[i + 1]) for i in range(min(11, len(kb) - 1))]
        self.kappa_sd_walk = statistics.pstdev(ch)

        sh = f.get("provincial", {}).get("anchor_week_shares", {})
        self.share_ituri = sh.get("Ituri", 0.306)
        self.share_nk = sh.get("North Kivu", 0.684)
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
            blk = integral * self.dow[h] * p["HOLIDAY_CENTRAL"][h] * p["POST_ANCHOR"][h]
            self.central_cases_model.append(blk)
            self.central_weekly.append(blk * 7.0 / d)
            lam = lam * math.exp(rr * d / 7.0)
            rr = rr * (p["DAMP_PHI"] ** (d / 7.0))
        self.lam0, self.cal = p["LEVEL"] / cal, cal

        prev_weekly = self.prev_week_cases
        self.central_deaths_model = []
        for h in range(4):
            wk = self.lag_w_cur * self.central_weekly[h] + self.lag_w_prev * prev_weekly
            self.central_deaths_model.append(
                p["KAPPA"] * wk * self.model_days[h] / 7.0 * p["POST_ANCHOR_DRATIO"][h])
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

            prev_weekly = self.prev_week_cases
            carry_c = carry_d = 0.0
            rr = r
            for h in range(4):
                d = self.model_days[h]
                integral = lam * (math.exp(rr * d / 7.0) - 1.0) / rr if rr \
                           else lam * d / 7.0
                core = integral * self.dow[h] * p["HOLIDAY_CENTRAL"][h] * p["POST_ANCHOR"][h]

                if sig_noise:
                    core *= math.exp(gauss(0, sig_noise * math.sqrt(d / 7.0)))
                if rnd.random() < p["A1_P"]:
                    core *= uni(*p["A1_RANGE"])
                if a6_on and (h == 0 or rnd.random() <
                              (p["A6_CONTINUE"][0] if h == 1 else p["A6_CONTINUE"][1])):
                    core *= (1 - self.share_ituri) + self.share_ituri * a6_mul
                if a7_on:
                    core *= (1 - self.share_hu) + self.share_hu * a7_mul
                if rnd.random() < p["A11_P"]:
                    core *= (1 - self.share_nk) + self.share_nk * uni(*p["A11_RANGE"])
                if rnd.random() < p["A10_P"][h]:
                    core *= uni(*p["A10_RANGE"])
                if rnd.random() < p["A3_P"]:
                    ratchet *= uni(*p["A3_RANGE"])
                if rnd.random() < p["A4_P"]:
                    ratchet *= uni(*p["A4_RANGE"])
                core *= ratchet
                if a8_on and p["A8_EXP"][h] > 0:
                    core *= a8_mul ** p["A8_EXP"][h]
                if a9_on and h >= 1:
                    core += a9_add * d / 7.0

                # ---- deaths from the CORE block (the lump is handled apart, so
                #      that a backlog lump is not counted twice on the death side)
                weekly = core * 7.0 / d
                wk = self.lag_w_cur * weekly + self.lag_w_prev * prev_weekly
                dd = kap * wk * d / 7.0 * p["POST_ANCHOR_DRATIO"][h]
                if sig_dnoise:
                    dd *= math.exp(gauss(0, sig_dnoise * math.sqrt(d / 7.0)))
                prev_weekly = weekly

                # ---- A2 additive backlog lump, cases and its own deaths leg
                blk = core
                if rnd.random() < p["A2_P"][h]:
                    lump = uni(*p["A2_RANGE"])
                    blk += lump
                    dd += lump * uni(*p["A2_CFR"])

                # ---- A5 calendar slippage across the block boundary
                blk += carry_c
                dd += carry_d
                carry_c = carry_d = 0.0
                if rnd.random() < p["A5_P"][h]:
                    sc_ = blk / max(d, 1)
                    sd_ = dd / max(d, 1)
                    blk -= sc_; carry_c = sc_
                    dd -= sd_;  carry_d = sd_

                C[h][i] = blk
                D[h][i] = dd

                lam = lam * math.exp(rr * d / 7.0)
                rr = rr * (p["DAMP_PHI"] ** (d / 7.0))
                if sig_k_walk:
                    kap *= math.exp(gauss(0, sig_k_walk))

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

        for i in range(n_paths):
            C[0][i] += self.obs_c
            D[0][i] += self.obs_d
        return C, D, {"recentre_cases": adj_c, "recentre_deaths": adj_d}


def width_targets(frame):
    s = frame["scored_record"]["summary"]
    out = {}
    for m in ("cases", "deaths"):
        prev, row = None, []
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

    resid_scale = (frame["level"]["resid_sd"] / SIGMA_NOISE_BASE
                   if NOISE_SCALE_FROM_RESIDUAL else 1.0)
    ns_lo = NOISE_SCALE_FLOOR_FRACTION * resid_scale
    ns_hi = NOISE_SCALE_CEIL_FRACTION * resid_scale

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

    kp = {}
    for tag, (ks, ds) in {"base": (0.0, 0.0), "kap": (1.0, 0.0),
                          "dn": (0.0, 1.0)}.items():
        _, Dd, _ = mdl.simulate(PROBE, SEED + 12, rate_scale, noise_scale, ks, ds)
        kp[tag] = [log_sd(Dd[h]) ** 2 for h in range(4)]
    dv0 = kp["base"]
    dvk = [kp["kap"][h] - dv0[h] for h in range(4)]
    dvn = [kp["dn"][h] - dv0[h] for h in range(4)]
    bestk, bestkloss = None, 1e18
    for ks in [x for x in KAPPA_SCALE_GRID if x >= KAPPA_SCALE_FLOOR - 1e-9]:
        for ds in DNOISE_SCALE_GRID:
            pr = [math.sqrt(max(dv0[h] + dvk[h] * ks * ks + dvn[h] * ds * ds, 1e-12))
                  for h in range(4)]
            loss = sum((pr[h] / td[h] - 1) ** 2 for h in range(4))
            if loss < bestkloss:
                bestkloss, bestk = loss, (ks, ds)
    kappa_scale, dnoise_scale = bestk

    C, D, radj = mdl.simulate(N_PATHS, SEED, rate_scale, noise_scale,
                              kappa_scale, dnoise_scale)

    rows, diag = [], {}
    anchors = {"cases": mdl.anchor_cases, "deaths": mdl.anchor_deaths}
    series = {"cases": C, "deaths": D}
    for metric in ("cases", "deaths"):
        X = series[metric]
        cum, running = [], [anchors[metric]] * N_PATHS
        for h in range(4):
            running = [running[i] + X[h][i] for i in range(N_PATHS)]
            cum.append(list(running))
        newq, cumq = [], []
        for h in range(4):
            sn, sc = sorted(X[h]), sorted(cum[h])
            newq.append([max(0, int(round(quantile(sn, p)))) for _, p in QNAMES])
            cumq.append([max(0, int(round(quantile(sc, p)))) for _, p in QNAMES])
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
            "new_median": [statistics.median(X[h]) for h in range(4)]}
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
                    "kappa_scale_floor": KAPPA_SCALE_FLOOR,
                    "case_fit_loss": bestloss, "deaths_fit_loss": bestkloss},
        "width_targets": tg,
        "achieved_log_sd": {m: diag[m]["new_log_sd"] for m in diag},
        "central": {
            "lambda0": mdl.lam0, "halfweek_calibration": mdl.cal,
            "carried_rate": mdl.p["CARRIED_RATE"], "level": mdl.p["LEVEL"],
            "sigma_level": mdl.p["SIGMA_LEVEL"],
            "post_anchor_factors": list(mdl.p["POST_ANCHOR"]),
            "post_anchor_deaths_ratio": list(mdl.p["POST_ANCHOR_DRATIO"]),
            "post_anchor_detail": mdl.pa_detail,
            "model_days": mdl.model_days, "block_days": mdl.days,
            "dow_raw": mdl.dow_raw, "dow_used": mdl.dow,
            "central_cases_modelled": mdl.central_cases_model,
            "central_weekly_equivalent": mdl.central_weekly,
            "central_deaths_modelled": mdl.central_deaths_model,
            "observed_cases_2d": mdl.obs_c, "observed_deaths_2d": mdl.obs_d,
            "lump_cases": mdl.lump_c, "lump_deaths": mdl.lump_d,
            "prev_week_cases_for_lag": mdl.prev_week_cases,
            "central_cases_total": [mdl.central_cases_model[0] + mdl.obs_c]
                                   + mdl.central_cases_model[1:],
            "central_deaths_total": [mdl.central_deaths_model[0] + mdl.obs_d]
                                    + mdl.central_deaths_model[1:],
            "kappa": mdl.p["KAPPA"], "kappa_rule": frame["kappa"]["selected_rule"],
            "community_share": mdl.community_share,
            "lag_w_current": mdl.lag_w_cur, "lag_w_prev": mdl.lag_w_prev,
            "kappa_sd_common_base": mdl.kappa_sd_common,
            "kappa_sd_walk_base": mdl.kappa_sd_walk,
            "shares": {"ituri": mdl.share_ituri, "north_kivu": mdl.share_nk,
                       "haut_uele": mdl.share_hu}},
        "recentre": radj, "diag": diag, "n_paths": N_PATHS, "seed": SEED}
    json.dump(out, open(OUTSIM, "w"), indent=1, default=str)
    print("wrote", OUTCSV)
    print("post-anchor factors", [round(x, 5) for x in mdl.p["POST_ANCHOR"]])
    print("post-anchor deaths/cases ratio",
          [round(x, 5) for x in mdl.p["POST_ANCHOR_DRATIO"]])
    print("scalars", {k: round(v, 5) if isinstance(v, float) else v
                      for k, v in out["scalars"].items()})
    print("targets cases ", [round(x, 4) for x in tc])
    print("achieved cases", [round(x, 4) for x in diag["cases"]["new_log_sd"]])
    print("targets deaths ", [round(x, 4) for x in td])
    print("achieved deaths", [round(x, 4) for x in diag["deaths"]["new_log_sd"]])
    print("central cases (modelled)", [round(x, 1) for x in mdl.central_cases_model])
    print("central weekly-equiv    ", [round(x, 1) for x in mdl.central_weekly])
    print("central deaths(modelled)", [round(x, 1) for x in mdl.central_deaths_model])
    print("observed 2d", mdl.obs_c, mdl.obs_d, "prev week for lag", mdl.prev_week_cases)
    print("recentre", radj)
    for r in rows:
        print(r[4], r[5], r[6], r[7], "median", r[8 + 9], "| lo90", r[8], "hi90", r[-1])
    return out


if __name__ == "__main__":
    main()
