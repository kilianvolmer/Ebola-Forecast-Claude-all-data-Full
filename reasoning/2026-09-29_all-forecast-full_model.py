#!/usr/bin/env python3
"""
2026-09-29 combined five-deliverable BDBV forecast for DRC — STAGE 2: ONE SHARED MONTE CARLO.

All five deliverables are read off the SAME simulated paths and the SAME reporting-rate draws:
  3.1 numbers            - reported confirmed cases / deaths, new + cumulative, +1..+4
  3.2 turning points     - regimes of REPORTED new cases / new deaths, classified path by path
  3.3 spillover          - per-neighbour importation / local-transmission probabilities
  3.4 underreporting     - present-state reporting-rate nowcast at the anchor
  3.5 late reporting     - recoverable backfill of the onset/death week ending current_week_ending

Every judgement call is a named constant in the PARAMETERS block below.
Writes reasoning/2026-09-29_all-forecast-full_draws.json (summaries) and _frame.json.
"""
import json, math, random, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
FIT = json.loads((ROOT / "reasoning/2026-09-29_all-forecast-full_fit.json").read_text())
SEED = 20260929
N = 100_000
random.seed(SEED)

# ============================================================ SHARED FRAME
FORECAST_DATE = dt.date(2026, 9, 29)
ANCHOR = dt.date.fromisoformat(FIT["anchor_date"])            # 2026-09-26
A_C, A_D = FIT["anchor_cases"], FIT["anchor_deaths"]          # 8067 / 3901
HORIZ = [dt.date(2026, 10, 4), dt.date(2026, 10, 11), dt.date(2026, 10, 18), dt.date(2026, 10, 25)]
DFA = [(h - ANCHOR).days for h in HORIZ]                      # 8 / 15 / 22 / 29
CURRENT_WEEK_ENDING = dt.date(2026, 9, 27)                    # latest Sunday <= forecast_date
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
assert all(h.weekday() == 6 for h in HORIZ) and CURRENT_WEEK_ENDING.weekday() == 6
assert DFA == [8, 15, 22, 29]

# ============================================================ PARAMETERS (every judgement call)
P = {}

# --- 3.1/3.2 trend mixture -------------------------------------------------
# Bayesian-model-averaging weights over the eight nested negative-binomial windows.
# 0.30 now sits on the two shortest (08-31, 09-07), up from 0.25 last round, because this is the
# THIRD consecutive week of decline and the corroborating laboratory signal has flipped in its
# favour: national samples analysed rose from 292/day (19 Sep) to 429/day (20-26 Sep) while
# national positivity fell from 19.9% to 13.5% - a fall on a LARGER denominator, the opposite of
# the Ituri testing contraction that capped last round's weight.  The long windows keep 0.15
# between them as the guard against reading three weeks as a regime.
P["BMA_W"] = {"2026-07-13": .07, "2026-07-27": .08, "2026-08-03": .11, "2026-08-10": .13,
              "2026-08-17": .16, "2026-08-24": .15, "2026-08-31": .18, "2026-09-07": .12}
# Anchor level: convex blend of the BMA level and the realised (day-of-week-neutral) 7-day mean.
# Weight on the realised mean raised to 0.80 because (a) the 2026-09-22 round's +1 median (547 new
# cases over 8 days) over-shot the realised bridging increment (~448, about the 13th percentile of
# its own predictive distribution) and the 2026-09-15 round missed below its lo90 entirely, so two
# consecutive rounds have been biased high; the prior round's own level posture was +2.2% above the
# realised 7-day mean and this round's is +1.7%, a genuine further tightening; and
# (b) the rolling-origin evaluation of short-term models for THIS outbreak (medRxiv
# 10.64898/2026.07.28.26359159) found a baseline-heavy blend (w~0.8-0.9 on the 7-day-mean
# baseline) optimal for cases.
P["LEVEL_SHRINK_W"] = 0.80
P["LEVEL_SD"] = 0.070          # sd of the log-level draw; wider than last round (0.065) because
                               # the last published day jumped to 78 cases (Mandima +177.8%).
P["TAU0"] = 60.0               # damping constant: tau(t)=TAU0*(1-exp(-t/TAU0)); tau(29)/29 = 0.79
P["SIG_RW"] = 0.020            # latent random-walk sd per day on the log scale
P["P_STEP"] = 0.28             # probability of a regime break inside the window (was 0.25)
P["STEP_SD"] = 0.016           # sd of the growth-rate step, per day
P["STEP_DAY"] = (5, 25)
P["TRUNC_MU"], P["TRUNC_SD"] = 0.0003, 0.0010   # residual completeness slope of the newest days
P["DASC_MU"], P["DASC_SD"] = 0.0000, 0.0045     # future ascertainment drift: deteriorating contact
    # follow-up (81.4% on 20 Sep -> 74.7% on 26 Sep; Ituri 73.2%) and ~50% same-day referral of
    # investigated suspects pull down; a still-expanding 26-laboratory network at a record 429
    # samples/day pulls up.  Mean set to zero, width kept honest.
