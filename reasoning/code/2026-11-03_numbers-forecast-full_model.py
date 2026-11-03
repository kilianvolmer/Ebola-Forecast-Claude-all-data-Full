#!/usr/bin/env python3
"""
2026-11-03 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 2: MODEL + CSV.

ONE joint predictive distribution over the four blocks; the CSV reports its marginal
quantiles.  Model family unchanged from the 2026-10-13 / -10-20 / -10-27 rounds: a
damped-rate sub-epidemic MIXTURE over five provincial components of *reported confirmed
cases*, a short-lag case->death coupling, and named reporting artefacts.  Every judgement
call is a named constant with a documented in-repo basis; no forecast value is typed in.

Method references (methods only; no outbreak number is taken from them):
 * Chowell, Tariq & Hyman, BMC Medicine 2019;17:164 -- sub-epidemic wave framework.
 * Roosa, Tariq, Yan, Hyman & Chowell, J R Soc Interface 2020;17:20200447 -- damped
   (rather than saturating) growth rates for short-term DRC Ebola forecasts.
 * Worden, Wannier, Hoff et al., PLoS Negl Trop Dis 2019;13(8):e0007512 -- Monte-Carlo
   percentile predictive intervals for reported Ebola counts.

Inputs : reasoning/code/2026-11-03_numbers-forecast-full_frame.json
         reasoning/code/2026-11-03_numbers-forecast-full_kappacheck.json
Outputs: forecasts/numbers/2026-11-03_full.csv
         reasoning/code/2026-11-03_numbers-forecast-full_sim.json
"""
import json, math, os, csv
import datetime as dt
import numpy as np

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-11-03_numbers-forecast-full_frame.json")
KCHK  = os.path.join(ROOT, "reasoning/code/2026-11-03_numbers-forecast-full_kappacheck.json")
SIM   = os.path.join(ROOT, "reasoning/code/2026-11-03_numbers-forecast-full_sim.json")
CSVO  = os.path.join(ROOT, "forecasts/numbers/2026-11-03_full.csv")

F = json.load(open(FRAME))
K = json.load(open(KCHK))
ANCHOR_DATE  = F["anchor"]["date"]
ANCHOR_CASES = F["anchor"]["cases"]
ANCHOR_DEATH = F["anchor"]["deaths"]
HZ           = F["horizons"]
BLOCK_DAYS   = [h["block_days"] for h in HZ]              # [8, 7, 7, 7] this round

# ==================================================================================
# NAMED JUDGEMENT CALLS
# ==================================================================================
N_PATHS = 400_000
SEED    = 20261103

PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# --- level construction -----------------------------------------------------------
# EWMA over the FOUR fully-parsed provincial weekly blocks (weeks ending 2026-10-10,
# -10-17, -10-24, -10-31), each older block detrended forward to the anchor week at that
# component's own central rate.  Four blocks are available this round (three last round),
# which is why the weight vector has four entries.  The anchor week keeps ~half the
# weight: the +1 horizon of the previous round landed at the ~51st percentile for BOTH
# metrics (frame score_summary.prev_round_2026-10-27, mean log ratio +0.005), so the
# level construction is not the thing the record asks to change.
TREND_WEIGHTS        = (0.08, 0.15, 0.27, 0.50)   # oldest -> anchor week
SMALL_BLOCK_FLOOR    = 0.5                        # keeps log() finite for a zero block
HALFWEEK_CALIBRATION = True                       # an observed weekly TOTAL is the
                                                  # integral of the rate over the week

