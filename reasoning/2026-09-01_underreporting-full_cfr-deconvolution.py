#!/usr/bin/env python3
"""
2026-09-01 underreporting nowcast -- step 1: delay-adjusted CFR (CFR deconvolution).

Method (Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, "Early Epidemiological
Assessment of the Virulence of Emerging Infectious Diseases: A Case Study of an Influenza
Pandemic", PLoS ONE 2009;4(8):e6852), as implemented in the Epiverse-TRACE `cfr` R package
(cfr::cfr_static / cfr::estimate_ascertainment,
https://cran.r-project.org/web/packages/cfr/readme/README.html ,
https://epiverse-trace.github.io/cfr/ ,
https://cran.r-project.org/web/packages/cfr/vignettes/estimate_ascertainment.html ):

    u_T = sum_i c_i F(T - i) / sum_i c_i        F = CDF of the case->death delay
    CFR_adj = D_T / (C_T * u_T)

All outbreak figures come from the repository:
  * data/processed/DRC_numerical_data_daily.csv                (INSP sitrep grid, GitHub INRB-UMIE)
  * data/processed/DRC_numerical_data_daily_metadata.json      (insp_fallback / insp_gap_fallbacks)
  * data/spread-summaries/spread_summary.json row 0            (INSP sitrep narration, N.001-N.108)

The processed CSV mis-slots several August rows (the grid parser writes only the two/three
indicators it finds, in the wrong columns). Every repair below is corroborated by the INSP
sitrep narration in spread_summary.json row 0 and by monotonicity of both cumulative curves.
"""
import json
import math
import os

import numpy as np

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
OUT = os.path.join(REPO, "reasoning", "2026-09-01_underreporting-full_cfr.json")

