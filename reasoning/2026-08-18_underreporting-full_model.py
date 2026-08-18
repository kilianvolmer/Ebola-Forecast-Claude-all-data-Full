#!/usr/bin/env python3
"""
Present-state underreporting (ascertainment) nowcast for the 2026 Bundibugyo virus disease
outbreak, forecast_date 2026-08-18.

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
  * Confirmed-vs-total benchmark for a well-ascertained Ebola outbreak (context only, NOT an
    input): ECDC CDTR week 33 (14 Aug 2026) records the 2018-2020 North Kivu/Ituri outbreak as
    3,470 cases = 3,317 confirmed + 153 probable, i.e. confirmed/total = 0.956. In-repo at
    data/web_research/flexible_summary.json idx 103.

ALL outbreak figures are in-repo. See reasoning/2026-08-18_underreporting-full.md for the
source of every number below.
"""
import math, random

random.seed(20260818)
N = 800_000

# ----------------------------------------------------------------------------------------------
# helpers: split-lognormal / split-logit-normal specified by median and a 90% interval
# ----------------------------------------------------------------------------------------------
Z95 = 1.6448536269514722


# Priors are elicited as (median, 5th pct, 95th pct) and those intervals are ASYMMETRIC, so a
# single-sigma normal on the log / logit scale cannot honour all three numbers at once. A
# two-piece ("split") normal is used: sigma below the median and sigma above it are elicited
# separately, reproducing the median and BOTH stated bounds exactly.
def lognorm(median, lo90, hi90):
    mu = math.log(median)
    return mu, (mu - math.log(lo90)) / Z95, (math.log(hi90) - mu) / Z95


def draw_lognorm(p):
    mu, s_lo, s_hi = p
    u = random.gauss(0.0, 1.0)
    return math.exp(mu + u * (s_lo if u < 0.0 else s_hi))


def logitnorm(median, lo90, hi90):
    lg = lambda x: math.log(x / (1.0 - x))
    mu = lg(median)
    return mu, (mu - lg(lo90)) / Z95, (lg(hi90) - mu) / Z95


def draw_logitnorm(p):
    mu, s_lo, s_hi = p
    u = random.gauss(0.0, 1.0)
    return 1.0 / (1.0 + math.exp(-(mu + u * (s_lo if u < 0.0 else s_hi))))


def wquant(vals, weights, qs):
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
# DRC   anchor 2026-08-15  (INSP SitRep 093: 4,945 confirmed cases / 2,325 confirmed deaths)
# ==============================================================================================
# --- death channel ------------------------------------------------------------------------------
# f = TRUE share of deaths occurring OUTSIDE the designated ETC/transit network.
#     INSP national community share among confirmed deaths, pooled 9-15 Aug 2026:
#     (34+31+50+28+14+38+33) / (51+50+67+53+30+58+53) = 228/362 = 62.98%, down from 120/181 =
#     66.3% pooled 1-5 Aug. Kaseya (7 Aug) 67% for the preceding week. WHO cumulative observed
#     share 55.4% (2 Aug). Tempered by WHO's note that ~30% of "community deaths" occur in
#     NON-designated health facilities (more capturable than a home death) - and North Kivu now
#     records 64.7-75.5% of its death ALERTS in health-care establishments. Because
#     rho_out < rho_etc the OBSERVED share understates the true f, so the median sits above the
#     pooled 63.0%.  [CHANGE vs 8-11: 0.67 -> 0.65]
P_f = logitnorm(0.65, 0.56, 0.74)

# rho_etc = capture of deaths INSIDE the network. North Kivu tracks intra-ETC mortality
#     patient-by-patient (39% -> 42% between 8 and 11 Aug on cumulative admissions); Ituri's
#     ETC deaths are individually counted (130 of them still awaiting allocation BY HEALTH ZONE
#     on 15 Aug, but nationally counted). Small residual loss: Bas-Uele (6th province) files no
#     tables at all, Tshopo "not available" on 13-14 Aug, Haut-Uele has no consolidated data from
#     4 health zones, and North Kivu carries 13-18 patients lost to follow-up.
#     [CHANGE vs 8-11: 0.96 -> 0.955]
P_etc = logitnorm(0.955, 0.895, 0.990)

