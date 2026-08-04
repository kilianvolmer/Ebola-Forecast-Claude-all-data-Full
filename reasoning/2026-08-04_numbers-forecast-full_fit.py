#!/usr/bin/env python3
"""
Diagnostic fit for the 2026-08-04 four-week numbers forecast (2026 BDBV outbreak, DRC).

Reads ONLY in-repo data:
  data/processed/DRC_numerical_data_daily.csv   (INSP sitrep mirror, INRB-UMIE/BDBV2026-Data)

Purpose: quantify the recent growth of REPORTED confirmed cases and confirmed deaths,
after removing the documented 22-July-2026 provincial-database harmonisation lump, and
estimate the marginal deaths-per-case ratio used for the death projection.

Backlog handling (documented in data/context-summaries/context_summary.json and
data/spread-summaries/spread_summary.json): on the reporting day of 22 July 2026 INSP
notified 97 new confirmed cases and 62 confirmed deaths, but the cumulative jumped
2 536 -> 2 905 (+369) and 1 033 -> 1 269 (+236) because the harmonised Ituri and North
Kivu provincial databases were integrated. Lump = 369-97 = 272 cases, 236-62 = 174 deaths.

Run:  python3 reasoning/2026-08-04_numbers-forecast-full_fit.py
"""
import csv, datetime as dt, math, os, statistics

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

ANCHOR = dt.date(2026, 8, 2)

# Documented one-off harmonisation lump on the reporting day of 22 July 2026.
LUMPS = {dt.date(2026, 7, 22): (272, 174)}


def load():
    rows = []
    with open(SRC) as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            if c and k:
                rows.append((d, int(c), int(k)))
    rows.sort()
    return rows


def daily_notified(rows):
    """Daily notified-new series with the harmonisation lump removed and multi-day
    gaps spread evenly over the days they cover. Returns {date: (cases, deaths)}."""
    out = {}
    for (d0, c0, k0), (d1, c1, k1) in zip(rows, rows[1:]):
        dc, dk = c1 - c0, k1 - k0
        lc, lk = LUMPS.get(d1, (0, 0))
        dc -= lc
        dk -= lk
        n = (d1 - d0).days
        for i in range(n):
            day = d0 + dt.timedelta(days=i + 1)
            out[day] = (dc / n, dk / n)
    return out


def wls_loglin(pairs):
    """Count-weighted log-linear fit of daily rate. pairs = [(day_index, value)].
    Weight = value (Poisson-like). Returns (slope_per_day, level_at_last_index)."""
    pts = [(x, math.log(v), v) for x, v in pairs if v > 0]
    W = sum(w for _, _, w in pts)
    mx = sum(w * x for x, _, w in pts) / W
    my = sum(w * y for _, y, w in pts) / W
    sxy = sum(w * (x - mx) * (y - my) for x, y, w in pts)
    sxx = sum(w * (x - mx) ** 2 for x, _, w in pts)
    b = sxy / sxx
    a = my - b * mx
    xlast = max(x for x, _, _ in pts)
    return b, math.exp(a + b * xlast)


