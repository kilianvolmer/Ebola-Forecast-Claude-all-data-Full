#!/usr/bin/env python3
"""
2026 Bundibugyo (BDBV) Ebola outbreak - combined forecast engine.
forecast_date = 2026-07-28.

Writes the five labelled CSVs under forecasts/all/ .

OUTBREAK DATA  (repository only)
  data/processed/DRC_numerical_data_daily.csv                 INSP sitreps, via INRB-UMIE/BDBV2026-Data
  data/processed/uganda/numerical_data_uganda_cases.csv       Uganda MoH dashboard
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/{context,spread,npi,pharma}-summaries/*.json           INSP / WHO AFRO / Africa CDC sitrep digests
  data/web_research/*.json                                    screened literature + news
  data/raw/bdbv2026_mobility_data/...                         OSRM, Flowminder, IOM DTM, Imperial PoE

METHOD PARAMETERS  (external, each cited in reasoning/2026-07-28_all-forecast-full.md)
  generation time gamma, mean 15.3 d, SD 9.3 d  - WHO Ebola Response Team, NEJM 2014;371:1481-95
  r -> R via Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604   R = (1 + r/beta)^alpha
  right-truncation / backfill framing - epinowcast; NobBS (McGough et al.)
  under-ascertainment analogue - CDC EbolaResponse correction factor 2.5 (MMWR 2014)
"""
import csv, math, random, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
OUT  = ROOT/"forecasts"/"all"
random.seed(20260728)
NDRAW = 200_000

# ---------------------------------------------------------------- shared frame
FORECAST_DATE = dt.date(2026, 7, 28)
ANCHOR_DATE   = dt.date(2026, 7, 25)          # latest INSP sitrep date in-repo (SitRep n72)
CURRENT_WEEK_ENDING = dt.date(2026, 7, 26)    # most recent Sunday reporting week-ending
HORIZ = [dt.date(2026, 8, 2), dt.date(2026, 8, 9), dt.date(2026, 8, 16), dt.date(2026, 8, 23)]
DFA   = [(h-ANCHOR_DATE).days for h in HORIZ]           # 8, 15, 22, 29
HLAB  = ["+1", "+2", "+3", "+4"]

