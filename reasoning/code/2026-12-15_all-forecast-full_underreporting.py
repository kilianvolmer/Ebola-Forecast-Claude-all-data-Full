#!/usr/bin/env python3
"""
2026-12-15 combined forecast — Deliverables 3.4 (underreporting nowcast) and
3.5 (late reporting / recent-week backfill).

3.4 : ONE reporting-rate distribution per metric, reported as three monotone transforms.
3.5 : a delay mixture for the cohort week 2026-12-07 .. 2026-12-13, with the identities
      holding exactly on every scenario and the quantiles taken of the scenarios.

Run with /usr/local/bin/python3.13 (numpy).
Outputs forecasts/all/underreporting/2026-12-15_full.csv
        forecasts/all/future_underreporting/2026-12-15_full.csv
        reasoning/code/2026-12-15_all-forecast-full_underreporting.json
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-15_all-forecast-full"
FRAME = json.load(open(os.path.join(CODE, TAG + "_frame.json")))

FORECAST_DATE = FRAME["forecast_date"]
ANCHOR_DATE   = FRAME["anchor_date"]
CWE           = FRAME["current_week_ending"]              # 2026-12-13 (one day AFTER the
                                                          #   anchor 2026-12-12: see section 8)
HZ            = FRAME["horizon_dates"]
A_C, A_D      = FRAME["anchor_cases"], FRAME["anchor_deaths"]

SEED = 20261215
N    = 400_000

QP = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]

rng = np.random.default_rng(SEED)

# =====================================================================================
#  3.4  Underreporting nowcast at the anchor
# =====================================================================================
U = dict(
    # deaths: community-death arithmetic
    FF_MEAN=0.200, FF_SD=0.045, FF_LO=0.08, FF_HI=0.36,     # true share of deaths occurring in care,
                                                            #   HELD.  The REPORTED facility share rose
                                                            #   again (109 of the 266 confirmed deaths of
                                                            #   6-12 Dec, 41.0%, against 36.8%), but the
                                                            #   week's operational evidence says that rise
                                                            #   is community deaths being MISSED, not a
                                                            #   change in where people die (see QC below)
    QF_MEAN=0.930, QF_SD=0.040,                              # P(a death in care is confirmed)
    QC_MEAN=0.375, QC_SD=0.150, QC_LO=0.10, QC_HI=0.90,      # P(a community death is confirmed);
                                                            #   0.400 -> 0.375.  Safe and dignified burials
                                                            #   STOPPED in the cut-off Ituri health zones
                                                            #   (WHO, 2026-12-08); North Kivu postponed 76
                                                            #   then 78 death alerts to the following day on
                                                            #   10 and 12 Dec and failed to secure three
                                                            #   bodies at Musienene and Kalunguta on a body-
                                                            #   bag refusal; Ituri carried out 62 of 108
                                                            #   alerts (57.4%) on 10 Dec, 67 of 83 on 11 Dec
                                                            #   and 50 of 67 (74.6%) on 12 Dec with 8-16
                                                            #   sampling failures; Tshopo took 1 swab of 17
                                                            #   burial alerts on 11 Dec and 3 of 12 on
                                                            #   12 Dec with NO complete burial on either
                                                            #   day; Haut-Uele lost a body taken away before
                                                            #   the team arrived; five lifeless bodies were
                                                            #   intercepted at Ituri's points of control on
                                                            #   8 Dec with no swab taken
    COMM_SHARE_DATUM=0.590, COMM_SHARE_SD=0.052,             # observed community share of reported deaths:
                                                            #   157 of the 266 confirmed deaths of 6-12 Dec
                                                            #   (36/52, 15/32, 15/29, 35/50, 27/50, 15/30,
                                                            #   14/23) - SEVEN daily splits, the whole
                                                            #   anchor week.  sd widened 0.050 -> 0.052
                                                            #   because part of the fall from 0.632 is a
                                                            #   detection failure rather than a shift in
                                                            #   where deaths occur, which the mapping from
                                                            #   this datum to (f_f, q_c) cannot separate
    # Reuters satellite-cemetery excess-mortality read at Bunia (official Ebola toll 707 against
    # >1 000 excess deaths in early November) bounds the DEATH reporting rate away from the very
    # bottom of the range in the best-covered zone.  Applied as a soft one-sided floor, weighted
    # down because excess deaths include indirect mortality and Bunia is not the nation.
    BOX_RD=(0.36, 1.00), BOX_RD_SOFT=0.050, BOX_RD_W=0.35,
    # cases: CFR triangulation
    CFR_TRUE_MEAN=0.395, CFR_TRUE_SD=0.072, CFR_TRUE_LO=0.25, CFR_TRUE_HI=0.58,
    LAG_LO=8, LAG_HI=16,                                     # days, for the eventual reported CFR
    # direct statements about the case reporting rate
    STMT_A_MEAN=0.333, STMT_A_SD=0.080,                      # Africa CDC "30-40% detected"; AP "a third"
    BOX_B=(0.25, 0.50), BOX_B_SOFT=0.055, BOX_B_W=0.55,      # WHO "two to four times"
    BOX_C=(0.334, 0.698), BOX_C_SOFT=0.070, BOX_C_W=0.42,    # epiforecasts 90% CrI (12 021 confirmed
                                                             #   against 17 228-36 013 infections);
                                                             #   weight CUT 0.50 -> 0.42 because the page
                                                             #   has still not been refreshed and its data
                                                             #   now stop 18 days before the anchor
    BOX_D=(0.45, 0.48), BOX_D_SOFT=0.065, BOX_D_W=0.22,      # Imperial College/INRB via the WHO Member
                                                             #   State deck of 2026-11-11, data to
                                                             #   2026-11-08: 46% (45-48%) of INFECTIONS
                                                             #   detected; weight cut 0.28 -> 0.22, the
                                                             #   read being five weeks old at this anchor
)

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

# eventual reported CFR among reported cases: deaths(anchor) / cases(anchor - L)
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

logw  = -0.5 * ((comm_share_model - U["COMM_SHARE_DATUM"]) / U["COMM_SHARE_SD"]) ** 2
logw += -0.5 * ((r_C - U["STMT_A_MEAN"]) / U["STMT_A_SD"]) ** 2
logw += U["BOX_B_W"] * np.log(np.maximum(soft_box(r_C, *U["BOX_B"], U["BOX_B_SOFT"]), 1e-300))
logw += U["BOX_C_W"] * np.log(np.maximum(soft_box(r_C, *U["BOX_C"], U["BOX_C_SOFT"]), 1e-300))
logw += U["BOX_D_W"] * np.log(np.maximum(soft_box(r_C, *U["BOX_D"], U["BOX_D_SOFT"]), 1e-300))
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
    under_rows.append((metric, "reporting_rate", ["%.3f" % v for v in q]))
    # bounds swap sides: underreporting_rate[i] = 1 - reporting_rate[18-i]
    under_rows.append((metric, "underreporting_rate", ["%.3f" % (1.0 - q[18 - i]) for i in range(19)]))
    under_rows.append((metric, "underreporting_factor", ["%.2f" % (1.0 / q[18 - i]) for i in range(19)]))

path = os.path.join(ROOT, "forecasts/all/underreporting", FORECAST_DATE + "_full.csv")
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w", newline="") as f:
    wtr = csv.writer(f)
    wtr.writerow(["forecast_date","anchor_date","country","metric","quantity"] + QL)
    for metric, qty, vals in under_rows:
        wtr.writerow([FORECAST_DATE, ANCHOR_DATE, "DRC", metric, qty] + vals)

# =====================================================================================
#  3.5  Late reporting for the cohort week ending current_week_ending
# =====================================================================================
LR = dict(
    CASES=dict(
        # fast share 0.19 -> 0.175: WHO reports MORE THAN 1 000 contacts lost to follow-up in
        # the cut-off Ituri health zones (2026-12-08), Africa CDC puts more than 80% of new
        # cases as arising outside known contact lists, and the two provinces that now generate
        # ~96% of confirmations run the weakest follow-up (North Kivu 76.5-78.8%).  Against
        # that, the national contact denominator recovered from 28 319 to 31 353 and the
        # national follow-up rate to 82.0% on 2026-12-12, which is why the cut is small.
        fast=dict(share_mean=0.175, share_sd=0.06, mean=4.5, sd=2.5),
        # slow share 0.25 -> 0.27: the post-mortem-versus-living positivity gap persists and
        # WIDENED at the end of the cohort week - North Kivu 23.1% on 52 post-mortem swabs
        # against 6.7% on 194 new samples from the living on 12 Dec, 15.6% vs 9.5% on 11 Dec
        # and 36.8% vs 11% on 9 Dec - the signature of cases first found at or after death.
        slow=dict(share_mean=0.27, share_sd=0.07, mean=15.0, sd=8.0),
        recon=dict(share_mean=0.05, share_sd=0.025, mean=26.0, sd=14.0),
        # mid mean 8.2 -> 8.5 d: the laboratory leg is sound where the cases are (North Kivu
        # analysed 290 of 290, 299 of 301 and 300 of 306 samples on 8, 9 and 12 Dec; Ituri
        # tested all 206 and all 259 received on 10 and 11 Dec) but is blocked in the
        # periphery and in the cut-off zones - Tshopo collected 46 samples over 7-11 Dec for
        # ONE analysed with a valid result, Bas-Uele carried 36 samples in transit between the
        # health-zone offices and the laboratory with none analysed on 11 Dec, and the
        # laboratory serving the seven cut-off Ituri zones received no samples at all.
        mid=dict(mean=8.5, sd=4.0),
        # 0.27 -> 0.30: the dispersion of province-level delay is larger with seven health
        # zones cut off, Haut-Uele's point-of-entry reporting at 29.4% and only 23 of Ituri's
        # 36 health zones reporting to the surveillance pillar on 2026-12-12.
        MEAN_LOG_SD=0.30),
    DEATHS=dict(
        # fast share 0.36 -> 0.38: deaths inside treatment centres were 109 of the 266
        # confirmed deaths of 6-12 December (41.0%), seven daily splits covering the whole
        # anchor week, against 92 of 250 (36.8%) last round.  The move is deliberately smaller
        # than the datum implies because part of the rise is community deaths going
        # unascertained (3.4), which is a never-reported effect rather than a speed effect.
        fast=dict(share_mean=0.38, share_sd=0.08, mean=1.5, sd=1.0),
        recon=dict(share_mean=0.06, share_sd=0.03, mean=26.0, sd=14.0),
        # slow mean 5.5 -> 5.9 d: the burial queue lengthened.  North Kivu postponed 76 then 78
        # death alerts to the following day on 10 and 12 December and carried 76 alerts over
        # into 12 December; Ituri carried 23 alerts over into 11 December and postponed eight
        # into 13 December; Tshopo achieved no complete burial on either 11 or 12 December.
        slow=dict(mean=5.9, sd=3.5),
        MEAN_LOG_SD=0.30),
)
NS = 60_000                               # scenarios
GRID = np.arange(0.0, 120.0 + 1e-9, 0.25)

def gamma_pdf(x, mean, sd):
    a = (mean / sd) ** 2
    b = sd ** 2 / mean
    with np.errstate(divide="ignore", invalid="ignore"):
        lp = (a - 1) * np.log(np.maximum(x, 1e-12)) - x / b - math.lgamma(a) - a * math.log(b)
    return np.exp(lp)

def survival(shares, means, sds):
    """shares/means/sds: lists of (NS,) arrays. Returns S(t) on GRID as (NS, len(GRID))."""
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
    """linear interpolation of S at scalar day t, per scenario"""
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
    means = [m * np.exp(r.normal(-0.5 * ms ** 2, ms, NS)) for m in mn]
    sds   = [s * mm / m for s, m, mm in zip(sdv, mn, means)]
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
    return dict(u0=u0, late=late, still=still, mean_delay=mean_delay)

co = {"cases": cohort(LR["CASES"], "cases"), "deaths": cohort(LR["DEATHS"], "deaths")}

# path-wise identity check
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
        qk = np.minimum(qk, prev)                    # non-increasing in k at every level
        qk = np.minimum(qk, q0)
        prev = qk
        lr_rows.append((m, "still_unreported_fraction", k + 1, HZ[k], qk))

order = {"unreported_this_week": 0, "late_report_fraction": 1, "still_unreported_fraction": 2}
lr_rows.sort(key=lambda r: (0 if r[0] == "cases" else 1, order[r[1]], r[2]))

path = os.path.join(ROOT, "forecasts/all/future_underreporting", FORECAST_DATE + "_full.csv")
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w", newline="") as f:
    wtr = csv.writer(f)
    wtr.writerow(["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
                  "horizon","horizon_week_ending"] + QL)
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
    seed=SEED, n_draws=N, n_scenarios=NS, params_underreporting=U, params_late=LR,
    anchor=dict(date=ANCHOR_DATE, cases=A_C, deaths=A_D, current_week_ending=CWE),
    cfr_reported_grid=dict(lags=lags, values=[round(v, 4) for v in cfr_grid],
                           median=round(float(np.median(cfr_grid)), 4)),
    crude_cfr=round(A_D / A_C, 4),
    resolved_cfr=None,   # filled below from the recovered column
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
rec = {dt.date.fromisoformat(r["date"]): int(r["national_cumulative_recovered_cases"])
       for r in rows if r["national_cumulative_recovered_cases"]}
R_A = rec[max(d for d in rec if d <= anch)]
diag["resolved_cfr"] = round(A_D / (A_D + R_A), 4)
diag["recovered_at_anchor"] = R_A
json.dump(diag, open(os.path.join(CODE, TAG + "_underreporting.json"), "w"), indent=1)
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
print("\nlate reporting medians (mean delay cases %.2f d, deaths %.2f d)"
      % (med["cases"]["mean_delay"], med["deaths"]["mean_delay"]))
for m in ("cases", "deaths"):
    print("  %-7s u0 %.3f  late %s  still %s" % (m, med[m]["u0"],
          [round(x, 3) for x in med[m]["late"]], [round(x, 3) for x in med[m]["still"]]))
print("  path identity residuals", resid, " median identity gap", diag["median_identity_gap"])
print("  implied share of the cohort's TRUE cases/deaths reported by +k:", bridge)
