"""
2026-08-25 combined BDBV forecast -- Step A: build the clean DRC series and fit the
current growth regime (day-of-week adjusted negative-binomial trend on reported
daily new CONFIRMED cases and deaths).

Sources (all in-repo):
  data/processed/DRC_numerical_data_daily.csv          (INSP SitRep daily cumulative)
  data/processed/DRC_numerical_data_daily_metadata.json (provenance + grid fallbacks)
  data/spread-summaries/spread_summary.json            (INSP SitRep narrative,
        used to repair grid-extraction label swaps and to recover 2026-08-22 cases)
  data/processed/uganda/*.csv                          (Uganda MoH dashboard)

Method references (web, method only -- no outbreak figures taken from the web):
  WHO Ebola Response Team, NEJM 2014 -- generation time gamma mean 15.3 d, sd 9.3 d
      https://www.nejm.org/doi/full/10.1056/NEJMoa1411100
  Wallinga & Lipsitch 2007 growth-rate -> R for gamma generation interval
      R = (1 + r*Tg/kappa)^kappa,  kappa = (Tg/sd)^2
"""
import csv, json, math, datetime, os
import numpy as np
from scipy.optimize import minimize
from scipy.stats import nbinom

ROOT = '/home/user/Ebola-Forecast-Claude-all-data-Full'
OUT  = os.path.join(ROOT, 'reasoning')

# ----------------------------------------------------------------------------
# 1. Clean DRC cumulative series
# ----------------------------------------------------------------------------
raw = {}
with open(os.path.join(ROOT, 'data/processed/DRC_numerical_data_daily.csv')) as f:
    for r in csv.DictReader(f):
        def g(k):
            v = r[k].strip()
            return int(v) if v else None
        raw[r['date']] = [g('national_cumulative_confirmed_cases'),
                          g('national_cumulative_confirmed_deaths')]

# Repairs. The INSP "grid" fallback scraper mis-assigned indicator labels on
# several days; the SitRep narrative (spread_summary.json, DRC country entry)
# gives the correct values and is the more authoritative reading of the same
# SitRep PDF.  Verified monotone against the authoritative GitHub CSVs
# (which run to 2026-08-20: cases 5375, deaths 2557, recovered 1167).
REPAIR_CASES = {
    '2026-08-06': None,   # grid returned 5/53/3/4 -- pure garbage, drop
    '2026-08-21': 5458,   # SitRep n0099 narrative: cumulative 5,458 cases
    '2026-08-22': 5514,   # SitRep n0100 narrative: cumulative 5,514 cases
}
REPAIR_DEATHS = {
    '2026-08-06': None,
    '2026-08-12': 2184, '2026-08-13': 2214, '2026-08-14': 2272,
    '2026-08-16': 2378,  # SitRep n0094 narrative: 2,378 deaths
    '2026-08-18': 2476, '2026-08-21': 2606, '2026-08-22': 2642,
}
cases, deaths = {}, {}
for d in sorted(raw):
    c, de = raw[d]
    if d in REPAIR_CASES:  c  = REPAIR_CASES[d]
    if d in REPAIR_DEATHS: de = REPAIR_DEATHS[d]
    if c  is not None: cases[d]  = c
    if de is not None: deaths[d] = de
for name, s in (('cases', cases), ('deaths', deaths)):
    prev = None
    for d in sorted(s):
        assert prev is None or s[d] >= prev, (name, d, s[d], prev)
        prev = s[d]

ANCHOR_DATE = '2026-08-22'
ANCHOR_CASES, ANCHOR_DEATHS = cases[ANCHOR_DATE], deaths[ANCHOR_DATE]
print(f'anchor {ANCHOR_DATE}: cases={ANCHOR_CASES} deaths={ANCHOR_DEATHS} '
      f'CFR={ANCHOR_DEATHS/ANCHOR_CASES:.4f}')

def increments(series):
    """(start_date, end_date, length_days, increment) for consecutive obs."""
    ds = sorted(series)
    out = []
    for a, b in zip(ds[:-1], ds[1:]):
        da, db = datetime.date.fromisoformat(a), datetime.date.fromisoformat(b)
        out.append((a, b, (db - da).days, series[b] - series[a]))
    return out

inc_c, inc_d = increments(cases), increments(deaths)

