#!/usr/bin/env python3
"""
STAGE 3 of 4: writes the five CSVs from the shared draws.  Rounding, the monotone transforms
of 3.4 and the 2-dp coherence of 3.2 are the ONLY operations here - no forecast value is
typed in.

Run with:  /usr/bin/python3.13 reasoning/code/2026-10-13_all-forecast-full_write_csv.py
"""
import csv, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = json.load(open(os.path.join(ROOT, "reasoning", "code", "2026-10-13_all-forecast-full_draws.json")))

FD = D["frame"]["forecast_date"]
AD = D["frame"]["anchor_date"]
CWE = D["frame"]["current_week_ending"]
HZ = D["frame"]["horizons"]                 # [{h, date, days_from_anchor}, ...]
CTRY = D["frame"]["country"]
P = D["P"]

Q = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
     "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]


def path(sub):
    p = os.path.join(ROOT, "forecasts", "all", sub)
    os.makedirs(p, exist_ok=True)
    return os.path.join(p, "%s_full.csv" % FD)


def monotone(v):
    out = list(v)
    for i in range(1, len(out)):
        if out[i] < out[i - 1]:
            out[i] = out[i - 1]
    return out


# ==================================================================================
# 3.1 numbers
# ==================================================================================
hdr = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"
       + ",".join(Q)).split(",")
rows = []
prev_cum = {"cases": [D["frame"]["anchor_cases"]] * 19,
            "deaths": [D["frame"]["anchor_deaths"]] * 19}
num = {}
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for h in range(4):
            v = D["numbers"]["%s|%s|%d" % (metric, typ, h)]
            v = monotone([int(round(max(x, 0.0))) for x in v])
            num[(metric, typ, h)] = v
# enforce: +1 cumulative == anchor + +1 new at every quantile (exact on the paths already)
for metric, a in (("cases", D["frame"]["anchor_cases"]), ("deaths", D["frame"]["anchor_deaths"])):
    num[(metric, "cumulative", 0)] = [a + x for x in num[(metric, "new", 0)]]
    for h in range(1, 4):
        num[(metric, "cumulative", h)] = monotone(
            [max(c, p) for c, p in zip(num[(metric, "cumulative", h)],
                                       num[(metric, "cumulative", h - 1)])])
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for h in range(4):
            rows.append([FD, AD, HZ[h]["days_from_anchor"], CTRY, metric, typ,
                         HZ[h]["h"], HZ[h]["date"]] + num[(metric, typ, h)])
