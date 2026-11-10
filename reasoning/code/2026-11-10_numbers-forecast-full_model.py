#!/usr/bin/env python3
"""
2026-11-10 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 2: MODEL + CSV.

ONE joint predictive distribution over the four blocks; the CSV reports its marginal
quantiles.  Model family unchanged from the 2026-10-13 .. 2026-11-03 rounds: a
damped-rate sub-epidemic MIXTURE over five provincial components of *reported confirmed
cases*, a short-lag case->death coupling, and named reporting artefacts.  Every judgement
call is a named constant with a documented in-repo basis; no forecast value is typed in.

Method references (methods only; no outbreak number is taken from them):
 * Chowell, Tariq & Hyman, BMC Medicine 2019;17:164 -- sub-epidemic wave framework.
 * Roosa, Tariq, Yan, Hyman & Chowell, J R Soc Interface 2020;17:20200447 -- damped
   (rather than saturating) growth rates for short-term DRC Ebola forecasts.
 * Worden, Wannier, Hoff et al., PLoS Negl Trop Dis 2019;13(8):e0007512 -- Monte-Carlo
   percentile predictive intervals for reported Ebola counts.

Inputs : reasoning/code/2026-11-10_numbers-forecast-full_frame.json
         reasoning/code/2026-11-10_numbers-forecast-full_kappacheck.json
Outputs: forecasts/numbers/2026-11-10_full.csv
         reasoning/code/2026-11-10_numbers-forecast-full_sim.json

Run: /usr/bin/python3 -I reasoning/code/2026-11-10_numbers-forecast-full_model.py
"""
import json, math, os, csv, sys
import datetime as dt
import numpy as np

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-11-10_numbers-forecast-full_frame.json")
KCHK  = os.path.join(ROOT, "reasoning/code/2026-11-10_numbers-forecast-full_kappacheck.json")
SIM   = os.path.join(ROOT, "reasoning/code/2026-11-10_numbers-forecast-full_sim.json")
CSVO  = os.path.join(ROOT, "forecasts/numbers/2026-11-10_full.csv")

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
SEED    = 20261110

PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# --- level construction -----------------------------------------------------------
# EWMA over the FOUR most recent parsed provincial weekly blocks (weeks ending
# 2026-10-17, -10-24, -10-31, -11-07), each older block detrended FORWARD to the anchor
# week before averaging.  The anchor week keeps half the weight.
TREND_WEIGHTS        = (0.08, 0.15, 0.27, 0.50)   # oldest -> anchor week
SMALL_BLOCK_FLOOR    = 0.5                        # keeps log() finite for a zero block
HALFWEEK_CALIBRATION = True                       # an observed weekly TOTAL is the
                                                  # integral of the rate over the week

# DETREND_WITH -- CHANGED THIS ROUND, and it is the single most consequential change.
# The 2026-10-13 .. 2026-11-03 rounds detrended the older blocks forward at the SHRUNK
# rate r while the blocks themselves were generated at something closer to the unshrunk
# r_hat.  When r_hat is strongly negative (Ituri: -0.105/week) and r is shrunk towards
# zero, that systematically lifts the EWMA level ABOVE the anchor block -- last round it
# put the +1 median at 507.5 cases/week when the anchor block was 503 and the realised
# week came in at 453.  Detrending with r_hat makes the EWMA of a clean log-linear run of
# blocks evaluate to the anchor block itself, which is the behaviour we want: the level
# is an estimate of WHERE the series is, the shrinkage belongs only in WHERE IT IS GOING.
DETREND_WITH = "r_hat"          # "r_hat" (unshrunk, this round) or "r" (shrunk, before)

