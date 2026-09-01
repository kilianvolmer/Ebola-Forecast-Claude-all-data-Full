#!/usr/bin/env python3
"""
2026-09-01 present-state underreporting nowcast, 2026 Bundibugyo virus disease outbreak.

Estimand: reporting_rate rho = reported laboratory-CONFIRMED count at anchor_date divided by
the TRUE cumulative number of symptomatic BDBV cases (cases) / deaths among BDBV cases (deaths)
that had occurred on or before that date.  A present-state nowcast of the PERMANENT undercount,
distinct from late-reporting backfill.  No horizons.

DRC route -------------------------------------------------------------------------------
  rho_D = [ (1-f)*rho_etc + f*rho_out ] * resid * pre_D
  coherence identity: c_true = D_true/C_true = CFR_adj * rho_C/rho_D
        =>  rho_C = (c_true / CFR_adj) * rho_D * (pre_C/pre_D)
  The external stated-detection estimates enter as an importance-weighting likelihood on the
  case factor 1/rho_C, so rho_C and rho_D stay jointly coherent through the identity.

Uganda route ----------------------------------------------------------------------------
  component accounting (the CFR route is uninformative at n = 20):
  T_C = 20 + p_prob + U_C ; T_D = 2 + p_prob + U_C*cfr_u ; rho_C = 20/T_C ; rho_D = 2/T_D

Priors are elicited as (median, 5th, 95th) and sampled as a two-piece ("split") normal on the
logit (bounded) or log (positive) scale, so the median and BOTH stated bounds are reproduced.
"""
import json
import os

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CFR_JSON = os.path.join(REPO, "reasoning", "2026-09-01_underreporting-full_cfr.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-09-01_full.csv")

FORECAST_DATE = "2026-09-01"
ANCHOR_DRC = "2026-08-30"
ANCHOR_UGA = "2026-07-28"
N = 800_000
rng = np.random.default_rng(20260901)

# ---------------------------------------------------------------------------
# split-normal samplers reproducing (median, q05, q95) exactly
# ---------------------------------------------------------------------------
Z95 = 1.6448536269514722


def _split_normal(med, lo, hi, n, rng):
    """Two-piece normal on the real line with the given median / 5th / 95th percentiles."""
    s_lo = (med - lo) / Z95
    s_hi = (hi - med) / Z95
    u = rng.random(n)
    z = np.abs(rng.standard_normal(n))
    return np.where(u < 0.5, med - z * s_lo, med + z * s_hi)


def logit(p):
    return np.log(p / (1.0 - p))


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def prior_p(med, lo, hi, n=N):
    """Bounded (0,1) prior: split-normal on the logit scale."""
    return expit(_split_normal(logit(med), logit(lo), logit(hi), n, rng))


def prior_pos(med, lo, hi, n=N):
    """Positive-support prior: split-normal on the log scale (split-lognormal)."""
    return np.exp(_split_normal(np.log(med), np.log(lo), np.log(hi), n, rng))


def split_lognormal_logpdf(x, med, lo, hi):
    """log density of the split-lognormal used as the external likelihood."""
    m, a, b = np.log(med), np.log(lo), np.log(hi)
    s_lo, s_hi = (m - a) / Z95, (b - m) / Z95
    y = np.log(np.maximum(x, 1e-12))
    s = np.where(y < m, s_lo, s_hi)
    return -0.5 * ((y - m) / s) ** 2 - np.log(s) - y


def wq(x, w, qs):
    """weighted quantiles"""
    o = np.argsort(x)
    x, w = x[o], w[o]
    c = np.cumsum(w)
    c = (c - 0.5 * w) / c[-1]
    return np.interp(qs, c, x)


QS = [0.05, 0.25, 0.50, 0.75, 0.95]

# ===========================================================================
# DRC
# ===========================================================================
cfr = json.load(open(CFR_JSON))
C_T, D_T = cfr["C_T"], cfr["D_T"]
CFR_ADJ_MED = cfr["central_cfr_adj"]          # 0.5189 at the 5 d (sd 4) confirmation->death delay

