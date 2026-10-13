#!/usr/bin/env python3
"""
2026-10-13 PRESENT-STATE UNDERREPORTING NOWCAST -- 2026 Bundibugyo virus disease outbreak, DRC.

Estimand (per metric, DRC only)
-------------------------------
  reporting_rate  rho = (events EVER reported as laboratory-CONFIRMED, including reports that
                         arrive after the anchor)
                        / (TRUE number of symptomatic BDBV cases, by symptom onset, or of
                           deaths among BDBV cases, by date of death, occurring on or before
                           anchor_date, whether or not ever tested)
  underreporting_rate   = 1 - rho
  underreporting_factor = 1 / rho

This is the PERMANENT undercount.  Reports still pending are NOT underreporting here; reporting
delay is estimated separately in the late-reporting task.  There are no +1..+4 horizons and no
`horizon` column -- this is a present-state nowcast keyed to anchor_date.

Method (unchanged in structure from the 2026-10-06 run; every PRIOR is re-elicited below)
-----------------------------------------------------------------------------------------
(1) CFR deconvolution / severity-based ascertainment, as implemented in the Epiverse-TRACE `cfr`
    R package (cfr::cfr_static / cfr::estimate_ascertainment), using the delay correction of
    Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, PLoS ONE 2009;4(8):e6852:
        u_T     = sum_i c_i F(T-i) / sum_i c_i          F = CDF of the report->death delay
        CFR_adj = D_T / (C_T * u_T)
    u_T < 1 removes from the denominator the deaths among recently reported cases that have not
    yet occurred / not yet been reported, so DELAY is not read as underreporting.
    Generalised through the coherence identity, which keeps the two metrics tied:
        c_true = D_true / C_true = CFR_adj * rho_C / rho_D
        =>  rho_C = (c_true / CFR_adj) * rho_D * (pre_C / pre_D)

(2) Mechanistic decomposition of the DEATH channel:
        rho_D = [ (1 - f) * rho_etc + f * rho_out ] * resid * pre_D

(3) TWO external likelihoods enter as importance weights applied to the JOINT draw (so rho_C and
    rho_D stay coherent): a statement/model-based likelihood on the CASE factor 1/rho_C, and a
    TEMPERED likelihood on the DEATH factor 1/rho_D from the epiforecasts BVDOutbreakSize joint
    Bayesian nowcast (data to 2026-09-27, published 2026-10-01 -- NOT re-run since, so 13 days
    stale at this anchor; verified by fetching the page on 2026-10-13).

Every current-outbreak figure traces to an in-repo file (see the reasoning .md).  Every judgment
call is a named parameter below with its evidence in the comment above it.
Pure standard library (no numpy) so the script runs anywhere.

Outputs
-------
  forecasts/underreporting/2026-10-13_full.csv             (6 rows: 2 metrics x 3 quantities)
  reasoning/code/2026-10-13_underreporting-full_cfr.json   (deconvolution intermediates)
  reasoning/code/2026-10-13_underreporting-full_diagnostics.json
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
CFR_JSON = os.path.join(CODE, "2026-10-13_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(CODE, "2026-10-13_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-10-13_full.csv")

FORECAST_DATE = "2026-10-13"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-10-13T00:00Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20261013
rng = random.Random(SEED)

Z95 = 1.6448536269514722

QS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45,
      0.50,
      0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
HDR_TAIL = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
            "median",
            "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]


# ---------------------------------------------------------------------------------------
# helpers: split ("two-piece") normal priors on the logit / log scale, so that the stated
# median AND both stated 90% bounds are reproduced exactly even when they are asymmetric.
# ---------------------------------------------------------------------------------------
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
    """weighted quantiles by linear interpolation of the (mid-point) weighted CDF."""
    order = sorted(range(len(x)), key=lambda i: x[i])
    xs = [x[i] for i in order]
    ws = [w[i] for i in order]
    c = []
    run = 0.0
    for wi in ws:
        run += wi
        c.append(run)
    tot = c[-1]
    p = [(c[i] - 0.5 * ws[i]) / tot for i in range(len(xs))]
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


# =======================================================================================
# STEP 1 -- ANCHOR AND CFR DECONVOLUTION (all figures from the in-repo processed series)
# =======================================================================================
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
# cumulative confirmed cases OR cumulative confirmed deaths.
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
# illness (context_summary.json).  5 d central; 3-10 d propagated into the CFR_adj prior.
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

# --- anchor-window arithmetic closure of the community / intra-CTE death split ----------
# INSP SitRep N.143-N.149 as narrated in data/spread-summaries/spread_summary.json row 0.
# (SitRep N.142, reporting day 3 Oct, is NOT narrated and the series has no 2026-10-03 row;
#  the 3 Oct day's 34 deaths are recovered by difference and its split imputed at the window
#  share -- see IMPUTE_3OCT below.)
SPLIT = {"2026-10-04": (23, 11), "2026-10-05": (20, 10), "2026-10-06": (17, 10),
         "2026-10-07": (26, 11), "2026-10-08": (14, 19), "2026-10-09": (30, 10),
         "2026-10-10": (13, 8)}
# cumulative confirmed cases / deaths as narrated in the same SitReps (closure check); the
# series itself has no row for 7 and 8 Oct, so those two days are checked against the narration.
NARR_CUM = {"2026-10-04": (8603, 4148), "2026-10-05": (8665, 4178), "2026-10-06": (8728, 4205),
            "2026-10-07": (8787, 4242), "2026-10-08": (8845, 4275), "2026-10-09": (8914, 4315),
            "2026-10-10": (8978, 4336)}
by = {x[0]: x for x in use}
print("\nanchor-window closure of the daily community / intra-CTE death split:")
ok = True
prev = NARR_CUM["2026-10-04"][1]
for ds in sorted(SPLIT)[1:]:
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
# case closure on the same days
prevc = NARR_CUM["2026-10-04"][0]
CASE_NEW = {"2026-10-05": 62, "2026-10-06": 63, "2026-10-07": 59, "2026-10-08": 58,
            "2026-10-09": 69, "2026-10-10": 64}
case_ok = True
for ds in sorted(CASE_NEW):
    case_ok = case_ok and (prevc + CASE_NEW[ds] == NARR_CUM[ds][0])
    prevc = NARR_CUM[ds][0]
print("  daily new-confirmed-case narration closes on the same cumulative curve: %s"
      % ("OK" if case_ok else "NO"))
assert case_ok
assert by[ANCHOR][1] == NARR_CUM[ANCHOR][0] and by[ANCHOR][2] == NARR_CUM[ANCHOR][1]

com_win = sum(SPLIT[k][0] for k in SPLIT)
tot_win = sum(sum(SPLIT[k]) for k in SPLIT)
WIN_SHARE = com_win / tot_win
# 3 Oct (SitRep N.142): deaths recovered by difference from the series, split imputed.
D_2OCT = float(by["2026-10-02"][2])
D_4OCT = float(NARR_CUM["2026-10-04"][1])
d3 = D_4OCT - D_2OCT - sum(SPLIT["2026-10-04"])
IMPUTE_3OCT = d3 * WIN_SHARE
# Cumulative community-equivalent share g, carried forward from the 2026-10-06 run's
# g = 0.6078 at 4,080 deaths (reasoning/2026-10-06_underreporting-full.md).
G_PREV_SHARE, G_PREV_D = 0.6078, 4080.0
g_cum = (G_PREV_SHARE * G_PREV_D + com_win + IMPUTE_3OCT) / D_T
print("anchor-window (4-10 Oct) community share of confirmed deaths: %d/%d = %.4f  "
      "(27 Sep-2 Oct: 126/179 = 0.7039)" % (com_win, tot_win, WIN_SHARE))
print("3 Oct deaths recovered by difference = %.0f, community imputed at the window share = %.1f"
      % (d3, IMPUTE_3OCT))
print("cumulative community-equivalent share g = %.4f at %.0f deaths  (0.6078 at 4,080)"
      % (g_cum, D_T))

# --- direct swab-per-death-alert measurements in the anchor window (in-repo) -------------
# INSP daily safe-burial reporting, data/npi-summaries/npi_summary.json (Ituri row idx 4;
# North Kivu / South Kivu row idx 70).  Ituri alert counts INCLUDE alerts carried over from the
# previous day (same convention as the 2026-10-06 run); North Kivu's are NEW alerts, with the
# province's "expected deaths" (new + carried-over) recorded separately as NK_EXPECTED.
ITURI_SWAB = {"2026-10-04": (68, 94), "2026-10-05": (65, 96), "2026-10-06": (69, 100),
              "2026-10-07": (74, 106), "2026-10-08": (62, 99), "2026-10-09": (63, 91),
              "2026-10-10": (82, 108)}
ITURI_SDB = {"2026-10-04": 83, "2026-10-05": 59, "2026-10-06": 78, "2026-10-07": 78,
             "2026-10-08": 57, "2026-10-09": 57, "2026-10-10": 70}
NK_SWAB = {"2026-10-04": (44, 44), "2026-10-05": (45, 45), "2026-10-08": (58, 58),
           "2026-10-09": (36, 36), "2026-10-10": (64, 64)}
NK_EXPECTED = {"2026-10-04": 88, "2026-10-05": 87, "2026-10-08": 58, "2026-10-09": 87,
               "2026-10-10": 101}
it_s = sum(v[0] for v in ITURI_SWAB.values())
it_a = sum(v[1] for v in ITURI_SWAB.values())
it_b = sum(ITURI_SDB.values())
nk_s = sum(v[0] for v in NK_SWAB.values())
nk_a = sum(v[1] for v in NK_SWAB.values())
nk_e = sum(NK_EXPECTED.values())
print("Ituri swab/alert 4-10 Oct       : %d/%d = %.4f  (prev window 328/488 = 0.6721)"
      % (it_s, it_a, it_s / it_a))
print("Ituri safe-burial/alert         : %d/%d = %.4f  (prev window 338/488 = 0.6926)"
      % (it_b, it_a, it_b / it_a))
print("North Kivu swab/NEW alert (5 d) : %d/%d = %.4f  (prev window 139/143 = 0.9720)"
      % (nk_s, nk_a, nk_s / nk_a))
print("North Kivu swab/EXPECTED deaths : %d/%d = %.4f  [new + carried-over backlog]"
      % (nk_s, nk_e, nk_s / nk_e))
print("two-province pooled             : %d/%d = %.4f  (prev window 467/631 = 0.7401)"
      % (it_s + nk_s, it_a + nk_a, (it_s + nk_s) / (it_a + nk_a)))

# =======================================================================================
# STEP 2 -- PRIORS  (each one is a named judgment call; evidence is in the comment)
# =======================================================================================
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   Observed CUMULATIVE community-equivalent share at the anchor g = 0.6099 (computed above;
#   0.6078 at the 2026-10-02 anchor).  INCIDENT share FELL BACK: 143/222 = 64.4% for 4-10 Oct
#   against 126/179 = 70.4% for 27 Sep-2 Oct, 62.9% for 20-26 Sep and 61.7% for 13-18 Sep, so
#   the series is oscillating around the middle 60s rather than trending.
#   FIRST INDEPENDENT CORROBORATION IN THREE WEEKS: Africa CDC Director-General Jean Kaseya,
#   6 Oct 2026, "at least 60 percent of deaths occur outside treatment centres" (AP copy via
#   NY1, 7 Oct 2026, in repo at effectiveness_summary.json), consistent with g ~ 0.61.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (missed
#   deaths are disproportionately outside), so the median sits ABOVE g.
#   The COUNTER-mechanism STRENGTHENED this week and that is why the offset is cut from +0.064
#   to +0.058: a death of a KNOWN, admitted patient who happens to be cared for outside a
#   standards-compliant structure is labelled a community death but is counted, not missed, and
#   North Kivu's share of patients held outside standards-compliant structures ROSE to 31.2%
#   (119/382) on 4 Oct, 33.1% (156) on 7 Oct, 31.4% (149) on 8 Oct and 31.2% (148) on 9 and
#   10 Oct, from 28.3-29.2% over 30 Sep-2 Oct (context_summary.json); MSF independently put
#   34% of confirmed patients in non-specialised facilities on 28 Sep (Al Jazeera, 11 Oct).
#   Pushing f UP: Bas-Uele still has no standards-compliant treatment centre and no ambulance
#   and held 26 patients in non-standard transit centres on 10 Oct (ten on 7 Oct); only about
#   52% of investigated validated suspects were transferred to a transit/treatment centre on
#   each anchor-window day; two confirmed cases escaped from the Pawa treatment centre and were
#   still listed as unresolved on 8, 9 and 10 Oct.
#   Net: 0.672 -> 0.668 (= g + 0.058), interval essentially unchanged in width.
F_MED, F_LO, F_HI = 0.668, 0.580, 0.752
f = prior_p(F_MED, F_LO, F_HI, N)

# rho_etc : capture of deaths INSIDE the treatment / transit network.  Deaths there are counted
#   patient by patient and reconciled daily; the daily community/intra-CTE split closes EXACTLY
#   against the narrated cumulative on all six anchor-window transitions and against the series
#   itself on every day the series carries a row (checked above).  Isolation capacity improved:
#   the standards-compliant Isiro treatment centre (Haut-Uele) was handed over on 8 Oct.
#   Residual loss keeping the median below 1, and slightly larger than last week: TWO CONFIRMED
#   CASES ESCAPED from the Pawa treatment centre and remained among Haut-Uele's unresolved
#   case-management challenges on 8, 9 and 10 Oct; Bas-Uele's patients are all in non-standard
#   transit centres with no ambulance; the Mambasa treatment centre refused admission to
#   validated live alerts for lack of places on 9 and 10 Oct.  The epiforecasts joint fit
#   independently estimates an abscond fraction of about 0.010 (30% CrI 0.010-0.011).
#   NOTE the mechanism: over-saturation and non-compliant care RAISE f; they do not lower
#   rho_etc, because a death of a known admitted patient is still counted.
#   Net: 0.957 -> 0.955 on the Pawa escapes and the refused admissions.
E_MED, E_LO, E_HI = 0.955, 0.898, 0.990
rho_etc = prior_p(E_MED, E_LO, E_HI, N)

# rho_out : capture of deaths OUTSIDE the network (death alert -> post-mortem swab -> confirmed).
#   Routes at this anchor, all in-repo:
#    (a) DIRECT, Ituri swabs per safe-burial death alert, 4-10 Oct: 483/694 = 0.696, UP from
#        328/488 = 0.672.  Ituri safe-burial COVERAGE was flat at 482/694 = 69.5% (0.693), with
#        20.8-32.3% of alerts failing on resistance at Bambu, Mambasa, Mangala, Fataki, Mandima,
#        Komanda, Nyankunde, Mongbwalu and Nia-Nia.
#    (a') DIRECT, North Kivu swabs per NEW alert, 4, 5, 8, 9 and 10 Oct: 247/247 = 1.000, every
#        day swabbed "without failure".  On the wider "expected deaths" basis (new alerts plus
#        the backlog carried over) it is 247/421 = 0.587, and the backlog itself was roughly
#        steady (44 carried into 4 Oct, 48 out of 10 Oct), so in FLOW terms swabs match alerts.
#    (a'') two-province pooled, on the same convention as the previous run: 730/941 = 0.776, UP
#        from 467/631 = 0.740.
#    (b) WHO external situation report 21 (data to 4 Oct, the first new WHO weekly in the repo
#        since SR 19) restates Ituri at 83/94 safe burials (88.3%) and 68 swabs on 4 Oct and
#        North Kivu at 45 burials / 44 swabs against 44 new + 44 carried-over alerts, but does
#        NOT restate a national safe-burial coverage figure, so SR 19's 86.5% (1,176 burials
#        after 1,359 death alerts) is still the last national measurement and is now 20 days old.
#    (c) CUMULATIVE internal-consistency inversion: rho_out/rho_etc = [g/(1-g)]*[(1-f)/f]
#        = (0.6099/0.3901)*(0.332/0.668) = 1.5634*0.4970 = 0.7770 -> rho_out = 0.742.
#    (d) FLOOR -- this outbreak's own Mongbwalu retrospective record review, 57 notified of
#        102 true deaths = 0.559.
#   All the (a) ratios have DEATH ALERTS in the denominator, so they bound capture GIVEN AN
#   ALERT.  The NEVER-ALERTED stage is the larger loss and it DETERIORATED on the one indicator
#   that measures it: WHO SR 21 records for North Kivu on 4 Oct that only 201 of 750 EXPECTED
#   COMMUNITY ALERTS (26.8%) were reported, and INSP 269 of 650 (41.4%) on 7 Oct, against the
#   54.2% of expected community alerts notified several weeks earlier.  Also pushing down:
#   Bas-Uele's weak upward reporting of community-death alerts was listed among its unresolved
#   challenges on 6 and 7 Oct; a first confirmed case at Mataba (Kalunguta, North Kivu) died and
#   was handled outside safe-burial protocol, authorities having to appeal for anyone who
#   handled the body to come forward (Radio Moto, 6 Oct); AP via NY1 (7 Oct) reports families
#   resisting the reporting of deaths and the taking of samples and rushing funerals in North
#   Kivu; burial and decontamination teams worked only under escort in North Kivu throughout
#   7-10 Oct after assaults on 7 and 8-9 Oct; the Ituri burial teams of Kilo, Nia-Nia, Mandima,
#   Damas, Mambasa and Fataki still lack means of transport (9-10 Oct).
#   External benchmark on the SAME measurement: Dalziel et al., PLoS Negl Trop Dis 2018 --
#   6,491 safe-and-dignified-burial records, Sierra Leone, 0.27-0.68 early and >=0.83 by ~6 mo.
#   Net: the measured capture-given-alert rose (0.740 -> 0.776) while alert GENERATION fell, so
#   the median moves only 0.630 -> 0.635 and the LOWER bound is widened 0.455 -> 0.450.
O_MED, O_LO, O_HI = 0.635, 0.450, 0.790
rho_out = prior_p(O_MED, O_LO, O_HI, N)

# resid : residual national reporting loss from pillar / province non-transmission and
#   unconsolidated data -- events that happen but never reach the national confirmed counts.
#   IMPROVING, modestly, for the first time in three weeks:
#    * TESTING COVERAGE ROSE AND POSITIVITY FELL.  Samples analysed per day went 331, 311, 523,
#      393, 390, 431, 445 over 4-10 Oct (mean 403.4) against 270, 380, 328, 474, 452, 323 over
#      27 Sep-2 Oct (mean 371.2), i.e. +8.7%, while mean national positivity fell from 17.0% to
#      15.7% (20.4% on 2 Oct against 14.3% on 10 Oct).  Positives per day were flat (62.5 ->
#      62.0), so the extra testing went into widening the net rather than chasing confirmations.
#    * ALERT VOLUME UP: WHO SR 21 records 17,005 alerts nationally over 28 Sep-4 Oct, 2,429/day,
#      +14.7% on the 14,830 (2,119/day) of the preceding week; 2,835 of 2,857 validated suspects
#      (99.2%) investigated, improving from 97.1%.  On INSP's daily series, alert volume on the
#      five anchor-window days when the epicentre DID report averaged 2,893 against 2,331 over
#      27 Sep-2 Oct (+24%), and validated suspects 445/day against 397/day (+12%).
#      COUNTERWEIGHT on the same indicator: WHO records alert VERIFICATION declining from 96.4%
#      to 92.5% week-on-week, and INSP verified only 57.9% of the 2,688 alerts of 30 Sep.
#    * A NEW INDEPENDENT WEEKLY EXISTS AGAIN: WHO AFRO external situation report 21 (data to
#      4 Oct) entered the repo, ending the three-week gap after SR 19 in which several process
#      indicators could not be corroborated at all.
#    * INSP's contact-follow-up comparators did not repeat the placeholder / contradictory-
#      direction failures of 27-29 Sep and 2 Oct anywhere in 4-10 Oct; follow-up ran 80.0-83.5%
#      daily (82.0, 80.0, 83.5, 83.1, 81.0% on 6-10 Oct) against 73.1-81.3% in the previous
#      window, with a WHO weekly average of 78.5% (30,973 contacts, 24,673 seen = 79.7% on
#      4 Oct) -- still far below the 95% operational threshold.
#   AGAINST that, and the reason the move is small:
#    * THE EPICENTRE DROPPED OUT OF THE NATIONAL INDICATORS TWICE.  Ituri transmitted no alert
#      data at all for 8 Oct and neither alert nor contact-follow-up data for 10 Oct, so the
#      national alert and contact figures of those two days exclude the province holding ~74% of
#      cumulative confirmed cases; Sud-Ubangi transmitted nothing on 8, 9 and 10 Oct and South
#      Kivu nothing on 6 Oct.
#    * AFRICA CDC, 6 Oct (Kaseya, AP via NY1 7 Oct): only 23% of expected contacts traced, more
#      than 70% of new cases arising outside known contact lists, contact tracing "the biggest
#      challenge of the response to date"; MSF called the response "chaotic".  Al Jazeera
#      (25 Sep) put expected contacts at ~420,000 against ~30,000 listed.
#    * REFERRAL CASCADE STUCK AT ABOUT HALF: 256/494 (51.8%) of investigated suspects
#      transferred on 6 Oct, 267/506 (52.8%) on 7 Oct, 114/270 (42.2%) on 8 Oct, 219/473 (46.3%)
#      on 9 Oct, 143/310 (46.1%) on 10 Oct; Bas-Uele transferred none of its 15 validated
#      suspects on 6 Oct and its two newly confirmed Ganga cases were still not isolated on
#      9 Oct; Ituri referred 0 of its validated live point-of-control alerts on 9 Oct and 1 of
#      5 on 10 Oct.
#    * SECURITY AND ACCESS: a surveillance focal point was wounded with machete blows during an
#      investigation in Kabondo (Tshopo) on 6 Oct and a team tracing contacts around a community
#      death was attacked the same day; twelve youths stoned a rapid-response team at Biakato
#      (Ituri) on 8 Oct; families and youths seized two bodies from the Bunia ISTM treatment
#      centre on 5 Oct; the Butuhe point of control has not functioned since the 26 Sep killing
#      and the Avakubi and Zunguluka points of control were non-functional on 9-10 Oct.
#    * SUPPLY: Bas-Uele's provincial health division had no diesel at all (7 Oct) and zero
#      ERVEBO doses (8-9 Oct); Ituri's front-line vaccination stayed suspended all week; no
#      infection-prevention kit was supplied anywhere in Ituri on any day of 6-10 Oct.
#   Net: 0.905 -> 0.910, lower bound widened 0.820 -> 0.825 kept wide, upper 0.975 -> 0.977.
R_MED, R_LO, R_HI = 0.910, 0.825, 0.977
resid = prior_p(R_MED, R_LO, R_HI, N)

# pre_D / pre_C : the pre-declaration block -- events before the 15 May 2026 declaration that
#   never entered any series.  Two offsetting movements this week leave the numbers unchanged:
#    (i) MECHANICAL SHRINKAGE.  The block is fixed in absolute size, so its SHARE falls as the
#        cumulative grows: deaths 4,080 -> 4,336 (x1.0627) and cases 8,442 -> 8,978 (x1.0635),
#        so last run's shortfalls 1-0.979 = 0.0208 and 1-0.984 = 0.0162 scale to 0.0196/0.0152,
#        i.e. pre_D 0.9804 and pre_C 0.9848.
#    (ii) THE EMERGENCE DATE MOVED EARLIER.  The INRB-led phylodynamic preprint of 9 Oct 2026
#        (686 genomes) puts emergence in LATE FEBRUARY 2026 (95% HPDI 21 Jan - 25 Mar) and its
#        companion Virological.org report of 12 Oct (778 genomes) gives a tMRCA of 8 Mar (95%
#        HPD 7 Feb - 30 Mar) with an early doubling time of about 13 days, stating the virus may
#        have circulated two to three months before first laboratory confirmation -- a LONGER
#        unobserved window than the 8 Mar / 11.7 d used last week, which enlarges the block.
#   The absolute block remains anchored by this outbreak's own retrospective record review
#   (Mongbwalu: 45 community deaths for 1 Apr-14 May never notified, against 4 confirmed deaths
#   nationally on 14 May) and bounded above by the back-calculation now peer-reviewed in Int J
#   Infect Dis (8 Oct 2026): ~20-38 circulating cases at the 15 May declaration.
#   Net: pre_D and pre_C held at last week's values; (i) and (ii) offset.
PD_MED, PD_LO, PD_HI = 0.979, 0.951, 0.994
PC_MED, PC_LO, PC_HI = 0.984, 0.960, 0.996
pre_D = prior_p(PD_MED, PD_LO, PD_HI, N)
pre_C = prior_p(PC_MED, PC_LO, PC_HI, N)

# CFR_adj : delay-adjusted CFR among the ASCERTAINED confirmed cases (computed in STEP 1).
#   Median = the 5 d (sd 4) confirmation->death value; the 90% bounds are the 3 d and 10 d
#   values, so the delay assumption is propagated rather than fixed.
CFR_adj = prior_pos(CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, N)

# c_true : TRUE eventual CFR among ALL symptomatic BDBV cases (the severity baseline).
#    * de Padua B, Akhmetzhanov AR, Emerg Infect Dis 2026;32(10), doi:10.3201/eid3210.261175 --
#      the only BDBV benchmark that is itself UNDER-ASCERTAINMENT-ADJUSTED, which is exactly
#      this estimand: 31.4% (95% CrI 21.8-42.8) pre-intervention, 25.1% (16.3-34.6) post.
#    * Pooled historical BDBV CFR 32.8% (95% CI 25.8-40.2) -- Izudi & Bajunirwe, J Infect Public
#      Health 2024;17(1):25-34, in repo via the EClinicalMedicine BDBV evidence map.
#    * Wider ranges for the tails: 25-51% (Boatemaa et al., BMC Infect Dis, 9 Jul 2026),
#      US CDC MMWR 25-50% (11 Jun 2026) and 32-55% (10 Sep 2026).
#    * Internal anchor, UPDATED and now LOWER: the best-ascertained subgroup in this outbreak,
#      health-care workers, stood at 47 deaths among 167 infections (28.1%) on WHO's data of
#      13 Sep but at 47 among 245 (19.2%) on WHO's key figures for 4 Oct and 49 among 270
#      (18.1%) on Africa CDC's indicators of 1 Oct -- infections grew while deaths did not, so
#      the fall is partly outcome-resolution lag and the eventual subgroup CFR will be higher.
#      It is still a LOWER bound on the population true CFR, and it moved down, so the lower
#      bound of this prior is widened 0.270 -> 0.265 while the median is left alone.
#    * Against that, two model-based structural CFRs sit far above every measured BDBV value:
#      epiforecasts' infection CFR 48.6% (90% CrI 37.3-59.7) and the Institute for Disease
#      Modeling preprint of 5 Oct 2026 (doi 10.64898/2026.09.29.26364338), infection fatality
#      ratio 0.46 -- but the latter uses the former as its "latent-burden anchor", so they are
#      not independent.  Both are admitted in the upper tail (hi 0.500), not in the median.
CT_MED, CT_LO, CT_HI = 0.365, 0.265, 0.500
c_true = prior_p(CT_MED, CT_LO, CT_HI, N)

# =======================================================================================
# STEP 3 -- COMBINE
# =======================================================================================
rho_D = [0.0] * N
rho_C = [0.0] * N
for i in range(N):
    rd = ((1.0 - f[i]) * rho_etc[i] + f[i] * rho_out[i]) * resid[i] * pre_D[i]
    rc = (c_true[i] / CFR_adj[i]) * rd * (pre_C[i] / pre_D[i])
    rho_D[i] = min(max(rd, 1e-4), 1.0)
    rho_C[i] = min(max(rc, 1e-4), 1.0)

# --- external likelihood 1: stated / modelled detection, on the CASE factor 1/rho_C -------
#  (a) WHO Secretariat, second IHR (2005) Emergency Committee report (meeting 18 Aug 2026,
#      transmitted 28 Aug 2026; indicators to 12 Aug): "the true size of the epidemic is 3 to 4
#      times larger than reflected by surveillance data".  59 days stale at this anchor, and a
#      web check on 2026-10-13 found NO third Emergency Committee meeting and no newer WHO
#      multiplier, so this statement has not been refreshed.
#  (b) Africa CDC, AP copy via ABC News, 2 Sep 2026: "the true number of cases may be three
#      times the recorded figure" -- 38 days stale.
#  (c) Africa CDC's Yap Boum, AP via The Canadian Press, 21 Aug 2026: 30-40% of cases detected
#      -> a factor of 2.5-3.3 -- 50 days stale.
#  (d) epiforecasts BVDOutbreakSize joint Bayesian nowcast: cumulative INFECTIONS 30% CrI
#      16,297-19,667, 90% 12,196-25,514 against 8,116 confirmed, "roughly 1.5-3.1x as many
#      infections" -- data to 2026-09-27, published 2026-10-01 and, on a fetch of the page on
#      2026-10-13, NOT re-run since, so 13 days stale.  Its denominator is INFECTIONS, so the
#      implied multiplier on SYMPTOMATIC cases is at most ~2.2.
#  (e) NEW -- Institute for Disease Modeling / Gates Foundation preprint, 5 Oct 2026
#      (doi 10.64898/2026.09.29.26364338, in repo at flexible_summary.json): a spatial branching
#      process calibrated to INSP/INRB reports estimates a PCR access probability of 0.60 in
#      laboratory-served zones against 0.29 in unserved zones, i.e. an infection-detection
#      probability of roughly 0.5-0.6 once weighted towards the lab-served epicentre -- a factor
#      near 1.7-2.0 on infections.  It is NOT independent of (d): it uses the epiforecasts
#      latent-burden anchor.
#  Net: a second model-based estimate now argues below 3x while the three official statements
#  have all aged past five weeks, so the median is shaded 2.80 -> 2.70 and the upper bound
#  4.70 -> 4.60; the lower bound stays at 1.70 because no evidence argues the undercount is
#  smaller than that.
EXT_C_MED, EXT_C_LO, EXT_C_HI = 2.70, 1.70, 4.60

# --- external likelihood 2: epiforecasts implied DEATH factor 1/rho_D, TEMPERED -----------
#  Their structural CFR (48.6%, 90% CrI 37.3-59.7%) x cumulative infections (median ~17,900,
#  90% 12,196-25,514) against the 3,924 confirmed deaths at their own cut-off implies a death
#  reporting rate of about 0.45 (factor ~2.2), with a wide implied 90% range of roughly
#  0.26-0.86 (factor 1.16-3.85) before accounting for the posterior correlation.
#  TEMPERED by EXT_D_TEMPER because (i) the cumulative infection count is prior-dominated (the
#  page's own diagnostic: the fit moves it by only -0.05 prior interquartile ranges), (ii) the
#  structural infection CFR of 48.6% lies above the whole published BDBV benchmark range and
#  above this outbreak's own health-care-worker crude CFR (now 18-19%), so the near-equality of
#  case and death ascertainment is an identifying assumption rather than a measurement,
#  (iii) its own expected_confirmed_deaths_T (30% CrI 3,607-3,715) undershoots the 3,924
#  confirmed deaths at its cut-off by ~6%, a misfit on precisely the death stream, (iv) it is
#  not independent of (d)/(e) above, and (v) it is now 13 days stale at this anchor and has not
#  been re-run.  The temper is held at the previous run's 0.30 rather than cut for staleness,
#  because the sensitivity table shows the choice barely moves the answer.
EXT_D_MED, EXT_D_LO, EXT_D_HI = 2.20, 1.25, 3.85
EXT_D_TEMPER = 0.30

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
# cross-check against the independent nowcast, scaled to this anchor
EPI_LO30, EPI_HI30, EPI_CONF = 16297.0, 19667.0, 8116.0
sc = C_T / EPI_CONF
print("epiforecasts 30%% CrI on cumulative infections scaled to this anchor: %.0f - %.0f; "
      "implied corrected cases here = %.0f" % (EPI_LO30 * sc, EPI_HI30 * sc, C_T / qC[iM]))

SENS = [
    ("BASE", {}),
    ("c_true 0.192 (WHO 4 Oct health-worker crude, lag-confounded)", {"CT": 0.192}),
    ("c_true 0.251 (EID 2007 post-intervention adjusted)", {"CT": 0.251}),
    ("c_true 0.281 (health-worker crude at WHO data of 13 Sep)", {"CT": 0.281}),
    ("c_true 0.328 (pooled BDBV meta-analysis)", {"CT": 0.328}),
    ("c_true 0.460 (IDM preprint infection fatality ratio)", {"CT": 0.460}),
    ("c_true 0.486 (epiforecasts structural infection CFR)", {"CT": 0.486}),
    ("CFR_adj at 3 d delay", {"CA": CFR_ADJ_LO}),
    ("CFR_adj at 10 d delay", {"CA": CFR_ADJ_HI}),
    ("f 0.580 (outside-network share low)", {"F": 0.580}),
    ("f 0.752 (outside-network share high)", {"F": 0.752}),
    ("rho_out 0.450 (widened floor)", {"O": 0.450}),
    ("rho_out 0.559 (Mongbwalu record review)", {"O": 0.559}),
    ("rho_out 0.587 (NK swab per EXPECTED death, incl. backlog)", {"O": 0.587}),
    ("rho_out 0.696 (measured Ituri swab/alert 4-10 Oct)", {"O": 0.696}),
    ("rho_out 0.776 (two-province pooled swab/alert)", {"O": 0.776}),
    ("rho_out 1.000 (North Kivu swab per NEW alert)", {"O": 1.000}),
    ("resid 1.0 (no residual reporting loss)", {"R": 1.0}),
    ("resid 0.825 (lower bound: epicentre non-reporting persists)", {"R": 0.825}),
    ("no pre-declaration block", {"PD": 1.0, "PC": 1.0}),
]
print("\nsensitivity (deterministic medians, external likelihoods off):")
for name, kw in SENS:
    rc, rd = det(**kw)
    print("  %-60s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
          % (name, rc, 1 / rc, rd, 1 / rd))
print("  %-60s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("both external likelihoods dropped (MC medians)", qC_unw[iM], 1 / qC_unw[iM],
         qD_unw[iM], 1 / qD_unw[iM]))

# case likelihood only (death likelihood off), to isolate what the death signal does
logw_c = [split_lognormal_logpdf(1.0 / rho_C[i], EXT_C_MED, EXT_C_LO, EXT_C_HI)
          for i in range(N)]
mxc = max(logw_c)
wc = [math.exp(v - mxc) for v in logw_c]
qC_c = wquantiles(rho_C, wc, QS)
qD_c = wquantiles(rho_D, wc, QS)
print("  %-60s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("case likelihood only (death likelihood off)", qC_c[iM], 1 / qC_c[iM],
         qD_c[iM], 1 / qD_c[iM]))

# =======================================================================================
# STEP 4 -- CSV
# =======================================================================================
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
    "community_share_window_4Oct_10Oct": WIN_SHARE,
    "deaths_3Oct_by_difference": d3,
    "cumulative_community_equivalent_share_g": g_cum,
    "ituri_swab_per_alert": it_s / it_a,
    "ituri_safeburial_per_alert": it_b / it_a,
    "north_kivu_swab_per_new_alert": nk_s / nk_a,
    "north_kivu_swab_per_expected_death": nk_s / nk_e,
    "two_province_swab_per_alert": (it_s + nk_s) / (it_a + nk_a),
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

# =======================================================================================
# STEP 5 -- SELF-CHECK (re-reads the emitted CSV from disk and validates the contract)
# =======================================================================================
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
