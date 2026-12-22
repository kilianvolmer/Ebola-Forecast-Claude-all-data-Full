#!/usr/bin/env python3
# =========================================================================================
# POSTERIOR SENSITIVITY for the 2026-12-22 underreporting nowcast.
# Each variant is a FULL re-run of the 120k-draw joint posterior (priors + both tempered
# external likelihoods), not a deterministic sweep, so the published BASE row is reproduced
# to within Monte-Carlo noise at the last printed digit.
# Reads its base parameters from the model's own diagnostics JSON -- nothing is retyped.
# =========================================================================================
import json
import math
import os
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(REPO, "reasoning", "code")
DIAG = json.load(open(os.path.join(CODE, "2026-12-22_underreporting-full_diagnostics.json")))
OUT = os.path.join(CODE, "2026-12-22_underreporting-full_sensitivity.json")

P = DIAG["priors"]
N = 120_000
Z95 = 1.6448536269514722
QS = [0.05, 0.50, 0.95]


def logit(p):
    return math.log(p / (1.0 - p))


def expit(x):
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    z = math.exp(x)
    return z / (1.0 + z)


def split_normal_draw(rng, med, lo, hi):
    s_lo, s_hi = (med - lo) / Z95, (hi - med) / Z95
    z = abs(rng.gauss(0.0, 1.0))
    return med - z * s_lo if rng.random() < 0.5 else med + z * s_hi


def prior_p(rng, t, n):
    m, a, b = logit(t[0]), logit(t[1]), logit(t[2])
    return [expit(split_normal_draw(rng, m, a, b)) for _ in range(n)]


def split_lognormal_logpdf(x, med, lo, hi):
    m, a, b = math.log(med), math.log(lo), math.log(hi)
    s_lo, s_hi = (m - a) / Z95, (b - m) / Z95
    y = math.log(max(x, 1e-12))
    s = s_lo if y < m else s_hi
    return -0.5 * ((y - m) / s) ** 2 - math.log(s) - y


def wquantiles(x, w, qs):
    order = sorted(range(len(x)), key=lambda i: x[i])
    xs = [x[i] for i in order]
    ws = [w[i] for i in order]
    c, run = [], 0.0
    for wi in ws:
        run += wi
        c.append(run)
    p = [(c[i] - 0.5 * ws[i]) / c[-1] for i in range(len(xs))]
    out = []
    for q in qs:
        if q <= p[0]:
            out.append(xs[0]); continue
        if q >= p[-1]:
            out.append(xs[-1]); continue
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


def shift(trip, med):
    """move a (median, lo, hi) prior to a new median, keeping the stated spread ratios."""
    m, lo, hi = trip
    return [med, max(1e-4, med * (lo / m)), min(0.9999, med * (hi / m))]


