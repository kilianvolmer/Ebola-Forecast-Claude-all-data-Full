#!/usr/bin/env python3
"""
2026-12-15 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 4: SENSITIVITY.

Re-runs the model's deterministic central path, and (for the judgements that only move
the spread) the full simulation, under each alternative judgement, so the reasoning file
can state how far the published numbers move when a call is made differently.  Nothing
here changes the published CSV.

Run: /usr/bin/python3 -I reasoning/code/2026-12-15_numbers-forecast-full_sensitivity.py
"""
import json, math, os
import numpy as np

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
MODEL = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_model.py")
OUT   = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_sensitivity.json")

SRC = open(MODEL).read()
MARK_SEC1 = "# 1. Level and rate, from the frame and the backtest"
MARK_SIM  = "# 4. Simulation -- ONE joint predictive distribution over the four blocks"
MARK_CSV  = "# 5. Quantiles -> CSV"

CONSTS = SRC[:SRC.index(MARK_SEC1)]
HEAD   = SRC[:SRC.index(MARK_SIM)]                     # constants + central path + kappa
FULL   = SRC[:SRC.index(MARK_CSV)]                     # ... + simulate() + calibration

SENS_PATHS = 120_000
SENS_CAL_PATHS = 60_000


def run(src, overrides=None, quiet=True):
    g = {"__name__": "sens"}
    if not overrides:
        exec(compile(src, "model", "exec"), g)
        return g
    exec(compile(CONSTS, "model_consts", "exec"), g)
    g.update(overrides)
    exec(compile(src[len(CONSTS):], "model_rest", "exec"), g)
    return g


def central_cases(g):
    return [round(x, 1) for x in g["central"]]


def central_deaths(g):
    kb, bd, c = g["KAPPA_BASE"], g["BLOCK_DAYS"], g["central"]
    we = [c[h] * 7.0 / bd[h] for h in range(len(bd))]
    out, prev = [], float(g["anchor_week_cases"])
    for h in range(len(bd)):
        out.append(kb * (g["LAG_W_CURRENT"] * we[h] + (1 - g["LAG_W_CURRENT"]) * prev)
                   * bd[h] / 7.0)
        prev = we[h]
    return [round(x, 1) for x in out]


def cum4(g):
    return (round(g["ANCHOR_CASES"] + sum(central_cases(g))),
            round(g["ANCHOR_DEATH"] + sum(central_deaths(g))))


BASE = run(HEAD)
BC, BD = central_cases(BASE), central_deaths(BASE)
BASE_CUM = cum4(BASE)

# ----------------------------------------------------------- central-path sensitivities
CENTRAL_CASES = [
    ("published", {}),
    ("RATE_SHRINK = 0.00  (the backtest's pooled optimum: no trend at all)",
     {"RATE_SHRINK": 0.00}),
    ("RATE_SHRINK = 0.30", {"RATE_SHRINK": 0.30}),
    ("RATE_SHRINK = 0.45  (what the pre-2026-11-17 rounds' shrinkages amounted to)",
     {"RATE_SHRINK": 0.45}),
    ("RATE_SHRINK = 1.00  (full trend extrapolation)", {"RATE_SHRINK": 1.00}),
    ("LEVEL_BLOCKS = 1    (persistence: the anchor week alone)", {"LEVEL_BLOCKS": 1}),
    ("LEVEL_BLOCKS = 4", {"LEVEL_BLOCKS": 4}),
    ("LEVEL_BLOCKS = 8", {"LEVEL_BLOCKS": 8}),
    ("LEVEL_LAMBDA = 0.35 (longer memory)", {"LEVEL_LAMBDA": 0.35}),
    ("LEVEL_LAMBDA = 0.65 (shorter memory)", {"LEVEL_LAMBDA": 0.65}),
    ("PHI = 1.00          (no damping of the carried rate)", {"PHI": 1.00}),
    ("PHI = 0.75          (hard damping)", {"PHI": 0.75}),
    ("HALFWEEK_CALIBRATION = False", {"HALFWEEK_CALIBRATION": False}),
    ("DOW_SHRINK = 1.0    (raw factors: the full two-Sunday effect on the +1 block)",
     {"DOW_SHRINK": 1.0}),
    ("DOW_SHRINK = 0.0    (no day-of-week adjustment at all)", {"DOW_SHRINK": 0.0}),
    ("HOLIDAY_CENTRAL = (1,0.98,0.96,0.99)  (a real Christmas / New Year dip in the MEDIAN)",
     {"HOLIDAY_CENTRAL": (1.0, 0.98, 0.96, 0.99)}),
    ("kappa = 'mean4'     (0.5636)", {"KAPPA_ESTIMATOR": "mean4"}),
    ("kappa = 'mean3'     (0.5702)", {"KAPPA_ESTIMATOR": "mean3"}),
    ("kappa = 'all'       (0.4818 -- includes the growth phase)", {"KAPPA_ESTIMATOR": "all"}),
    ("kappa = 'last'      (the anchor week alone, 0.5885)", {"KAPPA_ESTIMATOR": "last"}),
    ("kappa = 'ewma35'    (0.5661)", {"KAPPA_ESTIMATOR": "ewma35"}),
    ("kappa = 'mean6'     (0.5462)", {"KAPPA_ESTIMATOR": "mean6"}),
    ("kappa = 'pooled6'   (0.5450 -- deaths/cases pooled over six blocks)",
     {"KAPPA_ESTIMATOR": "pooled6"}),
    ("kappa = last round's 0.5611 (no kappa update at all)", {"KAPPA_BASE_FORCE": 0.5611}),
    ("kappa set so the kappa route EQUALS the direct deaths EWMA (262.8/wk): 0.5795",
     {"KAPPA_BASE_FORCE": 0.5795}),
    ("SAME_BLOCK_CENTRE_FRACTION = 0.0 (every treatment-centre death lags a block)",
     {"SAME_BLOCK_CENTRE_FRACTION": 0.0}),
    ("SAME_BLOCK_CENTRE_FRACTION = 1.0 (no case->death lag at all)",
     {"SAME_BLOCK_CENTRE_FRACTION": 1.0}),
    ("ALL of the 2026-12-08 round's settings together "
     "(kappa 0.5611, A8 .32, A2 (.05,.05,.05,.09))",
     {"KAPPA_BASE_FORCE": 0.5611, "A8_P": 0.32,
      "A2_P_BY_BLOCK": (0.05, 0.05, 0.05, 0.09)}),
]

