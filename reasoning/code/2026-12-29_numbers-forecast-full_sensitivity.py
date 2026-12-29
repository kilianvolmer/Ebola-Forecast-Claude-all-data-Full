#!/usr/bin/env python3 -I
"""
Sensitivity of the 2026-12-29 DRC reported-numbers forecast to every named
judgement.  Re-runs the central path and a 60,000-path simulation under each
alternative and reports the move against the published run.

Writes reasoning/code/2026-12-29_numbers-forecast-full_sensitivity.json
"""
import importlib.util, json, math, os, statistics

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
MODP = os.path.join(ROOT, "reasoning/code/2026-12-29_numbers-forecast-full_model.py")
OUT  = os.path.join(ROOT, "reasoning/code/2026-12-29_numbers-forecast-full_sensitivity.json")

spec = importlib.util.spec_from_file_location("mdl", MODP)
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

N = 60_000
frame = json.load(open(M.FRAME))
sim = json.load(open(os.path.join(ROOT,
      "reasoning/code/2026-12-29_numbers-forecast-full_sim.json")))
RS = sim["scalars"]["rate_scale"]
NS = sim["scalars"]["noise_scale"]
KS = sim["scalars"]["kappa_scale"]
DS = sim["scalars"]["dnoise_scale"]


def run(**over):
    m = M.Model(frame, **over)
    C, D, _ = m.simulate(N, M.SEED + 77, RS, NS, KS, DS)
    aC, aD = m.anchor_cases, m.anchor_deaths
    out = {"central_cases": [m.central_cases_model[0] + m.obs_c] + m.central_cases_model[1:],
           "central_deaths": [m.central_deaths_model[0] + m.obs_d] + m.central_deaths_model[1:]}
    cumC, cumD = aC, aD
    med_new_c, med_new_d, cum_c, cum_d, p05, p95, dp05, dp95 = [], [], [], [], [], [], [], []
    runC = [aC] * N
    runD = [aD] * N
    for h in range(4):
        runC = [runC[i] + C[h][i] for i in range(N)]
        runD = [runD[i] + D[h][i] for i in range(N)]
        sC, sD = sorted(C[h]), sorted(D[h])
        med_new_c.append(M.quantile(sC, 0.5)); med_new_d.append(M.quantile(sD, 0.5))
        p05.append(M.quantile(sC, 0.05)); p95.append(M.quantile(sC, 0.95))
        dp05.append(M.quantile(sD, 0.05)); dp95.append(M.quantile(sD, 0.95))
        cum_c.append(statistics.median(runC)); cum_d.append(statistics.median(runD))
    out.update(new_cases=med_new_c, new_deaths=med_new_d,
               cum_cases=cum_c, cum_deaths=cum_d,
               c_p05=p05, c_p95=p95, d_p05=dp05, d_p95=dp95)
    return out


base = run()

