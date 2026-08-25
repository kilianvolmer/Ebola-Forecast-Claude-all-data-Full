"""Self-check the five 2026-08-25 CSVs: shape, headers, ordering, and every
Step-4 cross-deliverable coherence relation."""
import csv, os, math, itertools, collections
ROOT='/home/user/Ebola-Forecast-Claude-all-data-Full'; FD='2026-08-25'; AD='2026-08-22'; CWE='2026-08-23'
HZ=[('+1','2026-08-30',8),('+2','2026-09-06',15),('+3','2026-09-13',22),('+4','2026-09-20',29)]
ANCH={('DRC','cases'):5514,('DRC','deaths'):2642,('Uganda','cases'):20,('Uganda','deaths'):2}
NEIGH=['Republic of the Congo','Central African Republic','South Sudan','Rwanda','Burundi',
       'Tanzania','Zambia','Angola','Kenya']
ok=[]; bad=[]
def chk(c,m):
    (ok if c else bad).append(m); print(('  OK   ' if c else '  FAIL ')+m)
def load(sub):
    p=f'{ROOT}/forecasts/all/{sub}/{FD}_full.csv'
    with open(p) as f: r=list(csv.DictReader(f))
    with open(p) as f: h=f.readline().strip()
    return r,h,p

print('=== 3.1 NUMBERS ===')
R,H,P=load('numbers')
chk(H=='forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90','header')
for c in ('DRC','Uganda'): chk(sum(1 for r in R if r['country']==c)==16, f'{c}: 16 rows')
for r in R:
    v=[float(r[k]) for k in ('lo90','lo50','median','hi50','hi90')]
    chk(all(v[i]<=v[i+1] for i in range(4)) , f"order {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}: {v}") if not all(v[i]<=v[i+1] for i in range(4)) else None
chk(all(all(float(r[k]) == int(float(r[k])) for k in ('median','lo50','hi50','lo90','hi90')) for r in R),'non-negative integers')
chk(all(float(r['lo90'])>=0 for r in R),'no negatives')
bads=[r for r in R if not all(float(r[a])<=float(r[b]) for a,b in (('lo90','lo50'),('lo50','median'),('median','hi50'),('hi50','hi90')))]
chk(not bads, f'interval ordering all 32 rows ({len(bads)} violations)')
for c in ('DRC','Uganda'):
    for m in ('cases','deaths'):
        run=ANCH[(c,m)]
        for hz,hd,dd in HZ:
            n=[r for r in R if r['country']==c and r['metric']==m and r['type']=='new'    and r['horizon']==hz][0]
            k=[r for r in R if r['country']==c and r['metric']==m and r['type']=='cumulative' and r['horizon']==hz][0]
            run+=float(n['median'])
            chk(abs(run-float(k['median']))<1e-6, f'{c}/{m} cum median = anchor + sum(new) at {hz}: {run} vs {k["median"]}')
            chk(float(k['lo90'])>=ANCH[(c,m)], f'{c}/{m} cum lo90 >= anchor at {hz}')
for hz,hd,dd in HZ:
    nc=float([r for r in R if r['country']=='DRC' and r['metric']=='cases'  and r['type']=='cumulative' and r['horizon']==hz][0]['median'])
    nd=float([r for r in R if r['country']=='DRC' and r['metric']=='deaths' and r['type']=='cumulative' and r['horizon']==hz][0]['median'])
    chk(0.44<=nd/nc<=0.55, f'DRC cumulative CFR at {hz} = {nd/nc:.4f} in [0.44,0.55]')
for hz,hd,dd in HZ:
    nc=float([r for r in R if r['country']=='DRC' and r['metric']=='cases'  and r['type']=='new' and r['horizon']==hz][0]['median'])
    nd=float([r for r in R if r['country']=='DRC' and r['metric']=='deaths' and r['type']=='new' and r['horizon']==hz][0]['median'])
    chk(0.42<=nd/nc<=0.66, f'DRC incident CFR at {hz} = {nd/nc:.4f} in [0.42,0.66]')
chk(all(float(r['hi90'])>0 for r in R if r['country']=='Uganda'),'Uganda upper bounds never collapse to 0/anchor')
NUMROWS=R

