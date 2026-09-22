#!/usr/bin/env python3
"""
2026-09-22 present-state underreporting nowcast, 2026 Bundibugyo virus disease outbreak.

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
is cited in reasoning/2026-09-22_underreporting-full.md.
"""
import json
import os

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CFR_JSON = os.path.join(REPO, "reasoning", "2026-09-22_underreporting-full_cfr.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-09-22_full.csv")

FORECAST_DATE = "2026-09-22"
ANCHOR_DRC = "2026-09-18"     # INSP SitRep N.127 (7,614 confirmed cases / 3,676 confirmed deaths)
ANCHOR_UGA = "2026-09-06"     # WHO external situation report 17, data as of 6 Sep 2026 (20 / 2)
N = 800_000
rng = np.random.default_rng(20260922)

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
CFR_ADJ_MED = cfr["central_cfr_adj"]     # 0.5098 at the 5 d (sd 4) confirmation->death delay

# --- priors -----------------------------------------------------------------------------
# f : TRUE share of deaths occurring OUTSIDE the designated ETC/transit network.
#   Observed CUMULATIVE share at the anchor g = 0.6022: last run's 0.6014 at 3,475 deaths
#   carried forward on INSP's published daily community / intra-CTE splits for 13-18 Sep
#   (124 community of 201 deaths).  ANCHOR-WEEK observed share 61.7%, DOWN sharply from 68.3%
#   (7-12 Sep) and 76.0% (31 Aug-5 Sep).  WHO SR 18 (7-13 Sep) independently records community
#   deaths 207 -> 193 (-6.8%) and treatment-facility deaths 69 -> 91 (+31.9%), the community
#   share falling 75.0% -> 68.0%.  Africa CDC's Emergency Consultative Group (16 Sep) states
#   community deaths "remain around 60% of reported deaths" - i.e. the cumulative g.
#   US CDC MMWR (10 Sep, indicators as of 21 Aug) gives 59% of confirmed deaths outside
#   treatment units against a target of 0%.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share, so the
#   median sits above g.  Counter-mechanism, easing but still material: 42.9% of North Kivu's
#   hospitalised patients were cared for OUTSIDE Ebola treatment centres on 18 Sep (49% on
#   11-12 Sep), and any death outside a CTE scores as a "community" death although these are
#   deaths of KNOWN, admitted patients - counted, not missed.
f = prior_p(0.665, 0.580, 0.750)

# rho_etc : capture of deaths INSIDE the treatment/transit network.  Deaths counted patient by
#   patient; bed occupancy, admissions and exits reconciled daily (18 Sep: Ituri 434/1,015 =
#   42.8%; North Kivu 224/228 = 98.2% - much improved on 150.0% a week earlier but with no bed
#   at all at Butembo or Katwa; Haut-Uele 63/138; Tshopo 10/31; Bas-Uele 10 in isolation with
#   no treatment or transit centre at all).  Residual loss: continuing abscondments (Tshopo,
#   Bas-Uele).  Note the mechanism: over-saturation RAISES f, it does not lower rho_etc.
rho_etc = prior_p(0.955, 0.895, 0.990)

# rho_out : capture of deaths OUTSIDE the network (death-alert / post-mortem swab / SDB channel).
#   Routes at this anchor:
#     (a) direct, Ituri swabs per death alert, the four anchor-week days with denominators
#         (13, 14, 15, 18 Sep): 54/68, 54/79, 61/83, 69/104 -> 238/334 = 0.713 (0.694 if the
#         13 Sep SDB denominator of 77 is used instead of its 68 alerts).  UP from 356/532 =
#         0.669 the week before.  16 and 17 Sep publish only risk-communication figures.
#     (a') direct, North Kivu, 13/15/16/17 Sep: 51/56, 58/58, 56/56, 60/61 -> 225/231 = 0.974
#         (18 Sep: 42/44 = 0.955).  Denominators include day-to-day carry-overs.
#     (a'') two-province pooled 463/565 = 0.819 (0.777 last week);
#     (b) cumulative death-weighted across regimes on 3,676 deaths:
#         0.2718*0.54 + 0.3607*0.63 + 0.1700*0.67 + 0.0612*0.586 + 0.0816*0.72 + 0.0547*0.75
#         = 0.624 (0.616 last week);
#     (c) cumulative internal-consistency inversion, rho_out/rho_etc = [g/(1-g)]*[(1-f)/f]
#         = 1.5138*0.5038 = 0.7626 -> rho_out = 0.728;
#     (d) floor - Mongbwalu retrospective record review, 57 notified of 102 true deaths = 0.559.
#   All the (a) ratios have ALL-CAUSE DEATH ALERTS in the denominator, so they bound capture
#   GIVEN AN ALERT.  The never-alerted stage is unchanged: INSP records North Kivu notifying
#   1,464 of 2,700 expected community alerts over 13-18 Sep (54.2%, against 54.1% the week
#   before), and US CDC MMWR (10 Sep, as of 21 Aug) records only 49% of affected health zones
#   with at least one safe burial team and laboratory testing completed for 72% of validated
#   alerts (target >90%).  External benchmark on the SAME measurement (Dalziel et al. 2018,
#   6,491 SDB records, Sierra Leone): 0.27-0.68 early, >=0.83 by ~6 months.
rho_out = prior_p(0.635, 0.480, 0.790)

