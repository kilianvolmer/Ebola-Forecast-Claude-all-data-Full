#!/usr/bin/env python3
# =========================================================================================
# UNDERREPORTING (ASCERTAINMENT) NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-12-08 ; information cutoff 2026-12-08T01:00Z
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
# METHOD (unchanged in structure from the 2026-11-10 .. 2026-12-01 rounds)
#   (0) anchor + delay correction.  CFR deconvolution as in cfr::cfr_static /
#       cfr::estimate_ascertainment (Epiverse-TRACE), correction of Nishiura, Klinkenberg,
#       Roberts & Heesterbeek, PLoS ONE 2009;4(8):e6852:
#           u_T = sum_i c_i F(T-i) / sum_i c_i ;   CFR_adj = D_T / (C_T u_T)
#       u_T < 1 strips from the denominator the deaths among RECENTLY reported cases that have
#       not yet occurred / not yet been reported, so DELAY is not read as UNDERREPORTING.
#   (a) DEATH channel -- mechanistic decomposition
#           rho_D = [ (1-f)*rho_etc + f*rho_out ] * resid * pre_D
#   (b) CASE channel -- coherence identity (generalises the textbook CFR inversion, which
#       assumes deaths are perfectly ascertained)
#           c_true = CFR_adj * rho_C / rho_D   =>   rho_C = (c_true/CFR_adj)*rho_D*(pre_C/pre_D)
#   (c) harm_D -- COUNT HARMONISATION (series / ever-reported, <= 1).  The CSV carries rho_D
#       on the EVER-REPORTED basis, which is the estimand.
#   (d) every judgment call is a NAMED parameter elicited as (median, 5th, 95th) and sampled
#       as a two-piece ("split") normal on the logit (bounded) or log (positive) scale.
#   (e) 300,000 joint Monte-Carlo draws; two external statements enter as tempered importance
#       weights on the JOINT draw.
#
# WHAT IS NEW THIS ROUND
#   * THE BURIAL / POST-MORTEM-SWAB CHANNEL MEASURABLY IMPROVED over the six reporting days
#     30 Nov - 5 Dec: the cross-round-comparable SCREEN-CONSISTENT pooled swab/alert ratio
#     0.692 -> 0.742 and the FULL reading 0.430 -> 0.679, with the national narration test
#     failing on only one of six days (and for narration ABSENCE, not measured collapse).
#     rho_out is raised, but DAMPED, because a six-day window is 4% of the cumulative deaths
#     the estimand is about and because last round's lesson was that a one-window move is not
#     a trend.
#   * THE TWO `resid` INDICATORS PARTLY RECOVERED (samples per confirmed case 7.83 -> 8.14,
#     INSP contact follow-up 78.9% -> 81.5% with no downward streak) BUT ACTIVE CASE-FINDING
#     REACHED A NEW LOW: Africa CDC's 3 Dec briefing puts only 11% of newly detected cases on
#     known contact lists (under 15% on 5 Nov) and only about 27% of the expected contacts
#     ever identified.  `resid` is restored by only +0.002.
#   * INSECURITY STEPPED UP AT AND JUST AFTER THE ANCHOR: WHO evacuated/repositioned 31 staff
#     from seven Ituri health zones plus Wamba and Uvira; Africa CDC evacuated 24 responders
#     from Lita, Nizi, Nyakunde and Mongbwalu; two Ituri laboratories stopped operating and
#     three Ebola checkpoints closed; about 114,000 newly displaced.  This keeps the LOW tails
#     open rather than moving medians, because it lands at the end of a cumulative estimand.
#   * COUNT HARMONISATION STRENGTHENED AGAIN: ECDC's event page of 2 Dec carries the series'
#     1 Dec national row AND Ituri's provincial row exactly; the organic Ituri death
#     trajectory is now +244 past the 30 Oct harmonised figure after 35 reporting days.
#   * The epiforecasts DEVELOPMENT build (data to 4 Dec) replaces the stable build (still at
#     24 Nov) for both external likelihoods; its DEATHS sub-fit now shows divergences, so the
#     external DEATH temper is trimmed 0.33 -> 0.28.
#
# SAFETY BOUNDARY: population-level surveillance and epidemiology only.  Sample counts, test
# positivity and swab-per-alert ratios are used ONLY as aggregate surveillance-coverage
# indicators.  No laboratory, diagnostic, clinical-management or other protocol-like
# operational detail is searched for, opened, summarised, stored or used anywhere here.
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
CFR_JSON = os.path.join(CODE, "2026-12-08_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-12-08_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-12-08_full.csv")

FORECAST_DATE = "2026-12-08"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-12-08T01:00Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261208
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
# cumulative confirmed cases OR cumulative confirmed deaths.  DERIVED, never asserted.
# The runtime frame for this run said 2026-12-06 ("the most recent Sunday"), but the series
# carries NO row for 2026-12-06: its last reporting day is 2026-12-05 (INSP SitRep N.205).
# The agent contract defines anchor_date from the series, so THE FILE WINS and the script
# says so loudly.  The anchor COUNTS are unaffected either way, because no data exist for
# 6 December.
cutoff_date = d(CUTOFF[:10])
cand = [x for x in rows if d(x[0]) <= cutoff_date]
ANCHOR = cand[-1][0]
CONTRACT_ANCHOR = "2026-12-06"
CONTRACT_SERIES_END = "2026-12-05"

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
assert ANCHOR == CONTRACT_SERIES_END, "the runtime frame's stated series end must hold"
rec_rows = [(x[0], x[3]) for x in use if x[3] is not None]
REC_SERIES, REC_ASOF = float(rec_rows[-1][1]), rec_rows[-1][0]
ISO_ANCHOR = use[-1][4]

# the historical series gap at 2026-11-02 (INSP published no SitRep for that reporting day:
# the numbering runs N.171 for 1 Nov straight to N.173 for 3 Nov).  Five weeks behind the
# anchor; handled by interpolating the cumulative case curve onto a daily grid before
# differencing.  THIS window (30 Nov - 5 Dec) has NO gap: six of six days are narrated
# (INSP SitReps N.200 - N.205).
SERIES_DATES = set(x[0] for x in use)
assert "2026-11-02" not in SERIES_DATES, "the 2026-11-02 gap is expected and handled"
GAP_DATE = "2026-11-02"
WIN_DATES = ["2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04",
             "2026-12-05"]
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
# (data/context-summaries/context_summary.json).  5 d central; 3-10 d propagated to the bounds.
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
print("cutoff %s -> anchor_date %s   (runtime frame said %s: %s)"
      % (CUTOFF, ANCHOR, CONTRACT_ANCHOR,
         "AGREES" if ANCHOR == CONTRACT_ANCHOR else
         "THE FILE WINS -- the series carries no row for " + CONTRACT_ANCHOR))
print("C_T=%.0f confirmed cases   D_T=%.0f confirmed deaths   crude CFR=%.5f"
      % (C_T, D_T, crude))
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
# INSP SitReps N.200 (30 Nov) .. N.205 (5 Dec) as narrated in
# data/spread-summaries/spread_summary.json row 0 (national record).  All SIX reporting days
# carry both the new-case count and the community / treatment-centre death split.
SPLIT = {"2026-11-30": (26, 14), "2026-12-01": (25, 15), "2026-12-02": (27, 20),
         "2026-12-03": (30, 19), "2026-12-04": (20, 11), "2026-12-05": (30, 13)}
CASE_NEW = {"2026-11-30": 60, "2026-12-01": 58, "2026-12-02": 66, "2026-12-03": 67,
            "2026-12-04": 51, "2026-12-05": 90}
by = {x[0]: x for x in use}
WIN_START = "2026-11-29"
WIN_START_D = float(by[WIN_START][2])
WIN_START_C = float(by[WIN_START][1])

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
print("\nanchor-window closure (30 Nov - 5 Dec) of the daily community / intra-CTE death"
      " split:")
print("  community %d + intra-CTE %d = %d against the series increment %.0f (gap %+d);"
      " narrated new confirmed cases %d against the series increment %.0f (gap %d)"
      % (com_win, cte_win, tot_win, series_d_inc, death_gap,
         sum(CASE_NEW.values()), C_T - WIN_START_C, case_gap))
assert case_gap == 0, "the case narration must close exactly"
assert death_gap == 0 and all(v == 0 for v in day_death_gap.values()), \
    "this window's death narration is expected to close exactly on all six days"
print("  per-day death narration gaps: all zero (six of six days close exactly -- a second"
      " consecutive window of exact closure)")