# --- component weekly log growth rates: a documented shrinkage of THREE estimators ----
#   (a) 2-block log slope   ln(b3/b1)/2      -- most recent, most boundary-sensitive
#   (b) 4-block OLS slope on ln(block)       -- uses the whole parsed provincial history
#   (c) alignment-free rate: first 10 vs last 11 of the 21 days to the anchor, centres
#       1.5 weeks apart; does NOT move when the weekly block boundary moves by a day.
# Last round demonstrated that a 2-block slope alone can flip sign on a one-day boundary
# shift (North Kivu read -0.03/week on Sunday-ending blocks and +0.083/week on
# Saturday-ending blocks over overlapping data), so a third estimator is added and the
# three are averaged equally before shrinkage.
RATE_BLEND_W      = (1/3, 1/3, 1/3)     # (2-block slope, 4-block OLS slope, alignment-free)
SHRINK = {
    "Ituri":      0.55,   # Ituri is now FALLING on two of the three estimators and has
                          # printed two consecutive weekly declines (279.4 -> 256.0 ->
                          # 234.4, -16% over two weeks).  Shrunk only moderately because
                          # the fall is corroborated by the alignment-free estimator, but
                          # NOT taken at face value: part of it is notification, not
                          # incidence -- the Kasenyi treatment centre transmitted no
                          # case-management data on 30 and 31 Oct because of a strike of
                          # its providers, non-payment of the September providers was
                          # still listed among the province's challenges on 30-31 Oct,
                          # and the province covered only 15 of its 28 affected health
                          # zones (53.6%) with active case search on 29, 30 and 31 Oct.
                          # Notification-driven declines can reverse.
    "North Kivu": 0.45,   # NK rises on ALL THREE estimators (+0.203 / +0.098 / +0.113)
                          # and took 45.9% of the anchor week's parsed confirmations.
                          # Shrunk below Ituri because its response system is at
                          # saturation and cannot keep converting growth into REPORTED
                          # confirmations at the same rate: treatment and transit centres
                          # at 88.0% of 410 beds on 30 Oct with 145 of 506 patients
                          # (28.7%) cared for outside them, 86 of the 99 validated
                          # suspected cases left uninvestigated nationally on 30 Oct were
                          # in NK, contact follow-up 79-82%, and the Beni laboratory
                          # signalled diagnostic-supply needs on 31 Oct.
    "Haut-Uele":  0.45,   # a ~24-29-a-week series mean-reverts; falling on two of three
                          # estimators; reporting partial (only five of seven affected
                          # health zones transmitted infection-prevention data on 31 Oct,
                          # the security pillar transmitted none, and contact follow-up
                          # was 68.9% at Boma Mangbetu and 71.1% at Wamba on 30 Oct).
    "Tshopo":     0.20,   # 15 cases in the anchor week against 4 the week before: the
                          # slope is noise.  The Kisangani laboratory was in pre-stockout
                          # on 31 Oct with equipment out of order and its power supply
                          # interrupted, which caps how many confirmations it can produce.
    "Other":      0.00,   # ZERO cases in the anchor week's parsed narrative: no slope.
}
OTHER_RATE_FLOOR  = +0.020      # the geographic frontier has not closed (Nord-Ubangi
                                # became the eighth affected province in October), so the
                                # component is not projected to extinction
RATE_SD   = {"Ituri": 0.104, "North Kivu": 0.176, "Haut-Uele": 0.215,
             "Tshopo": 0.300, "Other": 0.330}
RATE_TRUNC = (-0.55, 0.50)
PHI       = {"Ituri": 0.90, "North Kivu": 0.86, "Haut-Uele": 0.85,
             "Tshopo": 0.85, "Other": 0.85}      # geometric damping of r per week.
                                                 # NK damped slightly harder than last
                                                 # round (0.88 -> 0.86) on the saturation
                                                 # evidence above.
PHI_SD    = 0.045

SIGMA_COMMON_RATE = 0.074   # persistent national rate shock shared by all components.
                            # Trimmed ~5% from last round's 0.078: the anchor is again a
                            # Saturday, so the blocks are aligned exactly as last round's
                            # (no boundary shift this time), and the rate now rests on
                            # three estimators rather than two.
