#!/usr/bin/env python3
"""
2026-11-17 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 2: MODEL + CSV.

ONE joint predictive distribution over the four blocks; the CSV reports its marginal
quantiles.  Forecast target: REPORTED CONFIRMED cases and deaths in the DRC national
series (national_cumulative_confirmed_cases / _deaths).

WHAT CHANGED THIS ROUND, and why.  The 2026-10-13 .. 2026-11-10 rounds ran a damped-rate
sub-epidemic MIXTURE over five provincial components, and the 2026-11-10 round used it to
publish a central decline of -2.08%/week, on the strength of an Ituri fall that was
unanimous across three rate estimators and three consecutive weekly declines.  One week
later Ituri printed 244 against 207 (+18%) and North Kivu printed 163 against 217 (-25%);
the alignment-free provincial rates flipped sign (Ituri -0.111 -> +0.069, North Kivu
-0.080 -> -0.218); and the national block barely moved (453 -> 456).

..._ratecheck.py put the question to the series instead of to judgement, with a
walk-forward one-block-ahead and multi-block-ahead backtest of the national weekly series:

  * the lag-1 autocorrelation of the national weekly log change is -0.204 -- NEGATIVE.
    Last week's direction anti-predicts next week's.
  * pooled over h = 1..4 the best estimator of all sixteen tested is an EWMA of the last
    six blocks with lambda = 0.50 and NO TREND (rms log error 0.0970); error rises
    monotonically with the amount of trend carried (shrink 0.15 -> 0.1067, 0.30 -> 0.1216,
    0.45 -> 0.1402, 1.00 -> 0.2618), and at h = 4 full trend extrapolation is a disaster
    (0.4057 against 0.0760).
  * projecting five provincial components separately did not beat projecting the national
    block (rms 0.0761 vs 0.0785 vs 0.0610 for plain persistence, n = 3, thin).
  * every province's weekly log change keeps its sign exactly 2 times out of 4.

So the mixture is dropped as a *projection* device.  The model is now national: an EWMA
level, a rate shrunk almost to zero, and the provincial shares retained ONLY to target
the two province-specific reporting artefacts (A6 Ituri strike, A7 Tshopo laboratory).

Method references (methods only; no outbreak number is taken from them):
 * Chowell, Tariq & Hyman, BMC Medicine 2019;17:164 -- sub-epidemic wave framework.
 * Roosa, Tariq, Yan, Hyman & Chowell, J R Soc Interface 2020;17:20200447 -- damped
   (rather than saturating) growth rates for short-term DRC Ebola forecasts.
 * Worden, Wannier, Hoff et al., PLoS Negl Trop Dis 2019;13(8):e0007512 -- Monte-Carlo
   percentile predictive intervals for reported Ebola counts.

Inputs : reasoning/code/2026-11-17_numbers-forecast-full_frame.json
         reasoning/code/2026-11-17_numbers-forecast-full_ratecheck.json
         reasoning/code/2026-11-17_numbers-forecast-full_kappacheck.json
         reasoning/code/2026-11-17_numbers-forecast-full_scoreprior.json
Outputs: forecasts/numbers/2026-11-17_full.csv
         reasoning/code/2026-11-17_numbers-forecast-full_sim.json

Run: /usr/bin/python3 -I reasoning/code/2026-11-17_numbers-forecast-full_model.py
"""
import json, math, os, csv
import numpy as np

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-11-17_numbers-forecast-full_frame.json")
RCHK  = os.path.join(ROOT, "reasoning/code/2026-11-17_numbers-forecast-full_ratecheck.json")
KCHK  = os.path.join(ROOT, "reasoning/code/2026-11-17_numbers-forecast-full_kappacheck.json")
SCORE = os.path.join(ROOT, "reasoning/code/2026-11-17_numbers-forecast-full_scoreprior.json")
SIM   = os.path.join(ROOT, "reasoning/code/2026-11-17_numbers-forecast-full_sim.json")
CSVO  = os.path.join(ROOT, "forecasts/numbers/2026-11-17_full.csv")

F = json.load(open(FRAME))
R = json.load(open(RCHK))
K = json.load(open(KCHK))
S = json.load(open(SCORE))

ANCHOR_DATE  = F["anchor"]["date"]
ANCHOR_CASES = F["anchor"]["cases"]
ANCHOR_DEATH = F["anchor"]["deaths"]
HZ           = F["horizons"]
BLOCK_DAYS   = [h["block_days"] for h in HZ]          # [8, 7, 7, 7] this round
H            = len(BLOCK_DAYS)
PROVS        = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# ==================================================================================
# NAMED JUDGEMENT CALLS
# ==================================================================================
N_PATHS = 400_000
SEED    = 20261117

# ---------------------------------------------------------------------- the LEVEL
# LEVEL_BLOCKS / LEVEL_LAMBDA are the backtest winner: an EWMA of ln(weekly block) over
# the last six Saturday-ending national blocks with newest weight 0.50.  Pooled rms log
# error over h = 1..4 was 0.0970, the lowest of the sixteen estimators tested in
# ..._ratecheck.py; plain persistence (the best estimator at h = 1 alone) scored 0.1101
# pooled because it carries the whole of one block's noise into every horizon.
LEVEL_BLOCKS = 6
LEVEL_LAMBDA = 0.50

