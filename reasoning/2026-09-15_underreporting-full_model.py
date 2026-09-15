#!/usr/bin/env python3
"""
2026-09-15 present-state underreporting nowcast, 2026 Bundibugyo virus disease outbreak.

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
  component accounting (the CFR route is uninformative at n = 20; 2/20 has an exact binomial
  95% CI of 1.2%-31.7%, which spans the whole BDBV benchmark):
  T_C = 20 + p_prob + U_C ; T_D = 2 + p_prob + U_C*cfr_u ; rho_C = 20/T_C ; rho_D = 2/T_D

Priors are elicited as (median, 5th, 95th) and sampled as a two-piece ("split") normal on the
logit (bounded) or log (positive) scale, so the median and BOTH stated bounds are reproduced.
Every outbreak figure traces to an in-repo file; every method/benchmark brought from the web
is cited in reasoning/2026-09-15_underreporting-full.md.
"""
import json
import os

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CFR_JSON = os.path.join(REPO, "reasoning", "2026-09-15_underreporting-full_cfr.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-09-15_full.csv")

FORECAST_DATE = "2026-09-15"
ANCHOR_DRC = "2026-09-12"     # INSP SitRep N.121 (7,200 confirmed cases / 3,475 confirmed deaths)
ANCHOR_UGA = "2026-09-06"     # WHO external situation report 17, data as of 6 Sep 2026 (20 / 2)
N = 800_000
rng = np.random.default_rng(20260915)

Z95 = 1.6448536269514722


def _split_normal(med, lo, hi, n, rng):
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
    return expit(_split_normal(logit(med), logit(lo), logit(hi), n, rng))


def prior_pos(med, lo, hi, n=N):
    return np.exp(_split_normal(np.log(med), np.log(lo), np.log(hi), n, rng))


def split_lognormal_logpdf(x, med, lo, hi):
    m, a, b = np.log(med), np.log(lo), np.log(hi)
    s_lo, s_hi = (m - a) / Z95, (b - m) / Z95
    y = np.log(np.maximum(x, 1e-12))
    s = np.where(y < m, s_lo, s_hi)
    return -0.5 * ((y - m) / s) ** 2 - np.log(s) - y


def wq(x, w, qs):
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
CFR_ADJ_MED = cfr["central_cfr_adj"]           # 0.5165 at the 5 d (sd 4) confirmation->death delay

# --- priors -----------------------------------------------------------------------------
# f : TRUE share of deaths occurring OUTSIDE the designated ETC/transit network.
#   Observed CUMULATIVE share at the anchor g = 0.6014: last run's 0.5937 at 3,175 deaths carried
#   forward on INSP's published daily community / intra-CTE splits for 7-12 Sep (170 community of
#   249 deaths = 68.3%), with the 51 deaths of 6 Sep - the one anchor-week day with no published
#   split - assigned the same 68.3%.  ANCHOR-WEEK observed share 68.3%, DOWN from 171/225 = 76.0%
#   (31 Aug-5 Sep) but above 63.3% (24-30 Aug) and 56.6% (17-23 Aug).  US CDC MMWR (10 Sep 2026,
#   indicators as of 21 Aug) gives 59% of confirmed deaths outside treatment units.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share, so the
#   median sits above g.  Counter-mechanism NEW this week: 49% of North Kivu's hospitalised
#   patients were cared for OUTSIDE Ebola treatment centres on 11 and 12 Sep (occupancy 139.0%
#   and 150.0%), and INSP classes any death outside a CTE as a "community" death - so part of the
#   rising observed share is deaths of KNOWN, admitted patients in non-standard structures, which
#   are counted, not missed.  Net: a small rise, tracking cumulative g.
f = prior_p(0.670, 0.585, 0.755)

