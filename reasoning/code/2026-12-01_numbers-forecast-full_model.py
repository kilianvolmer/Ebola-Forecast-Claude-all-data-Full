#!/usr/bin/env python3
"""
2026-12-01 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 2: MODEL + CSV.

ONE joint predictive distribution over the four blocks; the CSV reports its marginal
quantiles.  Forecast target: REPORTED CONFIRMED cases and deaths in the DRC national
series (national_cumulative_confirmed_cases / _deaths).

ARCHITECTURE: unchanged from the 2026-11-17 round -- a single NATIONAL component with an
EWMA level and a trend shrunk almost to zero, with the provincial shares retained only to
target province-specific reporting artefacts.  That architecture was adopted last round
after a walk-forward backtest showed that carrying trend hurts at every horizon; it is
re-validated this round on the RE-CUT (Sunday-ending) weekly series in
..._ratecheck.py, where an EWMA(lambda=0.50, six blocks) with r = 0 is again the best of
sixteen estimators pooled over h = 1..4 (rms 0.1364 over 46 scored predictions) and the
error again rises monotonically with the amount of trend carried (0.15*sl4 -> 0.1398,
0.30*sl4 -> 0.1469, 0.45*sl4 -> 0.1571, full -> 0.2452), with a lag-1 autocorrelation of
the national weekly log change of -0.1639 over 20 changes.

WHAT CHANGED THIS ROUND (all documented beside the constant that carries it):
 1. The anchor is a SUNDAY (2026-11-29), so the weekly blocks are re-cut Sunday-ending
    and EVERY block in the window is a full calendar week.  BLOCK_DAYS = [7,7,7,7] and
    the day-of-week multiplier is exactly 1.000 at all four horizons -- the term drops
    out of the forecast entirely for the first time in seven rounds.
 2. The direction is CONTESTED again.  Three of the seven national rate estimators are
    now POSITIVE (loglin3 +0.0412, loglin4 +0.0168, pace14 +0.0185) against four negative
    (loglin6 -0.0125, loglin8 -0.0064, pace21 -0.0147, pace28 -0.0126), so r_hat is
    +0.0043/week against -0.0303 last round and the carried rate is +0.00065/week:
    flat, from the other side.
 3. The LABORATORY evidence is mildly POSITIVE and, for the first time, LIKE-FOR-LIKE.
    The anchor week's six parsed laboratory days are Tue..Sun, exactly the weekdays
    parsed for the week ending 2026-11-15, so the two can be compared without the
    day-subset selection that made last round's positivity comparison uninterpretable.
    Throughput FELL 7.1% (567.7 -> 527.3 samples/day) while positivity ROSE 13.5%
    (11.45% -> 12.99%), i.e. 5.4% above what pure concentration of a fixed suspect pool
    would give, and positives per parsed day rose 5.4% (65.0 -> 68.5).  The rise in
    reported cases is therefore NOT a testing-expansion artefact.  Applying that
    like-for-like ratio to the 2026-11-15 week's full total gives an implied weekly level
    of 442 x 1.0538 = 465.8 -- which lands within 0.1% of the EWMA LEVEL of 466.2
    computed from the case series alone.  Two independent routes, one number.
 4. kappa: the standing selection rule (lowest walk-forward rms) picks `mean2` = 0.5236
    on the re-cut Sunday series.  The top five estimators now span only 1.7%.
 5. KAPPA_RW_SD is DERIVED this round instead of carried: half the observed one-block
    log churn in variance, sd 0.0857/sqrt(2) = 0.0606 (see the constant).
 6. Artefacts moved on dated in-repo evidence: A1 DOWN (the largest stoppage, the
    Butembo/Katwa/Musienene treatment-centre strike, ended on 25 November); A4 DOWN (the
    suspected-in-isolation pool collapsed, 1951 -> 1180 per day); A6 DOWN (the Ituri
    hospital siege resolved and Ituri's laboratories returned to 100% functionality);
    A7 DOWN (Haut-Uele's deficit is chronic, not a dated acute stoppage); A8 UP (the
    national contact-follow-up rate fell from 85.1% on 24 November to 74.4% on
    28 November, with North Kivu lowest at 67.8-73.9% and holding the largest and
    fastest-growing contact pool).

Method references (methods only; no outbreak number is taken from them):
 * Chowell, Tariq & Hyman, BMC Medicine 2019;17:164 -- sub-epidemic wave framework.
 * Roosa, Tariq, Yan, Hyman & Chowell, J R Soc Interface 2020;17:20200447 -- damped
   (rather than saturating) growth rates for short-term DRC Ebola forecasts.
 * Worden, Wannier, Hoff et al., PLoS Negl Trop Dis 2019;13(8):e0007512 -- Monte-Carlo
   percentile predictive intervals for reported Ebola counts.

Inputs : reasoning/code/2026-12-01_numbers-forecast-full_frame.json
         reasoning/code/2026-12-01_numbers-forecast-full_ratecheck.json
         reasoning/code/2026-12-01_numbers-forecast-full_kappacheck.json
         reasoning/code/2026-12-01_numbers-forecast-full_scoreprior.json
Outputs: forecasts/numbers/2026-12-01_full.csv
         reasoning/code/2026-12-01_numbers-forecast-full_sim.json

Run: /usr/bin/python3 -I reasoning/code/2026-12-01_numbers-forecast-full_model.py
"""
import json, math, os, csv
import numpy as np

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-12-01_numbers-forecast-full_frame.json")
RCHK  = os.path.join(ROOT, "reasoning/code/2026-12-01_numbers-forecast-full_ratecheck.json")
KCHK  = os.path.join(ROOT, "reasoning/code/2026-12-01_numbers-forecast-full_kappacheck.json")
SCORE = os.path.join(ROOT, "reasoning/code/2026-12-01_numbers-forecast-full_scoreprior.json")
SIM   = os.path.join(ROOT, "reasoning/code/2026-12-01_numbers-forecast-full_sim.json")
CSVO  = os.path.join(ROOT, "forecasts/numbers/2026-12-01_full.csv")

