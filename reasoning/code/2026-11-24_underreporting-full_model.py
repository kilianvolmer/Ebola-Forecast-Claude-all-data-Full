#!/usr/bin/env python3
# =========================================================================================
# UNDERREPORTING (ASCERTAINMENT) NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-11-24 ; information cutoff 2026-11-24T00:00Z
#
# PRESENT-STATE NOWCAST keyed to anchor_date.  NOT a +1..+4 forecast, not a forecast of
# counts / regime / spillover, and NOT the late-reporting (delay) task: reports still pending
# are NOT underreporting here.
#
# ESTIMAND, per metric:  of all TRUE BDBV cases (by symptom onset) and deaths (by date of
# death) in DRC occurring up to anchor_date, whether or not ever tested, the fraction EVER
# reported as a laboratory-confirmed case / death, INCLUDING reports that arrive after the
# anchor.
#
#   reporting_rate        rho  = ever reported / true          in (0, 1]
#   underreporting_rate        = 1 - rho                       in [0, 1)
#   underreporting_factor      = 1 / rho                       >= 1
#
# METHOD (unchanged in structure from the 2026-11-03 / -11-10 / -11-17 rounds)
#   (0) anchor + delay correction.  CFR deconvolution as in cfr::cfr_static /
#       cfr::estimate_ascertainment (Epiverse-TRACE), correction of Nishiura, Klinkenberg,
#       Roberts & Heesterbeek, PLoS ONE 2009;4(8):e6852:
#           u_T = sum_i c_i F(T-i) / sum_i c_i ;   CFR_adj = D_T / (C_T u_T)
#       u_T < 1 strips from the denominator the deaths among RECENTLY reported cases that have
#       not yet occurred / not yet been reported, so DELAY is not read as UNDERREPORTING.
#       The 3 d and 10 d delay variants become the 90% bounds of CFR_adj, so the delay
#       assumption is PROPAGATED, not fixed.
#
#   (a) DEATH channel -- mechanistic decomposition
#           rho_D = [ (1-f)*rho_etc + f*rho_out ] * resid * pre_D
#
#   (b) CASE channel -- coherence identity (generalises the textbook CFR inversion, which
#       assumes deaths are perfectly ascertained)
#           c_true = CFR_adj * rho_C / rho_D   =>   rho_C = (c_true/CFR_adj)*rho_D*(pre_C/pre_D)
#
#   (c) harm_D -- COUNT HARMONISATION (series / ever-reported, <= 1).  The CSV carries rho_D
#       on the EVER-REPORTED basis, which is the estimand.
#
#   (d) every judgment call is a NAMED parameter elicited as (median, 5th, 95th) and sampled
#       as a two-piece ("split") normal on the logit (bounded) or log (positive) scale.
#
#   (e) 300,000 joint Monte-Carlo draws; two external statements enter as tempered importance
#       weights on the JOINT draw.
#
# WHAT IS NEW THIS ROUND
#   * A FALSIFIABLE TEST for the narrated post-mortem swab counts.  On each reporting day the
#     national narrated swab total must be at least the number of community deaths CONFIRMED
#     BY POST-MORTEM SWAB that day.  18 and 19 Nov FAIL it (16 swabs against 24 confirmed
#     community deaths; 18 against 22), so their narrated swab counts are provably incomplete.
#     Last round the "robust" reading rested on eyeballing implausible days; this round it
#     rests on arithmetic.  The test is executed below, not asserted in prose.
#   * A NEW OFFICIAL ASCERTAINMENT ESTIMATE.  WHO Member State briefing deck of 11 Nov 2026
#     (modelled by the WHO Collaborating Centre at Imperial College London with INRB, data to
#     8 Nov 2026): 46% of infections detected nationally (45-48%).  The first agency figure in
#     about three months and the first ever with an explicit uncertainty range.
#
# SAFETY BOUNDARY: population-level surveillance and epidemiology only.  Sample counts, test
# positivity and swab-per-alert ratios are used ONLY as aggregate surveillance-coverage
# indicators.  No laboratory, diagnostic, clinical-management or other protocol-like
# operational detail is used anywhere in this script.  Items in data/web_research that are
# operational laboratory or clinical methodology (an assay-development preprint of 12 Nov
# 2026; a macaque-challenge preprint of 19 Nov 2026; a host-directed antiviral preprint of
# 19 Nov 2026; an antibody-titre preprint of 23 Nov 2026) were deliberately NOT opened,
# summarised or used, and nothing of that kind appears here.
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
CFR_JSON = os.path.join(CODE, "2026-11-24_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-11-24_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-11-24_full.csv")

FORECAST_DATE = "2026-11-24"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-11-24T00:00Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261124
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
# cumulative confirmed cases OR cumulative confirmed deaths.  DERIVED, never asserted: the
# runtime contract says the series extends to 2026-11-20 and the file is allowed to overrule.
cutoff_date = d(CUTOFF[:10])
cand = [x for x in rows if d(x[0]) <= cutoff_date]
ANCHOR = cand[-1][0]
CONTRACT_ANCHOR = "2026-11-20"
CONTRACT_C, CONTRACT_D = 11762.0, 5775.0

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

# --- the historical series gap at 2026-11-02 (INSP published no SitRep for that reporting
# day: the numbering runs N.171 for 1 Nov straight to N.173 for 3 Nov).  It is now almost
# three weeks behind the anchor and is handled by interpolating the cumulative case curve onto
# a daily grid before differencing, so the two-day 3 Nov block is spread over 2 and 3 Nov.
# THIS round's window (15-20 Nov) has NO gap: all six reporting days are narrated (N.185-190).
SERIES_DATES = set(x[0] for x in use)
assert "2026-11-02" not in SERIES_DATES, "the 2026-11-02 gap is expected and handled"
GAP_DATE = "2026-11-02"
WIN_DATES = ["2026-11-15", "2026-11-16", "2026-11-17", "2026-11-18", "2026-11-19",
             "2026-11-20"]
for _dd in WIN_DATES:
    assert _dd in SERIES_DATES, "this window must be gap-free: " + _dd

t0, tT = dates[0], d(ANCHOR)
ndays = (tT - t0).days + 1
obs_t = [(x - t0).days for x in dates]
obs_c = [float(x[1]) for x in use]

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
    """regularised lower incomplete gamma P(a, z).  scipy is not assumed to exist."""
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
# is confirmation->death, shorter than onset->death.  In-repo anchor: WHO reports a median
# 8 days onset->death with almost half of deaths in the first week of illness
# (data/context-summaries/context_summary.json).  5 d central; 3-10 d propagated.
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
print("cutoff %s -> anchor_date %s   (runtime contract said %s: %s)"
      % (CUTOFF, ANCHOR, CONTRACT_ANCHOR,
         "AGREES" if ANCHOR == CONTRACT_ANCHOR else "THE FILE WINS"))
print("C_T=%.0f confirmed cases   D_T=%.0f confirmed deaths   crude CFR=%.5f"
      % (C_T, D_T, crude))
print("  runtime-contract reference values %s / %s: %s"
      % (CONTRACT_C, CONTRACT_D,
         "AGREE" if (C_T == CONTRACT_C and D_T == CONTRACT_D) else "THE FILE WINS"))
print("recovered (series): %.0f as of %s ; suspected cases in isolation at anchor: %s"
      % (REC_SERIES, REC_ASOF, ISO_ANCHOR))
print("resolved-case CFR = %.4f ; outcome-known share = %.4f"
      % (D_T / (D_T + REC_SERIES), (D_T + REC_SERIES) / C_T))
print("series rows used: %d" % len(use))
for k, v in table.items():
    print("  delay %-8s u_T=%.4f  CFR_adj=%.4f" % (k, v["u_T"], v["cfr_adj"]))
print("central CFR_adj (SERIES basis) = %.4f  (range %.4f - %.4f over 3-10 d mean delay);"
      " delay inflates the apparent CFR by %+.1f%%"
      % (CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, 100 * (CFR_ADJ_MED / crude - 1)))

# --- anchor-window arithmetic closure of the community / intra-CTE death split -------------
# INSP SitReps N.185 (15 Nov) .. N.190 (20 Nov) as narrated in
# data/spread-summaries/spread_summary.json row 0 (national record).  All six reporting days
# carry both the new-case count and the community / treatment-centre death split.
SPLIT = {"2026-11-15": (18, 7), "2026-11-16": (20, 19), "2026-11-17": (34, 14),
         "2026-11-18": (24, 13), "2026-11-19": (22, 15), "2026-11-20": (17, 6)}
CASE_NEW = {"2026-11-15": 56, "2026-11-16": 72, "2026-11-17": 109, "2026-11-18": 67,
            "2026-11-19": 43, "2026-11-20": 39}
by = {x[0]: x for x in use}
WIN_START = "2026-11-14"
WIN_START_D = float(by[WIN_START][2])
WIN_START_C = float(by[WIN_START][1])

# Day-by-day closure.  The CASE narration closes exactly on all six days.  The DEATH narration
# closes exactly on five of six: 16 Nov narrates "39 confirmed deaths - 20 community and 19 in
# treatment centres" while the cumulative it prints the same day implies +37, so the narrated
# split OVERSHOOTS by 2 on that single day.  The discrepancy is recorded, not hidden, and the
# community-equivalent increment used for g is SCALED to the series increment below.
day_death_gap = {}
prevd = WIN_START
for k in WIN_DATES:
    dd_series = by[k][2] - by[prevd][2]
    dd_narr = sum(SPLIT[k])
    day_death_gap[k] = dd_narr - dd_series
    assert by[k][1] - by[prevd][1] == CASE_NEW[k], "case narration must close daily at " + k
    prevd = k
com_win = sum(SPLIT[k][0] for k in SPLIT)
cte_win = sum(SPLIT[k][1] for k in SPLIT)
tot_win = com_win + cte_win
series_d_inc = D_T - WIN_START_D
death_gap = int(tot_win - series_d_inc)
case_gap = int(abs(sum(CASE_NEW.values()) - (C_T - WIN_START_C)))
print("\nanchor-window closure (15-20 Nov) of the daily community / intra-CTE death split:")
print("  community %d + intra-CTE %d = %d against the series increment %.0f (gap %+d);"
      " narrated new confirmed cases %d against the series increment %.0f (gap %d)"
      % (com_win, cte_win, tot_win, series_d_inc, death_gap,
         sum(CASE_NEW.values()), C_T - WIN_START_C, case_gap))
