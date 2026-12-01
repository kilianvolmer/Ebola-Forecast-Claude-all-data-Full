#!/usr/bin/env python3
# =========================================================================================
# UNDERREPORTING (ASCERTAINMENT) NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-12-01 ; information cutoff 2026-12-01T01:00Z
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
# METHOD (unchanged in structure from the 2026-11-10 / -11-17 / -11-24 rounds)
#   (0) anchor + delay correction.  CFR deconvolution as in cfr::cfr_static /
#       cfr::estimate_ascertainment (Epiverse-TRACE), correction of Nishiura, Klinkenberg,
#       Roberts & Heesterbeek, PLoS ONE 2009;4(8):e6852:
#           u_T = sum_i c_i F(T-i) / sum_i c_i ;   CFR_adj = D_T / (C_T u_T)
#       u_T < 1 strips from the denominator the deaths among RECENTLY reported cases that have
#       not yet occurred / not yet been reported, so DELAY is not read as UNDERREPORTING.
#       The 3 d and 10 d delay variants become the 90% bounds of CFR_adj.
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
#   * THE FIRST INDEPENDENT QUANTITATIVE CHALLENGE TO THE OFFICIAL DEATH TOLL.  Reuters
#     satellite grave-counting at Bunia's three main cemeteries and Mongbwalu's main burial
#     site (23 Nov 2026, repeated 29 Nov) puts EXCESS deaths above the official Ebola tolls at
#     every point measured.  Used as a BOUNDING check on rho_D, not as a calibration of
#     rho_out, because excess mortality contains indirect deaths as well as Ebola deaths.
#   * THE TEST-COVERAGE AND CONTACT-FOLLOW-UP SIGNALS, which drove the last two rounds'
#     marginal restorations of `resid`, HAVE SHARPLY REVERSED: samples per confirmed case
#     10.96 -> 7.83 (-28.6%) and contact follow-up 82.5% -> 78.9% with four consecutive daily
#     falls.  `resid` is cut below the level the improvement started from.
#   * The epiforecasts joint fit now PASSES its convergence checks (worst R-hat 1.02 against
#     1.05, no divergent transitions), where last round it failed them; the external death
#     temper is partially restored.
#   * The narration test is re-run on nine reporting days and the province screen is applied
#     as a CONSISTENT rule across rounds, so this round's pooled swab measure is comparable
#     with last round's recomputed on the same rule.
#
# SAFETY BOUNDARY: population-level surveillance and epidemiology only.  Sample counts, test
# positivity and swab-per-alert ratios are used ONLY as aggregate surveillance-coverage
# indicators.  No laboratory, diagnostic, clinical-management or other protocol-like
# operational detail is used anywhere in this script.  Items in data/web_research that are
# operational laboratory or clinical methodology (the EURL filovirus RT-PCR evaluation of
# 16 Nov 2026, idx 348; the RT-LAMP point-of-care assay of 12 Nov, idx 330; the
# extraction-free whole-blood PCR of 12 Nov, idx 331; the macaque-challenge preprint of
# 19 Nov, idx 344; the host-directed antiviral preprint of 19 Nov, idx 346; the antibody-titre
# preprints of 23 and 25 Nov, idx 345 and 367; the clinical-management change at Beni,
# effectiveness idx 160) were deliberately NOT opened, summarised or used, and nothing of that
# kind appears here.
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
CFR_JSON = os.path.join(CODE, "2026-12-01_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-12-01_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-12-01_full.csv")

FORECAST_DATE = "2026-12-01"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-12-01T01:00Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261201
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
# runtime contract says the series extends to 2026-11-29 and the file is allowed to overrule.
cutoff_date = d(CUTOFF[:10])
cand = [x for x in rows if d(x[0]) <= cutoff_date]
ANCHOR = cand[-1][0]
CONTRACT_ANCHOR = "2026-11-29"
CONTRACT_C, CONTRACT_D = 12366.0, 6082.0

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
# day: the numbering runs N.171 for 1 Nov straight to N.173 for 3 Nov).  It is now four weeks
# behind the anchor and is handled by interpolating the cumulative case curve onto a daily
# grid before differencing.  THIS round's window (21-29 Nov) has NO gap: all nine reporting
# days are narrated (INSP SitReps N.191-N.199).
SERIES_DATES = set(x[0] for x in use)
assert "2026-11-02" not in SERIES_DATES, "the 2026-11-02 gap is expected and handled"
GAP_DATE = "2026-11-02"
WIN_DATES = ["2026-11-21", "2026-11-22", "2026-11-23", "2026-11-24", "2026-11-25",
             "2026-11-26", "2026-11-27", "2026-11-28", "2026-11-29"]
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
# INSP SitReps N.191 (21 Nov) .. N.199 (29 Nov) as narrated in
# data/spread-summaries/spread_summary.json row 0 (national record).  All NINE reporting days
# carry both the new-case count and the community / treatment-centre death split.
SPLIT = {"2026-11-21": (23, 12), "2026-11-22": (18, 4), "2026-11-23": (22, 13),
         "2026-11-24": (18, 19), "2026-11-25": (25, 14), "2026-11-26": (25, 10),
         "2026-11-27": (32, 15), "2026-11-28": (21, 10), "2026-11-29": (14, 12)}
CASE_NEW = {"2026-11-21": 59, "2026-11-22": 65, "2026-11-23": 69, "2026-11-24": 66,
            "2026-11-25": 68, "2026-11-26": 87, "2026-11-27": 78, "2026-11-28": 64,
            "2026-11-29": 48}
by = {x[0]: x for x in use}
WIN_START = "2026-11-20"
WIN_START_D = float(by[WIN_START][2])
WIN_START_C = float(by[WIN_START][1])

# Day-by-day closure.  BOTH narrations close EXACTLY on all nine days this window -- the
# cleanest closure of any window so far (last window the death split overshot by 2 on 16 Nov).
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
print("\nanchor-window closure (21-29 Nov) of the daily community / intra-CTE death split:")
print("  community %d + intra-CTE %d = %d against the series increment %.0f (gap %+d);"
      " narrated new confirmed cases %d against the series increment %.0f (gap %d)"
      % (com_win, cte_win, tot_win, series_d_inc, death_gap,
         sum(CASE_NEW.values()), C_T - WIN_START_C, case_gap))
assert case_gap == 0, "the case narration must close exactly"
assert death_gap == 0 and all(v == 0 for v in day_death_gap.values()), \
    "this window's death narration is expected to close exactly on all nine days"
print("  per-day death narration gaps: all zero (nine of nine days close exactly)")

WIN_SHARE = com_win / tot_win                 # incident community share, narrated basis
# Community-equivalent increment on the SERIES basis (identical to the narrated count here,
# because the narration closes exactly).
COM_EQUIV_INC = com_win * series_d_inc / tot_win
# Cumulative community-equivalent share g, carried forward from the 2026-11-24 run's
# g = 0.6159068... at 5,775 deaths
# (reasoning/code/2026-11-24_underreporting-full_diagnostics.json).
G_PREV_SHARE, G_PREV_D = 0.6159068322981367, 5775.0
assert G_PREV_D == WIN_START_D, "the carried-forward g must be anchored at the window start"
g_cum = (G_PREV_SHARE * G_PREV_D + COM_EQUIV_INC) / D_T
WIN_SHARE_HIST = [0.760, 0.683, 0.617, 0.629, 0.704, 0.644, 0.647, 0.600, 0.668, 0.643,
                  0.596, 0.646]
print("anchor-window (21-29 Nov) incident community share of confirmed deaths: %d/%d = %.4f"
      "  (previous twelve windows %s; mean %.3f)"
      % (com_win, tot_win, WIN_SHARE, WIN_SHARE_HIST,
         sum(WIN_SHARE_HIST) / len(WIN_SHARE_HIST)))
print("cumulative community-equivalent share g = (%.6f x %.0f + %.2f) / %.0f = %.6f"
      % (G_PREV_SHARE, G_PREV_D, COM_EQUIV_INC, D_T, g_cum))