# resid : residual national reporting loss from pillar/province non-transmission and
#   unconsolidated data.  Anchor week: national alert verification 89.9%, 77.5%, 75.8%, 86.5%,
#   88.9%, 78.1% on 13-18 Sep -> pooled 11,173/13,470 = 82.9%, a shade above last week's 81.7%
#   and exactly WHO's own 82.9% for 7-13 Sep (down from 89.4%).  Against that improvement:
#   WHO SR 18 records investigation of validated suspected cases falling below 100% for the
#   first time (2,720/2,845 = 95.6%) and isolation/transfer within 24 h falling 53.2% -> 50.4%;
#   the alert series itself became unstable (2,819 alerts with 1,329 validated suspects on
#   17 Sep against 1,852 alerts with 360 on 18 Sep - Ituri's validated suspects moving 1,058 ->
#   232 in one day, which INSP's own reporting flags); Sud Ubangi transmitted no alert data on
#   14, 16 and 19 Sep; Bas-Uele's large alert stream converts into zero referrals and INSP lists
#   "weak upward reporting of community alerts" among its challenges; the national contact
#   denominator swings 35,158 -> 32,094 -> 29,873 -> 31,902 -> 30,541 while each report calls
#   the rate stable; INSP's standing footnote since 25 May that "deaths among confirmed cases
#   are underestimated because diagnostic confirmation is late".
resid = prior_p(0.912, 0.833, 0.977)

# pre_D / pre_C : the pre-declaration block (events before 15 May 2026 that never entered any
#   series).  Phylodynamic back-extrapolation from the in-repo INRB tMRCA (8 Mar 2026) and
#   doubling time (11.7 d): tMRCA->declaration 68 d = 5.81 doublings, tMRCA->anchor 194 d =
#   16.58 doublings, so 2^-10.77 ~ 0.06% of the cumulative total.  Pushed UP by Mongbwalu's 45
#   unnotified community deaths for 1 Apr-14 May (against 4 confirmed deaths nationally on
#   14 May); pushed DOWN by the 12 Aug medRxiv back-calculation (~20-38 cases at declaration).
#   Net a few per cent, larger for deaths than for cases; both shrink mechanically each week.
pre_D = prior_p(0.977, 0.946, 0.994)
pre_C = prior_p(0.982, 0.956, 0.996)

# CFR_adj : delay-adjusted CFR among ASCERTAINED confirmed cases, Nishiura (2009) deconvolution
#   as implemented in Epiverse-TRACE `cfr`; 0.5098 central, 0.4992-0.5398 across a 3-10 d mean
#   confirmation->death delay.
CFR_adj = prior_pos(CFR_ADJ_MED, 0.491, 0.555)

