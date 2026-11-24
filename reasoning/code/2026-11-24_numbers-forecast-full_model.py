#!/usr/bin/env python3
"""
2026-11-24 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 2: MODEL + CSV.

ONE joint predictive distribution over the four blocks; the CSV reports its marginal
quantiles.  Forecast target: REPORTED CONFIRMED cases and deaths in the DRC national
series (national_cumulative_confirmed_cases / _deaths).

ARCHITECTURE: unchanged from the 2026-11-17 round -- a single NATIONAL component with an
EWMA level and a trend shrunk almost to zero, with the provincial shares retained only to
target province-specific reporting artefacts.  That architecture was adopted last round
after a walk-forward backtest showed that carrying trend hurts at every horizon; it is
re-validated this round on the RE-CUT (Friday-ending) weekly series in
..._ratecheck.py, where an EWMA(lambda=0.50, six blocks) with r = 0 is again the best of
sixteen estimators pooled over h = 1..4 (rms 0.1587) and the error again rises
monotonically with the amount of trend carried (0.15*sl4 -> 0.1635, 0.30*sl4 -> 0.1725,
0.45*sl4 -> 0.1851, full -> 0.2898), with a lag-1 autocorrelation of the national weekly
log change of -0.1823.

WHAT CHANGED THIS ROUND (all documented beside the constant that carries it):
 1. The anchor is a FRIDAY (2026-11-20), so the weekly blocks are re-cut Friday-ending
    and the +1 block is NINE days (Sat 21 Nov -> Sun 29 Nov).  The day-of-week term for
    that block is almost exactly neutral (0.9989) because nine days starting on a
    Saturday contain two heavy Sundays and two light Saturdays.
 2. All seven national rate estimators are now NEGATIVE (-6.3% to -0.01% per week,
    mean -2.86%) where last round three of seven were positive, so the same
    backtest-set shrink produces a slightly more negative carried rate.
 3. kappa: the standing selection rule (lowest walk-forward rms) picks `mean3` = 0.5319.
 4. Width: the RECENT scored record is used RAW, without removing its mean log ratio.
    Last round removed it because the bias was this model family projecting declines that
    did not arrive and the architecture had just been changed to stop doing that; there
    is no architecture change this round, so the recent record's errors -- bias included
    -- are the right calibration input for the family that produced them.
 5. A7 is RE-TARGETED from Tshopo (1.6% of the anchor block, laboratory constraint no
    longer reported) to Haut-Uele (4.7%), where the Isiro treatment centre announced a
    total strike from 21 November, i.e. inside the +1 block.
 6. A6 is RAISED at +1 because its cause is already OBSERVED inside the +1 block.
 7. A9 is RAISED: three newly affected provinces now have confirmed cases and
    treatment/laboratory capacity under visible strain.

Method references (methods only; no outbreak number is taken from them):
 * Chowell, Tariq & Hyman, BMC Medicine 2019;17:164 -- sub-epidemic wave framework.
 * Roosa, Tariq, Yan, Hyman & Chowell, J R Soc Interface 2020;17:20200447 -- damped
   (rather than saturating) growth rates for short-term DRC Ebola forecasts.
 * Worden, Wannier, Hoff et al., PLoS Negl Trop Dis 2019;13(8):e0007512 -- Monte-Carlo
   percentile predictive intervals for reported Ebola counts.

Inputs : reasoning/code/2026-11-24_numbers-forecast-full_frame.json
         reasoning/code/2026-11-24_numbers-forecast-full_ratecheck.json
         reasoning/code/2026-11-24_numbers-forecast-full_kappacheck.json
         reasoning/code/2026-11-24_numbers-forecast-full_scoreprior.json
Outputs: forecasts/numbers/2026-11-24_full.csv
         reasoning/code/2026-11-24_numbers-forecast-full_sim.json

Run: /usr/bin/python3 -I reasoning/code/2026-11-24_numbers-forecast-full_model.py
"""
import json, math, os, csv
import numpy as np

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-11-24_numbers-forecast-full_frame.json")
RCHK  = os.path.join(ROOT, "reasoning/code/2026-11-24_numbers-forecast-full_ratecheck.json")
KCHK  = os.path.join(ROOT, "reasoning/code/2026-11-24_numbers-forecast-full_kappacheck.json")
SCORE = os.path.join(ROOT, "reasoning/code/2026-11-24_numbers-forecast-full_scoreprior.json")
SIM   = os.path.join(ROOT, "reasoning/code/2026-11-24_numbers-forecast-full_sim.json")
CSVO  = os.path.join(ROOT, "forecasts/numbers/2026-11-24_full.csv")

