#!/usr/bin/env python3
# =========================================================================================
# UNDERREPORTING (ASCERTAINMENT) NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-10-27 ; information cutoff 2026-10-27T00:00Z
#
# PRESENT-STATE NOWCAST keyed to anchor_date.  NOT a +1..+4 forecast, not a forecast of
# counts / regime / spillover, and NOT the late-reporting (delay) task: reports still pending
# are NOT underreporting here.
#
# Estimand, per metric, DRC only:
#   reporting_rate  rho = (events EVER reported as laboratory-CONFIRMED, including reports that
#                          arrive after the anchor)
#                       / (TRUE symptomatic BDBV cases by symptom onset, or deaths among BDBV
#                          cases by date of death, occurring on or before anchor_date, whether
#                          or not ever tested)
#   underreporting_rate   = 1 - rho          underreporting_factor = 1 / rho
#
# METHOD
#   (a) CFR deconvolution / severity-based ascertainment, as in the Epiverse-TRACE `cfr` R
#       package (cfr::cfr_static / cfr::estimate_ascertainment), using the delay correction of
#       Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, PLoS ONE 2009;4(8):e6852:
#           u_T = sum_i c_i F(T-i) / sum_i c_i ;   CFR_adj = D_T / (C_T u_T)
#       u_T < 1 strips from the denominator the deaths among RECENTLY reported cases that have
#       not yet occurred or not yet been reported, so DELAY IS NOT READ AS UNDERREPORTING.
#   (b) mechanistic decomposition of the death channel
#           rho_D = [(1-f) rho_etc + f rho_out] * resid * pre_D
#   (c) coherence identity tying the two metrics (the standard inversion in (a) assumes deaths
#       are perfectly ascertained; this generalises it)
#           c_true = CFR_adj * rho_C / rho_D
#        => rho_C = (c_true / CFR_adj) * rho_D * (pre_C / pre_D)
#   (d) every judgment call is a NAMED parameter below, elicited as (median, 5th, 95th) and
#       sampled as a two-piece ("split") normal on the logit (bounded) or log (positive) scale,
#       so the median AND both stated bounds are reproduced exactly even when asymmetric.
#   (e) 300,000 joint Monte-Carlo draws; two external statements enter as tempered IMPORTANCE
#       WEIGHTS applied to the JOINT draw (never to one metric alone, which would break the
#       coherence identity).
#
# SAFETY BOUNDARY: population-level surveillance and epidemiology only.  Sample counts, test
# positivity and swab-per-alert ratios are used ONLY as aggregate surveillance-coverage
# indicators.  No laboratory, diagnostic, clinical-management or other protocol-like
# operational detail is read in, summarised, stored or used anywhere in this analysis.
#
# All current-outbreak counts come from in-repo files; every web input is cited in the
# accompanying reasoning file with a URL and a date.
# =========================================================================================
import csv
import datetime as dt
import json
import math
import os
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
CODE = os.path.join(REPO, "reasoning", "code")
CFR_JSON = os.path.join(CODE, "2026-10-27_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-10-27_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-10-27_full.csv")

FORECAST_DATE = "2026-10-27"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-10-27T00:00Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261027
rng = random.Random(SEED)
Z95 = 1.6448536269514722              # standard normal 95th percentile

QS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
      0.50,
      0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
HDR_TAIL = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
            "median",
            "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]


# -----------------------------------------------------------------------------------------
# helpers
# -----------------------------------------------------------------------------------------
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


def wquantiles(x, w, qs):
    """weighted quantiles by linear interpolation of the mid-point weighted CDF."""
    order = sorted(range(len(x)), key=lambda i: x[i])
    xs = [x[i] for i in order]
    ws = [w[i] for i in order]
    c = []
    run = 0.0
    for wi in ws:
        run += wi
        c.append(run)
    p = [(c[i] - 0.5 * ws[i]) / c[-1] for i in range(len(xs))]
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


# =========================================================================================
# STEP 1 -- ANCHOR AND CFR DECONVOLUTION  (every count from data/processed/)
# =========================================================================================
def d(s):
    return dt.date.fromisoformat(s)


rows = []
with open(SRC) as fh:
    for r in csv.DictReader(fh):
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        rec = r["national_cumulative_recovered_cases"].strip()
        iso = r["national_suspected_cases_in_isolation"].strip()
        if not c and not k:
            continue
        rows.append((r["date"], c, k, rec, iso))

# anchor_date = latest date on or before the cutoff on which the DRC series reports EITHER
# cumulative confirmed cases OR cumulative confirmed deaths.  Derived, never asserted.
cutoff_date = d(CUTOFF[:10])
cand = [x for x in rows if d(x[0]) <= cutoff_date]
ANCHOR = cand[-1][0]

use = []
for date, c, k, rec, iso in cand:
    if not c or not k:
        continue
    use.append((date, int(c), int(k), int(rec) if rec else None,
                int(iso) if iso else None))

prev_c = prev_k = -1
for date, c, k, _, _ in use:
    assert c >= prev_c and k >= prev_k and k <= c, "non-monotone / deaths>cases at " + date
    prev_c, prev_k = c, k

dates = [d(x[0]) for x in use]
C_T = float(use[-1][1])
D_T = float(use[-1][2])
assert use[-1][0] == ANCHOR, "anchor row must carry both cumulative columns"
rec_rows = [(x[0], x[3]) for x in use if x[3] is not None]
REC_SERIES, REC_ASOF = float(rec_rows[-1][1]), rec_rows[-1][0]
ISO_ANCHOR = use[-1][4]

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
# illness (context_summary.json).  5 d central; 3-10 d propagated into the CFR_adj prior, so
# the delay assumption is PROPAGATED rather than fixed.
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
print("recovered (series): %.0f as of %s ; suspected cases in isolation at anchor: %s"
      % (REC_SERIES, REC_ASOF, ISO_ANCHOR))
print("resolved-case CFR = %.4f ; outcome-known share = %.4f"
      % (D_T / (D_T + REC_SERIES), (D_T + REC_SERIES) / C_T))
for k, v in table.items():
    print("  delay %-8s u_T=%.4f  CFR_adj=%.4f" % (k, v["u_T"], v["cfr_adj"]))
print("central CFR_adj = %.4f  (range %.4f - %.4f over 3-10 d mean delay)"
      % (CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI))

# --- anchor-window arithmetic closure of the community / intra-CTE death split -------------
# INSP SitRep N.158-N.163 (reporting days 19-24 Oct 2026) as narrated in
# data/spread-summaries/spread_summary.json row 0.  The series carries a row for every one of
# the six days and every split is published, so NOTHING is imputed.
SPLIT = {"2026-10-19": (29, 15), "2026-10-20": (23, 18), "2026-10-21": (23, 18),
         "2026-10-22": (12, 18), "2026-10-23": (31, 15), "2026-10-24": (26, 12)}