# rho_out = capture of deaths OUTSIDE the network. Three routes:
#   (i)   Ituri post-mortem swabs per death alert, pooled 8-14 Aug 2026:
#         (50+77+52+42+50+40+69)/(82+85+92+64+88+77+95) = 380/583 = 65.2% (identical to the
#         65.2% pooled 1-7 Aug). SDB completion over the same days 467/583 = 80.1%.
#   (ii)  cumulative weighting - 999 of the 2,325 cumulative deaths (43.0%) accrued on or before
#         20 Jul under a worse regime (~0.54), 57.0% after (~0.65):
#         0.430*0.54 + 0.570*0.65 = 0.603.
#   (iii) internal-consistency inversion of WHO's cumulative OBSERVED outside share g = 0.554
#         at f = 0.65: rho_out/rho_etc = [g/(1-g)]*[(1-f)/f] = 1.2422*0.5385 = 0.6689, so with
#         rho_etc = 0.955, rho_out ~ 0.639.
#   Median 0.60 sits between (ii) and (iii). Downward: burial-pillar reporting completeness 10 of
#   29 health zones (34%); SDB failures/refusals at Mangala, Komanda, Rwampara, Nia-Nia, Tchomia,
#   Mungamba, Katwa (Misebere body removed by the community 10-11 Aug), Kitovo, Butuhe, Kazebere;
#   Butembo youths handling bodies before the teams arrive; Haut-Uele SDB paralysed at Wamba
#   (11 Aug), PPE stockout at Pawa, no permanent vehicle for burial teams (15 Aug); Tshopo head
#   covers and surgical masks at zero (15 Aug). The alert DENOMINATORS are all-cause death alerts,
#   so these ratios bound capture GIVEN an alert; never-alerted clandestine burials sit outside
#   the measure and are what the lower tail carries.  [CHANGE vs 8-11: 0.59 -> 0.60]
P_out = logitnorm(0.60, 0.45, 0.77)

# resid = residual national reporting loss. Bas-Uele, newly affected on 12 Aug, transmits NO
#     alert data from the outset ("not available for the period considered" on 13 and 14 Aug);
#     Tshopo also "not available" on 14 Aug; four Haut-Uele health zones without consolidated
#     data on 15 Aug; a confirmed Makiso-Kisangani case of 14 Aug was OMITTED from SitRep 092's
#     cumulative and only restored on 15 Aug - a documented instance of a confirmed event
#     dropping out of the national total; INSP's standing footnote since 25 May: deaths among
#     confirmed cases are underestimated because diagnostic confirmation is late.
#     [CHANGE vs 8-11: 0.925 -> 0.92]
P_res = logitnorm(0.92, 0.845, 0.985)

# pre_D / pre_C = share of the TRUE cumulative total falling in the period when surveillance
#     existed at all. WHO (10 Aug) dates the outbreak's start to February 2026 on genomic
#     sequencing, with early cases misattributed to malaria and typhoid; INRB tMRCA 8 Mar 2026
#     (95% HPD 1 Feb-5 Apr), doubling time 11.7 d. Exponential growth back-loads cumulative
#     incidence, so even a February start contributes only a few per cent of the cumulative
#     total. NEW this run and pointing the other way: a medRxiv back-calculation (Verheyden &
#     Mudogo, 12 Aug 2026) places transmission onset at 19 Apr 2026 (95% HDI 9-27 Apr) with only
#     ~4-13 circulating cases at the 5 May alert and ~20-38 by the 15 May declaration - i.e. a
#     pre-declaration block of well under 1%. The two are unreconciled, so the block is nudged
#     down but the interval keeps the larger possibility. Larger for deaths than cases because
#     the Mongbwalu record review documented unnotified DEATHS specifically (45 community deaths
#     alongside 57 hospital deaths, 1 Apr-14 May).  [CHANGE vs 8-11: 0.965/0.970 -> 0.970/0.975]
P_preD = logitnorm(0.970, 0.935, 0.992)
P_preC = logitnorm(0.975, 0.945, 0.995)

# --- case channel -------------------------------------------------------------------------------
# CFR_adj from reasoning/2026-08-18_underreporting-full_cfr-deconvolution.py at anchor 15 Aug:
#     5-day central 0.5255, full 3-10 d range 0.5052-0.5815 over both harmonisation treatments.
#     [CHANGE vs 8-11: 0.499 -> 0.5255] - the crude CFR rose 0.455 -> 0.470 AND u_T fell
#     0.911 -> 0.894 because daily confirmations accelerated from ~66/day to ~100/day, so a
#     larger share of the series has no resolved outcome yet.
P_cfradj = lognorm(0.5255, 0.500, 0.585)