# rho_etc : capture of deaths INSIDE the treatment/transit network.  Deaths counted patient by
#   patient; bed occupancy, admissions and exits reconciled daily (12 Sep: 923 patients
#   nationally; Ituri 476/1,015 = 46.9%; North Kivu 342/220 = 150.0% OVER capacity with no bed
#   at all at Butembo or Katwa; Haut-Uele 69/134; Tshopo 12/31; South Kivu 17/25; Bas-Uele 7).
#   Residual loss: abscondments (Masereka 8-9 Sep, a Tshopo confirmed case still at home on
#   10-11 Sep, one Bas-Uele exit on 12 Sep).  Note the mechanism: North Kivu's over-saturation
#   RAISES f, it does not lower rho_etc.
rho_etc = prior_p(0.955, 0.893, 0.990)

# rho_out : capture of deaths OUTSIDE the network (death-alert / post-mortem swab / SDB channel).
#   Five routes at this anchor:
#     (a) direct, Ituri swabs per death alert, 7-12 Sep: 67/92, 51/75, 65/96, 54/95, 56/82,
#         63/92 -> pooled 356/532 = 0.669 (UP from 338/577 = 0.586 on 31 Aug-5 Sep); SDB
#         completion 429/532 = 0.806 (up from 0.714);
#     (a') direct, North Kivu, 7-12 Sep: 51/51, 42/42, 40/40, 51/54, 44/48, 59/61 ->
#         287/296 = 0.970 (denominators include large day-to-day carry-overs);
#     (a'') two-province pooled 643/828 = 0.777;
#     (b) cumulative death-weighted across regimes: 0.2875*0.54 + 0.3816*0.63 + 0.1799*0.67
#         + 0.0647*0.586 + 0.0863*0.72 = 0.616;
#     (c) cumulative internal-consistency inversion, rho_out/rho_etc = [g/(1-g)]*[(1-f)/f]
#         = 1.5088*0.4925 = 0.743 -> rho_out = 0.710;
#     (d) floor - Mongbwalu retrospective record review, 57 notified of 102 true deaths = 0.559.
#   All the (a) ratios have ALL-CAUSE DEATH ALERTS in the denominator, so they bound capture
#   GIVEN AN ALERT.  Two in-repo measurements of the never-alerted stage pull the median well
#   below them: US CDC MMWR (10 Sep, as of 21 Aug) records that only 49% of affected health zones
#   had at least one safe burial team and that laboratory testing was completed for 72% of
#   validated alerts (target >90%); and INSP records North Kivu notifying only 1,217 of 2,250
#   expected community alerts over 8-12 Sep (54.1%).  External benchmark on the SAME measurement
#   (Dalziel et al. 2018, 6,491 SDB records, Sierra Leone): 0.27-0.68 early, >=0.83 by ~6 months.
rho_out = prior_p(0.625, 0.470, 0.785)

# resid : residual national reporting loss from pillar/province non-transmission and
#   unconsolidated data.  Anchor week: national alert verification 82.2%, 64.9%, 85.8%, 81.9%,
#   86.2%, 91.1% on 7-12 Sep -> pooled 9,600/11,744 = 81.7% (against ~89% last week, with 8 Sep
#   the worst single day of the outbreak); the newly affected SEVENTH province, Sud Ubangi,
#   transmits NO alert indicators at all (10-12 Sep); South Kivu is absent from the alert table
#   on 10 Sep and from the contact breakdown on 7-10 Sep; Buta's health-facility closure has
#   interrupted priority activities in Bas-Uele; Haut-Uele's contact follow-up fell to 70.7% on
#   12 Sep explicitly "caused by low completeness" and its providers have been unpaid for more
#   than two months; North Kivu's community-engagement actors have been unpaid for more than
#   three months; INSP's own 12 Sep report is internally inconsistent (cover page 88.0% vs
#   surveillance section 91.3% contact follow-up); INSP's standing footnote since 25 May that
#   "deaths among confirmed cases are underestimated because diagnostic confirmation is late".
resid = prior_p(0.910, 0.830, 0.976)

# pre_D / pre_C : the pre-declaration block (events before 15 May 2026 that never entered any
#   series).  Phylodynamic back-extrapolation from the in-repo INRB tMRCA (8 Mar 2026) and
#   doubling time (11.7 d): tMRCA->declaration 68 d = 5.81 doublings, tMRCA->anchor 188 d =
#   16.07 doublings, so 2^-10.26 ~ 0.08% of the cumulative total.  Pushed UP by Mongbwalu's 45
#   unnotified community deaths for 1 Apr-14 May (against 4 confirmed deaths nationally on
#   14 May); pushed DOWN by the 12 Aug medRxiv back-calculation (~20-38 cases at declaration).
#   Net a few per cent, larger for deaths than for cases; both shrink mechanically each week.
pre_D = prior_p(0.976, 0.944, 0.994)
pre_C = prior_p(0.981, 0.954, 0.996)