# cumulative confirmed cases / deaths narrated in the same SitReps (closure check)
NARR_CUM = {"2026-10-18": (9552, 4602), "2026-10-19": (9637, 4646),
            "2026-10-20": (9704, 4687), "2026-10-21": (9765, 4727),
            "2026-10-22": (9816, 4757), "2026-10-23": (9876, 4803),
            "2026-10-24": (9964, 4841)}
by = {x[0]: x for x in use}
print("\nanchor-window closure of the daily community / intra-CTE death split:")
death_gap = 0
ser_ok = True
prev = NARR_CUM["2026-10-18"][1]
for ds in sorted(SPLIT):
    com, cte = SPLIT[ds]
    exp = prev + com + cte
    got = NARR_CUM[ds][1]
    ser = by[ds][2] if ds in by else None
    agree_ser = (ser is None) or (ser == got)
    ser_ok = ser_ok and agree_ser
    death_gap += abs(exp - got)
    flag = "OK" if (exp == got and agree_ser) else "GAP %+d" % (exp - got)
    print("  %s: %d + %d + %d = %d vs SitRep %d  series %s  %s"
          % (ds, prev, com, cte, exp, got, ("%d" % ser) if ser is not None else "(no row)",
             flag))
    prev = got
# SitRep N.160 (21 Oct) is internally inconsistent: its narrative gives 23 community + 18
# intra-CTE deaths = 41 on the day and 71 new confirmed cases (40 Ituri + 27 Nord-Kivu + 4
# Haut-Uele, and 71/580 = 12.3% positivity, so the narrative is self-consistent at 71), while
# its own cumulative totals advance 4,687 -> 4,727 (+40) and 9,704 -> 9,765 (+61).  The series
# takes the cumulative totals.  Those two documented departures -- 1 death and 10 cases, both
# on 21 Oct -- are the ONLY ones in the window and are asserted explicitly.
assert ser_ok, "narrated cumulative disagrees with the series on some day of the window"
print("  total death-narration gap over the window = %d unit(s) "
      "(the documented SitRep N.160 discrepancy of 21 Oct)" % death_gap)
assert death_gap <= 1

CASE_NEW = {"2026-10-19": 85, "2026-10-20": 67, "2026-10-21": 71, "2026-10-22": 51,
            "2026-10-23": 60, "2026-10-24": 88}
prevc = NARR_CUM["2026-10-18"][0]
case_gap = 0
for ds in sorted(CASE_NEW):
    exp = prevc + CASE_NEW[ds]
    got = NARR_CUM[ds][0]
    case_gap += abs(exp - got)
    prevc = got
print("  total new-confirmed-case narration gap over the window = %d unit(s) "
      "(same SitRep N.160 day)" % case_gap)
assert case_gap <= 10
assert by[ANCHOR][1] == NARR_CUM[ANCHOR][0] and by[ANCHOR][2] == NARR_CUM[ANCHOR][1]

com_win = sum(SPLIT[k][0] for k in SPLIT)
tot_win = sum(sum(SPLIT[k]) for k in SPLIT)
WIN_SHARE = com_win / tot_win
# Cumulative community-equivalent share g, carried forward from the 2026-10-20 run's
# g = 0.6120653848111476 at 4,602 deaths
# (reasoning/code/2026-10-20_underreporting-full_diagnostics.json).
G_PREV_SHARE, G_PREV_D = 0.6120653848111476, 4602.0
g_cum = (G_PREV_SHARE * G_PREV_D + com_win) / D_T
print("anchor-window (19-24 Oct) community share of confirmed deaths: %d/%d = %.4f  "
      "(11-18 Oct: 172/266 = 0.6466; 4-10 Oct 0.6441; 27 Sep-2 Oct 0.7039)"
      % (com_win, tot_win, WIN_SHARE))
print("cumulative community-equivalent share g = %.4f at %.0f deaths  (0.6121 at 4,602)"
      % (g_cum, D_T))

# --- direct swab-per-death-alert measurements in the anchor window (all in-repo) ------------
# INSP daily safe-burial reporting, data/npi-summaries/npi_summary.json (Ituri row idx 4;
# North Kivu / South Kivu row idx 70).  Ituri alert counts INCLUDE alerts carried over from the
# previous day (the convention used in every previous round); North Kivu's are NEW alerts, with
# the province's "expected deaths" (new + carried-over backlog) recorded separately.
# Ituri published no swab count for 22 Oct, so that day enters neither numerator nor
# denominator of the swab ratios (it does enter the safe-burial-coverage ratio).
ITURI_SWAB = {"2026-10-19": (86, 115), "2026-10-20": (53, 86), "2026-10-21": (50, 87),
              "2026-10-23": (47, 71), "2026-10-24": (56, 78)}
ITURI_SDB = {"2026-10-19": (85, 115), "2026-10-20": (54, 86), "2026-10-21": (51, 87),
             "2026-10-22": (47, 76), "2026-10-23": (47, 71), "2026-10-24": (56, 78)}
# bodies REACHED denominator (published 19-21 Oct this window)
ITURI_BODIES = {"2026-10-19": (86, 104), "2026-10-20": (53, 71), "2026-10-21": (50, 70)}
NK_SWAB = {"2026-10-19": (52, 53), "2026-10-20": (66, 67), "2026-10-21": (64, 76),
           "2026-10-22": (59, 61), "2026-10-23": (60, 64), "2026-10-24": (61, 61)}
# new alerts PLUS the carried-over backlog ("expected deaths"), for the days INSP states both
NK_EXPECTED = {"2026-10-19": (52, 93), "2026-10-20": (66, 111), "2026-10-21": (64, 133),
               "2026-10-22": (59, 106)}
it_s = sum(v[0] for v in ITURI_SWAB.values())
it_a = sum(v[1] for v in ITURI_SWAB.values())
it_b = sum(v[0] for v in ITURI_SDB.values())
it_ba = sum(v[1] for v in ITURI_SDB.values())
it_bs = sum(v[0] for v in ITURI_BODIES.values())
it_bd = sum(v[1] for v in ITURI_BODIES.values())
nk_s = sum(v[0] for v in NK_SWAB.values())
nk_a = sum(v[1] for v in NK_SWAB.values())
nk_es = sum(v[0] for v in NK_EXPECTED.values())
nk_e = sum(v[1] for v in NK_EXPECTED.values())
print("Ituri swab/alert 19-24 Oct      : %d/%d = %.4f  (11-18 Oct 544/754 = 0.7215)"
      % (it_s, it_a, it_s / it_a))
print("Ituri swab/BODY REACHED         : %d/%d = %.4f  (11-18 Oct 488/607 = 0.8040)"
      % (it_bs, it_bd, it_bs / it_bd))
print("Ituri safe-burial/alert         : %d/%d = %.4f  (11-18 Oct 516/754 = 0.6843)"
      % (it_b, it_ba, it_b / it_ba))
