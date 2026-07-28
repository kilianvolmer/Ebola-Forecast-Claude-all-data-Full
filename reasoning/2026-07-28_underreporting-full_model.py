"""Ascertainment nowcast for the 2026 BDBV outbreak: DRC + Uganda, cases + deaths.

Joint Monte Carlo. All inputs traceable to in-repo files or cited literature
(see the reasoning markdown for the mapping).
"""
import math, random, csv, os

random.seed(20260728)
N = 400_000

# ---------- helpers -------------------------------------------------------
def lognorm_from_med_90(med, lo, hi):
    """lognormal with given median and (5%,95%)"""
    s = (math.log(hi) - math.log(lo)) / (2 * 1.6448536269514722)
    return lambda: math.exp(math.log(med) + s * random.gauss(0, 1))

def logitnorm_from_med_90(med, lo, hi):
    lg = lambda p: math.log(p / (1 - p))
    s = (lg(hi) - lg(lo)) / (2 * 1.6448536269514722)
    mu = lg(med)
    return lambda: 1 / (1 + math.exp(-(mu + s * random.gauss(0, 1))))

def wquant(vals, wts, qs):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    tot = sum(wts); cum = 0.0; out = []; qi = 0
    for i in order:
        cum += wts[i]
        while qi < len(qs) and cum / tot >= qs[qi]:
            out.append(vals[i]); qi += 1
        if qi == len(qs): break
    while len(out) < len(qs): out.append(vals[order[-1]])
    return out

QS = [0.05, 0.25, 0.50, 0.75, 0.95]

# ---------- reported counts at anchor (data/processed/) -------------------
DRC = dict(anchor="2026-07-25", cases=3200, deaths=1405, recovered=571)
UGA = dict(anchor="2026-07-21", cases=20, deaths=2, recovered=18)

# ---------- DRC -----------------------------------------------------------
# delay-adjusted CFR among CONFIRMED DRC cases (computed in cfr_adj.py):
#   central 0.531 ; range 0.488-0.643 over report-to-death delay means 3-10 d
#   and over as-reported vs de-harmonised treatment of the 22 Jul jump.
cfr_adj_s   = lognorm_from_med_90(0.531, 0.487, 0.630)

# true CFR among ALL symptomatic BDBV cases in DRC 2026.
# Benchmark: historical BDBV CFR 25-51% (Boatemaa et al., BMC Infect Dis 2026,
# doi 10.1186/s12879-026-13977-1 - in data/web_research/flexible_summary.json).
c_true_s    = logitnorm_from_med_90(0.36, 0.26, 0.48)

# --- DRC death ascertainment, mechanistic decomposition -------------------
# f_comm: share of true BDBV deaths occurring in the community, never reaching
#   a facility. WHO AFRO 17 Jul 2026: "approximately two-thirds"; Africa CDC via
#   Xinhua 22 Jul: "60 percent of new deaths"; STAT/AP 22 Jul: ">60 percent".
f_comm_s    = logitnorm_from_med_90(0.63, 0.55, 0.70)
# rho_fac: facility deaths (already tested/isolated) -> near-complete capture.
rho_fac_s   = logitnorm_from_med_90(0.95, 0.88, 0.99)
# rho_comm: community death captured = alerted to the SDB system AND swabbed
#   AND counted as CONFIRMED (unswabbed epi-linked deaths become "probable",
#   which the confirmed count excludes). Ituri late Jul: swabs/death-alerts
#   43/75 (22 Jul), 49/89 (23 Jul), 40/65 (25 Jul) = 0.55-0.62; recurrent
#   burial/swab refusals; clandestine burials; deaths buried by families
#   without securing (6/68 on 11 Jul). Floor from the Mongbwalu retrospective
#   record review (57 notified vs 45 further unnotified community deaths
#   => 0.56 overall at outbreak onset, no burial system yet).
rho_comm_s  = logitnorm_from_med_90(0.50, 0.32, 0.68)
# residual: provinces with broken/absent reporting (Haut-Uele sent no follow-up
#   data 20-23 Jul; Tshopo alert system erratic; PK 51 activities suspended)
#   plus INSP's standing footnote that deaths among confirmed cases are
#   under-counted because confirmation is late.
resid_s     = logitnorm_from_med_90(0.93, 0.85, 0.99)

# --- WHO's own stated case multiplier (external likelihood) ---------------
# Al Jazeera 25 Jul: WHO DG - true cases "more than double" official figures.
# STAT/AP 22 Jul:    WHO estimates true scale at "two to four times" official.
who_med, who_lo, who_hi = 2.8, 1.95, 4.40
who_s = (math.log(who_hi) - math.log(who_lo)) / (2 * 1.6448536269514722)
who_mu = math.log(who_med)
def who_loglik(rho_c):
    f = 1.0 / rho_c
    z = (math.log(f) - who_mu) / who_s
    return -0.5 * z * z

