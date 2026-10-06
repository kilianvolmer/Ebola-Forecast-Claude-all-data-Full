#!/usr/bin/env python3
"""
Sensitivity of the 2026-10-06 DRC backfill nowcast to the conventions and to the
biggest single parameters.  Writes
reasoning/code/2026-10-06_future-underreporting-full_sensitivity.json.

Scenarios
  base            as published (CUT0 = 5: the SitRep data day Saturday
                  2026-10-03, published Sunday 2026-10-04 = current_week_ending)
  cut0_6          the Sunday 2026-10-04 data day also counted as "reported by
                  current_week_ending" (INSP publication read as same-day)
  cut0_4          only the Friday 2026-10-02 data day counted.  This is the
                  SHARPEST bound available this vintage, because 2026-10-02 is
                  exactly what the corpus actually holds at the cutoff: it is
                  what the answer would be if INSP published nothing further
                  inside the cohort week.
  fast_cases      case onset->specimen median anchored 25% lower
  slow_cases      case onset->specimen median anchored 25% higher
  no_batch        the national harmonisation channel switched off (q = 0)
  big_batch       the harmonisation channel roughly doubled
  flat_growth     no occurrence-day tilt inside the cohort week
  decline         the 2026-09-29 vintage's declining tilt, to isolate the effect
                  of this week's sign flip in r
  cte_as_last_wk  the intra-treatment-centre death share held at last vintage's
                  0.36 instead of this week's observed 0.308 -> isolates the
                  single largest driver of the change in the death headline
"""
import contextlib
import importlib.util
import io
import json
import os
import tempfile

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
TAG = "2026-10-06_future-underreporting-full"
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
    return {met: {"unreported_this_week":
                  round(d["deliverable_medians"][met]["unreported_this_week"], 3),
                  "late_+1": round(d["deliverable_medians"][met]["late_+1"], 3),
                  "still_+4": round(d["deliverable_medians"][met]["still_+4"], 3)}
            for met in ("cases", "deaths")}


BASE_MED = 4.6
scen = {
    "base": {},
    "cut0_6": {"CUT0": 6},
    "cut0_4": {"CUT0": 4},
    "fast_cases": {"m_live_med": BASE_MED * 0.75},
    "slow_cases": {"m_live_med": BASE_MED * 1.25},
    "no_batch": {"q_cases_mean": 1e-4, "q_deaths_mean": 1e-4},
    "big_batch": {"q_cases_mean": 0.27, "q_deaths_mean": 0.34},
    "flat_growth": {"r_mean": 0.0, "r_sd": 1e-6},
    "decline": {"r_mean": -0.010},
    "cte_as_last_wk": {"w_cte_mean": 0.36},
}

res = {}
for name, over in scen.items():
    res[name] = run(**dict(over))
    print("%-16s %s" % (name, json.dumps(res[name])))

json.dump(res, open(OUT, "w"), indent=1)
print("wrote", OUT)