# ----------------------------------------------------------------------- the RATE
# RATE_ESTIMATORS: the national slope estimators carried in the frame.  They are averaged
# and then shrunk.  As of this anchor they run from -0.049 to +0.019 per week -- the sign
# of the national trend is not identified by this series.
RATE_ESTIMATORS = ("loglin3", "loglin4", "loglin6", "loglin8", "pace14", "pace21", "pace28")

# RATE_SHRINK = 0.15.  This is the single most consequential number in the forecast and
# it is set by the backtest, not by judgement.  In ..._ratecheck.py, pooled over
# h = 1..4, an EWMA level with r = 0 scored 0.0970; with r = 0.15 * slope4, 0.1067; with
# 0.30, 0.1216; with 0.45 (the value last round's provincial shrinkages amounted to),
# 0.1402; with the raw slope, 0.2618.  Zero is the pooled optimum, and 0.15 was the best
# NON-zero value and the best of all at h = 1 (0.1154 against 0.1163).  0.15 is carried
# rather than 0.00 so that the central path is not literally flat by construction, and
# because the laboratory denominator (below) says the direction is marginally down.
# The resulting carried rate is about -0.24%/week -- a tilt that is, honestly, noise.
RATE_SHRINK = 0.15
PHI         = 0.90          # geometric damping of the carried rate, per week.  At a rate
                            # of -0.0024/week this is cosmetic; it is kept so the model
                            # does not extrapolate even a tiny slope indefinitely.

HALFWEEK_CALIBRATION = True  # an observed weekly TOTAL is the integral of the rate over
                             # that week, not the rate at its end point.

# ------------------------------------------------- day-of-week, for the 8-day +1 block
# The anchor is a Saturday, so +1 spans EIGHT days (Sun 15 Nov -> Sun 22 Nov) and carries
# TWO Sundays, the heaviest reporting day in this series.  Factors come from the frame
# (35-day window; the 2026-11-02 calendar hole still costs one Monday and one Tuesday).
# Each factor rests on 4-5 observations, so the block multiplier is shrunk HALFWAY to 1.
DOW_SHRINK = 0.50

# ------------------------------------------------------------- dispersion components
# SIGMA_LEVEL is DERIVED, not chosen: it is the standard error of the EWMA level, equal
# to the residual sd of ln(block) about that level divided by sqrt(the EWMA's effective
# sample size).  It is a LEVEL error and therefore does not grow with horizon.
# SIGMA_COMMON_RATE (compounds with horizon) and BLOCK_NOISE (does not) are prior scales;
# the width calibration below multiplies them by two solved scalars, so only their RATIO
# is a judgement -- it is what decides how fast the fan opens.
SIGMA_COMMON_RATE = 0.100
BLOCK_NOISE       = 0.085
RATE_TRUNC        = (-0.45, 0.45)

