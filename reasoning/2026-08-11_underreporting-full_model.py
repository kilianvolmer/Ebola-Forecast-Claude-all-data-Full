#!/usr/bin/env python3
"""
Present-state underreporting (ascertainment) nowcast for the 2026 Bundibugyo virus disease
outbreak, forecast_date 2026-08-11.

Estimand
--------
rho = reporting_rate = reported LABORATORY-CONFIRMED count at anchor_date / TRUE cumulative
number of symptomatic BDBV cases (or deaths in BDBV cases) occurring on or before that date.
This is the permanent undercount (events never captured), NOT late-reporting backfill, and NOT
a +1..+4 week forecast.

DRC route (per-metric mechanisms, tied by the severity identity)
---------------------------------------------------------------
  rho_D = [ (1-f)*rho_etc + f*rho_out ] * resid * pre_D
  rho_C = c_true / CFR_adj * rho_D * (pre_C / pre_D)          # Nishiura/Epiverse identity

  because  CFR_adj = D_rep/(C_rep * u_T) = c_true * rho_D / rho_C.

  The WHO stated 2-4x case multiplier enters as an importance-weighting likelihood on rho_C so
  that rho_C and rho_D stay JOINTLY coherent through the identity (rather than being set
  independently).

Uganda route (component accounting; the CFR route is uninformative at n=20)
--------------------------------------------------------------------------
  T_C = 20 + p_prob + U_C           rho_C = 20 / T_C
  T_D =  2 + p_prob + U_C * cfr_u   rho_D =  2 / T_D

Methods / benchmarks brought from the web (cited in the reasoning file)
----------------------------------------------------------------------
  * Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP. PLoS ONE 2009;4(8):e6852 -
    delay-adjusted CFR; as implemented in Epiverse-TRACE `cfr` (cfr_static /
    estimate_ascertainment), https://cran.r-project.org/web/packages/cfr/vignettes/cfr.html
  * Gignoux E, et al. Emerg Infect Dis 2015;21(12):2265-7 - two-source Chapman capture-recapture,
    Montserrado County, Liberia: 301 unique recorded cases -> 876 (95% CI 608-1,143), i.e. a
    2.91x undercount (CI 2.02-3.80x). https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/
  * Rothstein JD, et al. Emerg Infect Dis 2021;27(12) - unilist capture-recapture, Beni, DRC
    2018-2020: contact-tracing sensitivity 99% (0.99-0.99) for case-patients with ANY contacts
    but 49% (0.43-0.55) for case-patients with INFECTED contacts.
    https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article
  * BDBV true-CFR benchmark 25%-51%: Boatemaa, Osei & Forkuo, BMC Infect Dis, 9 Jul 2026
    (PRISMA-ScR, 100 studies), corroborated by US CDC MMWR 11 Jun 2026 (25%-50% in the 2007 and
    2012 BDBV outbreaks). Recorded in-repo at data/web_research/flexible_summary.json idx 24.

ALL outbreak figures are in-repo. See reasoning/2026-08-11_underreporting-full.md for the
source of every number below.
"""
import math, random

random.seed(20260811)
N = 800_000

# ----------------------------------------------------------------------------------------------
# helpers: lognormal specified by median and a 90% interval; beta-ish by median + 90% interval
# ----------------------------------------------------------------------------------------------
Z95 = 1.6448536269514722


# Priors are elicited as (median, 5th pct, 95th pct) and those intervals are ASYMMETRIC, so a
# single-sigma normal on the log / logit scale cannot honour all three numbers at once (averaging
# the two one-sided sigmas silently widens the tighter tail - e.g. a stated rho_etc 90% of
# [0.90, 0.993] came out as [0.865, 0.989]). A two-piece ("split") normal is used instead: sigma
# below the median and sigma above it are elicited separately, which reproduces the median and
# BOTH stated bounds exactly, at the cost of a kink in the density at the median.
def lognorm(median, lo90, hi90):
    """Split-lognormal params from median and 5th/95th percentiles."""
    mu = math.log(median)
    return mu, (mu - math.log(lo90)) / Z95, (math.log(hi90) - mu) / Z95


def draw_lognorm(p):
    mu, s_lo, s_hi = p
    u = random.gauss(0.0, 1.0)
    return math.exp(mu + u * (s_lo if u < 0.0 else s_hi))


def logitnorm(median, lo90, hi90):
    """Split-logit-normal on (0,1) from median and 5th/95th percentiles."""
    lg = lambda x: math.log(x / (1.0 - x))
    mu = lg(median)
    return mu, (mu - lg(lo90)) / Z95, (lg(hi90) - mu) / Z95


