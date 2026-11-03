#!/usr/bin/env python3
"""2026-11-03 combined forecast -- writes the five deliverable CSVs from the
model outputs.  No forecast value is typed here: every number comes from the
JSON produced by the fit / calibration / model / underreporting / spread
scripts.  Column order and row order mirror the 2026-10-27 round exactly."""
import csv, json, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
C    = f"{ROOT}/reasoning/code"
draws = json.load(open(f"{C}/2026-11-03_all-forecast-full_draws.json"))
und   = json.load(open(f"{C}/2026-11-03_all-forecast-full_underreporting.json"))
spr   = json.load(open(f"{C}/2026-11-03_all-forecast-full_spread.json"))

F   = draws["frame"]
FD  = F["forecast_date"]; AD = F["anchor_date"]
HD  = F["horizon_dates"]; DFA = F["days_from_anchor"]
CWE = F["current_week_ending"]
AC, ADth = F["anchor_cases"], F["anchor_deaths"]
HOR = ["+1", "+2", "+3", "+4"]
QN  = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
       "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
PROB_FLOOR = 0.001          # never assert impossibility

# frame assertions against the pipeline runtime contract
assert FD == "2026-11-03" and AD == "2026-10-31" and CWE == "2026-11-01"
assert HD == ["2026-11-08", "2026-11-15", "2026-11-22", "2026-11-29"]
assert DFA == [8, 15, 22, 29]
assert [(dt.date.fromisoformat(h) - dt.date.fromisoformat(AD)).days for h in HD] == DFA
assert all(dt.date.fromisoformat(h).weekday() == 6 for h in HD)
assert [(dt.date.fromisoformat(CWE) + dt.timedelta(7 * (k + 1))).isoformat()
        for k in range(4)] == HD


def ensure(p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def monotone(v):
    """Force ascending order (guards against Monte-Carlo ties/noise)."""
    out = list(v)
    for i in range(1, len(out)):
        if out[i] < out[i - 1]:
            out[i] = out[i - 1]
    return out


written = []

# ---------------------------------------------------------------- 3.1 numbers
p = ensure(f"{ROOT}/forecasts/all/numbers/{FD}_full.csv")
with open(p, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date","anchor_date","days_from_anchor","country","metric","type",
                "horizon","horizon_date"] + QN)
    for metric in ("cases", "deaths"):
        anchor_val = AC if metric == "cases" else ADth
        prev = [anchor_val] * 19
        for typ in ("new", "cumulative"):
            for k in range(4):
                q = monotone([max(0, int(x)) for x in draws["quantiles"][metric][typ][k]])
                if typ == "cumulative":
                    q = [max(a, b) for a, b in zip(q, prev)]      # >= anchor, non-decreasing
                    q = monotone(q)
                    prev = q
                w.writerow([FD, AD, DFA[k], "DRC", metric, typ, HOR[k], HD[k]] + q)
written.append(p)

# ---------------------------------------------------------- 3.2 turning points
p = ensure(f"{ROOT}/forecasts/all/turning_points/{FD}_full.csv")
with open(p, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date","anchor_date","days_from_anchor","country","metric","event",
                "horizon","horizon_date","probability"])
    for metric in ("cases", "deaths"):
        for k in range(4):
            tp = draws["turning_points"][metric][str(k)]
            r = {e: round(tp[e], 2) for e in ("plateau", "peak_decline", "reacceleration")}
            cont = round(tp["continued_trend"], 2)
            tot = cont + sum(r.values())
            if abs(tot - 1.0) > 1e-9:            # push the residual to the largest cell
                big = max(list(r) + ["continued_trend"],
                          key=lambda e: cont if e == "continued_trend" else r[e])
                if big == "continued_trend":
                    cont = round(cont + (1.0 - tot), 2)
                else:
                    r[big] = round(r[big] + (1.0 - tot), 2)
            anyc = round(r["plateau"] + r["peak_decline"] + r["reacceleration"], 2)
            cont = round(1.0 - anyc, 2)
            for ev, val in (("continued_trend", cont), ("any_substantial_change", anyc),
                            ("plateau", r["plateau"]), ("peak_decline", r["peak_decline"]),
                            ("reacceleration", r["reacceleration"])):
                w.writerow([FD, AD, DFA[k], "DRC", metric, ev, HOR[k], HD[k], f"{val:.2f}"])