print("  per-day death gaps: %s" % {k: v for k, v in day_death_gap.items() if v})
assert case_gap == 0, "the case narration must close exactly"
assert death_gap == 2 and day_death_gap["2026-11-16"] == 2, \
    "the only expected death-narration discrepancy is +2 on 16 Nov"
assert all(v == 0 for k, v in day_death_gap.items() if k != "2026-11-16")

WIN_SHARE = com_win / tot_win                 # incident community share, narrated basis
# Community-equivalent increment on the SERIES basis: the narrated community count scaled by
# (series increment / narrated total), so the 2-death overshoot of 16 Nov does not inflate g.
COM_EQUIV_INC = com_win * series_d_inc / tot_win
# Cumulative community-equivalent share g, carried forward from the 2026-11-17 run's
# g = 0.614790494312046 at 5,568 deaths
# (reasoning/code/2026-11-17_underreporting-full_diagnostics.json).
G_PREV_SHARE, G_PREV_D = 0.614790494312046, 5568.0
assert G_PREV_D == WIN_START_D, "the carried-forward g must be anchored at the window start"
g_cum = (G_PREV_SHARE * G_PREV_D + COM_EQUIV_INC) / D_T
WIN_SHARE_HIST = [0.760, 0.683, 0.617, 0.629, 0.704, 0.644, 0.647, 0.600, 0.668, 0.643,
                  0.596]
print("anchor-window (15-20 Nov) incident community share of confirmed deaths: %d/%d = %.4f"
      "  (previous eleven windows %s; mean %.3f)"
      % (com_win, tot_win, WIN_SHARE, WIN_SHARE_HIST,
         sum(WIN_SHARE_HIST) / len(WIN_SHARE_HIST)))
print("cumulative community-equivalent share g = (%.6f x %.0f + %.2f) / %.0f = %.6f"
      % (G_PREV_SHARE, G_PREV_D, COM_EQUIV_INC, D_T, g_cum))

# --- THE 29 OCTOBER ITURI DATA HARMONISATION: STILL OUT OF THE COUNT, NOW 20 DAYS -----------
# SitRep N.169 (reporting day 30 Oct) raised Ituri's cumulative deaths 3,436 -> 3,750
# (highlights; 3,769 in the provincial table) after a harmonisation covering 97% of the
# province's health zones, taking the nation to 5,372 (CFR 51.6%).  N.170 (31 Oct) reverted.
# Verified at the Ituri level for 31 Oct - 7 Nov (2026-11-10 round) and at the NATIONAL level
# for 8-14 Nov (2026-11-17 round).  This round the Ituri provincial trajectory is narrated
# daily again and has now OVERTAKEN the harmonised figure organically, with no step change:
# 3,751 (17 Nov), 3,770 (18 Nov), 3,783 (19 Nov), 3,791 (20 Nov).
ITURI_CUM_D = {"2026-11-17": 3751.0, "2026-11-18": 3770.0, "2026-11-19": 3783.0,
               "2026-11-20": 3791.0}
HARM_ITURI_PRE, HARM_ITURI_POST = 3436.0, 3750.0
HARM_BLOCK = HARM_ITURI_POST - HARM_ITURI_PRE
EVER_D_IF_REAL = D_T + HARM_BLOCK
HARM_RATIO_IF_REAL = D_T / EVER_D_IF_REAL
ITURI_CUM_D_ANCHOR = ITURI_CUM_D["2026-11-20"]
_prev = None
for k in sorted(ITURI_CUM_D):
    if _prev is not None:
        assert ITURI_CUM_D[k] >= _prev, "Ituri cumulative deaths must be monotone"
    _prev = ITURI_CUM_D[k]
assert ITURI_CUM_D_ANCHOR > HARM_ITURI_POST, \
    "the organic Ituri trajectory is expected to have overtaken the harmonised figure"
print("\nIturi cumulative confirmed deaths at the anchor (narrated): %.0f, i.e. %+.0f relative"
      " to the 30 Oct post-harmonisation highlight figure of %.0f -- the organic trajectory"
      " has overtaken it with no step change."
      % (ITURI_CUM_D_ANCHOR, ITURI_CUM_D_ANCHOR - HARM_ITURI_POST, HARM_ITURI_POST))
print("if the +%.0f block were real, ever-reported deaths would be %.0f and the series would"
      " carry %.4f of them (the floor of harm_D)"
      % (HARM_BLOCK, EVER_D_IF_REAL, HARM_RATIO_IF_REAL))

# --- direct swab-per-death-alert measurements in the anchor window (all in-repo) ------------
# INSP daily safe-burial reporting, data/npi-summaries/npi_summary.json (Ituri idx 4;
# North Kivu idx 70; Haut-Uele idx 119; Tshopo idx 112; Bas-Uele idx 182), cross-read against
# data/context-summaries/context_summary.json idx 70 (national burial roll-up) and idx 63.
#
# ITURI.  Unlike the previous window, the published completion percentages reproduce the
# published raw alert counts on every day on which both are given, so no denominator has to be
# derived.  That is asserted below.
ITURI_ALERTS = {"2026-11-15": 88, "2026-11-16": 122, "2026-11-17": 103, "2026-11-18": 88,
                "2026-11-19": 74, "2026-11-20": 87}
ITURI_BURIALS = {"2026-11-15": 71, "2026-11-16": 92, "2026-11-17": 66, "2026-11-18": 71,
                 "2026-11-19": 49, "2026-11-20": 59}
ITURI_PCT = {"2026-11-15": 0.807, "2026-11-16": 0.75, "2026-11-17": 0.64,
             "2026-11-20": 0.68}
ITURI_SWABS = {"2026-11-15": 64, "2026-11-16": 85, "2026-11-17": 69, "2026-11-18": 11,
               "2026-11-19": 10, "2026-11-20": 8}
ITURI_BODIES_REACHED = {"2026-11-15": 85, "2026-11-16": 107, "2026-11-17": 94}
for k, pc in ITURI_PCT.items():
    implied = ITURI_BURIALS[k] / pc
    assert abs(implied - ITURI_ALERTS[k]) <= 1.5, \
        "published completion %% must reproduce the raw alert count at " + k

# NORTH KIVU.
NK_ALERTS = {"2026-11-15": 77, "2026-11-16": 78, "2026-11-17": 95, "2026-11-18": 84,
             "2026-11-19": 67, "2026-11-20": 67}
NK_BURIALS = {"2026-11-15": 55, "2026-11-16": 57, "2026-11-17": 77, "2026-11-18": 72,
              "2026-11-19": 59, "2026-11-20": 64}
NK_SWABS = {"2026-11-15": 47, "2026-11-16": 53, "2026-11-17": 75, "2026-11-18": 5,
            "2026-11-19": 2, "2026-11-20": 59}
NK_PCT = {"2026-11-15": 0.714, "2026-11-16": 0.731, "2026-11-17": 0.811}
for k, pc in NK_PCT.items():
    assert abs(NK_BURIALS[k] / pc - NK_ALERTS[k]) <= 1.5, \
        "North Kivu completion %% must reproduce the raw alert count at " + k

# HAUT-UELE, TSHOPO, BAS-UELE, NORD-UBANGI: (swabs, alerts, burials) on the days published.
HU_SWAB = {"2026-11-15": (6, 7, 6), "2026-11-16": (3, 6, 4), "2026-11-17": (4, 7, 5),
           "2026-11-19": (5, 7, 6), "2026-11-20": (4, 5, 5)}
TSHOPO_SWAB = {"2026-11-15": (2, 11, 2), "2026-11-16": (5, 14, 1), "2026-11-17": (1, 11, 4),
               "2026-11-19": (0, 4, 1)}
BU_SWAB = {"2026-11-16": (1, 1, 0), "2026-11-20": (2, 5, 2)}
NU_SWAB = {"2026-11-19": (1, 2, 0)}

# --- THE FALSIFIABLE NARRATION TEST --------------------------------------------------------
# A community death enters the series only as a death CONFIRMED BY POST-MORTEM SWAB, so on any
# reporting day the national narrated swab total must be at least the day's confirmed community
# deaths.  Days that fail the test have provably incomplete narrated swab counts and cannot be
# used to measure swabbing coverage.
nat_swabs = {}
for k in WIN_DATES:
    s = ITURI_SWABS.get(k, 0) + NK_SWABS.get(k, 0)
    s += HU_SWAB.get(k, (0, 0, 0))[0] + TSHOPO_SWAB.get(k, (0, 0, 0))[0]
    s += BU_SWAB.get(k, (0, 0, 0))[0] + NU_SWAB.get(k, (0, 0, 0))[0]
    nat_swabs[k] = s
FAIL_DAYS = [k for k in WIN_DATES if nat_swabs[k] < SPLIT[k][0]]
print("\nfalsifiable narration test (national narrated swabs >= confirmed community deaths):")
for k in WIN_DATES:
    print("  %s  narrated swabs %3d   confirmed community deaths %2d   %s"
          % (k, nat_swabs[k], SPLIT[k][0], "FAIL" if k in FAIL_DAYS else "ok"))
assert FAIL_DAYS == ["2026-11-18", "2026-11-19"], \
    "the test is expected to fail on exactly 18 and 19 Nov"
# Province-level screen, applied ONLY on days the national test fails: a province whose
# narrated swabs are far below its own burials carried out that day is the one under-narrating.
DROP = {}
for prov, sw, bu in (("Ituri", ITURI_SWABS, ITURI_BURIALS), ("North Kivu", NK_SWABS,
                                                             NK_BURIALS)):
    DROP[prov] = [k for k in FAIL_DAYS if sw.get(k, 0) < 0.25 * bu.get(k, 1)]
print("  province-level screen on the failing days -> dropped: %s" % DROP)
assert DROP["Ituri"] == FAIL_DAYS and DROP["North Kivu"] == FAIL_DAYS

