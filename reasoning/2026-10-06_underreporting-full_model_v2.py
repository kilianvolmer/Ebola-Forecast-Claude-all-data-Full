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
delay is estimated separately in the late-reporting task.  There are no +1..+4 horizons.

Method
------
(1) CFR deconvolution / severity-based ascertainment, as implemented in the Epiverse-TRACE `cfr`
    R package (cfr::cfr_static / cfr::estimate_ascertainment), using the delay correction of
    Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, PLoS ONE 2009;4(8):e6852:
        u_T     = sum_i c_i F(T-i) / sum_i c_i          F = CDF of the report->death delay
        CFR_adj = D_T / (C_T * u_T)
    u_T < 1 removes from the denominator the deaths among recently reported cases that have not
    yet occurred / not yet been reported, so that DELAY is not read as underreporting.
    The standard inversion (ascertainment = CFR_baseline / CFR_adj) implicitly assumes deaths are
    perfectly ascertained.  Here it is generalised through the coherence identity:
        c_true = D_true / C_true = CFR_adj * rho_C / rho_D
        =>  rho_C = (c_true / CFR_adj) * rho_D * (pre_C / pre_D)

(2) Mechanistic decomposition of the DEATH channel:
        rho_D = [ (1 - f) * rho_etc + f * rho_out ] * resid * pre_D

(3) External published ascertainment estimates enter as importance-weighting likelihoods on the
    JOINT draw: one on the case factor 1/rho_C (WHO IHR EC "3-4x", Africa CDC "3x", Yap Boum
    "30-40% detected", epiforecasts BVDOutbreakSize 1.5-3.1x) and one TEMPERED likelihood on
    rho_D (epiforecasts death-confirmation probability 0.324-0.697).  The same weights are used
    when marginalising BOTH metrics, so the pair stays coherent through the identity.

Every current-outbreak figure traces to an in-repo file (see the reasoning .md).  Every judgment
call is a named parameter below with its evidence in the comment above it.
Pure standard library (no numpy) so the script runs anywhere.

Outputs
-------
  forecasts/underreporting/2026-10-06_full.csv            (6 rows: 2 metrics x 3 quantities)
  reasoning/2026-10-06_underreporting-full_cfr.json       (deconvolution intermediates)
  reasoning/2026-10-06_underreporting-full_diagnostics.json
