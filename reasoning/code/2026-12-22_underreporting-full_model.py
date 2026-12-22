#!/usr/bin/env python3
# =========================================================================================
# UNDERREPORTING (ASCERTAINMENT) NOWCAST -- 2026 Bundibugyo virus disease outbreak, DR Congo
# forecast_date 2026-12-22 ; information cutoff 2026-12-22T00:58Z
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
# METHOD (unchanged in structure from the 2026-11-10 .. 2026-12-15 rounds)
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
# WHAT IS NEW THIS ROUND (window 13-18 Dec 2026, INSP SitReps N.213 - N.218)
#   * THE MEASURED BURIAL / POST-MORTEM-SWAB CHANNEL IMPROVED MATERIALLY, ON EVERY LIKE-FOR-
#     LIKE READING.  Ituri's swab per handled alert 0.7378 -> 0.8421 and its safe burials per
#     handled alert 0.7061 -> 0.8078; the national narration test passes on ALL SIX days; the
#     province screen flags nobody; Ituri's post-mortem positivity falls to 6.7-7.2% (a wider
#     net finds fewer positives).  North Kivu improves on swabs per NEW alert but its backlog
#     keeps growing (alerts postponed 78 -> 110; carried over 83, 82, 101, 96, 108).
#   * BUT NORTH KIVU STOPPED NARRATING A SWAB COUNT ON ITS THREE WORST DAYS (14, 15, 18 Dec),
#     which would bias the headline ratio UP by selection.  Last round's problem was the
#     opposite (a denominator change); it is handled the same way -- by RECONSTRUCTING a
#     like-for-like reading with two explicit, named imputations, with the unimputed headline
#     and the strict-zero reading both carried in the sensitivity table.
#   * THE RESPONDER-PAY STRIKE SPREAD FROM THE BURIAL PILLAR TO CONTACT TRACING IN NORTH KIVU.
#     National contact follow-up falls 80.91% -> 75.58%; North Kivu falls to 65.6% on 16 Dec
#     with Beni seeing 32% of its contacts on 17 Dec and carrying 2,293 contacts lost for more
#     than 72 hours.  The strike was lifted on the evening of 17 December.
#   * TESTING WIDENED SHARPLY.  Ituri+North Kivu samples analysed per confirmed case
#     7.814 -> 9.657 (+23.6%) with pooled positivity 12.80% -> 10.35%.
#   * INVESTIGATION OF VALIDATED ALERTS IS FLAT AT THE NEW, LOWER LEVEL: 82.93% -> 82.99%
#     (2,454 of 2,957 over six days).  Last round could not tell a narration-convention change
#     from a real deterioration on four days; ten days at the same level now says it is real,
#     and the level is already priced into resid, so the leg contributes a HOLD.
#   * NO NEW OFFICIAL ASCERTAINMENT ESTIMATE.  The WHO Member State deck series was re-checked
#     at this cutoff: the only December Ebola deck is still Item1_11-12.pdf (estimates as of
#     2 Dec), so the Imperial/INRB anchor is held and is now 16 days behind the anchor.
#   * epiforecasts HAS REFRESHED (data to 12 Dec, page updated 15 Dec) and its convergence
#     diagnostics improved materially, so the external DEATH likelihood is recomputed and its
#     temper raised 0.28 -> 0.32.
#   * COUNT HARMONISATION STRENGTHENED AGAIN: ECDC's 17 Dec update reproduces the series' 15
#     Dec national AND Ituri rows exactly, and WHO's 18 Dec figures (13,566 / 6,800) reproduce
#     the ANCHOR row itself.  Ituri's organic death trajectory is +409 past the 30 Oct
#     harmonised figure after 48 reporting days.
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
CFR_JSON = os.path.join(CODE, "2026-12-22_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-12-22_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-12-22_full.csv")

FORECAST_DATE = "2026-12-22"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-12-22T00:58:00Z"       # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261222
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
CONTRACT_ANCHOR = "2026-12-18"          # what the runtime frame says the series implies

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
assert ANCHOR == CONTRACT_ANCHOR, "series-derived anchor must equal the runtime frame's"
assert (C_T, D_T) == (13566.0, 6800.0), "anchor counts must be the series' own"
# the final series row (2026-12-19) carries recoveries and isolation but BLANK cumulative
# confirmed cases/deaths, so it is not the anchor.  Asserted so a future fill-in fails here.
_raw_last = raw_rows[-1]
assert _raw_last[0] == "2026-12-19" and _raw_last[1] == "" and _raw_last[2] == "", \
    "the 2026-12-19 row is expected to carry no cumulative confirmed case/death figure"
rec_rows = [(x[0], x[3]) for x in use if x[3] is not None]
REC_SERIES, REC_ASOF = float(rec_rows[-1][1]), rec_rows[-1][0]
ISO_ANCHOR = use[-1][4]

SERIES_DATES = set(x[0] for x in use)
assert "2026-11-02" not in SERIES_DATES, "the 2026-11-02 gap is expected and handled"
GAP_DATE = "2026-11-02"
WIN_DATES = ["2026-12-13", "2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17",
             "2026-12-18"]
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
# independently puts the average delay from symptom onset to NOTIFICATION at about 4 days.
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
      % (D_T / (D_T + float(by[ANCHOR][3])), (D_T + float(by[ANCHOR][3])) / C_T))
print("series rows used: %d" % len(use))
for k, v in table.items():
    print("  delay %-8s u_T=%.4f  CFR_adj=%.4f" % (k, v["u_T"], v["cfr_adj"]))
print("central CFR_adj (SERIES basis) = %.4f  (range %.4f - %.4f over 3-10 d mean delay);"
      " delay inflates the apparent CFR by %+.1f%%"
      % (CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, 100 * (CFR_ADJ_MED / crude - 1)))

# --- anchor-window arithmetic closure of the community / intra-CTE death split -------------
# INSP SitReps N.213 (13 Dec) .. N.218 (18 Dec) as narrated in
# data/spread-summaries/spread_summary.json row 0 (national record).  SIX reporting days.
SPLIT = {"2026-12-13": (29, 7), "2026-12-14": (26, 17), "2026-12-15": (19, 13),
         "2026-12-16": (20, 11), "2026-12-17": (14, 12), "2026-12-18": (22, 11)}
CASE_NEW = {"2026-12-13": 67, "2026-12-14": 68, "2026-12-15": 46, "2026-12-16": 53,
            "2026-12-17": 48, "2026-12-18": 73}
WIN_START = "2026-12-12"
WIN_START_D = float(by[WIN_START][2])
WIN_START_C = float(by[WIN_START][1])

death_gap, case_gap = {}, {}
prev_d, prev_c2 = WIN_START_D, WIN_START_C
for k in WIN_DATES:
    sd_ = float(by[k][2]) - prev_d
    sc_ = float(by[k][1]) - prev_c2
    death_gap[k] = sd_ - sum(SPLIT[k])
    case_gap[k] = sc_ - CASE_NEW[k]
    prev_d, prev_c2 = float(by[k][2]), float(by[k][1])

com_win = sum(v[0] for v in SPLIT.values())
tot_win = sum(sum(v) for v in SPLIT.values())
series_d_inc = float(by[ANCHOR][2]) - WIN_START_D
series_c_inc = float(by[ANCHOR][1]) - WIN_START_C
NARRATED_D = tot_win
NARRATED_C = sum(CASE_NEW.values())
print("\nanchor window %s .. %s (INSP SitReps N.213 - N.218)" % (WIN_DATES[0], WIN_DATES[-1]))
print("  reporting day | community | in CTE | total | series d-deaths | narrated cases |"
      " series d-cases")
for k in WIN_DATES:
    print("  %s   %8d %8d %7d %14d %15d %14d"
          % (k, SPLIT[k][0], SPLIT[k][1], sum(SPLIT[k]),
             sum(SPLIT[k]) + death_gap[k], CASE_NEW[k], CASE_NEW[k] + case_gap[k]))
print("  totals: community %d, in CTE %d, narrated deaths %d vs series %.0f (gap %+.0f);"
      " narrated cases %d vs series %.0f (gap %+.0f)"
      % (com_win, tot_win - com_win, NARRATED_D, series_d_inc, series_d_inc - NARRATED_D,
         NARRATED_C, series_c_inc, series_c_inc - NARRATED_C))
# Each stream closes to within ONE unit, and the whole discrepancy is on 13 Dec, whose
# narrated cumulative totals (13,278 / 6,635) DO match the series: INSP's stated "new" figures
# for that day are each one short of its own cumulative increment.  Asserted as a bound.
for k in WIN_DATES:
    assert abs(death_gap[k]) <= 1 and abs(case_gap[k]) <= 1, "narration gap >1 unit at " + k
