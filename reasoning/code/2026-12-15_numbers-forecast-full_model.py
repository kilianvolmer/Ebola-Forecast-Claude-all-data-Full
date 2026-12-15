#!/usr/bin/env python3
"""
2026-12-15 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 2: MODEL + CSV.

ONE joint predictive distribution over the four blocks; the CSV reports its marginal
quantiles.  Forecast target: REPORTED CONFIRMED cases and deaths in the DRC national
series (national_cumulative_confirmed_cases / _deaths).

ARCHITECTURE: a single NATIONAL component with an EWMA level and a trend shrunk almost to
zero, provincial shares retained only to target province-specific reporting artefacts.
Re-validated this round on the SATURDAY-ending weekly series in ..._ratecheck.py over 29
blocks and 78 scored multi-horizon predictions.

WHAT CHANGED THIS ROUND (each documented beside the constant that carries it):
 1. THE ANCHOR IS AGAIN A SATURDAY (2026-12-12, 13 210 cases / 6 598 deaths) -- the last
    row of the in-repo series, three days behind the 2026-12-15 forecast date.  The
    weekly blocks stay cut SATURDAY-ending, so they line up block-for-block with the
    previous round's and the +1 BLOCK IS AGAIN EIGHT DAYS (Sun 13 Dec .. Sun 20 Dec).
    BLOCK_DAYS = [8, 7, 7, 7].
 2. THE PREVIOUS ROUND SCORED WELL ON BOTH METRICS for the first time: its +1 medians
    were 523 cases / 291 deaths against day-of-week-completed observations of 515.4 and
    303.3 (PIT 45.8 and 62.3, rms log error 0.031, the best of the twenty-one rounds).
    No architecture change is made on the back of it.  What the recent record keeps
    saying, and what IS acted on, is a SIGN pattern: published case medians run slightly
    hot (recent mean log ratio -0.009 / -0.034 / -0.021 / -0.032 at +1..+4) and published
    DEATH medians run cold (+0.027 / +0.031 / +0.050 / +0.069).  The standing kappa rule
    moves in exactly that direction on its own this round; no extra nudge is added.
 3. THE CASE SERIES IS FLAT.  The anchor week printed 452 against 440 and 497 before it;
    six Saturday blocks now read 453, 456, 445, 497, 440, 452.  The EWMA level lands
    within half a per cent of the anchor week itself.  The seven national rate estimators
    average -0.0143/week, dominated by a 3-block log-linear fit (-0.0475) that is an
    artefact of the 497 spike sitting at its left end; the carried rate is -0.0022/week.
 4. kappa ROSE AGAIN.  The anchor week printed 266 deaths on 452 cases, kappa = 0.5885 --
    the second-highest of all 29 blocks, after the previous week's 0.6273.  The unchanged
    walk-forward rule (lowest rms log error, n = 23 scored tests) picks mean2 again:
    (0.6273 + 0.5885)/2 = 0.6079, 8.3% above last round's 0.5611.  THE TENSION IS
    RECORDED, NOT HIDDEN: the kappa route now lands 4.9% ABOVE the direct deaths EWMA
    (275.7 vs 262.8 per week) where last round it sat 2.1% below, and the deaths-only
    projectors cluster at 249-271.  The rule is kept because it is the rule, because it
    wins on rms AND mae by a clear margin, and because the direction is the one the
    scored record has been asking for at every horizon for six rounds.
 5. NEW ARTEFACT A11: a 'ville morte' general shutdown was called for WEDNESDAY
    16 DECEMBER 2026 in Beni, and reported also for Butembo, in protest at the management
    of the response -- a date that falls INSIDE the +1 block, in the province that now
    prints 59.4% of national confirmations.  It is carried as a LEFT-TAIL risk on +1
    only, acting through North Kivu's share, and it is deliberately SMALL because the one
    precedent in this series shows no national dip (see A11).
 6. A10 RE-INDEXED AND EXTENDED.  The window has moved on a week, so Christmas Day
    (Fri 25 Dec) is now inside +2, New Year's Day (Fri 1 Jan) inside +3, and Martyrs' Day
    (Mon 4 Jan 2027) inside +4.  A10 is therefore a per-block probability vector rather
    than a block list, and A2's catch-up probability is raised in the two blocks that
    FOLLOW a holiday rather than in +4 alone.
 7. Artefacts moved on dated in-repo and cited evidence: A8 UP 0.32 -> 0.36 (WHO's
    Director-General told the UN Security Council on 9 December that infections in the
    Mabalako health zone DOUBLED in the month after the November attacks; seven Ituri
    health zones were cut off from aid for about two weeks with 1 000 contacts
    unmonitored and testing and safe burials halted; the contacts-under-follow-up
    denominator fell 36 090 -> 30 976 per day).  A6 and A7 HELD at 0.60 and 0.55 (the
    Ituri disruption is now much better documented -- 18 of Nizi's 20 health facilities
    shut, about 80% of its population displaced -- but Ituri's own weekly block was FLAT,
    171 -> 171.9, so the suppression is inside LEVEL rather than new).  A9 HELD at 0.10
    (19 health zones now past 42 days without a case, against 17 a week ago -- but more
    than twenty community deaths in one Kisangani health area triggered an emergency
    meeting on 14 December, which is a live frontier signal).  A4 HELD at 0.06 (the
    suspected-in-isolation pool fell for a third week, 1 148.4 -> 1 050.9 per day).

Method references (methods only; no outbreak number is taken from them):
 * Chowell, Tariq & Hyman, BMC Medicine 2019;17:164 -- sub-epidemic wave framework.
 * Roosa, Tariq, Yan, Hyman & Chowell, J R Soc Interface 2020;17:20200447 -- damped
   (rather than saturating) growth rates for short-term DRC Ebola forecasts.
 * Worden, Wannier, Hoff et al., PLoS Negl Trop Dis 2019;13(8):e0007512 -- Monte-Carlo
   percentile predictive intervals for reported Ebola counts.

Inputs : reasoning/code/2026-12-15_numbers-forecast-full_frame.json
         reasoning/code/2026-12-15_numbers-forecast-full_ratecheck.json
         reasoning/code/2026-12-15_numbers-forecast-full_kappacheck.json
         reasoning/code/2026-12-15_numbers-forecast-full_scoreprior.json
Outputs: forecasts/numbers/2026-12-15_full.csv
         reasoning/code/2026-12-15_numbers-forecast-full_sim.json

Run: /usr/bin/python3 -I reasoning/code/2026-12-15_numbers-forecast-full_model.py
"""
import json, math, os, csv
import numpy as np

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_frame.json")
RCHK  = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_ratecheck.json")
KCHK  = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_kappacheck.json")
SCORE = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_scoreprior.json")
SIM   = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_sim.json")
CSVO  = os.path.join(ROOT, "forecasts/numbers/2026-12-15_full.csv")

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
SEED    = 20261215

