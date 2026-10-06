#!/usr/bin/env python3
"""
2026-10-06 PRESENT-STATE UNDERREPORTING NOWCAST -- 2026 Bundibugyo virus disease outbreak, DRC.

Estimand (per metric, DRC only)
-------------------------------
  reporting_rate  rho = (events EVER reported as laboratory-CONFIRMED, including reports that
                         arrive after the anchor)
                        / (TRUE number of symptomatic BDBV cases, by symptom onset, or of
                           deaths among BDBV cases, by date of death, occurring on or before
                           anchor_date, whether or not ever tested)
  underreporting_rate   = 1 - rho
  underreporting_factor = 1 / rho

This is the PERMANENT undercount.  Reports still pending are NOT underreporting here; reporting
delay is estimated separately in the late-reporting task.  There are no +1..+4 horizons and no
`horizon` column -- this is a present-state nowcast keyed to anchor_date.

Method
------
(1) CFR deconvolution / severity-based ascertainment, as implemented in the Epiverse-TRACE `cfr`
    R package (cfr::cfr_static / cfr::estimate_ascertainment), using the delay correction of
    Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, "Early Epidemiological Assessment of
    the Virulence of Emerging Infectious Diseases: A Case Study of an Influenza Pandemic",
    PLoS ONE 2009;4(8):e6852:
        u_T     = sum_i c_i F(T-i) / sum_i c_i          F = CDF of the report->death delay
        CFR_adj = D_T / (C_T * u_T)
    u_T < 1 removes from the denominator the deaths among recently reported cases that have not
    yet occurred / not yet been reported, so DELAY is not read as underreporting.
    The standard inversion (ascertainment = CFR_baseline / CFR_adj) implicitly assumes deaths are
    perfectly ascertained.  Here it is generalised through the coherence identity, which keeps
    the two metrics tied together instead of set independently:
        c_true = D_true / C_true = CFR_adj * rho_C / rho_D
        =>  rho_C = (c_true / CFR_adj) * rho_D * (pre_C / pre_D)

(2) Mechanistic decomposition of the DEATH channel:
        rho_D = [ (1 - f) * rho_etc + f * rho_out ] * resid * pre_D

(3) TWO external likelihoods enter as importance weights, applied to the JOINT draw (so rho_C
    and rho_D stay coherent):
      - a statement-based likelihood on the CASE factor 1/rho_C (WHO IHR EC "3 to 4 times",
        Africa CDC "three times", Yap Boum "30-40% detected"), now shaded towards the
        epiforecasts model-based multiplier;
      - a TEMPERED likelihood on the DEATH factor 1/rho_D from the epiforecasts BVDOutbreakSize
        joint Bayesian nowcast (data to 2026-09-27, published 2026-10-01), discounted by an
        explicit exponent because that nowcast's cumulative infection count is prior-dominated
        and its structural CFR sits above the whole published BDBV benchmark range.

Every current-outbreak figure traces to an in-repo file (see the reasoning .md).  Every judgment
call is a named parameter below with its evidence in the comment above it.
Pure standard library (no numpy) so the script runs anywhere.

Outputs
-------
  forecasts/underreporting/2026-10-06_full.csv            (6 rows: 2 metrics x 3 quantities)
  reasoning/code/2026-10-06_underreporting-full_cfr.json  (deconvolution intermediates)
  reasoning/code/2026-10-06_underreporting-full_diagnostics.json
"""
import csv
import datetime as dt
import json
import math
import os
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
CODE = os.path.join(REPO, "reasoning", "code")
CFR_JSON = os.path.join(CODE, "2026-10-06_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-10-06_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-10-06_full.csv")

FORECAST_DATE = "2026-10-06"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-10-06T00:00Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261006
rng = random.Random(SEED)

Z95 = 1.6448536269514722

# quantile grid required by the output contract
QS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
      0.50,
      0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
HDR_TAIL = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
            "median",
            "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]


# ---------------------------------------------------------------------------------------
# helpers: split ("two-piece") normal priors on the logit / log scale, so that the stated
# median AND both stated 90% bounds are reproduced exactly even when they are asymmetric.
# ---------------------------------------------------------------------------------------
def logit(p):
    return math.log(p / (1.0 - p))


def expit(x):
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def split_normal_draw(med, lo, hi):
    """one draw from a two-piece normal with median `med` and 5th/95th pct `lo`/`hi`."""
    s_lo = (med - lo) / Z95
    s_hi = (hi - med) / Z95
    z = abs(rng.gauss(0.0, 1.0))
    return med - z * s_lo if rng.random() < 0.5 else med + z * s_hi


def prior_p(med, lo, hi, n):
    """bounded (0,1) prior: split normal on the logit scale."""
    m, a, b = logit(med), logit(lo), logit(hi)
    return [expit(split_normal_draw(m, a, b)) for _ in range(n)]


def prior_pos(med, lo, hi, n):
    """positive prior: split normal on the log scale."""
    m, a, b = math.log(med), math.log(lo), math.log(hi)
    return [math.exp(split_normal_draw(m, a, b)) for _ in range(n)]


def split_lognormal_logpdf(x, med, lo, hi):
    m, a, b = math.log(med), math.log(lo), math.log(hi)
    s_lo, s_hi = (m - a) / Z95, (b - m) / Z95
    y = math.log(max(x, 1e-12))
    s = s_lo if y < m else s_hi
    return -0.5 * ((y - m) / s) ** 2 - math.log(s) - y