assert [k for k in WIN_DATES if death_gap[k] != 0] == ["2026-12-13"]
assert [k for k in WIN_DATES if case_gap[k] != 0] == ["2026-12-13"]

WIN_SHARE = com_win / tot_win                 # incident community share, narrated basis
COM_EQUIV_INC = com_win * series_d_inc / tot_win   # scaled to the series increment
# Cumulative community-equivalent share g, carried forward from the 2026-12-15 run's
# diagnostics (g = 0.6168326699790452 at 6,598 cumulative confirmed deaths).
G_PREV = 0.6168326699790452
G_PREV_D = 6598.0
assert G_PREV_D == WIN_START_D, "the carried-forward g must attach to the window start"
g_cum = (G_PREV * G_PREV_D + COM_EQUIV_INC) / D_T
WIN_SHARE_HIST = [0.760, 0.683, 0.617, 0.629, 0.704, 0.644, 0.647, 0.600, 0.668, 0.643,
                  0.596, 0.646, 0.645, 0.632, 0.590]
print("  incident community share %.4f (previous window %.4f; mean of the %d earlier windows"
      " %.3f)" % (WIN_SHARE, WIN_SHARE_HIST[-1], len(WIN_SHARE_HIST), sum(WIN_SHARE_HIST)
                  / len(WIN_SHARE_HIST)))
print("  cumulative community-equivalent share g = (%.6f x %.0f + %.2f) / %.0f = %.6f"
      % (G_PREV, G_PREV_D, COM_EQUIV_INC, D_T, g_cum))
print("  window incident CFR = %.0f/%.0f = %.4f ; cases/day %.1f (prev 64.6);"
      " deaths/day %.1f (prev 38.0)"
      % (series_d_inc, series_c_inc, series_d_inc / series_c_inc,
         series_c_inc / len(WIN_DATES), series_d_inc / len(WIN_DATES)))

# External corroboration of g, all about DEATHS and so comparable with g:
NK_OUTSIDE_SHARE = 453.0 / 725.0            # North Kivu provincial, 25 Nov 2026
AFRICACDC_OUTSIDE_SHARE_5NOV = 0.60         # Africa CDC ">60%", 5 Nov 2026
WHO_DG_OUTSIDE_SHARE_9DEC = 0.60            # WHO DG to the UN Security Council, 9 Dec 2026
WHO_DG_OUTSIDE_SHARE_21DEC = 0.60           # WHO, repeated 20-21 Dec 2026 (Africanews/AP/AFP)
WHO_DECK_COMMUNITY_DEATH_SHARE = 0.70       # WHO MS deck, 11 Dec 2026: "stable at ~70%"
MANDIMA_COMMUNITY_DEATHS = (300.0, 511.0)   # Mandima health zone, ACP 14/15 Dec 2026 (">300")
# North Kivu's death-alert ORIGIN breakdowns size the "counted-but-outside-the-ETC" middle
# category that CAPS the f offset.  THREE new in-window breakdowns (npi idx 70):
NK_ALERT_ORIGIN = {"2026-12-05": {"community": 35, "health_care_establishment": 41,
                                  "treatment_centre": 11},
                   "2026-12-07": {"community": 18, "health_care_establishment": 56,
                                  "treatment_centre": 10},
                   "2026-12-15": {"community": 27, "health_care_establishment": 26,
                                  "treatment_centre": 10},
                   "2026-12-16": {"community": 31, "health_care_establishment": 52,
                                  "treatment_centre": 4},
                   "2026-12-17": {"community": 23, "health_care_establishment": 49,
                                  "treatment_centre": 11}}
for _k, _v in NK_ALERT_ORIGIN.items():
    if _k in ("2026-12-15", "2026-12-16", "2026-12-17"):
        assert sum(_v.values()) in (63, 87, 83), "NK origin split must sum to its new alerts"
print("  external corroboration of g (all about deaths): North Kivu 25 Nov %.3f ;"
      " Africa CDC 5 Nov >=%.2f ; WHO DG 9 Dec %.2f ; WHO 20-21 Dec %.2f ;"
      " WHO deck 11 Dec %.2f ; Mandima 14 Dec %.3f"
      % (NK_OUTSIDE_SHARE, AFRICACDC_OUTSIDE_SHARE_5NOV, WHO_DG_OUTSIDE_SHARE_9DEC,
         WHO_DG_OUTSIDE_SHARE_21DEC, WHO_DECK_COMMUNITY_DEATH_SHARE,
         MANDIMA_COMMUNITY_DEATHS[0] / MANDIMA_COMMUNITY_DEATHS[1]))
_hce = sum(v["health_care_establishment"] for k, v in NK_ALERT_ORIGIN.items()
           if k >= "2026-12-15")
_all = sum(sum(v.values()) for k, v in NK_ALERT_ORIGIN.items() if k >= "2026-12-15")
NK_HCE_SHARE_NOW = _hce / _all
print("  North Kivu death-alert origin, 15-17 Dec: health-care establishments %d of %d"
      " = %.1f%% -- outside the ETC network but COUNTED, which is what caps the f offset"
      % (_hce, _all, 100 * NK_HCE_SHARE_NOW))

# --- THE 29 OCTOBER ITURI DATA HARMONISATION: STILL OUT OF THE COUNT, NOW 48 DAYS ----------
ITURI_CUM_D = {"2026-12-13": 4104.0, "2026-12-14": 4123.0, "2026-12-15": 4137.0,
               "2026-12-16": 4144.0, "2026-12-17": 4151.0, "2026-12-18": 4159.0}
HARM_ITURI_PRE, HARM_ITURI_POST = 3436.0, 3750.0
HARM_BLOCK = HARM_ITURI_POST - HARM_ITURI_PRE
EVER_D_IF_REAL = D_T + HARM_BLOCK
HARM_RATIO_IF_REAL = D_T / EVER_D_IF_REAL
ITURI_CUM_D_ANCHOR = ITURI_CUM_D[ANCHOR]
HARM_DAYS_OUT = 48
_prev = 0.0
for k in WIN_DATES:
    assert ITURI_CUM_D[k] >= _prev, "Ituri cumulative deaths must be monotone"
    _prev = ITURI_CUM_D[k]
assert ITURI_CUM_D_ANCHOR > HARM_ITURI_POST, "Ituri has run past the harmonised figure"
# FIVE independent official reproductions of the series are now on record, two of them inside
# this window and one of them AT THE ANCHOR ROW ITSELF:
WHO_DECK_ASOF, WHO_DECK_NAT = "2026-12-07", (12888.0, 6416.0, 3637.0)
ECDC_DEC10_ASOF, ECDC_DEC10_NAT, ECDC_DEC10_ITURI_D = "2026-12-08", (12956.0, 6445.0), 4032.0
ECDC_DEC17_ASOF, ECDC_DEC17_NAT, ECDC_DEC17_ITURI_D = "2026-12-15", (13392.0, 6710.0), 4137.0
WHO_18DEC_NAT = (13566.0, 6800.0)         # WHO figures as of 18 Dec, via Actualite.cd 21 Dec
assert (float(by[WHO_DECK_ASOF][1]), float(by[WHO_DECK_ASOF][2])) == WHO_DECK_NAT[:2]
assert (float(by[ECDC_DEC10_ASOF][1]), float(by[ECDC_DEC10_ASOF][2])) == ECDC_DEC10_NAT
assert (float(by[ECDC_DEC17_ASOF][1]), float(by[ECDC_DEC17_ASOF][2])) == ECDC_DEC17_NAT
assert ECDC_DEC17_ITURI_D == ITURI_CUM_D["2026-12-15"], "ECDC must reproduce the Ituri row"
assert (C_T, D_T) == WHO_18DEC_NAT, "WHO's 18 Dec figures must reproduce the anchor row"
print("\n29 Oct Ituri harmonisation: block %.0f deaths, OUT of the count for %d reporting days;"
      " Ituri organic cumulative deaths %.0f at the anchor = %+.0f PAST the harmonised %.0f;"
      " if the block were real the series would carry %.4f of ever-reported deaths"
      % (HARM_BLOCK, HARM_DAYS_OUT, ITURI_CUM_D_ANCHOR,
         ITURI_CUM_D_ANCHOR - HARM_ITURI_POST, HARM_ITURI_POST, HARM_RATIO_IF_REAL))
print("  official reproductions of the series: WHO deck 7 Dec (national), ECDC 10 Dec"
      " (national + Ituri), ECDC 17 Dec (national + Ituri), WHO 18 Dec (THE ANCHOR ROW)")

