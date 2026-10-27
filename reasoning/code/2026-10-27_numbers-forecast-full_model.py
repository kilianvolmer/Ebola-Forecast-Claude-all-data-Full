#!/usr/bin/env python3
"""
2026-10-27 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 2: MODEL + CSV.

ONE joint predictive distribution over the four blocks; the CSV reports its marginal
quantiles.  Model family unchanged from the 2026-10-13 / 2026-10-20 rounds: a damped-rate
sub-epidemic MIXTURE over five provincial components of *reported confirmed cases*, a
short-lag case->death coupling, and named reporting artefacts.  Every judgement call is a
named constant with a documented basis; no forecast value is typed in anywhere.

Method references (methods only; no outbreak number is taken from them):
 * Chowell, Tariq & Hyman, BMC Medicine 2019;17:164 -- sub-epidemic wave framework.
 * Roosa, Tariq, Yan, Hyman & Chowell, J R Soc Interface 2020;17:20200447 -- damped
   (rather than saturating) growth rates for short-term DRC Ebola forecasts.
 * Worden, Wannier, Hoff et al., PLoS Negl Trop Dis 2019;13(8):e0007512 -- Monte-Carlo
   percentile predictive intervals for reported Ebola counts.

Inputs : reasoning/code/2026-10-27_numbers-forecast-full_frame.json
Outputs: forecasts/numbers/2026-10-27_full.csv
         reasoning/code/2026-10-27_numbers-forecast-full_sim.json
"""
import json, math, os, csv
import numpy as np

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-10-27_numbers-forecast-full_frame.json")
SIM   = os.path.join(ROOT, "reasoning/code/2026-10-27_numbers-forecast-full_sim.json")
CSVO  = os.path.join(ROOT, "forecasts/numbers/2026-10-27_full.csv")

F = json.load(open(FRAME))
ANCHOR_DATE  = F["anchor"]["date"]
ANCHOR_CASES = F["anchor"]["cases"]
ANCHOR_DEATH = F["anchor"]["deaths"]
HZ           = F["horizons"]
BLOCK_DAYS   = [h["block_days"] for h in HZ]          # [8, 7, 7, 7] this round

# ==================================================================================
# NAMED JUDGEMENT CALLS
# ==================================================================================
N_PATHS = 400_000
SEED    = 20261027

PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# --- level construction -----------------------------------------------------------
# EWMA over the three fully-parsed provincial weekly blocks (weeks ending 2026-10-10,
# -10-17, -10-24), each older block detrended forward to the anchor week at that
# component's own central rate.  The anchor week gets 0.60 (up from 0.50 last round):
# this repo's last four rounds under-forecast by mean log +0.212 over 16 scorable points,
# a miss driven by levels built too far back from the anchor, and the anchor week here
# carries no documented one-off reporting failure (unlike the 16-17 Oct episode that made
# last round's anchor week the noisiest of its three).
TREND_WEIGHTS        = (0.18, 0.27, 0.55)   # oldest -> anchor week
SMALL_BLOCK_FLOOR    = 0.5                  # keeps log() finite for a (near-)zero block
HALFWEEK_CALIBRATION = True                 # an observed weekly TOTAL is the integral of
                                            # the rate over the week, not its end value