F = json.load(open(FRAME))
R = json.load(open(RCHK))
K = json.load(open(KCHK))
S = json.load(open(SCORE))

ANCHOR_DATE  = F["anchor"]["date"]
ANCHOR_CASES = F["anchor"]["cases"]
ANCHOR_DEATH = F["anchor"]["deaths"]
HZ           = F["horizons"]
BLOCK_DAYS   = [h["block_days"] for h in HZ]          # [7, 7, 7, 7] this round
H            = len(BLOCK_DAYS)
PROVS        = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# ==================================================================================
# NAMED JUDGEMENT CALLS
# ==================================================================================
N_PATHS = 400_000
SEED    = 20261201

# ---------------------------------------------------------------------- the LEVEL
# LEVEL_BLOCKS / LEVEL_LAMBDA: the backtest winner, re-confirmed on the re-cut
# SUNDAY-ending series.  Pooled over h = 1..4 across 46 scored predictions, an EWMA of
# ln(weekly block) over the last six blocks with newest weight 0.50 and NO trend scored
# rms 0.1364, the lowest of the sixteen estimators in ..._ratecheck.py; plain persistence
# scored 0.1495 and full trend extrapolation 0.2452.')
#   NOTE on the one place the ranking is close: over the LAST EIGHT scored blocks only,
#   persistence (0.0478) is within 2% of the six-block damped EWMA (0.0470) and plain
#   persistence was the best of the three one-block projectors in the Q2 check.  Carrying
#   persistence instead would put the level at the anchor week's 480 rather than 466,
#   +3.0%; ..._sensitivity.py prices that alternative in full.
LEVEL_BLOCKS = 6
LEVEL_LAMBDA = 0.50

# ----------------------------------------------------------------------- the RATE
RATE_ESTIMATORS = ("loglin3", "loglin4", "loglin6", "loglin8", "pace14", "pace21", "pace28")