# Ituri's 20 Nov also fails the province screen (8 swabs against 59 burials) but the national
# test PASSES that day because North Kivu swabbed 59.  It is kept in the primary ROBUST measure
# and removed only in the ROBUST2 variant, which is reported and enters the sensitivity table.
ITURI_SUSPECT_EXTRA = [k for k in WIN_DATES
                       if k not in FAIL_DAYS
                       and ITURI_SWABS.get(k, 0) < 0.25 * ITURI_BURIALS.get(k, 1)]
assert ITURI_SUSPECT_EXTRA == ["2026-11-20"]


def pool(dicts, drop=()):
    s = a = b = 0
    for sw, al, bu in dicts:
        for k in al:
            if k in drop:
                continue
            s += sw.get(k, 0)
            a += al[k]
            b += bu.get(k, 0)
    return s, a, b


it_s, it_a, it_b = pool([(ITURI_SWABS, ITURI_ALERTS, ITURI_BURIALS)])
it_s_r, it_a_r, it_b_r = pool([(ITURI_SWABS, ITURI_ALERTS, ITURI_BURIALS)], DROP["Ituri"])
it_s_r2, it_a_r2, _ = pool([(ITURI_SWABS, ITURI_ALERTS, ITURI_BURIALS)],
                           DROP["Ituri"] + ITURI_SUSPECT_EXTRA)
it_bs = sum(ITURI_SWABS[k] for k in ITURI_BODIES_REACHED)
it_bd = sum(ITURI_BODIES_REACHED.values())
nk_s, nk_a, nk_b = pool([(NK_SWABS, NK_ALERTS, NK_BURIALS)])
nk_s_r, nk_a_r, nk_b_r = pool([(NK_SWABS, NK_ALERTS, NK_BURIALS)], DROP["North Kivu"])
hu_s = sum(v[0] for v in HU_SWAB.values())
hu_a = sum(v[1] for v in HU_SWAB.values())
ts_s = sum(v[0] for v in TSHOPO_SWAB.values())
ts_a = sum(v[1] for v in TSHOPO_SWAB.values())
bu_s = sum(v[0] for v in BU_SWAB.values())
bu_a = sum(v[1] for v in BU_SWAB.values())

POOL4 = (it_s + nk_s + hu_s + ts_s) / (it_a + nk_a + hu_a + ts_a)
POOL4R = (it_s_r + nk_s_r + hu_s + ts_s) / (it_a_r + nk_a_r + hu_a + ts_a)
POOL4R2 = (it_s_r2 + nk_s_r + hu_s + ts_s) / (it_a_r2 + nk_a_r + hu_a + ts_a)
POOL5 = (it_s + nk_s + hu_s + ts_s + bu_s) / (it_a + nk_a + hu_a + ts_a + bu_a)
POOL4_PREV = 0.6889226100151745        # 1-7 Nov, from the 2026-11-17 diagnostics
POOL4_PREVW = 0.4987190435525192       # 8-14 Nov FULL
POOL4_PREVW_R = 0.6733921815889029     # 8-14 Nov ROBUST
print("\nswab per death alert in the anchor window:")
print("  Ituri        FULL %d/%d = %.4f   ROBUST %d/%d = %.4f   ROBUST2 %d/%d = %.4f"
      % (it_s, it_a, it_s / it_a, it_s_r, it_a_r, it_s_r / it_a_r,
         it_s_r2, it_a_r2, it_s_r2 / it_a_r2))
print("  Ituri        swab / BODY REACHED %d/%d = %.4f (3 published days; 0.7784 last window)"
      % (it_bs, it_bd, it_bs / it_bd))
print("  Ituri        safe burials / alert %d/%d = %.4f  (0.6815 last window)"
      % (it_b, it_a, it_b / it_a))
print("  North Kivu   FULL %d/%d = %.4f   ROBUST %d/%d = %.4f"
      % (nk_s, nk_a, nk_s / nk_a, nk_s_r, nk_a_r, nk_s_r / nk_a_r))
print("  North Kivu   safe burials / alert %d/%d = %.4f" % (nk_b, nk_a, nk_b / nk_a))
print("  Haut-Uele    %d/%d = %.4f  (0.7333 last window)" % (hu_s, hu_a, hu_s / hu_a))
print("  Tshopo       %d/%d = %.4f  (0.0238 last window)" % (ts_s, ts_a, ts_s / ts_a))
print("  Bas-Uele     %d/%d = %.4f  (no burial at all last window)" % (bu_s, bu_a, bu_s / bu_a))
print("  FOUR-PROVINCE POOLED  FULL %.4f   ROBUST %.4f   ROBUST2 %.4f"
      "   (prev window %.4f / %.4f ; window before %.4f)"
      % (POOL4, POOL4R, POOL4R2, POOL4_PREVW, POOL4_PREVW_R, POOL4_PREV))
print("  FIVE-PROVINCE POOLED (incl. Bas-Uele) FULL %.4f" % POOL5)

# WHO external situation report 27, data to 15 Nov 2026: national safe-burial COMPLETION of
# REQUESTS, the independent measure.  NOTE that WHO's own weekly windows are not aligned with
# the earlier reading: report 25 gave 1,155/1,359 (85.0%) for 30 Oct - 5 Nov, while report 27
# gives epidemiological weeks 45 (2-8 Nov) and 46 (9-15 Nov).  The COMPARABLE week-on-week
# pair this round is therefore 90.4% -> 90.4%, i.e. FLAT at a level above the earlier window.
WHO_SDB_W46 = (1226.0, 1356.0)         # 9-15 Nov (epidemiological week 46)
WHO_SDB_W45 = (1247.0, 1379.0)         # 2-8 Nov  (epidemiological week 45)
WHO_SDB_30OCT_5NOV = (1155.0, 1359.0)  # from report 25, a non-aligned window
WHO_REFUSALS_W46, WHO_REFUSALS_W45 = 52.0, 151.0
WHO_SDB_PROV = {"Ituri": (679.0, 718.0), "North Kivu": (489.0, 555.0),
                "Haut-Uele": (35.0, 40.0), "Tshopo": (23.0, 37.0), "Bas-Uele": (0.0, 6.0)}
print("\nWHO independent national safe-burial COMPLETION: week 46 %.0f/%.0f = %.4f ;"
      " week 45 %.0f/%.0f = %.4f ; the non-aligned 30 Oct-5 Nov window %.0f/%.0f = %.4f ;"
      " refusals %.0f -> %.0f"
      % (WHO_SDB_W46[0], WHO_SDB_W46[1], WHO_SDB_W46[0] / WHO_SDB_W46[1],
         WHO_SDB_W45[0], WHO_SDB_W45[1], WHO_SDB_W45[0] / WHO_SDB_W45[1],
         WHO_SDB_30OCT_5NOV[0], WHO_SDB_30OCT_5NOV[1],
         WHO_SDB_30OCT_5NOV[0] / WHO_SDB_30OCT_5NOV[1],
         WHO_REFUSALS_W45, WHO_REFUSALS_W46))
for k, v in WHO_SDB_PROV.items():
    print("    %-11s %.0f/%.0f = %.4f" % (k, v[0], v[1], v[0] / v[1]))

# --- national surveillance-throughput indicators of the window (context only, in-repo) ------
# data/context-summaries/context_summary.json idx 18 (contacts), 19 (points of entry),
# 29 (laboratory backlog), 141 (post-mortem detection), 150 (Haut-Uele), 194 (pillar
# reporting), 209 (alert verification), 215 (isolation), 265 (positivity), 276 (laboratory
# network), 67 (unallocated deaths), 388 (rings).
SAMPLES = {"2026-11-15": 435, "2026-11-16": 488, "2026-11-19": 753, "2026-11-20": 625}
POSITIVES = {"2026-11-15": 56, "2026-11-16": 72, "2026-11-19": 43, "2026-11-20": 39}
for k in SAMPLES:
    assert POSITIVES[k] == CASE_NEW[k], "daily positives must equal the day's new confirmations"
SAMPLES_PREV, POSITIVITY_PREV = 591.7142857142857, 0.11009174311926606
ALERTS = {"2026-11-15": 2755, "2026-11-16": 4232}          # six transmitting provinces
DEATH_ALERTS = {"2026-11-15": 129, "2026-11-16": 159}
DEATH_ALERTS_PREV = 136.6
VALIDATED = {"2026-11-15": 368, "2026-11-16": 529}
INVESTIGATED = {"2026-11-15": 368, "2026-11-16": 529}
TRANSFERRED = {"2026-11-15": (162, 368), "2026-11-16": (263, 529), "2026-11-17": (245, 324),
               "2026-11-18": (271, 527), "2026-11-20": (292, 573)}
REFER_PREV = 0.49807749186631173
FOLLOWUP_PCT = {"2026-11-15": 85.1, "2026-11-16": 81.6, "2026-11-17": 82.6,
                "2026-11-18": 79.2, "2026-11-19": 85.3, "2026-11-20": 81.2}
WHO_FOLLOW_W46, WHO_FOLLOW_W45 = 82.9, 79.9      # WHO external situation report 27
WHO_FOLLOW_PREV_REPORTED = 80.6                  # report 25's reading, carried for the record
ISOLATION = [by[k][4] for k in WIN_DATES]

samples_day = sum(SAMPLES.values()) / len(SAMPLES)
positivity = sum(POSITIVES.values()) / sum(SAMPLES.values())
samples_per_confirmation = sum(SAMPLES.values()) / sum(POSITIVES.values())
SPC_PREV = 4142.0 / 456.0
refer = sum(v[0] for v in TRANSFERRED.values()) / sum(v[1] for v in TRANSFERRED.values())
print("\nnational surveillance throughput, anchor window (published days only):")
print("  samples analysed/day %.1f (prev %.1f) at pooled positivity %.4f (prev %.4f);"
      " SAMPLES PER CONFIRMED CASE %.2f against %.2f (%+.1f%%)"
      % (samples_day, SAMPLES_PREV, positivity, POSITIVITY_PREV,
         samples_per_confirmation, SPC_PREV,
         100 * (samples_per_confirmation / SPC_PREV - 1)))
print("  alerts notified/day %.0f ; death alerts/day %.1f (prev %.1f) ; validated/day %.1f ;"
      " investigation of validated suspects %.4f"
      % (sum(ALERTS.values()) / len(ALERTS),
         sum(DEATH_ALERTS.values()) / len(DEATH_ALERTS), DEATH_ALERTS_PREV,
         sum(VALIDATED.values()) / len(VALIDATED),
         sum(INVESTIGATED.values()) / sum(VALIDATED.values())))
