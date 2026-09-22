#!/usr/bin/env python3
"""
2026-09-22 four-week-ahead numbers forecast, 2026 Bundibugyo outbreak (DRC, Uganda).

Damped-rate sub-epidemic Monte-Carlo.  Structure follows Chowell, Tariq & Hyman
(BMC Medicine 2019;17:164) for the sub-epidemic decomposition, Roosa et al.
(J R Soc Interface 2020;17:20200447) for the damped-rate rather than saturating
choice, Worden et al. (PLoS Negl Trop Dis 2019;13(8):e0007512) for percentile
prediction intervals, and Chowell (Infect Dis Model 2017;2(3):379-398) for
ensemble parameter uncertainty.  All levels and rates come from the in-repo
frame written by ..._fit.py.

Writes forecasts/numbers/2026-09-22_full.csv and prints self-check.
"""
import json, csv, math, os, random, datetime

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = json.load(open(os.path.join(ROOT, "reasoning/2026-09-22_numbers-forecast-full_frame.json")))
OUTCSV = os.path.join(ROOT, "forecasts/numbers/2026-09-22_full.csv")
N = 200_000
random.seed(20260922)

FD  = datetime.date.fromisoformat(FRAME["forecast_date"])
AD  = datetime.date.fromisoformat(FRAME["drc"]["anchor_date"])
AC, ADth = FRAME["drc"]["cum_cases"], FRAME["drc"]["cum_deaths"]
UGD = datetime.date.fromisoformat(FRAME["uganda"]["anchor_date"])
UGC, UGDth = FRAME["uganda"]["cum_cases"], FRAME["uganda"]["cum_deaths"]
H   = [datetime.date.fromisoformat(h) for h in FRAME["horizons"]]
DELTA = []                                    # block length in weeks
prev = AD
for h in H:
    DELTA.append((h-prev).days/7.0); prev = h
assert abs(sum(DELTA)*7 - (H[-1]-AD).days) < 1e-9

# ---------------------------------------------------------------- components
# level  = weekly-equivalent notified confirmed cases in the anchor week (INSP narration,
#          week 13-19 September 2026: Ituri 298, North Kivu 133, Haut-Uele 28, Tshopo 11,
#          Bas-Uele 2, South Kivu 0, Sud Ubangi 0; sum 472 = the national block exactly)
COMP = {
 # name        level  lvl_sd      r   r_sd   r_lo   r_hi   phi  phi_sd  proc_sd
 "Ituri":     (298.0, 0.105, -0.030, 0.165, -0.55, +0.34, 0.92, 0.09,   0.080),
 "NorthKivu": (133.0, 0.175, +0.020, 0.320, -0.62, +0.58, 0.85, 0.12,   0.150),
 "HautUele":  ( 28.0, 0.220, -0.030, 0.250, -0.80, +0.70, 0.90, 0.15,   0.220),
 "Tshopo":    ( 11.0, 0.300, +0.100, 0.330, -0.85, +0.85, 0.85, 0.16,   0.280),
 "Other":     (  2.5, 0.350, +0.080, 0.400, -0.95, +0.95, 0.90, 0.16,   0.300),
}
NAT_RATE_SD  = 0.140     # common national rate shock per week (response/finance/security/policy)
NAT_PROC_SD  = 0.098     # common national process noise per block

# relative confirmed-case lethality weights (INSP, 13 September 2026: North Kivu 62.2%
# against a national 48.4% and an Ituri figure of ~45.5%  ->  ratio 1.367)
KREL = {"Ituri": 1.000, "NorthKivu": 1.367, "HautUele": 0.950, "Tshopo": 1.070, "Other": 1.070}
ANCHOR_WEEK_CASES, ANCHOR_WEEK_DEATHS = 472.0, 224.0
_w = {"Ituri":298.0, "NorthKivu":133.0, "HautUele":28.0, "Tshopo":11.0, "Other":2.0}
KBASE = ANCHOR_WEEK_DEATHS / sum(_w[k]*KREL[k] for k in _w)
KAPPA = {k: KBASE*KREL[k] for k in KREL}
K_NAT_SD, K_COMP_SD = 0.075, {"Ituri":0.11,"NorthKivu":0.15,"HautUele":0.28,"Tshopo":0.35,"Other":0.35}
K_WALK, K_LO, K_HI  = 0.042, 0.33, 0.68
LAG_W = 0.65                                   # weight on the current block's cases

