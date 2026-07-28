#!/usr/bin/env python3
"""
2026 Bundibugyo virus disease (BDBV) outbreak - COMBINED forecast engine.
forecast_date = 2026-07-28.  Writes all five CSVs under forecasts/all/.

OUTBREAK DATA -- repository only
  data/processed/DRC_numerical_data_daily.csv                  INSP sitreps (INRB-UMIE/BDBV2026-Data)
  data/processed/uganda/numerical_data_uganda_cases.csv        Uganda MoH dashboard
  data/processed/uganda/numerical_data_uganda_numerical_values.csv
  data/{context,spread,npi,pharma}-summaries/*.json            INSP / WHO AFRO / Africa CDC digests
  data/web_research/*.json                                     screened literature + news
  data/raw/bdbv2026_mobility_data/                             OSRM, Flowminder, IOM DTM, Imperial PoE

METHOD PARAMETERS -- external, cited in reasoning/2026-07-28_all-forecast-full.md
  generation time gamma mean 15.3 d SD 9.3 d   WHO Ebola Response Team, NEJM 2014;371:1481-95
  r -> R                                       Wallinga & Lipsitch, Proc R Soc B 2007;274:599-604
  bending (sub-exponential -> logistic) growth  generalized-logistic growth family, Chowell et al.
  right-truncation / backfill decomposition     epinowcast; NobBS (McGough et al., PLoS Comput Biol 2020)
  under-ascertainment analogue                  CDC EbolaResponse correction factor 2.5 (MMWR 2014)
"""
import csv, math, random, json, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
OUT  = ROOT/"forecasts"/"all"
random.seed(20260728)
NDRAW = 300_000