print("  referral of investigated suspects %.4f (prev %.4f) ; WHO weekly contact follow-up"
      " %.1f%% (week 45 %.1f%%) ; suspects in isolation/day %.0f"
      % (refer, REFER_PREV, WHO_FOLLOW_W46, WHO_FOLLOW_W45,
         sum(ISOLATION) / len(ISOLATION)))

# =========================================================================================
# STEP 2 -- PRIORS.  Each is a named judgment call; the evidence is in the comment above it.
# =========================================================================================
# -----------------------------------------------------------------------------------------
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   OBSERVED cumulative community-equivalent share at this anchor g = computed above (0.6159).
#   Incident share 135/209 = 64.6% for 15-20 Nov, back up from the 59.6% of the previous
#   window and essentially on the twelve-window mean of 0.645.  The series keeps oscillating
#   about a flat level, which is why this model does not chase the weekly number.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (the missed
#   deaths are disproportionately the outside ones), so the median sits ABOVE g by a HELD
#   offset of +0.048.
#   EXTERNAL CROSS-CHECKS AT THIS ANCHOR, both about CONFIRMED deaths and so comparable with g
#   rather than with f:
#     * WHO press conference, 18 Nov 2026 (AFP via Arab News): two thirds of confirmed deaths
#       occurred OUTSIDE Ebola treatment centres; CongoQuotidien (20 Nov 2026) repeats it.
#       0.667 sits ABOVE g = 0.616, consistent with the sign of the offset.
#     * INSP itself, 20 Nov 2026: 17 of the day's 23 confirmed deaths (73.9%) were community
#       deaths (seven in Ituri, ten in North Kivu).
#     * AGAINST: AP copy of 15 Nov 2026 puts the share at about one third.  The discrepancy is
#       recorded in data/web_research/other_findings_summary.json (idx 106) as flagged and
#       unresolved; the two-thirds figure is the one the later sources repeat.
#   The counterweight that fixes the offset is unchanged in kind: a death of a KNOWN patient
#   cared for outside a standards-compliant structure is labelled a community death but is
#   COUNTED, not missed -- North Kivu's alert breakdowns show the size of that middle category
#   (15 Nov: of 57 alerts received, 20 from the community, 30 from health-care establishments
#   and seven from treatment or transit centres; 17 Nov: of 83 new alerts, 30 community, 48
#   health-care establishments, five treatment or transit centres).
#   Pushing f UP this round: every health facility in the Lwemba health area (Ituri) was shut
#   from 16 Nov after death threats, and seven of seventeen public centres and four private
#   posts are shut across Mambasa and Niania with one burned (Radio Okapi / MediaCongo,
#   20 Nov); a body that had tested positive was SEIZED from the burial team at Musienene
#   (18 Nov); bodies were left unsecured at Kalunguta, Musienene, Mutwanga and Vuhovi (20 Nov);
#   the lifeless body of a 14-year-old was intercepted at Apinaka with no swab taken (19 Nov);
#   civil society at Mambasa says residents still hide the sick and patients reach the centre
#   late (CongoQuotidien, 22 Nov); and about half of investigated suspects still fail to reach
#   a centre.
#   The PRO-CYCLICALITY caveat recorded last round still applies (g moves with rho_out), and
#   this round it works the other way: g rose and rho_out rose, so the drift is consistent.
#   The offset is a parameter: F_MED is DERIVED as g + F_OFFSET, not typed in.
F_OFFSET = 0.048
F_MED = round(g_cum + F_OFFSET, 3)
F_LO, F_HI = 0.577, 0.750
f = prior_p(F_MED, F_LO, F_HI, N)

# -----------------------------------------------------------------------------------------
# rho_etc : capture of deaths INSIDE the treatment / transit network.
#   Deaths there are counted patient by patient and reconciled daily.  This window the narrated
#   community / intra-CTE split closes EXACTLY on five of the six reporting days and overshoots
#   by two deaths on 16 Nov (asserted above) -- a 1.0% discrepancy on the window's 209 narrated
#   deaths, i.e. within the noise of the channel split rather than evidence about capture.
#   Residual loss keeping the median below 1: the Butembo and Katwa treatment and transit
#   centres were struck by a strike over two months of salary arrears; Isiro's treatment-centre
#   staff announced a "dry strike" from 21 Nov; a strike was reported at Tchomia on 18 Nov;
#   Bas-Uele still has no centralised treatment centre; Nord-Ubangi's Wapinda treatment centre
#   was only operationalised on 17 Nov and local actors say the zone has no isolation unit.
#   NOTE the mechanism: over-saturation, non-compliant care and ABSCONDING raise f; they do NOT
#   lower rho_etc, because a death of a known, admitted patient is still counted.
#   Net: median and bounds HELD at 0.950 [0.888, 0.988] for the fifth round.
E_MED, E_LO, E_HI = 0.950, 0.888, 0.988
rho_etc = prior_p(E_MED, E_LO, E_HI, N)

# -----------------------------------------------------------------------------------------
# rho_out : capture of deaths OUTSIDE the network (death alert -> post-mortem swab -> confirmed)
#   The two independent burial measurements DIVERGE again this round, and the INSP side is now
#   provably contaminated on two days:
#    (a) THE FALSIFIABLE TEST (executed above).  On 18 and 19 Nov the national narrated swab
#        total (16 and 18) is BELOW the number of community deaths confirmed by post-mortem
#        swab on the same day (24 and 22).  Those narrated counts are arithmetically impossible
#        and cannot measure coverage.  Ituri and North Kivu are the provinces under-narrating
#        on exactly those days (11 swabs against 71 burials and 5 against 72 on 18 Nov; 10
#        against 49 and 2 against 59 on 19 Nov).
#    (b) Four-province pooled swab/alert: FULL 0.470, ROBUST 0.621, ROBUST2 0.687 (ROBUST2 also
#        removes Ituri's 20 Nov, which fails the province screen but not the national test).
#        Against 0.499 FULL / 0.673 ROBUST last window.
#    (c) BURIALS PER ALERT ROSE in the epicentre, 0.682 -> 0.726, and North Kivu's is 0.821:
#        teams are reaching MORE of the bodies they are alerted to, not fewer.
#    (d) Ituri swab per BODY REACHED, the denominator-stable measure, 218/286 = 0.762 on the
#        three days that publish it, against 0.778 last window -- flat.
#    (e) WHO's INDEPENDENT weekly national burial COMPLETION is FLAT week-on-week at 90.4%
#        (weeks 45 and 46) and REFUSALS FELL 151 -> 52.  Its level is above the 85.0% that
#        report 25 gave for the non-aligned 30 Oct-5 Nov window, which is what drove last
#        round's cut.  Provincially: Ituri 94.6% (its best reading), Tshopo 62.2% recovering
#        from 34.7%, Haut-Uele 87.5%, North Kivu 88.1% (DOWN from 93.5%), Bas-Uele 0 of 6.
#    (f) CAPACITY WAS RESTORED WHERE IT HAD COLLAPSED: Tshopo's swab/alert 0.024 -> 0.200 after
#        three mobile burial teams (46 providers) were trained to 13 Nov and ECUMER training
#        was launched at Makiso-Kisangani on 18 Nov; Bas-Uele performed burials again (two of
#        five alerts on 20 Nov) after a window with none; community burial teams (ECUMERs) were
#        launched in Beni health zone.
#    (g) A national coverage claim appeared for the first time: about 90% of deaths now receive
#        safe burials (CongoQuotidien, 20 Nov 2026, from the 15 Nov joint partner statement).
#        No denominator and no as-of date, so it is used only to inform the UPPER bound.
#   AGAINST a larger restoration: North Kivu's WHO completion fell 93.5% -> 88.1%; a body that
#   had tested positive was seized from the burial team at Musienene; bodies were left
#   unsecured at Kalunguta, Musienene, Mutwanga and Vuhovi; Nord-Ubangi carried out neither of
#   its two alerts on 19 Nov; no intercepted body was swabbed or secured at the crossings of
#   North Kivu, South Kivu, Tshopo or Haut-Uele on 19 Nov; insecurity worsened sharply (the
#   Cantine-Aloya aftermath, >1,000 contacts lost and three confirmed cases unlocated;
#   health-facility closures at Lwemba, Mambasa and Niania); and the NEVER-ALERTED stage is
#   still unmeasured.
#    (h) cumulative internal-consistency inversion rho_out = [g/(1-g)]*[(1-f)/f]*rho_etc is
#        printed below.  It has sat ~0.15 above the prior median for several rounds and is a
#        STANDING TENSION: the inversion assumes the two channels differ only in capture,
#        whereas the out-of-network pool also contains deaths of already-KNOWN confirmed
#        patients (counted without a post-mortem swab), which biases it upward.  Reported, not
#        adopted.
#    (i) floor -- this outbreak's own retrospective record review (Mongbwalu): 57 of 102 true
#        deaths notified = 0.559.  External benchmark on the same measurement (Dalziel et al.
#        2018, burial-swab records): 0.27-0.68 early, >=0.83 by about six months.
#   SIZING.  Two calibrations of the prior median against the two measurement families, each
#   using the ratio the previous round's median bore to that family:
#        A: 0.615/0.6734 = 0.9134 of the pooled ROBUST measure -> 0.9134 x 0.6211 = 0.567
#           (or x 0.6866 = 0.627 on the ROBUST2 reading)
#        B: 0.615/0.8499 = 0.7236 of WHO's completion measure  -> 0.7236 x 0.9041 = 0.654
#   The bracket is therefore about 0.567-0.654 and its midpoint about 0.61-0.64.  The median is
#   set at 0.622, a PARTIAL (+0.007) restoration of last round's -0.020 cut: the headline INSP
#   deterioration is provably contaminated, burials per alert and refusals both improved, and
#   the provinces that had collapsed recovered -- but WHO's comparable pair is flat rather than
#   rising, North Kivu's completion fell, and insecurity is materially worse.
#   The LOWER bound comes in 0.430 -> 0.440 (the FULL pooled reading that the 0.430 tail was
#   widened for is now demonstrably incomplete), and the UPPER bound goes out 0.785 -> 0.795
#   (WHO's 90.4% completion and the partner statement's ~90% safe-burial coverage).
O_MED, O_LO, O_HI = 0.622, 0.440, 0.795
rho_out = prior_p(O_MED, O_LO, O_HI, N)

