#!/usr/bin/env python3
"""
2026-10-13 numbers forecast (DRC, reported CONFIRMED cases/deaths) -- MODEL STAGE.

Damped-rate sub-epidemic mixture over five provincial components of REPORTED CONFIRMED
cases, simulated as complete sample paths, with deaths derived from the same paths through a
short-lag case-fatality coupling kappa.  Every judgement call is a named constant below.

Reads  reasoning/code/2026-10-13_numbers-forecast-full_frame.json   (measurement only)
Writes forecasts/numbers/2026-10-13_full.csv                        (16 rows)
       reasoning/code/2026-10-13_numbers-forecast-full_sim.json     (parameters + central path)
"""
import json, os, math, csv
import numpy as np

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-10-13_numbers-forecast-full_frame.json")
SIM   = os.path.join(ROOT, "reasoning/code/2026-10-13_numbers-forecast-full_sim.json")
CSV   = os.path.join(ROOT, "forecasts/numbers/2026-10-13_full.csv")

F = json.load(open(FRAME))

# =====================================================================================
# NAMED PARAMETERS -- every judgement call in this forecast
# =====================================================================================
N_PATHS = 400_000
SEED    = 20261013

COMPONENTS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# --- level ---------------------------------------------------------------------------
# Weights on the three most recent anchor-aligned weekly blocks (oldest -> anchor week).
# The oldest (week ending 2026-09-26) carries the documented A1 suppression episode
# (Beni responder stoppage from 21 Sep, fatal clash at a Beni burial 24 Sep, 19 of Ituri's
# 104 death alerts left unswabbed on 22 Sep) and is deliberately the lightest.
TREND_WEIGHTS = (0.15, 0.30, 0.55)

# Component blocks are built as (provincial share of the parsed SitRep days of that week)
# x (the national weekly block from DRC_numerical_data_daily.csv).  The national series is
# the authority for the level; the SitRep provincial split supplies only the composition.
USE_SHARE_x_NATIONAL = True
SMALL_BLOCK_FLOOR = 0.5          # keeps log() finite for a component that recorded zero

HALFWEEK_CALIBRATION = True      # an observed weekly total is the integral of the rate over
                                 # the week, not the rate at the week's end

# --- central weekly log growth rates, per component ----------------------------------
CENTRAL_R = {
    "Ituri":      -0.085,   # 2-week slope -0.075, 1-week -0.168, Chiu index -0.117/wk
    "North Kivu": +0.085,   # 1-week raw +0.179, 2-week +0.288, but Chiu index only +0.059/wk
    "Haut-Uele":  -0.020,   # 22 -> 27 -> 22 weekly: flat
    "Tshopo":     +0.060,   # 4 -> 6 -> 10 weekly: rising but single digits, shrunk hard
    "Other":      +0.050,   # Bas-Uele (Dakwa newly affected 8 Oct) + Sud Ubangi: single digits
}
RATE_SD = {"Ituri": 0.105, "North Kivu": 0.200, "Haut-Uele": 0.200, "Tshopo": 0.280, "Other": 0.330}
RATE_TRUNC = (-0.55, 0.50)
COMMON_RATE_SD = 0.110   # persistent national shock added to every component's rate

# --- damping: each component's rate decays geometrically toward zero -----------------
PHI      = {"Ituri": 0.90, "North Kivu": 0.85, "Haut-Uele": 0.90, "Tshopo": 0.85, "Other": 0.85}
PHI_SD   = {"Ituri": 0.05, "North Kivu": 0.06, "Haut-Uele": 0.06, "Tshopo": 0.08, "Other": 0.08}
PHI_BOUNDS = (0.60, 1.00)

# --- dispersion ----------------------------------------------------------------------
COMMON_LEVEL_LOGSD = 0.085
LEVEL_LOGSD  = {"Ituri": 0.05, "North Kivu": 0.08, "Haut-Uele": 0.12, "Tshopo": 0.20, "Other": 0.25}
PROCESS_COMMON_LOGSD = 0.095
PROCESS_LOGSD = {"Ituri": 0.05, "North Kivu": 0.08, "Haut-Uele": 0.14, "Tshopo": 0.25, "Other": 0.30}

