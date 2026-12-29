"""Step-4 cross-deliverable arithmetic and the turning-point band table, for the reasoning file.

Reads only the artefacts the other scripts wrote.  Writes _coherence.json.
Run with /usr/local/bin/python3.13
"""
import csv, json, math
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
CODE = ROOT / "reasoning/code"
TAG = "2026-12-29_all-forecast-full"
FRAME = json.load(open(CODE / (TAG + "_frame.json")))
SIM = json.load(open(CODE / (TAG + "_sim.json")))
UR = json.load(open(CODE / (TAG + "_underreporting.json")))
SPREAD = json.load(open(CODE / (TAG + "_spread.json")))

A_C, A_D = FRAME["anchor_cases"], FRAME["anchor_deaths"]
rC = UR["reporting_rate_quantiles"]["cases"][9]
rD = UR["reporting_rate_quantiles"]["deaths"][9]

num = {}
for r in csv.DictReader(open(ROOT / "forecasts/all/numbers/2026-12-29_full.csv")):
    num[(r["metric"], r["type"], r["horizon"])] = {k: int(v) for k, v in r.items()
                                                   if k.startswith(("lo", "hi")) or k == "median"}

out = {}

# ---- Numbers <-> turning points: the band table in net-level terms
W_C, W_D = SIM["W_now_cases"], SIM["W_now_deaths"]
bands = []
for k in range(4):
    mu, b, th = SIM["mu_cases"][k], SIM["b_cases"][k], SIM["theta_cases"][k]
    bands.append({"horizon": "+%d" % (k + 1), "metric": "cases",
                  "mu_pct": round(100 * (math.exp(mu) - 1), 2),
                  "cont_lo_pct": round(100 * (math.exp(mu - b) - 1), 1),
                  "cont_hi_pct": round(100 * (math.exp(mu + b) - 1), 1),
                  "peak_below_pct": round(100 * (math.exp(-th) - 1), 1),
                  "peak_below_rate": round(W_C * math.exp(-th)),
                  "reac_above_pct": round(100 * (math.exp(th) - 1), 1),
                  "reac_above_rate": round(W_C * math.exp(th)),
                  "median_rate": round(SIM["weekly_equiv_cases"][k], 1)})
for k in range(4):
    mu, b, th = SIM["mu_deaths"][k], SIM["b_deaths"][k], SIM["theta_deaths"][k]
    bands.append({"horizon": "+%d" % (k + 1), "metric": "deaths",
                  "mu_pct": round(100 * (math.exp(mu) - 1), 2),
                  "cont_lo_pct": round(100 * (math.exp(mu - b) - 1), 1),
                  "cont_hi_pct": round(100 * (math.exp(mu + b) - 1), 1),
                  "peak_below_pct": round(100 * (math.exp(-th) - 1), 1),
                  "peak_below_rate": round(W_D * math.exp(-th)),
                  "reac_above_pct": round(100 * (math.exp(th) - 1), 1),
                  "reac_above_rate": round(W_D * math.exp(th)),
                  "median_rate": round(SIM["weekly_equiv_deaths"][k], 1)})
out["bands"] = bands
out["W_now"] = {"cases": W_C, "deaths": W_D}
out["Rt_proxy"] = SIM["Rt_proxy_gamma"]

# ---- Numbers <-> underreporting
imp = []
for k, h in enumerate(("+1", "+2", "+3", "+4")):
    cc = num[("cases", "cumulative", h)]["median"]
    dd = num[("deaths", "cumulative", h)]["median"]
    imp.append({"horizon": h, "cum_cases": cc, "cum_deaths": dd,
                "implied_true_cases": round(cc / rC), "implied_true_deaths": round(dd / rD),
                "implied_true_cfr": round((dd / rD) / (cc / rC), 4),
                "reported_cum_cfr": round(dd / cc, 4)})
out["implied_true"] = {"anchor": {"cases": A_C, "deaths": A_D,
                                  "implied_true_cases": round(A_C / rC),
                                  "implied_true_deaths": round(A_D / rD),
                                  "implied_true_cfr": round((A_D / rD) / (A_C / rC), 4),
                                  "reported_cum_cfr": round(A_D / A_C, 4)},
                       "horizons": imp,
                       "reporting_rate_cases": rC, "reporting_rate_deaths": rD,
                       "ascertainment_assumption": "stable in the mean "
                                                   "(ASCERT_DRIFT_MEAN_DAY = 0)"}
