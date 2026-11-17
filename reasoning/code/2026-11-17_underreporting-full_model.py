#!/usr/bin/env python3
# =========================================================================================
# UNDERREPORTING (ASCERTAINMENT) NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-11-17 ; information cutoff 2026-11-17T00:00Z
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
# METHOD (unchanged in structure from the 2026-11-03 / 2026-11-10 rounds)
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
# SAFETY BOUNDARY: population-level surveillance and epidemiology only.  Sample counts, test
# positivity and swab-per-alert ratios are used ONLY as aggregate surveillance-coverage
# indicators.  No laboratory, diagnostic, clinical-management or other protocol-like
# operational detail is used anywhere in this script.  (A bioRxiv assay-development preprint
# of 12 Nov 2026 appears in data/web_research/flexible_summary.json; it is operational
# laboratory methodology and was deliberately NOT opened, summarised or used.)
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
CFR_JSON = os.path.join(CODE, "2026-11-17_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-11-17_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-11-17_full.csv")

FORECAST_DATE = "2026-11-17"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-11-17T00:00Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261117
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
# runtime contract says the series extends to 2026-11-14 and the file is allowed to overrule.
cutoff_date = d(CUTOFF[:10])
cand = [x for x in rows if d(x[0]) <= cutoff_date]
ANCHOR = cand[-1][0]
CONTRACT_ANCHOR = "2026-11-14"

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
# day: the numbering runs N.171 for 1 Nov straight to N.173 for 3 Nov).  It is now two weeks
# behind the anchor and is handled by interpolating the cumulative case curve onto a daily
# grid before differencing, so the two-day 3 Nov block is spread over 2 and 3 Nov.
# THIS round's window (8-14 Nov) has NO gap: all seven reporting days are narrated.
SERIES_DATES = set(x[0] for x in use)
assert "2026-11-02" not in SERIES_DATES, "the 2026-11-02 gap is expected and handled"
GAP_DATE = "2026-11-02"
for _dd in ["2026-11-08", "2026-11-09", "2026-11-10", "2026-11-11", "2026-11-12",
            "2026-11-13", "2026-11-14"]:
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
print("C_T=%.0f confirmed cases   D_T=%.0f confirmed deaths   crude CFR=%.4f"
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
# INSP SitReps N.178 (8 Nov) .. N.184 (14 Nov) as narrated in
# data/spread-summaries/spread_summary.json row 0 (national record).  Unlike the previous two
# windows there is NO unnarrated reporting day: all seven days carry both the new-case count
# and the community / treatment-centre death split.
SPLIT = {"2026-11-08": (22, 9), "2026-11-09": (19, 14), "2026-11-10": (30, 16),
         "2026-11-11": (28, 10), "2026-11-12": (19, 15), "2026-11-13": (14, 13),
         "2026-11-14": (14, 22)}
CASE_NEW = {"2026-11-08": 70, "2026-11-09": 52, "2026-11-10": 72, "2026-11-11": 83,
            "2026-11-12": 57, "2026-11-13": 62, "2026-11-14": 60}
by = {x[0]: x for x in use}
WIN_START = "2026-11-07"
WIN_START_D = float(by[WIN_START][2])
WIN_START_C = float(by[WIN_START][1])

prevd = WIN_START
for k in sorted(SPLIT):
    assert by[k][2] - by[prevd][2] == sum(SPLIT[k]), "death split must close daily at " + k
    assert by[k][1] - by[prevd][1] == CASE_NEW[k], "case narration must close daily at " + k
    prevd = k
com_win = sum(SPLIT[k][0] for k in SPLIT)
cte_win = sum(SPLIT[k][1] for k in SPLIT)
tot_win = com_win + cte_win
death_gap = int(abs(tot_win - (D_T - WIN_START_D)))
case_gap = int(abs(sum(CASE_NEW.values()) - (C_T - WIN_START_C)))
print("\nanchor-window closure (8-14 Nov) of the daily community / intra-CTE death split:")
print("  community %d + intra-CTE %d = %d against the series increment %.0f (gap %d);"
      " narrated new confirmed cases %d against the series increment %.0f (gap %d)"
      % (com_win, cte_win, tot_win, D_T - WIN_START_D, death_gap,
         sum(CASE_NEW.values()), C_T - WIN_START_C, case_gap))
assert death_gap == 0 and case_gap == 0, "window must close exactly on both metrics"

WIN_SHARE = com_win / tot_win                 # incident community share, all seven days
# Cumulative community-equivalent share g, carried forward from the 2026-11-10 run's
# g = 0.6156591155982476 at 5,323 deaths
# (reasoning/code/2026-11-10_underreporting-full_diagnostics.json).
G_PREV_SHARE, G_PREV_D = 0.6156591155982476, 5323.0
g_cum = (G_PREV_SHARE * G_PREV_D + com_win) / D_T
WIN_SHARE_HIST = [0.760, 0.683, 0.617, 0.629, 0.704, 0.644, 0.647, 0.600, 0.668, 0.643]
print("anchor-window (8-14 Nov) incident community share of confirmed deaths: %d/%d = %.4f"
      "  (previous ten windows %s; mean %.3f)"
      % (com_win, tot_win, WIN_SHARE, WIN_SHARE_HIST,
         sum(WIN_SHARE_HIST) / len(WIN_SHARE_HIST)))
print("cumulative community-equivalent share g = %.4f at %.0f deaths  (0.6157 at 5,323)"
      % (g_cum, D_T))

# --- THE 29 OCTOBER ITURI DATA HARMONISATION: STILL OUT OF THE COUNT, NOW 14 DAYS ----------
# SitRep N.169 (reporting day 30 Oct) raised Ituri's cumulative deaths 3,436 -> 3,750
# (highlights; 3,769 in the provincial table) after a harmonisation covering 97% of the
# province's health zones, taking the nation to 5,372 (CFR 51.6%).  N.170 (31 Oct) reverted.
# Last round verified seven consecutive reporting days of reversion at the ITURI level.  This
# round the reversion is verified at the NATIONAL level for a further seven days: every daily
# series increment 8-14 Nov equals the narrated national daily deaths (asserted above), so the
# +314 block is in none of them.  ECDC's public event page for data as of 8 Nov 2026 carries
# Ituri 7,614 cases / 3,594 deaths -- the pre-harmonisation trajectory, not 3,750+.
ITURI_DAILY_D = {"2026-11-08": 15 + 4, "2026-11-09": 10 + 5, "2026-11-10": 20 + 7,
                 "2026-11-11": 9 + 3, "2026-11-12": 5 + 12, "2026-11-13": 7 + 6,
                 "2026-11-14": 6 + 12}
ITURI_CUM_D_7NOV = 3594.0
ITURI_CUM_D_ANCHOR = ITURI_CUM_D_7NOV + sum(ITURI_DAILY_D.values())
for k in SPLIT:
    assert ITURI_DAILY_D[k] <= sum(SPLIT[k]), "Ituri daily deaths cannot exceed national"
HARM_ITURI_PRE, HARM_ITURI_POST = 3436.0, 3750.0
HARM_BLOCK = HARM_ITURI_POST - HARM_ITURI_PRE
EVER_D_IF_REAL = D_T + HARM_BLOCK
HARM_RATIO_IF_REAL = D_T / EVER_D_IF_REAL
print("\n29 Oct Ituri harmonisation block = %.0f deaths.  Ituri's cumulative deaths run"
      " %.0f (7 Nov) + %d narrated over 8-14 Nov = %.0f at the anchor"
      % (HARM_BLOCK, ITURI_CUM_D_7NOV, sum(ITURI_DAILY_D.values()), ITURI_CUM_D_ANCHOR))
print("  the block has now been out of the official count for 14 consecutive reporting days")
print("  if the block is nonetheless real, ever-reported deaths at the anchor = %.0f and the"
      " series carries %.4f of them" % (EVER_D_IF_REAL, HARM_RATIO_IF_REAL))

# --- direct swab-per-death-alert measurements in the anchor window (all in-repo) ------------
# INSP daily safe-burial reporting, data/npi-summaries/npi_summary.json (Ituri idx 4;
# North Kivu idx 70; Haut-Uele idx 119; Tshopo idx 112; Bas-Uele idx 182).
#
# ITURI.  The published completion percentage and the published raw alert count disagree on
# 13 and 14 Nov (13 Nov: "13 alerts received and 16 carried over" against 67 burials at 59%;
# 14 Nov: "73 alerts including carry-overs" against 55 burials at 59%).  The denominator is
# therefore DERIVED from INSP's own completion percentage, which reproduces the raw alert
# count within one on each of the five internally consistent days (asserted below).
ITURI_BURIALS = {"2026-11-08": 64, "2026-11-09": 82, "2026-11-10": 75, "2026-11-11": 61,
                 "2026-11-12": 41, "2026-11-13": 67, "2026-11-14": 55}
ITURI_PCT = {"2026-11-08": 0.83, "2026-11-09": 0.66, "2026-11-10": 0.74,
             "2026-11-11": 0.77, "2026-11-12": 0.63, "2026-11-13": 0.59,
             "2026-11-14": 0.59}
ITURI_ALERTS_RAW = {"2026-11-08": 77, "2026-11-09": 125, "2026-11-10": 102,
                    "2026-11-11": 79, "2026-11-12": 65}          # self-consistent days only
ITURI_SWABS = {"2026-11-08": 59, "2026-11-09": 78, "2026-11-10": 16, "2026-11-11": 58,
               "2026-11-12": 38, "2026-11-13": 23, "2026-11-14": 44}
ITURI_BODIES_REACHED = {"2026-11-08": 68, "2026-11-09": 108}     # published on two days
ITURI_ALERTS = {k: round(ITURI_BURIALS[k] / ITURI_PCT[k]) for k in ITURI_BURIALS}
for k, v in ITURI_ALERTS_RAW.items():
    assert abs(ITURI_ALERTS[k] - v) <= 1, ("derived alert denominator must match the raw "
                                           "published count within 1 at " + k)
# Days whose narrated swab count is implausibly low against the same day's burial count and
# may be a narration gap rather than a measured collapse (Ituri 10 and 13 Nov: 16 swabs for
# 75 burials, 23 swabs for 67 burials; North Kivu 9 and 11 Nov: 4 swabs for 71 burials,
# 7 swabs for 72 bodies taken care of).  Both the FULL and the ROBUST pooled ratios are
# computed and both are reported; the prior median is placed between them.
ITURI_DROP = ["2026-11-10", "2026-11-13"]
NK_SWAB_ALERT = {"2026-11-09": (4, 79), "2026-11-11": (7, 84), "2026-11-13": (49, 68),
                 "2026-11-14": (50, 59)}
# 10 and 12 Nov publish burials and swabs but no alert count: burials are used as a PROXY
# denominator, which understates alerts and therefore biases this ratio UP (conservative).
NK_SWAB_PROXY = {"2026-11-10": (67, 77), "2026-11-12": (57, 64)}
NK_DROP = ["2026-11-09", "2026-11-11"]
HU_SWAB = {"2026-11-08": (8, 8), "2026-11-09": (13, 14), "2026-11-11": (2, 6),
           "2026-11-12": (4, 7), "2026-11-13": (4, 7), "2026-11-14": (2, 3)}
TSHOPO_SWAB = {"2026-11-08": (1, 14), "2026-11-09": (0, 10), "2026-11-11": (0, 7),
               "2026-11-12": (0, 1), "2026-11-13": (0, 5), "2026-11-14": (0, 5)}

it_s = sum(ITURI_SWABS.values())
it_a = sum(ITURI_ALERTS.values())
it_b = sum(ITURI_BURIALS.values())
it_s_r = sum(v for k, v in ITURI_SWABS.items() if k not in ITURI_DROP)
it_a_r = sum(v for k, v in ITURI_ALERTS.items() if k not in ITURI_DROP)
it_b_r = sum(v for k, v in ITURI_BURIALS.items() if k not in ITURI_DROP)
it_bs = sum(ITURI_SWABS[k] for k in ITURI_BODIES_REACHED)
it_bd = sum(ITURI_BODIES_REACHED.values())
nk_all = dict(NK_SWAB_ALERT)
nk_all.update(NK_SWAB_PROXY)
nk_s = sum(v[0] for v in nk_all.values())
nk_a = sum(v[1] for v in nk_all.values())
nk_s_r = sum(v[0] for k, v in nk_all.items() if k not in NK_DROP)
nk_a_r = sum(v[1] for k, v in nk_all.items() if k not in NK_DROP)
hu_s = sum(v[0] for v in HU_SWAB.values())
hu_a = sum(v[1] for v in HU_SWAB.values())
ts_s = sum(v[0] for v in TSHOPO_SWAB.values())
ts_a = sum(v[1] for v in TSHOPO_SWAB.values())
POOL4_S, POOL4_A = it_s + nk_s + hu_s + ts_s, it_a + nk_a + hu_a + ts_a
POOL4R_S, POOL4R_A = it_s_r + nk_s_r + hu_s + ts_s, it_a_r + nk_a_r + hu_a + ts_a
POOL4 = POOL4_S / POOL4_A
POOL4R = POOL4R_S / POOL4R_A
POOL4_PREV = 0.6889226100151745          # 1-5 Nov, four provinces, same convention

# WHO external situation report 25, data to 7 Nov 2026: national safe-burial COMPLETION.
WHO_SDB_WEEK = (1155.0, 1359.0)          # 30 Oct - 5 Nov
WHO_SDB_PREV = (1062.0, 1140.0)          # 23 - 29 Oct
WHO_SDB_PREV2 = (1060.0, 1216.0)         # 26 Oct - 1 Nov (external situation report 24)
WHO_SDB_PROV = {"Ituri": (625.0, 679.0), "North Kivu": (460.0, 566.0),
                "Tshopo": (42.0, 76.0), "Haut-Uele": (27.0, 31.0), "Bas-Uele": (1.0, 7.0)}
print("\nIturi swab/alert 8-14 Nov        : %d/%d = %.4f  (1-5 Nov 0.6526; 25-31 Oct 0.6334)"
      % (it_s, it_a, it_s / it_a))
print("Ituri swab/alert, robust          : %d/%d = %.4f  (drops %s, whose narrated swab"
      " counts are implausibly low against their own burial counts)"
      % (it_s_r, it_a_r, it_s_r / it_a_r, ITURI_DROP))
print("Ituri swab/BODY REACHED (8-9 Nov) : %d/%d = %.4f  (5 Nov 0.8929; 30-31 Oct 0.7823)"
      % (it_bs, it_bd, it_bs / it_bd))
print("Ituri safe-burial/alert           : %d/%d = %.4f  (1-5 Nov 0.6684; 25-31 Oct 0.6701)"
      % (it_b, it_a, it_b / it_a))
print("Ituri swab/BURIAL CARRIED OUT     : %d/%d = %.4f  (robust %d/%d = %.4f; 1-5 Nov 0.976)"
      % (it_s, it_b, it_s / it_b, it_s_r, it_b_r, it_s_r / it_b_r))
print("North Kivu swab/alert             : %d/%d = %.4f  (robust %d/%d = %.4f; 1-4 Nov 0.7589)"
      % (nk_s, nk_a, nk_s / nk_a, nk_s_r, nk_a_r, nk_s_r / nk_a_r))
print("Haut-Uele swab/alert              : %d/%d = %.4f  (1-5 Nov 0.6875; 25-31 Oct 0.9200)"
      % (hu_s, hu_a, hu_s / hu_a))
print("Tshopo swab/alert                 : %d/%d = %.4f  (1-5 Nov 0.3000; 25-29 Oct 0.0811)"
      % (ts_s, ts_a, ts_s / ts_a))
print("FOUR-PROVINCE POOLED swab/alert   : %d/%d = %.4f   ROBUST %d/%d = %.4f"
      "   (1-5 Nov %.4f)" % (POOL4_S, POOL4_A, POOL4, POOL4R_S, POOL4R_A, POOL4R,
                             POOL4_PREV))
print("WHO national safe-burial COMPLETION 30 Oct-5 Nov: %.0f/%.0f = %.4f  (23-29 Oct %.4f;"
      " 26 Oct-1 Nov %.4f); refusals 75 -> 113"
      % (WHO_SDB_WEEK[0], WHO_SDB_WEEK[1], WHO_SDB_WEEK[0] / WHO_SDB_WEEK[1],
         WHO_SDB_PREV[0] / WHO_SDB_PREV[1], WHO_SDB_PREV2[0] / WHO_SDB_PREV2[1]))
for p_, (a_, b_) in WHO_SDB_PROV.items():
    print("   WHO burial completion 30 Oct-5 Nov, %-11s %.0f/%.0f = %.3f" % (p_, a_, b_, a_ / b_))

# --- national surveillance-throughput indicators of the window (context only, in-repo) ------
SAMPLES = [614, 557, 603, 647, 602, 485, 634]         # 8-14 Nov
POSITIVES = [70, 52, 72, 83, 57, 62, 60]
ALERTS = [4157, 4429, 2390, 4384, 4108]               # 10-14 Nov (8-9 Nov not published)
DEATH_ALERTS = [150, 162, 76, 167, 128]
VALIDATED = [563, 525, 349, 612, 394]
INVESTIGATED = [562, 522, 349, 612, 394]
TRANSFERRED_ALL = [196, 256, 306, 267, 210, 277, 172]   # 8-14 Nov
INVESTIGATED_ALL = [439, 503, 562, 522, 349, 612, 394]
FOLLOWUP_PCT = [79.2, 79.7, 85.5, 80.9, 82.6, 83.8, 83.1]
ISOLATION = [966, 651, 981, 1676, 1538, 1055, 1681]     # series column, 8-14 Nov
SAMPLES_PREV, POS_PREV = 460.7, 0.137
ALERTS_PREV, VALID_PREV = 3983.0, 482.0
INVEST_PREV, REFER_PREV, FOLLOW_PREV = 0.993, 0.608, 83.3
DEATH_ALERTS_PREV = 172.0
WHO_FOLLOW, WHO_FOLLOW_PREV = 80.6, 85.3                # WHO weekly, 1-7 Nov vs 26 Oct-1 Nov
WHO_ISO24, WHO_ISO24_PREV = 51.0, 53.1
print("\nnational samples/day %.1f (1-7 Nov %.1f, %+.1f%%); pooled positivity %.1f%% "
      "(1-7 Nov %.1f%%) -> a MUCH wider net at a LOWER yield"
      % (sum(SAMPLES) / len(SAMPLES), SAMPLES_PREV,
         100 * (sum(SAMPLES) / len(SAMPLES) / SAMPLES_PREV - 1),
         100 * sum(POSITIVES) / sum(SAMPLES), 100 * POS_PREV))
print("alerts/day %.0f over the five published days (1-7 Nov %.0f on full weekdays);"
      " validated suspects/day %.0f (1-7 Nov %.0f)"
      % (sum(ALERTS) / len(ALERTS), ALERTS_PREV, sum(VALIDATED) / len(VALIDATED), VALID_PREV))
print("DEATH alerts/day %.1f (1-7 Nov %.0f, %+.1f%%) against %.1f confirmed deaths/day"
      % (sum(DEATH_ALERTS) / len(DEATH_ALERTS), DEATH_ALERTS_PREV,
         100 * (sum(DEATH_ALERTS) / len(DEATH_ALERTS) / DEATH_ALERTS_PREV - 1),
         tot_win / 7.0))
print("investigation of validated suspects %.1f%% (1-7 Nov %.1f%%), only %d left"
      " uninvestigated over five days"
      % (100 * sum(INVESTIGATED) / sum(VALIDATED), 100 * INVEST_PREV,
         sum(VALIDATED) - sum(INVESTIGATED)))
print("referral of investigated suspects %.1f%% (1-7 Nov %.1f%%) -- the window's clearest"
      " deterioration; WHO 24-h isolation %.1f%% against %.1f%%"
      % (100 * sum(TRANSFERRED_ALL) / sum(INVESTIGATED_ALL), 100 * REFER_PREV,
         WHO_ISO24, WHO_ISO24_PREV))
print("contact follow-up %.1f%% mean of published daily rates (1-7 Nov %.1f%%) on a denominator"
      " that moved 38,453 -> 33,900 -> 36,863 -> 38,645 -> 36,990 -> 33,828 -> 25,864, so the"
      " daily rates are NOT comparable with one another; WHO weekly %.1f%% against %.1f%%"
      % (sum(FOLLOWUP_PCT) / len(FOLLOWUP_PCT), FOLLOW_PREV, WHO_FOLLOW, WHO_FOLLOW_PREV))
print("suspected cases in isolation (series) %.0f/day against 1,015 over 1-7 Nov (volatile:"
      " %s)" % (sum(ISOLATION) / len(ISOLATION), ISOLATION))

# =========================================================================================
# STEP 2 -- PRIORS.  Each is a named judgment call; the evidence is in the comment above it.
# =========================================================================================
# -----------------------------------------------------------------------------------------
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   OBSERVED cumulative community-equivalent share at this anchor g = 0.6148 (computed above).
#   Incident share 146/245 = 59.6% for 8-14 Nov -- the LOWEST of the eleven windows, but only
#   just below the 60.0% of 19-24 Oct, and the eleven-window mean is 0.649.  The series keeps
#   oscillating about a flat level, which is why this model does not chase the weekly number.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (the missed
#   deaths are disproportionately the outside ones), so the median sits ABOVE g by a HELD
#   offset of +0.048.  The counterweight that fixes the offset is unchanged in kind: a death of
#   a KNOWN patient cared for outside a standards-compliant structure is labelled a community
#   death but is COUNTED, not missed -- and North Kivu's 14 Nov burial breakdown (53 burials:
#   nine in the community, 42 in health-care establishments, two in treatment/transit centres)
#   shows how large that middle category is, as do the 183-252 North Kivu patients a day
#   "managed in health-care establishments that are not Ebola treatment or transit centres".
#   NOTE a direction-of-causation caveat recorded in the reasoning file: when rho_out falls, g
#   falls too for an UNCHANGED true f, so deriving f from g is mildly pro-cyclical.  The move
#   this round is -0.001, far too small to matter, so the rule is kept rather than changed
#   mid-stream.
#   Pushing f UP this round: three confirmed cases went unaccounted for after fleeing burned
#   treatment centres and health facilities in Beni territory and surveillance teams could not
#   trace the lost contacts (Africa CDC briefing, Xinhua, 13 Nov 2026); community resistance
#   persists at Mambasa and Bafwasende (Radio Okapi, 12 Nov) and in the PK 47 / PK 51 mining
#   areas with vandalism against health facilities at Niania (Radio Okapi, 16 Nov); the
#   response's incident manager links weak infection prevention and control in heavily used
#   PRIVATE facilities to high rates of community deaths (Actualite.cd, 13-14 Nov); and barely
#   half of investigated suspects reached a centre on every day of the window.
#   External cross-check at the anchor: Al Jazeera (15 Nov 2026) reports "over 65 percent of
#   deaths occurring in the community outside health centres", ABOVE both g and the window's
#   incident share, which is consistent with the sign of the offset.
#   The offset is a parameter: F_MED is DERIVED as g + F_OFFSET, not typed in.
F_OFFSET = 0.048
F_MED = round(g_cum + F_OFFSET, 3)
F_LO, F_HI = 0.577, 0.750
f = prior_p(F_MED, F_LO, F_HI, N)

# -----------------------------------------------------------------------------------------
# rho_etc : capture of deaths INSIDE the treatment / transit network.
#   Deaths there are counted patient by patient and reconciled daily, and this window the
#   narrated community / intra-CTE split closes EXACTLY against the series on EVERY ONE of the
#   seven reporting days, and so does the narrated new-case count -- the first gap-free,
#   fully-closing window in three rounds (asserted above).
#   Residual loss keeping the median below 1: the Kasenyi treatment centre (Ituri) was still
#   striking over non-payment on 9 and 12 Nov; Bas-Uele still has no centralised treatment
#   centre and isolates 23-33 suspects in ordinary health establishments; Nord-Ubangi still
#   improvises isolation at the Wapinda general referral hospital; Bafwasende's activities
#   remained suspended on 8-9 Nov.
#   NOTE the mechanism: over-saturation, non-compliant care and ABSCONDING raise f; they do NOT
#   lower rho_etc, because a death of a known, admitted patient is still counted.
#   Net: median and bounds HELD at 0.950 [0.888, 0.988] for the fourth round.
E_MED, E_LO, E_HI = 0.950, 0.888, 0.988
rho_etc = prior_p(E_MED, E_LO, E_HI, N)

# -----------------------------------------------------------------------------------------
# rho_out : capture of deaths OUTSIDE the network (death alert -> post-mortem swab -> confirmed)
#   THIS IS THE ROUND'S MAIN MOVE, and for the first time in four rounds the two independent
#   burial measurements point the SAME way.
#    (a) INSP four-province pooled swab/alert fell 0.689 -> 0.499 (FULL) or 0.673 (ROBUST,
#        dropping the four days whose narrated swab counts are implausibly low against their
#        own burial counts).  The honest reading is a bracket, not a point.
#    (b) Ituri swabs per BURIAL CARRIED OUT fell 0.976 -> 0.710 (full) / 0.914 (robust), while
#        burials per alert held flat (0.668 -> 0.681): the loss is specifically in SWABBING
#        bodies the teams did reach, not in reaching them.  Ituri's published failure rate rose
#        to 18-20% on 9, 13 and 14 Nov (12% on 12 Nov), attributed to refusals and to
#        intervention constraints.
#    (c) Ituri swabs per BODY REACHED, the denominator-stable measure, 0.778 over 8-9 Nov
#        against 0.893 on 5 Nov and 0.782 over 30-31 Oct -- i.e. flat around 0.78 once the
#        one-day high is set aside.
#    (d) TSHOPO COLLAPSED: 1 swab for 42 death alerts (0.024) against 0.300, with whole days of
#        total failure attributed to non-execution of the provincial decree and to community
#        and family resistance.  BAS-UELE performed no safe burial at all in the window and
#        INSP records on 13 and 14 Nov "a complete gap in safe and dignified burial teams",
#        "low reporting of community death alerts" and four community deaths reported but not
#        managed by the burial teams -- a direct statement about the NEVER-ALERTED stage.
#    (e) WHO's INDEPENDENT weekly national burial COMPLETION fell again, 93.2% (23-29 Oct) ->
#        87.2% (26 Oct-1 Nov) -> 85.0% (30 Oct-5 Nov), with refusals up 75 -> 113 and requests
#        up 19%; provincially Tshopo 96.8% -> 55.3%, North Kivu 81.3%, Bas-Uele 1 of 7.  LAST
#        ROUND this measure moved OPPOSITE to INSP's swab ratios, which is why rho_out moved
#        only +0.005; this round they agree.
#    (f) NATIONAL DEATH ALERTS NOTIFIED fell 172/day -> 137/day (-20%) while confirmed deaths
#        rose to 35/day -- fewer bodies entering the alert cascade at all.
#   AGAINST a larger cut: the robust pooled ratio is only -2.3% on last window; North Kivu's
#   robust ratio actually ROSE (0.759 -> 0.832) and Haut-Uele's rose (0.688 -> 0.733); and the
#   whole measured fall is carried by four narrated days whose internal arithmetic does not
#   close (13 Nov Ituri: 67 burials, 23 swabs and 23 failures leave 21 bodies unaccounted for).
#    (g) cumulative internal-consistency inversion rho_out/rho_etc = [g/(1-g)]*[(1-f)/f] is
#        printed below.  It has sat ~0.14 above the prior median for several rounds and is a
#        STANDING TENSION: the inversion assumes the two channels differ only in capture,
#        whereas the out-of-network pool also contains deaths of already-KNOWN confirmed
#        patients (counted without a post-mortem swab), which biases it upward.  Reported, not
#        adopted.  The INCIDENT-window version of the same inversion fell 0.870 -> 0.712.
#    (h) floor -- this outbreak's own retrospective record review (Mongbwalu): 57 of 102 true
#        deaths notified = 0.559.  External benchmark on the same measurement (Dalziel et al.
#        2018, burial-swab records): 0.27-0.68 early, >=0.83 by about six months.
#   Net: 0.635 -> 0.615 (-0.020), about the midpoint of the robust fall and a fifth of the full
#   fall, with the LOWER bound widened 0.450 -> 0.430 to carry the full-pooled reading (0.499,
#   which scales to about 0.46 on this prior's own calibration) together with a worse
#   never-alerted stage, and the upper bound trimmed 0.790 -> 0.785.
O_MED, O_LO, O_HI = 0.615, 0.430, 0.785
rho_out = prior_p(O_MED, O_LO, O_HI, N)

# -----------------------------------------------------------------------------------------
# resid : residual NATIONAL reporting loss -- everything the two-channel split does not already
#   capture (provinces or pillars not transmitting, suspects never tested, records never
#   consolidated into the national series).  It EXCLUDES the Ituri harmonisation block, which
#   harm_D carries separately, so the two are not double counted.
#   IMPROVING:
#     * TESTING THROUGHPUT ROSE SHARPLY: 591.7 samples/day against 460.7, +28.4%, at pooled
#       positivity 11.0% against 13.7%.  This is the most direct available indicator of the
#       "suspects never tested" component and it is the best reading of the outbreak so far.
#     * INVESTIGATION OF VALIDATED SUSPECTS IS ESSENTIALLY COMPLETE: 2,439 of 2,443 = 99.8%
#       over five days (99.3% last window), four suspects left uninvestigated.
#     * ALERT VERIFICATION 99.6-100% on every published day (92.3-99.9% last window).
#     * ALERT AND VALIDATED-SUSPECT VOLUME HELD: 3,894/day over five days (4,270 excluding the
#       truncated 12 Nov) against 3,983; 489 validated suspects/day against 482.
#     * THE HARMONISATION DISPUTE STAYED RESOLVED in favour of the series (see harm_D).
#   DETERIORATING:
#     * PROVINCIAL COVERAGE OF THE NATIONAL ALERT TABLE: six of the eight affected provinces on
#       11, 12 and 14 Nov, seven on 10 and 13 Nov; all of Haut-Uele's alert indicators carried
#       as "not available" on 11 Nov and as zero on 12 Nov although the province transmitted
#       contact data the same day; Nord-Ubangi's alert indicators carried as zero on 14 Nov
#       although it reported 154 contacts followed at 100%.
#     * NORD-UBANGI'S LABORATORY WAS NON-OPERATIONAL on 14 Nov, blocking 51 pending samples,
#       and NO sample at all could be taken in the province that day; Bas-Uele sent no sample
#       to the Isiro laboratory; 118 of North Kivu's 250 samples were still being processed.
#     * CONTACT FOLLOW-UP: WHO's independent weekly measure fell 85.3% -> 80.6% with daily
#       performance down to 69.8% on 7 Nov; INSP's daily rates average 82.1% but on a
#       denominator that moved 38,453 -> 25,864 across the window, Ituri's contacts under
#       follow-up falling 11,510 -> 5,298 (-54%) in a single day, so the published rates are
#       not comparable with each other.
#     * REFERRAL OF INVESTIGATED SUSPECTS FELL 60.8% -> 49.8% and WHO's 24-hour isolation
#       measure 53.1% -> 51.0%.  This is weighted lightly HERE because a validated suspect is
#       sampled whether or not a bed is found -- it is a transmission and an f signal rather
#       than a "never tested" signal -- but it is not weightless, because an un-isolated
#       suspect can abscond before a result is attached to a name.
#     * BAFWASENDE (Tshopo) remained suspended for insecurity on 8-9 Nov; the ADF killed at
#       least 44 civilians in Ituri on 14 Nov; attacks on burial teams are reported by Africa
#       CDC to be worsening gaps in contact listing and follow-up (Xinhua, 13 Nov).
#   Net: 0.910 -> 0.908, i.e. HELD to within a rounding step.  The single most direct
#   indicator improved markedly and the single most visible one deteriorated, and the lesson
#   written down two rounds ago -- a one-window throughput move is not an ascertainment trend
#   -- applies in both directions.  Bounds widen marginally to [0.810, 0.974].
R_MED, R_LO, R_HI = 0.908, 0.810, 0.974
resid = prior_p(R_MED, R_LO, R_HI, N)

# -----------------------------------------------------------------------------------------
# harm_D : COUNT HARMONISATION.  (series cumulative confirmed deaths at the anchor)
#          / (cumulative confirmed deaths EVER reported for events up to the anchor).
#   harm_D = 1.000 if the 314-death Ituri block of 29 Oct is spurious and nothing else is
#   unconsolidated; 5,568/5,882 = 0.947 if that block is wholly real.
#   The evidence has now run one way for a fortnight:
#     * FOURTEEN consecutive reporting days with the block out of the count.  Every national
#       daily increment of this window equals the narrated national daily deaths (asserted
#       above), and last round the same reconciliation was verified at the Ituri level for
#       31 Oct - 7 Nov.
#     * ECDC's public event page for data as of 8 Nov 2026 carries Ituri 7,614 cases / 3,594
#       deaths -- the pre-harmonisation trajectory.
#     * Outlook India (16 Nov 2026) reports 11,376 confirmed infections and 5,568 deaths as of
#       14 Nov, matching the series exactly, so the circulating external tallies have converged
#       on the un-harmonised series.
#     * the one precedent for a harmonisation that was REAL (22 Jul 2026, Ituri and North Kivu
#       databases integrated: cases 2,536 -> 2,905, deaths 1,033 -> 1,269) stuck immediately
#       and permanently in the repo series.
#   What keeps the median below 1.000:
#     * ECDC still states that the DRC's reported confirmed cases and deaths "are under
#       continuous review and harmonisation";
#     * Ituri's health-zone table of 12 Nov still carries 493 confirmed deaths "to be
#       allocated", unchanged since 16 Oct -- about 13% of the province's confirmed deaths
#       cannot be attributed to a health zone, which is what an unconsolidated reservoir looks
#       like even though those deaths ARE in the national count;
#     * no comparable reconciliation has ever been run for North Kivu, Haut-Uele, Tshopo or
#       Bas-Uele, where INSP itself records low reporting of community death alerts.
#   Net: 0.988 -> 0.992 [0.952, 0.9997].  The median now treats about one seventh of the Ituri
#   block (or an equivalent amount of unconsolidated data elsewhere) as real.
HM_MED, HM_LO, HM_HI = 0.992, 0.952, 0.9997
harm_D = prior_p(HM_MED, HM_LO, HM_HI, N)

# -----------------------------------------------------------------------------------------
# pre_D / pre_C : the PRE-DECLARATION block -- events before the 15 May 2026 declaration that
#   never entered any series.  The block is fixed in ABSOLUTE size, so its SHARE falls as the
#   cumulative grows; the medians below are DERIVED from the carried-forward absolute blocks,
#   not typed in.  Anchored by this outbreak's own retrospective record review (Mongbwalu:
#   45 community deaths for 1 Apr - 14 May never notified, against 4 confirmed deaths
#   nationally on 14 May) and bounded above by the peer-reviewed back-calculation (Verheyden &
#   Mudogo, Int J Infect Dis, 8 Oct 2026, doi 10.1016/j.ijid.2026.109170): ~20-38 circulating
#   cases at the 15 May declaration.  Nothing new enlarges the block this round.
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
#       ascertained, earliest-treated subgroup -- 397/63 (15.9%) on the data of 25 Oct.  Not
#       refreshed since.  A LOWER bound on the population CFR, carried by the 0.265 tail.
#     * Upper tail: epiforecasts' structural infection CFR, refreshed in the build of 16 Nov
#       2026 (data to 9 Nov), is 0.50-0.55 (30% CrI) and 0.41-0.63 (90%) -- marginally UP on
#       0.49-0.54 a week ago and still above the whole published BDBV benchmark range.  The IDM
#       preprint's IFR of 0.46 uses it as its latent-burden anchor, so the two are one piece of
#       evidence.  Admitted at the hi bound, not in the median.
#     * The epicentre's confirmed CFR keeps rising (Ituri about 47% and North Kivu 54.8% on
#       WHO's data of 7 Nov).  That is a SEVERITY-ENRICHMENT signal, not evidence about the
#       population CFR, so the upper bound is again not moved for it.
#   Care-seeking evidence from inside the outbreak continues to say the confirmed series is
#   severity-enriched: 49.8% of investigated suspects reached a centre over 8-14 Nov; four of
#   Ituri's 129 admissions on 12 Nov arrived in an advanced phase; none of the suspected cases
#   detected at Ituri's crossings was transferred on 13 and 14 Nov; Africa CDC restated on
#   15 Nov 2026 that 80% of new cases are detected outside health surveillance.
#   Net: median and both bounds HELD at 0.365 [0.265, 0.500] for the SIXTH round running.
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
#  (a) WHO Secretariat, second IHR (2005) Emergency Committee meeting report (published
#      28 Aug 2026; indicators to 12 Aug): "the true size of the epidemic is 3 to 4 times
#      larger than reflected by surveillance data".  94 days stale at this anchor.  A fresh
#      search at this cutoff returned no third Emergency Committee and no newer official
#      multiplier.
#  (b) Africa CDC, AP copy via ABC News, 2 Sep 2026: "the true number of cases may be three
#      times the recorded figure" -- 76 days stale.
#  (c) Africa CDC's Yap Boum, AP via The Canadian Press, 21 Aug 2026: 30-40% of cases detected,
#      a factor of 2.5-3.3 -- 88 days stale.
#  (d) epiforecasts BVDOutbreakSize joint Bayesian nowcast, RE-READ at this cutoff: build last
#      updated 16 Nov 2026 with data to 9 Nov 2026.  Cumulative INFECTIONS 30% CrI
#      19,915-23,745, 60% 18,079-26,500, 90% 15,800-32,172, against the 11,042 confirmed cases
#      of 9 Nov in the repo series, i.e. "roughly 1.4-2.9 times" and a central multiplier of
#      about 1.98, DOWN from 2.07 a week ago and 2.03 the week before.  Its denominator is
#      INFECTIONS and true symptomatic cases cannot exceed infections, so 1.98 is an UPPER
#      bound on the symptomatic-case multiplier it implies.
#  (e) Institute for Disease Modeling / Gates Foundation preprint, 5 Oct 2026
#      (doi 10.64898/2026.64898.2026.09.29.26364338 as recorded in repo: PCR access probability
#      0.60 in laboratory-served zones against 0.29 in unserved zones, a factor near 1.7-2.0).
#      NOT independent of (d).
#  (f) Geographical, 26 Oct 2026: an ANONYMOUS doctor suggesting counts are understated three
#      to four times, flagged unverified by the magazine itself; almost no evidentiary weight.
#  (g) THE SIX-MONTH MARK PASSED WITHOUT A NEW MULTIPLIER.  The 15 Nov 2026 AP / Al Jazeera /
#      Africa CDC six-month coverage restates the operational figures (80% of new cases
#      detected outside health surveillance; over 65% of deaths in the community) but no agency
#      restated a case multiplier at the natural moment to do so.
#  Net: median 2.55 -> 2.50 (the one live quantitative anchor came back 4% lower for the second
#  week and every official statement is another week staler), lower bound 1.58 -> 1.57, upper
#  bound 4.60 -> 4.50.
EXT_C_MED, EXT_C_LO, EXT_C_HI = 2.50, 1.57, 4.50

# --- external likelihood 2: epiforecasts implied DEATH factor, TEMPERED ---------------------
#  Built from the SAME refreshed build (last updated 16 Nov 2026, data to 9 Nov 2026):
#  structural CFR 0.50-0.55 (30% CrI) and 0.41-0.63 (90%) applied to cumulative infections
#  19,915-23,745 (30%) and 15,800-32,172 (90%), against the 5,387 confirmed deaths of 9 Nov in
#  the repo series.  Its target is the REPORTED SERIES, so it is evaluated at 1/rho_D_series.
EPI_INF30 = (19915.0, 23745.0)
EPI_INF90 = (15800.0, 32172.0)
EPI_CFR30 = (0.50, 0.55)
EPI_CFR90 = (0.41, 0.63)
EPI_CONF_CASES, EPI_CONF_DEATHS, EPI_CUTOFF = 11042.0, 5387.0, "2026-11-09"
assert by[EPI_CUTOFF][1] == EPI_CONF_CASES, \
    "the epiforecasts confirmed-case anchor must match the repo series"
EPI_DEATHS_FROM_SERIES = float(by[EPI_CUTOFF][2])       # the page does not publish deaths
assert EPI_DEATHS_FROM_SERIES == EPI_CONF_DEATHS
_inf_med = 0.5 * (EPI_INF30[0] + EPI_INF30[1])
_cfr_med = 0.5 * (EPI_CFR30[0] + EPI_CFR30[1])
EXT_D_MED = round((_cfr_med * _inf_med) / EPI_CONF_DEATHS, 2)
EXT_D_LO = round((EPI_CFR90[0] * EPI_INF90[0]) / EPI_CONF_DEATHS, 2)
EXT_D_HI = round((EPI_CFR90[1] * EPI_INF90[1]) / EPI_CONF_DEATHS, 2)
#  TEMPERED because (i) their cumulative infection count is prior-dominated (the model's own
#  diagnostic puts the data move at -0.07 prior interquartile ranges); (ii) their structural
#  infection CFR, now 0.50-0.55, sits above the whole published BDBV benchmark range and far
#  above this outbreak's own best-ascertained subgroup (health-care workers, 15.9-18.5%), so
#  the near-equality of case and death ascertainment it implies is an identifying assumption
#  rather than a measurement; (iii) the rendered summary explicitly reports no stream-specific
#  ascertainment fraction and no expected confirmed deaths, so the death stream cannot be
#  validated; and (iv) it is not independent of (d)/(e) in the case likelihood above.
#  Staleness is NOT a ground -- the build was re-run on 16 Nov with data to 9 Nov, five days
#  before this anchor.  Ground (ii) STRENGTHENED slightly this week (0.49-0.54 -> 0.50-0.55),
#  so the temper is HELD at 0.35 rather than cut.
EXT_D_TEMPER = 0.35
print("\nexternal DEATH likelihood rebuilt from the refreshed epiforecasts build "
      "(last updated 16 Nov, data to %s): factor median %.2f, 90%% [%.2f, %.2f], temper %.2f"
      % (EPI_CUTOFF, EXT_D_MED, EXT_D_LO, EXT_D_HI, EXT_D_TEMPER))

logw = [0.0] * N
for i in range(N):
    lw = split_lognormal_logpdf(1.0 / rho_C[i], EXT_C_MED, EXT_C_LO, EXT_C_HI)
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
print("implied true CFR = CFR_adj(ER) * rho_C/rho_D = %.4f  (pooled BDBV benchmark "
      "0.258-0.402)" % (CFR_ER_MED * qC[iM] / qD[iM]))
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
      " the INCIDENT-window version gives %.4f (1-7 Nov 0.8697)" % (inv, O_MED, inv_win))