# RATE_SHRINK = 0.15, UNCHANGED from the last three rounds and set by the same rule.
# The backtest's pooled optimum is again ZERO: r = 0 is the best at h = 1 (0.1094),
# h = 2 (0.1361), h = 3 (0.1494) and h = 4 (0.1523), and the error rises monotonically
# with the amount of trend carried (0.15*sl4 -> 0.1398 pooled, 0.30*sl4 -> 0.1469,
# 0.45*sl4 -> 0.1571, full extrapolation -> 0.2452, i.e. 1.8x worse pooled and 2.2x
# worse at h = 4).  0.15 is kept rather than 0.00 for the same two reasons as the last
# three rounds: so the central path is not literally flat by construction, and so the
# directional evidence has somewhere to land.
# THIS round that evidence is CONTESTED from the other side: three of the seven
# estimators are positive (loglin3 +0.0412, loglin4 +0.0168, pace14 +0.0185) and four
# negative (loglin6 -0.0125, loglin8 -0.0064, pace21 -0.0147, pace28 -0.0126), so
# r_hat = +0.0043/week and the carried rate is +0.00065/week -- flat, from the up side,
# where last round it was -0.0045/week, flat from the down side.  The lag-1
# autocorrelation of the weekly log change is -0.1639, so the two consecutive weekly
# rises (442 -> 454 -> 480) do not, on this series' own history, predict a third.
RATE_SHRINK = 0.15
PHI         = 0.90          # geometric damping of the carried rate, per week

HALFWEEK_CALIBRATION = True  # an observed weekly TOTAL is the integral of the rate over
                             # that week, not the rate at its end point.

# ------------------------------------------------------- day-of-week: INERT this round
# The anchor is a SUNDAY, so all four blocks are full calendar weeks (Mon..Sun) and the
# mean day-of-week factor over any seven consecutive days is exactly 1 by construction
# (the factors are renormalised to mean 1 over the seven weekdays).  DOW_MULT therefore
# evaluates to 1.000000 at every horizon and DOW_SHRINK has no effect; both are kept so
# the code is identical to the rounds in which the anchor was not a Sunday, and the
# model's own print-out asserts the multiplier is 1.
DOW_SHRINK = 0.50

# ------------------------------------------------------------- dispersion components
# SIGMA_LEVEL is DERIVED, not chosen: the standard error of the EWMA level = residual sd
# of ln(block) about that level / sqrt(the EWMA's effective sample size).  It is a LEVEL
# error and does not grow with horizon.  SIGMA_COMMON_RATE (compounds with horizon) and
# BLOCK_NOISE (does not) are prior scales multiplied by two solved scalars in the width
# calibration below, so only their RATIO is a judgement -- it decides how fast the fan
# opens, not how wide it ends up.
SIGMA_COMMON_RATE = 0.100
BLOCK_NOISE       = 0.085
RATE_TRUNC        = (-0.45, 0.45)