# --- direct swab-per-death-alert measurements in the anchor window (all in-repo) ------------
# INSP daily safe-burial reporting, data/npi-summaries/npi_summary.json (Ituri idx 4;
# North Kivu idx 70; Haut-Uele idx 119; Tshopo idx 112; Bas-Uele idx 182).
#
# ITURI.  As in every previous round the denominator is the narrated "alerts handled/received"
# figure (which includes alerts carried over), so the cross-round comparison is like-for-like.
# The new-alerts-only variant is computed and printed as well.
ITURI_ALERTS = {"2026-12-13": 75, "2026-12-14": 43, "2026-12-15": 82, "2026-12-16": 80,
                "2026-12-17": 82, "2026-12-18": 75}
ITURI_CARRIED = {"2026-12-13": 8, "2026-12-14": 7, "2026-12-15": 2, "2026-12-16": 7,
                 "2026-12-17": 13, "2026-12-18": 13}
ITURI_BURIALS = {"2026-12-13": 63, "2026-12-14": 38, "2026-12-15": 66, "2026-12-16": 64,
                 "2026-12-17": 66, "2026-12-18": 56}
ITURI_SWABS = {"2026-12-13": 68, "2026-12-14": 38, "2026-12-15": 62, "2026-12-16": 69,
               "2026-12-17": 68, "2026-12-18": 63}
ITURI_PCT = {"2026-12-13": 0.84, "2026-12-14": 0.88, "2026-12-15": 0.805,
             "2026-12-16": 0.80, "2026-12-17": 0.80, "2026-12-18": 0.747}
ITURI_ALERTS_NEW_ONLY = {k: ITURI_ALERTS[k] - ITURI_CARRIED[k] for k in ITURI_ALERTS}
for k in ITURI_ALERTS:
    assert abs(ITURI_BURIALS[k] / ITURI_ALERTS[k] - ITURI_PCT[k]) < 0.02, \
        "Ituri's own stated completion rate must reproduce burials/alerts at " + k

# NORTH KIVU.  Two alert denominators are carried, as last round: AS PROCESSED (new + carried
# over) and NEW ALERTS ONLY.  Calibration uses NEW ALERTS ONLY, as last round.
# 14 Dec narrates NO counts at all (only the Beni providers' strike), so it is excluded
# entirely.  13 Dec is narrated as "85 death alerts were received (83 of them carried over
# from the previous day)"; read literally that would make 2 alerts new, which is incompatible
# with every other day and with the 78 postponed on 12 Dec, so it is read -- as on every other
# day of the window -- as 85 NEW in addition to 83 carried over.  Flagged, not hidden.
NK_ALERTS_NEW_ONLY = {"2026-12-13": 85, "2026-12-15": 63, "2026-12-16": 87,
                      "2026-12-17": 83, "2026-12-18": 90}
NK_CARRIED = {"2026-12-13": 83, "2026-12-15": 82, "2026-12-16": 101, "2026-12-17": 96,
              "2026-12-18": 0}
NK_ALERTS = {k: NK_ALERTS_NEW_ONLY[k] + NK_CARRIED[k] for k in NK_ALERTS_NEW_ONLY}
NK_BURIALS = {"2026-12-13": 70, "2026-12-15": 45, "2026-12-16": 91, "2026-12-17": 57,
              "2026-12-18": 78}
NK_SWABS_NARRATED = {"2026-12-13": 76, "2026-12-16": 78, "2026-12-17": 75}
NK_POSTPONED = {"2026-12-13": 78, "2026-12-15": 99, "2026-12-16": 96, "2026-12-17": 110}

# THE ONE NEW METHOD CHOICE OF THIS ROUND, STATED AS TWO NAMED PARAMETERS.
# North Kivu narrated a swab count on only three of its five counted days.  The two days it
# did not are exactly the two worst days (15 Dec, mid-strike; 18 Dec, the day after it was
# lifted), so pooling only the narrated days would read a SELECTION as an improvement.  Both
# missing days do say something about swabbing, and the two imputations follow that narration:
#   18 Dec: "no body being left unswabbed"            -> swabs = 1.00 x burials
#   15 Dec: strike at Beni, "failures of post-mortem swabbing" named but not counted
#                                                     -> swabs = 0.50 x burials
# The unimputed (narrated-days-only) and strict-zero readings are both in the sensitivity file.
NK_IMPUTE_FRAC = {"2026-12-18": 1.00, "2026-12-15": 0.50}
NK_SWABS = dict(NK_SWABS_NARRATED)
for k, fr in NK_IMPUTE_FRAC.items():
    NK_SWABS[k] = fr * NK_BURIALS[k]

# HAUT-UELE: publishes both counts on most days; kept OUT of the headline pool, as last round.
HU_ALERTS = {"2026-12-13": 5, "2026-12-14": 6, "2026-12-15": 4, "2026-12-16": 0,
             "2026-12-17": 5, "2026-12-18": 1}
HU_BURIALS = {"2026-12-13": 5, "2026-12-14": 3, "2026-12-15": 3, "2026-12-16": 3,
              "2026-12-17": 5, "2026-12-18": 1}
HU_SWABS = {"2026-12-13": 5, "2026-12-14": 3, "2026-12-15": 5, "2026-12-16": 5,
            "2026-12-17": 5, "2026-12-18": 1}
# TSHOPO: (swabs, NEW alerts, burials) on the days publishing a swab count and a denominator.
TSHOPO_SWAB = {"2026-12-13": (2, 14, 0), "2026-12-14": (0, 11, 0), "2026-12-18": (1, 12, 0)}
# BAS-UELE: kept OUT of the headline pool for cross-round comparability.
BU_SWAB = {"2026-12-13": (2, 16, 0), "2026-12-14": (2, 3, 0), "2026-12-15": (1, 2, 0),
           "2026-12-17": (1, 1, 0), "2026-12-18": (0, 1, 0)}

# --- THE FALSIFIABLE NARRATION TEST --------------------------------------------------------
# A community death enters the series only as a death CONFIRMED BY POST-MORTEM SWAB, so on any
# reporting day the national narrated swab total must be at least the day's confirmed community
# deaths.  Computed on the NARRATED swabs only -- the imputations are NOT used here.
nat_swabs = {}
for k in WIN_DATES:
    nat_swabs[k] = (ITURI_SWABS.get(k, 0) + NK_SWABS_NARRATED.get(k, 0)
                    + HU_SWABS.get(k, 0) + TSHOPO_SWAB.get(k, (0, 0, 0))[0]
                    + BU_SWAB.get(k, (0, 0, 0))[0])
FAIL_DAYS = [k for k in WIN_DATES if nat_swabs[k] < SPLIT[k][0]]
print("\nfalsifiable narration test (national narrated swabs >= confirmed community deaths):")
for k in WIN_DATES:
    print("  %s  narrated swabs %3d   confirmed community deaths %2d   %s"
          % (k, nat_swabs[k], SPLIT[k][0], "FAIL" if k in FAIL_DAYS else "ok"))
assert FAIL_DAYS == [], "the test is expected to pass on all six days this window"
print("  -> ZERO failing days of six (zero of seven last window): the test passes for a"
      " second consecutive window, on narrated swabs alone.")

# PROVINCE SCREEN, the same consistent rule across rounds: a province-day whose narrated swabs
# fall below a quarter of that province's own burials carried out that day is under-narrating.
SCREEN = 0.25
SCR = {}
for prov, sw, bu in (("Ituri", ITURI_SWABS, ITURI_BURIALS),
                     ("North Kivu", NK_SWABS_NARRATED, NK_BURIALS)):
    SCR[prov] = [k for k in sorted(sw) if sw[k] < SCREEN * bu.get(k, 1)]
print("  province screen (narrated swabs < %.0f%% of that province's own burials) ->"
      " under-narrating province-days: %s" % (100 * SCREEN, SCR))
assert SCR["Ituri"] == [] and SCR["North Kivu"] == []


def pool_sw(sw, al, drop=()):
    s = a = 0.0
    for k in sw:
        if k in drop:
            continue
        s += sw[k]
        a += al[k]
    return s, a