def wquantiles(x, w, qs):
    """weighted quantiles by linear interpolation of the (mid-point) weighted CDF."""
    order = sorted(range(len(x)), key=lambda i: x[i])
    xs = [x[i] for i in order]
    ws = [w[i] for i in order]
    c = []
    run = 0.0
    for wi in ws:
        run += wi
        c.append(run)
    tot = c[-1]
    p = [(c[i] - 0.5 * ws[i]) / tot for i in range(len(xs))]
    out = []
    for q in qs:
        if q <= p[0]:
            out.append(xs[0])
            continue
        if q >= p[-1]:
            out.append(xs[-1])
            continue
        lo_i, hi_i = 0, len(p) - 1
        while hi_i - lo_i > 1:
            mid = (lo_i + hi_i) // 2
            if p[mid] <= q:
                lo_i = mid
            else:
                hi_i = mid
        t = (q - p[lo_i]) / (p[hi_i] - p[lo_i])
        out.append(xs[lo_i] + t * (xs[hi_i] - xs[lo_i]))
    return out


# =======================================================================================
# STEP 1 -- ANCHOR AND CFR DECONVOLUTION (all figures from the in-repo processed series)
# =======================================================================================
def d(s):
    return dt.date.fromisoformat(s)


rows = []
with open(SRC) as fh:
    for r in csv.DictReader(fh):
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        rec = r["national_cumulative_recovered_cases"].strip()
        if not c and not k:
            continue
        rows.append((r["date"], c, k, rec))

# anchor_date = latest date on or before the cutoff on which the DRC series reports EITHER
# cumulative confirmed cases OR cumulative confirmed deaths.
cutoff_date = d(CUTOFF[:10])
cand = [x for x in rows if d(x[0]) <= cutoff_date]
ANCHOR = cand[-1][0]

use = []
for date, c, k, rec in cand:
    if not c or not k:
        continue
    use.append((date, int(c), int(k), int(rec) if rec else None))

prev_c = prev_k = -1
for date, c, k, _ in use:
    assert c >= prev_c and k >= prev_k and k <= c, "non-monotone / deaths>cases at " + date
    prev_c, prev_k = c, k

dates = [d(x[0]) for x in use]
C_T = float(use[-1][1])
D_T = float(use[-1][2])
assert use[-1][0] == ANCHOR, "anchor row must carry both cumulative columns"
rec_rows = [(x[0], x[3]) for x in use if x[3] is not None]
REC_SERIES, REC_ASOF = float(rec_rows[-1][1]), rec_rows[-1][0]

t0, tT = dates[0], d(ANCHOR)
ndays = (tT - t0).days + 1
obs_t = [(x - t0).days for x in dates]
obs_c = [float(x[1]) for x in use]

# daily grid: linear interpolation of the cumulative case curve, then differenced to incidence
cum = []
for g in range(ndays):
    if g <= obs_t[0]:
        cum.append(obs_c[0])
        continue
    if g >= obs_t[-1]:
        cum.append(obs_c[-1])
        continue
    j = 0
    while obs_t[j + 1] < g:
        j += 1
    span = obs_t[j + 1] - obs_t[j]
    frac = (g - obs_t[j]) / span
    cum.append(obs_c[j] + frac * (obs_c[j + 1] - obs_c[j]))
run = -1e18
for i in range(ndays):
    run = max(run, cum[i])
    cum[i] = run
inc = [max(0.0, cum[0])] + [max(0.0, cum[i] - cum[i - 1]) for i in range(1, ndays)]


def gammainc_p(a, z):
    """regularised lower incomplete gamma P(a, z)."""
    if z <= 0.0:
        return 0.0
    if z < a + 1.0:
        term = 1.0 / a
        s = term
        n = 1
        while n < 100000:
            term *= z / (a + n)
            s += term
            if abs(term) < abs(s) * 1e-15:
                break
            n += 1
        return s * math.exp(-z + a * math.log(z) - math.lgamma(a))
    tiny = 1e-300
    b = z + 1.0 - a
    c_ = 1.0 / tiny
    dd = 1.0 / b
    h = dd
    for i in range(1, 100000):
        an = -i * (i - a)
        b += 2.0
        dd = an * dd + b
        if abs(dd) < tiny:
            dd = tiny
        c_ = b + an / c_
        if abs(c_) < tiny:
            c_ = tiny
        dd = 1.0 / dd
        de = dd * c_
        h *= de
        if abs(de - 1.0) < 1e-15:
            break
    return 1.0 - math.exp(-z + a * math.log(z) - math.lgamma(a)) * h


def gamma_cdf(x, mean, sd):
    shape = (mean / sd) ** 2
    scale = sd * sd / mean
    return gammainc_p(shape, x / scale)


# The DRC series is dated by CONFIRMATION / report, not by symptom onset, so the relevant delay
# is confirmation->death, which is shorter than onset->death.  In-repo anchor: WHO reports a
# median 8 days from symptom onset to death with almost half of deaths within the first week of
# illness (context_summary.json).  5 d central; 3-10 d propagated into the CFR_adj prior.
DELAYS = [(3, 2.5), (4, 3.0), (5, 4.0), (6, 4.5), (8, 6.0), (10, 7.0)]
table = {}
tot_inc = sum(inc)
for mean, sd in DELAYS:
    num = 0.0
    for i in range(ndays):
        num += inc[i] * gamma_cdf(float((ndays - 1) - i), mean, sd)
    u_T = num / tot_inc
    table["%d_%.1f" % (mean, sd)] = {"u_T": u_T, "cfr_adj": D_T / (C_T * u_T)}

CFR_ADJ_MED = table["5_4.0"]["cfr_adj"]
CFR_ADJ_LO = min(v["cfr_adj"] for v in table.values())
CFR_ADJ_HI = max(v["cfr_adj"] for v in table.values())
crude = D_T / C_T

print("=== STEP 1: anchor and CFR deconvolution (DRC) ===")
print("cutoff %s -> anchor_date %s" % (CUTOFF, ANCHOR))
print("C_T=%.0f confirmed cases   D_T=%.0f confirmed deaths   crude CFR=%.4f"
      % (C_T, D_T, crude))
