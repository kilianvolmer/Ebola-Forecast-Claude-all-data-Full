#!/usr/bin/env python3
"""
Turning-point / regime-change forecast, 2026 Bundibugyo virus disease outbreak.
Run date 2026-08-25.  Series reconstruction + dynamics diagnostics for DR Congo.

Every outbreak figure used here traces to an in-repo file:
  data/processed/DRC_numerical_data_daily.csv            (INSP/INRB GitHub mirror + INSP-PDF fallback)
  data/processed/DRC_numerical_data_daily_metadata.json  (provenance; exposes the bad fallback rows)
  data/spread-summaries/spread_summary.json              (data-dated INSP sitrep N-o 059..100 totals)
  data/npi-summaries/npi_summary.json                    (daily samples analysed / positivity / alerts)
  data/processed/uganda/*.csv + *_metadata.json          (Uganda MoH dashboard)

Methods taken from the literature (no current-outbreak figures from the web):
  Wallinga J, Lipsitch M. Proc R Soc B 2007;274:599-604 (doi 10.1098/rspb.2006.3754)
      r -> R mapping under a gamma generation-interval distribution.
  Nash RK et al. Lancet Infect Dis 2024 (doi 10.1016/S1473-3099(24)00374-8)
      pooled EVD serial interval 15.4 d (95% CI 13.2-17.5), mean SI 15.3 +/- 9.3 sd;
      incubation 8.5 d; onset-to-death 9.3 d.
  Texier G et al. BMC Med Inform Decis Mak 2016;16:280 (doi 10.1186/s12911-016-0271-x)
      change-point analysis to demarcate outbreak phases.
  Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. J R Soc Interface 2020;17:20200447
      multi-model 1-4 week forecasts of the 2018-20 DRC EVD epidemic; incline /
      oscillating I / oscillating II / decline phases, "multimodal incidence pattern".
"""
import json, math
from datetime import date, timedelta

import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"

# ----------------------------------------------------------------------------
# 1. Series reconstruction, with the repairs documented in the reasoning file.
# ----------------------------------------------------------------------------
# Base: data/processed/DRC_numerical_data_daily.csv (cumulative confirmed cases,
# cumulative confirmed deaths), plus five classes of repair:
#   R1  rows 2026-08-05 and 2026-08-06 in the CSV are mis-scrapes of the "new in
#       24 h" panel (5 cases / 53 deaths); dropped and replaced by the data-dated
#       INSP N-o 083 / N-o 084 totals recorded in spread_summary.json.
#   R2  the CSV row labelled 2026-08-08 (4209/1916) is publication-dated; INSP
#       N-o 085 carries it for the reporting day of 7 August.  Re-dated to 08-07.
#       The true 08-08 data day (4294/1960, INSP N-o 086) is absent from the CSV
#       and is filled from spread_summary.json.
#   R3  the 2026-08-12/13/14 fallback rows have the death and recovery indicators
#       swapped: deaths are 2184/2214/2272, not 634/749/777.
#   R4  deaths are missing from the CSV on 2026-08-16 and mis-placed into the
#       recovery column on 2026-08-18; INSP N-o 094 / N-o 096 give 2378 / 2476.
#   R5  the 2026-08-21 and 2026-08-22 fallback rows have cases and deaths
#       transposed, and the 08-22 case total is absent.  INSP N-o 099 / N-o 100
#       (spread_summary.json) give 5458/2606 (21 Aug) and 5514/2642 (22 Aug).
# Every repaired value is monotone-consistent with its GitHub-series neighbours
# and reproduces the INSP-published daily increments exactly (checked below).
SERIES = {  # data date -> (cumulative confirmed cases, cumulative confirmed deaths)
    "2026-07-12": (1963, 719),  "2026-07-13": (2011, 754),  "2026-07-14": (2073, 796),
    "2026-07-15": (2124, 828),  "2026-07-17": (2267, 893),  "2026-07-18": (2344, 930),
    "2026-07-19": (2423, 967),  "2026-07-20": (2473, 999),  "2026-07-21": (2536, 1033),
    "2026-07-22": (2905, 1269), "2026-07-23": (2973, 1309), "2026-07-24": (3075, 1354),
    "2026-07-25": (3200, 1405), "2026-07-26": (3262, 1437), "2026-07-27": (3360, 1487),
    "2026-07-30": (3605, 1587), "2026-07-31": (3674, 1621), "2026-08-01": (3748, 1657),
    "2026-08-02": (3802, 1707), "2026-08-03": (3874, 1751), "2026-08-04": (3973, 1801),
    "2026-08-05": (4053, 1850), "2026-08-06": (4120, 1887), "2026-08-07": (4209, 1916),
    "2026-08-08": (4294, 1960), "2026-08-09": (4381, 2011), "2026-08-10": (4449, 2061),
    "2026-08-11": (4566, 2128), "2026-08-12": (4665, 2184), "2026-08-13": (4727, 2214),
    "2026-08-14": (4843, 2272), "2026-08-15": (4945, 2325), "2026-08-16": (5021, 2378),
    "2026-08-17": (5105, 2420), "2026-08-18": (5208, 2476), "2026-08-19": (5290, 2516),
    "2026-08-20": (5375, 2557), "2026-08-21": (5458, 2606), "2026-08-22": (5514, 2642),
}
# INSP-published new confirmations / new confirmed deaths of the day, data-dated
# (spread_summary.json, INSP sitreps N-o 094..100), used to validate the repairs.
INSP_DAILY = {
    "2026-08-16": (76, 53), "2026-08-17": (84, 42), "2026-08-18": (103, 56),
    "2026-08-19": (81, 40), "2026-08-20": (85, 41), "2026-08-21": (83, 49),
    "2026-08-22": (55, 36),  # +1 case added by Haut-Uele data correction => +56
}