def draw_logitnorm(p):
    mu, s_lo, s_hi = p
    u = random.gauss(0.0, 1.0)
    return 1.0 / (1.0 + math.exp(-(mu + u * (s_lo if u < 0.0 else s_hi))))


def wquant(vals, weights, qs):
    """Weighted quantiles."""
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    tot = sum(weights)
    out, cum, k = [], 0.0, 0
    for q in qs:
        target = q * tot
        while k < len(order) and cum + weights[order[k]] < target:
            cum += weights[order[k]]
            k += 1
        out.append(vals[order[min(k, len(order) - 1)]])
    return out


# ==============================================================================================
# DRC
# ==============================================================================================
# --- death channel -----------------------------------------------------------------------------
# f  = TRUE share of deaths occurring OUTSIDE the designated ETC/transit network.
#      Kaseya 67% for the week to 7 Aug (Health Policy Watch); INSP national daily community
#      share among confirmed deaths pooled 1-5 Aug = 120/181 = 66.3%; Ituri 35/47 = 74.5%
#      (6 Aug, Radio Okapi); North Kivu cumulative 209/285 = 73.3%; WHO AFRO RD "about
#      two-thirds" (17 Jul). Tempered by WHO's note that ~30% of "community deaths" occur in
#      NON-designated health facilities (more capturable than a home death).
P_f = logitnorm(0.67, 0.58, 0.75)

# rho_etc = capture of deaths INSIDE the network. North Kivu tracks intra-ETC mortality
#      patient-by-patient (39% on 6-7 Aug, cumulative admissions 247); facility swab coverage
#      near-complete. Haut-Uele files no case-management table -> small residual loss.
P_etc = logitnorm(0.96, 0.90, 0.993)

# rho_out = capture of deaths OUTSIDE the network. Cumulative-weighted blend of an earlier
#      worse regime and a better current one (52.1% of the 1,916 cumulative deaths accrued on
#      or before 20 Jul, 47.9% after):
#        early  ~0.54  (prior-run pooled swab/alert 53.2%; Mongbwalu onset floor 57/102=0.559)
#        recent ~0.65  (Ituri post-mortem swabs / death alerts pooled 1-7 Aug = 309/474 = 0.652)
#      0.521*0.54 + 0.479*0.65 = 0.593.  Cumulative internal-consistency inversion of WHO's
#      cumulative observed share g=0.554 at f=0.67 gives rho_out = 0.96*0.612 = 0.587. Both land
#      at ~0.59. Downward: burial pillar reported from only 10 of 29 health zones (34%) on 7 Aug;
#      never-alerted clandestine burials are outside the measure entirely.
P_out = logitnorm(0.59, 0.44, 0.76)

# resid = residual national reporting loss. On 7 Aug alerts covered only 4 of 5 provinces and
#      Tshopo transmitted no laboratory data; Haut-Uele files no case-management table; Africa
#      CDC carried the contact denominator and the health-worker total forward for want of an
#      update; INSP's epi curve rests on 3,066 of 3,874 confirmed cases with vital status and
#      onset (79.1%); INSP's standing footnote since 25 May says deaths among confirmed cases
#      are underestimated because confirmation is late.
P_res = logitnorm(0.925, 0.85, 0.99)

# pre_D / pre_C = share of the TRUE cumulative total falling in the period when surveillance
#      existed at all. WHO (10 Aug) dates the outbreak's start to February 2026 on genomic
#      sequencing, ~3 months before the 15 May declaration, with early cases misattributed to
#      malaria and typhoid. In-repo genomics agree: INRB tMRCA 8 Mar 2026 (95% HPD 1 Feb-5 Apr),
#      doubling time 11.7 d. Exponential back-extrapolation makes the pre-declaration block a
#      SMALL share of the cumulative total (2^(68/11.7) / 2^(153/11.7) ~ 0.6%) because
#      exponential growth back-loads cumulative incidence; the Mongbwalu record review (45
#      unnotified community deaths on 57 hospital deaths, 1 Apr-14 May) and the reported >500
#      suspected events mid-Jan to 15 May push the plausible block up to a few per cent, and
#      more so for deaths than cases. A medRxiv ABC-SMC analysis puts 68.7-89.3% posterior on
#      the early mortality being NOT one continuous ancestral chain, which caps this.
P_preD = logitnorm(0.965, 0.930, 0.990)
P_preC = logitnorm(0.970, 0.940, 0.995)