# ---------------------------------------------------------------------- the LEVEL
# LEVEL_BLOCKS / LEVEL_LAMBDA: the backtest family winner, re-run from scratch on the
# re-cut SATURDAY-ending series (28 blocks, 74 scored multi-horizon predictions,
# ..._ratecheck.py).  Pooled over h = 1..4 the two leading estimators are
# EWMA(0.50) with r = 0.15*slope4 (rms 0.1789) and EWMA(0.50) with r = 0 (0.1837); plain
# persistence scores 0.1935 and full trend extrapolation 0.3876, i.e. 2.2x worse.  Within
# the EWMA family the error again rises monotonically with the amount of trend carried
# beyond 0.15 (0.30*sl4 -> 0.1852, 0.45*sl4 -> 0.2017).
#   NOTE, recorded because it cuts the other way: over the LAST EIGHT scored blocks only,
#   a six-block MEAN (rms 0.0591) beats the damped EWMA (0.0703) and persistence (0.0806).
#   A six-block mean would put the level at 465.7 rather than 457.7, +1.7%.
#   ..._sensitivity.py prices that alternative.
#   WHY THE LEVEL SITS ABOVE THE ANCHOR WEEK.  The anchor week printed 440 against the
#   previous 497, a log step of -0.1218.  The lag-1 autocorrelation of this series' weekly
#   log change is -0.2368 over 27 changes, so a step down anti-predicts another step down;
#   the EWMA's 457.7 is 104.0% of the anchor week and sits inside the six-block range
#   440-503.
LEVEL_BLOCKS = 6
LEVEL_LAMBDA = 0.50

# ----------------------------------------------------------------------- the RATE
RATE_ESTIMATORS = ("loglin3", "loglin4", "loglin6", "loglin8", "pace14", "pace21", "pace28")

# RATE_SHRINK = 0.15, UNCHANGED for the fifth round, and this round the backtest
# ACTIVELY PREFERS it rather than merely tolerating it: pooled over h = 1..4 on the
# Saturday cut, EWMA(0.50) with r = 0.15*slope4 (0.1789) beats the same estimator with
# r = 0 (0.1837) at h = 1, 2 and 3 and ties at h = 4.  It is the first round in which a
# non-zero shrink wins the pooled test; the margin is 2.6% over 74 predictions and is
# honestly inside the noise, which is why the shrink is not raised.
# The seven national estimators this round: loglin3 -0.00565, loglin4 +0.00034,
# loglin6 -0.01187, loglin8 -0.01245, pace14 +0.01855, pace21 -0.00722, pace28 -0.01381.
# SIX OF SEVEN sit between -1.4% and +0.1% per week; the single positive outlier is the
# 14-day pace, which is driven by the 497 block.  r_hat = -0.00443/week and the carried
# rate is -0.00066/week: flat, from the down side, where last round it was +0.00065,
# flat from the up side.
RATE_SHRINK = 0.15
PHI         = 0.90          # geometric damping of the carried rate, per week

HALFWEEK_CALIBRATION = True  # an observed weekly TOTAL is the integral of the rate over
                             # that week, not the rate at its end point.