# ------------------------------------------------------------------------ artefacts
# A1  transient reporting suppression that is NOT given back.
#     Basis: INSP 8 Nov -- strikes under way in FOUR provinces over unpaid salaries;
#     9 Nov -- September salaries unpaid in Ituri and Haut-Uele, North Kivu three months
#     in arrears, strike continuing at Viadana (Bas-Uele); 12 Nov -- three Ituri
#     crossings on strike over unpaid September and October bonuses.
A1_P, A1_LO, A1_HI = 0.30, 0.82, 0.97
# A2  additive backlog / harmonisation lump.  Sized on the ONE unambiguous lump in this
#     series, 2026-07-22 (dC = 369, dD = 236).
A2_P, A2_LO, A2_HI = 0.05, 60.0, 320.0
A2_DEATH_RATIO     = 236.0 / 369.0
# A3  persistent DETECTION catch-up.  RAISED 0.07 -> 0.10: national laboratory throughput
#     stepped up 28.7% in the anchor week, from 453.8 samples/day (week ending 7 Nov) to
#     584.2 (week ending 14 Nov).  A further step would convert into reported cases.
A3_P, A3_LO, A3_HI = 0.10, 1.03, 1.15
# A4  persistent ASCERTAINMENT catch-up.  RAISED 0.05 -> 0.10: the suspected-cases-in-
#     isolation pool (CSV column national_suspected_cases_in_isolation), flat at
#     911 -> 1036 -> 1012 -> 1015 for four weeks, jumped to 1221 in the anchor week, with
#     1676 / 1538 / 1055 / 1681 on 11-14 November against about 1000 before.
A4_P, A4_LO, A4_HI = 0.10, 1.03, 1.15
# A5  reporting-calendar slippage.  CUT 0.12 -> 0.08: unlike last round, the anchor week
#     has all seven reporting days and the INSP narrative total (456) equals the CSV
#     weekly total (456) exactly.  The 2026-11-02 hole is now 12 days behind the anchor.
A5_P = 0.08
# A6  Ituri responder-pay strike, applied to Ituri's share of the national block.
#     Basis: the providers of the Kasenyi Ebola treatment centre were on strike on 8, 9,
#     11, 12 and 13 November; a strike disrupted infection-prevention activities at
#     Tchomia on 8-11 November; four points of control of the Nia-Nia area did not work
#     (two months of arrears) on 8-9 November; on 12 November three points of control of
#     the epicentre -- Base Yedi, Pont Shari, Bavamazuwa 2 -- went on strike over unpaid
#     September and October bonuses.
A6_P, A6_CONT_P, A6_CONT2_P = 0.60, 0.50, 0.30
A6_LO, A6_HI                = 0.86, 1.00
A6_CONT_SHRINK, A6_CONT2_SHRINK = 0.70, 0.45
# A7  Kisangani laboratory constraint, applied to Tshopo's share.  CUT 0.45 -> 0.25 and
#     the continuation dropped: Tshopo printed 11 confirmations in the anchor week
#     against 2.4 the week before, so the stock-out evidently eased.  Tshopo is 2.4% of
#     the national block, so this artefact is now almost immaterial either way.
A7_P, A7_CONT_P = 0.25, 0.30
A7_LO, A7_HI    = 0.70, 1.00
A7_CONT_SHRINK  = 0.60
# A8  control degradation -> MORE reported cases, one to two generations later, so +2..+4
#     only.  Basis this round: North Kivu ring opening collapsed to 2 of 17 (11.8%) on
#     10 Nov, 12 of 31 (38.7%) on 12 Nov, 7 of 21 (33.3%) on 13 Nov and 8 of 30 (26.7%)
#     on 14 Nov, against 56-67% a week earlier, with "a marked deficit in the direct
#     provision of household decontamination kits" and 7 of 42 households of 11 Nov's
#     confirmed cases decontaminated; the ADF killed at Mabalako (44 bodies counted) and
#     attempted to set fire to the Beni Ebola treatment centre, and the Aloya massacres
#     caused suspects and contacts to be lost to follow-up; the Mabitane health centre at
#     Lolwa (Ituri) was burnt down.  AGAINST a larger A8: the national contact-follow-up
#     rate did NOT continue the 6 November collapse -- it printed 79.7, 85.5, 80.9, 82.6,
#     83.8 and 83.1% on 9-14 November, a weekly mean of 83.2% against 81.7% the week
#     before.  So A8 is held at last round's probability and size.
A8_P          = 0.25
A8_LO, A8_HI  = 1.03, 1.20
A8_EXP        = (0.0, 1.0, 1.5, 1.9)
# A9  NEW: geographic frontier re-opening, additive and small, +2..+4 only.
#     Basis: Nord-Ubangi notified its first confirmation of this window on 10 November
#     and its facilities score 16.1-37.9% on the infection-prevention scorecard, with
#     "insufficiency of communication credit for contact follow-up and active case
#     finding" (14 Nov); UNHCR notified the voluntary repatriation of 1 003 Congolese
#     refugees from Burundi into South Kivu on 12 November, "a mass return through a
#     province whose points of entry have no isolation capacity"; and INSP lists strikes,
#     payment delays and insecurity among the causes of the non-functionality of several
#     points of entry and control nationally on 11, 12 and 13 November.
A9_P, A9_LO, A9_HI = 0.15, 5.0, 35.0
A9_FROM_BLOCK      = 1                    # index 1 = horizon +2

# --------------------------------------------------------------------------- deaths
# kappa = confirmed deaths per confirmed case in the SAME Saturday-ending block.
KAPPA_ESTIMATOR = "mean4"   # CHOSEN BY THE WALK-FORWARD BACKTEST in ..._kappacheck.py:
                            # lowest rms log error (0.0728) of ten estimators over 15
                            # one-block-ahead tests, and second-lowest mean absolute log
                            # error (0.0653 against "all" at 0.0623).  The selection RULE
                            # (lowest rms) is the same rule the last three rounds used; it
                            # happens to pick a different estimator because kappa printed
                            # 0.5373 in the anchor week after 0.4857 the week before.
                            # Value now 0.5235, against "all" at 0.5077 -- a 3.1% band,
                            # which is what the deaths sensitivity in ..._sensitivity.py
                            # reports.
# Case->death lag.  A community death confirmed by post-mortem swab is notified as a case
# and as a death on the SAME day; only treatment-centre deaths lag.  The community share
# of the anchor week's 245 confirmed deaths was 146/245 = 59.6% (all seven days parsed),
# against 64.0%, 67.9% and 75.6% in the three weeks before -- a steady fall, so the
# effective lag is lengthening.  SAME_BLOCK_CENTRE_FRACTION is the share of
# treatment-centre deaths whose case was confirmed inside the same block; 0.40 reproduces
# the 0.78/0.22 split the previous round used at a community share of 0.640, so the
# weights move with the data rather than with a new judgement.
SAME_BLOCK_CENTRE_FRACTION = 0.40
KAPPA_RW_SD   = 0.050       # kappa is MEAN-REVERTING: its one-block-ahead log churn is
                            # 0.1134 but the sd of its log LEVEL over the last eight
                            # blocks is only 0.0649.  Carrying the whole churn as a random
                            # walk would give kappa a four-block sd of 0.20, three times
                            # its observed level dispersion, so only part of it is a walk.
KAPPA_TRUNC   = (0.34, 0.70)  # contains all 21 observed blocks

