#!/usr/bin/env python3
"""
2026-10-06 combined five-deliverable forecast -- STEP 2/3: the shared Monte Carlo.

One set of simulated paths and one set of reporting-rate draws produce all five
deliverables, so the Step-4 coherence relations hold structurally.

Inputs : reasoning/code/2026-10-06_all-forecast-full_fit.json  (written by _fit.py)
         data/processed/DRC_numerical_data_daily.csv            (anchors re-read)
Outputs: reasoning/code/2026-10-06_all-forecast-full_draws.json (all quantiles +
         diagnostics); the CSV writer (_write_csv.py) turns these into the five files.

Every judgment call is a NAMED, DOCUMENTED parameter in the PARAMS block below.
Pure standard library (no numpy available in this environment).
"""
import csv, json, math, os, random, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "reasoning", "code")
FIT = json.load(open(os.path.join(CODE, "2026-10-06_all-forecast-full_fit.json")))
OUT = os.path.join(CODE, "2026-10-06_all-forecast-full_draws.json")

SEED = 20261006
random.seed(SEED)

# =============================================================================
# PARAMS -- every judgment call, named and documented
# =============================================================================
P = {}

# ---- sample sizes
_SCALE = float(os.environ.get("BDBV_SCALE", "1.0"))   # test runs only; 1.0 for the real run
P["N_PATHS"] = int(100000 * _SCALE)   # case/death paths -> numbers + turning points
P["N_SPILL"] = int(25000 * _SCALE)    # subsample of paths used for the spillover integral
P["N_LR"] = int(200000 * _SCALE)      # late-reporting scenario draws

# ---- (1) Bayesian model averaging over the eight nested trend windows.
# Flattened relative to the 2026-09-29 round, which put 0.30 on the two steepest
# short windows and under-predicted +1 (observed ~79th percentile).  The steep
# short windows (-9.2%/wk, -10.3%/wk) now miss their own endpoint badly: the last
# four published days average 67.8 cases/day against a fitted anchor level of
# 55-56/day.  Near-flat weights with a mild tilt to the middle are the honest
# choice after two mis-calibrations in opposite directions.
P["BMA_W"] = [0.12, 0.13, 0.14, 0.13, 0.14, 0.12, 0.12, 0.10]   # 07-13 ... 09-07

# ---- (2) level target: three-way blend (documented in the reasoning file)
#   a) BMA fitted level at the anchor, which embeds the eight-window trend (60.54)
#   b) realised day-of-week-neutral 7-day mean at the anchor (64.71 cases/day)
#   c) the mean of two short, trend-aware LOCAL log-linear fits, 14-day (67.36,
#      +14.4%/wk) and 21-day (58.18, -5.3%/wk).  They straddle because the series
#      sawtooths; averaging them is the symmetric, honest reading, and it keeps
#      the level from being pinned to either a trough week or a rebound week.
P["LEVEL_W_BMA"] = 0.30
P["LEVEL_W_REALISED"] = 0.45
P["LEVEL_W_LOCAL"] = 0.25
P["LEVEL_SD"] = 0.090          # sd of the log-level draw (0.070 last round);
                               # widened for the demonstrated weekly sawtooth
                               # (week ratios 0.749 ... 1.208 since 1 Aug) and
                               # because the local level estimators span 58-67/day

# ---- (3) trend damping
P["TAU_T"] = 60.0              # tau(t) = T*(1-exp(-t/T)); tau(30)/30 = 0.78
                               # damping a decline means it FLATTENS, the
                               # conservative choice in an outbreak that has
                               # re-ignited four provinces and whose three-week
                               # decline has just stalled.

# ---- (4) corrections to the reported-count slope
P["TRUNC_MEAN"] = 0.0003       # /day. The DRC series is CONFIRMATION-dated, so it
P["TRUNC_SD"] = 0.0010         # is not right-truncated; only residual reconciliation.
P["ASC_MEAN"] = -0.0005        # /day future ascertainment drift. Slightly negative:
                               # national samples analysed fell 429 -> 378/day
                               # (-12%) while positivity rose 13.5% -> 17.1%, and
                               # North Kivu ran 28.4% positivity on 116 samples on
                               # 2 Oct with contact follow-up at 60.2%.
P["ASC_SD"] = 0.0050           # /day  (+/-15% over 30 days at 1 sd)

# ---- (5) regime step (a change in response performance, either direction)
P["P_STEP"] = 0.32             # raised from 0.28: the decline has stalled, only
                               # 51.1% of investigated suspects were referred on
                               # 2 Oct, Bunia burial teams were on strike, and
                               # North Kivu's course has turned twice in six weeks.
P["STEP_SD"] = 0.018           # /day, N(0, .) applied from a day drawn U[5,25]
P["STEP_DAY_LO"], P["STEP_DAY_HI"] = 5, 25

# ---- (6) latent random walk
P["RW_SD"] = 0.023             # /day

# ---- (7) reporting artefacts in the observation layer
P["P_BATCH_UP_WEEK"] = 0.10    # upward reconciliation, median +8%
P["BATCH_UP_LOGMED"] = math.log(1.08)
P["BATCH_UP_LOGSD"] = 0.05
P["P_BATCH_DOWN_WEEK"] = 0.06  # downward harmonisation, -5%
P["BATCH_DOWN_MULT"] = 0.95

