#!/usr/bin/env python3
"""
2026-09-29 combined BDBV forecast for DRC - STAGE 3: write the five CSVs.

Reads reasoning/2026-09-29_all-forecast-full_{draws,frame}.json and writes
forecasts/all/{numbers,turning_points,spread,underreporting,future_underreporting}/2026-09-29_full.csv

Only rounding/coherence enforcement happens here; no forecast value is typed in.
"""
import csv, json, math, datetime as dt
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
DR = json.loads((ROOT / "reasoning/2026-09-29_all-forecast-full_draws.json").read_text())
FR = json.loads((ROOT / "reasoning/2026-09-29_all-forecast-full_frame.json").read_text())
F = FR["frame"]
FD, AD = F["forecast_date"], F["anchor_date"]
HZ, DFA = F["horizons"], F["days_from_anchor"]
CWE = F["current_week_ending"]
A_C, A_D = F["anchor_cases"], F["anchor_deaths"]
NB = F["neighbours"]
BANDS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
QS = DR["quantile_levels"]
assert QS == [.05, .10, .15, .20, .25, .30, .35, .40, .45, .50, .55, .60, .65, .70, .75, .80, .85, .90, .95]

def q(sorted_vals, qs=QS):
    n = len(sorted_vals); out = []
    for p in qs:
        pos = p * (n - 1); i = int(pos); f = pos - i
        out.append(sorted_vals[i] if i + 1 >= n else sorted_vals[i] * (1 - f) + sorted_vals[i + 1] * f)
    return out

def asc(v):
    """force non-decreasing (defends against ties/rounding)."""
    o = list(v)
    for i in range(1, len(o)):
        if o[i] < o[i - 1]: o[i] = o[i - 1]
    return o

def wcsv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(header); w.writerows(rows)
    print("wrote", path, len(rows), "rows")

# ================================================================= 3.1 NUMBERS
NUMH = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
        "horizon", "horizon_date"] + BANDS
rows = []
QN = {}
for metric, nk, ck, anc in (("cases", "newc", "cumc", A_C), ("deaths", "newd", "cumd", A_D)):
    for typ, key in (("new", nk), ("cumulative", ck)):
        QN[(metric, typ)] = []
        for k in range(4):
            v = asc([int(round(x)) for x in DR[key][k]])   # already the 19 required quantiles
            v = [max(0, x) for x in v]
            if typ == "cumulative":
                v = [max(x, anc) for x in v]
            QN[(metric, typ)].append(v)
# +1 cumulative must equal anchor + +1 new at every quantile (true pathwise; enforce on the ints)
for metric, anc in (("cases", A_C), ("deaths", A_D)):
    QN[(metric, "cumulative")][0] = [anc + x for x in QN[(metric, "new")][0]]
    # cumulative non-decreasing across horizons at each quantile
    for k in range(1, 4):
        QN[(metric, "cumulative")][k] = [max(a, b) for a, b in
                                         zip(QN[(metric, "cumulative")][k], QN[(metric, "cumulative")][k - 1])]
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for k in range(4):
            rows.append([FD, AD, DFA[k], "DRC", metric, typ, "+%d" % (k + 1), HZ[k]] + QN[(metric, typ)][k])
wcsv(ROOT / "forecasts/all/numbers/2026-09-29_full.csv", NUMH, rows)

# ================================================================= 3.2 TURNING POINTS
TPH = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
       "horizon", "horizon_date", "probability"]
rows = []
TP = {}
for metric, key in (("cases", "reg_cases"), ("deaths", "reg_deaths")):
    TP[metric] = []
    for k in range(4):
        peak, cont, plat, reac = DR[key][k]
        # round the three "change" regimes to 2 dp, derive the other two exactly
        r = {"peak_decline": round(peak, 2), "plateau": round(plat, 2), "reacceleration": round(reac, 2)}
        for kk in r:                       # keep every regime strictly interior
            r[kk] = min(max(r[kk], 0.01), 0.97)
        anyc = round(sum(r.values()), 2)
        if anyc >= 0.99:                   # leave continued_trend >= 0.01
            sc = 0.98 / anyc
            r = {kk: round(vv * sc, 2) for kk, vv in r.items()}
            anyc = round(sum(r.values()), 2)
        r["any_substantial_change"] = anyc
        r["continued_trend"] = round(1 - anyc, 2)
        TP[metric].append(r)
        for ev in ("continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"):
            rows.append([FD, AD, DFA[k], "DRC", metric, ev, "+%d" % (k + 1), HZ[k], "%.2f" % r[ev]])
wcsv(ROOT / "forecasts/all/turning_points/2026-09-29_full.csv", TPH, rows)

# ================================================================= 3.3 SPILLOVER
SPH = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries", "neighbour_country",
       "event", "horizon", "horizon_date", "probability"]
FLOOR = 0.001
SP = {}
for c in NB:
    imp = asc([max(FLOOR, round(x, 3)) for x in DR["spill_imp"][c]])
    loc = asc([max(FLOOR, round(x, 3)) for x in DR["spill_loc"][c]])
    loc = [min(a, b) for a, b in zip(loc, imp)]
    SP[c] = (imp, loc)
