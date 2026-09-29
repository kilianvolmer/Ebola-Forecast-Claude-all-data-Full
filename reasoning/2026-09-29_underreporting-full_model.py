#!/usr/bin/env python3
"""
2026-09-29 PRESENT-STATE UNDERREPORTING NOWCAST -- 2026 Bundibugyo virus disease outbreak, DRC.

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
delay is estimated separately in the late-reporting task.  There are no +1..+4 horizons.

Method
------
(1) CFR deconvolution / severity-based ascertainment, as implemented in the Epiverse-TRACE `cfr`
    R package (cfr::cfr_static / cfr::estimate_ascertainment), using the delay correction of
    Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, "Early Epidemiological Assessment of
    the Virulence of Emerging Infectious Diseases: A Case Study of an Influenza Pandemic",
    PLoS ONE 2009;4(8):e6852:
        u_T     = sum_i c_i F(T-i) / sum_i c_i          F = CDF of the report->death delay
        CFR_adj = D_T / (C_T * u_T)
    u_T < 1 removes from the denominator the deaths among recently reported cases that have not
    yet occurred / not yet been reported, so that DELAY is not read as underreporting.
    The standard inversion (ascertainment = CFR_baseline / CFR_adj) implicitly assumes deaths are
    perfectly ascertained.  Here it is generalised through the coherence identity, which keeps
    the two metrics tied together instead of set independently:
        c_true = D_true / C_true = CFR_adj * rho_C / rho_D
        =>  rho_C = (c_true / CFR_adj) * rho_D * (pre_C / pre_D)

(2) Mechanistic decomposition of the DEATH channel:
        rho_D = [ (1 - f) * rho_etc + f * rho_out ] * resid * pre_D

(3) External stated-detection statements enter ONLY as an importance-weighting likelihood on the
    case factor 1/rho_C, so rho_C and rho_D stay jointly coherent through the identity.

Every current-outbreak figure traces to an in-repo file (see the reasoning .md).  Every judgment
call is a named parameter below with its evidence in the comment above it.
Pure standard library (no numpy) so the script runs anywhere.

Outputs
-------
  forecasts/underreporting/2026-09-29_full.csv           (6 rows: 2 metrics x 3 quantities)
  reasoning/2026-09-29_underreporting-full_cfr.json      (deconvolution intermediates)
  reasoning/2026-09-29_underreporting-full_diagnostics.json
"""
import csv
import datetime as dt
import json
import math
import os
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
CFR_JSON = os.path.join(REPO, "reasoning", "2026-09-29_underreporting-full_cfr.json")
DIAG_JSON = os.path.join(REPO, "reasoning", "2026-09-29_underreporting-full_diagnostics.json")
CSV_OUT = os.path.join(REPO, "forecasts", "underreporting", "2026-09-29_full.csv")

FORECAST_DATE = "2026-09-29"          # pipeline runtime contract (current UTC date)
CUTOFF = "2026-09-29T01:00Z"          # shared information cutoff
COUNTRY = "DRC"
N = 300_000
SEED = 20260929
rng = random.Random(SEED)

Z95 = 1.6448536269514722

# quantile grid required by the output contract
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
    """one draw from a two-piece normal with median `med` and 5th/95th pct `lo`/`hi`."""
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

# usable rows for the deconvolution: both cumulative cells present, date <= anchor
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

# recovered: the processed CSV leaves the column blank on the anchor day; the newest usable
# value in the series is carried, and the INSP narration value is recorded for context only.
rec_rows = [(x[0], x[3]) for x in use if x[3] is not None]
REC_SERIES, REC_ASOF = float(rec_rows[-1][1]), rec_rows[-1][0]
# INSP SitRep N.135 narration (spread_summary.json row 0) for the anchor day, context only:
REC_NARRATION, REC_NARR_ASOF = 2070.0, "2026-09-26"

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