# c_true = TRUE CFR. Best-ascertained in-outbreak subgroup: INSP frontline-personnel register,
#     Ituri 5 Aug - 141 confirmed, 43 deaths, 71 recovered, 24 hospitalised => crude 30.5%,
#     RESOLVED-case 43/114 = 37.7% (the register has not been refreshed since; a new provider was
#     admitted at Isiro on 14 Aug and a doctor appears among Ituri's 15 Aug admissions).
#     North Kivu intra-ETC mortality 39% -> 42% over 8-11 Aug supports the upper half.
#     Historical BDBV benchmark 25%-51% (Boatemaa BMC Infect Dis 2026; CDC MMWR 2026).
P_ctrue = logitnorm(0.38, 0.28, 0.50)

# WHO stated case multiplier (external likelihood): DG "more than double" (Al Jazeera 25 Jul);
#     WHO "two to four times" official (STAT/AP 22 Jul). Now 24-27 days stale and NOT refreshed
#     in this run's web pass, so the interval is widened again.
#     [CHANGE vs 8-11: 90% 1.80-4.60 -> 1.70-4.80]
P_mult = lognorm(2.8, 1.70, 4.80)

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
drc_D_unw = wquant(rhoD_d, ones, QS)
drc_D = wquant(rhoD_d, wts, QS)

# ==============================================================================================
# UGANDA  (closed 20-case chain; MoH declared the outbreak over 28 Jul 2026)
# ==============================================================================================
# p_prob = P(WHO's 1 probable case / 1 probable death is a true BDBV case-and-death). WHO has
#     carried 20 confirmed + 1 probable case and 2 confirmed + 1 probable death continuously from
#     30 May through weekly external situation report 12 (data to 2 Aug 2026), while the MoH
#     dashboard and Africa CDC (through brief No. 83, reporting date 8 Aug) carry only the
#     confirmed 20/2. Uganda reclassified all suspected cases AFTER investigation and reports
#     confirmed AND probable, so the probable survived investigation. One event is 1/3 of a
#     3-death total but only 1/21 of a 21-case total.
P_pprob = logitnorm(0.70, 0.30, 0.96)

# U_C = symptomatic BDBV infections never captured by any Ugandan channel (undetected
#     importations into the closed chain). Small: 831/836 contacts completed 21-day follow-up
#     with 0 active; 594/604 alerts verified (98.3%); 2,482 persons tested at 0.81% cumulative
#     positivity; Kaseya (7 Aug) - Uganda averaged >40 contacts listed PER PATIENT against ~8-10
#     in DRC; a further 11 days (to the 8 Aug Africa CDC reaffirmation) have now passed beyond
#     the full 42-day window with no re-introduction detected anywhere in Uganda.
#     Non-zero: 7 points of entry carried ~4,357 passengers/day inbound pre-closure against only
#     2,105 inbound travellers logged cumulatively; border-market closure non-compliance; case 2
#     treated for suspected malaria first; last case a DRC-Uganda truck driver; modelled
#     syndromic screening lets ~73% of infected travellers through; DRC transmission continues in
#     the adjacent Mahagi/Aru/Ariwara zones.  [CHANGE vs 8-11: 2.8 -> 2.6]
P_UC = lognorm(2.6, 0.35, 8.0)

# cfr_u = CFR among the never-captured pool - enriched in survivors by construction, because
#     nationwide enhanced mortality surveillance swabbed non-trauma deaths throughout
#     (456 non-trauma deaths / 212 sampled = 46% by 7 Jun, continuing through 26 Jul), so a death
#     in an otherwise-undetected case had roughly a coin-flip chance of being swabbed.
P_cfru = logitnorm(0.15, 0.04, 0.35)

ug_C, ug_D = [], []
for _ in range(N):
    pp = draw_logitnorm(P_pprob)
    uc = draw_lognorm(P_UC)
    cu = draw_logitnorm(P_cfru)
    ug_C.append(20.0 / (20.0 + pp + uc))
    ug_D.append(2.0 / (2.0 + pp + uc * cu))

o = [1.0] * N
ug_C_q = wquant(ug_C, o, QS)
ug_D_q = wquant(ug_D, o, QS)

# ==============================================================================================
# report
# ==============================================================================================
def show(name, q):
    print(f"{name:28s} q05={q[0]:.4f} q25={q[1]:.4f} med={q[2]:.4f} q75={q[3]:.4f} q95={q[4]:.4f}"
          f"   factor med={1/q[2]:.2f} [{1/q[4]:.2f}, {1/q[0]:.2f}]")


print(f"effective draws DRC = {len(rhoC_d)}\n")
show("DRC cases  (CFR route only)", drc_C_unw)
show("DRC cases  (WHO-weighted)", drc_C)
show("DRC deaths (unweighted)", drc_D_unw)
show("DRC deaths (WHO-weighted)", drc_D)
show("Uganda cases", ug_C_q)
show("Uganda deaths", ug_D_q)