it_s, it_a = pool_sw(ITURI_SWABS, ITURI_ALERTS)
it_s_new, it_a_new = pool_sw(ITURI_SWABS, ITURI_ALERTS_NEW_ONLY)
nk_s_nar, nk_a_nar = pool_sw(NK_SWABS_NARRATED, NK_ALERTS_NEW_ONLY)
nk_s, nk_a_new = pool_sw(NK_SWABS, NK_ALERTS_NEW_ONLY)
nk_s_proc, nk_a_proc = pool_sw(NK_SWABS, NK_ALERTS)
hu_s, hu_a = pool_sw(HU_SWABS, HU_ALERTS)
it_bu, it_al = float(sum(ITURI_BURIALS.values())), float(sum(ITURI_ALERTS.values()))
it_al_new = float(sum(ITURI_ALERTS_NEW_ONLY.values()))
nk_bu = float(sum(NK_BURIALS.values()))
nk_al_new = float(sum(NK_ALERTS_NEW_ONLY.values()))
nk_al_proc = float(sum(NK_ALERTS.values()))
hu_bu = float(sum(HU_BURIALS.values()))
ts_s = float(sum(v[0] for v in TSHOPO_SWAB.values()))
ts_a = float(sum(v[1] for v in TSHOPO_SWAB.values()))
bu_s = float(sum(v[0] for v in BU_SWAB.values()))
bu_a = float(sum(v[1] for v in BU_SWAB.values()))

# POOL = the SAME three provinces as the last three rounds (Ituri, North Kivu, Tshopo).
POOL3_IMPUTED = (it_s + nk_s + ts_s) / (it_a + nk_a_new + ts_a)
POOL3_NARRATED_ONLY = (it_s + nk_s_nar + ts_s) / (it_a + nk_a_nar + ts_a)
POOL3_ZERO_IMPUTE = (it_s + nk_s_nar + ts_s) / (it_a + nk_al_new + ts_a)
POOL3_AS_PROCESSED = (it_s + nk_s + ts_s) / (it_a + nk_a_proc + ts_a)
POOL4_IMPUTED = (it_s + nk_s + ts_s + hu_s) / (it_a + nk_a_new + ts_a + hu_a)
# Previous window (2026-12-06..12) on the SAME rules, from
# reasoning/code/2026-12-15_underreporting-full_diagnostics.json.
POOL_PREVW_SCREEN = 0.747809152872444
BURIAL_PER_NEW_ALERT_PREV = 0.7952755905511811
ITURI_SWAB_PER_ALERT_PREV = 0.7378435517970402
ITURI_BURIAL_PER_ALERT_PREV = 0.7061310782241015
NK_SWAB_PER_NEW_ALERT_PREV = 0.7624309392265194
NK_BURIAL_PER_NEW_ALERT_PREV = 0.8729281767955801
TSHOPO_SWAB_PER_ALERT_PREV = 0.0958904109589041

BURIAL_PER_NEW_ALERT_NOW = (it_bu + nk_bu) / (it_al + nk_al_new)
print("\nswab / safe-burial per death alert in the anchor window:")
print("  Ituri        swabs/handled alert %.0f/%.0f = %.4f   (%.4f last window)"
      % (it_s, it_a, it_s / it_a, ITURI_SWAB_PER_ALERT_PREV))
print("  Ituri        swabs/NEW alert     %.0f/%.0f = %.4f   (0.8430 last window, same rule)"
      % (it_s_new, it_a_new, it_s_new / it_a_new))
print("  Ituri        burials/handled alert %.0f/%.0f = %.4f   (%.4f last window)"
      % (it_bu, it_al, it_bu / it_al, ITURI_BURIAL_PER_ALERT_PREV))
print("  North Kivu   swabs/NEW alert, NARRATED DAYS ONLY %.0f/%.0f = %.4f   (%.4f last window)"
      % (nk_s_nar, nk_a_nar, nk_s_nar / nk_a_nar, NK_SWAB_PER_NEW_ALERT_PREV))
print("  North Kivu   swabs/NEW alert, IMPUTED (15 Dec x%.2f, 18 Dec x%.2f of burials)"
      " %.1f/%.0f = %.4f"
      % (NK_IMPUTE_FRAC["2026-12-15"], NK_IMPUTE_FRAC["2026-12-18"], nk_s, nk_a_new,
         nk_s / nk_a_new))
print("  North Kivu   swabs/alert AS PROCESSED %.1f/%.0f = %.4f"
      % (nk_s_proc, nk_a_proc, nk_s_proc / nk_a_proc))
print("  North Kivu   burials/NEW alert %.0f/%.0f = %.4f   (%.4f last window)"
      % (nk_bu, nk_al_new, nk_bu / nk_al_new, NK_BURIAL_PER_NEW_ALERT_PREV))
print("  North Kivu   BACKLOG: alerts postponed at the end of %d narrated days, %s"
      " (mean %.1f/day against %.1f new alerts/day) -- still growing"
      % (len(NK_POSTPONED), sorted(NK_POSTPONED.values()),
         sum(NK_POSTPONED.values()) / len(NK_POSTPONED), nk_al_new / 5.0))
print("  Ituri+NK     burials / NEW alert %.0f/%.0f = %.4f   (%.4f last window)"
      % (it_bu + nk_bu, it_al + nk_al_new, BURIAL_PER_NEW_ALERT_NOW,
         BURIAL_PER_NEW_ALERT_PREV))
print("  Haut-Uele    %.0f/%.0f swabs per alert (kept OUT of the headline pool)" % (hu_s, hu_a))
print("  Tshopo       %.0f/%.0f = %.4f   (%.4f last window) -- NO complete safe burial on"
      " 13, 14 or 18 Dec" % (ts_s, ts_a, ts_s / ts_a, TSHOPO_SWAB_PER_ALERT_PREV))
print("  Bas-Uele     %.0f/%.0f = %.4f   (kept OUT of the headline pool)"
      % (bu_s, bu_a, bu_s / bu_a))
print("  POOLED (Ituri+NK+Tshopo) swabs/alert, screen-consistent:")
print("      IMPUTED (headline)      %.4f      narrated-days-only %.4f"
      % (POOL3_IMPUTED, POOL3_NARRATED_ONLY))
print("      strict-zero imputation  %.4f      as-processed       %.4f"
      % (POOL3_ZERO_IMPUTE, POOL3_AS_PROCESSED))
print("      last window (same rule) %.4f" % POOL_PREVW_SCREEN)
print("  + Haut-Uele variant %.4f" % POOL4_IMPUTED)

# WHO's INDEPENDENT weekly national safe-burial COMPLETION measure (burials completed per
# burial REQUEST).  STILL NO UPDATE: the newest WHO AFRO external situation report is 27
# (data to 15 Nov), re-checked on the WHO AFRO DRC publications index at this cutoff -- FIVE
# rounds running.  The 11 Dec deck's ">95% of deaths have safe and dignified burials" is on a
# DIFFERENT denominator (deaths already known to the system, not burial REQUESTS), so it is
# recorded as supportive context and NOT used to calibrate rho_out.
WHO_SDB_W46 = (1226.0, 1356.0)         # 9-15 Nov (epidemiological week 46), carried forward
WHO_SDB_W45 = (1247.0, 1379.0)         # 2-8 Nov  (epidemiological week 45)
WHO_SDB_UPDATED_THIS_ROUND = False
WHO_DECK_SDB_OF_DEATHS = 0.95
print("\nWHO independent national safe-burial COMPLETION (per REQUEST): STILL NO UPDATE at this"
      " cutoff (newest WHO AFRO external situation report is 27, data to 15 Nov -- five rounds);"
      " carried forward week 46 %.4f, week 45 %.4f."
      % (WHO_SDB_W46[0] / WHO_SDB_W46[1], WHO_SDB_W45[0] / WHO_SDB_W45[1]))

# --- ZONES WITH NO BURIAL / TESTING SERVICE AT ALL (the gap every ratio above is blind to) ---
# Every ratio above CONDITIONS on an alert having been raised AND narrated by a province that
# was reporting.  A health zone with no burial team, no testing and no narration contributes
# NOTHING to either side.  Evidence inside or adjacent to this window, all in-repo:
#   * the Beni responder-pay strike (14-17 Dec, lifted the evening of 17 Dec) suspended safe
#     burials and contact tracing across North Kivu health zones -- the province now carrying
#     most new cases;
#   * zones DROP OUT of Ituri's own contact-follow-up denominator: on 18 Dec the Ituri figure
#     covers only 12 of its health zones and excludes BUNIA and RWAMPARA; on 19 Dec it covers
#     14, still without Bunia;
#   * Haut-Uele reports from 3 of its 13 laboratories (23.1%) on EVERY day of the window, and
#     Rungu saw 12 of its 131 contacts (9.2%) because 119 had moved away after armed exactions;
#   * Bas-Uele, Nord-Ubangi and Sud-Ubangi carry NO contact under follow-up at all;
#   * three petrol-bomb attacks on Beni health facilities on 16 Dec (two on the MSF ETC, the
#     third on a supported health centre; the community response committee's own office was
#     partly burned), and six burial-team members reported attacked in Ituri in the week to
#     21 Dec;
#   * the seven Ituri health zones cut off for about two weeks (Reuters 10 Dec) fall mostly in
#     the PREVIOUS window and are not restated this round.
# The parameter is therefore HELD at last round's level: the gap persists at about the same
# size and is already priced in, so family E contributes a HOLD rather than a further cut.
ZONE_GAP_PREV = 0.10
ZONE_GAP_NOW = 0.10
BENI_STRIKE_DAYS = ["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17"]
ITURI_FOLLOWUP_ZONES_18DEC = (12, 28)   # 12 of 28 affected zones in the 18 Dec table
MORGUE_BENI = (98.0, 26.0)              # Beni HGR morgue, 98 bodies against 26 places, 18 Dec