print("North Kivu swab/NEW alert (6 d) : %d/%d = %.4f  (11-18 Oct 381/381 = 1.0000)"
      % (nk_s, nk_a, nk_s / nk_a))
print("North Kivu swab/EXPECTED deaths : %d/%d = %.4f  [new + carried-over backlog] "
      "(11-18 Oct 0.5773)" % (nk_es, nk_e, nk_es / nk_e))
print("two-province pooled             : %d/%d = %.4f  (11-18 Oct 925/1135 = 0.8150)"
      % (it_s + nk_s, it_a + nk_a, (it_s + nk_s) / (it_a + nk_a)))

# --- national surveillance-throughput indicators of the window (context only, in-repo) ------
# context_summary.json: samples analysed and positives, alerts notified, validated suspects,
# referral and contact follow-up;  npi_summary.json: North Kivu community-alert generation and
# the share of North Kivu patients cared for OUTSIDE the dedicated network.
SAMPLES = [514, 462, 580, 545, 450, 512]
POSITIVES = [85, 67, 71, 51, 60, 88]
ALERTS = [3184, 3856, 4068]                       # 19, 20, 23 Oct -- the days INSP totals them
VALIDATED = [556, 663, 481, 451, 549, 424]
INVESTIGATED = [533, 656, 469, 410, 449, 375]
TRANSFERRED = [272, 293, 255, 261, 236, 237]
FOLLOWUP_PCT = [77.8, 79.7, 84.8, 89.1, 88.4, 87.1]
NK_EXPECTED_COMMUNITY_ALERTS = [(191, 650), (383, 650), (440, 650),
                                (496, 650), (445, 650), (445, 650)]
NK_OUTSIDE_NETWORK = [(177, 509), (148, 488), (137, 468),
                      (138, 477), (107, 447), (147, 495)]
ISOLATION = [1029, 1041, 1091, 1130, 1018, 1008]
REFERRED_PCT = [100.0 * TRANSFERRED[i] / INVESTIGATED[i] for i in range(len(TRANSFERRED))]
print("national samples/day %.1f (11-18 Oct 446.3, %+.1f%%); pooled positivity %.1f%% "
      "(11-18 Oct 16.1%%)" % (sum(SAMPLES) / len(SAMPLES),
                              100 * (sum(SAMPLES) / len(SAMPLES) / 446.25 - 1),
                              100 * sum(POSITIVES) / sum(SAMPLES)))
print("alerts/day %.0f on the three days INSP totals them (11-18 Oct 3,224); "
      "validated suspects/day %.0f (499)"
      % (sum(ALERTS) / len(ALERTS), sum(VALIDATED) / len(VALIDATED)))
print("investigation of validated suspects %.1f%% (11-18 Oct ~98%%), %d suspects left "
      "uninvestigated in the window"
      % (100 * sum(INVESTIGATED) / sum(VALIDATED), sum(VALIDATED) - sum(INVESTIGATED)))
print("referral of investigated suspects %.1f%% (11-18 Oct 47.0%%); contact follow-up %.1f%% "
      "(12-18 Oct 78.9%%)" % (sum(REFERRED_PCT) / len(REFERRED_PCT),
                              sum(FOLLOWUP_PCT) / len(FOLLOWUP_PCT)))
print("North Kivu expected community alerts notified %.1f%% (14-18 Oct 62.3%%); "
      "North Kivu patients cared for OUTSIDE the network %.1f%% (11-18 Oct ~26%%)"
      % (100 * sum(a for a, b in NK_EXPECTED_COMMUNITY_ALERTS)
         / sum(b for a, b in NK_EXPECTED_COMMUNITY_ALERTS),
         100 * sum(a for a, b in NK_OUTSIDE_NETWORK)
         / sum(b for a, b in NK_OUTSIDE_NETWORK)))
print("suspected cases in isolation (series) %.0f/day against 914 over 11-18 Oct (%+.1f%%)"
      % (sum(ISOLATION) / len(ISOLATION), 100 * (sum(ISOLATION) / len(ISOLATION) / 914.375 - 1)))

# =========================================================================================
# STEP 2 -- PRIORS.  Each is a named judgment call; the evidence is in the comment above it.
# =========================================================================================
# -----------------------------------------------------------------------------------------
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   OBSERVED cumulative community-equivalent share at this anchor g = 0.6116 (computed above).
#   INCIDENT share fell to 144/240 = 60.0% for 19-24 Oct, the lowest of the eight windows
#   measured, against 64.7% (11-18 Oct), 64.4% (4-10 Oct), 70.4% (27 Sep-2 Oct), 62.9%
#   (20-26 Sep), 61.7% (13-18 Sep), 68.3% (7-12 Sep) and 76.0% (31 Aug-5 Sep).  Still an
#   oscillation around the low-to-middle 60s rather than an established downward trend, and
#   this model has deliberately refused to chase the weekly number in every previous round.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (the missed
#   deaths are disproportionately the outside ones), so the median sits ABOVE g.
#   THE OFFSET IS TRIMMED AGAIN, +0.050 -> +0.048.  A death of a KNOWN patient cared for
#   outside a standards-compliant structure is labelled a community death but is COUNTED, not
#   missed, and that subset GREW this window: the share of North Kivu patients cared for in
#   health-care establishments that are not Ebola treatment or transit centres ran at 34.8,
#   30.3, 29.3, 28.9, 23.9 and 29.7% over 19-24 Oct (mean 29.6%) against about 26% over
#   11-18 Oct.  One health zone also reports a behavioural change in the same direction: the
#   Katwa surveillance pillar said on 21 Oct that the zone recorded fewer deaths outside health
#   facilities week on week and that people "no longer stay to die at home" (Radio Moto,
#   22 Oct 2026) -- unquantified, one zone, so directional only.
#   Pushing f UP, and the reason the offset is only trimmed by 0.002:
#     * a WHO figure relayed in the IRC community-perception release of 21 Oct 2026 states that
#       86% of Ebola deaths in NORTH KIVU occur in communities as patients delay seeking
#       treatment -- far above INSP's own North Kivu split (community 45 of 64 narrated deaths
#       over 21-24 Oct = 70.3%) and far above the national 60.0%;
#     * the outbreak's centre of gravity is MOVING towards North Kivu, which has the higher
#       community share: Ituri's share of cumulative confirmed cases fell 72.9% -> 72.0% across
#       the window while North Kivu took 44.3% of the new confirmations on 24 Oct at a
#       provincial case fatality of 56.1%, above the national average;
#     * two CLANDESTINE BURIALS were reported at Rughenda (Butembo, North Kivu) on 22-23 Oct,
#       the outlet stating they were carried out to escape examination by response teams;
#     * Bas-Uele still holds every isolated patient in ordinary health establishments and its
#       alert indicators were "not available" on 24 Oct; the eighth province, Nord-Ubangi, has
#       neither a treatment centre nor any isolation facility;
#     * confirmed patients remained outside care in four provinces (Tshopo 4-6 lost to view,
#       Alimbongo 3, Boma Mangbetu 1, Wapinda 1), and a confirmed case that had escaped from
#       Isiro DIED in the community at Rungu on 19 Oct -- the mechanism made explicit.
#   Net: g 0.6121 -> 0.6116 and the offset 0.050 -> 0.048, so f 0.662 -> 0.660; the lower bound
#   is WIDENED 0.575 -> 0.570 to carry the possibility that the fall to 60.0% is real.
F_MED, F_LO, F_HI = 0.660, 0.570, 0.748
f = prior_p(F_MED, F_LO, F_HI, N)

