#!/usr/bin/env python3
"""
2026-10-06 combined five-deliverable BDBV forecast -- STAGE 2: one shared
Monte Carlo that produces ALL FIVE deliverables from the same paths.

Pure standard library.  Reads …_fit.json (stage 1) and writes
…_draws.json  (quantiles + probabilities, consumed by the CSV writer)
…_frame.json  (the shared frame + every named judgement parameter)

NO forecast value is typed in anywhere: every number in the five CSVs is a
quantile, a path-weight share or an exact monotone transform of the draws.
"""
import json, math, os, random, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "reasoning", "code")
FIT = json.load(open(os.path.join(CODE, "2026-10-06_all-forecast-full_fit.json")))

SEED = 20261006
random.seed(SEED)
NPATH = 80000          # epidemic paths (numbers / turning points / spillover)
NSC   = 40000          # late-reporting scenarios

# ============================================================ SHARED FRAME
FORECAST_DATE = dt.date.fromisoformat(FIT["forecast_date"])
ANCHOR = dt.date.fromisoformat(FIT["anchor_date"])
A_C, A_D = FIT["anchor_cases"], FIT["anchor_deaths"]
HORIZ = [dt.date(2026, 10, 11), dt.date(2026, 10, 18),
         dt.date(2026, 10, 25), dt.date(2026, 11, 1)]
DFA = [(h - ANCHOR).days for h in HORIZ]                 # 9, 16, 23, 30
NDAY = DFA[-1]                                           # 30 simulated days
CURRENT_WEEK_ENDING = dt.date(2026, 10, 4)               # latest Sunday <= forecast_date
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic",
              "Republic of the Congo", "Rwanda", "South Sudan",
              "Tanzania", "Uganda", "Zambia"]

dowC = {int(k): v for k, v in FIT["dow_cases"].items()}
dowD = {int(k): v for k, v in FIT["dow_deaths"].items()}
KER = FIT["kernel"]
LMAX = len(KER) - 1

# ============================================================ PARAMETERS
# Every judgement call in this forecast is one named constant below, with the
# evidence it rests on in the comment.  Nothing else is tunable.
P = {}

# ---- 3.1/3.2 trend mixture ------------------------------------------------
# Bayesian-model-averaging weights over the nine nested trailing windows.
# Spread MORE evenly than the 2026-09-29 round (which put 0.30 on the two
# steepest short windows) because the short windows no longer agree with each
# other: 09-07 gives -9.6%/wk for cases while 09-14 gives -3.3%/wk and +0.1%/wk
# for deaths.  Weight is concentrated on the 4-7 week windows that bracket both
# the mid-August peak and the late-September turn, with 0.13 on the newest
# window so the rebound is represented and 0.08 on the longest as the guard
# against reading six weeks as a regime.
P["BMA_W"] = {"2026-07-13": 0.08, "2026-07-27": 0.09, "2026-08-03": 0.10,
              "2026-08-10": 0.11, "2026-08-17": 0.13, "2026-08-24": 0.13,
              "2026-08-31": 0.12, "2026-09-07": 0.11, "2026-09-14": 0.13}
# Level anchoring.  The model's level at the anchor is a blend of the realised
# day-of-week-neutral trailing means and the BMA level.  REALISED_W7 weights the
# 7-day mean (64.71/d) against the 14-day mean (59.14/d) inside the realised
# component; LEVEL_SHRINK_W weights that component against the BMA level
# (60.32/d).  0.65/0.80 keeps the anchor level close to the realised recent
# rate without chasing one week, and corrects the 2026-09-29 round, whose +1
# median fell at roughly the 80th percentile of the realised bridging increment
# for BOTH metrics (see the reasoning file, calibration feedback).
P["REALISED_W7"] = 0.65
P["LEVEL_SHRINK_W"] = 0.80
P["EPS_LEVEL_SD"] = 0.075      # sd of the log level draw; 0.070 last round,
                               # widened because weekly totals swung 501->375->453
P["TAU_T"] = 50.0              # damping constant: tau(t)=T(1-exp(-t/T)).
                               # tau(30)/30 = 0.752, so a fitted DECLINE flattens
                               # rather than compounding -- the conservative
                               # choice in an outbreak that has reignited five
                               # provinces and opened a new health zone (Alimbongo,
                               # North Kivu) on the last published day.
P["TRUNC_MEAN"], P["TRUNC_SD"] = 0.0003, 0.0010   # confirmation-date series ->
                               # almost no right truncation; residual only.
P["DASC_MEAN"], P["DASC_SD"] = 0.0000, 0.0050     # future ascertainment drift.
                               # Mean 0: testing volume fell 7% w/w (407->378
                               # samples/day) while positivity rose 13.4%->17.1%
                               # (pulls down), against new CTE/CT capacity coming
                               # on line in North Kivu, Tshopo and Bas-Uele and
                               # the IHR EC's call for an operational reset
                               # (pulls up).  sd widened 0.0045 -> 0.0050.
