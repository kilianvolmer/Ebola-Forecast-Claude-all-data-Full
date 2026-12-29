"""One-at-a-time sensitivity of the 3.4 / 3.5 judgment calls.

Re-runs _underreporting.py with UR_VARIANT=<name>, WRITE=0, and reports the effect on the
reporting-rate medians (3.4) and on the cohort's unreported-this-week median (3.5).

Run with /usr/local/bin/python3.13
"""
import json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
SCRIPT = ROOT / "reasoning/code/2026-12-29_all-forecast-full_underreporting.py"
OUT = ROOT / "reasoning/code/2026-12-29_all-forecast-full_ur_sensitivity.json"

VARIANTS = ["", "FF_LOW", "FF_HIGH", "QC_OLD", "QC_LOW", "QC_HIGH", "NO_BOX_B", "NO_BOX_C",
            "NO_BOX_D", "BOX_D_OLD", "NO_BOX_E", "NO_FLOOR", "AP_THIRD_COMMUNITY",
            "CFR_TRUE_LOW", "CFR_TRUE_HIGH", "STMT_A_OFF", "COMM_SHARE_TIGHT",
            "COMM_SHARE_WIDE", "LR_NO_HOLIDAY", "LR_FAST_HIGH", "LR_SLOW_HIGH", "LR_MID_FAST",
            "LR_DEATH_SLOW", "LR_DEATH_FAST_OLD"]

res = {}
for v in VARIANTS:
    env = dict(os.environ, UR_VARIANT=v, WRITE="0")
    p = subprocess.run([sys.executable, str(SCRIPT)], env=env, capture_output=True, text=True)
    if p.returncode:
        print("FAILED", v, p.stderr[-600:]); continue
    rc = re.search(r"posterior medians: f_f ([\d.]+)  q_c ([\d.]+)  q_f ([\d.]+)  "
                   r"CFR_true ([\d.]+)  community share ([\d.]+)", p.stdout)
    rr = re.search(r"implied true cases (\d+), true deaths (\d+), implied true CFR ([\d.]+)",
                   p.stdout)
    rd = re.search(r"r_D/r_C ([\d.]+)", p.stdout)
    u0c = re.search(r"  cases   u0 ([\d.]+)  late \[([^\]]*)\]", p.stdout)
    u0d = re.search(r"  deaths  u0 ([\d.]+)  late \[([^\]]*)\]", p.stdout)
    mdl = re.search(r"mean delay cases ([\d.]+) d, deaths ([\d.]+) d", p.stdout)
    # reporting-rate medians: the 10th of the 19 printed values
    def med(tag):
        m = re.search(r"reporting_rate %s\s+\[(.*?)\]" % tag, p.stdout, re.S)
        vals = re.findall(r"np\.float64\(([\d.]+)\)", m.group(1))
        return float(vals[9])
    res[v or "BASE"] = {
        "r_C_median": med("cases"), "r_D_median": med("deaths"),
        "rD_over_rC": float(rd.group(1)),
        "implied_true_cases": int(rr.group(1)), "implied_true_deaths": int(rr.group(2)),
        "implied_true_cfr": float(rr.group(3)),
        "u0_cases": float(u0c.group(1)), "u0_deaths": float(u0d.group(1)),
        "mean_delay_cases": float(mdl.group(1)), "mean_delay_deaths": float(mdl.group(2)),
    }
    print("%-20s r_C %.3f  r_D %.3f  u0_C %.3f  u0_D %.3f"
          % (v or "BASE", res[v or "BASE"]["r_C_median"], res[v or "BASE"]["r_D_median"],
             res[v or "BASE"]["u0_cases"], res[v or "BASE"]["u0_deaths"]))

base = res["BASE"]
table = [{"variant": v,
          "d_rC": round(r["r_C_median"] - base["r_C_median"], 3),
          "d_rD": round(r["r_D_median"] - base["r_D_median"], 3),
          "d_u0_cases": round(r["u0_cases"] - base["u0_cases"], 3),
          "d_u0_deaths": round(r["u0_deaths"] - base["u0_deaths"], 3)}
         for v, r in res.items() if v != "BASE"]
table.sort(key=lambda x: -max(abs(x["d_rC"]), abs(x["d_rD"]), abs(x["d_u0_cases"]),
                              abs(x["d_u0_deaths"])))
OUT.write_text(json.dumps({"variants": res, "effects": table}, indent=1))

print("\neffects (change in the median), largest first:")
for t in table:
    print("  %-20s r_C %+0.3f  r_D %+0.3f  u0_cases %+0.3f  u0_deaths %+0.3f"
          % (t["variant"], t["d_rC"], t["d_rD"], t["d_u0_cases"], t["d_u0_deaths"]))