# -----------------------------------------------------------------------------------------
# resid : residual NATIONAL reporting loss -- everything the two-channel split does not already
#   capture (provinces or pillars not transmitting, suspects never tested, records never
#   consolidated into the national series).  It EXCLUDES the Ituri harmonisation block, which
#   harm_D carries separately, so the two are not double counted.
#   IMPROVING:
#     * SAMPLES PER CONFIRMED CASE rose 9.08 -> 10.96 (+20.7%): throughput is roughly flat
#       (575/day against 592) but positivity fell 11.0% -> 9.1%, so the net is genuinely wider
#       per case found.  This is the most direct available indicator of the "suspects never
#       tested" component and it has now improved for two consecutive windows.
#     * ALERT VERIFICATION 100% on both published days, with alert volume up sharply
#       (2,755 -> 4,232 in a single day, +54%) and INVESTIGATION OF VALIDATED SUSPECTS 100%.
#     * REFERRAL of investigated suspects rose 49.8% -> 53.1%.
#     * WHO'S COMPARABLE WEEKLY CONTACT FOLLOW-UP TURNED UP, 79.9% -> 82.9%, improving in every
#       province with a large workload (Tshopo 56.9% -> 78.1%, North Kivu 75.4% -> 78.8%).
#     * THE LABORATORY NETWORK CONSOLIDATED: WHO reports 30 laboratories with testing capacity
#       of which 27 report daily (15 Nov); all 15 of Ituri's laboratories functioned on 20 Nov
#       with no sample left in progress; Nord-Ubangi's laboratory came back on 15 Nov; a
#       treatment centre was operationalised at Wapinda and an isolation tent at Ngama.
#   DETERIORATING:
#     * HAUT-UELE TRANSMITTED NO ALERT DATA AT ALL on 17 and 20 Nov, its indicators carried as
#       zero, with only three of its 13 laboratories functional (23.1%); Africa CDC judges its
#       two new confirmations of 17 Nov "probably incomplete".  The national alert table again
#       covers only six of the eight affected provinces on most days.
#     * SUD-UBANGI transmitted no contact data on 15, 16 and 20 Nov and no point-of-entry data
#       on 18 Nov; Nord-Ubangi carried 16 samples over on 20 Nov.
#     * BAS-UELE'S LABORATORY is running without a cold chain, with premises overheating, and
#       declared seven of 19 samples non-conforming on 20 Nov, with 26 awaiting processing on
#       19 Nov.
#     * HEALTH FACILITIES CLOSED OUTRIGHT: every facility in the Lwemba health area from 16 Nov
#       after death threats; seven of seventeen public centres and four private posts shut
#       across Mambasa and Niania, one burned; Bafwasende suspended for over three weeks.
#     * MORE THAN 1,000 CONTACTS LOST to follow-up after the Cantine-Aloya attack, with three
#       confirmed cases unlocated; strikes over pay arrears spreading (Butembo, Katwa, Isiro,
#       Mambasa community health workers owed over four months).
#     * Ituri's community-engagement pillar reported from only 7-10 of its 28 affected health
#       zones (25-36%).
#   Net: 0.908 -> 0.911, i.e. essentially held with a marginal restoration.  The testing-
#   coverage and contact-follow-up signals have now moved the same way for two windows, which
#   is more than the "one-window throughput move" the standing lesson warns against; the
#   facility closures and the lost contacts are real but affect a small number of the 248
#   affected health areas and about 3% of the contacts under follow-up.
#   Bounds [0.812, 0.975].
R_MED, R_LO, R_HI = 0.911, 0.812, 0.975
resid = prior_p(R_MED, R_LO, R_HI, N)

# -----------------------------------------------------------------------------------------
# harm_D : COUNT HARMONISATION.  (series cumulative confirmed deaths at the anchor)
#          / (cumulative confirmed deaths EVER reported for events up to the anchor).
#   harm_D = 1.000 if the 314-death Ituri block of 29 Oct is spurious and nothing else is
#   unconsolidated; 5,775/6,089 = 0.948 if that block is wholly real.
#   The evidence has now run one way for three weeks:
#     * TWENTY consecutive reporting days with the block out of the count.
#     * THE ORGANIC ITURI TRAJECTORY HAS OVERTAKEN THE HARMONISED FIGURE WITH NO STEP: 3,751
#       (17 Nov), 3,770, 3,783, 3,791 (20 Nov) against the 3,750 highlighted on 30 Oct.  A
#       harmonisation that was real and still missing would have had to be re-applied by now.
#     * EXTERNAL TALLIES MATCH THE SERIES EXACTLY: TASS and Oeil d'Afrique (both 23 Nov 2026)
#       carry 11,762 confirmed cases and 5,775 deaths as of 20 Nov; Africa CDC's SitRep No. 177
#       (17 Nov) carries Ituri at 3,751, the same as INSP.
#     * the one precedent for a harmonisation that was REAL (22 Jul 2026, Ituri and North Kivu
#       databases integrated: cases 2,536 -> 2,905, deaths 1,033 -> 1,269) stuck immediately
#       and permanently in the repo series.
#   What keeps the median below 1.000:
#     * Contagion Live (22 Nov 2026), reporting US CDC figures as of 17 Nov, states that
#       SUSPECTED cases and deaths are TEMPORARILY EXCLUDED from the DRC's official counts
#       pending data standardisation and that the totals are therefore expected to change.
#     * Ituri's health-zone table of 20 Nov still carries 493 confirmed deaths "to be
#       allocated", unchanged since 16 Oct -- those deaths ARE in the national count, but the
#       backlog is what an unconsolidated reservoir looks like.
#     * ECDC still describes the DRC's confirmed cases and deaths as under continuous review
#       and harmonisation, and no comparable reconciliation has ever been run for North Kivu,
#       Haut-Uele, Tshopo or Bas-Uele, where INSP itself records low reporting of community
#       death alerts.
#     * WHO notes (15 Nov) that retrospectively added cases enter the cumulative totals only,
#       so the cumulative series is still absorbing back-dated records.
#   Net: 0.992 -> 0.994 [0.955, 0.9997].  The median now treats about one ninth of the Ituri
#   block (or an equivalent amount of unconsolidated data elsewhere) as real.
HM_MED, HM_LO, HM_HI = 0.994, 0.955, 0.9997
harm_D = prior_p(HM_MED, HM_LO, HM_HI, N)

# -----------------------------------------------------------------------------------------
# pre_D / pre_C : the PRE-DECLARATION block -- events before the 15 May 2026 declaration that
#   never entered any series.  The block is fixed in ABSOLUTE size, so its SHARE falls as the
#   cumulative grows; the medians below are DERIVED from the carried-forward absolute blocks,
#   not typed in.  Anchored by this outbreak's own retrospective record review (Mongbwalu:
#   45 community deaths for 1 Apr - 14 May never notified, against 4 confirmed deaths
#   nationally on 14 May) and bounded above by the peer-reviewed back-calculation (Verheyden &
#   Mudogo, Int J Infect Dis, 8 Oct 2026, doi 10.1016/j.ijid.2026.109170): ~20-38 circulating
#   cases at the 15 May declaration.  Nothing new enlarges the block this round; AP's six-month
#   coverage of 15 Nov restates that 43 deaths had already been recorded when the outbreak was
#   announced, which is the same evidence of prolonged undetected circulation already carried.
PRE_D_BLOCK, PRE_D_BLOCK_LO, PRE_D_BLOCK_HI = 91.1, 24.2, 222.7      # missed deaths
PRE_C_BLOCK, PRE_C_BLOCK_LO, PRE_C_BLOCK_HI = 143.6, 39.9, 368.7     # missed cases
PD_MED = round(D_T / (D_T + PRE_D_BLOCK), 3)
PD_HI = round(D_T / (D_T + PRE_D_BLOCK_LO), 3)
PD_LO = round(D_T / (D_T + PRE_D_BLOCK_HI), 3)
PC_MED = round(C_T / (C_T + PRE_C_BLOCK), 3)
PC_HI = round(C_T / (C_T + PRE_C_BLOCK_LO), 3)
PC_LO = round(C_T / (C_T + PRE_C_BLOCK_HI), 3)
pre_D = prior_p(PD_MED, PD_LO, PD_HI, N)
pre_C = prior_p(PC_MED, PC_LO, PC_HI, N)

# -----------------------------------------------------------------------------------------
# CFR_adj : delay-adjusted CFR among ASCERTAINED cases.  Computed above from the SERIES, then
#   divided by harm_D inside the loop to put it on the ever-reported basis.
CFR_adj_series = prior_pos(CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, N)

