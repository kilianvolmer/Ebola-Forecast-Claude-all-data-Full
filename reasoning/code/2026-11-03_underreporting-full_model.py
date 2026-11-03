#!/usr/bin/env python3
# =========================================================================================
# UNDERREPORTING (ASCERTAINMENT) NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-11-03 ; information cutoff 2026-11-03T00:00Z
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
#   (c') NEW THIS ROUND -- the COUNT-HARMONISATION term harm_D.  The series is the reference
#       for all counts, but INSP published on 30 Oct (SitRep N.169) a retrospective
#       harmonisation adding 314 Ituri deaths and then withdrew it on 31 Oct (SitRep N.170).
#       harm_D = (series cumulative deaths) / (cumulative deaths EVER reported) <= 1 carries
#       that dispute.  Because the estimand's numerator is "EVER reported", the CSV carries
#       rho_D on the ever-reported basis; harm_D is used ONLY to (i) put CFR_adj on the same
#       ever-reported basis and (ii) convert back to the series basis for the implied totals
#       and for the external death likelihood, whose target is the reported series.  harm_D
#       CANCELS out of rho_C exactly, as it must -- the harmonisation did not touch the case
#       count -- which is an internal check printed below.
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
CFR_JSON = os.path.join(CODE, "2026-11-03_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-11-03_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-11-03_full.csv")

FORECAST_DATE = "2026-11-03"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-11-03T00:00Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261103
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
print("central CFR_adj (SERIES basis) = %.4f  (range %.4f - %.4f over 3-10 d mean delay)"
      % (CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI))

# --- anchor-window arithmetic closure of the community / intra-CTE death split -------------
# INSP SitRep N.164-N.170 (reporting days 25-31 Oct 2026) as narrated in
# data/spread-summaries/spread_summary.json row 0.  Every split is published for every one of
# the seven days, so NOTHING is imputed.
SPLIT = {"2026-10-25": (40, 6), "2026-10-26": (28, 13), "2026-10-27": (20, 12),
         "2026-10-28": (18, 14), "2026-10-29": (20, 14), "2026-10-30": (23, 9),
         "2026-10-31": (26, 19)}
CASE_NEW = {"2026-10-25": 96, "2026-10-26": 81, "2026-10-27": 52, "2026-10-28": 78,
            "2026-10-29": 77, "2026-10-30": 63, "2026-10-31": 53}
by = {x[0]: x for x in use}
WIN_START_D = float(by["2026-10-24"][2])
WIN_START_C = float(by["2026-10-24"][1])
com_win = sum(SPLIT[k][0] for k in SPLIT)
cte_win = sum(SPLIT[k][1] for k in SPLIT)
tot_win = com_win + cte_win
print("\nanchor-window closure (25-31 Oct) of the daily community / intra-CTE death split:")
print("  community %d + intra-CTE %d = %d  against the series increment %.0f -> %.0f = %.0f"
      % (com_win, cte_win, tot_win, WIN_START_D, D_T, D_T - WIN_START_D))
death_gap = int(abs(tot_win - (D_T - WIN_START_D)))
assert death_gap == 0, "narrated death split must close exactly against the series"
case_gap = int(abs(sum(CASE_NEW.values()) - (C_T - WIN_START_C)))
print("  narrated new confirmed cases %d against the series increment %.0f (gap %d, on 28 Oct:"
      " SitRep N.167 narrates 78 while the cumulative advances by 81)"
      % (sum(CASE_NEW.values()), C_T - WIN_START_C, case_gap))
assert case_gap <= 3
WIN_SHARE = com_win / tot_win

# Cumulative community-equivalent share g, carried forward from the 2026-10-27 run's
# g = 0.6115936585211529 at 4,841 deaths
# (reasoning/code/2026-10-27_underreporting-full_diagnostics.json).
G_PREV_SHARE, G_PREV_D = 0.6115936585211529, 4841.0
g_cum = (G_PREV_SHARE * G_PREV_D + com_win) / D_T
print("anchor-window (25-31 Oct) community share of confirmed deaths: %d/%d = %.4f  "
      "(19-24 Oct 0.6000; 11-18 Oct 0.6466; 4-10 Oct 0.6441; 27 Sep-2 Oct 0.7039)"
      % (com_win, tot_win, WIN_SHARE))
print("cumulative community-equivalent share g = %.4f at %.0f deaths  (0.6116 at 4,841)"
      % (g_cum, D_T))

# --- THE 29 OCTOBER ITURI DATA HARMONISATION, PUBLISHED AND THEN WITHDRAWN -----------------
# data/spread-summaries/spread_summary.json rows 0-1 and data/context-summaries/
# context_summary.json (Ituri Province).  SitRep N.169 (reporting day 30 Oct) states that a
# harmonisation carried out on 29 Oct between the national Data Management pillar and Ituri's
# provincial MVE-BDBV incident management team affected 97% of the province's health zones and
# raised Ituri's cumulative deaths 3,436 -> 3,750 (highlights; 3,769 in the provincial table),
# taking the national cumulative to 5,372 (CFR 51.6%).  SitRep N.170 (31 Oct) then publishes
# Ituri at 3,483 and the nation at 5,103 (CFR 48.8%) -- i.e. exactly the pre-harmonisation
# trajectory, the +314 block withdrawn.  The repo series follows N.170.  Africa CDC's brief of
# 1 Nov 2026 still carries 3,750 and 51.6%.  The dispute is therefore live and quantified.
HARM_ITURI_PRE, HARM_ITURI_POST = 3436.0, 3750.0
HARM_BLOCK = HARM_ITURI_POST - HARM_ITURI_PRE
HARM_NAT_30OCT = 5372.0
SERIES_TRAJ_30OCT = float(by["2026-10-29"][2]) + sum(SPLIT["2026-10-30"])
print("\n29 Oct Ituri harmonisation: block = %.0f deaths (3,436 -> 3,750); national harmonised"
      " total of 30 Oct %.0f vs series trajectory %.0f (difference %.0f)"
      % (HARM_BLOCK, HARM_NAT_30OCT, SERIES_TRAJ_30OCT, HARM_NAT_30OCT - SERIES_TRAJ_30OCT))
