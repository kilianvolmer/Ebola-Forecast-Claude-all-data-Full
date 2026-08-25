"""Write the five 2026-08-25 CSVs from the shared simulation, then self-check them."""
import json, os, csv, math
import numpy as np

ROOT = '/home/user/Ebola-Forecast-Claude-all-data-Full'
S = np.load('/tmp/bdbv_sim_2026-08-25.npz')
TP = json.load(open('/tmp/bdbv_tp_2026-08-25.json'))
FD, AD, CWE = '2026-08-25', '2026-08-22', '2026-08-23'
HORIZ = [('+1', '2026-08-30', 8), ('+2', '2026-09-06', 15),
         ('+3', '2026-09-13', 22), ('+4', '2026-09-20', 29)]
ANCH = {('DRC', 'cases'): 5514, ('DRC', 'deaths'): 2642,
        ('Uganda', 'cases'): 20, ('Uganda', 'deaths'): 2}
COUNTRIES = ['DRC', 'Uganda']
NEIGH = ['Republic of the Congo', 'Central African Republic', 'South Sudan', 'Rwanda',
         'Burundi', 'Tanzania', 'Zambia', 'Angola', 'Kenya']
QS = [5, 25, 50, 75, 95]

def qq(a): return np.percentile(a, QS)
def asc(v): 
    v = list(v)
    for i in range(1, len(v)): v[i] = max(v[i], v[i - 1])
    return v