print("recovered (series): %.0f as of %s" % (REC_SERIES, REC_ASOF))
print("resolved-case CFR = %.4f ; outcome-known share = %.4f"
      % (D_T / (D_T + REC_SERIES), (D_T + REC_SERIES) / C_T))
for k, v in table.items():
    print("  delay %-8s u_T=%.4f  CFR_adj=%.4f" % (k, v["u_T"], v["cfr_adj"]))
print("central CFR_adj = %.4f  (range %.4f - %.4f over 3-10 d mean delay)"
      % (CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI))

# --- anchor-window arithmetic closure of the community / intra-CTE death split ----------
# INSP SitRep N.136-N.141 as narrated in data/spread-summaries/spread_summary.json row 0.
SPLIT = {"2026-09-27": (18, 5), "2026-09-28": (17, 13), "2026-09-29": (22, 6),
         "2026-09-30": (28, 8), "2026-10-01": (19, 5), "2026-10-02": (22, 16)}
# recoveries narrated in the same SitReps (closure check only)
REC_DELTA = {"2026-09-27": 2088, "2026-09-28": 2105, "2026-09-29": 2121,
             "2026-09-30": 2162, "2026-10-01": 2182, "2026-10-02": 2213}
by = {x[0]: x for x in use}
prev = by["2026-09-26"][2]
print("\nanchor-window closure of the daily community / intra-CTE death split:")
ok = True
for ds in sorted(SPLIT):
    com, cte = SPLIT[ds]
    exp = prev + com + cte
    got = by[ds][2]
    flag = "OK" if exp == got else "MISMATCH"
    ok = ok and (exp == got)
    print("  %s: %d + %d + %d = %d vs series %d  %s" % (ds, prev, com, cte, exp, got, flag))
    prev = got
assert ok, "community/intra-CTE split does not close against the series"
rec_ok = all(by[k][3] == v for k, v in REC_DELTA.items() if by[k][3] is not None)
print("  recoveries narrated in N.136-N.141 match the series: %s" % ("OK" if rec_ok else "NO"))
assert rec_ok

com_win = sum(SPLIT[k][0] for k in SPLIT)
tot_win = sum(sum(SPLIT[k]) for k in SPLIT)
# Cumulative community-equivalent share g, carried forward from the 2026-09-29 run's
# g = 0.6034 at 3,901 deaths (reasoning/2026-09-29_underreporting-full.md) plus the window.
G_PREV_SHARE, G_PREV_D = 0.6034, 3901.0
g_cum = (G_PREV_SHARE * G_PREV_D + com_win) / D_T
print("anchor-window (27 Sep-2 Oct) community share of confirmed deaths: %d/%d = %.4f"
      % (com_win, tot_win, com_win / tot_win))
print("cumulative community-equivalent share g = %.4f at %.0f deaths" % (g_cum, D_T))

# --- direct swab-per-death-alert measurements in the anchor window (in-repo) -------------
# INSP daily safe-burial reporting, data/npi-summaries/npi_summary.json (Ituri row; North
# Kivu / South Kivu row).  Ituri: (swabbed, alerts); North Kivu: (swabbed, alerts).
ITURI_SWAB = {"2026-09-27": (59, 87), "2026-09-28": (58, 82), "2026-09-29": (55, 82),
              "2026-09-30": (55, 76), "2026-10-01": (63, 92), "2026-10-02": (38, 69)}
NK_SWAB = {"2026-09-29": (45, 47), "2026-09-30": (43, 45), "2026-10-02": (51, 51)}
it_s = sum(v[0] for v in ITURI_SWAB.values())
it_a = sum(v[1] for v in ITURI_SWAB.values())
nk_s = sum(v[0] for v in NK_SWAB.values())
nk_a = sum(v[1] for v in NK_SWAB.values())
print("Ituri swab/alert 27 Sep-2 Oct   : %d/%d = %.4f  (prev window 309/439 = 0.7039)"
      % (it_s, it_a, it_s / it_a))
print("North Kivu swab/alert (3 days)  : %d/%d = %.4f  (prev window 144/171 = 0.8421)"
      % (nk_s, nk_a, nk_s / nk_a))
print("two-province pooled             : %d/%d = %.4f  (prev window 453/610 = 0.7426)"
      % (it_s + nk_s, it_a + nk_a, (it_s + nk_s) / (it_a + nk_a)))