SIGMA_COMMON_LEVEL = 0.078  # spread of independent level estimators computed from the
                            # CSV alone: anchor week 503, 14-day pace 506.0, 3-block
                            # log-linear 509.5, 4-block 517.8, 6-block 516.5, 21-day pace
                            # 496.3, 8-block 473.1, 10-block 462.2 -> sd of logs 0.041,
                            # range ln(517.8/462.2) = 0.114
SIGMA_COMP_LEVEL  = {"Ituri": 0.060, "North Kivu": 0.080, "Haut-Uele": 0.150,
                     "Tshopo": 0.240, "Other": 0.340}

# --- per-block process noise (independent across blocks) --------------------------
BLOCK_NOISE_COMMON = 0.092
BLOCK_NOISE_COMP   = {"Ituri": 0.062, "North Kivu": 0.090, "Haut-Uele": 0.170,
                      "Tshopo": 0.270, "Other": 0.380}

# --- day-of-week composition of the +1 bridging block ------------------------------
# The anchor is a SATURDAY, so +1 spans 8 days, Sun 1 Nov - Sun 8 Nov, and carries TWO
# Sundays.  Sunday is much the heaviest reporting day in this series (factor 1.230 over
# the last four weeks, against 0.886 on Saturday).  The raw factor is shrunk halfway to 1
# because it rests on only 3-4 single-day observations per weekday.
DOW_ADJUST_ON     = True
DOW_ADJUST_SHRINK = 0.50

# --- named reporting artefacts (NONE is applied to the central path) ---------------
A1_P, A1_LO, A1_HI = 0.26, 0.82, 0.96    # transient reporting suppression, not given back
A2_P, A2_LO, A2_HI = 0.05, 60.0, 320.0   # additive backlog / harmonisation lump (cases)
A2_DEATH_RATIO     = 236.0 / 369.0       # the one unambiguous single-day lump in the
                                         # series, 22 Jul 2026: dC=369 / dD=236
A3_P, A3_LO, A3_HI = 0.09, 1.03, 1.15    # persistent national DETECTION catch-up.
                                         # CUT from 0.16: the evidence that motivated it
                                         # last round has REVERSED.  National samples
                                         # analysed per day went 388.3 -> 445.6 -> 494.0
                                         # -> 448.8 across the four weeks to the anchor,
                                         # i.e. DOWN in the anchor week, while positivity
                                         # held high (0.158, 0.139, 0.167, 0.166).  Fewer
                                         # tests at the same positivity is not detection
                                         # catching up.
A4_P, A4_LO, A4_HI = 0.05, 1.03, 1.15    # persistent ASCERTAINMENT catch-up.  Cut from
                                         # 0.07: mean suspected cases in isolation went
                                         # 953.3 -> 911.1 -> 1036.3 -> 1011.7, i.e. the
                                         # leading pool stopped rising in the anchor week.
A5_P               = 0.10                # reporting-calendar slippage at a block
                                         # boundary; conserves the cumulative on every
                                         # path.  Direct evidence: the CSV carries NO
                                         # confirmed-deaths value for 2026-10-30 at all,
                                         # the 31 Oct row absorbing both days.