assert abs((HARM_NAT_30OCT - SERIES_TRAJ_30OCT) - HARM_BLOCK) < 1e-9
EVER_D_IF_REAL = D_T + HARM_BLOCK
HARM_RATIO_IF_REAL = D_T / EVER_D_IF_REAL
print("if the block is real, ever-reported deaths at the anchor = %.0f and the series carries"
      " %.4f of them" % (EVER_D_IF_REAL, HARM_RATIO_IF_REAL))

# --- direct swab-per-death-alert measurements in the anchor window (all in-repo) ------------
# INSP daily safe-burial reporting, data/npi-summaries/npi_summary.json (Ituri row idx 4;
# North Kivu / South Kivu row idx 70; Haut-Uele and Tshopo rows in the same file).
# Neither Ituri nor North Kivu published burial/swab counts for 25 Oct (SitRep N.164), so the
# measured window for the swab ratios is 26-31 Oct.  Alert denominators INCLUDE alerts carried
# over from the previous day in both provinces this window (N.167 states it explicitly for
# North Kivu: "71 alerts (36 postponed from the previous day)"), which is the Ituri convention
# used in every previous round but a CHANGE for North Kivu, whose earlier rounds counted NEW
# alerts only.  Flagged, and both readings are reported.
ITURI_SWAB = {"2026-10-26": (40, 84), "2026-10-27": (58, 72), "2026-10-28": (58, 93),
              "2026-10-29": (40, 68), "2026-10-30": (56, 83), "2026-10-31": (59, 91)}
ITURI_SDB = {"2026-10-26": (46, 84), "2026-10-27": (44, 72), "2026-10-28": (66, 93),
             "2026-10-29": (47, 68), "2026-10-30": (60, 83), "2026-10-31": (66, 91)}
# bodies REACHED denominator (published 30-31 Oct only this window)
ITURI_BODIES = {"2026-10-30": (56, 69), "2026-10-31": (59, 78)}
NK_SWAB = {"2026-10-26": (55, 108), "2026-10-27": (57, 89), "2026-10-28": (67, 71),
           "2026-10-29": (47, 47), "2026-10-30": (51, 51), "2026-10-31": (59, 79)}
NK_POSTPONED = [37, 40, 40, 42, 48]          # burials carried to the next day, 27-31 Oct
HU_SWAB = {"2026-10-25": (3, 3), "2026-10-27": (3, 3), "2026-10-28": (6, 7),
           "2026-10-29": (7, 7), "2026-10-30": (4, 5)}
TSHOPO_SWAB = {"2026-10-26": (2, 10), "2026-10-27": (1, 10), "2026-10-28": (0, 6),
               "2026-10-29": (0, 11)}
it_s = sum(v[0] for v in ITURI_SWAB.values())
it_a = sum(v[1] for v in ITURI_SWAB.values())
it_b = sum(v[0] for v in ITURI_SDB.values())
it_ba = sum(v[1] for v in ITURI_SDB.values())
it_bs = sum(v[0] for v in ITURI_BODIES.values())
it_bd = sum(v[1] for v in ITURI_BODIES.values())
nk_s = sum(v[0] for v in NK_SWAB.values())
nk_a = sum(v[1] for v in NK_SWAB.values())
hu_s = sum(v[0] for v in HU_SWAB.values())
hu_a = sum(v[1] for v in HU_SWAB.values())
ts_s = sum(v[0] for v in TSHOPO_SWAB.values())
ts_a = sum(v[1] for v in TSHOPO_SWAB.values())
POOL4_S, POOL4_A = it_s + nk_s + hu_s + ts_s, it_a + nk_a + hu_a + ts_a
print("Ituri swab/alert 26-31 Oct      : %d/%d = %.4f  (19-24 Oct 0.6682; 11-18 Oct 0.7215)"
      % (it_s, it_a, it_s / it_a))
print("Ituri swab/BODY REACHED (30-31) : %d/%d = %.4f  (19-21 Oct 0.7714; 11-18 Oct 0.8040)"
      % (it_bs, it_bd, it_bs / it_bd))
print("Ituri safe-burial/alert         : %d/%d = %.4f  (19-24 Oct 0.6628)"
      % (it_b, it_ba, it_b / it_ba))
print("North Kivu swab/alert (backlog-inclusive) : %d/%d = %.4f  (comparable 19-22 Oct "
      "swab/EXPECTED 0.5440; new-alert measure 19-24 Oct 0.9476)" % (nk_s, nk_a, nk_s / nk_a))
print("  North Kivu burials postponed to the next day, 27-31 Oct: %s (mean %.1f/day)"
      % (NK_POSTPONED, sum(NK_POSTPONED) / len(NK_POSTPONED)))
print("Haut-Uele swab/alert            : %d/%d = %.4f" % (hu_s, hu_a, hu_s / hu_a))
print("Tshopo swab/alert               : %d/%d = %.4f  (provincial decree not implemented)"
      % (ts_s, ts_a, ts_s / ts_a))
print("FOUR-PROVINCE POOLED swab/alert : %d/%d = %.4f  (two-province pooled 19-24 Oct 0.7985)"
      % (POOL4_S, POOL4_A, POOL4_S / POOL4_A))

