#!/usr/bin/env python3
"""
2026 BDBV outbreak - combined five-deliverable forecast, forecast_date 2026-09-08.
STAGE 4: automated self-check of the five CSVs under forecasts/all/.
Every assertion is counted; the script prints PASS/FAIL and the total number of checks.
"""
import csv, itertools, json, math, os
from datetime import date

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FD = "2026-09-08"
AD = "2026-09-05"
CWE = "2026-09-06"
HD = ["2026-09-13", "2026-09-20", "2026-09-27", "2026-10-04"]
DAYS = [8, 15, 22, 29]
ANCHOR = {("DRC", "cases"): 6604, ("DRC", "deaths"): 3175,
          ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}
NEIGH = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
         "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

N = 0
FAIL = []


def ck(cond, msg):
    global N
    N += 1
    if not cond:
        FAIL.append(msg)


def load(sub):
    p = os.path.join(ROOT, "forecasts/all/%s/%s_full.csv" % (sub, FD))
    with open(p) as fh:
        rd = csv.reader(fh)
        hdr = next(rd)
        rows = [r for r in rd if r]
    return p, hdr, rows


def band(r, i):
    """median, lo50, hi50, lo90, hi90 -> ordered list lo90,lo50,med,hi50,hi90"""
    m, l5, h5, l9, h9 = (float(x) for x in r[i:i + 5])
    return l9, l5, m, h5, h9


# ------------------------------------------------------------------- 3.1 numbers
p, hdr, rows = load("numbers")
ck(hdr == "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
          "horizon_date,median,lo50,hi50,lo90,hi90".split(","), "numbers header")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[3] == c) == 16, "numbers 16 rows for %s" % c)
ck(len(rows) == 32, "numbers 32 rows total")
num = {}
for r in rows:
    ck(r[0] == FD and r[1] == AD, "numbers shared frame %s" % r[:2])
    h = int(r[6][1:])
    ck(int(r[2]) == DAYS[h - 1], "numbers days_from_anchor %s" % r)
    ck(r[7] == HD[h - 1], "numbers horizon_date %s" % r)
    v = band(r, 8)
    ck(all(a <= b for a, b in zip(v, v[1:])), "numbers interval order %s" % r)
    ck(all(float(x) == int(float(x)) and float(x) >= 0 for x in r[8:]),
       "numbers non-negative integers %s" % r)
    num[(r[3], r[4], r[5], h)] = v
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        a = ANCHOR[(c, m)]
        run = a
        prevw = None
        for h in range(1, 5):
            nw = num[(c, m, "new", h)]
            cu = num[(c, m, "cumulative", h)]
            run += nw[2]
            ck(cu[2] == run, "numbers cumulative = anchor + sum(new) %s %s +%d "
                             "(%s vs %s)" % (c, m, h, cu[2], run))
            ck(cu[0] >= a, "numbers cumulative lo90 >= anchor %s %s +%d" % (c, m, h))
            wdt = cu[4] - cu[0]
            if prevw is not None:
                ck(wdt >= prevw, "numbers 90%% width widens %s %s +%d" % (c, m, h))
            prevw = wdt
            ck(cu[4] > a, "numbers cumulative hi90 not collapsed to anchor %s %s +%d"
               % (c, m, h))
            ck(nw[4] >= 1, "numbers weekly-new hi90 not collapsed to 0 %s %s +%d"
               % (c, m, h))
# CFR coherence (DRC): incident and cumulative CFR inside the plausible BDBV band
for h in range(1, 5):
    cn = num[("DRC", "cases", "new", h)][2]
    dn = num[("DRC", "deaths", "new", h)][2]
    cc = num[("DRC", "cases", "cumulative", h)][2]
    dc = num[("DRC", "deaths", "cumulative", h)][2]
    ck(0.35 <= dn / cn <= 0.63, "numbers incident CFR in band +%d (%.3f)" % (h, dn / cn))
    ck(0.42 <= dc / cc <= 0.52, "numbers cumulative CFR in band +%d (%.4f)" % (h, dc / cc))
print("numbers                : %s" % p)

# ------------------------------------------------------------ 3.2 turning points
p, hdr, rows = load("turning_points")
ck(hdr == "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
          "horizon_date,probability".split(","), "turning_points header")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[3] == c) == 40, "turning_points 40 rows for %s" % c)
ck(len(rows) == 80, "turning_points 80 rows total")
tp = {}
for r in rows:
    ck(r[0] == FD and r[1] == AD, "tp shared frame")
    h = int(r[6][1:])
    ck(int(r[2]) == DAYS[h - 1], "tp days_from_anchor %s" % r)
    ck(r[7] == HD[h - 1], "tp horizon_date %s" % r)
    pv = float(r[8])
    ck(0.0 < pv < 1.0, "tp probability interior %s" % r)
    tp[(r[3], r[4], r[5], h)] = pv
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for h in range(1, 5):
            ct = tp[(c, m, "continued_trend", h)]
            an = tp[(c, m, "any_substantial_change", h)]
            pl = tp[(c, m, "plateau", h)]
            pd_ = tp[(c, m, "peak_decline", h)]
            re_ = tp[(c, m, "reacceleration", h)]
            ck(abs(ct + an - 1.0) < 1e-9, "tp ct + any = 1 %s %s +%d" % (c, m, h))
            ck(abs(pl + pd_ + re_ - an) < 1e-9, "tp any = pl+pd+re %s %s +%d" % (c, m, h))
            ck(abs(ct + pl + pd_ + re_ - 1.0) < 1e-9, "tp regimes sum to 1 %s %s +%d"
               % (c, m, h))
    for h in range(1, 5):
        ck(tp[(c, "deaths", "any_substantial_change", h)]
           <= tp[(c, "cases", "any_substantial_change", h)] + 1e-9,
           "tp death change <= case change %s +%d" % (c, h))
