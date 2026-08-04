#!/usr/bin/env python3
"""
2026-08-04 combined BDBV forecast -- STEP 1/2: evidence extraction and trend fitting.

Reads ONLY in-repo data:
  data/processed/DRC_numerical_data_daily.csv            (INSP SitRep daily cumulative, confirmed)
  data/processed/uganda/numerical_data_uganda_cases.csv  (Uganda MoH dashboard daily confirmed)
  data/processed/uganda/numerical_data_uganda_numerical_values.csv

Prints:
  * ISO-week (Mon-Sun, week ending Sunday) new confirmed cases / deaths for DRC
  * batch/harmonisation-adjusted ("organic") weekly series
  * log-linear growth-rate estimates over several windows, with a
    negative-binomial dispersion estimate for weekly counts
  * effective lagged CFR
  * r -> Rt conversion (Wallinga & Lipsitch 2007, gamma generation interval,
    mean 15.3 d / SD 9.3 d from WHO Ebola Response Team, NEJM 2014)

No web figures. Batch amounts come from in-repo qualitative summaries
(data/context-summaries/context_summary.json, entry "surveillance_data_quality /
Democratic Republic of the Congo / 2026-05-18"), which quote WHO weekly sitrep 11:
"of the 839 additional confirmed cases and 470 additional confirmed deaths
reported since 19 July, 272 cases and 174 deaths were identified through
retrospective data reconciliation (batch reporting)".
"""
import csv
import datetime as dt
import math
import os

import numpy as np

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
DRC = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
UGA = os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_cases.csv")

ANCHOR = dt.date(2026, 8, 2)


def load_drc():
    rows = []
    with open(DRC) as fh:
        for r in csv.DictReader(fh):
            if not r.get("date"):
                continue
            rows.append(
                (
                    dt.date.fromisoformat(r["date"]),
                    int(r["national_cumulative_confirmed_cases"]),
                    int(r["national_cumulative_confirmed_deaths"]),
                )
            )
    rows.sort()
    return rows


def interp_daily(rows):
    """Linear interpolation of cumulative counts onto every calendar day."""
    d0, d1 = rows[0][0], rows[-1][0]
    days = [(d0 + dt.timedelta(days=i)) for i in range((d1 - d0).days + 1)]
    xs = np.array([(d - d0).days for d, _, _ in rows], float)
    out = {}
    for j, col in enumerate((1, 2)):
        ys = np.array([r[col] for r in rows], float)
        vals = np.interp(np.array([(d - d0).days for d in days], float), xs, ys)
        out[j] = vals
    return days, out[0], out[1]


def sunday_series(days, cum):
    """Cumulative value on each Sunday present in the interpolated span."""
    idx = {d: i for i, d in enumerate(days)}
    sundays = [d for d in days if d.weekday() == 6]
    return [(d, cum[idx[d]]) for d in sundays]


def loglin_slope(y):
    """OLS slope of log(y) on week index; returns slope and residual sd."""
    y = np.asarray(y, float)
    x = np.arange(len(y), dtype=float)
    ly = np.log(y)
    b, a = np.polyfit(x, ly, 1)
    resid = ly - (a + b * x)
    sd = resid.std(ddof=2) if len(y) > 2 else float("nan")
    return b, sd


def r_to_R(r_per_week, mean_gt=15.3, sd_gt=9.3):
    """Wallinga & Lipsitch (2007) gamma-generation-interval moment closure."""
    r = r_per_week / 7.0
    shape = (mean_gt / sd_gt) ** 2
    scale = sd_gt ** 2 / mean_gt
    return (1.0 + r * scale) ** shape