# CFR_adj : delay-adjusted CFR among ASCERTAINED confirmed cases, Nishiura (2009) deconvolution
#   as implemented in Epiverse-TRACE `cfr`; 0.5165 central, 0.5040-0.5498 across a 3-10 d mean
#   confirmation->death delay.
CFR_adj = prior_pos(CFR_ADJ_MED, 0.498, 0.562)

# c_true : TRUE eventual CFR among all symptomatic BDBV cases.
#   Benchmark: BDBV historical CFR 25%-51% (Boatemaa, Osei & Forkuo, PRISMA-ScR scoping review
#   of 100 studies, BMC Infect Dis, 9 Jul 2026; corroborated by US CDC MMWR 11 Jun 2026 at
#   25%-50%, and by US CDC MMWR 10 Sep 2026 quoting 32%-55% for previous BDBV outbreaks) --
#   recorded in data/web_research/flexible_summary.json idx 24 and 191.
#   Internal anchor REFRESHED this run: the best-ascertained subgroup in this outbreak -
#   health-care workers - runs at 47/167 = 28.1% crude on WHO's consolidated data as of
#   6 SEPTEMBER 2026 (context_summary.json idx 1), against 49/170 = 28.8% on Africa CDC's
#   26-28 Aug indicators and 43/114 = 37.7% resolved-case on the Ituri frontline register
#   (5 Aug).  A medRxiv preprint (8 Sep) puts the health-worker/other risk ratio at 0.65
#   (95% CI 0.51-0.84) nationally on 30 Jul and attributes it to earlier recognition and care
#   access rather than lower severity - i.e. the HCW figure is a LOWER bound on the population
#   true CFR.
c_true = prior_p(0.38, 0.28, 0.50)

BASE = dict(f_=0.670, etc=0.955, out=0.625, res=0.910, pd=0.976, pc=0.981,
            cfa=CFR_ADJ_MED, ct=0.38)


def det(**kw):
    p = dict(BASE)
    p.update(kw)
    rd = ((1 - p["f_"]) * p["etc"] + p["f_"] * p["out"]) * p["res"] * p["pd"]
    rc = (p["ct"] / p["cfa"]) * rd * (p["pc"] / p["pd"])
    return rc, rd


rho_D = ((1 - f) * rho_etc + f * rho_out) * resid * pre_D
rho_C = (c_true / CFR_adj) * rho_D * (pre_C / pre_D)
rho_D = np.clip(rho_D, 1e-4, 1.0)
rho_C = np.clip(rho_C, 1e-4, 1.0)

# --- external stated-detection likelihood on the CASE factor -----------------------------
# Three statements, unchanged since 2 September and now ageing:
#  (a) WHO Secretariat, second IHR (2005) Emergency Committee meeting report (meeting 18 Aug
#      2026, transmitted 28 Aug 2026; indicators to 12 Aug): "Triangulation across multiple
#      methods and data sources further estimated that the true size of the epidemic is 3 to 4
#      times larger than reflected by surveillance data."
#  (b) Africa CDC, AP copy carried by ABC News, 2 Sep 2026: "the true number of cases may be
#      three times the recorded figure".
#  (c) Africa CDC's Yap Boum, AP via The Canadian Press, 21 Aug 2026: 30-40% of cases detected
#      -> factor 2.5-3.3.
# No newer multiplier entered the repo this week; WHO's rests on indicators now 31 days before
# the anchor.  Carried as a split-lognormal on the factor, median 3.05, 90% [2.00, 4.60] --
# a whisker WIDER than last week's [2.05, 4.50] purely for that ageing, and wider than the union
# of the statements because none publishes a method, denominator or credible interval and
# "size of the epidemic" may target infections rather than the symptomatic-case estimand.
EXT_MED, EXT_LO, EXT_HI = 3.05, 2.00, 4.60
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
print(f"MC unweighted  rho_C {qC_unw[2]:.4f} (x{1/qC_unw[2]:.2f})   "
      f"rho_D {qD_unw[2]:.4f} (x{1/qD_unw[2]:.2f})")