# -----------------------------------------------------------------------------------------
# c_true : TRUE eventual CFR among ALL symptomatic BDBV cases (this estimand's denominator
#   EXCLUDES asymptomatic / paucisymptomatic infection).
#   Benchmarks, all external and cited in the reasoning file:
#     * de Padua & Akhmetzhanov, Emerg Infect Dis 2026;32(10), doi 10.3201/eid3210.261175 --
#       the only BDBV CFR benchmark that is itself UNDER-ASCERTAINMENT-ADJUSTED, i.e. exactly
#       c_true: 31.4% (95% CrI 21.8-42.8) pre-intervention, 25.1% (16.3-34.6) post.
#     * Pooled historical BDBV CFR 32.8% (95% CI 25.8-40.2), Izudi & Bajunirwe,
#       J Infect Public Health 2024;17(1):25-34.
#     * Wider ranges for the tails: 25-51% (Boatemaa et al., BMC Infect Dis, 9 Jul 2026),
#       US CDC MMWR 25-50% (11 Jun 2026) and 32-55% (10 Sep 2026).
#     * INTERNAL ANCHOR: Africa CDC's end-October health-care-worker figures -- the best-
#       ascertained, earliest-treated subgroup -- 397/63 (15.9%) on the data of 25 Oct.  Still
#       not refreshed.  A LOWER bound on the population CFR, carried by the 0.265 tail.
#     * Upper tail: epiforecasts' structural infection CFR, in the build of 22 Nov 2026 (data
#       to 18 Nov), is 0.46-0.58 (60% CrI) and 0.41-0.64 (90%) -- still centred above the whole
#       published BDBV benchmark range, but the build now FAILS ITS CONVERGENCE CHECKS, so it
#       is admitted at the hi bound only and with less weight than before.
#     * NEW COHERENCE CHECK.  The WHO Member State deck of 11 Nov 2026 (Imperial College London
#       WHO Collaborating Centre with INRB, data to 8 Nov) puts national infection detection at
#       46%.  Combined with the series at 8 Nov and this model's death channel, that implies an
#       infection fatality ratio of about 0.35 (printed below) -- squarely consistent with a
#       symptomatic-case CFR of 0.365, since symptomatic cases are a subset of infections.
#   Care-seeking evidence from inside the outbreak continues to say the confirmed series is
#   severity-enriched: about half of investigated suspects reached a centre; eight of Ituri's
#   84 new admissions on 17 Nov were already in an advanced phase; civil society at Mambasa
#   reports that residents hide the sick and patients arrive late (22 Nov); North Kivu's
#   post-mortem positivity ran 27-37% against 4-22% among living suspects; and Africa CDC's
#   restated 80% of new cases detected outside health surveillance (15 Nov) has not been
#   revised.
#   Net: median and both bounds HELD at 0.365 [0.265, 0.500] for the SEVENTH round running.
CT_MED, CT_LO, CT_HI = 0.365, 0.265, 0.500
c_true = prior_p(CT_MED, CT_LO, CT_HI, N)

# =========================================================================================
# STEP 3 -- COMBINE
# =========================================================================================
rho_D = [0.0] * N          # EVER-REPORTED basis (what the CSV carries)
rho_C = [0.0] * N
rho_D_ser = [0.0] * N      # SERIES basis (only for the external death likelihood/diagnostics)
for i in range(N):
    rd = ((1.0 - f[i]) * rho_etc[i] + f[i] * rho_out[i]) * resid[i] * pre_D[i]
    cfr_er = CFR_adj_series[i] / harm_D[i]
    rc = (c_true[i] / cfr_er) * rd * (pre_C[i] / pre_D[i])
    rho_D[i] = min(max(rd, 1e-4), 1.0)
    rho_C[i] = min(max(rc, 1e-4), 1.0)
    rho_D_ser[i] = min(max(rd * harm_D[i], 1e-4), 1.0)

# --- external likelihood 1: stated / modelled detection, on the CASE factor 1/rho_C ---------
#  (a) WHO Member State briefing deck, 11 Nov 2026, apps.who.int/gb/MSPI/pdf_files/2026/11/
#      Item1_11-11.pdf (accessed 24 Nov 2026): modelled estimates attributed to the WHO
#      Collaborating Centre at Imperial College London with INRB, data as of 8 Nov 2026.
#      NATIONAL 46% OF INFECTIONS DETECTED (45-48%) -> factor 2.17 (2.08-2.22).  Regionally:
#      Greater Bunia 55% (1.82), Central Ituri 45% (2.22), Haut-Uele and Nia Nia 33% (3.03),
#      Nord-Kivu 45% (2.22).  THE FIRST AGENCY ASCERTAINMENT FIGURE IN ABOUT THREE MONTHS and
#      the first ever with an explicit uncertainty range.  Its denominator is INFECTIONS, so it
#      is an UPPER bound on the symptomatic-case multiplier.  Note that the deck's own
#      "observed cumulative cases" of 10,100 does not match the repo series at 8 Nov (10,990),
#      so the PROPORTION, not the implied absolute, is what is used.
#  (b) epiforecasts BVDOutbreakSize joint Bayesian nowcast, RE-READ at this cutoff: stable
#      build last updated 22 Nov 2026 with data to 18 Nov 2026.  Cumulative INFECTIONS 60% CrI
#      20,103-29,059 and 90% CrI 16,990-34,648 against the 11,680 confirmed cases of 18 Nov in
#      the repo series, i.e. the page's own "roughly 1.5-3.0 times" and a log-central multiplier
#      of about 2.07, UP from 1.98 a week ago.  Also an UPPER bound, for the same reason.
#      CAVEAT CARRIED: the joint fit FAILS its convergence checks (worst R-hat 1.12 against a
#      1.05 threshold, lowest bulk effective sample size 17 against 100) and the page itself
#      calls the estimates provisional.
#  (c) WHO Secretariat, second IHR (2005) Emergency Committee meeting report (published
#      28 Aug 2026; indicators to 12 Aug): "the true size of the epidemic is 3 to 4 times
#      larger than reflected by surveillance data".  101 days stale at this anchor.  THE THIRD
#      EMERGENCY COMMITTEE MET ON 17 NOV 2026 and the PHEIC was maintained on 18 Nov (WHO
#      Disease Outbreak News, 20 Nov 2026), WITHOUT ANY RESTATED MULTIPLIER; updated Temporary
#      Recommendations are still pending.  Two natural milestones in a row have now passed
#      without an agency repeating a case multiplier.
#  (d) Africa CDC, AP copy via ABC News, 2 Sep 2026: "the true number of cases may be three
#      times the recorded figure" -- 83 days stale.  Africa CDC's Yap Boum, AP via The Canadian
#      Press, 21 Aug 2026: 30-40% of cases detected, a factor of 2.5-3.3 -- 95 days stale.
#  (e) Institute for Disease Modeling / Gates Foundation preprint, 5 Oct 2026 (PCR access
#      probability 0.60 in laboratory-served zones against 0.29 in unserved zones, a factor
#      near 1.7-2.0).  NOT independent of (b).
#  (f) Geographical, 26 Oct 2026: an ANONYMOUS doctor suggesting counts are understated three
#      to four times, flagged unverified by the magazine itself; almost no evidentiary weight.
#  ELICITATION.  Mean of the two live model anchors = (2.17 + 2.07)/2 = 2.12, both of them
#  upper bounds on the symptomatic factor; mean of the stale official statements = about 3.1.
#  A 0.7/0.3 weighting towards the live anchors gives 0.7 x 2.12 + 0.3 x 3.1 = 2.41, and the
#  one-sided character of the model anchors argues for sitting at or just below that.
#  Net: median 2.50 -> 2.40, lower bound 1.57 -> 1.60 (both live models now floor the factor
#  near 1.45-1.72), upper bound 4.50 -> 4.20 (two live anchors cap it near 2.2 while the stale
#  official 3-4x keeps the tail open).
EXT_C_MED, EXT_C_LO, EXT_C_HI = 2.40, 1.60, 4.20
EXT_C_TEMPER = 1.0   # full weight: it rests on TWO sources, one of them official and
#                      uncertainty-quantified, and it is the only statement about the case
#                      stream.  Named so that the judgment is explicit.
IMPERIAL_DETECTED = (0.46, 0.45, 0.48)
IMPERIAL_ASOF = "2026-11-08"

# --- external likelihood 2: epiforecasts implied DEATH factor, TEMPERED ---------------------
#  Built from the SAME build (last updated 22 Nov 2026, data to 18 Nov 2026): structural CFR
#  0.46-0.58 (60% CrI) and 0.41-0.64 (90%) applied to cumulative infections 20,103-29,059 (60%)
#  and 16,990-34,648 (90%), against the 5,715 confirmed deaths of 18 Nov in the repo series.
#  Its target is the REPORTED SERIES, so it is evaluated at 1/rho_D_series.  The centres are
#  GEOMETRIC means of the 60% interval, because the likelihood is specified on the log scale.
EPI_INF60 = (20103.0, 29059.0)
EPI_INF90 = (16990.0, 34648.0)
EPI_CFR60 = (0.46, 0.58)
EPI_CFR90 = (0.41, 0.64)
EPI_CONF_CASES, EPI_CONF_DEATHS, EPI_CUTOFF = 11680.0, 5715.0, "2026-11-18"
assert by[EPI_CUTOFF][1] == EPI_CONF_CASES, \
    "the epiforecasts confirmed-case anchor must match the repo series"
EPI_DEATHS_FROM_SERIES = float(by[EPI_CUTOFF][2])       # the page does not publish deaths
assert EPI_DEATHS_FROM_SERIES == EPI_CONF_DEATHS
_inf_med = math.sqrt(EPI_INF60[0] * EPI_INF60[1])
_cfr_med = math.sqrt(EPI_CFR60[0] * EPI_CFR60[1])
EPI_MULT = _inf_med / EPI_CONF_CASES
EXT_D_MED = round((_cfr_med * _inf_med) / EPI_CONF_DEATHS, 2)
EXT_D_LO = round((EPI_CFR90[0] * EPI_INF90[0]) / EPI_CONF_DEATHS, 2)
EXT_D_HI = round((EPI_CFR90[1] * EPI_INF90[1]) / EPI_CONF_DEATHS, 2)
#  TEMPERED because (i) their cumulative infection count is prior-dominated (the model's own
#  diagnostic put the data move at -0.07 prior interquartile ranges); (ii) their structural
#  infection CFR sits above the whole published BDBV benchmark range and far above this
#  outbreak's own best-ascertained subgroup, so the near-equality of case and death
#  ascertainment it implies is an identifying assumption rather than a measurement; (iii) the
#  rendered summary reports no stream-specific ascertainment fraction and no expected confirmed
#  deaths, so the death stream cannot be validated; (iv) it is not independent of (b)/(e) in the
#  case likelihood above; and -- NEW THIS ROUND -- (v) THE FIT FAILS ITS OWN CONVERGENCE CHECKS
#  (worst R-hat 1.12 against a 1.05 threshold, lowest bulk effective sample size 17 against a
#  threshold of 100, one divergent transition in 2,000 draws; the exports fit is worse at
#  R-hat 1.41 with 360 divergences) and the page states the estimates should be treated as
#  provisional.  Ground (v) is a new and strong reason to down-weight, so the temper is CUT
#  0.35 -> 0.25.  Staleness is NOT a ground: the build was re-run on 22 Nov with data to 18 Nov.
EXT_D_TEMPER = 0.25
print("\nexternal DEATH likelihood rebuilt from the epiforecasts build of 22 Nov (data to %s):"
      " factor median %.2f, 90%% [%.2f, %.2f], temper %.2f"
      % (EPI_CUTOFF, EXT_D_MED, EXT_D_LO, EXT_D_HI, EXT_D_TEMPER))