# -----------------------------------------------------------------------------------------
# rho_etc : capture of deaths INSIDE the treatment / transit network.
#   Deaths there are counted patient by patient and reconciled daily, and the narrated split
#   closes against the series on ALL SIX days of the window.  Against last round, however, the
#   closure is no longer exact: SitRep N.160 (21 Oct) narrates 41 deaths on the day while its
#   own cumulative advances by 40, a one-unit gap (and a ten-case gap on the same day).
#   Residual loss keeping the median below 1, and slightly larger than last week:
#     * ABSCONDING SPREAD FROM ONE PROVINCE TO FIVE.  Tshopo carried four to six confirmed
#       cases lost to view (19-21 Oct) and four still refusing hospitalisation on 23 Oct; a
#       confirmed case absconded from the Boma Mangbetu treatment centre (Haut-Uele, 23 Oct);
#       three patients had escaped at Alimbongo (North Kivu, 22 Oct); an isolated patient
#       escaped in Bas-Uele for want of nutritional support (23 Oct); and Nord-Ubangi's second
#       confirmed case escaped from the Wapinda general referral hospital (24 Oct).
#     * NORD-UBANGI, the eighth affected province, has NO Ebola treatment centre and NO
#       isolation facility at all (24 Oct), so detected patients cannot be held.
#     * North Kivu's beds for suspected cases were near saturation (90.1-97.9% across the
#       window), and Bas-Uele's 86-118 isolated suspects are held without nutritional support.
#   Improving: the Musienene centre continued to receive patients; Ituri's occupancy stayed at
#   38-49%; community opposition to building a treatment centre at Bulongo (Mutwanga) was
#   lifted on 22 Oct.
#   Independent corroboration of the small size of this loss: the epiforecasts joint fit
#   estimates an abscond fraction of about 0.010 (90% CrI 0.009-0.012).
#   NOTE the mechanism: over-saturation, non-compliant care and ABSCONDING raise f; they do NOT
#   lower rho_etc, because a death of a known, admitted patient is still counted.  rho_etc
#   moves only on the small residue of in-network deaths that never reach the national series.
#   Net: 0.953 -> 0.950, bounds 0.895 -> 0.890 and 0.989 -> 0.988.
E_MED, E_LO, E_HI = 0.950, 0.890, 0.988
rho_etc = prior_p(E_MED, E_LO, E_HI, N)

# -----------------------------------------------------------------------------------------
# rho_out : capture of deaths OUTSIDE the network (death alert -> post-mortem swab -> confirmed)
#   EVERY DIRECTLY MEASURED SWAB RATIO FELL THIS WINDOW -- five of five:
#    (a) Ituri swabs per safe-burial death alert, 19-24 Oct (22 Oct publishes no swab count):
#        292/437 = 0.668, DOWN from 544/754 = 0.722 and now BELOW the 0.696 of 4-10 Oct.
#    (a') Ituri swabs per BODY REACHED (the narrower denominator, published 19-21 Oct):
#        189/245 = 0.771, DOWN from 488/607 = 0.804.
#    (a'') North Kivu swabs per NEW alert: 362/382 = 0.948, DOWN from 381/381 = 1.000 -- the
#        province no longer swabs every new alert (one body refused at Vuhovi on 19 Oct and one
#        at Musienene on 20 Oct, both on community or family resistance).
#    (a''') two-province pooled on the same convention as every previous round: 654/819 =
#        0.799, DOWN from 925/1135 = 0.815.
#    (a'''') North Kivu swabs per EXPECTED death (new alerts plus the carried-over backlog, the
#        four days INSP states both): 241/443 = 0.544, DOWN from 0.577.  The backlog did NOT
#        clear this window (44, 57, 45 and 50 burials carried over), so the gap between the
#        flow measure and the stock measure persisted.
#    (b) NATIONAL SAFE-BURIAL COVERAGE REFRESHED AT LAST, and it moves the OTHER way: WHO's
#        weekly external situation report 23 (data to 19 Oct 2026) reports national safe and
#        dignified burial requests averaging about 180 a day in October against 140 in
#        September and the proportion COMPLETED rising from about 81% in early October to 95%
#        by 19 October (three-day moving average), against SR 19's 1,176 of 1,359 = 86.5% for
#        14-20 Sep.  It measures burial COMPLETION, not post-mortem swabbing, and it is flatly
#        inconsistent with the provincial numbers in the same reports (Ituri completed 340 of
#        513 alerts = 66.3% across this window), so it holds the UPPER tail open and does not
#        move the median.
#    (c) cumulative internal-consistency inversion
#        rho_out/rho_etc = [g/(1-g)]*[(1-f)/f] -> rho_out = 0.771 (printed below).
#    (d) floor -- this outbreak's own retrospective record review (Mongbwalu): 57 of 102 true
#        deaths notified = 0.559.
#   THE NEVER-ALERTED STAGE remains the larger, unmeasured loss.  Its one proxy was STABLE:
#   North Kivu notified 2,400 of the 3,900 community alerts expected of it over 19-24 Oct
#   (61.5%) against 62.3% over 14-18 Oct -- but the daily series is still violent (29.4%,
#   58.9%, 67.7%, 76.3%, 68.5%, 68.5%) and the 23 and 24 Oct community-engagement blocks are
#   identical line for line, which looks like a carried-forward block rather than two
#   measurements, so it is read directionally only.
#   Pulling DOWN: the two clandestine burials at Rughenda (22-23 Oct) carried out expressly to
#   evade response teams; a refusal of a safe and dignified burial at Legu (Haut-Uele, 22 Oct);
#   Bas-Uele carrying out NO safe burial at all on its three alerts of 19 Oct and transmitting
#   no alert data on 24 Oct; resistance at Bambu, Mangala, Fataki and Mandima on 24 Oct; North
#   Kivu's burial teams again working under security cover; a decontamination team assaulted at
#   Butsili/Butanuka (18 Oct) and another narrowly escaping assault at Kitaviro (22 Oct); and
#   at Bafwasende (Tshopo) sustained threats against the teams, the house of a community relay
#   burnt down (22 Oct) and a nurse killed on 24-25 Oct amid a "responders are poisoning the
#   water" rumour.
#   External benchmark on the same measurement (Dalziel et al. 2018, burial-swab records):
#   0.27-0.68 early, >=0.83 by about six months.
#   Net: last round's +0.010 -- flagged there as the most consequential judgment of the round --
#   is REVERSED, 0.645 -> 0.635, because every directly measured ratio fell back.  The lower
#   bound is widened 0.455 -> 0.450 on the clandestine burials and the violence against teams;
#   the upper bound comes in 0.795 -> 0.790 because the body-reached measurement fell, held up
#   only by WHO's refreshed national burial-completion figure.
O_MED, O_LO, O_HI = 0.635, 0.450, 0.790
rho_out = prior_p(O_MED, O_LO, O_HI, N)