# A6: the responder-pay dispute in ITURI, still running at the anchor.  In-repo record
# (INSP, via data/context-summaries + data/npi-summaries): the Kasenyi treatment centre
# transmitted no case-management data on 30 AND 31 Oct because of a strike of its
# providers, leaving Ituri's case-management reporting completeness at 28 of 29
# structures on 31 Oct; the non-payment of the providers for September was again listed
# among the challenges of Ituri's point-of-entry and point-of-control pillar on both
# days.  This is a NOTIFICATION artefact -- it depresses reported confirmations without
# changing transmission -- so it is a multiplier on Ituri, not a change in rate.
A6_P               = 0.55
A6_MULT_LO, A6_MULT_HI = 0.88, 1.00
A6_CONT_P          = 0.45                # carries into +2
A6_CONT_SHRINK     = 0.5
# A7 (NEW this round): laboratory supply and equipment constraint.  INSP for 31 Oct
# reports that the Beni laboratory in North Kivu signalled supply needs and that the
# Kisangani laboratory in Tshopo was in pre-stockout with two modules of its platform out
# of order and its solar power supply interrupted in the evening.  A laboratory running
# below capacity cannot produce confirmations, so this is a downward NOTIFICATION
# artefact on the two provinces named.  Kept modest: Beni is one of two laboratories
# serving NK (Butembo is the other and is not reported as constrained).
A7_P               = 0.30
A7_NK_LO, A7_NK_HI = 0.90, 1.00
A7_TS_LO, A7_TS_HI = 0.75, 1.00
A7_CONT_P          = 0.40
A7_CONT_SHRINK     = 0.5

# --- deaths -----------------------------------------------------------------------
# 175 of the anchor week's 262 confirmed deaths (66.8%) were community deaths confirmed
# by post-mortem swab, i.e. case and death notified on the same day; only the
# treatment-centre deaths lag.  The split is read off the in-repo SitRep narrative for
# 25-31 Oct (community 40, 28, 20, 18, 20, 23, 26), not chosen freely.
LAG_W_CURRENT, LAG_W_PREV = 0.80, 0.20
KAPPA_ESTIMATOR   = "published_hedge"    # chosen by the walk-forward backtest in
                                         # ..._kappacheck.py: lowest rms log error
                                         # (0.0717, tied best) and lowest mean absolute
                                         # log error (0.0564, best of nine estimators)
                                         # over 11 one-block-ahead tests
KAPPA_COMMON_SD    = 0.075
KAPPA_RW_SD        = 0.048
KAPPA_TRUNC        = (0.34, 0.70)        # comfortably contains all 16 observed blocks
                                         # (min 0.447, max 0.561)
# Assessed and NOT carried: a provincial case-mix term.  North Kivu's CUMULATIVE case
# fatality (55.9%) exceeds Ituri's (46.7%), so a rising NK share would mechanically lift
# national kappa -- but in the anchor week itself the two provinces' WEEKLY ratios were
# Ituri 128/233 = 0.549 and North Kivu 120/228 = 0.526, i.e. Ituri HIGHER.  The mix
# argument does not survive contact with the weekly data and no mix term is added.

RECENTRE_TO_CENTRAL_PATH = True

# ==================================================================================
# 1. Component rates and levels, from the frame
# ==================================================================================
pb = [b for b in F["prov_blocks"] if b["components"]]
assert len(pb) >= 4, "need four parsed provincial weekly blocks"
pb = pb[-4:]
BLOCK_ENDS  = [b["end"] for b in pb]
COMP_BLOCKS = {p: [max(b["components"][p], SMALL_BLOCK_FLOOR) for b in pb] for p in PROVS}
NAT_BLOCKS  = [b["national_block"] for b in pb]
AF          = F["alignment_free_rate"]

def ols_slope(vals):
    n = len(vals); xb = (n - 1) / 2.0
    ys = [math.log(v) for v in vals]; yb = sum(ys) / n
    sxy = sum((i - xb) * (y - yb) for i, y in enumerate(ys))
    sxx = sum((i - xb) ** 2 for i in range(n))
    return sxy / sxx

CENTRAL_R, RATE_PARTS = {}, {}
for p in PROVS:
    v = COMP_BLOCKS[p]
    slope2 = math.log(v[3] / v[1]) / 2.0
    slope4 = ols_slope(v)
    af     = AF[p]["log_per_week"]
    rhat   = RATE_BLEND_W[0] * slope2 + RATE_BLEND_W[1] * slope4 + RATE_BLEND_W[2] * af
    r      = SHRINK[p] * rhat
    if p == "Other":
        r = max(r, OTHER_RATE_FLOOR)
    CENTRAL_R[p]  = r
    RATE_PARTS[p] = {"two_block_slope": slope2, "four_block_ols_slope": slope4,
                     "alignment_free": af, "r_hat": rhat, "shrink": SHRINK[p], "r": r}