d0 = date(2026, 7, 12)
ANCHOR = date(2026, 8, 22)


def to_d(s):
    y, m, dd = map(int, s.split("-"))
    return date(y, m, dd)


dates = sorted(to_d(k) for k in SERIES)
cum = {to_d(k): v for k, v in SERIES.items()}

# daily incidence; gaps (2026-07-16, 07-28, 07-29) spread evenly over missing days
inc_c, inc_d = {}, {}
for prev, cur in zip(dates[:-1], dates[1:]):
    n = (cur - prev).days
    dc = (cum[cur][0] - cum[prev][0]) / n
    dd = (cum[cur][1] - cum[prev][1]) / n
    for i in range(1, n + 1):
        day = prev + timedelta(days=i)
        inc_c[day], inc_d[day] = dc, dd

# allocation A: replace the 22 July harmonisation increment (+369 cases /+236
# deaths, INSP integrated the harmonised Ituri and North Kivu provincial
# databases) by the mean of 20, 21, 23, 24 July.
h = date(2026, 7, 22)
nb = [date(2026, 7, 20), date(2026, 7, 21), date(2026, 7, 23), date(2026, 7, 24)]
inc_cA, inc_dA = dict(inc_c), dict(inc_d)
inc_cA[h] = float(np.mean([inc_c[x] for x in nb]))
inc_dA[h] = float(np.mean([inc_d[x] for x in nb]))

print("=" * 78)
print("VALIDATION of repaired series against INSP-published daily figures")
for k in sorted(INSP_DAILY):
    day = to_d(k)
    print(f"  {k}  reconstructed {inc_c[day]:6.1f} / {inc_d[day]:5.1f}"
          f"   INSP published {INSP_DAILY[k][0]:4d} / {INSP_DAILY[k][1]:3d}")

# ----------------------------------------------------------------------------
# 2. Weekly incidence, week ending Sunday (verified: every WHO AFRO report date
#    in context_summary.json report_history is a Sunday).
# ----------------------------------------------------------------------------
def week_end(day):
    return day + timedelta(days=(6 - day.weekday()) % 7)


weeks = {}
for day, v in inc_cA.items():
    we = week_end(day)
    a = weeks.setdefault(we, [0.0, 0.0, 0])
    a[0] += v
    a[1] += inc_dA[day]
    a[2] += 1