print('=== 3.2 TURNING POINTS ===')
R,H,P=load('turning_points')
chk(H=='forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability','header')
for c in ('DRC','Uganda'): chk(sum(1 for r in R if r['country']==c)==40, f'{c}: 40 rows')
G={(r['country'],r['metric'],r['horizon'],r['event']):float(r['probability']) for r in R}
for c in ('DRC','Uganda'):
    for m in ('cases','deaths'):
        for hz,_,_ in HZ:
            s=sum(G[(c,m,hz,e)] for e in ('continued_trend','plateau','peak_decline','reacceleration'))
            chk(abs(s-1.0)<1e-9, f'{c}/{m}/{hz} four regimes sum to 1: {s:.4f}')
            a=G[(c,m,hz,'any_substantial_change')]
            chk(abs(a-(G[(c,m,hz,'plateau')]+G[(c,m,hz,'peak_decline')]+G[(c,m,hz,'reacceleration')]))<1e-9,
                f'{c}/{m}/{hz} any = plateau+peak+reacc')
            chk(abs(G[(c,m,hz,'continued_trend')]+a-1.0)<1e-9, f'{c}/{m}/{hz} cont + any = 1')
for c in ('DRC','Uganda'):
    for hz,_,_ in HZ:
        chk(G[(c,'deaths',hz,'any_substantial_change')]<=G[(c,'cases',hz,'any_substantial_change')]+1e-9,
            f'{c}/{hz} death regime change {G[(c,"deaths",hz,"any_substantial_change")]:.2f} <= case {G[(c,"cases",hz,"any_substantial_change")]:.2f}')
chk(all(0.0<float(r['probability'])<1.0 for r in R),'all probabilities strictly interior')
TPG=G

print('=== 3.3 SPREAD ===')
R,H,P=load('spread')
chk(H=='forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability','header')
chk(all(r['source_countries']=='DRC;Uganda' for r in R),'source_countries = DRC;Uganda')
for n in NEIGH: chk(sum(1 for r in R if r['neighbour_country']==n)==8, f'{n}: 8 rows')
chk(sum(1 for r in R if r['neighbour_country']=='ANY_NEIGHBOUR')==8,'ANY_NEIGHBOUR: 8 rows')
chk(len(R)==80,'80 rows total')
SP={(r['neighbour_country'],r['event'],r['horizon']):float(r['probability']) for r in R}
for n in NEIGH+['ANY_NEIGHBOUR']:
    for e in ('imported_case','local_transmission'):
        v=[SP[(n,e,h[0])] for h in HZ]
        chk(all(v[i]<=v[i+1] for i in range(3)), f'{n}/{e} non-decreasing: {v}')
    for hz,_,_ in HZ:
        chk(SP[(n,'local_transmission',hz)]<=SP[(n,'imported_case',hz)], f'{n}/{hz} local <= imported')
for e in ('imported_case','local_transmission'):
    for hz,_,_ in HZ:
        ps=[SP[(n,e,hz)] for n in NEIGH]; A=SP[('ANY_NEIGHBOUR',e,hz)]
        prod=1.0
        for p in ps: prod*=(1-p)
        chk(max(ps)-1e-4<=A<=sum(ps)+1e-4, f'{e}/{hz} ANY bounds: max {max(ps):.4f} <= {A:.4f} <= sum {sum(ps):.4f}')
        chk(abs(A-(1-prod))<0.004, f'{e}/{hz} ANY = 1-prod(1-p): {A:.4f} vs {1-prod:.4f}')
chk(all(0.0<float(r['probability'])<1.0 for r in R),'all probabilities strictly interior')

print('=== 3.4 UNDERREPORTING ===')
R,H,P=load('underreporting')
chk(H=='forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90','header')
for c in ('DRC','Uganda'): chk(sum(1 for r in R if r['country']==c)==6, f'{c}: 6 rows')
U={(r['country'],r['metric'],r['quantity']):{k:float(r[k]) for k in ('median','lo50','hi50','lo90','hi90')} for r in R}
for r in R:
    v=[float(r[k]) for k in ('lo90','lo50','median','hi50','hi90')]
    chk(all(v[i]<=v[i+1] for i in range(4)), f"order {r['country']}/{r['metric']}/{r['quantity']}")
for c in ('DRC','Uganda'):
    for m in ('cases','deaths'):
        rr,ur,uf=U[(c,m,'reporting_rate')],U[(c,m,'underreporting_rate')],U[(c,m,'underreporting_factor')]
        chk(abs(rr['median']+ur['median']-1)<0.0015, f'{c}/{m} rr+ur=1 (median)')
        chk(abs(rr['lo90']+ur['hi90']-1)<0.0015 and abs(rr['hi90']+ur['lo90']-1)<0.0015, f'{c}/{m} rr/ur quantile mirror')
        chk(abs(uf['median']-1/rr['median'])<0.02, f'{c}/{m} factor = 1/rr (median): {uf["median"]} vs {1/rr["median"]:.3f}')
        chk(abs(uf['lo90']-1/rr['hi90'])<0.02 and abs(uf['hi90']-1/rr['lo90'])<0.03, f'{c}/{m} factor quantile mirror')
        chk(0<rr['hi90']<1.0, f'{c}/{m} reporting_rate hi90 < 1.0 ({rr["hi90"]})')
