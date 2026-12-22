#!/usr/bin/env python3
"""Derived read-outs quoted in reasoning/2026-12-22_all-forecast-full.md:
the turning-point bands expressed as NET level changes of the weekly rate against W_now,
the Rt proxies implied by each look-back slope, and the interval-width table.
Reads only the frame and the simulation diagnostics produced by the other scripts."""
import json, math, os
ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG  = "2026-12-22_all-forecast-full"
FR  = json.load(open(os.path.join(CODE, TAG + "_frame.json")))
SIM = json.load(open(os.path.join(CODE, TAG + "_sim.json")))
P   = SIM["params"]

TG = 15.3   # gamma generation time, mean 15.3 d (New Microbes and New Infections, 2026-06-12)
def Rt(pct_per_wk):
    return math.exp(math.log(1 + pct_per_wk / 100.0) / 7.0 * TG)

out = {"Rt_proxy": {}, "halving_weeks": {}, "bands": {}, "width90_over_median":
       SIM["width90_over_median"], "reporting_multiplier_mean": SIM["reporting_multiplier_mean"]}
out["Rt_proxy"]["central"] = Rt(SIM["growth"]["g_central_pct_wk"])
for n, d in FR["slopes"].items():
    if d["cases"] is not None:
        out["Rt_proxy"][n + "_cases"] = Rt(d["cases"])
g = SIM["growth"]["g_central_log_wk"]
out["halving_weeks"]["central"] = (math.log(0.5) / g) if g < 0 else None
out["doubling_weeks_3wk_cases"] = math.log(2) / math.log(1 + FR["slopes"]["3wk"]["cases"] / 100.0)

for metric, mus in (("cases", SIM["mu_cases"]), ("deaths", SIM["mu_deaths"])):
    U = FR["U_cases"] if metric == "cases" else FR["U_deaths"]
    rows = []
    for k in range(4):
        b  = max(P["BAND_A"] + P["BAND_B"] * (k + 1), P["U_FLOOR_FRAC"] * U)
        th = max(P["THETA_A"] + P["THETA_B"] * (k + 1), P["U_FLOOR_FRAC"] * U)
        mu = mus[k]
        pct = lambda x: 100 * (math.exp(x) - 1)
        rows.append(dict(k=k + 1, mu=round(mu, 4), b=round(b, 4), theta=round(th, 4),
                         continued=[round(pct(mu - b), 1), round(pct(mu + b), 1)],
                         peak_below=round(pct(min(mu - b, -th)), 1),
                         reacc_above=round(pct(max(mu + b, th)), 1),
                         plateau_lower_side_empty=(mu - b) <= -th,
                         U_floor_binds=(P["U_FLOOR_FRAC"] * U) > (P["BAND_A"] + P["BAND_B"] * (k + 1))))
    out["bands"][metric] = rows

json.dump(out, open(os.path.join(CODE, TAG + "_bands.json"), "w"), indent=1)
print("Rt proxy (Tg=%.1f d):" % TG)
for k, v in out["Rt_proxy"].items():
    print("   %-14s %.4f" % (k, v))
print("halving time at the central growth: %s weeks" %
      (round(out["halving_weeks"]["central"], 1) if out["halving_weeks"]["central"] else "n/a"))
print("doubling time at the 3-week case slope: %.1f weeks" % out["doubling_weeks_3wk_cases"])
for metric in ("cases", "deaths"):
    print("\n%s bands (net change of the weekly rate vs W_now):" % metric)
    for r in out["bands"][metric]:
        print("  +%d  mu %+.4f b %.3f th %.3f | continued %s | peak below %+.1f%% | "
              "reacc above %+.1f%% | lower plateau side empty: %s | U floor binds: %s"
              % (r["k"], r["mu"], r["b"], r["theta"], r["continued"], r["peak_below"],
                 r["reacc_above"], r["plateau_lower_side_empty"], r["U_floor_binds"]))
print("\nreporting multiplier means", [round(x, 4) for x in out["reporting_multiplier_mean"]])
print("90% width / median cases ", [round(x, 3) for x in out["width90_over_median"]["cases"]])
print("90% width / median deaths", [round(x, 3) for x in out["width90_over_median"]["deaths"]])
