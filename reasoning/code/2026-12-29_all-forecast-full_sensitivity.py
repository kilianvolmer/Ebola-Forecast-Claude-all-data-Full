"""One-at-a-time sensitivity of the 3.1/3.2 judgment calls, plus independent +4 benchmarks.

Re-runs _model.py with VARIANT=<name>, WRITE=0 and a smaller N, and reports the effect on the
+4 new-cases / new-deaths median.  Writes _sensitivity.json.

Run with /usr/local/bin/python3.13
"""
import json, math, os, subprocess, sys, re
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
MODEL = ROOT / "reasoning/code/2026-12-29_all-forecast-full_model.py"
FRAME = json.load(open(ROOT / "reasoning/code/2026-12-29_all-forecast-full_frame.json"))
OUT = ROOT / "reasoning/code/2026-12-29_all-forecast-full_sensitivity.json"
N = os.environ.get("N_SENS", "120000")

VARIANTS = ["", "NO_POST", "FULL_POST", "NO_CALIB", "CALIB_FULL", "CONTROL_CERTAIN",
            "RESURGE_CERTAIN", "NO_CONTROL", "NO_RESURGENCE", "PHARMA_M2", "BMA_ONLY",
            "NO_EPI", "EPI_DOUBLE", "FLAT_HEAVY", "LEVEL_ALL_7D", "LEVEL_ALL_14D",
            "RHO_REALISED_ONLY", "RHO_EWMA_ONLY", "RHO_MIX_ONLY", "RHO_DRIFT_UP",
            "RHO_DRIFT_DOWN", "NO_HOLIDAY", "HOLIDAY_CERTAIN", "NO_DISRUPT", "DISRUPT_DEEP",
            "NO_BACKLOG", "BACKLOG_CERTAIN", "NO_MOBILITY", "MOBILITY_CERTAIN", "NO_KISANGA",
            "KISANGA_CERTAIN", "KISANGA_BIG", "NO_RECONCILE", "HARMON_CERTAIN", "NO_HARMON",
            "NO_TRUST_POST", "ASCERT_DRIFT_2X", "SD_SCALE_OLD", "WIDE_LEVEL",
            "NO_REGIME_STEP"]

res = {}
for v in VARIANTS:
    env = dict(os.environ, VARIANT=v, WRITE="0", N_PATHS=N)
    p = subprocess.run([sys.executable, str(MODEL)], env=env, capture_output=True, text=True)
    if p.returncode:
        print("FAILED", v, p.stderr[-800:]); continue
    mc = re.search(r"medians new  cases \[([^\]]*)\]  deaths \[([^\]]*)\]", p.stdout)
    tp = re.findall(r"  (cases|deaths) \+(\d) cont ([\d.]+) plat ([\d.]+) peak ([\d.]+) reac ([\d.]+)",
                    p.stdout)
    c = [int(x) for x in mc.group(1).split(",")]
    d = [int(x) for x in mc.group(2).split(",")]
    res[v or "BASE"] = {"new_cases": c, "new_deaths": d,
                        "tp": {f"{m}+{k}": [float(a), float(b_), float(cc), float(dd)]
                               for m, k, a, b_, cc, dd in tp}}
    print("%-18s +4 cases %4d deaths %4d" % (v or "BASE", c[3], d[3]))

base = res["BASE"]
table = []
for v, r in res.items():
    if v == "BASE":
        continue
    table.append({"variant": v,
                  "d_cases_pct": round(100 * (r["new_cases"][3] / base["new_cases"][3] - 1), 1),
                  "d_deaths_pct": round(100 * (r["new_deaths"][3] / base["new_deaths"][3] - 1), 1)})
table.sort(key=lambda x: -max(abs(x["d_cases_pct"]), abs(x["d_deaths_pct"])))

# ---------------- independent benchmarks for the +4 week
W = FRAME["weeks"]; SW = FRAME["sunday_weeks"]
anchor_wk_c, anchor_wk_d = W[-1]["cases"], W[-1]["deaths"]
last_sun_c, last_sun_d = SW[-1]["cases"], SW[-1]["deaths"]
mean3_c = sum(w["cases"] for w in SW[-3:]) / 3
mean3_d = sum(w["deaths"] for w in SW[-3:]) / 3
W_now_c = 417.0        # from _model.py, reprinted in _sim.json
sim = json.load(open(ROOT / "reasoning/code/2026-12-29_all-forecast-full_sim.json"))
W_now_c, W_now_d = sim["W_now_cases"], sim["W_now_deaths"]
horizon_wk = 30 / 7 - 0.5          # weeks from the anchor week centre to the +4 window centre
bench = {
    "last_sunday_week_persists": [last_sun_c, last_sun_d],
    "anchor_friday_week_persists": [anchor_wk_c, anchor_wk_d],
    "mean_last_three_sunday_weeks": [round(mean3_c), round(mean3_d)],
    "5wk_trend": [round(W_now_c * math.exp(math.log(1 + FRAME["slopes"]["5wk"]["cases"] / 100) * horizon_wk)),
                  round(W_now_d * math.exp(math.log(1 + FRAME["slopes"]["5wk"]["deaths"] / 100) * horizon_wk))],
    "8wk_trend": [round(W_now_c * math.exp(math.log(1 + FRAME["slopes"]["8wk"]["cases"] / 100) * horizon_wk)),
                  round(W_now_d * math.exp(math.log(1 + FRAME["slopes"]["8wk"]["deaths"] / 100) * horizon_wk))],
    "13wk_trend": [round(W_now_c * math.exp(math.log(1 + FRAME["slopes"]["13wk"]["cases"] / 100) * horizon_wk)),
                   round(W_now_d * math.exp(math.log(1 + FRAME["slopes"]["13wk"]["deaths"] / 100) * horizon_wk))],
    "epiforecasts_growth_centre_-0.035_wk": [round(W_now_c * math.exp(-0.035 * horizon_wk)),
                                             round(W_now_d * math.exp(-0.035 * horizon_wk))],
    "epiforecasts_growth_90pct_band": [
        [round(W_now_c * math.exp(-0.031 * 7 * horizon_wk)), round(W_now_c * math.exp(0.022 * 7 * horizon_wk))],
        [round(W_now_d * math.exp(-0.031 * 7 * horizon_wk)), round(W_now_d * math.exp(0.022 * 7 * horizon_wk))]],
    "this_forecast_median": [base["new_cases"][3], base["new_deaths"][3]],
}
out = {"n_paths": int(N), "variants": res, "effects_on_plus4_median": table,
       "benchmarks_plus4_week": bench}
OUT.write_text(json.dumps(out, indent=1))

print("\neffect on the +4 new-cases / new-deaths median, largest first:")
for t in table:
    print("  %-20s %+6.1f%% / %+6.1f%%" % (t["variant"], t["d_cases_pct"], t["d_deaths_pct"]))
print("\nindependent +4 benchmarks (cases, deaths):")
for k, v in bench.items():
    print("  %-38s %s" % (k, v))