# --- component weekly log growth rates: a documented shrinkage of two estimators -----
# r_hat_p = 0.5 * (2-block log slope of that component) + 0.5 * (alignment-free rate:
# the first 10 vs the last 11 parsed days of the 21 days to the anchor, centres 1.5 weeks
# apart).  The two are averaged because this round demonstrated that the weekly block
# slope is severely boundary-sensitive -- the Sunday-aligned blocks of the 2026-10-20
# round read North Kivu at -0.03/week, the Saturday-aligned blocks of this round read the
# same province at +0.083/week on overlapping data.  The alignment-free estimator does
# not move with the boundary.  SHRINK_p then pulls each estimate toward zero.
RATE_BLEND_W      = (0.5, 0.5)              # (2-block slope, alignment-free slope)
SHRINK = {"Ituri":      0.30,   # Ituri's middle block (11-17 Oct, 279) is the outlier
                                # high of the three, so its 2-block slope overstates trend.
                                # In-repo basis for shrinking it hard: a responder-pay
                                # strike has repeatedly interrupted work in Bunia, the
                                # province's largest health zone (ring-opening cut on
                                # 2 Oct, IPC challenge on 14 Oct, community-engagement
                                # actors striking on 20 Oct), and contact follow-up was
                                # "critical" at Nia-Nia (66.0% on 23 Oct, 70.0% on 24 Oct)
                                # and Komanda (67.1% on 24 Oct).  Case-finding that is
                                # itself degraded should not be extrapolated upward.
          "North Kivu": 0.55,   # least shrunk of the large components.  In-repo basis:
                                # NK took 43.4% of the anchor week's parsed confirmations
                                # (up from 32.0%); INSP called its 27 cases of 21 Oct the
                                # province's highest recent daily level; provincial case
                                # fatality stood at 55.9% (20-22 Oct) with Katwa at 61.0%
                                # and Butembo at 58-60%.  NK is also the one province
                                # where the pay dispute is EASING -- payment of 10
                                # decontamination teams and 73 proximity supervisors began
                                # on 5 Oct with UNICEF support -- so its notification is
                                # more likely to improve than to fail in the window.
          "Haut-Uele":  0.50,   # a ~28-a-week series mean-reverts.  Part of the rise is
                                # active case-finding rather than incidence: village
                                # committees identified five hidden patients at Wamba on
                                # 23 Oct, and Bolebole CTE construction continued (22 Oct)
                                # while the Bolebole transit centre was suspended (24 Oct)
                                # -- capacity moving in both directions at once.
          "Tshopo":     0.15,   # 4 cases in the anchor week: the raw -0.47/week slope is
                                # noise, not a trend
          "Other":      0.00}   # 1 case in the anchor week: no usable slope at all
OTHER_RATE_FLOOR  = +0.020      # the geographic frontier is still widening: Nord-Ubangi
                                # became the eighth affected province on 16 Oct and had
                                # three cases by 26 Oct with no treatment centre
RATE_SD   = {"Ituri": 0.104, "North Kivu": 0.176, "Haut-Uele": 0.215,
             "Tshopo": 0.300, "Other": 0.330}
RATE_TRUNC = (-0.55, 0.50)
PHI       = {"Ituri": 0.90, "North Kivu": 0.88, "Haut-Uele": 0.85,
             "Tshopo": 0.85, "Other": 0.85}      # geometric damping of r per week
PHI_SD    = 0.045

SIGMA_COMMON_RATE = 0.078   # persistent national rate shock shared by all components.
                            # Raised from 0.088 last round: the boundary-alignment swing
                            # above is a real, newly demonstrated source of rate
                            # uncertainty that the component sds alone do not carry.

# --- level uncertainty ------------------------------------------------------------
SIGMA_COMMON_LEVEL = 0.080  # spread among independent level estimators computed from the
                            # CSV alone: anchor week 509, 14-day pace 493.0, 4-block
                            # log-linear level 494.5, 6-block 487.9, 21-day pace 473.3,
                            # 8-block 449.9 -> ln(494.5/449.9) = 0.0945
SIGMA_COMP_LEVEL  = {"Ituri": 0.060, "North Kivu": 0.080, "Haut-Uele": 0.150,
                     "Tshopo": 0.240, "Other": 0.340}

# --- per-block process noise (independent across blocks) --------------------------
BLOCK_NOISE_COMMON = 0.092
BLOCK_NOISE_COMP   = {"Ituri": 0.062, "North Kivu": 0.090, "Haut-Uele": 0.170,
                      "Tshopo": 0.270, "Other": 0.380}

# --- day-of-week composition of the +1 bridging block ------------------------------
# The anchor is a SATURDAY, so +1 spans 8 days, Sun 25 Oct - Sun 1 Nov, and carries TWO
# Sundays.  Sunday and Saturday are the two heaviest reporting days of the week in this
# series.  The raw factor is shrunk halfway to 1 because it rests on only 3-4 observations
# per weekday.
DOW_ADJUST_ON     = True
DOW_ADJUST_SHRINK = 0.50