"""
import csv
import datetime as dt
import json
import math
import os
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
CFR_JSON = os.path.join(REPO, "reasoning", "2026-10-06_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(REPO, "reasoning", "2026-10-06_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-10-06_full.csv")

FORECAST_DATE = "2026-10-06"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-10-06T01:00Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261006
rng = random.Random(SEED)

Z95 = 1.6448536269514722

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


def split_logitnormal_logpdf(x, med, lo, hi):
    m, a, b = logit(med), logit(lo), logit(hi)
    s_lo, s_hi = (m - a) / Z95, (b - m) / Z95
    x = min(max(x, 1e-9), 1.0 - 1e-9)
    y = logit(x)
    s = s_lo if y < m else s_hi
    return -0.5 * ((y - m) / s) ** 2 - math.log(s) - math.log(x * (1.0 - x))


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

cfr_out = {
    "anchor_date": ANCHOR, "n_rows_used": len(use), "C_T": C_T, "D_T": D_T,
    "crude_cfr": crude,
    "recovered_series": REC_SERIES, "recovered_series_asof": REC_ASOF,
    "resolved_case_cfr": D_T / (D_T + REC_SERIES),
    "outcome_known_share": (D_T + REC_SERIES) / C_T,
    "table": table, "central_cfr_adj": CFR_ADJ_MED,
    "cfr_adj_lo": CFR_ADJ_LO, "cfr_adj_hi": CFR_ADJ_HI,
}
with open(CFR_JSON, "w") as fh:
    json.dump(cfr_out, fh, indent=1)

print("=== STEP 1: anchor and CFR deconvolution (DRC) ===")
print("cutoff %s -> anchor_date %s" % (CUTOFF, ANCHOR))
print("C_T=%.0f confirmed cases   D_T=%.0f confirmed deaths   crude CFR=%.4f"
      % (C_T, D_T, crude))
print("recovered: %.0f (series, as of %s)" % (REC_SERIES, REC_ASOF))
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

com_win = sum(SPLIT[k][0] for k in SPLIT)
tot_win = sum(sum(SPLIT[k]) for k in SPLIT)
# cumulative community-equivalent share g, carried forward from the 2026-09-29 run's
# g = 0.6034 at 3,901 deaths (reasoning/2026-09-29_underreporting-full.md) plus the 126
# community deaths of 27 Sep - 2 Oct.
G_PREV_SHARE, G_PREV_D = 0.6034, 3901.0
g_cum = (G_PREV_SHARE * G_PREV_D + com_win) / D_T
print("anchor-week (27 Sep - 2 Oct) community share of confirmed deaths: %d/%d = %.4f"
      % (com_win, tot_win, com_win / tot_win))
print("cumulative community-equivalent share g = %.4f at %.0f deaths" % (g_cum, D_T))

# --- measured process ratios for the anchor week (in-repo; see reasoning .md) ------------
# Ituri safe-burial pillar, bodies swabbed per death alert, 27 Sep - 2 Oct (npi_summary.json)
ITURI = [(87, 59), (82, 58), (82, 55), (76, 55), (92, 63), (69, 38)]
# North Kivu, bodies swabbed per death alert, on the days it published both (29, 30 Sep, 2 Oct)
NKIVU = [(47, 45), (45, 43), (51, 51)]
# national alert verification, 27 Sep - 2 Oct (alerts reported, alerts verified)
ALERTS = [(1812, 1779), (2621, 2539), (1971, 1971), (2688, 1556), (2402, 2393), (2493, 2492)]
# national contact follow-up, 28 Sep - 2 Oct (contacts under follow-up, contacts seen)
CONTACTS = [(30159, 24717), (30751, 24206), (32363, 26089), (31092, 25277), (32654, 23876)]
# validated suspected cases investigated -> transferred to a transit / treatment centre
TRANSFER = [(283, 115), (416, 241), (334, 218), (407, 213), (514, 255), (405, 207)]


def pooled(pairs):
    den = sum(a for a, _ in pairs)
    num = sum(b for _, b in pairs)
    return num, den, num / den


it_n, it_d, it_r = pooled(ITURI)
nk_n, nk_d, nk_r = pooled(NKIVU)
tp_n, tp_d, tp_r = it_n + nk_n, it_d + nk_d, (it_n + nk_n) / (it_d + nk_d)
al_n, al_d, al_r = pooled(ALERTS)
ct_n, ct_d, ct_r = pooled(CONTACTS)
tr_n, tr_d, tr_r = pooled(TRANSFER)
print("\nmeasured anchor-week process ratios (pooled over the window):")
print("  Ituri   swabs / death alert      %4d/%4d = %.4f  (0.704 the previous week)"
      % (it_n, it_d, it_r))
print("  N.Kivu  swabs / death alert      %4d/%4d = %.4f  (0.842 the previous week)"
      % (nk_n, nk_d, nk_r))
print("  2-prov  swabs / death alert      %4d/%4d = %.4f  (0.743 the previous week)"
      % (tp_n, tp_d, tp_r))
print("  national alert verification      %5d/%5d = %.4f  (0.929 the previous week)"
      % (al_n, al_d, al_r))
print("  national contact follow-up      %6d/%6d = %.4f  (0.819 the previous week)"
      % (ct_n, ct_d, ct_r))
print("  investigated suspects transferred %4d/%4d = %.4f  (~0.51 the previous week)"
      % (tr_n, tr_d, tr_r))

# =======================================================================================
# STEP 2 -- PRIORS  (each one is a named judgment call; evidence is in the comment)
# =======================================================================================
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   Observed CUMULATIVE community-equivalent share at the anchor g = 0.6078 (computed above;
#   0.6034 at the previous anchor).  INCIDENT share ROSE sharply: 126/179 = 70.4% for
#   27 Sep - 2 Oct against 127/202 = 62.9% for 20-26 Sep, 61.7% for 13-18 Sep, 68.3% for
#   7-12 Sep and 76.0% for 31 Aug - 5 Sep.  The rise is genuine, not a denominator artefact:
#   daily community deaths rose 18.1 -> 21.0 while intra-CTE deaths fell 10.7 -> 8.8 and total
#   daily deaths were flat (28.9 -> 29.8).
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (missed
#   deaths are disproportionately outside), so the median sits above g, by the same ~+0.06
#   offset used in the previous two runs.
#   Counter-mechanism pushing f DOWN, unchanged: the "known hospitalised patient who dies
#   outside a standards-compliant CTE still scores as a community death" inflation stayed at
#   last week's level -- North Kivu had 261 of 364 hospitalised patients in compliant
#   structures on 2 Oct (28.3% outside) against 22.8-32.3% outside in 23-25 Sep.
#   Counter-mechanism pushing f UP: transfer of investigated validated suspects to a transit or
#   treatment centre stayed near one half (1,249/2,359 = 52.9%), and INSP records further
#   transfer refusals (Mankoko 2 point of control, 2 Oct) and abscondments (Mutwanga).
#   Net: a damped upward move, 0.665 -> 0.672 (the weekly incident share is noisy, so the
#   median is NOT chased all the way to 0.704).
f = prior_p(0.672, 0.588, 0.755, N)

# rho_etc : capture of deaths INSIDE the treatment / transit network.  Deaths there are counted
#   patient by patient and reconciled daily.  Bed pressure eased further in the anchor week:
#   on 2 Oct Ituri held 378 patients for 37.2% occupancy, North Kivu 364 for 63.0%, Haut-Uele
#   74 for 53.6%, Tshopo 14 for 45.2% and Bas-Uele 16 suspects; 846 patients in isolation
#   nationally.  Capacity continued to be built (Meteo/Tshopo extended to 30 beds, Bafwasende
#   and Kongakonga under construction).
#   Residual loss keeping the median below 1, and slightly WIDER than last week: Bas-Uele still
#   has NO standards-compliant treatment or transit centre and no ambulance, and on 2 Oct INSP
#   adds that Pawa and Wamba (Haut-Uele) have no standards-compliant treatment centre either --
#   a newly named gap; abscondments and transfer refusals continue.
#   NOTE the mechanism: over-saturation RAISES f, it does not lower rho_etc -- a death of a
#   known, admitted patient in a non-compliant structure is still counted.
#   Net: essentially flat, a hair down on the newly named Haut-Uele gaps: 0.957 -> 0.956.
rho_etc = prior_p(0.956, 0.898, 0.990, N)

# rho_out : capture of deaths OUTSIDE the network (death-alert -> post-mortem swab -> confirmed).
#   Routes at this anchor, all in-repo:
#    (a) DIRECT, Ituri swabs per safe-burial death alert, 27 Sep - 2 Oct: 59/87, 58/82, 55/82,
#        55/76, 63/92, 38/69 -> 328/488 = 0.672, DOWN from 0.704.  Ituri carries ~76% of
#        cumulative cases and 3.4x North Kivu's alert volume, so it dominates the pooled figure.
#        The anchor day itself was the worst of the week (38/69 = 0.551).
#    (a') DIRECT, North Kivu on the three days it published both numbers (29, 30 Sep, 2 Oct):
#        45/47, 43/45, 51/51 -> 139/143 = 0.972, UP from 0.842 -- but on 27, 28 Sep and 1 Oct
#        North Kivu published burials without swab counts, so this is a partial-reporting rate.
#    (a'') two-province pooled 467/631 = 0.740, essentially FLAT against 453/610 = 0.743.
#    (b) Ituri safe-and-dignified-burial completion per alert, 27 Sep - 2 Oct:
#        338/488 = 0.693, i.e. ~31% of the epicentre's death alerts received no safe burial
#        (62.0% on 1 Oct, 71.0% on the anchor day).
#    (c) CUMULATIVE internal-consistency inversion, rho_out/rho_etc = [g/(1-g)]*[(1-f)/f]
#        = (0.6078/0.3922)*(0.328/0.672) = 1.5497*0.4881 = 0.7564 -> rho_out = 0.723.
#    (d) FLOOR -- the outbreak's own Mongbwalu retrospective record review, 57 notified of 102
#        true deaths = 0.559.
#   All the (a) ratios have DEATH ALERTS in the denominator, so they bound capture GIVEN AN
#   ALERT.  The never-alerted stage is the larger and still-unmeasured loss, and the structural
#   evidence on it got WORSE, not better: US CDC MMWR (10 Sep 2026, data 31 Jul - 21 Aug) puts
#   safe-burial team coverage at 49% of health zones against a 100% target; INSP records NO
#   infection-prevention or hygiene kit at all supplied in Ituri on 30 Sep, 1 Oct and 2 Oct,
#   with bodies left unswabbed at Mandima "for want of inputs and of teams" on all three days
#   (27 unswabbed on 1 Oct, 10 on 2 Oct), insufficiency of transport for the burial and
#   infection-prevention teams of Kilo, Nia-Nia, Mandima, Damas and Fataki, and persisting
#   resistances at Bambu, Rwampara, Mangala, Fataki and Nizi.
#   External benchmark on the SAME measurement: Dalziel et al., PLoS Negl Trop Dis 2018 --
#   6,491 safe-and-dignified-burial records, Sierra Leone: 0.27-0.68 early, >=0.83 by ~6 months.
#   Net: median nudged DOWN 0.635 -> 0.630 (the epicentre's direct measure fell while North
#   Kivu's rise rests on partial reporting) and the LOWER tail widened 0.480 -> 0.455 to carry
#   the MMWR burial-team-coverage structural gap and the external death-ascertainment estimate
#   in STEP 3.
rho_out = prior_p(0.630, 0.455, 0.785, N)

# resid : residual national reporting loss from pillar / province non-transmission and
#   unconsolidated data -- events that happen but never reach the national confirmed counts.
#   Anchor week, measured:
#    * alert verification pooled 12,730/13,987 = 91.0% against 92.9% the previous week; the fall
#      is driven entirely by ONE reporting hole (1,556 of 2,688 = 57.9% on 30 Sep); excluding
#      that day the pooled rate is 11,174/11,299 = 98.9%, the best of the outbreak.
#    * investigation of validated suspected cases 99-100% on every day of the window.
#    * contact follow-up DETERIORATED: 124,165/157,019 = 79.1% pooled (81.9% the previous week),
#      74.7% on 26 Sep, 75.9% (27), 82.0% (28), 78.7% (29), 80.6% (30), 81.3% (1 Oct) and
#      73.1% on the anchor day, every day far below INSP's own 95.0% threshold, with North Kivu
#      the weakest province at the anchor.
#    * point-of-entry reporting completeness swung 84.8% (28 Sep) - 98.0% (1 Oct) - 93.9% (2 Oct).
#    * testing throughput FELL while positivity ROSE: 422 samples / 18.5% (26 Sep), 380 / 14.5%,
#      328 / 16.2%, 474 / 16.0%, 452 / 16.8%, 323 / 20.4% (2 Oct) -- against the 26 active
#      laboratories and >4,700 samples/day capacity WHO reported on 20 Sep.  A rising positivity
#      on a falling sample count means testing is chasing, not covering, the true caseload.
#    * health-worker infections in DRC rose 254 -> 266 between 29 Sep and 1 Oct, and the
#      indicator was not reported at all on 2 Oct.
#    * funding shortfalls, no IPC kits in Ituri for three days, and continuing violence against
#      the response (fatal clash at a Beni burial 24 Sep; a party official beaten to death in
#      Butembo on 27 Sep hours after a radio broadcast urging Ebola awareness).
#    * INSP's standing footnote since 25 May that "deaths among confirmed cases are
#      underestimated because diagnostic confirmation is late" still stands.
#   Net: a small deterioration, heavily damped -- 0.915 -> 0.910.
resid = prior_p(0.910, 0.828, 0.977, N)

# pre_D / pre_C : the pre-declaration block -- events before the 15 May 2026 declaration that
#   never entered any series.  Phylodynamic back-extrapolation from the in-repo INRB tMRCA
#   (8 Mar 2026) and doubling time (11.7 d) puts the tMRCA->declaration fraction at ~0.06% of the
#   cumulative total; pushed UP by Mongbwalu's 45 unnotified community deaths for 1 Apr - 14 May
#   and by WHO's statement (10 Aug 2026) that the outbreak in fact began in February 2026 with
#   some early cases attributed to malaria and typhoid; pushed DOWN by the 12 Aug medRxiv
#   back-calculation (~20-38 cases at declaration).  The block is FIXED in absolute size, so its
#   SHARE shrinks mechanically as the cumulative grows: cases 8,067 -> 8,442 (x1.0465) and
#   deaths 3,901 -> 4,080 (x1.0459), so last run's shortfalls 0.022 and 0.017 scale to 0.0210
#   and 0.0162.
pre_D = prior_p(0.979, 0.951, 0.994, N)
pre_C = prior_p(0.984, 0.960, 0.996, N)

# CFR_adj : delay-adjusted CFR among the ASCERTAINED confirmed cases (computed in STEP 1).
#   Median = the 5 d (sd 4) confirmation->death value; the 90% bounds are the 3 d and 10 d
#   values, so the delay assumption is propagated rather than fixed.
CFR_adj = prior_pos(CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, N)

# c_true : TRUE eventual CFR among ALL symptomatic BDBV cases (the severity baseline).
#   Benchmarks:
#    * de Padua B, Akhmetzhanov AR, Emerg Infect Dis 2026;32(10) (early release 16 Sep 2026),
#      doi:10.3201/eid3210.261175 -- the only BDBV benchmark that is itself
#      UNDER-ASCERTAINMENT-ADJUSTED: 31.4% (95% CrI 21.8-42.8) pre-intervention and 25.1%
#      (16.3-34.6) post-intervention, case under-ascertainment ~15% (2.7-31.7%).
#    * Pooled historical BDBV CFR 32.8% (95% CI 25.8-40.2) -- Izudi & Bajunirwe, J Infect Public
#      Health 2024;17(1):25-34, in repo via the EClinicalMedicine BDBV evidence map of 3 Sep 2026.
#    * Wider ranges for the tails: 25-51% (Boatemaa et al., BMC Infect Dis, 9 Jul 2026),
#      US CDC MMWR 25-50% (11 Jun 2026) and 32-55% (10 Sep 2026).
#    * Internal lower bound: the best-ascertained subgroup in this outbreak, health-care workers,
#      runs at 47/167 = 28.1% crude; health workers get the earliest care.
#    * NEW THIS RUN: epiforecasts BVDOutbreakSize (data to 27 Sep 2026, report 1 Oct 2026) puts
#      the STRUCTURAL, infection-based CFR at 48.6% (90% CrI 37.3-59.7), i.e. essentially equal
#      to the naive confirmed ratio -- a model in which the confirmed series is NOT severity
#      enriched.  That is far above every external BDBV severity benchmark and has no external
#      severity anchor of its own (it is identified only through the renewal fit), so it does
#      not move the median far, but it is real evidence and the UPPER tail is widened to carry
#      it: 0.365 -> 0.375 median, 90% [0.270, 0.480] -> [0.275, 0.510].
c_true = prior_p(0.375, 0.275, 0.510, N)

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

# --- external stated-detection likelihood on the CASE factor 1/rho_C ---------------------
# Four public statements, now spanning two generations of evidence:
#  (a) WHO Secretariat, second IHR (2005) Emergency Committee report (meeting 18 Aug 2026,
#      transmitted 28 Aug 2026; indicators to 12 Aug): "the true size of the epidemic is 3 to 4
#      times larger than reflected by surveillance data".  Now 51 days stale at the anchor.
#  (b) Africa CDC, AP copy via ABC News, 2 Sep 2026: "three times the recorded figure".
#  (c) Africa CDC's Yap Boum, AP via The Canadian Press, 21 Aug 2026: 30-40% of cases detected
#      -> a factor of 2.5-3.3.
#  (d) NEW: epiforecasts BVDOutbreakSize (Abbott, Sherratt, Brand, Funk), data cut-off
#      27 Sep 2026, report generated 1 Oct 2026, linked from WHO's own event page:
#      cumulative infections 12,196-25,514 (90% CrI; 30% CrI 16,297-19,667) against 8,116
#      confirmed cases -> "roughly 1.5-3.1x as many infections", median ~2.2x.
#      Because infections >= symptomatic cases, that 2.2x is an UPPER bound on THIS estimand.
# Blend: split-lognormal on the factor, median 2.70, 90% [1.65, 4.35] -- lower and wider-tailed
# than last run's 3.00 [1.90, 4.75] because (d) is the only fresh, method-transparent estimate
# and it sits well below the official statements, while (a)-(c) are mutually correlated, stale
# and publish no method, denominator or interval.
EXT_MED, EXT_LO, EXT_HI = 2.70, 1.65, 4.35

# --- external likelihood on the DEATH reporting rate rho_D, TEMPERED ---------------------
# epiforecasts BVDOutbreakSize reports a death-confirmation probability of 0.324-0.697 (90%
# CrI), i.e. a death reporting rate centred near 0.47 -- materially below the 0.65 that the
# mechanistic decomposition gives.  It is applied at a TEMPER of 0.35 (log-likelihood weight)
# rather than at full strength because (i) the parameter is identified only indirectly, through
# the renewal fit, with no direct observation of unconfirmed deaths, whereas rho_out rests on
# daily measured swab-per-death-alert ratios; and (ii) the published summary does not make clear
# whether the probability is conditional on a death already entering the suspected-death stream
# (for which the same report gives 78.2-95.2%), so its scale is ambiguous.  TEMPER is a named
# judgment call; sensitivity to 0.0 and 1.0 is printed below.
EXT_D_MED, EXT_D_LO, EXT_D_HI = 0.475, 0.324, 0.697
TEMPER_D = 0.35


def make_weights(temper_d):
    lw = [split_lognormal_logpdf(1.0 / rho_C[i], EXT_MED, EXT_LO, EXT_HI)
          + temper_d * split_logitnormal_logpdf(rho_D[i], EXT_D_MED, EXT_D_LO, EXT_D_HI)
          for i in range(N)]
    mx = max(lw)
    ww = [math.exp(v - mx) for v in lw]
    s1 = sum(ww)
    s2 = sum(v * v for v in ww)
    return ww, s1 * s1 / s2


w, ess = make_weights(TEMPER_D)
flat = [1.0] * N

qD_unw = wquantiles(rho_D, flat, QS)
qC_unw = wquantiles(rho_C, flat, QS)
# Both likelihoods are statements about the SAME joint object (rho_C and rho_D are tied by the
# coherence identity), so ONE weight vector is used when marginalising BOTH metrics.  Applying
# a case statement to rho_C alone would leave the pair incoherent.
qD = wquantiles(rho_D, w, QS)
qC = wquantiles(rho_C, w, QS)

iM = QS.index(0.50)
i05, i95 = QS.index(0.05), QS.index(0.95)

P0 = {"F": 0.672, "E": 0.956, "O": 0.630, "R": 0.910, "PD": 0.979, "PC": 0.984,
      "CA": CFR_ADJ_MED, "CT": 0.375}


def det(**kw):
    p = dict(P0)
    p.update(kw)
    rd = ((1 - p["F"]) * p["E"] + p["F"] * p["O"]) * p["R"] * p["PD"]
    rc = (p["CT"] / p["CA"]) * rd * (p["PC"] / p["PD"])
    return rc, rd


dc, dd = det()
print("\n=== STEP 3: combine (DRC) ===")
print("deterministic medians: rho_C=%.4f (x%.2f)   rho_D=%.4f (x%.2f)"
      % (dc, 1 / dc, dd, 1 / dd))
print("MC, both external likelihoods OFF: rho_C=%.4f (x%.2f)  rho_D=%.4f (x%.2f)"
      % (qC_unw[iM], 1 / qC_unw[iM], qD_unw[iM], 1 / qD_unw[iM]))
print("MC posterior (used): rho_C=%.4f (x%.2f)   rho_D=%.4f (x%.2f)   ESS %.0f of %d"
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
need = qD[iM] / (P0["R"] * P0["PD"])
print("closure: posterior rho_D implies (1-f)rho_etc + f*rho_out = %.4f -> at f=%.3f, "
      "rho_etc=%.3f that is rho_out = %.4f"
      % (need, P0["F"], P0["E"], (need - (1 - P0["F"]) * P0["E"]) / P0["F"]))

print("\ntemper sensitivity on the external DEATH likelihood:")
for t in (0.0, 0.35, 1.0):
    wt, esst = make_weights(t)
    mc_ = wquantiles(rho_C, wt, [0.05, 0.5, 0.95])
    md_ = wquantiles(rho_D, wt, [0.05, 0.5, 0.95])
    print("  TEMPER_D=%.2f  rho_C %.3f (x%.2f, 90%% %.3f-%.3f)   rho_D %.3f (x%.2f, 90%% "
          "%.3f-%.3f)  ESS %.0f"
          % (t, mc_[1], 1 / mc_[1], mc_[0], mc_[2], md_[1], 1 / md_[1], md_[0], md_[2], esst))

SENS = [
    ("BASE", {}),
    ("c_true 0.281 (WHO health-worker crude)", {"CT": 0.281}),
    ("c_true 0.251 (EID 2007 post-intervention adjusted)", {"CT": 0.251}),
    ("c_true 0.328 (pooled BDBV meta-analysis)", {"CT": 0.328}),
    ("c_true 0.486 (epiforecasts structural CFR)", {"CT": 0.486}),
    ("CFR_adj at 3 d delay", {"CA": CFR_ADJ_LO}),
    ("CFR_adj at 10 d delay", {"CA": CFR_ADJ_HI}),
    ("f 0.588 (outside-network share low)", {"F": 0.588}),
    ("f 0.704 (observed incident community share)", {"F": 0.704}),
    ("f 0.755 (outside-network share high)", {"F": 0.755}),
    ("rho_out 0.455 (lower tail)", {"O": 0.455}),
    ("rho_out 0.551 (Ituri on the anchor day)", {"O": 0.551}),
    ("rho_out 0.559 (Mongbwalu record review)", {"O": 0.559}),
    ("rho_out 0.672 (measured Ituri swab/alert, 27 Sep-2 Oct)", {"O": 0.672}),
    ("rho_out 0.740 (two-province pooled swab/alert)", {"O": 0.740}),
    ("rho_out 0.972 (North Kivu pooled, partial reporting)", {"O": 0.972}),
    ("resid 1.0 (no residual reporting loss)", {"R": 1.0}),
    ("no pre-declaration block", {"PD": 1.0, "PC": 1.0}),
]
print("\nsensitivity (deterministic medians, external likelihoods off):")
for name, kw in SENS:
    rc, rd = det(**kw)
    print("  %-55s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
          % (name, rc, 1 / rc, rd, 1 / rd))
print("  %-55s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("both external likelihoods dropped (MC medians)", qC_unw[iM], 1 / qC_unw[iM],
         qD_unw[iM], 1 / qD_unw[iM]))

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
header = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + HDR_TAIL
with open(CSV_OUT, "w", newline="") as fh:
    wtr = csv.writer(fh)
    wtr.writerow(header)
    for r in out_rows:
        wtr.writerow(r)
print("\nwrote %s  (%d rows)" % (CSV_OUT, len(out_rows)))

diag = {
    "forecast_date": FORECAST_DATE, "cutoff": CUTOFF, "country": COUNTRY,
    "anchor_date": ANCHOR, "anchor_cases": C_T, "anchor_deaths": D_T,
    "crude_cfr": crude, "cfr_adj_median": CFR_ADJ_MED,
    "cfr_adj_90": [CFR_ADJ_LO, CFR_ADJ_HI],
    "community_share_window_27Sep_2Oct": com_win / tot_win,
    "cumulative_community_equivalent_share_g": g_cum,
    "measured": {
        "ituri_swab_per_alert": [it_n, it_d, it_r],
        "nkivu_swab_per_alert": [nk_n, nk_d, nk_r],
        "two_province_swab_per_alert": [tp_n, tp_d, tp_r],
        "alert_verification": [al_n, al_d, al_r],
        "contact_follow_up": [ct_n, ct_d, ct_r],
        "investigated_transferred": [tr_n, tr_d, tr_r],
    },
    "priors": {
        "f": [0.672, 0.588, 0.755], "rho_etc": [0.956, 0.898, 0.990],
        "rho_out": [0.630, 0.455, 0.785], "resid": [0.910, 0.828, 0.977],
        "pre_D": [0.979, 0.951, 0.994], "pre_C": [0.984, 0.960, 0.996],
        "c_true": [0.375, 0.275, 0.510],
        "CFR_adj": [CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI],
        "external_case_factor": [EXT_MED, EXT_LO, EXT_HI],
        "external_death_rate": [EXT_D_MED, EXT_D_LO, EXT_D_HI],
        "temper_death_likelihood": TEMPER_D,
    },
    "n_draws": N, "seed": SEED, "ess": ess,
    "rho_C_quantiles": dict(zip([str(q) for q in QS], qC)),
    "rho_D_quantiles": dict(zip([str(q) for q in QS], qD)),
    "rho_C_median_unweighted": qC_unw[iM], "rho_D_median_unweighted": qD_unw[iM],
    "implied_true_cases_median": C_T / qC[iM],
    "implied_true_deaths_median": D_T / qD[iM],
    "implied_true_cfr": CFR_ADJ_MED * qC[iM] / qD[iM],
}
with open(DIAG_JSON, "w") as fh:
    json.dump(diag, fh, indent=1)
print("wrote %s" % DIAG_JSON)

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