L, lam_A = {}, {}
for p in PROVS:
    r = CENTRAL_R[p]
    lv = sum(w * (math.log(v) + r * k)
             for w, v, k in zip(TREND_WEIGHTS, COMP_BLOCKS[p], (3, 2, 1, 0)))
    L[p] = math.exp(lv)
    lam_A[p] = L[p] / ((1.0 - math.exp(-r)) / r) if (HALFWEEK_CALIBRATION and abs(r) > 1e-9) else L[p]

L_TOTAL = sum(L.values())
MIX_R   = sum(L[p] * CENTRAL_R[p] for p in PROVS) / L_TOTAL

# day-of-week multiplier.  The raw factors are renormalised to mean exactly 1 over the
# seven weekdays, so a full-week block gets exactly 1.0 and only the 8-day +1 block
# (which carries a second Sunday) is moved at all.
_raw = F["dow_factor"]                                   # index 0 = Sunday
_m = sum(_raw) / 7.0
dowf = [x / _m for x in _raw]
def dow_multiplier(h):
    if not DOW_ADJUST_ON:
        return 1.0
    end = dt.date.fromisoformat(HZ[h]["date"])
    n = BLOCK_DAYS[h]
    days = [end - dt.timedelta(days=j) for j in range(n - 1, -1, -1)]
    w = sum(dowf[(d.weekday() + 1) % 7] for d in days) / n
    return 1.0 + DOW_ADJUST_SHRINK * (w - 1.0)
DOW_MULT = [dow_multiplier(h) for h in range(len(BLOCK_DAYS))]

def block_integral(lam, r, dweeks):
    return lam * dweeks if abs(r) < 1e-9 else lam * (math.exp(r * dweeks) - 1.0) / r

# deterministic central path (artefact-free, noise-free)
central, comp_central = [], []
lam = dict(lam_A); rr = dict(CENTRAL_R)
for h, bd in enumerate(BLOCK_DAYS):
    dw = bd / 7.0
    cc = {p: block_integral(lam[p], rr[p], dw) * DOW_MULT[h] for p in PROVS}
    comp_central.append(cc)
    central.append(sum(cc.values()))
    for p in PROVS:
        lam[p] *= math.exp(rr[p] * dw)
        rr[p]  *= PHI[p] ** dw

# ==================================================================================
# 2. kappa (confirmed deaths per confirmed case) -- value fixed by the backtest
# ==================================================================================
KAPPA_BASE = K["summary"][KAPPA_ESTIMATOR]["value_now"]
anchor_week_cases = F["kappa_blocks"][-1]["cases"]

# ==================================================================================
# 3. Simulation -- one joint predictive distribution
# ==================================================================================
rng = np.random.default_rng(SEED)
N, H = N_PATHS, len(BLOCK_DAYS)

eps_common = rng.normal(0.0, SIGMA_COMMON_RATE, N)     # persistent national rate shock
lev_common = rng.normal(0.0, SIGMA_COMMON_LEVEL, N)    # persistent national level shock

r_p, phi_p, lam_p = {}, {}, {}
for p in PROVS:
    r = np.clip(rng.normal(CENTRAL_R[p], RATE_SD[p], N) + eps_common, *RATE_TRUNC)
    r_p[p]   = r
    phi_p[p] = np.clip(rng.normal(PHI[p], PHI_SD, N), 0.60, 1.00)
    lvl = L[p] * np.exp(lev_common + rng.normal(0.0, SIGMA_COMP_LEVEL[p], N))
    if HALFWEEK_CALIBRATION:
        safe = np.where(np.abs(r) > 1e-9, r, 1e-9)
        cal = (1.0 - np.exp(-safe)) / safe
        lam_p[p] = lvl / np.where(cal > 1e-6, cal, 1.0)
    else:
        lam_p[p] = lvl

