#!/usr/bin/env python3
"""
2026-12-22 combined forecast — Deliverables 3.4 (underreporting nowcast) and
3.5 (late reporting / recent-week backfill).

3.4 : ONE reporting-rate distribution per metric, reported as three monotone transforms.
3.5 : a delay mixture for the cohort week 2026-12-14 .. 2026-12-20, with the identities holding
      exactly on every scenario and the quantiles taken of the scenarios.

Run with /usr/local/bin/python3.13 (numpy).
Outputs forecasts/all/underreporting/2026-12-22_full.csv
        forecasts/all/future_underreporting/2026-12-22_full.csv
        reasoning/code/2026-12-22_all-forecast-full_underreporting.json
"""
import json, math, os, csv, datetime as dt
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-22_all-forecast-full"
FRAME = json.load(open(os.path.join(CODE, TAG + "_frame.json")))
EXT   = json.load(open(os.path.join(CODE, TAG + "_externals.json")))

FORECAST_DATE = FRAME["forecast_date"]
ANCHOR_DATE   = FRAME["anchor_date"]
CWE           = FRAME["current_week_ending"]   # 2026-12-20, two days AFTER the anchor
HZ            = FRAME["horizon_dates"]
A_C, A_D      = FRAME["anchor_cases"], FRAME["anchor_deaths"]

SEED = 20261222
N    = 400_000

QP = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]

rng = np.random.default_rng(SEED)

# =====================================================================================
#  3.4  Underreporting nowcast at the anchor 2026-12-18
# =====================================================================================
# The anchor week's SEVEN daily community/total confirmed-death splits, quoted by INSP and
# carried in data/context-summaries/context_summary.json (national community-death entry):
#   12-12 14/23, 12-13 29/36, 12-14 26/43, 12-15 19/32, 12-16 20/31, 12-17 14/26, 12-18 22/33
# -> 144 of 224 = 0.6429.  (INSP's own daily totals sum to 224 against the series' 225 over the
# same window: one death of 13 December.)
COMM_SPLITS = [(14, 23), (29, 36), (26, 43), (19, 32), (20, 31), (14, 26), (22, 33)]
COMM_SHARE_OBS = sum(a for a, _ in COMM_SPLITS) / sum(b for _, b in COMM_SPLITS)

