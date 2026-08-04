#!/usr/bin/env python3
"""
Present-state ascertainment (underreporting) nowcast for the 2026 Bundibugyo virus disease
outbreak, DR Congo (+ cross-border Uganda).  forecast_date = 2026-08-04.

Estimand per country x metric: reporting_rate rho = reported confirmed count at anchor_date
divided by the TRUE cumulative number of symptomatic cases / deaths on or before that date.
Asymptomatic infection is excluded from the target denominator.  Reported = laboratory-confirmed
only (what the repo series carries), so epi-linked unswabbed "probable" events count towards the
true total but not the reported one.

DRC route (CFR deconvolution + mechanistic death decomposition):
    rho_D = [(1-f)*rho_etc + f*rho_out] * resid
    rho_C = (c_true / CFR_adj) * rho_D          (identity c_true = CFR_adj * rho_C / rho_D)
  then re-weighted by WHO's own stated 2-4x case multiplier as an external likelihood.

Uganda route (component accounting on a closed chain; the CFR route is uninformative at n=20):
    T_C = 20 + p_prob + U_C ;  T_D = 2 + p_prob + U_C*cfr_u
    rho_C = 20 / T_C ;  rho_D = 2 / T_D

Every outbreak figure used here traces to a file under data/; see the companion .md for the
per-signal source list.  Method/benchmark citations are in the .md as well.
"""
import math, random, csv, os

random.seed(20260804)
N = 600_000
FORECAST_DATE = "2026-08-04"
ANCHOR_DRC = "2026-08-02"       # INSP SitRep n.80, 02-08-2026
ANCHOR_UGA = "2026-07-28"       # Uganda MoH dashboard as-of; end-of-outbreak declaration day
OUT = "/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/underreporting/2026-08-04_full.csv"

# ---------------------------------------------------------------- distributions
def lognorm_from_q(med, lo, hi):
    """lognormal with given median and 5-95% quantiles (geometric mean of the two sigmas)"""
    z = 1.6448536269514722
    s = 0.5 * (math.log(hi / med) / z + math.log(med / lo) / z)
    return med, s

def draw_lognorm(par):
    med, s = par
    return med * math.exp(random.gauss(0.0, s))

def beta_from_q(med, lo, hi, grid=None):
    """Crude moment/quantile fit: search (a,b) minimising squared error on the 3 quantiles."""
    from math import lgamma
    def betacdf(x, a, b):
        # continued-fraction incomplete beta
        if x <= 0: return 0.0
        if x >= 1: return 1.0
        lbeta = lgamma(a) + lgamma(b) - lgamma(a + b)
        front = math.exp(math.log(x) * a + math.log(1 - x) * b - lbeta) / a
        f, c, d = 1.0, 1.0, 0.0
        for i in range(0, 300):
            m = i // 2
            if i == 0:
                num = 1.0
            elif i % 2 == 0:
                num = (m * (b - m) * x) / ((a + 2 * m - 1) * (a + 2 * m))
            else:
                num = -((a + m) * (a + b + m) * x) / ((a + 2 * m) * (a + 2 * m + 1))
            d = 1.0 + num * d
            if abs(d) < 1e-30: d = 1e-30
            d = 1.0 / d
            c = 1.0 + num / c
            if abs(c) < 1e-30: c = 1e-30
            f *= c * d
            if abs(1.0 - c * d) < 1e-12: break
        return front * (f - 1.0)
    best, bestloss = None, 1e18
    for k in range(2, 4000):
        n = k * 0.5
        a = med * n; b = n - a
        if a <= 0.3 or b <= 0.3: continue
        loss = (betacdf(lo, a, b) - 0.05) ** 2 + (betacdf(hi, a, b) - 0.95) ** 2 + \
               (betacdf(med, a, b) - 0.50) ** 2
        if loss < bestloss:
            bestloss, best = loss, (a, b)
    return best

def draw_beta(ab):
    a, b = ab
    x = random.gammavariate(a, 1.0); y = random.gammavariate(b, 1.0)
    return x / (x + y)

