#!/usr/bin/env python3
"""Self-check of forecasts/underreporting/2026-08-11_full.csv (+ prior calibration and a
one-at-a-time sensitivity sweep quoted in the reasoning file)."""
import csv, math, random, statistics as st
from collections import defaultdict

CSV = "/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/underreporting/2026-08-11_full.csv"
HDR = ["forecast_date", "anchor_date", "country", "metric", "quantity",
       "median", "lo50", "hi50", "lo90", "hi90"]
ok = True


def chk(cond, msg):
    global ok
    print(("PASS  " if cond else "FAIL  ") + msg)
    ok = ok and cond


rows = list(csv.reader(open(CSV)))
chk(rows[0] == HDR, f"header exactly {','.join(HDR)}")
chk(not any(c in rows[0] for c in ("horizon", "days_from_anchor")),
    "no horizon / days_from_anchor column (present-state nowcast)")
body = [dict(zip(HDR, r)) for r in rows[1:]]
chk(len(body) == 12, f"12 data rows (2 countries x 2 metrics x 3 quantities); got {len(body)}")

per_country = defaultdict(int)
for r in body:
    per_country[r["country"]] += 1
chk(all(v == 6 for v in per_country.values()),
    f"6 rows per country: {dict(per_country)}")
chk({r["metric"] for r in body} == {"cases", "deaths"}, "metric in {cases, deaths}")
chk({r["quantity"] for r in body} == {"reporting_rate", "underreporting_rate",
                                      "underreporting_factor"}, "quantity set correct")
chk({r["forecast_date"] for r in body} == {"2026-08-11"}, "forecast_date = 2026-08-11 on all rows")

# --- ranges, ordering, decimals ------------------------------------------------------------------
KEYS = ["lo90", "lo50", "median", "hi50", "hi90"]
for r in body:
    tag = f'{r["country"]}/{r["metric"]}/{r["quantity"]}'
    v = [float(r[k]) for k in KEYS]
    chk(all(v[i] <= v[i + 1] for i in range(4)),
        f"ordering lo90<=lo50<=median<=hi50<=hi90 :: {tag}")
    if r["quantity"] == "reporting_rate":
        chk(all(0.0 < x <= 1.0 for x in v), f"reporting_rate in (0,1] :: {tag}")
        chk(float(r["median"]) < 1.0, f"reporting_rate median != 1.0 :: {tag}")
    elif r["quantity"] == "underreporting_rate":
        chk(all(0.0 <= x < 1.0 for x in v), f"underreporting_rate in [0,1) :: {tag}")
    else:
        chk(all(x >= 1.0 for x in v), f"underreporting_factor >= 1 :: {tag}")
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    chk(all(len(r[k].split(".")[1]) == dp for k in KEYS), f"{dp} dp on every value :: {tag}")

# --- cross-quantity coherence, tails flipped -----------------------------------------------------
by = {(r["country"], r["metric"], r["quantity"]): r for r in body}
FLIP = {"median": "median", "lo50": "hi50", "hi50": "lo50", "lo90": "hi90", "hi90": "lo90"}
for (country, metric) in {(r["country"], r["metric"]) for r in body}:
    rr = by[(country, metric, "reporting_rate")]
    ur = by[(country, metric, "underreporting_rate")]
    uf = by[(country, metric, "underreporting_factor")]
    for k in KEYS:
        p = float(rr[k])
        chk(abs(float(ur[FLIP[k]]) - (1.0 - p)) < 5e-4,
            f"underreporting_rate[{FLIP[k]}] == 1-reporting_rate[{k}] :: {country}/{metric}")
        chk(abs(float(uf[FLIP[k]]) - 1.0 / p) < 5e-3,
            f"underreporting_factor[{FLIP[k]}] == 1/reporting_rate[{k}] :: {country}/{metric}")

# --- per-country / per-metric differentiation ----------------------------------------------------
meds = {(r["country"], r["metric"]): float(r["median"])
        for r in body if r["quantity"] == "reporting_rate"}
chk(meds[("DRC", "cases")] != meds[("DRC", "deaths")], "DRC cases != DRC deaths")
chk(meds[("Uganda", "cases")] != meds[("Uganda", "deaths")], "Uganda cases != Uganda deaths")
chk(meds[("DRC", "cases")] != meds[("Uganda", "cases")], "DRC cases != Uganda cases")
chk(meds[("DRC", "cases")] < meds[("DRC", "deaths")],
    "DRC: cases worse ascertained than deaths (mechanism: deaths ride the alert/SDB pipeline)")
chk(meds[("Uganda", "cases")] > meds[("Uganda", "deaths")],
    "Uganda: ordering reverses (WHO's 1 probable death is 1/3 of a 3-death total)")
chk(meds[("Uganda", "cases")] > meds[("DRC", "cases")], "Uganda ascertains cases better than DRC")

# --- anchors trace to the in-repo series ---------------------------------------------------------
drc = [r for r in csv.DictReader(open(
    "/home/user/Ebola-Forecast-Claude-all-data-Full/data/processed/DRC_numerical_data_daily.csv"))]