COUNTRIES = ["DRC", "Uganda"]
SOURCE_COUNTRIES = "DRC;Uganda"
NEIGHBOURS = ["Republic of the Congo", "Central African Republic", "South Sudan",
              "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

# anchors (traceable to the files above)
ANCHOR = {("DRC","cases"): 3200, ("DRC","deaths"): 1405,
          ("Uganda","cases"):  20, ("Uganda","deaths"):    2}

# ------------------------------------------------------------------- utilities
def q(sorted_vals, p):
    n = len(sorted_vals)
    i = p*(n-1)
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    if lo == hi: return sorted_vals[lo]
    return sorted_vals[lo] + (i-lo)*(sorted_vals[hi]-sorted_vals[lo])

def five(vals):
    v = sorted(vals)
    return dict(median=q(v,.50), lo50=q(v,.25), hi50=q(v,.75), lo90=q(v,.05), hi90=q(v,.95))

def enforce(d):
    """ascending lo90 <= lo50 <= median <= hi50 <= hi90"""
    d["lo50"] = min(d["lo50"], d["median"]);  d["hi50"] = max(d["hi50"], d["median"])
    d["lo90"] = min(d["lo90"], d["lo50"]);    d["hi90"] = max(d["hi90"], d["hi50"])
    return d

def nb_draw(mean, cv_extra):
    """Negative-binomial style draw: gamma-mixed Poisson with extra CV."""
    if mean <= 0: return 0.0
    k = 1.0/(cv_extra**2)
    lam = random.gammavariate(k, mean/k)
    return lam

# ================================================================== 3.1 NUMBERS
# ---- DRC generative model ----------------------------------------------------
# Notification-only daily level and growth at the anchor, fitted in
# scripts/bdbv2026_fit_diagnostics.py to the INSP series with the 22-July
# harmonisation excess (+272 cases / +174 deaths) removed:
#   28 d window r=+0.0310/d (weekly 1.242, level 91.4/d)
#   21 d window r=+0.0341/d (weekly 1.269, level 93.4/d)
#   14 d window r=+0.0627/d (weekly 1.551, level 106.9/d)   <- lab scale-up contaminated
#   WHO log-linear, data to 12 Jul: +2.3%/d (95% CI 2.0-2.5)  -> weekly 1.173
LAMBDA0_MED, LAMBDA0_LSD = 97.0, 0.10      # daily notified confirmed cases at 2026-07-25
R0_MEAN,     R0_SD       = 0.0250, 0.0200  # daily log growth at the anchor
PHI_MEAN,    PHI_SD      = 0.80, 0.20      # weekly decay of the growth rate
RHO_MED,     RHO_LSD     = 0.595, 0.110    # deaths / lag-smoothed cases, per week
RHO_DRIFT                = -0.015          # per week, improving living-case ascertainment
P_BACKLOG                = 0.28            # weekly prob. of a harmonisation/backlog jump
BACKLOG_MED, BACKLOG_LSD = 150.0, 0.90     # jump size, cases
BACKLOG_DRATIO           = 0.62            # deaths added per case added in a backlog jump
CV_WEEK_C, CV_WEEK_D     = 0.10, 0.13

WINDOWS = [(1, 8), (9, 15), (16, 22), (23, 29)]   # days after ANCHOR_DATE

def sim_drc():
    """One draw. Returns dicts of reported and notification-only weekly totals."""
    lam0 = LAMBDA0_MED*math.exp(random.gauss(0, LAMBDA0_LSD))
    r0   = random.gauss(R0_MEAN, R0_SD)
    phi  = min(max(random.gauss(PHI_MEAN, PHI_SD), 0.30), 1.15)
    rho0 = RHO_MED*math.exp(random.gauss(0, RHO_LSD))
    rho0 = min(max(rho0, 0.36), 0.85)

    # daily notified cases on t = -13 .. 29 (t=0 is the anchor day)
    c = {}
    for t in range(-13, 30):
        if t <= 0:
            R = r0*t                                  # constant rate backwards
        else:
            # r(t) = r0 * phi^(t/7); integral 0..t
            if abs(math.log(phi)) < 1e-9:
                R = r0*t
            else:
                lp = math.log(phi)/7.0
                R = r0*(math.exp(lp*t)-1.0)/lp
        c[t] = lam0*math.exp(R)
    # deaths: rho x half-contemporaneous, half one-week-lagged cases
    d = {t: (rho0*(1+RHO_DRIFT*max(t,0)/7.0))*(0.5*c[t] + 0.5*c[t-7]) for t in range(0, 30)}
    d0 = {t: rho0*(0.5*c[t] + 0.5*c[t-7]) for t in range(-6, 1)}

    base_c = sum(c[t] for t in range(-6, 1))          # 7 d to the anchor, notified only
    base_d = sum(d0[t] for t in range(-6, 1))

    notif_c, notif_d, rep_c, rep_d = [], [], [], []
    for (a, b) in WINDOWS:
        mc = sum(c[t] for t in range(a, b+1))
        md = sum(d[t] for t in range(a, b+1))
        nc = nb_draw(mc, CV_WEEK_C)
        nd = nb_draw(md, CV_WEEK_D)
        notif_c.append(nc); notif_d.append(nd)
        bc = bd = 0.0
        if random.random() < P_BACKLOG:
            bc = BACKLOG_MED*math.exp(random.gauss(0, BACKLOG_LSD))
            bd = bc*BACKLOG_DRATIO*math.exp(random.gauss(0, 0.20))
        rep_c.append(nc+bc); rep_d.append(nd+bd)
    return dict(base_c=base_c, base_d=base_d,
                notif_c=notif_c, notif_d=notif_d, rep_c=rep_c, rep_d=rep_d)

# ---- Uganda generative model -------------------------------------------------
# Last confirmed case 2026-06-21; all 831/836 contacts released; 42-day countdown
# began 2026-07-16 (ends ~2026-08-27, i.e. AFTER +4).  Weekly importation hazard
# calibrated to 0 importations in the 4.9 weeks to 2026-07-25 while DRC weekly
# reported cases went 226 -> 777, lifted for the newly affected Uganda-border
# health zones Mahagi / Aru / Ariwara (Africa CDC 21 Jul).
UG_HAZ = [0.085, 0.085, 0.090, 0.095]          # P(>=1 new confirmed importation) per week
UG_CLUSTER_MEAN = 1.6                          # cases per importation event (incl. secondaries)
UG_CFR = 0.20                                  # P(a Uganda confirmed case dies & is confirmed)

def sim_uganda():
    wc, wd = [], []
    for h in UG_HAZ:
        n = 0
        if random.random() < h:
            n = 1
            while random.random() < (UG_CLUSTER_MEAN-1)/UG_CLUSTER_MEAN:
                n += 1
                if n >= 12: break
        k = sum(1 for _ in range(n) if random.random() < UG_CFR)
        wc.append(float(n)); wd.append(float(k))
    return wc, wd

# ---- run ---------------------------------------------------------------------
drc_new_c   = [[] for _ in range(4)]; drc_new_d   = [[] for _ in range(4)]
drc_cum_c   = [[] for _ in range(4)]; drc_cum_d   = [[] for _ in range(4)]
drc_gbar_c  = [[] for _ in range(4)]; drc_gbar_d  = [[] for _ in range(4)]
ug_new_c    = [[] for _ in range(4)]; ug_new_d    = [[] for _ in range(4)]
ug_cum_c    = [[] for _ in range(4)]; ug_cum_d    = [[] for _ in range(4)]
cfr_cum     = [[] for _ in range(4)]

for _ in range(NDRAW):
    s = sim_drc()
    cc = ANCHOR[("DRC","cases")]; dd = ANCHOR[("DRC","deaths")]
    for k in range(4):
        cc += s["rep_c"][k]; dd += s["rep_d"][k]
        drc_new_c[k].append(s["rep_c"][k]); drc_new_d[k].append(s["rep_d"][k])
        drc_cum_c[k].append(cc);            drc_cum_d[k].append(dd)
        cfr_cum[k].append(dd/cc)
        # regime metric on the NOTIFICATION-ONLY series (backlog jumps stripped)
        wk = 7.0/8.0 if k == 0 else 1.0
        gc = (s["notif_c"][k]*wk/max(s["base_c"],1e-9))**(1.0/(k+1))
        gd = (s["notif_d"][k]*wk/max(s["base_d"],1e-9))**(1.0/(k+1))
        drc_gbar_c[k].append(gc); drc_gbar_d[k].append(gd)
    wc, wd = sim_uganda()
    cc = ANCHOR[("Uganda","cases")]; dd = ANCHOR[("Uganda","deaths")]
    for k in range(4):
        cc += wc[k]; dd += wd[k]
        ug_new_c[k].append(wc[k]); ug_new_d[k].append(wd[k])
        ug_cum_c[k].append(cc);    ug_cum_d[k].append(dd)

print("=== DRC numbers (reported) ===")
for k in range(4):
    a = five(drc_new_c[k]); b = five(drc_cum_c[k]); c_ = five(drc_new_d[k]); d_ = five(drc_cum_d[k])
    f = five(cfr_cum[k])
    print(f"{HLAB[k]} {HORIZ[k]}  newC {a['lo90']:6.0f} {a['lo50']:6.0f} {a['median']:6.0f} {a['hi50']:6.0f} {a['hi90']:6.0f}"
          f" | cumC {b['median']:6.0f} | newD {c_['median']:5.0f} | cumD {d_['median']:6.0f} | cumCFR {f['median']:.3f}")
print("=== Uganda numbers ===")
for k in range(4):
    a = five(ug_new_c[k]); b = five(ug_cum_c[k]); c_ = five(ug_new_d[k]); d_ = five(ug_cum_d[k])
    print(f"{HLAB[k]} newC {a['lo90']:.0f}/{a['median']:.0f}/{a['hi90']:.0f}  cumC {b['lo90']:.0f}/{b['median']:.0f}/{b['hi90']:.0f}"
          f"  newD {c_['hi90']:.0f}  cumD {d_['lo90']:.0f}/{d_['median']:.0f}/{d_['hi90']:.0f}")

# ---- regime classification (3.2) --------------------------------------------
# geometric mean weekly factor of the notification-only series, endpoint vs now
TH_DECL, TH_PLAT, TH_REACC = 0.96, 1.06, 1.35
def regimes(gs):
    n = len(gs)
    pk = sum(1 for g in gs if g <  TH_DECL)/n
    pl = sum(1 for g in gs if TH_DECL <= g < TH_PLAT)/n
    ct = sum(1 for g in gs if TH_PLAT <= g <= TH_REACC)/n
    ra = sum(1 for g in gs if g > TH_REACC)/n
    return dict(peak_decline=pk, plateau=pl, continued_trend=ct, reacceleration=ra)

print("\n=== DRC raw regime shares (MC) ===")
for k in range(4):
    rc = regimes(drc_gbar_c[k]); rd = regimes(drc_gbar_d[k])
    print(f"{HLAB[k]} cases  ct {rc['continued_trend']:.3f} re {rc['reacceleration']:.3f} "
          f"pl {rc['plateau']:.3f} pk {rc['peak_decline']:.3f}  any {1-rc['continued_trend']:.3f}")
    print(f"    deaths ct {rd['continued_trend']:.3f} re {rd['reacceleration']:.3f} "
          f"pl {rd['plateau']:.3f} pk {rd['peak_decline']:.3f}  any {1-rd['continued_trend']:.3f}")

import json
json.dump({
  "drc": {"new_c":[five(x) for x in drc_new_c], "cum_c":[five(x) for x in drc_cum_c],
          "new_d":[five(x) for x in drc_new_d], "cum_d":[five(x) for x in drc_cum_d],
          "cfr":[five(x) for x in cfr_cum],
          "reg_c":[regimes(x) for x in drc_gbar_c], "reg_d":[regimes(x) for x in drc_gbar_d]},
  "ug":  {"new_c":[five(x) for x in ug_new_c], "cum_c":[five(x) for x in ug_cum_c],
          "new_d":[five(x) for x in ug_new_d], "cum_d":[five(x) for x in ug_cum_d]},
}, open("/tmp/claude-0/-home-user-Ebola-Forecast-Claude-all-data-Full/5e91208b-7fd1-5599-a812-258c9ffcb417/scratchpad/mc.json","w"), indent=1)
print("\nwrote scratchpad/mc.json")