# --- reporting artefacts --------------------------------------------------------------
A1_P, A1_LO, A1_HI = 0.18, 0.82, 0.96     # transient suppression, never given back
A2_P, A2_LO, A2_HI, A2_DEATH_FACTOR = 0.05, 60.0, 320.0, 0.55   # additive backlog lump
A3_P, A3_LO, A3_HI = 0.15, 1.05, 1.22     # persistent North Kivu detection catch-up
A4_P, A4_LO, A4_HI = 0.07, 1.03, 1.15     # persistent national ascertainment catch-up
A5_SLIP_P = 0.12                          # no SitRep on a horizon date -> one day of count
                                          # moves from that block into the next

# --- deaths ----------------------------------------------------------------------------
KAPPA_BASE_WEIGHTS = (0.35, 0.35, 0.30)   # lagged-anchor / 28-day trailing / mean of last 5 blocks
LAG_W_CURRENT, LAG_W_PREV = 0.80, 0.20    # ~62% of confirmed deaths are community post-mortem
KAPPA_COMMON_LOGSD = 0.075
KAPPA_RW_LOGSD     = 0.045
KAPPA_BOUNDS       = (0.33, 0.68)

RECENTRE_TO_CENTRAL_PATH = True

# =====================================================================================
# 1.  component levels  (share x national block, then EWMA detrended to the anchor week)
# =====================================================================================
anchor_cases  = F["anchor_cases"]
anchor_deaths = F["anchor_deaths"]
block_days    = F["block_days"]
horizon_dates = F["horizon_dates"]
dfa           = F["days_from_anchor"]

wk = {w["end"]: w for w in F["weekly_blocks"]}
pw = {p["end"]: p for p in F["prov_weeks"]}
week_ends = [F["weekly_blocks"][-3]["end"], F["weekly_blocks"][-2]["end"], F["weekly_blocks"][-1]["end"]]

def collapse(tot):
    return {"Ituri": tot["Ituri"], "North Kivu": tot["North Kivu"], "Haut-Uele": tot["Haut-Uele"],
            "Tshopo": tot["Tshopo"],
            "Other": tot["Bas-Uele"] + tot["Sud Ubangi"] + tot["South Kivu"]}

comp_blocks = {c: [] for c in COMPONENTS}
share_tbl = []
for we in week_ends:
    tot = collapse(pw[we]["tot"])
    s = sum(tot.values())
    nat = wk[we]["cases"]
    shares = {c: tot[c] / s for c in COMPONENTS}
    share_tbl.append({"end": we, "days_parsed": pw[we]["days_parsed"], "national_block": nat,
                      "shares": {c: round(shares[c], 4) for c in COMPONENTS}})
    for c in COMPONENTS:
        comp_blocks[c].append(shares[c] * nat if USE_SHARE_x_NATIONAL else tot[c] * 7 / pw[we]["days_parsed"])

L = {}
for c in COMPONENTS:
    r = CENTRAL_R[c]
    lg = 0.0
    for k, (w, b) in enumerate(zip(TREND_WEIGHTS, comp_blocks[c])):
        weeks_forward = len(TREND_WEIGHTS) - 1 - k
        lg += w * (math.log(max(b, SMALL_BLOCK_FLOOR)) + r * weeks_forward)
    L[c] = math.exp(lg)

L_total = sum(L.values())
MIX_R = sum(L[c] * CENTRAL_R[c] for c in COMPONENTS) / L_total

# half-week calibration: block over [A-1,A] = lam_A * (1 - e^{-r}) / r
def hw(r):
    return (1.0 - math.exp(-r)) / r if abs(r) > 1e-9 else 1.0
LAM0 = {c: (L[c] / hw(CENTRAL_R[c]) if HALFWEEK_CALIBRATION else L[c]) for c in COMPONENTS}

# =====================================================================================
# 2.  deterministic central path
# =====================================================================================
def integrate(lam, r, dweeks):
    return lam * (math.exp(r * dweeks) - 1.0) / r if abs(r) > 1e-9 else lam * dweeks

central = []
lam = dict(LAM0); rr = dict(CENTRAL_R)
for h, nd in enumerate(block_days):
    dw = nd / 7.0
    row = {}
    for c in COMPONENTS:
        row[c] = integrate(lam[c], rr[c], dw)
    row["total"] = sum(row[c] for c in COMPONENTS)
    row["weekly_equiv"] = row["total"] * 7.0 / nd
    central.append(row)
    for c in COMPONENTS:
        lam[c] = lam[c] * math.exp(rr[c] * dw)
        rr[c]  = rr[c] * (PHI[c] ** dw)