# --- national surveillance-throughput indicators of the window (context only, in-repo) ------
# context_summary.json / spread_summary.json: samples analysed and positives, alerts notified,
# validated suspects, investigation, referral and contact follow-up.
SAMPLES = [479, 383, 474, 488, 430, 439, 421]          # 25-31 Oct
POSITIVES = [96, 81, 52, 78, 77, 63, 53]
ALERTS = [4203, 3990]                                   # 26, 27 Oct (full-coverage days)
VALIDATED = [249, 581, 632, 465]                        # 25, 26, 27, 30 Oct
INVESTIGATED = [142, 557, 614, 366]
TRANSFERRED = [111, 293, 320, 212]
FOLLOWUP_PCT = [81.6, 84.5, 85.4, 87.2, 84.5, 85.8, 86.6]
ISOLATION = [999, 936, 1052, 1101, 1002, 980]           # series column, 26-31 Oct
print("\nnational samples/day %.1f (19-24 Oct 510.5, %+.1f%%); pooled positivity %.1f%% "
      "(19-24 Oct 13.8%%, 11-18 Oct 16.1%%)"
      % (sum(SAMPLES) / len(SAMPLES), 100 * (sum(SAMPLES) / len(SAMPLES) / 510.5 - 1),
         100 * sum(POSITIVES) / sum(SAMPLES)))
print("alerts/day %.0f on the two full-coverage days (19-24 Oct 3,703); validated suspects/day"
      " %.0f on the four days published (521)"
      % (sum(ALERTS) / len(ALERTS), sum(VALIDATED) / len(VALIDATED)))
print("investigation of validated suspects %.1f%% (19-24 Oct 92.6%%), %d suspects left "
      "uninvestigated on those four days"
      % (100 * sum(INVESTIGATED) / sum(VALIDATED), sum(VALIDATED) - sum(INVESTIGATED)))
print("referral of investigated suspects %.1f%% (19-24 Oct 54.9%%); contact follow-up %.1f%% "
      "(19-24 Oct 84.5%%)" % (100 * sum(TRANSFERRED) / sum(INVESTIGATED),
                              sum(FOLLOWUP_PCT) / len(FOLLOWUP_PCT)))
print("suspected cases in isolation (series) %.0f/day against 1,053 over 19-24 Oct (%+.1f%%)"
      % (sum(ISOLATION) / len(ISOLATION), 100 * (sum(ISOLATION) / len(ISOLATION) / 1052.833 - 1)))

# =========================================================================================
# STEP 2 -- PRIORS.  Each is a named judgment call; the evidence is in the comment above it.
# =========================================================================================
# -----------------------------------------------------------------------------------------
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   OBSERVED cumulative community-equivalent share at this anchor g = 0.6145 (computed above).
#   THE INCIDENT SHARE REBOUNDED: 175/262 = 66.8% for 25-31 Oct, against 60.0% (19-24 Oct),
#   64.7% (11-18 Oct), 64.4% (4-10 Oct), 70.4% (27 Sep-2 Oct), 62.9% (20-26 Sep), 61.7%
#   (13-18 Sep), 68.3% (7-12 Sep) and 76.0% (31 Aug-5 Sep).  Last round's fall to 60.0% was
#   therefore noise, exactly as this model assumed when it refused to chase it; the nine-window
#   mean is 0.661.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (the missed
#   deaths are disproportionately the outside ones), so the median sits ABOVE g.  THE OFFSET IS
#   HELD AT +0.048: the counterweight is unchanged in kind -- a death of a KNOWN patient cared
#   for outside a standards-compliant structure is labelled a community death but is COUNTED,
#   not missed.
#   Pushing f UP this round:
#     * the Bafwasende (Tshopo) collapse puts patients outside care by force: two confirmed
#       cases escaped on 26 Oct and were still unfound on 30 Oct, when a building of the
#       Bafwasende treatment centre was BURNT DOWN, after a nurse had been killed by a mob
#       there on 25 Oct; a confirmed case at Rekapi refused transfer on 29 Oct;
#     * Nord-Ubangi's confirmed escapee from the Wapinda general referral hospital was still
#       out on 25 Oct and the province still has neither treatment centre nor isolation unit;
#     * five of Ituri's 98 treatment-centre exits on 30 Oct were discharges without medical
#       advice, and three of four live alerts validated at the Bela point of control that day
#       refused transfer collectively;
#     * a WHO figure relayed by IRC (21 Oct 2026) still puts North Kivu community deaths at 86%
#       of Ebola deaths there, far above INSP's own national 66.8%.
#   Net: g 0.6116 -> 0.6145 and the offset held at +0.048, so f 0.660 -> 0.662; the lower bound
#   is brought back in 0.570 -> 0.575 because the 60.0% reading reversed within a week.
F_MED, F_LO, F_HI = 0.662, 0.575, 0.750
f = prior_p(F_MED, F_LO, F_HI, N)

# -----------------------------------------------------------------------------------------
# rho_etc : capture of deaths INSIDE the treatment / transit network.
#   Deaths there are counted patient by patient and reconciled daily, and this window the
#   narrated community / intra-CTE split closes EXACTLY against the series on all seven days
#   (175 + 87 = 262 = 5,103 - 4,841), better than last round's one-unit gap.
#   Residual loss keeping the median below 1:
#     * RECORDS CAN NOW BE DESTROYED: a building of the Bafwasende treatment centre was burnt
#       down on 30 Oct and the health zone had already been unable to transmit its data on
#       25 Oct after a nurse was murdered there.
#     * Absconding persists across provinces (Bafwasende x2 unfound for six days, Nord-Ubangi,
#       Rekapi refusal) and North Kivu's case-management data completeness was only 71% on
#       31 Oct, while Tshopo's case-management data are not entered in DHIS2 at all.
#   NOTE the mechanism: over-saturation, non-compliant care and ABSCONDING raise f; they do NOT
#   lower rho_etc, because a death of a known, admitted patient is still counted.  rho_etc
#   moves only on the small residue of in-network deaths that never reach the national series.
#   Net: median HELD at 0.950; the lower bound is widened 0.890 -> 0.888 for the Bafwasende
#   fire and Tshopo's absence from DHIS2.
E_MED, E_LO, E_HI = 0.950, 0.888, 0.988
rho_etc = prior_p(E_MED, E_LO, E_HI, N)