# ------------------------------------------------------------------------ artefacts
# A1  transient reporting suppression that is NOT given back.
#     LOWERED 0.35 -> 0.30.  The breadth of unpaid-salary disputes is unchanged -- INSP
#     records for 24 November strike movements at Tchomia (Ituri infection-prevention
#     constraints) and a providers' strike plus demotivated community relays in
#     Sud-Ubangi, for 25-26 November the destruction of the PK12 Isiro point of control
#     (Viadana, Bas-Uele) by striking motorcycle-taxi drivers, for 24 and 29 November the
#     non-payment of North Kivu's mental-health and psychosocial actors, and for
#     29 November delays in the payment of field providers' bonuses "signalled in several
#     provinces" -- but the single LARGEST stoppage has ENDED: Radio Moto reports from the
#     Butembo/Katwa press briefing of 25 November 2026 that the care providers and
#     hygienists of the Butembo, Katwa and Musienene treatment and transit centres have
#     RESUMED work, their demands still pending (data/web_research/
#     effectiveness_summary.json).  That strike ran from 12 November and was the stated
#     basis for raising A1 last round, in the province that now prints 53% of the national
#     block.  Lowering A1 narrows the LEFT tail; by construction (re-centring) it cannot
#     move the published median.
A1_P, A1_LO, A1_HI = 0.30, 0.82, 0.97
# A2  additive backlog / harmonisation lump.  Sized on the ONE unambiguous lump in this
#     series, 2026-07-22 (dC = 369, dD = 236).  Probability UNCHANGED at 0.05.  The
#     anchor week shows no lump: its daily increments are 69, 66, 68, 87, 78, 64, 48, a
#     max/mean of 1.269, and the parsed national laboratory positives equal the CSV daily
#     increment on every one of the six parsed days (66, 68, 87, 78, 64, 48).
A2_P, A2_LO, A2_HI = 0.05, 60.0, 320.0
A2_DEATH_RATIO     = 236.0 / 369.0
# A3  persistent DETECTION catch-up.  HELD at 0.10, with both readings recorded.
#     AGAINST: national throughput FELL on the like-for-like comparison (567.7 -> 527.3
#     samples/day, -7.1%), so there is no step-up in train.  FOR: there is a large
#     RESTORABLE deficit -- only three of Haut-Uele's 13 laboratories were functional on
#     25 and 28-29 November (23%), 26 of the 50 samples received at the Buta laboratory
#     on 26 November were declared non-conforming (52%), and Ituri lost and then regained
#     two laboratory sites to insecurity between 24 and 28 November.  The two readings
#     offset and the knob does not move.
A3_P, A3_LO, A3_HI = 0.10, 1.03, 1.15
# A4  persistent ASCERTAINMENT catch-up.  LOWERED 0.10 -> 0.07.  The argument that kept
#     it at 0.10 for the last two rounds was a swelling suspected-cases-in-isolation pool
#     that might be a reservoir of future confirmations.  That pool has COLLAPSED: the
#     weekly mean of national_suspected_cases_in_isolation fell from 1 950.7 per day in
#     the week ending 2026-11-22 to 1 180.0 in the anchor week, a ratio of 0.605, and the
#     last four daily values are 1 248, 1 183, 1 160, 1 222, 1 194.  There is no longer a
#     backlog of un-resolved suspects to convert.  Not taken to zero: contacts under
#     follow-up moved the other way (33 849 -> 38 768 per day, +14.5%).
A4_P, A4_LO, A4_HI = 0.07, 1.03, 1.15
# A5  reporting-calendar slippage.  HELD at 0.08.  The anchor week has all seven
#     reporting days, the last calendar hole (2026-11-02) is 27 days behind the anchor,
#     and the +1 block starts the day after the anchor with no boundary to straddle.
A5_P = 0.08
# A6  Ituri suppression, applied to Ituri's share of the national block.  LOWERED
#     0.70 -> 0.45.  Last round's 0.70 rested on a dated, already-observed disruption
#     inside the +1 block: the army-CRP fighting in Djugu that trapped a WHO/partner team
#     in a hospital in the Mangala health zone.  That episode CLOSED -- the WHO
#     Director-General's account of 24 November 2026 reports the staff safely evacuated
#     from the hospital at Akwe after sheltering for over three days (data/web_research/
#     effectiveness_summary.json) -- and Ituri's own indicators recovered: INSP reports
#     all 15 of Ituri's laboratories functional on 28 November (100%) after the Nizi and
#     Lita sites were suspended for insecurity on 24-25 November, ring opening at 75.9%
#     on 27 November, household decontamination 75.0% / 92.9% on 27-28 November.
#     NOT taken lower: the Avakubi (Nia-Nia) and Iga Barriere (Nizi) points of control
#     underwent a temporary stoppage for insecurity on 27 November, strike movements
#     continue at Tchomia, and about 4 000 people displaced by war from the Nizi health
#     zone arrived in Bunia on 28 November.
A6_P, A6_CONT_P, A6_CONT2_P = 0.45, 0.55, 0.30
A6_LO, A6_HI                = 0.86, 1.00
A6_CONT_SHRINK, A6_CONT2_SHRINK = 0.70, 0.45
# A7  Haut-Uele reporting suppression, through Haut-Uele's share of the block (6.2%).
#     LOWERED 0.50 -> 0.35.  Last round's 0.50 was the announced Isiro treatment-centre
#     "greve seche" from 21 November; no source in the repository reports whether it
#     began, and the province's block went UP (27 -> 30), so the acute stoppage is not
#     visible in the counts.  What IS documented is CHRONIC under-resourcing, which is
#     already inside LEVEL rather than a shock to it: only three of 13 laboratories
#     functional on 25 and 28-29 November (23% of health zones covered), no nursery in
#     the affected health zones on 16, 28 and 29 November, a cumulative health-worker
#     infection count that INSP has published inconsistently (53 / 60 / 53) and cannot be
#     used for trend, and MSF saying on 30 November that Haut-Uele "is being overlooked"
#     (AP via The Philadelphia Inquirer, data/web_research/effectiveness_summary.json).
A7_P, A7_CONT_P = 0.35, 0.40
A7_LO, A7_HI    = 0.60, 1.00
A7_CONT_SHRINK  = 0.60
A7_TARGET       = "Haut-Uele"
# A8  control degradation -> MORE reported cases one to two generations later, so +2..+4
#     only.  RAISED 0.25 -> 0.30, on the clearest and best-measured deterioration of the
#     round.  The national contact-follow-up rate fell on four consecutive days --
#     85.1% (24 Nov), 82.1% (25 Nov), 79.2% (26 Nov), 77.6% (27 Nov), 74.4% (28 Nov) --
#     before a partial recovery to 77.8% on 29 November, against a 95% threshold, taking
#     the weekly mean from 0.8113 to 0.7911 while the contact pool GREW 14.5% (33 849 ->
#     38 768 per day).  North Kivu, which now prints 53% of the national block, holds the
#     largest and fastest-growing share of that pool (16 155 -> 19 098 contacts) at the
#     country's LOWEST follow-up rate (67.8-73.9% on every day of the week).  North
#     Kivu's ring opening ran 63.9% / 66.7% / 51.9% / 73.0% / 47.0% and its household
#     decontamination 42.1% / 44.8% / 25.0% / 52.9% / 40.0% across 25-29 November.
#     Corroborating, outside the series: MSF said on 30 November that the response is
#     concentrated in some areas at the expense of other hotspots, that the North Kivu
#     response is too slow, and that facilities lacking essential supplies are becoming
#     transmission sites (AP via The Philadelphia Inquirer); WHO's news release of
#     27 November reports at least 94 verified attacks on health care since the PHEIC was
#     declared; the Beni Urban Youth Parliament reported on 28 November that Beni health
#     zone had 187 active cases, the most of North Kivu's 18 affected health zones, with
#     reception capacity appearing insufficient.  AGAINST a larger A8: Ituri's own ring
#     and decontamination indicators recovered this week, and safe-and-dignified-burial
#     completion in North Kivu ran 52/77, 92/94, 89/122, 62/71 and 71 of the day's alerts.
A8_P          = 0.30
A8_LO, A8_HI  = 1.03, 1.20
A8_EXP        = (0.0, 1.0, 1.5, 1.9)
# A9  geographic frontier re-opening, additive and small, +2..+4 only.  HELD at 0.20 and
#     U(5,40).  The frontier is live but this week's re-opening is already INSIDE the
#     anchor block and therefore inside LEVEL: Tshopo went from 1 confirmed case in the
#     week ending 22 November to 10 in the anchor week (INSP decontaminating households
#     of cases 110, 111, 113, 114 and 117 at Makiso and Kabondo, and the Central Mosque
#     morgue).  What A9 carries is FURTHER re-opening: Nord-Ubangi's 32 suspect beds were
#     100% occupied on 28 November with 19 samples taken from newly admitted suspects;
#     Ebola response activities in Bafwasende (Tshopo) have been suspended since the end
#     of October after violence against health teams and a provincial delegation was on
#     the ground from about 19 November preparing a restart (Radio Okapi, 28 November
#     2026, via data/web_research/effectiveness_summary.json); the Buta laboratory
#     (Bas-Uele) declared 52% of its 26 November samples non-conforming; and the
#     epiforecasts BVDOutbreakSize page of 27 November puts 28 of 68 health zones at an
#     even chance or better of reporting a confirmed case in the week to 1 December.
A9_P, A9_LO, A9_HI = 0.20, 5.0, 40.0
A9_FROM_BLOCK      = 1                    # index 1 = horizon +2