anchor_week = F["weekly_blocks"][-1]["cases"]

# deaths central path
kw = F["weekly_blocks"]
kappa_lagged = kw[-1]["deaths"] / (LAG_W_CURRENT * kw[-1]["cases"] + LAG_W_PREV * kw[-2]["cases"])
kappa_28d    = F["pace"]["deaths_28d"] / F["pace"]["cases_28d"]
kappa_last5  = sum(w["kappa"] for w in kw[-5:]) / 5.0
KAPPA_BASE   = (KAPPA_BASE_WEIGHTS[0] * kappa_lagged + KAPPA_BASE_WEIGHTS[1] * kappa_28d
                + KAPPA_BASE_WEIGHTS[2] * kappa_last5)

prev_weekly = anchor_week
for h, nd in enumerate(block_days):
    lagged = LAG_W_CURRENT * central[h]["weekly_equiv"] + LAG_W_PREV * prev_weekly
    central[h]["lagged_weekly_cases"] = lagged
    central[h]["deaths"] = KAPPA_BASE * lagged * nd / 7.0
    prev_weekly = central[h]["weekly_equiv"]

# =====================================================================================
# 3.  Monte-Carlo: complete joint sample paths
# =====================================================================================
rng = np.random.default_rng(SEED)
N = N_PATHS
H = len(block_days)

eps_common = rng.normal(0.0, COMMON_RATE_SD, N)
r_p, phi_p, lam_p = {}, {}, {}
lvl_common = rng.normal(0.0, COMMON_LEVEL_LOGSD, N)
for c in COMPONENTS:
    r = rng.normal(CENTRAL_R[c], RATE_SD[c], N) + eps_common
    r_p[c] = np.clip(r, RATE_TRUNC[0], RATE_TRUNC[1])
    phi_p[c] = np.clip(rng.normal(PHI[c], PHI_SD[c], N), PHI_BOUNDS[0], PHI_BOUNDS[1])
    lvl = lvl_common + rng.normal(0.0, LEVEL_LOGSD[c], N)
    lam_p[c] = LAM0[c] * np.exp(lvl)

# persistent artefacts (drawn once per path, never given back)
a3 = np.where(rng.random(N) < A3_P, rng.uniform(A3_LO, A3_HI, N), 1.0)
a4 = np.where(rng.random(N) < A4_P, rng.uniform(A4_LO, A4_HI, N), 1.0)
lam_p["North Kivu"] = lam_p["North Kivu"] * a3
for c in COMPONENTS:
    lam_p[c] = lam_p[c] * a4

# A5 reporting-calendar slippage: one day of count moves across a horizon boundary
slip = (rng.random((N, H)) < A5_SLIP_P).astype(np.float64)
eff_days = np.empty((N, H))
for h in range(H):
    prev = slip[:, h - 1] if h > 0 else 0.0
    eff_days[:, h] = block_days[h] - slip[:, h] + prev

kappa_common = np.exp(rng.normal(0.0, KAPPA_COMMON_LOGSD, N))
kappa_state  = np.full(N, KAPPA_BASE) * kappa_common

new_cases  = np.zeros((N, H))
new_deaths = np.zeros((N, H))
lam_cur = {c: lam_p[c].copy() for c in COMPONENTS}
r_cur   = {c: r_p[c].copy()   for c in COMPONENTS}
prev_weekly_sim = np.full(N, anchor_week)

for h in range(H):
    dwk = eff_days[:, h] / 7.0
    tot = np.zeros(N)
    pcommon = rng.normal(0.0, PROCESS_COMMON_LOGSD, N) * np.sqrt(eff_days[:, h] / 7.0)
    for c in COMPONENTS:
        rc = r_cur[c]
        safe = np.where(np.abs(rc) > 1e-9, rc, 1e-9)
        blk = lam_cur[c] * (np.exp(safe * dwk) - 1.0) / safe
        noise = pcommon + rng.normal(0.0, PROCESS_LOGSD[c], N) * np.sqrt(eff_days[:, h] / 7.0)
        tot += blk * np.exp(noise)
        lam_cur[c] = lam_cur[c] * np.exp(rc * dwk)
        r_cur[c]   = rc * (phi_p[c] ** dwk)
    # A1 transient suppression
    a1 = np.where(rng.random(N) < A1_P, rng.uniform(A1_LO, A1_HI, N), 1.0)
    tot = tot * a1
    new_cases[:, h] = tot