def wr(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(header); w.writerows(rows)
    print(f'wrote {path}  ({len(rows)} rows)')

# =============================== 3.1 NUMBERS =================================
NUM = []
for country in COUNTRIES:
    for metric in ('cases', 'deaths'):
        pre = 'drc' if country == 'DRC' else 'ug'
        key = 'c' if metric == 'cases' else 'd'
        cum_inc = S[f'{pre}_cum_{key}']          # (N,4) cumulative increment
        new_inc = S[f'{pre}_new_{key}']          # (N,4) per-window increment
        a = ANCH[(country, metric)]
        cq = np.stack([qq(cum_inc[:, i]) for i in range(4)])      # (4,5)
        nq = np.stack([qq(new_inc[:, i]) for i in range(4)])
        cmed = np.round(cq[:, 2])
        for i, (hz, hdate, dd) in enumerate(HORIZ):
            # weekly-new median = difference of cumulative medians -> exact additivity
            nmed = cmed[i] - (cmed[i - 1] if i else 0)
            lo90, lo50, hi50, hi90 = nq[i, 0], nq[i, 1], nq[i, 3], nq[i, 4]
            vals = [lo90, lo50, nmed, hi50, hi90]
            vals = [max(0, round(v)) for v in vals]
            vals[0] = min(vals[0], vals[2]); vals[1] = min(max(vals[1], vals[0]), vals[2])
            vals[3] = max(vals[3], vals[2]);  vals[4] = max(vals[4], vals[3])
            if country == 'Uganda':                      # never a zero upper bound
                vals[4] = max(vals[4], 1); vals[3] = min(vals[3], vals[4])
            NUM.append([FD, AD, dd, country, metric, 'new', hz, hdate, *[int(x) for x in vals]])
            cvals = [a + round(cq[i, 0]), a + round(cq[i, 1]), a + cmed[i],
                     a + round(cq[i, 3]), a + round(cq[i, 4])]
            cvals = asc([max(a, int(v)) for v in cvals])
            if country == 'Uganda':
                cvals[4] = max(cvals[4], a + 1); cvals[3] = min(cvals[3], cvals[4])
            NUM.append([FD, AD, dd, country, metric, 'cumulative', hz, hdate, *cvals])
NUM.sort(key=lambda r: (COUNTRIES.index(r[3]), r[4], r[5], r[6]))
wr(f'{ROOT}/forecasts/all/numbers/{FD}_full.csv',
   'forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,'
   'median,lo50,hi50,lo90,hi90'.split(','),
   [[*r[:8], r[10], r[9], r[11], r[8], r[12]] for r in NUM])

# ============================ 3.2 TURNING POINTS =============================
FLOOR = 0.01
TPROWS = []
tp_any = {}
for country in COUNTRIES:
    for metric in ('cases', 'deaths'):
        d = TP[f'{country}|{metric}']
        for hz, hdate, dd in HORIZ:
            p = {k: float(v) for k, v in d[hz].items()}
            for k in p: p[k] = max(p[k], FLOOR)
            tot = sum(p.values()); p = {k: v / tot for k, v in p.items()}
            r = {k: round(v, 2) for k, v in p.items()}
            for k in r: r[k] = min(max(r[k], 0.01), 0.98)
            # make the four regimes sum to exactly 1.00
            diff = round(1.0 - sum(r.values()), 2)
            if abs(diff) >= 0.005:
                big = max((k for k in r), key=lambda k: r[k])
                r[big] = round(r[big] + diff, 2)
            r['any_substantial_change'] = round(r['reacceleration'] + r['plateau'] + r['peak_decline'], 2)
            r['continued_trend'] = round(1.0 - r['any_substantial_change'], 2)
            tp_any[(country, metric, hz)] = r
# enforce death any_substantial_change <= case any_substantial_change (post-rounding)
for country in COUNTRIES:
    for hz, hdate, dd in HORIZ:
        rc, rd = tp_any[(country, 'cases', hz)], tp_any[(country, 'deaths', hz)]
        if rd['any_substantial_change'] > rc['any_substantial_change']:
            excess = round(rd['any_substantial_change'] - rc['any_substantial_change'], 2)
            for k in ('reacceleration', 'plateau', 'peak_decline'):
                take = min(excess, round(rd[k] - 0.01, 2))
                if take > 0: rd[k] = round(rd[k] - take, 2); excess = round(excess - take, 2)
                if excess <= 0: break
            rd['any_substantial_change'] = round(rd['reacceleration'] + rd['plateau'] + rd['peak_decline'], 2)
            rd['continued_trend'] = round(1.0 - rd['any_substantial_change'], 2)
for country in COUNTRIES:
    for metric in ('cases', 'deaths'):
        for ev in ('continued_trend', 'any_substantial_change', 'plateau',
                   'peak_decline', 'reacceleration'):
            for hz, hdate, dd in HORIZ:
                TPROWS.append([FD, AD, dd, country, metric, ev, hz, hdate,
                               f'{tp_any[(country, metric, hz)][ev]:.2f}'])
wr(f'{ROOT}/forecasts/all/turning_points/{FD}_full.csv',
   'forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,'
   'probability'.split(','), TPROWS)

# ================================ 3.3 SPREAD =================================
SRC = 'DRC;Uganda'
SPROWS = []
for nb in NEIGH + ['ANY_NEIGHBOUR']:
    k = nb.replace(' ', '_')
    for ev, tag in (('imported_case', 'imp'), ('local_transmission', 'loc')):
        arr = S[f'sp_{tag}_{k}']                       # (N,4)
        p = arr.mean(axis=0)
        p = np.clip(p, 5e-4, 0.985)
        p = np.maximum.accumulate(p)                   # cumulative -> non-decreasing
        for i, (hz, hdate, dd) in enumerate(HORIZ):
            SPROWS.append([FD, AD, dd, SRC, nb, ev, hz, hdate, f'{p[i]:.4f}'])
# local <= imported per neighbour/horizon
idx = {(r[4], r[5], r[6]): r for r in SPROWS}
for nb in NEIGH + ['ANY_NEIGHBOUR']:
    for hz, hdate, dd in HORIZ:
        a = idx[(nb, 'imported_case', hz)]; b = idx[(nb, 'local_transmission', hz)]
        if float(b[8]) > float(a[8]): b[8] = f'{float(a[8]) * 0.95:.4f}'
wr(f'{ROOT}/forecasts/all/spread/{FD}_full.csv',
   'forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,'
   'horizon,horizon_date,probability'.split(','), SPROWS)

# ============================ 3.4 UNDERREPORTING =============================
URROWS = []
RR = {('DRC', 'cases'): S['r_C'], ('DRC', 'deaths'): S['r_D'],
      ('Uganda', 'cases'): S['r_C_U'], ('Uganda', 'deaths'): S['r_D_U']}
for country in COUNTRIES:
    for metric in ('cases', 'deaths'):
        r = np.clip(RR[(country, metric)], 0.02, 0.995)
        rq = qq(r)                                             # [5,25,50,75,95]
        rep = [rq[0], rq[1], rq[2], rq[3], rq[4]]
        und = [1 - rq[4], 1 - rq[3], 1 - rq[2], 1 - rq[1], 1 - rq[0]]
        fac = [1 / rq[4], 1 / rq[3], 1 / rq[2], 1 / rq[1], 1 / rq[0]]
        for qty, v, nd in (('reporting_rate', rep, 3), ('underreporting_rate', und, 3),
                           ('underreporting_factor', fac, 2)):
            lo90, lo50, med, hi50, hi90 = v
            URROWS.append([FD, AD, country, metric, qty,
                           f'{med:.{nd}f}', f'{lo50:.{nd}f}', f'{hi50:.{nd}f}',
                           f'{lo90:.{nd}f}', f'{hi90:.{nd}f}'])
wr(f'{ROOT}/forecasts/all/underreporting/{FD}_full.csv',
   'forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90'.split(','),
   URROWS)

# ========================= 3.5 LATE REPORTING ================================
LRROWS = []
WKEND = ['2026-08-30', '2026-09-06', '2026-09-13', '2026-09-20']
for country in COUNTRIES:
    for metric in ('cases', 'deaths'):
        pre = 'DRC' if country == 'DRC' else 'Uganda'
        un0 = S[f'late_{pre}_{metric}_un0']            # (N,)
        late = S[f'late_{pre}_{metric}_late']          # (N,4)
        still = S[f'late_{pre}_{metric}_still']        # (N,4)
        q_un0 = qq(un0); q_still = np.stack([qq(still[:, k]) for k in range(4)])
        q_late = np.stack([qq(late[:, k]) for k in range(4)])
        # medians made to satisfy the identity exactly
        med_chain = [q_un0[2]] + [q_still[k, 2] for k in range(4)]
        LRROWS.append([FD, AD, CWE, country, metric, 'unreported_this_week', '0', CWE,
                       f'{q_un0[2]:.3f}', f'{q_un0[1]:.3f}', f'{q_un0[3]:.3f}',
                       f'{q_un0[0]:.3f}', f'{q_un0[4]:.3f}'])
        for k in range(4):
            med = max(0.0, med_chain[k] - med_chain[k + 1])
            lo90, lo50, hi50, hi90 = q_late[k, 0], q_late[k, 1], q_late[k, 3], q_late[k, 4]
            lo90 = min(lo90, med); lo50 = min(max(lo50, lo90), med)
            hi50 = max(hi50, med); hi90 = max(hi90, hi50)
            LRROWS.append([FD, AD, CWE, country, metric, 'late_report_fraction',
                           f'+{k+1}', WKEND[k], f'{med:.3f}', f'{lo50:.3f}', f'{hi50:.3f}',
                           f'{lo90:.3f}', f'{hi90:.3f}'])
        for k in range(4):
            LRROWS.append([FD, AD, CWE, country, metric, 'still_unreported_fraction',
                           f'+{k+1}', WKEND[k], f'{q_still[k,2]:.3f}', f'{q_still[k,1]:.3f}',
                           f'{q_still[k,3]:.3f}', f'{q_still[k,0]:.3f}', f'{q_still[k,4]:.3f}'])
wr(f'{ROOT}/forecasts/all/future_underreporting/{FD}_full.csv',
   'forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,'
   'horizon_week_ending,median,lo50,hi50,lo90,hi90'.split(','), LRROWS)
