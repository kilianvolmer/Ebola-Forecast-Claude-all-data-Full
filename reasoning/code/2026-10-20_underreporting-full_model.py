#!/usr/bin/env python3
# =========================================================================================
# UNDERREPORTING (ASCERTAINMENT) NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-10-20 ; information cutoff 2026-10-20T00:00Z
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
CFR_JSON = os.path.join(CODE, "2026-10-20_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-10-20_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-10-20_full.csv")

FORECAST_DATE = "2026-10-20"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-10-20T00:00Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261020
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
        if not c and not k:
            continue
        rows.append((r["date"], c, k, rec))

# anchor_date = latest date on or before the cutoff on which the DRC series reports EITHER
# cumulative confirmed cases OR cumulative confirmed deaths.  Derived, never asserted.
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
print("recovered (series): %.0f as of %s" % (REC_SERIES, REC_ASOF))
print("resolved-case CFR = %.4f ; outcome-known share = %.4f"
      % (D_T / (D_T + REC_SERIES), (D_T + REC_SERIES) / C_T))
for k, v in table.items():
    print("  delay %-8s u_T=%.4f  CFR_adj=%.4f" % (k, v["u_T"], v["cfr_adj"]))
print("central CFR_adj = %.4f  (range %.4f - %.4f over 3-10 d mean delay)"
      % (CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI))

# --- anchor-window arithmetic closure of the community / intra-CTE death split -------------
# INSP SitRep N.150-N.157 (reporting days 11-18 Oct 2026) as narrated in
# data/spread-summaries/spread_summary.json row 0.  Unlike the previous round there is NO
# missing reporting day in the window: the series carries a row for every one of the eight days
# and every split is published, so NOTHING is imputed this round.
SPLIT = {"2026-10-11": (37, 8), "2026-10-12": (18, 11), "2026-10-13": (20, 11),
         "2026-10-14": (22, 15), "2026-10-15": (18, 14), "2026-10-16": (18, 8),
         "2026-10-17": (9, 16), "2026-10-18": (30, 11)}
# cumulative confirmed cases / deaths narrated in the same SitReps (closure check)
NARR_CUM = {"2026-10-10": (8978, 4336), "2026-10-11": (9066, 4381),
            "2026-10-12": (9144, 4410), "2026-10-13": (9212, 4441),
            "2026-10-14": (9277, 4478), "2026-10-15": (9348, 4510),
            "2026-10-16": (9415, 4536), "2026-10-17": (9455, 4561),
            "2026-10-18": (9552, 4602)}
by = {x[0]: x for x in use}
print("\nanchor-window closure of the daily community / intra-CTE death split:")
ok = True
prev = NARR_CUM["2026-10-10"][1]
for ds in sorted(SPLIT):
    com, cte = SPLIT[ds]
    exp = prev + com + cte
    got = NARR_CUM[ds][1]
    ser = by[ds][2] if ds in by else None
    agree_ser = (ser is None) or (ser == got)
    flag = "OK" if (exp == got and agree_ser) else "MISMATCH"
    ok = ok and exp == got and agree_ser
    print("  %s: %d + %d + %d = %d vs SitRep %d  series %s  %s"
          % (ds, prev, com, cte, exp, got, ("%d" % ser) if ser is not None else "(no row)", flag))
    prev = got
assert ok, "community/intra-CTE split does not close against the SitRep narration / series"

# case closure on the same days.  SitRep N.150 (11 Oct) carries a DOCUMENTED internal
# discrepancy -- its narrative gives 9,065 cumulative confirmed cases while its own narrative
# and health-zone table give 9,066, and the series takes 9,066 -- so the narrated "+79" of
# 12 Oct runs off 9,065 and the series delta that day is 78.  That single unit is the only
# departure of the case chain from the narration and it is asserted explicitly.
CASE_NEW = {"2026-10-11": 88, "2026-10-12": 79, "2026-10-13": 68, "2026-10-14": 65,
            "2026-10-15": 71, "2026-10-16": 67, "2026-10-17": 40, "2026-10-18": 97}
prevc = NARR_CUM["2026-10-10"][0]
case_ok = True
case_gap = 0
for ds in sorted(CASE_NEW):
    exp = prevc + CASE_NEW[ds]
    got = NARR_CUM[ds][0]
    case_gap += abs(exp - got)
    case_ok = case_ok and abs(exp - got) <= 1
    prevc = got
print("  daily new-confirmed-case narration closes on the same cumulative curve to within "
      "%d unit(s) in total (the documented 9,065-vs-9,066 discrepancy of SitRep N.150): %s"
      % (case_gap, "OK" if (case_ok and case_gap <= 1) else "NO"))
assert case_ok and case_gap <= 1
assert by[ANCHOR][1] == NARR_CUM[ANCHOR][0] and by[ANCHOR][2] == NARR_CUM[ANCHOR][1]