# c_true : TRUE eventual CFR among all symptomatic BDBV cases.  LOWERED 0.380 -> 0.365 this run
#   on two benchmark refreshes, both in repo and both re-verified against source:
#    * NEW: de Padua B, Akhmetzhanov AR, "Estimated transmissibility and case fatality rate of
#      Bundibugyo virus, Uganda, 2007", Emerg Infect Dis 2026;32(10), early release 16 Sep 2026
#      (flexible_summary.json idx 217) - the only BDBV benchmark that is itself
#      UNDER-ASCERTAINMENT-ADJUSTED, which is exactly this estimand: 31.4% (95% CrI 21.8-42.8)
#      pre-intervention and 25.1% (16.3-34.6) post-intervention, with case under-ascertainment
#      ~15% (2.7-31.7%).
#    * Pooled historical BDBV CFR 32.8% (95% CI 25.8-40.2), recorded in repo via the
#      EClinicalMedicine BDBV evidence map of 3 Sep 2026 (flexible_summary.json idx 192); the
#      PMC record fetched for it carries the same figure from the Izudi & Bajunirwe
#      meta-analysis of 34,936 Ebola cases (J Infect Public Health 2024;17(1):25-34).
#   Wider historical ranges retained for the tails: 25-51% (Boatemaa et al., BMC Infect Dis,
#   9 Jul 2026, idx 24), US CDC MMWR 25-50% (11 Jun) and 32-55% (10 Sep, idx 191).
#   Internal anchor: the best-ascertained subgroup in this outbreak - health-care workers -
#   runs at 47/167 = 28.1% crude on WHO's consolidated data as of 13 SEPTEMBER 2026
#   (context_summary.json idx 1; unchanged from 6 Sep), against 43/114 = 37.7% resolved-case on
#   the Ituri frontline register (5 Aug).  Health workers get the earliest care, so 28.1% is a
#   LOWER bound on the population true CFR; 2026 DRC's access is far worse than 2007 Uganda's,
#   which is why the median stays above the EID adjusted values.
c_true = prior_p(0.365, 0.270, 0.480)

BASE = dict(f_=0.665, etc=0.955, out=0.635, res=0.912, pd=0.977, pc=0.982,
            cfa=CFR_ADJ_MED, ct=0.365)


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
# Three statements, unchanged since 2 September and now ageing further:
#  (a) WHO Secretariat, second IHR (2005) Emergency Committee meeting report (meeting 18 Aug
#      2026, transmitted 28 Aug 2026; indicators to 12 Aug): "Triangulation across multiple
#      methods and data sources further estimated that the true size of the epidemic is 3 to 4
#      times larger than reflected by surveillance data."
#  (b) Africa CDC, AP copy carried by ABC News, 2 Sep 2026: "the true number of cases may be
#      three times the recorded figure".
#  (c) Africa CDC's Yap Boum, AP via The Canadian Press, 21 Aug 2026: 30-40% of cases detected
#      -> factor 2.5-3.3.
# No newer multiplier entered the repo this week; WHO's now rests on indicators 37 days before
# the anchor.  Carried as a split-lognormal on the factor, median 3.00, 90% [1.95, 4.65] --
# wider again than last week's [2.00, 4.60] for that ageing, and wider than the union of the
# statements because none publishes a method, denominator or credible interval and "size of the
# epidemic" may target infections rather than the symptomatic-case estimand.
EXT_MED, EXT_LO, EXT_HI = 3.00, 1.95, 4.65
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
      f"(pooled BDBV benchmark 0.258-0.402; wide historical range 0.25-0.51)")
print(f"implied corrected totals: cases {C_T/qC[2]:,.0f} "
      f"(90% {C_T/qC[4]:,.0f}-{C_T/qC[0]:,.0f}); deaths {D_T/qD[2]:,.0f} "
      f"(90% {D_T/qD[4]:,.0f}-{D_T/qD[0]:,.0f})")
need = qD[2] / (BASE["res"] * BASE["pd"])
print(f"closure: posterior rho_D implies (1-f)rho_etc + f rho_out = {need:.4f}; "
      f"at f={BASE['f_']}, rho_etc={BASE['etc']} -> "
      f"rho_out = {(need - (1-BASE['f_'])*BASE['etc'])/BASE['f_']:.4f}")