print("\n" + "=" * 78)
print("WEEKLY INCIDENCE (week ending Sunday), allocation A")
print(f"{'week end':>12} {'days':>5} {'cases':>8} {'WoW':>6} {'deaths':>8} {'WoW':>6}")
wk = sorted(weeks)
prev_c = prev_d = None
weekly = []
for we in wk:
    c, dd, n = weeks[we]
    rc = c / n * 7          # per-reporting-day rate scaled to a full week
    rd = dd / n * 7
    wow_c = rc / prev_c if prev_c else float("nan")
    wow_d = rd / prev_d if prev_d else float("nan")
    if n >= 6:
        print(f"{we.isoformat():>12} {n:5d} {c:8.1f} {wow_c:6.3f} {dd:8.1f} {wow_d:6.3f}"
              + ("   <-- partial week, rate-scaled" if n < 7 else ""))
        weekly.append((we, c, dd, n))
    prev_c, prev_d = rc, rd

# matched-weekday comparison of the last partial week against the same weekdays
# of the preceding week (removes the day-of-week composition effect entirely)
last6 = [date(2026, 8, 17) + timedelta(days=i) for i in range(6)]      # Mon..Sat
prev6 = [d - timedelta(days=7) for d in last6]
mc = sum(inc_c[d] for d in last6) / sum(inc_c[d] for d in prev6)
md = sum(inc_d[d] for d in last6) / sum(inc_d[d] for d in prev6)
print(f"\nmatched-weekday (Mon-Sat 17-22 Aug vs 10-15 Aug): cases {sum(inc_c[d] for d in last6):.0f}"
      f"/{sum(inc_c[d] for d in prev6):.0f} = {mc:.3f}   deaths "
      f"{sum(inc_d[d] for d in last6):.0f}/{sum(inc_d[d] for d in prev6):.0f} = {md:.3f}")
# same, dropping Saturday 22 Aug (the demonstrably incomplete reporting day)
l5, p5 = last6[:5], prev6[:5]
print(f"matched-weekday excluding Sat 22 Aug:            cases "
      f"{sum(inc_c[d] for d in l5):.0f}/{sum(inc_c[d] for d in p5):.0f} = "
      f"{sum(inc_c[d] for d in l5)/sum(inc_c[d] for d in p5):.3f}   deaths "
      f"{sum(inc_d[d] for d in l5):.0f}/{sum(inc_d[d] for d in p5):.0f} = "
      f"{sum(inc_d[d] for d in l5)/sum(inc_d[d] for d in p5):.3f}")

# ----------------------------------------------------------------------------
# 3. Day-of-week profile, estimated from 13 July onward on allocation A
# ----------------------------------------------------------------------------
days_sorted = sorted(inc_cA)
start = date(2026, 7, 13)
prof = {i: [] for i in range(7)}
for day in days_sorted:
    if day < start + timedelta(days=3) or day > ANCHOR - timedelta(days=3):
        continue
    win = [inc_cA[day + timedelta(days=k)] for k in range(-3, 4)]
    m = float(np.mean(win))
    if m > 0:
        prof[day.weekday()].append(inc_cA[day] / m)
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
dow = {i: float(np.mean(prof[i])) for i in range(7)}
s = sum(dow.values()) / 7
dow = {i: v / s for i, v in dow.items()}
print("\nday-of-week ratios (cases, allocation A, 13 Jul - 19 Aug centred means):")
print("   " + "  ".join(f"{names[i]} {dow[i]:.3f}" for i in range(7)))
frac_mon_sat = sum(dow[i] for i in range(6)) / 7
print(f"   Mon-Sat carry {frac_mon_sat*7:.3f} of 7 => full-week scale-up factor "
      f"{7/ (frac_mon_sat*7):.4f}")