def run(label, **kw):
    rng = random.Random(20261222)
    pr = {k: list(v) if isinstance(v, list) else v for k, v in P.items()}
    for k, v in kw.items():
        pr[k] = v
    f = prior_p(rng, pr["f"], N)
    e = prior_p(rng, pr["rho_etc"], N)
    o = prior_p(rng, pr["rho_out"], N)
    r = prior_p(rng, pr["resid"], N)
    h = prior_p(rng, pr["harm_D"], N)
    pd_ = prior_p(rng, pr["pre_D"], N)
    pc = prior_p(rng, pr["pre_C"], N)
    ct = prior_p(rng, pr["c_true"], N)
    ca = prior_p(rng, pr["CFR_adj_series"], N)
    rC, rD, rDs = [0.0] * N, [0.0] * N, [0.0] * N
    for i in range(N):
        rd = ((1 - f[i]) * e[i] + f[i] * o[i]) * r[i] * pd_[i]
        rc = (ct[i] / (ca[i] / h[i])) * rd * (pc[i] / pd_[i])
        rD[i] = min(max(rd, 1e-4), 1.0)
        rC[i] = min(max(rc, 1e-4), 1.0)
        rDs[i] = min(max(rd * h[i], 1e-4), 1.0)
    ec, ed = pr["external_case_factor"], pr["external_death_factor"]
    tc, td = pr["external_case_temper"], pr["external_death_temper"]
    lw = [0.0] * N
    for i in range(N):
        v = 0.0
        if tc > 0:
            v += tc * split_lognormal_logpdf(1.0 / rC[i], ec[0], ec[1], ec[2])
        if td > 0:
            v += td * split_lognormal_logpdf(1.0 / rDs[i], ed[0], ed[1], ed[2])
        lw[i] = v
    mx = max(lw)
    w = [math.exp(v - mx) for v in lw]
    qC = wquantiles(rC, w, QS)
    qD = wquantiles(rD, w, QS)
    C_T, D_T = DIAG["anchor_cases"], DIAG["anchor_deaths"]
    cases = C_T / qC[1]
    deaths = (D_T / pr["harm_D"][0]) / qD[1]
    row = {"variant": label,
           "case_factor": round(1 / qC[1], 2),
           "case_factor_90": [round(1 / qC[2], 2), round(1 / qC[0], 2)],
           "death_factor": round(1 / qD[1], 2),
           "death_factor_90": [round(1 / qD[2], 2), round(1 / qD[0], 2)],
           "implied_true_cfr": round(deaths / cases, 3)}
    print("  %-62s x%.2f [%.2f, %.2f]   x%.2f [%.2f, %.2f]   CFR %.3f"
          % (label, row["case_factor"], row["case_factor_90"][0], row["case_factor_90"][1],
             row["death_factor"], row["death_factor_90"][0], row["death_factor_90"][1],
             row["implied_true_cfr"]))
    return row


# --- rho_out medians implied by the alternative burial-channel readings --------------------
T = DIAG["rho_out_targets"]
O_PREV, DAMP = 0.623, T["damp"]
wA, wD, wE, wB = T["weights"]
POOL_PREV = DIAG["pooled_prev_window_screen_consistent"]


def o_med_from_pool(pool):
    """the model's own family-A arithmetic, with a different pooled swab/alert reading."""
    tA = (O_PREV / POOL_PREV) * pool
    tgt = wA * tA + wD * T["D_burials_per_new_alert"] + wE * T["E_zone_service_gap"] \
        + wB * T["B_who_completion_hold"]
    return round(O_PREV * (tgt / O_PREV) ** DAMP, 3)


O_NARRATED = o_med_from_pool(DIAG["pooled_swab_per_alert_narrated_days_only"])
O_ZERO = o_med_from_pool(DIAG["pooled_swab_per_alert_zero_imputation"])
O_PROC = o_med_from_pool(DIAG["pooled_swab_per_alert_as_processed"])

print("alternative rho_out medians from the burial-channel readings:")
print("  narrated-days-only pool %.4f -> rho_out %.3f"
      % (DIAG["pooled_swab_per_alert_narrated_days_only"], O_NARRATED))
print("  strict-zero imputation  %.4f -> rho_out %.3f"
      % (DIAG["pooled_swab_per_alert_zero_imputation"], O_ZERO))
print("  as-processed pool       %.4f -> rho_out %.3f"
      % (DIAG["pooled_swab_per_alert_as_processed"], O_PROC))

rows = []
print("\n  %-62s %-22s %-22s %s" % ("variant", "case factor", "death factor", "true CFR"))
rows.append(run("BASE (published)"))
rows.append(run("harm_D = 0.9998 (Ituri block wholly spurious)",
                harm_D=[0.9998, 0.995, 0.99999]))
rows.append(run("harm_D = 0.9558 (Ituri block wholly real)", harm_D=[0.9558, 0.93, 0.98]))
rows.append(run("rho_out held at last round's 0.623", rho_out=shift(P["rho_out"], 0.623)))
rows.append(run("rho_out at the UNDAMPED weighted target %.3f" % T["weighted_target"],
                rho_out=shift(P["rho_out"], round(T["weighted_target"], 3))))
rows.append(run("rho_out at family A alone (swab per new alert) %.3f"
                % T["A_swab_per_new_alert"],
                rho_out=shift(P["rho_out"], round(T["A_swab_per_new_alert"], 3))))
rows.append(run("rho_out at family D alone (burials per new alert) %.3f"
                % T["D_burials_per_new_alert"],
                rho_out=shift(P["rho_out"], round(T["D_burials_per_new_alert"], 3))))