with open(path("numbers"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(hdr)
    w.writerows(rows)

# ==================================================================================
# 3.2 turning points
# ==================================================================================
hdr2 = ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
        "horizon_date,probability").split(",")
rows2 = []
EV = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
for metric in ("cases", "deaths"):
    for h in range(4):
        r = D["turning_points"][metric][str(h)]
        cont = round(r["continued_trend"], 2)
        parts = {k: round(r[k], 2) for k in ("plateau", "peak_decline", "reacceleration")}
        resid = round(1.0 - cont, 2) - round(sum(parts.values()), 2)
        if abs(resid) > 1e-9:                       # absorb 2-dp rounding in the largest part
            big = max(parts, key=lambda k: parts[k])
            parts[big] = round(parts[big] + resid, 2)
        anysub = round(1.0 - cont, 2)
        vals = {"continued_trend": cont, "any_substantial_change": anysub, **parts}
        for ev in EV:
            rows2.append([FD, AD, HZ[h]["days_from_anchor"], CTRY, metric, ev,
                          HZ[h]["h"], HZ[h]["date"], "%.2f" % vals[ev]])
with open(path("turning_points"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(hdr2)
    w.writerows(rows2)

# ==================================================================================
# 3.3 spillover
# ==================================================================================
hdr3 = ("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
        "event,horizon,horizon_date,probability").split(",")
rows3 = []
FLOOR = P["prob_floor"]
order = sorted(P["neighbours"]) + ["ANY_NEIGHBOUR"]
vals3 = {}
for nb in order:
    for ev in ("imported_case", "local_transmission"):
        seq = [max(D["spillover"][nb][str(h)][ev], FLOOR) for h in range(4)]
        seq = monotone(seq)
        vals3[(nb, ev)] = [round(x, 3) for x in seq]
# coherence on the WRITTEN 3-dp values: local <= imported, ANY bounds
for nb in order:
    imp, loc = vals3[(nb, "imported_case")], vals3[(nb, "local_transmission")]
    vals3[(nb, "local_transmission")] = [min(l, i) for l, i in zip(loc, imp)]
for ev in ("imported_case", "local_transmission"):
    for h in range(4):
        ps = [vals3[(nb, ev)][h] for nb in P["neighbours"]]
        a = vals3[("ANY_NEIGHBOUR", ev)][h]
        a = max(a, max(ps))
        a = min(a, round(min(1.0, sum(ps)), 3))
        vals3[("ANY_NEIGHBOUR", ev)][h] = round(a, 3)
    vals3[("ANY_NEIGHBOUR", ev)] = monotone(vals3[("ANY_NEIGHBOUR", ev)])
vals3[("ANY_NEIGHBOUR", "local_transmission")] = [
    min(l, i) for l, i in zip(vals3[("ANY_NEIGHBOUR", "local_transmission")],
                              vals3[("ANY_NEIGHBOUR", "imported_case")])]
for nb in order:
    for ev in ("imported_case", "local_transmission"):
        for h in range(4):
            rows3.append([FD, AD, HZ[h]["days_from_anchor"], CTRY, nb, ev,
                          HZ[h]["h"], HZ[h]["date"], "%.3f" % vals3[(nb, ev)][h]])
with open(path("spread"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(hdr3)
    w.writerows(rows3)

# ==================================================================================
# 3.4 underreporting - exact monotone transforms of the WRITTEN reporting_rate row
# ==================================================================================
hdr4 = ("forecast_date,anchor_date,country,metric,quantity," + ",".join(Q)).split(",")
rows4 = []
for metric in ("cases", "deaths"):
    rr = monotone([round(min(max(x, 1e-4), 1.0), 3) for x in D["underreporting"][metric]["reporting_rate"]])
    ur = [round(1.0 - rr[18 - i], 3) for i in range(19)]
    uf = [round(1.0 / rr[18 - i], 2) for i in range(19)]
    rows4.append([FD, AD, CTRY, metric, "reporting_rate"] + ["%.3f" % x for x in rr])
    rows4.append([FD, AD, CTRY, metric, "underreporting_rate"] + ["%.3f" % x for x in ur])
    rows4.append([FD, AD, CTRY, metric, "underreporting_factor"] + ["%.2f" % x for x in uf])
with open(path("underreporting"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(hdr4)
    w.writerows(rows4)

# ==================================================================================
# 3.5 late reporting
# ==================================================================================
hdr5 = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
        "horizon_week_ending," + ",".join(Q)).split(",")
rows5 = []
for metric in ("cases", "deaths"):
    L = D["late_reporting"][metric]
    unrep = monotone([round(min(max(x, 0.0), 1.0), 3) for x in L["unreported_this_week"]])
    rows5.append([FD, AD, CWE, CTRY, metric, "unreported_this_week", "0", CWE]
                 + ["%.3f" % x for x in unrep])
    still_prev = unrep
    for k in range(1, 5):
        lr = monotone([round(min(max(x, 0.0), 1.0), 3) for x in L["late_report_fraction_%d" % k]])
        rows5.append([FD, AD, CWE, CTRY, metric, "late_report_fraction", "+%d" % k,
                      HZ[k - 1]["date"]] + ["%.3f" % x for x in lr])
    for k in range(1, 5):
        su = monotone([round(min(max(x, 0.0), 1.0), 3) for x in L["still_unreported_fraction_%d" % k]])
        su = [min(a, b) for a, b in zip(su, still_prev)]       # non-increasing in k, <= unrep
        still_prev = su
        rows5.append([FD, AD, CWE, CTRY, metric, "still_unreported_fraction", "+%d" % k,
                      HZ[k - 1]["date"]] + ["%.3f" % x for x in su])
# order rows as unreported_this_week, late_report_fraction +1..+4, still_unreported +1..+4
with open(path("future_underreporting"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(hdr5)
    w.writerows(rows5)

for sub in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    p = path(sub)
    print("%-22s %3d rows  %s" % (sub, sum(1 for _ in open(p)) - 1, p))