F = json.load(open(FRAME))
R = json.load(open(RCHK))
K = json.load(open(KCHK))
S = json.load(open(SCORE))

ANCHOR_DATE  = F["anchor"]["date"]
ANCHOR_CASES = F["anchor"]["cases"]
ANCHOR_DEATH = F["anchor"]["deaths"]
HZ           = F["horizons"]
BLOCK_DAYS   = [h["block_days"] for h in HZ]          # [9, 7, 7, 7] this round
H            = len(BLOCK_DAYS)
PROVS        = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# ==================================================================================
# NAMED JUDGEMENT CALLS
# ==================================================================================
N_PATHS = 400_000
SEED    = 20261124

# ---------------------------------------------------------------------- the LEVEL
# LEVEL_BLOCKS / LEVEL_LAMBDA: the backtest winner, re-confirmed on the re-cut
# Friday-ending series.  Pooled over h = 1..4 across 42 scored predictions, an EWMA of
# ln(weekly block) over the last six blocks with newest weight 0.50 and NO trend scored
# rms 0.1587, the lowest of the sixteen estimators in ..._ratecheck.py; plain persistence
# scored 0.1759 and full trend extrapolation 0.2898.
LEVEL_BLOCKS = 6
LEVEL_LAMBDA = 0.50

# ----------------------------------------------------------------------- the RATE
RATE_ESTIMATORS = ("loglin3", "loglin4", "loglin6", "loglin8", "pace14", "pace21", "pace28")

# RATE_SHRINK = 0.15, UNCHANGED from the 2026-11-17 round and set by the same rule.
# The backtest's pooled optimum is again ZERO: r = 0 is the best at h = 1 (0.1294), h = 2
# (0.1607), h = 3 (0.1730) and h = 4 (0.1743), and the next-best non-zero shrink carried
# on the four-block slope is 0.30*sl6 (pooled 0.1621) followed by 0.15*sl4 (0.1635).
# 0.15 is kept rather than 0.00 for the same two reasons as last round: so the central
# path is not literally flat by construction, and so the directional evidence has
# somewhere to land.  THIS round that evidence is one-sided DOWN for the first time --
# all seven estimators are negative (r_hat = -0.0286/week against -0.0160 last round) --
# so the same shrink produces a carried rate of about -0.43%/week.  That is still, in
# honesty, a tilt inside the noise: ..._sensitivity.py shows that moving the shrink
# across 0.00..1.00 moves cumulative cases at +4 by under 1%.
RATE_SHRINK = 0.15
PHI         = 0.90          # geometric damping of the carried rate, per week

HALFWEEK_CALIBRATION = True  # an observed weekly TOTAL is the integral of the rate over
                             # that week, not the rate at its end point.

