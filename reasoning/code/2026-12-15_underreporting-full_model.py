#!/usr/bin/env python3
# =========================================================================================
# UNDERREPORTING (ASCERTAINMENT) NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-12-15 ; information cutoff 2026-12-15T01:07Z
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
# METHOD (unchanged in structure from the 2026-11-10 .. 2026-12-08 rounds)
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
#   * A NEW OFFICIAL ASCERTAINMENT ESTIMATE, AND IT MOVED A LONG WAY DOWN.  The WHO Member
#     State briefing deck of 11 December 2026 (apps.who.int/gb/MSPI/pdf_files/2026/12/
#     Item1_11-12.pdf), modelling attributed to the WHO Collaborating Centre at Imperial
#     College London with INRB, estimates as of 2 December 2026: NATIONAL 34% of infections
#     detected (33-36%) on the patch fit and 40% (39-41%) on the single fit, against 46%
#     (45-48%) on the data of 8 November.  The fall is concentrated in North Kivu
#     (province 25%, Beni 27%, Butembo & rest 20%, against 45% a month earlier), which is
#     where the epidemic now is.  This is the single largest input to this round.
#   * THE BURIAL / POST-MORTEM-SWAB CHANNEL IS FLAT ON THE MEASURED RATIOS BUT STRUCTURALLY
#     WORSE.  The national narration test passes on ALL SEVEN days (best yet), and the
#     screen-consistent pooled swab per NEW alert is 0.7415 -> 0.7478 (+0.8%).  But burials
#     per new alert fall 0.8167 -> 0.7953; North Kivu's carry-over backlog is now 76-99
#     alerts EVERY day; the Bunia and Beni safe-burial pillars struck over unpaid wages
#     inside the window; and seven Ituri health zones were cut off for about two weeks with
#     testing and safe burials prevented -- zones that are INVISIBLE to every ratio here,
#     because the ratios condition on an alert having been narrated.
#   * A NEW, DIRECT 'SUSPECTS NEVER TESTED' MEASUREMENT.  INSP's daily surveillance line now
#     publishes validated alerts AND investigated suspects separately: investigation of
#     validated alerts fell from 100% (all published days to 5 Dec) to 82.9% (1,627 of 1,962
#     over 9-12 Dec).  It is weighted DOWN because the same WHO deck reports 98.9% of alerts
#     investigated in the last 21 days on a wider denominator.
#   * COUNT HARMONISATION STRENGTHENED A THIRD TIME: the WHO deck reproduces the series' 7 Dec
#     national row exactly (12,888 / 6,416 / 3,637) and ECDC's 10 Dec update reproduces the
#     8 Dec national AND Ituri rows exactly; Ituri's organic death trajectory is now +339 past
#     the 30 Oct harmonised figure after 42 reporting days.
#   * epiforecasts is UNCHANGED at this cutoff (dev build still data to 4 Dec, page updated
#     8 Dec; stable still 24 Nov), so the external DEATH likelihood and its temper are held.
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
CFR_JSON = os.path.join(CODE, "2026-12-15_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-12-15_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-12-15_full.csv")

FORECAST_DATE = "2026-12-15"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-12-15T01:07Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261215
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
cutoff_date = d(CUTOFF[:10])
cand = [x for x in rows if d(x[0]) <= cutoff_date]
ANCHOR = cand[-1][0]
CONTRACT_ANCHOR = "2026-12-12"          # what the runtime frame says the series implies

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
assert ANCHOR == CONTRACT_ANCHOR, "series-derived anchor must equal the runtime frame's"
assert (C_T, D_T) == (13210.0, 6598.0), "anchor counts must be the series' own"
rec_rows = [(x[0], x[3]) for x in use if x[3] is not None]
REC_SERIES, REC_ASOF = float(rec_rows[-1][1]), rec_rows[-1][0]
ISO_ANCHOR = use[-1][4]

# the historical series gap at 2026-11-02 (INSP published no SitRep for that reporting day).
# Six weeks behind the anchor; handled by interpolating the cumulative case curve onto a daily
# grid before differencing.  THIS window (6-12 Dec) has NO gap: seven of seven days are
# narrated (INSP SitReps N.206 - N.212).
SERIES_DATES = set(x[0] for x in use)
assert "2026-11-02" not in SERIES_DATES, "the 2026-11-02 gap is expected and handled"
GAP_DATE = "2026-11-02"
WIN_DATES = ["2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10",
             "2026-12-11", "2026-12-12"]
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
# (data/context-summaries/context_summary.json).  The WHO Member State deck of 11 Dec 2026
# independently puts the average delay from symptom onset to NOTIFICATION at about 4 days,
# which leaves a confirmation->death delay well inside the 3-10 d band propagated here.
# 5 d central; 3-10 d propagated to the bounds.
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
         "AGREES" if ANCHOR == CONTRACT_ANCHOR else "THE FILE WINS"))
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
# INSP SitReps N.206 (6 Dec) .. N.212 (12 Dec) as narrated in
# data/spread-summaries/spread_summary.json row 0 (national record).  All SEVEN reporting days
# carry both the new-case count and the community / treatment-centre death split.
SPLIT = {"2026-12-06": (36, 16), "2026-12-07": (15, 17), "2026-12-08": (15, 14),
         "2026-12-09": (35, 15), "2026-12-10": (27, 23), "2026-12-11": (15, 15),
         "2026-12-12": (14, 9)}
CASE_NEW = {"2026-12-06": 82, "2026-12-07": 48, "2026-12-08": 68, "2026-12-09": 81,
            "2026-12-10": 68, "2026-12-11": 53, "2026-12-12": 52}
by = {x[0]: x for x in use}
WIN_START = "2026-12-05"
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
print("\nanchor-window closure (6-12 Dec) of the daily community / intra-CTE death split:")
print("  community %d + intra-CTE %d = %d against the series increment %.0f (gap %+d);"
      " narrated new confirmed cases %d against the series increment %.0f (gap %d)"
      % (com_win, cte_win, tot_win, series_d_inc, death_gap,
         sum(CASE_NEW.values()), C_T - WIN_START_C, case_gap))
assert case_gap == 0, "the case narration must close exactly"
assert death_gap == 0 and all(v == 0 for v in day_death_gap.values()), \
    "this window's death narration is expected to close exactly on all seven days"
print("  per-day death narration gaps: all zero (seven of seven days close exactly -- a THIRD"
      " consecutive window of exact closure)")
# One narration INCONSISTENCY recorded as a data-quality signal (it does not touch any count
# used here): SitRep N.208 for 8 Dec prints '17.2% increase on the previous day (58 cases)',
# but the previous day's narrated and series figure is 48.
N208_PRINTED_PREV_DAY_CASES = 58
assert CASE_NEW["2026-12-07"] != N208_PRINTED_PREV_DAY_CASES, \
    "the 8 Dec comparator line is expected to be internally inconsistent"

WIN_SHARE = com_win / tot_win                 # incident community share, narrated basis
COM_EQUIV_INC = com_win * series_d_inc / tot_win
# Cumulative community-equivalent share g, carried forward from the 2026-12-08 run's
# g = 0.6179504037463266 at 6,332 deaths
# (reasoning/code/2026-12-08_underreporting-full_diagnostics.json).
G_PREV_SHARE, G_PREV_D = 0.6179504037463266, 6332.0
assert G_PREV_D == WIN_START_D, "the carried-forward g must be anchored at the window start"
g_cum = (G_PREV_SHARE * G_PREV_D + COM_EQUIV_INC) / D_T
WIN_SHARE_HIST = [0.760, 0.683, 0.617, 0.629, 0.704, 0.644, 0.647, 0.600, 0.668, 0.643,
                  0.596, 0.646, 0.645, 0.632]
print("anchor-window (6-12 Dec) incident community share of confirmed deaths:"
      " %d/%d = %.4f  (previous fourteen windows %s; mean %.3f) -- the LOWEST of the series"
      % (com_win, tot_win, WIN_SHARE, WIN_SHARE_HIST,
         sum(WIN_SHARE_HIST) / len(WIN_SHARE_HIST)))
assert WIN_SHARE < min(WIN_SHARE_HIST), "this window's community share is expected to be a low"
print("cumulative community-equivalent share g = (%.6f x %.0f + %.2f) / %.0f = %.6f"
      % (G_PREV_SHARE, G_PREV_D, COM_EQUIV_INC, D_T, g_cum))
# External corroboration of g, all about deaths and so comparable with g:
NK_OUTSIDE_SHARE = 453.0 / 725.0            # North Kivu provincial, 25 Nov 2026
AFRICACDC_OUTSIDE_SHARE_5NOV = 0.60         # Africa CDC data of 5 Nov 2026, ">60%"
WHO_DG_OUTSIDE_SHARE_9DEC = 0.60            # WHO DG to the UN Security Council, 9 Dec 2026
WHO_DECK_COMMUNITY_DEATH_SHARE = 0.70       # WHO MS deck, 11 Dec 2026: "stable at ~70%"
MANDIMA_COMMUNITY_DEATHS = (300.0, 511.0)   # Mandima health zone, ACP 14 Dec 2026 (">300")
# North Kivu's own death-alert ORIGIN breakdowns size the "counted-but-outside" middle
# category that CAPS the f offset.  5 Dec (last round) and 7 Dec (new, this window):
NK_ALERT_ORIGIN = {"2026-12-05": {"community": 35, "health_care_establishment": 41,
                                  "treatment_centre": 11},
                   "2026-12-07": {"community": 18, "health_care_establishment": 56,
                                  "treatment_centre": 10}}
print("  external corroboration of g: North Kivu 453/725 = %.4f outside treatment centres"
      " (25 Nov); Africa CDC >%.0f%% (5 Nov); WHO DG 'six in ten' (9 Dec); WHO Member State"
      " deck '~%.0f%% of all deaths are community deaths' (11 Dec); Mandima >%.0f of %.0f"
      " = %.3f (ACP 14 Dec)"
      % (NK_OUTSIDE_SHARE, 100 * AFRICACDC_OUTSIDE_SHARE_5NOV,
         100 * WHO_DECK_COMMUNITY_DEATH_SHARE,
         MANDIMA_COMMUNITY_DEATHS[0], MANDIMA_COMMUNITY_DEATHS[1],
         MANDIMA_COMMUNITY_DEATHS[0] / MANDIMA_COMMUNITY_DEATHS[1]))
for _k, _v in NK_ALERT_ORIGIN.items():
    _n = sum(_v.values())
    print("  North Kivu death-alert ORIGIN, %s: community %d (%.1f%%), health-care"
          " establishment %d (%.1f%%), treatment centre %d (%.1f%%)"
          % (_k, _v["community"], 100 * _v["community"] / _n,
             _v["health_care_establishment"], 100 * _v["health_care_establishment"] / _n,
             _v["treatment_centre"], 100 * _v["treatment_centre"] / _n))