# --- REUTERS SATELLITE EXCESS-MORTALITY READING (external, bounding check on rho_D) ---------
REUTERS_BUNIA_OFFICIAL, REUTERS_BUNIA_EXCESS = 707.0, 1077.0
REUTERS_BUNIA_TRAJECTORY = {"late June": (580.0, 580.0 / 7.0),
                            "September": (950.0, 950.0 / 2.0),
                            "early November": (1077.0, 707.0)}
REUTERS_MONGBWALU_EXCESS_RATIO = 1.25
BUNIA_IMPLIED_RHO_D = REUTERS_BUNIA_OFFICIAL / REUTERS_BUNIA_EXCESS
IMPERIAL_REGIONAL_RATIO = 0.34 / 0.46
BUNIA_SCALED_NATIONAL = BUNIA_IMPLIED_RHO_D * IMPERIAL_REGIONAL_RATIO
MONGBWALU_LARGEST_ONLY = 1.0 / REUTERS_MONGBWALU_EXCESS_RATIO
MONGBWALU_RECORD_REVIEW = 57.0 / 102.0

# --- national surveillance-throughput indicators of the window (in-repo) --------------------
# Test coverage is read on the Ituri + North Kivu provincial totals (the national daily
# "samples analysed" headline stopped after 5 December).  Days on which BOTH provinces publish
# an ANALYSED count: 14-18 Dec (13 Dec publishes Ituri's RECEIVED count only).  The six-day
# variant using Ituri's 13 Dec received count is printed and carried in the diagnostics.
SAMPLES_ITNK = {"2026-12-14": 245 + 229, "2026-12-15": 160 + 273, "2026-12-16": 228 + 376,
                "2026-12-17": 244 + 277, "2026-12-18": 266 + 435}
CASES_ITNK = {"2026-12-14": 27 + 38, "2026-12-15": 15 + 30, "2026-12-16": 17 + 36,
              "2026-12-17": 15 + 33, "2026-12-18": 19 + 53}
SAMPLES_ITNK_6D = dict(SAMPLES_ITNK); SAMPLES_ITNK_6D["2026-12-13"] = 199 + 300
CASES_ITNK_6D = dict(CASES_ITNK); CASES_ITNK_6D["2026-12-13"] = 15 + 51
SPC_NOW = sum(SAMPLES_ITNK.values()) / sum(CASES_ITNK.values())
SPC_NOW_6D = sum(SAMPLES_ITNK_6D.values()) / sum(CASES_ITNK_6D.values())
POS_NOW = sum(CASES_ITNK.values()) / sum(SAMPLES_ITNK.values())
SPC_PREV = 7.8136363636363635          # last window, same provincial basis (diagnostics)
POS_PREV = 0.12798138452588714

# INSP daily surveillance line (context idx 215): validated alerts, investigated suspects and
# suspects transferred to a transit / treatment centre.  All SIX days publish the full triple.
SURV = {"2026-12-13": {"validated": 435, "investigated": 369, "transferred": 202},
        "2026-12-14": {"validated": 473, "investigated": 358, "transferred": 242},
        "2026-12-15": {"validated": 556, "investigated": 434, "transferred": 284},
        "2026-12-16": {"validated": 492, "investigated": 478, "transferred": 277},
        "2026-12-17": {"validated": 459, "investigated": 379, "transferred": 261},
        "2026-12-18": {"validated": 542, "investigated": 436, "transferred": 299}}
INV_NOW = (sum(SURV[k]["investigated"] for k in WIN_DATES)
           / sum(SURV[k]["validated"] for k in WIN_DATES))
INV_PREV = 0.8292558613659531          # last window (9-12 Dec), from the diagnostics
REFER_NOW = (sum(SURV[k]["transferred"] for k in WIN_DATES)
             / sum(SURV[k]["investigated"] for k in WIN_DATES))
REFER_END_TO_END = (sum(SURV[k]["transferred"] for k in WIN_DATES)
                    / sum(SURV[k]["validated"] for k in WIN_DATES))
REFER_PREV = 0.5810678021618081
REFER_E2E_PREV = 0.5236127508854782
# WHO Member State deck, 11 Dec 2026, on a WIDER denominator (all alerts, 21 days to ~2 Dec):
WHO_DECK_ALERTS_INVESTIGATED = (87664.0, 88663.0)
# INSP now also publishes the full alert funnel on 18-19 Dec: 5,361 alerts notified, 100%
# verified, 542 (10.1%) validated as suspected cases.
INSP_ALERT_FUNNEL_18DEC = {"notified": 5361.0, "verified": 5361.0, "validated": 542.0}

# INSP daily national contact follow-up (context idx 18): all six days publish the raw pair.
FOLLOWUP_PAIRS = {"2026-12-13": (25399, 32169), "2026-12-14": (21460, 28842),
                  "2026-12-15": (23713, 31873), "2026-12-16": (23009, 30910),
                  "2026-12-17": (18410, 25055), "2026-12-18": (20669, 26575)}
FOLLOWUP_RATES = {"2026-12-13": 0.790, "2026-12-14": 0.744, "2026-12-15": 0.744,
                  "2026-12-16": 0.744, "2026-12-17": 0.735, "2026-12-18": 0.778}
for k, (seen, tot) in FOLLOWUP_PAIRS.items():
    assert abs(seen / tot - FOLLOWUP_RATES[k]) < 0.005, "follow-up pair must match rate at " + k
follow_mean = sum(FOLLOWUP_RATES.values()) / len(FOLLOWUP_RATES)
follow_pooled = (sum(v[0] for v in FOLLOWUP_PAIRS.values())
                 / sum(v[1] for v in FOLLOWUP_PAIRS.values()))
FOLLOW_PREV_RATE_MEAN = 0.809142857142857
FOLLOW_NOW, FOLLOW_PREV = follow_mean, FOLLOW_PREV_RATE_MEAN
NK_FOLLOWUP_TROUGH = (12630.0, 19242.0)      # North Kivu, 16 Dec: 65.6%
BENI_FOLLOWUP_TROUGH = (2059.0, 6465.0)      # Beni health zone, 17 Dec: 32%
BENI_LOST_TO_FOLLOWUP_72H = 2293.0
ISOLATION = [by[k][4] for k in WIN_DATES]
ACTIVE_CASE_FINDING = {"who_deck_11Dec_21d": (121.0, 569.0),
                       "africa_cdc_3Dec": 0.11}

print("\nnational surveillance throughput, this window vs last:")
print("  Ituri+NK samples analysed / confirmed case  %.3f  (%.3f last window, %+.1f%%);"
      " six-day variant %.3f" % (SPC_NOW, SPC_PREV, 100 * (SPC_NOW / SPC_PREV - 1), SPC_NOW_6D))
print("  Ituri+NK pooled positivity                  %.4f  (%.4f last window)"
      % (POS_NOW, POS_PREV))
print("  investigation of validated alerts           %.4f  (%.4f last window) -- FLAT at the"
      " new, lower level over ten days now" % (INV_NOW, INV_PREV))
print("  referral of INVESTIGATED suspects           %.4f  (%.4f last window)"
      % (REFER_NOW, REFER_PREV))
print("  end-to-end validated -> isolated            %.4f  (%.4f last window)"
      % (REFER_END_TO_END, REFER_E2E_PREV))
print("  contact follow-up, mean of daily rates      %.4f  (%.4f last window) ; pooled %.4f"
      % (follow_mean, FOLLOW_PREV_RATE_MEAN, follow_pooled))
print("  suspected cases in isolation / day (series) %.0f" % (sum(ISOLATION) / len(ISOLATION)))