WIN_SHARE = com_win / tot_win                 # incident community share, narrated basis
COM_EQUIV_INC = com_win * series_d_inc / tot_win
# Cumulative community-equivalent share g, carried forward from the 2026-12-01 run's
# g = 0.617372896501437 at 6,082 deaths
# (reasoning/code/2026-12-01_underreporting-full_diagnostics.json).
G_PREV_SHARE, G_PREV_D = 0.617372896501437, 6082.0
assert G_PREV_D == WIN_START_D, "the carried-forward g must be anchored at the window start"
g_cum = (G_PREV_SHARE * G_PREV_D + COM_EQUIV_INC) / D_T
WIN_SHARE_HIST = [0.760, 0.683, 0.617, 0.629, 0.704, 0.644, 0.647, 0.600, 0.668, 0.643,
                  0.596, 0.646, 0.645]
print("anchor-window (30 Nov - 5 Dec) incident community share of confirmed deaths:"
      " %d/%d = %.4f  (previous thirteen windows %s; mean %.3f)"
      % (com_win, tot_win, WIN_SHARE, WIN_SHARE_HIST,
         sum(WIN_SHARE_HIST) / len(WIN_SHARE_HIST)))
print("cumulative community-equivalent share g = (%.6f x %.0f + %.2f) / %.0f = %.6f"
      % (G_PREV_SHARE, G_PREV_D, COM_EQUIV_INC, D_T, g_cum))
# External corroboration of g, all about CONFIRMED deaths and so comparable with g:
NK_OUTSIDE_SHARE = 453.0 / 725.0            # North Kivu provincial, 25 Nov 2026
AFRICACDC_OUTSIDE_SHARE_5NOV = 0.60         # Africa CDC data of 5 Nov 2026, ">60%"
# NEW this window: North Kivu's own 5 Dec death-alert ORIGIN breakdown sizes the
# "counted-but-outside" middle category that caps the f offset.
NK_5DEC_ALERT_ORIGIN = {"community": 35, "health_care_establishment": 41,
                        "treatment_centre": 11}
_nk5 = sum(NK_5DEC_ALERT_ORIGIN.values())
print("  external corroboration of g: North Kivu 453/725 = %.4f outside treatment centres"
      " (25 Nov); Africa CDC >%.0f%% outside health facilities (5 Nov)"
      % (NK_OUTSIDE_SHARE, 100 * AFRICACDC_OUTSIDE_SHARE_5NOV))
print("  North Kivu death-alert ORIGIN, 5 Dec: community %d (%.1f%%), health-care"
      " establishment %d (%.1f%%), treatment centre %d (%.1f%%) -- the middle category is"
      " outside the ETC network but still COUNTED, which is what caps the f offset"
      % (NK_5DEC_ALERT_ORIGIN["community"], 100 * NK_5DEC_ALERT_ORIGIN["community"] / _nk5,
         NK_5DEC_ALERT_ORIGIN["health_care_establishment"],
         100 * NK_5DEC_ALERT_ORIGIN["health_care_establishment"] / _nk5,
         NK_5DEC_ALERT_ORIGIN["treatment_centre"],
         100 * NK_5DEC_ALERT_ORIGIN["treatment_centre"] / _nk5))

# --- THE 29 OCTOBER ITURI DATA HARMONISATION: STILL OUT OF THE COUNT, NOW 35 DAYS ----------
ITURI_CUM_D = {"2026-11-30": 3918.0, "2026-12-01": 3932.0, "2026-12-02": 3946.0,
               "2026-12-03": 3963.0, "2026-12-04": 3974.0, "2026-12-05": 3994.0}
HARM_ITURI_PRE, HARM_ITURI_POST = 3436.0, 3750.0
HARM_BLOCK = HARM_ITURI_POST - HARM_ITURI_PRE
EVER_D_IF_REAL = D_T + HARM_BLOCK
HARM_RATIO_IF_REAL = D_T / EVER_D_IF_REAL
ITURI_CUM_D_ANCHOR = ITURI_CUM_D["2026-12-05"]
_prev = None
for k in sorted(ITURI_CUM_D):
    if _prev is not None:
        assert ITURI_CUM_D[k] >= _prev, "Ituri cumulative deaths must be monotone"
    _prev = ITURI_CUM_D[k]
assert ITURI_CUM_D_ANCHOR > HARM_ITURI_POST, \
    "the organic Ituri trajectory is expected to have overtaken the harmonised figure"
# ECDC public event page, 2 Dec 2026 (data to 1 Dec): national 12,484 / 6,162 AND Ituri
# 8,320 / 3,932 -- both reproduce the repo series' 1 December rows exactly, which is the
# first PROVINCIAL-level external match of the series.
ECDC_ASOF = "2026-12-01"
ECDC_NAT = (12484.0, 6162.0)
ECDC_ITURI_D = 3932.0
assert (float(by[ECDC_ASOF][1]), float(by[ECDC_ASOF][2])) == ECDC_NAT, \
    "ECDC's national pair must reproduce the series row for 1 Dec"
assert ITURI_CUM_D[ECDC_ASOF] == ECDC_ITURI_D, \
    "ECDC's Ituri death count must reproduce the narrated provincial row for 1 Dec"
# Against: Africa CDC's 3 Dec briefing figures match NEITHER the 1 Dec nor the 2 Dec row.
AFRICACDC_3DEC = (12515.0, 6166.0)
assert (float(by["2026-12-01"][1]), float(by["2026-12-01"][2])) != AFRICACDC_3DEC
assert (float(by["2026-12-02"][1]), float(by["2026-12-02"][2])) != AFRICACDC_3DEC
print("\nIturi cumulative confirmed deaths at the anchor (narrated): %.0f, i.e. %+.0f relative"
      " to the 30 Oct post-harmonisation highlight figure of %.0f -- the organic trajectory"
      " has run past it with no step change, 35 reporting days out."
      % (ITURI_CUM_D_ANCHOR, ITURI_CUM_D_ANCHOR - HARM_ITURI_POST, HARM_ITURI_POST))
print("  ECDC (2 Dec, data to 1 Dec) reproduces the series NATIONALLY (%.0f / %.0f) AND for"
      " ITURI (%.0f deaths); Africa CDC's 3 Dec briefing (%.0f / %.0f) matches no series row"
      % (ECDC_NAT[0], ECDC_NAT[1], ECDC_ITURI_D, AFRICACDC_3DEC[0], AFRICACDC_3DEC[1]))
print("if the +%.0f block were real, ever-reported deaths would be %.0f and the series would"
      " carry %.4f of them (the floor of harm_D)"
      % (HARM_BLOCK, EVER_D_IF_REAL, HARM_RATIO_IF_REAL))

# --- direct swab-per-death-alert measurements in the anchor window (all in-repo) ------------
# INSP daily safe-burial reporting, data/npi-summaries/npi_summary.json (Ituri idx 4;
# North Kivu idx 70; Haut-Uele idx 119; Tshopo idx 112; Bas-Uele idx 182).
# ITURI -- alert counts are the "alerts handled / received" figures; published completion
# percentages reproduce them on every day that gives both (asserted).
ITURI_ALERTS = {"2026-11-30": 85, "2026-12-01": 60, "2026-12-02": 92, "2026-12-03": 82,
                "2026-12-04": 63, "2026-12-05": 70}
ITURI_BURIALS = {"2026-11-30": 60, "2026-12-01": 43, "2026-12-02": 74, "2026-12-03": 47,
                 "2026-12-04": 54, "2026-12-05": 45}
ITURI_PCT = {"2026-11-30": 0.71, "2026-12-01": 0.72, "2026-12-02": 0.80,
             "2026-12-04": 0.86, "2026-12-05": 0.64}
ITURI_SWABS = {"2026-11-30": 65, "2026-12-01": 14, "2026-12-02": 71, "2026-12-03": 11,
               "2026-12-04": 47, "2026-12-05": 48}
# 3 Dec is published on a DIFFERENT denominator ("82 alerts handled, 47 of the 76 eligible
# burials carried out"), so it is excluded from the percentage reproduction check and flagged.
ITURI_3DEC_ELIGIBLE = 76
for k, pc in ITURI_PCT.items():
    implied = ITURI_BURIALS[k] / pc
    assert abs(implied - ITURI_ALERTS[k]) <= 1.6, \
        "published completion %% must reproduce the raw alert count at " + k
# Ituri's 30 Nov swab line is internally inconsistent ("65 of 75 swabs taken (11 failures,
# 11%)" -- 75-65 = 10, not 11 -- "16 bodies swabbed or secured").  The primary swab count
# (65) is used and the inconsistency is logged as a data-quality signal.
ITURI_30NOV_SWAB_LINE = {"taken": 65, "planned": 75, "failures_printed": 11,
                         "secured_or_swabbed_printed": 16}
