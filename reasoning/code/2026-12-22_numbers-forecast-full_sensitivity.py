#!/usr/bin/env python3 -I
"""
Prices every judgement of the 2026-12-22 round: re-runs the central path and a
smaller simulation under alternative settings and reports how far the published
answer moves.  Writes ..._sensitivity.json
"""
import json, math, os, importlib.util, statistics

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
MODP = os.path.join(ROOT, "reasoning/code/2026-12-22_numbers-forecast-full_model.py")
OUT  = os.path.join(ROOT, "reasoning/code/2026-12-22_numbers-forecast-full_sensitivity.json")
SIM  = os.path.join(ROOT, "reasoning/code/2026-12-22_numbers-forecast-full_sim.json")

spec = importlib.util.spec_from_file_location("m", MODP)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

N = 60_000
frame = json.load(open(m.FRAME))
sim = json.load(open(SIM))
sc = sim["scalars"]
BASE = dict(rate_scale=sc["rate_scale"], noise_scale=sc["noise_scale"],
            kappa_scale=sc["kappa_scale"], dnoise_scale=sc["dnoise_scale"])
kv = frame["kappa"]["values_now"]


def run(**over):
    mdl = m.Model(frame, **over)
    C, D, _ = mdl.simulate(N, m.SEED + 5, BASE["rate_scale"], BASE["noise_scale"],
                           BASE["kappa_scale"], BASE["dnoise_scale"])
    res = {}
    for name, X, a in (("cases", C, mdl.anchor_cases), ("deaths", D, mdl.anchor_deaths)):
        run_ = [a] * N
        med_new, med_cum, q05, q95 = [], [], [], []
        for h in range(4):
            run_ = [run_[i] + X[h][i] for i in range(N)]
            sx = sorted(X[h])
            med_new.append(statistics.median(X[h]))
            med_cum.append(statistics.median(run_))
            q05.append(m.quantile(sx, 0.05)); q95.append(m.quantile(sx, 0.95))
        res[name] = {"new": med_new, "cum": med_cum, "q05": q05, "q95": q95}
    return res