rows.append(run("rho_out at family E alone (zone-service gap) %.3f" % T["E_zone_service_gap"],
                rho_out=shift(P["rho_out"], round(T["E_zone_service_gap"], 3))))
rows.append(run("rho_out on the NARRATED-DAYS-ONLY pool (no imputation) %.3f" % O_NARRATED,
                rho_out=shift(P["rho_out"], O_NARRATED)))
rows.append(run("rho_out on the STRICT-ZERO imputation %.3f" % O_ZERO,
                rho_out=shift(P["rho_out"], O_ZERO)))
rows.append(run("rho_out on the AS-PROCESSED pool (backlog at face value) %.3f" % O_PROC,
                rho_out=shift(P["rho_out"], O_PROC)))
rows.append(run("rho_out at the Reuters/Bunia national-scaled bound 0.485",
                rho_out=shift(P["rho_out"], 0.485)))
rows.append(run("rho_out at the Mongbwalu record review 0.559",
                rho_out=shift(P["rho_out"], 0.559)))
rows.append(run("rho_out at WHO week-46 burial completion 0.904",
                rho_out=shift(P["rho_out"], 0.904)))
rows.append(run("rho_out at its floor 0.432", rho_out=shift(P["rho_out"], 0.432)))
R = DIAG["resid_legs"]
rows.append(run("resid held at last round's 0.893", resid=shift(P["resid"], 0.893)))
rows.append(run("resid at the undamped calibration %.3f" % R["calibrated"],
                resid=shift(P["resid"], round(R["calibrated"], 3))))
rows.append(run("resid at the test-coverage leg alone %.3f" % R["test"],
                resid=shift(P["resid"], round(R["test"], 3))))
rows.append(run("resid at the contact-follow-up leg alone %.3f" % R["follow"],
                resid=shift(P["resid"], round(R["follow"], 3))))
rows.append(run("resid at the investigation leg alone %.3f" % R["investigation"],
                resid=shift(P["resid"], round(R["investigation"], 3))))
rows.append(run("resid at its lower bound 0.795", resid=shift(P["resid"], 0.795)))
rows.append(run("f at last round's 0.665", f=[0.665, P["f"][1], P["f"][2]]))
rows.append(run("f at 0.700 (the WHO deck's ~70%)", f=[0.700, P["f"][1], P["f"][2]]))
rows.append(run("c_true at the pooled BDBV 0.328", c_true=[0.328, 0.258, 0.402]))
rows.append(run("c_true at the EID adjusted 0.314", c_true=[0.314, 0.218, 0.428]))
rows.append(run("c_true at the epiforecasts structural 0.506", c_true=[0.506, 0.40, 0.63]))
rows.append(run("external CASE likelihood OFF", external_case_temper=0.0))
rows.append(run("external case median 2.94 (Imperial PATCH fit alone)",
                external_case_factor=[2.94, 1.60, 4.20]))
rows.append(run("external case median 2.50 (Imperial SINGLE fit alone)",
                external_case_factor=[2.50, 1.60, 4.20]))
rows.append(run("external case median 2.12 (epiforecasts alone)",
                external_case_factor=[2.12, 1.60, 4.20]))
rows.append(run("external case median 2.42 (live anchors only, no stale blend)",
                external_case_factor=[2.42, 1.60, 4.20]))
rows.append(run("external DEATH likelihood OFF (temper 0)", external_death_temper=0.0))
rows.append(run("external death temper 0.28 (last round's)", external_death_temper=0.28))
rows.append(run("external death temper 1.0 (full weight)", external_death_temper=1.0))
rows.append(run("both external likelihoods OFF", external_case_temper=0.0,
                external_death_temper=0.0))

json.dump({"n_draws": N, "seed": 20261222,
           "alternative_rho_out_medians": {"narrated_days_only": O_NARRATED,
                                           "strict_zero": O_ZERO,
                                           "as_processed": O_PROC},
           "variants": rows}, open(OUT, "w"), indent=1)
print("\nwrote %s (%d variants)" % (OUT, len(rows)))
