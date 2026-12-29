#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CURRENT-UNDERREPORTING NOWCAST -- 2026 Bundibugyo (BDBV) outbreak, DR Congo
forecast_date 2026-12-29 | information cutoff 2026-12-29T01:14:00Z | country DRC

Estimand (present-state nowcast keyed to anchor_date, NOT a +1..+4 forecast):
  of all TRUE BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
  anchor_date, the fraction EVER reported as a laboratory-confirmed case / confirmed death,
  INCLUDING reports that arrive after the anchor.  Reports still pending are NOT
  underreporting here (that is the separate late-reporting task).

Method, unchanged in structure from 2026-07-28 .. 2026-12-22:

  (a) DEATH channel -- mechanistic decomposition
          rho_D = [ (1-f) * rho_etc + f * rho_out ] * resid * pre_D
  (b) CASE channel -- coherence identity (generalises the textbook CFR inversion, which
      assumes deaths are perfectly ascertained)
          c_true = CFR_adj * rho_C / rho_D
            =>    rho_C = (c_true / CFR_adj) * rho_D * (pre_C / pre_D)
  (c) count-harmonisation term harm_D = (series cumulative confirmed deaths) /
      (cumulative confirmed deaths EVER reported) <= 1.  The CSV carries rho_D on the
      EVER-REPORTED basis; harm_D only (i) puts CFR_adj on the same basis inside (b),
      (ii) evaluates the external death likelihood, whose target is the reported series,
      and (iii) converts back for the implied corrected death total.
  (d) every judgment call is a NAMED parameter elicited as (median, 5th, 95th) and sampled
      as a two-piece ("split") normal on the logit scale (bounded) or the log scale
      (positive), so the median AND both stated bounds are reproduced exactly.
  (e) joint Monte-Carlo draws; two external statements enter as TEMPERED importance weights
      on the JOINT draw -- never on one metric alone, which would break the identity.