P["STEP_PROB"], P["STEP_SD"] = 0.32, 0.017        # regime-step hazard over the
                               # window; raised from 0.28 because the decline
                               # reversed inside one week and Africa CDC's ECG
                               # states the data "do not yet confirm that the
                               # outbreak has reached its peak".
P["STEP_DAY_LO"], P["STEP_DAY_HI"] = 5, 25
P["RW_SD"] = 0.022             # latent random walk per day (0.020 last round)
P["BATCH_UP_P"], P["BATCH_UP_MED"], P["BATCH_UP_SD"] = 0.10, 0.08, 0.06
P["BATCH_DN_P"], P["BATCH_DN_MED"] = 0.06, -0.05
# ---- deaths ---------------------------------------------------------------
P["CFR0"] = FIT["CFR0"]        # 0.4881, deconvolved (not assumed) in stage 1
P["CFR0_SD"] = 0.042
P["CFR_LO"], P["CFR_HI"] = 0.36, 0.64
P["CFR_RW_SD"] = 0.005
# case-mix drift: North Kivu, whose provincial case fatality (59.1%) is far
# above the national 48.3%, took 151/453 = 33.3% of the week's confirmations
# against 111/375 = 29.6% the week before.  Holding the two sub-populations'
# ratios fixed that is +1.1%/week on the national incident ratio = +0.0016/day
# in log.  Half of it is carried forward, with uncertainty spanning zero.
P["CFR_MIX_MEAN"], P["CFR_MIX_SD"] = 0.0008, 0.0010
# ---- 3.4 underreporting ---------------------------------------------------
# r_C prior.  Median 0.315 (3.17x).  Three disagreeing anchors:
#  * WHO 2nd IHR EC report, 28 Aug 2026: true epidemic 3-4x surveillance
#    -> r_C in [0.25, 0.333];
#  * Africa CDC: detection 30-40% (21 Aug), restated 3x (2 Sep);
#  * epiforecasts BVDOutbreakSize report of 1 Oct 2026 (data to 27 Sep):
#    16,297-19,667 infections (30% CrI) against 8,116 confirmed = 2.0-2.4x,
#    90% CrI 1.5-3.1x -- materially LESS under-ascertainment than the official
#    multiplier, and on infections (>= symptomatic cases), so an upper bound on
#    the case multiplier.
# Median nudged 0.306 -> 0.315 and sigma WIDENED 0.29 -> 0.33 to span the
# disagreement rather than to pretend it away.
P["RC_MED"], P["RC_SIG"] = 0.315, 0.33
# deaths: r_D = a_c / (a_c(1-s) + s), s = community-death share of confirmed
# deaths (post-mortem swab).  s = 160/228 = 0.702 over the 7 days to the anchor,
# 253/381 = 0.664 over 13 days; prior centred between them and nearer the recent.
P["S_MEAN"], P["S_SD"] = 0.670, 0.035
P["SWAB_MEAN"], P["SWAB_SD"] = 0.600, 0.080
P["ALERT_A"], P["ALERT_B"] = 8.2, 5.8     # mean 0.586, down from 0.620: North
                               # Kivu notified 459 alerts on 29 Sep with NONE
                               # among the dead, its community-alert notification
                               # ran at 39-43% of expected on 29 Sep-1 Oct, and
                               # Haut-Uele's whole alert table was zero on 29 Sep.
P["TRUECFR_MED"], P["TRUECFR_SIG"] = 0.330, 0.25   # EClinicalMedicine pooled
                               # BDBV CFR 32.8% (25.8-40.2) over 1,593 cases
P["TRUECFR_LO"], P["TRUECFR_HI"] = 0.20, 0.60
# ---- 3.5 late reporting ---------------------------------------------------
P["PM_SHARE_A"], P["PM_SHARE_B"] = 14.1, 25.9    # mean 0.353 = 160/453, the share
                               # of the week's CASE confirmations that were
                               # community deaths confirmed by post-mortem swab
P["LIVE_MEAN_MU"], P["LIVE_MEAN_SD"], P["LIVE_CV"] = 6.2, 1.2, 0.58
P["PM_MEAN_MU"], P["PM_MEAN_SD"], P["PM_CV"] = 11.5, 1.8, 0.43
P["DTH_MEAN_MU"], P["DTH_MEAN_SD"], P["DTH_CV"] = 3.3, 0.9, 0.85
P["EPSC_A"], P["EPSC_B"] = 2.25, 22.75           # mean 0.090 dragged share, cases
P["EPSD_A"], P["EPSD_B"] = 2.42, 19.58           # mean 0.110 dragged share, deaths
P["DRAG_A"], P["DRAG_B"] = 2.4, 5.6              # weekly catch-up hazard, mean 0.30
# ---- 3.3 spillover --------------------------------------------------------
P["GEO_UPLIFT_OTHER"] = 1.75   # 1.80 last round; the two river-corridor fronts
                               # quietened (Sud Ubangi no case since 22 Sep,
                               # Bas-Uele none since 26 Sep) while North Kivu
                               # flared, which mostly re-weights rather than lifts