# --------------------------------------------------------------------------- deaths
# kappa = confirmed deaths per confirmed case in the SAME anchor-aligned weekly block.
KAPPA_ESTIMATOR = "mean2"   # CHOSEN BY THE WALK-FORWARD BACKTEST in ..._kappacheck.py
                            # under the SAME selection rule the last five rounds used
                            # (lowest rms log error over one-block-ahead tests), re-run
                            # on the re-cut SUNDAY-ending series: 15 scored tests give
                            # mean2 0.0657, mean4 0.0671, ewma35 0.0695, mean3 0.0696,
                            # mean6 0.0718, pooled6 0.0729, published_hedge 0.0745,
                            # mean8 0.0781, all 0.0786, last 0.0879.
                            # Value now = (0.5264 + 0.5208)/2 = 0.52360.
                            # HONESTY: mean2 is a two-block mean and therefore the
                            # noisiest member of the leading group, and mean4 again wins
                            # on mean ABSOLUTE log error (0.0501 against 0.0515).  The
                            # cost of the choice is small this round because the top five
                            # estimators span only 0.5203-0.5293 (1.7%), against 3.3%
                            # last round; ..._sensitivity.py prices the whole span.
# Case->death lag.  A community death confirmed by post-mortem swab is notified as a case
# and as a death on the SAME day; only treatment-centre deaths lag.  The community share
# of the anchor week's confirmed deaths, parsed from the INSP national sentence on all
# seven days, is 157/(157+93) = 62.80%, against 65.56%, 59.41% and 62.63% in the three
# weeks before -- no trend, so the effective lag is stable.  SAME_BLOCK_CENTRE_FRACTION
# is the share of treatment-centre deaths whose case was confirmed inside the same block;
# 0.40 is carried unchanged for the third round, so the weights move with the data and
# not with a new judgement.
SAME_BLOCK_CENTRE_FRACTION = 0.40
# KAPPA_RW_SD is DERIVED this round, not carried.  Fitting an AR(1) to ln(kappa) over the
# 21 Sunday blocks: the sd of the one-block-ahead log CHANGE is 0.08568 and the sd of the
# log LEVEL over the last eight blocks is 0.05879, and Var(change) = 2*Var(level)*(1-rho)
# gives rho = -0.06, i.e. kappa is essentially white noise about a level, with no
# persistence to carry.  Treating the whole churn as a random walk would give kappa a
# four-block sd of 0.171, nearly three times its observed level dispersion.  The churn is
# therefore split evenly IN VARIANCE between the common level draw (which does not
# accumulate) and a per-block walk (which does): KAPPA_RW_SD = 0.08568/sqrt(2) = 0.0606.
# That is close to, and replaces, the 0.050 carried by the last two rounds, and it is now
# a function of the data rather than a judgement.
KAPPA_RW_SD   = K["sd_log_one_block_ahead"] / math.sqrt(2.0)
KAPPA_TRUNC   = (0.34, 0.70)  # asserted below to contain every observed block

