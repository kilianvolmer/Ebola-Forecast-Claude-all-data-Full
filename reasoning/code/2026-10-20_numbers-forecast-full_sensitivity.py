#!/usr/bin/env python3
"""
2026-10-20 numbers forecast -- STEP 3: SENSITIVITY.

How far the DETERMINISTIC CENTRAL PATH (and hence the median) moves under each
alternative setting of every named judgement call.  The bands are unchanged.
Deterministic only -- no simulation -- so it is exact and fast.
"""
import json, math, os

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
F = json.load(open(os.path.join(ROOT, "reasoning/code/2026-10-20_numbers-forecast-full_frame.json")))
S = json.load(open(os.path.join(ROOT, "reasoning/code/2026-10-20_numbers-forecast-full_sim.json")))
P = S["parameters"]
PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]
BLOCK_DAYS = [h["block_days"] for h in F["horizons"]]
ANCHOR_C = F["anchor"]["cases"]
COMP = S["component_blocks"]

def central(trend_w, cr, phi, halfweek=True):
    L, lam = {}, {}
    for p in PROVS:
        r = cr[p]
        lv = sum(w * (math.log(v) + r * k) for w, v, k in zip(trend_w, COMP[p], (2, 1, 0)))
        L[p] = math.exp(lv)
        lam[p] = L[p] / ((1 - math.exp(-r)) / r) if (halfweek and abs(r) > 1e-9) else L[p]
    out, cum = [], ANCHOR_C
    rr = dict(cr)
    for bd in BLOCK_DAYS:
        dw = bd / 7.0
        tot = 0.0
        for p in PROVS:
            r = rr[p]
            tot += lam[p] * ((math.exp(r * dw) - 1) / r if abs(r) > 1e-9 else dw)
            lam[p] *= math.exp(r * dw)
            rr[p] *= phi[p] ** dw
        out.append(tot); cum += tot
    return out, cum, sum(L.values())

BASE_W   = tuple(P["TREND_WEIGHTS"])
BASE_R   = dict(P["CENTRAL_R"])
BASE_PHI = dict(P["PHI"])
b_path, b_cum, b_L = central(BASE_W, BASE_R, BASE_PHI)

def show(label, w=BASE_W, cr=None, phi=None, halfweek=True):
    cr = cr or BASE_R; phi = phi or BASE_PHI
    path, cum, L = central(w, cr, phi, halfweek)
    print(f"  {label:58s} L={L:6.1f}  +4 block={path[-1]:6.1f}  +4 cum={cum:8.0f}  "
          f"({(cum - b_cum) / b_cum * 100:+5.2f}%)")

print(f"as published: L={b_L:.1f}  central path={[round(x,1) for x in b_path]}  +4 cum={b_cum:.0f}")
print("\n-- component rates ------------------------------------------------------------")
alts = {
 "Ituri": [("1-week log ratio +0.080", math.log(COMP['Ituri'][2]/COMP['Ituri'][1])),
           ("2-week slope", math.log(COMP['Ituri'][2]/COMP['Ituri'][0])/2),
           ("flat 0.000", 0.0), ("national 8-block -0.0273", -0.0273),
           ("national 10-block -0.0339", -0.0339)],
 "North Kivu": [("1-week log ratio", math.log(COMP['North Kivu'][2]/COMP['North Kivu'][1])),
           ("2-week slope", math.log(COMP['North Kivu'][2]/COMP['North Kivu'][0])/2),
           ("flat 0.000", 0.0), ("rising +0.060 (MSF/WHO qualitative)", 0.060)],
 "Haut-Uele": [("1-week log ratio", math.log(COMP['Haut-Uele'][2]/COMP['Haut-Uele'][1])),
           ("2-week slope", math.log(COMP['Haut-Uele'][2]/COMP['Haut-Uele'][0])/2),
           ("flat 0.000", 0.0)],
 "Tshopo": [("1-week log ratio", math.log(COMP['Tshopo'][2]/COMP['Tshopo'][1])),
           ("flat 0.000", 0.0)],
}
for p, lst in alts.items():
    for lab, v in lst:
        cr = dict(BASE_R); cr[p] = v
        show(f"{p} r = {v:+.4f}  [{lab}]", cr=cr)

