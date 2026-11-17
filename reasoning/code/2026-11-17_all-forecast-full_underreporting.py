#!/usr/bin/env python3
"""
2026-11-17 combined forecast — Deliverables 3.4 (present-state underreporting nowcast)
and 3.5 (recent-week late reporting).

3.4 and 3.5 PARTITION the missing reports: 3.4 is the share of true cases/deaths up to the
anchor that is NEVER reported as confirmed; 3.5 is the recoverable delay among the reports
that do arrive, for the cohort week ending `current_week_ending`.

Run with /usr/local/bin/python3.13 (numpy).

Outputs
  forecasts/all/underreporting/2026-11-17_full.csv          (6 rows)
  forecasts/all/future_underreporting/2026-11-17_full.csv   (18 rows)
  reasoning/code/2026-11-17_all-forecast-full_underreporting.json
"""
import csv, json, math, os, datetime as dt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "reasoning", "code")
FRAME = json.load(open(os.path.join(CODE, "2026-11-17_all-forecast-full_frame.json")))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")

SEED = 20261117
N = 600_000
rng = np.random.default_rng(SEED)

FDATE = FRAME["forecast_date"]
ANCHOR = FRAME["anchor_date"]
CWE = FRAME["current_week_ending"]
HOR = FRAME["horizons"]
A_CASES, A_DEATHS = FRAME["anchor_cases"], FRAME["anchor_deaths"]

QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10",
      "median","hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = np.array([5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95], dtype=float)

# =============================================================================
# 3.4 — JUDGMENT CALLS
# =============================================================================
# Deaths: r_D = f_f*q_f + (1-f_f)*q_c
FF_MEAN, FF_SD, FF_LO, FF_HI = 0.185, 0.045, 0.08, 0.34   # TRUE share of deaths in care
QF_MEAN, QF_SD = 0.930, 0.040                             # a death in care is confirmed
QC_MEAN, QC_SD, QC_LO, QC_HI = 0.390, 0.150, 0.10, 0.90   # a community death is confirmed

# Observed community share of REPORTED confirmed deaths, week to the anchor (INSP daily
# split, SitReps N°178-184: community 22+19+30+28+19+14+14 = 146 of 245 = 0.596)
COMM_SHARE_OBS, COMM_SHARE_SD = 0.596, 0.060

# Cases: r_C = r_D * CFR_true / CFR_reported
CFR_TRUE_MEAN, CFR_TRUE_SD, CFR_TRUE_LO, CFR_TRUE_HI = 0.395, 0.072, 0.25, 0.58
CFR_LAG_GRID = list(range(8, 17))                         # days, uniform

# Direct external statements about the case reporting rate (likelihoods on r_C)
STMT_MEAN, STMT_SD = 0.333, 0.075        # Africa CDC "30-40% detected"; AP "about a third"
BOX1, BOX1_SOFT, BOX1_W = (0.25, 0.50), 0.055, 0.60       # WHO "2-4x"; "3-4x"
BOX2, BOX2_SOFT, BOX2_W = (0.325, 0.677), 0.070, 0.45     # epiforecasts 90% CrI 1.478-3.074x
                                                          # downweighted: prior-dominated
# =============================================================================
# 3.5 — JUDGMENT CALLS (delay mixtures, onset/death date -> appearance as confirmed)
# =============================================================================
C_FAST_SHARE, C_FAST_SD = 0.22, 0.06      # already a listed contact (Africa CDC: 80% of new
C_FAST_MEAN, C_FAST_SDD = 4.5, 2.5        #   cases detected OUTSIDE surveillance)
C_MID_MEAN,  C_MID_SDD = 8.2, 4.0         # alert -> investigation -> sampling -> laboratory
C_SLOW_SHARE, C_SLOW_SD = 0.25, 0.07
C_SLOW_MEAN, C_SLOW_SDD = 15.0, 8.0       # found at/after death, or retrospectively
C_REC_SHARE, C_REC_SD = 0.05, 0.025
C_REC_MEAN, C_REC_SDD = 26.0, 14.0        # added only at a later data reconciliation

