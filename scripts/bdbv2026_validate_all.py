#!/usr/bin/env python3
"""Self-check for the 2026-07-28 combined BDBV forecast set (forecasts/all/)."""
import csv, math, sys
from pathlib import Path
ROOT=Path("/home/user/Ebola-Forecast-Claude-all-data-Full"); OUT=ROOT/"forecasts"/"all"
FD="2026-07-28"; AD="2026-07-25"; CWE="2026-07-26"
HD={"+1":"2026-08-02","+2":"2026-08-09","+3":"2026-08-16","+4":"2026-08-23"}
DFA={"+1":"8","+2":"15","+3":"22","+4":"29"}
ANCH={("DRC","cases"):3200,("DRC","deaths"):1405,("Uganda","cases"):20,("Uganda","deaths"):2}
NB=["Republic of the Congo","Central African Republic","South Sudan","Rwanda","Burundi",
    "Tanzania","Zambia","Angola","Kenya"]
ok=True
def chk(cond,msg):
    global ok
    if not cond: ok=False; print("  FAIL:",msg)
def rd(sub):
    f=OUT/sub/f"{FD}_full.csv"
    r=list(csv.DictReader(open(f))); return f,r,open(f).readline().strip()

# ---------------------------------------------------------------- 3.1 numbers
f,rows,hdr=rd("numbers")
print(f"[numbers] {f}  {len(rows)} rows")
chk(hdr=="forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90","numbers header")
for c in ("DRC","Uganda"):
    chk(sum(1 for r in rows if r["country"]==c)==16,f"numbers 16 rows for {c}")
for r in rows:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD,"numbers shared frame")
    chk(r["horizon_date"]==HD[r["horizon"]] and r["days_from_anchor"]==DFA[r["horizon"]],"numbers horizon map")
    v=[int(r[k]) for k in ("lo90","lo50","median","hi50","hi90")]
    chk(v==sorted(v),f"numbers ordering {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}: {v}")
    chk(all(x>=0 for x in v),"numbers non-negative")
    if r["type"]=="cumulative":
        a=ANCH[(r["country"],r["metric"])]
        chk(min(v)>=a,f"cumulative >= anchor {r['country']}/{r['metric']}/{r['horizon']}")
        chk(int(r["hi90"])>a,f"cumulative hi90 not degenerate {r['country']}/{r['metric']}/{r['horizon']}")
    if int(r["median"])==0: chk(int(r["hi90"])>0,"zero median must keep hi90>0")
for c in ("DRC","Uganda"):
    for m in ("cases","deaths"):
        newm={r["horizon"]:int(r["median"]) for r in rows if r["country"]==c and r["metric"]==m and r["type"]=="new"}
        cum ={r["horizon"]:int(r["median"]) for r in rows if r["country"]==c and r["metric"]==m and r["type"]=="cumulative"}
        run=ANCH[(c,m)]
        for h in ("+1","+2","+3","+4"):
            run+=newm[h]; chk(cum[h]==run,f"{c}/{m} cumulative median == anchor + running sum at {h} ({cum[h]} vs {run})")
    # CFR band
    for h in ("+1","+2","+3","+4"):
        cc=[int(r["median"]) for r in rows if r["country"]==c and r["metric"]=="cases" and r["type"]=="cumulative" and r["horizon"]==h][0]
        dd=[int(r["median"]) for r in rows if r["country"]==c and r["metric"]=="deaths" and r["type"]=="cumulative" and r["horizon"]==h][0]
        cfr=dd/cc
        if c=="DRC": chk(0.42<=cfr<=0.52,f"DRC cumulative reported CFR in band at {h}: {cfr:.3f}")
        print(f"    {c} {h} cumCFR {cfr:.3f}")
# widening
for c in ("DRC",):
    for m in ("cases","deaths"):
        w=[int(r["hi90"])-int(r["lo90"]) for h in ("+1","+2","+3","+4")
           for r in rows if r["country"]==c and r["metric"]==m and r["type"]=="new" and r["horizon"]==h]
        chk(all(w[i]<=w[i+1] for i in range(3)),f"{c}/{m} new intervals widen with horizon: {w}")

# ------------------------------------------------------- 3.2 turning points
f,rows,hdr=rd("turning_points")
print(f"[turning_points] {f}  {len(rows)} rows")
chk(hdr=="forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability","tp header")
for c in ("DRC","Uganda"): chk(sum(1 for r in rows if r["country"]==c)==40,f"tp 40 rows for {c}")
P={}
for r in rows:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD,"tp shared frame")
    chk(r["horizon_date"]==HD[r["horizon"]] and r["days_from_anchor"]==DFA[r["horizon"]],"tp horizon map")
    p=float(r["probability"]); chk(0.0<p<1.0,f"tp interior {r['country']}/{r['metric']}/{r['event']}/{r['horizon']}={p}")
    chk(len(r["probability"].split(".")[1])==2,"tp 2 dp")
    P[(r["country"],r["metric"],r["horizon"],r["event"])]=p