# ------------------------------------------------------------- median handling
# RECENTRE_TO_CENTRAL_PATH = True, kept, for the reason argued at length in the
# 2026-11-17 round: A3 and A4 are ratchets and A8/A9 are one-sided up, while the downward
# artefacts A1/A6/A7 are already inside LEVEL (an EWMA of blocks that were themselves
# printed under strike and insecurity conditions), so letting the simulated median float
# would convert artefact skew into a silent trend assumption.  Re-centring is the
# correction for that double count; the skew survives as a fatter right tail.
# The scored record still supports it and is now very close to neutral: the last four
# rounds' +1 medians have a mean log ratio of -0.044 (slightly HOT) while the most recent
# round alone was +0.0145 (slightly cold), and the +1 record over all 38 scored
# observations has a mean log ratio of +0.0002 and a mean PIT of 50.7.
RECENTRE_TO_CENTRAL_PATH = True
MEDIAN_DRIFT_CAP = 0.06

# ---------------------------------------------------------------- WIDTH CALIBRATION
# Target predictive log sd by horizon = a 50/50 VARIANCE blend of two scored records,
# both computed from published CSVs in this repository:
#   (a) the WHOLE record of this task (frame.json score_summary): rms log error of the
#       published median, 0.1799 / 0.2568 / 0.2729 / 0.3187 at +1..+4 over n = 38/36/34/32.
#   (b) the RECENT record (scoreprior.json, day-of-week-aware completion of partly
#       observed blocks): last 8 scored +1s and last 6 rounds at +2..+4,
#       0.1135 / 0.0964 / 0.1221 / 0.1305, used RAW.
# WIDTH_DEBIAS_RECENT stays False, as last round: there is no architecture change this
# round either, so the recent record's errors -- bias included -- are the right
# calibration input for the family that produced them.  It costs nothing measurable
# because the minimum step binds at +3 and +4 either way.
# The minimum step is what stops a thin recent sample (n = 8 at +3 and n = 6 at +4, and
# those the rounds whose 90% intervals covered 100% of outcomes) from NARROWING the fan
# with horizon, which no mechanism supports in a series whose direction is not identified
# -- and which is contested from the UP side this round.
WIDTH_CALIBRATION   = True
WIDTH_RECENT_WEIGHT = 0.50
WIDTH_DEBIAS_RECENT = False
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

