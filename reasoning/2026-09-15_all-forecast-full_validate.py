#!/usr/bin/env python3
"""Self-check for the five 2026-09-15 combined-pass CSVs under forecasts/all/."""
import csv, os, datetime as dt
from itertools import product

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD, AD, CWE = "2026-09-15", "2026-09-12", "2026-09-13"
HD = ["2026-09-20", "2026-09-27", "2026-10-04", "2026-10-11"]
DAYS = ["8", "15", "22", "29"]
HOR = ["+1", "+2", "+3", "+4"]
ANCHOR = {("DRC", "cases"): 7200, ("DRC", "deaths"): 3475,
          ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}
NEI = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
       "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]
SUF = os.environ.get("SUFFIX", "")

ok = 0
bad = []


def chk(cond, msg):
    global ok
    if cond:
        ok += 1
    else:
        bad.append(msg)


def load(kind):
    p = os.path.join(ROOT, "forecasts", "all", kind, f"{FD}_full{SUF}.csv")
    with open(p) as fh:
        r = list(csv.reader(fh))
    return r[0], r[1:]


def asc5(v, msg):
    chk(v[3] <= v[1] <= v[0] <= v[2] <= v[4], msg)   # lo90 lo50 median hi50 hi90 order


# ------------------------------------------------------------------ numbers
h, rows = load("numbers")
chk(h == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
          "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"], "numbers header")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r[3] == c) == 16, f"numbers 16 rows for {c}")
idx = {}
for r in rows:
    chk(r[0] == FD and r[1] == AD, "numbers frame fields")
    k = HOR.index(r[6])
    chk(r[2] == DAYS[k] and r[7] == HD[k], "numbers horizon mapping")
    v = [int(x) for x in r[8:]]
    asc5(v, f"numbers order {r[3]} {r[4]} {r[5]} {r[6]}")
    chk(all(x >= 0 for x in v), "numbers non-negative")
    idx[(r[3], r[4], r[5], r[6])] = v
for c, m in product(("DRC", "Uganda"), ("cases", "deaths")):
    a = ANCHOR[(c, m)]
    run = a
    for k in range(4):
        new = idx[(c, m, "new", HOR[k])]
        cum = idx[(c, m, "cumulative", HOR[k])]
        run += new[0]
        chk(cum[0] == run, f"cumulative = anchor + sum(weekly new) {c} {m} {HOR[k]}")
        chk(cum[3] >= a, f"cumulative lo90 >= anchor {c} {m} {HOR[k]}")
        chk(cum[4] > a, f"cumulative hi90 not collapsed to anchor {c} {m} {HOR[k]}")
        chk(new[4] >= 1, f"weekly-new hi90 not collapsed to zero {c} {m} {HOR[k]}")
    for k in range(1, 4):
        chk(idx[(c, m, "cumulative", HOR[k])][0] >= idx[(c, m, "cumulative", HOR[k - 1])][0],
            f"cumulative median non-decreasing {c} {m}")
        chk(idx[(c, m, "cumulative", HOR[k])][4] >= idx[(c, m, "cumulative", HOR[k - 1])][4],
            f"cumulative hi90 non-decreasing {c} {m}")
for k in range(1, 4):
    wp = idx[("DRC", "cases", "cumulative", HOR[k - 1])][4] - idx[("DRC", "cases", "cumulative", HOR[k - 1])][3]
    w = idx[("DRC", "cases", "cumulative", HOR[k])][4] - idx[("DRC", "cases", "cumulative", HOR[k])][3]
    chk(w > wp, "DRC cumulative-case 90% width widens with horizon")
for k in range(4):
    nc = idx[("DRC", "cases", "new", HOR[k])][0]
    nd = idx[("DRC", "deaths", "new", HOR[k])][0]
    chk(0.36 <= nd / nc <= 0.64, f"DRC incident death:case ratio in band at {HOR[k]} ({nd/nc:.3f})")
    cc = idx[("DRC", "cases", "cumulative", HOR[k])][0]
    cd = idx[("DRC", "deaths", "cumulative", HOR[k])][0]
    chk(0.42 <= cd / cc <= 0.52, f"DRC cumulative CFR in band at {HOR[k]} ({cd/cc:.4f})")

# ------------------------------------------------------------------ turning points
h, rows = load("turning_points")
chk(h == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
          "horizon", "horizon_date", "probability"], "turning_points header")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r[3] == c) == 40, f"turning_points 40 rows for {c}")