# -----------------------------------------------------------------------------------------
# rho_out : capture of deaths OUTSIDE the network (death alert -> post-mortem swab -> confirmed)
#    (a) Ituri swabs per safe-burial death alert, 26-31 Oct: 311/491 = 0.633, DOWN for the
#        SECOND window running (0.722 -> 0.668 -> 0.633).
#    (a') Ituri swabs per BODY REACHED (the narrower denominator, published 30-31 Oct):
#        115/147 = 0.782, essentially flat on 0.771.
#    (a'') Ituri safe-burials per alert 329/491 = 0.670, flat on 0.663.
#    (a''') North Kivu swabs per alert 336/445 = 0.755 on a denominator that now INCLUDES the
#        carried-over backlog (SitRep N.167 states it).  Against the comparable backlog-
#        inclusive measure of 0.544 (19-22 Oct) that is a clear IMPROVEMENT; against the
#        new-alert measure of 0.948 it is a fall.  The province's backlog did not clear:
#        37, 40, 40, 42 and 48 burials were postponed to the following day over 27-31 Oct.
#    (a'''') Haut-Uele 23/25 = 0.920, the best in the country.
#    (a''''') TSHOPO HAS ESSENTIALLY STOPPED SWABBING: 3/37 = 0.081 over 26-29 Oct (seven of
#        ten bodies unswabbed on 26 Oct, nine of ten on 27 Oct, none of six on 28 Oct because
#        "the recommendations of the provincial decree were not implemented", no burial at all
#        on 29 Oct), and Bas-Uele carried out no safe burial on 29, 30 or 31 Oct, its teams
#        struck at Buta, Ganga and Viadana.  Both provinces are small but both are growing.
#    (a'''''') FOUR-PROVINCE POOLED swab/alert = 673/998 = 0.674 against a two-province pooled
#        0.799 last round -- the single best measured number of the window, with the
#        denominator-convention caveat above.
#    (b) cumulative internal-consistency inversion
#        rho_out/rho_etc = [g/(1-g)]*[(1-f)/f] -> rho_out = 0.773 (printed below).
#    (c) floor -- this outbreak's own retrospective record review (Mongbwalu): 57 of 102 true
#        deaths notified = 0.559.
#    (d) WHO's national safe-burial COMPLETION figure (external situation report 23, data to
#        19 Oct: requests ~180/day in October, completion rising from ~81% to 95%) was NOT
#        refreshed; it is now 12 days stale and flatly inconsistent with the provincial
#        numbers above, so it holds the UPPER tail open and does not move the median.
#   THE NEVER-ALERTED STAGE remains the larger, unmeasured loss, and one new neighbourhood-
#   scale observation speaks to it directly: community leaders of the Bankoko quarter of Bunia
#   counted 26 deaths in the three weeks to 28 Oct that health authorities did not confirm
#   (Radio Okapi, 29 Oct 2026) -- single outlet, unquantified denominator, so directional only.
#   Pulling DOWN further: resistance to safe burials at Bambu, Mangala and Mandima (26 Oct);
#   a community refusing the activation of points of control at Bolebole (28 Oct); burial teams
#   again escorted in North Kivu; screening refusals of 15% in Sud-Ubangi (30 Oct).
#   External benchmark on the same measurement (Dalziel et al. 2018, burial-swab records):
#   0.27-0.68 early, >=0.83 by about six months.
#   Net: a SMALL further cut 0.635 -> 0.630 on Ituri's second consecutive fall, the four-
#   province pooled 0.674 and Tshopo's near-total stop, held back from a larger cut by North
#   Kivu's improvement on the comparable measure and by Haut-Uele's 0.920.  The lower bound is
#   widened 0.450 -> 0.445; the upper bound comes in 0.790 -> 0.785.
O_MED, O_LO, O_HI = 0.630, 0.445, 0.785
rho_out = prior_p(O_MED, O_LO, O_HI, N)