# =======================================================================================
# STEP 2 -- PRIORS  (each one is a named judgment call; evidence is in the comment)
# =======================================================================================
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   Observed CUMULATIVE community-equivalent share at the anchor g = 0.6078 (computed above;
#   0.6034 at the 2026-09-26 anchor).  INCIDENT share JUMPED BACK UP: 126/179 = 70.4% for
#   27 Sep-2 Oct against 127/202 = 62.9% for 20-26 Sep, 61.7% for 13-18 Sep and 68.3% for
#   7-12 Sep -- the three-week fall has reversed.  No WHO external situation report newer than
#   SR 19 (14-20 Sep, community share 61.3%) entered the repo this week, so there is no
#   independent weekly corroboration of the reversal; INSP's daily splits are the only measure.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (missed
#   deaths are disproportionately outside), so the median sits above g; the offset used
#   (0.672 - 0.608 = +0.064) is the same as the previous run's (+0.062).
#   Counter-mechanism easing only slightly: North Kivu held 104 of 360 hospitalised patients
#   (28.9%) outside standards-compliant structures on 30 Sep, 112 of 383 (29.2%) on 1 Oct and
#   103 of 364 (28.3%) on 2 Oct, against 31-32% the previous week -- deaths of those KNOWN,
#   admitted patients score as community deaths but are counted, not missed.
#   Counter-mechanism pushing f UP: Bas-Uele still has no standards-compliant treatment centre
#   and no ambulance, holding 16 suspected patients in non-compliant transit centres on 2 Oct
#   (five on 26 Sep); Pawa and Wamba (Haut-Uele) still have no compliant ETC.
#   Net: 0.665 -> 0.672.
f = prior_p(0.672, 0.585, 0.755, N)

# rho_etc : capture of deaths INSIDE the treatment / transit network.  Deaths there are counted
#   patient by patient and reconciled daily and the daily split closes exactly against the
#   series on all six anchor-window days (checked above).  Bed pressure eased further: on
#   2 Oct Ituri held 378 patients for 37.2% occupancy, North Kivu 364 (261 in compliant
#   structures) for 63.0%, Haut-Uele 74 for 53.6%, Tshopo 14 for 45.2%; 846 in isolation
#   nationally, against North Kivu at 90.9-98.2% occupancy a fortnight earlier.
#   Residual loss keeping the median below 1: Bas-Uele's 16 patients in non-compliant transit
#   centres with no ambulance; abscondment (six suspected cases left the Mambasa ETC against
#   medical advice after the hospital fire of 22 Sep, returning untested to the community).
#   The epiforecasts BVDOutbreakSize joint fit independently estimates an abscond fraction of
#   about 0.010 (30% CrI 0.010-0.011), consistent with a small in-network loss.
#   NOTE the mechanism: over-saturation and non-compliant care RAISE f; they do not lower
#   rho_etc, because a death of a known admitted patient is still counted.
#   Net: UNCHANGED from the 2026-09-29 run.
rho_etc = prior_p(0.957, 0.900, 0.991, N)

# rho_out : capture of deaths OUTSIDE the network (death alert -> post-mortem swab -> confirmed).
#   Routes at this anchor, all in-repo:
#    (a) DIRECT, Ituri swabs per safe-burial death alert, 27 Sep-2 Oct: 328/488 = 0.672,
#        DOWN from 309/439 = 0.704 the previous window.  Safe-burial COVERAGE in Ituri also
#        fell to 338/488 = 69.3% of alerts (from 75-80%), with 10-27 bodies a day left
#        unswabbed for lack of inputs and teams at Mandima or following family refusals.
#    (a') DIRECT, North Kivu 29/30 Sep and 2 Oct: 139/143 = 0.972 (45/47, 43/45, 51/51).
#    (a'') two-province pooled 467/631 = 0.740, essentially FLAT against 453/610 = 0.743.
#    (b) WHO external situation report 19 (14-20 Sep) safe-burial coverage 86.5% (1,176 safe
#        burials after 1,359 death alerts), 176 alerts producing no safe burial at all, Fataki
#        failing 53.7%.  NOT refreshed this week -- no WHO weekly report after SR 19 is in repo.
#    (c) CUMULATIVE internal-consistency inversion: rho_out/rho_etc = [g/(1-g)]*[(1-f)/f]
#        = (0.6078/0.3922)*(0.328/0.672) = 1.5497*0.4881 = 0.7564 -> rho_out = 0.724.
#    (d) FLOOR -- this outbreak's own Mongbwalu retrospective record review, 57 notified of
#        102 true deaths = 0.559.
#   All the (a) ratios have DEATH ALERTS in the denominator, so they bound capture GIVEN AN
#   ALERT.  The never-alerted stage is the larger and still unmeasured loss and it did not
#   improve: an armed incursion at the Vulemba point of control (Kalunguta, North Kivu) killed
#   the screening provider on 26 Sep; the body arriving from Uganda intercepted at Dele
#   (Rwampara, Ituri) on 26 Sep could not be swabbed for want of security collaboration, so
#   none of the bodies intercepted at Ituri's crossings that day was swabbed; INSP repeats on
#   every anchor-window day that the burial teams of Kilo, Nia-Nia, Mandima, Damas and Fataki
#   lack means of transport; resistance persisted at Bambu, Rwampara, Mangala and Fataki
#   (2 Oct); Bas-Uele carried out NO safe and dignified burial at all on 30 Sep, 1 Oct or
#   2 Oct, swabbing only 5, 3-of-4 and 2-of-3 bodies.
#   External benchmark on the SAME measurement: Dalziel et al., PLoS Negl Trop Dis 2018 --
#   6,491 safe-and-dignified-burial records, Sierra Leone, reporting 0.27-0.68 early and
#   >=0.83 by ~6 months.
#   Net: median nudged 0.635 -> 0.630 on the Ituri decline, and the LOWER bound widened
#   0.480 -> 0.455 because an independent joint Bayesian fit of this outbreak (epiforecasts,
#   below) implies a far larger never-alerted loss than any measured ratio here.
rho_out = prior_p(0.630, 0.455, 0.785, N)

# resid : residual national reporting loss from pillar / province non-transmission and
#   unconsolidated data -- events that happen but never reach the national confirmed counts.
#   DETERIORATING this week, which reverses the previous run's small improvement:
#    * Africa CDC warned publicly on 1 Oct 2026 that the fall in reported cases "may mask
#      continued spread", Wessam Mankoula saying "falling in this curve doesn't mean that the
#      outbreak is totally under control" and attributing it to insecurity and community
#      resistance impairing surveillance (Xinhua, 1 Oct 2026).
#    * INSP's own contact-follow-up comparators failed to reconcile on 27, 28, 29 Sep and
#      2 Oct -- on 27 Sep the comparative sentence carries an unfilled placeholder and repeats
#      the previous day's provincial numbers verbatim; on 28 and 29 Sep even the DIRECTION of
#      change is reported inconsistently within a single report; on 2 Oct neither published
#      comparator agrees with the series.
#    * Haut-Uele's entire alert table is zero on 29 Sep (alerts received, verified, validated,
#      invalidated, investigated, transferred) although the province reported four new
#      confirmed cases and seven admissions the same day.
#    * The 1 Oct alert totals do not reconcile internally (2,402 in the surveillance section
#      against 2,441 in the provincial table).
#    * The active-health-zone count was omitted from SitRep 136 (27 Sep) and SitRep 140
#      (1 Oct) and the infected-health-worker count from SitRep 141 (2 Oct), so Africa CDC
#      has to carry values forward and those components cannot be monitored.
#    * Samples analysed fell to 323 on 2 Oct (from 452, 474) while national positivity ROSE to
#      20.4% (North Kivu 28.4%) -- testing is chasing, not covering, the caseload.
#    * ERVEBO stockouts halted vaccination in Ituri (30 Sep-1 Oct), Tshopo and Bas-Uele;
#      Bas-Uele is out of diesel; funding shortfalls degrade supplies and laboratory capacity.
#    * No WHO external situation report newer than SR 19 (14-20 Sep) entered the repo, so last
#      run's pooled 92.9% alert-verification recovery has NO fresh corroboration.
#   AGAINST that: contact follow-up levels themselves recovered into 78-82% on 28 Sep-1 Oct
#   from 74.7% on 26 Sep, and contacts listed per confirmed case improved to about 14
#   (Africa CDC, 1 Oct) from 10.6 on 21 Aug (US CDC MMWR, 10 Sep 2026) and about 8 in
#   mid-August -- still far below the 20-60 target, with only ~23% of estimated contacts
#   followed and ~80% of new cases arising outside known contact lists.
#   Net: 0.915 -> 0.905, with the interval widened on the low side.
resid = prior_p(0.905, 0.820, 0.975, N)

# pre_D / pre_C : the pre-declaration block -- events before the 15 May 2026 declaration that
#   never entered any series.  Phylodynamic back-extrapolation from the in-repo INRB tMRCA
#   (8 Mar 2026) and doubling time (11.7 d) puts the tMRCA->declaration fraction at ~0.06% of
#   the cumulative total; pushed UP by Mongbwalu's 45 unnotified community deaths for
#   1 Apr-14 May (against 4 confirmed deaths nationally on 14 May), pushed DOWN by the 12 Aug
#   medRxiv back-calculation (~20-38 cases at declaration).  The block is FIXED in absolute
#   size, so its SHARE shrinks mechanically as the cumulative grows: cases 8,067 -> 8,442
#   (x1.0465) and deaths 3,901 -> 4,080 (x1.0459) since the 2026-09-26 anchor, so last run's
#   shortfalls 1-0.978 = 0.0217 and 1-0.983 = 0.0170 scale to 0.0208 and 0.0162.
#   (Independent corroboration of the pre-declaration window: the epiforecasts joint fit puts
#   the outbreak start at 2026-03-11 to 2026-03-17 (30% CrI), within days of the INRB tMRCA.)
pre_D = prior_p(0.979, 0.951, 0.994, N)
pre_C = prior_p(0.984, 0.960, 0.996, N)

# CFR_adj : delay-adjusted CFR among the ASCERTAINED confirmed cases (computed in STEP 1).
#   Median = the 5 d (sd 4) confirmation->death value; the 90% bounds are the 3 d and 10 d
#   values, so the delay assumption is propagated rather than fixed.
CFR_adj = prior_pos(CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, N)

# c_true : TRUE eventual CFR among ALL symptomatic BDBV cases (the severity baseline).
#    * de Padua B, Akhmetzhanov AR, "Estimated transmissibility and case fatality rate of
#      Bundibugyo virus, Uganda, 2007", Emerg Infect Dis 2026;32(10) (early release
#      16 Sep 2026), doi:10.3201/eid3210.261175 -- the only BDBV benchmark that is itself
#      UNDER-ASCERTAINMENT-ADJUSTED, which is exactly this estimand: 31.4% (95% CrI 21.8-42.8)
#      pre-intervention and 25.1% (16.3-34.6) post-intervention.
#    * Pooled historical BDBV CFR 32.8% (95% CI 25.8-40.2) -- Izudi J, Bajunirwe F, J Infect
#      Public Health 2024;17(1):25-34, in repo via the EClinicalMedicine BDBV evidence map.
#    * Wider ranges for the tails: 25-51% (Boatemaa et al., BMC Infect Dis, 9 Jul 2026),
#      US CDC MMWR 25-50% (11 Jun 2026) and 32-55% (10 Sep 2026).
#    * Internal anchor: the best-ascertained subgroup in this outbreak, health-care workers,
#      runs at 47/167 = 28.1% crude, a LOWER bound on the population true CFR.
#    * NEW this week: the epiforecasts BVDOutbreakSize joint fit (data to 27 Sep, published
#      1 Oct) reports a structural (infection-based) CFR of 48.6% (90% CrI 37.3-59.7%),
#      essentially equal to its delay-corrected confirmed CFR of 46.1% -- i.e. it finds NO
#      severity enrichment of the confirmed series.  That sits above every published BDBV
#      benchmark and above this outbreak's own best-ascertained subgroup, and its cumulative
#      infection count barely moved from its prior, so it is admitted by WIDENING the upper
#      bound 0.480 -> 0.500 rather than by moving the median.
c_true = prior_p(0.365, 0.270, 0.500, N)

# =======================================================================================
# STEP 3 -- COMBINE
# =======================================================================================
rho_D = [0.0] * N
rho_C = [0.0] * N
for i in range(N):
    rd = ((1.0 - f[i]) * rho_etc[i] + f[i] * rho_out[i]) * resid[i] * pre_D[i]
    rc = (c_true[i] / CFR_adj[i]) * rd * (pre_C[i] / pre_D[i])
    rho_D[i] = min(max(rd, 1e-4), 1.0)
    rho_C[i] = min(max(rc, 1e-4), 1.0)

# --- external likelihood 1: stated / modelled detection, on the CASE factor 1/rho_C -------
#  (a) WHO Secretariat, second IHR (2005) Emergency Committee report (meeting 18 Aug 2026,
#      transmitted 28 Aug 2026; indicators to 12 Aug): "the true size of the epidemic is 3 to 4
#      times larger than reflected by surveillance data".  Now 51 days stale at this anchor.
#  (b) Africa CDC, AP copy via ABC News, 2 Sep 2026: "the true number of cases may be three
#      times the recorded figure".
#  (c) Africa CDC's Yap Boum, AP via The Canadian Press, 21 Aug 2026: 30-40% of cases detected
#      -> a factor of 2.5-3.3.
#  (d) NEW -- epiforecasts BVDOutbreakSize joint Bayesian nowcast, data to 2026-09-27,
#      published 2026-10-01: cumulative INFECTIONS 30% CrI 16,297-19,667, 60% 14,801-21,712,
#      90% 12,196-25,514 against 8,116 confirmed cases, i.e. "roughly 1.5-3.1x as many
#      infections".  Because infections include asymptomatic infection while this estimand is
#      symptomatic cases, the implied multiplier on SYMPTOMATIC cases is at most that, so (d)
#      argues BELOW the stated-detection statements.  Its cumulative infection count is however
#      prior-dominated (the fit moves it by only -0.05 prior interquartile ranges).
#  Net: median shaded 3.00 -> 2.80 and the lower bound widened 1.90 -> 1.70, upper 4.75 -> 4.70.
EXT_C_MED, EXT_C_LO, EXT_C_HI = 2.80, 1.70, 4.70

# --- external likelihood 2: epiforecasts implied DEATH factor 1/rho_D, TEMPERED -----------
#  Their structural CFR (48.6%, 90% CrI 37.3-59.7%) x cumulative infections (median ~17,900,
#  90% 12,196-25,514) against the 3,924 confirmed deaths at their own cut-off implies a death
#  reporting rate of about 0.45 (factor ~2.2), with a wide implied 90% range of roughly
#  0.26-0.86 (factor 1.16-3.85) before accounting for the posterior correlation.
#  TEMPERED by EXT_D_TEMPER because (i) the cumulative infection count is prior-dominated
#  (-0.05 prior IQRs), (ii) the structural infection CFR of 48.6% lies above the whole
#  published BDBV benchmark range (pooled 32.8%, 25.8-40.2; ascertainment-adjusted 25.1-31.4%)
#  and above this outbreak's health-care-worker crude 28.1%, so the near-equality of case and
#  death ascertainment is an assumption rather than a measurement, (iii) its own
#  expected_confirmed_deaths_T (30% CrI 3,607-3,715) undershoots the 3,924 confirmed deaths at
#  its cut-off by about 6%, a misfit on precisely the death stream, and (iv) it is not
#  independent of (d) above, which already shades the case likelihood.
EXT_D_MED, EXT_D_LO, EXT_D_HI = 2.20, 1.25, 3.85
EXT_D_TEMPER = 0.30

logw = [0.0] * N
for i in range(N):
    lw = split_lognormal_logpdf(1.0 / rho_C[i], EXT_C_MED, EXT_C_LO, EXT_C_HI)
    lw += EXT_D_TEMPER * split_lognormal_logpdf(1.0 / rho_D[i], EXT_D_MED, EXT_D_LO, EXT_D_HI)
    logw[i] = lw
mx = max(logw)
w = [math.exp(v - mx) for v in logw]
sw = sum(w)
sw2 = sum(v * v for v in w)
ess = sw * sw / sw2
flat = [1.0] * N

qD_unw = wquantiles(rho_D, flat, QS)
qC_unw = wquantiles(rho_C, flat, QS)
# rho_C and rho_D are tied by the coherence identity, so conditioning on either statement
# updates the JOINT distribution: the SAME importance weights are applied when marginalising
# BOTH metrics.  Applying a case statement to rho_C alone would leave the pair incoherent.
qD = wquantiles(rho_D, w, QS)
qC = wquantiles(rho_C, w, QS)

iM = QS.index(0.50)
i05, i95 = QS.index(0.05), QS.index(0.95)

BASE = {"F": 0.672, "E": 0.957, "O": 0.630, "R": 0.905, "PD": 0.979, "PC": 0.984,
        "CA": CFR_ADJ_MED, "CT": 0.365}


def det(**kw):
    p = dict(BASE)
    p.update(kw)
    rd = ((1 - p["F"]) * p["E"] + p["F"] * p["O"]) * p["R"] * p["PD"]
    rc = (p["CT"] / p["CA"]) * rd * (p["PC"] / p["PD"])
    return rc, rd


dc, dd = det()
print("\n=== STEP 3: combine (DRC) ===")
print("deterministic medians: rho_C=%.4f (x%.2f)   rho_D=%.4f (x%.2f)"
      % (dc, 1 / dc, dd, 1 / dd))
print("MC, external likelihoods OFF: rho_C=%.4f (x%.2f)  rho_D=%.4f (x%.2f)"
      % (qC_unw[iM], 1 / qC_unw[iM], qD_unw[iM], 1 / qD_unw[iM]))
print("MC posterior:  rho_C=%.4f (x%.2f)   rho_D=%.4f (x%.2f)   ESS %.0f of %d"
      % (qC[iM], 1 / qC[iM], qD[iM], 1 / qD[iM], ess, N))
print("  rho_C 5/25/50/75/95 = %.4f %.4f %.4f %.4f %.4f"
      % (qC[i05], qC[QS.index(0.25)], qC[iM], qC[QS.index(0.75)], qC[i95]))
print("  rho_D 5/25/50/75/95 = %.4f %.4f %.4f %.4f %.4f"
      % (qD[i05], qD[QS.index(0.25)], qD[iM], qD[QS.index(0.75)], qD[i95]))
print("implied true CFR = CFR_adj * rho_C/rho_D = %.4f  (pooled BDBV benchmark 0.258-0.402)"
      % (CFR_ADJ_MED * qC[iM] / qD[iM]))
print("implied corrected totals for CONTEXT: cases %.0f (90%% %.0f-%.0f); deaths %.0f "
      "(90%% %.0f-%.0f)" % (C_T / qC[iM], C_T / qC[i95], C_T / qC[i05],
                            D_T / qD[iM], D_T / qD[i95], D_T / qD[i05]))
need = qD[iM] / (BASE["R"] * BASE["PD"])
print("closure: posterior rho_D implies (1-f)rho_etc + f*rho_out = %.4f -> at f=%.3f, "
      "rho_etc=%.3f that is rho_out = %.4f"
      % (need, BASE["F"], BASE["E"], (need - (1 - BASE["F"]) * BASE["E"]) / BASE["F"]))

SENS = [
    ("BASE", {}),
    ("c_true 0.281 (WHO health-worker crude)", {"CT": 0.281}),
    ("c_true 0.251 (EID 2007 post-intervention adjusted)", {"CT": 0.251}),
    ("c_true 0.328 (pooled BDBV meta-analysis)", {"CT": 0.328}),
    ("c_true 0.486 (epiforecasts structural infection CFR)", {"CT": 0.486}),
    ("CFR_adj at 3 d delay", {"CA": CFR_ADJ_LO}),
    ("CFR_adj at 10 d delay", {"CA": CFR_ADJ_HI}),
    ("f 0.585 (outside-network share low)", {"F": 0.585}),
    ("f 0.755 (outside-network share high)", {"F": 0.755}),
    ("rho_out 0.455 (widened floor)", {"O": 0.455}),
    ("rho_out 0.559 (Mongbwalu record review)", {"O": 0.559}),
    ("rho_out 0.672 (measured Ituri swab/alert 27 Sep-2 Oct)", {"O": 0.672}),
    ("rho_out 0.740 (two-province pooled swab/alert)", {"O": 0.740}),
    ("rho_out 0.972 (North Kivu pooled swab/alert)", {"O": 0.972}),
    ("resid 1.0 (no residual reporting loss)", {"R": 1.0}),
    ("no pre-declaration block", {"PD": 1.0, "PC": 1.0}),
]
print("\nsensitivity (deterministic medians, external likelihoods off):")
for name, kw in SENS:
    rc, rd = det(**kw)
    print("  %-54s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
          % (name, rc, 1 / rc, rd, 1 / rd))
print("  %-54s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("both external likelihoods dropped (MC medians)", qC_unw[iM], 1 / qC_unw[iM],
         qD_unw[iM], 1 / qD_unw[iM]))