assert (ITURI_30NOV_SWAB_LINE["planned"] - ITURI_30NOV_SWAB_LINE["taken"]
        != ITURI_30NOV_SWAB_LINE["failures_printed"]), \
    "the 30 Nov Ituri swab line is expected to be internally inconsistent"

# NORTH KIVU.  Alerts are the "to be processed" figure (new + narrated carry-over), the same
# rule the previous round used for 27 Nov (94 new + 28 postponed = 122).
NK_ALERTS = {"2026-11-30": 77, "2026-12-01": 68, "2026-12-02": 80, "2026-12-03": 80,
             "2026-12-04": 88, "2026-12-05": 88 + 86}
NK_ALERTS_NEW_ONLY = {"2026-11-30": 77, "2026-12-01": 68, "2026-12-02": 80,
                      "2026-12-03": 80, "2026-12-04": 88, "2026-12-05": 88}
NK_BURIALS = {"2026-11-30": 74, "2026-12-01": 66, "2026-12-02": 78, "2026-12-03": 74,
              "2026-12-04": 67, "2026-12-05": 80}
NK_SWABS = {"2026-11-30": 69, "2026-12-01": 58, "2026-12-02": 75, "2026-12-04": 76}
# 3 and 5 Dec publish BURIALS ONLY for North Kivu -- a narration ABSENCE, not a measured
# collapse, so neither day can enter the swab ratio.
assert "2026-12-03" not in NK_SWABS and "2026-12-05" not in NK_SWABS

# HAUT-UELE: swab counts are published every day but NO alert count is, so the province has a
# numerator and no denominator this window; it enters the national narrated-swab tally only.
HU_SWABS_NO_DENOM = {"2026-11-30": 2, "2026-12-01": 8, "2026-12-02": 1, "2026-12-03": 5,
                     "2026-12-04": 3, "2026-12-05": 2}
HU_BURIALS = {"2026-11-30": 3, "2026-12-01": 9, "2026-12-02": 2, "2026-12-03": 5,
              "2026-12-04": 3, "2026-12-05": 2}
# TSHOPO: (swabs, alerts, burials) on the days publishing all three.
TSHOPO_SWAB = {"2026-12-04": (0, 12, 0), "2026-12-05": (2, 13, 2)}
# BAS-UELE: kept OUT of the headline pool for cross-round comparability (last window its
# narrated swabs EXCEEDED its alerts), and reported separately; a five-province variant is
# printed.  Days publishing both: 1 Dec (11 swabs, 16 alerts, 2 burials) and 4 Dec (0, 1, 0).
BU_SWAB = {"2026-12-01": (11, 16, 2), "2026-12-04": (0, 1, 0)}
BU_SWABS_NO_DENOM = {"2026-12-02": 2, "2026-12-03": 2}

# --- THE FALSIFIABLE NARRATION TEST --------------------------------------------------------
# A community death enters the series only as a death CONFIRMED BY POST-MORTEM SWAB, so on any
# reporting day the national narrated swab total must be at least the day's confirmed community
# deaths.  Days that fail have provably incomplete narrated swab counts.
nat_swabs = {}
nat_swabs_excl_bu = {}
for k in WIN_DATES:
    core = (ITURI_SWABS.get(k, 0) + NK_SWABS.get(k, 0) + HU_SWABS_NO_DENOM.get(k, 0)
            + TSHOPO_SWAB.get(k, (0, 0, 0))[0])
    bu = BU_SWAB.get(k, (0, 0, 0))[0] + BU_SWABS_NO_DENOM.get(k, 0)
    nat_swabs_excl_bu[k] = core
    nat_swabs[k] = core + bu
FAIL_DAYS = [k for k in WIN_DATES if nat_swabs[k] < SPLIT[k][0]]
print("\nfalsifiable narration test (national narrated swabs >= confirmed community deaths):")
for k in WIN_DATES:
    print("  %s  narrated swabs %3d (%3d excl. Bas-Uele)   confirmed community deaths %2d"
          "   %s" % (k, nat_swabs[k], nat_swabs_excl_bu[k], SPLIT[k][0],
                     "FAIL" if k in FAIL_DAYS else "ok"))
assert FAIL_DAYS == ["2026-12-03"], "the test is expected to fail on exactly 3 Dec"
print("  -> ONE failing day of six (last window: two of nine), and 3 Dec fails because NORTH"
      " KIVU published burials only that day: a narration ABSENCE, not a measured collapse.")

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
assert SCR["Ituri"] == ["2026-12-03"]
assert SCR["North Kivu"] == []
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


IT_SW_DAYS = {k: ITURI_ALERTS[k] for k in ITURI_SWABS}
NK_SW_DAYS = {k: NK_ALERTS[k] for k in NK_SWABS}
it_s, it_a, _ = pool(ITURI_SWABS, IT_SW_DAYS, ITURI_BURIALS)
it_s_r, it_a_r, _ = pool(ITURI_SWABS, IT_SW_DAYS, ITURI_BURIALS, DROP_NAT["Ituri"])
it_s_r2, it_a_r2, _ = pool(ITURI_SWABS, IT_SW_DAYS, ITURI_BURIALS, SCR["Ituri"])
nk_s, nk_a, _ = pool(NK_SWABS, NK_SW_DAYS, NK_BURIALS)
nk_s_r, nk_a_r, _ = pool(NK_SWABS, NK_SW_DAYS, NK_BURIALS, DROP_NAT["North Kivu"])
nk_s_r2, nk_a_r2, _ = pool(NK_SWABS, NK_SW_DAYS, NK_BURIALS, SCR["North Kivu"])
it_bu, it_al = sum(ITURI_BURIALS.values()), sum(ITURI_ALERTS.values())
nk_bu, nk_al = sum(NK_BURIALS.values()), sum(NK_ALERTS.values())
nk_al_new = sum(NK_ALERTS_NEW_ONLY.values())
ts_s = sum(v[0] for v in TSHOPO_SWAB.values())
ts_a = sum(v[1] for v in TSHOPO_SWAB.values())
bu_s = sum(v[0] for v in BU_SWAB.values())
bu_a = sum(v[1] for v in BU_SWAB.values())
hu_s_nodenom = sum(HU_SWABS_NO_DENOM.values())

# POOL = the provinces that publish BOTH a swab count and an alert count (Ituri, North Kivu,
# Tshopo).  Haut-Uele has no denominator this window and is reported separately.
POOL3 = (it_s + nk_s + ts_s) / (it_a + nk_a + ts_a)
POOL3R = (it_s_r + nk_s_r + ts_s) / (it_a_r + nk_a_r + ts_a)
POOL3R2 = (it_s_r2 + nk_s_r2 + ts_s) / (it_a_r2 + nk_a_r2 + ts_a)
POOL4 = (it_s + nk_s + ts_s + bu_s) / (it_a + nk_a + ts_a + bu_a)   # + Bas-Uele variant
# Previous window (2026-11-21..29) on the SAME rules, from
# reasoning/code/2026-12-01_underreporting-full_diagnostics.json.
POOL_PREVW_FULL = 0.430062630480167
POOL_PREVW_R2 = 0.6918819188191881
print("\nswab per death alert in the anchor window (days publishing a swab count):")
print("  Ituri        FULL %d/%d = %.4f   nat-test ROBUST %d/%d = %.4f   SCREEN %d/%d = %.4f"
      % (it_s, it_a, it_s / it_a, it_s_r, it_a_r, it_s_r / it_a_r,
         it_s_r2, it_a_r2, it_s_r2 / it_a_r2))
print("  Ituri        safe burials / alert %d/%d = %.4f  (0.7077 last window)"
      % (it_bu, it_al, it_bu / it_al))
print("  North Kivu   FULL %d/%d = %.4f  (3 and 5 Dec publish burials only: narration absence)"
      % (nk_s, nk_a, nk_s / nk_a))
print("  North Kivu   safe burials / alert, alerts AS PROCESSED %d/%d = %.4f ;"
      " NEW ALERTS ONLY %d/%d = %.4f   (0.8394 last window, as-processed rule)"
      % (nk_bu, nk_al, nk_bu / nk_al, nk_bu, nk_al_new, nk_bu / nk_al_new))
print("  Ituri+NK     safe burials / alert, as processed %d/%d = %.4f ; new alerts only"
      " %d/%d = %.4f   (0.7669 last window, as-processed)"
      % (it_bu + nk_bu, it_al + nk_al, (it_bu + nk_bu) / (it_al + nk_al),
         it_bu + nk_bu, it_al + nk_al_new, (it_bu + nk_bu) / (it_al + nk_al_new)))
print("  Haut-Uele    %d swabs narrated with NO alert denominator published this window"
      " (burials %d); enters the national tally only" % (hu_s_nodenom, sum(HU_BURIALS.values())))