# External corroboration of g, both about CONFIRMED deaths and so comparable with g:
#  * North Kivu provincial, as of 25 Nov 2026: 453 of 725 deaths (62.6%) occurred outside
#    treatment centres (Actualite.cd, 28 Nov 2026, reporting the governor's 26 Nov order).
#  * Africa CDC data of 5 Nov 2026: more than 60% of deaths outside health facilities
#    (Reuters via The Business Standard, 23 Nov 2026).
NK_OUTSIDE_SHARE = 453.0 / 725.0
AFRICACDC_OUTSIDE_SHARE_5NOV = 0.60
print("  external corroboration of g: North Kivu 453/725 = %.4f outside treatment centres"
      " (25 Nov); Africa CDC >%.0f%% outside health facilities (5 Nov)"
      % (NK_OUTSIDE_SHARE, 100 * AFRICACDC_OUTSIDE_SHARE_5NOV))

# --- THE 29 OCTOBER ITURI DATA HARMONISATION: STILL OUT OF THE COUNT, NOW 29 DAYS -----------
# SitRep N.169 (reporting day 30 Oct) raised Ituri's cumulative deaths 3,436 -> 3,750
# (highlights; 3,769 in the provincial table) after a harmonisation covering 97% of the
# province's health zones, taking the nation to 5,372 (CFR 51.6%).  N.170 (31 Oct) reverted.
# The Ituri provincial trajectory is narrated daily and has now run far PAST the harmonised
# figure organically, with no step change.
ITURI_CUM_D = {"2026-11-23": 3832.0, "2026-11-24": 3843.0, "2026-11-25": 3854.0,
               "2026-11-26": 3863.0, "2026-11-27": 3879.0, "2026-11-28": 3895.0,
               "2026-11-29": 3904.0}
HARM_ITURI_PRE, HARM_ITURI_POST = 3436.0, 3750.0
HARM_BLOCK = HARM_ITURI_POST - HARM_ITURI_PRE
EVER_D_IF_REAL = D_T + HARM_BLOCK
HARM_RATIO_IF_REAL = D_T / EVER_D_IF_REAL
ITURI_CUM_D_ANCHOR = ITURI_CUM_D["2026-11-29"]
_prev = None
for k in sorted(ITURI_CUM_D):
    if _prev is not None:
        assert ITURI_CUM_D[k] >= _prev, "Ituri cumulative deaths must be monotone"
    _prev = ITURI_CUM_D[k]
assert ITURI_CUM_D_ANCHOR > HARM_ITURI_POST, \
    "the organic Ituri trajectory is expected to have overtaken the harmonised figure"
print("\nIturi cumulative confirmed deaths at the anchor (narrated): %.0f, i.e. %+.0f relative"
      " to the 30 Oct post-harmonisation highlight figure of %.0f -- the organic trajectory"
      " has run past it with no step change."
      % (ITURI_CUM_D_ANCHOR, ITURI_CUM_D_ANCHOR - HARM_ITURI_POST, HARM_ITURI_POST))
print("if the +%.0f block were real, ever-reported deaths would be %.0f and the series would"
      " carry %.4f of them (the floor of harm_D)"
      % (HARM_BLOCK, EVER_D_IF_REAL, HARM_RATIO_IF_REAL))

# --- direct swab-per-death-alert measurements in the anchor window (all in-repo) ------------
# INSP daily safe-burial reporting, data/npi-summaries/npi_summary.json (Ituri idx 4;
# North Kivu idx 70; Haut-Uele idx 119; Tshopo idx 112; Bas-Uele idx 182), cross-read against
# data/context-summaries/context_summary.json idx 70 (national burial roll-up).
# ITURI -- published completion percentages reproduce the published raw alert counts on every
# day on which both are given; asserted below.
ITURI_ALERTS = {"2026-11-21": 78, "2026-11-22": 93, "2026-11-23": 83, "2026-11-24": 89,
                "2026-11-25": 74, "2026-11-26": 100, "2026-11-27": 81, "2026-11-28": 76,
                "2026-11-29": 65}
ITURI_BURIALS = {"2026-11-21": 56, "2026-11-22": 71, "2026-11-23": 51, "2026-11-24": 47,
                 "2026-11-25": 48, "2026-11-26": 69, "2026-11-27": 59, "2026-11-28": 62,
                 "2026-11-29": 60}
ITURI_PCT = {"2026-11-21": 0.72, "2026-11-23": 0.61, "2026-11-25": 0.649,
             "2026-11-26": 0.69, "2026-11-27": 0.72, "2026-11-28": 0.816}
ITURI_SWABS = {"2026-11-21": 51, "2026-11-23": 42, "2026-11-25": 9, "2026-11-26": 17,
               "2026-11-27": 5, "2026-11-28": 56}
ITURI_BODIES_REACHED = {"2026-11-21": 73}     # the only day publishing bodies reached
for k, pc in ITURI_PCT.items():
    implied = ITURI_BURIALS[k] / pc
    assert abs(implied - ITURI_ALERTS[k]) <= 1.5, \
        "published completion %% must reproduce the raw alert count at " + k

# NORTH KIVU.
NK_ALERTS = {"2026-11-21": 84, "2026-11-22": 67, "2026-11-24": 89, "2026-11-25": 77,
             "2026-11-26": 94, "2026-11-27": 122, "2026-11-28": 71}
NK_BURIALS = {"2026-11-21": 72, "2026-11-22": 58, "2026-11-24": 82, "2026-11-25": 52,
              "2026-11-26": 92, "2026-11-27": 89, "2026-11-28": 62}
NK_SWABS = {"2026-11-21": 5, "2026-11-22": 57, "2026-11-24": 77, "2026-11-25": 1,
            "2026-11-27": 79}

