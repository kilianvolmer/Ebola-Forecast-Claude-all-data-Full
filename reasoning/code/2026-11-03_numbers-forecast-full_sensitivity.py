#!/usr/bin/env python3
"""
2026-11-03 numbers forecast -- sensitivity of the DETERMINISTIC central path to every
named judgement call.  Re-runs the central-path arithmetic of ..._model.py under
alternative settings; no simulation, so the numbers here are the artefact-free central
path, not the published medians.

Output: reasoning/code/2026-11-03_numbers-forecast-full_sensitivity.json
"""
import json, math, os, copy
import datetime as dt
ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
F = json.load(open(os.path.join(ROOT, "reasoning/code/2026-11-03_numbers-forecast-full_frame.json")))
K = json.load(open(os.path.join(ROOT, "reasoning/code/2026-11-03_numbers-forecast-full_kappacheck.json")))
S = json.load(open(os.path.join(ROOT, "reasoning/code/2026-11-03_numbers-forecast-full_sim.json")))

PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]
HZ = F["horizons"]; BD = [h["block_days"] for h in HZ]
ANC_C = F["anchor"]["cases"]; ANC_D = F["anchor"]["deaths"]
AW = F["kappa_blocks"][-1]["cases"]
pb = [b for b in F["prov_blocks"] if b["components"]][-4:]
CB = {p: [max(b["components"][p], 0.5) for b in pb] for p in PROVS}
AF = F["alignment_free_rate"]
BASE = {"TREND_WEIGHTS": (0.08, 0.15, 0.27, 0.50),
        "SHRINK": {"Ituri": 0.55, "North Kivu": 0.45, "Haut-Uele": 0.45,
                   "Tshopo": 0.20, "Other": 0.00},
        "PHI": {"Ituri": 0.90, "North Kivu": 0.86, "Haut-Uele": 0.85,
                "Tshopo": 0.85, "Other": 0.85},
        "RATE_BLEND_W": (1/3, 1/3, 1/3), "HALFWEEK": True, "DOW": True,
        "OTHER_FLOOR": 0.020, "FORCED_R": None,
        "KAPPA": K["summary"]["published_hedge"]["value_now"],
        "LAGW": (0.80, 0.20)}
_raw = F["dow_factor"]; _m = sum(_raw) / 7.0; dowf = [x / _m for x in _raw]

def ols_slope(v):
    n = len(v); xb = (n - 1) / 2.0
    ys = [math.log(x) for x in v]; yb = sum(ys) / n
    return sum((i - xb) * (y - yb) for i, y in enumerate(ys)) / sum((i - xb) ** 2 for i in range(n))

def dow_mult(h, on):
    if not on: return 1.0
    end = dt.date.fromisoformat(HZ[h]["date"])
    days = [end - dt.timedelta(days=j) for j in range(BD[h] - 1, -1, -1)]
    w = sum(dowf[(d.weekday() + 1) % 7] for d in days) / BD[h]
    return 1.0 + 0.5 * (w - 1.0)