print("  Tshopo       %d/%d = %.4f  (0.2667 last window; on 4 Dec NO intervention or swabbing"
      " at all for 12 alerts)" % (ts_s, ts_a, ts_s / ts_a))
print("  Bas-Uele     %d/%d = %.4f  (kept OUT of the headline pool for cross-round"
      " comparability)" % (bu_s, bu_a, bu_s / bu_a))
print("  POOLED (Ituri+NK+Tshopo)  FULL %.4f   nat-test ROBUST %.4f   SCREEN-CONSISTENT %.4f"
      % (POOL3, POOL3R, POOL3R2))
print("    against last window       FULL %.4f                          SCREEN-CONSISTENT %.4f"
      % (POOL_PREVW_FULL, POOL_PREVW_R2))
print("  + Bas-Uele variant        FULL %.4f" % POOL4)
assert POOL3R2 > POOL_PREVW_R2, "the screen-consistent measure is expected to have improved"

# WHO's INDEPENDENT weekly national safe-burial COMPLETION measure.  STILL NO UPDATE: the
# newest WHO external situation report is 27 (data to 15 Nov), re-checked on the WHO AFRO
# DRC publications page at this cutoff.  Three weeks stale; carries no fresh information.
WHO_SDB_W46 = (1226.0, 1356.0)         # 9-15 Nov (epidemiological week 46), carried forward
WHO_SDB_W45 = (1247.0, 1379.0)         # 2-8 Nov  (epidemiological week 45)
WHO_SDB_UPDATED_THIS_ROUND = False
print("\nWHO independent national safe-burial COMPLETION: STILL NO UPDATE at this cutoff"
      " (newest WHO external situation report is 27, data to 15 Nov); carried forward"
      " week 46 %.4f, week 45 %.4f"
      % (WHO_SDB_W46[0] / WHO_SDB_W46[1], WHO_SDB_W45[0] / WHO_SDB_W45[1]))

# --- REUTERS SATELLITE EXCESS-MORTALITY READING (external, bounding check on rho_D) ---------
REUTERS_BUNIA_OFFICIAL, REUTERS_BUNIA_EXCESS = 707.0, 1000.0
REUTERS_MONGBWALU_OFFICIAL, REUTERS_MONGBWALU_EXCESS_RATIO = 350.0, 1.25
BUNIA_IMPLIED_RHO_D = REUTERS_BUNIA_OFFICIAL / REUTERS_BUNIA_EXCESS
IMPERIAL_REGIONAL_RATIO = 0.46 / 0.55
BUNIA_SCALED_NATIONAL = BUNIA_IMPLIED_RHO_D * IMPERIAL_REGIONAL_RATIO
MONGBWALU_LARGEST_ONLY = 1.0 / REUTERS_MONGBWALU_EXCESS_RATIO
MONGBWALU_RECORD_REVIEW = 57.0 / 102.0
print("\nReuters satellite excess-mortality bounding check (external, 23 and 29 Nov 2026;"
      " unchanged, no newer excess-mortality work located at this cutoff):")
print("  Bunia: official %.0f vs excess >%.0f -> local death reporting rate <= %.3f (an UPPER"
      " bound: excess contains indirect deaths; conservative, smaller sites excluded)"
      % (REUTERS_BUNIA_OFFICIAL, REUTERS_BUNIA_EXCESS, BUNIA_IMPLIED_RHO_D))
print("  scaled to national by the Imperial/INRB regional detection ratio %.3f -> %.3f"
      % (IMPERIAL_REGIONAL_RATIO, BUNIA_SCALED_NATIONAL))
print("  Mongbwalu: largest cemetery alone %.0f%% above the official toll -> <= %.3f; this"
      " outbreak's own Mongbwalu record review gives %.3f"
      % (100 * (REUTERS_MONGBWALU_EXCESS_RATIO - 1), MONGBWALU_LARGEST_ONLY,
         MONGBWALU_RECORD_REVIEW))

# --- national surveillance-throughput indicators of the window (context only, in-repo) ------
# data/context-summaries/context_summary.json idx 18 (contacts), 29 (laboratory backlog),
# 67 (unallocated deaths), 194 (pillar reporting), 209 (alert cascade), 215 (isolation),
# 265 (positivity).
SAMPLES = {"2026-11-30": 514, "2026-12-01": 543, "2026-12-02": 567, "2026-12-03": 491,
           "2026-12-04": 631, "2026-12-05": 443}
POSITIVES = dict(CASE_NEW)
for k in SAMPLES:
    assert POSITIVES[k] == CASE_NEW[k], "daily positives must equal the day's new confirmations"
SAMPLES_PREV = 525.6666666666666
POSITIVITY_PREV = 0.12766856901289367
SPC_PREV = 7.832781456953643
# INSP daily referral of investigated suspects (context idx 215), 1-5 Dec.
TRANSFERRED = {"2026-12-01": (280, 531), "2026-12-02": (266, 540), "2026-12-03": (228, 449),
               "2026-12-04": (264, 567), "2026-12-05": (196, 433)}
REFER_PREV = 0.4928639391056137
# INSP daily national contact follow-up (context idx 18).  Three of the six days publish the
# raw pair; all six publish the rate.  BOTH readings are computed and both are printed.
FOLLOWUP_PAIRS = {"2026-11-30": (31204, 38367), "2026-12-01": (32065, 39496),
                  "2026-12-05": (22933, 28319)}
FOLLOWUP_RATES = {"2026-11-30": 0.813, "2026-12-01": 0.812, "2026-12-02": 0.803,
                  "2026-12-03": 0.826, "2026-12-04": 0.824, "2026-12-05": 0.810}
FOLLOWUP_PREV_RATES = [0.804, 0.757, 0.776, 0.851, 0.821, 0.792, 0.776, 0.744, 0.778]
FOLLOW_PREV_POOLED = 0.7886961427261829
ISOLATION = [by[k][4] for k in WIN_DATES]

samples_day = sum(SAMPLES.values()) / len(SAMPLES)
positivity = sum(POSITIVES[k] for k in SAMPLES) / sum(SAMPLES.values())
samples_per_confirmation = sum(SAMPLES.values()) / sum(POSITIVES[k] for k in SAMPLES)
refer = sum(v[0] for v in TRANSFERRED.values()) / sum(v[1] for v in TRANSFERRED.values())
follow_mean = sum(FOLLOWUP_RATES.values()) / len(FOLLOWUP_RATES)
follow_pooled3 = (sum(v[0] for v in FOLLOWUP_PAIRS.values())
                  / sum(v[1] for v in FOLLOWUP_PAIRS.values()))
follow_prev_mean = sum(FOLLOWUP_PREV_RATES) / len(FOLLOWUP_PREV_RATES)
# the measure used for calibration is the mean of the published daily rates, because only
# three of six days publish the raw pair; the pooled-on-three reading is printed alongside.
FOLLOW_NOW = follow_mean
print("\nnational surveillance throughput, anchor window (published days only):")
print("  samples analysed/day %.1f (prev %.1f) at pooled positivity %.4f (prev %.4f);"
      " SAMPLES PER CONFIRMED CASE %.2f against %.2f (%+.1f%%)"
      % (samples_day, SAMPLES_PREV, positivity, POSITIVITY_PREV,
         samples_per_confirmation, SPC_PREV,
         100 * (samples_per_confirmation / SPC_PREV - 1)))
print("  referral of investigated suspects %.4f (prev %.4f); investigation of validated"
      " suspects 1.0000 on all five published days"
      % (refer, REFER_PREV))
print("  INSP contact follow-up: mean of the six daily rates %.4f (prev window mean %.4f,"
      " pooled %.4f); pooled on the three days publishing the raw pair %.4f;"
      " daily series %s -- no downward streak this window"
      % (follow_mean, follow_prev_mean, FOLLOW_PREV_POOLED, follow_pooled3,
         [FOLLOWUP_RATES[k] for k in WIN_DATES]))
print("  suspects in isolation/day %.0f (prev 1399)" % (sum(ISOLATION) / len(ISOLATION)))
# ACTIVE CASE-FINDING, the counterweight: Africa CDC's briefing of 3 Dec 2026 (KT Press,
# 6 Dec).  These are the widest and the narrowest denominators of the same system.
ACDC_CASES_FROM_LISTS_3DEC = 0.11        # share of new confirmed cases on known contact lists
ACDC_CASES_FROM_LISTS_5NOV = 0.15        # "fewer than 15%" on the data of 5 Nov
ACDC_CONTACTS_IDENTIFIED_SHARE = 200000.0 / 750000.0
print("  ACTIVE CASE-FINDING (Africa CDC, 3 Dec): only %.0f%% of newly detected cases came"
      " from known contact lists (under %.0f%% on 5 Nov), and only %.0f%% of the expected"
      " contacts have ever been identified -- a NEW LOW on the widest denominators"
      % (100 * ACDC_CASES_FROM_LISTS_3DEC, 100 * ACDC_CASES_FROM_LISTS_5NOV,
         100 * ACDC_CONTACTS_IDENTIFIED_SHARE))