# -----------------------------------------------------------------------------------------
# resid : residual NATIONAL reporting loss -- everything the two-channel split above does not
#   already capture (provinces or pillars not transmitting, suspects never tested, records not
#   consolidated into the national series).
#   IMPROVING, and this is the strongest set of case-finding gains of any round so far:
#     * CONTACT FOLLOW-UP RECOVERED AND THE EPICENTRE'S COLLAPSE ENDED.  National rate 77.8,
#       79.7, 84.8, 89.1, 88.4 and 87.1% over 19-24 Oct (mean 84.5%) against 78.9% over
#       12-18 Oct.  Within it Ituri went from 69.9% (18 Oct) to 92.8, 87.0, 86.2, 93.8 and
#       92.2%, and Bunia -- which ran at 24.9-27.7% in the previous window -- was 38.8% on
#       19 Oct and then stopped appearing among the critical zones at all.
#     * TESTING UP SHARPLY WHILE POSITIVITY FELL.  Samples analysed 514, 462, 580, 545, 450 and
#       512 (mean 510.5/day, +14.4% on 446.3) while pooled positivity fell 16.1% -> 13.8%.  A
#       wider net with a lower yield is the signature of reaching further into the suspect pool
#       rather than of simply confirming the already-obvious, and it is the single best
#       ascertainment signal in this window.
#     * Suspected cases held in isolation (the series' own column) rose from 914/day over
#       11-18 Oct to 1,053/day, +15.1%; validated suspects 499 -> 521/day; alerts 3,224 ->
#       3,703/day on the three days INSP totals them, and WHO records 23,290 alerts over
#       12-18 Oct, +26.1% on the preceding week.
#     * REFERRAL OF INVESTIGATED SUSPECTS IMPROVED for the first time in a month: 51.0, 44.7,
#       54.4, 63.7, 52.6 and 63.2% (mean 54.9%) against 47.0% over 11-18 Oct.
#   DETERIORATING, and the reason this is only a small rise:
#     * THE ALERT CASCADE BROKE DOWN AT THE END OF THE WINDOW.  Verification fell to 84.2% on
#       23 Oct (3,427 of 4,068), the shortfall concentrated in North Kivu, which carried 626
#       unverified alerts out of 2,074 including 972 carried over from the previous day.
#     * INVESTIGATION OF VALIDATED SUSPECTS STOPPED BEING NEAR-COMPLETE: 95.9, 98.9, 97.5,
#       90.9, 81.8 and 88.4% (pooled 92.6%), leaving 232 validated suspects uninvestigated in
#       six days against about 79 in the previous eight -- 85 of the 100 of 23 Oct and 34 of
#       the 49 of 24 Oct in North Kivu.
#     * PROVINCIAL COVERAGE OF THE NATIONAL TABLES SHRANK: the alert table covered six or seven
#       provinces on 19-20 Oct, five on 21-23 Oct and only FOUR on 24 Oct (Bas-Uele, Sud-Ubangi
#       and Tshopo all "not available"); Ituri's community-engagement reporting fell to 10 of
#       28 health zones (35.7%) on 24 Oct; Nord-Ubangi's 210 alerts of 20 Oct carried no
#       classification at all.
#     * A RESPONDER-PAY STRIKE SUSPENDED SURVEILLANCE ITSELF IN ONE ITURI ZONE.  Field providers
#       at Nia-Nia (Mambasa) declared an open-ended strike from 22-23 Oct suspending ALL
#       activities including epidemiological surveillance, risk communication and infection
#       prevention; the Rwampara (Bunia) collective gave a 48-hour ultimatum on 20 Oct; the
#       Bunia community-engagement actors were already on strike on 20 Oct.  Unlike last
#       round's governance shock this one is a measured interruption of case-finding, not a
#       potential one.
#     * INSP'S INTERNAL INCONSISTENCIES PERSIST: two different contact-follow-up numerators in
#       the same report on 23 Oct (32,023 vs 31,923 of 36,218); the contact denominator moving
#       28,067 -> 36,218 -> 37,552 across three days; Bas-Uele publishing the country's highest
#       follow-up rate (99.5%) on 24 Oct while transmitting no alert data at all.
#     * COMPOSITION SHIFT TOWARDS THE WORSE-ASCERTAINED PROVINCE: North Kivu took 44.3% of the
#       new confirmations on 24 Oct at a provincial case fatality of 56.1%.  A Research Square
#       preprint of 22 Oct 2026 puts the North Kivu-Ituri confirmed case-fatality gap at 24.4
#       percentage points (67.0% vs 42.7%) and states that case-ascertainment explanations are
#       fully consistent with the data, so weight is moving towards the province whose series
#       is the more severity-enriched.
#     * Last round's governance shock is unresolved (72 of 97 implementing structures still
#       barred pending financial accreditation), though INSP publicly reassured on the funds
#       mechanism on 20 Oct and no surveillance indicator visibly fell because of it.
#   Net: a SMALL RISE 0.910 -> 0.915.  The gains are large, measured and concentrated in case
#   finding (the epicentre's contact tracing, +14% testing at falling positivity, +15% suspects
#   isolated); the losses are real but concentrated in one province's alert backlog and in the
#   completeness of small-province reporting.  The lower bound is brought in only marginally
#   (0.815 -> 0.820) because the governance shock did not visibly bite over the following week,
#   and it stays wide because the Nia-Nia strike is an actual suspension of surveillance.
R_MED, R_LO, R_HI = 0.915, 0.820, 0.978
resid = prior_p(R_MED, R_LO, R_HI, N)

