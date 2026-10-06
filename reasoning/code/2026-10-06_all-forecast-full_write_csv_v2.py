#!/usr/bin/env python3
"""
2026-10-06 combined forecast -- STAGE 3: write the five CSVs.

This file performs ROUNDING and COHERENCE ENFORCEMENT ONLY.  Every forecast
value comes from …_draws.json (stage 2).  No number is typed in here.
"""
import csv, json, math, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "reasoning", "code")
FR = json.load(open(os.path.join(CODE, "2026-10-06_all-forecast-full_frame.json")))
DR = json.load(open(os.path.join(CODE, "2026-10-06_all-forecast-full_draws.json")))

FD = FR["forecast_date"]; AD = FR["anchor_date"]
DFA = FR["days_from_anchor"]; HZ = FR["horizons"]
CWE = FR["current_week_ending"]
A_C, A_D = FR["anchor_cases"], FR["anchor_deaths"]
NEI = FR["neighbours"]
HKEY = ["+1", "+2", "+3", "+4"]
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
         "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

def outp(sub, name):
    d = os.path.join(ROOT, "forecasts", "all", sub)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, name)

def asc(v):
    """force non-decreasing across the 19 quantile columns"""
    out = list(v)
    for i in range(1, len(out)):
        if out[i] < out[i - 1]:
            out[i] = out[i - 1]
    return out

# ========================================================= 3.1 NUMBERS
hdr_n = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
         "horizon_date," + ",".join(QCOLS)).split(",")
rows_n = []
num = {}
for met in ("cases", "deaths"):
    anchor = A_C if met == "cases" else A_D
    new = [asc([max(0, int(round(x))) for x in DR["numbers"][met + "|new"][k]]) for k in range(4)]
    cum = [asc([max(anchor, int(round(x))) for x in DR["numbers"][met + "|cumulative"][k]])
           for k in range(4)]
    # +1 identity: cumulative = anchor + new at EVERY quantile (true pathwise)
    cum[0] = [anchor + v for v in new[0]]
    # cumulative non-decreasing across horizons at every quantile
    for k in range(1, 4):
        cum[k] = [max(cum[k][i], cum[k - 1][i]) for i in range(19)]
    num[met] = {"new": new, "cumulative": cum}
    for typ in ("new", "cumulative"):
        for k in range(4):
            rows_n.append([FD, AD, DFA[k], "DRC", met, typ, HKEY[k], HZ[k]]
                          + num[met][typ][k])