# -----------------------------------------------------------------------------------------
# resid : residual NATIONAL reporting loss -- everything the two-channel split above does not
#   already capture (provinces or pillars not transmitting, suspects never tested, records
#   never consolidated into the national series).  It EXCLUDES the 29 Oct Ituri harmonisation
#   block, which harm_D carries separately, so the two are not double counted.
#   DETERIORATING, and this reverses last round's rise:
#     * THE TESTING SIGNAL FLIPPED BACK.  Samples analysed 479, 383, 474, 488, 430, 439 and 421
#       (mean 444.9/day, -12.9% on 510.5) while pooled positivity ROSE 13.8% -> 16.1%.  A
#       narrower net at a higher yield is the exact reverse of last round's wider-net-lower-
#       yield signal, which was the single reason the median was raised then.
#     * THE EPICENTRE WENT DARK FOR A DAY.  On 25 Oct every one of Ituri's alert indicators --
#       received, verified, validated, investigated, transferred -- was carried as "not
#       available" and the province transmitted no contact-follow-up data either, so the
#       province holding 70.8-71.7% of the country's confirmed cases contributed no measure of
#       detection at all; the national contact denominator collapsed 37,552 -> 19,853 that day.
#     * INVESTIGATION OF VALIDATED SUSPECTS FELL: 57.0% (25 Oct), 95.9%, 97.2% and 78.7%
#       (30 Oct), pooled 87.1% against 92.6% over 19-24 Oct, leaving 248 validated suspects
#       uninvestigated on those four days alone.
#     * PROVINCIAL AND PILLAR COVERAGE OF THE NATIONAL TABLES SHRANK FURTHER: Sud-Ubangi and
#       Nord-Ubangi both absent from the alert table on 27, 29 and 31 Oct; Tshopo's case-
#       management data not entered in DHIS2 (31 Oct); North Kivu's case-management
#       completeness 71%; only four to five of Haut-Uele's seven health zones transmitting
#       infection-prevention data on 28-31 Oct, with its security pillar silent on 31 Oct; no
#       continuity-of-care data from Haut-Uele, Bas-Uele or Sud-Ubangi on several days; and
#       three live alerts validated at the Zongo crossing explicitly OUTSIDE the national
#       monitoring table because the point of control is "not yet operational" (29 Oct).
#     * VIOLENCE AND STRIKES NOW SUSPEND REPORTING, NOT JUST ACTIVITY: a nurse was murdered by
#       a mob at Bafwasende on 25 Oct and the health zone could not transmit its data; a
#       building of its treatment centre was burnt on 30 Oct; the Tshopo health-personnel
#       strike plus assaults drove the province's contact follow-up to 44.5% on 27 Oct; the
#       Bas-Uele teams struck at Buta, Ganga and Viadana on 29 Oct; the infection-prevention
#       supervisors of Pawa (Haut-Uele) refused to work unpaid on 27 Oct.
#     * THE CASE-ORIGIN MEASURE IS UNCHANGED AND BAD: Africa CDC, relayed by AP on 27 and
#       31 Oct 2026, still puts about 80% of new cases OUTSIDE monitored contact chains
#       against its own >=95%-from-known-contacts benchmark.
#   IMPROVING:
#     * the community / intra-CTE death narration closes EXACTLY with the series on all seven
#       days of the window;
#     * national contact follow-up 85.1% on average (81.6-87.2), marginally above 84.5%, with
#       Ituri at 91.5-91.7% on the days it reported;
#     * North Kivu's investigation backlog, 100 of 107 nationally on 25 Oct and 86 of 99 on
#       30 Oct, was cleared on 31 Oct (210 of 211 investigated);
#     * alerts notified ~4,100/day on the two full-coverage days against 3,703.
#   Net: last round's rise is REVERSED and then some, 0.915 -> 0.903.  The gains that justified
#   it (testing volume up at falling positivity) have reversed within the week, and the
#   completeness of provincial transmission into the national tables deteriorated further.  The
#   lower bound is widened 0.820 -> 0.805 on the Bafwasende violence and the two strikes; the
#   upper bound comes in 0.978 -> 0.973.
R_MED, R_LO, R_HI = 0.903, 0.805, 0.973
resid = prior_p(R_MED, R_LO, R_HI, N)

# -----------------------------------------------------------------------------------------
# harm_D : COUNT HARMONISATION.  (series cumulative confirmed deaths at the anchor)
#          / (cumulative confirmed deaths EVER reported for events up to the anchor).
#   The disputed block is the 314 Ituri deaths of the 29 Oct harmonisation: harm_D = 1.000 if
#   the block is spurious (the series and INSP's own latest SitRep N.170 say so) and
#   5,103/5,417 = 0.942 if it is real (SitRep N.169 and Africa CDC's brief of 1 Nov say so).
#   Arguments that the block is REAL and will be re-integrated:
#     * it was produced by a deliberate joint exercise of the national Data Management pillar
#       and Ituri's provincial incident-management team covering 97% of the province's health
#       zones -- not a transcription slip;
#     * there is a direct precedent in this outbreak that STUCK and that the repo series
#       carries: the 22 July 2026 integration of the harmonised Ituri and North Kivu provincial
#       databases moved cumulative cases 2,536 -> 2,905 and deaths 1,033 -> 1,269 in one day
#       (series rows 2026-07-21 and 2026-07-22), INSP footnoting that the jump was integration
#       and not 24-hour notifications;
#     * a news account of 2 Nov 2026 independently describes the rise as a retrospective
#       adjustment between the local data-processing team and the Ituri outbreak-management
#       team and states explicitly that it was not a single-day surge.
#   Arguments that it is NOT:
#     * SitRep N.170 of 31 Oct, the latest publication at this cutoff, reverted Ituri to 3,483
#       and the nation to 5,103 without explanation, and the repo series -- the designated
#       reference for all counts -- follows it;
#     * SitRep N.169 was internally inconsistent about the size of its own revision (3,750 in
#       the highlights, 3,769 in the provincial table).
#   Arguments for going BELOW 0.942 in the tail: no comparable reconciliation has been run for
#   North Kivu, Haut-Uele or Tshopo, whose case-management completeness is 71%, whose data are
#   not in DHIS2 and whose health zones transmit intermittently, so further unconsolidated
#   deaths may exist beyond Ituri's.
#   Net: median 0.965 (about three fifths of the Ituri block treated as real), 90% interval
#   [0.925, 0.999].  THIS IS THE MOST CONSEQUENTIAL NEW JUDGMENT OF THE ROUND and it is
#   reported as a sensitivity at both endpoints below.
#   harm_D does NOT enter rho_D (which is on the ever-reported basis the estimand asks for).
#   It enters (i) CFR_adj, putting the ascertained-case fatality on the same ever-reported
#   basis, (ii) the external DEATH likelihood, whose target is the reported series, and (iii)
#   the implied corrected death total.  It cancels exactly out of rho_C.
HM_MED, HM_LO, HM_HI = 0.965, 0.925, 0.999
harm_D = prior_p(HM_MED, HM_LO, HM_HI, N)

