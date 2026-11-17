#!/usr/bin/env python3
"""
2026-11-17 combined forecast — independent benchmarks for the Numbers median, and a
one-at-a-time sensitivity of the +4 median to every judgment call in the model.

The sensitivity re-runs the model script in a subprocess with one parameter overridden
(via a small source rewrite into a temporary copy), so a BASE re-run reproduces BASE
exactly and nothing leaks between variants.

Run with /usr/local/bin/python3.13.
Output: reasoning/code/2026-11-17_all-forecast-full_sensitivity.json
"""
import json, math, os, re, subprocess, sys, tempfile, shutil, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "reasoning", "code")
MODEL = os.path.join(CODE, "2026-11-17_all-forecast-full_model.py")
FRAME = json.load(open(os.path.join(CODE, "2026-11-17_all-forecast-full_frame.json")))
PY = sys.executable

W_NOW = FRAME["weeks"][-1]["cases"]          # 456
D_NOW = FRAME["weeks"][-1]["deaths"]         # 245
weeks = FRAME["weeks"]

# ------------------------------------------------------------------ benchmarks
def extrap(base, slope_log_wk, nweeks):
    return base * math.exp(slope_log_wk * nweeks)

CENTRE_PLUS4 = 4.143     # weeks from the centre of the anchor week to the centre of +4
TG = 15.3                # phylodynamic generation time, days

bench = {}
bench["last_week_persists"] = dict(cases=W_NOW, deaths=D_NOW)
bench["mean_last_3_weeks"] = dict(cases=round(sum(w["cases"] for w in weeks[-3:]) / 3, 1),
                                  deaths=round(sum(w["deaths"] for w in weeks[-3:]) / 3, 1))
for wlab in ("3wk", "4wk", "5wk", "8wk", "13wk"):
    s = FRAME["slopes"][wlab]
    bench[f"{wlab}_trend"] = dict(cases=round(extrap(W_NOW, s["cases"], CENTRE_PLUS4), 1),
                                  deaths=round(extrap(D_NOW, s["deaths"], CENTRE_PLUS4), 1))
for label, R in (("phylodynamic_R_0.86", 0.86), ("epiforecasts_R_1.03", 1.03),
                 ("epiforecasts_R_low_0.76", 0.76), ("epiforecasts_R_high_1.40", 1.40)):
    g = math.log(R) * 7.0 / TG                       # log growth per week
    bench[label] = dict(cases=round(extrap(W_NOW, g, CENTRE_PLUS4), 1),
                        deaths=round(extrap(D_NOW, g, CENTRE_PLUS4), 1))

sim = json.load(open(os.path.join(CODE, "2026-11-17_all-forecast-full_sim.json")))
bench["this_forecast_median"] = dict(cases=sim["median_weekly_equiv_cases"][3],
                                     deaths=sim["median_weekly_equiv_deaths"][3])

# ------------------------------------------------------------------ sensitivity
VARIANTS = {
    "BASE": {},
    "no_epiforecasts_anchor": {"W_BMA": 0.80, "W_EPIFORECASTS": 0.00, "W_PLATEAU": 0.20},
    "BMA_only": {"W_BMA": 1.00, "W_EPIFORECASTS": 0.00, "W_PLATEAU": 0.00},
    "epiforecasts_weight_doubled": {"W_BMA": 0.50, "W_EPIFORECASTS": 0.40, "W_PLATEAU": 0.10},
    "prev_round_calibration_-0.0066": {"CALIB_GROWTH_SHIFT_WK": -0.0066},
    "growth_se_inflate_1.0": {"GROWTH_SE_INFLATE": 1.00},
    "growth_se_inflate_1.6": {"GROWTH_SE_INFLATE": 1.60},
    "level_all_7day": {"LEVEL_W_BMA": 0.0, "LEVEL_W_7D": 1.0, "LEVEL_W_14D": 0.0},
    "level_all_BMA": {"LEVEL_W_BMA": 1.0, "LEVEL_W_7D": 0.0, "LEVEL_W_14D": 0.0},
    "no_control_effect": {"P_CONTROL_EFFECT": 0.0},
    "control_effect_certain_3pct": {"P_CONTROL_EFFECT": 1.0, "CONTROL_EFFECT_WK": -0.030},
    "no_resurgence": {"P_RESURGENCE": 0.0},
    "resurgence_certain_3pct": {"P_RESURGENCE": 1.0, "RESURGENCE_WK": 0.030},
    "no_strike": {"P_STRIKE": 0.0},
    "strike_certain_twice_as_deep": {"P_STRIKE": 1.0, "STRIKE_LOSS_MEAN": 0.080},
    "strike_no_catchup": {"STRIKE_CATCHUP": 0.0},
    "no_backlog": {"P_BACKLOG": 0.0},
    "backlog_twice_as_likely": {"P_BACKLOG": 0.30},
    "no_harmonisation_step": {"P_HARMON_STEP": 0.0},
    "harmonisation_prev_P_0.18": {"P_HARMON_STEP": 0.18},
    "harmonisation_certain": {"P_HARMON_STEP": 1.0},
    "rho_drift_+2pct_wk": {"RHO_DRIFT_MEAN": 0.020},
    "rho_drift_-2pct_wk": {"RHO_DRIFT_MEAN": -0.020},
    "no_regime_step": {"P_REGIME_STEP": 0.0},
    "ascertainment_drift_sd_doubled": {"ASCERT_DRIFT_SD_DAY": 0.0040},
    "pharma_effect_-2pct_wk": {"PHARMA_GROWTH_EFFECT": -0.020},
}