# ---------------------------------------------------------------- artefacts
P_ASC,   ASC_LO, ASC_HI   = 0.30, 1.03, 1.22   # Ituri sampling-volume recovery (one-sided up)
P_SUP,   SUP_LO, SUP_HI   = 0.24, 0.76, 0.96   # work stoppage / reporting suppression (down)
REC_LO,  REC_HI           = 0.25, 0.75         # share of a suppressed block recovered next block
P_LUMP,  LUMP_MED, LUMP_S = 0.14, 85.0, 0.85   # provincial-database harmonisation (up)
LUMP_DSH_LO, LUMP_DSH_HI  = 0.45, 0.75
P_DLUMP, DLUMP_MED, DLUMP_S = 0.15, 12.0, 0.80 # death-only harmonisation (up)

def trunc_norm(mu, sd, lo, hi):
    for _ in range(80):
        x = random.gauss(mu, sd)
        if lo <= x <= hi: return x
    return min(max(mu, lo), hi)

def central_path():
    """deterministic damped mixture: per-block new cases and weekly-equivalent rates"""
    lam = {k: v[0] for k, v in COMP.items()}
    r   = {k: v[2] for k, v in COMP.items()}
    phi = {k: v[6] for k, v in COMP.items()}
    out, comp_out = [], []
    for D in DELTA:
        tot, cw = 0.0, {}
        for k in COMP:
            f = (math.exp(r[k]*D)-1)/r[k] if abs(r[k]) > 1e-9 else D
            c = lam[k]*f; tot += c; cw[k] = c/D
            lam[k] *= math.exp(r[k]*D); r[k] *= phi[k]**D
        out.append(tot); comp_out.append(cw)
    return out, comp_out

CENTRAL, CENTRAL_COMP = central_path()
print("central deterministic mixture")
print(f"  anchor week (13-19 Sep): 472 confirmed cases, 224 confirmed deaths, kappa {224/472:.4f}")
for i, (D, tot, cw) in enumerate(zip(DELTA, CENTRAL, CENTRAL_COMP), 1):
    kmix = sum(cw[k]*KAPPA[k] for k in cw)/sum(cw.values())
    print(f"  +{i} {H[i-1]}  block {D*7:.0f} d  new cases {tot:7.1f}  weekly-eq {tot/D:6.1f}  "
          f"({', '.join(f'{k} {cw[k]:.0f}' for k in cw)})  kappa_mix {kmix:.4f}")

# deterministic death path (same lag rule as the simulation)
cprev = ANCHOR_WEEK_CASES; CENTRAL_D = []
for D, tot, cw in zip(DELTA, CENTRAL, CENTRAL_COMP):
    cw_tot = tot/D
    kmix = sum(cw[k]*KAPPA[k] for k in cw)/cw_tot
    CENTRAL_D.append(kmix*D*(LAG_W*cw_tot + (1-LAG_W)*cprev)); cprev = cw_tot
print("  central new deaths per block:", [round(x, 1) for x in CENTRAL_D])