def main():
    rows = load_drc()
    days, cc, dd = interp_daily(rows)
    print(f"DRC daily series {days[0]} .. {days[-1]}  (raw report days: {len(rows)})")
    print(f"anchor {ANCHOR}: cumulative confirmed cases {int(round(cc[days.index(ANCHOR)]))}, "
          f"deaths {int(round(dd[days.index(ANCHOR)]))}")

    sc = sunday_series(days, cc)
    sd_ = sunday_series(days, dd)
    print("\n== DRC weekly (Mon-Sun, week ending Sunday), reported ==")
    print(f"{'week_end':12}{'isoweek':>8}{'cum_cases':>11}{'new_cases':>10}"
          f"{'cum_deaths':>11}{'new_deaths':>11}{'cumCFR':>8}")
    wk_end, wk_c, wk_d = [], [], []
    for i in range(1, len(sc)):
        d = sc[i][0]
        nc = sc[i][1] - sc[i - 1][1]
        nd = sd_[i][1] - sd_[i - 1][1]
        wk_end.append(d)
        wk_c.append(nc)
        wk_d.append(nd)
        print(f"{d.isoformat():12}{d.isocalendar()[1]:>8}{sc[i][1]:>11.0f}{nc:>10.0f}"
              f"{sd_[i][1]:>11.0f}{nd:>11.0f}{sd_[i][1] / sc[i][1]:>8.3f}")

    # ---- batch / harmonisation adjustment -> "organic" reported series -------
    # WHO weekly sitrep 11 (via data/context-summaries): week ending 2026-07-26
    # contained 272 retrospectively reconciled cases and 174 such deaths.
    # Week ending 2026-08-02: INSP SitRep 077-080 document North Kivu
    # retrospective reclassification (+6/-1 cases, +14/+2 deaths at Katwa/Butembo,
    # of which 9 death-units were earlier deaths attached retrospectively),
    # Haut-Uele cumulative deaths harmonised 30 -> 34 (+4), and 7 Haut-Uele
    # deaths integrated on 30 July -> ~5 cases and ~20 deaths retrospective.
    batch_c = {dt.date(2026, 7, 26): 272, dt.date(2026, 8, 2): 12}
    batch_d = {dt.date(2026, 7, 26): 174, dt.date(2026, 8, 2): 20}
    org_c = [c - batch_c.get(d, 0) for d, c in zip(wk_end, wk_c)]
    org_d = [x - batch_d.get(d, 0) for d, x in zip(wk_end, wk_d)]
    print("\n== DRC weekly, batch-adjusted (organic) ==")
    for d, c, o, x, oo in zip(wk_end, wk_c, org_c, wk_d, org_d):
        print(f"{d.isoformat():12} cases {c:>6.0f} -> {o:>6.0f}   deaths {x:>6.0f} -> {oo:>6.0f}")

    print("\n== growth-rate estimates (per week, log-linear OLS) ==")
    for lab, series in (("reported", wk_c), ("organic", org_c)):
        for n in (3, 4, 5, 6):
            y = series[-n:]
            b, sd = loglin_slope(y)
            print(f"cases  {lab:9} last {n} wks: r={b:+.4f}/wk  resid_sd={sd:.4f}  "
                  f"Rt={r_to_R(b):.3f}  doubling={math.log(2)/b if b>0 else float('nan'):.1f} wk")
    for lab, series in (("reported", wk_d), ("organic", org_d)):
        for n in (3, 4, 5):
            y = series[-n:]
            b, sd = loglin_slope(y)
            print(f"deaths {lab:9} last {n} wks: r={b:+.4f}/wk  resid_sd={sd:.4f}")

    print("\n== week-on-week log changes (organic cases) ==")
    for i in range(1, len(org_c)):
        print(f"  {wk_end[i]}: {math.log(org_c[i]/org_c[i-1]):+.4f}  "
              f"({org_c[i-1]:.0f} -> {org_c[i]:.0f})")

    # ---- effective lagged CFR ----------------------------------------------
    print("\n== effective CFR, deaths_wk vs 0.55*cases_{wk-1} + 0.45*cases_wk (organic) ==")
    num = den = 0.0
    for i in range(1, len(org_c)):
        w = 0.55 * org_c[i - 1] + 0.45 * org_c[i]
        print(f"  {wk_end[i]}: {org_d[i]/w:.3f}   (deaths {org_d[i]:.0f} / weighted cases {w:.1f})")
        if i >= len(org_c) - 3:
            num += org_d[i]
            den += w
    print(f"  pooled over last 3 weeks: CFR_eff = {num/den:.4f}")

    # ---- negative-binomial dispersion from daily residuals -----------------
    idx = {d: i for i, d in enumerate(days)}
    a0 = idx[dt.date(2026, 7, 6)]
    a1 = idx[ANCHOR]
    daily = np.diff(cc[a0:a1 + 1])
    dayd = np.array([days[a0 + 1 + i] for i in range(len(daily))])
    keep = np.array([d != dt.date(2026, 7, 22) for d in dayd])
    dn = daily[keep]
    x = np.arange(len(dn), dtype=float)
    b, a = np.polyfit(x, np.log(np.maximum(dn, 1)), 1)
    mu = np.exp(a + b * x)
    # NB2: Var = mu + mu^2/size  ->  method-of-moments size
    excess = ((dn - mu) ** 2 - mu).sum()
    size = (mu ** 2).sum() / max(excess, 1e-9)
    print(f"\n== daily new-case dispersion (2026-07-07..2026-08-02, 22 Jul excluded) ==")
    print(f"  n={len(dn)}  daily r={b:+.4f}/day ({b*7:+.4f}/wk)  NB2 size~{size:.1f}  "
          f"implied weekly CV~{1/math.sqrt(size*7):.3f}")

    print("\n== Uganda ==")
    with open(UGA) as fh:
        u = [(dt.date.fromisoformat(r["date"]), int(r["new_confirmed_cases"]),
              int(r["cumulative_confirmed_cases"])) for r in csv.DictReader(fh)]
    u.sort()
    last_case = max(d for d, n, _ in u if n > 0)
    print(f"  series {u[0][0]} .. {u[-1][0]}; cumulative confirmed cases {u[-1][2]}")
    print(f"  last day with a new confirmed case: {last_case} "
          f"({(ANCHOR - last_case).days} days before anchor)")
    print(f"  weeks with zero new confirmed cases up to anchor: "
          f"{(ANCHOR - last_case).days / 7:.1f}")

    # Uganda importation rate, two periods (detected imported confirmed cases)
    # 15 imported / 5 local per data/processed/uganda/..._numerical_values.csv
    p1_weeks = (dt.date(2026, 6, 19) - dt.date(2026, 5, 11)).days / 7
    print(f"  period 1 (2026-05-11..2026-06-19, {p1_weeks:.2f} wk): 15 detected importations "
          f"-> {15/p1_weeks:.2f}/wk")
    p2_weeks = (ANCHOR - dt.date(2026, 6, 20)).days / 7
    from scipy import stats
    post = stats.gamma(a=0.5, scale=1.0 / p2_weeks)  # Jeffreys prior, 0 events
    print(f"  period 2 (2026-06-20..{ANCHOR}, {p2_weeks:.2f} wk): 0 detected importations")
    print(f"    Jeffreys posterior rate: mean {post.mean():.4f}/wk, "
          f"median {post.median():.4f}, 95th pct {post.ppf(0.95):.4f}")


if __name__ == "__main__":
    main()