written.append(p)

# ----------------------------------------------------------------- 3.3 spread
p = ensure(f"{ROOT}/forecasts/all/spread/{FD}_full.csv")
tbl = {}
for name in spr["neighbours"]:
    d = spr["probs"][name]
    imp = monotone([max(PROB_FLOOR, float(x)) for x in d["imported_case"]])
    loc = monotone([max(PROB_FLOOR, float(x)) for x in d["local_transmission"]])
    loc = monotone([min(a, b) for a, b in zip(loc, imp)])
    tbl[name] = {"imported_case": imp, "local_transmission": loc}
anyrow = {}
for ev in ("imported_case", "local_transmission"):
    vals = monotone([max(PROB_FLOOR, float(x)) for x in spr["any"][ev]])
    lo = [max(tbl[n][ev][k] for n in spr["neighbours"]) for k in range(4)]
    hi = [min(1.0, sum(tbl[n][ev][k] for n in spr["neighbours"])) for k in range(4)]
    # enforce  max_i p_i <= ANY <= min(1, sum_i p_i)  on the ROUNDED values
    anyrow[ev] = monotone([min(max(v, l), h) for v, l, h in zip(vals, lo, hi)])
anyrow["local_transmission"] = monotone(
    [min(a, b) for a, b in zip(anyrow["local_transmission"], anyrow["imported_case"])])
tbl["ANY_NEIGHBOUR"] = anyrow
with open(p, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date","anchor_date","days_from_anchor","source_countries",
                "neighbour_country","event","horizon","horizon_date","probability"])
    for name in spr["neighbours"] + ["ANY_NEIGHBOUR"]:
        for ev in ("imported_case", "local_transmission"):
            for k in range(4):
                w.writerow([FD, AD, DFA[k], "DRC", name, ev, HOR[k], HD[k],
                            f"{tbl[name][ev][k]:.3f}"])
written.append(p)

# --------------------------------------------------------- 3.4 underreporting
p = ensure(f"{ROOT}/forecasts/all/underreporting/{FD}_full.csv")
with open(p, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date","anchor_date","country","metric","quantity"] + QN)
    for metric in ("cases", "deaths"):
        u = und["underreporting"][metric]
        for qty, dp in (("reporting_rate", 3), ("underreporting_rate", 3),
                        ("underreporting_factor", 2)):
            vals = monotone([float(x) for x in u[qty]])
            w.writerow([FD, AD, "DRC", metric, qty] + [f"%.{dp}f" % v for v in vals])
written.append(p)

# ------------------------------------------------------- 3.5 late reporting
p = ensure(f"{ROOT}/forecasts/all/future_underreporting/{FD}_full.csv")
with open(p, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["forecast_date","anchor_date","current_week_ending","country","metric",
                "quantity","horizon","horizon_week_ending"] + QN)
    for metric in ("cases", "deaths"):
        L = und["late_reporting"][metric]
        u = monotone([float(x) for x in L["unreported_this_week"]])
        w.writerow([FD, AD, CWE, "DRC", metric, "unreported_this_week", "0", CWE]
                   + ["%.3f" % x for x in u])
        for k in range(4):
            v = monotone([float(x) for x in L["late_report_fraction"][k]])
            w.writerow([FD, AD, CWE, "DRC", metric, "late_report_fraction", HOR[k], HD[k]]
                       + ["%.3f" % x for x in v])
        prev = u
        for k in range(4):
            v = monotone([float(x) for x in L["still_unreported_fraction"][k]])
            v = [min(a, b) for a, b in zip(v, prev)]   # non-increasing in k, <= unreported
            v = monotone(v)
            prev = v
            w.writerow([FD, AD, CWE, "DRC", metric, "still_unreported_fraction", HOR[k], HD[k]]
                       + ["%.3f" % x for x in v])
written.append(p)

for q in written:
    n = sum(1 for _ in open(q)) - 1
    print(f"wrote {q}  ({n} data rows)")