print("turning points         : %s" % p)

# ---------------------------------------------------------------- 3.3 spillover
p, hdr, rows = load("spread")
ck(hdr == "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
          "event,horizon,horizon_date,probability".split(","), "spread header")
for n in NEIGH:
    ck(sum(1 for r in rows if r[4] == n) == 8, "spread 8 rows for %s" % n)
ck(sum(1 for r in rows if r[4] == "ANY_NEIGHBOUR") == 8, "spread 8 ANY_NEIGHBOUR rows")
ck(len(rows) == 80, "spread 80 rows total")
sp = {}
for r in rows:
    ck(r[0] == FD and r[1] == AD, "spread shared frame")
    ck(r[3] == "DRC;Uganda", "spread source_countries")
    h = int(r[6][1:])
    ck(int(r[2]) == DAYS[h - 1], "spread days_from_anchor %s" % r)
    ck(r[7] == HD[h - 1], "spread horizon_date %s" % r)
    pv = float(r[8])
    ck(0.0 < pv < 1.0, "spread probability interior %s" % r)
    sp[(r[4], r[5], h)] = pv
for n in NEIGH + ["ANY_NEIGHBOUR"]:
    for e in ("imported_case", "local_transmission"):
        for h in range(2, 5):
            ck(sp[(n, e, h)] >= sp[(n, e, h - 1)] - 1e-12,
               "spread non-decreasing %s %s +%d" % (n, e, h))
    for h in range(1, 5):
        ck(sp[(n, "local_transmission", h)] <= sp[(n, "imported_case", h)] + 1e-12,
           "spread local <= imported %s +%d" % (n, h))
for e in ("imported_case", "local_transmission"):
    for h in range(1, 5):
        vals = [sp[(n, e, h)] for n in NEIGH]
        anyv = sp[("ANY_NEIGHBOUR", e, h)]
        ck(max(vals) <= anyv + 1e-12, "spread max <= ANY %s +%d" % (e, h))
        ck(anyv <= sum(vals) + 1e-12, "spread ANY <= sum %s +%d" % (e, h))
        prod = 1.0
        for v in vals:
            prod *= (1 - v)
        ck(abs(anyv - (1 - prod)) < 1.1e-4,
           "spread ANY = 1-prod(1-p) %s +%d (%.5f vs %.5f)" % (e, h, anyv, 1 - prod))
print("spillover              : %s" % p)

# ----------------------------------------------------------- 3.4 underreporting
p, hdr, rows = load("underreporting")
ck(hdr == "forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,"
          "lo90,hi90".split(","), "underreporting header")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[2] == c) == 6, "underreporting 6 rows for %s" % c)
ck(len(rows) == 12, "underreporting 12 rows total")
ur = {}
for r in rows:
    ck(r[0] == FD and r[1] == AD, "ur shared frame")
    v = band(r, 5)
    ck(all(a <= b for a, b in zip(v, v[1:])), "ur interval order %s" % r)
    ur[(r[2], r[3], r[4])] = v
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        rr = ur[(c, m, "reporting_rate")]
        uu = ur[(c, m, "underreporting_rate")]
        ff = ur[(c, m, "underreporting_factor")]
        ck(0 < rr[0] and rr[4] < 1.0, "ur reporting_rate in (0,1) %s %s" % (c, m))
        for i in range(5):
            ck(abs(uu[i] - (1 - rr[4 - i])) <= 0.0015,
               "ur underreporting_rate = 1 - reporting_rate %s %s q%d" % (c, m, i))
            ck(abs(ff[i] - 1.0 / rr[4 - i]) <= 0.02,
               "ur factor = 1/reporting_rate %s %s q%d" % (c, m, i))
for m in ("cases", "deaths"):
    d = ur[("DRC", m, "underreporting_rate")]
    u = ur[("Uganda", m, "underreporting_rate")]
    for i in range(5):
        ck(u[i] <= d[i] + 1e-9, "ur Uganda <= DRC underreporting %s q%d" % (m, i))
print("underreporting         : %s" % p)

# ---------------------------------------------------------- 3.5 late reporting
p, hdr, rows = load("future_underreporting")
ck(hdr == "forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
          "horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90".split(","),
   "future_underreporting header")