cfr_out = {
    "anchor_date": ANCHOR, "n_rows_used": len(use), "C_T": C_T, "D_T": D_T,
    "crude_cfr": crude,
    "recovered_series": REC_SERIES, "recovered_series_asof": REC_ASOF,
    "recovered_narration": REC_NARRATION, "recovered_narration_asof": REC_NARR_ASOF,
    "resolved_case_cfr_narration": D_T / (D_T + REC_NARRATION),
    "outcome_known_share_narration": (D_T + REC_NARRATION) / C_T,
    "table": table, "central_cfr_adj": CFR_ADJ_MED,
    "cfr_adj_lo": CFR_ADJ_LO, "cfr_adj_hi": CFR_ADJ_HI,
}
with open(CFR_JSON, "w") as fh:
    json.dump(cfr_out, fh, indent=1)

print("=== STEP 1: anchor and CFR deconvolution (DRC) ===")
print("cutoff %s -> anchor_date %s" % (CUTOFF, ANCHOR))
print("C_T=%.0f confirmed cases   D_T=%.0f confirmed deaths   crude CFR=%.4f"
      % (C_T, D_T, crude))
print("recovered: %.0f in the series (as of %s); %.0f in the INSP N.135 narration (%s)"
      % (REC_SERIES, REC_ASOF, REC_NARRATION, REC_NARR_ASOF))
print("resolved-case CFR (narration recoveries) = %.4f ; outcome-known share = %.4f"
      % (D_T / (D_T + REC_NARRATION), (D_T + REC_NARRATION) / C_T))
for k, v in table.items():
    print("  delay %-8s u_T=%.4f  CFR_adj=%.4f" % (k, v["u_T"], v["cfr_adj"]))
print("central CFR_adj = %.4f  (range %.4f - %.4f over 3-10 d mean delay)"
      % (CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI))

# --- anchor-window arithmetic closure of the community / intra-CTE death split ----------
# INSP SitRep N.128-N.135 as narrated in data/spread-summaries/spread_summary.json row 0.
SPLIT = {"2026-09-19": (13, 10), "2026-09-20": (22, 11), "2026-09-21": (14, 13),
         "2026-09-22": (13, 7), "2026-09-23": (11, 9), "2026-09-24": (23, 11),
         "2026-09-25": (10, 9), "2026-09-26": (34, 15)}
by = {x[0]: x for x in use}
prev = by["2026-09-18"][2]
print("\nanchor-window closure of the daily community / intra-CTE death split:")
ok = True
for ds in sorted(SPLIT):
    com, cte = SPLIT[ds]
    exp = prev + com + cte
    got = by[ds][2]
    flag = "OK" if exp == got else "MISMATCH"
    ok = ok and (exp == got)
    print("  %s: %d + %d + %d = %d vs series %d  %s" % (ds, prev, com, cte, exp, got, flag))
    prev = got
assert ok, "community/intra-CTE split does not close against the series"

wk = [k for k in sorted(SPLIT) if k >= "2026-09-20"]          # 7 days to the anchor
com_wk = sum(SPLIT[k][0] for k in wk)
tot_wk = sum(sum(SPLIT[k]) for k in wk)
com_win = sum(SPLIT[k][0] for k in SPLIT)
tot_win = sum(sum(SPLIT[k]) for k in SPLIT)
# cumulative community-equivalent share g, carried forward from the 2026-09-22 run's
# g = 0.6014 at 3,475 deaths (reasoning/2026-09-22_underreporting-full.md), plus the 124
# community deaths of 13-18 Sep and the 140 of 19-26 Sep.
G_PREV_SHARE, G_PREV_D = 0.6014, 3475.0
g_cum = (G_PREV_SHARE * G_PREV_D + 124 + com_win) / D_T
print("anchor-week (20-26 Sep) community share of confirmed deaths: %d/%d = %.4f"
      % (com_wk, tot_wk, com_wk / tot_wk))
