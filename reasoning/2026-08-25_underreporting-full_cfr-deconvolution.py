#!/usr/bin/env python3
"""
CFR deconvolution (Nishiura et al. 2009, as implemented in the Epiverse-TRACE `cfr`
R package: cfr::cfr_static / cfr::estimate_ascertainment) applied to the in-repo DRC
confirmed case and death series for the 2026 Bundibugyo outbreak.

    u_T      = sum_i c_i * F(T - i) / sum_i c_i          (proportion of cases with
                                                          a known outcome by time T)
    CFR_adj  = D_T / (C_T * u_T)

F = CDF of the report(confirmation)-to-death delay, gamma.

Source of counts (all in-repo):
  data/processed/DRC_numerical_data_daily.csv
  data/processed/DRC_numerical_data_daily_metadata.json      (insp_fallback / gap fallbacks)
  data/spread-summaries/spread_summary.json  row 0           (INSP SitRep narration,
                                                              used only to REPAIR rows whose
                                                              columns the grid parser scrambled)
No web figures for the current outbreak are used anywhere in this script.
"""
import csv
import json
import math
import os
from datetime import date, timedelta

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

# ---------------------------------------------------------------- repairs ----
# The refreshed CSV mis-slots several rows. Each repair below is justified in
# reasoning/2026-08-25_underreporting-full.md section 2a and corroborated by the
# INSP sitrep narration carried in data/spread-summaries/spread_summary.json row 0.
DROP_DATES = {
    "2026-08-05",   # cases/deaths blank, only under-investigation parsed
    "2026-08-06",   # parse artefact: daily increments written into cumulative columns
}
# date -> (cases, deaths) taken from the in-repo INSP sitrep narration
REPAIRS = {
    "2026-08-12": (4665, 2184),   # SitRep 090
    "2026-08-13": (4727, 2214),   # SitRep 091
    "2026-08-14": (4843, 2272),   # SitRep 092
    "2026-08-16": (5021, 2378),   # SitRep 094 / WHO SR14
    "2026-08-18": (5208, 2476),   # SitRep 096
    "2026-08-21": (5458, 2606),   # SitRep 099  (CSV put deaths in the case column)
    "2026-08-22": (5514, 2642),   # SitRep 0100 (CSV carried no case value)
}


def load_series():
    rows = []
    with open(CSV) as fh:
        for r in csv.DictReader(fh):
            d = r["date"]
            if d in DROP_DATES:
                continue
            if d in REPAIRS:
                c, k = REPAIRS[d]
            else:
                try:
                    c = int(r["national_cumulative_confirmed_cases"])
                    k = int(r["national_cumulative_confirmed_deaths"])
                except (ValueError, TypeError):
                    continue
            rows.append((date.fromisoformat(d), c, k))
    rows.sort()
    # monotonicity guard: drop any row that breaks non-decreasing cumulative counts
    clean, lastc, lastk = [], -1, -1
    for dt, c, k in rows:
        if c < lastc or k < lastk:
            continue
        clean.append((dt, c, k))
        lastc, lastk = c, k
    return clean


def daily_grid(series):
    """Linear interpolation of the cumulative curves onto a daily grid, then diff."""
    d0, dT = series[0][0], series[-1][0]
    n = (dT - d0).days + 1
    cum_c = [None] * n
    cum_k = [None] * n
    for dt, c, k in series:
        cum_c[(dt - d0).days] = float(c)
        cum_k[(dt - d0).days] = float(k)
    for arr in (cum_c, cum_k):
        known = [i for i, v in enumerate(arr) if v is not None]
        for a, b in zip(known, known[1:]):
            if b - a > 1:
                for j in range(a + 1, b):
                    arr[j] = arr[a] + (arr[b] - arr[a]) * (j - a) / (b - a)
    inc_c = [cum_c[0]] + [cum_c[i] - cum_c[i - 1] for i in range(1, n)]
    return d0, dT, inc_c, cum_c[-1], cum_k[-1]