base = run()
rows = {}
scen = {
    "kappa = last (0.5515)":            dict(KAPPA=kv["last"]),
    "kappa = mean2 (0.5676)":           dict(KAPPA=kv["mean2"]),
    "kappa = mean3 (0.5909)":           dict(KAPPA=kv["mean3"]),
    "kappa = mean6 (0.5585)":           dict(KAPPA=kv["mean6"]),
    "kappa = pooled6 (0.5573)":         dict(KAPPA=kv["pooled6"]),
    "kappa = all (0.5243)":             dict(KAPPA=kv["all"]),
    "kappa = 2026-12-15 value 0.60788": dict(KAPPA=0.60788),
    "no conditional level adjust":      dict(LEVEL=frame["level"]["level"]),
    "level = anchor block (408)":       dict(LEVEL=frame["blocks"][0]["cases"]),
    "level = 6-block mean (448.0)":     dict(LEVEL=frame["level"]["other_level_estimators"]["mean_6_blocks"]),
    "level = 14-day pace":              dict(LEVEL=frame["level"]["other_level_estimators"]["pace_14d_weekly"]),
    "RATE_SHRINK = 0.00":               dict(CARRIED_RATE=0.0),
    "RATE_SHRINK = 0.30":               dict(CARRIED_RATE=frame["rate"]["mean_rhat_per_week"] * 0.30),
    "RATE_SHRINK = 1.00":               dict(CARRIED_RATE=frame["rate"]["mean_rhat_per_week"]),
    "DOW_SHRINK = 0.0":                 dict(DOW_SHRINK=0.0),
    "DOW_SHRINK = 1.0":                 dict(DOW_SHRINK=1.0),
    "re-centring OFF":                  dict(RECENTRE=False),
    "19 Dec day NOT used":              dict(USE_OBSERVED_DAY1=False),
    "holiday dip imposed centrally":    dict(HOLIDAY_CENTRAL=(0.98, 0.97, 0.99, 1.0)),
    "A1 off":                           dict(A1_P=0.0),
    "A1 p=0.50":                        dict(A1_P=0.50),
    "A2 off":                           dict(A2_P=(0, 0, 0, 0)),
    "A2 doubled":                       dict(A2_P=(0.14, 0.18, 0.12, 0.12)),
    "A3/A4 off":                        dict(A3_P=0.0, A4_P=0.0),
    "A5 off":                           dict(A5_P=(0, 0, 0, 0)),
    "A6 off":                           dict(A6_P=0.0),
    "A6 p=0.80":                        dict(A6_P=0.80),
    "A8 off":                           dict(A8_P=0.0),
    "A8 p=0.60":                        dict(A8_P=0.60),
    "A9 off":                           dict(A9_P=0.0),
    "A10 off":                          dict(A10_P=(0, 0, 0, 0)),
    "A10 doubled":                      dict(A10_P=(0.60, 0.60, 0.30, 0.20)),
    "A11 off":                          dict(A11_P=0.0),
    "SAME_BLOCK_CENTRE_FRACTION = 0.0": dict(SAME_BLOCK_CENTRE_FRACTION=0.0),
    "SAME_BLOCK_CENTRE_FRACTION = 1.0": dict(SAME_BLOCK_CENTRE_FRACTION=1.0),
    "DAMP_PHI = 1.0 (no damping)":      dict(DAMP_PHI=1.0),
    "DAMP_PHI = 0.70":                  dict(DAMP_PHI=0.70),
}
for name, over in scen.items():
    r = run(**over)
    rows[name] = {
        "cases_cum_+4": r["cases"]["cum"][3],
        "cases_cum_+4_pct": 100 * (r["cases"]["cum"][3] / base["cases"]["cum"][3] - 1),
        "deaths_cum_+4": r["deaths"]["cum"][3],
        "deaths_cum_+4_pct": 100 * (r["deaths"]["cum"][3] / base["deaths"]["cum"][3] - 1),
        "cases_new_+1": r["cases"]["new"][0],
        "cases_new_+1_pct": 100 * (r["cases"]["new"][0] / base["cases"]["new"][0] - 1),
        "deaths_new_+1": r["deaths"]["new"][0],
        "deaths_new_+1_pct": 100 * (r["deaths"]["new"][0] / base["deaths"]["new"][0] - 1),
        "deaths_new_+4_pct": 100 * (r["deaths"]["new"][3] / base["deaths"]["new"][3] - 1),
        "cases_new_+4_pct": 100 * (r["cases"]["new"][3] / base["cases"]["new"][3] - 1),
        "cases_new_+1_lo90_pct": 100 * (r["cases"]["q05"][0] / base["cases"]["q05"][0] - 1),
        "cases_new_+4_hi90_pct": 100 * (r["cases"]["q95"][3] / base["cases"]["q95"][3] - 1),
        "cases_new_+4_lo90_pct": 100 * (r["cases"]["q05"][3] / base["cases"]["q05"][3] - 1),
        "deaths_new_+4_hi90_pct": 100 * (r["deaths"]["q95"][3] / base["deaths"]["q95"][3] - 1),
    }

json.dump({"base": base, "scenarios": rows, "n_paths": N}, open(OUT, "w"),
          indent=1, default=str)
hdr = ("scenario", "casC+4", "dthC+4", "casN+1", "dthN+1", "casN+4", "dthN+4",
       "cN1lo90", "cN4lo90", "cN4hi90", "dN4hi90")
print("%-34s" % hdr[0] + "".join("%9s" % h for h in hdr[1:]))
print("%-34s %8.0f %8.0f %8.0f %8.0f" % ("BASE(levels)", base["cases"]["cum"][3],
      base["deaths"]["cum"][3], base["cases"]["new"][0], base["deaths"]["new"][0]))
for k, v in rows.items():
    print("%-34s" % k + "".join("%+8.2f%%" % v[c] for c in (
        "cases_cum_+4_pct", "deaths_cum_+4_pct", "cases_new_+1_pct",
        "deaths_new_+1_pct", "cases_new_+4_pct", "deaths_new_+4_pct",
        "cases_new_+1_lo90_pct", "cases_new_+4_lo90_pct",
        "cases_new_+4_hi90_pct", "deaths_new_+4_hi90_pct")))