com_win = sum(SPLIT[k][0] for k in SPLIT)
tot_win = sum(sum(SPLIT[k]) for k in SPLIT)
WIN_SHARE = com_win / tot_win
# Cumulative community-equivalent share g, carried forward from the 2026-10-13 run's
# g = 0.6099457797280676 at 4,336 deaths
# (reasoning/code/2026-10-13_underreporting-full_diagnostics.json).
G_PREV_SHARE, G_PREV_D = 0.6099457797280676, 4336.0
g_cum = (G_PREV_SHARE * G_PREV_D + com_win) / D_T
print("anchor-window (11-18 Oct) community share of confirmed deaths: %d/%d = %.4f  "
      "(4-10 Oct: 143/222 = 0.6441; 27 Sep-2 Oct 0.7039)" % (com_win, tot_win, WIN_SHARE))
print("cumulative community-equivalent share g = %.4f at %.0f deaths  (0.6099 at 4,336)"
      % (g_cum, D_T))

# --- direct swab-per-death-alert measurements in the anchor window (all in-repo) ------------
# INSP daily safe-burial reporting, data/npi-summaries/npi_summary.json (Ituri row idx 4;
# North Kivu / South Kivu row idx 70).  Ituri alert counts INCLUDE alerts carried over from the
# previous day (the convention used in every previous round); North Kivu's are NEW alerts, with
# the province's "expected deaths" (new + carried-over backlog) recorded separately.
ITURI_SWAB = {"2026-10-11": (56, 68), "2026-10-12": (76, 113), "2026-10-13": (88, 113),
              "2026-10-14": (64, 94), "2026-10-15": (69, 102), "2026-10-16": (75, 99),
              "2026-10-17": (65, 89), "2026-10-18": (51, 76)}
ITURI_SDB = {"2026-10-11": 55, "2026-10-12": 80, "2026-10-13": 79, "2026-10-14": 61,
             "2026-10-15": 64, "2026-10-16": 59, "2026-10-17": 74, "2026-10-18": 44}
# NEW this round: from 12 Oct INSP also publishes the number of BODIES REACHED, giving a
# narrower "capture given the body was reached" denominator alongside the alert denominator.
ITURI_BODIES = {"2026-10-12": (76, 102), "2026-10-13": (88, 96), "2026-10-14": (64, 81),
                "2026-10-15": (69, 90), "2026-10-16": (75, 92), "2026-10-17": (65, 79),
                "2026-10-18": (51, 67)}
NK_SWAB = {"2026-10-11": (54, 54), "2026-10-12": (59, 59), "2026-10-13": (39, 39),
           "2026-10-15": (57, 57), "2026-10-16": (59, 59), "2026-10-17": (58, 58),
           "2026-10-18": (55, 55)}
NK_EXPECTED = {"2026-10-11": 102, "2026-10-12": 104, "2026-10-13": 39, "2026-10-15": 107,
               "2026-10-16": 104, "2026-10-17": 102, "2026-10-18": 102}
it_s = sum(v[0] for v in ITURI_SWAB.values())
it_a = sum(v[1] for v in ITURI_SWAB.values())
it_b = sum(ITURI_SDB.values())
it_bs = sum(v[0] for v in ITURI_BODIES.values())
it_bd = sum(v[1] for v in ITURI_BODIES.values())
nk_s = sum(v[0] for v in NK_SWAB.values())
nk_a = sum(v[1] for v in NK_SWAB.values())
nk_e = sum(NK_EXPECTED.values())
print("Ituri swab/alert 11-18 Oct      : %d/%d = %.4f  (4-10 Oct 483/694 = 0.6960)"
      % (it_s, it_a, it_s / it_a))
print("Ituri swab/BODY REACHED (new)   : %d/%d = %.4f  [narrower denominator, 12-18 Oct]"
      % (it_bs, it_bd, it_bs / it_bd))
print("Ituri safe-burial/alert         : %d/%d = %.4f  (4-10 Oct 482/694 = 0.6946)"
      % (it_b, it_a, it_b / it_a))
print("North Kivu swab/NEW alert (7 d) : %d/%d = %.4f  (4-10 Oct 247/247 = 1.0000)"
      % (nk_s, nk_a, nk_s / nk_a))
print("North Kivu swab/EXPECTED deaths : %d/%d = %.4f  [new + carried-over backlog] "
      "(4-10 Oct 0.5867)" % (nk_s, nk_e, nk_s / nk_e))
print("two-province pooled             : %d/%d = %.4f  (4-10 Oct 730/941 = 0.7758)"
      % (it_s + nk_s, it_a + nk_a, (it_s + nk_s) / (it_a + nk_a)))