a3_live = np.ones(N); a4_live = np.ones(N)
a6_start = rng.random(N) < A6_P;  a6_cont = rng.random(N) < A6_CONT_P;  a6_mult = np.ones(N)
a7_start = rng.random(N) < A7_P;  a7_cont = rng.random(N) < A7_CONT_P
a7_nk = np.ones(N); a7_ts = np.ones(N)

new_cases = np.zeros((N, H))
for h in range(H):
    dw = BLOCK_DAYS[h] / 7.0
    comp_blk = {}
    for p in PROVS:
        r = r_p[p]
        safe = np.where(np.abs(r) > 1e-9, r, 1e-9)
        comp_blk[p] = lam_p[p] * (np.exp(safe * dw) - 1.0) / safe * DOW_MULT[h]
        lam_p[p] = lam_p[p] * np.exp(r * dw)
        r_p[p]   = r * (phi_p[p] ** dw)

    # --- A6: Ituri responder-pay strike, running at the anchor, +1 and +2 ---------
    if h == 0:
        a6_mult = np.where(a6_start, rng.uniform(A6_MULT_LO, A6_MULT_HI, N), 1.0)
    elif h == 1:
        a6_mult = np.where(a6_start & a6_cont, 1.0 - (1.0 - a6_mult) * A6_CONT_SHRINK, 1.0)
    else:
        a6_mult = np.ones(N)
    comp_blk["Ituri"] = comp_blk["Ituri"] * a6_mult

    # --- A7: laboratory supply/equipment constraint, North Kivu + Tshopo ----------
    if h == 0:
        a7_nk = np.where(a7_start, rng.uniform(A7_NK_LO, A7_NK_HI, N), 1.0)
        a7_ts = np.where(a7_start, rng.uniform(A7_TS_LO, A7_TS_HI, N), 1.0)
    elif h == 1:
        keep = a7_start & a7_cont
        a7_nk = np.where(keep, 1.0 - (1.0 - a7_nk) * A7_CONT_SHRINK, 1.0)
        a7_ts = np.where(keep, 1.0 - (1.0 - a7_ts) * A7_CONT_SHRINK, 1.0)
    else:
        a7_nk = np.ones(N); a7_ts = np.ones(N)
    comp_blk["North Kivu"] = comp_blk["North Kivu"] * a7_nk
    comp_blk["Tshopo"]     = comp_blk["Tshopo"] * a7_ts

    # --- per-block process noise (independent across blocks) ----------------------
    sc = math.sqrt(BLOCK_DAYS[h] / 7.0)
    nz_common = rng.normal(0.0, BLOCK_NOISE_COMMON * sc, N)
    for p in PROVS:
        sd_c = BLOCK_NOISE_COMP[p] * sc
        nz = nz_common + rng.normal(0.0, sd_c, N)
        comp_blk[p] = comp_blk[p] * np.exp(nz - 0.5 * ((BLOCK_NOISE_COMMON * sc) ** 2 + sd_c ** 2))

    # --- A3 / A4 persistent catch-ups --------------------------------------------
    a3_live = np.where(rng.random(N) < A3_P, a3_live * rng.uniform(A3_LO, A3_HI, N), a3_live)
    a4_live = np.where(rng.random(N) < A4_P, a4_live * rng.uniform(A4_LO, A4_HI, N), a4_live)

    blk = sum(comp_blk.values()) * a3_live * a4_live
    # --- A1 transient suppression -------------------------------------------------
    blk = blk * np.where(rng.random(N) < A1_P, rng.uniform(A1_LO, A1_HI, N), 1.0)
    new_cases[:, h] = blk