# --- priors -----------------------------------------------------------------------------
# f  : TRUE share of deaths occurring outside the designated ETC/transit network.
#      Observed cumulative share at the anchor g = 0.581 (WHO SR12 55.4% at 2 Aug carried
#      forward on the INSP daily community/CTE splits); recent week 24-30 Aug = 63.3%;
#      WHO six-week average to 16 Aug = 162 community / 98 facility = 62.3% ("approximately
#      60%"); RFI 23 Aug ">60% cumulative".  Because rho_out < rho_etc the OBSERVED share is a
#      LOWER bound on the true share, so the median sits above g.
f = prior_p(0.645, 0.555, 0.735)

# rho_etc : capture of deaths INSIDE the treatment/transit network.  Deaths are counted
#      patient by patient, bed occupancy and exits reconciled daily in every province
#      (Ituri 524/978 on 30 Aug, North Kivu 282/220 = 128.2% over-saturation, Haut-Uele,
#      Tshopo, Bas-Uele all itemised).  Residual loss: abscondments and saturation spill-over
#      into non-CTE isolation.
rho_etc = prior_p(0.955, 0.895, 0.990)

# rho_out : capture of deaths OUTSIDE the network (post-mortem swab / SDB / alert channel).
#      Routes at the anchor: direct Ituri swab-per-death-alert 23-30 Aug 312/437 = 0.714;
#      cumulative death-weighted 0.608-0.613; cumulative internal-consistency inversion
#      g=0.581, f=0.645 -> 0.729; Mongbwalu retrospective-review floor 57/102 = 0.559.
#      External benchmark (Dalziel 2018, same SDB-swab measurement): 0.27-0.68 early,
#      >=0.83 by ~6 months.  Lower tail carries never-alerted clandestine burials.
rho_out = prior_p(0.630, 0.470, 0.795)

# resid : residual national reporting loss from pillar/province non-transmission and
#      unconsolidated data (South Kivu transmitted no alert data 26 and 28 Aug; Haut-Uele none
#      25 Aug; 11 Ituri health zones no contact data 24 Aug; national alert verification
#      77.4% on 29 Aug; 329 Ituri CTE deaths still unallocated by health zone on 30 Aug;
#      INSP's standing footnote that "deaths among confirmed cases are underestimated because
#      diagnostic confirmation is late").
resid = prior_p(0.920, 0.845, 0.982)

# pre_D / pre_C : the pre-declaration block (events before 15 May 2026 never entered any
#      series).  Phylodynamic back-extrapolation from the in-repo INRB tMRCA (8 Mar 2026) and
#      doubling time (11.7 d): 2^(68/11.7) / 2^(175/11.7) ~ 0.2% of the cumulative total.
#      Pushed up by Mongbwalu's 45 unnotified community deaths for 1 Apr-14 May; pushed down
#      by the 12 Aug medRxiv back-calculation (~20-38 cases at declaration).
pre_D = prior_p(0.974, 0.940, 0.994)
pre_C = prior_p(0.979, 0.950, 0.996)

# CFR_adj : delay-adjusted CFR among ASCERTAINED confirmed cases, from the Nishiura (2009)
#      deconvolution; 0.5189 central, 0.505-0.558 across 3-10 d mean confirmation->death delay.
CFR_adj = prior_pos(CFR_ADJ_MED, 0.500, 0.565)

# c_true : TRUE eventual CFR among all symptomatic BDBV cases.
#      Benchmark: BDBV historical CFR 25%-51% (Boatemaa, Osei & Forkuo, PRISMA-ScR scoping
#      review, BMC Infect Dis, 9 Jul 2026; corroborated by US CDC MMWR 11 Jun 2026, 25%-50%).
#      Internal anchor: the best-ascertained subgroup in this outbreak - health-care workers -
#      runs at 49/170 = 28.8% crude (Africa CDC continental indicators 26-28 Aug 2026) and
#      43/114 = 37.7% resolved-case (Ituri frontline register, 5 Aug).
c_true = prior_p(0.38, 0.28, 0.50)