SENS = [
    ("BASE", {}),
    ("c_true 0.281 (WHO health-worker crude)", dict(ct=0.281)),
    ("c_true 0.251 (EID 2007 post-intervention adj.)", dict(ct=0.251)),
    ("c_true 0.328 (pooled BDBV meta-analysis)", dict(ct=0.328)),
    ("c_true 0.480 (upper benchmark tail)", dict(ct=0.480)),
    ("CFR_adj 0.4992 (3 d delay)", dict(cfa=0.4992)),
    ("CFR_adj 0.5398 (10 d delay)", dict(cfa=0.5398)),
    ("f 0.580 (outside-network share low)", dict(f_=0.580)),
    ("f 0.750 (outside-network share high)", dict(f_=0.750)),
    ("rho_out 0.480 (swab floor)", dict(out=0.480)),
    ("rho_out 0.819 (two-province pooled swab/alert)", dict(out=0.819)),
    ("rho_out 0.713 (measured Ituri swab/alert)", dict(out=0.713)),
    ("rho_out 0.624 (cumulative death-weighted)", dict(out=0.624)),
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
#   only confirmed and probable are reported - which argues the probable survived investigation,
#   as does the independent US CDC MMWR clinical series of 10 Sep 2026 (21 cases: 20 confirmed,
#   one probable).  One event is 1/3 of a 3-death total but only 1/21 of a 21-case total.
p_prob = prior_p(0.70, 0.30, 0.96)

# U_C : symptomatic BDBV infections in Uganda never captured by ANY channel.  Trimmed
#   2.15 -> 2.05 for one more clean week of elapsed time and no re-introduction.
#   Against a large U_C: 831/836 contacts completed 21-day follow-up with 0 remaining;
#   594/604 alerts verified (98.3%); 3,525 persons tested for 20 confirmed = 0.57% cumulative
#   positivity (against 22.4% in Ituri and 12.2% in North Kivu in the DRC anchor week); 4
#   operational labs incl. mobile labs at Bwera and Arua; >40 contacts listed per patient
#   (Kaseya, 7 Aug) against ~16-18 in DRC; the outbreak has been closed twice (MoH 28 Jul, WHO
#   25 Aug after 42 clear days); WHO SR 17 (data as of 6 Sep) lists the status as ENDED; and
#   ECDC's CDTR for week 38 (12-18 Sep) records no new exported case or medical evacuation.
#   As of the forecast date, 93 days have elapsed since the last confirmed case (21 Jun), 68
#   since the last discharge (16 Jul), 56 since the national declaration and 28 since WHO's.
#   For a non-zero U_C: 7 points of entry carried 4,357 passengers/day into Uganda pre-closure
#   against only 2,105 inbound travellers logged cumulatively; documented non-compliance with
#   the border-market closure; case 2 was treated for suspected malaria before recognition and
#   the US CDC series records bleeding in only 17% of patients; modelled syndromic screening
#   lets ~73% of infected travellers through; the last case was a truck driver on the DRC-Uganda
#   corridor; and the case that opened DRC's seventh province transited Rwanda and UGANDA in
#   July-August without being intercepted at any screening point.
#   EXTERNAL BENCHMARK (new this run, and a close analogue): the EID reanalysis of the 2007
#   Uganda BDBV outbreak estimates case under-ascertainment at ~15% (95% CrI 2.7-31.7%), i.e. a
#   reporting rate of ~0.85 (0.68-0.97) in a far weaker surveillance setting than Kampala 2026.
U_C = prior_pos(2.05, 0.25, 6.50)

# cfr_u : CFR among the never-captured pool.  Enriched in survivors by construction, because
#   nationwide enhanced mortality surveillance with swabbing of non-trauma deaths ran throughout
#   (456 non-trauma deaths / 212 sampled = 46% by 7 Jun, continuing to 26 Jul), so a death in an
#   otherwise-undetected case had roughly a coin-flip chance of being swabbed and confirmed.
#   Arithmetic with the refreshed benchmark: at a true BDBV CFR of 0.30 and a 46% post-mortem
#   swab screen, cfr_u = 0.30*0.54 / (0.30*0.54 + 0.70) = 0.188.  US CDC MMWR (10 Sep) reports
#   18 of Uganda's 20 confirmed patients (90%) survived with both deaths among patients with
#   DELAYED RECOGNITION, i.e. Uganda's 10% confirmed CFR is an artefact of early recognition and
#   Mulago ETU care that an undetected community case would not have received.
cfr_u = prior_p(0.185, 0.055, 0.40)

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
    tc = UG_C + pp + 2.05
    td = UG_D + pp + 2.05 * 0.185
    print(f"   p_prob {pp:.2f}: rho_C {UG_C/tc:.3f} (x{tc/UG_C:.2f})  "
          f"rho_D {UG_D/td:.3f} (x{td/UG_D:.2f})")
for uu in (0.25, 2.05, 6.50):
    tc = UG_C + 0.70 + uu
    td = UG_D + 0.70 + uu * 0.185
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