# =========================================================================================
# STEP 2 -- PRIORS.  Each is a named judgment call; the evidence is in the comment above it.
# =========================================================================================
# -----------------------------------------------------------------------------------------
# f : TRUE share of deaths occurring outside the ETC / transit-centre network.
#   DERIVED as g + F_OFFSET, never typed.  Because rho_out < rho_etc the OBSERVED community
#   share is a LOWER bound on the true one (the missed deaths are disproportionately the
#   outside ones), so the median sits above g.
#   WHAT CAPS THE OFFSET, now sized a THIRD time: North Kivu's death-alert ORIGIN breakdowns
#   put HEALTH-CARE ESTABLISHMENTS at 41.3% (15 Dec), 59.8% (16 Dec) and 59.0% (17 Dec) of new
#   death alerts.  A death of a known patient in a non-compliant facility is labelled a
#   community death but is COUNTED, so the true outside-the-network share cannot sit far above
#   the observed one.
#   PUSHING f UP: the WHO deck's "~70% of all deaths are community deaths" (11 Dec); Mandima's
#   >300/511; the Beni morgue holding 98 bodies against 26 places; the IRC Beni household
#   survey (44.7% delayed or avoided care, only 14.4% would call the alert line).
#   PUSHING f DOWN: WHO's six-in-ten, repeated nationally on 20-21 Dec, lands ON g rather than
#   above it; North Kivu's 26 Nov order suspending wakes and capping burial attendance; Bunia's
#   "village approach"; free care in 14 of Ituri's 36 health zones.
#   F_OFFSET HELD at 0.048 for a FIFTH round.
F_OFFSET = 0.048
F_MED = round(g_cum + F_OFFSET, 3)
F_LO, F_HI = 0.577, 0.750

# -----------------------------------------------------------------------------------------
# rho_etc : capture of deaths INSIDE the treatment / transit-centre network.
#   The narrated community / intra-CTE split closes to within ONE unit on every day and
#   EXACTLY on five of six.  Residual loss keeping the median below 1: Bas-Uele still has no
#   centralised treatment centre; MSF reports patients unable to reach treatment centres;
#   three petrol-bomb attacks on Beni facilities on 16 Dec.  Over-saturation, non-compliant
#   care and ABSCONDING raise f; they do NOT lower rho_etc.  HELD for a ninth round.
E_MED, E_LO, E_HI = 0.950, 0.888, 0.988

# -----------------------------------------------------------------------------------------
# rho_out : capture of deaths OUTSIDE that network (the post-mortem-swab channel).
#   FOUR families, explicit weights, then the SAME damping as the last two rounds.
O_PREV = 0.623
RHO_OUT_DAMP = 0.30
RHO_OUT_W_A, RHO_OUT_W_D, RHO_OUT_W_E, RHO_OUT_W_B = 0.40, 0.25, 0.25, 0.10
O_TARGET_A = (O_PREV / POOL_PREVW_SCREEN) * POOL3_IMPUTED
O_TARGET_D = O_PREV * (BURIAL_PER_NEW_ALERT_NOW / BURIAL_PER_NEW_ALERT_PREV)
O_TARGET_E = O_PREV * (1.0 - ZONE_GAP_NOW) / (1.0 - ZONE_GAP_PREV)
O_TARGET_B = O_PREV                                   # WHO completion: no update, 5th round
O_TARGET = (RHO_OUT_W_A * O_TARGET_A + RHO_OUT_W_D * O_TARGET_D
            + RHO_OUT_W_E * O_TARGET_E + RHO_OUT_W_B * O_TARGET_B)
O_MED = round(O_PREV * (O_TARGET / O_PREV) ** RHO_OUT_DAMP, 3)
#   Bounds HELD at [0.432, 0.800] for cross-round comparability: the Reuters national-equivalent
#   bound is unchanged at 0.485 (the Imperial ratio it scales by has not moved), the North Kivu
#   backlog and the zone-service gap are still unquantified, and on the upper side Ituri now
#   measures 0.951 swabs per NEW alert and the deck says >95% of deaths get a safe burial.
O_LO, O_HI = 0.432, 0.800

# -----------------------------------------------------------------------------------------
# resid : residual national reporting loss -- provinces or pillars not transmitting, SUSPECTS
#   NEVER TESTED, and records never consolidated into the national series.  EXCLUDES the Ituri
#   harmonisation block, which harm_D carries separately, so the two are not double counted.
#   THREE legs, each indexed to a measured indicator, with explicit weights:
#     TEST COVERAGE (w 0.45) -- Ituri+NK samples analysed per confirmed case 7.814 -> 9.657
#       (+23.6%), positivity 12.80% -> 10.35%.  A materially wider net per case found.
#     CONTACT FOLLOW-UP (w 0.25) -- 80.91% -> 75.58% on the mean of the daily rates.  Weighted
#       down, as in every round, because the rate is measured on contacts ALREADY LISTED.
#     INVESTIGATION OF VALIDATED ALERTS (w 0.30) -- 82.93% -> 82.99%, i.e. FLAT.  The level is
#       already priced into R_PREV, so the leg contributes a HOLD; what has changed is that ten
#       days at the same level rule out last round's "it may be a narration convention".
R_PREV = 0.893
RESID_TEST_ALPHA = 0.30          # damping exponent on the test-coverage ratio (as before)
RESID_INV_ALPHA = 0.30           # damping exponent on the investigation ratio (as before)
RESID_W_TEST, RESID_W_FOLLOW, RESID_W_INV = 0.45, 0.25, 0.30
RESID_DAMP = 0.50                # how far to move toward the calibrated value
loss_prev = 1.0 - R_PREV
resid_test = 1.0 - loss_prev * (SPC_PREV / SPC_NOW) ** RESID_TEST_ALPHA
resid_follow = 1.0 - loss_prev * (1.0 - FOLLOW_NOW) / (1.0 - FOLLOW_PREV)
resid_inv = R_PREV * (INV_NOW / INV_PREV) ** RESID_INV_ALPHA
resid_cal = (RESID_W_TEST * resid_test + RESID_W_FOLLOW * resid_follow
             + RESID_W_INV * resid_inv)
R_MED = round(R_PREV + RESID_DAMP * (resid_cal - R_PREV), 3)
R_LO, R_HI = 0.795, 0.970        # bounds HELD

# -----------------------------------------------------------------------------------------
# harm_D : count harmonisation (series cumulative deaths / deaths EVER reported, <= 1).
#   FORTY-EIGHT reporting days with the +314 Ituri block out of the count; Ituri's organic
#   trajectory +409 past the harmonised figure with no step change on any day; and TWO more
#   independent official reproductions of the series inside this window, one of them of the
#   ANCHOR ROW ITSELF (WHO's 18 Dec 13,566 / 6,800) and one at provincial level (ECDC's 17 Dec
#   Ituri 4,137).  The MEDIAN is held at 0.998 and the FLOOR tightened 0.970 -> 0.975, now well
#   clear of the 0.9558 a wholly-real block would imply.
#   What keeps the median below 1.000: suspected cases and deaths are still reported as
#   temporarily excluded pending data standardisation; Ituri's 493 "to be allocated" confirmed
#   deaths have not moved since 16 October; four different national tallies circulated for
#   14-21 December, two of them undated; and ECDC still describes DRC's figures as under
#   continuous review and harmonisation.
HM_MED, HM_LO, HM_HI = 0.998, 0.975, 0.9998

# -----------------------------------------------------------------------------------------
# pre_D / pre_C : the pre-declaration block (deaths and cases before 11 May 2026 never folded
#   into the confirmed series).  The ABSOLUTE block is carried forward unchanged and divided by
#   the CURRENT cumulative, so the ratio drifts upward as the epidemic grows.  Anchored by this
#   outbreak's own retrospective record review (Mongbwalu: 45 community deaths found against
#   57 of 102 later confirmed) -- see MONGBWALU_RECORD_REVIEW above.
PRE_D_BLOCK, PRE_D_BLOCK_LO, PRE_D_BLOCK_HI = 91.1, 24.2, 222.7
PRE_C_BLOCK, PRE_C_BLOCK_LO, PRE_C_BLOCK_HI = 143.6, 39.9, 368.7
PD_MED = round(D_T / (D_T + PRE_D_BLOCK), 3)
PD_HI = round(D_T / (D_T + PRE_D_BLOCK_LO), 3)
PD_LO = round(D_T / (D_T + PRE_D_BLOCK_HI), 3)
PC_MED = round(C_T / (C_T + PRE_C_BLOCK), 3)
PC_HI = round(C_T / (C_T + PRE_C_BLOCK_LO), 3)
PC_LO = round(C_T / (C_T + PRE_C_BLOCK_HI), 3)