# ----------------------------------------------------------------------------
# 2. Day-of-week reporting factors (from 1-day increments, ratio to centred mean)
# ----------------------------------------------------------------------------
def dow_factors(inc, since='2026-06-25'):
    single = [(b, n) for a, b, L, n in inc if L == 1 and b >= since]
    dates = [datetime.date.fromisoformat(b) for b, _ in single]
    vals  = np.array([n for _, n in single], float)
    # centred 7-obs rolling mean over *consecutive* single-day runs
    ratios = {k: [] for k in range(7)}
    for i in range(len(single)):
        lo, hi = max(0, i - 3), min(len(single), i + 4)
        win = vals[lo:hi]
        if len(win) >= 5 and win.mean() > 0:
            ratios[dates[i].weekday()].append(vals[i] / win.mean())
    f = np.array([np.mean(ratios[k]) if ratios[k] else 1.0 for k in range(7)])
    return f / f.mean(), {k: len(v) for k, v in ratios.items()}

F_C, nC = dow_factors(inc_c)
F_D, nD = dow_factors(inc_d)
names = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
print('\nday-of-week reporting factors (1 = average day)')
for k in range(7):
    print(f'  {names[k]}  cases {F_C[k]:.3f} (n={nC[k]:2d})   deaths {F_D[k]:.3f} (n={nD[k]:2d})')

# ----------------------------------------------------------------------------
# 3. NB trend fit on interval increments with DOW offset
#    y_j ~ NB(mu_j, phi),  mu_j = sum_{t in (a_j, b_j]} F[dow(t)] * exp(alpha + beta*(t-t_ref))
# ----------------------------------------------------------------------------
T_REF = datetime.date.fromisoformat(ANCHOR_DATE)

def fit(inc, F, window_days, label):
    lo = T_REF - datetime.timedelta(days=window_days)
    obs = [(a, b, L, n) for a, b, L, n in inc
           if datetime.date.fromisoformat(a) >= lo]
    days = []
    for a, b, L, n in obs:
        da = datetime.date.fromisoformat(a)
        ts = [(da + datetime.timedelta(days=i + 1)) for i in range(L)]
        days.append(([(t - T_REF).days for t in ts],
                     [F[t.weekday()] for t in ts], n))
    def nll(p):
        alpha, beta, logphi = p
        phi = math.exp(logphi)
        tot = 0.0
        for offs, fs, y in days:
            mu = sum(fi * math.exp(alpha + beta * o) for o, fi in zip(offs, fs))
            mu = max(mu, 1e-9)
            pr = phi / (phi + mu)
            tot -= nbinom.logpmf(y, phi, pr)
        return tot
    best, bp = None, None
    for a0 in (3.0, 4.0, 4.5):
        for b0 in (-0.02, 0.0, 0.02):
            r = minimize(nll, [a0, b0, 3.0], method='Nelder-Mead',
                         options={'maxiter': 20000, 'xatol': 1e-8, 'fatol': 1e-8})
            if best is None or r.fun < best:
                best, bp = r.fun, r.x
    alpha, beta, logphi = bp
    # numerical Hessian -> asymptotic covariance
    h = np.array([1e-4, 1e-5, 1e-3])
    H = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            ei, ej = np.zeros(3), np.zeros(3); ei[i] = h[i]; ej[j] = h[j]
            H[i, j] = (nll(bp+ei+ej) - nll(bp+ei-ej) - nll(bp-ei+ej) + nll(bp-ei-ej)) / (4*h[i]*h[j])
    cov = np.linalg.inv(H)
    se = np.sqrt(np.diag(cov))
    lvl = math.exp(alpha)                     # DOW-adjusted daily rate at anchor
    print(f'\n[{label}] window {window_days}d, n_obs={len(days)}')
    print(f'  daily rate at anchor  = {lvl:6.2f}/day  (weekly {lvl*7:6.1f})')
    print(f'  log growth beta       = {beta:+.5f}/day  se {se[1]:.5f}'
          f'   -> {100*(math.exp(7*beta)-1):+.1f}%/week')
    print(f'  NB size phi           = {math.exp(logphi):.2f}   nll {best:.2f}')
    return dict(alpha=alpha, beta=beta, phi=math.exp(logphi),
                cov=cov.tolist(), se=se.tolist(), level=lvl, n_obs=len(days))