D_FAST_SHARE, D_FAST_SD = 0.37, 0.08      # already confirmed, or died in a treatment centre
D_FAST_MEAN, D_FAST_SDD = 1.5, 1.0        #   (99 of 245 reported deaths, 40.4%, in CTEs)
D_SLOW_MEAN, D_SLOW_SDD = 5.5, 3.5        # community death needing a post-mortem swab
D_REC_SHARE, D_REC_SD = 0.07, 0.03
D_REC_MEAN, D_REC_SDD = 26.0, 14.0

COMPONENT_MEAN_LOGSD = 0.22               # lognormal multiplier on every component mean

# =============================================================================
def trunc_normal(mean, sd, lo, hi, n):
    x = rng.normal(mean, sd, n)
    bad = (x < lo) | (x > hi)
    tries = 0
    while bad.any() and tries < 40:
        x[bad] = rng.normal(mean, sd, int(bad.sum()))
        bad = (x < lo) | (x > hi)
        tries += 1
    return np.clip(x, lo, hi)

def wquantiles(x, w, ps):
    o = np.argsort(x)
    xs, ws = x[o], w[o]
    c = np.cumsum(ws)
    c = c / c[-1]
    return np.interp(np.array(ps) / 100.0, c, xs)

# ---------------------------------------------------------------- 3.4 draws
ff = trunc_normal(FF_MEAN, FF_SD, FF_LO, FF_HI, N)
qf = np.clip(rng.normal(QF_MEAN, QF_SD, N), 0.55, 0.995)
qc = trunc_normal(QC_MEAN, QC_SD, QC_LO, QC_HI, N)
r_D = ff * qf + (1 - ff) * qc

model_comm_share = (1 - ff) * qc / r_D

# CFR_reported: deaths(anchor) / cases(anchor - L)
cases_by_date = {}
with open(SERIES) as f:
    for r in csv.DictReader(f):
        if r["national_cumulative_confirmed_cases"]:
            cases_by_date[dt.date.fromisoformat(r["date"])] = int(r["national_cumulative_confirmed_cases"])
anchor_d = dt.date.fromisoformat(ANCHOR)
cfr_grid = []
for L in CFR_LAG_GRID:
    d = anchor_d - dt.timedelta(days=L)
    while d not in cases_by_date:
        d -= dt.timedelta(days=1)
    cfr_grid.append(A_DEATHS / cases_by_date[d])
cfr_rep = rng.choice(np.array(cfr_grid), N)

cfr_true = trunc_normal(CFR_TRUE_MEAN, CFR_TRUE_SD, CFR_TRUE_LO, CFR_TRUE_HI, N)
r_C = np.clip(r_D * cfr_true / cfr_rep, 0.02, 1.0)

# likelihood weights (one JOINT weight — both metrics read off the same posterior)
w_comm = np.exp(-0.5 * ((model_comm_share - COMM_SHARE_OBS) / COMM_SHARE_SD) ** 2)
w_stmt = np.exp(-0.5 * ((r_C - STMT_MEAN) / STMT_SD) ** 2)

def soft_box(x, lo, hi, soft, weight):
    d = np.maximum(np.maximum(lo - x, x - hi), 0.0)
    return np.exp(-weight * 0.5 * (d / soft) ** 2)

w_box1 = soft_box(r_C, BOX1[0], BOX1[1], BOX1_SOFT, BOX1_W)
w_box2 = soft_box(r_C, BOX2[0], BOX2[1], BOX2_SOFT, BOX2_W)
W = w_comm * w_stmt * w_box1 * w_box2
W = W / W.sum()

q_rC = wquantiles(r_C, W, QP)
q_rD = wquantiles(r_D, W, QP)

def rows_for(qr):
    rep = [round(float(v), 3) for v in qr]
    und = [round(1.0 - float(v), 3) for v in qr[::-1]]       # bounds swap sides
    fac = [round(1.0 / float(v), 2) for v in qr[::-1]]
    return rep, und, fac

rep_C, und_C, fac_C = rows_for(q_rC)
rep_D, und_D, fac_D = rows_for(q_rD)