# ============================================================ SHARED FRAME (Step 2)
FORECAST_DATE       = dt.date(2026, 7, 28)
ANCHOR_DATE         = dt.date(2026, 7, 25)   # latest INSP sitrep in-repo (SitRep n72, 25-07-2026)
CURRENT_WEEK_ENDING = dt.date(2026, 7, 26)   # most recent Sunday reporting week-ending
HORIZ = [dt.date(2026,8,2), dt.date(2026,8,9), dt.date(2026,8,16), dt.date(2026,8,23)]
DFA   = [(h-ANCHOR_DATE).days for h in HORIZ]                 # 8, 15, 22, 29
HLAB  = ["+1", "+2", "+3", "+4"]
COUNTRIES = ["DRC", "Uganda"]
SOURCE_COUNTRIES = "DRC;Uganda"
NEIGHBOURS = ["Republic of the Congo", "Central African Republic", "South Sudan",
              "Rwanda", "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
ANCHOR = {("DRC","cases"):3200, ("DRC","deaths"):1405,
          ("Uganda","cases"):20, ("Uganda","deaths"):2}

# ---------------------------------------------------------------------- helpers
def q(v,p):
    n=len(v); i=p*(n-1); lo,hi=int(math.floor(i)),int(math.ceil(i))
    return v[lo] if lo==hi else v[lo]+(i-lo)*(v[hi]-v[lo])
def five(vals):
    v=sorted(vals)
    return dict(median=q(v,.50),lo50=q(v,.25),hi50=q(v,.75),lo90=q(v,.05),hi90=q(v,.95))
def asc(d):
    d["lo50"]=min(d["lo50"],d["median"]); d["hi50"]=max(d["hi50"],d["median"])
    d["lo90"]=min(d["lo90"],d["lo50"]);   d["hi90"]=max(d["hi90"],d["hi50"]);  return d
def gam_mix(mean,cv):
    if mean<=0: return 0.0
    k=1.0/cv**2; return random.gammavariate(k, mean/k)

# ========================================================= DRC generative model
# Notification-only level and growth at the anchor (22-Jul harmonisation excess of
# +272 cases / +174 deaths removed; see scripts/bdbv2026_fit_diagnostics.py):
#   28 d  r=+0.0310/d  weekly 1.242  level 91.4/d
#   21 d  r=+0.0341/d  weekly 1.269  level 93.4/d
#   14 d  r=+0.0627/d  weekly 1.551  level 106.9/d  (contaminated by lab scale-up)
#   WHO log-linear to 12 Jul: +2.3%/d (95% CI 2.0-2.5) -> weekly 1.173
LAM0_MED, LAM0_LSD = 97.0, 0.10
R0_MEAN,  R0_SD    = 0.0255, 0.0170     # daily log growth now
RINF_MEAN,RINF_SD  = 0.0020, 0.0300     # asymptotic daily log growth (control bites)
TAU_MED,  TAU_LSD  = 28.0, 0.55         # days over which r bends from r0 to r_inf
RHO_MED,  RHO_LSD  = 0.580, 0.110       # weekly deaths / lag-smoothed cases
RHO_DRIFT          = -0.020             # per week (living-case ascertainment improving)
P_BACKLOG          = 0.28
BACK_MED, BACK_LSD = 150.0, 0.90
BACK_DRATIO        = 0.62
CV_WEEK_C, CV_WEEK_D = 0.10, 0.13       # reporting/observation noise
CV_PROC              = 0.05             # transmission process noise (regime metric)
WINDOWS = [(1,8),(9,15),(16,22),(23,29)]

def sim_drc():
    lam0 = LAM0_MED*math.exp(random.gauss(0,LAM0_LSD))
    r0   = random.gauss(R0_MEAN,R0_SD)
    rinf = random.gauss(RINF_MEAN,RINF_SD)
    tau  = TAU_MED*math.exp(random.gauss(0,TAU_LSD))
    rho0 = min(max(RHO_MED*math.exp(random.gauss(0,RHO_LSD)),0.36),0.85)
    def cumR(t):                       # integral of r(s)=rinf+(r0-rinf)e^{-s/tau}
        if t<=0: return r0*t
        return rinf*t + (r0-rinf)*tau*(1.0-math.exp(-t/tau))
    c={t: lam0*math.exp(cumR(t)) for t in range(-13,30)}
    d={t: rho0*(1+RHO_DRIFT*max(t,0)/7.0)*(0.5*c[t]+0.5*c[t-7]) for t in range(-6,30)}
    base_c=sum(c[t] for t in range(-6,1)); base_d=sum(d[t] for t in range(-6,1))
    nc_,nd_,rc_,rd_,uc_,ud_=[],[],[],[],[],[]
    for (a,b) in WINDOWS:
        mc=sum(c[t] for t in range(a,b+1)); md=sum(d[t] for t in range(a,b+1))
        uc_.append(gam_mix(mc,CV_PROC)); ud_.append(gam_mix(md,CV_PROC))   # underlying
        nc=gam_mix(mc,CV_WEEK_C); nd=gam_mix(md,CV_WEEK_D)
        nc_.append(nc); nd_.append(nd)
        bc=bd=0.0
        if random.random()<P_BACKLOG:
            bc=BACK_MED*math.exp(random.gauss(0,BACK_LSD))
            bd=bc*BACK_DRATIO*math.exp(random.gauss(0,0.20))
        rc_.append(nc+bc); rd_.append(nd+bd)
    return base_c,base_d,uc_,ud_,rc_,rd_

# ====================================================== Uganda generative model
# Last confirmed case 2026-06-21; 831/836 contacts all released; 42-day countdown
# opened 2026-07-16, closes ~2026-08-27 i.e. AFTER +4.  Weekly importation hazard
# calibrated on 0 importations in the 4.9 weeks to 2026-07-25 (DRC weekly reported
# cases 226 -> 777 over the same span), lifted for the newly affected Uganda-border
# health zones Mahagi (15 Jul), Ariwara (11 Jul) and Aru.
UG_HAZ=[0.085,0.085,0.090,0.095]
UG_P_BIGCLUSTER=0.15; UG_SMALL_MEAN=1.5; UG_BIG_MEAN=5.0
UG_CFR=0.20
def geo(mean):
    n=1
    while random.random() < (mean-1)/mean:
        n+=1
        if n>=30: break
    return n
def sim_uganda():
    wc,wd=[],[]
    for h in UG_HAZ:
        n=0
        if random.random()<h:
            n=geo(UG_BIG_MEAN) if random.random()<UG_P_BIGCLUSTER else geo(UG_SMALL_MEAN)
        k=sum(1 for _ in range(n) if random.random()<UG_CFR)
        wc.append(float(n)); wd.append(float(k))
    return wc,wd

# ------------------------------------------------------------------------- run
D={k:[[] for _ in range(4)] for k in
   ["nc","nd","cc","cd","gc","gd","cfr","unc","ucc","und","ucd"]}
for _ in range(NDRAW):
    bc,bd,uc,ud,rc,rd=sim_drc()
    cc=ANCHOR[("DRC","cases")]; dd=ANCHOR[("DRC","deaths")]
    for k in range(4):
        cc+=rc[k]; dd+=rd[k]
        D["nc"][k].append(rc[k]); D["nd"][k].append(rd[k])
        D["cc"][k].append(cc);    D["cd"][k].append(dd); D["cfr"][k].append(dd/cc)
        wk = 7.0/8.0 if k==0 else 1.0
        # NET change at the end of +k vs now, expressed as the geometric-mean
        # weekly factor so one threshold set is comparable across horizons.
        D["gc"][k].append((uc[k]*wk/max(bc,1e-9))**(1.0/(k+1)))
        D["gd"][k].append((ud[k]*wk/max(bd,1e-9))**(1.0/(k+1)))
    wc,wd=sim_uganda()
    cc=ANCHOR[("Uganda","cases")]; dd=ANCHOR[("Uganda","deaths")]
    for k in range(4):
        cc+=wc[k]; dd+=wd[k]
        D["unc"][k].append(wc[k]); D["und"][k].append(wd[k])
        D["ucc"][k].append(cc);    D["ucd"][k].append(dd)

# ============================================================ 3.1  NUMBERS rows
def ints(d):
    o={k:int(round(max(v,0))) for k,v in d.items()}
    o["lo50"]=min(o["lo50"],o["median"]); o["hi50"]=max(o["hi50"],o["median"])
    o["lo90"]=min(o["lo90"],o["lo50"]);   o["hi90"]=max(o["hi90"],o["hi50"])
    if o["median"]==0 and o["hi90"]==0: o["hi90"]=1          # never a degenerate upper bound
    return o

numbers=[]
summary={}
for country,keys in (("DRC",("nc","nd","cc","cd")),("Uganda",("unc","und","ucc","ucd"))):
    nc,nd,cc,cd=keys
    new_c=[ints(asc(five(D[nc][k]))) for k in range(4)]
    new_d=[ints(asc(five(D[nd][k]))) for k in range(4)]
    cum_c=[ints(asc(five(D[cc][k]))) for k in range(4)]
    cum_d=[ints(asc(five(D[cd][k]))) for k in range(4)]
    # enforce cumulative median == anchor + running sum of weekly-new medians
    rc=ANCHOR[(country,"cases")]; rd_=ANCHOR[(country,"deaths")]
    for k in range(4):
        rc+=new_c[k]["median"]; rd_+=new_d[k]["median"]
        cum_c[k]["median"]=rc;  cum_d[k]["median"]=rd_
        cum_c[k]=ints(cum_c[k]); cum_d[k]=ints(cum_d[k])
        for o,a in ((cum_c[k],ANCHOR[(country,"cases")]),(cum_d[k],ANCHOR[(country,"deaths")])):
            for kk in o:
                if o[kk]<a: o[kk]=a
            if o["hi90"]<=a: o["hi90"]=a+1     # never a degenerate upper bound
    summary[country]=dict(new_c=new_c,new_d=new_d,cum_c=cum_c,cum_d=cum_d)
    for metric,typ,arr in (("cases","new",new_c),("cases","cumulative",cum_c),
                           ("deaths","new",new_d),("deaths","cumulative",cum_d)):
        for k in range(4):
            o=arr[k]
            numbers.append([FORECAST_DATE,ANCHOR_DATE,DFA[k],country,metric,typ,HLAB[k],HORIZ[k],
                            o["median"],o["lo50"],o["hi50"],o["lo90"],o["hi90"]])

# ====================================================== 3.2  TURNING POINTS rows
# Net level ratio of the UNDERLYING (backlog-stripped) weekly notification series
# at the end of +k against the 7 days to the anchor.  Endpoint, not the extreme.
TH_DECL, TH_PLAT, TH_REACC = 0.95, 1.10, 1.32
def regimes(gs,k):
    n=len(gs)
    pk=sum(1 for g in gs if g<TH_DECL)/n
    pl=sum(1 for g in gs if TH_DECL<=g<TH_PLAT)/n
    ra=sum(1 for g in gs if g>TH_REACC)/n
    ct=1.0-pk-pl-ra
    return dict(peak_decline=pk,plateau=pl,continued_trend=ct,reacceleration=ra)

drc_case_reg=[regimes(D["gc"][k],k) for k in range(4)]
drc_death_raw=[regimes(D["gd"][k],k) for k in range(4)]
# deaths lag cases by roughly half a generation of reporting: the death series
# reveals a case-side turn about one reporting week later.  Published death
# regimes = lag blend of the case regimes, which also enforces
# any_substantial(deaths,k) <= any_substantial(cases,k).
ZERO=dict(peak_decline=0.0,plateau=0.0,continued_trend=1.0,reacceleration=0.0)
drc_death_reg=[]
for k in range(4):
    prev = ZERO if k==0 else drc_case_reg[k-1]
    bl={e:0.60*prev[e]+0.40*drc_case_reg[k][e] for e in ZERO}
    any_c = 1.0-drc_case_reg[k]["continued_trend"]
    any_b = 1.0-bl["continued_trend"]
    cap   = 0.90*any_c                       # deaths always strictly below cases
    if any_b > cap and any_b > 0:
        sc = cap/any_b
        bl = {e:(bl[e]*sc if e!="continued_trend" else 1.0-cap) for e in ZERO}
    drc_death_reg.append(bl)

# Uganda: the current regime is an interrupted chain (0 new confirmed cases for
# 4.9 weeks, all contacts released, day-42 falls after +4).
#   continued_trend  = the chain stays interrupted through +k
#   plateau          = isolated importation(s) detected and contained, no onward generation
#   reacceleration   = importation with >=1 onward generation
#   peak_decline     = a previously undetected chain surfaces and is extinguished in-window
ug_cum=[]; p=1.0
for h in UG_HAZ: p*= (1-h); ug_cum.append(1-p)
def ug_split(anyp,sh=(0.62,0.26,0.12)):
    return dict(continued_trend=1-anyp, plateau=anyp*sh[0],
                reacceleration=anyp*sh[1], peak_decline=anyp*sh[2])
ug_case_reg=[ug_split(a) for a in ug_cum]
UG_DEATH_ANY=[0.04,0.06,0.08,0.10]        # P(regime-changing new CONFIRMED death by +k)
ug_death_reg=[ug_split(a,(0.65,0.23,0.12)) for a in UG_DEATH_ANY]

turning=[]
REG={("DRC","cases"):drc_case_reg,("DRC","deaths"):drc_death_reg,
     ("Uganda","cases"):ug_case_reg,("Uganda","deaths"):ug_death_reg}
for country in COUNTRIES:
    for metric in ("cases","deaths"):
        for k in range(4):
            r=dict(REG[(country,metric)][k])
            # round to 2 dp, keep interior, force the four regimes to sum to 1
            v={e:min(max(round(r[e],2),0.01),0.97) for e in
               ("continued_trend","reacceleration","plateau","peak_decline")}
            drift=round(1.0-sum(v.values()),2)
            v["continued_trend"]=round(v["continued_trend"]+drift,2)
            anyc=round(v["reacceleration"]+v["plateau"]+v["peak_decline"],2)
            v["continued_trend"]=round(1.0-anyc,2)
            for ev,pv in (("continued_trend",v["continued_trend"]),
                          ("any_substantial_change",anyc),
                          ("plateau",v["plateau"]),("peak_decline",v["peak_decline"]),
                          ("reacceleration",v["reacceleration"])):
                turning.append([FORECAST_DATE,ANCHOR_DATE,DFA[k],country,metric,ev,HLAB[k],
                                HORIZ[k],f"{pv:.2f}"])

# ============================================================== 3.3  SPILLOVER
# 4-week cumulative P(>=1 confirmed imported case).  Anchored on:
#  - 0 land-border neighbour importations in the 10 weeks of substantial DRC
#    transmission (only Uganda, plus air-linked France and Germany responder cases)
#  - Lancet ID stochastic SEIRD (Chamla et al., 25 Jun 2026, doi 10.1016/S1473-3099(26)00320-8)
#    12-week importation: Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%
#    -> 4-week equivalents 1-(1-p)^(1/3): S Sudan 0.325, Rwanda 0.030, Burundi 0.007
#  - Imperial/MRC-GIDA point-of-entry passenger volumes (in-repo mobility mirror)
#  - active DRC border-zone transmission: Mahagi / Aru / Ariwara (Uganda + South Sudan)
#    and the Haut-Uele extension (Wamba, Pawa, Isiro, Boma Mangbetu, Rungu)
P_IMP4={"South Sudan":0.15,"Rwanda":0.055,"Central African Republic":0.030,
        "Burundi":0.030,"Kenya":0.030,"Tanzania":0.020,"Republic of the Congo":0.015,
        "Zambia":0.010,"Angola":0.010}
P_LOC_GIVEN_IMP={"South Sudan":0.40,"Rwanda":0.20,"Central African Republic":0.45,
        "Burundi":0.35,"Kenya":0.25,"Tanzania":0.25,"Republic of the Congo":0.35,
        "Zambia":0.25,"Angola":0.30}
RAMP=[1.0,1.12,1.2544,1.4049]                  # weekly hazard rises with DRC incidence
cum=[sum(RAMP[:i+1])/sum(RAMP) for i in range(4)]
def ramp_cum(p4):
    H=-math.log(1-p4)
    return [1-math.exp(-H*c) for c in cum]

spread=[]; any_imp=[0.0]*4; any_loc=[0.0]*4
prod_i=[1.0]*4; prod_l=[1.0]*4
per={}
for nb in NEIGHBOURS:
    pi=ramp_cum(P_IMP4[nb]); pl=[x*P_LOC_GIVEN_IMP[nb] for x in pi]
    per[nb]=(pi,pl)
    for k in range(4):
        prod_i[k]*=(1-pi[k]); prod_l[k]*=(1-pl[k])
any_imp=[1-x for x in prod_i]; any_loc=[1-x for x in prod_l]
for nb in NEIGHBOURS+["ANY_NEIGHBOUR"]:
    pi,pl=(any_imp,any_loc) if nb=="ANY_NEIGHBOUR" else per[nb]
    for ev,arr in (("imported_case",pi),("local_transmission",pl)):
        for k in range(4):
            spread.append([FORECAST_DATE,ANCHOR_DATE,DFA[k],SOURCE_COUNTRIES,nb,ev,HLAB[k],
                           HORIZ[k],f"{arr[k]:.4f}"])

# ========================================================== 3.4  UNDERREPORTING
# One reporting-rate distribution per country x metric, carried through the same
# quantiles.  A single latent severity z makes reporting_rate, underreporting_rate
# and underreporting_factor exactly coherent at every quantile.
#  DRC cases   : WHO "2-4x official" (STAT/AP 22 Jul), WHO DG "more than double"
#                (Al Jazeera 25 Jul); Ituri test positivity 33-63%; >80% of cases
#                outside known chains; ~10,000 of ~97,000 expected contacts listed.
#                Historical analogue: CDC EbolaResponse correction factor 2.5.
#  DRC deaths  : better ascertained (active community-death swabbing) but ~2/3 of
#                deaths occur in the community and post-mortem swabbing is refused
#                or unavailable on many days; Ituri burial alert reporting 40%.
#  Uganda      : 2,482 tested for 20 confirmed (0.8% positivity), all 831/836
#                contacts completed follow-up.  Confirmed vs total incl. probable:
#                cases 20/21 = 0.952, deaths 2/3 = 0.667 -> a data-anchored gap.
# logit-normal on reporting_rate: logit(rr) = logit(median) - s*z, z = latent
# "reporting is worse than assumed" driver.  A logit link keeps every quantile
# strictly inside (0,1) - reporting_rate never touches 1.0 - and lets the
# intervals stay wide.
RR = {  # (median reporting_rate, logit-scale SD)
 ("DRC","cases"):    (0.400,0.60),
 ("DRC","deaths"):   (0.550,0.55),
 ("Uganda","cases"): (0.870,0.62),
 ("Uganda","deaths"):(0.780,0.70),
}
def logit(x):    return math.log(x/(1-x))
def invlogit(x): return 1.0/(1.0+math.exp(-x))
def rr_at(med,s,z):  return invlogit(logit(med) - s*z)
ZQ={"lo90":-1.6449,"lo50":-0.6745,"median":0.0,"hi50":0.6745,"hi90":1.6449}
under=[]
UNDER_RATE={}
for country in COUNTRIES:
    for metric in ("cases","deaths"):
        med,lsd=RR[(country,metric)]
        rr={k: rr_at(med,lsd,-z) for k,z in ZQ.items()}   # higher quantile = better reporting
        ur={"median":1-rr["median"],"lo50":1-rr["hi50"],"hi50":1-rr["lo50"],
            "lo90":1-rr["hi90"],"hi90":1-rr["lo90"]}
        uf={"median":1/rr["median"],"lo50":1/rr["hi50"],"hi50":1/rr["lo50"],
            "lo90":1/rr["hi90"],"hi90":1/rr["lo90"]}
        UNDER_RATE[(country,metric)]=ur
        for qty,vals,nd in (("reporting_rate",rr,3),("underreporting_rate",ur,3),
                            ("underreporting_factor",uf,2)):
            v=asc(dict(vals))
            under.append([FORECAST_DATE,ANCHOR_DATE,country,metric,qty]+
                         [f"%.{nd}f"%v[k] for k in ("median","lo50","hi50","lo90","hi90")])

# ========================================================= 3.5  LATE REPORTING
# Cohort = the reporting week ending 2026-07-26.  Decomposition per draw:
#   unreported_this_week   = U_perm + B_total
#   late_report_+k         = s_k * B_total
#   still_unreported_+k    = U_perm + B_total*(1 - sum_{j<=k} s_j)
# U_perm is the SAME latent quantity as 3.4's underreporting_rate, so
# still_unreported_+4 = U_perm + s_resid*B_total >= underreporting_rate by construction.
# B_total (recoverable backfill, as a fraction of the week's true cases) is sized on
#  - the missing 7th day of the cohort week (data end 2026-07-25, week ends 07-26)
#  - the 22-Jul harmonisation, +272 cases / +174 deaths onto a 2,536-case cumulative
#  - INSP's standing caveat that recent figures reflect notification delays and
#    progressive data consolidation; Haut-Uele database still under harmonisation
#  - >4-day waits for some Ebola test results (STAT/AP 22 Jul)
# b = share of the cohort week's EVENTUAL reported total still to be added, so that
#   unreported_this_week = U_perm + (1-U_perm)*b  (bounded, and monotone in z when
#   the lognormal SD on b exceeds s_u*(1-reporting_rate), which holds for all four).
#   DRC cases  b=0.275 : ~13-14% is the 7th cohort day (2026-07-26, absent from the
#     series, which ends 2026-07-25) + ~13% delayed confirmation / DHIS2 consolidation
#   DRC deaths b=0.182 : the 20-25 Jul block already absorbed the 174 harmonised
#     deaths, so proportionally less remains; missing day ~10% + swab/lab lag ~8%
#   Uganda     b=0.069 / 0.077 : missing day plus a short two-mobile-lab turnaround
BT={("DRC","cases"):(0.275,0.60),("DRC","deaths"):(0.182,0.55),
    ("Uganda","cases"):(0.069,0.50),("Uganda","deaths"):(0.077,0.50)}
SHARES={("DRC","cases"):(0.50,0.20,0.11,0.09),("DRC","deaths"):(0.46,0.21,0.12,0.11),
        ("Uganda","cases"):(0.55,0.22,0.11,0.07),("Uganda","deaths"):(0.50,0.22,0.13,0.08)}
late=[]
LATE_STILL4={}
for country in COUNTRIES:
    for metric in ("cases","deaths"):
        medU,lsdU=RR[(country,metric)]
        medB,lsdB=BT[(country,metric)]
        s=SHARES[(country,metric)]
        rows={}
        for qk,z in ZQ.items():
            # z is the shared "reporting is worse" driver: U_perm is exactly 3.4's
            # underreporting_rate at the same quantile, B is the recoverable backfill.
            U=1.0-rr_at(medU,lsdU,z)
            B=(1.0-U)*medB*math.exp(lsdB*z)          # recoverable backfill share of TRUE
            unrep=U+B
            lr=[s[i]*B for i in range(4)]
            still=[U+B*(1-sum(s[:i+1])) for i in range(4)]
            rows[qk]=(unrep,lr,still)
        u=asc({k:rows[k][0] for k in ZQ})
        LATE_STILL4[(country,metric)]=rows["median"][2][3]
        late.append([FORECAST_DATE,ANCHOR_DATE,CURRENT_WEEK_ENDING,country,metric,
                     "unreported_this_week",0,CURRENT_WEEK_ENDING]+
                    ["%.3f"%u[k] for k in ("median","lo50","hi50","lo90","hi90")])
        for i in range(4):
            lrq=asc({k:rows[k][1][i] for k in ZQ})
            late.append([FORECAST_DATE,ANCHOR_DATE,CURRENT_WEEK_ENDING,country,metric,
                         "late_report_fraction",HLAB[i],HORIZ[i]]+
                        ["%.3f"%lrq[k] for k in ("median","lo50","hi50","lo90","hi90")])
        for i in range(4):
            stq=asc({k:rows[k][2][i] for k in ZQ})
            late.append([FORECAST_DATE,ANCHOR_DATE,CURRENT_WEEK_ENDING,country,metric,
                         "still_unreported_fraction",HLAB[i],HORIZ[i]]+
                        ["%.3f"%stq[k] for k in ("median","lo50","hi50","lo90","hi90")])

# ==================================================================== write out
def write(sub,header,rows):
    p=OUT/sub; p.mkdir(parents=True,exist_ok=True)
    f=p/f"{FORECAST_DATE}_full.csv"
    n=1
    while f.exists():
        n+=1; f=p/f"{FORECAST_DATE}_full_v{n}.csv"
    with open(f,"w",newline="") as fh:
        w=csv.writer(fh); w.writerow(header); w.writerows(rows)
    print("wrote",f,len(rows),"rows")
    return f

paths={}
paths["numbers"]=write("numbers",
 ["forecast_date","anchor_date","days_from_anchor","country","metric","type","horizon",
  "horizon_date","median","lo50","hi50","lo90","hi90"],numbers)
paths["turning_points"]=write("turning_points",
 ["forecast_date","anchor_date","days_from_anchor","country","metric","event","horizon",
  "horizon_date","probability"],turning)
paths["spread"]=write("spread",
 ["forecast_date","anchor_date","days_from_anchor","source_countries","neighbour_country",
  "event","horizon","horizon_date","probability"],spread)
paths["underreporting"]=write("underreporting",
 ["forecast_date","anchor_date","country","metric","quantity","median","lo50","hi50",
  "lo90","hi90"],under)
paths["future_underreporting"]=write("future_underreporting",
 ["forecast_date","anchor_date","current_week_ending","country","metric","quantity","horizon",
  "horizon_week_ending","median","lo50","hi50","lo90","hi90"],late)

# ------------------------------------------------------------------ diagnostics
print("\n--- DRC reported path ---")
for k in range(4):
    a=summary["DRC"]["new_c"][k]; b=summary["DRC"]["cum_c"][k]
    c_=summary["DRC"]["new_d"][k]; d_=summary["DRC"]["cum_d"][k]
    print(f"{HLAB[k]} {HORIZ[k]} newC {a['lo90']:5d}|{a['lo50']:5d}|{a['median']:5d}|{a['hi50']:5d}|{a['hi90']:6d}"
          f"  cumC {b['median']:5d}  newD {c_['median']:4d}  cumD {d_['median']:5d}"
          f"  cumCFR {d_['median']/b['median']:.3f}")
print("--- Uganda ---")
for k in range(4):
    a=summary["Uganda"]["new_c"][k]; b=summary["Uganda"]["cum_c"][k]
    c_=summary["Uganda"]["new_d"][k]; d_=summary["Uganda"]["cum_d"][k]
    print(f"{HLAB[k]} newC {a['median']}|{a['hi90']}  cumC {b['median']}|{b['hi90']}"
          f"  newD {c_['median']}|{c_['hi90']}  cumD {d_['median']}|{d_['hi90']}")
print("--- DRC regimes (cases raw MC / deaths lag-blend) ---")
for k in range(4):
    rc=drc_case_reg[k]; rd=drc_death_reg[k]; rr=drc_death_raw[k]
    print(f"{HLAB[k]} C ct{rc['continued_trend']:.2f} re{rc['reacceleration']:.2f} "
          f"pl{rc['plateau']:.2f} pk{rc['peak_decline']:.2f} any{1-rc['continued_trend']:.2f}"
          f" || D ct{rd['continued_trend']:.2f} any{1-rd['continued_trend']:.2f}"
          f" (direct-MC any {1-rr['continued_trend']:.2f})")
print("--- spillover ANY ---")
for k in range(4): print(f"{HLAB[k]} imported {any_imp[k]:.4f}  local {any_loc[k]:.4f}"
                         f"  max {max(per[n][0][k] for n in NEIGHBOURS):.4f}"
                         f"  sum {sum(per[n][0][k] for n in NEIGHBOURS):.4f}")
json.dump({k:str(v) for k,v in paths.items()},
          open("/tmp/claude-0/-home-user-Ebola-Forecast-Claude-all-data-Full/5e91208b-7fd1-5599-a812-258c9ffcb417/scratchpad/paths.json","w"))