# case likelihood only (death likelihood off), to isolate what the new death signal does
logw_c = [split_lognormal_logpdf(1.0 / rho_C[i], EXT_C_MED, EXT_C_LO, EXT_C_HI)
          for i in range(N)]
mxc = max(logw_c)
wc = [math.exp(v - mxc) for v in logw_c]
qC_c = wquantiles(rho_C, wc, QS)
qD_c = wquantiles(rho_D, wc, QS)
print("  %-54s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("case likelihood only (death likelihood off)", qC_c[iM], 1 / qC_c[iM],
         qD_c[iM], 1 / qD_c[iM]))

# =======================================================================================
# STEP 4 -- CSV
# =======================================================================================
# reporting_rate is rounded FIRST and the two transforms are derived from the ROUNDED values,
# so the three quantities are exactly the same distribution under the monotone transforms.
# Both transforms are DECREASING, so the tails swap.
def rows_for(metric, q):
    rr = [round(v, 3) for v in q]                     # ascending, 5th .. 95th percentile
    rr_row = ["%.3f" % v for v in rr]
    ur_row = ["%.3f" % (1.0 - v) for v in reversed(rr)]
    uf_row = ["%.2f" % (1.0 / v) for v in reversed(rr)]
    return [
        [FORECAST_DATE, ANCHOR, COUNTRY, metric, "reporting_rate"] + rr_row,
        [FORECAST_DATE, ANCHOR, COUNTRY, metric, "underreporting_rate"] + ur_row,
        [FORECAST_DATE, ANCHOR, COUNTRY, metric, "underreporting_factor"] + uf_row,
    ]