# --- named reporting artefacts (NONE is applied to the central path) ---------------
A1_P, A1_LO, A1_HI = 0.26, 0.82, 0.96    # transient reporting suppression, not given back
A2_P, A2_LO, A2_HI = 0.05, 60.0, 320.0   # additive backlog / harmonisation lump (cases)
A2_DEATH_RATIO     = 236.0 / 369.0       # the single observed single-day lump in the
                                         # series, 22 Jul 2026, ran dC=369 / dD=236 against
                                         # a surrounding level of ~60-80 cases a day
A3_P, A3_LO, A3_HI = 0.16, 1.03, 1.15    # persistent national detection catch-up
A4_P, A4_LO, A4_HI = 0.07, 1.03, 1.15    # persistent ascertainment catch-up
A5_P               = 0.10                # reporting-calendar slippage at a block boundary
# A6: the responder-pay dispute in Ituri, which is ALREADY running at the anchor.
# In-repo record (INSP, via data/npi-summaries + data/context-summaries): a strike of the
# teams at Bunia cut ring-opening to 53.8% on 2 Oct; a strike of the providers over
# non-payment was listed among Ituri's IPC challenges on 14 Oct; a strike of the
# community-engagement actors in Bunia on 20 Oct held Ituri's community-engagement
# reporting completeness to 13 of 28 health zones (46.4%) and "degrades the provincial
# reporting".  The same dispute is live elsewhere -- the PK12 Isiro providers (Bas-Uele)
# resigned over two months of unpaid wages on 12 Oct and were on strike on 18 Oct.
# This is a NOTIFICATION artefact: it depresses reported confirmations without changing
# transmission, so it is modelled as a multiplier on Ituri, not as a change in rate.
A6_P               = 0.55                # that it still depresses Ituri notification in +1
A6_MULT_LO, A6_MULT_HI = 0.88, 1.00
A6_CONT_P          = 0.45                # carries into +2
A6_CONT_SHRINK     = 0.5
# NOTE on two artefacts carried in earlier drafts of this round and DROPPED here:
#  * a North Kivu provincial NPI package dated 19 Oct 2026, and
#  * a Beni-Butembo-Lubero health-worker strike notice dated 15 Oct 2026.
# Neither can be traced to any file in this repository.  A search of the npi, context and
# spread summaries returns no North Kivu gathering ban, transport restriction or union
# notice in October 2026 at all, and the only October entry on North Kivu responder pay
# records payment BEGINNING on 5 Oct (10 decontamination teams, 73 proximity supervisors,
# UNICEF support).  Both were removed rather than retained on recollection.  Their net
# effect had been to damp North Kivu, so dropping them raises the central path slightly --
# which is also the direction the backtest asks for (see the calibration note above).

# --- deaths -----------------------------------------------------------------------
LAG_W_CURRENT, LAG_W_PREV = 0.80, 0.20   # ~60% of confirmed deaths in the anchor week were
                                         # community deaths confirmed by post-mortem swab,
                                         # i.e. case and death reported on the same day
KAPPA_BASE_WEIGHTS = (0.30, 0.35, 0.35)  # lagged-anchor / 28-day trailing / last-5-block
                                         # mean.  The lagged-anchor weight is cut from 0.35
                                         # to 0.30 because the anchor week's kappa (0.550)
                                         # is the highest of the last ten and the ratio
                                         # mean-reverts (13-week mean 0.510, sd 0.038).
KAPPA_COMMON_SD    = 0.075
KAPPA_RW_SD        = 0.048
KAPPA_TRUNC        = (0.34, 0.70)

RECENTRE_TO_CENTRAL_PATH = True

# ==================================================================================
# 1. Component rates and levels, from the frame
# ==================================================================================
pb = [b for b in F["prov_blocks"] if b["components"]]
assert len(pb) >= 3, "need three parsed provincial weekly blocks"
pb = pb[-3:]
BLOCK_ENDS  = [b["end"] for b in pb]
COMP_BLOCKS = {p: [max(b["components"][p], SMALL_BLOCK_FLOOR) for b in pb] for p in PROVS}
NAT_BLOCKS  = [b["national_block"] for b in pb]
AF          = F["alignment_free_rate"]