P["GEO_UPLIFT_UGANDA"] = 1.55
P["K_DISP"] = 0.18             # Althaus 2015 EVD offspring dispersion
P["W"] = {"South Sudan": 0.375, "Rwanda": 0.165, "Republic of the Congo": 0.115,
          "Central African Republic": 0.115, "Burundi": 0.085, "Tanzania": 0.065,
          "Zambia": 0.040, "Angola": 0.040}
P["RC_CTRL"] = {"South Sudan": 0.80, "Republic of the Congo": 0.60,
                "Central African Republic": 0.90, "Rwanda": 0.25,
                "Burundi": 0.65, "Tanzania": 0.50, "Zambia": 0.40,
                "Angola": 0.45, "Uganda": 0.35}
P["PROB_FLOOR"] = 0.001
P["TG"], P["SD_G"] = 15.3, 9.3                   # NEJM 2014 serial interval
# ---- 3.2 turning points ---------------------------------------------------
P["U_CASES"], P["U_DEATHS"] = FIT["U_cases"], FIT["U_deaths"]
P["BAND_FRAC"], P["BAND_FLOOR"] = 0.60, 0.09

# ============================================================ SAMPLERS
def norm(mu=0.0, sd=1.0):
    return random.gauss(mu, sd)

def trunc_norm(mu, sd, lo, hi):
    for _ in range(200):
        x = random.gauss(mu, sd)
        if lo <= x <= hi:
            return x
    return min(hi, max(lo, mu))

def poisson(lam):
    """Knuth for small lambda, Hoermann PTRS for large."""
    if lam <= 0:
        return 0
    if lam < 12.0:
        L, k, p = math.exp(-lam), 0, 1.0
        while True:
            k += 1
            p *= random.random()
            if p <= L:
                return k - 1
    b = 0.931 + 2.53 * math.sqrt(lam)
    a = -0.059 + 0.02483 * b
    vr = 0.9277 - 3.6224 / (b - 2)
    inv_alpha = 1.1239 + 1.1328 / (b - 3.4)
    while True:
        u = random.random() - 0.5
        v = random.random()
        us = 0.5 - abs(u)
        k = int((2 * a / us + b) * u + lam + 0.43)
        if us >= 0.07 and v <= vr:
            return k
        if k < 0 or (us < 0.013 and v > us):
            continue
        if (math.log(v * inv_alpha / (a / (us * us) + b)) <=
                -lam + k * math.log(lam) - math.lgamma(k + 1)):
            return k

def nbinom(mu, phi):
    if mu <= 0:
        return 0
    return poisson(random.gammavariate(phi, mu / phi))

def chol2(cov):
    a = math.sqrt(max(cov[0][0], 1e-18))
    b = cov[0][1] / a
    c = math.sqrt(max(cov[1][1] - b * b, 1e-18))
    return a, b, c

def gamma_pdf_disc(mean, cv, lmax):
    """discretised gamma pmf on 0..lmax"""
    k = 1.0 / (cv * cv)
    th = mean / k
    def cdf(x):
        if x <= 0: return 0.0
        a, xx = k, x / th
        if xx < a + 1:
            s, term, n = 1.0 / a, 1.0 / a, 0
            while n < 600:
                n += 1
                term *= xx / (a + n)
                s += term
                if abs(term) < abs(s) * 1e-15: break
            return s * math.exp(-xx + a * math.log(xx) - math.lgamma(a))
        tiny = 1e-300
        b_, c_, d_, h_ = xx + 1 - a, 1 / tiny, 1 / (xx + 1 - a), 1 / (xx + 1 - a)
        for i in range(1, 600):
            an = -i * (i - a)
            b_ += 2
            d_ = an * d_ + b_
            if abs(d_) < tiny: d_ = tiny
            c_ = b_ + an / c_
            if abs(c_) < tiny: c_ = tiny
            d_ = 1 / d_
            de = d_ * c_
            h_ *= de
            if abs(de - 1) < 1e-15: break
        return 1.0 - math.exp(-xx + a * math.log(xx) - math.lgamma(a)) * h_
    return [cdf(i + 1) - cdf(i) for i in range(lmax + 1)], cdf

def gamma_cdf(mean, cv):
    _, cdf = gamma_pdf_disc(mean, cv, 0)
    return cdf

# ============================================================ PRE-ANCHOR CASES
# day-of-week-neutral latent case intensity on the 20 days before the anchor,
# taken straight from the published daily increments
pre_lat = {}
for i in range(1, 25):
    d = ANCHOR - dt.timedelta(days=i - 1)
    v = FIT["daily_last21"].get(str(d))
    if v and v[0] is not None:
        pre_lat[-(i - 1)] = v[0] / dowC[d.weekday()]
# fill any gap with the trailing 7-day neutral mean
TR = FIT["trailing"]
fill = TR["cases"]["7"]["per_day"]
for i in range(0, 25):
    pre_lat.setdefault(-i, fill)