# ---- (8) deaths: detection kernel and incident CFR
P["KERNEL_MEAN"] = 3.5         # days; shorter than last round (3.8) because the
P["KERNEL_SD"] = 2.9           # community-death share of confirmed deaths rose
P["KERNEL_MAXLAG"] = 9         # 62.9% -> 70.2%: for those the death IS detection.
P["CFR_BLEND"] = [0.25, 0.30, 0.25, 0.20]       # weights on 7/14/21/28-day deconvolutions;
                               # flatter than last round because the 7-day value
                               # (0.549) is a clear outlier against 0.482/0.465/0.480
P["CFR_SD"] = 0.040            # path-level sd around the deconvolved CFR0
P["CFR_LO"], P["CFR_HI"] = 0.36, 0.64
P["CFR_RW_SD"] = 0.005         # /day log random walk on the incident CFR
P["CFR_MIX_DRIFT_SD"] = 0.0008 # /day case-mix drift: North Kivu (CFR 59.1%) is
                               # taking a rising share of national cases, which
                               # pushes the incident ratio up, not down.
P["CFR_MIX_DRIFT_MEAN"] = 0.0003

# ---- (9) turning points
P["BAND_FRAC"] = 0.60          # band half-width = max(BAND_FRAC*(|m_k|+U), BAND_MIN)
P["BAND_MIN"] = 0.09

# ---- (10) underreporting (present-state nowcast)
P["RC_MED"] = 0.290            # cases: WHO 2nd IHR EC (28 Aug 2026) "3 to 4 times
                               # larger" => r in [0.25, 0.333]; Africa CDC 30-40%
                               # (21 Aug) and 3x (2 Sep).  Trimmed from 0.300 last
                               # round because testing volume fell 12% while
                               # positivity rose 3.6 points.
P["RC_LOGSD"] = 0.30
P["S_COMM_MEAN"] = 0.690       # share of confirmed deaths that are community
P["S_COMM_SD"] = 0.033         # post-mortem confirmations (7 d 0.702, 14 d 0.664)
P["SWAB_YIELD_MEAN"] = 0.600   # bodies swabbed / safe-burial alerts acted on
P["SWAB_YIELD_SD"] = 0.085     # 2 Oct: Ituri 38/69, North Kivu 51/51, Haut-Uele 6/7
P["ALERT_CAPTURE_A"] = 8.8     # Beta(a,b) share of community deaths that generate
P["ALERT_CAPTURE_B"] = 5.4     # a burial alert at all (mean 0.620)
P["TRUE_CFR_MED"] = 0.330      # EClinicalMedicine pooled BDBV CFR 32.8% (25.8-40.2)
P["TRUE_CFR_LOGSD"] = 0.25
P["TRUE_CFR_LO"], P["TRUE_CFR_HI"] = 0.20, 0.60

# ---- (11) late reporting (recent-week backfill)
P["PM_SHARE_A"], P["PM_SHARE_B"] = 14.1, 25.9   # Beta mean 0.353 = 160/453, the
                               # share of new confirmations that are post-mortem
P["DELAY_LIVE_MEAN_MU"] = 6.0  # onset -> confirmation for living cases (days)
P["DELAY_LIVE_MEAN_SD"] = 1.2
P["DELAY_LIVE_CV"] = 0.58
P["DELAY_PM_MEAN_MU"] = 11.5   # onset -> death (Nash 9.3 d) -> alert -> swab -> lab
P["DELAY_PM_MEAN_SD"] = 1.8
P["DELAY_PM_CV"] = 0.43
P["DELAY_D_MEAN_MU"] = 3.2     # death -> confirmed-death report
P["DELAY_D_MEAN_SD"] = 0.9
P["DELAY_D_CV"] = 0.85
P["EPS_C_A"], P["EPS_C_B"] = 2.25, 22.75        # dragged (retrospective) share, cases
P["EPS_D_A"], P["EPS_D_B"] = 2.42, 19.58        # dragged share, deaths
P["H_DRAG_A"], P["H_DRAG_B"] = 2.4, 5.6         # weekly catch-up hazard, mean 0.30

# ---- (12) spillover
P["GEO_UPLIFT_OTHER"] = 1.75   # correction for the fact that the accumulated
                               # event-free exposure was not accrued against
                               # today's map.  Trimmed from 1.80: Dungu (South
                               # Sudan border) has been silent since 18 Sep and
                               # Sud Ubangi since 22 Sep, but North Kivu has
                               # expanded south into Lubero territory.
P["GEO_UPLIFT_UGANDA"] = 1.50
P["UGANDA_LASTCASE_CUM"] = 1048   # DRC cumulative confirmed cases on 2026-06-21,
                                  # Uganda's last confirmed case
P["K_DISP"] = 0.18             # EVD offspring dispersion (Althaus 2015)
P["W"] = {                     # share of the eight-neighbour hazard
    "South Sudan": 0.370, "Rwanda": 0.165, "Republic of the Congo": 0.130,
    "Central African Republic": 0.125, "Burundi": 0.075, "Tanzania": 0.060,
    "Zambia": 0.040, "Angola": 0.035}
P["RC_CTRL"] = {               # controlled reproduction number in the neighbour
    "South Sudan": 0.80, "Rwanda": 0.25, "Republic of the Congo": 0.60,
    "Central African Republic": 0.90, "Burundi": 0.65, "Tanzania": 0.50,
    "Zambia": 0.40, "Angola": 0.45, "Uganda": 0.35}
P["PROB_FLOOR"] = 0.001        # a rare event is not a zero
P["SI_MEAN"], P["SI_SD"] = 15.3, 9.3            # serial interval (NEJM 2014)

NEIGHBOURS = ["Angola", "Burundi", "Central African Republic",
              "Republic of the Congo", "Rwanda", "South Sudan", "Tanzania",
              "Uganda", "Zambia"]