# ---------------------------------------------------------------- simulation
def simulate(n=N):
    cases = [[0.0]*len(DELTA) for _ in range(n)]
    deaths = [[0.0]*len(DELTA) for _ in range(n)]
    for s in range(n):
        lam, r, phi = {}, {}, {}
        for k, (L, lsd, r0, rsd, rlo, rhi, ph, phsd, _p) in COMP.items():
            lam[k] = L*math.exp(random.gauss(0, lsd))
            r[k]   = trunc_norm(r0, rsd, rlo, rhi)
            phi[k] = min(max(random.gauss(ph, phsd), 0.45), 1.02)
        kn = math.exp(random.gauss(0, K_NAT_SD))
        kap = {k: KAPPA[k]*kn*math.exp(random.gauss(0, K_COMP_SD[k])) for k in KAPPA}
        cprev, carry = ANCHOR_WEEK_CASES, 0.0
        for b, D in enumerate(DELTA):
            eps = random.gauss(0, NAT_RATE_SD)*D          # common rate shock
            tot, cw = 0.0, {}
            for k in COMP:
                rk = r[k] + eps/D if D else r[k]
                f = (math.exp(rk*D)-1)/rk if abs(rk) > 1e-9 else D
                c = lam[k]*f*math.exp(random.gauss(0, COMP[k][8]*math.sqrt(D)))
                if k == "Ituri" and random.random() < P_ASC:
                    c *= random.uniform(ASC_LO, ASC_HI)   # sampling-volume recovery
                cw[k] = c; tot += c
                lam[k] *= math.exp(rk*D); r[k] = rk*phi[k]**D
            tot *= math.exp(random.gauss(0, NAT_PROC_SD*math.sqrt(D)))
            scale = tot/sum(cw.values()) if sum(cw.values()) else 1.0
            cw = {k: v*scale for k, v in cw.items()}
            tot += carry; carry = 0.0                     # deferred notifications returning
            if random.random() < P_SUP:
                m = random.uniform(SUP_LO, SUP_HI)
                lost = tot*(1-m); tot *= m
                carry = lost*random.uniform(REC_LO, REC_HI)
            lump = 0.0
            if random.random() < 1-(1-P_LUMP)**D:
                lump = LUMP_MED*math.exp(random.gauss(0, LUMP_S)); tot += lump
            cw_tot = (tot-lump)/D
            kmix = sum(cw[k]*kap[k] for k in cw)/sum(cw.values())
            kmix = min(max(kmix*math.exp(random.gauss(0, K_WALK*math.sqrt(D))), K_LO), K_HI)
            d = kmix*D*(LAG_W*cw_tot + (1-LAG_W)*cprev)
            if lump: d += lump*random.uniform(LUMP_DSH_LO, LUMP_DSH_HI)
            if random.random() < 1-(1-P_DLUMP)**D:
                d += DLUMP_MED*math.exp(random.gauss(0, DLUMP_S))
            cases[s][b] = max(tot, 0.0); deaths[s][b] = max(min(d, tot*0.95), 0.0)
            cprev = cw_tot
    return cases, deaths

C, D_ = simulate()

def q(v, p):
    v = sorted(v); i = p*(len(v)-1); lo = int(i)
    return v[lo] if lo+1 >= len(v) else v[lo] + (i-lo)*(v[lo+1]-v[lo])

# median re-centring: make the ensemble median reproduce the deterministic central
# path exactly, so the reported median expresses the epidemiological judgement and
# not the convexity of the rate parameterisation.  Location only.
fc = [CENTRAL[b]/q([C[s][b] for s in range(N)], 0.5) for b in range(len(DELTA))]
fd = [CENTRAL_D[b]/q([D_[s][b] for s in range(N)], 0.5) for b in range(len(DELTA))]
print("  median re-centring factors  cases:", [round(x, 4) for x in fc],
      " deaths:", [round(x, 4) for x in fd])
for s in range(N):
    for b in range(len(DELTA)):
        C[s][b] *= fc[b]; D_[s][b] *= fd[b]

cumC = [[AC   + sum(C[s][:b+1])  for b in range(len(DELTA))] for s in range(N)]
cumD = [[ADth + sum(D_[s][:b+1]) for b in range(len(DELTA))] for s in range(N)]

print("\npath-consistent implied cumulative CFR (joint percentiles within each path):")
for b in range(len(DELTA)):
    cfr = sorted(cumD[s][b]/cumC[s][b] for s in range(N))
    print(f"  +{b+1}: " + "  ".join(f"{p*100:.0f}% {q(cfr,p)*100:.2f}"
          for p in (0.05, 0.25, 0.5, 0.75, 0.95)))