print("\n-- level construction ---------------------------------------------------------")
for lab, w in [("anchor week only (0,0,1)", (0.0, 0.0, 1.0)),
               ("equal thirds", (1/3, 1/3, 1/3)),
               ("as published (0.20,0.30,0.50)", BASE_W),
               ("heavier on the anchor week (0.10,0.25,0.65)", (0.10, 0.25, 0.65))]:
    show(f"TREND_WEIGHTS {lab}", w=w)

print("\n-- damping --------------------------------------------------------------------")
for lab, v in [("none (phi=1)", 1.00), ("0.80 everywhere", 0.80), ("0.95 everywhere", 0.95)]:
    show(f"PHI {lab}", phi={p: v for p in PROVS})
show("HALFWEEK_CALIBRATION off", halfweek=False)

print("\n-- a single national rate instead of the provincial mixture -------------------")
for lab, v in [("14-day pace +0.0435", 0.0435), ("21-day pace +0.0014", 0.0014),
               ("28-day pace -0.0417", -0.0417), ("8-block fit -0.0273", -0.0273),
               ("mixture rate as published", S["mixture_r"]), ("flat 0.000", 0.0)]:
    show(f"all components r = {v:+.4f}  [{lab}]", cr={p: v for p in PROVS})

print("\n-- kappa (deaths) --------------------------------------------------------------")
K = S["kappa"]
dw = [bd / 7.0 for bd in BLOCK_DAYS]
anchor_week = F["kappa_blocks"][-1]["cases"]
def deaths_path(kappa):
    prev = anchor_week; out = []
    for h, c in enumerate(b_path):
        we = c / BLOCK_DAYS[h] * 7
        out.append(kappa * (P["LAG_W"][0] * we + P["LAG_W"][1] * prev) * dw[h])
        prev = we
    return out
for lab, k in [("as published (blend)", K["base"]), ("lagged-anchor only", K["lagged_anchor"]),
               ("28-day trailing only", K["trailing_28d"]), ("last-5-block mean only", K["mean_last5_blocks"]),
               ("anchor block only 221/486", F["kappa_blocks"][-1]["kappa"])]:
    dp = deaths_path(k)
    print(f"  kappa={k:.5f} [{lab:26s}]  deaths blocks={[round(x) for x in dp]}  "
          f"+4 cum deaths={F['anchor']['deaths'] + sum(dp):.0f}")

print("\n-- naive benchmarks against the +1 published median ---------------------------")
med1 = [r for r in S["rows"] if r["metric"]=="cases" and r["type"]=="new" and r["horizon"]=="+1"][0]
dmed1 = [r for r in S["rows"] if r["metric"]=="deaths" and r["type"]=="new" and r["horizon"]=="+1"][0]
for n in (14, 21, 28):
    pc = [x for x in F["paces"]["cases"] if x and x["days"] == n][0]
    pd = [x for x in F["paces"]["deaths"] if x and x["days"] == n][0]
    bc, bd_ = pc["recent"] / n * 7, pd["recent"] / n * 7
    print(f"  {n}-day pace: cases {bc:6.1f} (median x{med1['median']/bc:.3f})   "
          f"deaths {bd_:6.1f} (median x{dmed1['median']/bd_:.3f})   "
          f"inside +1 90%: {med1['lo90']<=bc<=med1['hi90']} / {dmed1['lo90']<=bd_<=dmed1['hi90']}")
aw = F["kappa_blocks"][-1]
print(f"  anchor week: cases {aw['cases']} (median x{med1['median']/aw['cases']:.3f})   "
      f"deaths {aw['deaths']} (median x{dmed1['median']/aw['deaths']:.3f})")