# ------------------------------------------------- day-of-week: LIVE AGAIN this round
# The anchor is a SATURDAY, so the +1 block runs Sun 6 Dec .. Sun 13 Dec: EIGHT days
# containing TWO Sundays.  Its raw multiplier is therefore (7 + f_Sun)/8, not 1.  Blocks
# +2..+4 are full Mon..Sun calendar weeks and their raw multiplier is exactly 1.
# DOW_SHRINK = 0.50 is unchanged and is the right hedge here, because the day-of-week
# pattern itself is NOT stable in this series: over the 35 days to 2026-12-05 Sunday is
# the LIGHTEST day (factor 0.927) and Tuesday the heaviest (1.163), while over the ten
# weeks to the same date Sunday is the HEAVIEST.  Halving the adjustment costs at most
# half of a 0.9% effect on one block.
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
# Every probability and range below is a judgement.  Each is stated with the DATED
# in-repo evidence that moved it, and ..._sensitivity.py prices the alternatives.
#
# A1  transient reporting suppression that is NOT given back.
#     HELD at 0.33.  The mechanism is unmistakably live and newly documented, but it was
#     live inside the anchor week too, so most of it is already inside LEVEL:
#       * the SAFE-BURIAL TEAMS OF BUNIA (Ituri) stopped work on 7-9 December 2026 over
#         more than two months of unpaid wages, protesting outside the general referral
#         hospital with SEVEN BODIES LEFT UNBURIED (Tchadinfos republishing TV5MONDE
#         Afrique, 9 Dec; an AP photograph carried by CP24 and China Daily Hong Kong on
#         11 Dec independently dates the protest to 7 Dec).  A body that is not collected
#         by a burial team is a body that is not swabbed, and in this outbreak roughly six
#         confirmed deaths in ten are community deaths confirmed by post-mortem swab.
#       * INSP records for 8 December that FIVE LIFELESS BODIES were intercepted at
#         Ituri's points of control WITHOUT ANY SWAB BEING TAKEN, and for 9 December that
#         family refusals in Tshopo left only two of 13 swabs and 10 of 28 suspected-case
#         samples taken (data/context-summaries/context_summary.json).
#       * Tshopo collected or received 46 samples over 7-11 December for a SINGLE analysed
#         result; Bas-Uele carried 36 samples in transit with none analysed on 11 December.
#     AGAINST a raise: the Beni safe-and-dignified-burial strike was LIFTED on 14 December
#     after a provincial commitment on three months of arrears (ACP, 14 Dec 2026), and the
#     anchor week's 452 was printed while all of this was happening.
A1_P, A1_LO, A1_HI = 0.33, 0.82, 0.97
# A2  additive backlog / harmonisation lump.  Sized on the ONE unambiguous lump in this
#     series, 2026-07-22 (dC = 369, dD = 236).  The anchor week shows no lump: its daily
#     increments are 48, 60, 58, 66, 67, 51, 90, a max/mean of 1.432, and the parsed
#     national laboratory positives equal the CSV daily increment on both parsed days.
#     RE-INDEXED THIS ROUND.  The holidays have moved one block closer: Christmas Day
#     sits at the end of +2 and New Year's Day at the end of +3, so a catch-up for either
#     lands in the FOLLOWING block.  A2 is therefore raised to 0.09 in +3 and +4 rather
#     than in +4 alone.  The anchor week again shows no lump of its own: daily increments
#     82, 48, 68, 81, 68, 53, 52, a max/mean of 1.270.
A2_P_BY_BLOCK      = (0.05, 0.05, 0.09, 0.09)
A2_LO, A2_HI       = 60.0, 320.0
A2_DEATH_RATIO     = 236.0 / 369.0
# A3  persistent DETECTION catch-up.  HELD at 0.10, both readings recorded.
#     FOR: INSP reports for 1 December a project to install three further laboratories in
#     the Fataki, Bambu-Mine and Mangala health zones of Ituri, and for 4 December that a
#     GeneXpert instrument has been installed at the Yakoma laboratory (Nord-Ubangi);
#     WHO announced on 2 December that 80 health workers will be deployed to rapid
#     intervention teams in the Mahagi and Aru border territories of Ituri.
#     AGAINST: none of it is operating yet -- Nord-Ubangi's confirmation capacity still
#     depends on a pending supply of kits and reagents, and the implied national testing
#     throughput was FLAT week-on-week (see the reasoning file's laboratory route:
#     549.0 -> 535.4 samples/day on the same five weekdays).
A3_P, A3_LO, A3_HI = 0.10, 1.03, 1.15
# A4  persistent ASCERTAINMENT catch-up.  HELD at 0.06.  The suspected-cases-in-isolation
#     pool fell for the THIRD week running, 1 312.9 -> 1 148.4 -> 1 050.9 per day (CSV
#     column national_suspected_cases_in_isolation), so the reservoir of unresolved
#     suspects that could convert into confirmations keeps shrinking.  The contacts-under-
#     follow-up denominator fell with it, 36 090 -> 30 976 per day.  Not taken to zero:
#     about 31 000 contacts are still under follow-up each day and the follow-up rate is
#     unchanged at 0.8091, so the pool is smaller but no less productive per contact.
A4_P, A4_LO, A4_HI = 0.06, 1.03, 1.15
# A5  reporting-calendar slippage.  HELD at 0.08.  The anchor week has all seven
#     reporting days and the last calendar hole (2026-11-02) is 40 days behind the anchor.
#     The anchor is again THREE DAYS behind the forecast date, so the mechanism that
#     matters is a late row for 13-14 December arriving after the cut and being carried
#     into the +1 block -- exactly what A5's "slip_in" leg does.
A5_P = 0.08
# A6  Ituri suppression, applied to Ituri's share of the national block (38.0% of the
#     anchor week, 171.9 of 452).  HELD at 0.60.  The disruption is far better documented
#     this round than last: Reuters (10 Dec 2026, Dakar dateline, carried by The Star of
#     Malaysia 11 Dec) and Al Jazeera (11 Dec) report that fighting cut SEVEN ITURI HEALTH
#     ZONES OFF FROM HUMANITARIAN AID FOR ABOUT TWO WEEKS, that health workers could not
#     monitor 1 000 contacts in those zones, and that TESTING AND SAFE BURIALS WERE ALSO
#     PREVENTED there; WHO's Catherine Smallwood (Al Jazeera with Reuters, 8 Dec; China
#     Daily Hong Kong, 11 Dec) reports that violence closed 18 of the 20 health facilities
#     in the Nizi area north of Bunia and displaced about 80% of its population, that
#     clashes on the main road out of Bunia blocked medical supplies for two weeks, and
#     that WHO has relocated or evacuated more than 30 Ebola responders.
#     WHY IT IS NOT RAISED.  Ituri's own weekly block was FLAT across exactly this period
#     (171.0 -> 171.9, +0.5%), so whatever the cut-off zones cost the count, the count has
#     already been printed with that cost in it and the cost is inside LEVEL.  Raising A6
#     further would double-count it.  Pulling the other way, WHO expects the fighting to
#     push cases back UP in Ituri areas previously under control -- that is A8, not A6.
A6_P, A6_CONT_P, A6_CONT2_P = 0.60, 0.55, 0.30
A6_LO, A6_HI                = 0.86, 1.00
A6_CONT_SHRINK, A6_CONT2_SHRINK = 0.70, 0.45
# A7  Haut-Uele reporting suppression, through Haut-Uele's share of the block -- which
#     has fallen again, to 2.3% (10.6 of 452) from 3.2%.  HELD at 0.55.  INSP records that
#     the province's laboratory reporting covered only THREE OF ITS 13 HEALTH ZONES
#     (23.0-23.1%) on 8, 10 and 11 December; that its point-of-entry reporting completeness
#     collapsed to 23.5% (four of 17 points) on 9 December, explicitly attributed to
#     connectivity and mobility, before recovering to 82.4% on 10 December; and that its
#     contact-follow-up rate was the weakest in the country at 63.9%, then 73.9% and 75.4%.
#     On 14 December the provincial health chief asked for round-the-clock laboratory
#     staffing because night-arriving samples wait hours (ACP, 14 Dec 2026).
#     BECAUSE THE SHARE IS NOW 2.3%, this knob can move the national block by at most
#     ~0.9% even when it fires.  Recorded for completeness, not because it is load-bearing.
A7_P, A7_CONT_P = 0.55, 0.40
A7_LO, A7_HI    = 0.60, 1.00
A7_CONT_SHRINK  = 0.60
A7_TARGET       = "Haut-Uele"
# A8  control degradation -> MORE reported cases one to two generations later, so +2..+4
#     only.  RAISED 0.32 -> 0.36, on the strongest evidence this artefact has had.
#     FOR, and it now wins clearly:
#       * WHO's Director-General told the UN Security Council on 9 December 2026 that NEW
#         INFECTIONS IN THE MABALAKO HEALTH ZONE DOUBLED IN THE MONTH FOLLOWING the
#         November violence, with deaths in the zone tripling (Benin Web TV, 10-11 Dec
#         2026, relaying the briefing; recorded in data/web_research/).  That is the first
#         reported instance in this outbreak of the A8 mechanism actually completing --
#         attack, displacement, lost follow-up, then a measured local rise.
#       * seven Ituri health zones cut off for about two weeks with 1 000 CONTACTS LEFT
#         UNMONITORED and safe burials halted (Reuters, 10 Dec; Al Jazeera, 11 Dec);
#       * WHO's Smallwood says fighting is EXPECTED TO PUSH CASES BACK UP in Ituri areas
#         previously brought under control (Al Jazeera with Reuters, 8 Dec);
#       * the MONUSCO mandate expires on 20 December 2026 -- the +1 horizon date -- and the
#         WHO Director-General's request to the Security Council for a six-month
#         humanitarian truce is, as reported, a request and not a decision (AP, 9 Dec;
#         Al Jazeera, 10 Dec; MediaCongo, 12 Dec).
#     AGAINST: the national contact-follow-up RATE held at 0.8091 against 0.8094, with no
#     day below 0.750 in the anchor week, and the daily denominator FELL from 36 090 to
#     30 976 contacts -- a fall that could equally mean fewer chains to follow or a
#     shrinking tracing effort, so it is read as ambiguous rather than reassuring.
A8_P          = 0.36
A8_LO, A8_HI  = 1.03, 1.20
A8_EXP        = (0.0, 1.0, 1.5, 1.9)
# A9  geographic frontier re-opening, additive and small, +2..+4 only.  HELD at 0.10,
#     with the two sides closer together than last round.
#     FOR a further CUT: the president's state-of-the-nation address of 14 December 2026
#     put NINETEEN health zones past 42 days without a confirmed case (Radio Moto, 14 Dec
#     2026), against seventeen in the health ministry's statement of 7 December; INSP
#     records Sud-Ubangi at 79 days and Nord-Ubangi at 30 days without a case (10 Dec);
#     and the in-repo parsed split puts "Other" provinces at ZERO for a FOURTH consecutive
#     week with Tshopo down to 1.2.
#     AGAINST, and why it is not cut: ACP reports an emergency meeting in the Makiso zone
#     of KISANGANI (Tshopo) on 14 December 2026 over MORE THAN TWENTY COMMUNITY DEATHS in
#     a single health area (Kisanga 1), with newly confirmed cases and two confirmed Ebola
#     deaths in one family -- a live re-expansion signal in a provincial capital that had
#     been reported as containing its cluster.  The article does not say the twenty-odd
#     deaths were Ebola-confirmed, so it is a tail, not a central-path term.
A9_P, A9_LO, A9_HI = 0.10, 5.0, 40.0
A9_FROM_BLOCK      = 1                    # index 1 = horizon +2
# A10 YEAR-END HOLIDAY reporting slowdown.  RE-INDEXED: the window has moved on a week,
#     so the holidays now sit INSIDE three different blocks --
#         +2  Mon 21 Dec .. Sun 27 Dec   contains CHRISTMAS DAY, Fri 25 Dec
#         +3  Mon 28 Dec .. Sun  3 Jan   contains NEW YEAR'S DAY, Fri 1 Jan
#         +4  Mon  4 Jan .. Sun 10 Jan   contains MARTYRS' DAY, Mon 4 Jan 2027
#     Christmas and New Year sit at the END of their blocks, so any catch-up lands in the
#     NEXT block (A2, raised to 0.09 at +3 and +4).  Martyrs' Day sits at the START of +4,
#     so its own catch-up falls inside +4; it is also a one-day national holiday of much
#     lower salience than the other two, hence the lower probability.
#     WHY IT IS A TAIL AND NOT A CENTRAL SHIFT -- unchanged, and still the only direct
#     evidence available.  This outbreak began in May 2026 and has never been observed
#     over a Christmas or New Year, but it HAS lived through two DRC public holidays and
#     NEITHER dipped: 30 June 2026 (Independence Day) printed +73 confirmations against a
#     23-30 June mean of 41.1/day (1.78x), and 1 August 2026 (Parents' Day) printed +74
#     against a 26 Jul - 1 Aug mean of 78.3/day (0.95x, i.e. normal).  Weekend reporting is
#     likewise near-normal (Saturday factor 0.993, Sunday 0.981 over the 35 days to the
#     anchor).  A bounded search on 2026-12-15 again found NOTHING announcing any change to
#     INSP's reporting rhythm over the year end, so A10 carries only the possibility that
#     the year end behaves unlike an ordinary DRC public holiday -- which the response's
#     documented fragility (two burial-pillar pay strikes in one fortnight, fuel and
#     reagent shortages, lethal attacks on its transport contractors) makes worth a left
#     tail.  Drawn independently per block: the three holidays are separate events.
A10_P_BY_BLOCK        = (0.00, 0.35, 0.35, 0.18)
A10_LO, A10_HI        = 0.86, 0.99
# A11 'VILLE MORTE' GENERAL SHUTDOWN of Wednesday 16 DECEMBER 2026 -- NEW this round, and
#     the only artefact in the stack tied to a single named calendar day inside the window.
#     Two youth organisations in BENI (North Kivu) called a city-wide shutdown for Wed
#     16 Dec in protest at the management of the response, demanding the replacement of
#     several health officials, an audit of response funds and the departure of the
#     provincial response coordinator (MediaCongo, 13 Dec 2026); ACP (14 Dec 2026)
#     reports a citizen movement declaring a 'ville morte' for the same Wednesday in
#     BUTEMBO.  16 December falls inside the +1 block (Sun 13 Dec .. Sun 20 Dec) and
#     North Kivu now prints 59.4% of national confirmations, with Beni its largest zone.
#     WHY IT IS SMALL.  The one precedent in this series argues the effect is near zero:
#     the 'Stop Ebola' shutdown day of 19 October 2026 in North Kivu was widely observed,
#     and the national series printed +85 that day against a surrounding run of 40-97,
#     with the weekly block RISING 477 -> 509.  A11 is therefore sized as AT MOST ABOUT
#     ONE LOST REPORTING DAY IN NORTH KIVU WITH NO CATCH-UP: a multiplier of U(0.92, 1.00)
#     on North Kivu's share of an eight-day block, i.e. a worst case of -4.8% on +1 and an
#     expected effect of about -0.7%.  Left tail only, +1 only.
A11_P, A11_LO, A11_HI = 0.30, 0.92, 1.00
A11_TARGET            = "North Kivu"
# HOLIDAY_CENTRAL: the DETERMINISTIC holiday factor applied to the central path, by
# horizon.  Set to 1.0 at every horizon for the reason argued above -- the series' own
# two public holidays show no dip -- so the published MEDIAN is not moved by the year
# end.  ..._sensitivity.py prices the alternative (1, 1, 0.98, 0.96) for a reader who
# believes Christmas and New Year behave unlike an ordinary DRC public holiday.
HOLIDAY_CENTRAL = (1.0, 1.0, 1.0, 1.0)