# ---------------------------------------------------------------------------
# 1. Repaired DRC daily cumulative series (date, cumulative confirmed cases,
#    cumulative confirmed deaths).  Values <= 2026-08-04 are read straight from
#    data/processed/DRC_numerical_data_daily.csv; values from 2026-08-08 onward are
#    the INSP sitrep values narrated in spread_summary.json row 0 (SitReps 086-108),
#    which is where the mis-slotted CSV rows are repaired from.
# ---------------------------------------------------------------------------
SERIES = [
    # --- from data/processed/DRC_numerical_data_daily.csv, unmodified ---
    ("2026-05-14",    8,    4),
    ("2026-05-17",   13,    4),
    ("2026-05-18",   33,    4),
    ("2026-05-19",   51,    4),
    ("2026-05-20",   64,    6),
    ("2026-05-21",   83,    9),
    ("2026-05-22",   91,   10),
    ("2026-05-23",  101,   10),
    ("2026-05-24",  105,   10),
    ("2026-05-25",  106,   12),
    ("2026-05-26",  121,   17),
    ("2026-05-27",  125,   17),
    ("2026-05-28",  210,   17),
    ("2026-05-29",  263,   42),
    ("2026-05-30",  282,   42),
    ("2026-05-31",  321,   48),
    ("2026-06-01",  344,   60),
    ("2026-06-02",  363,   62),
    ("2026-06-03",  381,   64),
    ("2026-06-04",  452,   82),
    ("2026-06-05",  488,   86),
    ("2026-06-06",  515,   91),
    ("2026-06-07",  550,  101),
    ("2026-06-08",  598,  115),
    ("2026-06-09",  635,  127),
    ("2026-06-10",  676,  136),
    ("2026-06-11",  689,  139),
    ("2026-06-13",  782,  181),
    ("2026-06-14",  808,  192),
    ("2026-06-15",  837,  196),
    ("2026-06-16",  875,  202),
    ("2026-06-17",  896,  232),
    ("2026-06-18",  933,  245),
    ("2026-06-19",  956,  247),
    ("2026-06-20", 1003,  254),
    ("2026-06-21", 1048,  267),
    ("2026-06-22", 1094,  277),
    ("2026-06-23", 1118,  291),
    ("2026-06-24", 1155,  304),
    ("2026-06-25", 1203,  321),
    ("2026-06-27", 1274,  360),
    ("2026-06-29", 1333,  399),
    ("2026-06-30", 1406,  438),
    ("2026-07-01", 1460,  452),
    ("2026-07-02", 1502,  473),
    ("2026-07-03", 1528,  492),
    ("2026-07-04", 1561,  506),
    ("2026-07-05", 1624,  521),
    ("2026-07-06", 1708,  580),
    ("2026-07-07", 1759,  600),
    ("2026-07-08", 1792,  625),
    ("2026-07-09", 1830,  648),
    ("2026-07-10", 1873,  672),
    ("2026-07-11", 1926,  702),
    ("2026-07-12", 1963,  719),
    ("2026-07-13", 2011,  754),
    ("2026-07-14", 2073,  796),
    ("2026-07-15", 2124,  828),
    ("2026-07-17", 2267,  893),
    ("2026-07-18", 2344,  930),
    ("2026-07-19", 2423,  967),
    ("2026-07-20", 2473,  999),
    ("2026-07-21", 2536, 1033),
    ("2026-07-22", 2905, 1269),   # 22 Jul harmonisation / batch integration (+369 cases)
    ("2026-07-23", 2973, 1309),
    ("2026-07-24", 3075, 1354),
    ("2026-07-25", 3200, 1405),
    ("2026-07-26", 3262, 1437),
    ("2026-07-27", 3360, 1487),
    ("2026-07-30", 3605, 1587),
    ("2026-07-31", 3674, 1621),
    ("2026-08-01", 3748, 1657),
    ("2026-08-02", 3802, 1707),
    ("2026-08-03", 3874, 1751),
    ("2026-08-04", 3973, 1801),
    # 2026-08-05 : cases/deaths blank in the CSV                       -> dropped
    # 2026-08-06 : parse artefact (5 / 53 / 3 / 4 in cumulative slots) -> dropped
    # 2026-08-07 : no row
    # --- from spread_summary.json row 0 (INSP SitRep narration), repairs applied ---
    ("2026-08-08", 4294, 1960),   # SitRep N.086 (CSV row carries 4209/1916 = the 7 Aug pair)
    ("2026-08-09", 4381, 2011),   # SitRep N.087  (= CSV)
    ("2026-08-10", 4449, 2061),   # SitRep N.088  (= CSV)
    ("2026-08-11", 4566, 2128),   # SitRep N.089  (= CSV)
    ("2026-08-12", 4665, 2184),   # SitRep N.090  (CSV put 2184 in the recovered column)
    ("2026-08-13", 4727, 2214),   # SitRep N.091  (idem)
    ("2026-08-14", 4843, 2272),   # SitRep N.092  (idem)
    ("2026-08-15", 4945, 2325),   # SitRep N.093  (= CSV)
    ("2026-08-16", 5021, 2378),   # SitRep N.094 / WHO SR14 (CSV death column blank)
    ("2026-08-17", 5105, 2420),   # SitRep N.095  (= CSV)
    ("2026-08-18", 5208, 2476),   # SitRep N.096  (CSV: '5208, ,2476' -> deaths in recovered slot)
    ("2026-08-19", 5290, 2516),   # SitRep N.097  (= CSV)
    ("2026-08-20", 5375, 2557),   # SitRep N.098  (= CSV)
    ("2026-08-21", 5458, 2606),   # SitRep N.099  (CSV: '2606, ,5458' -> both columns wrong)
    ("2026-08-22", 5514, 2642),   # SitRep N.0100 (CSV: '2642, ,1200' -> deaths+recovered only)
    ("2026-08-23", 5584, 2680),   # SitRep N.101  (CSV: '2680, ,1215' -> deaths+recovered only)
    ("2026-08-24", 5656, 2715),   # SitRep N.102  (= CSV)
    ("2026-08-25", 5713, 2744),   # SitRep N.103 summary/provincial tables (CSV carries 2755)
    ("2026-08-26", 5794, 2786),   # SitRep N.104  (= CSV; 2744 + 42 = 2786 confirms 2744)
    ("2026-08-27", 5863, 2824),   # SitRep N.105  (CSV: '2824, ,1318' -> deaths+recovered only)
    ("2026-08-28", 5945, 2862),   # SitRep N.106  (= CSV)
    ("2026-08-29", 6041, 2911),   # SitRep N.107  (CSV: '2911, ,1366' -> deaths+recovered only)
    ("2026-08-30", 6100, 2950),   # SitRep N.108  (CSV: '39, ,6100' -> 39 = deaths of the day)
]