out_rows = rows_for("cases", qC) + rows_for("deaths", qD)
os.makedirs(os.path.dirname(CSV_OUT), exist_ok=True)
os.makedirs(CODE, exist_ok=True)
header = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + HDR_TAIL
with open(CSV_OUT, "w", newline="") as fh:
    wtr = csv.writer(fh)
    wtr.writerow(header)
    for r in out_rows:
        wtr.writerow(r)
print("\nwrote %s  (%d rows)" % (CSV_OUT, len(out_rows)))

cfr_out = {
    "anchor_date": ANCHOR, "n_rows_used": len(use), "C_T": C_T, "D_T": D_T,
    "crude_cfr": crude, "recovered_series": REC_SERIES, "recovered_series_asof": REC_ASOF,
    "resolved_case_cfr": D_T / (D_T + REC_SERIES),
    "outcome_known_share": (D_T + REC_SERIES) / C_T,
    "table": table, "central_cfr_adj": CFR_ADJ_MED,
    "cfr_adj_lo": CFR_ADJ_LO, "cfr_adj_hi": CFR_ADJ_HI,
}
with open(CFR_JSON, "w") as fh:
    json.dump(cfr_out, fh, indent=1)

diag = {
    "forecast_date": FORECAST_DATE, "cutoff": CUTOFF, "country": COUNTRY,
    "anchor_date": ANCHOR, "anchor_cases": C_T, "anchor_deaths": D_T,
    "crude_cfr": crude, "cfr_adj_median": CFR_ADJ_MED,
    "cfr_adj_90": [CFR_ADJ_LO, CFR_ADJ_HI],
    "community_share_window_27Sep_2Oct": com_win / tot_win,
    "cumulative_community_equivalent_share_g": g_cum,
    "ituri_swab_per_alert": it_s / it_a,
    "north_kivu_swab_per_alert": nk_s / nk_a,
    "two_province_swab_per_alert": (it_s + nk_s) / (it_a + nk_a),
    "priors": {
        "f": [0.672, 0.585, 0.755], "rho_etc": [0.957, 0.900, 0.991],
        "rho_out": [0.630, 0.455, 0.785], "resid": [0.905, 0.820, 0.975],
        "pre_D": [0.979, 0.951, 0.994], "pre_C": [0.984, 0.960, 0.996],
        "c_true": [0.365, 0.270, 0.500],
        "CFR_adj": [CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI],
        "external_case_factor": [EXT_C_MED, EXT_C_LO, EXT_C_HI],
        "external_death_factor": [EXT_D_MED, EXT_D_LO, EXT_D_HI],
        "external_death_temper": EXT_D_TEMPER,
    },
    "n_draws": N, "seed": SEED, "ess": ess,
    "rho_C_quantiles": dict(zip([str(q) for q in QS], qC)),
    "rho_D_quantiles": dict(zip([str(q) for q in QS], qD)),
    "rho_C_median_unweighted": qC_unw[iM],
    "rho_D_median_unweighted": qD_unw[iM],
    "rho_C_median_case_lik_only": qC_c[iM],
    "rho_D_median_case_lik_only": qD_c[iM],
    "implied_true_cases_median": C_T / qC[iM],
    "implied_true_deaths_median": D_T / qD[iM],
    "implied_true_cfr": CFR_ADJ_MED * qC[iM] / qD[iM],
}
with open(DIAG_JSON, "w") as fh:
    json.dump(diag, fh, indent=1)