def gamma_cdf(x, shape, scale):
    if x <= 0:
        return 0.0
    # regularised lower incomplete gamma P(shape, x/scale), series + CF
    a, xx = shape, x / scale
    if xx < a + 1.0:
        term = 1.0 / a
        s = term
        for k in range(1, 500):
            term *= xx / (a + k)
            s += term
            if abs(term) < abs(s) * 1e-14:
                break
        return s * math.exp(-xx + a * math.log(xx) - math.lgamma(a))
    # continued fraction for Q
    tiny = 1e-300
    b = xx + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-14:
            break
    q = math.exp(-xx + a * math.log(xx) - math.lgamma(a)) * h
    return 1.0 - q


def u_T(inc_c, mean, sd):
    shape = (mean / sd) ** 2
    scale = sd ** 2 / mean
    T = len(inc_c) - 1
    num = den = 0.0
    for i, c in enumerate(inc_c):
        if c <= 0:
            continue
        num += c * gamma_cdf(T - i, shape, scale)
        den += c
    return num / den


def main():
    series = load_series()
    d0, dT, inc_c, C_T, D_T = daily_grid(series)
    print(f"series {d0} -> {dT}   n_anchor_rows={len(series)}")
    print(f"cumulative confirmed cases  C_T = {C_T:.0f}")
    print(f"cumulative confirmed deaths D_T = {D_T:.0f}")
    print(f"crude CFR = {D_T / C_T:.4f}")
    print()
    print(f"{'delay mean (sd)':>16} | {'u_T':>7} | {'CFR_adj':>8} | {'CFR_adj de-harm':>15}")
    print("-" * 60)

    # de-harmonised variant: strip the 22 Jul batch integration (+369 cases, +236
    # deaths) out of that single day and spread it back over the preceding 30 days
    # in proportion to reported incidence, to check the result is not an artefact
    # of the batch.
    dh_inc = list(inc_c)
    j = (date(2026, 7, 22) - d0).days
    if 0 <= j < len(dh_inc):
        batch = 369.0
        window = list(range(max(0, j - 30), j))
        tot = sum(dh_inc[i] for i in window)
        if tot > 0:
            dh_inc[j] -= batch
            for i in window:
                dh_inc[i] += batch * dh_inc[i] / tot

    out = {}
    for mean, sd in [(3, 2.5), (4, 3.0), (5, 4.0), (6, 4.5), (8, 6.0), (10, 7.0)]:
        u = u_T(inc_c, mean, sd)
        udh = u_T(dh_inc, mean, sd)
        cfr = D_T / (C_T * u)
        cfrdh = D_T / (C_T * udh)
        out[(mean, sd)] = (u, cfr, cfrdh)
        print(f"{mean:>10} ({sd:>3}) | {u:7.4f} | {cfr:8.4f} | {cfrdh:15.4f}")

    central = 0.5 * (out[(5, 4.0)][1] + out[(5, 4.0)][2])
    lo = min(min(v[1], v[2]) for v in out.values())
    hi = max(max(v[1], v[2]) for v in out.values())
    print()
    print(f"central CFR_adj (5 d mean)      = {central:.4f}")
    print(f"full range across 3-10 d delays = {lo:.4f} - {hi:.4f}")

    with open(os.path.join(REPO, "reasoning",
                           "2026-08-25_underreporting-full_cfr.json"), "w") as fh:
        json.dump({
            "anchor_date": str(dT),
            "C_T": C_T, "D_T": D_T, "crude_cfr": D_T / C_T,
            "table": {f"{m}_{s}": {"u_T": v[0], "cfr_adj": v[1],
                                   "cfr_adj_deharm": v[2]}
                      for (m, s), v in out.items()},
            "central_cfr_adj": central, "cfr_adj_lo": lo, "cfr_adj_hi": hi,
        }, fh, indent=1)


if __name__ == "__main__":
    main()