ANCHOR = "2026-08-30"

# ---------------------------------------------------------------------------
# 2. Daily grid: linear interpolation of the cumulative case curve, then difference.
# ---------------------------------------------------------------------------
import datetime as dt


def d(s):
    return dt.date.fromisoformat(s)


dates = [d(x[0]) for x in SERIES]
cases = np.array([float(x[1]) for x in SERIES])
deaths = np.array([float(x[2]) for x in SERIES])

t0, tT = dates[0], d(ANCHOR)
ndays = (tT - t0).days + 1
grid = np.arange(ndays)
obs_t = np.array([(x - t0).days for x in dates], dtype=float)

cum_c = np.interp(grid, obs_t, cases)
cum_c = np.maximum.accumulate(cum_c)
inc_c = np.diff(np.concatenate([[0.0], cum_c]))
inc_c = np.clip(inc_c, 0.0, None)

C_T = float(cases[-1])
D_T = float(deaths[-1])
crude = D_T / C_T


def gamma_cdf(x, mean, sd):
    shape = (mean / sd) ** 2
    scale = sd ** 2 / mean
    from math import lgamma

    # regularised lower incomplete gamma P(shape, x/scale), series/CF expansion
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
        # continued fraction for Q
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


# The DRC series is dated by confirmation/report, not by symptom onset, so the relevant
# delay is confirmation->death, shorter than onset->death.  In-repo anchor: WHO (data to
# 2 Aug 2026) reports a median 8 days from symptom onset to death with almost half of deaths
# within the first week of illness (context_summary.json idx 141).  A 5-day central
# confirmation-to-death mean is the base case; 3-10 d is propagated.
DELAYS = [(3, 2.5), (4, 3.0), (5, 4.0), (6, 4.5), (8, 6.0), (10, 7.0)]

table = {}
for mean, sd in DELAYS:
    lag = (ndays - 1) - grid  # T - i
    F = gamma_cdf(lag.astype(float), mean, sd)
    u_T = float(np.sum(inc_c * F) / np.sum(inc_c))
    cfr_adj = D_T / (C_T * u_T)

    # de-harmonised variant: strip the 22 Jul batch integration (+369 cases, +203 deaths
    # above the local trend) from the *incidence* used to build u_T, to check that the
    # single batch day is not driving u_T.
    inc_dh = inc_c.copy()
    j = (d("2026-07-22") - t0).days
    if 0 <= j < len(inc_dh):
        neigh = np.median(inc_dh[max(0, j - 7): j])
        excess = max(0.0, inc_dh[j] - neigh)
        inc_dh[j] -= excess
        spread_days = np.arange(max(0, j - 21), j)
        if len(spread_days) and excess > 0:
            inc_dh[spread_days] += excess / len(spread_days)
    u_dh = float(np.sum(inc_dh * F) / np.sum(inc_dh))
    table[f"{mean}_{sd}"] = {
        "u_T": u_T,
        "cfr_adj": cfr_adj,
        "cfr_adj_deharm": D_T / (C_T * u_dh),
    }

central = table["5_4.0"]["cfr_adj"]
lo = min(v["cfr_adj"] for v in table.values())
hi = max(v["cfr_adj"] for v in table.values())

res = {
    "anchor_date": ANCHOR,
    "C_T": C_T,
    "D_T": D_T,
    "crude_cfr": crude,
    "table": table,
    "central_cfr_adj": central,
    "cfr_adj_lo": lo,
    "cfr_adj_hi": hi,
}
with open(OUT, "w") as f:
    json.dump(res, f, indent=1)

print(f"anchor {ANCHOR}  C_T={C_T:.0f}  D_T={D_T:.0f}  crude CFR={crude:.4f}")
for k, v in table.items():
    print(f"  delay {k:>8}  u_T={v['u_T']:.4f}  CFR_adj={v['cfr_adj']:.4f}  "
          f"(de-harmonised {v['cfr_adj_deharm']:.4f})")
print(f"central CFR_adj = {central:.4f}   range {lo:.4f}-{hi:.4f}")
# resolved-case upper bound (recoveries 1,366 at 29 Aug, CSV recovered column)
rec = 1366.0
print(f"resolved-case CFR = {D_T/(D_T+rec):.4f}   outcome-known share = {(D_T+rec)/C_T:.4f}")