central_rows = []
for label, ov in CENTRAL_CASES:
    g = run(HEAD, ov)
    cc, dd = central_cases(g), central_deaths(g)
    cum = cum4(g)
    central_rows.append({"label": label, "overrides": {k: v for k, v in ov.items()},
                         "central_new_cases": cc, "central_new_deaths": dd,
                         "central_r": round(g["CENTRAL_R"], 5), "level": round(g["LEVEL"], 2),
                         "kappa": round(g["KAPPA_BASE"], 5),
                         "cum4_cases": cum[0], "cum4_deaths": cum[1],
                         "cum4_cases_vs_published": round(cum[0] / BASE_CUM[0] - 1, 4),
                         "cum4_deaths_vs_published": round(cum[1] / BASE_CUM[1] - 1, 4)})

# ------------------------------------------------------------ spread sensitivities
QP = [5, 25, 50, 75, 95]


def spread_of(ov):
    o = dict(ov)
    o.setdefault("N_PATHS", SENS_PATHS)
    o.setdefault("WIDTH_SEARCH_PATHS", SENS_CAL_PATHS)
    g = run(FULL, o)
    nc, nd = g["new_cases"], g["new_deaths"]
    return {"logsd": [round(float(x), 4) for x in g["logsd_of"](nc)],
            "logsd_deaths": [round(float(x), 4) for x in g["logsd_of"](nd)],
            "q": {str(p): [int(round(float(np.percentile(nc[:, h], p))))
                           for h in range(g["H"])] for p in QP},
            "q_deaths": {str(p): [int(round(float(np.percentile(nd[:, h], p))))
                                  for h in range(g["H"])] for p in QP},
            "rate_scale": round(g["RATE_SCALE"], 4),
            "noise_scale": round(g["NOISE_SCALE"], 4),
            "kappa_scale": round(g["KAPPA_SCALE"], 4),
            "target": [round(x, 4) for x in g["WIDTH_TARGET_LOGSD"]],
            "target_deaths": [round(x, 4) for x in g["WIDTH_TARGET_LOGSD_DEATHS"]]}