# ------------------------------------------------------------- median handling
# RECENTRE_TO_CENTRAL_PATH = True, KEPT from the previous rounds -- but for a reason that
# had to be re-argued, because ..._scoreprior.py shows the published medians of the last
# six rounds landed BELOW the outcome (mean PIT 56.7 at +2, 61.3 at +3, 61.7 at +4; mean
# log ratio +0.058 / +0.138 / +0.154), which is an argument for letting the median drift
# UP.
#
# The question was settled by running it both ways.  With re-centring OFF, the simulated
# median ran 0.964 / 1.031 / 1.068 / 1.082 of the central path: the weekly-equivalent
# published median would have RISEN 452 -> 475 -> 491 -> 497, a 10% climb across the
# window.  That is not evidence of growth, it is an artefact of the model's own
# one-sided-up mechanisms.  A3 and A4 are ratchets -- each has a 10% chance per block of
# a permanent x1.03..1.15 step and no way back -- so by +4 roughly a third of paths carry
# at least one, and A8/A9 add more on top.  Worse, the downward artefacts (A1 transient
# suppression, A6 the Ituri strike) are DOUBLE-COUNTED against the level: LEVEL is an
# EWMA of blocks that were themselves printed under strike conditions, so their average
# effect is already in it.  Re-centring is exactly the correction for that double count;
# without it the artefacts silently become a trend assumption.
#
# The record's low bias is therefore answered where it belongs -- in the CENTRAL PATH,
# which is flat this round instead of the -2.08%/week the 2026-11-10 round published --
# and not by letting artefact skew push the median around.  The skew is not discarded: it
# reappears as a fatter right tail, which is where a control-degradation or
# detection-catch-up story belongs.  MEDIAN_DRIFT_CAP is retained for the sensitivity run
# (it bounds the drift when re-centring is switched off).
RECENTRE_TO_CENTRAL_PATH = True
MEDIAN_DRIFT_CAP = 0.06

# ---------------------------------------------------------------- WIDTH CALIBRATION
# The predictive log sd by horizon is targeted at a 50/50 variance blend of two scored
# records, both computed from published CSVs in this repository:
#   (a) the WHOLE record of this task (frame.json score_summary): rms log error of the
#       published median, 0.190 / 0.271 / 0.286 / 0.336 at +1..+4 over n = 34/32/30/28.
#       It spans the July-September growth-and-transition regime as well as the plateau.
#   (b) the RECENT record (scoreprior.json, day-of-week-aware completion), last 8 scored
#       +1s and last 6 rounds at +2..+4, with the mean log ratio removed -- because the
#       bias was this family of models projecting declines that did not arrive, and that
#       is exactly what this round has changed.  0.135 / 0.139 / 0.192 / 0.121.
# Blending the VARIANCES equally keeps half the protection of the cross-regime record
# while accepting that the series has been a plateau for nine blocks and that the last six
# rounds' 90% intervals covered 100% of outcomes at every horizon (cov50 0.56/0.83/0.70/
# 1.00 against a nominal 0.50).  A minimum step is imposed so the fan cannot narrow with
# horizon just because the thin +4 sample happened to be tight.
WIDTH_CALIBRATION   = True
WIDTH_RECENT_WEIGHT = 0.50
WIDTH_MIN_STEP      = 0.025
WIDTH_SEARCH_PATHS  = 150_000
WIDTH_SEARCH_BOUNDS = (0.15, 1.60)

# ==================================================================================
# 1. Level and rate, from the frame and the backtest
# ==================================================================================
WEEKLY = [b["cases"] for b in F["weekly_blocks"]]
WEEKLY_ENDS = [b["end"] for b in F["weekly_blocks"]]
LBLK = WEEKLY[-LEVEL_BLOCKS:]
LEND = WEEKLY_ENDS[-LEVEL_BLOCKS:]

# national slope estimators, from the frame
RATE_PARTS = {}
for k in ("3", "4", "6", "8"):
    RATE_PARTS["loglin" + k] = F["loglin_fits"][k]["slope_per_week"]
for p in F["paces"]["cases"]:
    if p:
        RATE_PARTS["pace%d" % p["days"]] = p["log_growth_per_week"]
R_HAT = sum(RATE_PARTS[k] for k in RATE_ESTIMATORS) / len(RATE_ESTIMATORS)
CENTRAL_R = RATE_SHRINK * R_HAT

# EWMA level.  Older blocks are detrended FORWARD at the CARRIED rate so that a clean
# log-linear run of blocks evaluates to its own last block.  At CENTRAL_R = -0.0024 this
# moves the level by 0.2%; it is kept for internal consistency, not for its size.
w, tot, acc, wts = 1.0, 0.0, 0.0, []
for j, x in enumerate(reversed(LBLK)):
    acc += w * (math.log(x) + CENTRAL_R * j)
    tot += w
    wts.append(w)
    w *= (1.0 - LEVEL_LAMBDA)
LEVEL = math.exp(acc / tot)
WTS = [x / tot for x in wts]                       # newest first, sums to 1

# SIGMA_LEVEL, derived: residual sd of ln(block) about the EWMA level, over the effective
# sample size of the EWMA weights.
resid = [math.log(x) - math.log(LEVEL) for x in LBLK]
SD_RESID = math.sqrt(sum(r * r for r in resid) / len(resid))
ESS = 1.0 / sum(x * x for x in WTS)
SIGMA_LEVEL = SD_RESID / math.sqrt(ESS)