# =============================================================================
# Frame and data
# =============================================================================
F = FIT["frame"]
anchor_date = dt.date.fromisoformat(F["anchor_date"])
A_C, A_D = F["anchor_cases"], F["anchor_deaths"]
HOR = [dt.date.fromisoformat(h) for h in F["horizons"]]
DFA = F["days_from_anchor"]
CWE = dt.date.fromisoformat(F["current_week_ending"])
HMAX = DFA[-1]
dowC, dowD = FIT["dow"]["cases"], FIT["dow"]["deaths"]

# observed daily reported new confirmed cases/deaths (for the CFR deconvolution
# and for the pre-anchor part of the death kernel)
obsC, obsD = {}, {}
with open(os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    pc = pk = None
    pd_ = None
    for r in csv.DictReader(fh):
        d = dt.date.fromisoformat(r["date"])
        if d > anchor_date:
            continue
        c = int(r["national_cumulative_confirmed_cases"]) if r["national_cumulative_confirmed_cases"] else None
        k = int(r["national_cumulative_confirmed_deaths"]) if r["national_cumulative_confirmed_deaths"] else None
        if c is not None:
            if pc is not None:
                n = (d - pd_).days
                for j in range(n):
                    obsC[pd_ + dt.timedelta(days=j + 1)] = (c - pc) / n
                    if k is not None and pk is not None:
                        obsD[pd_ + dt.timedelta(days=j + 1)] = (k - pk) / n
            pc, pk, pd_ = c, k, d

# =============================================================================
# Derived quantities
# =============================================================================
fitsC, fitsD = FIT["fits"]["cases"], FIT["fits"]["deaths"]
WBMA = P["BMA_W"]
assert abs(sum(WBMA) - 1.0) < 1e-9 and len(WBMA) == len(fitsC)

BMA_LEVEL_C = sum(w * f["level_per_day"] for w, f in zip(WBMA, fitsC))
BMA_B_C = sum(w * f["b"] for w, f in zip(WBMA, fitsC))
REALISED_C = FIT["dow_neutral_7d_mean"]["cases"]
LOCAL_C = sum(f["level_per_day"] for f in FIT["local_fits"]["cases"]) / len(FIT["local_fits"]["cases"])
L0 = (P["LEVEL_W_BMA"] * BMA_LEVEL_C + P["LEVEL_W_REALISED"] * REALISED_C
      + P["LEVEL_W_LOCAL"] * LOCAL_C)
EPS_LEVEL_MEAN = math.log(L0 / BMA_LEVEL_C) - 0.5 * P["LEVEL_SD"] ** 2

# death detection kernel (discretised gamma, lags 0..KERNEL_MAXLAG)
def gamma_pdf(x, mean, sd):
    k = (mean / sd) ** 2
    th = sd ** 2 / mean
    if x <= 0:
        return 0.0
    return math.exp((k - 1) * math.log(x) - x / th - math.lgamma(k) - k * math.log(th))

KER = []
for l in range(P["KERNEL_MAXLAG"] + 1):
    # mass between l and l+1 by Simpson on the pdf
    a, b = l, l + 1
    m = (a + b) / 2.0
    KER.append((gamma_pdf(max(a, 1e-9), P["KERNEL_MEAN"], P["KERNEL_SD"])
                + 4 * gamma_pdf(m, P["KERNEL_MEAN"], P["KERNEL_SD"])
                + gamma_pdf(b, P["KERNEL_MEAN"], P["KERNEL_SD"])) / 6.0)
s = sum(KER)
KER = [x / s for x in KER]

# CFR0 deconvolution: sum deaths / sum (kernel * cases) over trailing windows
def conv_cases(day):
    return sum(KER[l] * obsC.get(day - dt.timedelta(days=l), 0.0)
               for l in range(len(KER)))

cfr_w = {}
for w in (7, 14, 21, 28):
    num = sum(obsD.get(anchor_date - dt.timedelta(days=j), 0.0) for j in range(w))
    den = sum(conv_cases(anchor_date - dt.timedelta(days=j)) for j in range(w))
    cfr_w[w] = num / den
CFR0 = sum(wt * cfr_w[w] for wt, w in zip(P["CFR_BLEND"], (7, 14, 21, 28)))

# day-of-week-neutral recent daily case level for pre-anchor kernel lags
# day-of-week-NEUTRAL recent daily case level for pre-anchor kernel lags, so the
# latent history is on the same (dow-free) scale as the simulated latent mu
PRE_LEVEL = {}
for j in range(0, len(KER) + 2):
    d = anchor_date - dt.timedelta(days=j)
    PRE_LEVEL[j] = obsC.get(d, REALISED_C) / dowC[d.weekday()]

# observed current 7-day windows (the turning-point base W_now)
W_NOW_C = sum(obsC.get(anchor_date - dt.timedelta(days=j), 0.0) for j in range(7))
W_NOW_D = sum(obsD.get(anchor_date - dt.timedelta(days=j), 0.0) for j in range(7))

# =============================================================================
# Samplers
# =============================================================================
def rnorm(mu=0.0, sd=1.0):
    return random.gauss(mu, sd)

def poisson(lam):
    if lam <= 0:
        return 0
    if lam < 30.0:
        L, k, p = math.exp(-lam), 0, 1.0
        while True:
            k += 1
            p *= random.random()
            if p <= L:
                return k - 1
    # Hoermann (1993) transformed rejection with squeeze
    b = 0.931 + 2.53 * math.sqrt(lam)
    a = -0.059 + 0.02483 * b
    inv_alpha = 1.1239 + 1.1328 / (b - 3.4)
    v_r = 0.9277 - 3.6224 / (b - 2.0)
    while True:
        u = random.random() - 0.5
        v = random.random()
        us = 0.5 - abs(u)
        k = int(math.floor((2.0 * a / us + b) * u + lam + 0.43))
        if us >= 0.07 and v <= v_r:
            return k
        if k < 0 or (us < 0.013 and v > us):
            continue
        if (math.log(v * inv_alpha / (a / (us * us) + b))
                <= -lam + k * math.log(lam) - math.lgamma(k + 1.0)):
            return k

def nbinom(mu, phi):
    if mu <= 0:
        return 0
    return poisson(random.gammavariate(phi, mu / phi))

def chol2(cov):
    l11 = math.sqrt(cov[0][0])
    l21 = cov[1][0] / l11
    v = cov[1][1] - l21 * l21
    return l11, l21, math.sqrt(max(v, 1e-18))

CHOL_C = [chol2(f["cov"]) for f in fitsC]
CHOL_D = [chol2(f["cov"]) for f in fitsD]
CUMW = []
acc = 0.0
for w in WBMA:
    acc += w
    CUMW.append(acc)

def pick_window():
    u = random.random()
    for i, c in enumerate(CUMW):
        if u <= c:
            return i
    return len(CUMW) - 1

TAU = [P["TAU_T"] * (1.0 - math.exp(-t / P["TAU_T"])) for t in range(HMAX + 1)]
DOWC = [dowC[(anchor_date + dt.timedelta(days=t)).weekday()] for t in range(HMAX + 1)]
DOWD = [dowD[(anchor_date + dt.timedelta(days=t)).weekday()] for t in range(HMAX + 1)]

# =============================================================================
# Reporting-rate draws (3.4) -- importance-resampled, then paired with paths
# =============================================================================
def draw_rates(n):
    out, wts = [], []
    for _ in range(n):
        rc = math.exp(rnorm(math.log(P["RC_MED"]), P["RC_LOGSD"]))
        rc = min(max(rc, 0.03), 0.95)
        s_ = min(max(rnorm(P["S_COMM_MEAN"], P["S_COMM_SD"]), 0.35), 0.90)
        swab = min(max(rnorm(P["SWAB_YIELD_MEAN"], P["SWAB_YIELD_SD"]), 0.15), 0.98)
        cap = random.betavariate(P["ALERT_CAPTURE_A"], P["ALERT_CAPTURE_B"])
        a_c = swab * cap                       # ascertainment of community deaths
        rd = a_c / (a_c * (1.0 - s_) + s_)
        rd = min(max(rd, 0.05), 1.0)
        true_cfr = (A_D / A_C) * rc / rd
        if true_cfr < P["TRUE_CFR_LO"] or true_cfr > P["TRUE_CFR_HI"]:
            w = 0.0
        else:
            z = (math.log(true_cfr) - math.log(P["TRUE_CFR_MED"])) / P["TRUE_CFR_LOGSD"]
            w = math.exp(-0.5 * z * z) / true_cfr
        out.append((rc, rd, true_cfr))
        wts.append(w)
    return out, wts

RAW_RATES, RAW_W = draw_rates(P["N_PATHS"])
# systematic resampling -> equally weighted posterior draws
tot = sum(RAW_W)
step = tot / P["N_PATHS"]
u0 = random.random() * step
RATES = []
acc, i = 0.0, 0
target = u0
for j in range(P["N_PATHS"]):
    while acc + RAW_W[i] < target and i < len(RAW_W) - 1:
        acc += RAW_W[i]
        i += 1
    RATES.append(RAW_RATES[i])
    target += step
random.shuffle(RATES)
RC_REF = P["RC_MED"]

# =============================================================================
# Spillover hazards (calibration)
# =============================================================================
WEEK_EQ_OTHER = A_C / W_NOW_C                                   # event-free exposure
WEEK_EQ_UGANDA = (A_C - P["UGANDA_LASTCASE_CUM"]) / W_NOW_C
H_OTHER = (0.5 / WEEK_EQ_OTHER) * P["GEO_UPLIFT_OTHER"]         # Jeffreys Gamma(0.5, E)
H_UGANDA = (0.5 / WEEK_EQ_UGANDA) * P["GEO_UPLIFT_UGANDA"]
H = {n: H_OTHER * P["W"][n] for n in P["W"]}
H["Uganda"] = H_UGANDA

def p_local_given_import(Rc):
    return 1.0 - (1.0 + Rc / P["K_DISP"]) ** (-P["K_DISP"])

def gamma_cdf(x, mean, sd):
    if x <= 0:
        return 0.0
    k = (mean / sd) ** 2
    th = sd ** 2 / mean
    # regularised lower incomplete gamma, series/CF
    a, xx = k, x / th
    if xx < a + 1.0:
        term, s_, n = 1.0 / a, 1.0 / a, 0
        while n < 500:
            n += 1
            term *= xx / (a + n)
            s_ += term
            if abs(term) < abs(s_) * 1e-12:
                break
        return s_ * math.exp(-xx + a * math.log(xx) - math.lgamma(a))
    b0 = xx + 1.0 - a
    c = 1e308
    d = 1.0 / b0
    h = d
    for n in range(1, 500):
        an = -n * (n - a)
        b0 += 2.0
        d = an * d + b0
        if abs(d) < 1e-300:
            d = 1e-300
        c = b0 + an / c
        if abs(c) < 1e-300:
            c = 1e-300
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-12:
            break
    return 1.0 - math.exp(-xx + a * math.log(xx) - math.lgamma(a)) * h

PLOC = {n: p_local_given_import(P["RC_CTRL"][n]) for n in NEIGHBOURS}
MSEC = {n: max(P["RC_CTRL"][n] / PLOC[n], 1.0) for n in NEIGHBOURS}
# F_lag[n][g] = P(first secondary confirmation within g days of the import)
FLAG = {}
for n in NEIGHBOURS:
    row = []
    for g in range(HMAX + 1):
        G = gamma_cdf(g, P["SI_MEAN"], P["SI_SD"])
        row.append(1.0 - (1.0 - G) ** MSEC[n])
    FLAG[n] = row

# =============================================================================
# The shared Monte Carlo
# =============================================================================
KIDX = [DFA[k] for k in range(4)]
# accumulators (store only what the deliverables need)
newC_h = [[] for _ in range(4)]
newD_h = [[] for _ in range(4)]
cumC_h = [[] for _ in range(4)]
cumD_h = [[] for _ in range(4)]
winC_h = [[] for _ in range(4)]       # 7-day window ending at each horizon
winD_h = [[] for _ in range(4)]
imp_sum = {n: [0.0] * 4 for n in NEIGHBOURS}
loc_sum = {n: [0.0] * 4 for n in NEIGHBOURS}
any_imp = [0.0] * 4
any_loc = [0.0] * 4
n_spill = 0

daily_c = [0] * (HMAX + 1)
daily_d = [0] * (HMAX + 1)
psi = [0.0] * (HMAX + 1)

for p_i in range(P["N_PATHS"]):
    j = pick_window()
    fc, fd = fitsC[j], fitsD[j]
    l11, l21, l22 = CHOL_C[j]
    z1, z2 = rnorm(), rnorm()
    a = fc["a"] + l11 * z1
    b = fc["b"] + l21 * z1 + l22 * z2
    a += rnorm(EPS_LEVEL_MEAN, P["LEVEL_SD"])
    b += rnorm(P["TRUNC_MEAN"], P["TRUNC_SD"]) + rnorm(P["ASC_MEAN"], P["ASC_SD"])
    phi_c = fc["phi"]
    phi_d = fd["phi"]

    step_size, step_day = 0.0, HMAX + 1
    if random.random() < P["P_STEP"]:
        step_size = rnorm(0.0, P["STEP_SD"])
        step_day = random.randint(P["STEP_DAY_LO"], P["STEP_DAY_HI"])

    # CFR path
    cfr0 = rnorm(CFR0, P["CFR_SD"])
    cfr0 = min(max(cfr0, P["CFR_LO"]), P["CFR_HI"])
    mix = rnorm(P["CFR_MIX_DRIFT_MEAN"], P["CFR_MIX_DRIFT_SD"])

    rw = 0.0
    lcfr = math.log(cfr0)
    mu_hist = [PRE_LEVEL[l] for l in range(len(KER))]   # mu_hist[l] = latent cases at t-l

    tot_c = 0
    tot_d = 0
    kptr = 0
    # batch artefacts: at most one of each kind per 7-day block
    up_days, down_days = set(), set()
    for blk in range(0, HMAX, 7):
        if random.random() < P["P_BATCH_UP_WEEK"]:
            up_days.add(random.randint(blk + 1, min(blk + 7, HMAX)))
        if random.random() < P["P_BATCH_DOWN_WEEK"]:
            down_days.add(random.randint(blk + 1, min(blk + 7, HMAX)))

    for t in range(1, HMAX + 1):
        rw += rnorm(0.0, P["RW_SD"])
        st = step_size * max(0, t - step_day)
        lmu = a + b * TAU[t] + st + rw
        mu = math.exp(lmu)
        mu_obs = mu * DOWC[t]
        if t in up_days:
            mu_obs *= math.exp(rnorm(P["BATCH_UP_LOGMED"], P["BATCH_UP_LOGSD"]))
        if t in down_days:
            mu_obs *= P["BATCH_DOWN_MULT"]
        c = nbinom(mu_obs, phi_c)
        daily_c[t] = c
        psi[t] = mu / (W_NOW_C / 7.0)

        # deaths ride the latent case path
        mu_hist.insert(0, mu)
        mu_hist.pop()
        lcfr += rnorm(mix, P["CFR_RW_SD"])
        cf = math.exp(lcfr)
        cf = min(max(cf, P["CFR_LO"]), P["CFR_HI"])
        mud = cf * sum(KER[l] * mu_hist[l] for l in range(len(KER))) * DOWD[t]
        if t in up_days:
            mud *= 1.0 + 0.5 * (math.exp(P["BATCH_UP_LOGMED"]) - 1.0)
        d_ = nbinom(mud, phi_d)
        daily_d[t] = d_

        tot_c += c
        tot_d += d_
        if kptr < 4 and t == KIDX[kptr]:
            newC_h[kptr].append(tot_c)
            newD_h[kptr].append(tot_d)
            cumC_h[kptr].append(A_C + tot_c)
            cumD_h[kptr].append(A_D + tot_d)
            w7c = sum(daily_c[max(1, t - 6):t + 1])
            w7d = sum(daily_d[max(1, t - 6):t + 1])
            winC_h[kptr].append(w7c)
            winD_h[kptr].append(w7d)
            kptr += 1

    # ---- spillover on a subsample, using this path's prevalence and r_C draw
    if p_i < P["N_SPILL"]:
        n_spill += 1
        rc = RATES[p_i][0]
        scale = RC_REF / rc
        psi_s = [psi[t] * scale for t in range(HMAX + 1)]
        csum = [0.0] * (HMAX + 1)
        acc_ = 0.0
        for t in range(1, HMAX + 1):
            acc_ += psi_s[t]
            csum[t] = acc_
        surv_imp = [1.0] * 4
        surv_loc = [1.0] * 4
        for n in NEIGHBOURS:
            h7 = H[n] / 7.0
            fl = FLAG[n]
            pl = PLOC[n]
            for k in range(4):
                dk = KIDX[k]
                lam = h7 * csum[dk]
                pimp = 1.0 - math.exp(-lam)
                imp_sum[n][k] += pimp
                lam_loc = h7 * pl * sum(psi_s[t] * fl[dk - t] for t in range(1, dk + 1))
                ploc = 1.0 - math.exp(-lam_loc)
                loc_sum[n][k] += ploc
                surv_imp[k] *= math.exp(-lam)
                surv_loc[k] *= math.exp(-lam_loc)
        for k in range(4):
            any_imp[k] += 1.0 - surv_imp[k]
            any_loc[k] += 1.0 - surv_loc[k]

# =============================================================================
# Quantiles
# =============================================================================
QL = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QNAMES = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
          "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

def quantiles(xs, integer=False):
    v = sorted(xs)
    n = len(v)
    out = []
    for q in QL:
        pos = (q / 100.0) * (n - 1)
        lo = int(math.floor(pos))
        hi = min(lo + 1, n - 1)
        frac = pos - lo
        x = v[lo] * (1 - frac) + v[hi] * frac
        out.append(int(round(x)) if integer else x)
    return out

# `new` per the brief: at +1 the increase from the anchor (exclusive) to the
# horizon (inclusive) -- a 9-day bridging interval -- and at +2..+4 the increase
# over the 7 DAYS ENDING at the horizon.  `cumulative` is anchor + the increase
# from the anchor on the same path, so the two are read off one joint distribution.
NEWSERIES = {"cases": [newC_h[0]] + [winC_h[k] for k in (1, 2, 3)],
             "deaths": [newD_h[0]] + [winD_h[k] for k in (1, 2, 3)]}
NUM = {"cases": {"new": NEWSERIES["cases"], "cumulative": cumC_h},
       "deaths": {"new": NEWSERIES["deaths"], "cumulative": cumD_h}}
numbers = {}
for metric in ("cases", "deaths"):
    numbers[metric] = {}
    for typ in ("new", "cumulative"):
        numbers[metric][typ] = [quantiles(NUM[metric][typ][k], integer=True) for k in range(4)]
# also keep the cumulative-from-anchor increments and the 7-day windows for the
# reasoning file's weekly-equivalent path and interval-width discussion
numbers_aux = {
    "cases": {"from_anchor": [quantiles(newC_h[k], integer=True) for k in range(4)],
              "window7": [quantiles(winC_h[k], integer=True) for k in range(4)]},
    "deaths": {"from_anchor": [quantiles(newD_h[k], integer=True) for k in range(4)],
               "window7": [quantiles(winD_h[k], integer=True) for k in range(4)]}}

# enforce the pathwise identity at +1 exactly (cum = anchor + new on every path;
# at +1 `new` IS the from-anchor increment, so this is an exact identity there)
anchor_of = {"cases": A_C, "deaths": A_D}
for metric in ("cases", "deaths"):
    numbers[metric]["cumulative"][0] = [anchor_of[metric] + x
                                        for x in numbers[metric]["new"][0]]
    # monotone, >= anchor
    for k in range(4):
        prev = anchor_of[metric]
        for qi in range(19):
            if k > 0:
                prev = numbers[metric]["cumulative"][k - 1][qi]
            numbers[metric]["cumulative"][k][qi] = max(numbers[metric]["cumulative"][k][qi],
                                                       prev)

# =============================================================================
# Turning points -- classify EVERY path, from the same simulation
# =============================================================================
U_C = FIT["weekly_resid_sd"]["cases"]
U_D = FIT["weekly_resid_sd"]["deaths"]

# the deterministic median-parameter damped path (the "current regime alone")
def regime_centres(fits, dow, wnow, level_adj):
    out = []
    bmed = sum(w * f["b"] for w, f in zip(WBMA, fits))
    for k in range(4):
        dk = KIDX[k]
        # 7-day window ending at dk under the median-parameter damped path,
        # relative to the same window length today
        num = sum(math.exp(bmed * TAU[t]) * dow[t] for t in range(max(1, dk - 6), dk + 1))
        den = 7.0          # today's window, tau=0, dow factors sum to 7
        out.append(math.log(num / den))
    return out

M_C = regime_centres(fitsC, DOWC, W_NOW_C, L0 / BMA_LEVEL_C)
M_D = regime_centres(fitsD, DOWD, W_NOW_D, 1.0)
# the level blend moves the central path as well: the model's expected current
# weekly level is L0*7, not the observed W_now, so shift the centres by that.
SHIFT_C = math.log((L0 * 7.0) / W_NOW_C)
EXP_D0 = CFR0 * L0                                  # expected incident deaths/day now
SHIFT_D = math.log((EXP_D0 * 7.0) / W_NOW_D)
M_C = [m + SHIFT_C for m in M_C]
M_D = [m + SHIFT_D for m in M_D]

def classify(wins, wnow, M, U):
    res = []
    for k in range(4):
        mk, wk = M[k], max(P["BAND_FRAC"] * (abs(M[k]) + U), P["BAND_MIN"])
        lo, hi = mk - wk, mk + wk
        hi = min(hi, U)          # guard: the plateau band must not be empty
        cnt = {"peak_decline": 0, "continued_trend": 0, "plateau": 0, "reacceleration": 0}
        for w in wins[k]:
            x = math.log(max(w, 0.5) / wnow)
            if x <= lo:
                cnt["peak_decline"] += 1
            elif x <= hi:
                cnt["continued_trend"] += 1
            elif x <= U:
                cnt["plateau"] += 1
            else:
                cnt["reacceleration"] += 1
        n = len(wins[k])
        res.append({"thresholds": {"m": mk, "w": wk, "U": U,
                                   "peak_le": wnow * math.exp(lo),
                                   "cont_le": wnow * math.exp(hi),
                                   "plateau_le": wnow * math.exp(U)},
                    "p": {kk: v / n for kk, v in cnt.items()}})
    return res

TP = {"cases": classify(winC_h, W_NOW_C, M_C, U_C),
      "deaths": classify(winD_h, W_NOW_D, M_D, U_D)}

# =============================================================================
# Underreporting (3.4)
# =============================================================================
rc_draws = sorted(r[0] for r in RATES)
rd_draws = sorted(r[1] for r in RATES)
tc_draws = sorted(r[2] for r in RATES)

def qlist(sorted_v):
    n = len(sorted_v)
    out = []
    for q in QL:
        pos = (q / 100.0) * (n - 1)
        lo = int(math.floor(pos))
        hi = min(lo + 1, n - 1)
        f = pos - lo
        out.append(sorted_v[lo] * (1 - f) + sorted_v[hi] * f)
    return out

UR = {}
for metric, dr in (("cases", rc_draws), ("deaths", rd_draws)):
    rq = qlist(dr)
    UR[metric] = {
        "reporting_rate": rq,
        "underreporting_rate": [1.0 - rq[18 - i] for i in range(19)],
        "underreporting_factor": [1.0 / rq[18 - i] for i in range(19)],
    }

# =============================================================================
# Late reporting (3.5) -- scenario draws, identities hold on every scenario
# =============================================================================
onset_days = [(CWE - dt.timedelta(days=j)) for j in range(6, -1, -1)]   # Mon..Sun
GAP = [(CWE - d).days for d in onset_days]                              # 6..0

def gamma_cdf_md(x, mean, cv):
    return gamma_cdf(x, mean, mean * cv)

LR = {"cases": [], "deaths": []}
for _ in range(P["N_LR"]):
    # --- cases
    pm = random.betavariate(P["PM_SHARE_A"], P["PM_SHARE_B"])
    m_live = max(rnorm(P["DELAY_LIVE_MEAN_MU"], P["DELAY_LIVE_MEAN_SD"]), 1.5)
    m_pm = max(rnorm(P["DELAY_PM_MEAN_MU"], P["DELAY_PM_MEAN_SD"]), 3.0)
    eps = random.betavariate(P["EPS_C_A"], P["EPS_C_B"])
    h = random.betavariate(P["H_DRAG_A"], P["H_DRAG_B"])
    rho = []
    for k in range(5):
        g_extra = 7 * k
        Fk = 0.0
        for gp in GAP:
            g = gp + g_extra
            Fk += ((1 - pm) * gamma_cdf_md(g, m_live, P["DELAY_LIVE_CV"])
                   + pm * gamma_cdf_md(g, m_pm, P["DELAY_PM_CV"]))
        Fk /= len(GAP)
        rho.append((1 - eps) * Fk + eps * (1.0 - (1.0 - h) ** k))
    u0 = 1.0 - rho[0]
    late = [max(rho[k] - rho[k - 1], 0.0) for k in range(1, 5)]
    still = [max(1.0 - rho[k], 0.0) for k in range(1, 5)]
    LR["cases"].append((u0, late, still))

    # --- deaths
    m_d = max(rnorm(P["DELAY_D_MEAN_MU"], P["DELAY_D_MEAN_SD"]), 0.8)
    eps_d = random.betavariate(P["EPS_D_A"], P["EPS_D_B"])
    h_d = random.betavariate(P["H_DRAG_A"], P["H_DRAG_B"])
    rho = []
    for k in range(5):
        g_extra = 7 * k
        Fk = sum(gamma_cdf_md(gp + g_extra, m_d, P["DELAY_D_CV"]) for gp in GAP) / len(GAP)
        rho.append((1 - eps_d) * Fk + eps_d * (1.0 - (1.0 - h_d) ** k))
    u0 = 1.0 - rho[0]
    late = [max(rho[k] - rho[k - 1], 0.0) for k in range(1, 5)]
    still = [max(1.0 - rho[k], 0.0) for k in range(1, 5)]
    LR["deaths"].append((u0, late, still))

LRQ = {}
for metric in ("cases", "deaths"):
    rows = LR[metric]
    LRQ[metric] = {
        "unreported_this_week": qlist(sorted(r[0] for r in rows)),
        "late_report_fraction": [qlist(sorted(r[1][k] for r in rows)) for k in range(4)],
        "still_unreported_fraction": [qlist(sorted(r[2][k] for r in rows)) for k in range(4)],
    }
# enforce quantile-level monotonicity of still_unreported in k and <= u0
for metric in ("cases", "deaths"):
    u0q = LRQ[metric]["unreported_this_week"]
    st = LRQ[metric]["still_unreported_fraction"]
    for qi in range(19):
        st[0][qi] = min(st[0][qi], u0q[qi])
        for k in range(1, 4):
            st[k][qi] = min(st[k][qi], st[k - 1][qi])

# =============================================================================
# Spillover output
# =============================================================================
SP = {}
for n in NEIGHBOURS:
    SP[n] = {"imported_case": [imp_sum[n][k] / n_spill for k in range(4)],
             "local_transmission": [loc_sum[n][k] / n_spill for k in range(4)]}
SP["ANY_NEIGHBOUR"] = {"imported_case": [any_imp[k] / n_spill for k in range(4)],
                       "local_transmission": [any_loc[k] / n_spill for k in range(4)]}
# floor, round to 3dp, enforce non-decreasing and local <= imported
for n in list(SP):
    for ev in ("imported_case", "local_transmission"):
        v = [max(x, P["PROB_FLOOR"]) for x in SP[n][ev]]
        for k in range(1, 4):
            v[k] = max(v[k], v[k - 1])
        SP[n][ev] = [round(x, 3) for x in v]
    for k in range(4):
        if SP[n]["local_transmission"][k] > SP[n]["imported_case"][k]:
            SP[n]["local_transmission"][k] = SP[n]["imported_case"][k]
    for k in range(1, 4):
        SP[n]["local_transmission"][k] = max(SP[n]["local_transmission"][k],
                                             SP[n]["local_transmission"][k - 1])

# =============================================================================
# Save
# =============================================================================
diag = {
    "seed": SEED,
    "params": {k: (v if not isinstance(v, dict) else v) for k, v in P.items()},
    "frame": F,
    "derived": {
        "BMA_LEVEL_C": BMA_LEVEL_C, "BMA_B_C_per_week": math.exp(BMA_B_C * 7) - 1,
        "REALISED_7D_C": REALISED_C, "LOCAL_C": LOCAL_C, "L0": L0,
        "EPS_LEVEL_MEAN": EPS_LEVEL_MEAN,
        "CFR_windows": cfr_w, "CFR0": CFR0,
        "kernel": KER, "W_NOW_C": W_NOW_C, "W_NOW_D": W_NOW_D,
        "U_cases": U_C, "U_deaths": U_D,
        "M_cases": M_C, "M_deaths": M_D, "SHIFT_C": SHIFT_C, "SHIFT_D": SHIFT_D,
        "H_other_per_week": H_OTHER, "H_uganda_per_week": H_UGANDA,
        "week_equivalents_other": WEEK_EQ_OTHER, "week_equivalents_uganda": WEEK_EQ_UGANDA,
        "p_local_given_import": PLOC, "m_secondary": MSEC,
        "n_spill": n_spill,
    },
    "numbers": numbers, "numbers_aux": numbers_aux, "turning_points": TP, "underreporting": UR,
    "late_reporting": LRQ, "spillover": SP,
    "qnames": QNAMES,
}
with open(OUT, "w") as fh:
    json.dump(diag, fh, indent=1)

# =============================================================================
# Report
# =============================================================================
print("anchor", F["anchor_date"], A_C, A_D, " horizons", F["horizons"], DFA)
print("BMA level %.2f  realised7d %.2f  local(14/21d) %.2f  ->  L0 %.2f  (eps_level mean %+.4f)"
      % (BMA_LEVEL_C, REALISED_C, LOCAL_C, L0, EPS_LEVEL_MEAN))
print("BMA growth/week %.2f%%" % (100 * (math.exp(BMA_B_C * 7) - 1)))
print("CFR windows", {k: round(v, 4) for k, v in cfr_w.items()}, "CFR0 %.4f" % CFR0)
print("kernel", [round(x, 3) for x in KER])
print("W_now cases %.0f deaths %.0f ; U_c %.4f U_d %.4f" % (W_NOW_C, W_NOW_D, U_C, U_D))
print("shift_C %+.4f shift_D %+.4f" % (SHIFT_C, SHIFT_D))
print()
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for k in range(4):
            q = numbers[metric][typ][k]
            print("%-6s %-10s +%d %s  med %6d  [%6d - %6d]  50%% [%6d - %6d]"
                  % (metric, typ, k + 1, F["horizons"][k], q[9], q[0], q[18], q[4], q[14]))
print()
for metric in ("cases", "deaths"):
    for k in range(4):
        t = TP[metric][k]
        print("%-6s +%d thresholds peak<=%6.0f cont<=%6.0f plat<=%6.0f | %s"
              % (metric, k + 1, t["thresholds"]["peak_le"], t["thresholds"]["cont_le"],
                 t["thresholds"]["plateau_le"],
                 {kk: round(v, 3) for kk, v in t["p"].items()}))
print()
for metric in ("cases", "deaths"):
    print(metric, "reporting_rate med %.3f [%.3f-%.3f]"
          % (UR[metric]["reporting_rate"][9], UR[metric]["reporting_rate"][0],
             UR[metric]["reporting_rate"][18]))
print("implied true CFR median %.4f" % tc_draws[len(tc_draws)//2])
print()
for metric in ("cases", "deaths"):
    print(metric, "u0 %.3f  late %s  still %s"
          % (LRQ[metric]["unreported_this_week"][9],
             [round(LRQ[metric]["late_report_fraction"][k][9], 3) for k in range(4)],
             [round(LRQ[metric]["still_unreported_fraction"][k][9], 3) for k in range(4)]))
print()
print("H_other/week %.4f  H_uganda/week %.4f  (week-equivalents %.2f / %.2f)"
      % (H_OTHER, H_UGANDA, WEEK_EQ_OTHER, WEEK_EQ_UGANDA))
for n in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    print("  %-26s imported %s  local %s" % (n, SP[n]["imported_case"],
                                             SP[n]["local_transmission"]))
print("\nwrote", OUT)