P["P_BATCH"], P["BATCH_MED"], P["BATCH_SIG"] = 0.10, 0.08, 0.50   # upward reconciliation per week
P["P_HARM"], P["HARM"] = 0.06, 0.05                               # downward harmonisation per week
# --- deaths ---------------------------------------------------------------
P["KERNEL_MEAN"], P["KERNEL_SD"], P["KERNEL_MAX"] = 3.8, 3.0, 9   # case-confirmation -> death-report
P["CFR0_SD"] = 0.040
P["CFR_TRUNC"] = (0.36, 0.64)
P["CFR_RW_SIG"] = 0.005
P["DMIX_SD"] = 0.0006          # case-mix drift of the incident death:case ratio, per day
# --- 3.2 regime bands -----------------------------------------------------
P["U_PLATEAU"] = None   # "net near-zero change" half-width.  ESTIMATED FROM THE DATA below as the
    # residual sd of log weekly new reported confirmed cases about a log-linear trend over the last
    # eight complete weeks: a net change no larger than one week's typical reporting noise is
    # "near-zero".  The regimes are defined on the REPORTED series, so this is the right scale.
P["BAND_W"] = 0.60               # continued-trend band half-width = BAND_W*(|m_k|+U)
P["BAND_FLOOR"] = 0.09
# --- 3.4 underreporting ---------------------------------------------------
P["RC_MED"], P["RC_SIG"] = 0.300, 0.29   # case reporting rate prior (log-normal)
P["S_MU"], P["S_SD"] = 0.628, 0.033      # community share of confirmed deaths (7-day 127/202)
P["YIELD_MU"], P["YIELD_SD"] = 0.605, 0.078   # post-mortem swab yield among alerted deaths
P["CAPTURE_AB"] = (8.8, 5.4)                  # alert capture of community deaths, Beta(a,b)
P["TRUECFR_MED"], P["TRUECFR_SIG"] = 0.330, 0.25
P["TRUECFR_TRUNC"] = (0.20, 0.60)
# --- 3.5 late reporting ---------------------------------------------------
P["PM_SHARE_AB"] = (12.9, 27.1)      # share of new CASE confirmations that are post-mortem
                                     # community deaths: 127/395 = 0.322 over the 7 days to anchor
P["DLY_LIVE_MU"], P["DLY_LIVE_SD"], P["DLY_LIVE_CV"] = 6.0, 1.2, 0.58   # onset -> confirmation, living
P["DLY_PM_MU"], P["DLY_PM_SD"], P["DLY_PM_CV"] = 11.5, 1.8, 0.43        # onset -> post-mortem confirmation
P["DLY_DTH_MU"], P["DLY_DTH_SD"], P["DLY_DTH_CV"] = 3.2, 0.9, 0.85      # death -> confirmed-death report
# A share of the cohort's eventual reports does not follow the ordinary delay curve but arrives
# through a dragged channel - retrospective attribution, zones that transmit no data (Sud Ubangi's
# alert indicators "not available" on most days; only three of Haut-Uele's seven zones report
# regularly), bodies that could not be swabbed for want of a team, and INRB-Kinshasa shipment for
# remote provinces.  Its weekly catch-up hazard is drawn per path.
P["RESID_C_AB"] = (2.25, 22.75)     # Beta, mean 0.090: dragged share of the CASE cohort
P["RESID_D_AB"] = (2.42, 19.58)     # Beta, mean 0.110: dragged share of the DEATH cohort
                                    # (larger: WHO's reconciliation week was 37.0% retrospective for
                                    #  deaths against 32.4% for cases)
P["DRAG_H_AB"] = (2.4, 5.6)         # Beta, mean 0.30: weekly catch-up hazard of the dragged channel
# --- 3.3 spillover --------------------------------------------------------
P["JEFFREYS_A"] = 0.5
P["UPLIFT_8"] = 1.80   # geography uplift on the zero-event Jeffreys base for the eight non-Uganda
    # neighbours: Dungu (Haut-Uele, South Sudan border) affected 18 Sep; Sud Ubangi's SECOND
    # confirmed case on 22 Sep (local transmission on the Ubangi, facing CAR and Congo); the
    # Fluvial-Corridor call repeated in INSP's key messages every day to 25 Sep.
