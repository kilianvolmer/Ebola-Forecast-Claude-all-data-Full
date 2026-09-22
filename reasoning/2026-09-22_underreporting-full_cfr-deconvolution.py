#!/usr/bin/env python3
"""
2026-09-22 underreporting nowcast -- step 1: delay-adjusted CFR (CFR deconvolution).

Method: Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, "Early Epidemiological
Assessment of the Virulence of Emerging Infectious Diseases: A Case Study of an Influenza
Pandemic", PLoS ONE 2009;4(8):e6852 -- as implemented in the Epiverse-TRACE `cfr` R package
(cfr::cfr_static / cfr::estimate_ascertainment).  Re-verified 2026-09-22 against
https://epiverse-trace.github.io/cfr/reference/estimate_ascertainment.html , whose Details
section states: "The resulting ascertainment estimate is calculated as the ratio of the
baseline severity estimate, which is assumed to be the 'true' disease severity, and the
delay-adjusted severity estimate."  i.e.  ascertainment = CFR_baseline / CFR_adj.

    u_T     = sum_i c_i F(T - i) / sum_i c_i        F = CDF of the confirmation->death delay
    CFR_adj = D_T / (C_T * u_T)

All outbreak figures come from the repository:
  * data/processed/DRC_numerical_data_daily.csv            (INSP sitrep grid, GitHub INRB-UMIE)
  * data/processed/DRC_numerical_data_daily_metadata.json  (insp_fallback -> SitRep N.127, 2026-09-18)
  * data/spread-summaries/spread_summary.json row 0        (INSP sitrep narration N.001-N.128)

Data-quality note for this run: the processed CSV needs no column repairs (third run running).
The only dropped row is 2026-08-05 (case and death cells blank).
`national_cumulative_recovered_cases` is blank on 2026-09-11/12 and again on 2026-09-17/18, so
the newest usable recovered figure is 1,798 at 2026-09-16; the resolved-case CFR printed below
therefore lags the anchor by two days and is used only as an upper sanity bound.
"""
import csv
import datetime as dt
import json
import math
import os

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SRC = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")
OUT = os.path.join(REPO, "reasoning", "2026-09-22_underreporting-full_cfr.json")
ANCHOR = "2026-09-18"


def d(s):
    return dt.date.fromisoformat(s)


rows = []
with open(SRC) as f:
    for r in csv.DictReader(f):
        c = r["national_cumulative_confirmed_cases"].strip()
        k = r["national_cumulative_confirmed_deaths"].strip()
        rec = r["national_cumulative_recovered_cases"].strip()
        if not c or not k:
            continue                      # 2026-08-05: both blank -> dropped
        if d(r["date"]) > d(ANCHOR):
            continue
        rows.append((r["date"], int(c), int(k), int(rec) if rec else None))

# integrity: monotonicity of both cumulative curves, deaths <= cases
prev_c = prev_k = -1
for date, c, k, _ in rows:
    assert c >= prev_c and k >= prev_k and k <= c, f"non-monotone at {date}"
    prev_c, prev_k = c, k

dates = [d(x[0]) for x in rows]
cases = np.array([float(x[1]) for x in rows])
deaths = np.array([float(x[2]) for x in rows])
recovered = [x[3] for x in rows if x[3] is not None]
rec_dates = [x[0] for x in rows if x[3] is not None]

t0, tT = dates[0], d(ANCHOR)
ndays = (tT - t0).days + 1
grid = np.arange(ndays)
obs_t = np.array([(x - t0).days for x in dates], dtype=float)

cum_c = np.maximum.accumulate(np.interp(grid, obs_t, cases))
inc_c = np.clip(np.diff(np.concatenate([[0.0], cum_c])), 0.0, None)

C_T = float(cases[-1])
D_T = float(deaths[-1])
REC_T = float(recovered[-1])          # 1,798 at 2026-09-16 (2 days behind the anchor)
crude = D_T / C_T


def gamma_cdf(x, mean, sd):
    shape = (mean / sd) ** 2
    scale = sd ** 2 / mean
    from math import lgamma

    def gammainc_p(a, z):
        if z <= 0:
            return 0.0
        if z < a + 1.0:
            term = 1.0 / a
            s = term
            n = 1
            while n < 10000:
                term *= z / (a + n)
                s += term
                if abs(term) < abs(s) * 1e-14:
                    break
                n += 1
            return s * math.exp(-z + a * math.log(z) - lgamma(a))
        tiny = 1e-300
        b = z + 1.0 - a
        c = 1.0 / tiny
        dd = 1.0 / b
        h = dd
        for i in range(1, 10000):
            an = -i * (i - a)
            b += 2.0
            dd = an * dd + b
            if abs(dd) < tiny:
                dd = tiny
            c = b + an / c
            if abs(c) < tiny:
                c = tiny
            dd = 1.0 / dd
            de = dd * c
            h *= de
            if abs(de - 1.0) < 1e-14:
                break
        q = math.exp(-z + a * math.log(z) - lgamma(a)) * h
        return 1.0 - q

    return np.array([gammainc_p(shape, xi / scale) for xi in np.atleast_1d(x)])


