#!/usr/bin/env python3
"""
Sensitivity of the 2026-09-29 DRC backfill nowcast to the two conventions and to
the two biggest single parameters.  Writes
reasoning/2026-09-29_future-underreporting-full_sensitivity.json.

Scenarios
  base            as published
  cut0_6          the Sunday 2026-09-27 data day also counted as "reported by
                  current_week_ending" (i.e. INSP publication read as D+2)
  cut0_4          only the Friday 2026-09-25 data day counted (publication D+0)
  fast_cases      case onset->specimen median anchored 25% lower
  slow_cases      case onset->specimen median anchored 25% higher
  no_batch        the national harmonisation channel switched off (q = 0)
  big_batch       the harmonisation channel doubled
  flat_growth     no occurrence-day tilt inside the cohort week
"""
import contextlib
import importlib.util
import io
import json
import os
import tempfile

import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
TAG = "2026-09-29_future-underreporting-full"
OUT = os.path.join(ROOT, "reasoning", "code", TAG + "_sensitivity.json")


def load_model():
    spec = importlib.util.spec_from_file_location(
        "bkm", os.path.join(ROOT, "reasoning", "code", TAG + "_model.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(**over):
    m = load_model()
    tmpd = tempfile.mkdtemp()
    m.CSV_OUT = os.path.join(tmpd, "out.csv")
    m.DIAG = os.path.join(tmpd, "diag.json")
    if "CUT0" in over:
        m.CUT0 = over.pop("CUT0")
    for k, v in over.items():
        m.PARAMS[k] = (v, m.PARAMS[k][1] + "  [SENSITIVITY OVERRIDE]")
    with contextlib.redirect_stdout(io.StringIO()):
        m.main()
    d = json.load(open(m.DIAG))
    return {met: {"unreported_this_week": round(d["deliverable_medians"][met]["unreported_this_week"], 3),
                  "still_+4": round(d["deliverable_medians"][met]["still_+4"], 3),
                  "late_+1": round(d["deliverable_medians"][met]["late_+1"], 3)}
            for met in ("cases", "deaths")}


base_med = 4.6
scen = {
    "base": {},
    "cut0_6": {"CUT0": 6},
    "cut0_4": {"CUT0": 4},
    "fast_cases": {"m_live_med": base_med * 0.75},
    "slow_cases": {"m_live_med": base_med * 1.25},
    "no_batch": {"q_cases_mean": 1e-4, "q_deaths_mean": 1e-4},
    "big_batch": {"q_cases_mean": 0.22, "q_deaths_mean": 0.31},
    "flat_growth": {"r_mean": 0.0, "r_sd": 1e-6},
}

res = {}
for name, over in scen.items():
    res[name] = run(**dict(over))
    print(name, json.dumps(res[name]))

json.dump(res, open(OUT, "w"), indent=1)
print("wrote", OUT)