print(f"MC posterior   rho_C {qC[2]:.4f}   rho_D {qD[2]:.4f}   (ESS {ess:,.0f} of {N:,})")
print(f"  rho_C q05,q25,q50,q75,q95 = {np.round(qC,4)}")
print(f"  rho_D q05,q25,q50,q75,q95 = {np.round(qD,4)}")
print(f"implied true CFR = CFR_adj * rho_C/rho_D = {CFR_ADJ_MED*qC[2]/qD[2]:.4f} "
      f"(BDBV benchmark 0.25-0.51)")
print(f"implied corrected totals: cases {C_T/qC[2]:,.0f} "
      f"(90% {C_T/qC[4]:,.0f}-{C_T/qC[0]:,.0f}); deaths {D_T/qD[2]:,.0f} "
      f"(90% {D_T/qD[4]:,.0f}-{D_T/qD[0]:,.0f})")
need = qD[2] / (BASE["res"] * BASE["pd"])
print(f"closure: posterior rho_D implies (1-f)rho_etc + f rho_out = {need:.4f}; "
      f"at f={BASE['f_']}, rho_etc={BASE['etc']} -> "
      f"rho_out = {(need - (1-BASE['f_'])*BASE['etc'])/BASE['f_']:.4f}")

SENS = [
    ("BASE", {}),
    ("c_true 0.28 (benchmark floor / HCW crude)", dict(ct=0.28)),
    ("c_true 0.50 (benchmark ceiling)", dict(ct=0.50)),
    ("CFR_adj 0.5040 (3 d delay)", dict(cfa=0.5040)),
    ("CFR_adj 0.5498 (10 d delay)", dict(cfa=0.5498)),
    ("f 0.585 (outside-network share low)", dict(f_=0.585)),
    ("f 0.755 (outside-network share high)", dict(f_=0.755)),
    ("rho_out 0.470 (swab floor)", dict(out=0.470)),
    ("rho_out 0.785 (two-province pooled swab/alert)", dict(out=0.785)),
    ("rho_out 0.669 (measured Ituri swab/alert)", dict(out=0.669)),
    ("rho_out 0.616 (cumulative death-weighted)", dict(out=0.616)),
    ("no pre-declaration block", dict(pd=1.0, pc=1.0)),
    ("resid = 1 (no residual reporting loss)", dict(res=1.0)),
]
print("\n  sensitivity (deterministic medians)")
for name, kw in SENS:
    rc, rd = det(**kw)
    print(f"   {name:<48} rho_C {rc:.3f} (x{1/rc:.2f})   rho_D {rd:.3f} (x{1/rd:.2f})")
print(f"   {'external likelihood dropped (MC medians)':<48} "
      f"rho_C {qC_unw[2]:.3f} (x{1/qC_unw[2]:.2f})   rho_D {qD_unw[2]:.3f} (x{1/qD_unw[2]:.2f})")

# ===========================================================================
# UGANDA  (closed chain; terminal cumulative ascertainment)
# ===========================================================================
UG_C, UG_D = 20.0, 2.0

# p_prob : expected number of true BDBV case-AND-death events among WHO's 1 probable case /
#   1 probable death.  WHO has carried Uganda at 20 confirmed + 1 probable case and 2 confirmed
#   + 1 probable death (21 cases, 3 deaths, CFR 14.3%) in every weekly report from 30 May
#   through SR 17 (data as of 6 Sep 2026), while the MoH dashboard and Africa CDC report only
#   the confirmed 20/2.  All Ugandan suspected cases were reclassified after investigation, so
#   only confirmed and probable are reported - which argues the probable survived investigation.
#   One event is 1/3 of a 3-death total but only 1/21 of a 21-case total.  US CDC MMWR of
#   10 Sep 2026 independently describes the Ugandan series as 21 cases (20 confirmed, one
#   probable), corroborating that the probable is retained after clinical review.
p_prob = prior_p(0.70, 0.30, 0.96)