# -----------------------------------------------------------------------------------------
# pre_D / pre_C : the PRE-DECLARATION block -- events before the 15 May 2026 declaration that
#   never entered any series.  The block is fixed in ABSOLUTE size, so its SHARE falls as the
#   cumulative grows.  Carrying the previous rounds' absolute shortfalls forward:
#       deaths: 91.1 missed deaths ; 91.1 / 5,103 = 0.0179 -> pre_D 0.982
#       cases : 143.6 missed cases ; 143.6 / 10,467 = 0.0137 -> pre_C 0.986
#   The 90% bounds are the same absolute blocks (24.2-222.7 deaths, 39.9-368.7 cases) rescaled.
#   Nothing new enlarges the block this round.  It stays anchored by this outbreak's own
#   retrospective record review (Mongbwalu: 45 community deaths for 1 Apr-14 May never
#   notified, against 4 confirmed deaths nationally on 14 May) and bounded above by the
#   peer-reviewed back-calculation (Verheyden & Mudogo, Int J Infect Dis, 8 Oct 2026,
#   doi 10.1016/j.ijid.2026.109170): ~20-38 circulating cases at the 15 May declaration.
PD_MED, PD_LO, PD_HI = 0.982, 0.956, 0.995
PC_MED, PC_LO, PC_HI = 0.986, 0.965, 0.996
pre_D = prior_p(PD_MED, PD_LO, PD_HI, N)
pre_C = prior_p(PC_MED, PC_LO, PC_HI, N)

# -----------------------------------------------------------------------------------------
# CFR_adj : delay-adjusted CFR among ASCERTAINED cases.  Computed above from the SERIES, then
#   divided by harm_D inside the loop to put it on the ever-reported basis.  The 3 d and 10 d
#   delay variants become the 90% bounds, so the delay assumption is propagated.
CFR_adj_series = prior_pos(CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, N)

# -----------------------------------------------------------------------------------------
# c_true : TRUE eventual CFR among ALL symptomatic BDBV cases (the denominator of this
#   estimand EXCLUDES asymptomatic / paucisymptomatic infection).
#   Benchmarks, all external and cited in the reasoning file:
#     * de Padua & Akhmetzhanov, Emerg Infect Dis 2026;32(10), doi 10.3201/eid3210.261175 --
#       the only BDBV CFR benchmark that is itself UNDER-ASCERTAINMENT-ADJUSTED, which is
#       exactly c_true: 31.4% (95% CrI 21.8-42.8) pre-intervention, 25.1% (16.3-34.6) post.
#     * Pooled historical BDBV CFR 32.8% (95% CI 25.8-40.2), Izudi & Bajunirwe,
#       J Infect Public Health 2024;17(1):25-34.
#     * Wider ranges for the tails: 25-51% (Boatemaa et al., BMC Infect Dis, 9 Jul 2026),
#       US CDC MMWR 25-50% (11 Jun 2026) and 32-55% (10 Sep 2026).
#     * INTERNAL ANCHOR, REFRESHED: Africa CDC's end-October figures put health-care workers --
#       the best-ascertained and earliest-treated subgroup -- at 270 infections and 50 deaths
#       (18.5%) on the data of 24 Oct and 397 infections and 63 deaths (15.9%) on the data of
#       25 Oct, against 301/48 (15.9%) on 19 Oct and 245/47 (19.2%) on 4 Oct.  Stable at
#       16-19% and still a LOWER bound on the population true CFR, which the 0.265 lower tail
#       carries.
#     * UPPER-SIDE CONSTRAINT, NOW WEAKER: last round used Ituri's confirmed case fatality of
#       42.7% (Research Square preprint, 22 Oct 2026) as the best-ascertained province's upper
#       bound.  Ituri's own confirmed CFR has since risen to 47.0% on the series basis
#       (3,483/7,412 at 31 Oct) and would be 51.2% if the 29 Oct harmonisation stands, so that
#       constraint has loosened; it is noted but the upper bound is not moved for it, because a
#       rising confirmed CFR in the epicentre is itself a severity-enrichment signal rather
#       than evidence about the population CFR.
#     * Upper tail: two MODEL-BASED structural CFRs sit above every measured BDBV value --
#       the epiforecasts release of 31 Oct 2026 (CFR 0.50-0.55 at 30% CrI, 0.41-0.64 at 90%,
#       UP from 0.46-0.52 / 0.38-0.60 a week earlier) and the Institute for Disease Modeling
#       preprint of 5 Oct (infection fatality ratio 0.46) -- but the latter uses the former as
#       its latent-burden anchor, so they are one piece of evidence, not two.  Both are
#       admitted at the hi bound, not in the median.
#   Care-seeking evidence from inside the outbreak continues to say the confirmed series is
#   SEVERITY-ENRICHED rather than measuring the disease: ambulance shortage or outright refusal
#   left most point-of-control suspects untransferred in Ituri on five consecutive days (0%,
#   43%, 40%, 33%, 25%), three travellers refused transfer collectively at Bela on 30 Oct, a
#   symptomatic contact refused transfer in Tshopo on 25 Oct, five of 98 Ituri treatment-centre
#   exits on 30 Oct were discharges without medical advice, and the IRC perception survey of
#   21 Oct found 85% of respondents saying mistrust would keep them from seeking care.
#   Net: median and both bounds HELD at 0.365 [0.265, 0.500] for the fourth round running.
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
#      larger than reflected by surveillance data".  80 days stale at this anchor.  WHO
#      Disease Outbreak News DON622 of 23 Oct 2026 confirms that the SECOND meeting is still
#      the most recent Emergency Committee, so no newer official multiplier exists.
#  (b) Africa CDC, AP copy via ABC News, 2 Sep 2026: "the true number of cases may be three
#      times the recorded figure" -- 59 days stale.
#  (c) Africa CDC's Yap Boum, AP via The Canadian Press, 21 Aug 2026: 30-40% of cases detected,
#      a factor of 2.5-3.3 -- 71 days stale.
#  (d) epiforecasts BVDOutbreakSize joint Bayesian nowcast, RE-RUN AGAIN: dev build last
#      updated 31 Oct 2026 with data to 25 Oct 2026.  Cumulative INFECTIONS 30% CrI
#      18,572-22,214, 60% 16,875-24,698, 90% 14,455-29,685 against the 10,060 confirmed cases
#      of 25 Oct in the repo series, i.e. "roughly 1.4-3.0 times" and a central multiplier of
#      about 2.03 -- DOWN from about 2.25 a week ago.  Its denominator is INFECTIONS, and true
#      symptomatic cases cannot exceed infections, so 2.03 is an UPPER bound on the
#      symptomatic-case multiplier it implies.
#  (e) Institute for Disease Modeling / Gates Foundation preprint, 5 Oct 2026
#      (doi 10.64898/2026.09.29.26364338): PCR access probability 0.60 in laboratory-served
#      zones against 0.29 in unserved zones, a factor near 1.7-2.0.  NOT independent of (d).
#  (f) Geographical (26 Oct 2026): an ANONYMOUS doctor suggesting counts are understated three
#      to four times, flagged unverified by the magazine itself; almost no evidentiary weight.
#  Net: the one quantitative anchor that refreshed came back LOWER (2.03 on infections against
#  2.25) while every official statement is another week staler, and the within-window
#  surveillance signals deteriorated (testing -13% at rising positivity, the epicentre's
#  one-day blackout, 80% of cases outside contact chains).  Those pull opposite ways, so the
#  median is shaded only slightly again, 2.65 -> 2.55, with the bounds at [1.58, 4.65].
EXT_C_MED, EXT_C_LO, EXT_C_HI = 2.55, 1.58, 4.65