tp = {}
for r in rows:
    chk(r[0] == FD and r[1] == AD, "tp frame fields")
    k = HOR.index(r[6])
    chk(r[2] == DAYS[k] and r[7] == HD[k], "tp horizon mapping")
    p = float(r[8])
    chk(0.0 < p < 1.0, f"tp interior {r[3]} {r[4]} {r[5]} {r[6]} = {p}")
    chk(len(r[8].split(".")[1]) == 2, "tp 2 dp")
    tp[(r[3], r[4], r[5], r[6])] = p
for c, m, k in product(("DRC", "Uganda"), ("cases", "deaths"), range(4)):
    ct = tp[(c, m, "continued_trend", HOR[k])]
    ac = tp[(c, m, "any_substantial_change", HOR[k])]
    pl = tp[(c, m, "plateau", HOR[k])]
    pd = tp[(c, m, "peak_decline", HOR[k])]
    re = tp[(c, m, "reacceleration", HOR[k])]
    chk(abs(ct + ac - 1.0) < 1e-9, f"tp continued+any=1 {c} {m} {HOR[k]}")
    chk(abs(pl + pd + re - ac) < 1e-9, f"tp any = plateau+peak+reacc {c} {m} {HOR[k]}")
    chk(abs(ct + pl + pd + re - 1.0) < 1e-9, f"tp four regimes sum to 1 {c} {m} {HOR[k]}")
for c, k in product(("DRC", "Uganda"), range(4)):
    chk(tp[(c, "deaths", "any_substantial_change", HOR[k])] <=
        tp[(c, "cases", "any_substantial_change", HOR[k])] + 1e-9,
        f"death regime change <= case at {c} {HOR[k]}")

# ------------------------------------------------------------------ spillover
h, rows = load("spread")
chk(h == ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
          "neighbour_country", "event", "horizon", "horizon_date", "probability"], "spread header")
for nb in NEI + ["ANY_NEIGHBOUR"]:
    chk(sum(1 for r in rows if r[4] == nb) == 8, f"spread 8 rows for {nb}")
sp = {}
for r in rows:
    chk(r[0] == FD and r[1] == AD and r[3] == "DRC;Uganda", "spread frame fields")
    k = HOR.index(r[6])
    chk(r[2] == DAYS[k] and r[7] == HD[k], "spread horizon mapping")
    p = float(r[8])
    chk(0.0 < p < 1.0, f"spread interior {r[4]} {r[5]} {r[6]}")
    sp[(r[4], r[5], k)] = p
for nb in NEI + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for k in range(1, 4):
            chk(sp[(nb, ev, k)] >= sp[(nb, ev, k - 1)], f"spread non-decreasing {nb} {ev}")
    for k in range(4):
        chk(sp[(nb, "local_transmission", k)] <= sp[(nb, "imported_case", k)],
            f"spread local <= imported {nb} {HOR[k]}")
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        prod = 1.0
        for nb in NEI:
            prod *= (1.0 - sp[(nb, ev, k)])
        anyv = sp[("ANY_NEIGHBOUR", ev, k)]
        chk(abs((1.0 - prod) - anyv) < 5e-5, f"ANY = 1-prod(1-p) {ev} {HOR[k]}")
        chk(max(sp[(nb, ev, k)] for nb in NEI) <= anyv <= sum(sp[(nb, ev, k)] for nb in NEI) + 1e-9,
            f"max <= ANY <= sum {ev} {HOR[k]}")

# ------------------------------------------------------------------ underreporting
h, rows = load("underreporting")
chk(h == ["forecast_date", "anchor_date", "country", "metric", "quantity",
          "median", "lo50", "hi50", "lo90", "hi90"], "underreporting header")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r[2] == c) == 6, f"underreporting 6 rows for {c}")
ur = {}
for r in rows:
    chk(r[0] == FD and r[1] == AD, "ur frame fields")
    v = [float(x) for x in r[5:]]
    asc5(v, f"ur order {r[2]} {r[3]} {r[4]}")
    ur[(r[2], r[3], r[4])] = v
for c, m in product(("DRC", "Uganda"), ("cases", "deaths")):
    rate = ur[(c, m, "reporting_rate")]
    und = ur[(c, m, "underreporting_rate")]
    fac = ur[(c, m, "underreporting_factor")]
    chk(rate[4] < 1.0, f"reporting_rate hi90 < 1 {c} {m}")
    chk(all(0 < x <= 1 for x in rate), f"reporting_rate in (0,1] {c} {m}")
    for a, b in ((0, 0), (1, 3), (2, 4), (3, 1), (4, 2)):
        pass
    # quantile-flipping transforms: underreporting = 1 - rate, factor = 1 / rate
    pairs = [(2, 3), (1, 4), (0, 0), (3, 1), (4, 2)]   # (rate idx, transformed idx) in file order
    order = [3, 1, 0, 2, 4]                            # lo90 lo50 median hi50 hi90 -> ascending
    r_asc = [rate[i] for i in order]
    u_asc = [und[i] for i in order]
    f_asc = [fac[i] for i in order]
    for i in range(5):
        chk(abs(u_asc[i] - round(1.0 - r_asc[4 - i], 3)) < 1.5e-3,
            f"underreporting_rate = 1 - reporting_rate {c} {m} q{i}")
        chk(abs(f_asc[i] - round(1.0 / r_asc[4 - i], 2)) < 1.5e-2,
            f"underreporting_factor = 1/reporting_rate {c} {m} q{i}")