CFR_ADJ = 0.5255
C_REP_DRC, D_REP_DRC = 4945.0, 2325.0
print(f"\nimplied DRC true cases  ~ {C_REP_DRC/drc_C[2]:.0f}  (90% {C_REP_DRC/drc_C[4]:.0f}-{C_REP_DRC/drc_C[0]:.0f})")
print(f"implied DRC true deaths ~ {D_REP_DRC/drc_D[2]:.0f}  (90% {D_REP_DRC/drc_D[4]:.0f}-{D_REP_DRC/drc_D[0]:.0f})")
print(f"implied eventual true CFR = CFR_adj * rhoC/rhoD = {CFR_ADJ}*{drc_C[2]:.4f}/{drc_D[2]:.4f} "
      f"= {CFR_ADJ*drc_C[2]/drc_D[2]:.4f}   (BDBV benchmark 0.25-0.51)")
print(f"implied Uganda true cases ~ {20/ug_C_q[2]:.1f}, true deaths ~ {2/ug_D_q[2]:.1f}, "
      f"true CFR {(2/ug_D_q[2])/(20/ug_C_q[2]):.3f} (WHO incl. probable 0.143)")

# ---- deterministic median arithmetic + one-at-a-time sensitivity -------------------------------
def det(f=0.65, etc=0.955, out=0.60, res=0.92, preD=0.970, preC=0.975,
        cfr=0.5255, ct=0.38):
    rD = ((1 - f) * etc + f * out) * res * preD
    rC = ct / cfr * rD * (preC / preD)
    return rC, rD


print("\none-at-a-time sensitivity on the deterministic median arithmetic")
print(f"{'scenario':44s} {'rho_C':>7} {'fac_C':>7} {'rho_D':>7} {'fac_D':>7}")
scen = [("BASE", {}),
        ("c_true 0.28 (benchmark floor)", dict(ct=0.28)),
        ("c_true 0.50 (benchmark ceiling)", dict(ct=0.50)),
        ("CFR_adj 0.505 (3-day delay)", dict(cfr=0.5052)),
        ("CFR_adj 0.582 (10-day delay)", dict(cfr=0.5815)),
        ("f 0.56 (outside-network share, low)", dict(f=0.56)),
        ("f 0.74 (outside-network share, high)", dict(f=0.74)),
        ("rho_out 0.45 (swab floor)", dict(out=0.45)),
        ("rho_out 0.77 (all alerts swabbed)", dict(out=0.77)),
        ("no pre-declaration block (pre = 1)", dict(preD=1.0, preC=1.0)),
        ]
for name, kw in scen:
    rC, rD = det(**kw)
    print(f"{name:44s} {rC:7.3f} {1/rC:7.2f} {rD:7.3f} {1/rD:7.2f}")
rC0, rD0 = det()
print(f"{'WHO multiplier dropped entirely (= CFR route)':44s} {drc_C_unw[2]:7.3f} "
      f"{1/drc_C_unw[2]:7.2f} {drc_D_unw[2]:7.3f} {1/drc_D_unw[2]:7.2f}")

# ---- write the CSV -----------------------------------------------------------------------------
ROWS = [("DRC", "2026-08-15", "cases", drc_C), ("DRC", "2026-08-15", "deaths", drc_D),
        ("Uganda", "2026-07-28", "cases", ug_C_q), ("Uganda", "2026-07-28", "deaths", ug_D_q)]
OUT = "/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/underreporting/2026-08-18_full.csv"

with open(OUT, "w") as fh:
    fh.write("forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90\n")
    for country, anchor, metric, q in ROWS:
        q05, q25, q50, q75, q95 = q
        # Round the reporting_rate FIRST, then derive the two monotone transforms from the
        # ROUNDED values, so the three rows are exactly coherent at the printed precision.
        rr = [round(v, 3) for v in (q50, q25, q75, q05, q95)]          # med, lo50, hi50, lo90, hi90
        ur = [round(1 - rr[0], 3), round(1 - rr[2], 3), round(1 - rr[1], 3),
              round(1 - rr[4], 3), round(1 - rr[3], 3)]
        uf = [round(1 / rr[0], 2), round(1 / rr[2], 2), round(1 / rr[1], 2),
              round(1 / rr[4], 2), round(1 / rr[3], 2)]
        for qty, vals, dp in (("reporting_rate", rr, 3), ("underreporting_rate", ur, 3),
                              ("underreporting_factor", uf, 2)):
            fh.write(f"2026-08-18,{anchor},{country},{metric},{qty},"
                     + ",".join(f"{v:.{dp}f}" for v in vals) + "\n")
print(f"\nwrote {OUT}")