# ---------------------------------------------------------------- Uganda
HAZ  = [0.065, 0.070, 0.075, 0.080]        # per week; see the reasoning note
# clean in-repo statement: WHO external situation report 17, data as of 6 September 2026.
# 7-21 September carries a 70% discount because the in-repo web-research feeds run to
# 21 September with no Ugandan confirmed case reported anywhere in them.
WIN  = [(0.30*15 + (H[0]-FD).days)/7.0] + [(H[i]-H[i-1]).days/7.0 for i in range(1, 4)]
GEOM = [0.55, 0.58, 0.61, 0.64]
UG_DPC = 0.35
print(f"\nUganda at-risk windows (weeks): {[round(w,3) for w in WIN]}")
ugC = [[0]*4 for _ in range(N)]; ugD = [[0]*4 for _ in range(N)]
for s in range(N):
    for b in range(4):
        n = 0
        if random.random() < 1-math.exp(-HAZ[b]*WIN[b]):
            n = 1
            while random.random() < GEOM[b]: n += 1
        ugC[s][b] = n
        ugD[s][b] = sum(1 for _ in range(n) if random.random() < UG_DPC)
ugCumC = [[UGC   + sum(ugC[s][:b+1]) for b in range(4)] for s in range(N)]
ugCumD = [[UGDth + sum(ugD[s][:b+1]) for b in range(4)] for s in range(N)]
for b in range(4):
    print(f"  +{b+1}: P(>=1 new confirmed case by then) {sum(1 for s in range(N) if ugCumC[s][b]>UGC)/N*100:5.2f}%   "
          f"P(>=1 new confirmed death) {sum(1 for s in range(N) if ugCumD[s][b]>UGDth)/N*100:5.2f}%")

# ---------------------------------------------------------------- write CSV
PCT = [("median",0.5), ("lo50",0.25), ("hi50",0.75), ("lo90",0.05), ("hi90",0.95)]
rows = []
def add(country, metric, typ, series, anchor_date, floor=None, cum_floor=None):
    for b in range(4):
        v = [series[s][b] for s in range(N)]
        qs = {n: q(v, p) for n, p in PCT}
        out = {}
        for n, _ in PCT:
            x = int(round(qs[n]))
            if cum_floor is not None: x = max(x, cum_floor)
            out[n] = max(x, 0)
        if floor is not None: out["hi90"] = max(out["hi90"], floor)
        o = [out["lo90"], out["lo50"], out["median"], out["hi50"], out["hi90"]]
        o = [max(o[i], o[i-1]) for i in range(len(o))] if False else o
        for i in range(1, 5):
            if o[i] < o[i-1]: o[i] = o[i-1]
        rows.append(dict(forecast_date=str(FD), anchor_date=str(anchor_date),
                         days_from_anchor=(H[b]-anchor_date).days, country=country,
                         metric=metric, type=typ, horizon=f"+{b+1}", horizon_date=str(H[b]),
                         median=o[2], lo50=o[1], hi50=o[3], lo90=o[0], hi90=o[4]))

add("DRC", "cases",  "new",        C,      AD)
add("DRC", "cases",  "cumulative", cumC,   AD, cum_floor=AC)
add("DRC", "deaths", "new",        D_,     AD)
add("DRC", "deaths", "cumulative", cumD,   AD, cum_floor=ADth)
add("Uganda", "cases",  "new",        ugC,    UGD, floor=1)
add("Uganda", "cases",  "cumulative", ugCumC, UGD, cum_floor=UGC, floor=UGC+1)
add("Uganda", "deaths", "new",        ugD,    UGD, floor=1)
add("Uganda", "deaths", "cumulative", ugCumD, UGD, cum_floor=UGDth, floor=UGDth+1)

# medians must satisfy cumulative = anchor + running sum of the new medians
for country, anchor_c, anchor_d, adate in (("DRC", AC, ADth, AD), ("Uganda", UGC, UGDth, UGD)):
    for metric, a0 in (("cases", anchor_c), ("deaths", anchor_d)):
        new = [r for r in rows if r["country"] == country and r["metric"] == metric and r["type"] == "new"]
        cum = [r for r in rows if r["country"] == country and r["metric"] == metric and r["type"] == "cumulative"]
        run = a0
        for nr, cr in zip(sorted(new, key=lambda x: x["horizon"]), sorted(cum, key=lambda x: x["horizon"])):
            run += nr["median"]; cr["median"] = run
            cr["hi50"] = max(cr["hi50"], run); cr["hi90"] = max(cr["hi90"], run)
            cr["lo50"] = min(cr["lo50"], run); cr["lo90"] = min(cr["lo90"], run)