CENTRAL_R, RATE_PARTS = {}, {}
for p in PROVS:
    v0, v2 = COMP_BLOCKS[p][0], COMP_BLOCKS[p][2]
    slope2 = math.log(v2 / v0) / 2.0
    af = AF[p]["log_per_week"]
    rhat = RATE_BLEND_W[0] * slope2 + RATE_BLEND_W[1] * af
    r = SHRINK[p] * rhat
    if p == "Other":
        r = max(r, OTHER_RATE_FLOOR)
    CENTRAL_R[p] = r
    RATE_PARTS[p] = {"two_block_slope": slope2, "alignment_free": af,
                     "r_hat": rhat, "shrink": SHRINK[p], "r": r}

L, lam_A = {}, {}
for p in PROVS:
    r = CENTRAL_R[p]
    lv = sum(w * (math.log(v) + r * k)
             for w, v, k in zip(TREND_WEIGHTS, COMP_BLOCKS[p], (2, 1, 0)))
    L[p] = math.exp(lv)
    lam_A[p] = L[p] / ((1.0 - math.exp(-r)) / r) if (HALFWEEK_CALIBRATION and abs(r) > 1e-9) else L[p]

L_TOTAL = sum(L.values())
MIX_R   = sum(L[p] * CENTRAL_R[p] for p in PROVS) / L_TOTAL

# day-of-week multiplier for each block.  The raw factors are renormalised to mean
# exactly 1 over the seven weekdays, so a full-week block gets exactly 1.0 and only the
# 8-day +1 block (which carries a second Sunday) is moved at all.
_raw = F["dow_factor"]                                   # index 0 = Sunday
_m = sum(_raw) / 7.0
dowf = [x / _m for x in _raw]
import datetime as dt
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
# 2. kappa (confirmed deaths per confirmed case)
# ==================================================================================
kb = F["kappa_blocks"]
anchor_k, prev_k = kb[-1], kb[-2]
kappa_lagged = anchor_k["deaths"] / (LAG_W_CURRENT * anchor_k["cases"] + LAG_W_PREV * prev_k["cases"])
p28 = [p for p in F["paces"]["cases"] if p and p["days"] == 28][0]
d28 = [p for p in F["paces"]["deaths"] if p and p["days"] == 28][0]
kappa_28 = d28["recent"] / p28["recent"]
kappa_5  = sum(b["kappa"] for b in kb[-5:]) / 5.0
KAPPA_BASE = (KAPPA_BASE_WEIGHTS[0] * kappa_lagged + KAPPA_BASE_WEIGHTS[1] * kappa_28
              + KAPPA_BASE_WEIGHTS[2] * kappa_5)