# ------------------------------------------- provincial shares, for artefact targeting
pb = [b for b in F["prov_blocks"] if b.get("components")][-1]
SHARE = {p: pb["components"][p] / pb["national_block"] for p in PROVS}

# ---------------------------------------------------------- day-of-week multipliers
DOWF = F["dow_factor"]                              # index 0 = Sunday
_m = sum(DOWF) / 7.0
DOWF = [x / _m for x in DOWF]
import datetime as _dt
AD = _dt.date.fromisoformat(ANCHOR_DATE)
DOW_MULT = []
_start = AD
for bd in BLOCK_DAYS:
    days = [_start + _dt.timedelta(days=k + 1) for k in range(bd)]
    raw = sum(DOWF[(d.weekday() + 1) % 7] for d in days) / bd
    DOW_MULT.append(1.0 + DOW_SHRINK * (raw - 1.0))
    _start = days[-1]

# ---------------------------------------------------------------- the central path
def block_integral(lam, r, dweeks):
    if abs(r) < 1e-9:
        return lam * dweeks
    return lam * (math.exp(r * dweeks) - 1.0) / r

if HALFWEEK_CALIBRATION:
    cal = (1.0 - math.exp(-CENTRAL_R)) / CENTRAL_R if abs(CENTRAL_R) > 1e-9 else 1.0
    LAM0 = LEVEL / cal
else:
    LAM0 = LEVEL

central = []
_lam, _r = LAM0, CENTRAL_R
for h, bd in enumerate(BLOCK_DAYS):
    dw = bd / 7.0
    central.append(block_integral(_lam, _r, dw) * DOW_MULT[h])
    _lam *= math.exp(_r * dw)
    _r   *= PHI ** dw

# ==================================================================================
# 2. kappa and the lag weights
# ==================================================================================
KAPPA_BASE = K["estimators"][KAPPA_ESTIMATOR]["value_now"]
KAPPA_COMMON_SD = K["sd_log_level_last8"]
anchor_week_cases  = F["weekly_blocks"][-1]["cases"]
anchor_week_deaths = F["weekly_blocks"][-1]["deaths"]
COMMUNITY_SHARE = K["community_death_weeks"][-1]["community_share"]
LAG_W_CURRENT = COMMUNITY_SHARE + (1.0 - COMMUNITY_SHARE) * SAME_BLOCK_CENTRE_FRACTION
LAG_W_PREV    = 1.0 - LAG_W_CURRENT

# ==================================================================================
# 3. Width targets, computed from the two scored records
# ==================================================================================
ALL_RMS = [F["score_summary"]["h+%d" % (h + 1)]["rms_log_ratio"] for h in range(H)]
_rk = ["h1_last8", "h2_last6", "h3_last6", "h4_last6"]
REC_RMS, REC_BIAS = [], []
for k in _rk:
    v = S["summary"][k]
    REC_BIAS.append(v["mean_log_ratio"])
    REC_RMS.append(math.sqrt(max(v["rms_log_ratio"] ** 2 - v["mean_log_ratio"] ** 2, 1e-6)))
WIDTH_TARGET_LOGSD = []
for h in range(H):
    t = math.sqrt(WIDTH_RECENT_WEIGHT * REC_RMS[h] ** 2
                  + (1.0 - WIDTH_RECENT_WEIGHT) * ALL_RMS[h] ** 2)
    if h > 0:
        t = max(t, WIDTH_TARGET_LOGSD[-1] + WIDTH_MIN_STEP)
    WIDTH_TARGET_LOGSD.append(t)
WIDTH_TARGET_LOGSD = tuple(WIDTH_TARGET_LOGSD)