for c in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[3] == c) == 18, "future_ur 18 rows for %s" % c)
ck(len(rows) == 36, "future_ur 36 rows total")
fu = {}
for r in rows:
    ck(r[0] == FD and r[1] == AD and r[2] == CWE, "fu shared frame %s" % r[:3])
    if r[5] == "unreported_this_week":
        ck(r[6] == "0" and r[7] == CWE, "fu horizon 0 week ending %s" % r)
        h = 0
    else:
        h = int(r[6][1:])
        ck(r[7] == HD[h - 1], "fu horizon_week_ending %s" % r)
    v = band(r, 8)
    ck(all(a <= b for a, b in zip(v, v[1:])), "fu interval order %s" % r)
    ck(all(0.0 <= x <= 1.0 for x in v), "fu fractions in [0,1] %s" % r)
    fu[(r[3], r[4], r[5], h)] = v
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        # the two coherence identities, exact on the medians (q index 2)
        un = fu[(c, m, "unreported_this_week", 0)][2]
        cum = 0.0
        for h in range(1, 5):
            cum += fu[(c, m, "late_report_fraction", h)][2]
            st = fu[(c, m, "still_unreported_fraction", h)][2]
            ck(abs(st - (un - cum)) <= 0.0011,
               "fu still = unrep - cumsum(late) %s %s +%d (%.4f vs %.4f)"
               % (c, m, h, st, un - cum))
        ck(abs(un - (cum + fu[(c, m, "still_unreported_fraction", 4)][2])) <= 0.0011,
           "fu unrep = sum(late) + still_+4 %s %s" % (c, m))
        # relations that are well posed at every quantile
        for q in range(5):
            ck(fu[(c, m, "still_unreported_fraction", 1)][q]
               <= fu[(c, m, "unreported_this_week", 0)][q] + 1e-9,
               "fu still_+1 <= unrep %s %s q%d" % (c, m, q))
            for h in range(2, 5):
                ck(fu[(c, m, "still_unreported_fraction", h)][q]
                   <= fu[(c, m, "still_unreported_fraction", h - 1)][q] + 1e-9,
                   "fu still non-increasing %s %s +%d q%d" % (c, m, h, q))
            for h in range(1, 5):
                ck(fu[(c, m, "late_report_fraction", h)][q] >= 0,
                   "fu late >= 0 %s %s +%d q%d" % (c, m, h, q))
            for h in range(2, 5):
                ck(fu[(c, m, "late_report_fraction", h)][q]
                   <= fu[(c, m, "late_report_fraction", h - 1)][q] + 1e-9,
                   "fu late increments decay %s %s +%d q%d" % (c, m, h, q))
# late reporting <-> underreporting
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        s4 = fu[(c, m, "still_unreported_fraction", 4)]
        u = ur[(c, m, "underreporting_rate")]
        for q in range(5):
            ck(s4[q] >= u[q] - 1e-9,
               "coherence still_+4 >= underreporting_rate %s %s q%d (%.3f vs %.3f)"
               % (c, m, q, s4[q], u[q]))
        ck(s4[2] / max(u[2], 1e-9) < 3.0,
           "coherence still_+4 same order as underreporting_rate %s %s" % (c, m))
print("late reporting         : %s" % p)

# ------------------------------------------------ cross-deliverable (Step 4) checks
# numbers <-> turning points: the DRC median path grows mildly, so continued_trend +
# reacceleration must dominate, and reacceleration must not be far below peak_decline.
cn = [num[("DRC", "cases", "new", h)][2] / (DAYS[h - 1] - (DAYS[h - 2] if h > 1 else 0))
      for h in range(1, 5)]
ck(cn[-1] >= cn[0] * 0.95, "coherence DRC daily-new median path not falling")
for h in range(1, 5):
    ck(tp[("DRC", "cases", "continued_trend", h)]
       + tp[("DRC", "cases", "reacceleration", h)] >= 0.45,
       "coherence growing median -> ct+reaccel >= 0.45 at +%d" % h)
    ck(tp[("DRC", "cases", "reacceleration", h)]
       >= tp[("DRC", "cases", "peak_decline", h)] - 0.02,
       "coherence growing median -> reaccel >= peak_decline - 0.02 at +%d" % h)
    ck(tp[("DRC", "cases", "plateau", h)] >= 0.05,
       "coherence flattening median -> meaningful plateau at +%d" % h)
# numbers <-> underreporting: reported CFR = true CFR * r_D / r_C
rrc = ur[("DRC", "cases", "reporting_rate")][2]
rrd = ur[("DRC", "deaths", "reporting_rate")][2]
rep_cfr = 3175 / 6604
ck(0.18 <= rep_cfr * rrc / rrd <= 0.62,
   "coherence implied true CFR plausible (%.3f)" % (rep_cfr * rrc / rrd))
ck(rrd > rrc, "coherence deaths better ascertained than cases (DRC)")
# spillover <-> numbers: a rising national path must not give a falling ANY hazard
ck(sp[("ANY_NEIGHBOUR", "imported_case", 4)] > sp[("ANY_NEIGHBOUR", "imported_case", 1)],
   "coherence ANY importation rises with horizon")

print("\n%d checks, %d failures" % (N, len(FAIL)))
for f in FAIL:
    print("  FAIL:", f)
print("ALL PASS" if not FAIL else "FAILURES PRESENT")