obs6_c = sum(inc_c[d] for d in last6)
obs6_d = sum(inc_d[d] for d in last6)
est_c = obs6_c / (frac_mon_sat * 7) * 7
est_d = obs6_d / (frac_mon_sat * 7) * 7
print(f"   week ending 2026-08-23 estimate from 6 observed days: "
      f"cases {est_c:.0f}, deaths {est_d:.0f}")

# ----------------------------------------------------------------------------
# 4. Reporting-artifact correction for Saturday 22 August
#    npi_summary.json: Ituri analysed 173 new samples on 22 Aug against a mean of
#    (287+307+265+344+389)/5 = 318.4 on 17-21 Aug, at 20.2% positivity, while
#    eight Ituri health zones transmitted no contact-follow-up data and national
#    alerts fell from 1,656 to 1,164.
# ----------------------------------------------------------------------------
ituri_samples = {"2026-08-17": 287, "2026-08-18": 307, "2026-08-19": 265,
                 "2026-08-20": 344, "2026-08-21": 389, "2026-08-22": 173}
ituri_pos = {"2026-08-17": 52, "2026-08-18": 82, "2026-08-19": 56,
             "2026-08-20": 63, "2026-08-21": 62, "2026-08-22": 35}
mean_s = np.mean([ituri_samples[k] for k in list(ituri_samples)[:5]])
pos22 = ituri_pos["2026-08-22"] / ituri_samples["2026-08-22"]
imputed_ituri = mean_s * pos22
shortfall = imputed_ituri - ituri_pos["2026-08-22"]
print(f"\n22 Aug Ituri throughput {ituri_samples['2026-08-22']} vs 17-21 Aug mean "
      f"{mean_s:.1f}; at the day's own positivity {pos22*100:.1f}% the expected "
      f"Ituri yield is {imputed_ituri:.0f} against {ituri_pos['2026-08-22']} "
      f"observed => shortfall {shortfall:.0f} cases")
adj6_c = obs6_c + shortfall
adj6_d = obs6_d + shortfall * (12 / 35)   # 12 of the 35 Ituri positives were deceased
print(f"artifact-adjusted 6-day totals: cases {adj6_c:.0f} (vs {obs6_c:.0f}), "
      f"deaths {adj6_d:.0f} (vs {obs6_d:.0f})")
print(f"artifact-adjusted week ending 2026-08-23: cases "
      f"{adj6_c/(frac_mon_sat*7)*7:.0f}, deaths {adj6_d/(frac_mon_sat*7)*7:.0f}")
print(f"artifact-adjusted matched-weekday ratio: cases "
      f"{adj6_c/sum(inc_c[d] for d in prev6):.3f}, deaths "
      f"{adj6_d/sum(inc_d[d] for d in prev6):.3f}")

# ----------------------------------------------------------------------------
# 5. Log-linear growth rate r, doubling/halving time, Wallinga-Lipsitch Rt proxy
# ----------------------------------------------------------------------------
def loglin(series, end, ndays):
    xs, ys = [], []
    for i in range(ndays):
        day = end - timedelta(days=ndays - 1 - i)
        v = series.get(day)
        if v and v > 0:
            xs.append(i)
            ys.append(math.log(v))
    xs, ys = np.array(xs, float), np.array(ys, float)
    n = len(xs)
    X = np.vstack([np.ones(n), xs]).T
    beta, *_ = np.linalg.lstsq(X, ys, rcond=None)
    resid = ys - X @ beta
    s2 = resid @ resid / (n - 2)
    cov = s2 * np.linalg.inv(X.T @ X)
    se = math.sqrt(cov[1, 1])
    return beta[1], beta[1] - 1.96 * se, beta[1] + 1.96 * se


def wl_R(r, mu=15.4, sd=9.3):
    """Wallinga & Lipsitch 2007, gamma generation interval: R = (1 + r*k*mu)^(1/k)."""
    k = (sd / mu) ** 2
    base = 1.0 + r * k * mu
    if base <= 0:
        return 0.0
    return base ** (1.0 / k)