# ------------------------------------------- day-of-week, for the 9-day +1 block
# The anchor is a FRIDAY, so +1 spans NINE days (Sat 21 Nov -> Sun 29 Nov) and contains
# two Saturdays (the lightest reporting day, factor 0.840) and two Sundays (the heaviest,
# 1.140).  Those nearly cancel: the raw nine-day mean factor is 0.9978.  Factors come
# from the frame (35-day window; the 2026-11-02 calendar hole still costs one Monday and
# one Tuesday).  Each factor rests on 4-5 observations, so the block multiplier is shrunk
# HALFWAY to 1.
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
#     Basis, all in-repo: a providers' strike at Tchomia (Ituri) reported on 15, 16, 17,
#     18 and 20 November; the Bavamazuwa 2 point of control inactive on 16 November over
#     two months of per-diem arrears; a providers' strike in Bas-Uele on 17 November and a
#     "greve seche" on 20 November that prevented the swabbing of a body intercepted at
#     the Pk25 Koteli control point; WHO corroborating for 15 November that strikes over
#     unpaid salaries affected health workers and point-of-control staff in Bas-Uele,
#     Ituri (Tchomia and Kasenyi) and Tshopo; and the vaccination/growth-monitoring/
#     antenatal activities of Tshopo's public establishments stopped by a health-agent
#     strike on 16 November.
#     RAISED 0.30 -> 0.35 this round, on BREADTH rather than on any single stoppage: in
#     the ten days to the cutoff the in-repo screened research records simultaneous
#     service stoppages in seven named localities across five provinces -- Tchomia and
#     Lwemba (Ituri), Butembo/Katwa/Musienene treatment and transit centres (North Kivu,
#     an unlimited strike from 12 November still reported on 22 November), Buta and the
#     Pk25 Koteli control point (Bas-Uele), Bafwasende (Tshopo, services interrupted more
#     than three weeks), Isiro (Haut-Uele, from 21 November) -- together with 7 of 17
#     public health centres and four private health posts closed in the Mambasa-Centre
#     health zone of Ituri, one health centre burnt at Niania and one closed at Bafwakoa.
#     Raising A1 widens the LEFT tail; by construction (re-centring, see below) it cannot
#     and does not move the published median.
A1_P, A1_LO, A1_HI = 0.35, 0.82, 0.97
# A2  additive backlog / harmonisation lump.  Sized on the ONE unambiguous lump in this
#     series, 2026-07-22 (dC = 369, dD = 236).  Probability unchanged.
A2_P, A2_LO, A2_HI = 0.05, 60.0, 320.0
A2_DEATH_RATIO     = 236.0 / 369.0
# A3  persistent DETECTION catch-up.  HELD at 0.10.  National laboratory throughput did
#     not step up again in the anchor week (577.5 samples/day against 584.2 the week
#     before) but it HELD the 29% step it took the week before, and 19 November printed
#     753 samples, the largest single testing day in the parsed series.  A further step
#     would convert into reported cases.
A3_P, A3_LO, A3_HI = 0.10, 1.03, 1.15
# A4  persistent ASCERTAINMENT catch-up.  HELD at 0.10, deliberately NOT raised although
#     the suspected-cases-in-isolation pool jumped again, 1125 -> 1812 per day (+61%),
#     with 2079 and 2036 on 19-20 November.  Against raising it: the laboratory
#     composition of exactly those days shows the extra pool resolving as NEGATIVES --
#     North Kivu returned 2.7% positivity on 113 new samples and 0% on 130 follow-up
#     controls on 19 November and 4% on 128 new samples on 20 November -- so the bigger
#     pool is not visibly a reservoir of future confirmations.  Both readings are
#     recorded; the artefact keeps last round's size.
A4_P, A4_LO, A4_HI = 0.10, 1.03, 1.15
# A5  reporting-calendar slippage.  HELD at 0.08: the anchor week has all seven reporting
#     days and the INSP narrative case total equals the CSV weekly total EXACTLY (446).
#     The only narrative/CSV disagreement in the week is two deaths on 16 November
#     (narrative 39, CSV 37), recorded and not smoothed.  The 2026-11-02 calendar hole is
#     now 18 days behind the anchor.
A5_P = 0.08
# A6  Ituri suppression, applied to Ituri's share of the national block.  RAISED to 0.70
#     at +1 because the cause is ALREADY OBSERVED inside the +1 block, not forecast:
#     heavy fighting between the army and the CRP in Djugu territory from 21-22 November
#     trapped a WHO/partner response team in the maternity ward of a hospital in the
#     Mangala health zone for close to 48 hours (evacuated to Bunia the evening of
#     23 November), with hospital activities and the wider response reported disrupted;
#     the Tchomia strike was still reported on 20 November; every health facility of the
#     Lwemba health area (Mambasa) suspended services after death threats (16-20 Nov);
#     the Avakubi point of control (Nia-Nia) remained closed for insecurity; and four of
#     the six reporting treatment centres of the Bunia area were in confirmed stock-out
#     of biohazard bags, chlorine and ceftriaxone on 17-18 November.
A6_P, A6_CONT_P, A6_CONT2_P = 0.70, 0.55, 0.30
A6_LO, A6_HI                = 0.86, 1.00
A6_CONT_SHRINK, A6_CONT2_SHRINK = 0.70, 0.45
# A7  RE-TARGETED this round from Tshopo to HAUT-UELE.  Tshopo is 1.6% of the anchor
#     block and the Kisangani laboratory constraint is no longer reported, so the old
#     target is immaterial.  The live province-specific reporting risk is Haut-Uele
#     (4.7% of the block): the staff of the Isiro Ebola treatment centre announced on
#     19 November a "greve seche" (total strike) to begin on Saturday 21 November over
#     unpaid August-November salaries, suspending their services until a satisfactory
#     response (Radio Okapi, 20 November 2026, via data/web_research/
#     effectiveness_summary.json); no outlet reports whether it actually began, and no
#     government response is reported, which is why the probability is 0.50 and not
#     higher.  Corroborating strain in the same province: 59 cumulative infected
#     front-line personnel (16 Nov), community refusal of decontamination at Watsa
#     (15-16 Nov), post-mortem swabbing blocked by community resistance at Boma Mangbetu
#     (17 Nov), and a follow-up rate of 77.4-78.2% on 19-20 November, the national low.
A7_P, A7_CONT_P = 0.50, 0.40
A7_LO, A7_HI    = 0.60, 1.00
A7_CONT_SHRINK  = 0.60
A7_TARGET       = "Haut-Uele"
# A8  control degradation -> MORE reported cases one to two generations later, so +2..+4
#     only.  HELD at 0.25.  Basis this round: ring opening and decontamination in North
#     Kivu blocked by security on the Mabalako-Aloya axis and west of Kalunguta, with
#     only three of 24 identified households decontaminated on 17 November and the same
#     blockage repeated on 18 November; the safeguarding complaint mechanism known in
#     only three of North Kivu's 34 health zones (8.8%) on 17-19 November; the
#     continuity-of-care pillar reporting no functional triage, no emergency service, no
#     personal protective equipment and no absenteeism contingency across its North Kivu
#     facilities (17 Nov); the national contact-follow-up rate stuck at 81-85% against a
#     95% threshold all week; and bodies being moved between localities of the epicentre
#     (18 Nov).  AGAINST a larger A8: Ituri's own ring opening recovered to 74.1% on
#     15 November and household decontamination ran 96.3% / 89.7% / 94.2% on 15, 17 and
#     20 November, and contact follow-up did not deteriorate further.
A8_P          = 0.25
A8_LO, A8_HI  = 1.03, 1.20
A8_EXP        = (0.0, 1.0, 1.5, 1.9)
# A9  geographic frontier re-opening, additive and small, +2..+4 only.  RAISED from 0.15
#     to 0.20 and the size from U(5,35) to U(5,40).  Basis: Nord-Ubangi, which had no
#     treatment capacity of its own in October, held 27-29 patients including 13 confirmed
#     cases in isolation at 160% and then 125% bed occupancy on 17-20 November while its
#     standard treatment centre was still being fitted out and a temporary isolation tent
#     was being installed at Ngama; Bas-Uele's Buta laboratory reported overheating
#     premises, no cold chain, 26 samples awaiting processing and, on 20 November, seven
#     of 19 new samples declared non-conforming and two forwarded to Isiro; Sud-Ubangi
#     validated an inbound alert from the Republic of the Congo at the Dongo river
#     crossing (16 Nov); and North Kivu notified its first confirmed case in the Kibirizi
#     health zone (Kanyabayonga, Rutshuru), a new health zone at the southern edge of the
#     outbreak, on 22-23 November (Actualite.cd, 23 November 2026, via
#     data/web_research/acceptance_summary.json).
A9_P, A9_LO, A9_HI = 0.20, 5.0, 40.0
A9_FROM_BLOCK      = 1                    # index 1 = horizon +2