# -----------------------------------------------------------------------------------------
# pre_D / pre_C : the PRE-DECLARATION block -- events before the 15 May 2026 declaration that
#   never entered any series.  The block is fixed in ABSOLUTE size, so its SHARE falls as the
#   cumulative grows.  Carrying the previous rounds' absolute shortfalls forward:
#       deaths: 91.1 missed deaths ; 91.1 / 4,841 = 0.0188 -> pre_D 0.981
#       cases : 143.6 missed cases ; 143.6 / 9,964 = 0.0144 -> pre_C 0.986
#   NOTHING new enlarges the block this round, and one new estimate SHRINKS it: the epiforecasts
#   release of 23 Oct 2026 puts the outbreak start at 13-20 March 2026 (30% CrI), 28 February -
#   28 March (90%), LATER than the INRB preprint's late-February tMRCA, so the mechanical
#   shrinkage is applied without offset.
#   The absolute block stays anchored by this outbreak's own retrospective record review
#   (Mongbwalu: 45 community deaths for 1 Apr-14 May never notified, against 4 confirmed deaths
#   nationally on 14 May) and bounded above by the peer-reviewed back-calculation (Verheyden &
#   Mudogo, Int J Infect Dis, 8 Oct 2026, doi 10.1016/j.ijid.2026.109170): ~20-38 circulating
#   cases at the 15 May declaration.  45-100 missed deaths against 4,841 is 0.9-2.1%.
PD_MED, PD_LO, PD_HI = 0.981, 0.954, 0.995
PC_MED, PC_LO, PC_HI = 0.986, 0.963, 0.996
pre_D = prior_p(PD_MED, PD_LO, PD_HI, N)
pre_C = prior_p(PC_MED, PC_LO, PC_HI, N)

# -----------------------------------------------------------------------------------------
# CFR_adj : delay-adjusted CFR among ASCERTAINED cases (computed above from the series).  The
#   3 d and 10 d delay variants become the 90% bounds, so the delay assumption is propagated.
CFR_adj = prior_pos(CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, N)

# -----------------------------------------------------------------------------------------
# c_true : TRUE eventual CFR among ALL symptomatic BDBV cases (the denominator of this
#   estimand EXCLUDES asymptomatic / paucisymptomatic infection).
#   Benchmarks, all external and cited in the reasoning file:
#     * de Padua & Akhmetzhanov, Emerg Infect Dis 2026;32(10), doi 10.3201/eid3210.261175 --
#       the only BDBV CFR benchmark that is itself UNDER-ASCERTAINMENT-ADJUSTED, which is
#       exactly c_true: 31.4% (95% CrI 21.8-42.8) pre-intervention, 25.1% (16.3-34.6) post,
#       with case under-ascertainment about 15%.
#     * Pooled historical BDBV CFR 32.8% (95% CI 25.8-40.2), Izudi & Bajunirwe,
#       J Infect Public Health 2024;17(1):25-34; a half-century outbreak-level preprint puts
#       the pooled BDBV figure nearer 24%, which supports the lower tail.
#     * Wider ranges for the tails: 25-51% (Boatemaa et al., BMC Infect Dis, 9 Jul 2026),
#       US CDC MMWR 25-50% (11 Jun 2026) and 32-55% (10 Sep 2026).
#     * INTERNAL ANCHOR, REFRESHED THIS ROUND and still lag-confounded: WHO's key figures for
#       19 Oct 2026 put the best-ascertained subgroup, health-care workers, at 301 infections
#       and 48 deaths = 15.9%, against 245 and 47 (19.2%) on 4 Oct.  Infections grew 22.9% in
#       15 days while deaths grew 2.1%, so the fall is outcome-resolution lag; measuring the
#       48 deaths against the 245 infections of 15 days earlier gives 19.6%, essentially
#       unchanged.  Health workers also get the earliest care, so the subgroup CFR is a LOWER
#       bound on the population true CFR -- which the widened lower tail of 0.265 carries.
#     * NEW UPPER-SIDE CONSTRAINT FROM WITHIN THE OUTBREAK: the Research Square preprint of
#       22 Oct 2026 reports Ituri's confirmed case fatality at 42.7% against North Kivu's
#       67.0%, and states that case-ascertainment explanations are fully consistent with the
#       gap.  The better-ascertained province's own confirmed CFR of 0.427 is therefore an
#       upper bound on a well-ascertained CFR, and c_true must sit below it.
#     * Upper tail: two MODEL-BASED structural CFRs sit above every measured BDBV value --
#       the epiforecasts release of 23 Oct 2026 (CFR 0.46-0.52 at 30% CrI, 0.38-0.60 at 90%)
#       and the Institute for Disease Modeling preprint of 5 Oct (infection fatality ratio
#       0.46) -- but the latter uses the former as its latent-burden anchor, so they are one
#       piece of evidence, not two.  Both are admitted at the hi bound, not in the median.
#   Care-seeking evidence from inside the outbreak continues to accumulate and all of it says
#   the confirmed series is SEVERITY-ENRICHED rather than measuring the disease: the WHO AFRO
#   infodemic feature of 26 Oct 2026 documents a Bunia mother who self-medicated her child for
#   suspected malaria and then consulted a traditional healer after hearing that treatment
#   centres give lethal injections, the child dying 48 hours after finally reaching a facility;
#   the IRC perception survey of 21 Oct finds 85% of 80 respondents saying mistrust of
#   responders would keep them from seeking care; a Beni field account of 22 Oct describes
#   families keeping sick relatives at home and self-medicating; and INSP records village
#   committees identifying FIVE HIDDEN PATIENTS at Bakanja (Wamba) on 23 Oct, i.e. symptomatic
#   people withheld from the response who reached care only through community structures.
#   Net: median and both bounds HELD at 0.365 [0.265, 0.500] for the third round running.
CT_MED, CT_LO, CT_HI = 0.365, 0.265, 0.500
c_true = prior_p(CT_MED, CT_LO, CT_HI, N)

# =========================================================================================
# STEP 3 -- COMBINE
# =========================================================================================
rho_D = [0.0] * N
rho_C = [0.0] * N
for i in range(N):
    rd = ((1.0 - f[i]) * rho_etc[i] + f[i] * rho_out[i]) * resid[i] * pre_D[i]
    rc = (c_true[i] / CFR_adj[i]) * rd * (pre_C[i] / pre_D[i])
    rho_D[i] = min(max(rd, 1e-4), 1.0)
    rho_C[i] = min(max(rc, 1e-4), 1.0)