print("  -> the health-care-establishment category is OUTSIDE the ETC network but still"
      " COUNTED, and it has grown 46.6% -> 66.7% of North Kivu's death alerts; that is what"
      " caps the f offset.")

# --- THE 29 OCTOBER ITURI DATA HARMONISATION: STILL OUT OF THE COUNT, NOW 42 DAYS ----------
ITURI_CUM_D = {"2026-12-06": 4014.0, "2026-12-07": 4023.0, "2026-12-08": 4032.0,
               "2026-12-09": 4052.0, "2026-12-10": 4070.0, "2026-12-11": 4085.0,
               "2026-12-12": 4089.0}
HARM_ITURI_PRE, HARM_ITURI_POST = 3436.0, 3750.0
HARM_BLOCK = HARM_ITURI_POST - HARM_ITURI_PRE
EVER_D_IF_REAL = D_T + HARM_BLOCK
HARM_RATIO_IF_REAL = D_T / EVER_D_IF_REAL
ITURI_CUM_D_ANCHOR = ITURI_CUM_D[ANCHOR]
_prev = None
for k in sorted(ITURI_CUM_D):
    if _prev is not None:
        assert ITURI_CUM_D[k] >= _prev, "Ituri cumulative deaths must be monotone"
    _prev = ITURI_CUM_D[k]
assert ITURI_CUM_D_ANCHOR > HARM_ITURI_POST, \
    "the organic Ituri trajectory is expected to have overtaken the harmonised figure"
# THREE independent official reproductions of the series inside this window:
#  (1) WHO Member State briefing deck, 11 Dec 2026 (data as of 7 Dec): 12,888 / 6,416 / 3,637
#  (2) ECDC public event page, update of 10 Dec 2026 (data to 8 Dec): 12,956 / 6,445
#      nationally AND Ituri 8,491 / 4,032 provincially
#  (3) ECDC update of 3 Dec 2026 (data to 1 Dec), carried forward from last round
WHO_DECK_ASOF = "2026-12-07"
WHO_DECK_NAT = (12888.0, 6416.0, 3637.0)
ECDC_ASOF = "2026-12-08"
ECDC_NAT = (12956.0, 6445.0)
ECDC_ITURI_D = 4032.0
assert (float(by[WHO_DECK_ASOF][1]), float(by[WHO_DECK_ASOF][2]),
        float(by[WHO_DECK_ASOF][3])) == WHO_DECK_NAT, \
    "the WHO deck's 7 Dec national triple must reproduce the series row"
assert (float(by[ECDC_ASOF][1]), float(by[ECDC_ASOF][2])) == ECDC_NAT, \
    "ECDC's 8 Dec national pair must reproduce the series row"
assert ITURI_CUM_D[ECDC_ASOF] == ECDC_ITURI_D, \
    "ECDC's Ituri death count must reproduce the narrated provincial row for 8 Dec"
print("\nIturi cumulative confirmed deaths at the anchor (narrated): %.0f, i.e. %+.0f relative"
      " to the 30 Oct post-harmonisation highlight figure of %.0f -- the organic trajectory"
      " has run past it with no step change, 42 reporting days out."
      % (ITURI_CUM_D_ANCHOR, ITURI_CUM_D_ANCHOR - HARM_ITURI_POST, HARM_ITURI_POST))
print("  WHO Member State deck (11 Dec, data to 7 Dec) reproduces %.0f / %.0f / %.0f exactly;"
      " ECDC (10 Dec, data to 8 Dec) reproduces %.0f / %.0f nationally AND Ituri %.0f deaths"
      % (WHO_DECK_NAT[0], WHO_DECK_NAT[1], WHO_DECK_NAT[2],
         ECDC_NAT[0], ECDC_NAT[1], ECDC_ITURI_D))
print("if the +%.0f block were real, ever-reported deaths would be %.0f and the series would"
      " carry %.4f of them (the floor of harm_D)"
      % (HARM_BLOCK, EVER_D_IF_REAL, HARM_RATIO_IF_REAL))

# --- direct swab-per-death-alert measurements in the anchor window (all in-repo) ------------
# INSP daily safe-burial reporting, data/npi-summaries/npi_summary.json (Ituri idx 4;
# North Kivu idx 70; Haut-Uele idx 119; Tshopo idx 112; Bas-Uele idx 182).
# ITURI -- alert counts are the "alerts received / handled" figures; published completion
# percentages reproduce them on every day that gives both on the same denominator (asserted).
# 10 December publishes NO Ituri burial line at all (a narration absence).
ITURI_ALERTS = {"2026-12-06": 77, "2026-12-07": 54, "2026-12-08": 84, "2026-12-09": 108,
                "2026-12-11": 83, "2026-12-12": 67}
ITURI_BURIALS = {"2026-12-06": 54, "2026-12-07": 39, "2026-12-08": 62, "2026-12-09": 62,
                 "2026-12-11": 67, "2026-12-12": 50}
ITURI_PCT = {"2026-12-06": 0.70, "2026-12-07": 0.722, "2026-12-08": 0.74,
             "2026-12-09": 0.574, "2026-12-12": 0.746}
ITURI_SWABS = {"2026-12-06": 63, "2026-12-07": 35, "2026-12-08": 59, "2026-12-09": 79,
               "2026-12-11": 61, "2026-12-12": 52}
# 11 Dec is published on a DIFFERENT denominator ("83 alerts handled, 67 of 80 burials carried
# out (83.8%)"), exactly as 3 Dec was last window, so it is excluded from the percentage
# reproduction check and flagged.
ITURI_11DEC_BURIAL_DENOM = 80
assert "2026-12-11" not in ITURI_PCT
assert "2026-12-10" not in ITURI_ALERTS, "Ituri publishes no burial line on 10 Dec"
for k, pc in ITURI_PCT.items():
    implied = ITURI_BURIALS[k] / pc
    assert abs(implied - ITURI_ALERTS[k]) <= 1.6, \
        "published completion %% must reproduce the raw alert count at " + k

# NORTH KIVU.  Two alert denominators are carried, because the two are no longer the same
# thing: AS PROCESSED (new + narrated carry-over, the rule used in previous rounds) and NEW
# ALERTS ONLY.  Last window the two coincided on every North Kivu swab-day (no carry-over was
# narrated on any of them), so NEW-ONLY is the LIKE-FOR-LIKE comparison across rounds and
# AS-PROCESSED is reported as a variant.  The backlog is itself a finding: North Kivu
# postponed 76-99 alerts on every narrated day of this window.
NK_ALERTS = {"2026-12-06": 78, "2026-12-07": 84 + 87, "2026-12-08": 62,
             "2026-12-09": 92 + 72, "2026-12-10": 75 + 98, "2026-12-11": 80,
             "2026-12-12": 72 + 76}
NK_ALERTS_NEW_ONLY = {"2026-12-06": 78, "2026-12-07": 84, "2026-12-08": 62,
                      "2026-12-09": 92, "2026-12-10": 75, "2026-12-11": 80,
                      "2026-12-12": 72}
NK_BURIALS = {"2026-12-06": 71, "2026-12-07": 69, "2026-12-08": 69, "2026-12-09": 87,
              "2026-12-10": 62, "2026-12-11": 57, "2026-12-12": 59}
NK_SWABS = {"2026-12-06": 69, "2026-12-07": 77, "2026-12-08": 2, "2026-12-09": 83,
            "2026-12-10": 57, "2026-12-11": 68, "2026-12-12": 58}
NK_POSTPONED = {"2026-12-06": 90, "2026-12-07": 99, "2026-12-08": 89, "2026-12-09": 76,
                "2026-12-10": 89, "2026-12-12": 78}

# HAUT-UELE now publishes BOTH a swab count and an alert count on every day of the window
# (last window it had a numerator and no denominator).  It is small (29 alerts) and is
# reported separately, and a four-province variant of the pool is printed.
HU_ALERTS = {"2026-12-06": 5, "2026-12-07": 3, "2026-12-08": 2, "2026-12-09": 7,
             "2026-12-10": 3, "2026-12-11": 4, "2026-12-12": 5}
HU_BURIALS = {"2026-12-06": 5, "2026-12-07": 2, "2026-12-08": 2, "2026-12-09": 6,
              "2026-12-10": 3, "2026-12-11": 3, "2026-12-12": 5}
HU_SWABS = {"2026-12-06": 5, "2026-12-07": 2, "2026-12-08": 2, "2026-12-09": 6,
            "2026-12-10": 3, "2026-12-11": 3, "2026-12-12": 5}
# TSHOPO: (swabs, alerts, burials) on the days publishing all three.
TSHOPO_SWAB = {"2026-12-07": (1, 11, 1), "2026-12-08": (1, 12, 1), "2026-12-09": (1, 8, 1),
               "2026-12-10": (0, 13, 0), "2026-12-11": (1, 17, 0), "2026-12-12": (3, 12, 0)}
# BAS-UELE: kept OUT of the headline pool for cross-round comparability and reported
# separately.  Days publishing both: 7 Dec (0 swabs, 3 alerts, 0 burials) and 11 Dec (3, 8, 1).
BU_SWAB = {"2026-12-07": (0, 3, 0), "2026-12-11": (3, 8, 1)}
BU_SWABS_NO_DENOM = {}