# -----------------------------------------------------------------------------------------
# c_true : the TRUE case fatality ratio among all SYMPTOMATIC cases (excludes asymptomatic /
#   paucisymptomatic infection).  Benchmarks, all external and all unchanged at this cutoff:
#     de Padua & Akhmetzhanov, Emerg Infect Dis 2026;32(10) -- under-ascertainment-ADJUSTED
#       BDBV CFR 31.4% (21.8-42.8) pre-intervention, 25.1% (16.3-34.6) post.  The only
#       benchmark that IS c_true.
#     Izudi & Bajunirwe, J Infect Public Health 2024;17(1):25-34 -- pooled BDBV 32.8%
#       (25.8-40.2).  Boatemaa et al., BMC Infect Dis 9 Jul 2026, 25-51%.  US CDC MMWR
#       11 Jun 2026 25-50% and 10 Sep 2026 32-55%.
#     Internal anchor, STILL NOT REFRESHED (eight weeks): Africa CDC's end-October health-worker
#       figures, 63/397 = 15.9% -- the best-ascertained, earliest-treated subgroup, and a LOWER
#       bound carried by the 0.265 tail.  Re-checked on the web at this cutoff: no December
#       health-worker death count has been published.
#   HELD at 0.365 [0.265, 0.500] for an ELEVENTH round.  The care-seeking evidence that landed
#   this round -- the IRC Beni household survey of 334 households (44.7% delayed or avoided
#   care, only 14.4% would call the alert line, 51.5% would self-present) -- argues c_true is
#   LOWER than 0.365 and the case factor therefore UNDERSTATED, but it measures care-seeking,
#   not fatality, so it is carried as a stated asymmetry rather than as a point move.
CT_MED, CT_LO, CT_HI = 0.365, 0.265, 0.500

print("\n=== STEP 2: priors (median, 5th, 95th) ===")
print("  f        %.3f [%.3f, %.3f]   (= g %.6f + offset %.3f, DERIVED)"
      % (F_MED, F_LO, F_HI, g_cum, F_OFFSET))
print("  rho_etc  %.3f [%.3f, %.3f]" % (E_MED, E_LO, E_HI))
print("  rho_out  %.3f [%.3f, %.3f]   targets A %.4f (w%.2f) D %.4f (w%.2f) E %.4f (w%.2f)"
      " B %.4f (w%.2f) -> weighted %.4f, damped^%.2f"
      % (O_MED, O_LO, O_HI, O_TARGET_A, RHO_OUT_W_A, O_TARGET_D, RHO_OUT_W_D,
         O_TARGET_E, RHO_OUT_W_E, O_TARGET_B, RHO_OUT_W_B, O_TARGET, RHO_OUT_DAMP))
print("  resid    %.3f [%.3f, %.3f]   legs test %.4f (w%.2f) follow %.4f (w%.2f)"
      " investigation %.4f (w%.2f) -> calibrated %.4f, damped x%.2f"
      % (R_MED, R_LO, R_HI, resid_test, RESID_W_TEST, resid_follow, RESID_W_FOLLOW,
         resid_inv, RESID_W_INV, resid_cal, RESID_DAMP))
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

# --- external likelihood 1: stated / modelled detection, on the CASE factor 1/rho_C ---------
#  (a) WHO Member State briefing deck, 11 December 2026 (apps.who.int/gb/MSPI/pdf_files/2026/
#      12/Item1_11-12.pdf), modelling attributed to the WHO Collaborating Centre at Imperial
#      College London with INRB; estimates as of 2 December 2026.  UNCHANGED at this cutoff:
#      the MSPI index was re-checked and the only December Ebola deck is still Item1_11-12.pdf
#      (Item1_15-12 is a governance deck with no Ebola content; Item1_21-12 is on pandemic
#      preparedness monitoring).  National patch fit 34% (33-36%) -> 2.94; national single fit
#      40% (39-41%) -> 2.50; GEOMETRIC MEAN used, as last round.  Denominator is INFECTIONS, so
#      an UPPER bound on the symptomatic-case factor.
#  (b) epiforecasts BVDOutbreakSize, development build: REFRESHED -- data to 12 December 2026,
#      page last updated 15 December.  Cumulative INFECTIONS 25,429-30,796 (30% CrI),
#      23,042-34,069 (60%), 19,562-40,869 (90%) against 13,210 confirmed cases, i.e. "roughly
#      1.5-3.1 times"; CFR 0.48-0.54 (30%), 0.45-0.57 (60%), 0.40-0.63 (90%).
#  (c)/(d) stale official statements, all external and all unchanged.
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
EPI_INF30 = (25429.0, 30796.0)
EPI_INF60 = (23042.0, 34069.0)
EPI_INF90 = (19562.0, 40869.0)
EPI_CFR60 = (0.45, 0.57)
EPI_CFR90 = (0.40, 0.63)
EPI_CONF_CASES, EPI_CUTOFF, EPI_PAGE_UPDATED = 13210.0, "2026-12-12", "2026-12-15"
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

# --- external likelihood 2: epiforecasts implied DEATH factor, TEMPERED ---------------------
#  Its target is the REPORTED SERIES, so it is evaluated at 1/rho_D_series.  Centres are
#  GEOMETRIC means of the 60% interval (the likelihood is on the log scale); the 90% interval
#  gives the bounds.
EXT_D_MED = round((_cfr_med * _inf_med) / EPI_CONF_DEATHS, 2)
EXT_D_LO = round((EPI_CFR90[0] * EPI_INF90[0]) / EPI_CONF_DEATHS, 2)
EXT_D_HI = round((EPI_CFR90[1] * EPI_INF90[1]) / EPI_CONF_DEATHS, 2)
#  TEMPER RAISED 0.28 -> 0.32.  The build has refreshed and its convergence diagnostics have
#  improved materially: the joint fit's worst R-hat 1.017 -> 1.029 but its lowest bulk ESS
#  58 -> 99 with 0 divergences, the exports fit R-hat 1.748 -> 1.123 and bulk ESS 6 -> 16, the
#  deaths fit 10 -> 2 divergences, isolation 37 -> 32; and the cut-off is now 6 days behind the
#  anchor against 8 last round.  It is NOT raised further, because the same four structural
#  reasons still apply: the cumulative infection count is prior-dominated; the structural
#  infection CFR (0.45-0.57) still sits above the whole published BDBV benchmark range, so the
#  near-equality of case and death ascertainment it implies is an identifying assumption, not a
#  measurement; no stream-specific ascertainment fraction is published, so the death stream
#  cannot be validated; and it is not independent of the case likelihood.
EXT_D_TEMPER = 0.32
EPI_DIAGNOSTICS = {"joint_rhat": 1.029, "joint_bulk_ess": 99, "joint_divergences": 0,
                   "exports_rhat": 1.123, "exports_bulk_ess": 16,
                   "deaths_divergences": 2, "isolation_divergences": 32,
                   "prev_round": {"joint_rhat": 1.017, "joint_bulk_ess": 58,
                                  "exports_rhat": 1.748, "exports_bulk_ess": 6,
                                  "deaths_divergences": 10, "isolation_divergences": 37}}
print("\nexternal CASE likelihood: median %.2f = %.2f x live %.4f + %.2f x stale %.4f;"
      " 90%% [%.2f, %.2f], temper %.2f"
      % (EXT_C_MED, EXT_C_W_LIVE, EXT_C_LIVE, 1 - EXT_C_W_LIVE, EXT_C_STALE,
         EXT_C_LO, EXT_C_HI, EXT_C_TEMPER))
print("  live anchors: WHO/Imperial/INRB deck of 11 Dec (as of %s, UNCHANGED) 1/%.2f = %.3f"
      " and 1/%.2f = %.3f, geometric mean %.3f ; epiforecasts (REFRESHED, data to %s) %.3f"
      % (IMPERIAL_ASOF, IMPERIAL_DEC_PATCH[0], 1.0 / IMPERIAL_DEC_PATCH[0],
         IMPERIAL_DEC_SINGLE[0], 1.0 / IMPERIAL_DEC_SINGLE[0], IMPERIAL_FACTOR,
         EPI_CUTOFF, EPI_MULT))