for c in ("DRC","Uganda"):
    for m in ("cases","deaths"):
        for h in ("+1","+2","+3","+4"):
            s=sum(P[(c,m,h,e)] for e in ("continued_trend","reacceleration","plateau","peak_decline"))
            chk(abs(s-1.0)<1e-9,f"tp regimes sum to 1 {c}/{m}/{h}: {s}")
            a=P[(c,m,h,"any_substantial_change")]
            chk(abs(a-(P[(c,m,h,"reacceleration")]+P[(c,m,h,"plateau")]+P[(c,m,h,"peak_decline")]))<1e-9,"tp any = sum of three")
            chk(abs(P[(c,m,h,"continued_trend")]+a-1.0)<1e-9,"tp continued + any = 1")
    for h in ("+1","+2","+3","+4"):
        chk(P[(c,"deaths",h,"any_substantial_change")]<=P[(c,"cases",h,"any_substantial_change")],
            f"tp death change <= case change {c}/{h}")
print("    DRC cases any:", [P[("DRC","cases",h,"any_substantial_change")] for h in HD])
print("    DRC deaths any:",[P[("DRC","deaths",h,"any_substantial_change")] for h in HD])
print("    UGA cases any:", [P[("Uganda","cases",h,"any_substantial_change")] for h in HD])
print("    UGA deaths any:",[P[("Uganda","deaths",h,"any_substantial_change")] for h in HD])

# ------------------------------------------------------------- 3.3 spillover
f,rows,hdr=rd("spread")
print(f"[spread] {f}  {len(rows)} rows")
chk(hdr=="forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability","spread header")
for n in NB: chk(sum(1 for r in rows if r["neighbour_country"]==n)==8,f"spread 8 rows for {n}")
chk(sum(1 for r in rows if r["neighbour_country"]=="ANY_NEIGHBOUR")==8,"spread 8 ANY rows")
S={}
for r in rows:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD and r["source_countries"]=="DRC;Uganda","spread shared frame")
    chk(r["horizon_date"]==HD[r["horizon"]] and r["days_from_anchor"]==DFA[r["horizon"]],"spread horizon map")
    p=float(r["probability"]); chk(0.0<p<1.0,f"spread interior {r['neighbour_country']}/{r['event']}/{r['horizon']}={p}")
    S[(r["neighbour_country"],r["event"],r["horizon"])]=p
for n in NB+["ANY_NEIGHBOUR"]:
    for e in ("imported_case","local_transmission"):
        v=[S[(n,e,h)] for h in ("+1","+2","+3","+4")]
        chk(all(v[i]<=v[i+1] for i in range(3)),f"spread non-decreasing {n}/{e}: {v}")
    for h in ("+1","+2","+3","+4"):
        chk(S[(n,"local_transmission",h)]<=S[(n,"imported_case",h)],f"spread local<=imported {n}/{h}")
for e in ("imported_case","local_transmission"):
    for h in ("+1","+2","+3","+4"):
        ps=[S[(n,e,h)] for n in NB]; A=S[("ANY_NEIGHBOUR",e,h)]
        prod=1.0
        for p in ps: prod*=(1-p)
        chk(abs(A-(1-prod))<1e-3,f"ANY = 1-prod {e}/{h}: {A:.4f} vs {1-prod:.4f}")
        chk(max(ps)<=A+1e-9<=sum(ps)+1e-9,f"ANY bounds {e}/{h}")
print("    ANY imported:", [S[("ANY_NEIGHBOUR","imported_case",h)] for h in HD])
print("    ANY local:   ", [S[("ANY_NEIGHBOUR","local_transmission",h)] for h in HD])

# --------------------------------------------------------- 3.4 underreporting
f,rows,hdr=rd("underreporting")
print(f"[underreporting] {f}  {len(rows)} rows")
chk(hdr=="forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90","ur header")
for c in ("DRC","Uganda"): chk(sum(1 for r in rows if r["country"]==c)==6,f"ur 6 rows for {c}")
U={}
for r in rows:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD,"ur shared frame")
    chk("horizon" not in r and "days_from_anchor" not in r,"ur has no horizon columns")
    v=[float(r[k]) for k in ("lo90","lo50","median","hi50","hi90")]
    chk(v==sorted(v),f"ur ordering {r['country']}/{r['metric']}/{r['quantity']}: {v}")
    U[(r["country"],r["metric"],r["quantity"])]={k:float(r[k]) for k in ("median","lo50","hi50","lo90","hi90")}
    nd=len(r["median"].split(".")[1])
    chk(nd==(2 if r["quantity"]=="underreporting_factor" else 3),f"ur dp {r['quantity']}")