# ============================================================ LEVEL / BMA
wins = list(P["BMA_W"].keys())
wts = [P["BMA_W"][w] for w in wins]
fitC = {w: FIT["fits"]["cases"][w] for w in wins}
fitD = {w: FIT["fits"]["deaths"][w] for w in wins}
BMA_LEVEL_C = sum(P["BMA_W"][w] * fitC[w]["level_per_day"] for w in wins)
BMA_LEVEL_D = sum(P["BMA_W"][w] * fitD[w]["level_per_day"] for w in wins)
BMA_GROWTH_C = sum(P["BMA_W"][w] * fitC[w]["growth_per_week"] for w in wins)
BMA_GROWTH_D = sum(P["BMA_W"][w] * fitD[w]["growth_per_week"] for w in wins)
BMA_B_C = sum(P["BMA_W"][w] * fitC[w]["b"] for w in wins)

m7, m14 = TR["cases"]["7"]["per_day"], TR["cases"]["14"]["per_day"]
REALISED = P["REALISED_W7"] * m7 + (1 - P["REALISED_W7"]) * m14
LEVEL_TARGET = P["LEVEL_SHRINK_W"] * REALISED + (1 - P["LEVEL_SHRINK_W"]) * BMA_LEVEL_C
EPS_LEVEL_MEAN = math.log(LEVEL_TARGET / BMA_LEVEL_C)

# median-parameter deterministic path (for the turning-point centres m_k)
MED_B = sorted(((fitC[w]["b"], P["BMA_W"][w]) for w in wins))
acc, MEDIAN_B_C = 0.0, None
for b_, w_ in MED_B:
    acc += w_
    if acc >= 0.5 and MEDIAN_B_C is None:
        MEDIAN_B_C = b_
MED_BD = sorted(((fitD[w]["b"], P["BMA_W"][w]) for w in wins))
acc, MEDIAN_B_D = 0.0, None
for b_, w_ in MED_BD:
    acc += w_
    if acc >= 0.5 and MEDIAN_B_D is None:
        MEDIAN_B_D = b_

def tau(t):
    T = P["TAU_T"]
    return T * (1.0 - math.exp(-t / T))

def det_week(bslope, level, end_off):
    """deterministic day-of-week-neutral 7-day total ending `end_off` days
       after the anchor, under slope `bslope` and anchor level `level`."""
    return sum(level * math.exp(bslope * tau(end_off - j)) for j in range(7))

W_NOW_OBS_C = TR["cases"]["7"]["total"]
W_NOW_OBS_D = TR["deaths"]["7"]["total"]

det_now_C = det_week(MEDIAN_B_C, LEVEL_TARGET, 0)
m_C = [math.log(det_week(MEDIAN_B_C, LEVEL_TARGET, d) / det_now_C) for d in DFA]
det_now_D = det_week(MEDIAN_B_D, LEVEL_TARGET * P["CFR0"], 0)
m_D = [math.log(det_week(MEDIAN_B_D, LEVEL_TARGET * P["CFR0"], d) / det_now_D) for d in DFA]
w_C = [max(P["BAND_FRAC"] * (abs(m) + P["U_CASES"]), P["BAND_FLOOR"]) for m in m_C]
w_D = [max(P["BAND_FRAC"] * (abs(m) + P["U_DEATHS"]), P["BAND_FLOOR"]) for m in m_D]

# ============================================================ SPILLOVER SETUP
# Jeffreys Gamma(0.5, exposure) posterior hazards, expressed per
# "current-week equivalent" of DRC reported incidence.
EXP_OTHER = A_C / W_NOW_OBS_C                       # 18.64 current-weeks
H_OTHER = (0.5 / EXP_OTHER) * P["GEO_UPLIFT_OTHER"]
UG_SINCE = A_C - 1048                               # cases since Uganda's last
EXP_UG = UG_SINCE / W_NOW_OBS_C
H_UG = (0.5 / EXP_UG) * P["GEO_UPLIFT_UGANDA"]
def p_onward(Rc, k=P["K_DISP"]):
    return 1.0 - (1.0 + Rc / k) ** (-k)
P_ONWARD = {c: p_onward(r) for c, r in P["RC_CTRL"].items()}
# lag from an imported case's confirmation to the first secondary confirmation:
# minimum of m = Rc / P(>=1 onward) serial intervals, F_min(t) = 1-(1-F(t))^m
SI_CDF = gamma_cdf(P["TG"], P["SD_G"] / P["TG"])
def p_secondary_within(Rc, days):
    p1 = p_onward(Rc)
    m = max(1.0, Rc / p1)
    F = SI_CDF(days)
    return 1.0 - (1.0 - F) ** m

# ============================================================ MAIN LOOP
qlev = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
store = {("cases", "new"): [[] for _ in HORIZ], ("cases", "cumulative"): [[] for _ in HORIZ],
         ("deaths", "new"): [[] for _ in HORIZ], ("deaths", "cumulative"): [[] for _ in HORIZ]}