print("external DEATH likelihood from the REFRESHED epiforecasts build: factor median %.2f,"
      " 90%% [%.2f, %.2f], temper %.2f (was 2.17 [1.21, 3.78] at 0.28)"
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
      " contains deaths of already-known confirmed patients (North Kivu's own alert-origin"
      " breakdown now puts that at %.0f%% of new alerts).  Reported, not adopted."
      % (inv_cum, inv_win, O_MED, 100 * NK_HCE_SHARE_NOW))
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
    "window": WIN_DATES,
    "cfr_adj_series_median": CFR_ADJ_MED, "cfr_adj_90": [CFR_ADJ_LO, CFR_ADJ_HI],
    "cfr_adj_ever_reported_median": CFR_ADJ_MED / HM_MED,
    "community_share_window": WIN_SHARE,
    "community_equivalent_increment_series_basis": COM_EQUIV_INC,
    "cumulative_community_equivalent_share_g": g_cum,
    "g_external_corroboration": {
        "north_kivu_25Nov": NK_OUTSIDE_SHARE,
        "africa_cdc_5Nov_floor": AFRICACDC_OUTSIDE_SHARE_5NOV,
        "who_dg_9Dec": WHO_DG_OUTSIDE_SHARE_9DEC,
        "who_20_21Dec": WHO_DG_OUTSIDE_SHARE_21DEC,
        "who_member_state_deck_11Dec": WHO_DECK_COMMUNITY_DEATH_SHARE,
        "mandima_14Dec": MANDIMA_COMMUNITY_DEATHS[0] / MANDIMA_COMMUNITY_DEATHS[1],
        "north_kivu_alert_origin": NK_ALERT_ORIGIN,
        "north_kivu_hce_share_15_17Dec": NK_HCE_SHARE_NOW},
    "death_narration_gap_units": death_gap, "case_narration_gap_units": case_gap,
    "narration_test_national_swabs": nat_swabs,
    "narration_test_failing_days": FAIL_DAYS,
    "province_screen_under_narrating_days": SCR,
    "harmonisation_block_deaths": HARM_BLOCK,
    "harmonisation_days_out": HARM_DAYS_OUT,
    "harm_ratio_if_block_real": HARM_RATIO_IF_REAL,
    "ituri_cumulative_deaths_at_anchor": ITURI_CUM_D_ANCHOR,
    "official_series_reproductions": {
        "who_member_state_deck_11Dec": {"asof": WHO_DECK_ASOF, "national": WHO_DECK_NAT},
        "ecdc_10Dec": {"asof": ECDC_DEC10_ASOF, "national": ECDC_DEC10_NAT,
                       "ituri_deaths": ECDC_DEC10_ITURI_D},
        "ecdc_17Dec": {"asof": ECDC_DEC17_ASOF, "national": ECDC_DEC17_NAT,
                       "ituri_deaths": ECDC_DEC17_ITURI_D},
        "who_18Dec_anchor_row": {"asof": ANCHOR, "national": WHO_18DEC_NAT}},
    "ituri_swab_per_handled_alert": it_s / it_a,
    "ituri_swab_per_new_alert": it_s_new / it_a_new,
    "ituri_safeburial_per_handled_alert": it_bu / it_al,
    "north_kivu_swab_per_new_alert_narrated_days": nk_s_nar / nk_a_nar,
    "north_kivu_swab_per_new_alert_imputed": nk_s / nk_a_new,
    "north_kivu_swab_per_alert_as_processed": nk_s_proc / nk_a_proc,
    "north_kivu_safeburial_per_new_alert": nk_bu / nk_al_new,
    "north_kivu_postponed_alerts": NK_POSTPONED,
    "north_kivu_swab_imputation": NK_IMPUTE_FRAC,
    "ituri_plus_nk_safeburial_per_new_alert": BURIAL_PER_NEW_ALERT_NOW,
    "haut_uele_swab_per_alert": hu_s / hu_a,
    "tshopo_swab_per_alert": ts_s / ts_a,
    "bas_uele_swab_per_alert": bu_s / bu_a,
    "pooled_swab_per_alert_screen_new_only": POOL3_IMPUTED,
    "pooled_swab_per_alert_narrated_days_only": POOL3_NARRATED_ONLY,
    "pooled_swab_per_alert_zero_imputation": POOL3_ZERO_IMPUTE,
    "pooled_swab_per_alert_as_processed": POOL3_AS_PROCESSED,
    "pooled_swab_per_alert_incl_haut_uele": POOL4_IMPUTED,
    "pooled_prev_window_screen_consistent": POOL_PREVW_SCREEN,
    "who_national_burial_completion_wk46_carried": WHO_SDB_W46[0] / WHO_SDB_W46[1],
    "who_burial_completion_updated_this_round": WHO_SDB_UPDATED_THIS_ROUND,
    "who_deck_sdb_share_of_deaths": WHO_DECK_SDB_OF_DEATHS,
    "zone_service_gap": {"zone_gap_parameter": ZONE_GAP_NOW,
                         "zone_gap_previous": ZONE_GAP_PREV,
                         "beni_strike_days": BENI_STRIKE_DAYS,
                         "ituri_followup_zones_18Dec": list(ITURI_FOLLOWUP_ZONES_18DEC),
                         "beni_morgue_bodies_vs_places": list(MORGUE_BENI)},
    "reuters_excess_mortality": {
        "bunia_official": REUTERS_BUNIA_OFFICIAL, "bunia_excess": REUTERS_BUNIA_EXCESS,
        "bunia_implied_local_rho_D_upper_bound": BUNIA_IMPLIED_RHO_D,
        "imperial_regional_ratio": IMPERIAL_REGIONAL_RATIO,
        "bunia_scaled_national": BUNIA_SCALED_NATIONAL,
        "mongbwalu_largest_cemetery_only": MONGBWALU_LARGEST_ONLY,
        "mongbwalu_record_review": MONGBWALU_RECORD_REVIEW,
        "url": "https://www.timeslive.co.za/news/africa/2026-11-23-fields-of-graves-hidden-"
               "deaths-reveal-scale-of-drcs-ebola-disaster/"},
    "samples_per_confirmed_case_ituri_nk": SPC_NOW,
    "samples_per_confirmed_case_ituri_nk_6day_variant": SPC_NOW_6D,
    "samples_per_confirmed_case_ituri_nk_prev": SPC_PREV,
    "pooled_positivity_ituri_nk": POS_NOW, "pooled_positivity_ituri_nk_prev": POS_PREV,
    "investigation_of_validated_alerts": INV_NOW,
    "investigation_of_validated_alerts_prev": INV_PREV,
    "who_deck_alerts_investigated_21d": WHO_DECK_ALERTS_INVESTIGATED[0]
                                        / WHO_DECK_ALERTS_INVESTIGATED[1],
    "insp_alert_funnel_18Dec": INSP_ALERT_FUNNEL_18DEC,
    "referral_of_investigated": REFER_NOW, "referral_prev": REFER_PREV,
    "referral_end_to_end_validated_to_isolated": REFER_END_TO_END,
    "referral_end_to_end_prev": REFER_E2E_PREV,
    "insp_contact_followup_daily_rate_mean": follow_mean,
    "insp_contact_followup_pooled": follow_pooled,
    "insp_contact_followup_prev_rate_mean": FOLLOW_PREV_RATE_MEAN,
    "north_kivu_followup_trough_16Dec": NK_FOLLOWUP_TROUGH[0] / NK_FOLLOWUP_TROUGH[1],
    "beni_followup_trough_17Dec": BENI_FOLLOWUP_TROUGH[0] / BENI_FOLLOWUP_TROUGH[1],
    "beni_contacts_lost_72h": BENI_LOST_TO_FOLLOWUP_72H,
    "suspects_in_isolation_per_day": sum(ISOLATION) / len(ISOLATION),
    "active_case_finding": ACTIVE_CASE_FINDING,
    "rho_out_internal_consistency_inversion_cumulative": inv_cum,
    "rho_out_internal_consistency_inversion_window": inv_win,
    "rho_out_posterior_closure": post_rho_out,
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
                           "unchanged_this_round": True,
                           "national_patch": list(IMPERIAL_DEC_PATCH),
                           "national_single": list(IMPERIAL_DEC_SINGLE),
                           "national_8Nov": list(IMPERIAL_NOV_NATIONAL),
                           "regions": IMPERIAL_REGIONS_DEC,
                           "adopted_factor_geometric_mean": IMPERIAL_FACTOR,
                           "url": "https://apps.who.int/gb/MSPI/pdf_files/2026/12/"
                                  "Item1_11-12.pdf"},
    "epiforecasts": {"cutoff": EPI_CUTOFF, "page_updated": EPI_PAGE_UPDATED,
                     "refreshed_this_round": True,
                     "infections_30": list(EPI_INF30),
                     "infections_60": list(EPI_INF60), "infections_90": list(EPI_INF90),
                     "cfr_60": list(EPI_CFR60), "cfr_90": list(EPI_CFR90),
                     "confirmed_cases": EPI_CONF_CASES, "implied_case_factor": EPI_MULT,
                     "diagnostics": EPI_DIAGNOSTICS},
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