print("external CASE likelihood: median %.2f, 90%% [%.2f, %.2f], temper %.2f"
      "  (live anchors: Imperial/INRB %.2f, epiforecasts %.2f)"
      % (EXT_C_MED, EXT_C_LO, EXT_C_HI, EXT_C_TEMPER,
         1.0 / IMPERIAL_DETECTED[0], EPI_MULT))

logw = [0.0] * N
for i in range(N):
    lw = EXT_C_TEMPER * split_lognormal_logpdf(1.0 / rho_C[i], EXT_C_MED, EXT_C_LO, EXT_C_HI)
    lw += EXT_D_TEMPER * split_lognormal_logpdf(1.0 / rho_D_ser[i],
                                                EXT_D_MED, EXT_D_LO, EXT_D_HI)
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
qH = wquantiles(harm_D, w, QS)

iM = QS.index(0.50)
i05, i95 = QS.index(0.05), QS.index(0.95)

BASE = {"F": F_MED, "E": E_MED, "O": O_MED, "R": R_MED, "PD": PD_MED, "PC": PC_MED,
        "CA": CFR_ADJ_MED, "CT": CT_MED, "HM": HM_MED}


def det(**kw):
    p = dict(BASE)
    p.update(kw)
    rd = ((1 - p["F"]) * p["E"] + p["F"] * p["O"]) * p["R"] * p["PD"]
    rc = (p["CT"] / (p["CA"] / p["HM"])) * rd * (p["PC"] / p["PD"])
    return rc, rd


dc, dd = det()
print("\n=== STEP 3: combine (DRC) ===")
print("priors in force: f=%.3f [%.3f, %.3f] (= g %.4f + offset %.3f), rho_etc=%.3f, "
      "rho_out=%.3f, resid=%.3f, harm_D=%.3f, pre_D=%.3f, pre_C=%.3f, c_true=%.3f, "
      "CFR_adj(series)=%.4f"
      % (F_MED, F_LO, F_HI, g_cum, F_OFFSET, E_MED, O_MED, R_MED, HM_MED, PD_MED, PC_MED,
         CT_MED, CFR_ADJ_MED))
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
CFR_ER_MED = CFR_ADJ_MED / qH[iM]
print("posterior harm_D median %.4f -> CFR_adj on the ever-reported basis %.4f "
      "(series basis %.4f)" % (qH[iM], CFR_ER_MED, CFR_ADJ_MED))
IMPLIED_CFR = CFR_ER_MED * qC[iM] / qD[iM]
print("implied true CFR = CFR_adj(ER) * rho_C/rho_D = %.4f  (pooled BDBV benchmark "
      "0.258-0.402)" % IMPLIED_CFR)
EVER_D_MED = D_T / qH[iM]
print("implied corrected totals for CONTEXT: cases %.0f (90%% %.0f-%.0f); deaths %.0f "
      "(90%% %.0f-%.0f)  [deaths use the ever-reported base %.0f, not the series %.0f]"
      % (C_T / qC[iM], C_T / qC[i95], C_T / qC[i05],
         EVER_D_MED / qD[iM], (D_T / qH[i05]) / qD[i95], (D_T / qH[i95]) / qD[i05],
         EVER_D_MED, D_T))
print("  the same deaths median read off the SERIES anchor alone: %.0f" % (D_T / qD[iM]))
need = qD[iM] / (BASE["R"] * BASE["PD"])
print("closure: posterior rho_D implies (1-f)rho_etc + f*rho_out = %.4f -> at f=%.3f, "
      "rho_etc=%.3f that is rho_out = %.4f"
      % (need, BASE["F"], BASE["E"], (need - (1 - BASE["F"]) * BASE["E"]) / BASE["F"]))
inv = (g_cum / (1 - g_cum)) * ((1 - F_MED) / F_MED) * E_MED
inv_win = (WIN_SHARE / (1 - WIN_SHARE)) * ((1 - F_MED) / F_MED) * E_MED
print("cumulative internal-consistency inversion gives rho_out = %.4f (prior median %.3f);"
      " the INCIDENT-window version gives %.4f (8-14 Nov 0.7121)" % (inv, O_MED, inv_win))

# --- coherence of the two live external anchors with this model's death channel -------------
# Imperial/INRB put infection detection at 46% on the data of 8 Nov.  Taking the repo series at
# that date and this model's posterior death reporting rate, the implied INFECTION fatality
# ratio is printed; a symptomatic-case CFR must sit at or above it, which is the check on
# c_true = 0.365.
IMP_C, IMP_D = float(by[IMPERIAL_ASOF][1]), float(by[IMPERIAL_ASOF][2])
imp_inf = IMP_C / IMPERIAL_DETECTED[0]
imp_true_d = (IMP_D / qH[iM]) / qD[iM]
print("Imperial/INRB coherence check at %s: series %.0f cases / %.0f deaths; at 46%% infection"
      " detection that is %.0f infections, and at this model's rho_D %.0f true deaths, i.e. an"
      " infection fatality ratio of %.4f (c_true prior %.3f must sit at or above it: %s)"
      % (IMPERIAL_ASOF, IMP_C, IMP_D, imp_inf, imp_true_d, imp_true_d / imp_inf, CT_MED,
         "OK" if CT_MED >= imp_true_d / imp_inf else "TENSION"))
sc = C_T / EPI_CONF_CASES
print("epiforecasts 60%% CrI on cumulative INFECTIONS scaled to this anchor: %.0f - %.0f "
      "(log-central %.0f); implied corrected symptomatic cases here = %.0f"
      % (EPI_INF60[0] * sc, EPI_INF60[1] * sc, _inf_med * sc, C_T / qC[iM]))
print("Imperial/INRB infection count scaled to this anchor: %.0f" % (C_T / IMPERIAL_DETECTED[0]))

# internal check on how harm_D propagates.
rc_a, rd_a = det(HM=HM_LO)
rc_b, rd_b = det(HM=HM_HI)
print("harm_D propagation check: rho_D %.6f -> %.6f across harm_D %.4f -> %.4f (unchanged, as"
      " required); rho_C %.6f -> %.6f, ratio %.6f against the harm_D ratio %.6f"
      % (rd_a, rd_b, HM_LO, HM_HI, rc_a, rc_b, rc_b / rc_a, HM_HI / HM_LO))
assert abs(rd_a - rd_b) < 1e-12
assert abs((rc_b / rc_a) - (HM_HI / HM_LO)) < 1e-9

SENS = [
    ("BASE", {}),
    ("c_true 0.159 (WHO 19 Oct health-worker crude, lag-confounded)", {"CT": 0.159}),
    ("c_true 0.251 (EID 2026 post-intervention, ascertainment-adjusted)", {"CT": 0.251}),
    ("c_true 0.314 (EID 2026 pre-intervention, ascertainment-adjusted)", {"CT": 0.314}),
    ("c_true 0.328 (pooled BDBV meta-analysis)", {"CT": 0.328}),
    ("c_true %.3f (epiforecasts structural infection CFR, 22 Nov build)" % _cfr_med,
     {"CT": round(_cfr_med, 3)}),
    ("CFR_adj at 3 d delay", {"CA": CFR_ADJ_LO}),
    ("CFR_adj at 10 d delay", {"CA": CFR_ADJ_HI}),
    ("harm_D %.4f (the 29 Oct Ituri block is spurious)" % HM_HI, {"HM": HM_HI}),
    ("harm_D 0.992 (last round's value)", {"HM": 0.992}),
    ("harm_D %.3f (the 29 Oct Ituri block is wholly real)" % HARM_RATIO_IF_REAL,
     {"HM": HARM_RATIO_IF_REAL}),
    ("f %.3f (outside-network share low)" % F_LO, {"F": F_LO}),
    ("f %.3f (outside-network share high)" % F_HI, {"F": F_HI}),
    ("rho_out %.3f (widened floor)" % O_LO, {"O": O_LO}),
    ("rho_out %.4f (FULL four-province pooled swab/alert, 15-20 Nov)" % POOL4, {"O": POOL4}),
    ("rho_out %.4f (ROBUST pooled, failing days removed)" % POOL4R, {"O": POOL4R}),
    ("rho_out %.4f (ROBUST2 pooled, Ituri 20 Nov also removed)" % POOL4R2, {"O": POOL4R2}),
    ("rho_out 0.559 (Mongbwalu record review)", {"O": 0.559}),
    ("rho_out 0.615 (last round's value)", {"O": 0.615}),
    ("rho_out %.4f (Ituri swab per BODY REACHED, 15-17 Nov)" % (it_bs / it_bd),
     {"O": it_bs / it_bd}),
    ("rho_out %.4f (WHO national burial COMPLETION, week 46)"
     % (WHO_SDB_W46[0] / WHO_SDB_W46[1]), {"O": WHO_SDB_W46[0] / WHO_SDB_W46[1]}),
    ("resid 1.0 (no residual reporting loss)", {"R": 1.0}),
    ("resid %.3f (lower bound: the strikes, closures and lab failures bite)" % R_LO,
     {"R": R_LO}),
    ("resid 0.908 (last round's value)", {"R": 0.908}),
    ("no pre-declaration block", {"PD": 1.0, "PC": 1.0}),
]
print("\nsensitivity (deterministic medians, external likelihoods off):")
for name, kw in SENS:
    rc, rd = det(**kw)
    print("  %-72s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
          % (name, rc, 1 / rc, rd, 1 / rd))
print("  %-72s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("both external likelihoods dropped (MC medians)", qC_unw[iM], 1 / qC_unw[iM],
         qD_unw[iM], 1 / qD_unw[iM]))

logw_c = [EXT_C_TEMPER * split_lognormal_logpdf(1.0 / rho_C[i], EXT_C_MED, EXT_C_LO, EXT_C_HI)
          for i in range(N)]
mxc = max(logw_c)
wc = [math.exp(v - mxc) for v in logw_c]
qC_c = wquantiles(rho_C, wc, QS)
qD_c = wquantiles(rho_D, wc, QS)
print("  %-72s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("case likelihood only (death likelihood off)", qC_c[iM], 1 / qC_c[iM],
         qD_c[iM], 1 / qD_c[iM]))