# --- component weekly log growth rates: shrinkage of THREE estimators ---------------
#   (a) 2-block log slope   ln(b3/b1)/2      -- most recent, most boundary-sensitive
#   (b) 4-block OLS slope on ln(block)       -- uses the whole parsed provincial history
#   (c) alignment-free rate: first 10 vs last 11 of the 21 days to the anchor, centres
#       1.5 weeks apart; does NOT move when the weekly block boundary moves by a day.
RATE_BLEND_W      = (1/3, 1/3, 1/3)
SHRINK = {
    "Ituri":      0.45,   # Ituri now falls on ALL THREE estimators (-0.106 / -0.099 /
                          # -0.111) and has printed three consecutive weekly declines
                          # (279.4 -> 256.0 -> 234.4 -> 207.1, -26% over three weeks).
                          # Shrunk HARDER than last round (0.55 -> 0.45) because the
                          # province's own laboratory positivity ROSE across the same
                          # week (11.3% on 1 Nov, 11.4% on 3 Nov, 15.1% on 5 Nov, 14.3%
                          # on 6 Nov) while its notification environment deteriorated:
                          # the Kasenyi treatment centre transmitted no case-management
                          # data on 30, 31 Oct and again on 5 Nov because of a strike of
                          # its providers, the three points of control of Nia-Nia did not
                          # function at all on 5 Nov over two months of unpaid wages, and
                          # ring opening in the epicentre fell from 22 of 22 (100%) on
                          # 4 Nov to 15 of 29 (51.7%) on 5 Nov.  Falling counts with
                          # rising positivity is the signature of less testing, not of
                          # less disease, so the measured fall is only half believed.
    "North Kivu": 0.45,   # the three estimators DISAGREE IN SIGN (-0.009 / +0.109 /
                          # -0.080) and net to about zero, so the shrink barely matters;
                          # it is set equal to Ituri's for want of a reason to differ.
                          # NK took 47.8% of the anchor week's parsed confirmations and
                          # its direction is the largest single unknown in this forecast:
                          # its positivity collapsed to 4.7% (14 of 298) on 6 Nov from
                          # 13.8% the day before, but its treatment and transit centres
                          # stood at 90.8% of 434 beds on 5 Nov with 184 of 578 patients
                          # cared for outside them, ring opening ran at 56-67% with a
                          # "significant gap" at Beni, and an ADF attack on the night of
                          # 5-6 Nov emptied an observation centre of high-risk contacts
                          # in Baswagha-Madiwe (Beni territory).  The uncertainty is
                          # carried in RATE_SD["North Kivu"], not in the central rate.
    "Haut-Uele":  0.45,   # a ~25-a-week series with no direction (-0.017 / -0.038 /
                          # +0.036); reporting partial and the providers were threatening
                          # to strike for want of payment on 5 Nov, with only two of the
                          # province's eight treatment centres meeting standards and the
                          # Magambe point of control at a standstill.
    "Tshopo":     0.12,   # 14.0 -> 3.9 -> 15.1 -> 2.4 across the four blocks: the slope
                          # is noise, so almost all of it is shrunk away.  What Tshopo's
                          # low anchor week DOES rest on is a hard capacity limit -- the
                          # Kisangani laboratory was in stock-out of Ebola buffer reagent
                          # on 5 Nov with two modules of its Radione platform out of order
                          # and close to running out of diesel -- which is carried as the
                          # A7 artefact, not as a rate.
    "Other":      0.00,   # at most 2 cases a week in the parsed narrative: no slope.
}
OTHER_RATE_FLOOR  = +0.020      # the geographic frontier has not closed (Nord-Ubangi and
                                # Sud-Ubangi remain affected and were still transmitting
                                # NO alert data at all in the anchor week), so the
                                # component is not projected to extinction
TSHOPO_RATE_FLOOR = -0.20       # Tshopo's reported count is laboratory-capped, not
                                # transmission-capped: two confirmed cases who absconded
                                # from Bafwasende were still to be found on 4 Nov, the
                                # 84th confirmed case had refused hospitalisation for
                                # eight days, and response activities in Bafwasende have
                                # been suspended for insecurity since 5 Nov.  The
                                # component is therefore not allowed to run to zero.
RATE_SD   = {"Ituri": 0.104, "North Kivu": 0.185, "Haut-Uele": 0.215,
             "Tshopo": 0.320, "Other": 0.330}     # NK widened 0.176 -> 0.185: its three
                                                  # estimators disagree in sign this round
RATE_TRUNC = (-0.55, 0.50)
PHI       = {"Ituri": 0.90, "North Kivu": 0.88, "Haut-Uele": 0.85,
             "Tshopo": 0.85, "Other": 0.85}      # geometric damping of r per week.
                                                 # NK relaxed 0.86 -> 0.88: with r_NK at
                                                 # about zero there is nothing to damp,
                                                 # and harder damping would only pretend
                                                 # to knowledge of a turning point.
PHI_SD    = 0.045

SIGMA_COMMON_RATE = 0.078   # persistent national rate shock shared by all components
SIGMA_COMMON_LEVEL = 0.052  # spread of NINE independent level estimators computed from
                            # the CSV alone: anchor week 453.0, 14-day pace 478.0, 21-day
                            # 488.3, 28-day 485.5, 3-block log-linear 460.1, 4-block
                            # 473.0, 6-block 483.3, 8-block 487.6, 10-block 455.3 -> sd
                            # of logs 0.028, range ln(488.3/453.0) = 0.075; the midpoint
                            # of the two is used.  Tighter than last round's 0.078
                            # because the estimators now agree more closely.