ALTS = {
    # --- the post-anchor treatment of 26-27 December -----------------------
    "post_anchor_OFF (ignore the 2 observed days for the level)":
        dict(APPLY_POST_ANCHOR=False),
    "post_anchor x from CUMULATIVE delta (lump kept in the signal)":
        dict(POST_ANCHOR_X_SOURCE="cumulative"),
    "post_anchor extra shrink 0.50":
        dict(POST_ANCHOR_EXTRA_SHRINK=0.50),
    "deaths do NOT get their own post-anchor factor":
        dict(DEATHS_USE_OWN_POST_ANCHOR=False),
    "26-27 Dec NOT used as observed days":
        dict(USE_OBSERVED_DAYS=False),
    "prev-week for the deaths lag = 432 (lump kept)":
        dict(PREV_WEEK_USE_LUMP_FREE=False),
    # --- kappa --------------------------------------------------------------
    **{"kappa = %s (%.4f)" % (k, v): dict(KAPPA=v)
       for k, v in sorted(frame["kappa"]["values_now"].items())},
    "kappa = last round's 0.57024": dict(KAPPA=0.57024),
    # --- level --------------------------------------------------------------
    **{"level = %s (%.1f)" % (k, v): dict(LEVEL=v)
       for k, v in sorted(frame["level"]["other_level_estimators"].items())},
    # --- rate ---------------------------------------------------------------
    "RATE_SHRINK 0.00 (backtest winner)":
        dict(CARRIED_RATE=0.0),
    "RATE_SHRINK 1.00 (full extrapolation)":
        dict(CARRIED_RATE=frame["rate"]["mean_rhat_per_week"]),
    "DAMP_PHI 0.70": dict(DAMP_PHI=0.70),
    "DAMP_PHI 1.00": dict(DAMP_PHI=1.00),
    # --- deaths lag ---------------------------------------------------------
    "SAME_BLOCK_CENTRE_FRACTION 0.00": dict(SAME_BLOCK_CENTRE_FRACTION=0.0),
    "SAME_BLOCK_CENTRE_FRACTION 1.00": dict(SAME_BLOCK_CENTRE_FRACTION=1.0),
    # --- structure ----------------------------------------------------------
    "re-centring OFF": dict(RECENTRE=False),
    "holiday dip imposed centrally (0.98,0.99,1.00,1.00)":
        dict(HOLIDAY_CENTRAL=(0.98, 0.99, 1.00, 1.00)),
    "DOW_SHRINK 0.00": dict(DOW_SHRINK=0.0),
    "DOW_SHRINK 1.00": dict(DOW_SHRINK=1.0),
    # --- artefacts ----------------------------------------------------------
    "A1 off": dict(A1_P=0.0),
    "A1 doubled": dict(A1_P=0.66),
    "A2 off": dict(A2_P=(0, 0, 0, 0)),
    "A2 back to last round (0.07,0.09,0.06,0.06) x (60,320)":
        dict(A2_P=(0.07, 0.09, 0.06, 0.06), A2_RANGE=(60, 320)),
    "A2 doubled probability": dict(A2_P=(0.28, 0.32, 0.24, 0.20)),
    "A3 off": dict(A3_P=0.0),
    "A4 off": dict(A4_P=0.0),
    "A4 back to 0.07": dict(A4_P=0.07),
    "A5 off": dict(A5_P=(0, 0, 0, 0)),
    "A6 off": dict(A6_P=0.0),
    "A7 off": dict(A7_P=0.0),
    "A8 off": dict(A8_P=0.0),
    "A8 back to 0.34": dict(A8_P=0.34),
    "A9 off": dict(A9_P=0.0),
    "A10 off": dict(A10_P=(0, 0, 0, 0)),
    "A10 back to (0.30,0.30,0.15,0.10)x(0.88,1.00)":
        dict(A10_P=(0.30, 0.30, 0.15, 0.10), A10_RANGE=(0.88, 1.00)),
    "A11 off": dict(A11_P=0.0),
}

rows = {}
for name, over in ALTS.items():
    r = run(**over)
    rows[name] = {
        "cum_cases_p4_pct": 100 * (r["cum_cases"][3] / base["cum_cases"][3] - 1),
        "cum_deaths_p4_pct": 100 * (r["cum_deaths"][3] / base["cum_deaths"][3] - 1),
        "new_cases_p1_pct": 100 * (r["new_cases"][0] / base["new_cases"][0] - 1),
        "new_cases_p4_pct": 100 * (r["new_cases"][3] / base["new_cases"][3] - 1),
        "new_deaths_p1_pct": 100 * (r["new_deaths"][0] / base["new_deaths"][0] - 1),
        "new_deaths_p4_pct": 100 * (r["new_deaths"][3] / base["new_deaths"][3] - 1),
        "p05_cases_p1_pct": 100 * (r["c_p05"][0] / base["c_p05"][0] - 1),
        "p95_cases_p4_pct": 100 * (r["c_p95"][3] / base["c_p95"][3] - 1),
        "p95_deaths_p4_pct": 100 * (r["d_p95"][3] / base["d_p95"][3] - 1),
    }

json.dump({"base": base, "alternatives": rows, "n_paths": N,
           "scalars_used": {"rate": RS, "noise": NS, "kappa": KS, "dnoise": DS}},
          open(OUT, "w"), indent=1)
print("wrote", OUT)
hdr = ("%-58s %8s %8s %8s %8s %8s %8s" %
       ("alternative", "cumC+4", "cumD+4", "newC+1", "newC+4", "newD+1", "newD+4"))
print(hdr)
for k, v in rows.items():
    print("%-58s %+8.2f %+8.2f %+8.2f %+8.2f %+8.2f %+8.2f" %
          (k[:58], v["cum_cases_p4_pct"], v["cum_deaths_p4_pct"],
           v["new_cases_p1_pct"], v["new_cases_p4_pct"],
           v["new_deaths_p1_pct"], v["new_deaths_p4_pct"]))