logw_d = [EXT_D_TEMPER * split_lognormal_logpdf(1.0 / rho_D_ser[i], EXT_D_MED, EXT_D_LO,
                                                EXT_D_HI) for i in range(N)]
mxd = max(logw_d)
wd = [math.exp(v - mxd) for v in logw_d]
qC_d = wquantiles(rho_C, wd, QS)
qD_d = wquantiles(rho_D, wd, QS)
print("  %-72s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("death likelihood only (case likelihood off)", qC_d[iM], 1 / qC_d[iM],
         qD_d[iM], 1 / qD_d[iM]))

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
    "table": table, "central_cfr_adj_series": CFR_ADJ_MED,
    "cfr_adj_lo": CFR_ADJ_LO, "cfr_adj_hi": CFR_ADJ_HI,
    "historical_series_gap_date": GAP_DATE,
    "window_gap_deaths": death_gap, "window_gap_cases": case_gap,
    "per_day_death_narration_gap": day_death_gap,
    "harmonisation_block_deaths": HARM_BLOCK,
    "ever_reported_deaths_if_block_real": EVER_D_IF_REAL,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
    "ituri_cumulative_deaths_narrated": ITURI_CUM_D,
}
with open(CFR_JSON, "w") as fh:
    json.dump(cfr_out, fh, indent=1)

diag = {
    "forecast_date": FORECAST_DATE, "cutoff": CUTOFF, "country": COUNTRY,
    "anchor_date": ANCHOR, "anchor_cases": C_T, "anchor_deaths": D_T,
    "crude_cfr": crude, "cfr_adj_series_median": CFR_ADJ_MED,
    "cfr_adj_90": [CFR_ADJ_LO, CFR_ADJ_HI],
    "cfr_adj_ever_reported_median": CFR_ER_MED,
    "community_share_window_15Nov_20Nov": WIN_SHARE,
    "community_equivalent_increment_series_basis": COM_EQUIV_INC,
    "cumulative_community_equivalent_share_g": g_cum,
    "death_narration_gap_units": death_gap,
    "case_narration_gap_units": case_gap,
    "narration_test_national_swabs": nat_swabs,
    "narration_test_failing_days": FAIL_DAYS,
    "narration_test_dropped_province_days": DROP,
    "ituri_20Nov_fails_province_screen_only": ITURI_SUSPECT_EXTRA,
    "harmonisation_block_deaths": HARM_BLOCK,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
    "ituri_cumulative_deaths_at_anchor": ITURI_CUM_D_ANCHOR,
    "ituri_swab_per_alert": it_s / it_a,
    "ituri_swab_per_alert_robust": it_s_r / it_a_r,
    "ituri_swab_per_alert_robust2": it_s_r2 / it_a_r2,
    "ituri_swab_per_body_reached": it_bs / it_bd,
    "ituri_safeburial_per_alert": it_b / it_a,
    "north_kivu_swab_per_alert": nk_s / nk_a,
    "north_kivu_swab_per_alert_robust": nk_s_r / nk_a_r,
    "north_kivu_safeburial_per_alert": nk_b / nk_a,
    "haut_uele_swab_per_alert": hu_s / hu_a,
    "tshopo_swab_per_alert": ts_s / ts_a,
    "bas_uele_swab_per_alert": bu_s / bu_a,
    "four_province_pooled_swab_per_alert": POOL4,
    "four_province_pooled_swab_per_alert_robust": POOL4R,
    "four_province_pooled_swab_per_alert_robust2": POOL4R2,
    "five_province_pooled_swab_per_alert": POOL5,
    "four_province_pooled_prev_window_full": POOL4_PREVW,
    "four_province_pooled_prev_window_robust": POOL4_PREVW_R,
    "who_national_burial_completion_wk46": WHO_SDB_W46[0] / WHO_SDB_W46[1],
    "who_national_burial_completion_wk45": WHO_SDB_W45[0] / WHO_SDB_W45[1],
    "who_national_burial_completion_30Oct_5Nov": (WHO_SDB_30OCT_5NOV[0]
                                                  / WHO_SDB_30OCT_5NOV[1]),
    "who_burial_refusals_wk45_wk46": [WHO_REFUSALS_W45, WHO_REFUSALS_W46],
    "who_burial_completion_by_province_wk46":
        {k: v[0] / v[1] for k, v in WHO_SDB_PROV.items()},
    "samples_per_day": samples_day,
    "samples_per_day_prev": SAMPLES_PREV,
    "pooled_positivity": positivity,
    "pooled_positivity_prev": POSITIVITY_PREV,
    "samples_per_confirmed_case": samples_per_confirmation,
    "samples_per_confirmed_case_prev": SPC_PREV,
    "alerts_per_day": sum(ALERTS.values()) / len(ALERTS),
    "death_alerts_per_day": sum(DEATH_ALERTS.values()) / len(DEATH_ALERTS),
    "death_alerts_per_day_prev": DEATH_ALERTS_PREV,
    "validated_suspects_per_day": sum(VALIDATED.values()) / len(VALIDATED),
    "investigation_rate_pooled": sum(INVESTIGATED.values()) / sum(VALIDATED.values()),
    "referral_rate_pooled": refer,
    "referral_rate_prev": REFER_PREV,
    "contact_followup_pct_mean_noncomparable": (sum(FOLLOWUP_PCT.values())
                                                / len(FOLLOWUP_PCT)),
    "who_weekly_contact_followup_wk46": WHO_FOLLOW_W46,
    "who_weekly_contact_followup_wk45": WHO_FOLLOW_W45,
    "who_weekly_contact_followup_as_reported_last_round": WHO_FOLLOW_PREV_REPORTED,
    "suspects_in_isolation_per_day": sum(ISOLATION) / len(ISOLATION),
    "rho_out_internal_consistency_inversion_cumulative": inv,
    "rho_out_internal_consistency_inversion_window": inv_win,
    "priors": {
        "f": [F_MED, F_LO, F_HI], "f_offset_on_g": F_OFFSET,
        "rho_etc": [E_MED, E_LO, E_HI],
        "rho_out": [O_MED, O_LO, O_HI], "resid": [R_MED, R_LO, R_HI],
        "harm_D": [HM_MED, HM_LO, HM_HI],
        "pre_D": [PD_MED, PD_LO, PD_HI], "pre_C": [PC_MED, PC_LO, PC_HI],
        "c_true": [CT_MED, CT_LO, CT_HI],
        "CFR_adj_series": [CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI],
        "external_case_factor": [EXT_C_MED, EXT_C_LO, EXT_C_HI],
        "external_case_temper": EXT_C_TEMPER,
        "external_death_factor": [EXT_D_MED, EXT_D_LO, EXT_D_HI],
        "external_death_temper": EXT_D_TEMPER,
    },
    "imperial_inrb_deck": {
        "published": "2026-11-11", "data_asof": IMPERIAL_ASOF,
        "national_detected": list(IMPERIAL_DETECTED),
        "implied_factor": 1.0 / IMPERIAL_DETECTED[0],
        "implied_factor_90": [1.0 / IMPERIAL_DETECTED[2], 1.0 / IMPERIAL_DETECTED[1]],
        "regional_detected": {"Greater Bunia": 0.55, "Central Ituri": 0.45,
                              "Haut-Uele and Nia Nia": 0.33, "Nord-Kivu": 0.45},
        "deck_observed_cases_national": 10100.0,
        "repo_series_cases_same_date": IMP_C,
        "implied_infection_fatality_ratio_with_this_model": imp_true_d / imp_inf,
        "url": ("https://apps.who.int/gb/MSPI/pdf_files/2026/11/Item1_11-11.pdf"),
    },
    "epiforecasts_build": {
        "last_updated": "2026-11-22", "data_cutoff": EPI_CUTOFF,
        "infections_60CrI": list(EPI_INF60), "infections_90CrI": list(EPI_INF90),
        "cfr_60CrI": list(EPI_CFR60), "cfr_90CrI": list(EPI_CFR90),
        "confirmed_cases_at_cutoff": EPI_CONF_CASES,
        "confirmed_deaths_at_cutoff_from_repo_series": EPI_CONF_DEATHS,
        "log_central_infection_multiplier": EPI_MULT,
        "stated_infection_multiplier_range": [1.5, 3.0],
        "convergence": {"worst_rhat": 1.12, "rhat_threshold": 1.05,
                        "lowest_bulk_ess": 17, "ess_threshold": 100,
                        "status": "FAILS -- page states estimates are provisional"},
        "url": "https://epiforecasts.io/BVDOutbreakSize/stable/estimates/summary",
    },
    "n_draws": N, "seed": SEED, "ess": ess,
    "rho_C_quantiles": dict(zip([str(q) for q in QS], qC)),
    "rho_D_quantiles": dict(zip([str(q) for q in QS], qD)),
    "harm_D_posterior_median": qH[iM],
    "rho_C_median_unweighted": qC_unw[iM],
    "rho_D_median_unweighted": qD_unw[iM],
    "rho_C_median_case_lik_only": qC_c[iM],
    "rho_D_median_case_lik_only": qD_c[iM],
    "rho_C_median_death_lik_only": qC_d[iM],
    "rho_D_median_death_lik_only": qD_d[iM],
    "deterministic_rho_C": dc, "deterministic_rho_D": dd,
    "implied_true_cases_median": C_T / qC[iM],
    "implied_true_cases_90": [C_T / qC[i95], C_T / qC[i05]],
    "implied_true_deaths_median_ever_reported_base": EVER_D_MED / qD[iM],
    "implied_true_deaths_median_series_base": D_T / qD[iM],
    "implied_true_cfr": IMPLIED_CFR,
    "epiforecasts_60CrI_infections_scaled_to_anchor": [EPI_INF60[0] * sc, EPI_INF60[1] * sc],
    "imperial_infections_scaled_to_anchor": C_T / IMPERIAL_DETECTED[0],
}
with open(DIAG_JSON, "w") as fh:
    json.dump(diag, fh, indent=1)
print("wrote %s and %s" % (CFR_JSON, DIAG_JSON))