U = dict(
    # ---- deaths: community-death arithmetic -------------------------------------
    # f_f, the TRUE share of deaths that occur in care, CUT 0.200 -> 0.185.  The observed
    # community share of REPORTED deaths rose 0.590 -> 0.643 in one week, and this round the
    # weight of the evidence says that is where people are dying, not an improvement in
    # community ascertainment: an IRC household survey of 334 Beni households (fieldwork
    # 18-26 November, published 16 December) finds 44.7% delaying or avoiding care out of fear
    # of Ebola (53.8% in Ngongolio), only 14.4% willing to call the alert line and IRC's
    # emergencies vice-president reporting clinic attendance "almost halved" in six months;
    # three petrol-bomb attacks hit Beni health facilities on 16 December, the third on the MSF
    # Ebola treatment centre in 40 days; the Mandima chief medical officer puts more than 300
    # of the zone's 511 deaths (59%) in the community (14 December); and WHO's Director-General
    # told the UN Security Council on 9 December that six in ten Ebola deaths occur outside
    # treatment centres.  Beni, Mutwanga and Mandima are named repeatedly as the health zones
    # carrying the day's community deaths.
    FF_MEAN=0.185, FF_SD=0.045, FF_LO=0.07, FF_HI=0.35,
    QF_MEAN=0.930, QF_SD=0.040,                              # P(a death in care is confirmed)
    # q_c nudged 0.375 -> 0.385 but its sd WIDENED 0.150 -> 0.155.  Up: the ascertainment
    # channel is visibly working under strain - the Beni general referral hospital morgue holds
    # 98 bodies against 26 places (21 December) and post-mortem swabbing continues at scale
    # (North Kivu 80, 54 and 59 death/follow-up samples on 16, 17 and 19 December; Ituri 60, 69
    # and 61).  Down: six burial workers were attacked in Ituri in the week to 21 December, the
    # Beni safe-burial pillar struck on 14 December over seven months of arrears before
    # suspending it, Bas-Uele recorded no complete safe burial on any day of 15-19 December,
    # and INSP's own 13 and 16 December annotations show the burial and swabbing tables not
    # reconciling.  The two directions nearly cancel; the width carries the ambiguity.
    QC_MEAN=0.385, QC_SD=0.155, QC_LO=0.10, QC_HI=0.90,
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
    BOX_C=(0.334, 0.698), BOX_C_SOFT=0.070, BOX_C_W=0.35,    # epiforecasts 90% CrI; weight cut
                                                             #   0.42 -> 0.35, the page is still
                                                             #   at data of 2026-11-24
    BOX_D=(0.45, 0.48), BOX_D_SOFT=0.065, BOX_D_W=0.18,      # Imperial College/INRB 46% (45-48%)
                                                             #   of INFECTIONS, data to 2026-11-08;
                                                             #   weight cut 0.22 -> 0.18 for age
    # A new one-sided DOWNWARD nudge on the CASE reporting rate, from the IRC Beni survey: the
    # two provinces that now generate about 97% of confirmations include the city where 44.7%
    # report delaying or avoiding care and only 14.4% would use the alert line, and North Kivu's
    # share of national incidence rose again to 0.62.  Applied as a soft one-sided ceiling, with
    # a small weight because the sample is purposive, unweighted and city-specific.
    BOX_E=(0.00, 0.42), BOX_E_SOFT=0.060, BOX_E_W=0.25,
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
    under_rows.append((metric, "reporting_rate", ["%.3f" % v for v in q]))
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
#  3.5  Late reporting for the cohort week 2026-12-14 .. 2026-12-20
# =====================================================================================
LR = dict(
    CASES=dict(
        # fast share HELD at 0.175: Ituri's contact follow-up is measured at 89.1% on
        # 16 December (4 151 of 4 658 seen) which is the best Ituri read of the outbreak, but
        # 422 of the 507 unseen are in Mandima and 260 of those are displaced; Africa CDC still
        # puts more than 80% of new cases outside known contact lists; and about 1 000 high-risk
        # contacts fled Mabalako after the November attacks.
        fast=dict(share_mean=0.175, share_sd=0.06, mean=4.5, sd=2.5),
        # slow share 0.27 -> 0.29: the post-mortem-versus-living positivity gap is wider again
        # over the cohort week - North Kivu 26% on 80 death samples against 8% on 245 new
        # samples (16 Dec), 26% on 54 against 19% on 161 (17 Dec), 26% against 18% (18 Dec) -
        # and the community share of confirmed deaths rose to 0.643, the signature of cases
        # first found at or after death.
        slow=dict(share_mean=0.29, share_sd=0.07, mean=15.0, sd=8.0),
        recon=dict(share_mean=0.05, share_sd=0.025, mean=26.0, sd=14.0),
        # mid mean 8.5 -> 8.6 d: the laboratory leg is sound where the cases are, but Haut-Uele
        # still reports only 3 of its 13 laboratories (23.1%) on 19 December with a sample table
        # that does not reconcile (62 samples against 55 positives), and its provincial health
        # chief asked on 14 December for round-the-clock laboratory staffing because
        # night-arriving samples wait hours.
        mid=dict(mean=8.6, sd=4.0),
        MEAN_LOG_SD=0.30),
    DEATHS=dict(
        # fast share 0.38 -> 0.355: deaths inside treatment centres were 80 of the 224 confirmed
        # deaths INSP splits over 12-18 December (35.7%), against 41.0% a week earlier.
        fast=dict(share_mean=0.355, share_sd=0.08, mean=1.5, sd=1.0),
        recon=dict(share_mean=0.06, share_sd=0.03, mean=26.0, sd=14.0),
        # slow mean 5.9 -> 6.3 d: the burial queue lengthened again.  The Beni general referral
        # hospital morgue holds 98 bodies against a 26-place capacity with community leaders
        # publicly urging families to stop delaying burials (21 December); the Beni safe-burial
        # pillar struck on 14 December over arrears before suspending the strike; six burial
        # workers were attacked in Ituri in the week to 21 December; and Bas-Uele completed no
        # safe and dignified burial on any day of 15-19 December.
        slow=dict(mean=6.3, sd=3.5),
        MEAN_LOG_SD=0.30),
)
# END-OF-YEAR delay inflation, tied to the Numbers model's P_HOLIDAY = 0.45.  The cohort's
# reports arrive in the weeks containing 25 December (+1) and 1 January (+2), and Flowminder
# measures the population of the affected health zones at its most dispersed exactly then.
P_HOLIDAY_DELAY = 0.45
HOLIDAY_DELAY_INFLATION_MEAN = 0.12
HOLIDAY_DELAY_INFLATION_SD = 0.07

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
    holiday_delay=dict(p=P_HOLIDAY_DELAY, mean=HOLIDAY_DELAY_INFLATION_MEAN,
                       sd=HOLIDAY_DELAY_INFLATION_SD),
    community_split_anchor_week=dict(daily=COMM_SPLITS, share=COMM_SHARE_OBS),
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
json.dump(diag, open(os.path.join(CODE, TAG + "_underreporting.json"), "w"), indent=1)

print("anchor-week community share of confirmed deaths: %d/%d = %.4f"
      % (sum(a for a, _ in COMM_SPLITS), sum(b for _, b in COMM_SPLITS), COMM_SHARE_OBS))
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