# --- deterministic median arithmetic (for the sensitivity table) --------------------------
def det(f_=0.645, etc=0.955, out=0.630, res=0.920, pd=0.974, pc=0.979,
        cfa=CFR_ADJ_MED, ct=0.38):
    rd = ((1 - f_) * etc + f_ * out) * res * pd
    rc = (ct / cfa) * rd * (pc / pd)
    return rc, rd


# --- Monte Carlo -------------------------------------------------------------------------
rho_D = ((1 - f) * rho_etc + f * rho_out) * resid * pre_D
rho_C = (c_true / CFR_adj) * rho_D * (pre_C / pre_D)
rho_D = np.clip(rho_D, 1e-4, 1.0)
rho_C = np.clip(rho_C, 1e-4, 1.0)

# --- external stated-detection likelihood on the CASE factor -----------------------------
# Two independent authoritative statements now bracket the same quantity:
#  (a) WHO Secretariat, second IHR (2005) Emergency Committee meeting report (meeting
#      18 Aug 2026, report transmitted 28 Aug 2026, via ReliefWeb): "Triangulation across
#      multiple methods and data sources further estimated that the true size of the epidemic
#      is 3 to 4 times larger than reflected by surveillance data" (indicators to 12 Aug 2026).
#  (b) Africa CDC's Yap Boum, AP copy carried by The Canadian Press, 21 Aug 2026: only
#      "30 to 40 percent of cases have been detected" -> factor 2.5-3.3.
# Earlier and now stale: WHO DG "more than double" (Al Jazeera 25 Jul) and "two to four times"
# (STAT/AP 22 Jul).  Carried as a split-lognormal on the factor, median 3.05, 90% [2.00, 4.75]:
# deliberately WIDER than the union of the two statements, because an official range is not a
# credible interval, both estimates predate the anchor by 1-2.5 weeks, and WHO's "size of the
# epidemic" may target infections rather than the symptomatic-case estimand used here.
EXT_MED, EXT_LO, EXT_HI = 3.10, 2.05, 4.60
factor_C = 1.0 / rho_C
logw = split_lognormal_logpdf(factor_C, EXT_MED, EXT_LO, EXT_HI)
logw -= logw.max()
w = np.exp(logw)
ess = w.sum() ** 2 / (w ** 2).sum()
w_flat = np.ones(N)

qD_unw = wq(rho_D, w_flat, QS)
qC_unw = wq(rho_C, w_flat, QS)
qD = wq(rho_D, w, QS)
qC = wq(rho_C, w, QS)

print("=== DRC ===")
print(f"anchor {ANCHOR_DRC}  C_T={C_T:.0f}  D_T={D_T:.0f}  crude CFR={D_T/C_T:.4f}  "
      f"CFR_adj={CFR_ADJ_MED:.4f}")
print(f"deterministic medians: rho_C={det()[0]:.4f} (factor {1/det()[0]:.2f})  "
      f"rho_D={det()[1]:.4f} (factor {1/det()[1]:.2f})")
print(f"MC unweighted  rho_C {qC_unw[2]:.4f}   rho_D {qD_unw[2]:.4f}")
print(f"MC posterior   rho_C {qC[2]:.4f}   rho_D {qD[2]:.4f}   (ESS {ess:,.0f} of {N:,})")
print(f"  rho_C q05,q25,q50,q75,q95 = {np.round(qC,4)}")
print(f"  rho_D q05,q25,q50,q75,q95 = {np.round(qD,4)}")
print(f"implied true CFR = CFR_adj * rho_C/rho_D = "
      f"{CFR_ADJ_MED*qC[2]/qD[2]:.4f}   (benchmark 0.25-0.51)")
print(f"implied corrected totals: cases {C_T/qC[2]:,.0f} "
      f"(90% {C_T/qC[4]:,.0f}-{C_T/qC[0]:,.0f}); deaths {D_T/qD[2]:,.0f} "
      f"(90% {D_T/qD[4]:,.0f}-{D_T/qD[0]:,.0f})")