# and cumulative upper/lower bounds must be non-decreasing in the horizon
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        cum = sorted([r for r in rows if r["country"] == country and r["metric"] == metric
                      and r["type"] == "cumulative"], key=lambda x: x["horizon"])
        for i in range(1, 4):
            for k in ("median", "lo50", "hi50", "lo90", "hi90"):
                cum[i][k] = max(cum[i][k], cum[i-1][k])

HDR = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
       "horizon","horizon_date","median","lo50","hi50","lo90","hi90"]
os.makedirs(os.path.dirname(OUTCSV), exist_ok=True)
with open(OUTCSV, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=HDR); w.writeheader()
    for r in rows: w.writerow(r)
print("\nwrote", OUTCSV, f"({len(rows)} rows)")

# ---------------------------------------------------------------- self-check
ok = True
def chk(c, msg):
    global ok
    if not c: ok = False; print("  FAIL:", msg)
assert len(rows) == 32
for country, a_c, a_d in (("DRC", AC, ADth), ("Uganda", UGC, UGDth)):
    rs = [r for r in rows if r["country"] == country]
    chk(len(rs) == 16, f"{country} row count {len(rs)}")
    for r in rs:
        chk(r["lo90"] <= r["lo50"] <= r["median"] <= r["hi50"] <= r["hi90"], f"ordering {r}")
        chk(all(isinstance(r[k], int) and r[k] >= 0 for k in ("median","lo50","hi50","lo90","hi90")), f"int/neg {r}")
    for metric, a0 in (("cases", a_c), ("deaths", a_d)):
        cum = sorted([r for r in rs if r["metric"] == metric and r["type"] == "cumulative"], key=lambda x: x["horizon"])
        new = sorted([r for r in rs if r["metric"] == metric and r["type"] == "new"], key=lambda x: x["horizon"])
        run = a0
        for nr, cr in zip(new, cum):
            run += nr["median"]
            chk(cr["median"] == run, f"{country} {metric} cumulative median != anchor+sum(new)")
            chk(cr["lo90"] >= a0, f"{country} {metric} lo90 below anchor")
        for i in range(1, 4):
            chk(cum[i]["hi50"]-cum[i]["lo50"] >= cum[i-1]["hi50"]-cum[i-1]["lo50"], f"{country} {metric} 50% band narrows")
            chk(cum[i]["hi90"]-cum[i]["lo90"] >= cum[i-1]["hi90"]-cum[i-1]["lo90"], f"{country} {metric} 90% band narrows")
        for r in cum+new:
            chk(r["hi90"]-r["lo90"] >= r["hi50"]-r["lo50"], f"{country} {metric} 90% narrower than 50%")