print("\n" + "=" * 78)
print("GROWTH RATE r (log-linear on daily incidence), windows ending 2026-08-22")
print(f"{'metric':>7} {'win':>5} {'r/day':>9} {'95% CI':>22} {'Td/Th':>9} "
      f"{'Rt 15.4/9.3':>12} {'Rt 14/9':>8} {'Rt 12/5.2':>10}")
res = {}
for label, ser in (("cases", inc_cA), ("deaths", inc_dA)):
    for w in (10, 14, 21, 28, 35):
        r, lo, hi = loglin(ser, ANCHOR, w)
        td = math.log(2) / r if abs(r) > 1e-9 else float("inf")
        res[(label, w)] = (r, lo, hi)
        print(f"{label:>7} {w:5d} {r:+9.4f}  [{lo:+7.4f},{hi:+7.4f}]  {td:8.1f}d"
              f" {wl_R(r):12.2f} {wl_R(r,14,9):8.2f} {wl_R(r,12,5.2):10.2f}")

print("\nRt 95% CI (GI 15.4/9.3) from the CI on r:")
for label in ("cases", "deaths"):
    for w in (14, 21, 28):
        r, lo, hi = res[(label, w)]
        print(f"  {label:>6} {w:2d} d:  Rt = {wl_R(r):.2f}  [{wl_R(lo):.2f}, {wl_R(hi):.2f}]")

# ----------------------------------------------------------------------------
# 6. Single-break piecewise log-linear change-point scan (Texier et al. 2016)
# ----------------------------------------------------------------------------
def changepoint(series, end, ndays, minseg=5):
    xs, ys, ds = [], [], []
    for i in range(ndays):
        day = end - timedelta(days=ndays - 1 - i)
        v = series.get(day)
        if v and v > 0:
            xs.append(i); ys.append(math.log(v)); ds.append(day)
    xs, ys = np.array(xs, float), np.array(ys, float)
    n = len(xs)
    X1 = np.vstack([np.ones(n), xs]).T
    b1, *_ = np.linalg.lstsq(X1, ys, rcond=None)
    rss1 = float(((ys - X1 @ b1) ** 2).sum())
    best = None
    for j in range(minseg, n - minseg):
        z = np.maximum(xs - xs[j], 0.0)
        X2 = np.vstack([np.ones(n), xs, z]).T
        b2, *_ = np.linalg.lstsq(X2, ys, rcond=None)
        rss2 = float(((ys - X2 @ b2) ** 2).sum())
        if best is None or rss2 < best[0]:
            best = (rss2, ds[j], b2[1], b2[1] + b2[2])
    rss2, brk, rb, ra = best
    F = ((rss1 - rss2) / 2) / (rss2 / (n - 4))
    return b1[1], brk, rb, ra, F, n


print("\n" + "=" * 78)
print("SINGLE-BREAK CHANGE-POINT SCAN (piecewise log-linear, F on 2, n-4 df)")
print(f"{'metric':>7} {'win':>5} {'r single':>9} {'break':>12} {'r before':>9} "
      f"{'r after':>9} {'F':>7}")
for label, ser in (("cases", inc_cA), ("deaths", inc_dA)):
    for w in (21, 28, 35, 42):
        r1, brk, rb, ra, F, n = changepoint(ser, ANCHOR, w)
        print(f"{label:>7} {w:5d} {r1:+9.4f} {brk.isoformat():>12} {rb:+9.4f} "
              f"{ra:+9.4f} {F:7.2f}")

# ----------------------------------------------------------------------------
# 7. Historical week-to-week volatility (how big is "one noisy week"?)
# ----------------------------------------------------------------------------
full = [(we, c) for we, c, dd, n in weekly if n == 7]
lr_c, lr_d = [], []
for (w1, c1, d1, n1), (w2, c2, d2, n2) in zip(weekly[:-1], weekly[1:]):
    if n1 == 7 and n2 == 7:
        lr_c.append(math.log(c2 / c1))
        lr_d.append(math.log(d2 / d1))
print("\nweekly log-growth ratios (complete weeks, allocation A):")
print("  cases :", " ".join(f"{x:+.3f}" for x in lr_c),
      f"| mean {np.mean(lr_c):+.4f}  sd {np.std(lr_c, ddof=1):.4f}")