# ==================================================================================
# 4. Simulation -- ONE joint predictive distribution over the four blocks
# ==================================================================================
def simulate(n, seed, rate_scale=1.0, noise_scale=1.0, overrides=None):
    o = overrides or {}
    g = lambda k, d: o.get(k, d)
    rng = np.random.default_rng(seed)

    # --- shared across ALL horizons (the source of positive dependence) -------------
    r = np.clip(rng.normal(g("CENTRAL_R", CENTRAL_R),
                           g("SIGMA_COMMON_RATE", SIGMA_COMMON_RATE) * rate_scale, n),
                *RATE_TRUNC)
    lvl = g("LEVEL", LEVEL) * np.exp(rng.normal(0.0, g("SIGMA_LEVEL", SIGMA_LEVEL), n))
    phi = np.clip(rng.normal(g("PHI", PHI), 0.06, n), 0.60, 1.00)
    if HALFWEEK_CALIBRATION:
        safe = np.where(np.abs(r) > 1e-9, r, 1e-9)
        c = (1.0 - np.exp(-safe)) / safe
        lam = lvl / np.where(c > 1e-6, c, 1.0)
    else:
        lam = lvl

    a3_live = np.ones(n); a4_live = np.ones(n)
    a6_start = rng.random(n) < g("A6_P", A6_P)
    a6_cont  = rng.random(n) < A6_CONT_P
    a6_cont2 = rng.random(n) < A6_CONT2_P
    a6_base  = np.ones(n)
    a7_start = rng.random(n) < g("A7_P", A7_P)
    a7_cont  = rng.random(n) < A7_CONT_P
    a7_ts    = np.ones(n)

    new_cases = np.zeros((n, H))
    for h in range(H):
        dw = BLOCK_DAYS[h] / 7.0
        safe = np.where(np.abs(r) > 1e-9, r, 1e-9)
        blk = lam * (np.exp(safe * dw) - 1.0) / safe * g("DOW_MULT", DOW_MULT)[h]
        lam = lam * np.exp(r * dw)
        r   = r * (phi ** dw)

        # --- A6 Ituri strike, through Ituri's share of the national block ------------
        if h == 0:
            a6_base = np.where(a6_start, rng.uniform(A6_LO, A6_HI, n), 1.0)
            a6m = a6_base
        elif h == 1:
            a6m = np.where(a6_start & a6_cont, 1.0 - (1.0 - a6_base) * A6_CONT_SHRINK, 1.0)
        elif h == 2:
            a6m = np.where(a6_start & a6_cont & a6_cont2,
                           1.0 - (1.0 - a6_base) * A6_CONT2_SHRINK, 1.0)
        else:
            a6m = np.ones(n)
        blk = blk * (1.0 - SHARE["Ituri"] * (1.0 - a6m))

        # --- A7 Kisangani laboratory constraint, through Tshopo's share --------------
        if h == 0:
            a7_ts = np.where(a7_start, rng.uniform(A7_LO, A7_HI, n), 1.0)
        elif h == 1:
            a7_ts = np.where(a7_start & a7_cont, 1.0 - (1.0 - a7_ts) * A7_CONT_SHRINK, 1.0)
        else:
            a7_ts = np.ones(n)
        blk = blk * (1.0 - SHARE["Tshopo"] * (1.0 - a7_ts))

        # --- per-block process noise (independent across blocks) ---------------------
        sd = g("BLOCK_NOISE", BLOCK_NOISE) * math.sqrt(dw) * noise_scale
        blk = blk * np.exp(rng.normal(0.0, sd, n) - 0.5 * sd ** 2)

        # --- A3 / A4 persistent catch-ups -------------------------------------------
        a3_live = np.where(rng.random(n) < g("A3_P", A3_P),
                           a3_live * rng.uniform(A3_LO, A3_HI, n), a3_live)
        a4_live = np.where(rng.random(n) < g("A4_P", A4_P),
                           a4_live * rng.uniform(A4_LO, A4_HI, n), a4_live)
        blk = blk * a3_live * a4_live

        # --- A1 transient suppression ------------------------------------------------
        blk = blk * np.where(rng.random(n) < g("A1_P", A1_P),
                             rng.uniform(A1_LO, A1_HI, n), 1.0)
        new_cases[:, h] = blk

    # --- A8 control degradation: ONE draw per path, compounding across horizons ------
    a8_m = np.where(rng.random(n) < g("A8_P", A8_P), rng.uniform(A8_LO, A8_HI, n), 1.0)
    for h in range(H):
        new_cases[:, h] *= a8_m ** A8_EXP[h]

    # --- optional re-centring (OFF this round; kept for the sensitivity run) ---------
    recentre = np.ones(H)
    if g("RECENTRE_TO_CENTRAL_PATH", RECENTRE_TO_CENTRAL_PATH):
        for h in range(H):
            recentre[h] = central[h] / np.median(new_cases[:, h])
            new_cases[:, h] *= recentre[h]
    else:
        cap = 1.0 + MEDIAN_DRIFT_CAP
        for h in range(H):
            ratio = float(np.median(new_cases[:, h])) / central[h]
            if ratio > cap:
                recentre[h] = cap / ratio
                new_cases[:, h] *= recentre[h]

    # --- A9 frontier re-opening: ONE draw per path, additive, +2..+4 -----------------
    a9_on = rng.random(n) < g("A9_P", A9_P)
    a9_sz = np.where(a9_on, rng.uniform(A9_LO, A9_HI, n), 0.0)
    for h in range(A9_FROM_BLOCK, H):
        new_cases[:, h] += a9_sz * (BLOCK_DAYS[h] / 7.0)

    # --- A2 additive backlog lump (a lump does not scale with the level) -------------
    a2 = np.zeros((n, H))
    for h in range(H):
        a2[:, h] = np.where(rng.random(n) < g("A2_P", A2_P),
                            rng.uniform(A2_LO, A2_HI, n), 0.0)
    new_cases = new_cases + a2

    # ------------------------------------------------- deaths, from the SAME paths ---
    kap = g("KAPPA_BASE", KAPPA_BASE) * np.exp(rng.normal(0.0, KAPPA_COMMON_SD, n))
    weekly_equiv = new_cases / np.array(BLOCK_DAYS) * 7.0
    prev_week = np.full(n, float(anchor_week_cases))
    new_deaths = np.zeros((n, H))
    kappa_mean = []
    lw_cur = g("LAG_W_CURRENT", LAG_W_CURRENT)
    for h in range(H):
        kap = np.clip(kap * np.exp(rng.normal(0.0, KAPPA_RW_SD * math.sqrt(BLOCK_DAYS[h] / 7.0), n)),
                      *KAPPA_TRUNC)
        kappa_mean.append(float(np.mean(kap)))
        lagged = lw_cur * weekly_equiv[:, h] + (1.0 - lw_cur) * prev_week
        new_deaths[:, h] = kap * lagged * (BLOCK_DAYS[h] / 7.0)
        prev_week = weekly_equiv[:, h]
    new_deaths = new_deaths + a2 * A2_DEATH_RATIO

    # --- A5 reporting-calendar slippage ---------------------------------------------
    # One reporting day's counts land in the following block instead of their own.
    # Applied INTO +1 out of the (already observed) anchor week, between the blocks, and
    # OUT of +4 past the end of the window.  Inside the window it conserves cumulatives.
    slip_in = rng.random(n) < g("A5_P", A5_P)
    new_cases[:, 0]  += np.where(slip_in, anchor_week_cases / 7.0, 0.0)
    new_deaths[:, 0] += np.where(slip_in, anchor_week_deaths / 7.0, 0.0)
    for h in range(H):
        slip = rng.random(n) < g("A5_P", A5_P)
        for arr in (new_cases, new_deaths):
            move = np.where(slip, arr[:, h] / BLOCK_DAYS[h], 0.0)
            arr[:, h] -= move
            if h + 1 < H:
                arr[:, h + 1] += move

    return (np.maximum(new_cases, 0.0), np.maximum(new_deaths, 0.0), recentre, kappa_mean)