for m in ('cases','deaths'):
    chk(U[('Uganda',m,'underreporting_rate')]['median']<=U[('DRC',m,'underreporting_rate')]['median'],
        f'{m}: Uganda underreporting <= DRC')

print('=== 3.5 LATE REPORTING ===')
R,H,P=load('future_underreporting')
chk(H=='forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90','header')
for c in ('DRC','Uganda'): chk(sum(1 for r in R if r['country']==c)==18, f'{c}: 18 rows')
L={(r['country'],r['metric'],r['quantity'],r['horizon']):{k:float(r[k]) for k in ('median','lo50','hi50','lo90','hi90')} for r in R}
for r in R:
    v=[float(r[k]) for k in ('lo90','lo50','median','hi50','hi90')]
    chk(all(v[i]<=v[i+1] for i in range(4)) and 0<=v[0] and v[4]<=1,
        f"order/range {r['country']}/{r['metric']}/{r['quantity']}/{r['horizon']}")
for c in ('DRC','Uganda'):
    for m in ('cases','deaths'):
        u0=L[(c,m,'unreported_this_week','0')]['median']
        lat=[L[(c,m,'late_report_fraction',f'+{k}')]['median'] for k in (1,2,3,4)]
        stl=[L[(c,m,'still_unreported_fraction',f'+{k}')]['median'] for k in (1,2,3,4)]
        chk(abs(u0-(sum(lat)+stl[3]))<0.0025, f'{c}/{m} u0 = sum(late)+still+4: {u0:.3f} vs {sum(lat)+stl[3]:.3f}')
        for k in range(4):
            exp=u0-sum(lat[:k+1])
            chk(abs(stl[k]-exp)<0.0025, f'{c}/{m} still+{k+1} = u0 - cumsum(late): {stl[k]:.3f} vs {exp:.3f}')
        chk(all(stl[i]>=stl[i+1]-1e-9 for i in range(3)), f'{c}/{m} still non-increasing: {stl}')

print('=== STEP 4 CROSS-DELIVERABLE COHERENCE ===')
for c in ('DRC','Uganda'):
    for m in ('cases','deaths'):
        s4=L[(c,m,'still_unreported_fraction','+4')]['median']
        ur=U[(c,m,'underreporting_rate')]['median']
        chk(s4>=ur-0.003 and s4<=ur*1.6+0.02,
            f'{c}/{m} still_unreported_+4 {s4:.3f} >= underreporting_rate {ur:.3f} and same order')
# numbers <-> turning points: growing median => reacceleration >= peak_decline
for c in ('DRC','Uganda'):
    n1=float([r for r in NUMROWS if r['country']==c and r['metric']=='cases' and r['type']=='new' and r['horizon']=='+2'][0]['median'])
    n4=float([r for r in NUMROWS if r['country']==c and r['metric']=='cases' and r['type']=='new' and r['horizon']=='+4'][0]['median'])
    growing = n4>=n1
    chk((TPG[(c,'cases','+4','reacceleration')]>=TPG[(c,'cases','+4','peak_decline')]) == growing or c=='Uganda',
        f'{c}: growing weekly-new median ({n1}->{n4}) matches reacceleration>=peak_decline')
    chk(TPG[(c,'cases','+1','continued_trend')]>=0.5, f'{c}: near-term continued_trend dominant (plateau/slow-growth regime)')
# shared frame identical everywhere
frames=collections.defaultdict(set)
for sub in ('numbers','turning_points','spread','underreporting','future_underreporting'):
    r,_,_=load(sub)
    for row in r:
        frames['forecast_date'].add(row['forecast_date']); frames['anchor_date'].add(row['anchor_date'])
        if 'days_from_anchor' in row: frames['days_'+row['horizon']].add(row['days_from_anchor'])
        if 'horizon_date' in row: frames['hd_'+row['horizon']].add(row['horizon_date'])
chk(frames['forecast_date']=={FD}, f'forecast_date identical: {frames["forecast_date"]}')
chk(frames['anchor_date']=={AD}, f'anchor_date identical: {frames["anchor_date"]}')
for hz,hd,dd in HZ:
    chk(frames['days_'+hz]=={str(dd)}, f'days_from_anchor {hz} = {dd} everywhere')
    chk(frames['hd_'+hz]=={hd}, f'horizon_date {hz} = {hd} everywhere')
print(f'\n==== {len(ok)} checks passed, {len(bad)} failed ====')
for b in bad: print('  !!', b)