P["UG_UPLIFT"] = 1.50  # Uganda: 97 event-free days under screening and 21-day supervised quarantine,
    # against the two largest Uganda-bound corridors (Kamango/Busunga 1,308 and Mutwanga/Mpondwe
    # 1,047 daily passengers) sitting in still-active North Kivu health zones (Beni, Mutwanga).
P["W8"] = {"South Sudan": .400, "Republic of the Congo": .150, "Central African Republic": .145,
           "Rwanda": .115, "Burundi": .065, "Tanzania": .055, "Zambia": .040, "Angola": .030}
P["RC_CTRL"] = {"Central African Republic": .90, "South Sudan": .80, "Burundi": .65,
                "Republic of the Congo": .60, "Tanzania": .50, "Angola": .45, "Zambia": .40,
                "Uganda": .35, "Rwanda": .25}
P["K_DISP"] = 0.18            # Althaus 2015 offspring dispersion for EVD
P["SI_MEAN"], P["SI_SD"] = FIT["generation_interval"]["mean"], FIT["generation_interval"]["sd"]

# ============================================================ helpers
def gamma_pmf(mean, sd, kmax):
    """Discretised gamma pmf on lags 0..kmax (normalised)."""
    shape = (mean / sd) ** 2; scale = mean / shape
    def cdf(x):
        if x <= 0: return 0.0
        # regularised lower incomplete gamma by series/continued fraction
        a, xx = shape, x / scale
        if xx < a + 1:
            s, t, n = 1.0 / a, 1.0 / a, 0
            while n < 500:
                n += 1; t *= xx / (a + n); s += t
                if abs(t) < abs(s) * 1e-12: break
            return s * math.exp(-xx + a * math.log(xx) - math.lgamma(a))
        b, c, d, h = xx + 1 - a, 1e300, 1.0 / (xx + 1 - a), 1.0 / (xx + 1 - a)
        for i in range(1, 500):
            an = -i * (i - a); b += 2
            d = an * d + b; d = 1e-300 if abs(d) < 1e-300 else d
            c = b + an / c; c = 1e-300 if abs(c) < 1e-300 else c
            d = 1.0 / d; de = d * c; h *= de
            if abs(de - 1) < 1e-12: break
        return 1 - math.exp(-xx + a * math.log(xx) - math.lgamma(a)) * h
    p = [cdf(k + 1) - cdf(k) for k in range(kmax + 1)]
    s = sum(p)
    return [x / s for x in p], cdf

KERNEL, _ = gamma_pmf(P["KERNEL_MEAN"], P["KERNEL_SD"], P["KERNEL_MAX"])

# --- U_PLATEAU: residual sd of log weekly new reported confirmed cases about a log-linear trend
WKC = [v for _, v in FIT["weekly_cases"]][-8:]
_y = [math.log(v) for v in WKC]; _n = len(_y)
_tb = (_n - 1) / 2; _yb = sum(_y) / _n
_sxy = sum((t - _tb) * (yy - _yb) for t, yy in enumerate(_y))
_sxx = sum((t - _tb) ** 2 for t in range(_n))
_sl = _sxy / _sxx
_res = [yy - (_yb + _sl * (t - _tb)) for t, yy in enumerate(_y)]
P["U_PLATEAU"] = math.sqrt(sum(r * r for r in _res) / (_n - 2))
P["_U_weeks"] = WKC; P["_U_slope_per_week"] = _sl

def gamma_cdf_fn(mean, cv):
    sd = mean * cv
    _, cdf = gamma_pmf(mean, sd, 1)
    return cdf

def bivnorm(cov):
    """Cholesky draw from N(0, cov) for a 2x2 covariance."""
    a = math.sqrt(max(cov[0][0], 1e-16))
    b = cov[0][1] / a
    c = math.sqrt(max(cov[1][1] - b * b, 1e-18))
    z1, z2 = random.gauss(0, 1), random.gauss(0, 1)
    return a * z1, b * z1 + c * z2

def poisson(lam):
    if lam <= 0: return 0
    if lam < 25:
        L, k, p = math.exp(-lam), 0, 1.0
        while True:
            k += 1; p *= random.random()
            if p <= L: return k - 1
    v = int(round(random.gauss(lam, math.sqrt(lam))))
    return max(v, 0)

def nb(mean, phi):
    if mean <= 0: return 0
    return poisson(random.gammavariate(phi, mean / phi))

def trunc_norm(mu, sd, lo, hi):
    for _ in range(50):
        x = random.gauss(mu, sd)
        if lo <= x <= hi: return x
    return min(max(mu, lo), hi)

def quantiles(sorted_vals, qs):
    n = len(sorted_vals)
    out = []
    for q in qs:
        pos = q * (n - 1); i = int(pos); f = pos - i
        out.append(sorted_vals[i] if i + 1 >= n else sorted_vals[i] * (1 - f) + sorted_vals[i + 1] * f)
    return out