# --- THE FALSIFIABLE NARRATION TEST --------------------------------------------------------
# A community death enters the series only as a death CONFIRMED BY POST-MORTEM SWAB, so on any
# reporting day the national narrated swab total must be at least the day's confirmed community
# deaths.  Days that fail have provably incomplete narrated swab counts.
nat_swabs = {}
nat_swabs_excl_bu = {}
for k in WIN_DATES:
    core = (ITURI_SWABS.get(k, 0) + NK_SWABS.get(k, 0) + HU_SWABS.get(k, 0)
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
assert FAIL_DAYS == [], "the test is expected to pass on all seven days this window"
print("  -> ZERO failing days of seven (one of six last window, two of nine before that):"
      " the cleanest narration of the series so far.")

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
assert SCR["Ituri"] == []
assert SCR["North Kivu"] == ["2026-12-08"]


def pool_sw(sw, al, drop=()):
    s = a = 0
    for k in sw:
        if k in drop:
            continue
        s += sw[k]
        a += al[k]
    return s, a


it_s, it_a = pool_sw(ITURI_SWABS, ITURI_ALERTS)
it_s_r, it_a_r = pool_sw(ITURI_SWABS, ITURI_ALERTS, SCR["Ituri"])
nk_s, nk_a = pool_sw(NK_SWABS, NK_ALERTS)
nk_s_n, nk_a_n = pool_sw(NK_SWABS, NK_ALERTS_NEW_ONLY)
nk_s_r, nk_a_r = pool_sw(NK_SWABS, NK_ALERTS, SCR["North Kivu"])
nk_s_rn, nk_a_rn = pool_sw(NK_SWABS, NK_ALERTS_NEW_ONLY, SCR["North Kivu"])
hu_s, hu_a = pool_sw(HU_SWABS, HU_ALERTS)
it_bu, it_al = sum(ITURI_BURIALS.values()), sum(ITURI_ALERTS.values())
nk_bu, nk_al = sum(NK_BURIALS.values()), sum(NK_ALERTS.values())
nk_al_new = sum(NK_ALERTS_NEW_ONLY.values())
hu_bu = sum(HU_BURIALS.values())
ts_s = sum(v[0] for v in TSHOPO_SWAB.values())
ts_a = sum(v[1] for v in TSHOPO_SWAB.values())
ts_bu = sum(v[2] for v in TSHOPO_SWAB.values())
bu_s = sum(v[0] for v in BU_SWAB.values())
bu_a = sum(v[1] for v in BU_SWAB.values())

# POOL = the provinces that publish BOTH a swab count and an alert count (Ituri, North Kivu,
# Tshopo), i.e. the SAME three provinces as last round.  Haut-Uele enters only the printed
# four-province variant, so the headline is cross-round comparable.
POOL3_FULL_PROC = (it_s + nk_s + ts_s) / (it_a + nk_a + ts_a)
POOL3_FULL_NEW = (it_s + nk_s_n + ts_s) / (it_a + nk_a_n + ts_a)
POOL3R_PROC = (it_s_r + nk_s_r + ts_s) / (it_a_r + nk_a_r + ts_a)
POOL3R_NEW = (it_s_r + nk_s_rn + ts_s) / (it_a_r + nk_a_rn + ts_a)
POOL4_NEW = (it_s + nk_s_n + ts_s + hu_s) / (it_a + nk_a_n + ts_a + hu_a)
# Previous window (2026-11-30..12-05) on the SAME rules, from
# reasoning/code/2026-12-08_underreporting-full_diagnostics.json.  Last window's North Kivu
# swab-days carried NO narrated carry-over, so its as-processed figure IS its new-only figure.
POOL_PREVW_FULL = 0.6784810126582278
POOL_PREVW_R2 = 0.7415254237288136
print("\nswab per death alert in the anchor window (days publishing a swab count):")
print("  Ituri        %d/%d = %.4f   (0.5664 FULL / 0.6622 screen last window)"
      % (it_s, it_a, it_s / it_a))
print("  Ituri        safe burials / alert %d/%d = %.4f  (0.7146 last window)"
      % (it_bu, it_al, it_bu / it_al))
print("  North Kivu   swabs/alert AS PROCESSED %d/%d = %.4f ; NEW ALERTS ONLY %d/%d = %.4f"
      "   (0.8882 last window, on days with no narrated carry-over)"
      % (nk_s, nk_a, nk_s / nk_a, nk_s_n, nk_a_n, nk_s_n / nk_a_n))
print("  North Kivu   safe burials / alert, AS PROCESSED %d/%d = %.4f ; NEW ALERTS ONLY"
      " %d/%d = %.4f   (0.7743 / 0.9127 last window)"
      % (nk_bu, nk_al, nk_bu / nk_al, nk_bu, nk_al_new, nk_bu / nk_al_new))
print("  North Kivu   BACKLOG: alerts postponed at the end of %d of 7 narrated days,"
      " %s (mean %.1f/day against %.1f new alerts/day) -- a persistent backlog where last"
      " window there was a single spike"
      % (len(NK_POSTPONED), sorted(NK_POSTPONED.values()),
         sum(NK_POSTPONED.values()) / len(NK_POSTPONED), nk_al_new / 7.0))
print("  Ituri+NK     safe burials / alert, AS PROCESSED %d/%d = %.4f ; NEW ALERTS ONLY"
      " %d/%d = %.4f   (0.7478 / 0.8167 last window)"
      % (it_bu + nk_bu, it_al + nk_al, (it_bu + nk_bu) / (it_al + nk_al),
         it_bu + nk_bu, it_al + nk_al_new, (it_bu + nk_bu) / (it_al + nk_al_new)))
print("  Haut-Uele    %d/%d = %.4f swabs per alert (NEW: it published an alert denominator on"
      " every day this window; burials %d) -- small, so kept out of the headline pool"
      % (hu_s, hu_a, hu_s / hu_a, hu_bu))
print("  Tshopo       %d/%d = %.4f  (0.0800 last window; NO complete safe burial at all on"
      " 10, 11 and 12 Dec, against 17 community alerts on 11 Dec)" % (ts_s, ts_a, ts_s / ts_a))
print("  Bas-Uele     %d/%d = %.4f  (kept OUT of the headline pool)" % (bu_s, bu_a, bu_s / bu_a))
print("  POOLED (Ituri+NK+Tshopo) swabs/alert:")
print("      FULL   as-processed %.4f   new-alerts-only %.4f" % (POOL3_FULL_PROC, POOL3_FULL_NEW))
print("      SCREEN as-processed %.4f   new-alerts-only %.4f" % (POOL3R_PROC, POOL3R_NEW))
print("      last window           FULL %.4f                 SCREEN %.4f"
      % (POOL_PREVW_FULL, POOL_PREVW_R2))
print("  + Haut-Uele variant (new-alerts-only) %.4f" % POOL4_NEW)

# WHO's INDEPENDENT weekly national safe-burial COMPLETION measure (burials completed per
# burial REQUEST).  STILL NO UPDATE: the newest WHO external situation report is 27 (data to
# 15 Nov), re-checked on the WHO AFRO DRC publications index at this cutoff -- FOUR weeks
# stale.  The WHO Member State deck of 11 Dec does say ">95% of deaths have safe and dignified
# burials", but that denominator is DEATHS (deaths already known to the system), not burial
# REQUESTS, so it is recorded as supportive context and NOT used to calibrate rho_out.
WHO_SDB_W46 = (1226.0, 1356.0)         # 9-15 Nov (epidemiological week 46), carried forward
WHO_SDB_W45 = (1247.0, 1379.0)         # 2-8 Nov  (epidemiological week 45)
WHO_SDB_UPDATED_THIS_ROUND = False
WHO_DECK_SDB_OF_DEATHS = 0.95          # ">95% of deaths have safe and dignified burials"
print("\nWHO independent national safe-burial COMPLETION (per REQUEST): STILL NO UPDATE at this"
      " cutoff (newest WHO external situation report is 27, data to 15 Nov, four weeks stale);"
      " carried forward week 46 %.4f, week 45 %.4f.  The 11 Dec Member State deck's"
      " '>%.0f%% of DEATHS have a safe and dignified burial' is a DIFFERENT denominator and is"
      " recorded as supportive context only."
      % (WHO_SDB_W46[0] / WHO_SDB_W46[1], WHO_SDB_W45[0] / WHO_SDB_W45[1],
         100 * WHO_DECK_SDB_OF_DEATHS))

# --- ZONES WITH NO BURIAL / TESTING SERVICE AT ALL (the gap every ratio above is blind to) ---
# Reuters (10 Dec 2026, Dakar) and Al Jazeera with AFP/AP/Reuters (11 Dec): fighting in Ituri
# cut SEVEN health zones off from humanitarian aid for about two weeks; health workers could
# not monitor 1,000 contacts in those zones and TESTING AND SAFE BURIALS WERE ALSO PREVENTED
# there.  Al Jazeera with Reuters (8 Dec) and China Daily HK (11 Dec), reporting WHO's
# Catherine Smallwood: violence closed 18 of Nizi's 20 health facilities (only two operational)
# and displaced about 80% of that population; WHO has relocated or evacuated more than 30
# responders.  Separately, the safe-burial pillars of BUNIA (Tchadinfos/TV5MONDE 9 Dec; AP
# photograph dated 7 Dec via CP24 and China Daily HK 11 Dec -- seven bodies left unburied) and
# BENI (ACP 14 Dec, strike lifted on 14 Dec after a commitment on three months of arrears)
# were on strike over unpaid wages inside this window.
# Every swab/alert and burial/alert ratio above CONDITIONS on an alert having been narrated by
# a province that was reporting, so a zone with no service and no narration contributes
# NOTHING to those ratios.  That is carried as an explicit named parameter below.
ITURI_ZONES_CUT_OFF = 7
ITURI_ZONES_AFFECTED = 28
NIZI_FACILITIES_OPEN, NIZI_FACILITIES_TOTAL = 2, 20
CONTACTS_UNMONITORED_CUT_OFF_ZONES = 1000
print("\nzones with NO burial / testing service, which no ratio above can see:")
print("  %d of Ituri's %d affected health zones cut off for about two weeks with testing and"
      " safe burials prevented and %d contacts unmonitored (Reuters 10 Dec); %d of Nizi's %d"
      " health facilities operational; Bunia (7-9 Dec) and Beni safe-burial pillars on strike"
      " over unpaid wages inside the window"
      % (ITURI_ZONES_CUT_OFF, ITURI_ZONES_AFFECTED, CONTACTS_UNMONITORED_CUT_OFF_ZONES,
         NIZI_FACILITIES_OPEN, NIZI_FACILITIES_TOTAL))

# --- REUTERS SATELLITE EXCESS-MORTALITY READING (external, bounding check on rho_D) ---------
# REFINED this round from the Reuters analysis of 23 Nov 2026 as carried by TimesLIVE: Bunia
# excess deaths of more than 1,000 by early November, "still over 50% higher than the official
# Ebola toll of 707"; more than 580 excess by late June (about SEVEN times the official toll)
# and about 950 by September (about DOUBLE it).  Last round used the rounder ">1,000".
REUTERS_BUNIA_OFFICIAL, REUTERS_BUNIA_EXCESS = 707.0, 1077.0
REUTERS_BUNIA_TRAJECTORY = {"late June": (580.0, 580.0 / 7.0),
                            "September": (950.0, 950.0 / 2.0),
                            "early November": (REUTERS_BUNIA_EXCESS, REUTERS_BUNIA_OFFICIAL)}
REUTERS_MONGBWALU_EXCESS_RATIO = 1.25
BUNIA_IMPLIED_RHO_D = REUTERS_BUNIA_OFFICIAL / REUTERS_BUNIA_EXCESS
# scaled to national by the NEW Imperial/INRB regional detection ratio (2 Dec): national 34%
# against Greater Bunia 46%.  Last round this ratio was 0.46/0.55 = 0.836.
IMPERIAL_REGIONAL_RATIO = 0.34 / 0.46
BUNIA_SCALED_NATIONAL = BUNIA_IMPLIED_RHO_D * IMPERIAL_REGIONAL_RATIO
MONGBWALU_LARGEST_ONLY = 1.0 / REUTERS_MONGBWALU_EXCESS_RATIO
MONGBWALU_RECORD_REVIEW = 57.0 / 102.0
print("\nReuters satellite excess-mortality bounding check (23 Nov 2026; no newer"
      " excess-mortality, capture-recapture or serosurvey work located at this cutoff):")
for _k, _v in REUTERS_BUNIA_TRAJECTORY.items():
    print("    Bunia %-15s excess %.0f vs official %.0f -> local death reporting rate <= %.3f"
          % (_k, _v[0], _v[1], _v[1] / _v[0]))
print("  the gap has NARROWED over the outbreak (0.14 -> 0.50 -> %.3f), which is the one piece"
      " of external evidence that the death channel has improved" % BUNIA_IMPLIED_RHO_D)
print("  scaled to national by the NEW Imperial/INRB regional detection ratio %.3f -> %.3f"
      " (last round 0.836 -> 0.591)" % (IMPERIAL_REGIONAL_RATIO, BUNIA_SCALED_NATIONAL))
print("  Mongbwalu: largest cemetery alone %.0f%% above the official toll -> <= %.3f; this"
      " outbreak's own Mongbwalu record review gives %.3f"
      % (100 * (REUTERS_MONGBWALU_EXCESS_RATIO - 1), MONGBWALU_LARGEST_ONLY,
         MONGBWALU_RECORD_REVIEW))

# --- national surveillance-throughput indicators of the window (context only, in-repo) ------
# data/context-summaries/context_summary.json idx 18 (contacts), 29 (laboratory), 215
# (isolation / referral), 265 (positivity); data/npi-summaries/npi_summary.json idx 5 (lab).
# The NATIONAL daily "samples analysed" headline stops after 5 December, so the test-coverage
# indicator is rebuilt on the ITURI + NORTH KIVU provincial totals, which are published every
# day in BOTH windows and cover ~97% of new confirmations.  The level differs from last
# round's national headline; only the RATIO across windows enters the calibration.
SAMPLES_ITNK = {"2026-12-06": 253 + 237, "2026-12-07": 181 + 189, "2026-12-08": 290 + 270,
                "2026-12-09": 299 + 244, "2026-12-10": 210 + 206, "2026-12-11": 259 + 259,
                "2026-12-12": 300 + 241}
CASES_ITNK = {"2026-12-06": 49 + 32, "2026-12-07": 36 + 11, "2026-12-08": 38 + 28,
              "2026-12-09": 41 + 39, "2026-12-10": 42 + 24, "2026-12-11": 29 + 22,
              "2026-12-12": 35 + 14}
# previous window (30 Nov - 5 Dec) on the SAME Ituri+North Kivu rule
SAMPLES_ITNK_PREV = {"2026-11-30": 245 + 223, "2026-12-01": 271 + 221, "2026-12-02": 188 + 292,
                     "2026-12-03": 189 + 240, "2026-12-04": 263 + 217, "2026-12-05": 291 + 253}
CASES_ITNK_PREV = {"2026-11-30": 30 + 28, "2026-12-01": 30 + 27, "2026-12-02": 42 + 21,
                   "2026-12-03": 45 + 21, "2026-12-04": 33 + 15, "2026-12-05": 42 + 43}
for _k in CASES_ITNK:
    assert CASES_ITNK[_k] <= CASE_NEW[_k], "provincial cases cannot exceed the national total"
SPC_NOW = sum(SAMPLES_ITNK.values()) / sum(CASES_ITNK.values())
SPC_PREV = sum(SAMPLES_ITNK_PREV.values()) / sum(CASES_ITNK_PREV.values())
POS_NOW = sum(CASES_ITNK.values()) / sum(SAMPLES_ITNK.values())
POS_PREV = sum(CASES_ITNK_PREV.values()) / sum(SAMPLES_ITNK_PREV.values())

# INSP daily surveillance line (context idx 215): validated alerts, investigated suspects and
# transfers.  NEW THIS WINDOW: from 9 December INSP publishes VALIDATED and INVESTIGATED
# separately, and investigation is no longer complete.
SURV = {"2026-12-06": {"validated": 361, "investigated": 361, "transferred": 150},
        "2026-12-07": {"validated": 499, "investigated": 499, "transferred": 262},
        "2026-12-08": {"validated": 566, "investigated": 566, "transferred": 385},
        "2026-12-09": {"validated": 566, "investigated": 444, "transferred": 267},
        "2026-12-10": {"validated": 439, "investigated": 370, "transferred": 216},
        "2026-12-11": {"validated": 510, "investigated": 439, "transferred": 275},
        "2026-12-12": {"validated": 447, "investigated": 374, "transferred": 219}}
INV_DAYS = [k for k in WIN_DATES if SURV[k]["investigated"] < SURV[k]["validated"]]
INV_NOW = (sum(SURV[k]["investigated"] for k in INV_DAYS)
           / sum(SURV[k]["validated"] for k in INV_DAYS))
INV_PREV = 1.0           # last window: 100% on all five days that published the pair
REFER_NOW = (sum(SURV[k]["transferred"] for k in WIN_DATES)
             / sum(SURV[k]["investigated"] for k in WIN_DATES))
REFER_END_TO_END = (sum(SURV[k]["transferred"] for k in WIN_DATES)
                    / sum(SURV[k]["validated"] for k in WIN_DATES))
REFER_PREV = 0.48968253968253966
# WHO Member State deck, 11 Dec 2026, on a WIDER denominator (all alerts, 21 days to ~2 Dec):
WHO_DECK_ALERTS_INVESTIGATED = (87664.0, 88663.0)

# INSP daily national contact follow-up (context idx 18).  ALL SEVEN days publish the raw pair
# this window, so both readings are available and agree.
FOLLOWUP_PAIRS = {"2026-12-06": (23316, 31078), "2026-12-07": (25659, 31581),
                  "2026-12-08": (24647, 30215), "2026-12-09": (25394, 30309),
                  "2026-12-10": (24700, 30877), "2026-12-11": (26019, 31420),
                  "2026-12-12": (25712, 31353)}
FOLLOWUP_RATES = {"2026-12-06": 0.750, "2026-12-07": 0.812, "2026-12-08": 0.816,
                  "2026-12-09": 0.838, "2026-12-10": 0.800, "2026-12-11": 0.828,
                  "2026-12-12": 0.820}
FOLLOW_PREV_RATE_MEAN = 0.8146666666666667     # last window, mean of the six daily rates
FOLLOW_PREV_POOLED3 = 0.8118325139854212       # last window, pooled on its three paired days
ISOLATION = [by[k][4] for k in WIN_DATES]

follow_mean = sum(FOLLOWUP_RATES.values()) / len(FOLLOWUP_RATES)
follow_pooled = (sum(v[0] for v in FOLLOWUP_PAIRS.values())
                 / sum(v[1] for v in FOLLOWUP_PAIRS.values()))
# the measure used for calibration is the MEAN OF THE PUBLISHED DAILY RATES on both sides,
# which is the only like-for-like comparison available (last window published the raw pair on
# three of six days).  The pooled reading is printed alongside and says the same thing.
FOLLOW_NOW = follow_mean
FOLLOW_PREV = FOLLOW_PREV_RATE_MEAN

print("\nnational surveillance throughput, anchor window:")
print("  Ituri+North Kivu samples analysed %.0f over %d days (%.1f/day) at pooled positivity"
      " %.4f; SAMPLES PER CONFIRMED CASE %.3f against %.3f last window (%+.1f%%)"
      % (sum(SAMPLES_ITNK.values()), len(SAMPLES_ITNK),
         sum(SAMPLES_ITNK.values()) / len(SAMPLES_ITNK), POS_NOW, SPC_NOW, SPC_PREV,
         100 * (SPC_NOW / SPC_PREV - 1)))
print("  INVESTIGATION OF VALIDATED ALERTS (NEW, and the clearest 'suspects never tested'"
      " signal): %.4f over %s against %.4f last window (100%% on all five published days)"
      % (INV_NOW, INV_DAYS, INV_PREV))
print("    counterweight on a WIDER denominator -- WHO Member State deck, 11 Dec: %.1f%% of"
      " alerts investigated in the last 21 days (%.0f of %.0f), ~100%% since mid-October"
      % (100 * WHO_DECK_ALERTS_INVESTIGATED[0] / WHO_DECK_ALERTS_INVESTIGATED[1],
         WHO_DECK_ALERTS_INVESTIGATED[0], WHO_DECK_ALERTS_INVESTIGATED[1]))
print("  referral of INVESTIGATED suspects %.4f (prev %.4f) BUT end-to-end validated->isolated"
      " only %.4f, so most of the apparent gain is the shrinking investigated denominator"
      % (REFER_NOW, REFER_PREV, REFER_END_TO_END))
print("  INSP contact follow-up: mean of the seven daily rates %.4f (prev window mean %.4f);"
      " pooled on all seven paired days %.4f (prev pooled-on-three %.4f); daily series %s"
      % (follow_mean, FOLLOW_PREV_RATE_MEAN, follow_pooled, FOLLOW_PREV_POOLED3,
         [FOLLOWUP_RATES[k] for k in WIN_DATES]))
print("  suspects in isolation/day %.0f (prev 1141)" % (sum(ISOLATION) / len(ISOLATION)))
# ACTIVE CASE-FINDING: the two published figures disagree and are on different windows.
ACDC_CASES_FROM_LISTS_3DEC = 0.11        # Africa CDC briefing of 3 Dec (KT Press, 6 Dec)
WHO_DECK_CASES_FROM_CONTACTS = (121.0, 569.0)   # WHO deck 11 Dec, last 21 days
print("  ACTIVE CASE-FINDING: Africa CDC (3 Dec) %.0f%% of newly detected cases from known"
      " contact lists; WHO Member State deck (11 Dec) %.0f%% of confirmed cases in the last 21"
      " days from known contacts (%.0f/%.0f) -- different windows and denominators, both far"
      " below any target"
      % (100 * ACDC_CASES_FROM_LISTS_3DEC,
         100 * WHO_DECK_CASES_FROM_CONTACTS[0] / WHO_DECK_CASES_FROM_CONTACTS[1],
         WHO_DECK_CASES_FROM_CONTACTS[0], WHO_DECK_CASES_FROM_CONTACTS[1]))

# =========================================================================================
# STEP 2 -- PRIORS.  Each is a named judgment call; the evidence is in the comment above it.
# =========================================================================================
# -----------------------------------------------------------------------------------------
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   OBSERVED cumulative community-equivalent share g computed above.  The incident share
#   157/266 = 59.0% is the LOWEST of the fifteen windows, so g edges down 0.6180 -> 0.6168.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (the missed
#   deaths are disproportionately the outside ones), so the median sits ABOVE g by a HELD
#   offset of +0.048.
#   WHAT CAPS THE OFFSET, now sized twice: North Kivu's death-alert ORIGIN breakdowns put
#   HEALTH-CARE ESTABLISHMENTS at 46.6% of alerts on 5 Dec and 66.7% on 7 Dec, against 39.8%
#   and 21.4% in the community.  A death of a known patient in a non-compliant facility is
#   labelled a community death but is COUNTED, not missed.
#   PUSHING f UP: the WHO Member State deck of 11 Dec puts community deaths at "~70% of all
#   deaths, stable"; Mandima's chief medical officer puts >300 of 511 zone deaths in the
#   community (ACP, 14 Dec); seven Ituri health zones cut off; patients reported still being
#   hidden in Butembo and Katwa (11 Dec); >20 community deaths in one Kisangani health area
#   (14 Dec).  PUSHING f DOWN: North Kivu's 26 Nov order suspending wakes, requiem masses and
#   memorial services and capping burial attendance at 20; free care in 14 of Ituri's 36 health
#   zones; Bunia's 'village approach' enlisting neighbourhood chiefs against deaths at home.
#   F_MED is DERIVED as g + F_OFFSET, not typed in.  F_OFFSET HELD at 0.048 for a FOURTH round;
#   the deck's ~70% is carried by the UPPER bound (0.750), not by the median.
F_OFFSET = 0.048
F_MED = round(g_cum + F_OFFSET, 3)
F_LO, F_HI = 0.577, 0.750
f = prior_p(F_MED, F_LO, F_HI, N)

# -----------------------------------------------------------------------------------------
# rho_etc : capture of deaths INSIDE the treatment / transit network.
#   The narrated community / intra-CTE split closes EXACTLY on all SEVEN reporting days -- a
#   THIRD consecutive window of exact closure.  Residual loss keeping the median below 1:
#   Bas-Uele still has no centralised treatment centre; MSF reports patients unable to reach
#   treatment centres for days; Ituri's referral of investigated suspects is still about half.
#   Over-saturation, non-compliant care and ABSCONDING raise f; they do NOT lower rho_etc,
#   because a death of a known, admitted patient is still counted.
#   HELD at 0.950 [0.888, 0.988] for the eighth round.
E_MED, E_LO, E_HI = 0.950, 0.888, 0.988
rho_etc = prior_p(E_MED, E_LO, E_HI, N)

# -----------------------------------------------------------------------------------------
# rho_out : capture of deaths OUTSIDE the network (death alert -> post-mortem swab -> confirmed)
#   (a) THE NARRATION TEST PASSES ON ALL SEVEN DAYS -- the cleanest window of the series.
#   (b) Family A, the SCREEN-CONSISTENT pooled swab per NEW alert (the like-for-like reading,
#       because last window's North Kivu swab-days carried no narrated carry-over):
#       0.7415 -> 0.7478, i.e. FLAT.
#   (c) Family D, burials per NEW alert across Ituri + North Kivu: 0.8167 -> 0.7953, DOWN 2.6%.
#   (d) Family B, WHO's independent weekly completion per REQUEST: no update for a FOURTH
#       round -> HOLD.  The deck's ">95% of deaths have a safe burial" is a different
#       denominator and is not used to calibrate.
#   (e) Family E, NEW: the zones with NO service at all, which every ratio above is blind to --
#       seven Ituri health zones cut off for about two weeks with testing and safe burials
#       prevented, 18 of Nizi's 20 facilities shut, and the Bunia and Beni safe-burial pillars
#       on strike over unpaid wages inside the window.
#   (f) Family C, the Reuters bound, is now 0.485 national-equivalent (it fell because the
#       Imperial national/Greater-Bunia detection ratio fell), i.e. well BELOW the posterior
#       -> the low tail stays open.
#   SIZING.  Four targets, explicit weights, then the SAME damping as last round:
RHO_OUT_W_A, RHO_OUT_W_D, RHO_OUT_W_E, RHO_OUT_W_B = 0.40, 0.25, 0.25, 0.10
O_PREV = 0.628
RHO_OUT_DAMP = 0.30
# family E: the share of out-of-network deaths arising, during this window, in zones from which
# no burial or testing service operated and no alert was narrated.  SIZED CONSERVATIVELY at
# 0.10 against the external evidence (7 of Ituri's 28 affected zones = 25% of the province's
# zones for about two of the window's weeks, plus two provincial-capital burial-pillar
# strikes), i.e. well below a zone-count-proportional reading.  Previous window: 0 (no
# comparable evidence of whole zones without service).
ZONE_GAP_NOW, ZONE_GAP_PREV = 0.10, 0.0
O_TARGET_A = (O_PREV / POOL_PREVW_R2) * POOL3R_NEW
O_TARGET_D = O_PREV * ((it_bu + nk_bu) / (it_al + nk_al_new)) / 0.8167202572347267
O_TARGET_E = O_PREV * (1.0 - ZONE_GAP_NOW) / (1.0 - ZONE_GAP_PREV)
O_TARGET_B = O_PREV
O_TARGET = (RHO_OUT_W_A * O_TARGET_A + RHO_OUT_W_D * O_TARGET_D
            + RHO_OUT_W_E * O_TARGET_E + RHO_OUT_W_B * O_TARGET_B)
O_MED = round(O_PREV * (O_TARGET / O_PREV) ** RHO_OUT_DAMP, 3)
#   Bounds: the LOWER bound is HELD at 0.432 -- the Reuters national-equivalent bound has
#   FALLEN to 0.485, the cut-off zones are unquantified and the backlog is persistent.  The
#   UPPER bound is HELD at 0.800, because the deck's '>95% of deaths have a safe burial' is new
#   and positive, Haut-Uele measured 0.897 and the narration test passed on every day.
O_LO, O_HI = 0.432, 0.800
print("\nrho_out sizing (previous %.3f):" % O_PREV)
print("  A swab per NEW alert, screen-consistent  (%.3f/%.4f) x %.4f = %.4f   w=%.2f"
      % (O_PREV, POOL_PREVW_R2, POOL3R_NEW, O_TARGET_A, RHO_OUT_W_A))
print("  D burials per NEW alert, Ituri+NK        %.3f x %.4f/%.4f      = %.4f   w=%.2f"
      % (O_PREV, (it_bu + nk_bu) / (it_al + nk_al_new), 0.8167202572347267, O_TARGET_D,
         RHO_OUT_W_D))
print("  E zones with no service at all           %.3f x (1-%.2f)        = %.4f   w=%.2f"
      % (O_PREV, ZONE_GAP_NOW, O_TARGET_E, RHO_OUT_W_E))
print("  B WHO completion per request, no update  HOLD                  = %.4f   w=%.2f"
      % (O_TARGET_B, RHO_OUT_W_B))
print("  weighted target %.4f ; damped by %.2f on the log scale -> %.3f"
      " (family C bound %.3f sits below the posterior)"
      % (O_TARGET, RHO_OUT_DAMP, O_MED, BUNIA_SCALED_NATIONAL))
assert O_TARGET < O_MED < O_PREV, "the damped move must sit between the target and hold"
rho_out = prior_p(O_MED, O_LO, O_HI, N)

# -----------------------------------------------------------------------------------------
# resid : residual NATIONAL reporting loss -- everything the two-channel split does not already
#   capture (provinces or pillars not transmitting, SUSPECTS NEVER TESTED, records never
#   consolidated into the national series).  It EXCLUDES the Ituri harmonisation block, which
#   harm_D carries separately, so the two are not double counted.
#   THREE LEGS this round, each indexed to a measured indicator, with explicit weights:
#     TEST COVERAGE (w 0.45) -- Ituri+North Kivu samples analysed per confirmed case,
#       7.674 -> 7.814 (+1.8%).  The most direct available proxy for how wide the testing net
#       is cast per case found, and not denominator-gamed.  IMPROVING, slightly.
#     CONTACT FOLLOW-UP (w 0.25) -- 81.47% -> 80.91% on the mean of the daily rates (pooled
#       81.18% -> 80.91%).  Weighted down, as last round, because the rate is measured on
#       contacts ALREADY LISTED, the narrowest of the denominators in circulation.
#       DETERIORATING, slightly.
#     INVESTIGATION OF VALIDATED ALERTS (w 0.30) -- NEW and direct: 100% -> 82.9% (1,627 of
#       1,962 over 9-12 Dec).  A validated alert never investigated is a suspect never tested.
#       Weighted at 0.30 rather than higher because (i) the WHO deck reports 98.9% of alerts
#       investigated over the last 21 days on a wider denominator, and (ii) a same-day
#       investigation shortfall is partly DELAY, which belongs to the late-reporting task;
#       the exponent RESID_INV_ALPHA = 0.30 encodes that second point explicitly.
#   OTHER DETERIORATION not in any leg: Tshopo collected 46 samples over 7-11 Dec for ONE
#   analysed with a valid result; Bas-Uele received six samples on 11 Dec and analysed none,
#   with laboratory rooms overheating and no refrigerator or freezer; Haut-Uele ran 3 of its 13
#   laboratories throughout; INSP's own laboratory pillar named the Ituri analysis backlog on
#   6 Dec; two Ituri laboratories stopped operating and three checkpoints closed in November;
#   1,000 contacts unmonitored in the seven cut-off Ituri zones; a 'ville morte' called in Beni
#   for 16 Dec against the response's management.
#   IMPROVING: AFRO's Q4 country self-assessment (WHO deck, 11 Dec) moves Laboratory 70 -> 77
#   (+7pp), Surveillance 68 -> 71 (+3pp) and Contact Tracing 60 -> 62 (+2pp); the deck puts 21%
#   of confirmed cases in the last 21 days on known contact lists against Africa CDC's 11% on
#   3 Dec; 19 health zones are past 42 days without a case.
R_PREV = 0.901
RESID_TEST_ALPHA = 0.30          # damping exponent on the test-coverage ratio (as before)
RESID_INV_ALPHA = 0.30           # damping exponent on the investigation-completeness ratio
RESID_W_TEST, RESID_W_FOLLOW, RESID_W_INV = 0.45, 0.25, 0.30
RESID_DAMP = 0.50                # how far to move toward the calibrated value
loss_prev = 1.0 - R_PREV
resid_test = 1.0 - loss_prev * (SPC_PREV / SPC_NOW) ** RESID_TEST_ALPHA
resid_follow = 1.0 - loss_prev * (1.0 - FOLLOW_NOW) / (1.0 - FOLLOW_PREV)
resid_inv = R_PREV * (INV_NOW / INV_PREV) ** RESID_INV_ALPHA
resid_cal = (RESID_W_TEST * resid_test + RESID_W_FOLLOW * resid_follow
             + RESID_W_INV * resid_inv)
R_MED = round(R_PREV + RESID_DAMP * (resid_cal - R_PREV), 3)
R_LO, R_HI = 0.795, 0.970        # bounds HELD on both sides
print("resid calibration: test-coverage leg %.4f (w %.2f), contact-follow-up leg %.4f"
      " (w %.2f), investigation-completeness leg %.4f (w %.2f) -> calibrated %.4f ;"
      " damped by %.2f from %.3f -> %.3f"
      % (resid_test, RESID_W_TEST, resid_follow, RESID_W_FOLLOW, resid_inv, RESID_W_INV,
         resid_cal, RESID_DAMP, R_PREV, R_MED))
assert resid_cal < R_MED < R_PREV, "the damped move must sit between the calibration and hold"
resid = prior_p(R_MED, R_LO, R_HI, N)

# -----------------------------------------------------------------------------------------
# harm_D : COUNT HARMONISATION.  (series cumulative confirmed deaths at the anchor)
#          / (cumulative confirmed deaths EVER reported for events up to the anchor).
#   harm_D = 1.000 if the 314-death Ituri block of 29 Oct is spurious and nothing else is
#   unconsolidated; 6,598/6,912 = 0.955 if that block is wholly real.
#     * FORTY-TWO consecutive reporting days with the block out of the count.
#     * The organic Ituri trajectory is now +339 past the harmonised figure with no step
#       (4,014 on 6 Dec ... 4,089 on 12 Dec against the 3,750 highlighted on 30 Oct).
#     * THREE independent official reproductions of the series inside this window: the WHO
#       Member State deck (7 Dec national triple), ECDC's 10 Dec update (8 Dec national AND
#       Ituri rows) and ECDC's 3 Dec update (1 Dec rows).  Asserted in code above.
#   What keeps the median below 1.000: suspected cases and deaths are still reported as
#   temporarily excluded pending data standardisation; Ituri's 493 confirmed deaths "to be
#   allocated" are unchanged since 16 October; tolls circulating in early December still span
#   roughly two weeks of lag, mostly unflagged; ECDC still describes the counts as under
#   continuous review and harmonisation.
#   Net: 0.997 -> 0.998, lower bound tightened 0.965 -> 0.970 on the second provincial match.
HM_MED, HM_LO, HM_HI = 0.998, 0.970, 0.9998
assert HM_LO > HARM_RATIO_IF_REAL, \
    "the harm_D floor is above the block-wholly-real value by construction this round"
harm_D = prior_p(HM_MED, HM_LO, HM_HI, N)

# -----------------------------------------------------------------------------------------
# pre_D / pre_C : the PRE-DECLARATION block -- events before the 15 May 2026 declaration that
#   never entered any series.  Fixed in ABSOLUTE size, so its SHARE falls as the cumulative
#   grows; the medians are DERIVED from the carried-forward absolute blocks, not typed in.
#   Anchored by this outbreak's own retrospective record review (Mongbwalu: 45 community
#   deaths for 1 Apr - 14 May never notified; authorities recorded 100 unexplained deaths there
#   in the six weeks before the 15 May declaration) and bounded above by the peer-reviewed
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
#       NOT REFRESHED (seven weeks; the WHO deck gives 396 health-worker infections as of
#       7 Dec but no health-worker death count).  A LOWER bound, carried by the 0.265 tail.
#     * Upper tail: epiforecasts' structural infection CFR is 0.46-0.57 (60% CrI), still above
#       the whole published BDBV benchmark range, so admitted at the hi bound only.
#   NEW CORROBORATION that the confirmed series is severity-enriched, and that the enrichment
#   tracks ascertainment: North Kivu's confirmed CFR is 57.3% at the anchor against Ituri's
#   47.6%, and the WHO/Imperial deck puts North Kivu's infection ascertainment at 25% against
#   Ituri's 48% -- the province detecting fewer infections is the one with the higher apparent
#   CFR, which is exactly the mechanism c_true / CFR_adj encodes.  That argues c_true is if
#   anything LOWER than 0.365 (a higher case factor); no BENCHMARK has moved, so the parameter
#   is HELD for the TENTH round and the argument is carried as an asymmetry in the reasoning.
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
#  (a) WHO Member State briefing deck, 11 December 2026 (apps.who.int/gb/MSPI/pdf_files/2026/
#      12/Item1_11-12.pdf), modelling attributed to the WHO Collaborating Centre at Imperial
#      College London with INRB; ESTIMATES AS OF 2 DECEMBER 2026.  The deck reports TWO
#      national fits and does not say which to prefer:
#          National (patch fit)   34% of infections detected (33-36%)  -> factor 2.94
#          National (single fit)  40% (39-41%)                         -> factor 2.50
#      The 11 November deck gave a single national figure of 46% (45-48%) -> factor 2.17, so
#      part of the move may be the new two-fit presentation rather than a pure deterioration.
#      The GEOMETRIC MEAN of the two factors is therefore used as the Imperial anchor (the
#      likelihood is on the log scale), with each fit alone carried in the sensitivity table.
#      Its denominator is INFECTIONS, so it is an UPPER bound on the symptomatic-case factor.
#      Regionally the fall is concentrated where the epidemic now is: Nord-Kivu province 25%
#      (23-27%), Beni 27%, Butembo & rest 20%, against 45% a month earlier; Ituri province 48%,
#      Greater Bunia 46% (55% a month earlier); Haut-Uele 62% (33% a month earlier).
#  (b) epiforecasts BVDOutbreakSize: UNCHANGED at this cutoff.  The development build still
#      carries data to 4 Dec 2026 (page last updated 8 Dec) and the stable build still 24 Nov,
#      both re-fetched.  Cumulative INFECTIONS 24,565-29,106 (30% CrI), 22,120-32,170 (60%),
#      18,602-38,353 (90%) against 12,668 confirmed cases, i.e. "roughly 1.5-3.0 times".  Also
#      an UPPER bound, for the same reason.
#  (c) WHO Secretariat, second IHR Emergency Committee report (28 Aug 2026, indicators to
#      12 Aug): "the true size of the epidemic is 3 to 4 times larger than reflected by
#      surveillance data" -- 122 days stale at this anchor.
#  (d) Africa CDC via AP (2 Sep 2026): "three times the recorded figure" -- 101 days stale;
#      Yap Boum (21 Aug 2026): 30-40% detected, i.e. 2.5-3.3x -- 113 days stale.
EXT_C_W_LIVE = 0.70              # weight on the two live modelled anchors (HELD)
IMPERIAL_DEC_PATCH = (0.34, 0.33, 0.36)
IMPERIAL_DEC_SINGLE = (0.40, 0.39, 0.41)
IMPERIAL_NOV_NATIONAL = (0.46, 0.45, 0.48)
IMPERIAL_ASOF = "2026-12-02"
IMPERIAL_REGIONS_DEC = {"Ituri (province)": 0.48, "Nord-Kivu (province)": 0.25,
                        "Haut-Uele (province)": 0.62, "Tshopo (province)": 0.43,
                        "Greater Bunia": 0.46, "Central Ituri": 0.42,
                        "Ituri (other)": 0.57, "Haut Uele & Nia Nia": 0.42,
                        "Nord-Kivu (Beni)": 0.27, "Nord-Kivu (Butembo & rest)": 0.20}
EPI_INF30 = (24565.0, 29106.0)
EPI_INF60 = (22120.0, 32170.0)
EPI_INF90 = (18602.0, 38353.0)
EPI_CFR60 = (0.46, 0.57)
EPI_CFR90 = (0.41, 0.62)
EPI_CONF_CASES, EPI_CUTOFF = 12668.0, "2026-12-04"
assert by[EPI_CUTOFF][1] == EPI_CONF_CASES, \
    "the epiforecasts confirmed-case anchor must match the repo series"
EPI_CONF_DEATHS = float(by[EPI_CUTOFF][2])      # the page does not publish deaths
_inf_med = math.sqrt(EPI_INF60[0] * EPI_INF60[1])
_cfr_med = math.sqrt(EPI_CFR60[0] * EPI_CFR60[1])
EPI_MULT = _inf_med / EPI_CONF_CASES
IMPERIAL_FACTOR = math.sqrt((1.0 / IMPERIAL_DEC_PATCH[0]) * (1.0 / IMPERIAL_DEC_SINGLE[0]))
EXT_C_LIVE = 0.5 * (IMPERIAL_FACTOR + EPI_MULT)
EXT_C_STALE = (3.5 + 3.0 + 2.9) / 3.0           # WHO 3-4x, Africa CDC 3x, Yap Boum 2.5-3.3x
EXT_C_MED = round(EXT_C_W_LIVE * EXT_C_LIVE + (1.0 - EXT_C_W_LIVE) * EXT_C_STALE, 2)
#  Bounds HELD: 1.60 (the epiforecasts page's own 1.5x floor on INFECTIONS, unchanged) and
#  4.20 (the stale official 3-4x, plus the December escalation).
EXT_C_LO, EXT_C_HI = 1.60, 4.20
EXT_C_TEMPER = 1.0   # full weight: TWO live sources, one of them official, uncertainty-
#                      quantified and only ten days behind the anchor.

# --- external likelihood 2: epiforecasts implied DEATH factor, TEMPERED ---------------------
#  Same (unchanged) build.  Its target is the REPORTED SERIES, so it is evaluated at
#  1/rho_D_series.  Centres are GEOMETRIC means of the 60% interval (the likelihood is on the
#  log scale); the 90% interval gives the bounds.
EXT_D_MED = round((_cfr_med * _inf_med) / EPI_CONF_DEATHS, 2)
EXT_D_LO = round((EPI_CFR90[0] * EPI_INF90[0]) / EPI_CONF_DEATHS, 2)
EXT_D_HI = round((EPI_CFR90[1] * EPI_INF90[1]) / EPI_CONF_DEATHS, 2)
#  TEMPER HELD at 0.28: the build and its diagnostics are unchanged (joint fit passes with
#  warnings, worst R-hat 1.017, lowest bulk ESS 58, no divergences; the exports fit is poor at
#  R-hat 1.748 / bulk ESS 6 and the deaths fit shows 10 divergences), and the same four
#  structural reasons apply -- the cumulative infection count is prior-dominated; the
#  structural infection CFR sits above the whole published BDBV benchmark range; no
#  stream-specific ascertainment fraction is published; and it is not independent of the case
#  likelihood.  It is now 8 days behind the anchor.
EXT_D_TEMPER = 0.28
print("\nexternal CASE likelihood: median %.2f = %.2f x live %.4f + %.2f x stale %.4f;"
      " 90%% [%.2f, %.2f], temper %.2f"
      % (EXT_C_MED, EXT_C_W_LIVE, EXT_C_LIVE, 1 - EXT_C_W_LIVE, EXT_C_STALE,
         EXT_C_LO, EXT_C_HI, EXT_C_TEMPER))
print("  live anchors: WHO/Imperial/INRB deck of 11 Dec (as of %s) 1/%.2f = %.3f and"
      " 1/%.2f = %.3f, geometric mean %.3f (was 1/%.2f = %.3f on 8 Nov);"
      " epiforecasts (data to %s, UNCHANGED) %.3f"
      % (IMPERIAL_ASOF, IMPERIAL_DEC_PATCH[0], 1.0 / IMPERIAL_DEC_PATCH[0],
         IMPERIAL_DEC_SINGLE[0], 1.0 / IMPERIAL_DEC_SINGLE[0], IMPERIAL_FACTOR,
         IMPERIAL_NOV_NATIONAL[0], 1.0 / IMPERIAL_NOV_NATIONAL[0], EPI_CUTOFF, EPI_MULT))
print("external DEATH likelihood from the (unchanged) epiforecasts build: factor median %.2f,"
      " 90%% [%.2f, %.2f], temper %.2f" % (EXT_D_MED, EXT_D_LO, EXT_D_HI, EXT_D_TEMPER))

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
# BOTH metrics.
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


det_rc, det_rd = det()
print("\n=== STEP 3: combine ===")
print("deterministic medians         rho_C = %.4f (x%.2f)   rho_D = %.4f (x%.2f)"
      % (det_rc, 1 / det_rc, det_rd, 1 / det_rd))
print("Monte-Carlo, likelihoods OFF  rho_C = %.4f (x%.2f)   rho_D = %.4f (x%.2f)"
      % (qC_unw[iM], 1 / qC_unw[iM], qD_unw[iM], 1 / qD_unw[iM]))
print("Monte-Carlo posterior         rho_C = %.4f (x%.2f)   rho_D = %.4f (x%.2f)   ESS %.0f/%d"
      % (qC[iM], 1 / qC[iM], qD[iM], 1 / qD[iM], ess, N))
print("deterministic arithmetic, reproducible by hand:")
print("  channel mix = (1-%.3f)x%.3f + %.3fx%.3f = %.6f"
      % (F_MED, E_MED, F_MED, O_MED, (1 - F_MED) * E_MED + F_MED * O_MED))
print("  rho_D       = %.6f x %.3f x %.3f = %.6f"
      % ((1 - F_MED) * E_MED + F_MED * O_MED, R_MED, PD_MED, det_rd))
print("  CFR_adj(ER) = %.4f / %.4f = %.6f" % (CFR_ADJ_MED, HM_MED, CFR_ADJ_MED / HM_MED))
print("  rho_C       = (%.3f / %.6f) x %.6f x (%.3f/%.3f) = %.6f"
      % (CT_MED, CFR_ADJ_MED / HM_MED, det_rd, PC_MED, PD_MED, det_rc))

# --- internal consistency and coherence checks ---------------------------------------------
inv_cum = (g_cum / (1 - g_cum)) * ((1 - F_MED) / F_MED) * E_MED
inv_win = (WIN_SHARE / (1 - WIN_SHARE)) * ((1 - F_MED) / F_MED) * E_MED
post_mix = qD[iM] / (R_MED * PD_MED)
post_out = (post_mix - (1 - F_MED) * E_MED) / F_MED
print("\ninternal-consistency inversion rho_out = [g/(1-g)]x[(1-f)/f]xrho_etc = %.4f"
      " (cumulative) / %.4f (this window) -- ABOVE the prior median %.3f, as in every round,"
      " because the out-of-network pool also contains deaths of already-known confirmed"
      " patients, which North Kivu's own alert-origin breakdown puts at 47-67%% of alerts"
      % (inv_cum, inv_win, O_MED))
print("posterior closure: the posterior rho_D implies a channel mix of %.4f, i.e."
      " rho_out = %.3f at the prior f and rho_etc" % (post_mix, post_out))
implied_cases = C_T / qC[iM]
implied_cases_lo, implied_cases_hi = C_T / qC[i95], C_T / qC[i05]
implied_deaths_er = (D_T / qH[iM]) / qD[iM]
implied_deaths_ser = D_T / qD[iM]
implied_cfr = implied_deaths_er / implied_cases
IMPERIAL_INF_AT_ANCHOR = C_T / IMPERIAL_DEC_PATCH[0]
IMPERIAL_INF_AT_ANCHOR_SINGLE = C_T / IMPERIAL_DEC_SINGLE[0]
EPI_INF_AT_ANCHOR = (EPI_INF60[0] * C_T / EPI_CONF_CASES, EPI_INF60[1] * C_T / EPI_CONF_CASES)
implied_ifr = implied_deaths_er / IMPERIAL_INF_AT_ANCHOR
print("\nimplied corrected totals (context only -- the CSV reports RATES and FACTORS):")
print("  cases  %.0f / %.3f = %.0f   (90%% %.0f - %.0f)"
      % (C_T, qC[iM], implied_cases, implied_cases_lo, implied_cases_hi))
print("  deaths (%.0f / %.4f) / %.3f = %.0f   [on the series anchor alone %.0f]"
      % (D_T, qH[iM], qD[iM], implied_deaths_er, implied_deaths_ser))
print("  implied true CFR among symptomatic cases = %.4f (pooled BDBV benchmark 0.258-0.402)"
      % implied_cfr)
print("  cross-check vs the live external anchors, scaled to this anchor:")
print("    epiforecasts 60%% CrI on infections %.0f - %.0f  -> implied corrected cases %.0f"
      " sits %s" % (EPI_INF_AT_ANCHOR[0], EPI_INF_AT_ANCHOR[1], implied_cases,
                    "INSIDE" if EPI_INF_AT_ANCHOR[0] <= implied_cases <= EPI_INF_AT_ANCHOR[1]
                    else "OUTSIDE"))
print("    Imperial/INRB %.0f%% detection -> %.0f infections (single fit %.0f%% -> %.0f);"
      " symptomatic cases must sit BELOW that: %.0f -> %s"
      % (100 * IMPERIAL_DEC_PATCH[0], IMPERIAL_INF_AT_ANCHOR,
         100 * IMPERIAL_DEC_SINGLE[0], IMPERIAL_INF_AT_ANCHOR_SINGLE, implied_cases,
         "OK" if implied_cases < IMPERIAL_INF_AT_ANCHOR_SINGLE else "TENSION"))
print("    implied infection fatality ratio = %.0f / %.0f = %.4f, which must sit AT OR BELOW"
      " c_true = %.3f -> %s  (implied symptomatic fraction of infections %.3f)"
      % (implied_deaths_er, IMPERIAL_INF_AT_ANCHOR, implied_ifr, CT_MED,
         "OK" if implied_ifr <= CT_MED else "VIOLATION", implied_ifr / CT_MED))
assert implied_ifr <= CT_MED, "the implied IFR must not exceed the symptomatic CFR"
assert implied_cases < IMPERIAL_INF_AT_ANCHOR_SINGLE, \
    "implied corrected symptomatic cases must sit below the implied infection total"

# --- deterministic single-parameter sweeps (printed, not published) -------------------------
print("\ndeterministic single-parameter sweeps (case factor / death factor):")
for nm, key, vals in (("c_true", "CT", [CT_LO, 0.314, 0.328, CT_MED, 0.46, CT_HI]),
                      ("rho_out", "O", [O_LO, MONGBWALU_RECORD_REVIEW,
                                        BUNIA_SCALED_NATIONAL, O_MED, POOL3R_NEW,
                                        WHO_SDB_W46[0] / WHO_SDB_W46[1], O_HI]),
                      ("resid", "R", [R_LO, 0.85, R_MED, R_PREV, R_HI]),
                      ("f", "F", [F_LO, F_MED, 0.70, F_HI]),
                      ("harm_D", "HM", [HARM_RATIO_IF_REAL, HM_LO, HM_MED, HM_HI])):
    out = []
    for v in vals:
        rc, rd = det(**{key: v})
        out.append("%.3f:x%.2f/x%.2f" % (v, 1 / rc, 1 / rd))
    print("  %-8s %s" % (nm, "  ".join(out)))

# =========================================================================================
# STEP 4 -- WRITE THE CSV.  Three quantities, ONE distribution, exact monotone transforms.
# =========================================================================================
def rows_for(metric, q):
    """q = the 19 ascending posterior quantiles of the REPORTING RATE for this metric."""
    rr = [round(v, 3) for v in q]
    for v in rr:
        assert 0.0 < v <= 1.0, "reporting_rate must lie in (0,1]"
    # both transforms are DECREASING, so the quantile order reverses: column i of the
    # transformed row is built from column (18 - i) of the reporting-rate row.
    ur = [round(1.0 - rr[18 - i], 3) for i in range(19)]
    uf = [round(1.0 / rr[18 - i], 2) for i in range(19)]
    out = []
    for qty, vals, nd in (("reporting_rate", rr, 3), ("underreporting_rate", ur, 3),
                          ("underreporting_factor", uf, 2)):
        for a, b in zip(vals, vals[1:]):
            assert a <= b + 1e-12, "quantiles must be ascending in " + qty
        out.append([FORECAST_DATE, ANCHOR, COUNTRY, metric, qty]
                   + ["%.*f" % (nd, v) for v in vals])
    return out


body = rows_for("cases", qC) + rows_for("deaths", qD)
os.makedirs(os.path.dirname(CSV_OUT), exist_ok=True)
with open(CSV_OUT, "w", newline="") as fh:
    wtr = csv.writer(fh)
    wtr.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity"] + HDR_TAIL)
    for r in body:
        wtr.writerow(r)
assert len(body) == 6, "exactly six rows"
print("\nwrote %s (%d rows)" % (CSV_OUT, len(body)))
for r in body:
    print("  %-6s %-22s median %s   90%% [%s, %s]" % (r[3], r[4], r[14], r[5], r[23]))

with open(CFR_JSON, "w") as fh:
    json.dump({"anchor_date": ANCHOR, "C_T": C_T, "D_T": D_T, "crude_cfr": crude,
               "delay_table": table, "cfr_adj_median": CFR_ADJ_MED,
               "cfr_adj_lo": CFR_ADJ_LO, "cfr_adj_hi": CFR_ADJ_HI}, fh, indent=1)

diag = {
    "forecast_date": FORECAST_DATE, "cutoff": CUTOFF, "country": COUNTRY,
    "anchor_date": ANCHOR, "runtime_frame_anchor": CONTRACT_ANCHOR,
    "anchor_cases": C_T, "anchor_deaths": D_T, "crude_cfr": crude,
    "cfr_adj_series_median": CFR_ADJ_MED, "cfr_adj_90": [CFR_ADJ_LO, CFR_ADJ_HI],
    "cfr_adj_ever_reported_median": CFR_ADJ_MED / HM_MED,
    "community_share_window_6_12Dec": WIN_SHARE,
    "community_equivalent_increment_series_basis": COM_EQUIV_INC,
    "cumulative_community_equivalent_share_g": g_cum,
    "g_external_corroboration": {
        "north_kivu_25Nov": NK_OUTSIDE_SHARE,
        "africa_cdc_5Nov_floor": AFRICACDC_OUTSIDE_SHARE_5NOV,
        "who_dg_9Dec": WHO_DG_OUTSIDE_SHARE_9DEC,
        "who_member_state_deck_11Dec": WHO_DECK_COMMUNITY_DEATH_SHARE,
        "mandima_14Dec": MANDIMA_COMMUNITY_DEATHS[0] / MANDIMA_COMMUNITY_DEATHS[1],
        "north_kivu_alert_origin": NK_ALERT_ORIGIN},
    "death_narration_gap_units": death_gap, "case_narration_gap_units": case_gap,
    "narration_test_national_swabs": nat_swabs,
    "narration_test_failing_days": FAIL_DAYS,
    "province_screen_under_narrating_days": SCR,
    "harmonisation_block_deaths": HARM_BLOCK,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
    "ituri_cumulative_deaths_at_anchor": ITURI_CUM_D_ANCHOR,
    "official_series_reproductions": {
        "who_member_state_deck_11Dec": {"asof": WHO_DECK_ASOF, "national": WHO_DECK_NAT},
        "ecdc_10Dec": {"asof": ECDC_ASOF, "national": ECDC_NAT, "ituri_deaths": ECDC_ITURI_D}},
    "ituri_swab_per_alert": it_s / it_a,
    "ituri_safeburial_per_alert": it_bu / it_al,
    "north_kivu_swab_per_alert_as_processed": nk_s / nk_a,
    "north_kivu_swab_per_alert_new_only": nk_s_n / nk_a_n,
    "north_kivu_safeburial_per_alert_as_processed": nk_bu / nk_al,
    "north_kivu_safeburial_per_alert_new_only": nk_bu / nk_al_new,
    "north_kivu_postponed_alerts": NK_POSTPONED,
    "ituri_plus_nk_safeburial_per_alert_new_only": (it_bu + nk_bu) / (it_al + nk_al_new),
    "haut_uele_swab_per_alert": hu_s / hu_a,
    "tshopo_swab_per_alert": ts_s / ts_a,
    "bas_uele_swab_per_alert": bu_s / bu_a,
    "pooled_swab_per_alert_full_as_processed": POOL3_FULL_PROC,
    "pooled_swab_per_alert_full_new_only": POOL3_FULL_NEW,
    "pooled_swab_per_alert_screen_as_processed": POOL3R_PROC,
    "pooled_swab_per_alert_screen_new_only": POOL3R_NEW,
    "pooled_swab_per_alert_incl_haut_uele_new_only": POOL4_NEW,
    "pooled_prev_window_full": POOL_PREVW_FULL,
    "pooled_prev_window_screen_consistent": POOL_PREVW_R2,
    "who_national_burial_completion_wk46_carried": WHO_SDB_W46[0] / WHO_SDB_W46[1],
    "who_burial_completion_updated_this_round": WHO_SDB_UPDATED_THIS_ROUND,
    "who_deck_sdb_share_of_deaths": WHO_DECK_SDB_OF_DEATHS,
    "zone_service_gap": {"ituri_zones_cut_off": ITURI_ZONES_CUT_OFF,
                         "ituri_zones_affected": ITURI_ZONES_AFFECTED,
                         "nizi_facilities_open_of_total": [NIZI_FACILITIES_OPEN,
                                                           NIZI_FACILITIES_TOTAL],
                         "contacts_unmonitored": CONTACTS_UNMONITORED_CUT_OFF_ZONES,
                         "zone_gap_parameter": ZONE_GAP_NOW},
    "reuters_excess_mortality": {
        "bunia_official": REUTERS_BUNIA_OFFICIAL, "bunia_excess": REUTERS_BUNIA_EXCESS,
        "bunia_implied_local_rho_D_upper_bound": BUNIA_IMPLIED_RHO_D,
        "bunia_trajectory_official_over_excess": {
            k: v[1] / v[0] for k, v in REUTERS_BUNIA_TRAJECTORY.items()},
        "imperial_regional_ratio": IMPERIAL_REGIONAL_RATIO,
        "bunia_scaled_national": BUNIA_SCALED_NATIONAL,
        "mongbwalu_largest_cemetery_only": MONGBWALU_LARGEST_ONLY,
        "mongbwalu_record_review": MONGBWALU_RECORD_REVIEW,
        "url": "https://www.timeslive.co.za/news/africa/2026-11-23-fields-of-graves-hidden-"
               "deaths-reveal-scale-of-drcs-ebola-disaster/"},
    "samples_per_confirmed_case_ituri_nk": SPC_NOW,
    "samples_per_confirmed_case_ituri_nk_prev": SPC_PREV,
    "pooled_positivity_ituri_nk": POS_NOW, "pooled_positivity_ituri_nk_prev": POS_PREV,
    "investigation_of_validated_alerts": INV_NOW,
    "investigation_of_validated_alerts_prev": INV_PREV,
    "investigation_days": INV_DAYS,
    "who_deck_alerts_investigated_21d": WHO_DECK_ALERTS_INVESTIGATED[0]
                                        / WHO_DECK_ALERTS_INVESTIGATED[1],
    "referral_of_investigated": REFER_NOW, "referral_prev": REFER_PREV,
    "referral_end_to_end_validated_to_isolated": REFER_END_TO_END,
    "insp_contact_followup_daily_rate_mean": follow_mean,
    "insp_contact_followup_pooled": follow_pooled,
    "insp_contact_followup_prev_rate_mean": FOLLOW_PREV_RATE_MEAN,
    "suspects_in_isolation_per_day": sum(ISOLATION) / len(ISOLATION),
    "rho_out_internal_consistency_inversion_cumulative": inv_cum,
    "rho_out_internal_consistency_inversion_window": inv_win,
    "rho_out_targets": {"A_swab_per_new_alert": O_TARGET_A,
                        "D_burials_per_new_alert": O_TARGET_D,
                        "E_zone_service_gap": O_TARGET_E,
                        "B_who_completion_hold": O_TARGET_B,
                        "weights": [RHO_OUT_W_A, RHO_OUT_W_D, RHO_OUT_W_E, RHO_OUT_W_B],
                        "weighted_target": O_TARGET, "damp": RHO_OUT_DAMP},
    "resid_legs": {"test": resid_test, "follow": resid_follow, "investigation": resid_inv,
                   "weights": [RESID_W_TEST, RESID_W_FOLLOW, RESID_W_INV],
                   "calibrated": resid_cal, "damp": RESID_DAMP,
                   "test_alpha": RESID_TEST_ALPHA, "inv_alpha": RESID_INV_ALPHA},
    "priors": {"f": [F_MED, F_LO, F_HI], "f_offset_on_g": F_OFFSET,
               "rho_etc": [E_MED, E_LO, E_HI], "rho_out": [O_MED, O_LO, O_HI],
               "resid": [R_MED, R_LO, R_HI], "harm_D": [HM_MED, HM_LO, HM_HI],
               "pre_D": [PD_MED, PD_LO, PD_HI], "pre_C": [PC_MED, PC_LO, PC_HI],
               "c_true": [CT_MED, CT_LO, CT_HI],
               "CFR_adj_series": [CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI],
               "external_case_factor": [EXT_C_MED, EXT_C_LO, EXT_C_HI],
               "external_case_temper": EXT_C_TEMPER,
               "external_case_live_mean": EXT_C_LIVE,
               "external_case_stale_mean": EXT_C_STALE,
               "external_case_live_weight": EXT_C_W_LIVE,
               "external_death_factor": [EXT_D_MED, EXT_D_LO, EXT_D_HI],
               "external_death_temper": EXT_D_TEMPER},
    "imperial_inrb_deck": {"published": "2026-12-11", "data_asof": IMPERIAL_ASOF,
                           "national_patch": list(IMPERIAL_DEC_PATCH),
                           "national_single": list(IMPERIAL_DEC_SINGLE),
                           "national_8Nov": list(IMPERIAL_NOV_NATIONAL),
                           "regions": IMPERIAL_REGIONS_DEC,
                           "adopted_factor_geometric_mean": IMPERIAL_FACTOR,
                           "url": "https://apps.who.int/gb/MSPI/pdf_files/2026/12/"
                                  "Item1_11-12.pdf"},
    "epiforecasts": {"cutoff": EPI_CUTOFF, "page_updated": "2026-12-08",
                     "unchanged_this_round": True,
                     "infections_60": list(EPI_INF60), "infections_90": list(EPI_INF90),
                     "confirmed_cases": EPI_CONF_CASES, "implied_case_factor": EPI_MULT},
    "ess": ess, "n_draws": N, "seed": SEED,
    "rho_C_quantiles": {str(q): v for q, v in zip(QS, qC)},
    "rho_D_quantiles": {str(q): v for q, v in zip(QS, qD)},
    "harm_D_posterior_median": qH[iM],
    "rho_C_median_unweighted": qC_unw[iM], "rho_D_median_unweighted": qD_unw[iM],
    "deterministic_rho_C": det_rc, "deterministic_rho_D": det_rd,
    "implied_true_cases_median": implied_cases,
    "implied_true_cases_90": [implied_cases_lo, implied_cases_hi],
    "implied_true_deaths_median_ever_reported_base": implied_deaths_er,
    "implied_true_deaths_median_series_base": implied_deaths_ser,
    "implied_true_cfr": implied_cfr,
    "implied_infection_fatality_ratio_vs_imperial": implied_ifr,
    "epiforecasts_60CrI_infections_scaled_to_anchor": list(EPI_INF_AT_ANCHOR),
    "imperial_infections_scaled_to_anchor": IMPERIAL_INF_AT_ANCHOR,
}
with open(DIAG_JSON, "w") as fh:
    json.dump(diag, fh, indent=1)
print("wrote %s and %s" % (CFR_JSON, DIAG_JSON))