sc = C_T / EPI_CONF_CASES
print("epiforecasts 30%% CrI on cumulative INFECTIONS scaled to this anchor: %.0f - %.0f "
      "(central %.0f); implied corrected symptomatic cases here = %.0f"
      % (EPI_INF30[0] * sc, EPI_INF30[1] * sc, _inf_med * sc, C_T / qC[iM]))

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
    ("c_true 0.525 (epiforecasts structural infection CFR, 16 Nov build)", {"CT": 0.525}),
    ("CFR_adj at 3 d delay", {"CA": CFR_ADJ_LO}),
    ("CFR_adj at 10 d delay", {"CA": CFR_ADJ_HI}),
    ("harm_D %.4f (the 29 Oct Ituri block is spurious)" % HM_HI, {"HM": HM_HI}),
    ("harm_D 0.988 (last round's value)", {"HM": 0.988}),
    ("harm_D %.3f (the 29 Oct Ituri block is wholly real)" % HARM_RATIO_IF_REAL,
     {"HM": HARM_RATIO_IF_REAL}),
    ("f %.3f (outside-network share low)" % F_LO, {"F": F_LO}),
    ("f %.3f (outside-network share high)" % F_HI, {"F": F_HI}),
    ("rho_out %.3f (widened floor)" % O_LO, {"O": O_LO}),
    ("rho_out %.4f (FULL four-province pooled swab/alert, 8-14 Nov)" % POOL4, {"O": POOL4}),
    ("rho_out 0.559 (Mongbwalu record review)", {"O": 0.559}),
    ("rho_out 0.635 (last round's value)", {"O": 0.635}),
    ("rho_out %.4f (ROBUST four-province pooled swab/alert, 8-14 Nov)" % POOL4R,
     {"O": POOL4R}),
    ("rho_out %.4f (Ituri swab per BODY REACHED, 8-9 Nov)" % (it_bs / it_bd),
     {"O": it_bs / it_bd}),
    ("rho_out %.4f (WHO national burial COMPLETION, 30 Oct-5 Nov)"
     % (WHO_SDB_WEEK[0] / WHO_SDB_WEEK[1]), {"O": WHO_SDB_WEEK[0] / WHO_SDB_WEEK[1]}),
    ("resid 1.0 (no residual reporting loss)", {"R": 1.0}),
    ("resid %.3f (lower bound: the strikes, Bafwasende and the lab outages bite)" % R_LO,
     {"R": R_LO}),
    ("resid 0.910 (last round's value)", {"R": 0.910}),
    ("no pre-declaration block", {"PD": 1.0, "PC": 1.0}),
]
print("\nsensitivity (deterministic medians, external likelihoods off):")
for name, kw in SENS:
    rc, rd = det(**kw)
    print("  %-70s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
          % (name, rc, 1 / rc, rd, 1 / rd))