regime = {"cases": [[0, 0, 0, 0] for _ in HORIZ], "deaths": [[0, 0, 0, 0] for _ in HORIZ]}
# regime index: 0 continued_trend, 1 plateau, 2 peak_decline, 3 reacceleration
spill_hit = {c: [[0, 0] for _ in HORIZ] for c in NEIGHBOURS + ["ANY_NEIGHBOUR"]}

# --- underreporting draws, resampled by the true-CFR importance weight ------
CUM_CFR = A_D / A_C
raw = []
for _ in range(NPATH):
    rc = min(1.0, math.exp(math.log(P["RC_MED"]) + norm(0, P["RC_SIG"])))
    s = trunc_norm(P["S_MEAN"], P["S_SD"], 0.35, 0.92)
    ac = max(0.02, min(0.98, trunc_norm(P["SWAB_MEAN"], P["SWAB_SD"], 0.15, 0.95)
                       * random.betavariate(P["ALERT_A"], P["ALERT_B"])))
    rd = min(1.0, ac / (ac * (1 - s) + s))
    tc = CUM_CFR * rc / rd
    if tc <= P["TRUECFR_LO"] or tc >= P["TRUECFR_HI"]:
        w = 0.0
    else:
        z = (math.log(tc) - math.log(P["TRUECFR_MED"])) / P["TRUECFR_SIG"]
        w = math.exp(-0.5 * z * z) / tc
    raw.append((rc, rd, w))
tot_w = sum(r[2] for r in raw)
# systematic resampling -> equally weighted pairs
cum, pos, step, out_pairs = 0.0, random.random() * tot_w / NPATH, tot_w / NPATH, []
i = 0
for rc, rd, w in raw:
    cum += w
    while pos < cum and len(out_pairs) < NPATH:
        out_pairs.append((rc, rd))
        pos += step
while len(out_pairs) < NPATH:
    out_pairs.append(out_pairs[-1])
random.shuffle(out_pairs)
RC_DRAWS = [p[0] for p in out_pairs]
RD_DRAWS = [p[1] for p in out_pairs]
# The spillover hazard is calibrated on REPORTED exposure, so the per-path
# "true prevalence" uplift (RC_MED / r_C) must average 1 across paths or the
# Jeffreys calibration would be silently inflated by Jensen's inequality.
SCALE_NORM = sum(P["RC_MED"] / r for r in RC_DRAWS) / len(RC_DRAWS)

chols = {w: chol2(fitC[w]["cov"]) for w in wins}
cholsD = {w: chol2(fitD[w]["cov"]) for w in wins}
cumw = []
s_ = 0.0
for w in wts:
    s_ += w
    cumw.append(s_)

base_rate = W_NOW_OBS_C / 7.0

