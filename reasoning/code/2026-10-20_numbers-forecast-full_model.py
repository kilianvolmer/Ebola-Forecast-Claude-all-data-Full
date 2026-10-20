#!/usr/bin/env python3
"""
2026-10-20 numbers forecast (DRC, Bundibugyo 2026) -- STEP 2: MODEL + CSV WRITER.

One joint predictive distribution over the four blocks, from which the marginal
quantiles of `new` and `cumulative` are reported.  Structure (unchanged family from the
2026-10-13 round): a damped-rate sub-epidemic MIXTURE over five provincial components of
*reported confirmed cases*, plus a short-lag case->death coupling, plus named reporting
artefacts.  Every judgement call below is a named constant with a documented basis.

Model references (methods only, no outbreak numbers taken from them):
 * Chowell, Tariq & Hyman, BMC Medicine 2019;17:164  -- sub-epidemic wave framework,
   motivated by trajectories with steady incidence / damped oscillations.
 * Roosa, Tariq, Yan, Hyman & Chowell, J R Soc Interface 2020;17:20200447 -- damped
   rather than saturating growth rates for short-term DRC Ebola forecasts.
 * Worden, Wannier, Hoff et al., PLoS Negl Trop Dis 2019;13(8):e0007512 -- Monte-Carlo
   percentile predictive intervals for reported Ebola counts.
 * Chiu & Ndeffo-Mbah, PLoS Comput Biol 2021;17(9):e1009374 -- ascertainment index
   proportional to sqrt(positivity x case rate); used in the fit script only.

Inputs : reasoning/code/2026-10-20_numbers-forecast-full_frame.json
Outputs: forecasts/numbers/2026-10-20_full.csv
         reasoning/code/2026-10-20_numbers-forecast-full_sim.json
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-10-20_numbers-forecast-full_frame.json")
SIM   = os.path.join(ROOT, "reasoning/code/2026-10-20_numbers-forecast-full_sim.json")
CSVO  = os.path.join(ROOT, "forecasts/numbers/2026-10-20_full.csv")

F = json.load(open(FRAME))
ANCHOR_DATE  = F["anchor"]["date"]
ANCHOR_CASES = F["anchor"]["cases"]
ANCHOR_DEATH = F["anchor"]["deaths"]
HZ           = F["horizons"]
BLOCK_DAYS   = [h["block_days"] for h in HZ]          # [7,7,7,7] this round

# ==================================================================================
# NAMED JUDGEMENT CALLS
# ==================================================================================
N_PATHS = 400_000
SEED    = 20261020

PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# --- level construction -----------------------------------------------------------
# EWMA over the three fully-parsed provincial weekly blocks (2026-10-04, -10-11, -10-18),
# each older block detrended forward to the anchor week at that component's own rate.
TREND_WEIGHTS      = (0.20, 0.30, 0.50)   # oldest -> anchor week.  The anchor week carries
                                          # the documented 16-17 Oct North Kivu reporting
                                          # failure and the 18 Oct catch-up, so it is the
                                          # noisiest of the three and is not given 0.55.
SMALL_BLOCK_FLOOR  = 0.5                  # keeps log() finite for a zero block
HALFWEEK_CALIBRATION = True               # an observed weekly TOTAL is the integral of the
                                          # rate over the week, not the rate at its end

# --- central component weekly log growth rates and their dispersion ---------------
# (see the reasoning file section 7.2 for the estimator each is shrunk from)
CENTRAL_R = {"Ituri": -0.015, "North Kivu": -0.030, "Haut-Uele": +0.090,
             "Tshopo": +0.110, "Other": +0.080}
RATE_SD   = {"Ituri": 0.105, "North Kivu": 0.180, "Haut-Uele": 0.220,
             "Tshopo": 0.280, "Other": 0.330}
RATE_TRUNC = (-0.55, 0.50)
PHI       = {"Ituri": 0.90, "North Kivu": 0.88, "Haut-Uele": 0.85,
             "Tshopo": 0.85, "Other": 0.85}      # geometric damping of r per week
PHI_SD    = 0.05
SIGMA_COMMON_RATE = 0.088   # persistent national rate shock shared by all components.
                            # Set so that the realised 50% coverage of this repo's own past
                            # rounds (+1 0.46, +2 0.50, +3 0.50, +4 0.67 over 88 scorable
                            # points) is approached from below at +1..+3 without inheriting
                            # the +4 over-width that produced 0.67 coverage there.

# --- level uncertainty ------------------------------------------------------------
SIGMA_COMMON_LEVEL = 0.075  # calibrated to the genuine spread among the independent level
                            # estimators: 14-day pace 474.5, 3-block mean 478.7, 5-block
                            # log-linear level 479.1, 8-block level 447.4, 4-block mean
                            # 454.8 -> ln(479.1/447.4)=0.0685
SIGMA_COMP_LEVEL  = {"Ituri": 0.055, "North Kivu": 0.075, "Haut-Uele": 0.150,
                     "Tshopo": 0.220, "Other": 0.330}

# --- per-block process noise (independent across blocks) --------------------------
BLOCK_NOISE_COMMON = 0.090  # 8-block residual sd around trend is 0.124, 5-block 0.108,
                            # 4-block 0.092; the component noise below adds to this
BLOCK_NOISE_COMP   = {"Ituri": 0.060, "North Kivu": 0.085, "Haut-Uele": 0.170,
                      "Tshopo": 0.260, "Other": 0.380}

# --- named reporting artefacts ----------------------------------------------------
A1_P, A1_LO, A1_HI = 0.20, 0.82, 0.96    # transient reporting suppression, not given back
A2_P, A2_LO, A2_HI = 0.05, 60.0, 320.0   # additive backlog / harmonisation lump (cases)
A2_DEATH_RATIO     = 0.55                # the single observed lump (22 Jul) ran 236/369=0.64
A3_P, A3_LO, A3_HI = 0.12, 1.03, 1.15    # persistent national detection catch-up
A4_P, A4_LO, A4_HI = 0.07, 1.03, 1.15    # persistent ascertainment catch-up
A5_P               = 0.10                # reporting-calendar slippage at a block boundary
# A6: the North Kivu province-wide 'Stop Ebola' day of 19 October 2026 (inside the +1 block)
A6_ON              = True
A6_F_LO, A6_F_HI   = -0.10, 0.70         # fraction of one NK day lost (negative = a net
                                         # DETECTION gain from the intensified response day)
A6_RECOVER_LO, A6_RECOVER_HI = 0.30, 0.80  # share recovered inside the same +1 block
# A7: Beni-Butembo-Lubero health-worker strike.  Union letter to the North Kivu governor
# dated 15 Oct gives 14 days -> a strike would begin around 29 October, i.e. in the +2 block.
A7_P               = 0.30
A7_MULT_LO, A7_MULT_HI = 0.70, 0.92      # multiplier on the North Kivu component
A7_CONT_P          = 0.50                # probability it continues into +3
A7_CONT_SHRINK     = 0.5                 # continuation multiplier is halfway back to 1

# --- deaths -----------------------------------------------------------------------
LAG_W_CURRENT, LAG_W_PREV = 0.80, 0.20   # ~60% of confirmed deaths are community deaths
                                         # confirmed by post-mortem swab, i.e. same-day
KAPPA_BASE_WEIGHTS = (0.35, 0.35, 0.30)  # lagged-anchor / 28-day trailing / last-5-block mean
KAPPA_COMMON_SD    = 0.070
KAPPA_RW_SD        = 0.045
KAPPA_TRUNC        = (0.33, 0.68)

RECENTRE_TO_CENTRAL_PATH = True

# ==================================================================================
# 1. Component levels from the frame
# ==================================================================================
pb = [b for b in F["prov_blocks"] if b["components"]]
assert len(pb) >= 3, "need three parsed provincial weekly blocks"
pb = pb[-3:]
BLOCK_ENDS = [b["end"] for b in pb]
COMP_BLOCKS = {p: [max(b["components"][p], SMALL_BLOCK_FLOOR) for b in pb] for p in PROVS}
NAT_BLOCKS  = [b["national_block"] for b in pb]

L, lam_A = {}, {}
for p in PROVS:
    r = CENTRAL_R[p]
    # weeks from block k to the anchor week: 2, 1, 0
    lv = sum(w * (math.log(v) + r * k)
             for w, v, k in zip(TREND_WEIGHTS, COMP_BLOCKS[p], (2, 1, 0)))
    L[p] = math.exp(lv)
    if HALFWEEK_CALIBRATION and abs(r) > 1e-9:
        lam_A[p] = L[p] / ((1.0 - math.exp(-r)) / r)
    else:
        lam_A[p] = L[p]

L_TOTAL = sum(L.values())
MIX_R = sum(L[p] * CENTRAL_R[p] for p in PROVS) / L_TOTAL

def block_integral(lam, r, dweeks):
    if abs(r) < 1e-9:
        return lam * dweeks
    return lam * (math.exp(r * dweeks) - 1.0) / r

# deterministic central path (artefact-free, noise-free)
central, comp_central = [], []
lam = dict(lam_A); rr = dict(CENTRAL_R)
for bd in BLOCK_DAYS:
    dw = bd / 7.0
    cc = {p: block_integral(lam[p], rr[p], dw) for p in PROVS}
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

anchor_week_cases = kb[-1]["cases"]

# ==================================================================================
# 3. Simulation -- one joint predictive distribution
# ==================================================================================
rng = np.random.default_rng(SEED)
N = N_PATHS
H = len(BLOCK_DAYS)

eps_common = rng.normal(0.0, SIGMA_COMMON_RATE, N)          # persistent national rate shock
lev_common = rng.normal(0.0, SIGMA_COMMON_LEVEL, N)         # persistent national level shock

r_p, phi_p, lam_p = {}, {}, {}
for p in PROVS:
    r = rng.normal(CENTRAL_R[p], RATE_SD[p], N) + eps_common
    r_p[p] = np.clip(r, *RATE_TRUNC)
    phi_p[p] = np.clip(rng.normal(PHI[p], PHI_SD, N), 0.60, 1.00)
    lvl = L[p] * np.exp(lev_common + rng.normal(0.0, SIGMA_COMP_LEVEL[p], N))
    with np.errstate(divide="ignore", invalid="ignore"):
        cal = np.where(np.abs(r_p[p]) > 1e-9, (1.0 - np.exp(-r_p[p])) / np.where(np.abs(r_p[p]) > 1e-9, r_p[p], 1.0), 1.0)
    lam_p[p] = lvl / np.where(cal > 1e-6, cal, 1.0) if HALFWEEK_CALIBRATION else lvl

# persistent artefacts (drawn once per path, applied from the block they first fire)
a3_live = np.ones(N); a4_live = np.ones(N)
# A7 strike state
a7_fired = np.zeros(N, dtype=bool)
a7_mult  = np.ones(N)
a7_start = rng.random(N) < A7_P
a7_cont  = rng.random(N) < A7_CONT_P

new_cases = np.zeros((N, H))
for h in range(H):
    dw = BLOCK_DAYS[h] / 7.0
    blk = np.zeros(N)
    comp_blk = {}
    for p in PROVS:
        r = r_p[p]
        safe = np.where(np.abs(r) > 1e-9, r, 1e-9)
        v = lam_p[p] * (np.exp(safe * dw) - 1.0) / safe
        comp_blk[p] = v
        lam_p[p] = lam_p[p] * np.exp(r * dw)
        r_p[p] = r * (phi_p[p] ** dw)

    # --- A6: North Kivu 'Stop Ebola' day, 19 October 2026 (the +1 block only) -----
    if A6_ON and h == 0:
        f   = rng.uniform(A6_F_LO, A6_F_HI, N)
        rec = rng.uniform(A6_RECOVER_LO, A6_RECOVER_HI, N)
        nk_day = comp_blk["North Kivu"] / BLOCK_DAYS[h]
        comp_blk["North Kivu"] = comp_blk["North Kivu"] - f * nk_day * (1.0 - rec)

    # --- A7: Beni-Butembo-Lubero health-worker strike (+2 onwards) ----------------
    if h == 1:
        m = rng.uniform(A7_MULT_LO, A7_MULT_HI, N)
        a7_mult = np.where(a7_start, m, 1.0)
        a7_fired = a7_start.copy()
    elif h == 2:
        a7_mult = np.where(a7_fired & a7_cont, 1.0 - (1.0 - a7_mult) * A7_CONT_SHRINK, 1.0)
    elif h >= 3:
        a7_mult = np.ones(N)
    if h >= 1:
        comp_blk["North Kivu"] = comp_blk["North Kivu"] * a7_mult

    # --- per-block process noise (independent across blocks) ----------------------
    sc = math.sqrt(BLOCK_DAYS[h] / 7.0)
    nz_common = rng.normal(0.0, BLOCK_NOISE_COMMON * sc, N)
    for p in PROVS:
        nz = nz_common + rng.normal(0.0, BLOCK_NOISE_COMP[p] * sc, N)
        comp_blk[p] = comp_blk[p] * np.exp(nz - 0.5 * ((BLOCK_NOISE_COMMON * sc) ** 2
                                                       + (BLOCK_NOISE_COMP[p] * sc) ** 2))

    # --- A3 / A4 persistent catch-ups --------------------------------------------
    fire3 = rng.random(N) < A3_P
    a3_live = np.where(fire3, a3_live * rng.uniform(A3_LO, A3_HI, N), a3_live)
    fire4 = rng.random(N) < A4_P
    a4_live = np.where(fire4, a4_live * rng.uniform(A4_LO, A4_HI, N), a4_live)

    blk = sum(comp_blk.values()) * a3_live * a4_live

    # --- A1 transient suppression -------------------------------------------------
    s1 = np.where(rng.random(N) < A1_P, rng.uniform(A1_LO, A1_HI, N), 1.0)
    blk = blk * s1
    new_cases[:, h] = blk

# --- re-centre so the simulated median reproduces the documented central path -----
recentre = np.ones(H)
if RECENTRE_TO_CENTRAL_PATH:
    for h in range(H):
        med = np.median(new_cases[:, h])
        recentre[h] = central[h] / med
        new_cases[:, h] *= recentre[h]

# --- A2 additive backlog lump (a lump does not scale with the level) --------------
a2_cases = np.zeros((N, H))
for h in range(H):
    fire = rng.random(N) < A2_P
    a2_cases[:, h] = np.where(fire, rng.uniform(A2_LO, A2_HI, N), 0.0)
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
        arr[:, h]     -= move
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
    v = np.percentile(sample, QP)
    v = np.maximum.accumulate(v)                 # enforce ascending before rounding
    return [int(round(x)) for x in v]

rows = []
for metric, newarr, cumarr, anchor in (("cases", new_cases, cum_cases, ANCHOR_CASES),
                                       ("deaths", new_deaths, cum_deaths, ANCHOR_DEATH)):
    for typ in ("new", "cumulative"):
        for h, hz in enumerate(HZ):
            if typ == "new":
                q = qrow(newarr[:, h])
            else:
                q = qrow(cumarr[:, h])
                if h == 0:
                    # at +1, cumulative = anchor + new at EVERY quantile, by construction
                    q = [anchor + x for x in qrow(newarr[:, 0])]
            rows.append(dict(forecast_date=F["forecast_date"], anchor_date=ANCHOR_DATE,
                             days_from_anchor=hz["days_from_anchor"], country="DRC",
                             metric=metric, type=typ, horizon=hz["horizon"],
                             horizon_date=hz["date"], **dict(zip(QL, q))))

# cumulative quantiles must be >= anchor and non-decreasing across horizons
for metric, anchor in (("cases", ANCHOR_CASES), ("deaths", ANCHOR_DEATH)):
    sel = [r for r in rows if r["metric"] == metric and r["type"] == "cumulative"]
    sel.sort(key=lambda r: r["horizon"])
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
sim = {
    "generated_by": "reasoning/code/2026-10-20_numbers-forecast-full_model.py",
    "seed": SEED, "n_paths": N_PATHS,
    "anchor": {"date": ANCHOR_DATE, "cases": ANCHOR_CASES, "deaths": ANCHOR_DEATH},
    "block_ends_used": BLOCK_ENDS,
    "component_blocks": COMP_BLOCKS, "national_blocks": NAT_BLOCKS,
    "parameters": {
        "TREND_WEIGHTS": TREND_WEIGHTS, "CENTRAL_R": CENTRAL_R, "RATE_SD": RATE_SD,
        "PHI": PHI, "PHI_SD": PHI_SD, "SIGMA_COMMON_RATE": SIGMA_COMMON_RATE,
        "SIGMA_COMMON_LEVEL": SIGMA_COMMON_LEVEL, "SIGMA_COMP_LEVEL": SIGMA_COMP_LEVEL,
        "BLOCK_NOISE_COMMON": BLOCK_NOISE_COMMON, "BLOCK_NOISE_COMP": BLOCK_NOISE_COMP,
        "A1": [A1_P, A1_LO, A1_HI], "A2": [A2_P, A2_LO, A2_HI, A2_DEATH_RATIO],
        "A3": [A3_P, A3_LO, A3_HI], "A4": [A4_P, A4_LO, A4_HI], "A5": A5_P,
        "A6": [A6_ON, A6_F_LO, A6_F_HI, A6_RECOVER_LO, A6_RECOVER_HI],
        "A7": [A7_P, A7_MULT_LO, A7_MULT_HI, A7_CONT_P, A7_CONT_SHRINK],
        "LAG_W": [LAG_W_CURRENT, LAG_W_PREV], "KAPPA_BASE_WEIGHTS": KAPPA_BASE_WEIGHTS,
        "KAPPA_COMMON_SD": KAPPA_COMMON_SD, "KAPPA_RW_SD": KAPPA_RW_SD,
        "KAPPA_TRUNC": KAPPA_TRUNC,
    },
    "levels_L": L, "lambda_anchor": lam_A, "L_total": L_TOTAL, "mixture_r": MIX_R,
    "central_path_cases": central,
    "central_components": [{p: comp_central[h][p] for p in PROVS} for h in range(H)],
    "recentre_factors": list(recentre),
    "kappa": {"lagged_anchor": kappa_lagged, "trailing_28d": kappa_28,
              "mean_last5_blocks": kappa_5, "base": KAPPA_BASE},
    "rows": rows,
}
json.dump(sim, open(SIM, "w"), indent=1)

# ---------------------------------- console --------------------------------------
print("component weekly blocks used:", BLOCK_ENDS)
for p in PROVS:
    print(f"  {p:11s} {['%.1f' % v for v in COMP_BLOCKS[p]]}  L={L[p]:7.2f}  lam_A={lam_A[p]:7.2f}  r={CENTRAL_R[p]:+.3f}")
print(f"  TOTAL      {NAT_BLOCKS}  L={L_TOTAL:.2f}  (anchor week {NAT_BLOCKS[-1]}, ratio {L_TOTAL/NAT_BLOCKS[-1]:.3f})")
print(f"  mixture rate = {MIX_R:+.5f} /week")
print("\ndeterministic central path (cases per block):",
      [round(c, 1) for c in central], " weekly-equivalent:",
      [round(c / BLOCK_DAYS[i] * 7, 1) for i, c in enumerate(central)])
print("central components:")
for h in range(H):
    print("  +%d %s" % (h + 1, HZ[h]["date"]),
          {p: round(comp_central[h][p], 1) for p in PROVS}, "tot", round(central[h], 1))
print(f"\nkappa: lagged_anchor={kappa_lagged:.5f} trailing28={kappa_28:.5f} last5={kappa_5:.5f} -> base={KAPPA_BASE:.5f}")
print("recentre factors:", [round(x, 4) for x in recentre])
print("\n--- CSV ---")
for r in rows:
    print(f"{r['metric']:6s} {r['type']:10s} {r['horizon']} {r['horizon_date']} "
          f"median={r['median']:6d}  50%[{r['lo50']},{r['hi50']}]  90%[{r['lo90']},{r['hi90']}]")
print("\n90% width / median:")
for metric in ("cases", "deaths"):
    for typ in ("new",):
        for r in [x for x in rows if x["metric"] == metric and x["type"] == typ]:
            print(f"  {metric:6s} {r['horizon']}: {(r['hi90'] - r['lo90']) / r['median']:.3f}")
print("\nwrote", CSVO)
print("wrote", SIM)