print("wrote %s" % DIAG_JSON)
print("wrote %s" % CFR_JSON)

# =======================================================================================
# STEP 5 -- SELF-CHECK (re-reads the emitted CSV from disk and validates the contract)
# =======================================================================================
print("\n=== STEP 5: self-check of the emitted CSV ===")
fails = []


def chk(cond, msg):
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    if not cond:
        fails.append(msg)


with open(CSV_OUT) as fh:
    text_lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
chk(text_lines[0] == ",".join(header), "header matches the required contract exactly")
chk(len(text_lines) - 1 == 6, "6 data rows (got %d)" % (len(text_lines) - 1))
chk("horizon" not in text_lines[0] and "days_from_anchor" not in text_lines[0],
    "no horizon / days_from_anchor column (present-state nowcast)")

back = list(csv.DictReader(open(CSV_OUT)))
chk(all(r["country"] == "DRC" for r in back), "country = DRC on every row")
chk(all(r["forecast_date"] == FORECAST_DATE for r in back),
    "forecast_date = %s on every row" % FORECAST_DATE)
chk(all(r["anchor_date"] == ANCHOR for r in back),
    "anchor_date = %s on every row (latest series date <= cutoff)" % ANCHOR)
chk(sorted({r["metric"] for r in back}) == ["cases", "deaths"],
    "metrics are exactly {cases, deaths}")