SIGMA_COMP_LEVEL  = {"Ituri": 0.065, "North Kivu": 0.085, "Haut-Uele": 0.150,
                     "Tshopo": 0.280, "Other": 0.340}
                            # Ituri widened 0.060 -> 0.065 and Tshopo 0.240 -> 0.280: the
                            # anchor week's provincial split rests on SIX parsed INSP
                            # reporting days, not seven -- there is no reporting day of
                            # 2 November 2026 at all -- rescaled to the CSV weekly total.

# --- per-block process noise (independent across blocks) --------------------------
BLOCK_NOISE_COMMON = 0.098  # the national weekly log residual about a log-linear fit to
                            # the last EIGHT closed blocks is 0.081 (computed in
                            # ..._validate.py); inflated ~20% for out-of-sample use
BLOCK_NOISE_COMP   = {"Ituri": 0.062, "North Kivu": 0.095, "Haut-Uele": 0.170,
                      "Tshopo": 0.300, "Other": 0.380}

# --- day-of-week composition of the +1 bridging block ------------------------------
# The anchor is a SATURDAY, so +1 spans 8 days, Sun 8 Nov - Sun 15 Nov, and carries TWO
# Sundays.  Sunday is the heaviest reporting day in this series (factor 1.184 over the
# last five weeks, against 0.839 on Saturday).  The raw factor is shrunk halfway to 1
# because it rests on only 4-5 single-day observations per weekday -- and this round the
# 35-day window is used rather than 28, because the 2 Nov gap destroys BOTH the Monday
# and the Tuesday single-day increment of the anchor week.
DOW_ADJUST_ON     = True
DOW_ADJUST_SHRINK = 0.50

# --- named reporting artefacts (NONE of A1-A7 is applied to the central path) ------
A1_P, A1_LO, A1_HI = 0.30, 0.82, 0.97    # transient reporting suppression, not given
                                         # back.  Raised from 0.26: four provinces were
                                         # carrying industrial action at the anchor.
A2_P, A2_LO, A2_HI = 0.05, 60.0, 320.0   # additive backlog / harmonisation lump (cases)
A2_DEATH_RATIO     = 236.0 / 369.0       # the one unambiguous single-day lump in the
                                         # series, 22 Jul 2026: dC=369 / dD=236
A3_P, A3_LO, A3_HI = 0.07, 1.03, 1.15    # persistent national DETECTION catch-up.  CUT
                                         # from 0.09: national samples analysed per day
                                         # ran 445.6 -> 494.0 -> 448.8 -> 453.8 across
                                         # the four weeks to the anchor (flat), while
                                         # positivity FELL 0.139 -> 0.167 -> 0.166 ->
                                         # 0.146.  The same testing effort finding a
                                         # smaller positive fraction is the opposite of
                                         # detection catching up.
A4_P, A4_LO, A4_HI = 0.05, 1.03, 1.15    # persistent ASCERTAINMENT catch-up.  Mean
                                         # suspected cases in isolation went 911.1 ->
                                         # 1036.3 -> 1011.7 -> 1014.8: the leading pool
                                         # is flat, so no catch-up is expected.
A5_P               = 0.12                # reporting-calendar slippage at a block
                                         # boundary: one reporting day's worth of counts
                                         # lands in the next block instead of its own.
                                         # Raised from 0.10 on direct evidence: the CSV
                                         # carries NO ROW AT ALL for 2026-11-02 and the
                                         # 3 Nov row absorbs both days (the external
                                         # ECDC and pathogens.vm.cesnet.cz dashboards
                                         # show the same hole, so it is a real missing
                                         # INSP reporting day, not an in-repo omission).
                                         # It is applied at EVERY boundary, including
                                         # into the +1 block out of the anchor week
                                         # (whose last day, Sat 7 Nov, printed the
                                         # week's lowest count, 42, which INSP itself
                                         # called "a 42.3% decrease on the previous
                                         # day") and out of the +4 block past the end of
                                         # the window.  Symmetric treatment keeps the
                                         # artefact from drifting the later medians up.