def quantiles(vals, weights=None, qs=(0.05, 0.25, 0.50, 0.75, 0.95)):
    if weights is None:
        s = sorted(vals); n = len(s)
        return [s[min(n - 1, max(0, int(round(q * (n - 1)))))] for q in qs]
    pairs = sorted(zip(vals, weights))
    tot = sum(weights); acc = 0.0; out = []; qi = 0
    for v, w in pairs:
        acc += w
        while qi < len(qs) and acc >= qs[qi] * tot:
            out.append(v); qi += 1
        if qi >= len(qs): break
    while len(out) < len(qs):
        out.append(pairs[-1][0])
    return out

# ---------------------------------------------------------------- reported counts (in-repo)
DRC_C, DRC_D = 3802.0, 1707.0     # data/processed/DRC_numerical_data_daily.csv, 2026-08-02
UGA_C, UGA_D = 20.0, 2.0          # data/processed/uganda/*, dashboard as-of 2026-07-28

# ---------------------------------------------------------------- DRC priors
# f    = true share of deaths occurring outside the designated ETC/transit network
#        WHO AFRO 17 Jul "approximately two-thirds ... never reached a health facility";
#        Africa CDC 22 Jul "60% of new deaths" in communities; Al Jazeera 30 Jul "63% of
#        confirmed deaths over the preceding two weeks occurred outside treatment centres".
P_f      = beta_from_q(0.65, 0.56, 0.73)
# rho_etc = capture of deaths of patients already inside the designated network
P_etc    = beta_from_q(0.96, 0.90, 0.993)
# rho_out = capture of deaths outside that network (post-mortem-swab / SDB channel)
#        Ituri swabs per death alert 47/78, 42/96, 34/71, 60/99 (26 Jul - 2 Aug), mean 53%;
#        internal-consistency route (observed community share 51.7% of confirmed deaths
#        against a true share of 65%) gives rho_out/rho_etc = 0.576 -> rho_out ~ 0.55.
P_out    = beta_from_q(0.54, 0.36, 0.70)
# resid  = residual national reporting loss (provinces / health zones not transmitting)
P_resid  = beta_from_q(0.92, 0.83, 0.985)
# c_true = true CFR among symptomatic BDBV cases in this setting
#        BDBV historical benchmark 25-51%; in-repo INSP frontline-personnel resolved-case
#        CFR 43/(43+71) = 37.7% (best-ascertained subgroup); NK intra-ETC mortality 35%.
P_ctrue  = beta_from_q(0.38, 0.28, 0.50)
# CFR_adj = delay-adjusted observed CFR from the companion deconvolution script
P_cfradj = lognorm_from_q(0.505, 0.474, 0.590)
# WHO's own stated multiplier on cases (DG "more than double"; STAT/AP "two to four times")
P_whofac = lognorm_from_q(2.8, 1.90, 4.50)

def who_logpdf(factor):
    med, s = P_whofac
    if factor <= 0: return -1e18
    z = (math.log(factor) - math.log(med)) / s
    return -0.5 * z * z - math.log(factor * s)

rho_D_drc, rho_C_drc, w_drc = [], [], []
for _ in range(N):
    f     = draw_beta(P_f)
    etc   = draw_beta(P_etc)
    out   = draw_beta(P_out)
    resid = draw_beta(P_resid)
    rD = ((1 - f) * etc + f * out) * resid
    ct  = draw_beta(P_ctrue)
    cad = draw_lognorm(P_cfradj)
    rC = (ct / cad) * rD
    if not (0 < rC <= 1.0):
        continue
    rho_D_drc.append(rD); rho_C_drc.append(rC)
    w_drc.append(math.exp(who_logpdf(1.0 / rC)))

# ---------------------------------------------------------------- Uganda priors
# p_prob = probability WHO's 1 probable case / 1 probable death is a true BDBV case+death
#          (WHO ext. sitrep 11, data to 26 Jul: 20 confirmed + 1 probable case,
#           2 confirmed + 1 probable death; MoH/Africa CDC report only the confirmed 20/2)
P_pprob = beta_from_q(0.65, 0.25, 0.95)
# U_C   = symptomatic BDBV infections in Uganda never captured by any channel
P_UC    = lognorm_from_q(3.0, 0.5, 9.0)
# cfr_u = CFR among that never-captured pool (enriched in survivors: a death had ~50%
#          chance of being swabbed under nationwide non-trauma-death surveillance)
P_cfru  = beta_from_q(0.15, 0.04, 0.35)