# --------------------------------------------------------------------------- deaths
# kappa = confirmed deaths per confirmed case in the SAME anchor-aligned weekly block.
KAPPA_ESTIMATOR = "mean2"   # CHOSEN BY THE WALK-FORWARD BACKTEST in ..._kappacheck.py
                            # under the SAME selection rule the last six rounds used
                            # (lowest rms log error over one-block-ahead tests), re-run
                            # on the re-cut SATURDAY-ending series: 22 scored tests give
                            # mean2 0.0955, mean3 0.1062, last 0.1073, published_hedge
                            # 0.1117, mean4 0.1173, ewma35 0.1238, pooled6 0.1471,
                            # mean6 0.1586, mean8 0.1873, all 0.2229.  mean2 wins on mean
                            # ABSOLUTE log error too (0.0793), which it did not last
                            # round.  Value now = (0.4950 + 0.6273)/2 = 0.56115.
                            # THE JUMP IS REAL AND IT IS ALSO ONE WEEK.  The anchor week
                            # printed kappa = 0.6273, the highest of all 28 blocks (the
                            # previous maximum in the plateau regime was 0.5501), on 276
                            # deaths and 440 cases.  Three checks:
                            #  (i) INDEPENDENT CONFIRMATION of the deaths count --
                            #      Bloomberg's own analysis of Congolese situation
                            #      reports (The Spokesman-Review, 7 Dec 2026) gives 280
                            #      confirmed deaths in the seven days through 3 December;
                            #      the in-repo series gives 6 258 - 5 978 = 280 EXACTLY.
                            #  (ii) IT IS NOT PURELY BLOCK ALIGNMENT.  Re-computing kappa
                            #      against LAG-WEIGHTED cases (0.774 x this week + 0.226
                            #      x last week) still leaves the anchor week highest at
                            #      0.6094 against a next-highest of 0.5580, so alignment
                            #      explains about 3 of the 7 points of excess.
                            #  (iii) IT HAS A MECHANISM.  INSP reports that post-mortem
                            #      and repeat samples keep testing positive far more
                            #      often than new samples from living suspects (North
                            #      Kivu, 3 December: 42% on deaths and 62% on re-samples
                            #      against 20% on new samples), i.e. ascertainment among
                            #      the LIVING is the part that is failing, which raises
                            #      the reported deaths-per-reported-case ratio
                            #      mechanically without any change in lethality.
                            # mean2 damps the outlier by averaging it with 0.4950.
                            # ..._sensitivity.py prices mean4 (0.5508), mean3 (0.5554),
                            # ewma35 (0.5540), mean6 (0.5350) and last (0.6273).