# HAUT-UELE, TSHOPO, BAS-UELE: (swabs, alerts, burials) on the days that publish all three.
#   Haut-Uele's line for 27 Nov -- "58 of its 71 alerts (72%) ... 14 postponements" -- is
#   EXCLUDED as unusable: 58/71 = 81.7%, not the 72% printed; 71 alerts is more than eight
#   times the province's own median over the window (4); and the printed percentage and the
#   14 postponements reproduce ITURI's row for the same day exactly (59 of 81 = 72%, 14
#   postponements).  The exclusion is asserted below, and the line is logged as a
#   surveillance data-quality signal rather than used as a measurement.
HU_SWAB = {"2026-11-21": (4, 5, 5), "2026-11-22": (3, 4, 3), "2026-11-23": (2, 3, 3)}
HU_27NOV_AS_PRINTED = (7, 71, 58)
HU_OTHER_ALERTS = [v[1] for v in HU_SWAB.values()] + [4]       # 21,22,23 Nov and 26 Nov
assert HU_27NOV_AS_PRINTED[1] > 8 * (sorted(HU_OTHER_ALERTS)[len(HU_OTHER_ALERTS) // 2]), \
    "the excluded Haut-Uele line must be the implausible outlier it is claimed to be"
assert abs(HU_27NOV_AS_PRINTED[2] / HU_27NOV_AS_PRINTED[1] - 0.72) > 0.05, \
    "the excluded Haut-Uele line must fail to reproduce its own printed percentage"
TSHOPO_SWAB = {"2026-11-27": (4, 15, 11)}      # 11 new alerts + 4 postponed
BU_SWAB = {"2026-11-23": (1, 1, 0), "2026-11-26": (22, 2, 0), "2026-11-27": (3, 3, 0)}

# --- THE FALSIFIABLE NARRATION TEST --------------------------------------------------------
# A community death enters the series only as a death CONFIRMED BY POST-MORTEM SWAB, so on any
# reporting day the national narrated swab total must be at least the day's confirmed community
# deaths.  Days that fail the test have provably incomplete narrated swab counts.
# Narrated swab counts published WITHOUT an accompanying alert count enter the national
# tally (they are narrated swabs) but not the swab/alert ratio (they have no denominator):
# Haut-Uele 25, 28 and 29 Nov (five, five and five bodies swabbed) and Bas-Uele 28 Nov
# (eleven swabs in the Ganga health zone).
NAT_SWABS_EXTRA = {"2026-11-25": 5, "2026-11-28": 5 + 11, "2026-11-29": 5}
nat_swabs = {}
nat_swabs_excl_bu = {}
for k in WIN_DATES:
    core = ITURI_SWABS.get(k, 0) + NK_SWABS.get(k, 0)
    core += HU_SWAB.get(k, (0, 0, 0))[0] + TSHOPO_SWAB.get(k, (0, 0, 0))[0]
    extra = NAT_SWABS_EXTRA.get(k, 0)
    nat_swabs_excl_bu[k] = core + (extra if k != "2026-11-28" else 5)
    nat_swabs[k] = core + BU_SWAB.get(k, (0, 0, 0))[0] + extra
FAIL_DAYS = [k for k in WIN_DATES if nat_swabs[k] < SPLIT[k][0]]
print("\nfalsifiable narration test (national narrated swabs >= confirmed community deaths):")
for k in WIN_DATES:
    print("  %s  narrated swabs %3d (%3d excl. Bas-Uele)   confirmed community deaths %2d"
          "   %s" % (k, nat_swabs[k], nat_swabs_excl_bu[k], SPLIT[k][0],
                     "FAIL" if k in FAIL_DAYS else "ok"))
assert FAIL_DAYS == ["2026-11-25", "2026-11-29"], \
    "the test is expected to fail on exactly 25 and 29 Nov"
# 29 Nov fails because NO province in the burden pair published a swab count at all that day
# (Ituri and North Kivu both publish burials only), so it is a NARRATION ABSENCE rather than a
# measured collapse, and no province-day of it enters the swab ratio.
assert "2026-11-29" not in ITURI_SWABS and "2026-11-29" not in NK_SWABS

# PROVINCE SCREEN, applied as a CONSISTENT RULE across rounds: a province-day whose narrated
# swabs fall below a quarter of that province's own burials carried out that day is
# under-narrating and cannot measure coverage.
SCREEN = 0.25
SCR = {}
for prov, sw, bu in (("Ituri", ITURI_SWABS, ITURI_BURIALS),
                     ("North Kivu", NK_SWABS, NK_BURIALS)):
    SCR[prov] = [k for k in sorted(sw) if sw[k] < SCREEN * bu.get(k, 1)]
print("  province screen (narrated swabs < %.0f%% of that province's own burials) ->"
      " under-narrating province-days: %s" % (100 * SCREEN, SCR))
assert SCR["Ituri"] == ["2026-11-25", "2026-11-26", "2026-11-27"]
assert SCR["North Kivu"] == ["2026-11-21", "2026-11-25"]
# days dropped by the NATIONAL test alone (the narrower rule used as "ROBUST" last round)
DROP_NAT = {p: [k for k in SCR[p] if k in FAIL_DAYS] for p in SCR}


def pool(sw, al, bu, drop=()):
    s = a = b = 0
    for k in al:
        if k in drop:
            continue
        s += sw.get(k, 0)
        a += al[k]
        b += bu.get(k, 0)
    return s, a, b


# For the swab RATIO only the days that publish a swab count can enter the numerator, so the
# denominator is restricted to those days too.
IT_SW_DAYS = {k: ITURI_ALERTS[k] for k in ITURI_SWABS}
NK_SW_DAYS = {k: NK_ALERTS[k] for k in NK_SWABS}
it_s, it_a, _ = pool(ITURI_SWABS, IT_SW_DAYS, ITURI_BURIALS)
it_s_r, it_a_r, _ = pool(ITURI_SWABS, IT_SW_DAYS, ITURI_BURIALS, DROP_NAT["Ituri"])
it_s_r2, it_a_r2, _ = pool(ITURI_SWABS, IT_SW_DAYS, ITURI_BURIALS, SCR["Ituri"])
nk_s, nk_a, _ = pool(NK_SWABS, NK_SW_DAYS, NK_BURIALS)
nk_s_r, nk_a_r, _ = pool(NK_SWABS, NK_SW_DAYS, NK_BURIALS, DROP_NAT["North Kivu"])
nk_s_r2, nk_a_r2, _ = pool(NK_SWABS, NK_SW_DAYS, NK_BURIALS, SCR["North Kivu"])
# burials per alert use ALL days that publish both
it_bu, it_al, _ = sum(ITURI_BURIALS.values()), sum(ITURI_ALERTS.values()), 0
nk_bu, nk_al = sum(NK_BURIALS[k] for k in NK_ALERTS), sum(NK_ALERTS.values())
hu_s = sum(v[0] for v in HU_SWAB.values())
hu_a = sum(v[1] for v in HU_SWAB.values())
ts_s = sum(v[0] for v in TSHOPO_SWAB.values())
ts_a = sum(v[1] for v in TSHOPO_SWAB.values())
bu_s = sum(v[0] for v in BU_SWAB.values())
bu_a = sum(v[1] for v in BU_SWAB.values())

POOL4 = (it_s + nk_s + hu_s + ts_s) / (it_a + nk_a + hu_a + ts_a)
POOL4R = (it_s_r + nk_s_r + hu_s + ts_s) / (it_a_r + nk_a_r + hu_a + ts_a)
POOL4R2 = (it_s_r2 + nk_s_r2 + hu_s + ts_s) / (it_a_r2 + nk_a_r2 + hu_a + ts_a)
POOL5 = (it_s + nk_s + hu_s + ts_s + bu_s) / (it_a + nk_a + hu_a + ts_a + bu_a)
# Previous windows, from reasoning/code/2026-11-24_underreporting-full_diagnostics.json.
# POOL4_PREVW_R2 is last window's SCREEN-CONSISTENT reading, i.e. the same rule applied there
# (Ituri 18/19/20 Nov and North Kivu 18/19 Nov dropped) -- the comparable number.
POOL4_PREVW = 0.47004
POOL4_PREVW_R = 0.62104
POOL4_PREVW_R2 = 0.68661
print("\nswab per death alert in the anchor window (days publishing a swab count):")
print("  Ituri        FULL %d/%d = %.4f   nat-test ROBUST %d/%d = %.4f   SCREEN %d/%d = %.4f"
      % (it_s, it_a, it_s / it_a, it_s_r, it_a_r, it_s_r / it_a_r,
         it_s_r2, it_a_r2, it_s_r2 / it_a_r2))
print("  Ituri        safe burials / alert %d/%d = %.4f  (0.7260 last window)"
      % (it_bu, it_al, it_bu / it_al))
print("  North Kivu   FULL %d/%d = %.4f   nat-test ROBUST %d/%d = %.4f   SCREEN %d/%d = %.4f"
      % (nk_s, nk_a, nk_s / nk_a, nk_s_r, nk_a_r, nk_s_r / nk_a_r,
         nk_s_r2, nk_a_r2, nk_s_r2 / nk_a_r2))
print("  North Kivu   safe burials / alert %d/%d = %.4f  (0.8205 last window)"
      % (nk_bu, nk_al, nk_bu / nk_al))
print("  Ituri+NK     safe burials / alert %d/%d = %.4f  (0.7689 last window)"
      % (it_bu + nk_bu, it_al + nk_al, (it_bu + nk_bu) / (it_al + nk_al)))
print("  Haut-Uele    %d/%d = %.4f  (0.6875 last window; 27 Nov line excluded as unusable)"
      % (hu_s, hu_a, hu_s / hu_a))
print("  Tshopo       %d/%d = %.4f  (0.2000 last window)" % (ts_s, ts_a, ts_s / ts_a))
print("  Bas-Uele     %d/%d = %.4f  (swabs exceed alerts: mass swabbing not tied to the"
      " alert pipeline, so Bas-Uele stays OUT of the four-province pool)"
      % (bu_s, bu_a, bu_s / bu_a))
print("  FOUR-PROVINCE POOLED  FULL %.4f   nat-test ROBUST %.4f   SCREEN-CONSISTENT %.4f"
      % (POOL4, POOL4R, POOL4R2))
print("    against last window  FULL %.4f   nat-test ROBUST %.4f   SCREEN-CONSISTENT %.4f"
      % (POOL4_PREVW, POOL4_PREVW_R, POOL4_PREVW_R2))
print("  FIVE-PROVINCE POOLED (incl. Bas-Uele) FULL %.4f" % POOL5)

# WHO's INDEPENDENT weekly national safe-burial COMPLETION measure.  NO UPDATE this round:
# the newest WHO external situation report in the repo is report 27 (data to 15 Nov), so weeks
# 47 and 48 are not available and the measure that supported last round's restoration carries
# no fresh information.
WHO_SDB_W46 = (1226.0, 1356.0)         # 9-15 Nov (epidemiological week 46), carried forward
WHO_SDB_W45 = (1247.0, 1379.0)         # 2-8 Nov  (epidemiological week 45)
WHO_SDB_UPDATED_THIS_ROUND = False
print("\nWHO independent national safe-burial COMPLETION: NO UPDATE at this cutoff"
      " (newest in-repo WHO external situation report is 27, data to 15 Nov); carried"
      " forward week 46 %.4f, week 45 %.4f"
      % (WHO_SDB_W46[0] / WHO_SDB_W46[1], WHO_SDB_W45[0] / WHO_SDB_W45[1]))

# --- REUTERS SATELLITE EXCESS-MORTALITY READING (external, bounding check on rho_D) ---------
# Reuters, via The Business Standard 23 Nov 2026 and Daily Maverick 29 Nov 2026: new graves in
# 2026 against the preceding epidemic-free year, at Bunia's three main cemeteries and
# Mongbwalu's main burial site.  BUNIA, early November: excess deaths > 1,000 against an
# official Bunia Ebola toll of 707, i.e. > 1.41x.  Excess mortality = direct Ebola deaths +
# INDIRECT deaths, so 707/1000 = 0.707 is an UPPER bound on Bunia's death reporting rate; and
# Reuters says its Bunia figure is conservative (smaller burial sites excluded), which pushes
# the bound DOWN.  Bunia sits in the best-served operational region (Imperial/INRB: Greater
# Bunia 55% of infections detected against 46% nationally), so scaling by that regional ratio
# gives a national-equivalent reading.
REUTERS_BUNIA_OFFICIAL, REUTERS_BUNIA_EXCESS = 707.0, 1000.0
REUTERS_MONGBWALU_OFFICIAL, REUTERS_MONGBWALU_EXCESS_RATIO = 350.0, 1.25
BUNIA_IMPLIED_RHO_D = REUTERS_BUNIA_OFFICIAL / REUTERS_BUNIA_EXCESS
IMPERIAL_REGIONAL_RATIO = 0.46 / 0.55
BUNIA_SCALED_NATIONAL = BUNIA_IMPLIED_RHO_D * IMPERIAL_REGIONAL_RATIO
MONGBWALU_LARGEST_ONLY = 1.0 / REUTERS_MONGBWALU_EXCESS_RATIO
MONGBWALU_RECORD_REVIEW = 57.0 / 102.0
print("\nReuters satellite excess-mortality bounding check (external, 23 and 29 Nov 2026):")
print("  Bunia: official %.0f vs excess >%.0f -> local death reporting rate <= %.3f (an UPPER"
      " bound: excess contains indirect deaths; conservative because smaller sites excluded)"
      % (REUTERS_BUNIA_OFFICIAL, REUTERS_BUNIA_EXCESS, BUNIA_IMPLIED_RHO_D))
print("  scaled to national by the Imperial/INRB regional detection ratio %.3f -> %.3f"
      % (IMPERIAL_REGIONAL_RATIO, BUNIA_SCALED_NATIONAL))
print("  Mongbwalu: largest cemetery alone %.0f%% above the official toll -> <= %.3f; several"
      " hundred further graves at seven other cemeteries said to hold Ebola victims push it"
      " lower; this outbreak's own Mongbwalu record review gives %.3f"
      % (100 * (REUTERS_MONGBWALU_EXCESS_RATIO - 1), MONGBWALU_LARGEST_ONLY,
         MONGBWALU_RECORD_REVIEW))

# --- national surveillance-throughput indicators of the window (context only, in-repo) ------
# data/context-summaries/context_summary.json idx 18 (contacts), 29 (laboratory backlog),
# 67 (unallocated deaths), 150 (Haut-Uele), 194 (pillar reporting), 209 (alert cascade),
# 215 (isolation), 265 (positivity), 276 (laboratory network).
SAMPLES = {"2026-11-21": 752, "2026-11-22": 310, "2026-11-23": 505, "2026-11-24": 514,
           "2026-11-25": 369, "2026-11-26": 750, "2026-11-27": 566, "2026-11-28": 546,
           "2026-11-29": 419}
POSITIVES = dict(CASE_NEW)
for k in SAMPLES:
    assert POSITIVES[k] == CASE_NEW[k], "daily positives must equal the day's new confirmations"
SAMPLES_PREV, POSITIVITY_PREV = 575.25, 0.09126466753585398
SPC_PREV = 2301.0 / 210.0
ALERTS = {"2026-11-24": 3629, "2026-11-28": 2380, "2026-11-29": 3492}
DEATH_ALERTS = {"2026-11-28": 108, "2026-11-29": 56}
DEATH_ALERTS_PREV = 144.0
VALIDATED = {"2026-11-24": 446, "2026-11-28": 263, "2026-11-29": 342}
INVESTIGATED = {"2026-11-24": 446, "2026-11-28": 263, "2026-11-29": 342}
TRANSFERRED = {"2026-11-24": (224, 446), "2026-11-28": (115, 263), "2026-11-29": (179, 342)}
REFER_PREV = 1233.0 / 2321.0
# INSP daily contact follow-up, seen / under follow-up (context idx 18).  The denominator is
# unstable day to day, so only the window-pooled ratio is comparable, and WHO's weekly measure
# -- which was the comparable one -- has no update at this cutoff.
FOLLOWUP = {"2026-11-21": (29200, 36324), "2026-11-22": (24696, 32645),
            "2026-11-23": (24760, 31924), "2026-11-24": (29867, 35105),
            "2026-11-25": (38131, 46424), "2026-11-26": (28109, 35472),
            "2026-11-27": (29250, 37674), "2026-11-28": (34199, 45944),
            "2026-11-29": (30216, 38832)}
FOLLOWUP_PREV = {"2026-11-15": (30243, 35559), "2026-11-16": (29015, 35570),
                 "2026-11-17": (27278, 33019), "2026-11-18": (25756, 32524),
                 "2026-11-19": (25501, 29891), "2026-11-20": (28945, 35643)}
WHO_FOLLOW_W46, WHO_FOLLOW_W45 = 82.9, 79.9      # carried forward; no week 47/48 in repo
WHO_DON_14DAY_17NOV = 81.0                       # WHO DON 2026-DON630, 20 Nov 2026
ISOLATION = [by[k][4] for k in WIN_DATES]

samples_day = sum(SAMPLES.values()) / len(SAMPLES)
positivity = sum(POSITIVES[k] for k in SAMPLES) / sum(SAMPLES.values())
samples_per_confirmation = sum(SAMPLES.values()) / sum(POSITIVES[k] for k in SAMPLES)
refer = sum(v[0] for v in TRANSFERRED.values()) / sum(v[1] for v in TRANSFERRED.values())
follow = sum(v[0] for v in FOLLOWUP.values()) / sum(v[1] for v in FOLLOWUP.values())
follow_prev = (sum(v[0] for v in FOLLOWUP_PREV.values())
               / sum(v[1] for v in FOLLOWUP_PREV.values()))
validation_rate = sum(VALIDATED.values()) / sum(ALERTS[k] for k in VALIDATED)
print("\nnational surveillance throughput, anchor window (published days only):")
print("  samples analysed/day %.1f (prev %.1f) at pooled positivity %.4f (prev %.4f);"
      " SAMPLES PER CONFIRMED CASE %.2f against %.2f (%+.1f%%)"
      % (samples_day, SAMPLES_PREV, positivity, POSITIVITY_PREV,
         samples_per_confirmation, SPC_PREV,
         100 * (samples_per_confirmation / SPC_PREV - 1)))
print("  alerts notified/day %.0f ; death alerts/day %.1f (prev %.1f, and both published days"
      " are provincially incomplete) ; alert->suspect VALIDATION rate %.4f (prev 0.129) ;"
      " investigation of validated suspects %.4f"
      % (sum(ALERTS.values()) / len(ALERTS),
         sum(DEATH_ALERTS.values()) / len(DEATH_ALERTS), DEATH_ALERTS_PREV,
         validation_rate, sum(INVESTIGATED.values()) / sum(VALIDATED.values())))
print("  referral of investigated suspects %.4f (prev %.4f) ; INSP pooled contact follow-up"
      " %.4f (prev window %.4f) ; suspects in isolation/day %.0f (prev 1834)"
      % (refer, REFER_PREV, follow, follow_prev, sum(ISOLATION) / len(ISOLATION)))

# =========================================================================================
# STEP 2 -- PRIORS.  Each is a named judgment call; the evidence is in the comment above it.
# =========================================================================================
# -----------------------------------------------------------------------------------------
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   OBSERVED cumulative community-equivalent share at this anchor g = computed above (0.6174).
#   Incident share 198/307 = 64.5% for 21-29 Nov, essentially identical to last window's 64.6%
#   and on the thirteen-window mean.  The series oscillates about a flat level.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (the missed
#   deaths are disproportionately the outside ones), so the median sits ABOVE g by a HELD
#   offset of +0.048.
#   EXTERNAL CROSS-CHECKS AT THIS ANCHOR, both about CONFIRMED deaths and so comparable with g:
#     * NORTH KIVU, 25 Nov 2026: 453 of 725 provincial deaths (62.6%) outside treatment
#       centres (Actualite.cd, 28 Nov 2026, reporting Governor Somo's 26 Nov order).
#     * AFRICA CDC data of 5 Nov 2026: more than 60% of deaths outside health facilities
#       (Reuters via The Business Standard, 23 Nov 2026); Daily Maverick repeats it 29 Nov.
#     * WHO press conference, 18 Nov 2026: two thirds of confirmed deaths outside ETCs.
#     * AGAINST: AP copy of 15 Nov 2026 puts the share at about one third -- logged in
#       data/web_research/other_findings_summary.json idx 106 as flagged and unresolved.
#   The counterweight that fixes the offset is unchanged in kind: a death of a KNOWN patient
#   cared for outside a standards-compliant structure is labelled a community death but is
#   COUNTED, not missed.  North Kivu's own alert breakdowns size that middle category (of the
#   83 new alerts of 17 Nov, 48 came from health-care establishments against 30 from the
#   community).
#   Pushing f UP this round: >100 killed in late-November attacks across Ituri and North Kivu
#   with response teams evacuated from an Ituri hospital (AFP/AP, 30 Nov); burial-team vehicles
#   stoned at Isiro (28 Nov) and swabbing refused at Haut-Uele despite initial family agreement
#   (29 Nov); Lwemba and Bafwasende still shut; Mandima still has no standard treatment centre
#   despite about 710 confirmed cases (civil society, 29 Nov); half of investigated suspects
#   still fail to reach a centre.
#   The offset is a parameter: F_MED is DERIVED as g + F_OFFSET, not typed in.  HELD at 0.048.
F_OFFSET = 0.048
F_MED = round(g_cum + F_OFFSET, 3)
F_LO, F_HI = 0.577, 0.750
f = prior_p(F_MED, F_LO, F_HI, N)

# -----------------------------------------------------------------------------------------
# rho_etc : capture of deaths INSIDE the treatment / transit network.
#   Deaths there are counted patient by patient and reconciled daily.  This window the narrated
#   community / intra-CTE split closes EXACTLY on ALL NINE reporting days (asserted above) --
#   the cleanest closure of any window so far, and modest positive evidence that the in-network
#   ledger is intact.
#   Residual loss keeping the median below 1: the Isiro "dry strike" and the Butembo / Katwa
#   pay-arrears strikes; Bas-Uele still has no centralised treatment centre; Mandima has none
#   either; private clinics at Butembo and Katwa report losing their fee when a patient is
#   transferred, a financial reason not to refer (Radio Moto, 25 Nov).
#   NOTE the mechanism: over-saturation, non-compliant care and ABSCONDING raise f; they do NOT
#   lower rho_etc, because a death of a known, admitted patient is still counted.
#   Net: median and bounds HELD at 0.950 [0.888, 0.988] for the sixth round.
E_MED, E_LO, E_HI = 0.950, 0.888, 0.988
rho_etc = prior_p(E_MED, E_LO, E_HI, N)

# -----------------------------------------------------------------------------------------
# rho_out : capture of deaths OUTSIDE the network (death alert -> post-mortem swab -> confirmed)
#   (a) THE NARRATION TEST (executed above) fails on exactly ONE of the nine days, 25 Nov
#       (10 narrated swabs against 25 confirmed community deaths).  The province screen flags
#       Ituri on 25, 26 and 27 Nov and North Kivu on 21 and 25 Nov.
#   (b) On the SCREEN-CONSISTENT rule -- the only reading comparable across rounds, because it
#       applies the same province screen in both -- the four-province pooled swab/alert ratio
#       is FLAT: 0.6866 last window -> about 0.69 this window.  The FULL reading falls
#       0.470 -> 0.430, but the whole of that fall is carried by the three Ituri and two
#       North Kivu province-days the screen rejects, so it measures narration, not coverage.
#   (c) BURIALS PER ALERT are FLAT in the two burden provinces combined (0.769 -> 0.767):
#       Ituri eased 0.726 -> 0.708 while North Kivu improved 0.821 -> 0.839.
#   (d) WHO'S INDEPENDENT WEEKLY COMPLETION MEASURE HAS NO UPDATE at this cutoff.  Last round's
#       +0.007 restoration rested on two legs: the contaminated-INSP argument (still valid, and
#       the screen-consistent measure is flat, so no FURTHER restoration is earned) and WHO's
#       flat-at-a-higher-level completion reading (no fresh support).  The second leg is gone.
#   (e) NEW AND CONCRETE DETERIORATION IN THE BURIAL/DETECTION CHANNEL: two of Ituri's fifteen
#       laboratories were SUSPENDED FOR INSECURITY (Nizi on 24 Nov, Lita on 25 Nov; recovered
#       by 28 Nov); Tshopo's Ebola sample-transport circuit was disrupted on 22 and 23 Nov by
#       the withdrawal of its dedicated vehicle; burial-team vehicles were stoned at Isiro on
#       28 Nov; families refused swabbing at Haut-Uele on 29 Nov after initially agreeing; in
#       North Kivu bodies were again left neither swabbed nor secured (21, 23, 29 Nov) and body
#       bags were refused at Kalunguta, Musienene and Mutwanga; Bas-Uele carried out NO burial
#       at all on 23, 26 and 27 Nov, INSP citing low reporting of community death alerts.
#   (f) REUTERS SATELLITE EXCESS MORTALITY (new, external, bounding).  Bunia's implied local
#       death reporting rate is at most 0.707, and Reuters calls its own estimate conservative;
#       scaled to national by the Imperial/INRB regional detection ratio that is about 0.59 --
#       BELOW this model's posterior rho_D.  Mongbwalu's reading and this outbreak's own
#       Mongbwalu record review (57/102 = 0.559) sit lower still, though both are weighted to
#       the early period when detection was worst.  Read as: the death reporting rate is not
#       better than modelled and the low tail must stay open.
#   AGAINST a larger cut: the screen-consistent swab measure and burials per alert are both
#   flat; North Kivu's burial completion improved and its governor suspended wakes and requiem
#   masses and capped burial attendance at 20 relatives on 26 Nov; Tshopo's burial completion
#   recovered (11 of 15 on 27 Nov, 7 of 7 on 28 and 29); Ituri's laboratory network was back to
#   15 of 15 on 28 Nov.
#   SIZING, by the same two calibrations as last round plus the new Reuters family:
#        A  screen-consistent pooled family: 0.622/0.6866 = 0.9059 -> 0.9059 x POOL4R2 ~ 0.627
#        B  WHO completion family: no update -> implies holding at 0.622
#        C  Reuters/Bunia family (NEW): 0.707 x (0.46/0.55) = 0.591 national-equivalent, on a
#           measure that is itself an upper bound
#   A and B say hold; C says cut.  The median is set at 0.615, i.e. last round's +0.007
#   restoration is GIVEN BACK -- no more, because the burial channel's own measurements are
#   flat and the new negatives are mostly about insecurity interrupting operations rather than
#   about measured coverage.
#   The LOWER bound goes back out 0.440 -> 0.432, because the Reuters evidence re-opens the low
#   tail that was narrowed last round on the "the FULL reading is contaminated" argument; the
#   UPPER bound comes in 0.795 -> 0.788, because the ~90% safe-burial claim is now a fortnight
#   old and WHO's completion measure has not been refreshed.
O_MED, O_LO, O_HI = 0.615, 0.432, 0.788
rho_out = prior_p(O_MED, O_LO, O_HI, N)

# -----------------------------------------------------------------------------------------
# resid : residual NATIONAL reporting loss -- everything the two-channel split does not already
#   capture (provinces or pillars not transmitting, suspects never tested, records never
#   consolidated into the national series).  It EXCLUDES the Ituri harmonisation block, which
#   harm_D carries separately, so the two are not double counted.
#   THE TWO SIGNALS THAT BOUGHT THE LAST TWO ROUNDS' RESTORATIONS HAVE SHARPLY REVERSED:
#     * SAMPLES PER CONFIRMED CASE 10.96 -> 7.83 (-28.6%), BELOW even the 9.08 of the window
#       from which the improvement started.  Throughput fell (526/day against 575) while
#       positivity ROSE 9.1% -> 12.8%, so the net is genuinely NARROWER per case found.  This
#       is the most direct available indicator of the "suspects never tested" component.
#     * CONTACT FOLLOW-UP fell 82.5% -> 78.9% on the INSP pooled measure, with FOUR CONSECUTIVE
#       DAILY DECLINES to 28 Nov and North Kivu at 71.5% on 29 Nov; and part of the 29 Nov
#       recovery rests on the contact denominator falling by about 7,100 in a single day.
#       WHO's weekly measure, the comparable one, has no update.
#   OTHER DETERIORATION:
#     * REFERRAL of investigated suspects fell 53.1% -> 49.3%.
#     * The ALERT->SUSPECT VALIDATION rate fell 13.4/12.5% (15/16 Nov) to 12.3% (24 Nov),
#       11.1% (28 Nov) and 9.8% (29 Nov).
#     * NORTH KIVU WAS ABSENT ALTOGETHER from the national alert table on 28 Nov; the table
#       covered six or seven of the eight affected provinces on every published day and South
#       Kivu was absent throughout.
#     * TWO OF ITURI'S LABORATORIES were suspended for insecurity (24-25 Nov); Haut-Uele still
#       runs three of thirteen (23%); Tshopo's sample-transport circuit was disrupted 22-23 Nov
#       and its point-of-entry completeness collapsed 100% -> 56% on 29 Nov; Nord-Ubangi still
#       has a single functional testing platform; Bas-Uele's line is internally inconsistent.
#     * Insecurity: >100 killed in late-November attacks, response teams evacuated from an
#       Ituri hospital after sheltering three days, MONUSCO escorting health workers in Bunia;
#       94-96 verified attacks on health care; Lwemba and Bafwasende still shut.
#   IMPROVING:
#     * ALERT VERIFICATION 100% on all three published days and INVESTIGATION OF VALIDATED
#       SUSPECTS 100%; alert volume recovered to 3,492 on 29 Nov with North Kivu's return.
#     * Ituri's laboratory network back to 15 of 15 on 28 Nov; Tshopo acquired a PCR
#       thermocycler; Nord-Ubangi's analyses continued.
#   CALIBRATION of the cut.  Index the loss (1-resid) to the two reversed indicators:
#     * test coverage: (10.96/7.83)^0.3 = 1.106 -> loss 0.089 x 1.106 = 0.0984 -> resid 0.902
#     * contact follow-up: (1-0.789)/(1-0.825) = 1.206 -> loss 0.1073 -> resid 0.893
#   Their mean is 0.897; the unchanged 100% verification and investigation moderate it upward.
#   Net: 0.911 -> 0.898 (-0.013), i.e. more than giving back the last two rounds' +0.003,
#   because the LEVEL of the test-coverage indicator is now below where the improvement began.
#   Bounds widen downward 0.812 -> 0.795 (insecurity has begun to interrupt operations
#   directly) and in slightly at the top 0.975 -> 0.970.
R_MED, R_LO, R_HI = 0.898, 0.795, 0.970
resid = prior_p(R_MED, R_LO, R_HI, N)

# -----------------------------------------------------------------------------------------
# harm_D : COUNT HARMONISATION.  (series cumulative confirmed deaths at the anchor)
#          / (cumulative confirmed deaths EVER reported for events up to the anchor).
#   harm_D = 1.000 if the 314-death Ituri block of 29 Oct is spurious and nothing else is
#   unconsolidated; 6,082/6,396 = 0.951 if that block is wholly real.
#     * TWENTY-NINE consecutive reporting days with the block out of the count.
#     * THE ORGANIC ITURI TRAJECTORY HAS RUN PAST THE HARMONISED FIGURE BY +154 WITH NO STEP:
#       3,832 (23 Nov) ... 3,904 (29 Nov) against the 3,750 highlighted on 30 Oct.
#     * EXTERNAL TALLIES MATCH THE SERIES EXACTLY: Reuters via Daily Maverick (29 Nov), AP via
#       The Philadelphia Inquirer (30 Nov) and Euronews/AFP (30 Nov) all carry 12,254 confirmed
#       cases and 6,025 deaths -- the series' own 27 November row.
#   What keeps the median below 1.000:
#     * Contagion Live (22 Nov 2026) reports SUSPECTED cases and deaths TEMPORARILY EXCLUDED
#       from the official counts pending data standardisation, with totals expected to change;
#       nothing located since resolves it.
#     * Ituri's 493 confirmed deaths "to be allocated" are unchanged since 16 October.
#     * The wires misdate the cut-off by two days on identical figures (idx 115), and ECDC
#       still describes the counts as under continuous review and harmonisation.
#   Net: 0.994 -> 0.996 [0.960, 0.9998].
HM_MED, HM_LO, HM_HI = 0.996, 0.960, 0.9998
harm_D = prior_p(HM_MED, HM_LO, HM_HI, N)

# -----------------------------------------------------------------------------------------
# pre_D / pre_C : the PRE-DECLARATION block -- events before the 15 May 2026 declaration that
#   never entered any series.  The block is fixed in ABSOLUTE size, so its SHARE falls as the
#   cumulative grows; the medians below are DERIVED from the carried-forward absolute blocks.
#   Anchored by this outbreak's own retrospective record review (Mongbwalu: 45 community deaths
#   for 1 Apr - 14 May never notified) and bounded above by the peer-reviewed back-calculation
#   (Verheyden & Mudogo, Int J Infect Dis, 8 Oct 2026, doi 10.1016/j.ijid.2026.109170): ~20-38
#   circulating cases at the declaration.  NEW CORROBORATION, not enlargement: Reuters reports
#   a health-ministry situation report for Mongbwalu recording 100 unexplained deaths in the
#   six weeks before the outbreak was declared -- inside the block already carried.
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
# CFR_adj : delay-adjusted CFR among ASCERTAINED cases, computed above from the SERIES, then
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
#       ascertained, earliest-treated subgroup -- 63/397 = 15.9% on the data of 25 Oct.  STILL
#       NOT REFRESHED (five weeks).  A LOWER bound, carried by the 0.265 tail.
#     * Upper tail: epiforecasts' structural infection CFR, in the build of 27 Nov 2026 (data
#       to 24 Nov), is 0.49-0.55 (30% CrI) and 0.40-0.63 (90%) -- still centred above the whole
#       published BDBV benchmark range, which is why it is admitted at the hi bound only.
#     * COHERENCE CHECK against the Imperial/INRB deck is printed below.
#   Care-seeking evidence from inside the outbreak continues to say the confirmed series is
#   severity-enriched, and on balance MORE so this window: referral of investigated suspects
#   fell to 49.3%; FEWER THAN 15% of new confirmed cases came from known contact lists on the
#   Africa CDC data of 5 Nov (Reuters, 23 Nov), against the ~20% of the August Emergency
#   Committee report; post-mortem samples continued to test positive about twice as often as
#   samples from living suspects on every published day (North Kivu 32-34% against 13-14%).
#   That argues c_true is if anything LOWER than 0.365 (a higher case factor), but no benchmark
#   has moved, so the parameter is HELD at 0.365 [0.265, 0.500] for the EIGHTH round and the
#   argument is carried in the reasoning file as an asymmetry in the residual uncertainty.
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
#      Item1_11-11.pdf: modelled estimates attributed to the WHO Collaborating Centre at
#      Imperial College London with INRB, data as of 8 Nov 2026.  NATIONAL 46% OF INFECTIONS
#      DETECTED (45-48%) -> factor 2.17 (2.08-2.22).  Regionally: Greater Bunia 55% (1.82),
#      Central Ituri 45% (2.22), Haut-Uele and Nia Nia 33% (3.03), Nord-Kivu 45% (2.22).
#      RE-CHECKED at this cutoff: no newer deck and no newer agency ascertainment figure was
#      located, so it is now 21 days old relative to the anchor.  Its denominator is
#      INFECTIONS, so it is an UPPER bound on the symptomatic-case multiplier.
#  (b) epiforecasts BVDOutbreakSize joint Bayesian nowcast, RE-READ at this cutoff: stable
#      build last updated 27 Nov 2026 with data to 24 Nov 2026.  Cumulative INFECTIONS 30% CrI
#      22,492-26,813, 60% 20,297-29,698 and 90% 17,228-36,013 against the 12,021 confirmed
#      cases of 24 Nov in the repo series, i.e. the page's own "roughly 1.4-3.0 times" and a
#      log-central multiplier of about 2.04.  Also an UPPER bound, for the same reason.
#      The joint fit now PASSES its convergence checks with warnings (worst R-hat 1.02, lowest
#      bulk ESS 60, no divergent transitions), where last round it failed them.
#  (c) WHO Secretariat, second IHR (2005) Emergency Committee meeting report (28 Aug 2026,
#      indicators to 12 Aug): "the true size of the epidemic is 3 to 4 times larger than
#      reflected by surveillance data".  109 days stale at this anchor.  The THIRD Emergency
#      Committee's updated Temporary Recommendations were published on 25 Nov 2026 and the
#      accompanying WHO news release of 27 Nov 2026 restates NO multiplier (fetched at this
#      cutoff), so a third milestone has passed without an agency repeating one.
#  (d) Africa CDC, AP copy via ABC News, 2 Sep 2026: "the true number of cases may be three
#      times the recorded figure" -- 91 days stale.  Yap Boum (Africa CDC), AP via The Canadian
#      Press, 21 Aug 2026: 30-40% of cases detected, a factor of 2.5-3.3 -- 103 days stale.
#  (e) WHO's Olivier Le Polain, quoted by Reuters on 23 Nov 2026: evidence continues to be
#      found that a proportion of cases and deaths were never detected, and under-detection is
#      likely worse in remote, hard-to-reach areas; the same wire recalls WHO's July statement
#      that the outbreak was two to four times larger than the data indicated.  QUALITATIVE --
#      it keeps the upper tail open but adds no new central value.
#  ELICITATION, by the same construction as last round:
#      live anchors  Imperial/INRB 1/0.46 = 2.17 ; epiforecasts 24,562/12,021 = 2.04
#                    mean = 2.11, both UPPER bounds on the symptomatic factor
#      stale officials  WHO 3-4x, Africa CDC 3x, Yap Boum 2.5-3.3x ; mean = 3.13
#      blend 0.7 live / 0.3 stale = 0.7 x 2.11 + 0.3 x 3.13 = 2.41
#  Net: median HELD at 2.40; LOWER bound 1.60 -> 1.55 because the epiforecasts page's own floor
#  moved 1.5x -> 1.4x on INFECTIONS and the symptomatic floor must sit at or below it; UPPER
#  bound HELD at 4.20 (the stale official 3-4x and Le Polain's statement keep the tail open).
EXT_C_MED, EXT_C_LO, EXT_C_HI = 2.40, 1.55, 4.20
EXT_C_TEMPER = 1.0   # full weight: TWO sources, one official and uncertainty-quantified, and
#                      it is the only statement about the case stream.
IMPERIAL_DETECTED = (0.46, 0.45, 0.48)
IMPERIAL_ASOF = "2026-11-08"

# --- external likelihood 2: epiforecasts implied DEATH factor, TEMPERED ---------------------
#  Built from the SAME build (last updated 27 Nov 2026, data to 24 Nov 2026): structural CFR
#  0.45-0.57 (60% CrI) and 0.40-0.63 (90%) applied to cumulative infections 20,297-29,698 (60%)
#  and 17,228-36,013 (90%), against the 5,904 confirmed deaths of 24 Nov in the repo series.
#  Its target is the REPORTED SERIES, so it is evaluated at 1/rho_D_series.  The centres are
#  GEOMETRIC means of the 60% interval, because the likelihood is on the log scale.
EPI_INF30 = (22492.0, 26813.0)
EPI_INF60 = (20297.0, 29698.0)
EPI_INF90 = (17228.0, 36013.0)
EPI_CFR30 = (0.49, 0.55)
EPI_CFR60 = (0.45, 0.57)
EPI_CFR90 = (0.40, 0.63)
EPI_CONF_CASES, EPI_CONF_DEATHS, EPI_CUTOFF = 12021.0, 5904.0, "2026-11-24"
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
#  infection CFR sits above the whole published BDBV benchmark range, so the near-equality of
#  case and death ascertainment it implies is an identifying assumption, not a measurement;
#  (iii) the page reports no stream-specific ascertainment fraction and no expected confirmed
#  deaths, so the death stream cannot be validated; (iv) it is not independent of the case
#  likelihood.  Ground (v) of last round -- the fit failing its own convergence checks -- is
#  now LARGELY RESOLVED: the joint fit passes with warnings (R-hat 1.02, bulk ESS 60, no
#  divergences).  The temper is therefore PARTIALLY RESTORED 0.25 -> 0.33, not fully to the
#  0.35 of two rounds ago, because the page still calls the estimates provisional and the
#  isolation (94 divergences), cases (23) and exports (bulk ESS 27) sub-fits still fail.
EXT_D_TEMPER = 0.33
print("\nexternal DEATH likelihood rebuilt from the epiforecasts build of 27 Nov (data to %s):"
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
      " the INCIDENT-window version gives %.4f (15-20 Nov 0.8774)" % (inv, O_MED, inv_win))
print("Reuters-scaled national death reporting rate %.4f vs this model's posterior rho_D"
      " %.4f -- Reuters sits BELOW, so the low tail stays open"
      % (BUNIA_SCALED_NATIONAL, qD[iM]))

# --- coherence of the live external anchors with this model's death channel -----------------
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
    ("c_true 0.159 (Africa CDC health-worker crude, lag-confounded)", {"CT": 0.159}),
    ("c_true 0.251 (EID 2026 post-intervention, ascertainment-adjusted)", {"CT": 0.251}),
    ("c_true 0.314 (EID 2026 pre-intervention, ascertainment-adjusted)", {"CT": 0.314}),
    ("c_true 0.328 (pooled BDBV meta-analysis)", {"CT": 0.328}),
    ("c_true %.3f (epiforecasts structural infection CFR, 27 Nov build)" % _cfr_med,
     {"CT": round(_cfr_med, 3)}),
    ("CFR_adj at 3 d delay", {"CA": CFR_ADJ_LO}),
    ("CFR_adj at 10 d delay", {"CA": CFR_ADJ_HI}),
    ("harm_D %.4f (the 29 Oct Ituri block is spurious)" % HM_HI, {"HM": HM_HI}),
    ("harm_D 0.994 (last round's value)", {"HM": 0.994}),
    ("harm_D %.3f (the 29 Oct Ituri block is wholly real)" % HARM_RATIO_IF_REAL,
     {"HM": HARM_RATIO_IF_REAL}),
    ("f %.3f (outside-network share low)" % F_LO, {"F": F_LO}),
    ("f %.3f (outside-network share high)" % F_HI, {"F": F_HI}),
    ("rho_out %.3f (widened floor)" % O_LO, {"O": O_LO}),
    ("rho_out %.4f (FULL four-province pooled swab/alert, 21-29 Nov)" % POOL4, {"O": POOL4}),
    ("rho_out %.4f (national-test ROBUST pooled)" % POOL4R, {"O": POOL4R}),
    ("rho_out %.4f (SCREEN-CONSISTENT pooled, the cross-round comparable)" % POOL4R2,
     {"O": POOL4R2}),
    ("rho_out 0.559 (Mongbwalu record review)", {"O": MONGBWALU_RECORD_REVIEW}),
    ("rho_out 0.622 (last round's value)", {"O": 0.622}),
    ("rho_out %.4f (WHO national burial COMPLETION, week 46, carried forward)"
     % (WHO_SDB_W46[0] / WHO_SDB_W46[1]), {"O": WHO_SDB_W46[0] / WHO_SDB_W46[1]}),
    ("resid 1.0 (no residual reporting loss)", {"R": 1.0}),
    ("resid %.3f (lower bound: insecurity, closures and lab failures bite)" % R_LO,
     {"R": R_LO}),
    ("resid 0.911 (last round's value)", {"R": 0.911}),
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
    "community_share_window_21Nov_29Nov": WIN_SHARE,
    "community_equivalent_increment_series_basis": COM_EQUIV_INC,
    "cumulative_community_equivalent_share_g": g_cum,
    "g_external_corroboration": {"north_kivu_25Nov": NK_OUTSIDE_SHARE,
                                 "africa_cdc_5Nov_floor": AFRICACDC_OUTSIDE_SHARE_5NOV},
    "death_narration_gap_units": death_gap,
    "case_narration_gap_units": case_gap,
    "narration_test_national_swabs": nat_swabs,
    "narration_test_failing_days": FAIL_DAYS,
    "province_screen_under_narrating_days": SCR,
    "harmonisation_block_deaths": HARM_BLOCK,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
    "ituri_cumulative_deaths_at_anchor": ITURI_CUM_D_ANCHOR,
    "ituri_swab_per_alert": it_s / it_a,
    "ituri_swab_per_alert_nat_robust": it_s_r / it_a_r,
    "ituri_swab_per_alert_screen": it_s_r2 / it_a_r2,
    "ituri_safeburial_per_alert": it_bu / it_al,
    "north_kivu_swab_per_alert": nk_s / nk_a,
    "north_kivu_swab_per_alert_nat_robust": nk_s_r / nk_a_r,
    "north_kivu_swab_per_alert_screen": nk_s_r2 / nk_a_r2,
    "north_kivu_safeburial_per_alert": nk_bu / nk_al,
    "ituri_plus_nk_safeburial_per_alert": (it_bu + nk_bu) / (it_al + nk_al),
    "haut_uele_swab_per_alert": hu_s / hu_a,
    "haut_uele_27Nov_line_excluded_as_printed": list(HU_27NOV_AS_PRINTED),
    "tshopo_swab_per_alert": ts_s / ts_a,
    "bas_uele_swab_per_alert": bu_s / bu_a,
    "four_province_pooled_swab_per_alert": POOL4,
    "four_province_pooled_swab_per_alert_nat_robust": POOL4R,
    "four_province_pooled_swab_per_alert_screen_consistent": POOL4R2,
    "five_province_pooled_swab_per_alert": POOL5,
    "four_province_pooled_prev_window_full": POOL4_PREVW,
    "four_province_pooled_prev_window_nat_robust": POOL4_PREVW_R,
    "four_province_pooled_prev_window_screen_consistent": POOL4_PREVW_R2,
    "who_national_burial_completion_wk46_carried": WHO_SDB_W46[0] / WHO_SDB_W46[1],
    "who_national_burial_completion_wk45_carried": WHO_SDB_W45[0] / WHO_SDB_W45[1],
    "who_burial_completion_updated_this_round": WHO_SDB_UPDATED_THIS_ROUND,
    "reuters_excess_mortality": {
        "bunia_official": REUTERS_BUNIA_OFFICIAL, "bunia_excess": REUTERS_BUNIA_EXCESS,
        "bunia_implied_local_rho_D_upper_bound": BUNIA_IMPLIED_RHO_D,
        "imperial_regional_ratio": IMPERIAL_REGIONAL_RATIO,
        "bunia_scaled_national": BUNIA_SCALED_NATIONAL,
        "mongbwalu_largest_cemetery_only": MONGBWALU_LARGEST_ONLY,
        "mongbwalu_record_review": MONGBWALU_RECORD_REVIEW,
        "urls": ["https://www.tbsnews.net/world/fields-graves-hidden-deaths-reveal-scale-"
                 "ebola-disaster-1611361",
                 "https://www.dailymaverick.co.za/article/2026-11-29-ebola-deaths-in-congo-"
                 "exceed-6000-government-data-show/"],
    },
    "samples_per_day": samples_day,
    "samples_per_day_prev": SAMPLES_PREV,
    "pooled_positivity": positivity,
    "pooled_positivity_prev": POSITIVITY_PREV,
    "samples_per_confirmed_case": samples_per_confirmation,
    "samples_per_confirmed_case_prev": SPC_PREV,
    "alerts_per_day": sum(ALERTS.values()) / len(ALERTS),
    "alert_to_suspect_validation_rate": validation_rate,
    "death_alerts_per_day": sum(DEATH_ALERTS.values()) / len(DEATH_ALERTS),
    "death_alerts_per_day_prev": DEATH_ALERTS_PREV,
    "investigation_rate_pooled": sum(INVESTIGATED.values()) / sum(VALIDATED.values()),
    "referral_rate_pooled": refer,
    "referral_rate_prev": REFER_PREV,
    "insp_pooled_contact_followup": follow,
    "insp_pooled_contact_followup_prev_window": follow_prev,
    "who_weekly_contact_followup_wk46_carried": WHO_FOLLOW_W46,
    "who_weekly_contact_followup_wk45_carried": WHO_FOLLOW_W45,
    "who_don_14day_contact_followup_17Nov": WHO_DON_14DAY_17NOV,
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
        "regional_detected": {"Greater Bunia": 0.55, "Central Ituri": 0.45,
                              "Haut-Uele and Nia Nia": 0.33, "Nord-Kivu": 0.45},
        "deck_observed_cases_national": 10100.0,
        "repo_series_cases_same_date": IMP_C,
        "implied_infection_fatality_ratio_with_this_model": imp_true_d / imp_inf,
        "newer_deck_located_at_this_cutoff": False,
        "url": "https://apps.who.int/gb/MSPI/pdf_files/2026/11/Item1_11-11.pdf",
    },
    "epiforecasts_build": {
        "last_updated": "2026-11-27", "data_cutoff": EPI_CUTOFF,
        "infections_30CrI": list(EPI_INF30), "infections_60CrI": list(EPI_INF60),
        "infections_90CrI": list(EPI_INF90),
        "cfr_30CrI": list(EPI_CFR30), "cfr_60CrI": list(EPI_CFR60),
        "cfr_90CrI": list(EPI_CFR90),
        "confirmed_cases_at_cutoff": EPI_CONF_CASES,
        "confirmed_deaths_at_cutoff_from_repo_series": EPI_CONF_DEATHS,
        "log_central_infection_multiplier": EPI_MULT,
        "stated_infection_multiplier_range": [1.4, 3.0],
        "convergence": {"worst_rhat_joint": 1.02, "rhat_threshold": 1.05,
                        "lowest_bulk_ess_joint": 60, "ess_threshold": 100,
                        "divergences_joint": 0,
                        "status": "joint fit PASSES with warnings; sub-fits still fail"},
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