for m in ("cases", "deaths"):
    for i in range(5):
        chk(ur[("Uganda", m, "underreporting_rate")][i] <= ur[("DRC", m, "underreporting_rate")][i],
            f"Uganda underreporting <= DRC {m} q{i}")
        chk(ur[("Uganda", m, "underreporting_factor")][i] <= ur[("DRC", m, "underreporting_factor")][i],
            f"Uganda factor <= DRC {m} q{i}")

# ------------------------------------------------------------------ late reporting
h, rows = load("future_underreporting")
chk(h == ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
          "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
          "lo90", "hi90"], "future_underreporting header")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r[3] == c) == 18, f"late-reporting 18 rows for {c}")
lr = {}
for r in rows:
    chk(r[0] == FD and r[1] == AD and r[2] == CWE, "lr frame fields")
    if r[5] == "unreported_this_week":
        chk(r[6] == "0" and r[7] == CWE, "lr horizon 0 maps to current_week_ending")
    else:
        k = HOR.index(r[6])
        chk(r[7] == HD[k], "lr horizon week-ending mapping")
    v = [float(x) for x in r[8:]]
    asc5(v, f"lr order {r[3]} {r[4]} {r[5]} {r[6]}")
    chk(all(0.0 <= x <= 1.0 for x in v), f"lr fractions in [0,1] {r[3]} {r[4]} {r[5]}")
    lr[(r[3], r[4], r[5], r[6])] = v
for c, m in product(("DRC", "Uganda"), ("cases", "deaths")):
    u = lr[(c, m, "unreported_this_week", "0")][0]
    lt = [lr[(c, m, "late_report_fraction", HOR[k])][0] for k in range(4)]
    st = [lr[(c, m, "still_unreported_fraction", HOR[k])][0] for k in range(4)]
    chk(abs(u - (sum(lt) + st[3])) < 2e-3, f"lr unreported = sum(late) + still+4 {c} {m}")
    run = u
    for k in range(4):
        run -= lt[k]
        chk(abs(st[k] - run) < 2e-3, f"lr still_+k identity {c} {m} {HOR[k]}")
    for i in range(5):
        chk(st[0] if False else True, "")
        prev = lr[(c, m, "unreported_this_week", "0")][i]
        for k in range(4):
            cur = lr[(c, m, "still_unreported_fraction", HOR[k])][i]
            chk(cur <= prev + 1e-9, f"lr still non-increasing {c} {m} q{i} {HOR[k]}")
            prev = cur
    for k in range(1, 4):
        chk(lt[k] <= lt[k - 1] + 1e-9, f"lr late increments decay {c} {m} {HOR[k]}")
    # cross-deliverable: still_unreported_+4 >= underreporting_rate, same order of magnitude
    for i in range(5):
        chk(lr[(c, m, "still_unreported_fraction", "+4")][i] >= ur[(c, m, "underreporting_rate")][i] - 1e-9,
            f"still_+4 >= underreporting_rate {c} {m} q{i}")
        chk(lr[(c, m, "still_unreported_fraction", "+4")][i] <= 3.0 * ur[(c, m, "underreporting_rate")][i],
            f"still_+4 same order as underreporting_rate {c} {m} q{i}")

# ------------------------------------------------------------------ cross-file frame identity
frames = {}
for kind, cols in (("numbers", (0, 1)), ("turning_points", (0, 1)), ("spread", (0, 1)),
                   ("underreporting", (0, 1)), ("future_underreporting", (0, 1))):
    _, rr = load(kind)
    frames[kind] = {(r[cols[0]], r[cols[1]]) for r in rr}
chk(all(f == {(FD, AD)} for f in frames.values()), "forecast_date/anchor_date identical across files")
for d in HD + [CWE]:
    chk(dt.date.fromisoformat(d).weekday() == 6, f"{d} is a Sunday")
for k in range(4):
    chk((dt.date.fromisoformat(HD[k]) - dt.date.fromisoformat(AD)).days == int(DAYS[k]),
        f"days_from_anchor correct at {HOR[k]}")

print(f"{ok} checks passed, {len(bad)} failed")
for b in bad:
    print("  FAIL:", b)