# Case->death lag.  A community death confirmed by post-mortem swab is notified as a case
# and as a death on the SAME day; only treatment-centre deaths lag.  The community share
# of the anchor week's confirmed deaths, parsed from the INSP national sentence on all
# seven days, is 172/(172+104) = 62.32%, against 65.45%, 64.75% and 59.59% in the three
# weeks before -- oscillating in 0.596-0.679 for six weeks with no trend, so the
# effective lag is stable.  SAME_BLOCK_CENTRE_FRACTION is the share of treatment-centre
# deaths whose case was confirmed inside the same block; 0.40 is carried unchanged for
# the fourth round, so the weights move with the data and not with a new judgement.
SAME_BLOCK_CENTRE_FRACTION = 0.40
# KAPPA_RW_SD is DERIVED, as last round: half the observed one-block log churn IN
# VARIANCE.  On the 28 Saturday blocks the sd of the one-block-ahead log CHANGE in kappa
# is 0.1496 and the sd of the log LEVEL over the last eight blocks is 0.0841, so
# Var(change) = 2 Var(level) (1 - rho) gives rho = -0.58: kappa overshoots and reverts
# rather than drifting, with no persistence to carry.  The churn is therefore split
# evenly in variance between a common level draw (which does not accumulate) and a
# per-block walk (which does): KAPPA_RW_SD = 0.1496/sqrt(2) = 0.1058.
# Both figures are LARGER than last round's (0.0857 / 0.0588) because the Saturday cut
# reaches back into the May-July growth phase, where kappa climbed from 0.18 to 0.55 as
# deaths caught up with a fast-growing case count.  That is a different regime, and it is
# exactly why the deaths fan is NOT left to fall out of these numbers unchecked: see
# WIDTH_DEATHS_TARGET and KAPPA_SCALE below.
KAPPA_RW_SD   = K["sd_log_one_block_ahead"] / math.sqrt(2.0)
# KAPPA_TRUNC bounds the simulated kappa.  It is asserted below to contain the last 17
# blocks (2026-08-22 .. 2026-12-12, range 0.4465-0.6273), i.e. the whole plateau regime.
# The 12 blocks before that (0.1768-0.3911, May-July) are DELIBERATELY excluded: they
# belong to the growth phase in which reported deaths had not yet caught up with reported
# cases, and allowing the simulation to wander back to kappa = 0.2 would assert a regime
# change that nothing in the evidence supports.  The upper bound of 0.78 leaves genuine
# headroom above the anchor week's 0.6273 for the mechanism in (iii) above to continue.
KAPPA_TRUNC   = (0.36, 0.78)
# KAPPA_BASE_FORCE: None in the published run.  It exists only so ..._sensitivity.py can
# price "what if kappa had not been updated at all this round" (last round's 0.5236).
KAPPA_BASE_FORCE = None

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
# both computed from published CSVs in this repository and BOTH SPLIT BY METRIC this
# round, which is the one architecture change of the round:
#   (a) the WHOLE record of this task (frame.json "scores"): rms log error of the
#       published median at +1..+4,
#         cases  0.1716 / 0.2418 / 0.2510 / 0.2900   (n = 20/19/18/17 rounds)
#         deaths 0.1827 / 0.2612 / 0.2814 / 0.3352
#   (b) the RECENT record (scoreprior.json, day-of-week-aware completion of partly
#       observed blocks; last 8 rounds at +1, last 6 at +2..+4),
#         cases  0.0743 / 0.0899 / 0.1255 / 0.1286   (n = 8/5/4/3)
#         deaths 0.1280 / 0.1238 / 0.1408 / 0.2063
# WHY SPLIT BY METRIC.  The gap is large, persistent and in the same direction at every
# horizon and in both records: deaths are the harder metric, by 6-10% over the whole
# record and by 10-72% over the recent one.  Pooling the two (as the last six rounds did)
# published a case fan about 14% too wide at +1 and a deaths fan about 5% too narrow.
# WIDTH_DEBIAS_RECENT stays False.  There IS an architecture change this round, so the
# standing argument for False is weaker -- but the change is a RE-TARGETING of the same
# simulator, not a new error process, and de-biasing a recent sample of n = 3-8 would
# remove more signal than bias.  The minimum step binds at +3 and +4 either way.
WIDTH_CALIBRATION   = True
# WIDTH_POOL_METRICS = False is the change of the round (see above).  True reproduces the
# last six rounds' convention of one pooled target vector for both metrics; it exists so
# ..._sensitivity.py can price the change.
WIDTH_POOL_METRICS  = False
WIDTH_RECENT_WEIGHT = 0.50
WIDTH_DEBIAS_RECENT = False
WIDTH_MIN_STEP      = 0.025
WIDTH_SEARCH_PATHS  = 150_000
WIDTH_SEARCH_BOUNDS = (0.15, 1.60)
# KAPPA_SCALE multiplies BOTH kappa dispersion terms and is SOLVED, not typed, so that
# the deaths fan hits the deaths target once the case fan has been solved against the
# case target.  The data-derived kappa dispersion on its own overshoots the realised
# deaths record, and the reason is a double count: kappa churn and case churn are NOT
# independent -- a block that prints few cases mechanically prints a high kappa, which is
# precisely what the anchor week does -- so stacking the full kappa churn on top of the
# full case churn adds variance that the realised errors say is not there.
KAPPA_SCALE_CALIBRATION = True
KAPPA_SCALE_BOUNDS      = (0.20, 2.50)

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
    central.append(block_integral(_lam, _r, dw) * DOW_MULT[h] * HOLIDAY_CENTRAL[h])
    _lam *= math.exp(_r * dw)
    _r   *= PHI ** dw