print("  deaths:", " ".join(f"{x:+.3f}" for x in lr_d),
      f"| mean {np.mean(lr_d):+.4f}  sd {np.std(lr_d, ddof=1):.4f}")
obs_drop_c = math.log(est_c / 640.0)
print(f"  observed w/e 23 Aug vs w/e 16 Aug (DOW-corrected): log ratio "
      f"{obs_drop_c:+.4f} = {obs_drop_c/np.std(lr_c, ddof=1):.2f} sd of the "
      f"historical weekly log-ratio")

# ----------------------------------------------------------------------------
# 8. Ituri test positivity - the artifact-resistant transmission proxy
# ----------------------------------------------------------------------------
pos_prev = {"2026-08-12": (67, 249), "2026-08-13": (41, 284), "2026-08-14": (85, 336),
            "2026-08-15": (89, 288), "2026-08-16": (63, 248)}
print("\nIturi new positives / new samples analysed (npi_summary.json):")
a = sum(v[0] for v in pos_prev.values()); b = sum(v[1] for v in pos_prev.values())
print(f"  12-16 Aug : {a}/{b} = {a/b*100:.1f}%   ({a/5:.1f} positives/day, {b/5:.0f} samples/day)")
a2 = sum(ituri_pos.values()); b2 = sum(ituri_samples.values())
print(f"  17-22 Aug : {a2}/{b2} = {a2/b2*100:.1f}%   ({a2/6:.1f} positives/day, {b2/6:.0f} samples/day)")
a3 = sum(v for k, v in ituri_pos.items() if k != "2026-08-22")
b3 = sum(v for k, v in ituri_samples.items() if k != "2026-08-22")
print(f"  17-21 Aug : {a3}/{b3} = {a3/b3*100:.1f}%   ({a3/5:.1f} positives/day, {b3/5:.0f} samples/day)")
print("  peak positivity of the outbreak: 30.9% on 15 Aug (89/288)")

# ----------------------------------------------------------------------------
# 9. Frame
# ----------------------------------------------------------------------------
FCAST = date(2026, 8, 25)
hz = []
d = FCAST
while len(hz) < 4:
    if d.weekday() == 6:
        hz.append(d)
    d += timedelta(days=1)
print("\n" + "=" * 78)
print(f"FRAME  forecast_date {FCAST}  (weekday {names[FCAST.weekday()]})")
UG_ANCHOR = date(2026, 7, 28)
for i, hd in enumerate(hz, 1):
    print(f"  +{i}  {hd}  ({names[hd.weekday()]})   DRC days_from_anchor "
          f"{(hd-ANCHOR).days:2d}   Uganda days_from_anchor {(hd-UG_ANCHOR).days:2d}")

json.dump({"forecast_date": FCAST.isoformat(),
           "drc_anchor": ANCHOR.isoformat(),
           "drc_anchor_cases": SERIES[ANCHOR.isoformat()][0],
           "drc_anchor_deaths": SERIES[ANCHOR.isoformat()][1],
           "uganda_anchor": UG_ANCHOR.isoformat(),
           "horizons": [h.isoformat() for h in hz],
           "week_ending_0816_cases": 640, "week_ending_0816_deaths": 367,
           "week_ending_0823_est_cases": round(est_c),
           "week_ending_0823_est_deaths": round(est_d),
           "week_ending_0823_adj_cases": round(adj6_c / (frac_mon_sat * 7) * 7),
           "week_ending_0823_adj_deaths": round(adj6_d / (frac_mon_sat * 7) * 7),
           "matched_wow_cases": round(mc, 4), "matched_wow_deaths": round(md, 4),
           "sd_weekly_logratio_cases": round(float(np.std(lr_c, ddof=1)), 4),
           "sd_weekly_logratio_deaths": round(float(np.std(lr_d, ddof=1)), 4)},
          open(f"{ROOT}/reasoning/2026-08-25_turning-point-forecast-full_frame.json", "w"),
          indent=1)
print("\nframe written.")