# --- national surveillance-throughput indicators of the window (context only, in-repo) ------
# context_summary.json: samples analysed and positives, alerts notified, validated suspects.
SAMPLES = [423, 419, 394, 506, 462, 455, 411, 500]
POSITIVES = [88, 79, 68, 65, 71, 65, 40, 97]
ALERTS = [2503, 3098, 3140, 4048, 3779, 3320, 2659, 3244]
VALIDATED = [334, 522, 513, 612, 545, 530, 458, 474]
REFERRED_PCT = [42.8, 52.8, 62.6, 39.5, 44.1, 51.1, 33.6, 49.6]
FOLLOWUP_PCT = [77.6, 81.8, 78.0, 79.2, 79.1, 80.0, 76.9]          # 12-18 Oct
NK_EXPECTED_COMMUNITY_ALERTS = [(561, 650), (263, 650), (266, 650), (372, 650), (562, 650)]
print("national samples/day %.1f (4-10 Oct 403.4, +%.1f%%); pooled positivity %.1f%% "
      "(4-10 Oct 15.4%%)" % (sum(SAMPLES) / len(SAMPLES),
                             100 * (sum(SAMPLES) / len(SAMPLES) / 403.4 - 1),
                             100 * sum(POSITIVES) / sum(SAMPLES)))
print("alerts/day %.0f (4-10 Oct, epicentre-reporting days, 2893); validated suspects/day %.0f "
      "(445)" % (sum(ALERTS) / len(ALERTS), sum(VALIDATED) / len(VALIDATED)))
print("referral of investigated suspects %.1f%% (4-10 Oct 47.2%%); contact follow-up %.1f%% "
      "(6-10 Oct 81.9%%)" % (sum(REFERRED_PCT) / len(REFERRED_PCT),
                             sum(FOLLOWUP_PCT) / len(FOLLOWUP_PCT)))
print("North Kivu expected community alerts notified %.1f%% (4-7 Oct 26.8-41.4%%)"
      % (100 * sum(a for a, b in NK_EXPECTED_COMMUNITY_ALERTS)
         / sum(b for a, b in NK_EXPECTED_COMMUNITY_ALERTS)))

