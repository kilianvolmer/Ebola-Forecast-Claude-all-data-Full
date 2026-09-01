#!/usr/bin/env python3
"""
Turning-point / regime-change forecast, 2026 Bundibugyo virus disease outbreak.
Run date 2026-09-01.  Series reconstruction + dynamics diagnostics for DR Congo.

Every outbreak figure used here traces to an in-repo file:
  data/processed/DRC_numerical_data_daily.csv            (INSP/INRB GitHub mirror + INSP-PDF fallback)
  data/processed/DRC_numerical_data_daily_metadata.json  (provenance; exposes the bad fallback rows)
  data/spread-summaries/spread_summary.json              (data-dated INSP sitrep N-o 059..108 totals)
  data/npi-summaries/npi_summary.json                    (daily samples analysed / positivity / alerts)
  data/context-summaries/context_summary.json            (reporting cadence, completeness, lab throughput)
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
# cumulative confirmed deaths).  The GitHub mirror of the INSP sitrep CSVs is
# clean to 2026-08-28; every other row in the CSV comes from an INSP-PDF grid
# scraper whose indicator labelling is unreliable (metadata.json exposes each
# such row in `insp_fallback` / `insp_gap_fallbacks`).  Repairs R1..R5 are
# carried over from the 2026-08-25 round; R6..R8 are new this round.
#   R1  rows 2026-08-05 / 08-06 are mis-scrapes of the "new in 24 h" panel.
#   R2  the CSV row labelled 2026-08-08 is publication-dated -> re-dated 08-07;
#       the true 08-08 day (4294/1960) is filled from spread_summary.json.
#   R3  the 08-12/13/14 fallback rows swap the death and recovery indicators.
#   R4  deaths missing on 08-16 and mis-placed into the recovery column on 08-18.
#   R5  the 08-21 / 08-22 rows transpose cases and deaths.
#   R6  the 08-23, 08-27 and 08-29 fallback rows put the DEATH total in the case
#       column (2680 / 2824 / 2911) and the recovery total in the recovery
#       column; the case totals (5584 / 5863 / 6041) come from INSP N-o 101,
#       N-o 105 and N-o 107 as recorded in spread_summary.json.
#   R7  the 08-30 fallback row reads "39" as cases (it is the day's Ituri
#       living-case count in the grid) and "6100" as recoveries; INSP N-o 108
#       gives 6100 cumulative confirmed cases / 2950 confirmed deaths.
#   R8  the GitHub series' 08-25 death value (2755) is inconsistent with both
#       neighbours and with the published daily increment; INSP N-o 103 gives
#       2744 (= 2715 + 29 = 2786 - 42).  2744 used; the discrepancy is 11 deaths
#       and cancels inside every weekly total used below.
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
    "2026-08-23": (5584, 2680), "2026-08-24": (5656, 2715), "2026-08-25": (5713, 2744),
    "2026-08-26": (5794, 2786), "2026-08-27": (5863, 2824), "2026-08-28": (5945, 2862),
    "2026-08-29": (6041, 2911), "2026-08-30": (6100, 2950),
}
# INSP-published new confirmations / new confirmed deaths of the day, data-dated
# (spread_summary.json, INSP sitreps N-o 094..108), used to validate the repairs.
INSP_DAILY = {
    "2026-08-16": (76, 53), "2026-08-17": (84, 42), "2026-08-18": (103, 56),
    "2026-08-19": (81, 40), "2026-08-20": (85, 41), "2026-08-21": (83, 49),
    "2026-08-22": (55, 36),  # +1 case added by Haut-Uele data correction => +56
    "2026-08-23": (70, 38), "2026-08-24": (72, 35), "2026-08-25": (57, 29),
    "2026-08-26": (81, 42), "2026-08-27": (69, 38), "2026-08-28": (82, 38),
    "2026-08-29": (96, 49), "2026-08-30": (59, 39),
}

ANCHOR = date(2026, 8, 30)
FORECAST_DATE = date(2026, 9, 1)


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
bad = 0
for k in sorted(INSP_DAILY):
    day = to_d(k)
    rc, rd = inc_c[day], inc_d[day]
    pc, pd = INSP_DAILY[k]
    flag = "" if (abs(rc - pc) <= 1.01 and abs(rd - pd) <= 1.01) else "  <-- CHECK"
    if flag:
        bad += 1
    print(f"  {k}  reconstructed {rc:6.1f} / {rd:5.1f}"
          f"   INSP published {pc:4d} / {pd:3d}{flag}")
print(f"  mismatches beyond +/-1: {bad}")

# ----------------------------------------------------------------------------
# 2. Weekly incidence, week ending Sunday (verified: every WHO AFRO report date
#    in context_summary.json report_history is a Sunday).
# ----------------------------------------------------------------------------
def week_end(day):
    return day + timedelta(days=(6 - day.weekday()) % 7)


def weekly(inc, first_we, last_we):
    out = []
    we = first_we
    while we <= last_we:
        days = [we - timedelta(days=i) for i in range(7)]
        have = [d for d in days if d in inc]
        out.append((we, sum(inc[d] for d in have), len(have)))
        we += timedelta(days=7)
    return out


print()
print("=" * 78)
print("WEEKLY CONFIRMED CASES (week ending Sunday), allocation A")
wc = weekly(inc_cA, date(2026, 7, 19), date(2026, 8, 30))
prev = None
for we, v, n in wc:
    r = f"{v/prev:6.3f}" if prev else "     -"
    print(f"  w/e {we}  cases {v:7.1f}  WoW {r}  days {n}")
    prev = v

print()
print("WEEKLY CONFIRMED DEATHS (week ending Sunday), allocation A")
wd = weekly(inc_dA, date(2026, 7, 19), date(2026, 8, 30))
prev = None
for we, v, n in wd:
    r = f"{v/prev:6.3f}" if prev else "     -"
    print(f"  w/e {we}  deaths {v:7.1f}  WoW {r}  days {n}")
    prev = v

# volatility of weekly log-ratios (complete weeks only)
for label, ws in (("cases", wc), ("deaths", wd)):
    vals = [v for _, v, n in ws if n == 7]
    lr = [math.log(b / a) for a, b in zip(vals[:-1], vals[1:])]
    print(f"\n  {label}: weekly log-ratios {[round(x,4) for x in lr]}")
    print(f"  {label}: mean {np.mean(lr):+.4f}  sd {np.std(lr, ddof=1):.4f}")
    # OLS slope of the log-ratios on week index (deceleration/acceleration)
    x = np.arange(len(lr))
    sl = np.polyfit(x, lr, 1)[0]
    print(f"  {label}: OLS slope of weekly log-ratio on week index {sl:+.4f}/week^2")

# ----------------------------------------------------------------------------
# 3. Growth rate r, doubling/halving time, Wallinga-Lipsitch Rt proxy
# ----------------------------------------------------------------------------
def loglin(inc, end, window):
    days = [end - timedelta(days=i) for i in range(window)][::-1]
    y, x = [], []
    for i, d in enumerate(days):
        v = inc.get(d)
        if v is None or v <= 0:
            continue
        y.append(math.log(v))
        x.append(i)
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    b, a = np.polyfit(x, y, 1)
    resid = y - (a + b * x)
    s2 = float(resid @ resid) / (n - 2)
    se = math.sqrt(s2 / float(((x - x.mean()) ** 2).sum()))
    return b, b - 1.96 * se, b + 1.96 * se, n


def r_to_R(r, mu, sd):
    """Wallinga & Lipsitch 2007, gamma generation interval: R=(1+r*k*mu)^(1/k), k=(sd/mu)^2."""
    k = (sd / mu) ** 2
    base = 1.0 + r * k * mu
    if base <= 0:
        return float("nan")
    return base ** (1.0 / k)


GI = [(15.4, 9.3), (14.0, 9.0), (12.0, 5.2)]  # Nash 2024 primary + sensitivity
print()
print("=" * 78)
print(f"GROWTH RATE / Rt PROXY, windows ending at the anchor data day {ANCHOR}")
print("  metric  win      r/day        95% CI           Td/Th      Rt(15.4/9.3)  Rt(14/9) Rt(12/5.2)")
GROWTH = {}
for label, inc in (("cases", inc_cA), ("deaths", inc_dA)):
    for w in (10, 14, 21, 28, 35, 42):
        b, lo, hi, n = loglin(inc, ANCHOR, w)
        t = abs(math.log(2) / b) if b != 0 else float("inf")
        kind = "dbl" if b > 0 else "hlv"
        Rs = [r_to_R(b, mu, sd) for mu, sd in GI]
        Rlo = r_to_R(lo, 15.4, 9.3)
        Rhi = r_to_R(hi, 15.4, 9.3)
        GROWTH[(label, w)] = (b, lo, hi, Rs[0], Rlo, Rhi)
        print(f"  {label:7s} {w:3d}  {b:+.4f}  [{lo:+.4f},{hi:+.4f}]  {t:6.1f}d {kind}"
              f"   {Rs[0]:.2f} [{Rlo:.2f},{Rhi:.2f}]   {Rs[1]:.2f}     {Rs[2]:.2f}")

# ----------------------------------------------------------------------------
# 4. Single-break change-point scan (Texier et al. 2016)
# ----------------------------------------------------------------------------
def changepoint(inc, end, window, min_seg=5):
    days = [end - timedelta(days=i) for i in range(window)][::-1]
    xs, ys = [], []
    for i, d in enumerate(days):
        v = inc.get(d)
        if v and v > 0:
            xs.append(i)
            ys.append(math.log(v))
    x = np.asarray(xs, float)
    y = np.asarray(ys, float)
    n = len(x)
    b1, a1 = np.polyfit(x, y, 1)
    rss1 = float(((y - (a1 + b1 * x)) ** 2).sum())
    best = None
    for k in range(min_seg, n - min_seg):
        xa, ya = x[:k], y[:k]
        xb, yb = x[k:], y[k:]
        ba, aa = np.polyfit(xa, ya, 1)
        bb, ab = np.polyfit(xb, yb, 1)
        rss2 = float(((ya - (aa + ba * xa)) ** 2).sum() + ((yb - (ab + bb * xb)) ** 2).sum())
        if best is None or rss2 < best[0]:
            best = (rss2, k, ba, bb)
    rss2, k, ba, bb = best
    F = ((rss1 - rss2) / 2.0) / (rss2 / (n - 4))
    brk = days[int(x[k])]
    return b1, brk, ba, bb, F, n


print()
print("=" * 78)
print("SINGLE-BREAK CHANGE-POINT SCAN (log daily incidence), windows ending", ANCHOR)
print("  metric  win   single r    best break     r before    r after    F(2,n-4)")
for label, inc in (("cases", inc_cA), ("deaths", inc_dA)):
    for w in (21, 28, 35, 42, 49):
        b1, brk, ba, bb, F, n = changepoint(inc, ANCHOR, w)
        print(f"  {label:7s} {w:3d}  {b1:+.4f}   {brk}   {ba:+.4f}   {bb:+.4f}    {F:6.2f}")

# ----------------------------------------------------------------------------
# 5. Day-of-week decomposition, and matched-weekday week-over-week ratios
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("DAY-OF-WEEK RATIOS to the 7-day centred mean (13 Jul - 27 Aug, allocation A)")
names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
for label, inc in (("cases", inc_cA), ("deaths", inc_dA)):
    acc = {i: [] for i in range(7)}
    d = date(2026, 7, 13)
    while d <= date(2026, 8, 27):
        win = [inc.get(d + timedelta(days=k)) for k in range(-3, 4)]
        if all(v is not None and v > 0 for v in win) and inc.get(d):
            acc[d.weekday()].append(inc[d] / float(np.mean(win)))
        d += timedelta(days=1)
    print("  " + label + ": " + "  ".join(
        f"{names[i]} {np.mean(acc[i]):.3f}" for i in range(7)))

print()
print("MATCHED-WEEKDAY WEEK-OVER-WEEK (all seven days, complete weeks)")
for label, inc in (("cases", inc_cA), ("deaths", inc_dA)):
    for we in (date(2026, 8, 23), date(2026, 8, 30)):
        cur = sum(inc[we - timedelta(days=i)] for i in range(7))
        pre = sum(inc[we - timedelta(days=7 + i)] for i in range(7))
        print(f"  {label:7s} w/e {we}: {cur:6.1f} / {pre:6.1f} = {cur/pre:.3f}")

# ----------------------------------------------------------------------------
# 6. Provincial laboratory positivity (npi_summary.json / context_summary.json)
#    Ituri and North Kivu, new-sample positivity, data-dated.
# ----------------------------------------------------------------------------
ITURI_LAB = {  # date -> (new samples analysed, new positives)
    "2026-08-12": (249, 67), "2026-08-13": (284, 41), "2026-08-14": (336, 85),
    "2026-08-15": (288, 89), "2026-08-16": (248, 63), "2026-08-17": (287, 52),
    "2026-08-18": (307, 82), "2026-08-19": (265, 56), "2026-08-20": (344, 63),
    "2026-08-21": (389, 62), "2026-08-22": (173, 35), "2026-08-25": (231, 34),
    "2026-08-26": (152, 52), "2026-08-27": (292, 43), "2026-08-28": (358, 66),
    "2026-08-29": (342, 61), "2026-08-30": (311, 44),
}
NK_LAB = {
    "2026-08-15": (133, 8), "2026-08-16": (144, 11), "2026-08-17": (192, 26),
    "2026-08-18": (101, 12), "2026-08-19": (127, 18), "2026-08-20": (117, 17),
    "2026-08-21": (114, 18), "2026-08-22": (140, 16), "2026-08-25": (178, 18),
    "2026-08-26": (185, 22), "2026-08-27": (185, 13), "2026-08-28": (185, 12),
    "2026-08-29": (157, 28), "2026-08-30": (199, 8),
}


def block(lab, lo, hi):
    ks = [k for k in lab if lo <= k <= hi]
    s = sum(lab[k][0] for k in ks)
    p = sum(lab[k][1] for k in ks)
    return s, p, (100.0 * p / s if s else float("nan")), len(ks)


print()
print("=" * 78)
print("PROVINCIAL LABORATORY POSITIVITY (new samples), artifact-resistant signal")
for name, lab in (("Ituri", ITURI_LAB), ("North Kivu", NK_LAB)):
    for lo, hi in (("2026-08-12", "2026-08-16"), ("2026-08-17", "2026-08-22"),
                   ("2026-08-25", "2026-08-30")):
        s, p, pct, n = block(lab, lo, hi)
        if n:
            print(f"  {name:10s} {lo}..{hi}: {p:4d}/{s:5d} = {pct:5.2f}%"
                  f"   throughput {s/n:6.1f}/day over {n} reported days")

# ----------------------------------------------------------------------------
# 7. Horizons
# ----------------------------------------------------------------------------
print()
print("=" * 78)
print("HORIZONS (weekly reporting week-endings, Sunday, on/after forecast_date)")
hz, we = [], week_end(FORECAST_DATE)
if we < FORECAST_DATE:
    we += timedelta(days=7)
for k in range(1, 5):
    hz.append(we)
    we += timedelta(days=7)
UG_ANCHOR = date(2026, 7, 28)
for k, d in enumerate(hz, 1):
    print(f"  +{k}  {d}  ({d.strftime('%A')})  DRC days_from_anchor {(d-ANCHOR).days}"
          f"   Uganda days_from_anchor {(d-UG_ANCHOR).days}")

frame = {
    "forecast_date": str(FORECAST_DATE),
    "drc_anchor": str(ANCHOR),
    "drc_anchor_cases": cum[ANCHOR][0],
    "drc_anchor_deaths": cum[ANCHOR][1],
    "uganda_anchor": str(UG_ANCHOR),
    "horizons": [str(d) for d in hz],
    "weekly_cases": {str(we): round(v, 1) for we, v, n in wc},
    "weekly_deaths": {str(we): round(v, 1) for we, v, n in wd},
    "wow_cases_0830": round(wc[-1][1] / wc[-2][1], 4),
    "wow_deaths_0830": round(wd[-1][1] / wd[-2][1], 4),
    "sd_weekly_logratio_cases": round(
        float(np.std([math.log(b / a) for a, b in zip(
            [v for _, v, n in wc if n == 7][:-1], [v for _, v, n in wc if n == 7][1:])], ddof=1)), 4),
    "sd_weekly_logratio_deaths": round(
        float(np.std([math.log(b / a) for a, b in zip(
            [v for _, v, n in wd if n == 7][:-1], [v for _, v, n in wd if n == 7][1:])], ddof=1)), 4),
    "r_cases_14": round(GROWTH[("cases", 14)][0], 5),
    "r_cases_21": round(GROWTH[("cases", 21)][0], 5),
    "r_cases_28": round(GROWTH[("cases", 28)][0], 5),
    "r_deaths_14": round(GROWTH[("deaths", 14)][0], 5),
    "r_deaths_21": round(GROWTH[("deaths", 21)][0], 5),
    "r_deaths_28": round(GROWTH[("deaths", 28)][0], 5),
}
with open(f"{ROOT}/reasoning/2026-09-01_turning-point-forecast-full_frame.json", "w") as f:
    json.dump(frame, f, indent=1)
print()
print("frame written")