rho_c_d, rho_d_d, w_d, ctrue_d, cfr_d = [], [], [], [], []
for _ in range(N):
    cfr_adj = cfr_adj_s()
    c_true  = c_true_s()
    rho_D   = ((1 - (fc := f_comm_s())) * rho_fac_s() + fc * rho_comm_s()) * resid_s()
    # CFR-deconvolution identity:
    #   c_true = D_true/C_true = cfr_adj * rho_C / rho_D  =>  rho_C = c_true/cfr_adj * rho_D
    rho_C = min(1.0, (c_true / cfr_adj) * rho_D)
    rho_c_d.append(rho_C); rho_d_d.append(rho_D)
    ctrue_d.append(c_true); cfr_d.append(cfr_adj)
    w_d.append(math.exp(who_loglik(rho_C)))

drc_C = wquant(rho_c_d, w_d, QS)
drc_D = wquant(rho_d_d, w_d, QS)
mC = sum(v * w for v, w in zip(rho_c_d, w_d)) / sum(w_d)
mD = sum(v * w for v, w in zip(rho_d_d, w_d)) / sum(w_d)

print("=== DRC (anchor 2026-07-25; 3200 confirmed cases, 1405 confirmed deaths) ===")
print("  CFR-route inputs (prior medians): delay-adj CFR 0.531, true CFR 0.36")
print(f"  CFR-route rho_C prior median  : {sorted(rho_c_d)[N//2]:.3f}")
print(f"  after pooling WHO 2-4x        : median {drc_C[2]:.3f}  (mean {mC:.3f})")
print(f"  reporting_rate cases : q05 {drc_C[0]:.3f} q25 {drc_C[1]:.3f} q50 {drc_C[2]:.3f} q75 {drc_C[3]:.3f} q95 {drc_C[4]:.3f}")
print(f"  reporting_rate deaths: q05 {drc_D[0]:.3f} q25 {drc_D[1]:.3f} q50 {drc_D[2]:.3f} q75 {drc_D[3]:.3f} q95 {drc_D[4]:.3f}  (mean {mD:.3f})")
print(f"  implied true CFR (eventual)   : {0.531*drc_C[2]/drc_D[2]:.3f}  [= delay-adj CFR 0.531 x rhoC/rhoD; benchmark 0.25-0.51]")
print(f"  implied deaths/cases to date  : {0.4391*drc_C[2]/drc_D[2]:.3f}  (right-censored, below eventual CFR as expected)")
print(f"  implied true cases  : {DRC['cases']/drc_C[2]:,.0f}  (90% {DRC['cases']/drc_C[4]:,.0f} - {DRC['cases']/drc_C[0]:,.0f})")
print(f"  implied true deaths : {DRC['deaths']/drc_D[2]:,.0f}  (90% {DRC['deaths']/drc_D[4]:,.0f} - {DRC['deaths']/drc_D[0]:,.0f})")

# ---------- Uganda --------------------------------------------------------
# rho_in : within-country ascertainment once an infection enters Ugandan
#   surveillance. All 831 contacts completed 21-day follow-up with no new
#   linked case; 594/604 alerts verified (98.3%); 2,482 persons tested with
#   cumulative positivity 0.81% (testing not rationed); all suspects
#   investigated and reclassified so only confirmed cases are reported.
rho_in_s  = logitnorm_from_med_90(0.95, 0.88, 0.99)
# rho_imp: probability an importation from DRC is detected at all. Border
#   officially closed but 7 PoEs carried ~4,357 passengers/day into Uganda
#   pre-closure (Imperial MRC GIDA, cross-border-movements mirror) vs 2,105
#   inbound travellers logged on the MoH dashboard; case 2 was treated for
#   malaria before recognition; modelled syndromic airport screening lets ~73%
#   of infected travellers through (Quilty et al. medRxiv preprint).
rho_imp_s = logitnorm_from_med_90(0.83, 0.63, 0.94)
# s_mort: an otherwise-missed infection that DIES is still caught by Uganda's
#   nationwide non-trauma-death swabbing protocol (456 non-trauma deaths, 212
#   samples by 7 Jun 2026; continued nationwide through 19 Jul).
s_mort_s  = logitnorm_from_med_90(0.55, 0.30, 0.78)

rho_c_u, rho_d_u = [], []
for _ in range(N):
    rin = rho_in_s()
    rC  = rin * rho_imp_s()
    rD  = min(0.999, (1 - (1 - rC) * (1 - s_mort_s())) * logitnorm_from_med_90(0.99, 0.96, 0.999)())
    rho_c_u.append(rC); rho_d_u.append(rD)