QS = [.05, .10, .15, .20, .25, .30, .35, .40, .45, .50, .55, .60, .65, .70, .75, .80, .85, .90, .95]

# ============================================================ derived inputs
WIN = list(P["BMA_W"].keys())
WW = [P["BMA_W"][w] for w in WIN]
CUM_W = []
acc = 0.0
for w in WW:
    acc += w; CUM_W.append(acc)

FC = FIT["fits"]["cases"]
bma_b = sum(P["BMA_W"][w] * FC[w]["b"] for w in WIN)
bma_level = sum(P["BMA_W"][w] * FC[w]["level"] for w in WIN)
realised7 = FIT["trailing"]["cases"]["7"]
target_level = (1 - P["LEVEL_SHRINK_W"]) * bma_level + P["LEVEL_SHRINK_W"] * realised7
EPS_LEVEL_MU = math.log(target_level / bma_level)

# median window of the mixture (used for the deterministic regime centre m_k)
med_win = WIN[next(i for i, c in enumerate(CUM_W) if c >= 0.5)]
g_med = FC[med_win]["b"] + P["TRUNC_MU"] + P["DASC_MU"]

DOW_C = {int(k): v for k, v in FIT["dow_cases"].items()}
DOW_D = {int(k): v for k, v in FIT["dow_deaths"].items()}

# --- CFR deconvolution: cfr_inc that reproduces observed deaths from observed cases + kernel ---
import csv
C, D = {}, {}
with open(ROOT / "data/processed/DRC_numerical_data_daily.csv") as f:
    for r in csv.DictReader(f):
        d = dt.date.fromisoformat(r["date"])
        if r["national_cumulative_confirmed_cases"]: C[d] = int(r["national_cumulative_confirmed_cases"])
        if r["national_cumulative_confirmed_deaths"]: D[d] = int(r["national_cumulative_confirmed_deaths"])

def daily(S):
    """Daily increments with multi-day gaps spread evenly (exposure-consistent)."""
    ks = sorted(S); out = {}
    for a, b in zip(ks, ks[1:]):
        gap = (b - a).days; inc = S[b] - S[a]
        for j in range(gap):
            out[a + dt.timedelta(days=j + 1)] = inc / gap
    return out

dC, dD = daily(C), daily(D)
def deconv_cfr(days):
    num = den = 0.0
    for j in range(days):
        t = ANCHOR - dt.timedelta(days=j)
        if t not in dD: continue
        conv = sum(KERNEL[l] * dC.get(t - dt.timedelta(days=l), 0.0) for l in range(len(KERNEL)))
        num += dD[t]; den += conv
    return num / den
CFR_BY_WINDOW = {d: deconv_cfr(d) for d in (7, 14, 21, 28)}
CFR0 = 0.40 * CFR_BY_WINDOW[7] + 0.30 * CFR_BY_WINDOW[14] + 0.20 * CFR_BY_WINDOW[21] + 0.10 * CFR_BY_WINDOW[28]

# observed "now" windows for 3.2
W_NOW_C = C[ANCHOR] - C[ANCHOR - dt.timedelta(days=7)]     # 395
W_NOW_D = D[ANCHOR] - D[ANCHOR - dt.timedelta(days=7)]     # 202

# ============================================================ deterministic regime centres m_k
def tau(t): return P["TAU0"] * (1 - math.exp(-t / P["TAU0"]))
def det_window_cases(end_day):
    """deterministic (median-parameter) 7-day reported case total ending at day end_day."""
    return sum(target_level * math.exp(g_med * tau(end_day - j)) * DOW_C[(ANCHOR + dt.timedelta(days=end_day - j)).weekday()]
               for j in range(7))
def det_window_deaths(end_day):
    tot = 0.0
    for j in range(7):
        t = end_day - j
        conv = sum(KERNEL[l] * target_level * math.exp(g_med * tau(t - l)) for l in range(len(KERNEL)))
        tot += CFR0 * conv * DOW_D[(ANCHOR + dt.timedelta(days=t)).weekday()]
    return tot
M_C = [math.log(det_window_cases(d) / det_window_cases(0)) for d in DFA]
M_D = [math.log(det_window_deaths(d) / det_window_deaths(0)) for d in DFA]
def bands(m):
    w = max(P["BAND_W"] * (abs(m) + P["U_PLATEAU"]), P["BAND_FLOOR"])
    lo, hi = m - w, min(m + w, P["U_PLATEAU"] - 0.005)
    return lo, hi
BAND_C = [bands(m) for m in M_C]
BAND_D = [bands(m) for m in M_D]