# the reported weekly death:case relationship
out["weekly_death_case"] = {
    "W_now_ratio": round(W_D / W_C, 4),
    "forecast_weekly_ratio": [round(SIM["weekly_equiv_deaths"][k] / SIM["weekly_equiv_cases"][k], 4)
                              for k in range(4)],
    "rD_over_rC": round(rD / rC, 4),
    "cumulative_rD_over_rC_from_3_4": round(UR["posterior"]["ratio_rD_over_rC"], 4),
    "current_week_rD_over_rC_implied": round(
        (SIM["weekly_equiv_deaths"][1] / SIM["weekly_equiv_cases"][1])
        / UR["posterior"]["cfr_true_median"], 4)}

# ---- Late reporting <-> underreporting
out["cohort_bridge"] = {m: {"reported_by_plus_k": UR["cohort_true_reported_by_k"][m],
                            "all_time_rate": UR["reporting_rate_quantiles"][m][9],
                            "share_of_ceiling": [round(UR["cohort_true_reported_by_k"][m][k]
                                                       / UR["reporting_rate_quantiles"][m][9], 3)
                                                 for k in range(4)]}
                        for m in ("cases", "deaths")}

# ---- Late reporting <-> numbers: how much of the +1 window is backfill of the cohort week
cohort_eventual_c = SIM["weekly_equiv_cases"][1]          # steady-state weekly reported flow
cohort_eventual_d = SIM["weekly_equiv_deaths"][1]
lr = UR["late_medians"]
out["backfill_in_plus1"] = {
    "cohort_eventual_reported_cases": round(cohort_eventual_c),
    "cohort_eventual_reported_deaths": round(cohort_eventual_d),
    "arriving_in_plus1_cases": round(cohort_eventual_c * lr["cases"]["late"][0]),
    "arriving_in_plus1_deaths": round(cohort_eventual_d * lr["deaths"]["late"][0]),
    "plus1_median_cases": num[("cases", "new", "+1")]["median"],
    "plus1_median_deaths": num[("deaths", "new", "+1")]["median"],
    "share_of_plus1_cases": round(cohort_eventual_c * lr["cases"]["late"][0]
                                  / num[("cases", "new", "+1")]["median"], 3),
    "share_of_plus1_deaths": round(cohort_eventual_d * lr["deaths"]["late"][0]
                                   / num[("deaths", "new", "+1")]["median"], 3)}

# ---- Spillover <-> the rest
out["spillover_links"] = {
    "anchor_week_cases_used": SPREAD["base"]["anchor_week_cases"],
    "frame_anchor_week_cases": FRAME["weeks"][-1]["cases"],
    "W_now_cases_in_numbers": W_C,
    "province_split_shared": SPREAD["allocation"]["province_cases_week"] == SIM["PROV_CASES"],
    "share_of_kappa": SPREAD["allocation"]["share_of_kappa"],
    "kappa_per_week": SPREAD["base"]["kappa"],
    "expected_imports_by_plus4": SPREAD["base"]["expected_imports_by_plus4"]}

(CODE / (TAG + "_coherence.json")).write_text(json.dumps(out, indent=1))

print("W_now cases %.1f deaths %.1f  Rt proxy %.3f" % (W_C, W_D, out["Rt_proxy"]))
print("\nturning-point bands (net change against now):")
print("%-7s %-3s %7s %18s %22s %22s %10s" %
      ("metric", "+k", "mu%", "continued_trend", "peak_decline below", "reacceleration above",
       "median"))
for b in bands:
    print("%-7s %-3s %+6.2f%%   %+6.1f%% .. %+6.1f%%   %+6.1f%% (%5d/wk)   %+6.1f%% (%5d/wk) %8.1f"
          % (b["metric"], b["horizon"], b["mu_pct"], b["cont_lo_pct"], b["cont_hi_pct"],
             b["peak_below_pct"], b["peak_below_rate"], b["reac_above_pct"],
             b["reac_above_rate"], b["median_rate"]))
print("\nimplied true counts (reporting rates %.3f cases / %.3f deaths):" % (rC, rD))
print("  anchor", out["implied_true"]["anchor"])
for r in imp:
    print("  ", r)
print("\nweekly death:case", json.dumps(out["weekly_death_case"]))
print("\ncohort bridge", json.dumps(out["cohort_bridge"]))
print("\nbackfill in +1", json.dumps(out["backfill_in_plus1"]))
print("\nspillover links", json.dumps(out["spillover_links"]))
