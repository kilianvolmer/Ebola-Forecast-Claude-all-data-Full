#!/usr/bin/env python3
"""Sensitivity (one judgment call at a time) + independent benchmarks for the +4 week."""
import json, math, os, subprocess, sys
ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-22_all-forecast-full"
MODEL = os.path.join(CODE, TAG + "_model.py")
FRAME = json.load(open(os.path.join(CODE, TAG + "_frame.json")))
SIM   = json.load(open(os.path.join(CODE, TAG + "_sim.json")))

VARIANTS = ["NO_1219","FULL_1219","BMA_ONLY","NO_EPIF","EPIF_PREV_WT","CALIB_POSTBLOCK_C",
            "CALIB_ALLROUNDS_C","LEVEL_ALL_7D","LEVEL_ALL_BMA","LEVEL_ALL_14D","LEVEL_PREV_WTS",
            "SE_INFLATE_1","SE_INFLATE_16","NO_CONTROL","CONTROL_CERTAIN","EFFECTS_PREV",
            "EFFECTS_NEUTRAL","NO_RESURGENCE","RESURGE_CERTAIN","NO_DISRUPT","DISRUPT_PREV",
            "DISRUPT_DEEP","NO_BACKLOG","BACKLOG_2X","BACKLOG_PREV","BACKLOG_UNIFORM","NO_HOLIDAY","HOLIDAY_PREV",
            "HOLIDAY_CERTAIN","NO_MOBILITY","MOBILITY_CERTAIN","NO_HARMON","HARMON_CERTAIN",
            "RHO_BAR_EWMA_ONLY","RHO_BAR_MIX_ONLY","RHO_BAR_REAL_ONLY","RHO_SD_COMPUTED",
            "RHO_SD_WIDE","RHO_DRIFT_UP","RHO_DRIFT_DOWN","RHO_FAST_REVERT","NO_RHO_REVERSION",
            "NO_REGIME_STEP","STEP_SD_PREV","ASCERT_SD_2X","PHARMA_M2","BASE2"]

base_c = SIM["medians"]["cases_new"][3]
base_d = SIM["medians"]["deaths_new"][3]
rows = []
env = dict(os.environ)
env["N_PATHS_OVERRIDE"] = "120000"
for v in VARIANTS:
    env["SENS"] = v
    out = subprocess.run([sys.executable, MODEL], capture_output=True, text=True, env=env)
    if out.returncode:
        rows.append({"variant": v, "error": out.stderr.strip().splitlines()[-1]}); continue
    med = next(l for l in out.stdout.splitlines() if l.startswith("medians"))
    import re
    cs = re.search(r"cases new \[([^\]]*)\]", med).group(1).split(",")
    ds = re.search(r"deaths new \[([^\]]*)\]", med).group(1).split(",")
    c4, d4 = int(cs[3]), int(ds[3])
    rows.append({"variant": v, "cases_plus4": c4, "deaths_plus4": d4,
                 "d_cases_pct": round(100 * (c4 / base_c - 1), 1),
                 "d_deaths_pct": round(100 * (d4 / base_d - 1), 1)})

# ------------------------------------------------------------------ benchmarks for +4
weeks = FRAME["weeks"]
last_c, last_d = weeks[-1]["cases"], weeks[-1]["deaths"]
mean3_c = sum(w["cases"] for w in weeks[-3:]) / 3
mean3_d = sum(w["deaths"] for w in weeks[-3:]) / 3
k4 = SIM["window_centres_weeks"][3]
bm = {"last week persists": [last_c, last_d],
      "mean of last three weeks": [round(mean3_c, 1), round(mean3_d, 1)]}
for n in (3, 4, 5, 6, 8, 10, 13):
    sc = FRAME["slopes"][f"{n}wk"]["cases"]; sd = FRAME["slopes"][f"{n}wk"]["deaths"]
    if sc is None:
        continue
    bm[f"{n}-week trend extrapolated"] = [round(last_c * (1 + sc / 100) ** k4, 1),
                                          round(last_d * (1 + sd / 100) ** k4, 1)]
TG = 15.3
def from_R(R):
    g = math.log(R) / TG                       # per day
    return [round(last_c * math.exp(g * 7 * k4), 1), round(last_d * math.exp(g * 7 * k4), 1)]
bm["epiforecasts R = 0.985 (30% CrI centre, data to 2026-11-24)"] = from_R(0.985)
bm["epiforecasts R low 0.72 / high 1.36 (cases)"] = [from_R(0.72)[0], from_R(1.36)[0]]
bm["epiforecasts R low 0.72 / high 1.36 (deaths)"] = [from_R(0.72)[1], from_R(1.36)[1]]
bm["epiforecasts growth rate -0.0015/day (30% CrI centre)"] = [
    round(last_c * math.exp(-0.0015 * 7 * k4), 1), round(last_d * math.exp(-0.0015 * 7 * k4), 1)]
bm["this forecast (median)"] = [base_c, base_d]
bm["this forecast (90% band)"] = [
    [SIM["numbers"]["cases|new|+4"][0], SIM["numbers"]["cases|new|+4"][18]],
    [SIM["numbers"]["deaths|new|+4"][0], SIM["numbers"]["deaths|new|+4"][18]]]

out = {"base_plus4": {"cases": base_c, "deaths": base_d}, "sensitivity": rows, "benchmarks": bm}
json.dump(out, open(os.path.join(CODE, TAG + "_sensitivity.json"), "w"), indent=1)

print("%-20s %8s %8s %9s %9s" % ("variant", "cases+4", "deaths+4", "d_cases%", "d_deaths%"))
for r in rows:
    if "error" in r:
        print("%-20s ERROR %s" % (r["variant"], r["error"])); continue
    print("%-20s %8d %8d %+8.1f%% %+8.1f%%"
          % (r["variant"], r["cases_plus4"], r["deaths_plus4"], r["d_cases_pct"], r["d_deaths_pct"]))
print("\nbenchmarks for the week ending", FRAME["horizon_dates"][3])
for k, v in bm.items():
    print("  %-55s %s" % (k, v))