def logsd_of(a):
    return np.std(np.log(np.maximum(a, 1e-6)), axis=0)


# ------------------------------------------------------------------ width calibration
# The marginal log-VARIANCE of new cases at horizon h is, to a very good approximation,
# additive in its sources, so three probes -- (0,0), (1,0), (0,1) in
# (rate_scale, noise_scale) -- pin down the whole surface and the two scalars are the
# non-negative least-squares fit to the squared target vector on a fine grid.
RATE_SCALE, NOISE_SCALE, CAL = 1.0, 1.0, {}
if WIDTH_CALIBRATION:
    tgt2 = np.array(WIDTH_TARGET_LOGSD) ** 2
    V00 = logsd_of(simulate(WIDTH_SEARCH_PATHS, SEED + 11, 0.0, 0.0)[0]) ** 2
    V10 = logsd_of(simulate(WIDTH_SEARCH_PATHS, SEED + 11, 1.0, 0.0)[0]) ** 2
    V01 = logsd_of(simulate(WIDTH_SEARCH_PATHS, SEED + 11, 0.0, 1.0)[0]) ** 2
    R_h, B_h = V10 - V00, V01 - V00
    grid = np.linspace(WIDTH_SEARCH_BOUNDS[0] ** 2, WIDTH_SEARCH_BOUNDS[1] ** 2, 601)
    best = None
    for a in grid:
        err = np.sum((V00[None, :] + a * R_h[None, :] + grid[:, None] * B_h[None, :]
                      - tgt2[None, :]) ** 2, axis=1)
        j = int(np.argmin(err))
        if best is None or err[j] < best[0]:
            best = (float(err[j]), float(a), float(grid[j]))
    RATE_SCALE, NOISE_SCALE = math.sqrt(best[1]), math.sqrt(best[2])
    chk = logsd_of(simulate(WIDTH_SEARCH_PATHS, SEED + 13, RATE_SCALE, NOISE_SCALE)[0])
    CAL = {"V00": [float(x) for x in V00], "R_h": [float(x) for x in R_h],
           "B_h": [float(x) for x in B_h], "sse_on_variances": best[0],
           "achieved_logsd_check_run": [float(x) for x in chk]}

new_cases, new_deaths, recentre, kappa_mean = simulate(N_PATHS, SEED, RATE_SCALE, NOISE_SCALE)
cum_cases  = ANCHOR_CASES + np.cumsum(new_cases,  axis=1)
cum_deaths = ANCHOR_DEATH + np.cumsum(new_deaths, axis=1)

# ==================================================================================
# 5. Quantiles -> CSV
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

# cumulative quantiles: >= anchor and non-decreasing across horizons at every level
for metric, anchor in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATH)):
    sel = sorted([r for r in rows if r["metric"] == metric and r["type"] == "cumulative"],
                 key=lambda r: r["horizon"])
    for q in QL:
        prev = anchor
        for r_ in sel:
            r_[q] = max(r_[q], prev)
            prev = r_[q]

HEADER = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
          "horizon","horizon_date"] + QL
os.makedirs(os.path.dirname(CSVO), exist_ok=True)
with open(CSVO, "w", newline="") as f:
    w_ = csv.DictWriter(f, fieldnames=HEADER)
    w_.writeheader()
    for r_ in rows:
        w_.writerow(r_)

# ==================================================================================
# 6. Record everything the reasoning file needs
# ==================================================================================
weekly_equiv_central = [central[h] * 7.0 / BLOCK_DAYS[h] for h in range(H)]
dcent, prevw = [], float(anchor_week_cases)
for h in range(H):
    lg = LAG_W_CURRENT * weekly_equiv_central[h] + LAG_W_PREV * prevw
    dcent.append(KAPPA_BASE * lg * BLOCK_DAYS[h] / 7.0)
    prevw = weekly_equiv_central[h]

logsd = {m: [float(x) for x in logsd_of(a)]
         for m, a in (("cases", new_cases), ("deaths", new_deaths))}
med_over_central = [float(np.median(new_cases[:, h])) / central[h] for h in range(H)]