# ==================================================================================
# 2. kappa and the lag weights
# ==================================================================================
KAPPA_BASE = (KAPPA_BASE_FORCE if KAPPA_BASE_FORCE is not None
              else K["estimators"][KAPPA_ESTIMATOR]["value_now"])
KAPPA_COMMON_SD = K["sd_log_level_last8"]
_kobs_all = [b["kappa"] for b in K["blocks"]]
KAPPA_PLATEAU_BLOCKS = 17          # 2026-08-22 .. 2026-12-12, the plateau regime
_kobs = _kobs_all[-KAPPA_PLATEAU_BLOCKS:]
assert KAPPA_TRUNC[0] < min(_kobs) and max(_kobs) < KAPPA_TRUNC[1], (min(_kobs), max(_kobs))
# The 12 EXCLUDED blocks span 0.1768-0.3911 and belong to the May-July growth phase; they
# are recorded here so the exclusion is visible rather than silent.
KAPPA_EXCLUDED_RANGE = (min(_kobs_all[:-KAPPA_PLATEAU_BLOCKS]),
                        max(_kobs_all[:-KAPPA_PLATEAU_BLOCKS]))
anchor_week_cases  = F["weekly_blocks"][-1]["cases"]
anchor_week_deaths = F["weekly_blocks"][-1]["deaths"]
COMMUNITY_SHARE = K["community_death_weeks"][-1]["community_share"]
LAG_W_CURRENT = COMMUNITY_SHARE + (1.0 - COMMUNITY_SHARE) * SAME_BLOCK_CENTRE_FRACTION
LAG_W_PREV    = 1.0 - LAG_W_CURRENT