def run_variant(name, overrides, workdir):
    src = open(MODEL).read()
    for k, v in overrides.items():
        src, n = re.subn(rf"(?m)^{k}(\s*)=\s*[^#\n]+", lambda m: f"{k}{m.group(1)}= {v!r}  ", src)
        assert n >= 1, f"{name}: parameter {k} not found"
    # write outputs into a throw-away tree so the published CSVs are never touched
    src = src.replace('N_PATHS = 400_000', 'N_PATHS = 120_000')
    src = src.replace('ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))',
                      f'ROOT = {workdir!r}')
    src = src.replace('CODE = os.path.join(ROOT, "reasoning", "code")',
                      f'CODE = {CODE!r}\nOUTCODE = os.path.join({workdir!r}, "reasoning", "code")')
    src = src.replace('with open(os.path.join(CODE, "2026-11-17_all-forecast-full_sim.json"), "w") as f:',
                      'os.makedirs(OUTCODE, exist_ok=True)\n'
                      'with open(os.path.join(OUTCODE, "2026-11-17_all-forecast-full_sim.json"), "w") as f:')
    p = os.path.join(workdir, f"variant_{name}.py")
    open(p, "w").write(src)
    subprocess.run([PY, p], check=True, capture_output=True)
    return json.load(open(os.path.join(workdir, "reasoning", "code",
                                       "2026-11-17_all-forecast-full_sim.json")))

results = {}
with tempfile.TemporaryDirectory() as wd:
    base = run_variant("BASE", {}, wd)
    results["BASE"] = dict(new_cases=base["median_new_cases"], new_deaths=base["median_new_deaths"],
                           central_growth_wk=base["blended_central_growth_wk"])
    for name, ov in VARIANTS.items():
        if name == "BASE":
            continue
        r = run_variant(name, ov, wd)
        results[name] = dict(
            new_cases=r["median_new_cases"], new_deaths=r["median_new_deaths"],
            central_growth_wk=r["blended_central_growth_wk"],
            dev_plus4_cases_pct=round(100 * (r["median_new_cases"][3] / base["median_new_cases"][3] - 1), 2),
            dev_plus4_deaths_pct=round(100 * (r["median_new_deaths"][3] / base["median_new_deaths"][3] - 1), 2),
            tp_cases_plus4_continued=r["turning_points_cases_rounded"]["+4"]["continued_trend"],
            tp_deaths_plus4_continued=r["turning_points_deaths_rounded"]["+4"]["continued_trend"])
    base2 = run_variant("BASE", {}, wd)
    results["BASE_rerun_identical"] = (base2["median_new_cases"] == base["median_new_cases"]
                                       and base2["median_new_deaths"] == base["median_new_deaths"])

out = dict(generated=str(dt.date.today()), benchmarks=bench, sensitivity=results)
with open(os.path.join(CODE, "2026-11-17_all-forecast-full_sensitivity.json"), "w") as f:
    json.dump(out, f, indent=1)

print("BENCHMARKS for the week ending 2026-12-13 (+4):")
for k, v in bench.items():
    print(f"  {k:28s} cases {v['cases']:>7}   deaths {v['deaths']:>7}")
print("\nSENSITIVITY — deviation of the +4 new median (120k paths per variant):")
print(f"  {'BASE':34s} cases {results['BASE']['new_cases'][3]:>5}  deaths {results['BASE']['new_deaths'][3]:>5}"
      f"   growth {100*results['BASE']['central_growth_wk']:+.2f}%/wk")
for k, v in results.items():
    if k in ("BASE", "BASE_rerun_identical"):
        continue
    print(f"  {k:34s} cases {v['dev_plus4_cases_pct']:+6.2f}%  deaths {v['dev_plus4_deaths_pct']:+6.2f}%"
          f"   growth {100*v['central_growth_wk']:+.2f}%/wk  tp(+4 cont) {v['tp_cases_plus4_continued']}/{v['tp_deaths_plus4_continued']}")
print("\nBASE re-run reproduces BASE exactly:", results["BASE_rerun_identical"])