res = {}
for w in (21, 28, 35, 42):
    res[f'cases_{w}']  = fit(inc_c, F_C, w, f'CASES  {w}d')
for w in (21, 28, 35, 42):
    res[f'deaths_{w}'] = fit(inc_d, F_D, w, f'DEATHS {w}d')

# ----------------------------------------------------------------------------
# 4. Growth rate -> R proxy (Wallinga & Lipsitch 2007, gamma generation interval)
#    WHO Ebola Response Team 2014: Tg mean 15.3 d, sd 9.3 d
# ----------------------------------------------------------------------------
TG, SD = 15.3, 9.3
KAPPA = (TG / SD) ** 2
def r_to_R(r):
    x = 1 + r * TG / KAPPA
    return x ** KAPPA if x > 0 else float('nan')
print(f'\ngeneration interval: gamma mean {TG} d sd {SD} d -> kappa {KAPPA:.3f}')
for w in (21, 28, 35, 42):
    b, s = res[f'cases_{w}']['beta'], res[f'cases_{w}']['se'][1]
    print(f'  cases {w}d: r={b:+.5f} -> Rt~{r_to_R(b):.3f} '
          f'(95% {r_to_R(b-1.96*s):.3f}-{r_to_R(b+1.96*s):.3f})')

# ----------------------------------------------------------------------------
# 5. Weekly (Sunday-ending) reported new, and current 7-day-equivalent level
# ----------------------------------------------------------------------------
def weekly(series):
    ds = sorted(series); out = []
    d0 = datetime.date.fromisoformat(ds[0]); d1 = datetime.date.fromisoformat(ds[-1])
    # interpolate to daily for exact Sunday endpoints
    daily = {}
    d = d0
    while d <= d1:
        s = d.isoformat()
        if s in series: daily[s] = float(series[s])
        else:
            bef = max(x for x in ds if x < s); aft = min(x for x in ds if x > s)
            b, a = (datetime.date.fromisoformat(bef), datetime.date.fromisoformat(aft))
            daily[s] = series[bef] + (d-b).days/(a-b).days*(series[aft]-series[bef])
        d += datetime.timedelta(days=1)
    sun = d0
    while sun.weekday() != 6: sun += datetime.timedelta(days=1)
    prev = None
    while sun <= d1:
        v = daily[sun.isoformat()]
        if prev is not None: out.append((sun.isoformat(), v - prev))
        prev = v; sun += datetime.timedelta(days=7)
    return out, daily

wc, dailyc = weekly(cases); wd, dailyd = weekly(deaths)
print('\nweekly Sunday-ending reported new (interpolated over report gaps)')
for (a, x), (b, y) in zip(wc[-8:], wd[-8:]):
    print(f'  {a}  cases {x:7.1f}   deaths {y:7.1f}   ratio {y/x:.3f}')
last7c = cases['2026-08-22'] - dailyc['2026-08-15']
last7d = deaths['2026-08-22'] - dailyd['2026-08-15']
print(f'\nlast 7 observed days (08-16..08-22): cases {last7c:.0f}  deaths {last7d:.0f}'
      f'   ratio {last7d/last7c:.3f}')
prev7c = dailyc['2026-08-15'] - dailyc['2026-08-08']
prev7d = dailyd['2026-08-15'] - dailyd['2026-08-08']
print(f'prior  7 days (08-09..08-15):        cases {prev7c:.0f}  deaths {prev7d:.0f}'
      f'   ratio {prev7d/prev7c:.3f}   wow cases {100*(last7c/prev7c-1):+.1f}%')

json.dump(dict(anchor_date=ANCHOR_DATE, anchor_cases=ANCHOR_CASES,
               anchor_deaths=ANCHOR_DEATHS,
               dow_cases=F_C.tolist(), dow_deaths=F_D.tolist(),
               fits={k: {kk: vv for kk, vv in v.items() if kk != 'cov'}
                     for k, v in res.items()},
               cov={k: v['cov'] for k, v in res.items()},
               weekly_cases=wc, weekly_deaths=wd,
               last7=dict(cases=last7c, deaths=last7d),
               clean_cases=cases, clean_deaths=deaths),
          open(os.path.join(OUT, '2026-08-25_all-forecast-full_fit.json'), 'w'), indent=1)
print('\nwrote', os.path.join(OUT, '2026-08-25_all-forecast-full_fit.json'))