# =========================================================================================
# STEP 2 -- PRIORS.  Each is a named judgment call; the evidence is in the comment above it.
# =========================================================================================
# -----------------------------------------------------------------------------------------
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   OBSERVED cumulative community-equivalent share g computed above (0.6180).  Incident share
#   158/250 = 63.2% for 30 Nov - 5 Dec against 64.5% last window and a fourteen-window mean of
#   0.650: the series keeps oscillating about a flat level and this model does not chase it.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (the missed
#   deaths are disproportionately the outside ones), so the median sits ABOVE g by a HELD
#   offset of +0.048.
#   The counterweight that FIXES the offset is now sized directly: North Kivu's own 5 December
#   death-alert origin breakdown puts 46.6% of alerts in HEALTH-CARE ESTABLISHMENTS against
#   39.8% in the community and 12.5% in treatment centres.  A death of a known patient in a
#   non-compliant facility is labelled a community death but is COUNTED, not missed.
#   Pushing f UP: WHO evacuated or repositioned 31 staff from seven Ituri health zones and
#   from Wamba and Uvira in the week to 6 Dec; Africa CDC evacuated 24 responders from Lita,
#   Nizi, Nyakunde and Mongbwalu, four of the twenty most affected zones; about 114,000 newly
#   displaced; two WHO drivers killed on the night of 5-6 Dec; a coffin forced open and the
#   body bag removed at Munoli-Kasinga (Lubero) on 4 Dec; an attempted arson at the Ngongolio
#   health centre in Beni on 29 Nov; Tshopo reports some people refusing isolation outright.
#   Pushing f DOWN: free care launched across 14 of Ituri's 36 health zones (29 Nov / 1 Dec),
#   explicitly aimed at the cost barrier to prompt presentation; RCCE coverage up from 3 to 31
#   health zones with the rumour share of community feedback roughly halved.
#   F_MED is DERIVED as g + F_OFFSET, not typed in.  F_OFFSET HELD at 0.048 for a third round.
F_OFFSET = 0.048
F_MED = round(g_cum + F_OFFSET, 3)
F_LO, F_HI = 0.577, 0.750
f = prior_p(F_MED, F_LO, F_HI, N)

# -----------------------------------------------------------------------------------------
# rho_etc : capture of deaths INSIDE the treatment / transit network.
#   The narrated community / intra-CTE split closes EXACTLY on all six reporting days -- a
#   second consecutive window of exact closure.  Residual loss keeping the median below 1:
#   Bas-Uele still has no centralised treatment centre and Mandima none either; Ituri's
#   case-management reporting covered 27 of 28 sites on 5 Dec because Kasenyi could not be
#   reached; North Kivu's ambulance data were only 63% complete on 5 Dec with five health
#   zones not reporting.  Over-saturation, non-compliant care and ABSCONDING raise f; they do
#   NOT lower rho_etc, because a death of a known, admitted patient is still counted.
#   HELD at 0.950 [0.888, 0.988] for the seventh round.
E_MED, E_LO, E_HI = 0.950, 0.888, 0.988
rho_etc = prior_p(E_MED, E_LO, E_HI, N)

# -----------------------------------------------------------------------------------------
# rho_out : capture of deaths OUTSIDE the network (death alert -> post-mortem swab -> confirmed)
#   (a) THE NARRATION TEST fails on ONE of six days (3 Dec) and for narration ABSENCE: North
#       Kivu published burials only that day.  Last window it failed on two of nine.
#   (b) On the SCREEN-CONSISTENT rule -- the only reading comparable across rounds -- the
#       pooled swab/alert ratio RISES 0.6919 -> 0.7415 (+7.2%).  The FULL reading rises
#       0.4301 -> 0.6785, because far fewer province-days are under-narrated.
#   (c) BURIALS PER ALERT are MIXED: Ituri 0.708 -> 0.715; North Kivu 0.839 -> 0.774 on the
#       as-processed rule but 0.880 -> 0.913 on new alerts only.  The whole difference is the
#       86-alert backlog North Kivu carried into 5 Dec (and the 87 it carried out), which is
#       itself a real end-of-window deterioration.  Treated as FLAT.
#   (d) WHO'S INDEPENDENT WEEKLY COMPLETION MEASURE STILL HAS NO UPDATE (report 27, data to
#       15 Nov, three weeks stale) -> this family says HOLD.
#   (e) THE REUTERS BOUND IS UNCHANGED and still sits BELOW the posterior rho_D, so the low
#       tail stays open.
#   (f) NEW, CONCRETE DETERIORATION AT AND JUST AFTER THE ANCHOR: two Ituri laboratories
#       stopped operating and three Ebola checkpoints closed (Africa CDC, November); 15
#       security incidents across five provinces in November; staff evacuations from four of
#       the twenty most affected health zones; Tshopo carried out NO intervention or swabbing
#       at all for its 12 death alerts on 4 Dec; Bas-Uele carried out no burial on 4 Dec.
#   SIZING.  Family A is the only one that moves, and it is DAMPED, for two reasons that are
#   stated as a parameter rather than asserted: (i) the estimand is CUMULATIVE, and this
#   window's 250 deaths are only ~4% of the 6,332 cumulative; (ii) last round's explicit
#   lesson was that a one- or two-window move in these indicators is not a trend.
#        A  screen-consistent family:  (O_PREV / POOL_PREVW_R2) x POOL3R2  -> target
#        B  WHO completion family:     no update -> HOLD at O_PREV
#        C  Reuters/Bunia family:      0.591 national-equivalent, itself an UPPER bound
#   adopted = O_PREV * (target / O_PREV) ** RHO_OUT_DAMP   with RHO_OUT_DAMP = 0.30
O_PREV = 0.615
RHO_OUT_DAMP = 0.30
O_TARGET_A = (O_PREV / POOL_PREVW_R2) * POOL3R2
O_MED = round(O_PREV * (O_TARGET_A / O_PREV) ** RHO_OUT_DAMP, 3)
#   Bounds: the LOWER bound is HELD at 0.432 -- the Reuters bound and the early-December
#   security escalation keep the downside open and this is a six-day measurement.  The UPPER
#   bound goes out 0.788 -> 0.800, because North Kivu's swab/alert ratio reached 0.888 on the
#   four days it published and the FULL pooled reading rose by more than half.
O_LO, O_HI = 0.432, 0.800
print("\nrho_out sizing: family A target = (%.3f / %.4f) x %.4f = %.4f ; damped by %.2f on the"
      " log scale -> %.3f  (family B says hold at %.3f; family C bound %.3f)"
      % (O_PREV, POOL_PREVW_R2, POOL3R2, O_TARGET_A, RHO_OUT_DAMP, O_MED, O_PREV,
         BUNIA_SCALED_NATIONAL))
assert O_PREV < O_MED < O_TARGET_A, "the damped move must sit between hold and the target"
rho_out = prior_p(O_MED, O_LO, O_HI, N)