# sensitivity (one-at-a-time on the deterministic medians)
SENS = [
    ("BASE", {}),
    ("c_true 0.28 (benchmark floor)", dict(ct=0.28)),
    ("c_true 0.50 (benchmark ceiling)", dict(ct=0.50)),
    ("CFR_adj 0.5054 (3 d delay)", dict(cfa=0.5054)),
    ("CFR_adj 0.5579 (10 d delay)", dict(cfa=0.5579)),
    ("f 0.555 (outside-network share low)", dict(f_=0.555)),
    ("f 0.735 (outside-network share high)", dict(f_=0.735)),
    ("rho_out 0.470 (swab floor)", dict(out=0.470)),
    ("rho_out 0.795 (all alerts swabbed)", dict(out=0.795)),
    ("no pre-declaration block", dict(pd=1.0, pc=1.0)),
    ("resid = 1 (no residual reporting loss)", dict(res=1.0)),
]
print("\n  sensitivity (deterministic medians)")
for name, kw in SENS:
    rc, rd = det(**kw)
    print(f"   {name:<42} rho_C {rc:.3f} (x{1/rc:.2f})   rho_D {rd:.3f} (x{1/rd:.2f})")
print(f"   {'external likelihood dropped (MC medians)':<42} "
      f"rho_C {qC_unw[2]:.3f} (x{1/qC_unw[2]:.2f})   rho_D {qD_unw[2]:.3f} (x{1/qD_unw[2]:.2f})")

# ===========================================================================
# UGANDA  (closed chain; terminal cumulative ascertainment)
# ===========================================================================
UG_C, UG_D = 20.0, 2.0

# p_prob : probability that WHO's 1 probable case / 1 probable death is a true BDBV
#   case-and-death.  WHO has carried Uganda at 20 confirmed + 1 probable case and
#   2 confirmed + 1 probable death (21 cases, 3 deaths, CFR 14.3%) in every weekly report
#   from 30 May through SR 12 (data to 2 Aug 2026), while the MoH dashboard and Africa CDC
#   report only the confirmed 20/2.  The repo records that all suspected cases in Uganda were
#   reclassified after investigation, so only confirmed and probable are reported - which
#   argues the probable survived investigation.  One event is 1/3 of a 3-death total but only
#   1/21 of a 21-case total.
#   p_prob enters as the EXPECTED number of true BDBV case-and-death events among the single
#   probable, i.e. classification uncertainty is averaged into the count rather than sampled as
#   a hard 0/1.  The strict Bernoulli alternative is reported as a sensitivity below; it is
#   bimodal and pushes the upper tail of rho_D to ~0.97, which over-states how well a 2-death
#   total can be pinned down.
p_prob = prior_p(0.70, 0.30, 0.96)

# U_C : symptomatic BDBV infections in Uganda never captured by ANY channel.
#   Against a large U_C: 831/836 contacts completed 21-day follow-up with 0 remaining;
#   594/604 alerts verified (98.3%); 3,525 persons tested for 20 confirmed = 0.57% cumulative
#   positivity (against 18-21% in Ituri); 4 operational labs incl. mobile labs at Bwera and
#   Arua; >40 contacts listed per patient (Kaseya, 7 Aug) against ~13-14 in DRC; and the
#   outbreak has now been formally closed twice - MoH 28 Jul, WHO 25 Aug after 42 clear days
#   (ECDC CDTR week 35) - with 70 days since the last confirmed case and no re-introduction.
#   For a non-zero U_C: 7 points of entry carried 4,357 passengers/day into Uganda pre-closure
#   against 2,105 inbound travellers logged cumulatively; documented non-compliance with the
#   border-market closure; case 2 was treated for suspected malaria before recognition;
#   modelled syndromic screening lets ~73% of infected travellers through; the last case was a
#   truck driver on the DRC-Uganda corridor; and DRC transmission now reaches Mutwanga on the
#   Mpondwe corridor.
U_C = prior_pos(2.30, 0.28, 7.20)

# cfr_u : CFR among the never-captured pool - enriched in survivors by construction, because
#   nationwide enhanced mortality surveillance with swabbing of non-trauma deaths ran
#   throughout (456 non-trauma deaths / 212 sampled = 46% by 7 Jun, continuing to 26 Jul), so
#   a death in an otherwise-undetected case had roughly a coin-flip chance of being swabbed.
cfr_u = prior_p(0.15, 0.04, 0.35)