# ============================================================ spillover calibration
CUM_C = A_C
weeks_equiv = CUM_C / W_NOW_C                                   # current-week-equivalent exposure
lam8_week = P["JEFFREYS_A"] / weeks_equiv * P["UPLIFT_8"]       # combined weekly hazard, 8 neighbours
# Uganda: zero events since its last case 2026-06-21; exposure since then in current-week equivalents
C_21JUN = C[dt.date(2026, 6, 21)]
ug_weeks_equiv = (CUM_C - C_21JUN) / W_NOW_C
lam_ug_week = P["JEFFREYS_A"] / ug_weeks_equiv * P["UG_UPLIFT"]
LAM_DAY = {c: lam8_week * P["W8"][c] / 7 for c in P["W8"]}
LAM_DAY["Uganda"] = lam_ug_week / 7
Q_ONWARD = {c: 1 - (1 + P["RC_CTRL"][c] / P["K_DISP"]) ** (-P["K_DISP"]) for c in NEIGHBOURS}
SI_CDF = gamma_cdf_fn(P["SI_MEAN"], P["SI_SD"] / P["SI_MEAN"])
def first_offspring_cdf(c, lag):
    """P(first secondary confirmation within `lag` days of the imported case's confirmation)."""
    m = P["RC_CTRL"][c] / Q_ONWARD[c]          # expected offspring given >=1
    return 1 - (1 - SI_CDF(lag)) ** m
OFF_CDF = {c: [first_offspring_cdf(c, l) for l in range(0, DFA[-1] + 1)] for c in NEIGHBOURS}

# ============================================================ the simulation
H = DFA[-1]                                     # 29 simulated days, day 1 = 2026-09-27
DOWC = [DOW_C[(ANCHOR + dt.timedelta(days=t)).weekday()] for t in range(0, H + 1)]
DOWD = [DOW_D[(ANCHOR + dt.timedelta(days=t)).weekday()] for t in range(0, H + 1)]
TAU = [tau(t) for t in range(-P["KERNEL_MAX"], H + 1)]          # index t+KERNEL_MAX
def TAUi(t): return TAU[t + P["KERNEL_MAX"]]

NEWC = [[0] * 4 for _ in range(N)]      # new cases per horizon interval
NEWD = [[0] * 4 for _ in range(N)]
WC   = [[0] * 4 for _ in range(N)]      # 7-day reported window ending each horizon
WD   = [[0] * 4 for _ in range(N)]
RCs, RDs = [0.0] * N, [0.0] * N
IMP  = {c: [[0] * 4 for _ in range(N)] for c in NEIGHBOURS}   # 0/1 indicators
LOC  = {c: [[0] * 4 for _ in range(N)] for c in NEIGHBOURS}
LR   = [None] * N                        # late-reporting per-path scenario

cap_a, cap_b = P["CAPTURE_AB"]
pm_a, pm_b = P["PM_SHARE_AB"]
rc_a, rc_b = P["RESID_C_AB"]
rd_a, rd_b = P["RESID_D_AB"]
lnRC = math.log(P["RC_MED"])
lnTC = math.log(P["TRUECFR_MED"])
cumCFR = A_D / A_C
IDX = [0, 8, 15, 22, 29]

def beta_rv(a, b):
    x = random.gammavariate(a, 1.0); y = random.gammavariate(b, 1.0)
    return x / (x + y)