print("19-26 Sep window: %d/%d = %.4f" % (com_win, tot_win, com_win / tot_win))
print("cumulative community-equivalent share g = %.4f at %.0f deaths" % (g_cum, D_T))

# =======================================================================================
# STEP 2 -- PRIORS  (each one is a named judgment call; evidence is in the comment)
# =======================================================================================
# f : TRUE share of deaths occurring OUTSIDE the designated ETC / transit network.
#   Observed CUMULATIVE community-equivalent share at the anchor g = 0.6034 (computed above;
#   0.6022 last week), i.e. essentially flat.  Incident share: 127/202 = 62.9% for 20-26 Sep
#   against 124/201 = 61.7% for 13-18 Sep, 68.3% for 7-12 Sep and 76.0% for 31 Aug-5 Sep --
#   the fall has flattened into a plateau.  WHO external situation report 19 (14-20 Sep)
#   independently records community deaths 193 -> 136 (-29.5%) and treatment-facility deaths
#   91 -> 86 (-5.5%), the community share falling 68.0% -> 61.3%.
#   Because rho_out < rho_etc the OBSERVED share is a LOWER bound on the true share (missed
#   deaths are disproportionately outside), so the median sits above g.
#   Two counter-mechanisms now point in opposite directions and roughly cancel:
#    (i) DOWN: the "known patient who dies outside a compliant CTE still scores as a community
#        death" inflation eased sharply -- North Kivu had 250 of 369 hospitalised patients in
#        standards-compliant structures on 23 Sep (32.3% outside) and 271 of 351 on 25 Sep
#        (22.8% outside), against 42.9% outside on 18 Sep, after Matanda (Katwa) opened and
#        ITAV Butembo was handed over, raising provincial compliant capacity 228 -> 308 beds;
#    (ii) UP: WHO reports that only 1,284 of 3,667 investigated validated suspects (35.0%) were
#        isolated / transferred within 24 h in 14-20 Sep, down sharply from 50.4%, which leaves
#        more infected people to die outside the network.
#   Net: unchanged from the 2026-09-22 run.
f = prior_p(0.665, 0.580, 0.750, N)

# rho_etc : capture of deaths INSIDE the treatment / transit network.  Deaths there are counted
#   patient by patient and reconciled daily.  Bed pressure eased materially in the anchor week:
#   national occupancy 59.1% on 20 Sep (821 patients / 1,535 beds, 49 treatment centres/units),
#   North Kivu 91.2% (20 Sep) -> 66.2% (21 Sep, Matanda opened) -> 90.9% (22) -> 81.2% (23) ->
#   70.9% (25), Ituri 37.9-43.5%, Haut-Uele 32.6-50.0%, Tshopo 35.5-54.8%.
#   Residual loss: Bas-Uele still has NO standards-compliant treatment or transit centre and no
#   ambulance (patients held in non-compliant transit centres on 20-26 Sep); abscondments
#   continue (people leaving suspected-case management structures at Mutwanga; a validated live
#   suspect escaped before transfer at the Poipo point of control on 24 Sep; transfer refusals
#   at Foner Mambasa on 21 Sep and Mabakese on 26 Sep).
#   NOTE the mechanism: over-saturation RAISES f, it does not lower rho_etc.
#   Nudged 0.955 -> 0.957 on the capacity gain.
rho_etc = prior_p(0.957, 0.900, 0.991, N)