# --- re-centre so the simulated median reproduces the documented central path -----
recentre = np.ones(H)
if RECENTRE_TO_CENTRAL_PATH:
    for h in range(H):
        recentre[h] = central[h] / np.median(new_cases[:, h])
        new_cases[:, h] *= recentre[h]

# --- A2 additive backlog lump (a lump does not scale with the level) --------------
a2_cases = np.zeros((N, H))
for h in range(H):
    a2_cases[:, h] = np.where(rng.random(N) < A2_P, rng.uniform(A2_LO, A2_HI, N), 0.0)
new_cases += a2_cases

# ==================================================================================
# 4. Deaths, derived from the SAME case paths
# ==================================================================================
kap = KAPPA_BASE * np.exp(rng.normal(0.0, KAPPA_COMMON_SD, N))
weekly_equiv = new_cases / np.array(BLOCK_DAYS) * 7.0
prev_week = np.full(N, float(anchor_week_cases))
new_deaths = np.zeros((N, H))
kappa_path_mean = []
for h in range(H):
    kap = np.clip(kap * np.exp(rng.normal(0.0, KAPPA_RW_SD * math.sqrt(BLOCK_DAYS[h] / 7.0), N)),
                  *KAPPA_TRUNC)
    kappa_path_mean.append(float(np.mean(kap)))
    lagged = LAG_W_CURRENT * weekly_equiv[:, h] + LAG_W_PREV * prev_week
    new_deaths[:, h] = kap * lagged * (BLOCK_DAYS[h] / 7.0)
    prev_week = weekly_equiv[:, h]
new_deaths += a2_cases * A2_DEATH_RATIO

# ==================================================================================
# 5. A5 reporting-calendar slippage -- conserves the cumulative on every path
# ==================================================================================
for h in range(H - 1):
    slip = rng.random(N) < A5_P
    for arr in (new_cases, new_deaths):
        move = np.where(slip, arr[:, h] / BLOCK_DAYS[h], 0.0)
        arr[:, h] -= move
        arr[:, h + 1] += move

new_cases  = np.maximum(new_cases, 0.0)
new_deaths = np.maximum(new_deaths, 0.0)
cum_cases  = ANCHOR_CASES + np.cumsum(new_cases,  axis=1)
cum_deaths = ANCHOR_DEATH + np.cumsum(new_deaths, axis=1)

# ==================================================================================
# 6. Quantiles -> CSV
# ==================================================================================
QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

def qrow(sample):
    v = np.maximum.accumulate(np.percentile(sample, QP))
    return [int(round(x)) for x in v]

rows = []
for metric, newarr, cumarr, anchor in (("cases", new_cases, cum_cases, ANCHOR_CASES),
                                       ("deaths", new_deaths, cum_deaths, ANCHOR_DEATH)):
    for typ in ("new", "cumulative"):
        for h, hz in enumerate(HZ):
            if typ == "new":
                q = qrow(newarr[:, h])
            elif h == 0:
                q = [anchor + x for x in qrow(newarr[:, 0])]   # exact at +1, every level
            else:
                q = qrow(cumarr[:, h])
            rows.append(dict(forecast_date=F["forecast_date"], anchor_date=ANCHOR_DATE,
                             days_from_anchor=hz["days_from_anchor"], country="DRC",
                             metric=metric, type=typ, horizon=hz["horizon"],
                             horizon_date=hz["date"], **dict(zip(QL, q))))

for metric, anchor in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATH)):
    sel = sorted([r for r in rows if r["metric"] == metric and r["type"] == "cumulative"],
                 key=lambda r: r["horizon"])
    for q in QL:
        prev = anchor
        for r in sel:
            r[q] = max(r[q], prev)
            prev = r[q]

HEADER = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
          "horizon","horizon_date"] + QL
os.makedirs(os.path.dirname(CSVO), exist_ok=True)
with open(CSVO, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=HEADER)
    w.writeheader()
    for r in rows:
        w.writerow(r)

