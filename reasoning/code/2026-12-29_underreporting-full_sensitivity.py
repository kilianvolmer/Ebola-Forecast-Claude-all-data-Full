#!/usr/bin/env python3
# =========================================================================================
# POSTERIOR SENSITIVITY for the 2026-12-29 underreporting nowcast.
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
DIAG = json.load(open(os.path.join(CODE, "2026-12-29_underreporting-full_diagnostics.json")))
OUT = os.path.join(CODE, "2026-12-29_underreporting-full_sensitivity.json")

P = dict(DIAG["priors"])
EC = DIAG["external_case_likelihood"]
ED = DIAG["external_death_likelihood"]
P["external_case_factor"] = [EC["median"], EC["lo"], EC["hi"]]
P["external_case_temper"] = EC["temper"]
P["external_death_factor"] = [ED["median"], ED["lo"], ED["hi"]]
P["external_death_temper"] = ED["temper"]
T = P.pop("rho_out_targets")
R = P.pop("resid_legs")
P.pop("f_offset", None)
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
    rng = random.Random(20261229)
    pr = {k: list(v) if isinstance(v, list) else v for k, v in P.items()}
    pr.update(kw)
    f = prior_p(rng, pr["f"], N)
    e = prior_p(rng, pr["rho_etc"], N)
    o = prior_p(rng, pr["rho_out"], N)
    r = prior_p(rng, pr["resid"], N)
    h = prior_p(rng, pr["harm_D"], N)
    pd_ = prior_p(rng, pr["pre_D"], N)
    pc = prior_p(rng, pr["pre_C"], N)
    ct = prior_p(rng, pr["c_true"], N)
    ca = prior_p(rng, pr["cfr_adj_series"], N)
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
    print("  %-64s x%.2f [%.2f, %.2f]   x%.2f [%.2f, %.2f]   CFR %.3f"
          % (label, row["case_factor"], row["case_factor_90"][0], row["case_factor_90"][1],
             row["death_factor"], row["death_factor_90"][0], row["death_factor_90"][1],
             row["implied_true_cfr"]))
    return row


# --- rho_out medians implied by the alternative burial-channel readings --------------------
O_PREV, DAMP = T["previous"], T["damp"]
wA, wD, wE, wB = T["weights"]


def o_med(tA=None, tD=None, tE=None):
    """the model's own family arithmetic with one family replaced."""
    tgt = (wA * (T["A_swab_per_new_alert"] if tA is None else tA)
           + wD * (T["D_burials_per_alert"] if tD is None else tD)
           + wE * (T["E_zone_service_gap"] if tE is None else tE)
           + wB * T["B_who_completion_hold"])
    return round(O_PREV * (tgt / O_PREV) ** DAMP, 3)


# family A chained on LAST ROUND'S IMPUTED headline pool instead of the clean
# narrated-days-only basis (the comparison this round deliberately does NOT make)
A_IMPUTED_CHAIN = O_PREV * (DIAG["pooled_swab_per_new_alert_now"]
                            / DIAG["pooled_prev_imputed_headline"])
A_TSHOPO_LOW = O_PREV * (DIAG["pooled_swab_per_new_alert_tshopo_low"]
                         / DIAG["pooled_prev_narrated_only"])
A_INCL_HU = O_PREV * (DIAG["pooled_swab_per_new_alert_incl_haut_uele"]
                      / DIAG["pooled_prev_narrated_only"])
D_RAW = O_PREV * (DIAG["burial_per_alert_now_raw"] / DIAG["burial_per_alert_prev"])
D_CAPPED = O_PREV * (DIAG["burial_per_alert_now_capped"] / DIAG["burial_per_alert_prev"])
O_A_IMPUTED_CHAIN = o_med(tA=A_IMPUTED_CHAIN)
O_A_TSHOPO_LOW = o_med(tA=A_TSHOPO_LOW)
O_A_INCL_HU = o_med(tA=A_INCL_HU)
O_D_RAW = o_med(tD=D_RAW)
O_D_CAPPED = o_med(tD=D_CAPPED)
O_E_HOLD = o_med(tE=O_PREV)          # zone gap held at 0.10 instead of raised to 0.12

print("alternative rho_out medians from the burial-channel readings:")
for lab, v in (("family A chained on last round's IMPUTED pool", O_A_IMPUTED_CHAIN),
               ("Tshopo 22 Dec read at its LOW end (3 alerts)", O_A_TSHOPO_LOW),
               ("pool including Haut-Uele", O_A_INCL_HU),
               ("family D on NK NEW alerts (backlog at face value)", O_D_RAW),
               ("family D with NK capped at 1.0 burial per alert", O_D_CAPPED),
               ("zone-service gap HELD at 0.10", O_E_HOLD)):
    print("  %-55s -> rho_out %.3f" % (lab, v))

rows = []
print("\n  %-64s %-22s %-22s %s" % ("variant", "case factor", "death factor", "true CFR"))
rows.append(run("BASE (published)"))
rows.append(run("harm_D = 0.9998 (Ituri block wholly spurious, no parallel loss)",
                harm_D=[0.9998, 0.995, 0.99999]))
rows.append(run("harm_D = 0.998 (last round's median)", harm_D=[0.998, 0.975, 0.9998]))
rows.append(run("harm_D = 0.9575 (Ituri block wholly real)", harm_D=[0.9575, 0.93, 0.98]))
rows.append(run("rho_out held at last round's 0.629", rho_out=shift(P["rho_out"], 0.629)))
rows.append(run("rho_out at the UNDAMPED weighted target %.3f" % T["weighted"],
                rho_out=shift(P["rho_out"], round(T["weighted"], 3))))