# rho_out : capture of deaths OUTSIDE the network (death-alert -> post-mortem swab -> confirmed).
#   Routes at this anchor, all in-repo:
#    (a) DIRECT, Ituri swabs per safe-burial death alert, 20-24 Sep: 52/78, 68/94, 71/104,
#        66/91, 52/72 -> 309/439 = 0.704.  Ituri reported NO safe-burial data at all on 25 and
#        26 Sep, which is itself a reporting gap.
#    (a') DIRECT, North Kivu, 23/25/26 Sep: 55/77, 50/54, 39/40 -> 144/171 = 0.842.
#    (a'') two-province pooled 453/610 = 0.743, DOWN from 463/565 = 0.819 the previous week,
#        but with North Kivu's own late-week rate at 89/94 = 0.947.
#    (b) WHO external situation report 19 for 14-20 Sep: safe-burial coverage 86.5%
#        (1,176 safe and dignified burials following 1,359 death alerts), with 176 death alerts
#        not resulting in a safe burial at all and a 53.7% failure rate in Fataki (Ituri).
#    (c) CUMULATIVE internal-consistency inversion, rho_out/rho_etc = [g/(1-g)]*[(1-f)/f]
#        = 1.5214 * 0.5038 = 0.7665 -> rho_out = 0.7665 * 0.957 = 0.734.
#    (d) FLOOR -- the outbreak's own Mongbwalu retrospective record review, 57 notified of 102
#        true deaths = 0.559.
#   All the (a) ratios have DEATH ALERTS in the denominator, so they bound capture GIVEN AN
#   ALERT.  The never-alerted stage is unchanged and is the larger loss: North Kivu notified
#   1,464 of 2,700 expected community alerts (54.2%) in the previous window and no better
#   figure has appeared; INSP repeatedly lists an insufficiency of transport for the burial and
#   infection-prevention teams of the Kilo, Nia-Nia, Mandima and Fataki health zones, "where
#   bodies were consequently left unswabbed for want of inputs and of teams" (22-24 Sep), swab
#   failures from community resistance at Katwa (26 Sep) and at Beni after the Katula cemetery
#   incident (25 Sep), and bodies intercepted at points of control that were not swabbed at all
#   (0 of 2 in Ituri on 24 Sep; 0 of 1 on 26 Sep).
#   External benchmark on the SAME measurement: Dalziel et al., PLoS Negl Trop Dis 2018 -- 6,491
#   safe-and-dignified-burial records, Sierra Leone, reporting rates 0.27-0.68 early and >=0.83
#   by ~6 months.
#   The direct measure fell (0.819 -> 0.743) while the consistency inversion (0.734) and North
#   Kivu's late-week performance argue up; net UNCHANGED from the 2026-09-22 run.
rho_out = prior_p(0.635, 0.480, 0.790, N)

# resid : residual national reporting loss from pillar / province non-transmission and
#   unconsolidated data -- events that happen but never reach the national confirmed counts.
#   IMPROVED: national alert verification recovered strongly.  INSP daily rates on the days
#   published in the anchor window: 2,132/2,399 (88.9%) on 19 Sep, 2,687/2,806 (95.8%) on 22,
#   1,892/1,924 (98.3%) on 25 and 2,084/2,340 (89.1%) on 26 -> pooled 8,795/9,469 = 92.9%,
#   against WHO's 82.9% for 7-13 Sep and 89.4% for 31 Aug-6 Sep.  WHO also records investigation
#   of validated suspected cases rising to 99.5% (3,667/3,687) for 14-20 Sep from 95.6%.
#   AGAINST that: isolation/transfer within 24 h collapsed to 35.0% from 50.4% (WHO), which WHO
#   itself calls "a critical weakness in the alert-management cascade"; contact follow-up fell
#   back to 81.4% on 20 Sep (from 85.6%), 78.3% on 22 Sep and 79.2% on 24 Sep, with Tshopo at
#   34.8%; Ituri's community-engagement reporting covered only 10 of 28 health zones (35.7%) on
#   20 Sep and 9 of 28 (32.1%) on 21 Sep; neither Ituri nor Tshopo reported any safe-burial or
#   infection-prevention data on 25 Sep; Tshopo's point-of-entry reporting completeness fell to
#   44.4%; the large block of Ituri treatment-centre deaths still "to be allocated" by health
#   zone persists; funding shortfalls are degrading supplies and laboratory capacity (24 Sep);
#   and the alert series itself remains unstable (2,806 alerts on 22 Sep against 1,898 on 21).
#   INSP's standing footnote since 25 May that "deaths among confirmed cases are underestimated
#   because diagnostic confirmation is late" still stands.
#   Net: a small improvement, heavily discounted -- 0.912 -> 0.915.
resid = prior_p(0.915, 0.836, 0.979, N)