def run(cfg):
    R = {}
    for p in PROVS:
        if cfg["FORCED_R"] is not None and p in cfg["FORCED_R"]:
            R[p] = cfg["FORCED_R"][p]; continue
        v = CB[p]
        parts = (math.log(v[3] / v[1]) / 2.0, ols_slope(v), AF[p]["log_per_week"])
        rhat = sum(w * x for w, x in zip(cfg["RATE_BLEND_W"], parts))
        r = cfg["SHRINK"][p] * rhat
        if p == "Other": r = max(r, cfg["OTHER_FLOOR"])
        R[p] = r
    L, lam = {}, {}
    for p in PROVS:
        r = R[p]
        lv = sum(w * (math.log(x) + r * k) for w, x, k in
                 zip(cfg["TREND_WEIGHTS"], CB[p], (3, 2, 1, 0)))
        L[p] = math.exp(lv)
        lam[p] = L[p] / ((1 - math.exp(-r)) / r) if (cfg["HALFWEEK"] and abs(r) > 1e-9) else L[p]
    cen, rr = [], dict(R)
    for h in range(4):
        dw = BD[h] / 7.0
        tot = 0.0
        for p in PROVS:
            r = rr[p]
            tot += (lam[p] * dw if abs(r) < 1e-9 else lam[p] * (math.exp(r * dw) - 1) / r) * dow_mult(h, cfg["DOW"])
            lam[p] *= math.exp(r * dw); rr[p] = r * (cfg["PHI"][p] ** dw)
        cen.append(tot)
    we = [cen[h] * 7.0 / BD[h] for h in range(4)]
    dcen, prev = [], float(AW)
    for h in range(4):
        lg = cfg["LAGW"][0] * we[h] + cfg["LAGW"][1] * prev
        dcen.append(cfg["KAPPA"] * lg * BD[h] / 7.0); prev = we[h]
    return {"new_cases": cen, "cum_cases": ANC_C + sum(cen),
            "new_deaths": dcen, "cum_deaths": ANC_D + sum(dcen),
            "L_total": sum(L.values()), "r": R}

def cfg_with(**kw):
    c = copy.deepcopy(BASE); c.update(kw); return c

base = run(BASE)
CASES = []
def add(name, alt, c):
    r = run(c)
    CASES.append({"judgement": name, "alternative": alt,
                  "new_cases_+4": r["new_cases"][3], "cum_cases_+4": r["cum_cases"],
                  "d_cum_cases_pct": 100 * (r["cum_cases"] / base["cum_cases"] - 1),
                  "cum_deaths_+4": r["cum_deaths"],
                  "d_cum_deaths_pct": 100 * (r["cum_deaths"] / base["cum_deaths"] - 1)})

for p in PROVS:
    v = CB[p]
    for alt, val in (("raw 2-block slope, unshrunk", math.log(v[3] / v[1]) / 2.0),
                     ("raw 4-block OLS slope, unshrunk", ols_slope(v)),
                     ("alignment-free, unshrunk", AF[p]["log_per_week"]),
                     ("flat 0.000", 0.0),
                     ("shrink 0 (no growth signal)", 0.0)):
        if alt == "shrink 0 (no growth signal)": continue
        add("%s rate" % p, alt, cfg_with(FORCED_R={p: val}))

for alt, val in (("14-day pace", math.log(F["paces"]["cases"][0]["recent"] /
                                          F["paces"]["cases"][0]["previous"]) / 2.0),
                 ("21-day pace", math.log(F["paces"]["cases"][1]["recent"] /
                                          F["paces"]["cases"][1]["previous"]) / 3.0),
                 ("28-day pace", math.log(F["paces"]["cases"][2]["recent"] /
                                          F["paces"]["cases"][2]["previous"]) / 4.0),
                 ("national log-linear, last 3 blocks", F["loglin_fits"]["3"]["slope_per_week"]),
                 ("national log-linear, last 4 blocks", F["loglin_fits"]["4"]["slope_per_week"]),
                 ("national log-linear, last 6 blocks", F["loglin_fits"]["6"]["slope_per_week"]),
                 ("national log-linear, last 8 blocks", F["loglin_fits"]["8"]["slope_per_week"]),
                 ("national log-linear, last 10 blocks", F["loglin_fits"]["10"]["slope_per_week"])):
    add("single national rate for every component", alt,
        cfg_with(FORCED_R={p: val for p in PROVS}))

add("TREND_WEIGHTS", "anchor week only (0,0,0,1)", cfg_with(TREND_WEIGHTS=(0.0, 0.0, 0.0, 1.0)))
add("TREND_WEIGHTS", "flat (0.25 each)", cfg_with(TREND_WEIGHTS=(0.25, 0.25, 0.25, 0.25)))
add("TREND_WEIGHTS", "as last round, 3 blocks (0,0.18,0.27,0.55)",
    cfg_with(TREND_WEIGHTS=(0.0, 0.18, 0.27, 0.55)))