# --- external likelihood 2: epiforecasts implied DEATH factor, TEMPERED ---------------------
#  Built from the SAME refreshed build (data to 25 Oct 2026): structural CFR 0.50-0.55 (30%
#  CrI) and 0.41-0.64 (90%) applied to cumulative infections 18,572-22,214 (30%) and
#  14,455-29,685 (90%), against the 4,887 confirmed deaths of 25 Oct in the repo series.
#  Its target is the REPORTED SERIES, so the likelihood is evaluated at 1/rho_D_series.
EPI_INF30 = (18572.0, 22214.0)
EPI_INF90 = (14455.0, 29685.0)
EPI_CFR30 = (0.50, 0.55)
EPI_CFR90 = (0.41, 0.64)
EPI_CONF_CASES, EPI_CONF_DEATHS, EPI_CUTOFF = 10060.0, 4887.0, "2026-10-25"
assert by[EPI_CUTOFF][1] == EPI_CONF_CASES and by[EPI_CUTOFF][2] == EPI_CONF_DEATHS, \
    "epiforecasts cutoff counts must match the repo series"
_inf_med = 0.5 * (EPI_INF30[0] + EPI_INF30[1])
_cfr_med = 0.5 * (EPI_CFR30[0] + EPI_CFR30[1])
EXT_D_MED = round((_cfr_med * _inf_med) / EPI_CONF_DEATHS, 2)
EXT_D_LO = round((EPI_CFR90[0] * EPI_INF90[0]) / EPI_CONF_DEATHS, 2)
EXT_D_HI = round((EPI_CFR90[1] * EPI_INF90[1]) / EPI_CONF_DEATHS, 2)
#  TEMPERED because (i) their cumulative infection count is prior-dominated -- their own
#  diagnostic says the fit moves it by -0.07 prior interquartile ranges against -1.14 for
#  outbreak age; (ii) their structural infection CFR, now 0.50-0.55, has moved FURTHER above
#  the whole published BDBV benchmark range and far above this outbreak's own best-ascertained
#  subgroup (health-care workers, 15.9-18.5%), so the near-equality of case and death
#  ascertainment it implies is an identifying assumption rather than a measurement; (iii) the
#  rendered summary still does not publish expected_confirmed_deaths, so the death stream
#  cannot be validated; and (iv) it is not independent of (d)/(e) in the case likelihood above.
#  Staleness is NOT a ground: the build was re-run on 31 Oct with data to 25 Oct, six days
#  before this anchor.  Ground (ii) strengthened this week, so the temper is cut 0.40 -> 0.35.
EXT_D_TEMPER = 0.35
print("\nexternal DEATH likelihood rebuilt from the refreshed epiforecasts build "
      "(data to %s): factor median %.2f, 90%% [%.2f, %.2f], temper %.2f"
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
print("cumulative internal-consistency inversion gives rho_out = %.4f (prior median %.3f)"
      % (inv, O_MED))
sc = C_T / EPI_CONF_CASES
print("epiforecasts 30%% CrI on cumulative INFECTIONS scaled to this anchor: %.0f - %.0f "
      "(central %.0f); implied corrected symptomatic cases here = %.0f"
      % (EPI_INF30[0] * sc, EPI_INF30[1] * sc, _inf_med * sc, C_T / qC[iM]))

# internal check on how harm_D propagates.  rho_D (ever-reported basis) does NOT depend on
# harm_D; rho_C is PROPORTIONAL to it, because a larger ever-reported death count against the
# SAME reported case count means a higher fatality among ascertained cases, i.e. a more
# severity-enriched case series and therefore more missed mild cases.  Verified numerically:
rc_a, rd_a = det(HM=0.925)
rc_b, rd_b = det(HM=0.999)
print("harm_D propagation check: rho_D %.6f -> %.6f across harm_D 0.925 -> 0.999 (unchanged, "
      "as required); rho_C %.6f -> %.6f, ratio %.6f against the harm_D ratio %.6f"
      % (rd_a, rd_b, rc_a, rc_b, rc_b / rc_a, 0.999 / 0.925))
assert abs(rd_a - rd_b) < 1e-12
assert abs((rc_b / rc_a) - (0.999 / 0.925)) < 1e-9

SENS = [
    ("BASE", {}),
    ("c_true 0.159 (WHO 19 Oct health-worker crude, lag-confounded)", {"CT": 0.159}),
    ("c_true 0.185 (Africa CDC health workers, data of 24 Oct)", {"CT": 0.185}),
    ("c_true 0.251 (EID 2007 post-intervention, ascertainment-adjusted)", {"CT": 0.251}),
    ("c_true 0.314 (EID 2007 pre-intervention, ascertainment-adjusted)", {"CT": 0.314}),
    ("c_true 0.328 (pooled BDBV meta-analysis)", {"CT": 0.328}),
    ("c_true 0.470 (Ituri confirmed CFR at this anchor, series basis)", {"CT": 0.470}),
    ("c_true 0.525 (epiforecasts structural infection CFR, 31 Oct build)", {"CT": 0.525}),
    ("CFR_adj at 3 d delay", {"CA": CFR_ADJ_LO}),
    ("CFR_adj at 10 d delay", {"CA": CFR_ADJ_HI}),
    ("harm_D 1.000 (the 29 Oct Ituri block is spurious; series is right)", {"HM": 1.000}),
    ("harm_D 0.942 (the 29 Oct Ituri block is wholly real)", {"HM": 0.94204}),
    ("f 0.575 (outside-network share low)", {"F": 0.575}),
    ("f 0.750 (outside-network share high)", {"F": 0.750}),
    ("rho_out 0.445 (widened floor)", {"O": 0.445}),
    ("rho_out 0.559 (Mongbwalu record review)", {"O": 0.559}),
    ("rho_out 0.633 (measured Ituri swab/alert 26-31 Oct)", {"O": 0.633}),
    ("rho_out 0.645 (the 2026-10-20 prior median)", {"O": 0.645}),
    ("rho_out 0.674 (four-province pooled swab/alert this window)", {"O": 0.674}),
    ("rho_out 0.755 (North Kivu swab/alert this window)", {"O": 0.755}),
    ("rho_out 0.782 (Ituri swab per BODY REACHED)", {"O": 0.782}),
    ("rho_out 0.920 (Haut-Uele swab/alert)", {"O": 0.920}),
    ("rho_out 0.950 (WHO SR 23 national burial COMPLETION by 19 Oct)", {"O": 0.950}),
    ("resid 1.0 (no residual reporting loss)", {"R": 1.0}),
    ("resid 0.805 (lower bound: the strikes and the blackout bite)", {"R": 0.805}),
    ("resid 0.915 (last round's value)", {"R": 0.915}),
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
    "table": table, "central_cfr_adj_series": CFR_ADJ_MED,
    "cfr_adj_lo": CFR_ADJ_LO, "cfr_adj_hi": CFR_ADJ_HI,
    "harmonisation_block_deaths": HARM_BLOCK,
    "ever_reported_deaths_if_block_real": EVER_D_IF_REAL,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
}
with open(CFR_JSON, "w") as fh:
    json.dump(cfr_out, fh, indent=1)

diag = {
    "forecast_date": FORECAST_DATE, "cutoff": CUTOFF, "country": COUNTRY,
    "anchor_date": ANCHOR, "anchor_cases": C_T, "anchor_deaths": D_T,
    "crude_cfr": crude, "cfr_adj_series_median": CFR_ADJ_MED,
    "cfr_adj_90": [CFR_ADJ_LO, CFR_ADJ_HI],
    "cfr_adj_ever_reported_median": CFR_ER_MED,
    "community_share_window_25Oct_31Oct": WIN_SHARE,
    "cumulative_community_equivalent_share_g": g_cum,
    "death_narration_gap_units": death_gap,
    "case_narration_gap_units": case_gap,
    "harmonisation_block_deaths": HARM_BLOCK,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
    "ituri_swab_per_alert": it_s / it_a,
    "ituri_swab_per_body_reached": it_bs / it_bd,
    "ituri_safeburial_per_alert": it_b / it_ba,
    "north_kivu_swab_per_alert_backlog_inclusive": nk_s / nk_a,
    "north_kivu_burials_postponed_per_day": sum(NK_POSTPONED) / len(NK_POSTPONED),
    "haut_uele_swab_per_alert": hu_s / hu_a,
    "tshopo_swab_per_alert": ts_s / ts_a,
    "four_province_pooled_swab_per_alert": POOL4_S / POOL4_A,
    "samples_per_day": sum(SAMPLES) / len(SAMPLES),
    "pooled_positivity": sum(POSITIVES) / sum(SAMPLES),
    "alerts_per_day_2days": sum(ALERTS) / len(ALERTS),
    "validated_suspects_per_day": sum(VALIDATED) / len(VALIDATED),
    "investigation_rate_pooled": sum(INVESTIGATED) / sum(VALIDATED),
    "suspects_left_uninvestigated": sum(VALIDATED) - sum(INVESTIGATED),
    "referral_rate_pooled": sum(TRANSFERRED) / sum(INVESTIGATED),
    "contact_followup_pct_mean": sum(FOLLOWUP_PCT) / len(FOLLOWUP_PCT),
    "suspects_in_isolation_per_day": sum(ISOLATION) / len(ISOLATION),
    "rho_out_internal_consistency_inversion": inv,
    "priors": {
        "f": [F_MED, F_LO, F_HI], "rho_etc": [E_MED, E_LO, E_HI],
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
        "last_updated": "2026-10-31", "data_cutoff": EPI_CUTOFF,
        "infections_30CrI": list(EPI_INF30), "infections_90CrI": list(EPI_INF90),
        "cfr_30CrI": list(EPI_CFR30), "cfr_90CrI": list(EPI_CFR90),
        "confirmed_cases_at_cutoff": EPI_CONF_CASES,
        "confirmed_deaths_at_cutoff": EPI_CONF_DEATHS,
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