RATE_PARTS = {}
for k in ("3", "4", "6", "8"):
    RATE_PARTS["loglin" + k] = F["loglin_fits"][k]["slope_per_week"]
for p in F["paces"]["cases"]:
    if p:
        RATE_PARTS["pace%d" % p["days"]] = p["log_growth_per_week"]
R_HAT = sum(RATE_PARTS[k] for k in RATE_ESTIMATORS) / len(RATE_ESTIMATORS)
CENTRAL_R = RATE_SHRINK * R_HAT

# EWMA level.  Older blocks are detrended FORWARD at the CARRIED rate so a clean
# log-linear run of blocks evaluates to its own last block.
w, tot, acc, wts = 1.0, 0.0, 0.0, []
for j, x in enumerate(reversed(LBLK)):
    acc += w * (math.log(x) + CENTRAL_R * j)
    tot += w
    wts.append(w)
    w *= (1.0 - LEVEL_LAMBDA)
LEVEL = math.exp(acc / tot)
WTS = [x / tot for x in wts]                       # newest first, sums to 1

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
DOW_MULT, DOW_RAW = [], []
_start = AD
for bd in BLOCK_DAYS:
    days = [_start + _dt.timedelta(days=k + 1) for k in range(bd)]
    raw = sum(DOWF[(d.weekday() + 1) % 7] for d in days) / bd
    DOW_RAW.append(raw)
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
_kobs = [b["kappa"] for b in K["blocks"]]
assert KAPPA_TRUNC[0] < min(_kobs) and max(_kobs) < KAPPA_TRUNC[1], (min(_kobs), max(_kobs))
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
REC_RMS, REC_BIAS, REC_N = [], [], []
for k in _rk:
    v = S["summary"][k]
    REC_BIAS.append(v["mean_log_ratio"])
    REC_N.append(v["n"])
    if WIDTH_DEBIAS_RECENT:
        REC_RMS.append(math.sqrt(max(v["rms_log_ratio"] ** 2 - v["mean_log_ratio"] ** 2, 1e-6)))
    else:
        REC_RMS.append(v["rms_log_ratio"])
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

        # --- A6 Ituri suppression, through Ituri's share of the national block -------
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

        # --- A7 Isiro treatment-centre strike, through Haut-Uele's share -------------
        if h == 0:
            a7_ts = np.where(a7_start, rng.uniform(A7_LO, A7_HI, n), 1.0)
        elif h == 1:
            a7_ts = np.where(a7_start & a7_cont, 1.0 - (1.0 - a7_ts) * A7_CONT_SHRINK, 1.0)
        else:
            a7_ts = np.ones(n)
        blk = blk * (1.0 - SHARE[A7_TARGET] * (1.0 - a7_ts))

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

    # --- re-centring on the deterministic central path -------------------------------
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
    "generated_by": "reasoning/code/2026-12-01_numbers-forecast-full_model.py",
    "seed": SEED, "n_paths": N_PATHS,
    "anchor": {"date": ANCHOR_DATE, "cases": ANCHOR_CASES, "deaths": ANCHOR_DEATH},
    "level_blocks_used": dict(zip(LEND, LBLK)), "ewma_weights_newest_first": WTS,
    "level": LEVEL, "level_over_anchor_week": LEVEL / anchor_week_cases,
    "sd_resid_about_level": SD_RESID, "ewma_ess": ESS, "sigma_level": SIGMA_LEVEL,
    "rate_estimators": RATE_PARTS, "r_hat": R_HAT, "rate_shrink": RATE_SHRINK,
    "central_r": CENTRAL_R, "prov_shares": SHARE,
    "dow_factor_sun_first": DOWF, "dow_multiplier_raw": DOW_RAW,
    "dow_multiplier": DOW_MULT, "block_days": BLOCK_DAYS,
    "central_path_new_cases": central,
    "central_weekly_equivalent_cases": weekly_equiv_central,
    "central_path_new_deaths": dcent,
    "kappa_estimator": KAPPA_ESTIMATOR, "kappa_base": KAPPA_BASE,
    "kappa_common_sd": KAPPA_COMMON_SD, "kappa_mean_by_block": kappa_mean,
    "community_share_anchor_week": COMMUNITY_SHARE,
    "lag_weights": [LAG_W_CURRENT, LAG_W_PREV],
    "width_targets": {"all_record_rms": ALL_RMS, "recent_rms_used": REC_RMS,
                      "recent_bias": REC_BIAS, "recent_n": REC_N,
                      "debias_recent": WIDTH_DEBIAS_RECENT,
                      "blend_weight": WIDTH_RECENT_WEIGHT,
                      "target_logsd": list(WIDTH_TARGET_LOGSD)},
    "width_calibration": {"rate_scale": RATE_SCALE, "noise_scale": NOISE_SCALE,
                          "implied_block_noise_per_week": BLOCK_NOISE * NOISE_SCALE,
                          "trace": CAL},
    "median_over_central_path": med_over_central,
    "median_drift_adjustment": [float(x) for x in recentre],
    "predictive_log_sd": logsd,
    "params": {k: v for k, v in sorted(globals().items())
               if k.isupper() and isinstance(v, (int, float, str, bool, tuple, list))
               and k not in ("QL", "QP", "HEADER", "PROVS", "BLOCK_DAYS", "DOW_MULT",
                             "DOW_RAW", "WEEKLY", "WEEKLY_ENDS", "LBLK", "LEND", "WTS",
                             "DOWF", "ALL_RMS", "REC_RMS", "REC_BIAS", "REC_N")},
    "rows": rows,
}, open(SIM, "w"), indent=1)