# A6: the responder-pay dispute in ITURI, which HARDENED during the anchor week.  In-repo
# record (INSP, via data/context-summaries + data/npi-summaries): the Kasenyi treatment
# centre transmitted no case-management data on 30 and 31 Oct and AGAIN on 5 Nov because
# of a strike of its providers; on 5 Nov the three points of control of the Nia-Nia health
# zone did not function at all because of a claim for two months of unpaid wages, and the
# strike was disrupting infection-prevention activities at Mangala.  This is a
# NOTIFICATION artefact -- it depresses reported confirmations without changing
# transmission -- so it is a multiplier on Ituri, not a change in rate.
A6_P               = 0.62                # 0.55 -> 0.62: the action widened, not settled
A6_MULT_LO, A6_MULT_HI = 0.86, 1.00
A6_CONT_P          = 0.55                # carries into +2
A6_CONT_SHRINK     = 0.5
A6_CONT2_P         = 0.30                # and, more weakly, into +3
A6_CONT2_SHRINK    = 0.25
# A7: laboratory supply and equipment constraint, now TSHOPO ONLY.  INSP for 5 Nov reports
# that the Kisangani laboratory faces a stock-out of Ebola buffer reagent, that two
# modules of its Radione platform are out of order and that it is close to running out of
# diesel.  Last round's North Kivu leg is DROPPED: the Beni and Butembo laboratories
# analysed 232 samples on 5 Nov and 298 on 6 Nov, which is their normal throughput, so
# there is no longer evidence of a North Kivu laboratory constraint.
A7_P               = 0.45
A7_TS_LO, A7_TS_HI = 0.70, 1.00
A7_CONT_P          = 0.45
A7_CONT_SHRINK     = 0.5
# A8 (NEW this round): CONTROL DEGRADATION -- an UPWARD artefact on +2, +3 and +4 only.
# The anchor week ended with a sharp loss of case-finding and contact-tracing capacity:
#   * national contact follow-up 86.6% (30 Oct) -> 84.0% (1 Nov) -> 83.9% -> 82.7% ->
#     82.6% (5 Nov) -> 75.4% (6 Nov), a 7.2-point fall in one day, and the number of
#     contacts UNDER follow-up fell from 38 054 to 33 053 (-13%) on the same day;
#   * ring opening in the Ituri epicentre fell from 22 of 22 (100%) on 4 Nov to 15 of 29
#     (51.7%) on 5 Nov; in North Kivu 9 of 16 rings (56.3%) were opened on 5 Nov with
#     7 of 19 households decontaminated, and on 6 Nov coverage stayed low at Katwa,
#     Butembo and Beni with 8 of 26 households done;
#   * an ADF attack during the night of 5-6 Nov caused the flight of patients, among them
#     high-risk Ebola contacts, from an observation centre in Baswagha-Madiwe (Beni
#     territory), the province's main transmission focus;
#   * response activities in the Bafwasende health zone (Tshopo) have been suspended for
#     insecurity since 5 Nov, its contact-follow-up data unavailable;
#   * strikes paralysing care province-wide in Bas-Uele and public-establishment agents on
#     strike in Tshopo (46.1% contact follow-up, the country's lowest).
# Transmission missed now surfaces as reported cases about one to two generations later,
# i.e. from +2 onwards, which is also exactly where the scored record says this model
# family has been biased LOW (h+2 +13%, h+3 +24%, h+4 +30% over the last six rounds).
# A8 is applied like every other artefact -- inside the simulation, BEFORE the median is
# re-centred on the documented central path.  The published median therefore stays exactly
# on the deterministic central path and A8 shows up where it belongs: as an asymmetric
# widening of the UPPER half of the fan at +2, +3 and +4.  The recentring factor printed
# by this script records how much of the distribution's skew A8 and A1 together account
# for.  The same path's draw is reused at every horizon (one deterioration, carried
# forward and compounding), so A8 is also a source of positive dependence ACROSS horizons.
# Size: the 6 November fall is partly a province failing to TRANSMIT -- Ituri reported
# 8 956 of 11 1xx contacts seen on 6 Nov against 13 378 of 15 229 on 4 Nov, and
# Bafwasende's contact-follow-up data were simply unavailable -- so only part of it is a
# real loss of control.  A8 is therefore kept small enough that it moves the published
# MEDIAN by at most a few per cent (the re-centring factors printed by this script are
# the check) and lives almost entirely in the upper half of the fan.
A8_P               = 0.25
A8_LO, A8_HI       = 1.03, 1.20          # multiplier at +2
A8_EXP             = (0.0, 1.0, 1.5, 1.9)  # exponent applied at +1..+4 (zero at +1)

