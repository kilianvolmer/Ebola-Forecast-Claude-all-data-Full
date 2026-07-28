"""Delay-adjusted CFR (Nishiura et al. 2009, as implemented in Epiverse-TRACE `cfr`)
applied to the DRC confirmed case/death series from data/processed/DRC_numerical_data_daily.csv
"""
import csv, math
from datetime import date, timedelta

PATH = "/home/user/Ebola-Forecast-Claude-all-data-Full/data/processed/DRC_numerical_data_daily.csv"

rows = []
with open(PATH) as f:
    for r in csv.DictReader(f):
        d = date.fromisoformat(r["date"])
        c = r["national_cumulative_confirmed_cases"]
        dd = r["national_cumulative_confirmed_deaths"]
        rec = r["national_cumulative_recovered_cases"]
        rows.append((d, int(c) if c else None, int(dd) if dd else None,
                     int(rec) if rec else None))
rows.sort()
d0, dN = rows[0][0], rows[-1][0]
print("series:", d0, "->", dN, "n_obs_dates =", len(rows))
print("anchor cum cases/deaths/recovered:", rows[-1][1], rows[-1][2], rows[-1][3])

# linear interpolation of cumulative counts onto a daily grid
def daily_grid(idx):
    obs = {r[0]: r[idx] for r in rows if r[idx] is not None}
    ds = sorted(obs)
    out = {}
    for a, b in zip(ds, ds[1:]):
        n = (b - a).days
        for k in range(n):
            out[a + timedelta(days=k)] = obs[a] + (obs[b] - obs[a]) * k / n
    out[ds[-1]] = obs[ds[-1]]
    return out

cumC = daily_grid(1)
cumD = daily_grid(2)
grid = sorted(cumC)
inc_c = [max(0.0, cumC[grid[i]] - cumC[grid[i - 1]]) for i in range(1, len(grid))]
inc_d = [max(0.0, cumD[grid[i]] - cumD[grid[i - 1]]) for i in range(1, len(grid))]
days = grid[1:]

C_tot, D_tot = cumC[grid[-1]], cumD[grid[-1]]
print(f"crude CFR (confirmed)      = {D_tot/C_tot:.4f}")
R_tot = rows[-1][3]
print(f"resolved-case CFR          = {D_tot/(D_tot+R_tot):.4f}  (known outcome {(D_tot+R_tot)/C_tot:.3f} of cases)")

# the 2026-07-22 database-harmonisation jump: redistribute the excess back over history
def deharmonise(inc, days, jump_day=date(2026, 7, 22), baseline_window=10):
    inc = list(inc)
    j = days.index(jump_day)
    typical = sum(inc[j - baseline_window:j]) / baseline_window
    excess = max(0.0, inc[j] - typical)
    inc[j] = typical
    # spread the excess proportionally over all preceding days
    tot = sum(inc[:j])
    for i in range(j):
        inc[i] += excess * inc[i] / tot
    return inc

inc_c_dh = deharmonise(inc_c, days)
inc_d_dh = deharmonise(inc_d, days)

# gamma pmf for the report(confirmation)-to-death delay
def gamma_pmf(mean, sd, kmax=60):
    k = (mean / sd) ** 2
    th = sd ** 2 / mean
    def cdf(x):
        if x <= 0: return 0.0
        # regularised lower incomplete gamma via series/CF
        a, xx = k, x / th
        if xx < a + 1:
            s, term, n = 1.0 / a, 1.0 / a, 0
            while n < 1000:
                n += 1; term *= xx / (a + n); s += term
                if abs(term) < abs(s) * 1e-14: break
            return s * math.exp(-xx + a * math.log(xx) - math.lgamma(a))
        b, c, dd, h = xx + 1 - a, 1e300, 1 / (xx + 1 - a), 1 / (xx + 1 - a)
        for i in range(1, 1000):
            an = -i * (i - a); b += 2
            dd = an * dd + b
            if abs(dd) < 1e-300: dd = 1e-300
            c = b + an / c
            if abs(c) < 1e-300: c = 1e-300
            dd = 1 / dd; de = dd * c; h *= de
            if abs(de - 1) < 1e-14: break
        return 1 - math.exp(-xx + a * math.log(xx) - math.lgamma(a)) * h
    return [cdf(i + 1) - cdf(i) for i in range(kmax)], cdf

def cfr_adjusted(inc_c, inc_d, mean, sd):
    """Nishiura/`cfr` static delay-adjusted CFR:
       u_t = sum_i c_i F(t-i) / sum_i c_i ;  cfr_adj = D_tot / (C_tot * u_T)"""
    _, cdf = gamma_pmf(mean, sd)
    T = len(inc_c) - 1
    num = sum(ci * cdf(T - i) for i, ci in enumerate(inc_c))
    den = sum(inc_c)
    u = num / den
    return sum(inc_d) / (sum(inc_c) * u), u

print("\n-- delay-adjusted CFR (confirmed cases), gamma report-to-death delay --")
print(f"{'mean':>5} {'sd':>4} | {'as-reported':>12} {'u':>6} | {'de-harmonised':>14} {'u':>6}")
res = {}
for mean, sd in [(3, 2.5), (4, 3.0), (5, 4.0), (6, 4.5), (8, 6.0), (10, 7.0)]:
    a, ua = cfr_adjusted(inc_c, inc_d, mean, sd)
    b, ub = cfr_adjusted(inc_c_dh, inc_d_dh, mean, sd)
    res[(mean, sd)] = (a, b)
    print(f"{mean:>5} {sd:>4} | {a:>12.4f} {ua:>6.3f} | {b:>14.4f} {ub:>6.3f}")

vals = [v for pair in res.values() for v in pair]
print(f"\nrange over delay assumptions & harmonisation treatment: {min(vals):.4f} - {max(vals):.4f}")
print(f"central (mean 5, sd 4, mean of both treatments): {sum(res[(5,4.0)])/2:.4f}")