anchor_week_cases = anchor_k["cases"]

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
for h in range(H):
    kap = np.clip(kap * np.exp(rng.normal(0.0, KAPPA_RW_SD * math.sqrt(BLOCK_DAYS[h] / 7.0), N)),
                  *KAPPA_TRUNC)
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
json.dump({
    "generated_by": "reasoning/code/2026-10-27_numbers-forecast-full_model.py",
    "seed": SEED, "n_paths": N_PATHS,
    "anchor": {"date": ANCHOR_DATE, "cases": ANCHOR_CASES, "deaths": ANCHOR_DEATH},
    "block_ends_used": BLOCK_ENDS, "block_days": BLOCK_DAYS,
    "component_blocks": COMP_BLOCKS, "national_blocks": NAT_BLOCKS,
    "rate_derivation": RATE_PARTS, "dow_multiplier": DOW_MULT,
    "parameters": {
        "TREND_WEIGHTS": TREND_WEIGHTS, "RATE_BLEND_W": RATE_BLEND_W, "SHRINK": SHRINK,
        "OTHER_RATE_FLOOR": OTHER_RATE_FLOOR, "CENTRAL_R": CENTRAL_R, "RATE_SD": RATE_SD,
        "PHI": PHI, "PHI_SD": PHI_SD, "SIGMA_COMMON_RATE": SIGMA_COMMON_RATE,
        "SIGMA_COMMON_LEVEL": SIGMA_COMMON_LEVEL, "SIGMA_COMP_LEVEL": SIGMA_COMP_LEVEL,
        "BLOCK_NOISE_COMMON": BLOCK_NOISE_COMMON, "BLOCK_NOISE_COMP": BLOCK_NOISE_COMP,
        "DOW_ADJUST": [DOW_ADJUST_ON, DOW_ADJUST_SHRINK],
        "A1": [A1_P, A1_LO, A1_HI], "A2": [A2_P, A2_LO, A2_HI, A2_DEATH_RATIO],
        "A3": [A3_P, A3_LO, A3_HI], "A4": [A4_P, A4_LO, A4_HI], "A5": A5_P,
        "A6": [A6_P, A6_MULT_LO, A6_MULT_HI, A6_CONT_P, A6_CONT_SHRINK],
        "LAG_W": [LAG_W_CURRENT, LAG_W_PREV], "KAPPA_BASE_WEIGHTS": KAPPA_BASE_WEIGHTS,
        "KAPPA_COMMON_SD": KAPPA_COMMON_SD, "KAPPA_RW_SD": KAPPA_RW_SD,
        "KAPPA_TRUNC": KAPPA_TRUNC},
    "levels_L": L, "lambda_anchor": lam_A, "L_total": L_TOTAL, "mixture_r": MIX_R,
    "central_path_cases": central,
    "central_components": [{p: comp_central[h][p] for p in PROVS} for h in range(H)],
    "recentre_factors": list(recentre),
    "kappa": {"lagged_anchor": kappa_lagged, "trailing_28d": kappa_28,
              "mean_last5_blocks": kappa_5, "base": KAPPA_BASE},
    "rows": rows,
}, open(SIM, "w"), indent=1)

# ---------------------------------- console --------------------------------------
print("component weekly blocks used:", BLOCK_ENDS, " block days:", BLOCK_DAYS)
for p in PROVS:
    rp = RATE_PARTS[p]
    print(f"  {p:11s} {['%.2f' % v for v in COMP_BLOCKS[p]]}  "
          f"slope2={rp['two_block_slope']:+.4f} af={rp['alignment_free']:+.4f} "
          f"rhat={rp['r_hat']:+.4f} x{rp['shrink']:.2f} -> r={rp['r']:+.5f}  "
          f"L={L[p]:7.2f} lamA={lam_A[p]:7.2f}")
print(f"  TOTAL      {NAT_BLOCKS}  L={L_TOTAL:.2f} (anchor week {NAT_BLOCKS[-1]}, "
      f"ratio {L_TOTAL/NAT_BLOCKS[-1]:.4f})   mixture r = {MIX_R:+.5f}/week")
print("  day-of-week multipliers:", [round(x, 5) for x in DOW_MULT])
print("\ndeterministic central path (cases per block):", [round(c, 1) for c in central],
      " weekly-equivalent:", [round(c / BLOCK_DAYS[i] * 7, 1) for i, c in enumerate(central)])
for h in range(H):
    print("  +%d %s" % (h + 1, HZ[h]["date"]),
          {p: round(comp_central[h][p], 1) for p in PROVS}, "tot", round(central[h], 1))
print(f"\nkappa: lagged_anchor={kappa_lagged:.5f} trailing28={kappa_28:.5f} "
      f"last5={kappa_5:.5f} -> base={KAPPA_BASE:.5f}")
print("recentre factors:", [round(x, 4) for x in recentre])
print("\n--- CSV ---")
for r in rows:
    print(f"{r['metric']:6s} {r['type']:10s} {r['horizon']} {r['horizon_date']} "
          f"median={r['median']:6d}  50%[{r['lo50']},{r['hi50']}]  90%[{r['lo90']},{r['hi90']}]")
print("\n90% width / median (new):")
for metric in ("cases", "deaths"):
    for r in [x for x in rows if x["metric"] == metric and x["type"] == "new"]:
        print(f"  {metric:6s} {r['horizon']}: {(r['hi90'] - r['lo90']) / r['median']:.3f}")
print("\nwrote", CSVO, "\nwrote", SIM)