UPATH = os.path.join(ROOT, "forecasts", "all", "underreporting")
os.makedirs(UPATH, exist_ok=True)
HEAD_U = "forecast_date,anchor_date,country,metric,quantity," + ",".join(QL)
with open(os.path.join(UPATH, f"{FDATE}_full.csv"), "w", newline="") as f:
    f.write(HEAD_U + "\n")
    for metric, (rep, und, fac) in (("cases", (rep_C, und_C, fac_C)),
                                    ("deaths", (rep_D, und_D, fac_D))):
        for qty, vals, fmt in (("reporting_rate", rep, "{:.3f}"),
                               ("underreporting_rate", und, "{:.3f}"),
                               ("underreporting_factor", fac, "{:.2f}")):
            f.write(",".join([FDATE, ANCHOR, "DRC", metric, qty]
                             + [fmt.format(v) for v in vals]) + "\n")

# =============================================================================
# 3.5 — late reporting for the cohort week ending current_week_ending
# =============================================================================
NS = 300_000
def lognorm_mult(n):
    return np.exp(rng.normal(0.0, COMPONENT_MEAN_LOGSD, n))

def gamma_cdf_mix(shares, means, sds, t):
    """CDF of a mixture of gamma delays at time t (days), vectorised over scenarios."""
    out = np.zeros_like(means[0], dtype=float)
    tot = np.zeros_like(means[0], dtype=float)
    for s, m, sd in zip(shares, means, sds):
        k = (m / sd) ** 2
        th = sd ** 2 / m
        out = out + s * gamma_cdf(t, k, th)
        tot = tot + s
    return out / tot

def gamma_cdf(t, k, th):
    """Regularised lower incomplete gamma P(k, t/th), series/continued-fraction."""
    x = np.maximum(t, 0.0) / th
    res = np.zeros_like(x, dtype=float)
    small = x < (k + 1.0)
    # series expansion
    if small.any():
        ks, xs = k[small], x[small]
        term = np.ones_like(xs) / ks
        s = term.copy()
        n = ks.copy()
        for _ in range(300):
            n = n + 1.0
            term = term * xs / n
            s = s + term
            if np.max(np.abs(term) / np.maximum(np.abs(s), 1e-300)) < 1e-12:
                break
        res[small] = s * np.exp(-xs + ks * np.log(np.maximum(xs, 1e-300))
                                - _lgamma(ks))
    big = ~small
    if big.any():
        kb, xb = k[big], x[big]
        tiny = 1e-300
        b = xb + 1.0 - kb
        c = 1.0 / tiny
        d = 1.0 / b
        h = d.copy()
        for i in range(1, 400):
            an = -i * (i - kb)
            b = b + 2.0
            d = an * d + b
            d = np.where(np.abs(d) < tiny, tiny, d)
            c = b + an / c
            c = np.where(np.abs(c) < tiny, tiny, c)
            d = 1.0 / d
            dl = d * c
            h = h * dl
            if np.max(np.abs(dl - 1.0)) < 1e-12:
                break
        q = np.exp(-xb + kb * np.log(np.maximum(xb, 1e-300)) - _lgamma(kb)) * h
        res[big] = 1.0 - q
    return np.clip(res, 0.0, 1.0)

_LG = np.vectorize(math.lgamma)
def _lgamma(a):
    return _LG(a)