# --- external likelihood 1: stated / modelled detection, on the CASE factor 1/rho_C ---------
#  (a) WHO Secretariat, second IHR (2005) Emergency Committee meeting report (published
#      28 Aug 2026; indicators to 12 Aug): "the true size of the epidemic is 3 to 4 times
#      larger than reflected by surveillance data".  73 days stale at this anchor.  WHO
#      Disease Outbreak News DON622 of 23 Oct 2026 confirms that the SECOND meeting is still
#      the most recent Emergency Committee, so no newer official multiplier exists.
#  (b) Africa CDC, AP copy via ABC News, 2 Sep 2026: "the true number of cases may be three
#      times the recorded figure" -- 53 days stale.
#  (c) Africa CDC's Yap Boum, AP via The Canadian Press, 21 Aug 2026: 30-40% of cases detected,
#      a factor of 2.5-3.3 -- 65 days stale.
#  (d) epiforecasts BVDOutbreakSize joint Bayesian nowcast, RE-RUN AND REFRESHED: release of
#      23 Oct 2026 with data to 20 Oct 2026 (Zenodo DOI 10.5281/zenodo.23588453).  Cumulative
#      INFECTIONS 30% CrI 19,852-23,821, 60% 17,752-26,643, 90% 14,896-32,793 against the
#      9,704 confirmed cases of 20 Oct in the repo series, i.e. "roughly 1.5-3.4 times" and a
#      central multiplier of about 2.25.  Its denominator is INFECTIONS, and true symptomatic
#      cases cannot exceed infections, so 2.25 is an UPPER bound on the symptomatic-case
#      multiplier it implies.
#  (e) Institute for Disease Modeling / Gates Foundation preprint, 5 Oct 2026
#      (doi 10.64898/2026.09.29.26364338): PCR access probability 0.60 in laboratory-served
#      zones against 0.29 in unserved zones, a factor near 1.7-2.0.  NOT independent of (d).
#  (f) NEW, and weak: Geographical (26 Oct 2026, Olivia Acland) reports an ANONYMOUS doctor
#      suggesting official case counts are understated by three to four times, with the
#      magazine itself flagging the claim as unverified and giving no basis.  Directionally
#      consistent with (a) but carries almost no evidentiary weight.
#  Net: the one quantitative anchor that refreshed came back at about 2.25 ON INFECTIONS while
#  every official statement is a further seven days stale, and the within-window surveillance
#  signals are mixed (testing +14% at falling positivity against North Kivu's alert backlog and
#  a composition shift towards the worse-ascertained province).  So the median is shaded very
#  slightly, 2.70 -> 2.65, and the lower bound is widened 1.65 -> 1.60.
EXT_C_MED, EXT_C_LO, EXT_C_HI = 2.65, 1.60, 4.70

# --- external likelihood 2: epiforecasts implied DEATH factor 1/rho_D, TEMPERED -------------
#  Built from the SAME refreshed release (data to 20 Oct 2026): structural CFR 0.46-0.52 (30%
#  CrI) and 0.38-0.60 (90%) applied to cumulative infections 19,852-23,821 (30%) and
#  14,896-32,793 (90%), against the 4,687 confirmed deaths of 20 Oct in the repo series.
EPI_INF30 = (19852.0, 23821.0)
EPI_INF90 = (14896.0, 32793.0)
EPI_CFR30 = (0.46, 0.52)
EPI_CFR90 = (0.38, 0.60)
EPI_CONF_CASES, EPI_CONF_DEATHS, EPI_CUTOFF = 9704.0, 4687.0, "2026-10-20"
_inf_med = 0.5 * (EPI_INF30[0] + EPI_INF30[1])
_cfr_med = 0.5 * (EPI_CFR30[0] + EPI_CFR30[1])
EXT_D_MED = round((_cfr_med * _inf_med) / EPI_CONF_DEATHS, 2)
EXT_D_LO = round((EPI_CFR90[0] * EPI_INF90[0]) / EPI_CONF_DEATHS, 2)
EXT_D_HI = round((EPI_CFR90[1] * EPI_INF90[1]) / EPI_CONF_DEATHS, 2)
#  TEMPERED because (i) their cumulative infection count is prior-dominated -- their own
#  diagnostic says the fit moves it by -0.07 prior interquartile ranges against -1.14 for
#  outbreak age; (ii) their structural infection CFR of about 0.49 lies above the WHOLE
#  published BDBV benchmark range and above this outbreak's own best-ascertained subgroup
#  (health-care workers, 15.9% crude / ~19.6% lag-corrected), so the near-equality of case and
#  death ascertainment is an identifying assumption rather than a measurement; (iii) the
#  rendered summary this round does not publish expected_confirmed_deaths, so last round's
#  ~6% undershoot on precisely the death stream can be neither confirmed nor cleared; and
#  (iv) it is not independent of (d)/(e) in the case likelihood above.
#  THE FIFTH GROUND -- STALENESS -- IS GONE.  Last round the fit had not been re-run for three
#  weeks and was 21 days stale at the anchor, which is why the temper was cut to 0.25.  It has
#  now been re-run with data to 20 Oct, four days before this anchor, so the staleness discount
#  is removed and the temper is RAISED 0.25 -> 0.40.  It remains well below 1 because the other
#  four grounds stand.
EXT_D_TEMPER = 0.40
print("\nexternal DEATH likelihood rebuilt from the refreshed epiforecasts release "
      "(data to %s): factor median %.2f, 90%% [%.2f, %.2f], temper %.2f"
      % (EPI_CUTOFF, EXT_D_MED, EXT_D_LO, EXT_D_HI, EXT_D_TEMPER))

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

BASE = {"F": F_MED, "E": E_MED, "O": O_MED, "R": R_MED, "PD": PD_MED, "PC": PC_MED,
        "CA": CFR_ADJ_MED, "CT": CT_MED}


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
inv = (g_cum / (1 - g_cum)) * ((1 - F_MED) / F_MED) * E_MED
print("cumulative internal-consistency inversion gives rho_out = %.4f (prior median %.3f)"
      % (inv, O_MED))
sc = C_T / EPI_CONF_CASES
print("epiforecasts 30%% CrI on cumulative infections scaled to this anchor: %.0f - %.0f; "
      "implied corrected cases here = %.0f"
      % (EPI_INF30[0] * sc, EPI_INF30[1] * sc, C_T / qC[iM]))