# =========================================================================================
# STEP 2 -- PRIORS.  Each is a named judgment call; the evidence is in the comment above it.
# =========================================================================================
# -----------------------------------------------------------------------------------------
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   OBSERVED cumulative community-equivalent share at this anchor g = 0.6121 (computed above).
#   INCIDENT share essentially FLAT: 172/266 = 64.7% for 11-18 Oct against 64.4% for 4-10 Oct,
#   70.4% for 27 Sep-2 Oct, 62.9% for 20-26 Sep, 61.7% for 13-18 Sep and 68.3% for 7-12 Sep --
#   seven consecutive windows oscillating around the middle 60s with no trend.
#   External corroboration (not refreshed this week): Africa CDC Director-General Jean Kaseya,
#   6 Oct 2026, "at least 60 percent of deaths occur outside treatment centres"; US CDC MMWR
#   mm7535e1 (data to 21 Aug), 59% of confirmed deaths outside treatment units against a
#   target of 0%; WHO AFRO regional director Mohamed Yakub Janabi, AP copy of 18 Oct 2026,
#   repeats that "some deaths occur in communities rather than health centres".
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (the missed
#   deaths are disproportionately the outside ones), so the median sits ABOVE g.
#   WHY THE OFFSET IS CUT AGAIN, +0.058 -> +0.050.  A death of a KNOWN patient cared for
#   outside a standards-compliant structure is labelled a community death but is COUNTED, not
#   missed.  INSP published a DIRECT measurement of that subset for the first time this window:
#   27 of North Kivu's 49 recorded deaths (55.1%) on 14 Oct and 36 of its 57 alerted deaths
#   (63.2%) on 15 Oct occurred in NON-DEDICATED HEALTH ESTABLISHMENTS, i.e. a majority of the
#   province's "community" deaths happened in a facility, where an alert and a swab are far
#   more likely than at a home or village death.  Pulling the other way, the share of North
#   Kivu patients HOSPITALISED outside standards-compliant structures FELL back to 22.7, 25.2,
#   29.9, 29.9, 28.2, 26.0 and 20.2% over 11-18 Oct from 31-33% over 7-10 Oct.
#   Pushing f UP: Bas-Uele still holds all isolated patients in non-standard transit sites, had
#   33 verified suspects left in the community on 14 Oct and 18 on 13 Oct; Tshopo carried seven
#   confirmed cases "lost to view" by 18 Oct; only 33.6-62.6% of investigated validated
#   suspects were referred to a transit or treatment centre on any day of the window.
#   Net: g 0.6099 -> 0.6121 and the offset 0.058 -> 0.050, so f 0.668 -> 0.662.
F_MED, F_LO, F_HI = 0.662, 0.575, 0.748
f = prior_p(F_MED, F_LO, F_HI, N)

# -----------------------------------------------------------------------------------------
# rho_etc : capture of deaths INSIDE the treatment / transit network.
#   Deaths there are counted patient by patient and reconciled daily; the daily
#   community/intra-CTE split closes EXACTLY against the narrated cumulative on ALL EIGHT
#   anchor-window transitions and against the series row on every one of the eight days
#   (checked above) -- the cleanest closure of any round so far, with no imputed day.
#   Residual loss keeping the median below 1, and slightly larger than last week:
#     * Tshopo's confirmed cases LOST TO VIEW rose from three (14-15 Oct) to seven (16 Oct),
#       six (17 Oct) and seven (18 Oct), INSP listing the high number among the province's
#       case-management challenges; one patient left the Meteo treatment centre by escaping on
#       17 Oct and a suspected case escaped from it on 14 Oct;
#     * five refusals of transfer to the Butembo treatment centre were unresolved on 18 Oct;
#     * Bas-Uele's patients are all held in non-standard transit and isolation sites.
#   Improving: the Musienene treatment centre began receiving patients on 16 Oct and Ituri's
#   bed occupancy stayed at 33-41%, so no admission was refused for lack of places this window
#   (the Mambasa refusals of 9-10 Oct did not recur).
#   Independent corroboration of the small size of this loss: the epiforecasts joint fit
#   estimates an abscond fraction of about 0.010 (90% CrI 0.009-0.012).
#   NOTE the mechanism: over-saturation and non-compliant care RAISE f; they do NOT lower
#   rho_etc, because a death of a known, admitted patient is still counted.
#   Net: 0.955 -> 0.953 on the Tshopo lost-to-view patients and the Butembo transfer refusals.
E_MED, E_LO, E_HI = 0.953, 0.895, 0.989
rho_etc = prior_p(E_MED, E_LO, E_HI, N)

# -----------------------------------------------------------------------------------------
# rho_out : capture of deaths OUTSIDE the network (death alert -> post-mortem swab -> confirmed)
#   Routes at this anchor, all in-repo:
#    (a) DIRECT, Ituri swabs per safe-burial death alert, 11-18 Oct: 544/754 = 0.722, UP from
#        483/694 = 0.696.  Ituri safe-burial COVERAGE slipped slightly to 516/754 = 68.4%
#        (69.5% last window), with burials failing on resistance at Bambu, Nia-Nia, Tchomia,
#        Mangala and Mandima.
#    (a') NEW DENOMINATOR: from 12 Oct INSP publishes the number of bodies actually reached;
#        488 of 607 bodies reached were swabbed = 0.804, i.e. capture GIVEN the body is reached
#        is about four in five, and the remaining loss is at the reaching / alerting stage.
#    (a'') DIRECT, North Kivu swabs per NEW alert, seven narrated days: 381/381 = 1.000, every
#        day swabbed "without failure" except four body-bag refusals at Kyondo and Mutwanga on
#        12 Oct.  On the wider "expected deaths" basis (new alerts plus the carried-over
#        backlog) it is 381/660 = 0.577 (0.587 last window); the backlog itself was steady
#        (48 carried into 11 Oct, 40 out of 18 Oct), so in FLOW terms swabs match new alerts and
#        the 0.577 figure is what the backlog looks like if treated as loss rather than delay.
#    (a''') two-province pooled on the same convention as every previous round: 925/1135 =
#        0.815, UP from 0.776.
#    (b) WHO SR 19 national safe-burial coverage, 14-20 Sep: 1,176 safe and dignified burials
#        after 1,359 death alerts = 0.865.  STILL NOT REFRESHED -- no WHO weekly after SR 21
#        (data to 4 Oct) exists in the repo, so this is now 28 days old.
#    (c) cumulative internal-consistency inversion
#        rho_out/rho_etc = [g/(1-g)]*[(1-f)/f] = (0.6121/0.3879)*(0.338/0.662) = 0.8057
#        -> rho_out = 0.8057 * 0.953 = 0.768.
#    (d) floor -- this outbreak's own retrospective record review (Mongbwalu): 57 of 102 true
#        deaths notified = 0.559.
#   THE NEVER-ALERTED STAGE is the larger loss and is still only indirectly measured, but the
#   one indicator that speaks to it RECOVERED sharply this window: North Kivu notified
#   2,024 of the 3,250 community alerts expected of it over 14-18 Oct (62.3%), against
#   26.8% (WHO SR 21, 4 Oct) and 41.4% (INSP, 7 Oct) last round.  The swing is violent
#   (86.3% on 14 Oct, 40.5% on 15 Oct, 40.9% on 16 Oct, 57.2% on 17 Oct, 86.5% on 18 Oct), so
#   it is read directionally only.
#   Pulling DOWN: Bas-Uele's weak and late upward reporting of community-death alerts was
#   listed on every single day of the window, the province carrying out NO safe burial at all
#   on 12, 13 and 16 Oct and notifying NO safe-burial alert at all on 17 Oct; community
#   tensions and a refusal of swabbing at Bafwasende (Tshopo) on 16 Oct, with assaults and
#   threats preventing investigations around confirmed cases 65-70; North Kivu's burial teams
#   again needing security cover; the Bundji cemetery road impassable on 16 Oct.
#   External benchmark on the same measurement (Dalziel et al. 2018, burial-swab records):
#   0.27-0.68 early, >=0.83 by about six months.  At five months this outbreak sits between.
#   Net: the directly measured capture-given-alert improved for a second week (0.776 -> 0.815)
#   AND the alert-generation proxy recovered, the first time both moved the same way, so the
#   median rises 0.635 -> 0.645.  The lower bound is kept near last week's widened floor
#   (0.450 -> 0.455) because the alert-generation indicator swung by 46 points inside four days
#   and Bas-Uele's channel is failing outright; the upper bound rises 0.790 -> 0.795.
O_MED, O_LO, O_HI = 0.645, 0.455, 0.795
rho_out = prior_p(O_MED, O_LO, O_HI, N)

# -----------------------------------------------------------------------------------------
# resid : residual NATIONAL reporting loss -- everything the two-channel split above does not
#   already capture (provinces or pillars not transmitting, suspects never tested, records not
#   consolidated into the national series).
#   IMPROVING, and measurably:
#     * THE EPICENTRE REPORTED ON ALL EIGHT DAYS.  Ituri, which dropped out of the national
#       alert table on 8 Oct and out of both the alert and contact tables on 10 Oct, appears on
#       every day of this window.  That was the single worst defect of the previous round.
#     * Testing coverage up again: 446.3 samples/day (3,570 over eight days) against 403.4 over
#       4-10 Oct, +10.6%; the laboratory network stayed at 26 active laboratories.
#     * Alert volume up: 3,224/day against 2,893/day on the comparable (epicentre-reporting)
#       days of 4-10 Oct, +11%; validated suspects 499/day against 445, +12%.
#     * Alert verification high: 100, 98.3, 98.1, 98.5, 90.5, 99.1, 99.7 and 99.9% across the
#       eight days, against WHO's 92.5% for the week to 4 Oct.
#   DETERIORATING, and the reason this is a HOLD rather than a further rise:
#     * CONTACT FOLLOW-UP FELL: 77.6, 81.8, 78.0, 79.2, 79.1, 80.0 and 76.9% over 12-18 Oct
#       (mean 79.2%) against 81.9% over 6-10 Oct, still far below the 95% threshold -- and it
#       COLLAPSED in the epicentre's largest health zone, Bunia, to 24.9% (16 Oct), 27.7%
#       (17 Oct) and 26.0% (18 Oct), with Manguredjipa at 0.0%, Kyondo 53.0%, Mabalako 58.5%
#       and 1,727 North Kivu contacts never seen at all (1,495 of them at Beni).
#     * Investigation of validated suspects stopped being complete: Ituri left 26 suspects
#       uninvestigated on 12 Oct, seven on 13 Oct, 16 on 15 and 16 Oct, eight on 17 Oct and six
#       on 18 Oct -- the only such gaps reported nationally on each of those days.
#     * Referral stayed stuck at about half: 42.8, 52.8, 62.6, 39.5, 44.1, 51.1, 33.6 and 49.6%
#       (mean 47.0% against 47.2% last window); Bas-Uele, Tshopo and Sud-Ubangi each transferred
#       NONE of their investigated suspects on several days.
#     * INSP'S INTERNAL INCONSISTENCIES RETURNED IN FORCE after a clean previous window: key
#       messages contradicting the surveillance section on the investigation count (13, 14 and
#       16 Oct) and on the direction and the threshold of the contact-follow-up rate (13, 14 and
#       16 Oct); a verification percentage that does not match its own numerator and denominator
#       (15 Oct); highlights dated "16 September" and a summary box naming seven of the eight
#       affected provinces (16 Oct); and a contact denominator moving 35,162 -> 32,744 in a
#       single day although one MORE province reported (17-18 Oct).
#     * South Kivu transmitted nothing on 13-16 Oct and Sud-Ubangi's indicators were carried as
#       "not available" on 16-18 Oct; community-engagement reporting covered only ten of Ituri's
#       28 health zones (36%) throughout.
#     * A GOVERNANCE AND CAPACITY SHOCK landed mid-window: 72 of 97 implementing structures were
#       barred from field operations pending financial accreditation (Health Minister Kamba,
#       15 Oct, Radio Okapi 16 Oct); a joint Africa CDC-government verification left more than
#       US$700 million unaccounted for (Reuters, 16 Oct); a health-worker strike notice was
#       served in Beni-Butembo-Lubero (15 Oct); the PK12 Isiro point-of-control providers were
#       on strike for non-payment (18 Oct); the University of Kisangani suspended clinical
#       internships for 30 days (14 Oct).  None of this is yet measurable in the surveillance
#       indicators AT the anchor, which is why it widens the lower tail rather than moving the
#       median.
#   Net: HOLD the median at 0.910 (the improvements and the deteriorations are of comparable
#   size and point opposite ways) and WIDEN the lower bound 0.825 -> 0.815 to carry the
#   governance shock and the epicentre's contact-tracing collapse in the tail.
R_MED, R_LO, R_HI = 0.910, 0.815, 0.977
resid = prior_p(R_MED, R_LO, R_HI, N)

# -----------------------------------------------------------------------------------------
# pre_D / pre_C : the PRE-DECLARATION block -- events before the 15 May 2026 declaration that
#   never entered any series.  The block is fixed in ABSOLUTE size, so its SHARE falls as the
#   cumulative grows.  Carrying the previous round's shortfalls forward:
#       deaths: (1 - 0.979) x 4,336 = 91.1 missed deaths ; 91.1 / 4,602 = 0.0198 -> pre_D 0.980
#       cases : (1 - 0.984) x 8,978 = 143.6 missed cases ; 143.6 / 9,552 = 0.0150 -> pre_C 0.985
#   Last round held the numbers because the emergence date had just moved earlier, which
#   ENLARGES the block.  NOTHING new enlarges it this round: the Virological.org phylodynamic
#   post of 8 Oct (replies to 13 Oct, 680 genomes) gives a pre-declaration doubling time of
#   14 days and R = 1.95 (95% HPD 1.59-2.32) from 1 March, consistent with what was already
#   assumed, so the mechanical shrinkage is applied.
#   The absolute block stays anchored by this outbreak's own retrospective record review
#   (Mongbwalu: 45 community deaths for 1 Apr-14 May never notified, against 4 confirmed deaths
#   nationally on 14 May) and bounded above by the peer-reviewed back-calculation (Verheyden &
#   Mudogo, Int J Infect Dis, 8 Oct 2026, doi 10.1016/j.ijid.2026.109170): ~20-38 circulating
#   cases at the 15 May declaration.  45-100 missed deaths against 4,602 is 1.0-2.2%.
PD_MED, PD_LO, PD_HI = 0.980, 0.952, 0.994
PC_MED, PC_LO, PC_HI = 0.985, 0.961, 0.996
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
#       exactly c_true: 31.4% (95% CrI 21.8-42.8) pre-intervention, 25.1% (16.3-34.6) post.
#     * Pooled historical BDBV CFR 32.8% (95% CI 25.8-40.2), Izudi & Bajunirwe,
#       J Infect Public Health 2024;17(1):25-34.
#     * Wider ranges for the tails: 25-51% (Boatemaa et al., BMC Infect Dis, 9 Jul 2026),
#       US CDC MMWR 25-50% (11 Jun 2026) and 32-55% (10 Sep 2026).
#     * Internal anchor, NOT refreshed this week (no WHO weekly after SR 21): the
#       best-ascertained subgroup, health-care workers, stood at 47 deaths among 167 infections
#       (28.1%) on WHO's data of 13 Sep but at 47 among 245 (19.2%) on WHO's key figures of
#       4 Oct and 49 among 270 (18.1%) on Africa CDC's indicators of 1 Oct; most of that fall
#       is outcome-resolution lag, and health workers get the earliest care, so the subgroup
#       figure is a LOWER bound on the population true CFR.
#     * Upper tail: two MODEL-BASED structural CFRs sit above every measured BDBV value --
#       epiforecasts' infection CFR 48.6% (90% CrI 37.3-59.7) and the Institute for Disease
#       Modeling preprint of 5 Oct 2026 (infection fatality ratio 0.46) -- but the latter uses
#       the former as its latent-burden anchor, so they are one piece of evidence, not two.
#       Both are admitted at the hi bound, not in the median.
#   NEW THIS ROUND, and the reason the median is HELD rather than raised: a WHO-supported
#   study in Nizi health zone (Ituri), conducted in August and released 15 Oct 2026 (Radio
#   Okapi, 16 Oct), finds that most patients first suspect malaria or poisoning, that those
#   suspecting malaria self-medicate and those suspecting poisoning consult a traditional
#   healer, and that patients therefore reach care only when their condition is irreversible.
#   That is direct, in-this-outbreak evidence that mild and early illness does not enter the
#   confirmed series, i.e. that the confirmed CFR is severity-enriched rather than measuring
#   the disease -- exactly the gap CFR_adj / c_true encodes.  UNICEF's 6 Oct analysis points
#   the same way about the ASCERTAINED series (children are over a quarter of confirmed cases
#   but about a third of deaths; seven in ten confirmed under-fives died, "many before reaching
#   treatment"), as does MSF/Epicentre on 15 Oct (24 of 30 children died at the Butembo centre).
#   Those paediatric figures describe the ascertained, severity-enriched series and so do NOT
#   move c_true directly; they are consistent with it.
#   Net: median and both bounds HELD at 0.365 [0.265, 0.500].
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
#  (a) WHO Secretariat, second IHR (2005) Emergency Committee meeting report (meeting 18 Aug
#      2026, published 28 Aug 2026; indicators to 12 Aug): "Triangulation across multiple
#      methods and data sources further estimated that the true size of the epidemic is 3 to 4
#      times larger than reflected by surveillance data."  67 days stale at this anchor.  A web
#      check on 2026-10-20 again found NO third Emergency Committee meeting and no newer WHO
#      multiplier.
#  (b) Africa CDC, AP copy via ABC News, 2 Sep 2026: "the true number of cases may be three
#      times the recorded figure" -- 46 days stale.
#  (c) Africa CDC's Yap Boum, AP via The Canadian Press, 21 Aug 2026: 30-40% of cases detected,
#      a factor of 2.5-3.3 -- 58 days stale.
#  (d) epiforecasts BVDOutbreakSize joint Bayesian nowcast: cumulative INFECTIONS 30% CrI
#      16,297-19,667, 90% 12,196-25,514 against 8,116 confirmed, "roughly 1.5-3.1x as many
#      infections".  The page was fetched again on 2026-10-20 and still reads "Last updated:
#      1 October 2026 / Data as of: 27 September 2026", so it has NOT been re-run and is now
#      21 days stale at the anchor (13 days last round).  Its denominator is INFECTIONS, so the
#      implied multiplier on SYMPTOMATIC cases is at most what it states.
#  (e) Institute for Disease Modeling / Gates Foundation preprint, 5 Oct 2026
#      (doi 10.64898/2026.09.29.26364338): PCR access probability 0.60 in laboratory-served
#      zones against 0.29 in unserved zones, i.e. an infection-detection probability near
#      0.5-0.6 weighted towards the lab-served epicentre, a factor near 1.7-2.0.  NOT
#      independent of (d): it uses the epiforecasts latent-burden anchor.
#  NOTHING NEW ARRIVED ON EITHER SIDE THIS ROUND.  The only change is that every entry is seven
#  days staler, which argues for WIDENING rather than shifting, and the two directional signals
#  inside the window cancel (surveillance throughput up ~11%, but contact follow-up in the
#  epicentre collapsed and the referral cascade did not move).  So the median is HELD at 2.70
#  after two rounds of shading, and the interval is widened symmetrically for staleness.
EXT_C_MED, EXT_C_LO, EXT_C_HI = 2.70, 1.65, 4.70

# --- external likelihood 2: epiforecasts implied DEATH factor 1/rho_D, TEMPERED -------------
#  Structural CFR 48.6% (90% CrI 37.3-59.7%) x cumulative infections (median ~17,900, 90%
#  12,196-25,514) against the 3,924 confirmed deaths at their own cut-off implies a death
#  reporting rate near 0.45 (factor ~2.2), 90% envelope roughly 0.26-0.86 (factor 1.16-3.85).
#  TEMPERED because (i) their cumulative infection count is prior-dominated (their own
#  diagnostic: the fit moves it by -0.05 prior interquartile ranges against -1.09 for outbreak
#  age), (ii) their structural infection CFR of 48.6% lies above the WHOLE published BDBV
#  benchmark range and above this outbreak's own best-ascertained subgroup (health-care
#  workers, 18-19%), so the near-equality of case and death ascertainment is an identifying
#  assumption rather than a measurement, (iii) their expected_confirmed_deaths_T (30% CrI
#  3,607-3,715) undershoots the 3,924 confirmed deaths at their cut-off by ~6%, a misfit on
#  precisely the death stream, (iv) it is not independent of (d)/(e) above, and (v) it is now
#  21 days stale and has not been re-run.  The temper is CUT 0.30 -> 0.25 for that doubled
#  staleness; the sensitivity block below shows the choice moves the death median by < 0.01.
EXT_D_MED, EXT_D_LO, EXT_D_HI = 2.20, 1.25, 3.85
EXT_D_TEMPER = 0.25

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
EPI_LO30, EPI_HI30, EPI_CONF = 16297.0, 19667.0, 8116.0
sc = C_T / EPI_CONF
print("epiforecasts 30%% CrI on cumulative infections scaled to this anchor: %.0f - %.0f; "
      "implied corrected cases here = %.0f" % (EPI_LO30 * sc, EPI_HI30 * sc, C_T / qC[iM]))

SENS = [
    ("BASE", {}),
    ("c_true 0.181 (Africa CDC 1 Oct health-worker crude, lag-confounded)", {"CT": 0.181}),
    ("c_true 0.192 (WHO 4 Oct health-worker crude, lag-confounded)", {"CT": 0.192}),
    ("c_true 0.251 (EID 2007 post-intervention, ascertainment-adjusted)", {"CT": 0.251}),
    ("c_true 0.281 (health-worker crude at WHO data of 13 Sep)", {"CT": 0.281}),
    ("c_true 0.314 (EID 2007 pre-intervention, ascertainment-adjusted)", {"CT": 0.314}),
    ("c_true 0.328 (pooled BDBV meta-analysis)", {"CT": 0.328}),
    ("c_true 0.460 (IDM preprint infection fatality ratio)", {"CT": 0.460}),
    ("c_true 0.486 (epiforecasts structural infection CFR)", {"CT": 0.486}),
    ("CFR_adj at 3 d delay", {"CA": CFR_ADJ_LO}),
    ("CFR_adj at 10 d delay", {"CA": CFR_ADJ_HI}),
    ("f 0.575 (outside-network share low)", {"F": 0.575}),
    ("f 0.748 (outside-network share high)", {"F": 0.748}),
    ("rho_out 0.455 (widened floor)", {"O": 0.455}),
    ("rho_out 0.559 (Mongbwalu record review)", {"O": 0.559}),
    ("rho_out 0.577 (NK swab per EXPECTED death, backlog as loss)", {"O": 0.577}),
    ("rho_out 0.722 (measured Ituri swab/alert 11-18 Oct)", {"O": 0.722}),
    ("rho_out 0.804 (Ituri swab per BODY REACHED, new denominator)", {"O": 0.804}),
    ("rho_out 0.815 (two-province pooled swab/alert)", {"O": 0.815}),
    ("rho_out 0.865 (WHO SR 19 national safe-burial coverage, 28 d old)", {"O": 0.865}),
    ("rho_out 1.000 (North Kivu swab per NEW alert)", {"O": 1.000}),
    ("resid 1.0 (no residual reporting loss)", {"R": 1.0}),
    ("resid 0.815 (lower bound: governance shock bites)", {"R": 0.815}),
    ("resid 0.910 -> 0.905 (last round's value)", {"R": 0.905}),
    ("no pre-declaration block", {"PD": 1.0, "PC": 1.0}),
]
print("\nsensitivity (deterministic medians, external likelihoods off):")
for name, kw in SENS:
    rc, rd = det(**kw)
    print("  %-64s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
          % (name, rc, 1 / rc, rd, 1 / rd))
print("  %-64s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("both external likelihoods dropped (MC medians)", qC_unw[iM], 1 / qC_unw[iM],
         qD_unw[iM], 1 / qD_unw[iM]))

