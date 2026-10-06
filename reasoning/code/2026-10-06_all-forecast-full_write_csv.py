#!/usr/bin/env python3
"""
2026-10-06 combined five-deliverable forecast -- STEP 3/3: write the five CSVs.

Reads  reasoning/code/2026-10-06_all-forecast-full_draws.json (written by _model.py)
Writes forecasts/all/{numbers,turning_points,spread,underreporting,
                      future_underreporting}/2026-10-06_full.csv

This script only rounds and enforces the stated coherence constraints.
No forecast value is typed in here.
"""
import json, math, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "reasoning", "code")
D = json.load(open(os.path.join(CODE, "2026-10-06_all-forecast-full_draws.json")))
F = D["frame"]
FD = F["forecast_date"]
AD = F["anchor_date"]
HOR = F["horizons"]
DFA = F["days_from_anchor"]
CWE = F["current_week_ending"]
QN = D["qnames"]
HLAB = ["+1", "+2", "+3", "+4"]

OUTDIR = os.path.join(ROOT, "forecasts", "all")
PATHS = {}


def w(sub, header, rows):
    d = os.path.join(OUTDIR, sub)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "2026-10-06_full.csv")
    with open(p, "w", newline="") as fh:
        fh.write(header + "\n")
        for r in rows:
            fh.write(",".join(str(x) for x in r) + "\n")
    PATHS[sub] = p
    return p


def asc(v):
    """enforce ascending order of the 19 quantiles (numerical safety only)"""
    out = list(v)
    for i in range(1, len(out)):
        if out[i] < out[i - 1]:
            out[i] = out[i - 1]
    return out


# ------------------------------------------------------------------ 3.1 numbers
H1 = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
      "horizon_date," + ",".join(QN))
rows = []
for metric in ("cases", "deaths"):
    for typ in ("new", "cumulative"):
        for k in range(4):
            q = asc([int(x) for x in D["numbers"][metric][typ][k]])
            q = [max(0, x) for x in q]
            rows.append([FD, AD, DFA[k], "DRC", metric, typ, HLAB[k], HOR[k]] + q)
w("numbers", H1, rows)

# ----------------------------------------------------------- 3.2 turning points
H2 = ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
      "horizon_date,probability")
rows = []
for metric in ("cases", "deaths"):
    for k in range(4):
        p = D["turning_points"][metric][k]["p"]
        ct = round(p["continued_trend"], 2)
        pl = round(p["plateau"], 2)
        pd_ = round(p["peak_decline"], 2)
        re = round(p["reacceleration"], 2)
        # make the two identities hold exactly at 2 dp: fix continued_trend,
        # then absorb any rounding residue in the largest of the other three
        tri = [["plateau", pl], ["peak_decline", pd_], ["reacceleration", re]]
        resid = round(1.0 - ct - (pl + pd_ + re), 2)
        if abs(resid) >= 0.005:
            tri.sort(key=lambda x: -x[1])
            tri[0][1] = round(tri[0][1] + resid, 2)
        dd = dict(tri)
        anyc = round(dd["plateau"] + dd["peak_decline"] + dd["reacceleration"], 2)
        assert abs(ct + anyc - 1.0) < 1e-9, (ct, anyc)
        for ev, val in (("continued_trend", ct), ("any_substantial_change", anyc),
                        ("plateau", dd["plateau"]), ("peak_decline", dd["peak_decline"]),
                        ("reacceleration", dd["reacceleration"])):
            rows.append([FD, AD, DFA[k], "DRC", metric, ev, HLAB[k], HOR[k],
                         "%.2f" % val])
w("turning_points", H2, rows)

# ---------------------------------------------------------------- 3.3 spillover
H3 = ("forecast_date,anchor_date,days_from_anchor,source_countries,"
      "neighbour_country,event,horizon,horizon_date,probability")
NEI = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
       "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia", "ANY_NEIGHBOUR"]
rows = []
for n in NEI:
    for ev in ("imported_case", "local_transmission"):
        v = D["spillover"][n][ev]
        for k in range(4):
            rows.append([FD, AD, DFA[k], "DRC", n, ev, HLAB[k], HOR[k], "%.3f" % v[k]])
w("spread", H3, rows)

# ----------------------------------------------------------- 3.4 underreporting
H4 = ("forecast_date,anchor_date,country,metric,quantity," + ",".join(QN))
rows = []
for metric in ("cases", "deaths"):
    rr = asc(D["underreporting"][metric]["reporting_rate"])
    ur = asc(D["underreporting"][metric]["underreporting_rate"])
    uf = asc(D["underreporting"][metric]["underreporting_factor"])
    # exact monotone transforms of the SAME rounded reporting_rate, bounds swapped
    rr3 = [round(x, 3) for x in rr]
    ur3 = [round(1.0 - rr3[18 - i], 3) for i in range(19)]
    uf2 = [round(1.0 / rr3[18 - i], 2) for i in range(19)]
    rows.append([FD, AD, "DRC", metric, "reporting_rate"] + ["%.3f" % x for x in rr3])
    rows.append([FD, AD, "DRC", metric, "underreporting_rate"] + ["%.3f" % x for x in ur3])
    rows.append([FD, AD, "DRC", metric, "underreporting_factor"] + ["%.2f" % x for x in uf2])
w("underreporting", H4, rows)

# ------------------------------------------------------------ 3.5 late reporting
H5 = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
      "horizon,horizon_week_ending," + ",".join(QN))
rows = []
for metric in ("cases", "deaths"):
    L = D["late_reporting"][metric]
    u0 = [round(min(max(x, 0.0), 1.0), 3) for x in asc(L["unreported_this_week"])]
    rows.append([FD, AD, CWE, "DRC", metric, "unreported_this_week", 0, CWE]
                + ["%.3f" % x for x in u0])
    for k in range(4):
        v = [round(min(max(x, 0.0), 1.0), 3) for x in asc(L["late_report_fraction"][k])]
        rows.append([FD, AD, CWE, "DRC", metric, "late_report_fraction", HLAB[k], HOR[k]]
                    + ["%.3f" % x for x in v])
    prev = u0
    for k in range(4):
        v = [round(min(max(x, 0.0), 1.0), 3) for x in asc(L["still_unreported_fraction"][k])]
        v = [min(v[i], prev[i]) for i in range(19)]
        rows.append([FD, AD, CWE, "DRC", metric, "still_unreported_fraction", HLAB[k], HOR[k]]
                    + ["%.3f" % x for x in v])
        prev = v
w("future_underreporting", H5, rows)

for k, v in PATHS.items():
    print("wrote", v)