last = [r for r in drc if r["national_cumulative_confirmed_cases"] == "4209"][0]
chk(last["date"] == "2026-08-08", "DRC anchor 2026-08-08 is the latest reliable in-repo row")
chk({r["anchor_date"] for r in body if r["country"] == "DRC"} == {"2026-08-08"},
    "DRC anchor_date = 2026-08-08 on all DRC rows")
ug = list(csv.DictReader(open("/home/user/Ebola-Forecast-Claude-all-data-Full/data/processed/"
                              "uganda/numerical_data_uganda_numerical_values.csv")))[-1]
chk(ug["date"] == "2026-07-28" and ug["cumulative_confirmed_cases"] == "20"
    and ug["cumulative_deaths"] == "2", "Uganda anchor 2026-07-28 = 20 cases / 2 deaths in-repo")
chk({r["anchor_date"] for r in body if r["country"] == "Uganda"} == {"2026-07-28"},
    "Uganda anchor_date = 2026-07-28 on all Uganda rows")

# ================================================================================================
# prior calibration: the split-normal must reproduce median and BOTH stated 90% bounds
# ================================================================================================
print("\n--- prior calibration (split-normal honours all three elicited numbers) ---")
Z95 = 1.6448536269514722


def logitnorm(m, lo, hi):
    lg = lambda x: math.log(x / (1 - x)); mu = lg(m)
    return mu, (mu - lg(lo)) / Z95, (lg(hi) - mu) / Z95


def dl(p):
    mu, sl, sh = p; u = random.gauss(0, 1)
    return 1 / (1 + math.exp(-(mu + u * (sl if u < 0 else sh))))


random.seed(11)
SPEC = {"f": (0.67, 0.58, 0.75), "rho_etc": (0.96, 0.90, 0.993), "rho_out": (0.59, 0.44, 0.76),
        "resid": (0.925, 0.85, 0.99), "pre_D": (0.965, 0.930, 0.990),
        "pre_C": (0.970, 0.940, 0.995), "c_true": (0.38, 0.28, 0.50),
        "cfr_u": (0.15, 0.04, 0.35), "p_prob": (0.70, 0.30, 0.96)}
n = 200_000
for nm, (m, lo, hi) in SPEC.items():
    v = sorted(dl(logitnorm(m, lo, hi)) for _ in range(n))
    got = (v[n // 2], v[int(0.05 * n)], v[int(0.95 * n)])
    good = all(abs(a - b) < 0.006 for a, b in zip(got, (m, lo, hi)))
    chk(good, f"{nm:8s} spec (med,q05,q95)=({m},{lo},{hi})  got "
              f"({got[0]:.3f},{got[1]:.3f},{got[2]:.3f})")

# ================================================================================================
# one-at-a-time sensitivity on the DRC case factor (quoted in the reasoning file)
# ================================================================================================
print("\n--- DRC sensitivity: one-at-a-time swings in the dominant levers ---")


def drc_medians(c_true=0.38, cfr_adj=0.499, f=0.67, rho_out=0.59, resid=0.925,
                pre_D=0.965, pre_C=0.970, use_who=True):
    """Deterministic median-arithmetic version (no MC) for a transparent sensitivity table."""
    rD = ((1 - f) * 0.96 + f * rho_out) * resid * pre_D
    rC = c_true / cfr_adj * rD * (pre_C / pre_D)
    if use_who:            # crude one-step pull toward the WHO 2-4x centre, matching the MC shift
        rC = rC * (0.4404 / 0.4809)
    return rC, rD


base_C, base_D = drc_medians()
print(f"{'scenario':44s} {'rho_C':>7} {'factor_C':>9} {'rho_D':>7} {'factor_D':>9}")
print(f"{'BASE':44s} {base_C:7.3f} {1/base_C:9.2f} {base_D:7.3f} {1/base_D:9.2f}")
for label, kw in [
        ("c_true 0.28 (benchmark floor)", dict(c_true=0.28)),
        ("c_true 0.50 (benchmark ceiling)", dict(c_true=0.50)),
        ("CFR_adj 0.481 (3-day delay)", dict(cfr_adj=0.481)),
        ("CFR_adj 0.560 (10-day delay)", dict(cfr_adj=0.560)),
        ("f 0.58 (outside-network share, low)", dict(f=0.58)),
        ("f 0.75 (outside-network share, high)", dict(f=0.75)),
        ("rho_out 0.44 (swab floor)", dict(rho_out=0.44)),
        ("rho_out 0.76 (all alerts swabbed)", dict(rho_out=0.76)),
        ("no pre-declaration block (pre=1)", dict(pre_D=1.0, pre_C=1.0)),
        ("WHO multiplier dropped entirely", dict(use_who=False))]:
    c, d = drc_medians(**kw)
    print(f"{label:44s} {c:7.3f} {1/c:9.2f} {d:7.3f} {1/d:9.2f}")

print("\n" + ("ALL CHECKS PASSED" if ok else "*** SOME CHECKS FAILED ***"))