# -----------------------------------------------------------------------------------------
# resid : residual NATIONAL reporting loss -- everything the two-channel split does not already
#   capture (provinces or pillars not transmitting, suspects never tested, records never
#   consolidated into the national series).  It EXCLUDES the Ituri harmonisation block, which
#   harm_D carries separately, so the two are not double counted.
#   THE TWO INDICATORS THAT DROVE LAST ROUND'S -0.013 CUT HAVE PARTLY RECOVERED:
#     * samples per confirmed case 7.83 -> 8.14 (+3.9%), still well below the 10.96 of
#       15-20 Nov and the 9.08 of 8-14 Nov;
#     * INSP contact follow-up 78.9% -> 81.5% on the daily-rate mean, with NO downward streak
#       (81.3, 81.2, 80.3, 82.6, 82.4, 81.0) where last window had four consecutive falls.
#   BUT ACTIVE CASE-FINDING REACHED A NEW LOW on the widest denominators (Africa CDC, 3 Dec):
#   only 11% of newly detected cases came from known contact lists, against under 15% on
#   5 Nov; only about 27% of the expected contacts have ever been identified; more than 1,000
#   contacts were lost to follow-up in November alone.  The follow-up RATE is measured on the
#   narrowest denominator of the three now in circulation, so its improvement is weak evidence
#   -- which is why it is down-weighted in the calibration below rather than taken at face
#   value.
#   OTHER DETERIORATION: two Ituri laboratories stopped operating and three Ebola checkpoints
#   closed; South Kivu absent from the provincial alert table on every day 1-5 Dec and
#   Sud-Ubangi's and Bas-Uele's contact indicators carried as 'not available' throughout;
#   Haut-Uele's point-of-entry completeness 71-82% and only three of its 13 laboratories
#   functional on 3 Dec; Tshopo sampled only 2 of 19 validated suspects on 4 Dec and took no
#   swab from its death alerts; two suspected cases at Tshopo's points of entry and a validated
#   alert at PK15 could not be referred for want of an investigation team; North Kivu's
#   ambulance data 63% complete on 5 Dec.
#   IMPROVING: investigation of validated suspects 100% on all five published days; referral
#   flat at 49.0%; validated-suspect volumes recovered (433-567/day against 263-446 in late
#   November); free care launched in 14 of Ituri's 36 health zones; RCCE coverage 3 -> 31
#   health zones with the rumour share of community feedback roughly halved; four provinces
#   past 42 days without a case.
#   CALIBRATION.  Index the loss (1 - resid) to the two indicators, with the SAME functional
#   form as last round, then take a WEIGHTED mean that discounts the contact-follow-up leg
#   because its denominator is the narrowest of the three now published, and finally DAMP the
#   move toward the previous value because one window is not a trend.
R_PREV = 0.898
RESID_TEST_ALPHA = 0.30          # damping exponent on the test-coverage ratio (as last round)
RESID_W_TEST = 0.65              # weight on the test-coverage leg
RESID_DAMP = 0.50                # how far to move toward the calibrated value
loss_prev = 1.0 - R_PREV
resid_test = 1.0 - loss_prev * (SPC_PREV / samples_per_confirmation) ** RESID_TEST_ALPHA
resid_follow = 1.0 - loss_prev * (1.0 - FOLLOW_NOW) / (1.0 - FOLLOW_PREV_POOLED)
resid_cal = RESID_W_TEST * resid_test + (1.0 - RESID_W_TEST) * resid_follow
R_MED = round(R_PREV + RESID_DAMP * (resid_cal - R_PREV), 3)
R_LO, R_HI = 0.795, 0.970        # lower bound HELD: the December security escalation is real
print("resid calibration: test-coverage leg %.4f (weight %.2f), contact-follow-up leg %.4f"
      " (weight %.2f) -> calibrated %.4f ; damped by %.2f from %.3f -> %.3f"
      % (resid_test, RESID_W_TEST, resid_follow, 1 - RESID_W_TEST, resid_cal, RESID_DAMP,
         R_PREV, R_MED))
assert R_PREV < R_MED < resid_cal, "the damped move must sit between hold and the calibration"
resid = prior_p(R_MED, R_LO, R_HI, N)

# -----------------------------------------------------------------------------------------
# harm_D : COUNT HARMONISATION.  (series cumulative confirmed deaths at the anchor)
#          / (cumulative confirmed deaths EVER reported for events up to the anchor).
#   harm_D = 1.000 if the 314-death Ituri block of 29 Oct is spurious and nothing else is
#   unconsolidated; 6,332/6,646 = 0.953 if that block is wholly real.
#     * THIRTY-FIVE consecutive reporting days with the block out of the count.
#     * THE ORGANIC ITURI TRAJECTORY IS NOW +244 PAST THE HARMONISED FIGURE WITH NO STEP
#       (3,918 on 30 Nov ... 3,994 on 5 Dec against the 3,750 highlighted on 30 Oct).
#     * ECDC'S PUBLIC EVENT PAGE (2 Dec, data to 1 Dec) reproduces the series NATIONALLY AND
#       AT PROVINCIAL LEVEL -- 12,484 / 6,162 and Ituri 8,320 / 3,932 -- the first provincial
#       external match.  Asserted in code above.
#   What keeps the median below 1.000:
#     * suspected cases and deaths remain reported as temporarily excluded from the official
#       counts pending data standardisation, with totals expected to change;
#     * Ituri's 493 confirmed deaths "to be allocated" are unchanged since 16 October;
#     * Africa CDC's 3 Dec briefing figures (12,515 / 6,166) match NO series row (asserted);
#     * tolls circulating in the first week of December span roughly two weeks of reporting
#       lag, mostly unflagged; ECDC still describes the counts as under continuous review and
#       harmonisation.
#   Net: 0.996 -> 0.997, with the lower bound tightened 0.960 -> 0.965 on the provincial match.
HM_MED, HM_LO, HM_HI = 0.997, 0.965, 0.9998
assert HM_LO > HARM_RATIO_IF_REAL, \
    "the harm_D floor is above the block-wholly-real value by construction this round"
harm_D = prior_p(HM_MED, HM_LO, HM_HI, N)

# -----------------------------------------------------------------------------------------
# pre_D / pre_C : the PRE-DECLARATION block -- events before the 15 May 2026 declaration that
#   never entered any series.  Fixed in ABSOLUTE size, so its SHARE falls as the cumulative
#   grows; the medians are DERIVED from the carried-forward absolute blocks, not typed in.
#   Anchored by this outbreak's own retrospective record review (Mongbwalu: 45 community
#   deaths for 1 Apr - 14 May never notified) and bounded above by the peer-reviewed
#   back-calculation (Verheyden & Mudogo, Int J Infect Dis, 8 Oct 2026,
#   doi 10.1016/j.ijid.2026.109170): ~20-38 circulating cases at the declaration.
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
#   EXCLUDES asymptomatic / paucisymptomatic infection).  Benchmarks, all external:
#     * de Padua & Akhmetzhanov, Emerg Infect Dis 2026;32(10), doi 10.3201/eid3210.261175 --
#       the only BDBV CFR benchmark that is itself UNDER-ASCERTAINMENT-ADJUSTED, i.e. exactly
#       c_true: 31.4% (95% CrI 21.8-42.8) pre-intervention, 25.1% (16.3-34.6) post.
#     * Pooled historical BDBV CFR 32.8% (95% CI 25.8-40.2), Izudi & Bajunirwe,
#       J Infect Public Health 2024;17(1):25-34.
#     * Wider ranges for the tails: 25-51% (Boatemaa et al., BMC Infect Dis, 9 Jul 2026),
#       US CDC MMWR 25-50% (11 Jun 2026) and 32-55% (10 Sep 2026).
#     * INTERNAL ANCHOR: Africa CDC's end-October health-care-worker figures -- the best-
#       ascertained, earliest-treated subgroup -- 63/397 = 15.9% on the data of 25 Oct, STILL
#       NOT REFRESHED (six weeks).  A LOWER bound, carried by the 0.265 tail.
#     * Upper tail: epiforecasts' structural infection CFR in the 8 Dec development build
#       (data to 4 Dec) is 0.49-0.54 (30% CrI), 0.46-0.57 (60%) and 0.41-0.62 (90%) -- still
#       centred above the whole published BDBV benchmark range, so admitted at the hi bound
#       only.
#   Care-seeking evidence from inside the outbreak continues to say the confirmed series is
#   severity-enriched: 11% of new confirmed cases from known contact lists; about half of
#   investigated living suspects still not reaching a centre; post-mortem and repeat samples
#   testing positive two to four times as often as new samples from the living (North Kivu 28%
#   on deaths against 10% on new samples on 1 Dec; 42% against 20% on 3 Dec); and a Kisangani
#   clinician describing early symptoms taken for malaria, self-medication, recourse to
#   unlicensed facilities for cost and non-disclosure of exposure.  That argues c_true is if
#   anything LOWER than 0.365 (a higher case factor); no BENCHMARK has moved, so the parameter
#   is HELD for the NINTH round and the argument is carried as an asymmetry in the reasoning.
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
#  (a) WHO Member State briefing deck, 11 Nov 2026 (apps.who.int/gb/MSPI): Imperial College
#      London WHO CC with INRB, data as of 8 Nov 2026.  NATIONAL 46% OF INFECTIONS DETECTED
#      (45-48%) -> factor 2.17.  RE-CHECKED at this cutoff: no newer deck and no newer agency
#      ascertainment figure located, so it is now 27 days old relative to the anchor.  Its
#      denominator is INFECTIONS, so it is an UPPER bound on the symptomatic-case multiplier.
#  (b) epiforecasts BVDOutbreakSize, DEVELOPMENT build retrieved at this cutoff: data to
#      4 Dec 2026, page last updated 8 Dec 2026 (the STABLE build is unchanged at 24 Nov).
#      Cumulative INFECTIONS 24,565-29,106 (30% CrI), 22,120-32,170 (60%), 18,602-38,353 (90%)
#      against 12,668 confirmed cases, i.e. the page's own "roughly 1.5-3.0 times".  Also an
#      UPPER bound, for the same reason.
#  (c) WHO Secretariat, second IHR Emergency Committee report (28 Aug 2026, indicators to
#      12 Aug): "the true size of the epidemic is 3 to 4 times larger than reflected by
#      surveillance data" -- 115 days stale at this anchor.
#  (d) Africa CDC via AP (2 Sep 2026): "three times the recorded figure" -- 94 days stale;
#      Yap Boum (21 Aug 2026): 30-40% detected, i.e. 2.5-3.3x -- 106 days stale.
#  (e) QUALITATIVE, keeping the upper tail open: WHO's Le Polain (23 Nov) -- evidence
#      continues to be found that a proportion of cases and deaths were never detected, worse
#      in remote areas; and the WHO Director-General (6 Dec) -- more than 95% of new cases are
#      now in North Kivu, where violence is making the response hardest to operate.  A FOURTH
#      milestone (the third EC Temporary Recommendations of 25 Nov, WHO's release of 27 Nov,
#      Africa CDC's briefing of 3 Dec and the DG's statement of 6 Dec) has passed with NO
#      agency repeating a multiplier.
EXT_C_W_LIVE = 0.70              # weight on the two live modelled anchors
IMPERIAL_DETECTED = (0.46, 0.45, 0.48)
IMPERIAL_ASOF = "2026-11-08"
EPI_INF30 = (24565.0, 29106.0)
EPI_INF60 = (22120.0, 32170.0)
EPI_INF90 = (18602.0, 38353.0)
EPI_CFR30 = (0.49, 0.54)
EPI_CFR60 = (0.46, 0.57)
EPI_CFR90 = (0.41, 0.62)
EPI_CONF_CASES, EPI_CUTOFF = 12668.0, "2026-12-04"
assert by[EPI_CUTOFF][1] == EPI_CONF_CASES, \
    "the epiforecasts confirmed-case anchor must match the repo series"