def delay_scenarios(kind, n):
    if kind == "cases":
        fast = np.clip(rng.normal(C_FAST_SHARE, C_FAST_SD, n), 0.05, 0.50)
        slow = np.clip(rng.normal(C_SLOW_SHARE, C_SLOW_SD, n), 0.08, 0.45)
        rec = np.clip(rng.normal(C_REC_SHARE, C_REC_SD, n), 0.0, 0.15)
        mid = np.clip(1.0 - fast - slow - rec, 0.05, 0.90)
        shares = [fast, mid, slow, rec]
        means = [C_FAST_MEAN * lognorm_mult(n), C_MID_MEAN * lognorm_mult(n),
                 C_SLOW_MEAN * lognorm_mult(n), C_REC_MEAN * lognorm_mult(n)]
        sds = [np.full(n, C_FAST_SDD), np.full(n, C_MID_SDD),
               np.full(n, C_SLOW_SDD), np.full(n, C_REC_SDD)]
    else:
        fast = np.clip(rng.normal(D_FAST_SHARE, D_FAST_SD, n), 0.10, 0.65)
        rec = np.clip(rng.normal(D_REC_SHARE, D_REC_SD, n), 0.0, 0.18)
        slow = np.clip(1.0 - fast - rec, 0.10, 0.90)
        shares = [fast, slow, rec]
        means = [D_FAST_MEAN * lognorm_mult(n), D_SLOW_MEAN * lognorm_mult(n),
                 D_REC_MEAN * lognorm_mult(n)]
        sds = [np.full(n, D_FAST_SDD), np.full(n, D_SLOW_SDD), np.full(n, D_REC_SDD)]
    tot = sum(shares)
    shares = [s / tot for s in shares]
    mean_delay = sum(s * m for s, m in zip(shares, means))
    return shares, means, sds, mean_delay

def cohort_curve(kind, n):
    """Fraction of the (eventually reported) cohort reported by each week boundary.
    Onset/death days are the 7 days of the cohort week, assumed uniform; the time from
    onset day j (0..6) to the cohort week end is (6 - j) days."""
    shares, means, sds, mean_delay = delay_scenarios(kind, n)
    boundaries = [0, 7, 14, 21, 28]        # days after the cohort week end
    F = []
    for b in boundaries:
        acc = np.zeros(n)
        for j in range(7):
            t = np.full(n, float(b + (6 - j)))
            acc += gamma_cdf_mix(shares, means, sds, t)
        F.append(acc / 7.0)
    return F, mean_delay

OUT35 = {}
for kind in ("cases", "deaths"):
    F, mean_delay = cohort_curve(kind, NS)
    unrep0 = 1.0 - F[0]
    late = [F[k + 1] - F[k] for k in range(4)]
    still = [1.0 - F[k + 1] for k in range(4)]
    # identities hold exactly on every scenario:
    resid = np.max(np.abs(unrep0 - (sum(late) + still[3])))
    OUT35[kind] = dict(unrep0=unrep0, late=late, still=still,
                       mean_delay=mean_delay, max_resid=float(resid))

FPATH = os.path.join(ROOT, "forecasts", "all", "future_underreporting")
os.makedirs(FPATH, exist_ok=True)
HEAD_F = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending," + ",".join(QL))

def q3(x):
    q = np.percentile(x, QP)
    q = np.maximum.accumulate(q)
    return [round(float(min(max(v, 0.0), 1.0)), 3) for v in q]

late_json, still_json = {}, {}
with open(os.path.join(FPATH, f"{FDATE}_full.csv"), "w", newline="") as f:
    f.write(HEAD_F + "\n")
    for metric in ("cases", "deaths"):
        o = OUT35[metric]
        q = q3(o["unrep0"])
        f.write(",".join([FDATE, ANCHOR, CWE, "DRC", metric, "unreported_this_week", "0", CWE]
                         + [f"{v:.3f}" for v in q]) + "\n")
        for k in range(4):
            q = q3(o["late"][k])
            late_json[f"{metric}+{k+1}"] = q
            f.write(",".join([FDATE, ANCHOR, CWE, "DRC", metric, "late_report_fraction",
                              HOR[k]["horizon"], HOR[k]["horizon_date"]]
                             + [f"{v:.3f}" for v in q]) + "\n")
        prev = None
        cap = q3(o["unrep0"])
        for k in range(4):
            q = q3(o["still"][k])
            q = [min(a, b) for a, b in zip(q, cap)]          # <= unreported_this_week
            if prev is not None:
                q = [min(a, b) for a, b in zip(q, prev)]      # non-increasing in k
            prev = q
            still_json[f"{metric}+{k+1}"] = q
            f.write(",".join([FDATE, ANCHOR, CWE, "DRC", metric, "still_unreported_fraction",
                              HOR[k]["horizon"], HOR[k]["horizon_date"]]
                             + [f"{v:.3f}" for v in q]) + "\n")

