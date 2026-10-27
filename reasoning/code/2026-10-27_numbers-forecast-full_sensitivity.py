#!/usr/bin/env python3
"""
2026-10-27 numbers forecast -- STEP 4: SENSITIVITY.

How far the DETERMINISTIC central path moves under each alternative setting of every
named judgement call.  The bands are unchanged by these; only the central path moves.
"""
import json, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SIM  = json.load(open(os.path.join(ROOT, "reasoning/code/2026-10-27_numbers-forecast-full_sim.json")))
FRM  = json.load(open(os.path.join(ROOT, "reasoning/code/2026-10-27_numbers-forecast-full_frame.json")))
OUT  = os.path.join(ROOT, "reasoning/code/2026-10-27_numbers-forecast-full_sensitivity.json")

PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]
P  = SIM["parameters"]
CB = SIM["component_blocks"]; BD = SIM["block_days"]; DM = SIM["dow_multiplier"]
ANCHOR_C, ANCHOR_D = SIM["anchor"]["cases"], SIM["anchor"]["deaths"]

def central_path(R, TW=None, PHI=None, halfweek=True, dow=None):
    TW  = TW  or P["TREND_WEIGHTS"]
    PHI = PHI or P["PHI"]
    dow = dow if dow is not None else DM
    L = {p: math.exp(sum(w * (math.log(v) + R[p] * k)
                         for w, v, k in zip(TW, CB[p], (2, 1, 0)))) for p in PROVS}
    lam = {p: (L[p] / ((1 - math.exp(-R[p])) / R[p]) if (halfweek and abs(R[p]) > 1e-12) else L[p])
           for p in PROVS}
    rr = dict(R); out = []
    for h, bd in enumerate(BD):
        dw = bd / 7.0; tot = 0.0
        for p in PROVS:
            r = rr[p]
            v = (lam[p] * (math.exp(r * dw) - 1) / r) if abs(r) > 1e-12 else lam[p] * dw
            tot += v * dow[h]
            lam[p] *= math.exp(r * dw)
            rr[p]  *= PHI[p] ** dw
        out.append(tot)
    return out, sum(L.values()), sum(L[p] * R[p] for p in PROVS) / sum(L.values())

def cum4(path):
    return ANCHOR_C + sum(path)

base_path, base_L, base_mix = central_path(P["CENTRAL_R"])
BASE4 = cum4(base_path)

rows = [("--", "as published", base_path, base_L, base_mix)]
RD = SIM["rate_derivation"]

for p in PROVS:
    for label, val in (("raw 2-block slope", RD[p]["two_block_slope"]),
                       ("alignment-free slope", RD[p]["alignment_free"]),
                       ("unshrunk r_hat", RD[p]["r_hat"]),
                       ("flat 0.000", 0.0)):
        R = dict(P["CENTRAL_R"]); R[p] = val
        pa, L, mx = central_path(R)
        rows.append((f"{p} rate", label, pa, L, mx))

# one national rate, no mixture at all
paces = {f"{q['days']}-day pace": q["log_per_week"] for q in FRM["paces"]["cases"] if q}
fits  = {k: v["cases_slope"] for k, v in FRM["loglin_fits"].items()}
for label, r in list(paces.items()) + [(f"log-linear {k}", v) for k, v in fits.items()]:
    R = {p: r for p in PROVS}
    pa, L, mx = central_path(R)
    rows.append(("single national rate", label, pa, L, mx))

for label, tw in (("anchor week only (0,0,1)", (0.0, 0.0, 1.0)),
                  ("equal thirds", (1/3, 1/3, 1/3)),
                  ("as last round (0.20,0.30,0.50)", (0.20, 0.30, 0.50)),
                  ("heavier on anchor (0.10,0.20,0.70)", (0.10, 0.20, 0.70))):
    pa, L, mx = central_path(P["CENTRAL_R"], TW=tw)
    rows.append(("TREND_WEIGHTS", label, pa, L, mx))

for label, phiv in (("none (phi=1)", 1.00), ("0.80 everywhere", 0.80),
                    ("0.95 everywhere", 0.95)):
    pa, L, mx = central_path(P["CENTRAL_R"], PHI={p: phiv for p in PROVS})
    rows.append(("damping phi", label, pa, L, mx))

pa, L, mx = central_path(P["CENTRAL_R"], halfweek=False)
rows.append(("half-week calibration", "off", pa, L, mx))
pa, L, mx = central_path(P["CENTRAL_R"], dow=[1.0, 1.0, 1.0, 1.0])
rows.append(("day-of-week adjustment", "off", pa, L, mx))
raw_dow = FRM["dow_factor"]; m = sum(raw_dow) / 7.0
end = dt.date(2026, 11, 1)
full = sum(raw_dow[((end - dt.timedelta(days=j)).weekday() + 1) % 7] / m for j in range(7, -1, -1)) / 8
pa, L, mx = central_path(P["CENTRAL_R"], dow=[full, 1.0, 1.0, 1.0])
rows.append(("day-of-week adjustment", "unshrunk (full raw factor)", pa, L, mx))

# kappa alternatives -> +4 cumulative deaths on the deterministic path
K = SIM["kappa"]
def deaths_path(path, kappa):
    prev = SIM["national_blocks"][-1]; tot = 0.0; out = []
    for h, bd in enumerate(BD):
        we = path[h] / bd * 7.0
        d = kappa * (P["LAG_W"][0] * we + P["LAG_W"][1] * prev) * (bd / 7.0)
        out.append(d); tot += d; prev = we
    return out, ANCHOR_D + tot
kappa_alts = {"as published (blend)": K["base"], "lagged-anchor only": K["lagged_anchor"],
              "28-day trailing only": K["trailing_28d"],
              "last-5-block mean only": K["mean_last5_blocks"],
              "anchor block only": 280 / 509,
              "as last round (0.47127)": 0.47127}
kappa_rows = {k: deaths_path(base_path, v)[1] for k, v in kappa_alts.items()}

res = {"base_cum4_cases": BASE4, "base_path": base_path, "base_L": base_L,
       "base_mix": base_mix,
       "rows": [{"call": a, "alt": b, "block4": pa[3], "cum4": cum4(pa), "L": L, "mix_r": mx,
                 "pct_change": 100 * (cum4(pa) - BASE4) / BASE4} for a, b, pa, L, mx in rows],
       "kappa_alternatives": kappa_rows}
json.dump(res, open(OUT, "w"), indent=1)

print(f"published deterministic +4 cumulative cases = {BASE4:.0f} "
      f"(central path {[round(x,1) for x in base_path]}, L={base_L:.2f}, mix={base_mix:+.5f})")
print(f"{'judgement call':26s} {'alternative':34s} {'+4 block':>9s} {'+4 cum':>8s} {'change':>8s}")
for r in res["rows"]:
    print(f"{r['call']:26s} {r['alt']:34s} {r['block4']:9.1f} {r['cum4']:8.0f} "
          f"{r['pct_change']:+7.2f}%")
print("\nkappa alternatives -> +4 cumulative confirmed deaths (deterministic):")
for k, v in kappa_rows.items():
    print(f"  {k:28s} {v:8.0f}  ({100*(v-kappa_rows['as published (blend)'])/kappa_rows['as published (blend)']:+.2f}%)")
print("\nwrote", OUT)