add("damping phi", "none (phi = 1)", cfg_with(PHI={p: 1.0 for p in PROVS}))
add("damping phi", "hard (phi = 0.75)", cfg_with(PHI={p: 0.75 for p in PROVS}))
add("rate blend weights", "2-block slope only", cfg_with(RATE_BLEND_W=(1.0, 0.0, 0.0)))
add("rate blend weights", "4-block OLS only", cfg_with(RATE_BLEND_W=(0.0, 1.0, 0.0)))
add("rate blend weights", "alignment-free only", cfg_with(RATE_BLEND_W=(0.0, 0.0, 1.0)))
add("half-week calibration", "off", cfg_with(HALFWEEK=False))
add("day-of-week adjustment", "off", cfg_with(DOW=False))
for n in ("trailing_14d", "blend_30_35_35", "trailing_28d", "last5_mean",
          "anchor_block", "lagged_anchor", "expanding_mean"):
    add("kappa estimator", n, cfg_with(KAPPA=K["summary"][n]["value_now"]))
add("death lag weights", "1.00 / 0.00 (all same-day)", cfg_with(LAGW=(1.0, 0.0)))
add("death lag weights", "0.60 / 0.40", cfg_with(LAGW=(0.60, 0.40)))

# ---------------------------------------------------------------------------------
# Cross-check against a model with NO provincial structure at all: one level and one
# rate taken from a national log-linear fit to the CSV weekly blocks, pushed through the
# same block-integral / damping / day-of-week arithmetic.
# ---------------------------------------------------------------------------------
NATIONAL_ONLY = {}
for k, fit in F["loglin_fits"].items():
    r0 = fit["slope_per_week"]; lvl = fit["level_at_anchor"]
    lam0 = lvl / ((1 - math.exp(-r0)) / r0) if abs(r0) > 1e-9 else lvl
    cen, lam_, r_ = [], lam0, r0
    for h in range(4):
        dw = BD[h] / 7.0
        cen.append((lam_ * dw if abs(r_) < 1e-9 else lam_ * (math.exp(r_ * dw) - 1) / r_)
                   * dow_mult(h, True))
        lam_ *= math.exp(r_ * dw); r_ *= 0.88 ** dw          # one common damping
    NATIONAL_ONLY[k] = {"slope_per_week": r0, "level": lvl, "new_cases": cen,
                        "cum_cases_+4": ANC_C + sum(cen),
                        "ratio_to_mixture": [cen[h] / base["new_cases"][h] for h in range(4)]}

json.dump({"generated_by": "reasoning/code/2026-11-03_numbers-forecast-full_sensitivity.py",
           "base": base, "published_medians_cum_+4": {"cases": 12640, "deaths": 6262},
           "national_only_cross_check": NATIONAL_ONLY,
           "cases": CASES}, open(os.path.join(ROOT,
           "reasoning/code/2026-11-03_numbers-forecast-full_sensitivity.json"), "w"), indent=1)

print("BASE deterministic: new_cases %s" % [round(x, 1) for x in base["new_cases"]])
print("                    cum cases +4 %.0f  cum deaths +4 %.0f" % (base["cum_cases"], base["cum_deaths"]))
print()
print("%-44s %-38s %9s %10s %10s %9s" % ("judgement", "alternative", "+4 new", "+4 cum C", "dC%", "dD%"))
for c in CASES:
    print("%-44s %-38s %9.1f %10.0f %+9.2f %+9.2f"
          % (c["judgement"][:44], c["alternative"][:38], c["new_cases_+4"],
             c["cum_cases_+4"], c["d_cum_cases_pct"], c["d_cum_deaths_pct"]))
print()
print("national-only cross-check (no provincial structure):")
for k, v in sorted(NATIONAL_ONLY.items(), key=lambda kv: int(kv[0])):
    print("  %2s-block fit  slope %+.5f level %6.1f  path %s  cum+4 %6.0f  ratio %s"
          % (k, v["slope_per_week"], v["level"], [round(x, 1) for x in v["new_cases"]],
             v["cum_cases_+4"], [round(x, 3) for x in v["ratio_to_mixture"]]))