print("anchor            :", ANCHOR_DATE, ANCHOR_CASES, "cases /", ANCHOR_DEATH, "deaths")
print("block days        :", BLOCK_DAYS)
print("level blocks      :", list(zip(LEND, LBLK)))
print("ewma weights      :", [round(x, 4) for x in WTS])
print("LEVEL             : %.2f  (%.1f%% of the anchor week's %d)"
      % (LEVEL, 100 * LEVEL / anchor_week_cases, anchor_week_cases))
print("sigma_level       : %.4f  (resid sd %.4f / sqrt(ESS %.3f))" % (SIGMA_LEVEL, SD_RESID, ESS))
print("rate estimators   :", {k: round(v, 5) for k, v in RATE_PARTS.items()})
print("r_hat %+.5f  shrink %.2f  ->  CENTRAL_R %+.5f /week" % (R_HAT, RATE_SHRINK, CENTRAL_R))
print("prov shares       :", {k: round(v, 4) for k, v in SHARE.items()})
print("dow factor        :", [round(x, 4) for x in DOWF])
print("dow raw / shrunk  :", [round(x, 5) for x in DOW_RAW], [round(x, 5) for x in DOW_MULT])
print("central new cases :", [round(x, 1) for x in central])
print("weekly-equivalent :", [round(x, 1) for x in weekly_equiv_central],
      " vs anchor week", anchor_week_cases)
print("kappa             : %s = %.5f  (common sd %.4f)" % (KAPPA_ESTIMATOR, KAPPA_BASE, KAPPA_COMMON_SD))
print("community share   : %.4f -> lag weights %.4f / %.4f"
      % (COMMUNITY_SHARE, LAG_W_CURRENT, LAG_W_PREV))
print("central new deaths:", [round(x, 1) for x in dcent])
print("width targets     : all %s  recent %s (bias %s, n %s)  -> %s"
      % ([round(x, 4) for x in ALL_RMS], [round(x, 4) for x in REC_RMS],
         [round(x, 4) for x in REC_BIAS], REC_N,
         [round(x, 4) for x in WIDTH_TARGET_LOGSD]))
print("width calibration : rate_scale %.4f  noise_scale %.4f  -> implied block noise %.4f/week"
      % (RATE_SCALE, NOISE_SCALE, BLOCK_NOISE * NOISE_SCALE))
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