EPI_CONF_DEATHS = float(by[EPI_CUTOFF][2])      # the page does not publish deaths
_inf_med = math.sqrt(EPI_INF60[0] * EPI_INF60[1])
_cfr_med = math.sqrt(EPI_CFR60[0] * EPI_CFR60[1])
EPI_MULT = _inf_med / EPI_CONF_CASES
EXT_C_LIVE = 0.5 * (1.0 / IMPERIAL_DETECTED[0] + EPI_MULT)
EXT_C_STALE = (3.5 + 3.0 + 2.9) / 3.0           # WHO 3-4x, Africa CDC 3x, Yap Boum 2.5-3.3x
EXT_C_MED = round(EXT_C_W_LIVE * EXT_C_LIVE + (1.0 - EXT_C_W_LIVE) * EXT_C_STALE, 2)
#  LOWER bound 1.55 -> 1.60: the epiforecasts page's own floor on INFECTIONS moved 1.4x ->
#  1.5x, and the symptomatic factor must sit at or below the infection factor.
#  UPPER bound HELD at 4.20 (the stale official 3-4x, Le Polain and the DG's escalation).
EXT_C_LO, EXT_C_HI = 1.60, 4.20
EXT_C_TEMPER = 1.0   # full weight: TWO sources, one official and uncertainty-quantified, and
#                      it is the only statement about the case stream.

# --- external likelihood 2: epiforecasts implied DEATH factor, TEMPERED ---------------------
#  Same development build.  Its target is the REPORTED SERIES, so it is evaluated at
#  1/rho_D_series.  Centres are GEOMETRIC means of the 60% interval (the likelihood is on the
#  log scale); the 90% interval gives the bounds.
EXT_D_MED = round((_cfr_med * _inf_med) / EPI_CONF_DEATHS, 2)
EXT_D_LO = round((EPI_CFR90[0] * EPI_INF90[0]) / EPI_CONF_DEATHS, 2)
EXT_D_HI = round((EPI_CFR90[1] * EPI_INF90[1]) / EPI_CONF_DEATHS, 2)
#  TEMPERED because (i) their cumulative infection count is prior-dominated; (ii) their
#  structural infection CFR sits above the whole published BDBV benchmark range, so the
#  near-equality of case and death ascertainment it implies is an identifying assumption, not
#  a measurement; (iii) the page reports no stream-specific ascertainment fraction and no
#  expected confirmed deaths, so the death stream cannot be validated; (iv) it is not
#  independent of the case likelihood.  NEW THIS ROUND, and the reason for the trim: this is
#  the DEVELOPMENT build (the stable build still carries data to 24 Nov), and across the 12
#  fits the DEATHS sub-fit now shows divergences (10) where it did not before -- a diagnostic
#  about exactly the stream this likelihood targets -- while the exports fit is much worse
#  (worst R-hat 1.75, lowest bulk ESS 6).  The joint fit still passes with warnings (R-hat
#  1.02, bulk ESS 58, no divergences), so the trim is modest: 0.33 -> 0.28.
EXT_D_TEMPER = 0.28
print("\nexternal DEATH likelihood from the epiforecasts DEVELOPMENT build (data to %s,"
      " page updated 2026-12-08): factor median %.2f, 90%% [%.2f, %.2f], temper %.2f"
      % (EPI_CUTOFF, EXT_D_MED, EXT_D_LO, EXT_D_HI, EXT_D_TEMPER))
print("external CASE likelihood: median %.2f = %.2f x live %.3f + %.2f x stale %.3f;"
      " 90%% [%.2f, %.2f], temper %.2f  (live anchors: Imperial/INRB %.3f, epiforecasts %.3f)"
      % (EXT_C_MED, EXT_C_W_LIVE, EXT_C_LIVE, 1 - EXT_C_W_LIVE, EXT_C_STALE,
         EXT_C_LO, EXT_C_HI, EXT_C_TEMPER, 1.0 / IMPERIAL_DETECTED[0], EPI_MULT))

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
      " the INCIDENT-window version gives %.4f (21-29 Nov 0.8690)" % (inv, O_MED, inv_win))
print("Reuters-scaled national death reporting rate %.4f vs this model's posterior rho_D"
      " %.4f -- Reuters still sits BELOW, so the low tail stays open"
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
    ("c_true %.3f (epiforecasts structural infection CFR, 8 Dec build)" % _cfr_med,
     {"CT": round(_cfr_med, 3)}),
    ("CFR_adj at 3 d delay", {"CA": CFR_ADJ_LO}),
    ("CFR_adj at 10 d delay", {"CA": CFR_ADJ_HI}),
    ("harm_D %.4f (the 29 Oct Ituri block is spurious)" % HM_HI, {"HM": HM_HI}),
    ("harm_D 0.996 (last round's value)", {"HM": 0.996}),
    ("harm_D %.3f (the 29 Oct Ituri block is wholly real)" % HARM_RATIO_IF_REAL,
     {"HM": HARM_RATIO_IF_REAL}),
    ("f %.3f (outside-network share low)" % F_LO, {"F": F_LO}),
    ("f %.3f (outside-network share high)" % F_HI, {"F": F_HI}),
    ("f 0.665 (last round's value)", {"F": 0.665}),
    ("rho_out %.3f (widened floor)" % O_LO, {"O": O_LO}),
    ("rho_out %.4f (FULL pooled swab/alert, 30 Nov - 5 Dec)" % POOL3, {"O": POOL3}),
    ("rho_out %.4f (SCREEN-CONSISTENT pooled, the cross-round comparable)" % POOL3R2,
     {"O": POOL3R2}),
    ("rho_out %.4f (UNDAMPED family-A target)" % O_TARGET_A, {"O": round(O_TARGET_A, 3)}),
    ("rho_out 0.615 (last round's value = family B, hold)", {"O": O_PREV}),
    ("rho_out %.3f (Reuters/Bunia national-scaled bound)" % BUNIA_SCALED_NATIONAL,
     {"O": round(BUNIA_SCALED_NATIONAL, 3)}),
    ("rho_out 0.559 (Mongbwalu record review)", {"O": MONGBWALU_RECORD_REVIEW}),
    ("rho_out %.4f (WHO national burial COMPLETION, week 46, carried forward)"
     % (WHO_SDB_W46[0] / WHO_SDB_W46[1]), {"O": WHO_SDB_W46[0] / WHO_SDB_W46[1]}),
    ("resid 1.0 (no residual reporting loss)", {"R": 1.0}),
    ("resid %.3f (lower bound: insecurity, closures and lab failures bite)" % R_LO,
     {"R": R_LO}),
    ("resid 0.898 (last round's value)", {"R": R_PREV}),
    ("resid %.3f (UNDAMPED calibration)" % resid_cal, {"R": round(resid_cal, 3)}),
    ("resid %.3f (test-coverage leg alone)" % resid_test, {"R": round(resid_test, 3)}),
    ("resid %.3f (contact-follow-up leg alone)" % resid_follow, {"R": round(resid_follow, 3)}),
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
    "anchor_date": ANCHOR, "runtime_frame_anchor": CONTRACT_ANCHOR,
    "n_rows_used": len(use), "C_T": C_T, "D_T": D_T,
    "crude_cfr": crude, "recovered_series": REC_SERIES, "recovered_series_asof": REC_ASOF,
    "suspected_in_isolation_at_anchor": ISO_ANCHOR,
    "resolved_case_cfr": D_T / (D_T + REC_SERIES),
    "outcome_known_share": (D_T + REC_SERIES) / C_T,
    "table": table, "central_cfr_adj_series": CFR_ADJ_MED,
    "cfr_adj_lo": CFR_ADJ_LO, "cfr_adj_hi": CFR_ADJ_HI,
    "historical_series_gap_date": GAP_DATE,
    "window_gap_deaths": death_gap, "window_gap_cases": case_gap,
    "per_day_death_narration_gap": day_death_gap,
    "window_incident_cfr": series_d_inc / (C_T - WIN_START_C),
    "harmonisation_block_deaths": HARM_BLOCK,
    "ever_reported_deaths_if_block_real": EVER_D_IF_REAL,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
    "ituri_cumulative_deaths_narrated": ITURI_CUM_D,
}
with open(CFR_JSON, "w") as fh:
    json.dump(cfr_out, fh, indent=1)