SPREAD_CASES = [
    ("published (50/50 variance blend of the whole and the recent scored record)", {}),
    ("WIDTH_RECENT_WEIGHT = 0.00 (whole record only -- the previous rounds' basis)",
     {"WIDTH_RECENT_WEIGHT": 0.00}),
    ("WIDTH_RECENT_WEIGHT = 0.25", {"WIDTH_RECENT_WEIGHT": 0.25}),
    ("WIDTH_RECENT_WEIGHT = 0.75", {"WIDTH_RECENT_WEIGHT": 0.75}),
    ("WIDTH_RECENT_WEIGHT = 1.00 (recent plateau record only)",
     {"WIDTH_RECENT_WEIGHT": 1.00}),
    ("WIDTH_CALIBRATION = False (the model's prior dispersions, untuned)",
     {"WIDTH_CALIBRATION": False}),
    ("RECENTRE_TO_CENTRAL_PATH = False (let the artefact skew move the median)",
     {"RECENTRE_TO_CENTRAL_PATH": False}),
    ("A8_P = 0.00 (no control-degradation upside)", {"A8_P": 0.0}),
    ("A7 targeted at Tshopo (0.26% share) instead of Haut-Uele (2.3%)", {"A7_TARGET": "Tshopo"}),
    ("A8_P = 0.60 (take the displacement and contact-tracing shortfall at face value)",
     {"A8_P": 0.60}),
    ("A9_P = 0.00 (no frontier re-opening at all)", {"A9_P": 0.0}),
    ("A9_P = 0.20 (last round's level, ignoring the 42-day contraction signal)", {"A9_P": 0.20}),
    ("A4_P = 0.20 (treat the contact pool as a reservoir of confirmations)", {"A4_P": 0.20}),
    ("A6_P back to 0.45, A7_P to 0.35", {"A6_P": 0.45, "A7_P": 0.35}),
    ("A10 OFF (no year-end holiday risk at all)", {"A10_P_BY_BLOCK": (0.0, 0.0, 0.0, 0.0)}),
    ("A10 at p=0.70 for Christmas and New Year, U(0.78,0.97) (a severe slowdown)",
     {"A10_P_BY_BLOCK": (0.0, 0.70, 0.70, 0.35), "A10_LO": 0.78, "A10_HI": 0.97}),
    ("A11 OFF (the 16 December 'ville morte' has no effect at all)", {"A11_P": 0.0}),
    ("A11 at p=0.70, U(0.80,1.00) (a shutdown that costs North Kivu most of a day)",
     {"A11_P": 0.70, "A11_LO": 0.80}),
    ("KAPPA_SCALE_CALIBRATION = False (kappa dispersion left at its data-derived value)",
     {"KAPPA_SCALE_CALIBRATION": False}),
    ("width targets POOLED across metrics again (the last six rounds' convention)",
     {"WIDTH_POOL_METRICS": True}),
    ("WIDTH_DEBIAS_RECENT = True (last round's convention)", {"WIDTH_DEBIAS_RECENT": True}),
    ("WIDTH_MIN_STEP = 0.040 (a faster minimum opening of the fan)", {"WIDTH_MIN_STEP": 0.040}),
    ("A1_P = 0.00 (no transient reporting suppression)", {"A1_P": 0.0}),
    ("kappa walk as a FULL random walk at the observed churn 0.1474 (not /sqrt 2)",
     {"KAPPA_RW_SD": 0.14739}),
    ("kappa walk OFF (a pure level draw)", {"KAPPA_RW_SD": 0.0}),
]
spread_rows = []
for label, ov in SPREAD_CASES:
    spread_rows.append({"label": label, "overrides": ov, **spread_of(ov)})

json.dump({"generated_by": os.path.basename(__file__),
           "published_central_new_cases": BC, "published_central_new_deaths": BD,
           "published_cum4": {"cases": BASE_CUM[0], "deaths": BASE_CUM[1]},
           "central_sensitivity": central_rows,
           "spread_sensitivity": spread_rows,
           "sens_paths": SENS_PATHS}, open(OUT, "w"), indent=1)

print("published central new cases :", BC)
print("published central new deaths:", BD)
print("published cumulative at +4  : %d cases / %d deaths\n" % BASE_CUM)
print("CENTRAL-PATH SENSITIVITY  (cumulative at +4, and the % move against published)")
print("%-78s %9s %9s" % ("alternative judgement", "cases", "deaths"))
for r in central_rows:
    print("%-78s %6d %+5.1f%% %6d %+5.1f%%"
          % (r["label"][:78], r["cum4_cases"], 100 * r["cum4_cases_vs_published"],
             r["cum4_deaths"], 100 * r["cum4_deaths_vs_published"]))
print("\nSPREAD SENSITIVITY  (new cases: 5th / 50th / 95th percentile at +1 and +4)")
print("%-66s %-22s %-22s" % ("alternative judgement", "+1 (8 days)", "+4"))
for r in spread_rows:
    q = r["q"]
    print("%-62s %6d %6d %6d   %6d %6d %6d   logsd %s"
          % (r["label"][:62], q["5"][0], q["50"][0], q["95"][0],
             q["5"][3], q["50"][3], q["95"][3], r["logsd"]))
print("\nSPREAD SENSITIVITY, DEATHS (5th / 50th / 95th percentile at +1 and +4)")
for r in spread_rows:
    q = r["q_deaths"]
    print("%-62s %6d %6d %6d   %6d %6d %6d   logsd %s"
          % (r["label"][:62], q["5"][0], q["50"][0], q["95"][0],
             q["5"][3], q["50"][3], q["95"][3], r["logsd_deaths"]))
print("\nwrote", OUT)