rows.append(run("rho_out at family A alone (swab per new alert) %.3f"
                % T["A_swab_per_new_alert"],
                rho_out=shift(P["rho_out"], round(T["A_swab_per_new_alert"], 3))))
rows.append(run("rho_out at family D alone (burials per alert) %.3f"
                % T["D_burials_per_alert"],
                rho_out=shift(P["rho_out"], round(T["D_burials_per_alert"], 3))))
rows.append(run("rho_out at family E alone (zone-service gap 0.12) %.3f"
                % T["E_zone_service_gap"],
                rho_out=shift(P["rho_out"], round(T["E_zone_service_gap"], 3))))
rows.append(run("family A chained on last round's IMPUTED pool -> %.3f" % O_A_IMPUTED_CHAIN,
                rho_out=shift(P["rho_out"], O_A_IMPUTED_CHAIN)))
rows.append(run("Tshopo 22 Dec at its LOW end (3 alerts) -> %.3f" % O_A_TSHOPO_LOW,
                rho_out=shift(P["rho_out"], O_A_TSHOPO_LOW)))
rows.append(run("pool including Haut-Uele -> %.3f" % O_A_INCL_HU,
                rho_out=shift(P["rho_out"], O_A_INCL_HU)))
rows.append(run("family D on NK NEW alerts, backlog at face value -> %.3f" % O_D_RAW,
                rho_out=shift(P["rho_out"], O_D_RAW)))
rows.append(run("family D with NK capped at 1.0 burial/alert -> %.3f" % O_D_CAPPED,
                rho_out=shift(P["rho_out"], O_D_CAPPED)))
rows.append(run("zone-service gap HELD at 0.10 -> %.3f" % O_E_HOLD,
                rho_out=shift(P["rho_out"], O_E_HOLD)))
rows.append(run("rho_out at the Reuters/Bunia national-scaled bound 0.485",
                rho_out=shift(P["rho_out"], 0.485)))
rows.append(run("rho_out at the Mongbwalu record review 0.559",
                rho_out=shift(P["rho_out"], 0.559)))
rows.append(run("rho_out at WHO week-46 burial completion 0.904",
                rho_out=shift(P["rho_out"], 0.904)))
rows.append(run("rho_out at its floor 0.432", rho_out=shift(P["rho_out"], 0.432)))
rows.append(run("resid held at last round's 0.891", resid=shift(P["resid"], 0.891)))
rows.append(run("resid at the undamped calibration %.3f" % R["calibrated"],
                resid=shift(P["resid"], round(R["calibrated"], 3))))
rows.append(run("resid at the test-coverage leg alone %.3f" % R["test"],
                resid=shift(P["resid"], round(R["test"], 3))))
rows.append(run("resid at the contact-follow-up leg alone %.3f" % R["follow"],
                resid=shift(P["resid"], round(R["follow"], 3))))
rows.append(run("resid at the investigation leg alone %.3f" % R["investigation"],
                resid=shift(P["resid"], round(R["investigation"], 3))))
rows.append(run("resid with the 7-day follow-up mean (incl 25 Dec, NK missing) 0.891",
                resid=shift(P["resid"], 0.891)))
rows.append(run("resid at its lower bound 0.795", resid=shift(P["resid"], 0.795)))
rows.append(run("f at last round's 0.666", f=[0.666, P["f"][1], P["f"][2]]))
rows.append(run("f at 0.700 (the WHO deck's ~70%)", f=[0.700, P["f"][1], P["f"][2]]))
rows.append(run("c_true at the pooled BDBV 0.328", c_true=[0.328, 0.258, 0.402]))
rows.append(run("c_true at the EID adjusted 0.314", c_true=[0.314, 0.218, 0.428]))
rows.append(run("c_true at the epiforecasts structural 0.512", c_true=[0.512, 0.40, 0.62]))
rows.append(run("external CASE likelihood OFF", external_case_temper=0.0))
rows.append(run("external case median 2.94 (Imperial PATCH fit alone)",
                external_case_factor=[2.94, 1.60, 4.20]))
rows.append(run("external case median 2.50 (Imperial SINGLE fit alone)",
                external_case_factor=[2.50, 1.60, 4.20]))
rows.append(run("external case median 2.05 (epiforecasts alone)",
                external_case_factor=[2.05, 1.60, 4.20]))
rows.append(run("external case median 2.38 (live anchors only, no stale blend)",
                external_case_factor=[2.38, 1.60, 4.20]))
rows.append(run("external case median 2.63 (last round's)",
                external_case_factor=[2.63, 1.60, 4.20]))
rows.append(run("external DEATH likelihood OFF (temper 0)", external_death_temper=0.0))
rows.append(run("external death temper 0.32 (last round's)", external_death_temper=0.32))
rows.append(run("external death temper 1.0 (full weight)", external_death_temper=1.0))
rows.append(run("both external likelihoods OFF", external_case_temper=0.0,
                external_death_temper=0.0))

json.dump({"n_draws": N, "seed": 20261229,
           "alternative_rho_out_medians": {
               "family_A_on_last_round_imputed_pool": O_A_IMPUTED_CHAIN,
               "tshopo_22dec_low": O_A_TSHOPO_LOW,
               "pool_incl_haut_uele": O_A_INCL_HU,
               "family_D_raw_new_alerts": O_D_RAW,
               "family_D_capped": O_D_CAPPED,
               "zone_gap_held_at_0.10": O_E_HOLD},
           "rows": rows}, open(OUT, "w"), indent=1)
print("\nwrote %s" % OUT)