diag = {
    "forecast_date": FORECAST_DATE, "cutoff": CUTOFF, "country": COUNTRY,
    "anchor_date": ANCHOR, "runtime_frame_anchor": CONTRACT_ANCHOR,
    "anchor_cases": C_T, "anchor_deaths": D_T,
    "crude_cfr": crude, "cfr_adj_series_median": CFR_ADJ_MED,
    "cfr_adj_90": [CFR_ADJ_LO, CFR_ADJ_HI],
    "cfr_adj_ever_reported_median": CFR_ER_MED,
    "community_share_window_30Nov_5Dec": WIN_SHARE,
    "community_equivalent_increment_series_basis": COM_EQUIV_INC,
    "cumulative_community_equivalent_share_g": g_cum,
    "g_external_corroboration": {"north_kivu_25Nov": NK_OUTSIDE_SHARE,
                                 "africa_cdc_5Nov_floor": AFRICACDC_OUTSIDE_SHARE_5NOV,
                                 "north_kivu_5Dec_alert_origin": NK_5DEC_ALERT_ORIGIN},
    "death_narration_gap_units": death_gap,
    "case_narration_gap_units": case_gap,
    "narration_test_national_swabs": nat_swabs,
    "narration_test_failing_days": FAIL_DAYS,
    "province_screen_under_narrating_days": SCR,
    "harmonisation_block_deaths": HARM_BLOCK,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
    "ituri_cumulative_deaths_at_anchor": ITURI_CUM_D_ANCHOR,
    "ecdc_match": {"asof": ECDC_ASOF, "national": list(ECDC_NAT), "ituri_deaths": ECDC_ITURI_D,
                   "matches_series": True},
    "africa_cdc_3dec_tally_matches_no_series_row": list(AFRICACDC_3DEC),
    "ituri_swab_per_alert": it_s / it_a,
    "ituri_swab_per_alert_screen": it_s_r2 / it_a_r2,
    "ituri_safeburial_per_alert": it_bu / it_al,
    "ituri_30Nov_swab_line_internally_inconsistent": ITURI_30NOV_SWAB_LINE,
    "north_kivu_swab_per_alert": nk_s / nk_a,
    "north_kivu_safeburial_per_alert_as_processed": nk_bu / nk_al,
    "north_kivu_safeburial_per_alert_new_alerts_only": nk_bu / nk_al_new,
    "ituri_plus_nk_safeburial_per_alert_as_processed": (it_bu + nk_bu) / (it_al + nk_al),
    "ituri_plus_nk_safeburial_per_alert_new_only": (it_bu + nk_bu) / (it_al + nk_al_new),
    "haut_uele_swabs_no_denominator": hu_s_nodenom,
    "tshopo_swab_per_alert": ts_s / ts_a,
    "bas_uele_swab_per_alert": bu_s / bu_a,
    "pooled_swab_per_alert_full": POOL3,
    "pooled_swab_per_alert_nat_robust": POOL3R,
    "pooled_swab_per_alert_screen_consistent": POOL3R2,
    "pooled_swab_per_alert_incl_bas_uele": POOL4,
    "pooled_prev_window_full": POOL_PREVW_FULL,
    "pooled_prev_window_screen_consistent": POOL_PREVW_R2,
    "who_national_burial_completion_wk46_carried": WHO_SDB_W46[0] / WHO_SDB_W46[1],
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
    "referral_rate_pooled": refer,
    "referral_rate_prev": REFER_PREV,
    "insp_contact_followup_daily_rate_mean": follow_mean,
    "insp_contact_followup_pooled_on_three_days": follow_pooled3,
    "insp_contact_followup_prev_window_pooled": FOLLOW_PREV_POOLED,
    "insp_contact_followup_prev_window_rate_mean": follow_prev_mean,
    "africa_cdc_3dec_cases_from_contact_lists": ACDC_CASES_FROM_LISTS_3DEC,
    "africa_cdc_5nov_cases_from_contact_lists": ACDC_CASES_FROM_LISTS_5NOV,
    "africa_cdc_3dec_contacts_identified_share": ACDC_CONTACTS_IDENTIFIED_SHARE,
    "suspects_in_isolation_per_day": sum(ISOLATION) / len(ISOLATION),
    "rho_out_internal_consistency_inversion_cumulative": inv,
    "rho_out_internal_consistency_inversion_window": inv_win,
    "rho_out_family_A_target": O_TARGET_A, "rho_out_damp": RHO_OUT_DAMP,
    "resid_test_leg": resid_test, "resid_follow_leg": resid_follow,
    "resid_calibrated": resid_cal, "resid_damp": RESID_DAMP,
    "resid_weight_test_leg": RESID_W_TEST, "resid_test_alpha": RESID_TEST_ALPHA,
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
        "external_case_live_mean": EXT_C_LIVE, "external_case_stale_mean": EXT_C_STALE,
        "external_case_live_weight": EXT_C_W_LIVE,
        "external_death_factor": [EXT_D_MED, EXT_D_LO, EXT_D_HI],
        "external_death_temper": EXT_D_TEMPER,
    },
    "imperial_inrb_deck": {
        "published": "2026-11-11", "data_asof": IMPERIAL_ASOF,
        "national_detected": list(IMPERIAL_DETECTED),
        "implied_factor": 1.0 / IMPERIAL_DETECTED[0],
        "regional_detected": {"Greater Bunia": 0.55, "Central Ituri": 0.45,
                              "Haut-Uele and Nia Nia": 0.33, "Nord-Kivu": 0.45},
        "repo_series_cases_same_date": IMP_C,
        "implied_infection_fatality_ratio_with_this_model": imp_true_d / imp_inf,
        "newer_deck_located_at_this_cutoff": False,
        "url": "https://apps.who.int/gb/MSPI/pdf_files/2026/11/Item1_11-11.pdf",
    },
    "epiforecasts_build": {
        "build": "development", "last_updated": "2026-12-08", "data_cutoff": EPI_CUTOFF,
        "stable_build_data_cutoff": "2026-11-24",
        "infections_30CrI": list(EPI_INF30), "infections_60CrI": list(EPI_INF60),
        "infections_90CrI": list(EPI_INF90),
        "cfr_30CrI": list(EPI_CFR30), "cfr_60CrI": list(EPI_CFR60),
        "cfr_90CrI": list(EPI_CFR90),
        "confirmed_cases_at_cutoff": EPI_CONF_CASES,
        "confirmed_deaths_at_cutoff_from_repo_series": EPI_CONF_DEATHS,
        "log_central_infection_multiplier": EPI_MULT,
        "stated_infection_multiplier_range": [1.5, 3.0],
        "convergence": {"worst_rhat_joint": 1.02, "lowest_bulk_ess_joint": 58,
                        "divergences_joint": 0, "worst_rhat_all_fits": 1.75,
                        "deaths_fit_divergences": 10, "isolation_fit_divergences": 37,
                        "status": "joint fit PASSES with warnings; deaths sub-fit now"
                                  " diverges; exports fit poor; estimates provisional"},
        "url": "https://epiforecasts.io/BVDOutbreakSize/dev/estimates/summary",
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
