#!/usr/bin/env python3
"""Write forecasts/turning_points/2026-09-22_full.csv and run the self-check.

Probabilities are the judgement-adjusted output of
reasoning/2026-09-22_turning-point-forecast-full_sim.py (DRC) and the
analytic hazard argument documented in the reasoning .md (Uganda).
"""
import csv, os, datetime as dt

REPO = '/home/user/Ebola-Forecast-Claude-all-data-Full'
FORECAST_DATE = dt.date(2026, 9, 22)
HORIZONS = [('+1', dt.date(2026, 9, 27)), ('+2', dt.date(2026, 10, 4)),
            ('+3', dt.date(2026, 10, 11)), ('+4', dt.date(2026, 10, 18))]
ANCHOR = {'DRC': dt.date(2026, 9, 18), 'Uganda': dt.date(2026, 7, 28)}
EVENTS = ['continued_trend', 'any_substantial_change', 'plateau',
          'peak_decline', 'reacceleration']

# (plateau, peak_decline, reacceleration) per horizon; the other two are derived
P = {
    ('DRC', 'cases'):      {'+1': (0.25, 0.02, 0.07), '+2': (0.22, 0.05, 0.11),
                            '+3': (0.17, 0.09, 0.14), '+4': (0.14, 0.12, 0.16)},
    ('DRC', 'deaths'):     {'+1': (0.17, 0.01, 0.04), '+2': (0.19, 0.03, 0.07),
                            '+3': (0.16, 0.07, 0.11), '+4': (0.13, 0.11, 0.14)},
    ('Uganda', 'cases'):   {'+1': (0.01, 0.01, 0.03), '+2': (0.01, 0.01, 0.05),
                            '+3': (0.01, 0.01, 0.06), '+4': (0.01, 0.01, 0.07)},
    ('Uganda', 'deaths'):  {'+1': (0.01, 0.01, 0.01), '+2': (0.01, 0.01, 0.02),
                            '+3': (0.01, 0.01, 0.03), '+4': (0.01, 0.01, 0.04)},
}

out = f'{REPO}/forecasts/turning_points/{FORECAST_DATE}_full.csv'
v = 1
while os.path.exists(out):
    v += 1
    out = f'{REPO}/forecasts/turning_points/{FORECAST_DATE}_full_v{v}.csv'

rows = []
for country in ('DRC', 'Uganda'):
    for metric in ('cases', 'deaths'):
        for h, hdate in HORIZONS:
            plat, peak, reacc = P[(country, metric)][h]
            anyc = round(plat + peak + reacc, 2)
            vals = {'continued_trend': round(1 - anyc, 2),
                    'any_substantial_change': anyc,
                    'plateau': plat, 'peak_decline': peak, 'reacceleration': reacc}
            for ev in EVENTS:
                rows.append([str(FORECAST_DATE), str(ANCHOR[country]),
                             (hdate - ANCHOR[country]).days, country, metric,
                             ev, h, str(hdate), f'{vals[ev]:.2f}'])

with open(out, 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['forecast_date', 'anchor_date', 'days_from_anchor', 'country',
                'metric', 'event', 'horizon', 'horizon_date', 'probability'])
    w.writerows(rows)

# ------------------------------------------------------------ self-check ---
import collections
d = collections.defaultdict(dict)
per_country = collections.Counter()
with open(out) as fh:
    rd = csv.DictReader(fh)
    assert rd.fieldnames == ['forecast_date', 'anchor_date', 'days_from_anchor',
                             'country', 'metric', 'event', 'horizon',
                             'horizon_date', 'probability'], rd.fieldnames
    for r in rd:
        p = float(r['probability'])
        assert 0.0 <= p <= 1.0, r
        d[(r['country'], r['metric'], r['horizon'])][r['event']] = p
        per_country[r['country']] += 1

ok = True
for k, ev in sorted(d.items()):
    s1 = ev['continued_trend'] + ev['any_substantial_change']
    s2 = ev['plateau'] + ev['peak_decline'] + ev['reacceleration']
    if abs(s1 - 1) > 0.011 or abs(s2 - ev['any_substantial_change']) > 0.011:
        ok = False
        print('FAIL coherence', k, s1, s2, ev)
for country in ('DRC', 'Uganda'):
    for h, _ in HORIZONS:
        c = d[(country, 'cases', h)]['any_substantial_change']
        x = d[(country, 'deaths', h)]['any_substantial_change']
        if x > c + 1e-9:
            ok = False
            print('FAIL death<=case', country, h, x, c)
    if per_country[country] != 40:
        ok = False
        print('FAIL rowcount', country, per_country[country])

print(f'wrote {out}  rows={sum(per_country.values())}  '
      f'per-country={dict(per_country)}')
print('SELF-CHECK:', 'PASS' if ok else 'FAIL')
for country in ('DRC', 'Uganda'):
    for metric in ('cases', 'deaths'):
        line = '  '.join(
            f"{h}:{d[(country,metric,h)]['any_substantial_change']:.2f}"
            for h, _ in HORIZONS)
        print(f'  any_substantial_change {country:7s} {metric:6s} {line}')