json.dump({
    "generated_by": "reasoning/code/2026-11-17_numbers-forecast-full_model.py",
    "seed": SEED, "n_paths": N_PATHS,
    "anchor": {"date": ANCHOR_DATE, "cases": ANCHOR_CASES, "deaths": ANCHOR_DEATH},
    "level_blocks_used": dict(zip(LEND, LBLK)), "ewma_weights_newest_first": WTS,
    "level": LEVEL, "level_over_anchor_week": LEVEL / anchor_week_cases,
    "sd_resid_about_level": SD_RESID, "ewma_ess": ESS, "sigma_level": SIGMA_LEVEL,
    "rate_estimators": RATE_PARTS, "r_hat": R_HAT, "rate_shrink": RATE_SHRINK,
    "central_r": CENTRAL_R, "prov_shares": SHARE,
    "dow_factor_sun_first": DOWF, "dow_multiplier": DOW_MULT, "block_days": BLOCK_DAYS,
    "central_path_new_cases": central,
    "central_weekly_equivalent_cases": weekly_equiv_central,
    "central_path_new_deaths": dcent,
    "kappa_estimator": KAPPA_ESTIMATOR, "kappa_base": KAPPA_BASE,
    "kappa_common_sd": KAPPA_COMMON_SD, "kappa_mean_by_block": kappa_mean,
    "community_share_anchor_week": COMMUNITY_SHARE,
    "lag_weights": [LAG_W_CURRENT, LAG_W_PREV],
    "width_targets": {"all_record_rms": ALL_RMS, "recent_rms_debiased": REC_RMS,
                      "recent_bias": REC_BIAS, "blend_weight": WIDTH_RECENT_WEIGHT,
                      "target_logsd": list(WIDTH_TARGET_LOGSD)},
    "width_calibration": {"rate_scale": RATE_SCALE, "noise_scale": NOISE_SCALE,
                          "trace": CAL},
    "median_over_central_path": med_over_central,
    "median_drift_adjustment": [float(x) for x in recentre],
    "predictive_log_sd": logsd,
    "params": {k: v for k, v in sorted(globals().items())
               if k.isupper() and isinstance(v, (int, float, str, bool, tuple, list))
               and k not in ("QL", "QP", "HEADER", "PROVS", "BLOCK_DAYS", "DOW_MULT",
                             "WEEKLY", "WEEKLY_ENDS", "LBLK", "LEND", "WTS", "DOWF",
                             "ALL_RMS", "REC_RMS", "REC_BIAS")},
    "rows": rows,
}, open(SIM, "w"), indent=1)

print("anchor            :", ANCHOR_DATE, ANCHOR_CASES, "cases /", ANCHOR_DEATH, "deaths")
print("level blocks      :", list(zip(LEND, LBLK)))
print("ewma weights      :", [round(x, 4) for x in WTS])
print("LEVEL             : %.2f  (%.1f%% of the anchor week's %d)"
      % (LEVEL, 100 * LEVEL / anchor_week_cases, anchor_week_cases))
print("sigma_level       : %.4f  (resid sd %.4f / sqrt(ESS %.3f))" % (SIGMA_LEVEL, SD_RESID, ESS))
print("rate estimators   :", {k: round(v, 5) for k, v in RATE_PARTS.items()})
print("r_hat %+.5f  shrink %.2f  ->  CENTRAL_R %+.5f /week" % (R_HAT, RATE_SHRINK, CENTRAL_R))
print("prov shares       :", {k: round(v, 4) for k, v in SHARE.items()})
print("dow multiplier    :", [round(x, 5) for x in DOW_MULT], " block days", BLOCK_DAYS)
print("central new cases :", [round(x, 1) for x in central])
print("weekly-equivalent :", [round(x, 1) for x in weekly_equiv_central])
print("kappa             : %s = %.5f  (common sd %.4f)" % (KAPPA_ESTIMATOR, KAPPA_BASE, KAPPA_COMMON_SD))
print("community share   : %.4f -> lag weights %.3f / %.3f"
      % (COMMUNITY_SHARE, LAG_W_CURRENT, LAG_W_PREV))
print("central new deaths:", [round(x, 1) for x in dcent])
print("width targets     : all %s  recent(debiased) %s  -> %s"
      % ([round(x, 4) for x in ALL_RMS], [round(x, 4) for x in REC_RMS],
         [round(x, 4) for x in WIDTH_TARGET_LOGSD]))
print("width calibration : rate_scale %.4f  noise_scale %.4f" % (RATE_SCALE, NOISE_SCALE))
print("achieved log sd   : cases %s  deaths %s"
      % ([round(x, 4) for x in logsd["cases"]], [round(x, 4) for x in logsd["deaths"]]))
print("median/central    :", [round(x, 4) for x in med_over_central],
      " drift adj", [round(float(x), 4) for x in recentre])
print("\npublished rows:")
for r_ in rows:
    print("  %-6s %-10s %s %s  lo90 %6d lo50 %6d med %6d hi50 %6d hi90 %6d"
          % (r_["metric"], r_["type"], r_["horizon"], r_["horizon_date"],
             r_["lo90"], r_["lo50"], r_["median"], r_["hi50"], r_["hi90"]))
print("\nwrote", CSVO)
