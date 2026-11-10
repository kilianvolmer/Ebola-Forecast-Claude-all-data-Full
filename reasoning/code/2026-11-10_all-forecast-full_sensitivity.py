#!/usr/bin/env python3
"""
2026-11-10 combined forecast -- sensitivity of the Numbers / turning-point
output to each named judgment call.  Re-runs a reduced-draw copy of the joint
model with one parameter moved at a time and reports the +1 and +4 medians and
the +4 regime split, so every judgment call in the model can be read against
what it is worth.

Writes reasoning/code/2026-11-10_all-forecast-full_sensitivity.json
"""
import importlib.util, json, os, sys, io, contextlib
import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
MOD  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_model.py"
OUT  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_sensitivity.json"
NDRAW_SENS = 60_000

VARIANTS = {
    "BASE": {},
    "growth prior sd 0.040 (tighter, more shrink to flat)": {"GROWTH_PRIOR_SD_WK": 0.040},
    "growth prior sd 0.090 (looser, windows speak)":        {"GROWTH_PRIOR_SD_WK": 0.090},
    "no calibration correction (CALIB=0)":                  {"_CALIB_GROWTH": 0.0},
    "previous round's calibration (+1.54 %/wk)":            {"_CALIB_GROWTH": 0.01539},
    "full combined-need calibration (shrink 1.0, -5.5 %/wk)": {"_CALIB_GROWTH": -0.0450},
    "pre-correction-block calibration only (+0.28 %/wk)":   {"_CALIB_GROWTH": 0.00283},
    "no anchor-week dip (P_DIP_SUPPRESSION=0)":             {"P_DIP_SUPPRESSION": 0.0},
    "dip certain and twice as deep":                        {"P_DIP_SUPPRESSION": 1.0,
                                                             "DIP_SUPP_MEAN": 0.11},
    "dip never persists (all catch-up at +1)":              {"P_DIP_PERSIST_W1": 0.0,
                                                             "P_DIP_PERSIST_W2": 0.0},
    "dip fully recovered (DIP_CATCHUP=1)":                  {"DIP_CATCHUP": 1.0},
    "dip never recovered (DIP_CATCHUP=0)":                  {"DIP_CATCHUP": 0.0},
    "NPI transmission effect certain, 3 %/wk":              {"P_NPI_TRANSMISSION": 1.0,
                                                             "NPI_GROWTH_EFFECT": 0.030},
    "no NPI transmission effect":                           {"P_NPI_TRANSMISSION": 0.0},
    "level all on the 7-day rate":                          {"LEVEL_W_BMA": 0.0, "LEVEL_W_7D": 1.0,
                                                             "LEVEL_W_14D": 0.0},
    "level all on the BMA intercept":                       {"LEVEL_W_BMA": 1.0, "LEVEL_W_7D": 0.0,
                                                             "LEVEL_W_14D": 0.0},
    "rho pinned at the anchor (no reversion)":              {"PHI_LO": 0.0, "PHI_HI": 0.02},
    "rho snaps back (phi 2-4 /wk)":                         {"PHI_LO": 2.0, "PHI_HI": 4.0},
    "no death:case drift":                                  {"_DC_DRIFT": 0.0},
    "death:case drift at the uncapped 4.0 %/wk":            {"_DC_DRIFT": 0.040},
    "ascertainment drift sd doubled":                       {"ASCERT_DRIFT_SD_DAY": 0.0040},
    "backlog release twice as likely":                      {"P_BACKLOG": 0.30},
    "NO Ituri harmonisation step (P=0)":                    {"P_HARMON_STEP": 0.0},
    "Ituri harmonisation step certain (P=1)":               {"P_HARMON_STEP": 1.0},
    "harmonisation step at the previous round's P=0.30":    {"P_HARMON_STEP": 0.30},
    "BASE re-run last (leak check)":                        {},
}


SCRATCH = "/tmp/claude-0/-home-user-Ebola-Forecast-Claude-all-data-Full/b6fc5023-ba7e-56a8-a606-b88c8f11f299/scratchpad"
os.makedirs(SCRATCH, exist_ok=True)


def run(name, overrides):
    """Fresh import of the model module per variant, with one parameter moved.

    The calibration overrides are applied by writing a MODIFIED COPY of the
    calibration JSON and repointing the module's CAL path at it -- never by
    monkey-patching json.load, which would mutate the shared json module and
    leak the override into every later variant.
    """
    spec = importlib.util.spec_from_file_location("m_sens_" + str(abs(hash(name))), MOD)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.NDRAW = NDRAW_SENS
    m.RNG = np.random.default_rng(20261110)
    calib_g = overrides.pop("_CALIB_GROWTH", None)
    dc_d = overrides.pop("_DC_DRIFT", None)
    for k, v in overrides.items():
        assert hasattr(m, k), k
        setattr(m, k, v)
    if calib_g is not None or dc_d is not None:
        cal = json.load(open(m.CAL))
        if calib_g is not None:
            cal["applied"]["cases_growth_shift_per_week"] = calib_g
        if dc_d is not None:
            cal["applied"]["dc_ratio_drift_per_week"] = dc_d
        tmp = os.path.join(SCRATCH, "cal_%s.json" % abs(hash(name)))
        json.dump(cal, open(tmp, "w"))
        m.CAL = tmp
    m.OUT = os.path.join(SCRATCH, "draws_%s.json" % abs(hash(name)))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        m.main()
    txt = buf.getvalue()
    res = {}
    for metric in ("cases", "deaths"):
        blk = txt.split("\n " + metric + " new medians ")[1]
        res[metric + "_new_medians"] = json.loads(blk.split("  log sd")[0])
        tp = json.loads(blk.split("  TP: ")[1].split("\n")[0])
        res[metric + "_tp_plus4"] = {k: tp["4"][k] for k in
                                     ("continued_trend", "plateau", "peak_decline",
                                      "reacceleration")}
        res[metric + "_tp_plus1"] = {k: tp["1"][k] for k in
                                     ("continued_trend", "plateau", "peak_decline",
                                      "reacceleration")}
    res["gC_bma_pct_wk"] = float(txt.split("gC_bma ")[1].split(" %/wk")[0])
    res["dc_drift"] = float(txt.split("dc ratio drift applied ")[1].split(" ")[0])
    res["L0_cases_per_day"] = float(txt.split("L0 cases/day ")[1].split(" ")[0])
    return res


rows = {}
for name, ov in VARIANTS.items():
    rows[name] = run(name, dict(ov))
    r = rows[name]
    print(f"{name:<48} gC {r['gC_bma_pct_wk']:>6.2f}%/wk  L0 {r['L0_cases_per_day']:>6.2f}/d"
          f"  cases new {r['cases_new_medians']}  deaths new {r['deaths_new_medians']}")
    t = r["cases_tp_plus4"]
    print(f"{'':<48} +4 cases regimes  cont {t['continued_trend']:.2f} "
          f"plat {t['plateau']:.2f} peak {t['peak_decline']:.2f} reac {t['reacceleration']:.2f}")

base = rows["BASE"]
print("\n+4 new-case median, deviation from base (%):")
for name, r in rows.items():
    d = 100 * (r["cases_new_medians"][3] / base["cases_new_medians"][3] - 1)
    e = 100 * (r["deaths_new_medians"][3] / base["deaths_new_medians"][3] - 1)
    print(f"  {name:<48} cases {d:+6.1f}%   deaths {e:+6.1f}%")

json.dump({"ndraw": NDRAW_SENS, "variants": rows}, open(OUT, "w"), indent=1)
print("\nwrote", OUT)