# ==================================================================================
# 3. Width targets, computed from the two scored records
# ==================================================================================
# (a) the WHOLE record, recomputed BY METRIC from frame.json's per-row scores.
def _rms_by(metric, horizon):
    lr = [x["log_ratio"] for x in F["scores"]
          if x["type"] == "new" and x["metric"] == metric
          and x["horizon"] == horizon and x["log_ratio"] is not None]
    return math.sqrt(sum(v * v for v in lr) / len(lr)), len(lr)


ALL_RMS  = {m: [_rms_by(m, "+%d" % (h + 1))[0] for h in range(H)] for m in ("cases", "deaths")}
ALL_N    = {m: [_rms_by(m, "+%d" % (h + 1))[1] for h in range(H)] for m in ("cases", "deaths")}
# (b) the RECENT record, by metric, from scoreprior.json.
REC_RMS, REC_BIAS, REC_N = {}, {}, {}
for m in ("cases", "deaths"):
    REC_RMS[m], REC_BIAS[m], REC_N[m] = [], [], []
    for h in range(H):
        v = S["summary"]["h%d_%s_last6" % (h + 1, m)]
        REC_BIAS[m].append(v["mean_log_ratio"])
        REC_N[m].append(v["n"])
        if WIDTH_DEBIAS_RECENT:
            REC_RMS[m].append(math.sqrt(max(v["rms_log_ratio"] ** 2 - v["mean_log_ratio"] ** 2, 1e-6)))
        else:
            REC_RMS[m].append(v["rms_log_ratio"])

if WIDTH_POOL_METRICS:
    # One pooled target vector for both metrics: pool the per-row log ratios across
    # metrics, exactly as the last six rounds did.
    def _rms_pooled(horizon):
        lr = [x["log_ratio"] for x in F["scores"]
              if x["type"] == "new" and x["horizon"] == horizon and x["log_ratio"] is not None]
        return math.sqrt(sum(v * v for v in lr) / len(lr))
    _allp = [_rms_pooled("+%d" % (h + 1)) for h in range(H)]
    _recp = [S["summary"][k]["rms_log_ratio"]
             for k in ("h1_last8", "h2_last6", "h3_last6", "h4_last6")]
    for m in ("cases", "deaths"):
        ALL_RMS[m], REC_RMS[m] = list(_allp), list(_recp)

TARGET = {}
for m in ("cases", "deaths"):
    t_ = []
    for h in range(H):
        t = math.sqrt(WIDTH_RECENT_WEIGHT * REC_RMS[m][h] ** 2
                      + (1.0 - WIDTH_RECENT_WEIGHT) * ALL_RMS[m][h] ** 2)
        if h > 0:
            t = max(t, t_[-1] + WIDTH_MIN_STEP)
        t_.append(t)
    TARGET[m] = tuple(t_)
WIDTH_TARGET_LOGSD        = TARGET["cases"]     # solved with rate_scale / noise_scale
WIDTH_TARGET_LOGSD_DEATHS = TARGET["deaths"]    # solved with KAPPA_SCALE