# --------------------------------------------------------------------------- deaths
# kappa = confirmed deaths per confirmed case in the SAME anchor-aligned weekly block.
KAPPA_ESTIMATOR = "mean3"   # CHOSEN BY THE WALK-FORWARD BACKTEST in ..._kappacheck.py
                            # under the SAME selection rule the last four rounds used
                            # (lowest rms log error): mean3 scores 0.0796 over 14
                            # one-block-ahead tests, against mean4 0.0799, mean6 0.0804,
                            # ewma35 0.0810 and `all` 0.0812.  Value now 0.53193.
                            # HONESTY: the top five estimators are separated by 2% of rms
                            # and their values span 0.5150-0.5319 (3.3%); mean4 wins on
                            # mean ABSOLUTE log error (0.0615 against 0.0625).  This is
                            # the least well-identified judgement in the forecast and the
                            # reason the deaths fan is uniformly wider than the cases fan.
# Case->death lag.  A community death confirmed by post-mortem swab is notified as a case
# and as a death on the SAME day; only treatment-centre deaths lag.  The community share
# of the anchor week's confirmed deaths was 149/245 = 60.8% on all seven parsed days,
# against 62.6%, 64.7% and 67.6% in the three weeks before -- a continuing slow fall, so
# the effective lag keeps lengthening slightly.  SAME_BLOCK_CENTRE_FRACTION is the share
# of treatment-centre deaths whose case was confirmed inside the same block; 0.40 is
# carried unchanged from last round, so the weights move with the data and not with a new
# judgement.
SAME_BLOCK_CENTRE_FRACTION = 0.40
KAPPA_RW_SD   = 0.050       # kappa is MEAN-REVERTING: one-block-ahead log churn 0.1224
                            # but the sd of its log LEVEL over the last eight blocks is
                            # only 0.0787.  Carrying the whole churn as a random walk
                            # would give kappa a four-block sd of 0.24, three times its
                            # observed level dispersion, so only part of it is a walk.