# pre_D / pre_C : the pre-declaration block -- events before the 15 May 2026 declaration that
#   never entered any series.  Phylodynamic back-extrapolation from the in-repo INRB tMRCA
#   (8 Mar 2026) and doubling time (11.7 d) puts the tMRCA->declaration fraction at ~0.06% of the
#   cumulative total; pushed UP by Mongbwalu's 45 unnotified community deaths for 1 Apr-14 May
#   (against 4 confirmed deaths nationally on 14 May), pushed DOWN by the 12 Aug medRxiv
#   back-calculation (~20-38 cases at declaration).  The block is FIXED in absolute size, so its
#   share shrinks mechanically as the cumulative grows: cases 7,614 -> 8,067 (x1.0595) and
#   deaths 3,676 -> 3,901 (x1.0612) since the 2026-09-22 anchor, so last run's shortfalls
#   1 - 0.977 = 0.0230 and 1 - 0.982 = 0.0180 scale to 0.0217 and 0.0170.
pre_D = prior_p(0.978, 0.949, 0.994, N)
pre_C = prior_p(0.983, 0.958, 0.996, N)

# CFR_adj : delay-adjusted CFR among the ASCERTAINED confirmed cases (computed in STEP 1).
#   Median = the 5 d (sd 4) confirmation->death value; the 90% bounds are the 3 d and 10 d
#   values, so the delay assumption is propagated rather than fixed.
CFR_adj = prior_pos(CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI, N)

# c_true : TRUE eventual CFR among ALL symptomatic BDBV cases (the severity baseline).
#   No new severity benchmark entered the repo this week, so the 2026-09-22 value is carried:
#    * de Padua B, Akhmetzhanov AR, "Estimated transmissibility and case fatality rate of
#      Bundibugyo virus, Uganda, 2007", Emerg Infect Dis 2026;32(10) (early release 16 Sep 2026),
#      doi:10.3201/eid3210.261175 -- the only BDBV benchmark that is itself
#      UNDER-ASCERTAINMENT-ADJUSTED, which is exactly this estimand: 31.4% (95% CrI 21.8-42.8)
#      pre-intervention and 25.1% (16.3-34.6) post-intervention.
#    * Pooled historical BDBV CFR 32.8% (95% CI 25.8-40.2) -- Izudi J, Bajunirwe F, J Infect
#      Public Health 2024;17(1):25-34, carried in repo via the EClinicalMedicine BDBV evidence
#      map of 3 Sep 2026.
#    * Wider ranges retained for the tails: 25-51% (Boatemaa et al., BMC Infect Dis, 9 Jul 2026),
#      US CDC MMWR 25-50% (11 Jun 2026) and 32-55% (10 Sep 2026).
#    * Internal anchor: the best-ascertained subgroup in this outbreak, health-care workers, runs
#      at 47/167 = 28.1% crude on WHO's consolidated data; health workers get the earliest care,
#      so that is a LOWER bound on the population true CFR, and 2026 DRC access is far worse than
#      2007 Uganda's, which is why the median sits above the EID adjusted values.
c_true = prior_p(0.365, 0.270, 0.480, N)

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