# ---- re-centre the simulated median onto the documented central path -----------------
recentre = np.ones(H)
if RECENTRE_TO_CENTRAL_PATH:
    for h in range(H):
        recentre[h] = central[h]["total"] / np.median(new_cases[:, h])
    new_cases = new_cases * recentre[None, :]

# ---- additive backlog lump A2 (not re-scaled: a lump's size does not scale with level)
for h in range(H):
    lump = np.where(rng.random(N) < A2_P, rng.uniform(A2_LO, A2_HI, N), 0.0)
    new_cases[:, h] += lump
    new_deaths[:, h] += lump * A2_DEATH_FACTOR

# ---- deaths from the (re-centred) case paths ----------------------------------------
prev_weekly_sim = np.full(N, anchor_week)
for h in range(H):
    weekly_equiv = new_cases[:, h] * 7.0 / eff_days[:, h]
    lagged = LAG_W_CURRENT * weekly_equiv + LAG_W_PREV * prev_weekly_sim
    kappa_state = np.clip(kappa_state * np.exp(rng.normal(0.0, KAPPA_RW_LOGSD, N)
                                               * np.sqrt(eff_days[:, h] / 7.0)),
                          KAPPA_BOUNDS[0], KAPPA_BOUNDS[1])
    new_deaths[:, h] = new_deaths[:, h] + kappa_state * lagged * eff_days[:, h] / 7.0
    prev_weekly_sim = weekly_equiv

new_cases  = np.maximum(new_cases, 0.0)
new_deaths = np.maximum(new_deaths, 0.0)
cum_cases  = anchor_cases  + np.cumsum(new_cases, axis=1)
cum_deaths = anchor_deaths + np.cumsum(new_deaths, axis=1)

# =====================================================================================
# 4.  marginal quantiles  ->  CSV
# =====================================================================================
QNAMES = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
          "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QLEV   = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

def qrow(arr):
    return [int(round(v)) for v in np.percentile(arr, QLEV)]

def enforce(v):
    out = list(v)
    for i in range(1, len(out)):
        out[i] = max(out[i], out[i-1])
    return [max(0, x) for x in out]

rows, qstore = [], {}
for metric, newA, cumA, anc in (("cases", new_cases, cum_cases, anchor_cases),
                                ("deaths", new_deaths, cum_deaths, anchor_deaths)):
    for h in range(H):
        qn = enforce(qrow(newA[:, h]))
        qc = enforce(qrow(cumA[:, h]))
        if h == 0:                                   # identity at +1 after rounding
            qc = [anc + x for x in qn]
        qstore[(metric, "new", h)] = qn
        qstore[(metric, "cumulative", h)] = qc
# cumulative must be non-decreasing across horizons at every level, and >= anchor
for metric, anc in (("cases", anchor_cases), ("deaths", anchor_deaths)):
    for h in range(H):
        q = qstore[(metric, "cumulative", h)]
        q = [max(x, anc) for x in q]
        if h > 0:
            prev = qstore[(metric, "cumulative", h-1)]
            q = [max(a, b) for a, b in zip(q, prev)]
        qstore[(metric, "cumulative", h)] = enforce(q)

HDR = (["forecast_date","anchor_date","days_from_anchor","country","metric","type",
        "horizon","horizon_date"] + QNAMES)
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for h in range(H):
            rows.append([F["forecast_date"], F["anchor_date"], dfa[h], "DRC", metric, typ,
                         f"+{h+1}", horizon_dates[h]] + qstore[(metric, typ, h)])