# ==================================================================================
# 7. Record everything the reasoning file needs
# ==================================================================================
weekly_equiv_central = [central[h] * 7.0 / BLOCK_DAYS[h] for h in range(H)]
dcent, prevw = [], float(anchor_week_cases)
for h in range(H):
    lg = LAG_W_CURRENT * weekly_equiv_central[h] + LAG_W_PREV * prevw
    dcent.append(KAPPA_BASE * lg * BLOCK_DAYS[h] / 7.0)
    prevw = weekly_equiv_central[h]

json.dump({
    "generated_by": "reasoning/code/2026-11-03_numbers-forecast-full_model.py",
    "seed": SEED, "n_paths": N_PATHS,
    "anchor": {"date": ANCHOR_DATE, "cases": ANCHOR_CASES, "deaths": ANCHOR_DEATH},
    "block_ends_used": BLOCK_ENDS, "block_days": BLOCK_DAYS,
    "component_blocks": COMP_BLOCKS, "national_blocks": NAT_BLOCKS,
    "rate_parts": RATE_PARTS, "central_r": CENTRAL_R, "levels": L, "L_total": L_TOTAL,
    "L_total_over_anchor_week": L_TOTAL / anchor_week_cases, "mixture_rate": MIX_R,
    "dow_multiplier": DOW_MULT,
    "central_path_new_cases": central,
    "central_component_path": comp_central,
    "central_weekly_equivalent_cases": weekly_equiv_central,
    "central_path_new_deaths": dcent,
    "kappa_estimator": KAPPA_ESTIMATOR, "kappa_base": KAPPA_BASE,
    "kappa_mean_by_block": kappa_path_mean,
    "recentring_factors": list(recentre),
    "params": {k: v for k, v in sorted(globals().items())
               if k.isupper() and isinstance(v, (int, float, str, bool, tuple, list, dict))
               and k not in ("QL", "QP", "HEADER", "PROVS", "BLOCK_DAYS", "BLOCK_ENDS",
                             "NAT_BLOCKS", "COMP_BLOCKS", "DOW_MULT", "CENTRAL_R",
                             "RATE_PARTS", "L", "L_TOTAL", "MIX_R", "KAPPA_BASE")},
    "rows": rows,
}, open(SIM, "w"), indent=1)

print("block ends used :", BLOCK_ENDS)
print("national blocks :", NAT_BLOCKS)
print("\ncomponent rates:")
print("%-12s %10s %10s %10s %10s %7s %10s" % ("prov", "2blk", "4blkOLS", "align-free",
                                              "r_hat", "shrink", "r"))
for p in PROVS:
    q = RATE_PARTS[p]
    print("%-12s %+10.4f %+10.4f %+10.4f %+10.4f %7.2f %+10.4f"
          % (p, q["two_block_slope"], q["four_block_ols_slope"], q["alignment_free"],
             q["r_hat"], q["shrink"], q["r"]))
print("\nlevels:", {p: round(L[p], 2) for p in PROVS})
print("L_total %.2f = %.2f%% of anchor week %d; mixture rate %+.5f/week"
      % (L_TOTAL, 100 * L_TOTAL / anchor_week_cases, anchor_week_cases, MIX_R))
print("dow multiplier:", [round(x, 5) for x in DOW_MULT])
print("\ncentral path new cases    :", [round(x, 1) for x in central])
print("weekly-equivalent cases   :", [round(x, 1) for x in weekly_equiv_central])
print("central path new deaths   :", [round(x, 1) for x in dcent], " kappa %.5f" % KAPPA_BASE)
print("recentring factors        :", [round(x, 4) for x in recentre])
print("\npublished rows:")
for r in rows:
    print("  %-6s %-10s %s %s  lo90 %6d lo50 %6d med %6d hi50 %6d hi90 %6d"
          % (r["metric"], r["type"], r["horizon"], r["horizon_date"],
             r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"]))
print("\nwrote", CSVO)