Every current-outbreak COUNT comes from an in-repo file:
  data/processed/DRC_numerical_data_daily.csv            the reference series (all counts)
  data/spread-summaries/spread_summary.json              INSP SitReps N.219-N.225 (19-25 Dec):
        national new confirmed cases, the daily split of confirmed deaths into COMMUNITY
        deaths confirmed by post-mortem swab vs deaths of confirmed cases in treatment
        centres, and the Ituri provincial trajectory
  data/npi-summaries/npi_summary.json                    daily safe-and-dignified-burial
        alerts / burials / bodies swabbed / alerts postponed, by province
  data/context-summaries/context_summary.json            contact follow-up (idx 18), lab
        throughput (idx 29), the alert cascade validated/investigated/transferred (idx 215),
        positivity incl. the post-mortem vs living contrast (idx 265)
  data/web_research/*.json                               qualitative context, with URLs/dates
  data/pharma-summaries/pharma_summary.json              reviewed; bears on transmission, not
        on ascertainment completeness -- nothing from it enters the estimate
  data/processed/README_bdbv2026_mobility_data.md + data/raw/bdbv2026_mobility_data/
        reviewed again; same static snapshot, bears on spread, not on ascertainment --
        enters nothing here

Web inputs are forecast context only and are cited in the reasoning file with URL + date.
SAFETY BOUNDARY: everything used is population-level surveillance / epidemiology.  Sample
counts, test positivity and swab-per-alert ratios are used ONLY as aggregate
surveillance-coverage indicators.  No laboratory, diagnostic, clinical-management or other
protocol-like operational detail was searched for, opened, summarised, stored or used.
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
CFR_JSON = os.path.join(CODE, "2026-12-29_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-12-29_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-12-29_full.csv")

FORECAST_DATE = "2026-12-29"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-12-29T01:14:00Z"       # shared information cutoff
COUNTRY = "DRC"

SEED = 20261229
rng = random.Random(SEED)
N = 300000
Z95 = 1.6448536269514722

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
raw_rows = []
with open(SRC) as fh:
    for r in csv.DictReader(fh):
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        rec = r["national_cumulative_recovered_cases"].strip()
        iso = r["national_suspected_cases_in_isolation"].strip()
        raw_rows.append((r["date"], c, k, rec, iso))
        if not c and not k:
            continue
        rows.append((r["date"], c, k, rec, iso))

# anchor_date = latest date on or before the cutoff on which the DRC series reports EITHER
# cumulative confirmed cases OR cumulative confirmed deaths.  DERIVED, never asserted.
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

by = {x[0]: x for x in use}
dates = [d(x[0]) for x in use]
C_T = float(use[-1][1])
D_T = float(use[-1][2])
assert use[-1][0] == ANCHOR, "anchor row must carry both cumulative columns"
assert ANCHOR == "2026-12-25", "the series-derived anchor this round is 2026-12-25"
assert (C_T, D_T) == (14001.0, 7066.0), "anchor counts must be the series' own"
# The final TWO series rows (2026-12-26 blank throughout, 2026-12-27 recoveries + isolation
# only) carry NO cumulative confirmed case/death figure, so neither is the anchor.  Asserted
# so that a future fill-in fails this script rather than being silently absorbed.
assert raw_rows[-2][0] == "2026-12-26" and raw_rows[-2][1] == "" and raw_rows[-2][2] == ""
assert raw_rows[-1][0] == "2026-12-27" and raw_rows[-1][1] == "" and raw_rows[-1][2] == ""
# DISAGREEMENT WITH THE SERIES, RECORDED: INSP's own SitReps N.226 (26 Dec) and N.227
# (27 Dec), narrated in data/spread-summaries/spread_summary.json, DO publish cumulative
# totals for those two days (14,082 / 7,114 and 14,141 / 7,139).  The processed series has
# not yet absorbed them.  The task's reference for all counts is the series, so the anchor
# stays 2026-12-25; the two narrated rows are carried only as a diagnostic.
POST_ANCHOR_NARRATED = {"2026-12-26": (14082.0, 7114.0), "2026-12-27": (14141.0, 7139.0)}

rec_rows = [(x[0], x[3]) for x in use if x[3] is not None]
REC_SERIES, REC_ASOF = float(rec_rows[-1][1]), rec_rows[-1][0]
ISO_ANCHOR = use[-1][4]

SERIES_DATES = set(x[0] for x in use)
assert "2026-11-02" not in SERIES_DATES, "the 2026-11-02 gap is expected and handled"
GAP_DATE = "2026-11-02"
WIN_DATES = ["2026-12-19", "2026-12-20", "2026-12-21", "2026-12-22", "2026-12-23",
             "2026-12-24", "2026-12-25"]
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


# DELAY CORRECTION, so that DELAY is not read as UNDERREPORTING.
# CFR deconvolution as in cfr::cfr_static / cfr::estimate_ascertainment (Epiverse-TRACE),
# using the correction of Nishiura, Klinkenberg, Roberts & Heesterbeek,
# PLoS ONE 2009;4(8):e6852:   u_T = sum_i c_i F(T-i) / sum_i c_i ;  CFR_adj = D_T/(C_T u_T).
# u_T < 1 removes from the denominator the deaths among recently reported cases that have
# not yet occurred or not yet been reported.
# The DRC series is dated by CONFIRMATION / report, not by symptom onset, so the relevant
# delay is confirmation->death, shorter than onset->death.  In-repo anchor: WHO reports a
# median 8 days onset->death with almost half of deaths in the first week of illness
# (data/context-summaries/context_summary.json); the WHO Member State deck of 11 Dec 2026
# independently puts onset->notification at about 4 days.  5 d central; 3-10 d propagated.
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
print("cutoff %s -> anchor_date %s (DERIVED from the series)" % (CUTOFF, ANCHOR))
print("C_T=%.0f confirmed cases   D_T=%.0f confirmed deaths   crude CFR=%.5f"
      % (C_T, D_T, crude))
print("recovered (series): %.0f as of %s ; suspected cases in isolation at anchor: %s"
      % (REC_SERIES, REC_ASOF, ISO_ANCHOR))
print("resolved-case CFR = %.4f ; outcome-known share = %.4f"
      % (D_T / (D_T + float(by[ANCHOR][3])), (D_T + float(by[ANCHOR][3])) / C_T))
print("series rows used: %d" % len(use))
print("post-anchor INSP narration NOT yet in the series (recorded, not used): %s"
      % POST_ANCHOR_NARRATED)
for k, v in table.items():
    print("  delay %-8s u_T=%.4f  CFR_adj=%.4f" % (k, v["u_T"], v["cfr_adj"]))
print("central CFR_adj (SERIES basis) = %.4f  (range %.4f - %.4f over 3-10 d mean delay);"
      " delay inflates the apparent CFR by %+.1f%%"
      % (CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, 100 * (CFR_ADJ_MED / crude - 1)))

# --- anchor-window arithmetic closure of the community / intra-CTE death split -------------
# INSP SitReps N.219-N.225, reporting days 19-25 Dec 2026, narrated in
# data/spread-summaries/spread_summary.json (national record, row 0).
# (community deaths confirmed by POST-MORTEM SWAB, deaths of confirmed cases in treatment
#  / transit centres)
SPLIT = {"2026-12-19": (28, 15), "2026-12-20": (26, 10), "2026-12-21": (24, 14),
         "2026-12-22": (26, 12), "2026-12-23": (12, 7), "2026-12-24": (28, 15),
         "2026-12-25": (25, 20)}
CASE_NEW = {"2026-12-19": 71, "2026-12-20": 72, "2026-12-21": 50, "2026-12-22": 69,
            "2026-12-23": 47, "2026-12-24": 71, "2026-12-25": 55}
WIN_START = "2026-12-18"
WIN_START_D = float(by[WIN_START][2])
WIN_START_C = float(by[WIN_START][1])

com_win = sum(v[0] for v in SPLIT.values())
cte_win = sum(v[1] for v in SPLIT.values())
tot_win = com_win + cte_win
series_d_inc = D_T - WIN_START_D
series_c_inc = C_T - WIN_START_C
NARRATED_D = tot_win
NARRATED_C = sum(CASE_NEW.values())

# day-by-day narration gaps.  Five of seven days close EXACTLY on deaths; 24 December is the
# only day with a gap, and it is the SitRep's own internal arithmetic that is short:
# N.224 prints 43 new deaths (28 community + 15 centre) but 6,974 + 43 = 7,017 against its
# own stated cumulative 7,021.  Cases close exactly on all seven days.
death_gap, case_gap = {}, {}
for i, k in enumerate(WIN_DATES):
    prev = WIN_START if i == 0 else WIN_DATES[i - 1]
    dd = float(by[k][2]) - float(by[prev][2])
    cc = float(by[k][1]) - float(by[prev][1])
    death_gap[k] = (SPLIT[k][0] + SPLIT[k][1]) - dd
    case_gap[k] = CASE_NEW[k] - cc
for k, v in death_gap.items():
    assert abs(v) <= 4, "death narration gap too large at " + k
for k, v in case_gap.items():
    assert abs(v) == 0, "case narration must close exactly at " + k
assert [k for k, v in death_gap.items() if v != 0] == ["2026-12-24"], \
    "24 December is expected to be the only day with a death-narration gap"

WIN_SHARE = com_win / tot_win                      # incident community share, narrated basis
COM_EQUIV_INC = com_win * series_d_inc / tot_win   # scaled to the series increment

# cumulative community-equivalent share of confirmed deaths, carried forward
# exact values carried from reasoning/code/2026-12-22_underreporting-full_diagnostics.json
G_PREV = 0.617721870983955   # 2026-12-22 round, at 6,800 cumulative confirmed deaths
G_PREV_D = 6800.0
g_cum = (G_PREV * G_PREV_D + COM_EQUIV_INC) / D_T

WIN_SHARE_HIST = [0.760, 0.683, 0.617, 0.629, 0.704, 0.644, 0.647, 0.600, 0.668, 0.643,
                  0.618, 0.657, 0.651, 0.636, 0.590, 0.647]
WIN_SHARE_HIST_MEAN = sum(WIN_SHARE_HIST) / len(WIN_SHARE_HIST)

# EXTERNAL cross-checks on g, all about DEATHS and so directly comparable (web, cited in the
# reasoning file; all published at or before the cutoff).
AFRICACDC_OUTSIDE_SHARE_5NOV = 0.60          # Africa CDC, ">60%", 5 Nov 2026
NK_OUTSIDE_SHARE = 453.0 / 725.0             # North Kivu provincial, 25 Nov 2026
WHO_DG_OUTSIDE_SHARE_9DEC = 0.60             # WHO DG to the UN Security Council, 9 Dec
WHO_DG_OUTSIDE_SHARE_21DEC = 0.60            # WHO, repeated nationally 20-21 Dec
WHO_DECK_COMMUNITY_DEATH_SHARE = 0.70        # WHO Member State deck, 11 Dec: "~70%"
MANDIMA_COMMUNITY_DEATHS = (300.0, 511.0)    # Mandima health zone, ACP 14/15 Dec (">300")
MSF_BUTEMBO_SHARE_22DEC = (2.0 / 3.0)        # MSF on Butembo zone, 22 Dec (via Actualite.cd
                                             # 28 Dec): "nearly two-thirds", zone-level

# What CAPS the f offset: a death of a known patient in a NON-COMPLIANT HEALTH-CARE
# ESTABLISHMENT is labelled a community death but is COUNTED.  North Kivu publishes the
# origin split of its death alerts; this window it does so once.
NK_ALERT_ORIGIN = {"2026-12-15": {"community": 27, "health_care_establishment": 26,
                                  "treatment_centre": 10},
                   "2026-12-16": {"community": 31, "health_care_establishment": 52,
                                  "treatment_centre": 4},
                   "2026-12-17": {"community": 23, "health_care_establishment": 49,
                                  "treatment_centre": 11}}
NK_COMMUNITY_SHARE_21DEC = 44.0 / 109.0      # NK, 21 Dec: 44 of 109 alerts community (40.4%)
_hce = sum(v["health_care_establishment"] for v in NK_ALERT_ORIGIN.values())
_all = sum(sum(v.values()) for v in NK_ALERT_ORIGIN.values())
NK_HCE_SHARE_PREVW = _hce / _all

print("\n=== STEP 1b: the anchor window 19-25 Dec 2026 (INSP SitReps N.219-N.225) ===")
print("narrated deaths %d (community %d + centre %d) vs series increment %.0f"
      % (NARRATED_D, com_win, cte_win, series_d_inc))
print("narrated new cases %d vs series increment %.0f" % (NARRATED_C, series_c_inc))
print("per-day death narration gaps: %s" % death_gap)
print("incident community share = %d/%d = %.4f (previous window 0.6468; 16-window mean %.3f)"
      % (com_win, tot_win, WIN_SHARE, WIN_SHARE_HIST_MEAN))
print("community-equivalent increment on the series basis = %.2f deaths" % COM_EQUIV_INC)
print("cumulative community-equivalent share g = (%.6f x %.0f + %.2f) / %.0f = %.6f"
      % (G_PREV, G_PREV_D, COM_EQUIV_INC, D_T, g_cum))
print("window incident CFR = %.0f/%.0f = %.4f (previous window 202/356 = 0.5674)"
      % (series_d_inc, series_c_inc, series_d_inc / series_c_inc))
print("cases/day %.1f (prev 59.3) ; deaths/day %.1f (prev 33.7)"
      % (series_c_inc / 7.0, series_d_inc / 7.0))

# --- THE 29 OCTOBER ITURI DATA HARMONISATION: STILL OUT OF THE COUNT, NOW 55 DAYS ----------
# SitRep N.169 (30 Oct) raised Ituri's cumulative deaths 3,436 -> 3,750 (highlights) after a
# harmonisation covering 97% of the province's health zones; N.170 (31 Oct) reverted.
ITURI_CUM_D = {"2026-12-19": 4170.0, "2026-12-20": 4182.0, "2026-12-21": 4193.0,
               "2026-12-22": 4203.0, "2026-12-23": 4206.0, "2026-12-24": 4224.0,
               "2026-12-25": 4235.0}
# Ituri's own daily (community, treatment-centre) death split, SitReps N.219-N.225.  Its
# narrated total (72) is short of its cumulative increment (4,235 - 4,159 = 76) by exactly
# the 4 units of the national 24 December gap, so the gap is an Ituri figure.
ITURI_SPLIT = {"2026-12-19": (9, 2), "2026-12-20": (5, 7), "2026-12-21": (6, 5),
               "2026-12-22": (4, 6), "2026-12-23": (3, 0), "2026-12-24": (9, 5),
               "2026-12-25": (7, 4)}
ITURI_D_AT_PREV_ANCHOR = 4159.0
assert (sum(sum(v) for v in ITURI_SPLIT.values())
        == ITURI_CUM_D[ANCHOR] - ITURI_D_AT_PREV_ANCHOR - 4), \
    "the Ituri narration is expected to be short by exactly the national 24 Dec gap"
HARM_ITURI_PRE, HARM_ITURI_POST = 3436.0, 3750.0
HARM_BLOCK = HARM_ITURI_POST - HARM_ITURI_PRE
EVER_D_IF_REAL = D_T + HARM_BLOCK
HARM_RATIO_IF_REAL = D_T / EVER_D_IF_REAL
ITURI_CUM_D_ANCHOR = ITURI_CUM_D[ANCHOR]
HARM_DAYS_OUT = (d(ANCHOR) - d("2026-10-31")).days + 1
_prevv = 0.0
for _k in WIN_DATES:
    assert ITURI_CUM_D[_k] >= _prevv, "Ituri cumulative deaths must be monotone"
    _prevv = ITURI_CUM_D[_k]
assert ITURI_CUM_D_ANCHOR > HARM_ITURI_POST, \
    "Ituri's organic trajectory has run past the harmonised figure"
ITURI_PAST_HARMONISED = ITURI_CUM_D_ANCHOR - HARM_ITURI_POST
ITURI_CUM_C_ANCHOR = 8830.0                         # INSP N.225, Ituri provincial record
ITURI_CFR_ANCHOR = ITURI_CUM_D_ANCHOR / ITURI_CUM_C_ANCHOR

# Independent OFFICIAL reproductions of the series (external; the newest is the epiforecasts
# page's own confirmed-case count at its 18 Dec cut-off, asserted against the series below).
ECDC_DEC17_ASOF, ECDC_DEC17_NAT = "2026-12-15", (13392.0, 6710.0)
WHO_18DEC_NAT = (13566.0, 6800.0)
assert (float(by[ECDC_DEC17_ASOF][1]), float(by[ECDC_DEC17_ASOF][2])) == ECDC_DEC17_NAT
assert (float(by["2026-12-18"][1]), float(by["2026-12-18"][2])) == WHO_18DEC_NAT

print("\nharmonisation block: +%.0f Ituri deaths, OUT of the count for %d reporting days;"
      " Ituri organic %.0f at the anchor, +%.0f past the harmonised %.0f;"
      " harm_D floor if the block were real = %.4f"
      % (HARM_BLOCK, HARM_DAYS_OUT, ITURI_CUM_D_ANCHOR, ITURI_PAST_HARMONISED,
         HARM_ITURI_POST, HARM_RATIO_IF_REAL))
print("Ituri confirmed CFR at the anchor = %.0f/%.0f = %.4f (national %.4f)"
      % (ITURI_CUM_D_ANCHOR, ITURI_CUM_C_ANCHOR, ITURI_CFR_ANCHOR, crude))

# =========================================================================================
# STEP 1c -- the DIRECT burial / post-mortem-swab channel (all from npi_summary.json)
# =========================================================================================
# A community death enters the series ONLY as a death confirmed by post-mortem swab, so the
# swab-per-death-alert ratio is the single most direct measurable proxy for rho_out.

# --- ITURI (npi_summary.json idx 4) : narrated on ALL SEVEN days, no imputation either side
ITURI_ALERTS = {"2026-12-19": 73, "2026-12-20": 76, "2026-12-21": 53, "2026-12-22": 81,
                "2026-12-23": 62, "2026-12-24": 66, "2026-12-25": 51}   # HANDLED (incl carry)
ITURI_CARRIED = {"2026-12-19": 10, "2026-12-20": 9, "2026-12-21": 12, "2026-12-22": 12,
                 "2026-12-23": 7, "2026-12-24": 7, "2026-12-25": 13}
ITURI_BURIALS = {"2026-12-19": 57, "2026-12-20": 56, "2026-12-21": 34, "2026-12-22": 59,
                 "2026-12-23": 49, "2026-12-24": 46, "2026-12-25": 36}
ITURI_SWABS = {"2026-12-19": 62, "2026-12-20": 61, "2026-12-21": 42, "2026-12-22": 58,
               "2026-12-23": 43, "2026-12-24": 49, "2026-12-25": 42}
ITURI_PCT = {"2026-12-19": 0.78, "2026-12-20": 0.74, "2026-12-21": 0.64, "2026-12-22": 0.73,
             "2026-12-23": 0.790, "2026-12-24": 0.70, "2026-12-25": 0.71}
ITURI_POSTPONED_EOD = {"2026-12-19": 9, "2026-12-20": 12, "2026-12-21": 12, "2026-12-22": 7,
                       "2026-12-23": 7, "2026-12-24": 13, "2026-12-25": 9}
ITURI_ALERTS_NEW_ONLY = {k: ITURI_ALERTS[k] - ITURI_CARRIED[k] for k in ITURI_ALERTS}
for k in ITURI_ALERTS:
    # INSP's own stated completion percentage must reproduce burials / handled alerts
    assert abs(ITURI_BURIALS[k] / ITURI_ALERTS[k] - ITURI_PCT[k]) < 0.02, \
        "Ituri's stated completion rate must reproduce burials/alerts at " + k
it_a = sum(ITURI_ALERTS.values())
it_a_new = sum(ITURI_ALERTS_NEW_ONLY.values())
it_bu = sum(ITURI_BURIALS.values())
it_s = sum(ITURI_SWABS.values())

# --- NORTH KIVU (idx 70) : narrated on SIX of the seven days.  24 December narrates NO
#     counts at all and is excluded entirely from BOTH sides (the same treatment the
#     2026-12-22 round gave 14 December).  CRUCIALLY, and unlike last round, North Kivu
#     narrates a SWAB COUNT on EVERY day it narrates alerts, so NO IMPUTATION IS NEEDED and
#     last round's NK_IMPUTE_FRAC machinery is retired.
NK_ALERTS_NEW_ONLY = {"2026-12-19": 74, "2026-12-20": 76, "2026-12-21": 109,
                      "2026-12-22": 100, "2026-12-23": 96, "2026-12-25": 78}
NK_CARRIED = {"2026-12-19": 108, "2026-12-21": 96, "2026-12-23": 93, "2026-12-25": 62}
NK_BURIALS = {"2026-12-19": 77, "2026-12-20": 74, "2026-12-21": 89, "2026-12-22": 93,
              "2026-12-23": 140, "2026-12-25": 65}
NK_SWABS = {"2026-12-19": 65, "2026-12-20": 63, "2026-12-21": 88, "2026-12-22": 95,
            "2026-12-23": 88, "2026-12-25": 73}
NK_POSTPONED = {"2026-12-19": 101, "2026-12-22": 98, "2026-12-23": 46, "2026-12-25": 77}
assert set(NK_SWABS) == set(NK_ALERTS_NEW_ONLY) == set(NK_BURIALS), \
    "North Kivu narrates alerts, burials and swabs on exactly the same days this window"
nk_a_new = sum(NK_ALERTS_NEW_ONLY.values())
nk_bu = sum(NK_BURIALS.values())
nk_s = sum(NK_SWABS.values())
# backlog accounting: the province opened the window carrying 108 alerts into 19 December and
# closed it with 77 postponed at the end of 25 December, so the alerts it actually WORKED is
# new alerts + opening backlog - closing backlog.  Used by family D (see below).
NK_BACKLOG_OPEN, NK_BACKLOG_CLOSE = 108.0, 77.0
nk_a_worked = nk_a_new + NK_BACKLOG_OPEN - NK_BACKLOG_CLOSE

# --- HAUT-UELE (idx 119), TSHOPO (idx 112), BAS-UELE (idx 182)
HU_ALERTS = {"2026-12-19": 1, "2026-12-20": 3, "2026-12-21": 3, "2026-12-22": 8,
             "2026-12-23": 1, "2026-12-24": 5, "2026-12-25": 5}
HU_BURIALS = {"2026-12-19": 1, "2026-12-20": 2, "2026-12-21": 3, "2026-12-22": 4,
              "2026-12-23": 0, "2026-12-24": 4, "2026-12-25": 4}
HU_SWABS = {"2026-12-19": 1, "2026-12-20": 2, "2026-12-21": 3, "2026-12-22": 4,
            "2026-12-23": 1, "2026-12-24": 4, "2026-12-25": 4}
# Tshopo: (swabs, new alerts).  22 December is narrated as "between three and 17 alerts";
# the HEADLINE reading takes 17 (the wider denominator, the conservative choice) and the
# 3-alert reading is carried in the sensitivity table.
TSHOPO_SWAB = {"2026-12-19": (0, 54), "2026-12-20": (0, 3), "2026-12-22": (4, 17),
               "2026-12-23": (0, 16), "2026-12-24": (2, 16)}
TSHOPO_22DEC_LOW = 3
BU_SWAB = {"2026-12-19": (2, 0), "2026-12-21": (1, 1), "2026-12-23": (3, 16)}

hu_a = sum(HU_ALERTS.values())
hu_bu = sum(HU_BURIALS.values())
hu_s = sum(HU_SWABS.values())
ts_s = sum(v[0] for v in TSHOPO_SWAB.values())
ts_a = sum(v[1] for v in TSHOPO_SWAB.values())
bu_s = sum(v[0] for v in BU_SWAB.values())
bu_a = sum(v[1] for v in BU_SWAB.values())

# --- THE FALSIFIABLE NARRATION TEST --------------------------------------------------------
# On any reporting day the national narrated swab total must be AT LEAST the day's confirmed
# community deaths, because those deaths are by definition confirmed by post-mortem swab.
nat_swabs = {}
for k in WIN_DATES:
    tot = ITURI_SWABS.get(k, 0) + NK_SWABS.get(k, 0) + HU_SWABS.get(k, 0)
    tot += TSHOPO_SWAB.get(k, (0, 0))[0] + BU_SWAB.get(k, (0, 0))[0]
    nat_swabs[k] = tot
FAIL_DAYS = [k for k in WIN_DATES if nat_swabs[k] < SPLIT[k][0]]
assert not FAIL_DAYS, "national narrated swabs must cover the day's confirmed community deaths"

# --- PROVINCE SCREEN: a province-day whose narrated swabs fall below a quarter of its own
#     burials that day is treated as UNDER-NARRATING and is dropped from the pooled ratio.
SCREEN = 0.25
SCR = {}
for prov, sw, bur in (("Ituri", ITURI_SWABS, ITURI_BURIALS),
                      ("NorthKivu", NK_SWABS, NK_BURIALS),
                      ("HautUele", HU_SWABS, HU_BURIALS)):
    for k in sw:
        if bur.get(k, 0) > 0 and sw[k] < SCREEN * bur[k]:
            SCR.setdefault(prov, []).append(k)
assert not SCR, "no province-day is expected to fail the under-narration screen this window"

# --- POOLED swab per NEW alert, Ituri + North Kivu + Tshopo (the screen-consistent pool) ----
POOL3_NOW = (it_s + nk_s + ts_s) / (it_a_new + nk_a_new + ts_a)
POOL3_NOW_TSHOPO_LOW = ((it_s + nk_s + ts_s)
                        / (it_a_new + nk_a_new + ts_a - 17 + TSHOPO_22DEC_LOW))
POOL4_NOW = (it_s + nk_s + ts_s + hu_s) / (it_a_new + nk_a_new + ts_a + hu_a)

# PREVIOUS-WINDOW readings, on the SAME basis (from the 2026-12-22 diagnostics).
# IMPORTANT METHOD NOTE.  Last round North Kivu stopped narrating swabs on two of its five
# counted days and the model reconstructed them with two named imputations, publishing a
# pooled 0.79422.  This round NO imputation is needed.  Comparing this round's clean pool
# with last round's IMPUTED pool would read the retirement of an imputation as an
# improvement, so family A is chained on the basis that is clean in BOTH rounds: the
# NARRATED-DAYS-ONLY pool, 0.82305 last round against POOL3_NOW this round.  The imputed-
# basis comparison is carried in the sensitivity table.
POOL3_PREVW_NARRATED_ONLY = 0.823045267489712      # 600 / 729, 13-18 Dec
POOL3_PREVW_IMPUTED = 0.79421768707483             # 700.5 / 882, the 2026-12-22 headline
ITURI_SWAB_PER_HANDLED_ALERT_PREV = 0.8421052631578947
ITURI_SWAB_PER_NEW_ALERT_PREV = 0.9508979206049149
ITURI_BURIAL_PER_HANDLED_ALERT_PREV = 0.8077803203661327
NK_SWAB_PER_NEW_ALERT_PREV_NARRATED = 0.8980392156862745   # 229/255, narrated days only
NK_BURIAL_PER_NEW_ALERT_PREV = 0.8357843137254902
TSHOPO_SWAB_PER_ALERT_PREV = 0.08108108108108109
BURIAL_PER_ALERT_PREV = 0.821301775147929           # 694 / 845, Ituri handled + NK new

# family D basis, the same mixed basis as last round (Ituri HANDLED + North Kivu), but with
# North Kivu's denominator put on the alerts it actually WORKED, because this window it
# drew its backlog down (140 burials on 23 December) and burials per NEW alert would
# otherwise exceed 1 and read a backlog drawdown as capture.
BURIAL_PER_ALERT_NOW = (it_bu + nk_bu) / (it_a + nk_a_worked)
BURIAL_PER_ALERT_NOW_RAW = (it_bu + nk_bu) / (it_a + nk_a_new)
BURIAL_PER_ALERT_NOW_CAPPED = (it_bu + min(nk_bu, nk_a_new)) / (it_a + nk_a_new)

print("\n=== STEP 1c: the burial / post-mortem-swab channel, 19-25 Dec ===")
print("falsifiable national narration test (narrated swabs >= confirmed community deaths):")
for k in WIN_DATES:
    print("   %s  swabs %3d  community deaths %2d  %s"
          % (k, nat_swabs[k], SPLIT[k][0], "ok" if nat_swabs[k] >= SPLIT[k][0] else "FAIL"))
print("   failing days: %d of %d ; province under-narration screen flags: %s"
      % (len(FAIL_DAYS), len(WIN_DATES), SCR if SCR else "nobody"))
print("Ituri    swabs/handled alert %d/%d = %.4f  (prev %.4f, %+.1f%%)"
      % (it_s, it_a, it_s / it_a, ITURI_SWAB_PER_HANDLED_ALERT_PREV,
         100 * (it_s / it_a / ITURI_SWAB_PER_HANDLED_ALERT_PREV - 1)))
print("Ituri    swabs/NEW alert     %d/%d = %.4f  (prev %.4f)"
      % (it_s, it_a_new, it_s / it_a_new, ITURI_SWAB_PER_NEW_ALERT_PREV))
print("Ituri    burials/handled     %d/%d = %.4f  (prev %.4f, %+.1f%%)"
      % (it_bu, it_a, it_bu / it_a, ITURI_BURIAL_PER_HANDLED_ALERT_PREV,
         100 * (it_bu / it_a / ITURI_BURIAL_PER_HANDLED_ALERT_PREV - 1)))
print("NorthKivu swabs/NEW alert    %d/%d = %.4f  (prev narrated-only %.4f, imputed %.4f)"
      % (nk_s, nk_a_new, nk_s / nk_a_new, NK_SWAB_PER_NEW_ALERT_PREV_NARRATED,
         0.8075980392156863))
print("NorthKivu burials/NEW alert  %d/%d = %.4f ; burials/WORKED alert %d/%.0f = %.4f"
      % (nk_bu, nk_a_new, nk_bu / nk_a_new, nk_bu, nk_a_worked, nk_bu / nk_a_worked))
print("NorthKivu backlog: opened the window at %.0f carried in, closed at %.0f postponed"
      " (previous window ENDED at 110 and was GROWING)" % (NK_BACKLOG_OPEN, NK_BACKLOG_CLOSE))
print("Tshopo   swabs/alert         %d/%d = %.4f  (prev %.4f)"
      % (ts_s, ts_a, ts_s / ts_a, TSHOPO_SWAB_PER_ALERT_PREV))
print("Haut-Uele swabs/alert %d/%d (kept OUT of the pool) ; Bas-Uele %d/%d (kept OUT)"
      % (hu_s, hu_a, bu_s, bu_a))
print("POOLED (Ituri+NK+Tshopo), new-alerts-only, NO imputation needed = %.5f"
      % POOL3_NOW)
print("   previous window, NARRATED-DAYS-ONLY basis (the clean chain) = %.5f -> ratio %.5f"
      % (POOL3_PREVW_NARRATED_ONLY, POOL3_NOW / POOL3_PREVW_NARRATED_ONLY))
print("   previous window, IMPUTED headline basis = %.5f -> ratio %.5f (sensitivity only)"
      % (POOL3_PREVW_IMPUTED, POOL3_NOW / POOL3_PREVW_IMPUTED))
print("   Tshopo 22 Dec read at its LOW end (3 alerts) = %.5f ; pool incl Haut-Uele = %.5f"
      % (POOL3_NOW_TSHOPO_LOW, POOL4_NOW))
print("burials/alert, Ituri handled + NK WORKED = %.0f/%.0f = %.5f (prev %.5f, %+.1f%%)"
      % (it_bu + nk_bu, it_a + nk_a_worked, BURIAL_PER_ALERT_NOW, BURIAL_PER_ALERT_PREV,
         100 * (BURIAL_PER_ALERT_NOW / BURIAL_PER_ALERT_PREV - 1)))
print("   uncapped (NK on NEW alerts) %.5f ; NK capped at 1.0 %.5f  [sensitivity]"
      % (BURIAL_PER_ALERT_NOW_RAW, BURIAL_PER_ALERT_NOW_CAPPED))

# --- WHO national burial-completion PER REQUEST (weekly): NO UPDATE, SIXTH ROUND RUNNING ----
WHO_SDB_W46 = (0.904, 1.0)
WHO_SDB_UPDATED_THIS_ROUND = False        # AFRO publications index re-checked at this cutoff:
WHO_AFRO_LATEST_REPORT = 27               # weekly external sitrep 27, data as of 15 Nov 2026
WHO_DECK_SDB_OF_DEATHS = 0.95             # WHO MS deck, 11 Dec: >95% of deaths with an SDB

# --- ZONES WITH NO BURIAL / TESTING SERVICE AT ALL (what every ratio above is blind to) -----
# Every ratio above conditions on an alert having been RAISED and NARRATED by a province that
# was reporting.  A health area with no burial team, no testing and no narration contributes
# NOTHING to either side.  This round, for the first time, the never-alerted stage has three
# INDEPENDENTLY QUANTIFIED instances, so the parameter is raised rather than held.
ZONE_GAP_PREV = 0.10
ZONE_GAP_NOW = 0.12
# (i) KISANGA ISLAND (Makiso-Kisangani, Tshopo): Ebola confirmed only on 26 December 2026
#     after MORE THAN 30 community deaths since late November -- a month-long cluster that
#     generated no confirmed case or death at all.  Response teams reported "fierce
#     opposition" and had not previously been accepted.  (effectiveness_summary idx 195;
#     acceptance_summary idx 260, 262; Actualite.cd / ACP / Radio Okapi, 25-26 Dec 2026.)
KISANGA_UNDETECTED_DEATHS = 30.0
# (ii) PARALLEL SURVEILLANCE IN REBEL-HELD AREAS: Reuters, 24 December 2026, reports the
#      rebel-run response recording 44 cases and 24 deaths for areas the national tally
#      carries as 11 cases and 7 deaths -- local case ratio 4.00, death ratio 3.43, and
#      about three weeks without reconciliation.  (other_findings_summary idx 147.)
REBEL_PARALLEL = {"local_cases": 44.0, "national_cases": 11.0,
                  "local_deaths": 24.0, "national_deaths": 7.0}
REBEL_CASE_RATIO = REBEL_PARALLEL["local_cases"] / REBEL_PARALLEL["national_cases"]
REBEL_DEATH_RATIO = REBEL_PARALLEL["local_deaths"] / REBEL_PARALLEL["national_deaths"]
REBEL_IMPLIED_RHO_RATIO = ((1.0 / REBEL_CASE_RATIO) / (1.0 / REBEL_DEATH_RATIO))
# (iii) INSP'S OWN ALERT-COMPLETENESS STATEMENT, 21 December: no health zone of Bas-Uele
#       reaching 50% of the alerts EXPECTED of it and ITURI reaching 42%; Tshopo at 69%
#       reporting completeness on 23 December.  (context_summary idx 215.)  NOT used as a
#       calibration -- "expected alerts" is a programmatic surveillance target, not an
#       estimate of true deaths -- but it is one-sided evidence that the gap exceeds 0.10.
INSP_EXPECTED_ALERT_COMPLETENESS = {"Ituri_21Dec": 0.42, "BasUele_21Dec_ceiling": 0.50,
                                    "Tshopo_23Dec_reporting": 0.69}
# further in-window structural evidence, recorded and not separately priced:
MAMBASA_BURIAL_ATTACKS = ["2026-12-18 Teturi: burial attacked, six health workers wounded,"
                          " nearby health centre halted its Ebola work",
                          "2026-12-25 Lwemba: two safe-burial agents seriously injured"]
BENI_OICHA_SCREENING_ABANDONED = "2026-12-25"   # entry/exit screening posts, unpaid bonuses
TSHOPO_SDB_OF_COMMUNITY_DEATHS = (46.0, 64.0)   # INSP, 27 Dec (POST-ANCHOR): 71.9%
MORGUE_BENI = (98.0, 26.0)                      # Beni HGR morgue, 18 Dec: 98 bodies / 26 places
BENI_MORGUE_DECONGESTION_23DEC = 36.0           # bodies carried over, IPC-supported, 23 Dec

# --- external bounding readings on rho_out (all carried forward, all external) --------------
REUTERS_BUNIA_OFFICIAL, REUTERS_BUNIA_EXCESS = 707.0, 1077.0
BUNIA_IMPLIED_RHO_D = REUTERS_BUNIA_OFFICIAL / REUTERS_BUNIA_EXCESS
IMPERIAL_REGIONAL_RATIO = 0.34 / 0.46
BUNIA_SCALED_NATIONAL = BUNIA_IMPLIED_RHO_D * IMPERIAL_REGIONAL_RATIO
MONGBWALU_RECORD_REVIEW = 57.0 / 102.0
DALZIEL_2018_BURIAL_SWAB = (0.27, 0.68, 0.83)

# =========================================================================================
# STEP 1d -- national surveillance-throughput indicators of the window (all in-repo)
# =========================================================================================
# The national daily "X samples analysed" headline stopped after 5 December, so the
# test-coverage indicator is built on the ITURI + NORTH KIVU provincial totals, as in the
# previous two rounds.  Days on which BOTH provinces publish an ANALYSED count this window
# are 19, 22, 23, 24 and 25 December (20-21 December publish only positivity breakdowns).
SAMPLES_ITNK = {"2026-12-19": 231 + 292, "2026-12-22": 183 + 321, "2026-12-23": 216 + 309,
                "2026-12-24": 192 + 315, "2026-12-25": 186 + 287}
CASES_ITNK = {}
for k in SAMPLES_ITNK:
    i = WIN_DATES.index(k)
    prev = WIN_START if i == 0 else WIN_DATES[i - 1]
    CASES_ITNK[k] = float(by[k][1]) - float(by[prev][1])
SPC_NOW = sum(SAMPLES_ITNK.values()) / sum(CASES_ITNK.values())
POS_NOW = sum(CASES_ITNK.values()) / sum(SAMPLES_ITNK.values())
SPC_PREV = 9.657243816254416          # last window, same provincial basis (diagnostics)
POS_PREV = 1.0 / SPC_PREV

# post-mortem vs living positivity, the direct evidence that a large share of infections is
# ascertained only at or after death (context_summary idx 265; aggregate indicator only).
POSITIVITY_CONTRAST = {
    "2026-12-19": {"NK_new": 26 / 183, "NK_followup": 20 / 59,
                   "IT_new": 16 / 95, "IT_followup": 9 / 61},
    "2026-12-20": {"NK_new": 31 / 112, "NK_deaths": 20 / 63,
                   "IT_new": 18 / 109, "IT_deaths": 5 / 52},
    "2026-12-21": {"NK_new": 20 / 112, "NK_postmortem": 19 / 61,
                   "IT_new": 9 / 105, "IT_deaths": 6 / 69}}

# the alert cascade: validated -> investigated -> transferred (context_summary idx 215)
SURV = {"2026-12-19": {"validated": 447, "investigated": 356, "transferred": 252},
        "2026-12-20": {"validated": 291, "investigated": 249, "transferred": 135},
        "2026-12-21": {"validated": 493, "investigated": 358, "transferred": 221},
        "2026-12-22": {"validated": 462, "investigated": 393, "transferred": 259},
        "2026-12-23": {"validated": 517, "investigated": 394, "transferred": 232},
        "2026-12-24": {"validated": 585, "investigated": 403, "transferred": 238},
        "2026-12-25": {"validated": 291, "investigated": 231, "transferred": 124}}
INV_NOW = (sum(SURV[k]["investigated"] for k in WIN_DATES)
           / sum(SURV[k]["validated"] for k in WIN_DATES))
INV_PREV = 0.8298951640175853          # last window (13-18 Dec), from the diagnostics
REFER_NOW = (sum(SURV[k]["transferred"] for k in WIN_DATES)
             / sum(SURV[k]["investigated"] for k in WIN_DATES))
REFER_END_TO_END = (sum(SURV[k]["transferred"] for k in WIN_DATES)
                    / sum(SURV[k]["validated"] for k in WIN_DATES))
REFER_PREV = 0.6377343113284434
# the counterweight, unchanged and still strong: the WHO Member State deck's 98.9% of alerts
# investigated in the 21 days to ~2 Dec, on a denominator about eight times wider; and INSP's
# own full funnel, e.g. 5,172 alerts notified on 19 December for 447 (8.6%) validated.
WHO_DECK_ALERTS_INVESTIGATED = (87664.0, 88663.0)
INSP_FUNNEL = {"2026-12-19": (5172, 447), "2026-12-20": (4553, 291),
               "2026-12-21": (5649, 493), "2026-12-22": (5665, 462),
               "2026-12-23": (5949, 517)}

# contact follow-up (context_summary idx 18).  25 December's national figure EXCLUDES North
# Kivu (whose data were not available), so the HEADLINE reading is the six-day
# constant-perimeter mean; the seven-day mean is carried as a sensitivity.
FOLLOWUP_PAIRS = {"2026-12-19": (20494, 25986), "2026-12-20": (21343, 27561),
                  "2026-12-21": (24137, 30712), "2026-12-22": (21385, 26443),
                  "2026-12-23": (24486, 31038), "2026-12-24": (20980, 26150),
                  "2026-12-25": (6502, 7698)}
FOLLOWUP_RATES = {"2026-12-19": 0.789, "2026-12-20": 0.774, "2026-12-21": 0.786,
                  "2026-12-22": 0.809, "2026-12-23": 0.789, "2026-12-24": 0.802,
                  "2026-12-25": 0.845}
FOLLOWUP_FULL_PERIMETER = ["2026-12-19", "2026-12-20", "2026-12-21", "2026-12-22",
                           "2026-12-23", "2026-12-24"]
FOLLOW_NOW = sum(FOLLOWUP_RATES[k] for k in FOLLOWUP_FULL_PERIMETER) / 6.0
FOLLOW_NOW_7D = sum(FOLLOWUP_RATES.values()) / 7.0
FOLLOW_NOW_POOLED = (sum(FOLLOWUP_PAIRS[k][0] for k in FOLLOWUP_FULL_PERIMETER)
                     / sum(FOLLOWUP_PAIRS[k][1] for k in FOLLOWUP_FULL_PERIMETER))
FOLLOW_PREV_RATE_MEAN = 0.7558333333333334        # 13-18 Dec, from the diagnostics
# post-anchor WARNING, recorded and NOT used in the window arithmetic: national follow-up
# fell to 80.0% on 26 December and to 71.2% on 27 December (North Kivu 65.4%, Mutwanga 30.4%).
FOLLOW_POST_ANCHOR = {"2026-12-26": 0.800, "2026-12-27": 0.712}
BENI_FOLLOWUP = {"2026-12-19": 0.55, "2026-12-21": 0.561, "2026-12-23": 0.619,
                 "2026-12-24": 0.633}
BENI_LOST_72H = {"2026-12-19": 1341, "2026-12-21": 2433, "2026-12-23": 2204,
                 "2026-12-24": 1874}

ISOLATION = [by[k][4] for k in WIN_DATES if by[k][4] is not None]

print("\n=== STEP 1d: national surveillance throughput, 19-25 Dec ===")
print("Ituri+NK samples analysed per confirmed case = %.0f/%.0f = %.4f (prev %.4f, %+.1f%%)"
      % (sum(SAMPLES_ITNK.values()), sum(CASES_ITNK.values()), SPC_NOW, SPC_PREV,
         100 * (SPC_NOW / SPC_PREV - 1)))
print("   implied pooled positivity %.4f (prev %.4f)" % (POS_NOW, POS_PREV))
print("investigation of validated alerts %.5f (prev %.5f, %+.1f points)"
      % (INV_NOW, INV_PREV, 100 * (INV_NOW - INV_PREV)))
print("referral of INVESTIGATED suspects %.5f (prev %.5f) ; end-to-end validated->isolated"
      " %.5f (prev 0.52930)" % (REFER_NOW, REFER_PREV, REFER_END_TO_END))
print("contact follow-up, six-day constant perimeter mean %.5f (prev %.5f, %+.1f points);"
      " seven-day mean %.5f ; pooled %.5f"
      % (FOLLOW_NOW, FOLLOW_PREV_RATE_MEAN, 100 * (FOLLOW_NOW - FOLLOW_PREV_RATE_MEAN),
         FOLLOW_NOW_7D, FOLLOW_NOW_POOLED))
print("   POST-ANCHOR warning (not used): %s" % FOLLOW_POST_ANCHOR)
print("suspected cases in isolation (series column), window mean %.0f"
      % (sum(ISOLATION) / len(ISOLATION)))

# =========================================================================================
# STEP 2 -- PRIORS.  Every judgment call is a NAMED parameter, (median, 5th, 95th).
# =========================================================================================

# --- f : the TRUE share of deaths occurring OUTSIDE the treatment/transit-centre network ---
# DERIVED, not typed: f = g + F_OFFSET.  Because rho_out < rho_etc, the OBSERVED community
# share g is a LOWER bound on the true share (the missed deaths are disproportionately the
# outside ones), so the median sits above g.  The offset is CAPPED by the fact that a death
# of a known patient in a non-compliant HEALTH-CARE ESTABLISHMENT is labelled a community
# death but is COUNTED: North Kivu's own alert-origin breakdown put health-care
# establishments at 54.5% of new death alerts last window, and this window its single
# published split puts community deaths at only 40.4% of its alerts (21 December).
F_OFFSET = 0.048                       # HELD for a sixth round
F_MED = round(g_cum + F_OFFSET, 3)
F_LO, F_HI = 0.577, 0.750              # bounds HELD; the upper bound carries the deck's ~70%

# --- rho_etc : capture of deaths INSIDE the treatment/transit-centre network ---------------
# The narration closes exactly on six of seven days; the single 4-unit gap on 24 December is
# the SitRep's own internal arithmetic and is traced to the Ituri line.  HELD.
E_MED, E_LO, E_HI = 0.950, 0.888, 0.988

# --- rho_out : capture of deaths OUTSIDE that network --------------------------------------
# Four explicitly weighted families, then DAMPED toward the previous adopted value.
O_PREV = 0.629
RHO_OUT_DAMP = 0.30         # HELD for a fourth round: the estimand is CUMULATIVE and this
                            # window's 266 deaths are 3.8% of the 7,066 the rate is about;
                            # and one window is not a trend.  It damped a rise two rounds
                            # ago, a fall before that, and a mixed signal now.
RHO_OUT_W_A, RHO_OUT_W_D, RHO_OUT_W_E, RHO_OUT_W_B = 0.40, 0.25, 0.25, 0.10

# A: swab per NEW alert, pooled Ituri+NK+Tshopo, chained on the basis that is clean in BOTH
#    rounds (narrated days only, no imputation on either side).
O_TARGET_A = O_PREV * (POOL3_NOW / POOL3_PREVW_NARRATED_ONLY)
# D: burials per alert, Ituri HANDLED + North Kivu WORKED (backlog-adjusted, see above).
O_TARGET_D = O_PREV * (BURIAL_PER_ALERT_NOW / BURIAL_PER_ALERT_PREV)
# E: zones with NO burial / testing service at all -- RAISED 0.10 -> 0.12 on three newly
#    quantified instances (Kisanga island, the rebel-held parallel tally, INSP's own
#    expected-alert completeness).
O_TARGET_E = O_PREV * (1.0 - ZONE_GAP_NOW) / (1.0 - ZONE_GAP_PREV)
# B: WHO national burial completion PER REQUEST -- no update for a SIXTH round -> HOLD.
O_TARGET_B = O_PREV
O_TARGET = (RHO_OUT_W_A * O_TARGET_A + RHO_OUT_W_D * O_TARGET_D
            + RHO_OUT_W_E * O_TARGET_E + RHO_OUT_W_B * O_TARGET_B)
O_MED = round(O_PREV * (O_TARGET / O_PREV) ** RHO_OUT_DAMP, 3)
O_LO, O_HI = 0.432, 0.800              # bounds HELD for cross-round comparability

# --- resid : residual national reporting loss ----------------------------------------------
# Covers provinces or pillars not transmitting, SUSPECTS NEVER TESTED, and records never
# consolidated into the national series.  EXCLUDES the Ituri harmonisation block, which
# harm_D carries separately, so the two are not double counted.
R_PREV = 0.891
RESID_TEST_ALPHA = 0.30         # samples per case is a PROXY for the width of the net, not a
                                # measurement: a fall in cases raises it mechanically, and a
                                # holiday week depresses throughput as DELAY, not loss.
RESID_INV_ALPHA = 0.30
RESID_W_TEST, RESID_W_FOLLOW, RESID_W_INV = 0.45, 0.25, 0.30
RESID_DAMP = 0.50
loss_prev = 1.0 - R_PREV
resid_test = 1.0 - loss_prev * (SPC_PREV / SPC_NOW) ** RESID_TEST_ALPHA
resid_follow = 1.0 - loss_prev * (1.0 - FOLLOW_NOW) / (1.0 - FOLLOW_PREV_RATE_MEAN)
resid_inv = R_PREV * (INV_NOW / INV_PREV) ** RESID_INV_ALPHA
resid_cal = (RESID_W_TEST * resid_test + RESID_W_FOLLOW * resid_follow
             + RESID_W_INV * resid_inv)
R_MED = round(R_PREV + RESID_DAMP * (resid_cal - R_PREV), 3)
R_LO, R_HI = 0.795, 0.970       # bounds HELD

# --- harm_D : count harmonisation ----------------------------------------------------------
# FIFTY-FIVE reporting days with the +314 Ituri block out of the count, Ituri's organic
# trajectory now +485 past the harmonised figure with no step change on any day, and the
# series reproduced again externally (epiforecasts' own 13,566 confirmed cases at its
# 18 December cut-off; ECDC's 17 December update at 15 December).  The FLOOR therefore stays
# at 0.975, well clear of the 0.9558 a wholly-real block would imply.
# The MEDIAN is CUT 0.998 -> 0.997 on NEW evidence of deaths reported to a parallel system
# and not consolidated into the national count: Reuters, 24 December 2026, 24 deaths recorded
# locally in rebel-held areas against 7 in the national tally, about three weeks without
# reconciliation and WHO saying it is working with the government to reconcile.  17 deaths
# is 0.24% of the anchor, and 7,066/0.997 - 7,066 = 21 deaths.
HM_MED, HM_LO, HM_HI = 0.997, 0.975, 0.9998

# --- pre_D / pre_C : the pre-declaration block (never folded into the confirmed series) ----
PRE_D_BLOCK, PRE_D_BLOCK_LO, PRE_D_BLOCK_HI = 91.1, 24.2, 222.7
PRE_C_BLOCK, PRE_C_BLOCK_LO, PRE_C_BLOCK_HI = 143.6, 39.9, 368.7
PD_MED = round(D_T / (D_T + PRE_D_BLOCK), 3)
PD_HI = round(D_T / (D_T + PRE_D_BLOCK_LO), 3)
PD_LO = round(D_T / (D_T + PRE_D_BLOCK_HI), 3)
PC_MED = round(C_T / (C_T + PRE_C_BLOCK), 3)
PC_HI = round(C_T / (C_T + PRE_C_BLOCK_LO), 3)
PC_LO = round(C_T / (C_T + PRE_C_BLOCK_HI), 3)

# --- c_true : the TRUE case fatality ratio among all SYMPTOMATIC cases ---------------------
# Benchmarks, all external and all unchanged at this cutoff:
#   de Padua & Akhmetzhanov, Emerg Infect Dis 2026;32(10), doi 10.3201/eid3210.261175 --
#     under-ascertainment-ADJUSTED BDBV CFR 31.4% (21.8-42.8) pre-intervention, 25.1%
#     (16.3-34.6) post.  The only benchmark that IS c_true.
#   Izudi & Bajunirwe, J Infect Public Health 2024;17(1):25-34 -- pooled BDBV 32.8%
#     (25.8-40.2).  Boatemaa et al., BMC Infect Dis 9 Jul 2026, 25-51%.  US CDC MMWR
#     11 Jun 2026 25-50% and 10 Sep 2026 32-55%.
#   Internal LOWER anchor, still not refreshed (nine weeks): Africa CDC's end-October
#     health-worker figures, 63/397 = 15.9% -- re-checked on the web at this cutoff, no
#     December health-worker death count published.  Carried by the 0.265 tail.
#   Upper side: epiforecasts' structural INFECTION CFR is 0.46-0.57 (60% CrI), still above
#     the whole published BDBV benchmark range, so it is admitted at the hi bound only.
# HELD at 0.365 [0.265, 0.500] for a TWELFTH round.  The new care-seeking evidence (the IRC
# Beni survey of 18-26 November; Beni's officially acknowledged fall in hospital attendance,
# 27 Dec; MSF on unpaid Butembo relays, 22 Dec) argues c_true is LOWER and the case factor
# therefore UNDERSTATED, but it measures care-seeking, not fatality.
CT_MED, CT_LO, CT_HI = 0.365, 0.265, 0.500

print("\n=== STEP 2: priors (median, 5th, 95th) ===")
print("  f        %.3f [%.3f, %.3f]   (= g %.6f + offset %.3f, DERIVED)"
      % (F_MED, F_LO, F_HI, g_cum, F_OFFSET))
print("  rho_etc  %.3f [%.3f, %.3f]" % (E_MED, E_LO, E_HI))
print("  rho_out  %.3f [%.3f, %.3f]" % (O_MED, O_LO, O_HI))
print("     A swab/new alert  target %.5f (w%.2f)   [pool %.5f / prev %.5f]"
      % (O_TARGET_A, RHO_OUT_W_A, POOL3_NOW, POOL3_PREVW_NARRATED_ONLY))
print("     D burials/alert   target %.5f (w%.2f)   [%.5f / prev %.5f]"
      % (O_TARGET_D, RHO_OUT_W_D, BURIAL_PER_ALERT_NOW, BURIAL_PER_ALERT_PREV))
print("     E zone-service    target %.5f (w%.2f)   [gap %.3f, was %.3f]"
      % (O_TARGET_E, RHO_OUT_W_E, ZONE_GAP_NOW, ZONE_GAP_PREV))
print("     B WHO completion  target %.5f (w%.2f)   [no update, 6th round]"
      % (O_TARGET_B, RHO_OUT_W_B))
print("     weighted target %.5f -> damped^%.2f -> %.3f"
      % (O_TARGET, RHO_OUT_DAMP, O_MED))
print("  resid    %.3f [%.3f, %.3f]" % (R_MED, R_LO, R_HI))
print("     test-coverage leg   %.5f (w%.2f)" % (resid_test, RESID_W_TEST))
print("     contact-follow leg  %.5f (w%.2f)" % (resid_follow, RESID_W_FOLLOW))
print("     investigation leg   %.5f (w%.2f)" % (resid_inv, RESID_W_INV))
print("     calibrated %.5f -> damped x%.2f toward %.3f -> %.3f"
      % (resid_cal, RESID_DAMP, R_PREV, R_MED))
print("  harm_D   %.4f [%.4f, %.4f]" % (HM_MED, HM_LO, HM_HI))
print("  pre_D    %.3f [%.3f, %.3f]   (block %.1f deaths over %.0f cumulative)"
      % (PD_MED, PD_LO, PD_HI, PRE_D_BLOCK, D_T))
print("  pre_C    %.3f [%.3f, %.3f]   (block %.1f cases over %.0f cumulative)"
      % (PC_MED, PC_LO, PC_HI, PRE_C_BLOCK, C_T))
print("  c_true   %.3f [%.3f, %.3f]" % (CT_MED, CT_LO, CT_HI))
print("  CFR_adj  %.4f [%.4f, %.4f] (series basis)" % (CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI))

f = prior_p(F_MED, F_LO, F_HI, N)
rho_etc = prior_p(E_MED, E_LO, E_HI, N)
rho_out = prior_p(O_MED, O_LO, O_HI, N)
resid = prior_p(R_MED, R_LO, R_HI, N)
harm_D = prior_p(HM_MED, HM_LO, HM_HI, N)
pre_D = prior_p(PD_MED, PD_LO, PD_HI, N)
pre_C = prior_p(PC_MED, PC_LO, PC_HI, N)
c_true = prior_p(CT_MED, CT_LO, CT_HI, N)
CFR_adj_series = prior_p(CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, N)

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

# --- external likelihood 1: modelled detection, on the CASE factor 1/rho_C ------------------
#  (a) WHO Member State briefing deck, 11 December 2026
#      (apps.who.int/gb/MSPI/pdf_files/2026/12/Item1_11-12.pdf), modelling attributed to the
#      WHO Collaborating Centre at Imperial College London with INRB; estimates AS OF
#      2 December 2026.  UNCHANGED: the MSPI index was re-checked at this cutoff and the only
#      December Ebola deck is still Item1_11-12.pdf.  It is now 23 DAYS behind the anchor.
#      National patch fit 34% -> 2.941; national single fit 40% -> 2.500; GEOMETRIC MEAN.
#      Denominator is INFECTIONS, so an UPPER bound on the symptomatic-case factor.
#  (b) epiforecasts BVDOutbreakSize (dev build): REFRESHED -- data as of 18 December 2026,
#      page last updated 22 December.  Cumulative INFECTIONS 25,469-30,280 (30% CrI),
#      23,193-33,454 (60%), 19,996-39,907 (90%) against 13,566 confirmed cases ("roughly
#      1.5-2.9 times"); CFR 0.49-0.54 (30%), 0.46-0.57 (60%), 0.40-0.62 (90%).
#  (c) stale official statements, all external and all unchanged, now 110-136 days old.
EXT_C_W_LIVE = 0.70              # HELD
IMPERIAL_DEC_PATCH = (0.34, 0.33, 0.36)
IMPERIAL_DEC_SINGLE = (0.40, 0.39, 0.41)
IMPERIAL_ASOF = "2026-12-02"
IMPERIAL_REGIONS_DEC = {"Ituri (province)": 0.48, "Nord-Kivu (province)": 0.25,
                        "Haut-Uele (province)": 0.62, "Tshopo (province)": 0.43,
                        "Bas-Uele (province)": 0.26}
EPI_INF30 = (25469.0, 30280.0)
EPI_INF60 = (23193.0, 33454.0)
EPI_INF90 = (19996.0, 39907.0)
EPI_CFR60 = (0.46, 0.57)
EPI_CFR90 = (0.40, 0.62)
EPI_CONF_CASES, EPI_CUTOFF, EPI_PAGE_UPDATED = 13566.0, "2026-12-18", "2026-12-22"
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
EXT_C_LO, EXT_C_HI = 1.60, 4.20                 # bounds HELD
EXT_C_TEMPER = 1.0

# --- external likelihood 2: epiforecasts implied DEATH factor, TEMPERED --------------------
# Its target is the REPORTED SERIES, so it is evaluated at 1/rho_D_series.  Centres are
# GEOMETRIC means of the 60% interval (the likelihood is on the log scale); the 90% interval
# gives the bounds.  Deaths are read from the series at the page's own cut-off.
EXT_D_MED = round((_cfr_med * _inf_med) / EPI_CONF_DEATHS, 2)
EXT_D_LO = round((EPI_CFR90[0] * EPI_INF90[0]) / EPI_CONF_DEATHS, 2)
EXT_D_HI = round((EPI_CFR90[1] * EPI_INF90[1]) / EPI_CONF_DEATHS, 2)
# TEMPER CUT 0.32 -> 0.30.  The build has refreshed and its cut-off is fresher in absolute
# terms, but its diagnostics are MIXED rather than better (joint bulk ESS 99 -> 66 and
# divergences 0 -> 2; across all twelve fits the worst R-hat is 1.18 with a lowest bulk ESS
# of 10 and 227 divergences on the onsets fit), and the cut-off is now 7 days behind the
# anchor against 6 last round.  The four structural reasons for tempering at all are
# unchanged: the cumulative infection count is prior-dominated; the structural infection CFR
# still sits above the whole published BDBV benchmark range, so the near-equality of case and
# death ascertainment it implies is an identifying assumption, not a measurement; no
# stream-specific ascertainment fraction is published; and it is not independent of (a)/(b).
EXT_D_TEMPER = 0.30
EPI_DIAGNOSTICS = {"joint_rhat": 1.03, "joint_bulk_ess": 66, "joint_divergences": 2,
                   "all_fits_worst_rhat": 1.18, "all_fits_lowest_bulk_ess": 10,
                   "all_fits_lowest_tail_ess": 13, "onsets_divergences": 227,
                   "prev_round": {"joint_rhat": 1.029, "joint_bulk_ess": 99,
                                  "joint_divergences": 0}}
print("\nexternal CASE likelihood: median %.2f = %.2f x live %.4f + %.2f x stale %.4f;"
      " 90%% [%.2f, %.2f], temper %.2f"
      % (EXT_C_MED, EXT_C_W_LIVE, EXT_C_LIVE, 1 - EXT_C_W_LIVE, EXT_C_STALE,
         EXT_C_LO, EXT_C_HI, EXT_C_TEMPER))
print("  live anchors: WHO/Imperial/INRB deck of 11 Dec (as of %s, UNCHANGED, now %d days"
      " behind the anchor) 1/%.2f and 1/%.2f, geometric mean %.3f ; epiforecasts"
      " (REFRESHED, data to %s) %.3f"
      % (IMPERIAL_ASOF, (d(ANCHOR) - d(IMPERIAL_ASOF)).days, IMPERIAL_DEC_PATCH[0],
         IMPERIAL_DEC_SINGLE[0], IMPERIAL_FACTOR, EPI_CUTOFF, EPI_MULT))
print("external DEATH likelihood from the refreshed build: median %.2f, 90%% [%.2f, %.2f],"
      " temper %.2f (was 2.15 [1.19, 3.90] at 0.32)"
      % (EXT_D_MED, EXT_D_LO, EXT_D_HI, EXT_D_TEMPER))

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
# updates the JOINT distribution: the SAME importance weights marginalise BOTH metrics.
qD = wquantiles(rho_D, w, QS)
qC = wquantiles(rho_C, w, QS)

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
post_rho_out = (post_mix - (1 - F_MED) * E_MED) / F_MED
implied_cases = C_T / qC[iM]
implied_cases_lo = C_T / qC[i95]
implied_cases_hi = C_T / qC[i05]
implied_deaths_er = (D_T / HM_MED) / qD[iM]
implied_deaths_ser = D_T / qD[iM]
implied_cfr = implied_deaths_er / implied_cases
IMPERIAL_INF_AT_ANCHOR = C_T / IMPERIAL_DEC_PATCH[0]
IMPERIAL_INF_AT_ANCHOR_SINGLE = C_T / IMPERIAL_DEC_SINGLE[0]
EPI_INF_AT_ANCHOR = (EPI_INF60[0] * C_T / EPI_CONF_CASES, EPI_INF60[1] * C_T / EPI_CONF_CASES)
implied_ifr = implied_deaths_er / IMPERIAL_INF_AT_ANCHOR
print("\ninternal consistency and coherence:")
print("  rho_out inversion from the CUMULATIVE split = %.4f (window version %.4f) -- a"
      " STANDING TENSION above the prior median %.3f, because the out-of-network pool also"
      " contains deaths of already-known confirmed patients counted without a post-mortem"
      " swab (North Kivu's alert-origin breakdown puts health-care establishments at %.0f%%"
      " of new alerts, and on 21 December only %.1f%% of its alerts were community deaths)."
      "  Reported, not adopted."
      % (inv_cum, inv_win, O_MED, 100 * NK_HCE_SHARE_PREVW, 100 * NK_COMMUNITY_SHARE_21DEC))
print("  posterior closure: rho_D implies channel mix %.4f -> rho_out %.4f at the prior f and"
      " rho_etc (prior median %.3f)" % (post_mix, post_rho_out, O_MED))
print("  implied corrected CASES  %.0f  (90%% %.0f - %.0f)"
      % (implied_cases, implied_cases_lo, implied_cases_hi))
print("  implied corrected DEATHS %.0f on the ever-reported base (%.0f on the series anchor)"
      % (implied_deaths_er, implied_deaths_ser))
print("  implied true CFR among symptomatic cases %.4f -- pooled BDBV benchmark 0.258-0.402"
      % implied_cfr)
print("  epiforecasts 60%% CrI on infections scaled to this anchor: %.0f - %.0f"
      % EPI_INF_AT_ANCHOR)
print("  Imperial 34%% / 40%% applied to this anchor: %.0f / %.0f infections"
      % (IMPERIAL_INF_AT_ANCHOR, IMPERIAL_INF_AT_ANCHOR_SINGLE))
print("  implied infection fatality ratio against Imperial's patch fit = %.4f (must be <="
      " c_true %.3f): %s" % (implied_ifr, CT_MED, "OK" if implied_ifr <= CT_MED else "FAIL"))
print("  Reuters rebel-area parallel tally implies a LOCAL rho_C/rho_D of %.3f against this"
      " model's national %.3f -- a weak, tiny-sample cross-check that does NOT argue for a"
      " wider case/death gap" % (REBEL_IMPLIED_RHO_RATIO, qC[iM] / qD[iM]))
assert implied_ifr <= CT_MED, "implied IFR must not exceed the symptomatic-case CFR"
assert implied_cases < IMPERIAL_INF_AT_ANCHOR, \
    "implied symptomatic cases must sit below Imperial's implied INFECTIONS (patch fit)"
assert implied_cases < IMPERIAL_INF_AT_ANCHOR_SINGLE, \
    "implied symptomatic cases must sit below Imperial's implied INFECTIONS (single fit)"
assert EPI_INF_AT_ANCHOR[0] <= implied_cases <= EPI_INF_AT_ANCHOR[1], \
    "implied symptomatic cases must sit inside the epiforecasts 60% infection CrI"
assert 0.258 <= implied_cfr <= 0.402, "implied true CFR must sit inside the pooled BDBV range"
assert qC[iM] < qD[iM], "cases must be LESS completely ascertained than deaths"

# --- deterministic single-parameter sweeps (printed, not published) -------------------------
print("\ndeterministic single-parameter sweeps (case factor / death factor):")
for name, key, vals in (("c_true", "CT", [CT_LO, 0.314, 0.328, CT_MED, 0.44, CT_HI]),
                        ("rho_out", "O", [O_LO, 0.485, 0.559, O_MED, 0.70, 0.904]),
                        ("resid", "R", [R_LO, 0.85, R_MED, 0.93, R_HI]),
                        ("f", "F", [F_LO, 0.63, F_MED, 0.70, F_HI]),
                        ("harm_D", "HM", [0.955, HM_LO, HM_MED, HM_HI])):
    out = []
    for v in vals:
        rc, rd = det(**{key: v})
        out.append("%.3f -> x%.2f/x%.2f" % (v, 1 / rc, 1 / rd))
    print("  %-8s %s" % (name, " | ".join(out)))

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
        for v in vals:
            if qty == "underreporting_rate":
                assert 0.0 <= v < 1.0, "underreporting_rate must lie in [0,1)"
            if qty == "underreporting_factor":
                assert v >= 1.0, "underreporting_factor must be >= 1"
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
    "anchor_date": ANCHOR, "anchor_cases": C_T, "anchor_deaths": D_T, "crude_cfr": crude,
    "window": WIN_DATES,
    "post_anchor_narrated_not_in_series": POST_ANCHOR_NARRATED,
    "cfr_adj_series_median": CFR_ADJ_MED, "cfr_adj_90": [CFR_ADJ_LO, CFR_ADJ_HI],
    "cfr_adj_ever_reported_median": CFR_ADJ_MED / HM_MED,
    "community_share_window": WIN_SHARE,
    "community_equivalent_increment_series_basis": COM_EQUIV_INC,
    "cumulative_community_equivalent_share_g": g_cum,
    "g_previous": G_PREV,
    "g_external_corroboration": {
        "north_kivu_25Nov": NK_OUTSIDE_SHARE,
        "africa_cdc_5Nov_floor": AFRICACDC_OUTSIDE_SHARE_5NOV,
        "who_dg_9Dec": WHO_DG_OUTSIDE_SHARE_9DEC,
        "who_20_21Dec": WHO_DG_OUTSIDE_SHARE_21DEC,
        "who_member_state_deck_11Dec": WHO_DECK_COMMUNITY_DEATH_SHARE,
        "mandima_14Dec": MANDIMA_COMMUNITY_DEATHS[0] / MANDIMA_COMMUNITY_DEATHS[1],
        "msf_butembo_22Dec": MSF_BUTEMBO_SHARE_22DEC,
        "north_kivu_alert_origin_prev_window": NK_ALERT_ORIGIN,
        "north_kivu_hce_share_prev_window": NK_HCE_SHARE_PREVW,
        "north_kivu_community_share_of_alerts_21Dec": NK_COMMUNITY_SHARE_21DEC},
    "death_narration_gap_units": death_gap, "case_narration_gap_units": case_gap,
    "narration_test_national_swabs": nat_swabs,
    "narration_test_failing_days": FAIL_DAYS,
    "province_screen_under_narrating_days": SCR,
    "harmonisation_block_deaths": HARM_BLOCK,
    "harmonisation_days_out": HARM_DAYS_OUT,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
    "ituri_cumulative_deaths_at_anchor": ITURI_CUM_D_ANCHOR,
    "ituri_past_harmonised_figure": ITURI_PAST_HARMONISED,
    "ituri_confirmed_cfr_at_anchor": ITURI_CFR_ANCHOR,
    "ituri_swab_per_handled_alert": it_s / it_a,
    "ituri_swab_per_handled_alert_prev": ITURI_SWAB_PER_HANDLED_ALERT_PREV,
    "ituri_swab_per_new_alert": it_s / it_a_new,
    "ituri_safeburial_per_handled_alert": it_bu / it_a,
    "ituri_safeburial_per_handled_alert_prev": ITURI_BURIAL_PER_HANDLED_ALERT_PREV,
    "north_kivu_swab_per_new_alert": nk_s / nk_a_new,
    "north_kivu_swab_per_new_alert_prev_narrated": NK_SWAB_PER_NEW_ALERT_PREV_NARRATED,
    "north_kivu_safeburial_per_new_alert": nk_bu / nk_a_new,
    "north_kivu_safeburial_per_worked_alert": nk_bu / nk_a_worked,
    "north_kivu_backlog_open_close": [NK_BACKLOG_OPEN, NK_BACKLOG_CLOSE],
    "north_kivu_postponed_alerts": NK_POSTPONED,
    "haut_uele_swab_per_alert": hu_s / hu_a,
    "tshopo_swab_per_alert": ts_s / ts_a,
    "bas_uele_swab_per_alert": (bu_s / bu_a) if bu_a else None,
    "pooled_swab_per_new_alert_now": POOL3_NOW,
    "pooled_swab_per_new_alert_tshopo_low": POOL3_NOW_TSHOPO_LOW,
    "pooled_swab_per_new_alert_incl_haut_uele": POOL4_NOW,
    "pooled_prev_narrated_only": POOL3_PREVW_NARRATED_ONLY,
    "pooled_prev_imputed_headline": POOL3_PREVW_IMPUTED,
    "burial_per_alert_now_backlog_adjusted": BURIAL_PER_ALERT_NOW,
    "burial_per_alert_now_raw": BURIAL_PER_ALERT_NOW_RAW,
    "burial_per_alert_now_capped": BURIAL_PER_ALERT_NOW_CAPPED,
    "burial_per_alert_prev": BURIAL_PER_ALERT_PREV,
    "who_national_burial_completion_wk46_carried": WHO_SDB_W46[0],
    "who_burial_completion_updated_this_round": WHO_SDB_UPDATED_THIS_ROUND,
    "who_afro_latest_weekly_report": WHO_AFRO_LATEST_REPORT,
    "zone_service_gap": {"zone_gap_parameter": ZONE_GAP_NOW,
                         "zone_gap_previous": ZONE_GAP_PREV,
                         "kisanga_undetected_community_deaths": KISANGA_UNDETECTED_DEATHS,
                         "rebel_parallel_tally": REBEL_PARALLEL,
                         "rebel_case_ratio": REBEL_CASE_RATIO,
                         "rebel_death_ratio": REBEL_DEATH_RATIO,
                         "insp_expected_alert_completeness":
                             INSP_EXPECTED_ALERT_COMPLETENESS,
                         "mambasa_burial_attacks": MAMBASA_BURIAL_ATTACKS,
                         "beni_oicha_screening_abandoned": BENI_OICHA_SCREENING_ABANDONED,
                         "tshopo_sdb_of_community_deaths_27Dec":
                             list(TSHOPO_SDB_OF_COMMUNITY_DEATHS),
                         "beni_morgue_bodies_vs_places": list(MORGUE_BENI)},
    "external_bounds_on_rho_out": {
        "bunia_implied_local_upper_bound": BUNIA_IMPLIED_RHO_D,
        "bunia_scaled_national": BUNIA_SCALED_NATIONAL,
        "mongbwalu_record_review": MONGBWALU_RECORD_REVIEW,
        "dalziel_2018": list(DALZIEL_2018_BURIAL_SWAB)},
    "samples_per_confirmed_case": SPC_NOW, "samples_per_confirmed_case_prev": SPC_PREV,
    "implied_pooled_positivity": POS_NOW, "implied_pooled_positivity_prev": POS_PREV,
    "positivity_contrast_postmortem_vs_living": POSITIVITY_CONTRAST,
    "investigation_of_validated": INV_NOW, "investigation_prev": INV_PREV,
    "referral_of_investigated": REFER_NOW, "referral_prev": REFER_PREV,
    "end_to_end_validated_to_isolated": REFER_END_TO_END,
    "insp_alert_funnel": INSP_FUNNEL,
    "contact_followup_6d_constant_perimeter": FOLLOW_NOW,
    "contact_followup_7d_mean": FOLLOW_NOW_7D,
    "contact_followup_pooled": FOLLOW_NOW_POOLED,
    "contact_followup_prev": FOLLOW_PREV_RATE_MEAN,
    "contact_followup_post_anchor": FOLLOW_POST_ANCHOR,
    "beni_followup": BENI_FOLLOWUP, "beni_lost_to_followup_72h": BENI_LOST_72H,
    "priors": {"f": [F_MED, F_LO, F_HI], "f_offset": F_OFFSET,
               "rho_etc": [E_MED, E_LO, E_HI],
               "rho_out": [O_MED, O_LO, O_HI],
               "rho_out_targets": {"A_swab_per_new_alert": O_TARGET_A,
                                   "D_burials_per_alert": O_TARGET_D,
                                   "E_zone_service_gap": O_TARGET_E,
                                   "B_who_completion_hold": O_TARGET_B,
                                   "weights": [RHO_OUT_W_A, RHO_OUT_W_D, RHO_OUT_W_E,
                                               RHO_OUT_W_B],
                                   "weighted": O_TARGET, "damp": RHO_OUT_DAMP,
                                   "previous": O_PREV},
               "resid": [R_MED, R_LO, R_HI],
               "resid_legs": {"test": resid_test, "follow": resid_follow,
                              "investigation": resid_inv,
                              "weights": [RESID_W_TEST, RESID_W_FOLLOW, RESID_W_INV],
                              "calibrated": resid_cal, "damp": RESID_DAMP,
                              "previous": R_PREV,
                              "alpha_test": RESID_TEST_ALPHA,
                              "alpha_inv": RESID_INV_ALPHA},
               "harm_D": [HM_MED, HM_LO, HM_HI],
               "pre_D": [PD_MED, PD_LO, PD_HI], "pre_C": [PC_MED, PC_LO, PC_HI],
               "c_true": [CT_MED, CT_LO, CT_HI],
               "cfr_adj_series": [CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI]},
    "external_case_likelihood": {"median": EXT_C_MED, "lo": EXT_C_LO, "hi": EXT_C_HI,
                                 "temper": EXT_C_TEMPER, "live_weight": EXT_C_W_LIVE,
                                 "live": EXT_C_LIVE, "stale": EXT_C_STALE,
                                 "imperial_factor": IMPERIAL_FACTOR,
                                 "imperial_asof": IMPERIAL_ASOF,
                                 "imperial_regions": IMPERIAL_REGIONS_DEC,
                                 "epiforecasts_multiplier": EPI_MULT,
                                 "epiforecasts_cutoff": EPI_CUTOFF,
                                 "epiforecasts_page_updated": EPI_PAGE_UPDATED},
    "external_death_likelihood": {"median": EXT_D_MED, "lo": EXT_D_LO, "hi": EXT_D_HI,
                                  "temper": EXT_D_TEMPER,
                                  "epiforecasts_diagnostics": EPI_DIAGNOSTICS},
    "posterior": {"ess": ess, "n_draws": N, "seed": SEED,
                  "rho_C_quantiles": qC, "rho_D_quantiles": qD,
                  "rho_C_quantiles_unweighted": qC_unw,
                  "rho_D_quantiles_unweighted": qD_unw,
                  "deterministic_rho_C": det_rc, "deterministic_rho_D": det_rd},
    "implied": {"cases": implied_cases, "cases_90": [implied_cases_lo, implied_cases_hi],
                "deaths_ever_reported": implied_deaths_er,
                "deaths_series_basis": implied_deaths_ser,
                "true_cfr_symptomatic": implied_cfr,
                "infection_fatality_vs_imperial_patch": implied_ifr,
                "imperial_infections_at_anchor": IMPERIAL_INF_AT_ANCHOR,
                "epiforecasts_infections_at_anchor": list(EPI_INF_AT_ANCHOR)},
    "inversion_cross_checks": {"cumulative": inv_cum, "window": inv_win,
                               "posterior_closure_rho_out": post_rho_out},
}
with open(DIAG_JSON, "w") as fh:
    json.dump(diag, fh, indent=1, default=str)
print("wrote %s and %s" % (CFR_JSON, DIAG_JSON))