ones = [1.0] * N
uga_C = wquant(rho_c_u, ones, QS)
uga_D = wquant(rho_d_u, ones, QS)
print("\n=== Uganda (anchor 2026-07-21; 20 confirmed cases, 2 deaths) ===")
print(f"  reporting_rate cases : q05 {uga_C[0]:.3f} q25 {uga_C[1]:.3f} q50 {uga_C[2]:.3f} q75 {uga_C[3]:.3f} q95 {uga_C[4]:.3f}")
print(f"  reporting_rate deaths: q05 {uga_D[0]:.3f} q25 {uga_D[1]:.3f} q50 {uga_D[2]:.3f} q75 {uga_D[3]:.3f} q95 {uga_D[4]:.3f}")
print(f"  implied true cases  : {UGA['cases']/uga_C[2]:.1f}  (90% {UGA['cases']/uga_C[4]:.1f} - {UGA['cases']/uga_C[0]:.1f})")
print(f"  implied true deaths : {UGA['deaths']/uga_D[2]:.1f}  (90% {UGA['deaths']/uga_D[4]:.1f} - {UGA['deaths']/uga_D[0]:.1f})")
print(f"  implied true CFR at medians: {(UGA['deaths']/uga_D[2])/(UGA['cases']/uga_C[2]):.3f}  (reported 0.100)")

# ---------- CSV -----------------------------------------------------------
FD = "2026-07-28"
OUT = "/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/underreporting"
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, f"{FD}_full.csv")
n = 2
while os.path.exists(path):
    path = os.path.join(OUT, f"{FD}_full_v{n}.csv"); n += 1

def block(country, anchor, metric, q):
    q05, q25, q50, q75, q95 = q
    r3 = lambda x: f"{x:.3f}"
    r2 = lambda x: f"{x:.2f}"
    return [
        [FD, anchor, country, metric, "reporting_rate",
         r3(q50), r3(q25), r3(q75), r3(q05), r3(q95)],
        [FD, anchor, country, metric, "underreporting_rate",
         r3(1 - q50), r3(1 - q75), r3(1 - q25), r3(1 - q95), r3(1 - q05)],
        [FD, anchor, country, metric, "underreporting_factor",
         r2(1 / q50), r2(1 / q75), r2(1 / q25), r2(1 / q95), r2(1 / q05)],
    ]

rows = []
rows += block("DRC", DRC["anchor"], "cases", drc_C)
rows += block("DRC", DRC["anchor"], "deaths", drc_D)
rows += block("Uganda", UGA["anchor"], "cases", uga_C)
rows += block("Uganda", UGA["anchor"], "deaths", uga_D)

with open(path, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity",
                "median", "lo50", "hi50", "lo90", "hi90"])
    w.writerows(rows)
print("\nwrote", path, f"({len(rows)} rows)")

# ---------- self-check ----------------------------------------------------
print("\n=== SELF-CHECK ===")
ok = True
bykey = {}
for r in rows:
    bykey[(r[2], r[3], r[4])] = [float(x) for x in r[5:]]
for (ctry, met, qty), v in bykey.items():
    med, lo50, hi50, lo90, hi90 = v
    if not (lo90 <= lo50 <= med <= hi50 <= hi90):
        print("  ORDER FAIL", ctry, met, qty, v); ok = False
    if qty == "reporting_rate" and not all(0 < x <= 1 for x in v):
        print("  RANGE FAIL", ctry, met, qty, v); ok = False
    if qty == "underreporting_rate" and not all(0 <= x < 1 for x in v):
        print("  RANGE FAIL", ctry, met, qty, v); ok = False
    if qty == "underreporting_factor" and not all(x >= 1 for x in v):
        print("  RANGE FAIL", ctry, met, qty, v); ok = False
for ctry in ("DRC", "Uganda"):
    for met in ("cases", "deaths"):
        rr = bykey[(ctry, met, "reporting_rate")]
        ur = bykey[(ctry, met, "underreporting_rate")]
        uf = bykey[(ctry, met, "underreporting_factor")]
        pairs = [(0, 0), (1, 3), (2, 2), (3, 1), (4, 4)]  # med,lo50<->hi50, lo90<->hi90
        for i, j in [(0, 0), (1, 2), (2, 1), (3, 4), (4, 3)]:
            if abs((1 - rr[i]) - ur[j]) > 5.1e-4:
                print("  COHERENCE ur FAIL", ctry, met, i, j, rr[i], ur[j]); ok = False
            if abs((1 / rr[i]) - uf[j]) > 5.1e-3:
                print("  COHERENCE uf FAIL", ctry, met, i, j, 1/rr[i], uf[j]); ok = False
print("  all checks passed" if ok else "  FAILURES ABOVE")
print(f"  rows per country: DRC {sum(1 for r in rows if r[2]=='DRC')}, Uganda {sum(1 for r in rows if r[2]=='Uganda')}")