logw_c = [split_lognormal_logpdf(1.0 / rho_C[i], EXT_C_MED, EXT_C_LO, EXT_C_HI)
          for i in range(N)]
mxc = max(logw_c)
wc = [math.exp(v - mxc) for v in logw_c]
qC_c = wquantiles(rho_C, wc, QS)
qD_c = wquantiles(rho_D, wc, QS)
print("  %-64s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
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
    "community_share_window_11Oct_18Oct": WIN_SHARE,
    "cumulative_community_equivalent_share_g": g_cum,
    "ituri_swab_per_alert": it_s / it_a,
    "ituri_swab_per_body_reached": it_bs / it_bd,
    "ituri_safeburial_per_alert": it_b / it_a,
    "north_kivu_swab_per_new_alert": nk_s / nk_a,
    "north_kivu_swab_per_expected_death": nk_s / nk_e,
    "two_province_swab_per_alert": (it_s + nk_s) / (it_a + nk_a),
    "samples_per_day": sum(SAMPLES) / len(SAMPLES),
    "pooled_positivity": sum(POSITIVES) / sum(SAMPLES),
    "alerts_per_day": sum(ALERTS) / len(ALERTS),
    "validated_suspects_per_day": sum(VALIDATED) / len(VALIDATED),
    "referral_pct_mean": sum(REFERRED_PCT) / len(REFERRED_PCT),
    "contact_followup_pct_mean": sum(FOLLOWUP_PCT) / len(FOLLOWUP_PCT),
    "nk_expected_community_alerts_pct": 100 * sum(a for a, b in NK_EXPECTED_COMMUNITY_ALERTS)
                                        / sum(b for a, b in NK_EXPECTED_COMMUNITY_ALERTS),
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
    "epiforecasts_30CrI_scaled_to_anchor": [EPI_LO30 * sc, EPI_HI30 * sc],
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