d_cum = {r["horizon"]: r for r in rows if r["country"] == "DRC" and r["metric"] == "cases" and r["type"] == "cumulative"}
d_dth = {r["horizon"]: r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths" and r["type"] == "cumulative"}
print("\nDRC implied cumulative CFR on the written median path:",
      "  ".join(f"{h} {d_dth[h]['median']/d_cum[h]['median']*100:.2f}%" for h in ("+1","+2","+3","+4")))
for h in ("+1","+2","+3","+4"):
    cfr = d_dth[h]["median"]/d_cum[h]["median"]
    chk(0.40 <= cfr <= 0.55, f"cumulative CFR {cfr:.3f} outside 40-55%")
n_c = {r["horizon"]: r for r in rows if r["country"] == "DRC" and r["metric"] == "cases" and r["type"] == "new"}
n_d = {r["horizon"]: r for r in rows if r["country"] == "DRC" and r["metric"] == "deaths" and r["type"] == "new"}
print("DRC implied marginal deaths per notified case:",
      "  ".join(f"{h} {n_d[h]['median']/n_c[h]['median']:.3f}" for h in ("+1","+2","+3","+4")))
for h in ("+1","+2","+3","+4"):
    chk(0.34 <= n_d[h]["median"]/n_c[h]["median"] <= 0.62, "marginal kappa outside 0.34-0.62")
for h in ("+1","+2","+3","+4"):
    for m in ("cases","deaths"):
        r = [x for x in rows if x["country"]=="Uganda" and x["metric"]==m and x["type"]=="new" and x["horizon"]==h][0]
        chk(r["hi90"] >= 1, f"Uganda {m} new hi90 = 0 at {h}")
print("\nself-check:", "PASS" if ok else "FAIL")

# ---------------------------------------------------------------- scenario audit
print("\nscenario coverage audit of the DRC cumulative-case band (undamped, deterministic):")
def where(vals):
    out = []
    for b, v in enumerate(vals):
        r = [x for x in rows if x["country"]=="DRC" and x["metric"]=="cases"
             and x["type"]=="cumulative" and x["horizon"]==f"+{b+1}"][0]
        out.append("50%" if r["lo50"] <= v <= r["hi50"] else ("90%" if r["lo90"] <= v <= r["hi90"] else "OUT"))
    return out
def scen(level, rate, comp=None):
    tot, c = AC, []
    if comp is None:
        lam = level
        for D in DELTA:
            f = (math.exp(rate*D)-1)/rate if abs(rate) > 1e-9 else D
            tot += lam*f; lam *= math.exp(rate*D); c.append(tot)
    else:
        lam = dict(comp[0]); rr = dict(comp[1])
        for D in DELTA:
            for k in lam:
                f = (math.exp(rr[k]*D)-1)/rr[k] if abs(rr[k]) > 1e-9 else D
                tot += lam[k]*f; lam[k] *= math.exp(rr[k]*D)
            c.append(tot)
    return c
SC = [
 ("flat at the observed anchor block (472/wk)",            scen(472, 0.0)),
 ("9-block mean level, flat (562/wk)",                     scen(561.8, 0.0)),
 ("1-week block ratio, undamped (-0.233/wk)",              scen(472, -0.2333)),
 ("2-week mean block ratio, undamped (-0.088/wk)",         scen(472, -0.0882)),
 ("3-week mean block ratio, undamped (-0.037/wk)",         scen(472, -0.0367)),
 ("log-linear over last 5 blocks (517/wk, -0.025)",        scen(517.1, -0.0251)),
 ("log-linear over last 6 blocks (507/wk, -0.040)",        scen(506.8, -0.0401)),
 ("log-linear over last 8 blocks (532/wk, -0.013)",        scen(531.5, -0.0133)),
 ("log-linear over last 10 blocks (561/wk, +0.007)",       scen(560.7, +0.0068)),
 ("province mixture: NK repeats -0.675/wk, Ituri flat",
        scen(0,0,({"I":298.,"N":133.,"O":41.}, {"I":0.0,"N":-0.675,"O":0.0}))),
 ("province mixture: NK rebounds +0.40/wk, Ituri -0.03",
        scen(0,0,({"I":298.,"N":133.,"O":41.}, {"I":-0.03,"N":+0.40,"O":0.05}))),
 ("Ituri sampling fully restored (+26% Chiu index), NK flat",
        scen(0,0,({"I":375.,"N":133.,"O":41.}, {"I":0.0,"N":0.0,"O":0.0}))),
 ("WHO IHR EC case-based Rt 1.24 (+0.098/wk) off 472",     scen(472, +0.098)),
 ("WHO IHR EC mortality-based Rt 1.55 (+0.199/wk) off 472",scen(472, +0.199)),
 ("prior run's central path (612 wk-eq, +5%/wk)",          scen(612, +0.050)),
 ("official 'peak passed': sustained undamped -0.15/wk",   scen(472, -0.15)),
 ("sustained undamped decline -0.30/wk",                   scen(472, -0.30)),
 ("renewed undamped growth +0.30/wk",                      scen(472, +0.30)),
]
for name, vals in SC:
    print(f"  {name:58s} " + "  ".join(f"{v:8.0f} {w:>4s}" for v, w in zip(vals, where(vals))))