def main():
    rows = load()
    dn = daily_notified(rows)
    print(f"series {rows[0][0]} .. {rows[-1][0]}  ({len(rows)} sitrep days)")
    print(f"anchor {ANCHOR}: cumulative confirmed cases {dict((d,c) for d,c,_ in rows)[ANCHOR]}, "
          f"confirmed deaths {dict((d,k) for d,_,k in rows)[ANCHOR]}")

    # ---- weekly (Sunday) blocks, reported vs backlog-adjusted -------------
    cum = {d: (c, k) for d, c, k in rows}
    print("\n=== Sunday week-ending blocks ===")
    print(f"{'week end':<12}{'cumC':>7}{'cumD':>7}{'repC':>7}{'repD':>7}{'orgC':>7}{'orgD':>7}"
          f"{'ratioC':>8}{'ratioD':>8}{'D/C':>7}{'cumCFR':>8}")
    sundays = [ANCHOR - dt.timedelta(days=7 * i) for i in range(12)][::-1]
    prev = None
    hist = []
    for s in sundays:
        if s in cum:
            c, k = cum[s]
        else:  # interpolate a missing Sunday from the two nearest sitrep days
            before = max((d for d in cum if d < s), default=None)
            after = min((d for d in cum if d > s), default=None)
            if before is None or after is None:
                continue
            f = (s - before).days / (after - before).days
            c = cum[before][0] + f * (cum[after][0] - cum[before][0])
            k = cum[before][1] + f * (cum[after][1] - cum[before][1])
        if prev is not None:
            repC, repD = c - prev[0], k - prev[1]
            orgC = sum(dn[d][0] for d in dn if prev[2] < d <= s)
            orgD = sum(dn[d][1] for d in dn if prev[2] < d <= s)
            rC = orgC / hist[-1][0] if hist else float("nan")
            rD = orgD / hist[-1][1] if hist else float("nan")
            print(f"{str(s):<12}{c:>7.0f}{k:>7.0f}{repC:>7.0f}{repD:>7.0f}{orgC:>7.0f}{orgD:>7.0f}"
                  f"{rC:>8.2f}{rD:>8.2f}{orgD/orgC:>7.2f}{k/c*100:>7.1f}%")
            hist.append((orgC, orgD))
        prev = (c, k, s)

    # ---- daily notified series, last 28 days ------------------------------
    print("\n=== daily notified-new (backlog removed; gaps spread) ===")
    days = sorted(d for d in dn if d > ANCHOR - dt.timedelta(days=28))
    for d in days:
        c, k = dn[d]
        print(f"  {d} {d.strftime('%a')} cases {c:6.1f}  deaths {k:6.1f}")

    # ---- log-linear growth over trailing windows ---------------------------
    print("\n=== count-weighted log-linear fits (daily notified) ===")
    print(f"{'window':>8}{'r/day':>10}{'r/week':>10}{'weekly x':>10}{'doubling d':>12}{'level/day':>11}{'level/wk':>10}")
    for w in (7, 10, 14, 21, 28, 35):
        sub = [d for d in sorted(dn) if d > ANCHOR - dt.timedelta(days=w)]
        for label, idx in (("cases", 0), ("deaths", 1)):
            pairs = [((d - ANCHOR).days, dn[d][idx]) for d in sub]
            b, lvl = wls_loglin(pairs)
            dbl = math.log(2) / b if b > 0 else float("nan")
            print(f"{str(w)+'d '+label:>14}{b:>10.4f}{b*7:>10.4f}{math.exp(b*7):>10.3f}"
                  f"{dbl:>12.1f}{lvl:>11.1f}{lvl*7:>10.0f}")

    # ---- day-of-week pattern (last 5 weeks of notified cases) --------------
    print("\n=== day-of-week multipliers, notified cases, last 35 d ===")
    sub = [d for d in sorted(dn) if d > ANCHOR - dt.timedelta(days=35)]
    mean = statistics.mean(dn[d][0] for d in sub)
    for wd in range(7):
        vals = [dn[d][0] for d in sub if d.weekday() == wd]
        if vals:
            nm = dt.date(2026, 8, 3 + wd).strftime("%a")
            print(f"  {nm} n={len(vals)} mean={statistics.mean(vals):6.1f}  x{statistics.mean(vals)/mean:5.2f}")

    # ---- marginal deaths-per-case ratio -----------------------------------
    print("\n=== marginal deaths per case (organic) ===")
    for w in (14, 21, 28, 35):
        sub = [d for d in dn if d > ANCHOR - dt.timedelta(days=w)]
        C = sum(dn[d][0] for d in sub)
        K = sum(dn[d][1] for d in sub)
        print(f"  last {w:2d} d: cases {C:7.0f}  deaths {K:7.0f}  kappa={K/C:5.3f}")
    # lagged version: deaths in trailing 14 d vs cases in the 14 d before that
    a = [d for d in dn if ANCHOR - dt.timedelta(days=14) < d <= ANCHOR]
    b = [d for d in dn if ANCHOR - dt.timedelta(days=28) < d <= ANCHOR - dt.timedelta(days=14)]
    Ka = sum(dn[d][1] for d in a)
    Cb = sum(dn[d][0] for d in b)
    print(f"  lag-14d: deaths(last 14 d)={Ka:.0f} / cases(prev 14 d)={Cb:.0f} = {Ka/Cb:5.3f}")

    # ---- week-on-week scatter for process noise ---------------------------
    ratios = [hist[i + 1][0] / hist[i][0] for i in range(len(hist) - 1)]
    lr = [math.log(x) for x in ratios[-8:]]
    print(f"\nweek-on-week organic case ratios (last 8): {[round(x,3) for x in ratios[-8:]]}")
    print(f"  sd of log ratios = {statistics.stdev(lr):.3f}")
    ratiosD = [hist[i + 1][1] / hist[i][1] for i in range(len(hist) - 1)]
    lrD = [math.log(x) for x in ratiosD[-8:]]
    print(f"week-on-week organic death ratios (last 8): {[round(x,3) for x in ratiosD[-8:]]}")
    print(f"  sd of log ratios = {statistics.stdev(lrD):.3f}")


if __name__ == "__main__":
    main()
