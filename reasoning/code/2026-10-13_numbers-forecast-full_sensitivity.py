#!/usr/bin/env python3
"""
2026-10-13 numbers forecast -- SENSITIVITY of the deterministic central path to each
named judgement call.  Deterministic only (the bands are unchanged); this shows how far the
MEDIAN would move if a judgement call were set differently.
"""
import json, math, os, csv, datetime as dt
ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
F = json.load(open(os.path.join(ROOT, "reasoning/code/2026-10-13_numbers-forecast-full_frame.json")))
S = json.load(open(os.path.join(ROOT, "reasoning/code/2026-10-13_numbers-forecast-full_sim.json")))
COMPONENTS = ["Ituri","North Kivu","Haut-Uele","Tshopo","Other"]
BLK = F["block_days"]; AW = F["weekly_blocks"][-1]["cases"]; AC = F["anchor_cases"]

def run(blocks, R, PHI, W, floor=0.5):
    L = {}
    for c in COMPONENTS:
        lg = sum(w*(math.log(max(b, floor)) + R[c]*(len(W)-1-k))
                 for k,(w,b) in enumerate(zip(W, blocks[c])))
        L[c] = math.exp(lg)
    hw = lambda r: ((1-math.exp(-r))/r if abs(r) > 1e-9 else 1.0)
    lam = {c: L[c]/hw(R[c]) for c in COMPONENTS}
    rr = dict(R); out = []
    for nd in BLK:
        dw = nd/7
        out.append(sum((lam[c]*(math.exp(rr[c]*dw)-1)/rr[c] if abs(rr[c])>1e-9
                        else lam[c]*dw) for c in COMPONENTS))
        for c in COMPONENTS:
            lam[c] *= math.exp(rr[c]*dw); rr[c] *= PHI[c]**dw
    return sum(L.values()), out

BASE_B = {c: S["component_blocks"][c] for c in COMPONENTS}
BASE_R = dict(S["params"]["CENTRAL_R"]); BASE_PHI = dict(S["params"]["PHI"])
BASE_W = tuple(S["params"]["TREND_WEIGHTS"])

def show(name, Lt, path):
    cum = AC; cums = []
    for b in path: cum += b; cums.append(round(cum))
    print(f"  {name:<46} L {Lt:6.1f}  blocks "
          f"{[round(x) for x in path]}  weekly-eq +4 {path[3]*7/BLK[3]:6.1f}"
          f"  ({path[3]*7/BLK[3]/AW:.3f} x anchor wk)  cum {cums}")

Lt, p = run(BASE_B, BASE_R, BASE_PHI, BASE_W)
print("BASELINE");  show("as published", Lt, p)

print("\n1) the 2026-10-03 imputation (no SitRep that day)")
# 'even' convention: 10-03 cum = (8442+8603)/2 -> national weekly blocks 455.5 / 455.5
wk_even = {"2026-09-26": 395, "2026-10-03": 455.5, "2026-10-10": 455.5}
sh = {s["end"]: s["shares"] for s in S["shares"]}
B2 = {c: [sh[e][c]*wk_even[e] for e in ["2026-09-26","2026-10-03","2026-10-10"]] for c in COMPONENTS}
Lt, p = run(B2, BASE_R, BASE_PHI, BASE_W); show("even split (10-03 = 8,522.5)", Lt, p)

print("\n2) North Kivu central rate (published +0.085)")
for r, lbl in ((0.059,"Chiu-index rate +0.059"), (0.179,"raw 1-week slope +0.179"),
               (0.288,"raw 2-week slope +0.288"), (0.0,"flat 0.000")):
    R = dict(BASE_R); R["North Kivu"] = r
    Lt, p = run(BASE_B, R, BASE_PHI, BASE_W); show(lbl, Lt, p)

print("\n3) Ituri central rate (published -0.085)")
for r, lbl in ((-0.075,"2-week slope -0.075"), (-0.117,"Chiu-index rate -0.117"),
               (-0.168,"raw 1-week slope -0.168"), (0.0,"flat 0.000")):
    R = dict(BASE_R); R["Ituri"] = r
    Lt, p = run(BASE_B, R, BASE_PHI, BASE_W); show(lbl, Lt, p)

print("\n4) TREND_WEIGHTS (published 0.15/0.30/0.55)")
for W, lbl in (((0.0,0.0,1.0),"anchor week only"), ((0.2,0.3,0.5),"0.20/0.30/0.50"),
               ((1/3,1/3,1/3),"equal"), ((0.0,0.35,0.65),"drop the A1-affected week")):
    Lt, p = run(BASE_B, BASE_R, BASE_PHI, W); show(lbl, Lt, p)

print("\n5) damping phi")
for f, lbl in ((1.0,"no damping (phi=1 everywhere)"), (0.80,"phi=0.80 everywhere"),
               (0.95,"phi=0.95 everywhere")):
    PHI = {c: f for c in COMPONENTS}
    Lt, p = run(BASE_B, BASE_R, PHI, BASE_W); show(lbl, Lt, p)

print("\n6) deaths: kappa (published %.4f)" % S["kappa"]["base"])
k0 = S["kappa"]["base"]; LC, LP = S["params"]["LAG_W"]
AWD = F["weekly_blocks"][-1]["deaths"]
for k, lbl in ((S["kappa"]["lagged"],"lagged-anchor only"), (S["kappa"]["d28"],"28-day trailing only"),
               (S["kappa"]["last5"],"mean of the last 5 blocks"), (k0,"published blend")):
    _, bp = run(BASE_B, BASE_R, BASE_PHI, BASE_W)
    prev = AW; cum = F["anchor_deaths"]; blocks=[]
    for h, nd in enumerate(BLK):
        we = bp[h]*7/nd
        lag = LC*we + LP*prev
        d = k*lag*nd/7; blocks.append(round(d)); cum += d; prev = we
    print(f"  {lbl:<46} kappa {k:.4f}  death blocks {blocks}  cum +4 {round(cum)}")