for ip in range(NPATH):
    # --- window draw
    u = random.random()
    wi = 0
    while wi < len(cumw) - 1 and u > cumw[wi]:
        wi += 1
    wk = wins[wi]
    fc, fd = fitC[wk], fitD[wk]
    ca, cb, cc = chols[wk]
    z1, z2 = norm(), norm()
    a_ = fc["a"] + ca * z1
    b_ = fc["b"] + cb * z1 + cc * z2
    alpha = a_ + EPS_LEVEL_MEAN + norm(0, P["EPS_LEVEL_SD"])
    beta = b_ + norm(P["TRUNC_MEAN"], P["TRUNC_SD"]) + norm(P["DASC_MEAN"], P["DASC_SD"])
    phiC = fc["phi"]
    phiD = fd["phi"]
    # --- regime step
    if random.random() < P["STEP_PROB"]:
        sstep = norm(0.0, P["STEP_SD"])
        sday = random.randint(P["STEP_DAY_LO"], P["STEP_DAY_HI"])
    else:
        sstep, sday = 0.0, 10 ** 9
    # --- cfr
    cfr0 = trunc_norm(P["CFR0"], P["CFR0_SD"], P["CFR_LO"], P["CFR_HI"])
    mix = norm(P["CFR_MIX_MEAN"], P["CFR_MIX_SD"])
    lcfr = math.log(cfr0)
    # --- batch multipliers, one per simulated week
    batch = []
    for _ in range(5):
        f = 1.0
        if random.random() < P["BATCH_UP_P"]:
            f *= math.exp(math.log(1 + P["BATCH_UP_MED"]) + norm(0, P["BATCH_UP_SD"]))
        if random.random() < P["BATCH_DN_P"]:
            f *= (1 + P["BATCH_DN_MED"])
        batch.append(f)
    # --- simulate
    rw = 0.0
    lat = dict(pre_lat)           # day offset -> dow-neutral latent intensity
    newc, newd = [], []
    cum_c, cum_d = 0, 0
    ci, di = [], []
    for t in range(1, NDAY + 1):
        day = ANCHOR + dt.timedelta(days=t)
        rw += norm(0, P["RW_SD"])
        ex = beta * tau(t) + (sstep * (t - sday) if t > sday else 0.0)
        lam = math.exp(alpha + ex + rw) * batch[(t - 1) // 7]
        lat[t] = lam
        mu = lam * dowC[day.weekday()]
        c = nbinom(mu, phiC)
        newc.append(c)
        cum_c += c
        # deaths
        lcfr += norm(0, P["CFR_RW_SD"]) + mix
        exp_d = math.exp(lcfr) * sum(KER[l] * lat.get(t - l, pre_lat.get(t - l, fill))
                                     for l in range(LMAX + 1)) * dowD[day.weekday()]
        d_ = nbinom(exp_d, phiD)
        newd.append(d_)
        cum_d += d_
        ci.append(cum_c); di.append(cum_d)
    # --- numbers
    for k, dd in enumerate(DFA):
        if k == 0:
            nc = ci[dd - 1]
            nd = di[dd - 1]
        else:
            nc = ci[dd - 1] - ci[dd - 8]
            nd = di[dd - 1] - di[dd - 8]
        store[("cases", "new")][k].append(nc)
        store[("deaths", "new")][k].append(nd)
        store[("cases", "cumulative")][k].append(A_C + ci[dd - 1])
        store[("deaths", "cumulative")][k].append(A_D + di[dd - 1])
        # --- turning points, on the 7 days ending at the horizon
        wkC = ci[dd - 1] - ci[dd - 8]
        wkD = di[dd - 1] - di[dd - 8]
        xC = math.log(max(wkC, 0.5) / W_NOW_OBS_C)
        xD = math.log(max(wkD, 0.5) / W_NOW_OBS_D)
        for met, x, mk, wkk, U in (("cases", xC, m_C[k], w_C[k], P["U_CASES"]),
                                   ("deaths", xD, m_D[k], w_D[k], P["U_DEATHS"])):
            if x <= mk - wkk:
                regime[met][k][2] += 1          # peak_decline
            elif x <= mk + wkk:
                regime[met][k][0] += 1          # continued_trend
            elif x <= U:
                regime[met][k][1] += 1          # plateau
            else:
                regime[met][k][3] += 1          # reacceleration
    # --- spillover: daily Poisson importation hazard on this path
    rc_draw = RC_DRAWS[ip]
    prev_scale = (P["RC_MED"] / rc_draw) / SCALE_NORM   # larger true epidemic ->
    #                                             more hazard; mean-1 normalised
    lam_o = [0.0] * (NDAY + 1)
    for t in range(1, NDAY + 1):
        psi = (newc[t - 1] / base_rate) * prev_scale
        lam_o[t] = psi
    # cumulative hazard to each horizon, per neighbour
    done_imp = {c: False for c in NEIGHBOURS}
    done_loc = {c: False for c in NEIGHBOURS}
    first_imp_day = {}
    for c in NEIGHBOURS:
        h = (H_UG if c == "Uganda" else H_OTHER * P["W"][c]) / 7.0   # per day
        tfirst = None
        for t in range(1, NDAY + 1):
            if tfirst is None and random.random() < 1.0 - math.exp(-h * lam_o[t]):
                tfirst = t
        if tfirst is not None:
            first_imp_day[c] = tfirst
    anyimp = [False] * len(HORIZ)
    anyloc = [False] * len(HORIZ)
    for c in NEIGHBOURS:
        tf = first_imp_day.get(c)
        loc_day = None
        if tf is not None and random.random() < P_ONWARD[c]:
            # lag from the imported case's confirmation to the first secondary
            # confirmation: inverse-cdf draw of min of m = Rc/P(>=1) serial intervals
            u2 = random.random()
            lo, hi = 0.0, 150.0
            for _ in range(36):
                mid = 0.5 * (lo + hi)
                if p_secondary_within(P["RC_CTRL"][c], mid) < u2:
                    lo = mid
                else:
                    hi = mid
            loc_day = tf + 0.5 * (lo + hi)
        for k, dd in enumerate(DFA):
            if tf is not None and tf <= dd:
                spill_hit[c][k][0] += 1
                anyimp[k] = True
                if loc_day is not None and loc_day <= dd:
                    spill_hit[c][k][1] += 1
                    anyloc[k] = True
    for k in range(len(HORIZ)):
        if anyimp[k]:
            spill_hit["ANY_NEIGHBOUR"][k][0] += 1
        if anyloc[k]:
            spill_hit["ANY_NEIGHBOUR"][k][1] += 1

# ============================================================ QUANTILES
def quant(xs, qs):
    ys = sorted(xs)
    n = len(ys)
    out = []
    for q in qs:
        h = (n - 1) * q / 100.0
        lo = int(math.floor(h)); hi = min(n - 1, lo + 1)
        out.append(ys[lo] + (h - lo) * (ys[hi] - ys[lo]))
    return out

numbers = {}
for (met, typ), lists in store.items():
    numbers[met + "|" + typ] = [quant(lists[k], qlev) for k in range(len(HORIZ))]

tp = {}
for met in ("cases", "deaths"):
    tp[met] = []
    for k in range(len(HORIZ)):
        ct, pl, pk, re_ = regime[met][k]
        n = ct + pl + pk + re_
        tp[met].append({"continued_trend": ct / n, "plateau": pl / n,
                        "peak_decline": pk / n, "reacceleration": re_ / n})

spill = {}
for c, arr in spill_hit.items():
    spill[c] = [[arr[k][0] / NPATH, arr[k][1] / NPATH] for k in range(len(HORIZ))]

# ---- 3.4 underreporting quantiles (from the resampled pairs)
under = {}
for met, draws in (("cases", RC_DRAWS), ("deaths", RD_DRAWS)):
    r = quant(draws, qlev)
    under[met] = {"reporting_rate": r,
                  "underreporting_rate": [1.0 - x for x in reversed(r)],
                  "underreporting_factor": [1.0 / x for x in reversed(r)]}

# ============================================================ 3.5 LATE REPORTING
onset_days = [CURRENT_WEEK_ENDING - dt.timedelta(days=i) for i in range(7)]
gap_to_week_end = [(CURRENT_WEEK_ENDING - d).days for d in onset_days]   # 0..6
sc = {"cases": {"u0": [], "late": [[] for _ in range(4)], "still": [[] for _ in range(4)]},
      "deaths": {"u0": [], "late": [[] for _ in range(4)], "still": [[] for _ in range(4)]}}
for _ in range(NSC):
    pm = random.betavariate(P["PM_SHARE_A"], P["PM_SHARE_B"])
    mu_live = max(1.5, norm(P["LIVE_MEAN_MU"], P["LIVE_MEAN_SD"]))
    mu_pm = max(4.0, norm(P["PM_MEAN_MU"], P["PM_MEAN_SD"]))
    mu_d = max(0.8, norm(P["DTH_MEAN_MU"], P["DTH_MEAN_SD"]))
    Fl = gamma_cdf(mu_live, P["LIVE_CV"])
    Fp = gamma_cdf(mu_pm, P["PM_CV"])
    Fd = gamma_cdf(mu_d, P["DTH_CV"])
    epsC = random.betavariate(P["EPSC_A"], P["EPSC_B"])
    epsD = random.betavariate(P["EPSD_A"], P["EPSD_B"])
    h = random.betavariate(P["DRAG_A"], P["DRAG_B"])
    for met, F_, eps in (("cases", None, epsC), ("deaths", None, epsD)):
        rho = []
        for k in range(0, 5):
            tgt = 7 * k           # days from current_week_ending to end of week k
            acc = 0.0
            for g in gap_to_week_end:
                tt = g + tgt
                if met == "cases":
                    acc += pm * Fp(tt) + (1 - pm) * Fl(tt)
                else:
                    acc += Fd(tt)
            Fk = acc / 7.0
            rho.append((1 - eps) * Fk + eps * (1 - (1 - h) ** k))
        u0 = 1.0 - rho[0]
        sc[met]["u0"].append(u0)
        for k in range(1, 5):
            sc[met]["late"][k - 1].append(rho[k] - rho[k - 1])
            sc[met]["still"][k - 1].append(1.0 - rho[k])
late = {}
for met in ("cases", "deaths"):
    late[met] = {"unreported_this_week": quant(sc[met]["u0"], qlev),
                 "late_report_fraction": [quant(sc[met]["late"][k], qlev) for k in range(4)],
                 "still_unreported_fraction": [quant(sc[met]["still"][k], qlev) for k in range(4)]}

# ============================================================ WRITE
frame = {
    "forecast_date": str(FORECAST_DATE), "cutoff": FIT["cutoff"],
    "anchor_date": str(ANCHOR), "anchor_cases": A_C, "anchor_deaths": A_D,
    "cumulative_cfr": CUM_CFR,
    "horizons": [str(h) for h in HORIZ], "days_from_anchor": DFA,
    "current_week_ending": str(CURRENT_WEEK_ENDING),
    "neighbours": NEIGHBOURS, "seed": SEED, "npath": NPATH, "nsc": NSC,
    "params": {k: (v if not isinstance(v, dict) else v) for k, v in P.items()},
    "derived": {
        "BMA_level_cases": BMA_LEVEL_C, "BMA_level_deaths": BMA_LEVEL_D,
        "BMA_growth_week_cases": BMA_GROWTH_C, "BMA_growth_week_deaths": BMA_GROWTH_D,
        "median_b_cases": MEDIAN_B_C, "median_b_deaths": MEDIAN_B_D,
        "median_growth_week_cases": math.exp(7 * MEDIAN_B_C) - 1,
        "median_growth_week_deaths": math.exp(7 * MEDIAN_B_D) - 1,
        "mean7": m7, "mean14": m14, "realised_blend": REALISED,
        "level_target": LEVEL_TARGET, "eps_level_mean": EPS_LEVEL_MEAN,
        "W_now_cases": W_NOW_OBS_C, "W_now_deaths": W_NOW_OBS_D,
        "det_now_cases": det_now_C, "det_now_deaths": det_now_D,
        "m_cases": m_C, "m_deaths": m_D, "w_cases": w_C, "w_deaths": w_D,
        "tau30_over_30": tau(30) / 30.0,
        "exposure_weeks_other": EXP_OTHER, "hazard_other_per_week": H_OTHER,
        "exposure_weeks_uganda": EXP_UG, "hazard_uganda_per_week": H_UG,
        "p_onward": P_ONWARD,
        "kernel_mean_lag": sum(i * w for i, w in enumerate(KER)),
        "community_share_7d": FIT["community_share_7d"],
        "community_share_13d": FIT["community_share_13d"],
        "CFR0": P["CFR0"],
    },
}
json.dump(frame, open(os.path.join(CODE, "2026-10-06_all-forecast-full_frame.json"), "w"),
          indent=1, default=str)
frame["derived"]["scale_norm"] = SCALE_NORM
frame["derived"]["weekly_equiv_median"] = [
    numbers["cases|new"][0][9] * 7.0 / DFA[0]] + [numbers["cases|new"][k][9] for k in (1, 2, 3)]
frame["derived"]["weekly_equiv_median_deaths"] = [
    numbers["deaths|new"][0][9] * 7.0 / DFA[0]] + [numbers["deaths|new"][k][9] for k in (1, 2, 3)]
frame["derived"]["incident_dc_ratio_median"] = [
    numbers["deaths|new"][k][9] / numbers["cases|new"][k][9] for k in range(4)]
frame["derived"]["cum_cfr_median"] = [
    numbers["deaths|cumulative"][k][9] / numbers["cases|cumulative"][k][9] for k in range(4)]
json.dump(frame, open(os.path.join(CODE, "2026-10-06_all-forecast-full_frame.json"), "w"),
          indent=1, default=str)
json.dump({"qlev": qlev, "numbers": numbers, "turning_points": tp,
           "spillover": spill, "underreporting": under, "late": late},
          open(os.path.join(CODE, "2026-10-06_all-forecast-full_draws.json"), "w"),
          indent=1)

# -------------------------------------------------------------- report
print("anchor", ANCHOR, A_C, A_D, "| horizons", [str(h) for h in HORIZ], DFA)
print("BMA level cases %.2f/d  deaths %.2f/d | BMA growth %.2f%%/wk  median %.2f%%/wk"
      % (BMA_LEVEL_C, BMA_LEVEL_D, 100 * BMA_GROWTH_C,
         100 * (math.exp(7 * MEDIAN_B_C) - 1)))
print("mean7 %.2f mean14 %.2f realised %.2f -> LEVEL_TARGET %.2f  eps_mean %+.4f"
      % (m7, m14, REALISED, LEVEL_TARGET, EPS_LEVEL_MEAN))
print("implied death level at anchor %.2f/d vs BMA death level %.2f/d"
      % (LEVEL_TARGET * P["CFR0"], BMA_LEVEL_D))
print("kernel mean lag %.2f d | CFR0 %.4f" % (sum(i * w for i, w in enumerate(KER)), P["CFR0"]))
print("m_cases", [round(x, 4) for x in m_C], "w", [round(x, 4) for x in w_C])
print("m_deaths", [round(x, 4) for x in m_D], "w", [round(x, 4) for x in w_D])
print("det_now cases %.1f (obs %d) deaths %.1f (obs %d)"
      % (det_now_C, W_NOW_OBS_C, det_now_D, W_NOW_OBS_D))
print()
for met in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        q = numbers[met + "|" + typ]
        print(met, typ, [(int(round(q[k][9])), int(round(q[k][0])), int(round(q[k][18])))
                         for k in range(4)])
print()
for met in ("cases", "deaths"):
    for ev in ("continued_trend", "plateau", "peak_decline", "reacceleration"):
        print(met, ev, [round(tp[met][k][ev], 3) for k in range(4)])
print()
for c in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    print("%-26s imp" % c, [round(spill[c][k][0], 4) for k in range(4)],
          "loc", [round(spill[c][k][1], 4) for k in range(4)])
print()
print("hazards: other %.5f/wk (exp %.2f wk)  uganda %.5f/wk (exp %.2f wk)"
      % (H_OTHER, EXP_OTHER, H_UG, EXP_UG))
print("reporting_rate cases med %.3f (90%% %.3f-%.3f) deaths med %.3f (90%% %.3f-%.3f)"
      % (under["cases"]["reporting_rate"][9], under["cases"]["reporting_rate"][0],
         under["cases"]["reporting_rate"][18], under["deaths"]["reporting_rate"][9],
         under["deaths"]["reporting_rate"][0], under["deaths"]["reporting_rate"][18]))
print("implied true CFR at medians %.4f"
      % (CUM_CFR * under["cases"]["reporting_rate"][9] / under["deaths"]["reporting_rate"][9]))
for met in ("cases", "deaths"):
    print(met, "u0 %.3f" % late[met]["unreported_this_week"][9],
          "late", [round(late[met]["late_report_fraction"][k][9], 3) for k in range(4)],
          "still", [round(late[met]["still_unreported_fraction"][k][9], 3) for k in range(4)])
