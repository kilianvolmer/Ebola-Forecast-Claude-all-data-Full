#!/usr/bin/env python3
"""
2026-12-29 combined forecast - Deliverables 3.4 (underreporting nowcast) and
3.5 (late reporting / recent-week backfill).

3.4 : ONE reporting-rate distribution per metric, reported as three monotone transforms.
3.5 : a delay mixture for the cohort week 2026-12-21 .. 2026-12-27, with the identities holding
      exactly on every scenario and the quantiles taken of the scenarios.

Run with /usr/local/bin/python3.13 (numpy).
Outputs forecasts/all/underreporting/2026-12-29_full.csv
        forecasts/all/future_underreporting/2026-12-29_full.csv
        reasoning/code/2026-12-29_all-forecast-full_underreporting.json
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-12-29_all-forecast-full"
FRAME = json.load(open(os.path.join(CODE, TAG + "_frame.json")))
SIM = json.load(open(os.path.join(CODE, TAG + "_sim.json")))

FORECAST_DATE = FRAME["forecast_date"]
ANCHOR_DATE = FRAME["anchor_date"]
CWE = FRAME["current_week_ending"]   # 2026-12-27, two days AFTER the anchor
HZ = FRAME["horizon_dates"]
A_C, A_D = FRAME["anchor_cases"], FRAME["anchor_deaths"]

SEED = 20261229
N = 400_000
VARIANT = os.environ.get("UR_VARIANT", "")
WRITE = os.environ.get("WRITE", "1") == "1"

QP = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
QL = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
      "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

rng = np.random.default_rng(SEED)

# =====================================================================================
#  3.4  Underreporting nowcast at the anchor 2026-12-25
# =====================================================================================
# The anchor week's SEVEN daily community/total confirmed-death splits, each quoted by INSP
# and carried in data/context-summaries/context_summary.json and
# data/spread-summaries/spread_summary.json:
#   12-19 28/43, 12-20 26/36, 12-21 24/38 (14 intra-centre), 12-22 26/38, 12-23 12/19,
#   12-24 28/43, 12-25 25/45   ->  169 of 262 = 0.6450
# INSP's daily totals sum to 262 against the series' 266 over the same seven days; the gap is
# the single 24 December discrepancy (series increment 47, INSP's stated day total 43).
COMM_SPLITS = [(28, 43), (26, 36), (24, 38), (26, 38), (12, 19), (28, 43), (25, 45)]
COMM_SHARE_OBS = sum(a for a, _ in COMM_SPLITS) / sum(b for _, b in COMM_SPLITS)

# The cohort week (2026-12-21 .. 2026-12-27) split, used by 3.5 for the deaths "fast" share:
#   12-21 24/38, 12-22 26/38, 12-23 12/19, 12-24 28/43, 12-25 25/45, 12-26 14/34, 12-27 17/26
COHORT_SPLITS = [(24, 38), (26, 38), (12, 19), (28, 43), (25, 45), (14, 34), (17, 26)]
COHORT_FACILITY_SHARE = 1.0 - sum(a for a, _ in COHORT_SPLITS) / sum(b for _, b in COHORT_SPLITS)

U = dict(
    # ---- deaths: community-death arithmetic -------------------------------------
    # f_f, the TRUE share of deaths that occur in care, HELD at 0.185.  The observed community
    # share of REPORTED deaths is flat week on week (0.643 -> 0.645) and the two directions
    # cancel.  Down: MSF, in a communication of 22 December relayed on 28 December, says nearly
    # two thirds of Ebola deaths around Butembo occur in communities rather than in treatment
    # centres - a second geography after Beni and Mandima; Africa CDC repeats "more than six in
    # ten" (Koaci, 26 December); the head of the Beni case-management pillar says hospital
    # attendance "has dropped noticeably" (ACP, 27 December); Radio Okapi observes barrier
    # measures loosening in Bunia on 27 December.  Up: North Kivu held 674 patients at its beds
    # on 27 December with 454 of 562 beds occupied and 132 admissions that day, and intra-centre
    # deaths were 20 of 34 on 26 December.
    FF_MEAN=0.185, FF_SD=0.045, FF_LO=0.07, FF_HI=0.35,
    QF_MEAN=0.930, QF_SD=0.040,                              # P(a death in care is confirmed)
    # q_c CUT 0.385 -> 0.370 with its sd widened 0.155 -> 0.160.  The post-mortem chain is
    # measurably more queued than a week ago: North Kivu deferred 76 burial alerts on
    # 26 December (60 at Beni) and 74 on 27 December (57 at Beni); Tshopo carried out no safe
    # burial and took no swab at all on 26 December, recording 17 failures and deferring 73
    # alerts, and its cumulative cover stands at 46 of 64 community deaths (71.9%); Bas-Uele
    # carried out no burial and no swab on 27 December against its supervisors' strike; Ituri
    # recorded 12% swab failures on 26 December; two burial agents were seriously injured at
    # Lwemba on 25 December after an attack at Teturi on 18 December; and on Kisanga island
    # relatives are reported burying bodies quickly to avoid sampling.  Against that, Ituri
    # swabbed 58 of 65 bodies on 26 December and 37 of 40 on 27 December and North Kivu swabbed
    # 65 bodies without failure on 26 December, so the channel is strained, not broken.
    QC_MEAN=0.370, QC_SD=0.160, QC_LO=0.10, QC_HI=0.90,
    COMM_SHARE_DATUM=COMM_SHARE_OBS, COMM_SHARE_SD=0.052,
    # Reuters satellite-cemetery excess-mortality read at Bunia (official Ebola toll 707 against
    # >1 000 excess deaths in early November): a soft one-sided floor on the DEATH reporting
    # rate, weighted down because excess deaths include indirect mortality and Bunia is not the
    # nation.
    BOX_RD=(0.36, 1.00), BOX_RD_SOFT=0.050, BOX_RD_W=0.35,
    # ---- cases: CFR triangulation -----------------------------------------------
    CFR_TRUE_MEAN=0.395, CFR_TRUE_SD=0.072, CFR_TRUE_LO=0.25, CFR_TRUE_HI=0.58,
    LAG_LO=8, LAG_HI=16,                                     # days, for the eventual reported CFR
    STMT_A_MEAN=0.333, STMT_A_SD=0.080,                      # Africa CDC "30-40% detected"; AP "a third"
    BOX_B=(0.25, 0.50), BOX_B_SOFT=0.055, BOX_B_W=0.55,      # WHO "two to four times"
    # epiforecasts BVDOutbreakSize development build, page last updated 2026-12-22 with data as
    # of 2026-12-18: cumulative infections 19 996-39 907 (90% CrI) against 13 566 laboratory-
    # confirmed, i.e. a reporting rate of 0.340-0.678.  Weight RAISED 0.35 -> 0.45: the build is
    # now 7 days behind the anchor instead of 24.
    BOX_C=(0.340, 0.678), BOX_C_SOFT=0.070, BOX_C_W=0.45,
    # Imperial College London / INRB / WHO, WHO Member State briefing deck of 2026-12-11, data
    # as of 2026-12-02: national estimated proportion of infections detected 34% (33-36%), with
    # an alternative national single fit at 40% (39-41%).  This REPLACES the 46% (45-48%) read
    # of the 2026-11-08 deck that earlier rounds used, and it now AGREES with the other signals
    # instead of fighting them, so the weight is raised 0.18 -> 0.30 and the box spans both
    # fits.  (Caveat kept: the deck's denominator is infections, not symptomatic cases.)
    BOX_D=(0.33, 0.41), BOX_D_SOFT=0.065, BOX_D_W=0.30,
    # One-sided DOWNWARD nudge on the CASE reporting rate from the care-avoidance evidence in
    # the two provinces that now generate about 98% of confirmations: the IRC household survey
    # of 334 Beni households (44.7% delaying or avoiding care, 14.4% willing to call the alert
    # line), now corroborated by the Beni case-management pillar's own statement of 27 December
    # that hospital attendance has dropped noticeably and by MSF on Butembo.  Weight held small
    # because the survey is purposive, unweighted and city-specific.
    BOX_E=(0.00, 0.42), BOX_E_SOFT=0.060, BOX_E_W=0.25,
)

if VARIANT == "FF_LOW":    U["FF_MEAN"] = 0.150
elif VARIANT == "FF_HIGH": U["FF_MEAN"] = 0.230
elif VARIANT == "QC_OLD":  U["QC_MEAN"] = 0.385
elif VARIANT == "QC_LOW":  U["QC_MEAN"] = 0.320
elif VARIANT == "QC_HIGH": U["QC_MEAN"] = 0.430
elif VARIANT == "NO_BOX_C": U["BOX_C_W"] = 0.0
elif VARIANT == "NO_BOX_D": U["BOX_D_W"] = 0.0
elif VARIANT == "BOX_D_OLD": U["BOX_D"], U["BOX_D_W"] = (0.45, 0.48), 0.18
elif VARIANT == "NO_BOX_E": U["BOX_E_W"] = 0.0
elif VARIANT == "NO_BOX_B": U["BOX_B_W"] = 0.0
elif VARIANT == "NO_FLOOR": U["BOX_RD_W"] = 0.0
elif VARIANT == "AP_THIRD_COMMUNITY": U["COMM_SHARE_DATUM"] = 0.333
elif VARIANT == "CFR_TRUE_LOW":  U["CFR_TRUE_MEAN"] = 0.328
elif VARIANT == "CFR_TRUE_HIGH": U["CFR_TRUE_MEAN"] = 0.460
elif VARIANT == "STMT_A_OFF":  U["STMT_A_SD"] = 1e6
elif VARIANT == "COMM_SHARE_TIGHT": U["COMM_SHARE_SD"] = 0.030
elif VARIANT == "COMM_SHARE_WIDE":  U["COMM_SHARE_SD"] = 0.090

def tnorm(m, s, lo, hi, n):
    x = rng.normal(m, s, n)
    bad = (x < lo) | (x > hi)
    while bad.any():
        x[bad] = rng.normal(m, s, bad.sum())
        bad = (x < lo) | (x > hi)
    return x

ff = tnorm(U["FF_MEAN"], U["FF_SD"], U["FF_LO"], U["FF_HI"], N)
qf = np.clip(rng.normal(U["QF_MEAN"], U["QF_SD"], N), 0.50, 0.999)
qc = tnorm(U["QC_MEAN"], U["QC_SD"], U["QC_LO"], U["QC_HI"], N)
r_D = ff * qf + (1 - ff) * qc
comm_share_model = (1 - ff) * qc / r_D

rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
cum_c = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_confirmed_cases"])
         for r in rows if r["national_cumulative_confirmed_cases"]}
anch = dt.date.fromisoformat(ANCHOR_DATE)
lags = list(range(U["LAG_LO"], U["LAG_HI"] + 1))
cfr_grid = []
for L in lags:
    d = anch - dt.timedelta(days=L)
    while d not in cum_c:
        d -= dt.timedelta(days=1)
    cfr_grid.append(A_D / cum_c[d])
cfr_rep = np.array(cfr_grid)[rng.integers(0, len(cfr_grid), N)]
cfr_true = tnorm(U["CFR_TRUE_MEAN"], U["CFR_TRUE_SD"], U["CFR_TRUE_LO"], U["CFR_TRUE_HI"], N)
r_C = np.clip(r_D * cfr_true / cfr_rep, 1e-4, 1.0)

def soft_box(x, lo, hi, soft):
    below = np.exp(-0.5 * ((lo - x) / soft) ** 2)
    above = np.exp(-0.5 * ((x - hi) / soft) ** 2)
    return np.where(x < lo, below, np.where(x > hi, above, 1.0))

logw = -0.5 * ((comm_share_model - U["COMM_SHARE_DATUM"]) / U["COMM_SHARE_SD"]) ** 2
logw += -0.5 * ((r_C - U["STMT_A_MEAN"]) / U["STMT_A_SD"]) ** 2
for key, wkey in (("BOX_B", "BOX_B_W"), ("BOX_C", "BOX_C_W"),
                  ("BOX_D", "BOX_D_W"), ("BOX_E", "BOX_E_W")):
    soft = U[key + "_SOFT"]
    logw += U[wkey] * np.log(np.maximum(soft_box(r_C, *U[key], soft), 1e-300))
logw += U["BOX_RD_W"] * np.log(np.maximum(soft_box(r_D, *U["BOX_RD"], U["BOX_RD_SOFT"]), 1e-300))
w = np.exp(logw - logw.max()); w /= w.sum()

def wq(x, weights, ps):
    o = np.argsort(x)
    xs, ws = x[o], weights[o]
    cw = np.cumsum(ws) - 0.5 * ws
    cw /= ws.sum()
    return np.interp([p / 100.0 for p in ps], cw, xs)

rr = {"cases": wq(r_C, w, QP), "deaths": wq(r_D, w, QP)}
ess = 1.0 / np.sum(w ** 2)

under_rows = []
for metric in ("cases", "deaths"):
    q = rr[metric]
    # The two derived quantities are computed from the ROUNDED reporting rate, so the written
    # CSV is exactly self-consistent: underreporting_rate[i] = 1 - reporting_rate[18-i] and
    # underreporting_factor[i] = 1 / reporting_rate[18-i] on the published figures themselves.
    qr = [round(float(v), 3) for v in q]
    under_rows.append((metric, "reporting_rate", ["%.3f" % v for v in qr]))
    under_rows.append((metric, "underreporting_rate",
                       ["%.3f" % (1.0 - qr[18 - i]) for i in range(19)]))
    under_rows.append((metric, "underreporting_factor",
                       ["%.2f" % (1.0 / qr[18 - i]) for i in range(19)]))

if WRITE:
    path = os.path.join(ROOT, "forecasts/all/underreporting", FORECAST_DATE + "_full.csv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        wtr = csv.writer(f)
        wtr.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity"] + QL)
        for metric, qty, vals in under_rows:
            wtr.writerow([FORECAST_DATE, ANCHOR_DATE, "DRC", metric, qty] + vals)

# =====================================================================================
#  3.5  Late reporting for the cohort week 2026-12-21 .. 2026-12-27
# =====================================================================================
LR = dict(
    CASES=dict(
        # fast share (already a listed contact or in isolation) CUT 0.175 -> 0.155.  National
        # contact follow-up collapsed over the cohort week: 80.0% on 26 December (excluding
        # Haut-Uele, which sent nothing) and 71.2% on 27 December, with North Kivu at 65.4%,
        # Mutwanga 30.4%, Beni 60.1% and 1 107 contacts in Beni never seen, against an influx
        # of 1 137 new contacts in the province; Ituri's Bunia, Mandima, Mambasa and Nia-Nia
        # transmitted no follow-up data at all on 27 December.  Of 361 validated alerts on
        # 27 December only 282 were investigated (78.1%) and 180 transferred.
        fast=dict(share_mean=0.155, share_sd=0.06, mean=4.5, sd=2.5),
        # slow share (first found at or after death) 0.29 -> 0.31: North Kivu's positivity was
        # 32% on death and other samples against 19.2% on new samples (24 December), and the
        # Kisanga island cluster was found only through post-mortem sampling after more than
        # 30 community deaths.
        slow=dict(share_mean=0.31, share_sd=0.07, mean=15.0, sd=8.0),
        # reconciliation tail 0.05 -> 0.06: the Kisanga cluster will be entered retrospectively
        # and the Reuters discrepancy in rebel-held areas (44 cases against 11 published) has
        # stood unreconciled for three weeks.
        recon=dict(share_mean=0.06, share_sd=0.025, mean=26.0, sd=14.0),
        # mid mean 8.6 -> 9.0 d: a laboratory backlog reappeared in North Kivu over the cohort
        # week - 335 samples received and 309 analysed with 26 pending (23 December), 372
        # received and 315 analysed with 38 in progress (24 December) - and Haut-Uele still
        # reports only 3 of its 13 laboratories (23.1%) on every day of the week.
        mid=dict(mean=9.0, sd=4.0),
        MEAN_LOG_SD=0.30),
    DEATHS=dict(
        # fast share (death inside a treatment centre) = the MEASURED facility share of the
        # cohort week's confirmed deaths, 97 of 243 = 0.399, against 0.357 a week earlier.  The
        # sd is widened 0.08 -> 0.085 because one day drives much of the rise (26 December: 20
        # of 34 deaths intra-centre, on a day when North Kivu published no clinical data).
        fast=dict(share_mean=0.399, share_sd=0.085, mean=1.5, sd=1.0),
        recon=dict(share_mean=0.07, share_sd=0.03, mean=26.0, sd=14.0),
        # slow mean 6.3 -> 7.0 d: the burial queue lengthened sharply.  North Kivu deferred 76
        # burial alerts on 26 December (60 at Beni) and 74 on 27 December (57 at Beni); Tshopo
        # did no burial and no swab on 26 December, deferring 73 alerts with 17 failures;
        # Bas-Uele did none on 27 December; the Beni general referral hospital morgue required
        # cross-cutting national support to decongest on 23 December.
        slow=dict(mean=7.0, sd=3.5),
        MEAN_LOG_SD=0.30),
)
# END-OF-YEAR delay inflation, tied BY CONSTRUCTION to the Numbers model's P_HOLIDAY.  The
# cohort's reports arrive in the week containing 1 January (+1) and after, and the measured
# notification degradation of 26-27 December is already visible in the record.
P_HOLIDAY_DELAY = 0.55
HOLIDAY_DELAY_INFLATION_MEAN = 0.12
HOLIDAY_DELAY_INFLATION_SD = 0.07

if VARIANT == "LR_NO_HOLIDAY":   P_HOLIDAY_DELAY = 0.0
elif VARIANT == "LR_FAST_HIGH":  LR["CASES"]["fast"]["share_mean"] = 0.22
elif VARIANT == "LR_SLOW_HIGH":  LR["CASES"]["slow"]["share_mean"] = 0.38
elif VARIANT == "LR_MID_FAST":   LR["CASES"]["mid"]["mean"] = 7.5
elif VARIANT == "LR_DEATH_SLOW": LR["DEATHS"]["slow"]["mean"] = 9.0
elif VARIANT == "LR_DEATH_FAST_OLD": LR["DEATHS"]["fast"]["share_mean"] = 0.355

NS = 60_000
GRID = np.arange(0.0, 120.0 + 1e-9, 0.25)

def survival(shares, means, sds):
    pdf = np.zeros((shares[0].shape[0], GRID.size))
    for sh, m, s in zip(shares, means, sds):
        a = (m / s) ** 2
        b = s ** 2 / m
        lp = ((a - 1)[:, None] * np.log(np.maximum(GRID, 1e-12))[None, :]
              - GRID[None, :] / b[:, None]
              - np.array([math.lgamma(v) for v in a])[:, None]
              - (a * np.log(b))[:, None])
        pdf += sh[:, None] * np.exp(lp)
    cdf = np.cumsum(pdf, axis=1) * (GRID[1] - GRID[0])
    cdf /= cdf[:, -1][:, None]
    return np.clip(1.0 - cdf, 0.0, 1.0)

def S_at(S, t):
    i = t / (GRID[1] - GRID[0])
    i0 = int(math.floor(i)); f = i - i0
    if i0 + 1 >= GRID.size:
        return S[:, -1]
    return S[:, i0] * (1 - f) + S[:, i0 + 1] * f

def cohort(cfg, metric):
    r = np.random.default_rng(SEED + (1 if metric == "cases" else 2))
    ms = cfg["MEAN_LOG_SD"]
    if metric == "cases":
        sf = np.clip(r.normal(cfg["fast"]["share_mean"], cfg["fast"]["share_sd"], NS), 0.05, 0.50)
        ss = np.clip(r.normal(cfg["slow"]["share_mean"], cfg["slow"]["share_sd"], NS), 0.05, 0.50)
        sr = np.clip(r.normal(cfg["recon"]["share_mean"], cfg["recon"]["share_sd"], NS), 0.0, 0.20)
        tot = sf + ss + sr
        scale = np.where(tot > 0.95, 0.95 / tot, 1.0)
        sf, ss, sr = sf * scale, ss * scale, sr * scale
        sm = 1.0 - sf - ss - sr
        shares = [sf, sm, ss, sr]
        mn = [cfg["fast"]["mean"], cfg["mid"]["mean"], cfg["slow"]["mean"], cfg["recon"]["mean"]]
        sdv = [cfg["fast"]["sd"], cfg["mid"]["sd"], cfg["slow"]["sd"], cfg["recon"]["sd"]]
    else:
        sf = np.clip(r.normal(cfg["fast"]["share_mean"], cfg["fast"]["share_sd"], NS), 0.10, 0.65)
        sr = np.clip(r.normal(cfg["recon"]["share_mean"], cfg["recon"]["share_sd"], NS), 0.0, 0.20)
        tot = sf + sr
        scale = np.where(tot > 0.95, 0.95 / tot, 1.0)
        sf, sr = sf * scale, sr * scale
        ss = 1.0 - sf - sr
        shares = [sf, ss, sr]
        mn = [cfg["fast"]["mean"], cfg["slow"]["mean"], cfg["recon"]["mean"]]
        sdv = [cfg["fast"]["sd"], cfg["slow"]["sd"], cfg["recon"]["sd"]]
    hol = (r.random(NS) < P_HOLIDAY_DELAY) * np.clip(
        r.normal(HOLIDAY_DELAY_INFLATION_MEAN, HOLIDAY_DELAY_INFLATION_SD, NS), 0.0, 0.40)
    means = [m * np.exp(r.normal(-0.5 * ms ** 2, ms, NS)) * (1.0 + hol) for m in mn]
    sds = [s * mm / m for s, m, mm in zip(sdv, mn, means)]
    S = survival(shares, means, sds)
    mean_delay = sum(sh * m for sh, m in zip(shares, means))

    # onsets uniform over the seven cohort days; a case with onset on day j (0 = first day of
    # the cohort week) has (6 - j) days to the cohort week end
    u0 = np.zeros(NS)
    late = [np.zeros(NS) for _ in range(4)]
    still = [np.zeros(NS) for _ in range(4)]
    for j in range(7):
        base = 6 - j
        s0 = S_at(S, base)
        u0 += s0 / 7.0
        prev = s0
        for k in range(1, 5):
            sk = S_at(S, base + 7 * k)
            late[k - 1] += (prev - sk) / 7.0
            still[k - 1] += sk / 7.0
            prev = sk
    return dict(u0=u0, late=late, still=still, mean_delay=mean_delay, holiday=hol)

co = {"cases": cohort(LR["CASES"], "cases"), "deaths": cohort(LR["DEATHS"], "deaths")}

resid = {}
for m in ("cases", "deaths"):
    c = co[m]
    r1 = np.abs(c["u0"] - (sum(c["late"]) + c["still"][3])).max()
    r2 = max(np.abs(c["still"][k] - (c["u0"] - sum(c["late"][:k + 1]))).max() for k in range(4))
    resid[m] = [float(r1), float(r2)]

lr_rows = []
for m in ("cases", "deaths"):
    c = co[m]
    q0 = np.percentile(c["u0"], QP)
    lr_rows.append((m, "unreported_this_week", 0, CWE, q0))
    for k in range(4):
        lr_rows.append((m, "late_report_fraction", k + 1, HZ[k], np.percentile(c["late"][k], QP)))
    prev = q0
    for k in range(4):
        qk = np.percentile(c["still"][k], QP)
        qk = np.minimum(qk, prev)
        qk = np.minimum(qk, q0)
        prev = qk
        lr_rows.append((m, "still_unreported_fraction", k + 1, HZ[k], qk))

order = {"unreported_this_week": 0, "late_report_fraction": 1, "still_unreported_fraction": 2}
lr_rows.sort(key=lambda r: (0 if r[0] == "cases" else 1, order[r[1]], r[2]))

if WRITE:
    path = os.path.join(ROOT, "forecasts/all/future_underreporting", FORECAST_DATE + "_full.csv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        wtr = csv.writer(f)
        wtr.writerow(["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
                      "quantity", "horizon", "horizon_week_ending"] + QL)
        for m, qty, k, hw, q in lr_rows:
            q = np.clip(np.maximum.accumulate(q), 0.0, 1.0)
            wtr.writerow([FORECAST_DATE, ANCHOR_DATE, CWE, "DRC", m, qty,
                          ("0" if k == 0 else "+%d" % k), hw] + ["%.3f" % v for v in q])

# =====================================================================================
#  diagnostics + the Step-4 bridge
# =====================================================================================
med = {m: {"u0": float(np.median(co[m]["u0"])),
           "late": [float(np.median(co[m]["late"][k])) for k in range(4)],
           "still": [float(np.median(co[m]["still"][k])) for k in range(4)],
           "mean_delay": float(np.median(co[m]["mean_delay"]))} for m in ("cases", "deaths")}
bridge = {m: [round(rr[m][9] * (1 - med[m]["still"][k]), 3) for k in range(4)]
          for m in ("cases", "deaths")}

diag = dict(
    seed=SEED, n_draws=N, n_scenarios=NS, variant=VARIANT,
    params_underreporting={k: (list(v) if isinstance(v, tuple) else v) for k, v in U.items()},
    params_late=LR,
    holiday_delay=dict(p=P_HOLIDAY_DELAY, mean=HOLIDAY_DELAY_INFLATION_MEAN,
                       sd=HOLIDAY_DELAY_INFLATION_SD,
                       p_holiday_in_numbers_model=0.55),
    community_split_anchor_week=dict(daily=COMM_SPLITS, share=COMM_SHARE_OBS),
    community_split_cohort_week=dict(daily=COHORT_SPLITS, facility_share=COHORT_FACILITY_SHARE),
    anchor=dict(date=ANCHOR_DATE, cases=A_C, deaths=A_D, current_week_ending=CWE),
    cfr_reported_grid=dict(lags=lags, values=[round(v, 4) for v in cfr_grid],
                           median=round(float(np.median(cfr_grid)), 4)),
    crude_cfr=round(A_D / A_C, 4),
    posterior=dict(ess=float(ess),
                   ff_median=float(wq(ff, w, [50])[0]), qc_median=float(wq(qc, w, [50])[0]),
                   qf_median=float(wq(qf, w, [50])[0]),
                   cfr_true_median=float(wq(cfr_true, w, [50])[0]),
                   comm_share_model_median=float(wq(comm_share_model, w, [50])[0]),
                   r_C_median=float(rr["cases"][9]), r_D_median=float(rr["deaths"][9]),
                   ratio_rD_over_rC=float(rr["deaths"][9] / rr["cases"][9]),
                   cfr_rep_over_cfr_true=float(np.median(cfr_grid) / wq(cfr_true, w, [50])[0])),
    implied=dict(true_cases=round(A_C / rr["cases"][9]), true_deaths=round(A_D / rr["deaths"][9]),
                 implied_true_cfr=round((A_D / rr["deaths"][9]) / (A_C / rr["cases"][9]), 4)),
    reporting_rate_quantiles={m: [round(v, 4) for v in rr[m]] for m in ("cases", "deaths")},
    late_medians=med, path_identity_residuals=resid,
    median_identity_gap={m: round(med[m]["u0"] - (sum(med[m]["late"]) + med[m]["still"][3]), 4)
                         for m in ("cases", "deaths")},
    cohort_true_reported_by_k=bridge,
)
recv = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_recovered_cases"])
        for r in rows if r["national_cumulative_recovered_cases"]}
R_A = recv[max(d for d in recv if d <= anch)]
diag["resolved_cfr"] = round(A_D / (A_D + R_A), 4)
diag["recovered_at_anchor"] = R_A
# steady-state cross-check against 3.1
diag["implied_true_weekly"] = dict(
    cases=round(SIM["weekly_equiv_cases"][1] / rr["cases"][9]),
    deaths=round(SIM["weekly_equiv_deaths"][1] / rr["deaths"][9]))
if WRITE:
    json.dump(diag, open(os.path.join(CODE, TAG + "_underreporting.json"), "w"), indent=1)

print("variant=%s" % (VARIANT or "base"))
print("anchor-week community share of confirmed deaths: %d/%d = %.4f  (cohort-week facility "
      "share %d/%d = %.4f)"
      % (sum(a for a, _ in COMM_SPLITS), sum(b for _, b in COMM_SPLITS), COMM_SHARE_OBS,
         sum(b - a for a, b in COHORT_SPLITS), sum(b for _, b in COHORT_SPLITS),
         COHORT_FACILITY_SHARE))
print("recovered at anchor %d -> resolved-case CFR %.4f" % (R_A, diag["resolved_cfr"]))
print("ESS %.0f of %d" % (ess, N))
print("crude CFR %.4f ; eventual reported CFR grid %.4f..%.4f (median %.4f)"
      % (A_D / A_C, min(cfr_grid), max(cfr_grid), float(np.median(cfr_grid))))
print("posterior medians: f_f %.3f  q_c %.3f  q_f %.3f  CFR_true %.3f  community share %.3f"
      % (diag["posterior"]["ff_median"], diag["posterior"]["qc_median"],
         diag["posterior"]["qf_median"], diag["posterior"]["cfr_true_median"],
         diag["posterior"]["comm_share_model_median"]))
print("reporting_rate cases  ", [round(v, 3) for v in rr["cases"]])
print("reporting_rate deaths ", [round(v, 3) for v in rr["deaths"]])
print("r_D/r_C %.4f  vs CFR_rep/CFR_true %.4f"
      % (diag["posterior"]["ratio_rD_over_rC"], diag["posterior"]["cfr_rep_over_cfr_true"]))
print("implied true cases %d, true deaths %d, implied true CFR %.4f"
      % (diag["implied"]["true_cases"], diag["implied"]["true_deaths"],
         diag["implied"]["implied_true_cfr"]))
print("implied TRUE weekly flow at +2:", diag["implied_true_weekly"])
print("\nlate reporting medians (mean delay cases %.2f d, deaths %.2f d)"
      % (med["cases"]["mean_delay"], med["deaths"]["mean_delay"]))
for m in ("cases", "deaths"):
    print("  %-7s u0 %.3f  late %s  still %s" % (m, med[m]["u0"],
          [round(x, 3) for x in med[m]["late"]], [round(x, 3) for x in med[m]["still"]]))
print("  path identity residuals", resid, " median identity gap", diag["median_identity_gap"])
print("  implied share of the cohort's TRUE cases/deaths reported by +k:", bridge)