# --- case channel ------------------------------------------------------------------------------
# CFR_adj from reasoning/2026-08-11_underreporting-full_cfr-deconvolution.py at anchor 8 Aug:
#      5-day central 0.4991, full 3-10 d range 0.4806-0.5597 over both harmonisation treatments.
#      WHO (2 Aug) reports median onset-to-death 8 d with almost half of deaths in the first week
#      of illness; the series is dated by CONFIRMATION, so confirmation-to-death is shorter.
P_cfradj = lognorm(0.499, 0.472, 0.565)

# c_true = TRUE CFR. Best-ascertained in-outbreak subgroup: INSP frontline-personnel register,
#      Ituri 5 Aug - 141 confirmed, 43 deaths, 71 recovered, 24 hospitalised => crude 30.5%,
#      RESOLVED-case 43/114 = 37.7%. North Kivu intra-ETC mortality 36-39%. Historical BDBV
#      benchmark 25%-51% (Boatemaa BMC Infect Dis 2026; CDC MMWR 2026).
P_ctrue = logitnorm(0.38, 0.28, 0.50)

# WHO stated case multiplier (external likelihood, 22-25 Jul, now 17-20 days stale and not
#      refreshed in this run): DG "more than double"; WHO "two to four times" official.
P_mult = lognorm(2.8, 1.80, 4.60)

rhoC_d, rhoD_d, wts = [], [], []
mu_m, s_lo_m, s_hi_m = P_mult
for _ in range(N):
    f = draw_logitnorm(P_f)
    etc = draw_logitnorm(P_etc)
    out = draw_logitnorm(P_out)
    res = draw_logitnorm(P_res)
    preD = draw_logitnorm(P_preD)
    preC = draw_logitnorm(P_preC)
    rD = ((1.0 - f) * etc + f * out) * res * preD

    cfr = draw_lognorm(P_cfradj)
    ct = draw_logitnorm(P_ctrue)
    rC = ct / cfr * rD * (preC / preD)
    if not (0.0 < rC <= 1.0) or not (0.0 < rD <= 1.0):
        continue

    # importance weight: split-lognormal likelihood of the implied multiplier 1/rC under P_mult.
    # The split-normal density is (2/(s_lo+s_hi))*phi(z/sigma_piece); the leading constant is
    # common to all draws and cancels, so only exp(-z^2/2sigma^2) and the 1/m Jacobian are kept.
    m = 1.0 / rC
    z = math.log(m) - mu_m
    sig = s_lo_m if z < 0.0 else s_hi_m
    w = math.exp(-0.5 * (z / sig) ** 2) / m
    rhoC_d.append(rC)
    rhoD_d.append(rD)
    wts.append(w)

ones = [1.0] * len(rhoC_d)
QS = [0.05, 0.25, 0.50, 0.75, 0.95]
drc_C_unw = wquant(rhoC_d, ones, QS)
drc_C = wquant(rhoC_d, wts, QS)
drc_D = wquant(rhoD_d, wts, QS)
drc_D_unw = wquant(rhoD_d, ones, QS)

# ==============================================================================================
# UGANDA  (closed 20-case chain; MoH declared the outbreak over 28 Jul 2026)
# ==============================================================================================
# p_prob = P(WHO's 1 probable case / 1 probable death is a true BDBV case-and-death). WHO has
#      carried 20 confirmed + 1 probable case and 2 confirmed + 1 probable death continuously
#      from 30 May through weekly external situation report 12 (data to 2 Aug 2026), while the
#      MoH dashboard and Africa CDC carry only the confirmed 20/2. Uganda reclassified all
#      suspected cases AFTER investigation and reports confirmed AND probable, so the probable
#      survived investigation. One event is 1/3 of a 3-death total but only 1/21 of a case total.
P_pprob = logitnorm(0.70, 0.30, 0.96)

# U_C = symptomatic BDBV infections never captured by any Ugandan channel (undetected
#      importations). Small: all 831/836 contacts completed 21-day follow-up with 0 active;
#      594/604 alerts verified (98.3%); 2,482 persons tested at 0.81% cumulative positivity;
#      Kaseya (7 Aug) - Uganda averaged >40 contacts listed PER PATIENT against ~10 in DRC.
#      Non-zero: 7 points of entry carried ~4,357 passengers/day inbound pre-closure against
#      only 2,105 inbound travellers logged cumulatively; border-market closure non-compliance;
#      case 2 treated for suspected malaria first; last case a DRC-Uganda truck driver; modelled
#      syndromic screening lets ~73% of infected travellers through; DRC transmission continues
#      in adjacent Mahagi/Aru/Ariwara and has expanded to 53 health zones.
P_UC = lognorm(2.8, 0.40, 8.5)