KAPPA_TRUNC   = (0.34, 0.70)  # asserted below to contain every observed block

# ------------------------------------------------------------- median handling
# RECENTRE_TO_CENTRAL_PATH = True, kept, for the reason argued at length last round: A3
# and A4 are ratchets and A8/A9 are one-sided up, while the downward artefacts A1/A6/A7
# are already inside LEVEL (which is an EWMA of blocks printed under strike conditions),
# so letting the simulated median float would convert artefact skew into a silent trend
# assumption.  Re-centring is the correction for that double count; the skew survives as
# a fatter right tail.  The scored record supports keeping it this round: the published
# medians of the last four rounds have a mean log ratio of -0.050 at +1 (slightly HOT,
# not cold), so there is no longer a low-bias argument for letting the median drift up.
RECENTRE_TO_CENTRAL_PATH = True
MEDIAN_DRIFT_CAP = 0.06

# ---------------------------------------------------------------- WIDTH CALIBRATION
# Target predictive log sd by horizon = a 50/50 VARIANCE blend of two scored records,
# both computed from published CSVs in this repository:
#   (a) the WHOLE record of this task (frame.json score_summary): rms log error of the
#       published median, 0.1845 / 0.2651 / 0.2788 / 0.3264 at +1..+4 over n = 36/34/32/30.
#   (b) the RECENT record (scoreprior.json, day-of-week-aware completion of partly
#       observed blocks): last 8 scored +1s and last 6 rounds at +2..+4,
#       0.1356 / 0.1411 / 0.1051 / 0.0946, used RAW this round.
# WIDTH_DEBIAS_RECENT = False is the ONE change to the width machinery.  Last round
# removed the recent record's mean log ratio because that bias was this model family
# projecting declines that did not arrive and the architecture had just been changed to
# stop doing that; the correction was a one-off tied to an architecture change.  There is
# no architecture change this round, so the recent record's errors -- bias included --
# are the right calibration input for the family that produced them.  It costs almost
# nothing: the de-biased variant would give 0.155/0.212/0.237/0.262 against the published
# 0.162/0.212/0.237/0.262, because at +3 and +4 the minimum step binds either way.
# The minimum step binds at +3 and +4 and is what stops a thin recent sample (n = 8 and
# n = 6) from NARROWING the fan with horizon, which no mechanism supports in a series
# whose direction is not identified.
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
    "generated_by": "reasoning/code/2026-11-24_numbers-forecast-full_model.py",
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