# ==================================================================================
# 4. Simulation -- ONE joint predictive distribution over the four blocks
# ==================================================================================
def simulate(n, seed, rate_scale=1.0, noise_scale=1.0, kappa_scale=1.0, overrides=None):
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

        # --- A10 year-end holiday slowdown, +2 (Christmas), +3 (New Year), +4 -------
        # (Martyrs' Day).  Drawn independently per block: the three holidays are separate
        # events and a response that absorbs one may not absorb the next.  Applied BEFORE
        # the re-centring step, so it widens the LEFT tail without moving the published
        # median -- which is what HOLIDAY_CENTRAL = 1.0 asserts (see the constant).
        a10p = g("A10_P_BY_BLOCK", A10_P_BY_BLOCK)[h]
        if a10p > 0.0:
            blk = blk * np.where(rng.random(n) < a10p,
                                 rng.uniform(g("A10_LO", A10_LO), g("A10_HI", A10_HI), n), 1.0)

        # --- A11 'ville morte' shutdown of Wed 16 Dec 2026, +1 ONLY ------------------
        # Acts through North Kivu's share of the block, so a multiplier of m on that
        # province scales the national block by (1 - share_NK * (1 - m)).
        if h == 0:
            a11m = np.where(rng.random(n) < g("A11_P", A11_P),
                            rng.uniform(A11_LO, A11_HI, n), 1.0)
            blk = blk * (1.0 - SHARE[A11_TARGET] * (1.0 - a11m))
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
    a2p = g("A2_P_BY_BLOCK", A2_P_BY_BLOCK)
    for h in range(H):
        a2[:, h] = np.where(rng.random(n) < a2p[h],
                            rng.uniform(A2_LO, A2_HI, n), 0.0)
    new_cases = new_cases + a2

    # ------------------------------------------------- deaths, from the SAME paths ---
    kap = g("KAPPA_BASE", KAPPA_BASE) * np.exp(
        rng.normal(0.0, g("KAPPA_COMMON_SD", KAPPA_COMMON_SD) * kappa_scale, n))
    weekly_equiv = new_cases / np.array(BLOCK_DAYS) * 7.0
    prev_week = np.full(n, float(anchor_week_cases))
    new_deaths = np.zeros((n, H))
    kappa_mean = []
    lw_cur = g("LAG_W_CURRENT", LAG_W_CURRENT)
    for h in range(H):
        kap = np.clip(kap * np.exp(rng.normal(
            0.0, g("KAPPA_RW_SD", KAPPA_RW_SD) * kappa_scale * math.sqrt(BLOCK_DAYS[h] / 7.0), n)),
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
RATE_SCALE, NOISE_SCALE, KAPPA_SCALE, CAL = 1.0, 1.0, 1.0, {}
if WIDTH_CALIBRATION:
    # (1) the CASE fan: two scalars solved against the case target vector.  The marginal
    #     log-variance is very nearly additive in its sources, so three probe runs at
    #     (0,0), (1,0) and (0,1) identify the variance contributed by each.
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

    # (2) the DEATHS fan: one scalar on kappa's dispersion, solved on the SAME case
    #     solution.  Deaths log-variance = (case variance inherited) + kappa_scale^2 x
    #     (kappa variance), again additive, so two probes at kappa_scale 0 and 1 identify
    #     it exactly and the solution is closed-form least squares over the four
    #     horizons.  Clipped to KAPPA_SCALE_BOUNDS so a degenerate target cannot switch
    #     kappa off.
    if KAPPA_SCALE_CALIBRATION:
        dtgt2 = np.array(WIDTH_TARGET_LOGSD_DEATHS) ** 2
        D0 = logsd_of(simulate(WIDTH_SEARCH_PATHS, SEED + 17, RATE_SCALE, NOISE_SCALE, 0.0)[1]) ** 2
        D1 = logsd_of(simulate(WIDTH_SEARCH_PATHS, SEED + 17, RATE_SCALE, NOISE_SCALE, 1.0)[1]) ** 2
        Kv = D1 - D0                                   # variance added by kappa at scale 1
        num = float(np.sum(Kv * (dtgt2 - D0)))
        den = float(np.sum(Kv * Kv))
        KAPPA_SCALE = float(np.clip(math.sqrt(max(num / den, 1e-6)),
                                    KAPPA_SCALE_BOUNDS[0], KAPPA_SCALE_BOUNDS[1]))
        dchk = logsd_of(simulate(WIDTH_SEARCH_PATHS, SEED + 19,
                                 RATE_SCALE, NOISE_SCALE, KAPPA_SCALE)[1])
    else:
        D0 = D1 = Kv = dchk = np.zeros(H)
    CAL = {"V00": [float(x) for x in V00], "R_h": [float(x) for x in R_h],
           "B_h": [float(x) for x in B_h], "sse_on_variances": best[0],
           "achieved_logsd_check_run_cases": [float(x) for x in chk],
           "deaths_var_kappa_off": [float(x) for x in D0],
           "deaths_var_kappa_scale1": [float(x) for x in D1],
           "achieved_logsd_check_run_deaths": [float(x) for x in dchk]}

new_cases, new_deaths, recentre, kappa_mean = simulate(
    N_PATHS, SEED, RATE_SCALE, NOISE_SCALE, KAPPA_SCALE)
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
    "generated_by": "reasoning/code/2026-12-15_numbers-forecast-full_model.py",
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
    "width_targets": {"all_record_rms": ALL_RMS, "all_record_n": ALL_N,
                      "recent_rms_used": REC_RMS,
                      "recent_bias": REC_BIAS, "recent_n": REC_N,
                      "debias_recent": WIDTH_DEBIAS_RECENT,
                      "blend_weight": WIDTH_RECENT_WEIGHT,
                      "target_logsd_cases": list(WIDTH_TARGET_LOGSD),
                      "target_logsd_deaths": list(WIDTH_TARGET_LOGSD_DEATHS)},
    "width_calibration": {"rate_scale": RATE_SCALE, "noise_scale": NOISE_SCALE,
                          "kappa_scale": KAPPA_SCALE,
                          "implied_block_noise_per_week": BLOCK_NOISE * NOISE_SCALE,
                          "implied_kappa_common_sd": KAPPA_COMMON_SD * KAPPA_SCALE,
                          "implied_kappa_rw_sd": KAPPA_RW_SD * KAPPA_SCALE,
                          "trace": CAL},
    "kappa_plateau_range": [min(_kobs), max(_kobs)],
    "kappa_excluded_growth_phase_range": list(KAPPA_EXCLUDED_RANGE),
    "holiday_central": list(HOLIDAY_CENTRAL),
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
for m in ("cases", "deaths"):
    print("width target %-6s: all %s (n %s)  recent %s (bias %s, n %s)  -> %s"
          % (m, [round(x, 4) for x in ALL_RMS[m]], ALL_N[m],
             [round(x, 4) for x in REC_RMS[m]], [round(x, 4) for x in REC_BIAS[m]],
             REC_N[m], [round(x, 4) for x in TARGET[m]]))
print("width calibration : rate_scale %.4f  noise_scale %.4f  kappa_scale %.4f"
      % (RATE_SCALE, NOISE_SCALE, KAPPA_SCALE))
print("  implied block noise %.4f/week ; kappa common sd %.4f ; kappa rw sd %.4f"
      % (BLOCK_NOISE * NOISE_SCALE, KAPPA_COMMON_SD * KAPPA_SCALE, KAPPA_RW_SD * KAPPA_SCALE))
print("kappa trunc       : %s ; plateau blocks (n=%d) span %.4f-%.4f ; excluded growth-phase span %.4f-%.4f"
      % (KAPPA_TRUNC, KAPPA_PLATEAU_BLOCKS, min(_kobs), max(_kobs),
         KAPPA_EXCLUDED_RANGE[0], KAPPA_EXCLUDED_RANGE[1]))
print("holiday central   :", HOLIDAY_CENTRAL, " A10 p by block %s U(%.2f,%.2f) ; A11 p=%.2f U(%.2f,%.2f) on %s share %.4f"
      % (A10_P_BY_BLOCK, A10_LO, A10_HI, A11_P, A11_LO, A11_HI, A11_TARGET, SHARE[A11_TARGET]))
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