# cfr_u = CFR among the never-captured pool - enriched in survivors by construction, because
#      nationwide enhanced mortality surveillance swabbed non-trauma deaths throughout
#      (456 non-trauma deaths / 212 sampled = 46% by 7 Jun, continuing through 26 Jul), so a
#      death in an otherwise-undetected case had roughly a coin-flip chance of being swabbed.
P_cfru = logitnorm(0.15, 0.04, 0.35)

ug_C, ug_D = [], []
for _ in range(N):
    pp = draw_logitnorm(P_pprob)
    uc = draw_lognorm(P_UC)
    cu = draw_logitnorm(P_cfru)
    tC = 20.0 + pp + uc
    tD = 2.0 + pp + uc * cu
    ug_C.append(20.0 / tC)
    ug_D.append(2.0 / tD)

o = [1.0] * N
ug_C_q = wquant(ug_C, o, QS)
ug_D_q = wquant(ug_D, o, QS)

# ==============================================================================================
# report
# ==============================================================================================
def show(name, q):
    print(f"{name:26s} q05={q[0]:.4f} q25={q[1]:.4f} med={q[2]:.4f} q75={q[3]:.4f} q95={q[4]:.4f}"
          f"   factor med={1/q[2]:.2f} [{1/q[4]:.2f}, {1/q[0]:.2f}]")


print(f"effective draws DRC = {len(rhoC_d)}\n")
show("DRC cases  (CFR route only)", drc_C_unw)
show("DRC cases  (WHO-weighted)", drc_C)
show("DRC deaths (unweighted)", drc_D_unw)
show("DRC deaths (WHO-weighted)", drc_D)
show("Uganda cases", ug_C_q)
show("Uganda deaths", ug_D_q)

C_REP_DRC, D_REP_DRC = 4209.0, 1916.0
print(f"\nimplied DRC true cases  ~ {C_REP_DRC/drc_C[2]:.0f}  (90% {C_REP_DRC/drc_C[4]:.0f}-{C_REP_DRC/drc_C[0]:.0f})")
print(f"implied DRC true deaths ~ {D_REP_DRC/drc_D[2]:.0f}  (90% {D_REP_DRC/drc_D[4]:.0f}-{D_REP_DRC/drc_D[0]:.0f})")
print(f"implied eventual true CFR = CFR_adj * rhoC/rhoD = 0.499*{drc_C[2]:.4f}/{drc_D[2]:.4f} "
      f"= {0.499*drc_C[2]/drc_D[2]:.4f}   (BDBV benchmark 0.25-0.51)")
print(f"implied Uganda true cases ~ {20/ug_C_q[2]:.1f}, true deaths ~ {2/ug_D_q[2]:.1f}, "
      f"true CFR {(2/ug_D_q[2])/(20/ug_C_q[2]):.3f} (WHO incl. probable 0.143)")

# ---- write the CSV -----------------------------------------------------------------------------
ROWS = [("DRC", "2026-08-08", "cases", drc_C), ("DRC", "2026-08-08", "deaths", drc_D),
        ("Uganda", "2026-07-28", "cases", ug_C_q), ("Uganda", "2026-07-28", "deaths", ug_D_q)]
OUT = "/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/underreporting/2026-08-11_full.csv"

with open(OUT, "w") as fh:
    fh.write("forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90\n")
    for country, anchor, metric, q in ROWS:
        q05, q25, q50, q75, q95 = q
        # Round the reporting_rate FIRST, then derive the two monotone transforms from the
        # ROUNDED values, so the three rows are exactly coherent at the printed precision.
        rr = [round(v, 3) for v in (q50, q25, q75, q05, q95)]          # med, lo50, hi50, lo90, hi90
        # underreporting_rate = 1 - rho  -> tails flip
        ur = [round(1 - rr[0], 3), round(1 - rr[2], 3), round(1 - rr[1], 3),
              round(1 - rr[4], 3), round(1 - rr[3], 3)]
        # underreporting_factor = 1/rho  -> tails flip
        uf = [round(1 / rr[0], 2), round(1 / rr[2], 2), round(1 / rr[1], 2),
              round(1 / rr[4], 2), round(1 / rr[3], 2)]
        for qty, vals, dp in (("reporting_rate", rr, 3), ("underreporting_rate", ur, 3),
                              ("underreporting_factor", uf, 2)):
            fh.write(f"2026-08-11,{anchor},{country},{metric},{qty},"
                     + ",".join(f"{v:.{dp}f}" for v in vals) + "\n")
print(f"\nwrote {OUT}")