anyi = asc([round(x, 3) for x in DR["spill_any_imp"]])
anyl = asc([round(x, 3) for x in DR["spill_any_loc"]])
for k in range(4):                     # enforce max_i p_i <= ANY <= min(1, sum_i p_i)
    mx = max(SP[c][0][k] for c in NB); sm = min(1.0, sum(SP[c][0][k] for c in NB))
    anyi[k] = min(max(anyi[k], mx), sm)
    mx = max(SP[c][1][k] for c in NB); sm = min(1.0, sum(SP[c][1][k] for c in NB))
    anyl[k] = min(max(anyl[k], mx), sm)
anyi, anyl = asc(anyi), asc(anyl)
anyl = [min(a, b) for a, b in zip(anyl, anyi)]
rows = []
for c in NB + ["ANY_NEIGHBOUR"]:
    imp, loc = (anyi, anyl) if c == "ANY_NEIGHBOUR" else SP[c]
    for ev, vals in (("imported_case", imp), ("local_transmission", loc)):
        for k in range(4):
            rows.append([FD, AD, DFA[k], "DRC", c, ev, "+%d" % (k + 1), HZ[k], "%.3f" % vals[k]])
wcsv(ROOT / "forecasts/all/spread/2026-09-29_full.csv", SPH, rows)

# ================================================================= 3.4 UNDERREPORTING
URH = ["forecast_date", "anchor_date", "country", "metric", "quantity"] + BANDS
rows = []
UR = {}
for metric, key in (("cases", "rC"), ("deaths", "rD")):
    rr = asc([min(max(x, 0.001), 0.999) for x in DR[key]])
    ur = [1 - x for x in reversed(rr)]                  # bounds swap sides
    uf = [1 / x for x in reversed(rr)]
    UR[metric] = (rr, ur, uf)
    rows.append([FD, AD, "DRC", metric, "reporting_rate"] + ["%.3f" % x for x in rr])
    rows.append([FD, AD, "DRC", metric, "underreporting_rate"] + ["%.3f" % x for x in ur])
    rows.append([FD, AD, "DRC", metric, "underreporting_factor"] + ["%.2f" % x for x in uf])
wcsv(ROOT / "forecasts/all/underreporting/2026-09-29_full.csv", URH, rows)

# ================================================================= 3.5 LATE REPORTING
LRH = ["forecast_date", "anchor_date", "current_week_ending", "country", "metric", "quantity",
       "horizon", "horizon_week_ending"] + BANDS
rows = []
LR = {}
for metric in ("cases", "deaths"):
    d = DR["late"][metric]
    unrep = asc([min(max(x, 0.0), 1.0) for x in d["unreported"]])
    late = [asc([min(max(x, 0.0), 1.0) for x in d["late"][k]]) for k in range(4)]
    still = [asc([min(max(x, 0.0), 1.0) for x in d["still"][k]]) for k in range(4)]
    for k in range(4):                    # still non-increasing in k, and <= unreported_this_week
        still[k] = [min(a, b) for a, b in zip(still[k], unrep)]
        if k: still[k] = [min(a, b) for a, b in zip(still[k], still[k - 1])]
    LR[metric] = (unrep, late, still)
    rows.append([FD, AD, CWE, "DRC", metric, "unreported_this_week", "0", CWE] + ["%.3f" % x for x in unrep])
    for k in range(4):
        rows.append([FD, AD, CWE, "DRC", metric, "late_report_fraction", "+%d" % (k + 1), HZ[k]]
                    + ["%.3f" % x for x in late[k]])
    for k in range(4):
        rows.append([FD, AD, CWE, "DRC", metric, "still_unreported_fraction", "+%d" % (k + 1), HZ[k]]
                    + ["%.3f" % x for x in still[k]])
wcsv(ROOT / "forecasts/all/future_underreporting/2026-09-29_full.csv", LRH, rows)

# ================================================================= console digest
print("\n--- medians ---")
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        print(" %-6s %-10s" % (metric, typ), [QN[(metric, typ)][k][9] for k in range(4)])
print(" regimes cases ", [{k: v for k, v in r.items()} for r in TP["cases"]])
print(" regimes deaths", [{k: v for k, v in r.items()} for r in TP["deaths"]])
print(" ANY imported", anyi, " ANY local", anyl)
print(" rC med %.3f  rD med %.3f" % (UR["cases"][0][9], UR["deaths"][0][9]))
print(" late cases  unrep %.3f late %s still %s" % (LR["cases"][0][9], [round(LR["cases"][1][k][9],3) for k in range(4)], [round(LR["cases"][2][k][9],3) for k in range(4)]))
print(" late deaths unrep %.3f late %s still %s" % (LR["deaths"][0][9], [round(LR["deaths"][1][k][9],3) for k in range(4)], [round(LR["deaths"][2][k][9],3) for k in range(4)]))