for i in range(N):
    # ---- trend draw
    u = random.random()
    wi = next(j for j, c in enumerate(CUM_W) if u <= c)
    f = FC[WIN[wi]]
    da, db = bivnorm(f["cov"])
    a = f["a"] + da + random.gauss(EPS_LEVEL_MU, P["LEVEL_SD"])
    b = f["b"] + db + random.gauss(P["TRUNC_MU"], P["TRUNC_SD"]) + random.gauss(P["DASC_MU"], P["DASC_SD"])
    phi = f["phi"]
    step_size = random.gauss(0, P["STEP_SD"]) if random.random() < P["P_STEP"] else 0.0
    step_day = random.randint(*P["STEP_DAY"])
    # ---- death parameters
    fd = FIT["fits"]["deaths"][WIN[wi]]
    phid = fd["phi"]
    cfr0 = trunc_norm(CFR0, P["CFR0_SD"], *P["CFR_TRUNC"])
    dmix = random.gauss(0, P["DMIX_SD"])
    # ---- path
    rw = 0.0
    mu_hist = {}                       # latent (dow-free) case mean by day, incl. t<=0
    for t in range(-P["KERNEL_MAX"], 1):
        mu_hist[t] = math.exp(a + b * TAUi(t))
    newc = [0] * (H + 1); newd = [0] * (H + 1)
    cfr_l = 0.0
    batch = [1.0] * 5
    for wk in range(1, 5):
        m = 1.0
        if random.random() < P["P_BATCH"]:
            m *= 1 + math.exp(random.gauss(math.log(P["BATCH_MED"]), P["BATCH_SIG"]))
        if random.random() < P["P_HARM"]:
            m *= 1 - P["HARM"]
        batch[wk] = m
    for t in range(1, H + 1):
        rw += random.gauss(0, P["SIG_RW"])
        s = step_size * max(0, t - step_day)
        mu = math.exp(a + b * TAUi(t) + rw + s)
        mu_hist[t] = mu
        bf = batch[min((t - 1) // 7 + 1, 4)]
        newc[t] = nb(mu * DOWC[t] * bf, phi)
        cfr_l += random.gauss(0, P["CFR_RW_SIG"])
        cfr = cfr0 * math.exp(cfr_l + dmix * t)
        conv = sum(KERNEL[l] * mu_hist[t - l] for l in range(len(KERNEL)))
        newd[t] = nb(cfr * conv * DOWD[t] * bf, phid)
    for k in range(4):
        NEWC[i][k] = sum(newc[IDX[k] + 1: IDX[k + 1] + 1])
        NEWD[i][k] = sum(newd[IDX[k] + 1: IDX[k + 1] + 1])
        WC[i][k] = sum(newc[DFA[k] - 6: DFA[k] + 1])
        WD[i][k] = sum(newd[DFA[k] - 6: DFA[k] + 1])
    # ---- reporting rates (3.4), shared with 3.3 and 3.5
    rC = math.exp(random.gauss(lnRC, P["RC_SIG"]))
    rC = min(max(rC, 0.02), 0.98)
    s_sh = min(max(random.gauss(P["S_MU"], P["S_SD"]), 0.30), 0.90)
    yld = min(max(random.gauss(P["YIELD_MU"], P["YIELD_SD"]), 0.15), 0.98)
    cap = beta_rv(cap_a, cap_b)
    a_c = min(max(cap * yld, 0.02), 0.99)
    rD = a_c / (a_c * (1 - s_sh) + s_sh)
    RCs[i], RDs[i] = rC, rD
    # ---- late reporting scenario (3.5), same path
    pm = beta_rv(pm_a, pm_b)
    mL = max(random.gauss(P["DLY_LIVE_MU"], P["DLY_LIVE_SD"]), 1.5)
    mP = max(random.gauss(P["DLY_PM_MU"], P["DLY_PM_SD"]), 4.0)
    mD = max(random.gauss(P["DLY_DTH_MU"], P["DLY_DTH_SD"]), 0.8)
    FL = gamma_cdf_fn(mL, P["DLY_LIVE_CV"]); FP = gamma_cdf_fn(mP, P["DLY_PM_CV"])
    FD = gamma_cdf_fn(mD, P["DLY_DTH_CV"])
    epsC, epsD = beta_rv(rc_a, rc_b), beta_rv(rd_a, rd_b)
    hdrag = beta_rv(*P["DRAG_H_AB"])
    rhoC, rhoD = [], []
    for k in range(5):                       # k = 0 (week end) .. 4
        lim = 7 * k
        fc = sum((1 - pm) * FL(lim + j) + pm * FP(lim + j) for j in range(7)) / 7
        fd_ = sum(FD(lim + j) for j in range(7)) / 7
        g = 1 - (1 - hdrag) ** k             # dragged channel, zero at k = 0
        rhoC.append((1 - epsC) * fc + epsC * g)
        rhoD.append((1 - epsD) * fd_ + epsD * g)
    LR[i] = (rhoC, rhoD)
    # ---- spillover: same paths, same rC
    psi_scale = P["RC_MED"] / rC             # lower reporting rate -> larger true prevalence
    hits = {}
    for c in NEIGHBOURS:
        lam = LAM_DAY[c]
        surv = 1.0; imp_day = None
        for t in range(1, H + 1):
            h = lam * (newc[t] / (W_NOW_C / 7.0)) * psi_scale
            if random.random() < 1 - math.exp(-h):
                imp_day = t; break
        if imp_day is None:
            continue
        for k in range(4):
            if imp_day <= DFA[k]:
                IMP[c][i][k] = 1
        # local transmission: first secondary confirmation within the remaining horizon
        if random.random() < Q_ONWARD[c]:
            lag_cdf = OFF_CDF[c]
            uu = random.random()
            lag = next((l for l in range(len(lag_cdf)) if lag_cdf[l] >= uu), None)
            if lag is not None:
                loc_day = imp_day + lag
                for k in range(4):
                    if loc_day <= DFA[k]:
                        LOC[c][i][k] = 1

# ============================================================ 3.4 importance reweighting on true CFR
def ln_truecfr_prior(x):
    lo, hi = P["TRUECFR_TRUNC"]
    if not (lo < x < hi): return -1e9
    z = (math.log(x) - lnTC) / P["TRUECFR_SIG"]
    return -0.5 * z * z - math.log(x)
w = [math.exp(ln_truecfr_prior(cumCFR * RCs[i] / RDs[i])) for i in range(N)]
tw = sum(w)
cw = []; acc = 0.0
for x in w:
    acc += x; cw.append(acc / tw)
def resample_index():
    u = random.random()
    lo, hi = 0, N - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if cw[mid] < u: lo = mid + 1
        else: hi = mid
    return lo
RS = [resample_index() for _ in range(N)]
rC_rs = sorted(RCs[j] for j in RS)
rD_rs = sorted(RDs[j] for j in RS)

json.dump(dict(
    seed=SEED, N=N, params={k: (v if not isinstance(v, tuple) else list(v)) for k, v in P.items()},
    frame=dict(forecast_date=str(FORECAST_DATE), anchor_date=str(ANCHOR), anchor_cases=A_C,
               anchor_deaths=A_D, horizons=[str(h) for h in HORIZ], days_from_anchor=DFA,
               current_week_ending=str(CURRENT_WEEK_ENDING), neighbours=NEIGHBOURS),
    bma_b=bma_b, bma_level=bma_level, realised7=realised7, target_level=target_level,
    eps_level_mu=EPS_LEVEL_MU, median_window=med_win, g_median=g_med,
    cfr_by_window=CFR_BY_WINDOW, CFR0=CFR0, kernel=KERNEL,
    W_now_cases=W_NOW_C, W_now_deaths=W_NOW_D, M_C=M_C, M_D=M_D,
    band_cases=BAND_C, band_deaths=BAND_D,
    weeks_equiv=weeks_equiv, lam8_week=lam8_week, ug_weeks_equiv=ug_weeks_equiv,
    lam_ug_week=lam_ug_week, Q_onward=Q_ONWARD,
), open(ROOT / "reasoning/2026-09-29_all-forecast-full_frame.json", "w"), indent=1)

# ============================================================ export raw summaries for the writer
_raw = dict(
    newc=[sorted(NEWC[i][k] for i in range(N)) for k in range(4)],
    newd=[sorted(NEWD[i][k] for i in range(N)) for k in range(4)],
    cumc=[sorted(A_C + sum(NEWC[i][:k + 1]) for i in range(N)) for k in range(4)],
    cumd=[sorted(A_D + sum(NEWD[i][:k + 1]) for i in range(N)) for k in range(4)],
)
# only the 19 required quantiles are persisted (the full 100k paths stay in memory)
out = {key: [quantiles(_raw[key][k], QS) for k in range(4)] for key in _raw}
# turning points from the same paths
def regimes(Wk, Wnow, band):
    res = []
    for k in range(4):
        lo, hi = band[k]; U = P["U_PLATEAU"]
        cnt = [0, 0, 0, 0]          # peak_decline, continued, plateau, reacceleration
        for i in range(N):
            v = Wk[i][k]
            x = math.log(max(v, 1) / Wnow)
            if x <= lo: cnt[0] += 1
            elif x <= hi: cnt[1] += 1
            elif x <= U: cnt[2] += 1
            else: cnt[3] += 1
        res.append([c / N for c in cnt])
    return res
out["reg_cases"] = regimes(WC, W_NOW_C, BAND_C)
out["reg_deaths"] = regimes(WD, W_NOW_D, BAND_D)
out["spill_imp"] = {c: [sum(IMP[c][i][k] for i in range(N)) / N for k in range(4)] for c in NEIGHBOURS}
out["spill_loc"] = {c: [sum(LOC[c][i][k] for i in range(N)) / N for k in range(4)] for c in NEIGHBOURS}
out["spill_any_imp"] = [sum(1 for i in range(N) if any(IMP[c][i][k] for c in NEIGHBOURS)) / N for k in range(4)]
out["spill_any_loc"] = [sum(1 for i in range(N) if any(LOC[c][i][k] for c in NEIGHBOURS)) / N for k in range(4)]
out["rC"] = quantiles(rC_rs, QS); out["rD"] = quantiles(rD_rs, QS)
out["rC_med_raw"] = quantiles(sorted(RCs), [.5])[0]
out["truecfr"] = quantiles(sorted(cumCFR * RCs[j] / RDs[j] for j in RS), [.05, .25, .5, .75, .95])
# late reporting: build per-path scenario quantities, using resampled paths for coherence with 3.4
lrq = {}
for metric, idx in (("cases", 0), ("deaths", 1)):
    unrep, late, still = [], [[] for _ in range(4)], [[] for _ in range(4)]
    for j in RS:
        rho = LR[j][idx]
        unrep.append(1 - rho[0])
        for k in range(4):
            late[k].append(rho[k + 1] - rho[k])
            still[k].append(1 - rho[k + 1])
    lrq[metric] = dict(unreported=quantiles(sorted(unrep), QS),
                       late=[quantiles(sorted(late[k]), QS) for k in range(4)],
                       still=[quantiles(sorted(still[k]), QS) for k in range(4)],
                       med_scen=dict(unrep=sorted(unrep)[N // 2],
                                     late=[sorted(late[k])[N // 2] for k in range(4)],
                                     still=[sorted(still[k])[N // 2] for k in range(4)]))
out["late"] = lrq
out["quantile_levels"] = QS
json.dump(out, open(ROOT / "reasoning/2026-09-29_all-forecast-full_draws.json", "w"))

# ============================================================ console
print("anchor %s  cases %d  deaths %d  cumCFR %.4f" % (ANCHOR, A_C, A_D, cumCFR))
print("BMA level %.2f/day, realised 7d %.2f/day -> target %.2f/day (eps_level mu %.4f)"
      % (bma_level, realised7, target_level, EPS_LEVEL_MU))
print("BMA mean b %.6f/day (%.2f%%/wk); median window %s b_eff %.6f/day (%.2f%%/wk)"
      % (bma_b, 100 * (math.exp(7 * bma_b) - 1), med_win, g_med, 100 * (math.exp(7 * g_med) - 1)))
print("CFR deconvolution by window:", {k: round(v, 4) for k, v in CFR_BY_WINDOW.items()}, "-> CFR0 %.4f" % CFR0)
print("W_now cases %d deaths %d ; m_C %s ; m_D %s" % (W_NOW_C, W_NOW_D,
      [round(x, 4) for x in M_C], [round(x, 4) for x in M_D]))
print("bands cases:", [(round(l, 4), round(h, 4)) for l, h in BAND_C])
print("\nNUMBERS (median [lo90,hi90]):")
for k in range(4):
    nc = [out["newc"][k][0], out["newc"][k][9], out["newc"][k][18]]
    cc = [out["cumc"][k][0], out["cumc"][k][9], out["cumc"][k][18]]
    nd = [out["newd"][k][0], out["newd"][k][9], out["newd"][k][18]]
    cd = [out["cumd"][k][0], out["cumd"][k][9], out["cumd"][k][18]]
    print(" +%d %s  newC %5.0f [%4.0f,%5.0f]  cumC %5.0f [%5.0f,%5.0f] | newD %4.0f [%3.0f,%4.0f]  cumD %5.0f [%5.0f,%5.0f]"
          % (k + 1, HORIZ[k], nc[1], nc[0], nc[2], cc[1], cc[0], cc[2], nd[1], nd[0], nd[2], cd[1], cd[0], cd[2]))
print("\nTURNING POINTS (peak_decline, continued, plateau, reaccel):")
for k in range(4):
    print("  cases +%d %s   deaths +%d %s" % (k + 1, [round(x, 3) for x in out["reg_cases"][k]],
                                              k + 1, [round(x, 3) for x in out["reg_deaths"][k]]))
print("\nSPILLOVER weekly hazard: 8-neighbour %.4f/wk (exposure %.2f cur-wk-equiv); Uganda %.4f/wk (%.2f)"
      % (lam8_week, weeks_equiv, lam_ug_week, ug_weeks_equiv))
for c in NEIGHBOURS:
    print("  %-26s imp %s  loc %s" % (c, [round(x, 4) for x in out["spill_imp"][c]],
                                      [round(x, 4) for x in out["spill_loc"][c]]))
print("  %-26s imp %s  loc %s" % ("ANY_NEIGHBOUR", [round(x, 4) for x in out["spill_any_imp"]],
                                  [round(x, 4) for x in out["spill_any_loc"]]))
print("\nUNDERREPORTING rC %s" % [round(x, 3) for x in [out["rC"][0], out["rC"][4], out["rC"][9], out["rC"][14], out["rC"][18]]])
print("                rD %s" % [round(x, 3) for x in [out["rD"][0], out["rD"][4], out["rD"][9], out["rD"][14], out["rD"][18]]])
print("  implied true CFR (5/25/50/75/95):", [round(x, 3) for x in out["truecfr"]])
print("\nLATE REPORTING medians:")
for m in ("cases", "deaths"):
    s = out["late"][m]["med_scen"]
    print("  %-6s unrep %.3f late %s still %s" % (m, s["unrep"], [round(x, 3) for x in s["late"]],
                                                  [round(x, 3) for x in s["still"]]))
print("\nwrote draws + frame")