T_C = UG_C + p_prob + U_C
T_D = UG_D + p_prob + U_C * cfr_u
rho_C_u = np.clip(UG_C / T_C, 1e-4, 1.0)
rho_D_u = np.clip(UG_D / T_D, 1e-4, 1.0)
qCu = wq(rho_C_u, w_flat, QS)
qDu = wq(rho_D_u, w_flat, QS)

print("\n=== Uganda ===")
print(f"anchor {ANCHOR_UGA}  C={UG_C:.0f}  D={UG_D:.0f}")
print(f"  rho_C q05,q25,q50,q75,q95 = {np.round(qCu,4)}  (factor {1/qCu[2]:.2f})")
print(f"  rho_D q05,q25,q50,q75,q95 = {np.round(qDu,4)}  (factor {1/qDu[2]:.2f})")
print(f"implied true totals: {UG_C/qCu[2]:.1f} cases, {UG_D/qDu[2]:.1f} deaths; "
      f"implied true CFR {(UG_D/qDu[2])/(UG_C/qCu[2]):.3f} "
      f"(reported 0.100; WHO incl. probable 0.143)")
for pp in (0.30, 0.70, 0.96):
    tc = UG_C + pp + 2.30
    td = UG_D + pp + 2.30 * 0.15
    print(f"   p_prob {pp:.2f}: rho_C {UG_C/tc:.3f} (x{tc/UG_C:.2f})  "
          f"rho_D {UG_D/td:.3f} (x{td/UG_D:.2f})")
# sensitivity: strict Bernoulli treatment of the single probable event
pb = (rng.random(N) < prior_p(0.70, 0.30, 0.96)).astype(float)
rD_b = np.clip(UG_D / (UG_D + pb + U_C * cfr_u), 1e-4, 1.0)
rC_b = np.clip(UG_C / (UG_C + pb + U_C), 1e-4, 1.0)
print(f"   Bernoulli p_prob variant: rho_D q05,q50,q95 = "
      f"{np.round(wq(rD_b, w_flat, [0.05,0.5,0.95]),3)}; rho_C q05,q50,q95 = "
      f"{np.round(wq(rC_b, w_flat, [0.05,0.5,0.95]),3)}")

# ===========================================================================
# CSV
# ===========================================================================
# reporting_rate is rounded FIRST and the two transforms derived from the rounded values, so
# the three quantities are exactly coherent per (country, metric).  The tails flip: the upper
# tail of reporting_rate is the LOWER tail of underreporting_rate / underreporting_factor.
def rows(country, anchor, metric, q):
    q05, q25, q50, q75, q95 = [round(v, 3) for v in q]
    # column order must match the header: forecast_date,anchor_date,country,metric,quantity,...
    out = [
        (anchor, country, metric, "reporting_rate",
         f"{q50:.3f}", f"{q25:.3f}", f"{q75:.3f}", f"{q05:.3f}", f"{q95:.3f}"),
        (anchor, country, metric, "underreporting_rate",
         f"{1-q50:.3f}", f"{1-q75:.3f}", f"{1-q25:.3f}", f"{1-q95:.3f}", f"{1-q05:.3f}"),
        (anchor, country, metric, "underreporting_factor",
         f"{1/q50:.2f}", f"{1/q75:.2f}", f"{1/q25:.2f}", f"{1/q95:.2f}", f"{1/q05:.2f}"),
    ]
    return out


all_rows = []
all_rows += rows("DRC", ANCHOR_DRC, "cases", qC)
all_rows += rows("DRC", ANCHOR_DRC, "deaths", qD)
all_rows += rows("Uganda", ANCHOR_UGA, "cases", qCu)
all_rows += rows("Uganda", ANCHOR_UGA, "deaths", qDu)

os.makedirs(os.path.dirname(CSV_OUT), exist_ok=True)
with open(CSV_OUT, "w") as fh:
    fh.write("forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90\n")
    for r in all_rows:
        fh.write(FORECAST_DATE + "," + ",".join(r) + "\n")
print(f"\nwrote {CSV_OUT}  ({len(all_rows)} rows)")