print("  %-70s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("both external likelihoods dropped (MC medians)", qC_unw[iM], 1 / qC_unw[iM],
         qD_unw[iM], 1 / qD_unw[iM]))

logw_c = [split_lognormal_logpdf(1.0 / rho_C[i], EXT_C_MED, EXT_C_LO, EXT_C_HI)
          for i in range(N)]
mxc = max(logw_c)
wc = [math.exp(v - mxc) for v in logw_c]
qC_c = wquantiles(rho_C, wc, QS)
qD_c = wquantiles(rho_D, wc, QS)
print("  %-70s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("case likelihood only (death likelihood off)", qC_c[iM], 1 / qC_c[iM],
         qD_c[iM], 1 / qD_c[iM]))
logw_d = [EXT_D_TEMPER * split_lognormal_logpdf(1.0 / rho_D_ser[i], EXT_D_MED, EXT_D_LO,
                                                EXT_D_HI) for i in range(N)]
mxd = max(logw_d)
wd = [math.exp(v - mxd) for v in logw_d]
qC_d = wquantiles(rho_C, wd, QS)
qD_d = wquantiles(rho_D, wd, QS)
print("  %-70s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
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
    "harmonisation_block_deaths": HARM_BLOCK,
    "ever_reported_deaths_if_block_real": EVER_D_IF_REAL,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
    "ituri_cumulative_deaths_at_anchor_derived": ITURI_CUM_D_ANCHOR,
}
with open(CFR_JSON, "w") as fh:
    json.dump(cfr_out, fh, indent=1)