for c in ("DRC","Uganda"):
    for m in ("cases","deaths"):
        rr=U[(c,m,"reporting_rate")]; ur=U[(c,m,"underreporting_rate")]; uf=U[(c,m,"underreporting_factor")]
        chk(0<rr["hi90"]<1.0,f"ur reporting_rate < 1 {c}/{m}")
        chk(abs(ur["median"]-(1-rr["median"]))<0.002,f"ur 1-rr median {c}/{m}")
        chk(abs(ur["lo90"]-(1-rr["hi90"]))<0.002,f"ur 1-rr lo90 {c}/{m}")
        chk(abs(ur["hi90"]-(1-rr["lo90"]))<0.002,f"ur 1-rr hi90 {c}/{m}")
        chk(abs(uf["median"]-1/rr["median"])<0.02,f"ur factor median {c}/{m}")
        chk(abs(uf["lo90"]-1/rr["hi90"])<0.02,f"ur factor lo90 {c}/{m}")
        chk(abs(uf["hi90"]-1/rr["lo90"])<0.03,f"ur factor hi90 {c}/{m}")
for m in ("cases","deaths"):
    for k in ("median","lo50","hi50","lo90","hi90"):
        chk(U[("Uganda",m,"underreporting_rate")][k]<=U[("DRC",m,"underreporting_rate")][k],
            f"Uganda underreporting <= DRC {m}/{k}")

# --------------------------------------------------------- 3.5 late reporting
f,rows,hdr=rd("future_underreporting")
print(f"[future_underreporting] {f}  {len(rows)} rows")
chk(hdr=="forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90","lr header")
for c in ("DRC","Uganda"): chk(sum(1 for r in rows if r["country"]==c)==18,f"lr 18 rows for {c}")
L={}
for r in rows:
    chk(r["forecast_date"]==FD and r["anchor_date"]==AD and r["current_week_ending"]==CWE,"lr shared frame")
    if r["quantity"]=="unreported_this_week":
        chk(r["horizon"]=="0" and r["horizon_week_ending"]==CWE,"lr horizon 0 keyed to current week")
    else:
        chk(r["horizon_week_ending"]==HD[r["horizon"]],"lr horizon week endings match")
    v=[float(r[k]) for k in ("lo90","lo50","median","hi50","hi90")]
    chk(v==sorted(v),f"lr ordering {r['country']}/{r['metric']}/{r['quantity']}/{r['horizon']}: {v}")
    chk(all(0.0<=x<=1.0 for x in v),"lr fractions in [0,1]")
    chk(len(r["median"].split(".")[1])==3,"lr 3 dp")
    L[(r["country"],r["metric"],r["quantity"],r["horizon"])]={k:float(r[k]) for k in ("median","lo50","hi50","lo90","hi90")}
for c in ("DRC","Uganda"):
    for m in ("cases","deaths"):
        for k in ("median","lo50","hi50","lo90","hi90"):
            u=L[(c,m,"unreported_this_week","0")][k]
            lr=[L[(c,m,"late_report_fraction",h)][k] for h in ("+1","+2","+3","+4")]
            st=[L[(c,m,"still_unreported_fraction",h)][k] for h in ("+1","+2","+3","+4")]
            chk(abs(u-(sum(lr)+st[3]))<0.002,f"lr identity {c}/{m}/{k}: {u:.3f} vs {sum(lr)+st[3]:.3f}")
            for i in range(4):
                chk(abs(st[i]-(u-sum(lr[:i+1])))<0.002,f"lr running identity {c}/{m}/{k}/+{i+1}")
            chk(all(st[i]>=st[i+1]-1e-9 for i in range(3)),f"lr still non-increasing {c}/{m}/{k}")
            chk(st[3]>=U[(c,m,"underreporting_rate")][k]-1e-9,
                f"still_+4 >= underreporting_rate {c}/{m}/{k}: {st[3]:.3f} vs {U[(c,m,'underreporting_rate')][k]:.3f}")
print("\nALL CHECKS PASSED" if ok else "\nSOME CHECKS FAILED")
sys.exit(0 if ok else 1)