with open(outp("numbers", FD + "_full.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(hdr_n); w.writerows(rows_n)

# ========================================================= 3.2 TURNING POINTS
hdr_t = ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
         "horizon_date,probability").split(",")
rows_t = []
for met in ("cases", "deaths"):
    for k in range(4):
        p = DR["turning_points"][met][k]
        parts = {e: p[e] for e in ("continued_trend", "plateau", "peak_decline",
                                   "reacceleration")}
        r = {e: round(v, 2) for e, v in parts.items()}
        # make the four rounded parts sum to exactly 1.00
        diff = round(1.0 - sum(r.values()), 2)
        if abs(diff) >= 0.005:
            big = max(r, key=lambda e: parts[e])
            r[big] = round(r[big] + diff, 2)
        anysub = round(r["plateau"] + r["peak_decline"] + r["reacceleration"], 2)
        r["continued_trend"] = round(1.0 - anysub, 2)
        for ev, val in (("continued_trend", r["continued_trend"]),
                        ("any_substantial_change", anysub),
                        ("plateau", r["plateau"]),
                        ("peak_decline", r["peak_decline"]),
                        ("reacceleration", r["reacceleration"])):
            rows_t.append([FD, AD, DFA[k], "DRC", met, ev, HKEY[k], HZ[k],
                           "%.2f" % val])
with open(outp("turning_points", FD + "_full.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(hdr_t); w.writerows(rows_t)

# ========================================================= 3.3 SPILLOVER
hdr_s = ("forecast_date,anchor_date,days_from_anchor,source_countries,"
         "neighbour_country,event,horizon,horizon_date,probability").split(",")
FLOOR = FR["params"]["PROB_FLOOR"]
sp = {}
for c in NEI + ["ANY_NEIGHBOUR"]:
    imp = [max(FLOOR, DR["spillover"][c][k][0]) for k in range(4)]
    loc = [max(FLOOR, DR["spillover"][c][k][1]) for k in range(4)]
    for k in range(1, 4):                       # cumulative -> non-decreasing
        imp[k] = max(imp[k], imp[k - 1]); loc[k] = max(loc[k], loc[k - 1])
    loc = [min(loc[k], imp[k]) for k in range(4)]
    sp[c] = {"imported_case": [round(x, 3) for x in imp],
             "local_transmission": [round(x, 3) for x in loc]}
# ANY bounds on the ROUNDED values
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        mx = max(sp[c][ev][k] for c in NEI)
        sm = min(1.0, sum(sp[c][ev][k] for c in NEI))
        sp["ANY_NEIGHBOUR"][ev][k] = round(min(max(sp["ANY_NEIGHBOUR"][ev][k], mx), sm), 3)
    for k in range(1, 4):
        sp["ANY_NEIGHBOUR"][ev][k] = max(sp["ANY_NEIGHBOUR"][ev][k],
                                         sp["ANY_NEIGHBOUR"][ev][k - 1])
    for k in range(4):
        sp["ANY_NEIGHBOUR"]["local_transmission"][k] = min(
            sp["ANY_NEIGHBOUR"]["local_transmission"][k],
            sp["ANY_NEIGHBOUR"]["imported_case"][k])
rows_s = []
for c in NEI + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for k in range(4):
            rows_s.append([FD, AD, DFA[k], "DRC", c, ev, HKEY[k], HZ[k],
                           "%.3f" % sp[c][ev][k]])
with open(outp("spread", FD + "_full.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(hdr_s); w.writerows(rows_s)

# ========================================================= 3.4 UNDERREPORTING
hdr_u = ("forecast_date,anchor_date,country,metric,quantity," + ",".join(QCOLS)).split(",")
rows_u = []
for met in ("cases", "deaths"):
    rr = DR["underreporting"][met]["reporting_rate"]
    rr = asc([min(1.0, max(1e-6, x)) for x in rr])
    # Published coherence: the two derived quantities are computed from the
    # PUBLISHED (3-dp) reporting rate, so a reader can verify
    # underreporting_rate = 1 - reporting_rate and factor = 1 / reporting_rate
    # exactly on the numbers in the file, with the bounds swapped.
    rp = [round(x, 3) for x in rr]
    rate = ["%.3f" % x for x in rp]
    ur = ["%.3f" % (1.0 - rp[18 - i]) for i in range(19)]
    uf = ["%.2f" % (1.0 / rp[18 - i]) for i in range(19)]
    rows_u.append([FD, AD, "DRC", met, "reporting_rate"] + rate)
    rows_u.append([FD, AD, "DRC", met, "underreporting_rate"] + ur)
    rows_u.append([FD, AD, "DRC", met, "underreporting_factor"] + uf)
with open(outp("underreporting", FD + "_full.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(hdr_u); w.writerows(rows_u)

# ========================================================= 3.5 LATE REPORTING
hdr_f = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
         "horizon,horizon_week_ending," + ",".join(QCOLS)).split(",")
rows_f = []
for met in ("cases", "deaths"):
    L = DR["late"][met]
    u0 = asc([min(1.0, max(0.0, x)) for x in L["unreported_this_week"]])
    still = [asc([min(1.0, max(0.0, x)) for x in L["still_unreported_fraction"][k]])
             for k in range(4)]
    late = [asc([min(1.0, max(0.0, x)) for x in L["late_report_fraction"][k]])
            for k in range(4)]
    # still_unreported non-increasing in k and <= unreported_this_week at EVERY quantile
    for i in range(19):
        still[0][i] = min(still[0][i], u0[i])
        for k in range(1, 4):
            still[k][i] = min(still[k][i], still[k - 1][i])
    rows_f.append([FD, AD, CWE, "DRC", met, "unreported_this_week", "0", CWE]
                  + ["%.3f" % x for x in u0])
    for k in range(4):
        rows_f.append([FD, AD, CWE, "DRC", met, "late_report_fraction", HKEY[k], HZ[k]]
                      + ["%.3f" % x for x in late[k]])
    for k in range(4):
        rows_f.append([FD, AD, CWE, "DRC", met, "still_unreported_fraction", HKEY[k], HZ[k]]
                      + ["%.3f" % x for x in still[k]])
with open(outp("future_underreporting", FD + "_full.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(hdr_f); w.writerows(rows_f)

print("wrote", len(rows_n), len(rows_t), len(rows_s), len(rows_u), len(rows_f))