# ---------------------------------------------------------------- diagnostics
diag = dict(
    seed=SEED,
    underreporting=dict(
        cfr_reported_grid=[round(x, 4) for x in cfr_grid],
        cfr_reported_median=round(float(np.median(cfr_rep)), 4),
        posterior_medians=dict(
            f_f=round(float(wquantiles(ff, W, [50])[0]), 4),
            q_f=round(float(wquantiles(qf, W, [50])[0]), 4),
            q_c=round(float(wquantiles(qc, W, [50])[0]), 4),
            cfr_true=round(float(wquantiles(cfr_true, W, [50])[0]), 4),
            model_comm_share=round(float(wquantiles(model_comm_share, W, [50])[0]), 4),
            r_C=round(float(q_rC[9]), 4), r_D=round(float(q_rD[9]), 4)),
        implied_true_cases=int(round(A_CASES / float(q_rC[9]))),
        implied_true_deaths=int(round(A_DEATHS / float(q_rD[9]))),
        implied_true_cfr=round((A_DEATHS / float(q_rD[9])) / (A_CASES / float(q_rC[9])), 4),
        reporting_rate_cases=[round(float(v), 3) for v in q_rC],
        reporting_rate_deaths=[round(float(v), 3) for v in q_rD],
        params=dict(FF_MEAN=FF_MEAN, QF_MEAN=QF_MEAN, QC_MEAN=QC_MEAN,
                    COMM_SHARE_OBS=COMM_SHARE_OBS, CFR_TRUE_MEAN=CFR_TRUE_MEAN,
                    STMT_MEAN=STMT_MEAN, BOX1=BOX1, BOX2=BOX2, BOX2_W=BOX2_W)),
    late_reporting=dict(
        cohort_week=[str(dt.date.fromisoformat(CWE) - dt.timedelta(days=6)), CWE],
        mean_delay_days={k: round(float(np.median(OUT35[k]["mean_delay"])), 3)
                         for k in OUT35},
        max_scenario_residual={k: OUT35[k]["max_resid"] for k in OUT35},
        median_unreported_this_week={k: round(float(np.median(OUT35[k]["unrep0"])), 4)
                                     for k in OUT35},
        median_late={k: [round(float(np.median(OUT35[k]["late"][i])), 4) for i in range(4)]
                     for k in OUT35},
        median_still={k: [round(float(np.median(OUT35[k]["still"][i])), 4) for i in range(4)]
                      for k in OUT35},
        params=dict(C_FAST_SHARE=C_FAST_SHARE, C_MID_MEAN=C_MID_MEAN, C_SLOW_SHARE=C_SLOW_SHARE,
                    C_REC_SHARE=C_REC_SHARE, D_FAST_SHARE=D_FAST_SHARE, D_SLOW_MEAN=D_SLOW_MEAN,
                    D_REC_SHARE=D_REC_SHARE)),
)
with open(os.path.join(CODE, "2026-11-17_all-forecast-full_underreporting.json"), "w") as f:
    json.dump(diag, f, indent=1)

print("CFR_reported grid", [round(x,4) for x in cfr_grid])
print("posterior medians", diag["underreporting"]["posterior_medians"])
print("reporting_rate cases ", diag["underreporting"]["reporting_rate_cases"])
print("reporting_rate deaths", diag["underreporting"]["reporting_rate_deaths"])
print("implied true cases", diag["underreporting"]["implied_true_cases"],
      " deaths", diag["underreporting"]["implied_true_deaths"],
      " true CFR", diag["underreporting"]["implied_true_cfr"])
print()
print("mean delay (d)", diag["late_reporting"]["mean_delay_days"])
print("unreported_this_week", diag["late_reporting"]["median_unreported_this_week"])
print("late", diag["late_reporting"]["median_late"])
print("still", diag["late_reporting"]["median_still"])
print("max scenario residual", diag["late_reporting"]["max_scenario_residual"])