# --- external stated-detection likelihood, applied ONLY to the case factor 1/rho_C -------
# Three public statements, none newer than 2 September and all now ageing:
#  (a) WHO Secretariat, second IHR (2005) Emergency Committee report (meeting 18 Aug 2026,
#      transmitted 28 Aug 2026; indicators to 12 Aug): "Triangulation across multiple methods and
#      data sources further estimated that the true size of the epidemic is 3 to 4 times larger
#      than reflected by surveillance data."
#  (b) Africa CDC, AP copy carried by ABC News, 2 Sep 2026: "the true number of cases may be
#      three times the recorded figure".
#  (c) Africa CDC's Yap Boum, AP via The Canadian Press, 21 Aug 2026: 30-40% of cases detected
#      -> a factor of 2.5-3.3.
# No newer multiplier entered the repo this week; WHO's now rests on indicators 45 days before
# the anchor.  Carried as a split-lognormal on the FACTOR, median 3.00, 90% [1.90, 4.75] --
# widened again for that extra week of ageing (last run [1.95, 4.65]), and wider than the union
# of the statements because none publishes a method, denominator or credible interval and "size
# of the epidemic" may target infections rather than the symptomatic-case estimand.
EXT_MED, EXT_LO, EXT_HI = 3.00, 1.90, 4.75
logw = [split_lognormal_logpdf(1.0 / rho_C[i], EXT_MED, EXT_LO, EXT_HI) for i in range(N)]
mx = max(logw)
w = [math.exp(v - mx) for v in logw]
sw = sum(w)
sw2 = sum(v * v for v in w)
ess = sw * sw / sw2
flat = [1.0] * N

qD_unw = wquantiles(rho_D, flat, QS)
qC_unw = wquantiles(rho_C, flat, QS)
# The likelihood is a statement about CASES, but rho_C and rho_D are tied by the coherence
# identity, so conditioning on it updates the JOINT distribution: the same importance weights
# are applied when marginalising BOTH metrics.  Applying them to rho_C alone would leave the
# pair incoherent (it would silently assume c_true / CFR_adj absorb the whole update).
qD = wquantiles(rho_D, w, QS)
qC = wquantiles(rho_C, w, QS)

iM = QS.index(0.50)
i05, i95 = QS.index(0.05), QS.index(0.95)


def det():
    F, E, O, R, PD, PC, CA, CT = 0.665, 0.957, 0.635, 0.915, 0.978, 0.983, CFR_ADJ_MED, 0.365
    rd = ((1 - F) * E + F * O) * R * PD
    rc = (CT / CA) * rd * (PC / PD)
    return rc, rd


dc, dd = det()
print("\n=== STEP 3: combine (DRC) ===")
print("deterministic medians: rho_C=%.4f (x%.2f)   rho_D=%.4f (x%.2f)"
      % (dc, 1 / dc, dd, 1 / dd))