chk(sorted({r["quantity"] for r in back}) ==
    ["reporting_rate", "underreporting_factor", "underreporting_rate"],
    "quantities are exactly the three required")
chk(len({(r["metric"], r["quantity"]) for r in back}) == 6, "one row per metric x quantity")

for r in back:
    v = [float(r[c]) for c in HDR_TAIL]
    tag = "%s/%s" % (r["metric"], r["quantity"])
    chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(len(v) - 1)),
        "%-36s ascending lo90 <= ... <= median <= ... <= hi90" % tag)
    if r["quantity"] == "reporting_rate":
        chk(all(0.0 < x <= 1.0 for x in v), "%-36s every value in (0,1]" % tag)
        chk(all(len(r[c].split(".")[1]) == 3 for c in HDR_TAIL),
            "%-36s 3 decimal places" % tag)
    elif r["quantity"] == "underreporting_rate":
        chk(all(0.0 <= x < 1.0 for x in v), "%-36s every value in [0,1)" % tag)
        chk(all(len(r[c].split(".")[1]) == 3 for c in HDR_TAIL),
            "%-36s 3 decimal places" % tag)
    else:
        chk(all(x >= 1.0 for x in v), "%-36s every value >= 1" % tag)
        chk(all(len(r[c].split(".")[1]) == 2 for c in HDR_TAIL),
            "%-36s 2 decimal places" % tag)

byk = {(r["metric"], r["quantity"]): r for r in back}
rev_cols = list(reversed(HDR_TAIL))
for metric in ("cases", "deaths"):
    a = byk[(metric, "reporting_rate")]
    b = byk[(metric, "underreporting_rate")]
    c3 = byk[(metric, "underreporting_factor")]
    ok_r = ok_f = True
    for col, rcol in zip(HDR_TAIL, rev_cols):
        p = float(a[col])
        ok_r = ok_r and abs(float(b[rcol]) - (1.0 - p)) <= 5e-4
        ok_f = ok_f and abs(float(c3[rcol]) - (1.0 / p)) <= 5e-3
    chk(ok_r, "%-7s underreporting_rate   = 1 - reporting_rate, bounds swapped" % metric)
    chk(ok_f, "%-7s underreporting_factor = 1 / reporting_rate, bounds swapped" % metric)
    chk(abs(float(b["median"]) - (1.0 - float(a["median"]))) <= 5e-4
        and abs(float(c3["median"]) - (1.0 / float(a["median"]))) <= 5e-3,
        "%-7s medians map to medians" % metric)

mc = float(byk[("cases", "reporting_rate")]["median"])
md = float(byk[("deaths", "reporting_rate")]["median"])
chk(mc < md, "cases under-ascertained more than deaths (rho_C %.3f < rho_D %.3f)" % (mc, md))

print("\n%s  (%d failure(s))"
      % ("ALL SELF-CHECKS PASSED" if not fails else "SELF-CHECK FAILED", len(fails)))
for m in fails:
    print("   - " + m)