# The DRC series is dated by confirmation/report, not symptom onset, so the relevant delay is
# confirmation->death, shorter than onset->death.  In-repo anchor: WHO reports a median 8 days
# from symptom onset to death with almost half of deaths within the first week of illness
# (context_summary.json idx 141).  5 d central; 3-10 d propagated.
DELAYS = [(3, 2.5), (4, 3.0), (5, 4.0), (6, 4.5), (8, 6.0), (10, 7.0)]

table = {}
for mean, sd in DELAYS:
    lag = ((ndays - 1) - grid).astype(float)
    F = gamma_cdf(lag, mean, sd)
    u_T = float(np.sum(inc_c * F) / np.sum(inc_c))
    cfr_adj = D_T / (C_T * u_T)

    # de-harmonised variant: strip the 22 Jul batch integration from the incidence used to
    # build u_T, to check the single batch day is not driving u_T.
    inc_dh = inc_c.copy()
    j = (d("2026-07-22") - t0).days
    if 0 <= j < len(inc_dh):
        neigh = np.median(inc_dh[max(0, j - 7): j])
        excess = max(0.0, inc_dh[j] - neigh)
        inc_dh[j] -= excess
        spread = np.arange(max(0, j - 21), j)
        if len(spread) and excess > 0:
            inc_dh[spread] += excess / len(spread)
    u_dh = float(np.sum(inc_dh * F) / np.sum(inc_dh))
    table[f"{mean}_{sd}"] = {"u_T": u_T, "cfr_adj": cfr_adj,
                             "cfr_adj_deharm": D_T / (C_T * u_dh)}

central = table["5_4.0"]["cfr_adj"]
lo = min(v["cfr_adj"] for v in table.values())
hi = max(v["cfr_adj"] for v in table.values())

res = {"anchor_date": ANCHOR, "n_anchor_rows": len(rows), "C_T": C_T, "D_T": D_T,
       "recovered_T": REC_T, "recovered_asof": rec_dates[-1], "crude_cfr": crude,
       "resolved_case_cfr": D_T / (D_T + REC_T),
       "outcome_known_share": (D_T + REC_T) / C_T,
       "table": table, "central_cfr_adj": central,
       "cfr_adj_lo": lo, "cfr_adj_hi": hi}
with open(OUT, "w") as f:
    json.dump(res, f, indent=1)

print(f"rows used: {len(rows)}   first {rows[0][0]}   anchor {ANCHOR}")
print(f"C_T={C_T:.0f}  D_T={D_T:.0f}  recovered={REC_T:.0f} (as of {rec_dates[-1]})  "
      f"crude CFR={crude:.4f}")
for k, v in table.items():
    print(f"  delay {k:>8}  u_T={v['u_T']:.4f}  CFR_adj={v['cfr_adj']:.4f}  "
          f"(de-harmonised {v['cfr_adj_deharm']:.4f})")
print(f"central CFR_adj = {central:.4f}   range {lo:.4f}-{hi:.4f}")
print(f"resolved-case CFR = {D_T/(D_T+REC_T):.4f}   outcome-known share = {(D_T+REC_T)/C_T:.4f}")

# --- weekly diagnostics used in the reasoning file --------------------------------
by = {r[0]: r for r in rows}


def cum(ds):
    return by[ds][1], by[ds][2]


print("\n7-day incident diagnostics (cases, deaths, death/case ratio):")
for a, b in [("2026-08-14", "2026-08-21"), ("2026-08-21", "2026-08-28"),
             ("2026-08-28", "2026-09-04"), ("2026-09-04", "2026-09-11"),
             ("2026-09-11", "2026-09-18")]:
    ca, ka = cum(a)
    cb, kb = cum(b)
    print(f"  {a} -> {b}: +{cb-ca} cases ({(cb-ca)/7:.1f}/d), +{kb-ka} deaths, "
          f"ratio {(kb-ka)/(cb-ca):.3f}")

# contacts listed per case over the trailing 3 weeks (INSP contacts-to-follow at the anchor)
c3 = cum("2026-09-18")[0] - cum("2026-08-28")[0]
print(f"\nconfirmed cases in the 3 weeks to the anchor: {c3}")
for label, n_contacts in [("2026-09-18 INSP contacts to follow", 30541)]:
    print(f"  {label}: {n_contacts} -> {n_contacts/c3:.2f} contacts listed per case")

# anchor-week (13-18 Sep) community / intra-CTE split of confirmed deaths, from INSP SitRep
# N.122-N.127 as narrated in spread_summary.json row 0.
split = {"2026-09-13": (23, 12), "2026-09-14": (26, 9), "2026-09-15": (16, 16),
         "2026-09-16": (18, 10), "2026-09-17": (16, 18), "2026-09-18": (25, 12)}
tot_com = sum(v[0] for v in split.values())
tot_all = sum(sum(v) for v in split.values())
print(f"\nanchor-week community/intra-CTE split: {tot_com}/{tot_all} = {tot_com/tot_all:.4f}")
prev_k = cum("2026-09-12")[1]
for ds, (c_, i_) in split.items():
    exp = prev_k + c_ + i_
    got = cum(ds)[1]
    print(f"  {ds}: {prev_k} + {c_} + {i_} = {exp}  vs series {got}  "
          f"{'OK' if exp == got else 'MISMATCH'}")
    prev_k = got