diag = {
    "forecast_date": FORECAST_DATE, "cutoff": CUTOFF, "country": COUNTRY,
    "anchor_date": ANCHOR, "anchor_cases": C_T, "anchor_deaths": D_T,
    "crude_cfr": crude, "cfr_adj_series_median": CFR_ADJ_MED,
    "cfr_adj_90": [CFR_ADJ_LO, CFR_ADJ_HI],
    "cfr_adj_ever_reported_median": CFR_ER_MED,
    "community_share_window_8Nov_14Nov": WIN_SHARE,
    "cumulative_community_equivalent_share_g": g_cum,
    "death_narration_gap_units": death_gap,
    "case_narration_gap_units": case_gap,
    "harmonisation_block_deaths": HARM_BLOCK,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
    "ituri_swab_per_alert": it_s / it_a,
    "ituri_swab_per_alert_robust": it_s_r / it_a_r,
    "ituri_swab_per_body_reached": it_bs / it_bd,
    "ituri_safeburial_per_alert": it_b / it_a,
    "ituri_swab_per_burial": it_s / it_b,
    "ituri_swab_per_burial_robust": it_s_r / it_b_r,
    "north_kivu_swab_per_alert": nk_s / nk_a,
    "north_kivu_swab_per_alert_robust": nk_s_r / nk_a_r,
    "haut_uele_swab_per_alert": hu_s / hu_a,
    "tshopo_swab_per_alert": ts_s / ts_a,
    "four_province_pooled_swab_per_alert": POOL4,
    "four_province_pooled_swab_per_alert_robust": POOL4R,
    "four_province_pooled_swab_per_alert_prev_window": POOL4_PREV,
    "who_national_burial_completion_30Oct_5Nov": WHO_SDB_WEEK[0] / WHO_SDB_WEEK[1],
    "who_national_burial_completion_23_29Oct": WHO_SDB_PREV[0] / WHO_SDB_PREV[1],
    "who_national_burial_completion_26Oct_1Nov": WHO_SDB_PREV2[0] / WHO_SDB_PREV2[1],
    "who_burial_completion_by_province_30Oct_5Nov":
        {k: v[0] / v[1] for k, v in WHO_SDB_PROV.items()},
    "samples_per_day": sum(SAMPLES) / len(SAMPLES),
    "samples_per_day_prev": SAMPLES_PREV,
    "pooled_positivity": sum(POSITIVES) / sum(SAMPLES),
    "alerts_per_day": sum(ALERTS) / len(ALERTS),
    "death_alerts_per_day": sum(DEATH_ALERTS) / len(DEATH_ALERTS),
    "death_alerts_per_day_prev": DEATH_ALERTS_PREV,
    "validated_suspects_per_day": sum(VALIDATED) / len(VALIDATED),
    "investigation_rate_pooled": sum(INVESTIGATED) / sum(VALIDATED),
    "suspects_left_uninvestigated": sum(VALIDATED) - sum(INVESTIGATED),
    "referral_rate_pooled": sum(TRANSFERRED_ALL) / sum(INVESTIGATED_ALL),
    "referral_rate_prev": REFER_PREV,
    "contact_followup_pct_mean_noncomparable": sum(FOLLOWUP_PCT) / len(FOLLOWUP_PCT),
    "who_weekly_contact_followup": WHO_FOLLOW,
    "who_weekly_contact_followup_prev": WHO_FOLLOW_PREV,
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
        "external_death_factor": [EXT_D_MED, EXT_D_LO, EXT_D_HI],
        "external_death_temper": EXT_D_TEMPER,
    },
    "epiforecasts_build": {
        "last_updated": "2026-11-16", "data_cutoff": EPI_CUTOFF,
        "infections_30CrI": list(EPI_INF30), "infections_90CrI": list(EPI_INF90),
        "cfr_30CrI": list(EPI_CFR30), "cfr_90CrI": list(EPI_CFR90),
        "confirmed_cases_at_cutoff": EPI_CONF_CASES,
        "confirmed_deaths_at_cutoff_from_repo_series": EPI_CONF_DEATHS,
        "stated_infection_multiplier_range": [1.4, 2.9],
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
    "implied_true_deaths_median_ever_reported_base": EVER_D_MED / qD[iM],
    "implied_true_deaths_median_series_base": D_T / qD[iM],
    "implied_true_cfr": CFR_ER_MED * qC[iM] / qD[iM],
    "epiforecasts_30CrI_infections_scaled_to_anchor": [EPI_INF30[0] * sc, EPI_INF30[1] * sc],
}
with open(DIAG_JSON, "w") as fh:
    json.dump(diag, fh, indent=1)
print("wrote %s" % DIAG_JSON)
print("wrote %s" % CFR_JSON)