os.makedirs(os.path.dirname(CSV), exist_ok=True)
with open(CSV, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(HDR)
    w.writerows(rows)

# =====================================================================================
# 5.  report + sim.json
# =====================================================================================
print(f"anchor {F['anchor_date']}  cases {anchor_cases}  deaths {anchor_deaths}")
print(f"anchor week (7d) cases {anchor_week}  deaths {F['weekly_blocks'][-1]['deaths']}")
print("\ncomponent weekly blocks (share x national block):")
for s in share_tbl:
    print("  ", s["end"], "days", s["days_parsed"], "national", s["national_block"], s["shares"])
print("\ncomponent levels L and rates:")
for c in COMPONENTS:
    print(f"   {c:<11} blocks {[round(x,1) for x in comp_blocks[c]]}  L {L[c]:8.2f}"
          f"  r {CENTRAL_R[c]:+.3f}  lam0 {LAM0[c]:8.2f}  phi {PHI[c]}")
print(f"   TOTAL L {L_total:.2f}  (anchor week {anchor_week}, ratio {L_total/anchor_week:.4f})"
      f"   mixture r {MIX_R:+.5f}/week")
print(f"\nkappa: lagged {kappa_lagged:.4f}  28d {kappa_28d:.4f}  last5 {kappa_last5:.4f}"
      f"  -> KAPPA_BASE {KAPPA_BASE:.4f}")
print("\ncentral deterministic path:")
for h in range(H):
    c = central[h]
    print(f"  +{h+1} {horizon_dates[h]} ({block_days[h]}d) "
          + "  ".join(f"{k} {c[k]:7.1f}" for k in COMPONENTS)
          + f"  TOTAL {c['total']:7.1f}  weekly-eq {c['weekly_equiv']:6.1f}"
          f"  (x anchor wk {c['weekly_equiv']/anchor_week:.3f})  deaths {c['deaths']:6.1f}")
print("\nre-centring factors:", [round(x, 4) for x in recentre])
print("\nCSV rows:")
for r in rows:
    print("  ", ",".join(str(x) for x in r))
w90 = {}
for metric in ("cases", "deaths"):
    for h in range(H):
        q = qstore[(metric, "new", h)]
        w90[f"{metric}+{h+1}"] = round((q[18] - q[0]) / q[9], 3)
print("\n90% width / median (new):", w90)

json.dump({
    "params": {"N_PATHS": N_PATHS, "SEED": SEED, "TREND_WEIGHTS": TREND_WEIGHTS,
               "CENTRAL_R": CENTRAL_R, "RATE_SD": RATE_SD, "COMMON_RATE_SD": COMMON_RATE_SD,
               "PHI": PHI, "PHI_SD": PHI_SD, "COMMON_LEVEL_LOGSD": COMMON_LEVEL_LOGSD,
               "LEVEL_LOGSD": LEVEL_LOGSD, "PROCESS_COMMON_LOGSD": PROCESS_COMMON_LOGSD,
               "PROCESS_LOGSD": PROCESS_LOGSD,
               "A1": [A1_P, A1_LO, A1_HI], "A2": [A2_P, A2_LO, A2_HI, A2_DEATH_FACTOR],
               "A3": [A3_P, A3_LO, A3_HI], "A4": [A4_P, A4_LO, A4_HI], "A5_SLIP_P": A5_SLIP_P,
               "KAPPA_BASE_WEIGHTS": KAPPA_BASE_WEIGHTS, "LAG_W": [LAG_W_CURRENT, LAG_W_PREV],
               "KAPPA_COMMON_LOGSD": KAPPA_COMMON_LOGSD, "KAPPA_RW_LOGSD": KAPPA_RW_LOGSD},
    "component_blocks": {c: [round(x, 2) for x in comp_blocks[c]] for c in COMPONENTS},
    "shares": share_tbl,
    "levels": {c: round(L[c], 3) for c in COMPONENTS}, "L_total": round(L_total, 3),
    "mixture_r": round(MIX_R, 5),
    "kappa": {"lagged": round(kappa_lagged, 4), "d28": round(kappa_28d, 4),
              "last5": round(kappa_last5, 4), "base": round(KAPPA_BASE, 4)},
    "central_path": [{k: (round(v, 2) if isinstance(v, float) else v) for k, v in c.items()}
                     for c in central],
    "recentre": [round(x, 5) for x in recentre],
    "width90_over_median_new": w90,
    "rows": [dict(zip(HDR, r)) for r in rows],
}, open(SIM, "w"), indent=1)
print("\nCSV ->", CSV)
print("sim ->", SIM)