SENS = [
    ("BASE", {}),
    ("c_true 0.159 (WHO 19 Oct health-worker crude, lag-confounded)", {"CT": 0.159}),
    ("c_true 0.196 (health-worker deaths vs the infections of 15 d earlier)", {"CT": 0.196}),
    ("c_true 0.251 (EID 2007 post-intervention, ascertainment-adjusted)", {"CT": 0.251}),
    ("c_true 0.314 (EID 2007 pre-intervention, ascertainment-adjusted)", {"CT": 0.314}),
    ("c_true 0.328 (pooled BDBV meta-analysis)", {"CT": 0.328}),
    ("c_true 0.427 (Ituri confirmed CFR, best-ascertained province)", {"CT": 0.427}),
    ("c_true 0.460 (IDM preprint infection fatality ratio)", {"CT": 0.460}),
    ("c_true 0.490 (epiforecasts structural infection CFR, 23 Oct release)", {"CT": 0.490}),
    ("CFR_adj at 3 d delay", {"CA": CFR_ADJ_LO}),
    ("CFR_adj at 10 d delay", {"CA": CFR_ADJ_HI}),
    ("f 0.570 (outside-network share low)", {"F": 0.570}),
    ("f 0.748 (outside-network share high)", {"F": 0.748}),
    ("rho_out 0.450 (widened floor)", {"O": 0.450}),
    ("rho_out 0.544 (NK swab per EXPECTED death, backlog as loss)", {"O": 0.544}),
    ("rho_out 0.559 (Mongbwalu record review)", {"O": 0.559}),
    ("rho_out 0.645 (last round's prior median)", {"O": 0.645}),
    ("rho_out 0.668 (measured Ituri swab/alert 19-24 Oct)", {"O": 0.668}),
    ("rho_out 0.771 (Ituri swab per BODY REACHED)", {"O": 0.771}),
    ("rho_out 0.799 (two-province pooled swab/alert)", {"O": 0.799}),
    ("rho_out 0.948 (North Kivu swab per NEW alert)", {"O": 0.948}),
    ("rho_out 0.950 (WHO SR 23 national burial COMPLETION by 19 Oct)", {"O": 0.950}),
    ("resid 1.0 (no residual reporting loss)", {"R": 1.0}),
    ("resid 0.820 (lower bound: strikes and the alert backlog bite)", {"R": 0.820}),
    ("resid 0.910 (last round's value)", {"R": 0.910}),
    ("no pre-declaration block", {"PD": 1.0, "PC": 1.0}),
]
print("\nsensitivity (deterministic medians, external likelihoods off):")
for name, kw in SENS:
    rc, rd = det(**kw)
    print("  %-66s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
          % (name, rc, 1 / rc, rd, 1 / rd))
print("  %-66s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("both external likelihoods dropped (MC medians)", qC_unw[iM], 1 / qC_unw[iM],
         qD_unw[iM], 1 / qD_unw[iM]))

logw_c = [split_lognormal_logpdf(1.0 / rho_C[i], EXT_C_MED, EXT_C_LO, EXT_C_HI)
          for i in range(N)]
mxc = max(logw_c)
wc = [math.exp(v - mxc) for v in logw_c]
qC_c = wquantiles(rho_C, wc, QS)
qD_c = wquantiles(rho_D, wc, QS)
print("  %-66s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("case likelihood only (death likelihood off)", qC_c[iM], 1 / qC_c[iM],
         qD_c[iM], 1 / qD_c[iM]))

# =========================================================================================
# STEP 4 -- CSV
# =========================================================================================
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
    "suspected_in_isolation_at_anchor": ISO_ANCHOR,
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
    "community_share_window_19Oct_24Oct": WIN_SHARE,
    "cumulative_community_equivalent_share_g": g_cum,
    "death_narration_gap_units": death_gap,
    "case_narration_gap_units": case_gap,
    "ituri_swab_per_alert": it_s / it_a,
    "ituri_swab_per_body_reached": it_bs / it_bd,
    "ituri_safeburial_per_alert": it_b / it_ba,
    "north_kivu_swab_per_new_alert": nk_s / nk_a,
    "north_kivu_swab_per_expected_death": nk_es / nk_e,
    "two_province_swab_per_alert": (it_s + nk_s) / (it_a + nk_a),
    "samples_per_day": sum(SAMPLES) / len(SAMPLES),
    "pooled_positivity": sum(POSITIVES) / sum(SAMPLES),
    "alerts_per_day_3days": sum(ALERTS) / len(ALERTS),
    "validated_suspects_per_day": sum(VALIDATED) / len(VALIDATED),
    "investigation_rate_pooled": sum(INVESTIGATED) / sum(VALIDATED),
    "suspects_left_uninvestigated": sum(VALIDATED) - sum(INVESTIGATED),
    "referral_pct_mean": sum(REFERRED_PCT) / len(REFERRED_PCT),
    "contact_followup_pct_mean": sum(FOLLOWUP_PCT) / len(FOLLOWUP_PCT),
    "nk_expected_community_alerts_pct": 100 * sum(a for a, b in NK_EXPECTED_COMMUNITY_ALERTS)
                                        / sum(b for a, b in NK_EXPECTED_COMMUNITY_ALERTS),
    "nk_cared_for_outside_network_pct": 100 * sum(a for a, b in NK_OUTSIDE_NETWORK)
                                        / sum(b for a, b in NK_OUTSIDE_NETWORK),
    "suspects_in_isolation_per_day": sum(ISOLATION) / len(ISOLATION),
    "rho_out_internal_consistency_inversion": inv,
    "priors": {
        "f": [F_MED, F_LO, F_HI], "rho_etc": [E_MED, E_LO, E_HI],
        "rho_out": [O_MED, O_LO, O_HI], "resid": [R_MED, R_LO, R_HI],
        "pre_D": [PD_MED, PD_LO, PD_HI], "pre_C": [PC_MED, PC_LO, PC_HI],
        "c_true": [CT_MED, CT_LO, CT_HI],
        "CFR_adj": [CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI],
        "external_case_factor": [EXT_C_MED, EXT_C_LO, EXT_C_HI],
        "external_death_factor": [EXT_D_MED, EXT_D_LO, EXT_D_HI],
        "external_death_temper": EXT_D_TEMPER,
    },
    "epiforecasts_release": {
        "release_date": "2026-10-23", "data_cutoff": EPI_CUTOFF,
        "infections_30CrI": list(EPI_INF30), "infections_90CrI": list(EPI_INF90),
        "cfr_30CrI": list(EPI_CFR30), "cfr_90CrI": list(EPI_CFR90),
        "confirmed_cases_at_cutoff": EPI_CONF_CASES,
        "confirmed_deaths_at_cutoff": EPI_CONF_DEATHS,
        "doi": "10.5281/zenodo.23588453",
    },
    "n_draws": N, "seed": SEED, "ess": ess,
    "rho_C_quantiles": dict(zip([str(q) for q in QS], qC)),
    "rho_D_quantiles": dict(zip([str(q) for q in QS], qD)),
    "rho_C_median_unweighted": qC_unw[iM],
    "rho_D_median_unweighted": qD_unw[iM],
    "rho_C_median_case_lik_only": qC_c[iM],
    "rho_D_median_case_lik_only": qD_c[iM],
    "deterministic_rho_C": dc, "deterministic_rho_D": dd,
    "implied_true_cases_median": C_T / qC[iM],
    "implied_true_deaths_median": D_T / qD[iM],
    "implied_true_cfr": CFR_ADJ_MED * qC[iM] / qD[iM],
    "epiforecasts_30CrI_scaled_to_anchor": [EPI_INF30[0] * sc, EPI_INF30[1] * sc],
}
with open(DIAG_JSON, "w") as fh:
    json.dump(diag, fh, indent=1)
print("wrote %s" % DIAG_JSON)
print("wrote %s" % CFR_JSON)

# =========================================================================================
# STEP 5 -- SELF-CHECK (re-reads the emitted CSV from disk and validates the contract)
# =========================================================================================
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