# U_C : symptomatic BDBV infections in Uganda never captured by ANY channel.
#   Against a large U_C: 831/836 contacts completed 21-day follow-up with 0 remaining;
#   594/604 alerts verified (98.3%); 3,525 persons tested for 20 confirmed = 0.57% cumulative
#   positivity (against 14-24% in Ituri / North Kivu at this anchor); 4 operational labs incl.
#   mobile labs at Bwera and Arua; >40 contacts listed per patient (Kaseya, 7 Aug) against
#   ~16 in DRC; the outbreak has been closed twice (MoH 28 Jul, WHO 25 Aug after 42 clear days)
#   and WHO SR 17 with data as of 6 Sep lists the status as ENDED with no new confirmed case or
#   death in the last seven days - 83 days since the last confirmed case (21 Jun), 58 since the
#   last discharge (16 Jul), 49 since the national declaration and 22 since WHO's, with no
#   re-introduction detected anywhere in Uganda.
#   For a non-zero U_C: 7 points of entry carried 4,357 passengers/day into Uganda pre-closure
#   against only 2,105 inbound travellers logged cumulatively; documented non-compliance with
#   the border-market closure; case 2 was treated for suspected malaria before recognition;
#   modelled syndromic screening lets ~73% of infected travellers through; the last case was a
#   truck driver on the DRC-Uganda corridor; and NEW this week, the case that took the outbreak
#   to DRC's seventh province travelled South Kivu -> Rwanda -> UGANDA -> Ituri -> Kisangani ->
#   Lisala -> Sud Ubangi without being intercepted at any screening point (Actualite.cd 14 Sep).
U_C = prior_pos(2.15, 0.25, 6.80)

# cfr_u : CFR among the never-captured pool.  Enriched in survivors by construction, because
#   nationwide enhanced mortality surveillance with swabbing of non-trauma deaths ran throughout
#   (456 non-trauma deaths / 212 sampled = 46% by 7 Jun, continuing to 26 Jul), so a death in an
#   otherwise-undetected case had roughly a coin-flip chance of being swabbed and confirmed.
#   RAISED from 0.15 to 0.18 this run on new evidence: US CDC MMWR of 10 Sep 2026 reports that
#   18 of Uganda's 20 confirmed patients (90%) survived, with both deaths among patients with
#   DELAYED RECOGNITION, and contrasts Uganda's 10% confirmed CFR with 32-55% in previous BDBV
#   outbreaks - i.e. the low Ugandan CFR is an artefact of early recognition and Mulago ETU care
#   that an undetected community case would not have received.
cfr_u = prior_p(0.18, 0.05, 0.40)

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
    tc = UG_C + pp + 2.15
    td = UG_D + pp + 2.15 * 0.18
    print(f"   p_prob {pp:.2f}: rho_C {UG_C/tc:.3f} (x{tc/UG_C:.2f})  "
          f"rho_D {UG_D/td:.3f} (x{td/UG_D:.2f})")
for uu in (0.25, 2.15, 6.80):
    tc = UG_C + 0.70 + uu
    td = UG_D + 0.70 + uu * 0.18
    print(f"   U_C {uu:.2f}:    rho_C {UG_C/tc:.3f} (x{tc/UG_C:.2f})  "
          f"rho_D {UG_D/td:.3f} (x{td/UG_D:.2f})")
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
    return [
        (anchor, country, metric, "reporting_rate",
         f"{q50:.3f}", f"{q25:.3f}", f"{q75:.3f}", f"{q05:.3f}", f"{q95:.3f}"),
        (anchor, country, metric, "underreporting_rate",
         f"{1-q50:.3f}", f"{1-q75:.3f}", f"{1-q25:.3f}", f"{1-q95:.3f}", f"{1-q05:.3f}"),
        (anchor, country, metric, "underreporting_factor",
         f"{1/q50:.2f}", f"{1/q75:.2f}", f"{1/q25:.2f}", f"{1/q95:.2f}", f"{1/q05:.2f}"),
    ]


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
