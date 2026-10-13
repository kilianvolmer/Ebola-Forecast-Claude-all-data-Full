#!/usr/bin/env python3
"""
Sensitivity of the headline numbers to the four judgment calls that move them most.
Writes nothing into forecasts/; the baseline files are untouched.

Variants
  base            the written forecast
  excl_1003       2026-10-03 (the +102 day, for which no SitRep is in the repo) treated as a
                  reconciliation batch and dropped from every trend fit
  level_low       level weights 0.45 BMA / 0.45 realised-7-day / 0.10 local momentum
  trend_long      BMA weights forced flat across the eight windows (the long view, -3.8%/wk)
  no_step         regime-step probability set to 0

Run with:  /usr/bin/python3.13 reasoning/code/2026-10-13_all-forecast-full_sensitivity.py
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "reasoning", "code")
PY = sys.executable
TMP = tempfile.mkdtemp(prefix="bdbv_sens_")

VARIANTS = {
    "base": ({}, {}),
    "excl_1003": ({"FIT_EXCLUDE_1003": "1"}, {}),
    "level_low": ({}, {"level_weights": {"bma": 0.45, "realised7": 0.45, "local": 0.10}}),
    "trend_long": ({}, {"bma_flat_share": 1.0}),
    "no_step": ({}, {"step_prob": 0.0}),
}

print("%-12s %7s %9s %9s %9s %9s %9s %9s" %
      ("variant", "L0", "g%/wk", "new+1", "cum+1", "cum+4", "D cum+4", "reac+4"))
for name, (fitenv, pov) in VARIANTS.items():
    fitjson = os.path.join(TMP, "fit_%s.json" % name)
    draws = os.path.join(TMP, "draws_%s.json" % name)
    e = dict(os.environ)
    e.update(fitenv)
    e["FIT_OUT"] = fitjson
    subprocess.run([PY, os.path.join(CODE, "2026-10-13_all-forecast-full_fit.py")],
                   env=e, check=True, stdout=subprocess.DEVNULL)
    e2 = dict(os.environ)
    e2["FIT_IN"] = fitjson
    e2["DRAWS_OUT"] = draws
    if pov:
        e2["P_OVERRIDE"] = json.dumps(pov)
    subprocess.run([PY, os.path.join(CODE, "2026-10-13_all-forecast-full_model.py")],
                   env=e2, check=True, stdout=subprocess.DEVNULL)
    D = json.load(open(draws))
    dg = D["diagnostics"]
    n = D["numbers"]
    print("%-12s %7.2f %+8.2f%% %9.0f %9.0f %9.0f %9.0f %9.2f" %
          (name, dg["L0"], 100 * dg["bbar_cases_per_week"],
           n["cases|new|0"][9], n["cases|cumulative|0"][9], n["cases|cumulative|3"][9],
           n["deaths|cumulative|3"][9],
           D["turning_points"]["cases"]["3"]["reacceleration"]))
print("\n(temporary outputs in %s)" % TMP)