# --- deaths -----------------------------------------------------------------------
# 64.0% of the anchor week's parsed confirmed deaths were community deaths confirmed by
# post-mortem swab (64 of 100 over the four days the INSP national sentence covers),
# against 67.9% the week before: such a death is notified as a case and as a death on the
# SAME day, so only the treatment-centre share lags.  The weights follow that split, with
# a small allowance for treatment-centre deaths of cases confirmed inside the same block.
LAG_W_CURRENT, LAG_W_PREV = 0.78, 0.22   # 0.80/0.20 last round; the community share fell
KAPPA_ESTIMATOR   = "mean6"              # CHOSEN BY THE WALK-FORWARD BACKTEST in
                                         # ..._kappacheck.py: lowest rms log error
                                         # (0.0757) AND lowest mean absolute log error
                                         # (0.0649) of ten estimators over 15 one-block-
                                         # ahead tests.  Last round's choice
                                         # ("published_hedge") now ranks 6th by rms, and
                                         # deaths were the larger of last round's two
                                         # misses, so the estimator is re-chosen on the
                                         # backtest rather than defended.
KAPPA_COMMON_SD    = 0.075
KAPPA_RW_SD        = 0.048
KAPPA_TRUNC        = (0.34, 0.70)        # comfortably contains all 21 observed blocks
RECENTRE_TO_CENTRAL_PATH = True

# --- WIDTH CALIBRATION (new this round) --------------------------------------------
# Every published round of this task has now been scored (see
# ..._scoreprior.py / ..._fit.py).  The root-mean-square log error of the published
# MEDIAN, by horizon and over ALL rounds, is the natural target for the predictive log
# standard deviation of a calibrated forecast:
#
#     h+1 0.194 (n=32)   h+2 0.279 (n=30)   h+3 0.294 (n=28)   h+4 0.348 (n=26)
#
# and the empirical coverage says the long horizons have been too WIDE, not too narrow:
# cov90 was 1.00 at h+3 and 0.92 at h+4 against a nominal 0.90, and 1.00 at h+2, h+3 and
# h+4 over the last six rounds.  The targets below are the scored rms error, rounded up a
# little at +3 and +4 because the record there is thin (n=28, 26) and because the
# control situation at the anchor is deteriorating rather than stable.  Two scalars --
# one on the RATE dispersion (which compounds with horizon) and one on the per-block
# process noise (which does not) -- are solved for so the simulated marginal log sd of
# NEW CASES matches this vector.  Nothing else about the model is tuned to it.
WIDTH_CALIBRATION   = True
WIDTH_TARGET_LOGSD  = (0.190, 0.265, 0.315, 0.365)
WIDTH_SEARCH_PATHS  = 150_000            # paths used inside the calibration probes
WIDTH_SEARCH_BOUNDS = (0.15, 1.60)       # admissible range for each scalar

# ==================================================================================
# 1. Component rates and levels, from the frame
# ==================================================================================
pb = [b for b in F["prov_blocks"] if b["components"]]
assert len(pb) >= 4, "need four parsed provincial weekly blocks"
pb = pb[-4:]
BLOCK_ENDS  = [b["end"] for b in pb]
COMP_BLOCKS = {p: [max(b["components"][p], SMALL_BLOCK_FLOOR) for b in pb] for p in PROVS}
NAT_BLOCKS  = [b["national_block"] for b in pb]
PROV_DAYS   = [b["days_parsed"] for b in pb]
PROV_RESCALE = [b.get("rescale") for b in pb]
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
    if p == "Tshopo":
        r = max(r, TSHOPO_RATE_FLOOR)
    CENTRAL_R[p]  = r
    RATE_PARTS[p] = {"two_block_slope": slope2, "four_block_ols_slope": slope4,
                     "alignment_free": af, "r_hat": rhat, "shrink": SHRINK[p], "r": r}