rho_C_uga, rho_D_uga = [], []
for _ in range(N):
    p  = draw_beta(P_pprob)
    uc = draw_lognorm(P_UC)
    cu = draw_beta(P_cfru)
    TC = UGA_C + p + uc
    TD = UGA_D + p + uc * cu
    rho_C_uga.append(UGA_C / TC)
    rho_D_uga.append(UGA_D / TD)

# ---------------------------------------------------------------- assemble
def rows_for(country, anchor, metric, rq):
    q05, q25, q50, q75, q95 = rq
    return [
        (FORECAST_DATE, anchor, country, metric, "reporting_rate",
         f"{q50:.3f}", f"{q25:.3f}", f"{q75:.3f}", f"{q05:.3f}", f"{q95:.3f}"),
        (FORECAST_DATE, anchor, country, metric, "underreporting_rate",
         f"{1-q50:.3f}", f"{1-q75:.3f}", f"{1-q25:.3f}", f"{1-q95:.3f}", f"{1-q05:.3f}"),
        (FORECAST_DATE, anchor, country, metric, "underreporting_factor",
         f"{1/q50:.2f}", f"{1/q75:.2f}", f"{1/q25:.2f}", f"{1/q95:.2f}", f"{1/q05:.2f}"),
    ]

qC_drc = quantiles(rho_C_drc, w_drc)
qD_drc = quantiles(rho_D_drc, w_drc)
qC_uga = quantiles(rho_C_uga)
qD_uga = quantiles(rho_D_uga)

print("--- DRC  (weighted posterior, anchor %s) ---" % ANCHOR_DRC)
print("  unweighted rho_C median %.4f | rho_D median %.4f"
      % (quantiles(rho_C_drc)[2], quantiles(rho_D_drc)[2]))
for lab, q in (("cases", qC_drc), ("deaths", qD_drc)):
    print("  %-7s rho: 5%%=%.4f 25%%=%.4f 50%%=%.4f 75%%=%.4f 95%%=%.4f  | factor %.2f [%.2f-%.2f]"
          % (lab, *q, 1/q[2], 1/q[4], 1/q[0]))
print("  implied true cases  ~ %.0f  (90%% %.0f - %.0f)" % (DRC_C/qC_drc[2], DRC_C/qC_drc[4], DRC_C/qC_drc[0]))
print("  implied true deaths ~ %.0f  (90%% %.0f - %.0f)" % (DRC_D/qD_drc[2], DRC_D/qD_drc[4], DRC_D/qD_drc[0]))
print("  implied eventual true CFR = CFR_adj*rho_C/rho_D = %.4f" % (0.505*qC_drc[2]/qD_drc[2]))
print("--- Uganda (anchor %s) ---" % ANCHOR_UGA)
for lab, q in (("cases", qC_uga), ("deaths", qD_uga)):
    print("  %-7s rho: 5%%=%.4f 25%%=%.4f 50%%=%.4f 75%%=%.4f 95%%=%.4f  | factor %.2f [%.2f-%.2f]"
          % (lab, *q, 1/q[2], 1/q[4], 1/q[0]))
print("  implied true cases  ~ %.1f ; true deaths ~ %.2f" % (UGA_C/qC_uga[2], UGA_D/qD_uga[2]))

rows = (rows_for("DRC", ANCHOR_DRC, "cases", qC_drc)
        + rows_for("DRC", ANCHOR_DRC, "deaths", qD_drc)
        + rows_for("Uganda", ANCHOR_UGA, "cases", qC_uga)
        + rows_for("Uganda", ANCHOR_UGA, "deaths", qD_uga))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity",
                "median", "lo50", "hi50", "lo90", "hi90"])
    w.writerows(rows)
print("\nwrote", OUT, "with", len(rows), "rows")