print("MC, external likelihood OFF: rho_C=%.4f (x%.2f)  rho_D=%.4f (x%.2f)"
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
need = qD[iM] / (0.915 * 0.978)
print("closure: posterior rho_D implies (1-f)rho_etc + f*rho_out = %.4f -> at f=0.665, "
      "rho_etc=0.957 that is rho_out = %.4f" % (need, (need - 0.335 * 0.957) / 0.665))

SENS = [
    ("BASE", {}),
    ("c_true 0.281 (WHO health-worker crude)", {"CT": 0.281}),
    ("c_true 0.251 (EID 2007 post-intervention adjusted)", {"CT": 0.251}),
    ("c_true 0.328 (pooled BDBV meta-analysis)", {"CT": 0.328}),
    ("c_true 0.480 (upper benchmark tail)", {"CT": 0.480}),
    ("CFR_adj at 3 d delay", {"CA": CFR_ADJ_LO}),
    ("CFR_adj at 10 d delay", {"CA": CFR_ADJ_HI}),
    ("f 0.580 (outside-network share low)", {"F": 0.580}),
    ("f 0.750 (outside-network share high)", {"F": 0.750}),
    ("rho_out 0.480 (swab floor)", {"O": 0.480}),
    ("rho_out 0.559 (Mongbwalu record review)", {"O": 0.559}),
    ("rho_out 0.704 (measured Ituri swab/alert, 20-24 Sep)", {"O": 0.704}),
    ("rho_out 0.743 (two-province pooled swab/alert)", {"O": 0.743}),
    ("rho_out 0.842 (North Kivu pooled swab/alert)", {"O": 0.842}),
    ("resid 1.0 (no residual reporting loss)", {"R": 1.0}),
    ("no pre-declaration block", {"PD": 1.0, "PC": 1.0}),
]
print("\nsensitivity (deterministic medians, external likelihood off):")
for name, kw in SENS:
    p = {"F": 0.665, "E": 0.957, "O": 0.635, "R": 0.915, "PD": 0.978, "PC": 0.983,
         "CA": CFR_ADJ_MED, "CT": 0.365}
    p.update(kw)
    rd = ((1 - p["F"]) * p["E"] + p["F"] * p["O"]) * p["R"] * p["PD"]
    rc = (p["CT"] / p["CA"]) * rd * (p["PC"] / p["PD"])
    print("  %-52s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
          % (name, rc, 1 / rc, rd, 1 / rd))
print("  %-52s rho_C %.3f (x%.2f)   rho_D %.3f (x%.2f)"
      % ("external likelihood dropped (MC medians)", qC_unw[iM], 1 / qC_unw[iM],
         qD_unw[iM], 1 / qD_unw[iM]))

# =======================================================================================
# STEP 4 -- CSV
# =======================================================================================
# reporting_rate is rounded FIRST and the two transforms are derived from the ROUNDED values,
# so the three quantities are exactly the same distribution under the monotone transforms.
# The transforms are decreasing, so the tails swap: the upper tail of reporting_rate is the
# LOWER tail of underreporting_rate and of underreporting_factor.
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
header = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + HDR_TAIL
with open(CSV_OUT, "w", newline="") as fh:
    wtr = csv.writer(fh)
    wtr.writerow(header)
    for r in out_rows:
        wtr.writerow(r)
print("\nwrote %s  (%d rows)" % (CSV_OUT, len(out_rows)))

diag = {
    "forecast_date": FORECAST_DATE, "cutoff": CUTOFF, "country": COUNTRY,
    "anchor_date": ANCHOR, "anchor_cases": C_T, "anchor_deaths": D_T,
    "crude_cfr": crude, "cfr_adj_median": CFR_ADJ_MED,
    "cfr_adj_90": [CFR_ADJ_LO, CFR_ADJ_HI],
    "community_share_week_20_26Sep": com_wk / tot_wk,
    "community_share_window_19_26Sep": com_win / tot_win,
    "cumulative_community_equivalent_share_g": g_cum,
    "priors": {
        "f": [0.665, 0.580, 0.750], "rho_etc": [0.957, 0.900, 0.991],
        "rho_out": [0.635, 0.480, 0.790], "resid": [0.915, 0.836, 0.979],
        "pre_D": [0.978, 0.949, 0.994], "pre_C": [0.983, 0.958, 0.996],
        "c_true": [0.365, 0.270, 0.480],
        "CFR_adj": [CFR_ADJ_MED, CFR_ADJ_LO, CFR_ADJ_HI],
        "external_case_factor": [EXT_MED, EXT_LO, EXT_HI],
    },
    "n_draws": N, "seed": SEED, "ess": ess,
    "rho_C_quantiles": dict(zip([str(q) for q in QS], qC)),
    "rho_D_quantiles": dict(zip([str(q) for q in QS], qD)),
    "rho_C_median_unweighted": qC_unw[iM],
    "implied_true_cases_median": C_T / qC[iM],
    "implied_true_deaths_median": D_T / qD[iM],
    "implied_true_cfr": CFR_ADJ_MED * qC[iM] / qD[iM],
}
with open(DIAG_JSON, "w") as fh:
    json.dump(diag, fh, indent=1)
print("wrote %s" % DIAG_JSON)

# =======================================================================================
# STEP 5 -- SELF-CHECK (re-reads the emitted CSV from disk and validates the contract)
# The same checks are also available standalone in
# reasoning/2026-09-29_underreporting-full_selfcheck.py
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