L, lam_A = {}, {}
for p in PROVS:
    r_detrend = RATE_PARTS[p]["r_hat"] if DETREND_WITH == "r_hat" else CENTRAL_R[p]
    r = CENTRAL_R[p]
    lv = sum(w * (math.log(v) + r_detrend * k)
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
KAPPA_BASE = K["estimators"][KAPPA_ESTIMATOR]["value_now"]
anchor_week_cases  = F["kappa_blocks"][-1]["cases"]
anchor_week_deaths = F["kappa_blocks"][-1]["deaths"]

# ==================================================================================
# 3. Simulation -- ONE joint predictive distribution over the four blocks
# ==================================================================================
# simulate() returns the joint sample of NEW CASES and NEW DEATHS.  rate_scale and
# noise_scale are the two width-calibration scalars; at (1.0, 1.0) the model runs with
# the dispersions written down above.
def simulate(n, seed, rate_scale=1.0, noise_scale=1.0):
    rng = np.random.default_rng(seed)
    H = len(BLOCK_DAYS)

    eps_common = rng.normal(0.0, SIGMA_COMMON_RATE * rate_scale, n)   # persistent national rate shock
    lev_common = rng.normal(0.0, SIGMA_COMMON_LEVEL, n)               # persistent national level shock

    r_p, phi_p, lam_p = {}, {}, {}
    for p_ in PROVS:
        r = np.clip(rng.normal(CENTRAL_R[p_], RATE_SD[p_] * rate_scale, n) + eps_common,
                    *RATE_TRUNC)
        r_p[p_]   = r
        phi_p[p_] = np.clip(rng.normal(PHI[p_], PHI_SD, n), 0.60, 1.00)
        lvl = L[p_] * np.exp(lev_common + rng.normal(0.0, SIGMA_COMP_LEVEL[p_], n))
        if HALFWEEK_CALIBRATION:
            safe = np.where(np.abs(r) > 1e-9, r, 1e-9)
            cal = (1.0 - np.exp(-safe)) / safe
            lam_p[p_] = lvl / np.where(cal > 1e-6, cal, 1.0)
        else:
            lam_p[p_] = lvl

    a3_live = np.ones(n); a4_live = np.ones(n)
    a6_start = rng.random(n) < A6_P
    a6_cont  = rng.random(n) < A6_CONT_P
    a6_cont2 = rng.random(n) < A6_CONT2_P
    a6_base  = np.ones(n)
    a7_start = rng.random(n) < A7_P
    a7_cont  = rng.random(n) < A7_CONT_P
    a7_ts    = np.ones(n)

    new_cases = np.zeros((n, H))
    for h in range(H):
        dw = BLOCK_DAYS[h] / 7.0
        comp_blk = {}
        for p_ in PROVS:
            r = r_p[p_]
            safe = np.where(np.abs(r) > 1e-9, r, 1e-9)
            comp_blk[p_] = lam_p[p_] * (np.exp(safe * dw) - 1.0) / safe * DOW_MULT[h]
            lam_p[p_] = lam_p[p_] * np.exp(r * dw)
            r_p[p_]   = r * (phi_p[p_] ** dw)

        # --- A6: Ituri responder-pay strike: anchor, +1, +2 and (weakly) +3 ---------
        if h == 0:
            a6_base = np.where(a6_start, rng.uniform(A6_MULT_LO, A6_MULT_HI, n), 1.0)
            a6_mult = a6_base
        elif h == 1:
            a6_mult = np.where(a6_start & a6_cont, 1.0 - (1.0 - a6_base) * A6_CONT_SHRINK, 1.0)
        elif h == 2:
            a6_mult = np.where(a6_start & a6_cont & a6_cont2,
                               1.0 - (1.0 - a6_base) * A6_CONT2_SHRINK, 1.0)
        else:
            a6_mult = np.ones(n)
        comp_blk["Ituri"] = comp_blk["Ituri"] * a6_mult

        # --- A7: Kisangani laboratory supply/equipment constraint, Tshopo only ------
        if h == 0:
            a7_ts = np.where(a7_start, rng.uniform(A7_TS_LO, A7_TS_HI, n), 1.0)
        elif h == 1:
            keep = a7_start & a7_cont
            a7_ts = np.where(keep, 1.0 - (1.0 - a7_ts) * A7_CONT_SHRINK, 1.0)
        else:
            a7_ts = np.ones(n)
        comp_blk["Tshopo"] = comp_blk["Tshopo"] * a7_ts

        # --- per-block process noise (independent across blocks) --------------------
        sc = math.sqrt(BLOCK_DAYS[h] / 7.0) * noise_scale
        sd_common = BLOCK_NOISE_COMMON * sc
        nz_common = rng.normal(0.0, sd_common, n)
        for p_ in PROVS:
            sd_c = BLOCK_NOISE_COMP[p_] * sc
            nz = nz_common + rng.normal(0.0, sd_c, n)
            comp_blk[p_] = comp_blk[p_] * np.exp(nz - 0.5 * (sd_common ** 2 + sd_c ** 2))

        # --- A3 / A4 persistent catch-ups ------------------------------------------
        a3_live = np.where(rng.random(n) < A3_P, a3_live * rng.uniform(A3_LO, A3_HI, n), a3_live)
        a4_live = np.where(rng.random(n) < A4_P, a4_live * rng.uniform(A4_LO, A4_HI, n), a4_live)

        blk = sum(comp_blk.values()) * a3_live * a4_live
        # --- A1 transient suppression ----------------------------------------------
        blk = blk * np.where(rng.random(n) < A1_P, rng.uniform(A1_LO, A1_HI, n), 1.0)
        new_cases[:, h] = blk

    # --- A8 control degradation: one draw per path, compounding across horizons -----
    a8_on = rng.random(n) < A8_P
    a8_m  = np.where(a8_on, rng.uniform(A8_LO, A8_HI, n), 1.0)
    for h in range(H):
        new_cases[:, h] *= a8_m ** A8_EXP[h]

    # --- re-centre so the simulated median reproduces the documented central path ---
    recentre = np.ones(H)
    if RECENTRE_TO_CENTRAL_PATH:
        for h in range(H):
            recentre[h] = central[h] / np.median(new_cases[:, h])
            new_cases[:, h] *= recentre[h]

    # --- A2 additive backlog lump (a lump does not scale with the level) ------------
    a2_cases = np.zeros((n, H))
    for h in range(H):
        a2_cases[:, h] = np.where(rng.random(n) < A2_P, rng.uniform(A2_LO, A2_HI, n), 0.0)
    new_cases = new_cases + a2_cases

    # ------------------------------------------------------------------------------
    # Deaths, derived from the SAME case paths
    # ------------------------------------------------------------------------------
    kap = KAPPA_BASE * np.exp(rng.normal(0.0, KAPPA_COMMON_SD, n))
    weekly_equiv = new_cases / np.array(BLOCK_DAYS) * 7.0
    prev_week = np.full(n, float(anchor_week_cases))
    new_deaths = np.zeros((n, H))
    kappa_path_mean = []
    for h in range(H):
        kap = np.clip(kap * np.exp(rng.normal(0.0, KAPPA_RW_SD * math.sqrt(BLOCK_DAYS[h] / 7.0), n)),
                      *KAPPA_TRUNC)
        kappa_path_mean.append(float(np.mean(kap)))
        lagged = LAG_W_CURRENT * weekly_equiv[:, h] + LAG_W_PREV * prev_week
        new_deaths[:, h] = kap * lagged * (BLOCK_DAYS[h] / 7.0)
        prev_week = weekly_equiv[:, h]
    new_deaths = new_deaths + a2_cases * A2_DEATH_RATIO

    # --- A5 reporting-calendar slippage --------------------------------------------
    # One reporting day's worth of counts lands in the following block instead of its
    # own.  Applied at every boundary: INTO +1 out of the (already observed) anchor week,
    # between the four blocks, and OUT of +4 past the end of the window.  Inside the
    # window it conserves the cumulative on every path.
    slip_in = rng.random(n) < A5_P
    new_cases[:, 0]  += np.where(slip_in, anchor_week_cases / 7.0, 0.0)
    new_deaths[:, 0] += np.where(slip_in, anchor_week_deaths / 7.0, 0.0)
    for h in range(H):
        slip = rng.random(n) < A5_P
        for arr in (new_cases, new_deaths):
            move = np.where(slip, arr[:, h] / BLOCK_DAYS[h], 0.0)
            arr[:, h] -= move
            if h + 1 < H:
                arr[:, h + 1] += move            # otherwise it falls past 2026-12-06

    return (np.maximum(new_cases, 0.0), np.maximum(new_deaths, 0.0),
            recentre, kappa_path_mean)


def logsd_of(arr):
    return np.std(np.log(np.maximum(arr, 1e-6)), axis=0)


# ---------------------------------------------------------------- width calibration
# The marginal log-VARIANCE of new cases at horizon h is, to a very good approximation,
# additive in its three sources:
#
#     V_h(a, b)  ~=  V_h(0, 0)  +  a * R_h  +  b * B_h ,     a = rate_scale^2,
#                                                            b = noise_scale^2
#
# because the rate shock, the per-block process noise and everything else (level spread,
# A1/A2/A6/A7/A8, the day-of-week term) enter the log of the block total additively.
# Three probe simulations therefore pin the whole surface down -- (0,0) gives the floor,
# (1,0) gives R_h, (0,1) gives B_h -- and the two scalars are then the non-negative
# least-squares solution against the squared target vector, found on a fine grid in
# (a, b).  One confirmation run reports what was actually achieved.
H = len(BLOCK_DAYS)
RATE_SCALE, NOISE_SCALE = 1.0, 1.0
CAL_TRACE = {}
if WIDTH_CALIBRATION:
    tgt2 = np.array(WIDTH_TARGET_LOGSD) ** 2
    V00 = logsd_of(simulate(WIDTH_SEARCH_PATHS, SEED + 11, 0.0, 0.0)[0]) ** 2
    V10 = logsd_of(simulate(WIDTH_SEARCH_PATHS, SEED + 11, 1.0, 0.0)[0]) ** 2
    V01 = logsd_of(simulate(WIDTH_SEARCH_PATHS, SEED + 11, 0.0, 1.0)[0]) ** 2
    R_h, B_h = V10 - V00, V01 - V00
    lo2, hi2 = WIDTH_SEARCH_BOUNDS[0] ** 2, WIDTH_SEARCH_BOUNDS[1] ** 2
    ga = np.linspace(lo2, hi2, 601)
    best = None
    for a in ga:
        for b in ga:
            err = float(np.sum((V00 + a * R_h + b * B_h - tgt2) ** 2))
            if best is None or err < best[0]:
                best = (err, float(a), float(b))
    RATE_SCALE, NOISE_SCALE = math.sqrt(best[1]), math.sqrt(best[2])
    chk = logsd_of(simulate(WIDTH_SEARCH_PATHS, SEED + 13, RATE_SCALE, NOISE_SCALE)[0])
    CAL_TRACE = {"V00": [float(x) for x in V00], "R_h": [float(x) for x in R_h],
                 "B_h": [float(x) for x in B_h], "sse_on_variances": best[0],
                 "achieved_logsd_check_run": [float(x) for x in chk]}

new_cases, new_deaths, recentre, kappa_path_mean = simulate(
    N_PATHS, SEED, RATE_SCALE, NOISE_SCALE)
N = N_PATHS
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

logsd = {m: [float(x) for x in logsd_of(a)]
         for m, a in (("cases", new_cases), ("deaths", new_deaths))}

json.dump({
    "generated_by": "reasoning/code/2026-11-10_numbers-forecast-full_model.py",
    "seed": SEED, "n_paths": N_PATHS,
    "anchor": {"date": ANCHOR_DATE, "cases": ANCHOR_CASES, "deaths": ANCHOR_DEATH},
    "block_ends_used": BLOCK_ENDS, "block_days": BLOCK_DAYS,
    "prov_days_parsed": PROV_DAYS, "prov_rescale": PROV_RESCALE,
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
    "recentring_factors": [float(x) for x in recentre],
    "width_calibration": {"rate_scale": RATE_SCALE, "noise_scale": NOISE_SCALE,
                          "target_logsd": list(WIDTH_TARGET_LOGSD), "trace": CAL_TRACE},
    "predictive_log_sd": logsd,
    "params": {k: v for k, v in sorted(globals().items())
               if k.isupper() and isinstance(v, (int, float, str, bool, tuple, list, dict))
               and k not in ("QL", "QP", "HEADER", "PROVS", "BLOCK_DAYS", "BLOCK_ENDS",
                             "NAT_BLOCKS", "COMP_BLOCKS", "DOW_MULT", "CENTRAL_R",
                             "RATE_PARTS", "L", "L_TOTAL", "MIX_R", "KAPPA_BASE",
                             "PROV_DAYS", "PROV_RESCALE")},
    "rows": rows,
}, open(SIM, "w"), indent=1)

print("block ends used :", BLOCK_ENDS, " days parsed:", PROV_DAYS)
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
print("recentring factors        :", [round(float(x), 4) for x in recentre])
print("width calibration         : rate_scale %.4f  noise_scale %.4f  (targets %s)"
      % (RATE_SCALE, NOISE_SCALE, [round(x, 3) for x in WIDTH_TARGET_LOGSD]))
print("predictive log sd cases   :", [round(x, 4) for x in logsd["cases"]])
print("predictive log sd deaths  :", [round(x, 4) for x in logsd["deaths"]])
print("\npublished rows:")
for r in rows:
    print("  %-6s %-10s %s %s  lo90 %6d lo50 %6d med %6d hi50 %6d hi90 %6d"
          % (r["metric"], r["type"], r["horizon"], r["horizon_date"],
             r["lo90"], r["lo50"], r["median"], r["hi50"], r["hi90"]))
print("\nwrote", CSVO)
