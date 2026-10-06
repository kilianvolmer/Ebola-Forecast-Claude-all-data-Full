#!/usr/bin/env python3
"""
2026-10-06 combined five-deliverable forecast -- self-check.

Re-reads the five written CSVs and the in-repo series and asserts every
constraint in the brief.  Prints the number of checks and any failures.
"""
import csv, json, math, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AL = os.path.join(ROOT, "forecasts", "all")
P = lambda s: os.path.join(AL, s, "2026-10-06_full.csv")

QN = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10",
      "median", "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
FD, AD, CWE = "2026-10-06", "2026-10-02", "2026-10-04"
HOR = ["2026-10-11", "2026-10-18", "2026-10-25", "2026-11-01"]
DFA = ["9", "16", "23", "30"]

n_ok = 0
fails = []


def chk(cond, msg):
    global n_ok
    if cond:
        n_ok += 1
    else:
        fails.append(msg)


def read(sub):
    with open(P(sub)) as fh:
        hdr = fh.readline().rstrip("\n")
        rows = list(csv.DictReader(open(P(sub))))
    return hdr, rows


# ---- anchors re-read from the repository series
AC = AD_ = None
with open(os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    for r in csv.DictReader(fh):
        if r["date"] == AD:
            AC = int(r["national_cumulative_confirmed_cases"])
            AD_ = int(r["national_cumulative_confirmed_deaths"])
chk(AC == 8442 and AD_ == 4080, "anchor values from series: %s/%s" % (AC, AD_))

# horizon dates are the first four Sundays strictly after forecast_date
f0 = dt.date.fromisoformat(FD)
sund, x = [], f0 + dt.timedelta(days=1)
while len(sund) < 4:
    if x.weekday() == 6:
        sund.append(str(x))
    x += dt.timedelta(days=1)
chk(sund == HOR, "horizons are the first four Sundays after forecast_date: %s" % sund)
chk([str((dt.date.fromisoformat(h) - dt.date.fromisoformat(AD)).days) for h in HOR] == DFA,
    "days_from_anchor")
chk(dt.date.fromisoformat(CWE).weekday() == 6 and dt.date.fromisoformat(CWE) <= f0,
    "current_week_ending is the latest Sunday on or before forecast_date")

# =============================== 3.1 numbers ================================
hdr, rows = read("numbers")
chk(hdr == ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
            "horizon_date," + ",".join(QN)), "numbers header")
chk(len(rows) == 16, "numbers row count %d" % len(rows))
NUM = {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "numbers frame cols")
    chk(r["country"] == "DRC", "numbers country")
    k = int(r["horizon"][1:]) - 1
    chk(r["horizon_date"] == HOR[k] and r["days_from_anchor"] == DFA[k], "numbers horizon map")
    v = [int(r[q]) for q in QN]
    chk(all(v[i] <= v[i + 1] for i in range(18)), "numbers ascending %s" % r)
    chk(all(x >= 0 for x in v), "numbers non-negative")
    NUM[(r["metric"], r["type"], k)] = v
for metric, a in (("cases", AC), ("deaths", AD_)):
    for qi in range(19):
        chk(NUM[(metric, "cumulative", 0)][qi] == a + NUM[(metric, "new", 0)][qi],
            "+1 cumulative = anchor + new at q%d (%s)" % (qi, metric))
        prev = a
        for k in range(4):
            c = NUM[(metric, "cumulative", k)][qi]
            chk(c >= prev, "cumulative >= anchor and non-decreasing %s k%d q%d" % (metric, k, qi))
            prev = c
    for k in range(4):
        wdt = NUM[(metric, "cumulative", k)][18] - NUM[(metric, "cumulative", k)][0]
        if k:
            chk(wdt >= prevw, "cumulative 90%% width widens %s k%d" % (metric, k))
        prevw = wdt
    # at +2..+4 `new` is the 7-day increment ending the horizon, so it must be
    # (a) smaller than the from-anchor growth implied by the cumulative medians and
    # (b) consistent with them in the median: cum_k - cum_{k-1} == median 7-day new
    for k in range(1, 4):
        d = NUM[(metric, "cumulative", k)][9] - NUM[(metric, "cumulative", k - 1)][9]
        nw = NUM[(metric, "new", k)][9]
        chk(abs(d - nw) <= max(6, 0.06 * nw),
            "+%d median 7-day new %d vs cumulative median step %d (%s)"
            % (k + 1, nw, d, metric))
# incident death:case ratio and cumulative CFR plausible
for k in range(4):
    nc = NUM[("cases", "new", k)][9]
    nd = NUM[("deaths", "new", k)][9]
    chk(0.30 <= nd / nc <= 0.70, "incident death:case at +%d = %.3f" % (k + 1, nd / nc))
    cc = NUM[("cases", "cumulative", k)][9]
    cd = NUM[("deaths", "cumulative", k)][9]
    chk(0.44 <= cd / cc <= 0.53, "cumulative CFR at +%d = %.4f" % (k + 1, cd / cc))

# ============================ 3.2 turning points ============================
hdr, rows = read("turning_points")
chk(hdr == ("forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,"
            "horizon_date,probability"), "turning_points header")
chk(len(rows) == 40, "turning_points row count %d" % len(rows))
TP = {}
for r in rows:
    k = int(r["horizon"][1:]) - 1
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD
        and r["horizon_date"] == HOR[k] and r["days_from_anchor"] == DFA[k],
        "tp frame cols")
    chk(r["country"] == "DRC", "tp country")
    p = float(r["probability"])
    chk(0.0 <= p <= 1.0, "tp probability range")
    chk(len(r["probability"].split(".")[1]) == 2, "tp 2 dp")
    TP[(r["metric"], r["event"], k)] = p
for metric in ("cases", "deaths"):
    for k in range(4):
        ct = TP[(metric, "continued_trend", k)]
        an = TP[(metric, "any_substantial_change", k)]
        pl = TP[(metric, "plateau", k)]
        pd_ = TP[(metric, "peak_decline", k)]
        re = TP[(metric, "reacceleration", k)]
        chk(abs(ct + an - 1.0) < 1e-9, "ct+any=1 %s +%d (%.2f+%.2f)" % (metric, k + 1, ct, an))
        chk(abs(an - (pl + pd_ + re)) < 1e-9,
            "any=pl+pk+re %s +%d (%.2f vs %.2f)" % (metric, k + 1, an, pl + pd_ + re))

# =============================== 3.3 spillover ==============================
hdr, rows = read("spread")
chk(hdr == ("forecast_date,anchor_date,days_from_anchor,source_countries,"
            "neighbour_country,event,horizon,horizon_date,probability"), "spread header")
chk(len(rows) == 80, "spread row count %d" % len(rows))
NEI = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
       "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
SP = {}
for r in rows:
    k = int(r["horizon"][1:]) - 1
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD
        and r["horizon_date"] == HOR[k] and r["days_from_anchor"] == DFA[k], "spread frame")
    chk(r["source_countries"] == "DRC", "spread source")
    chk(len(r["probability"].split(".")[1]) == 3, "spread 3 dp")
    SP[(r["neighbour_country"], r["event"], k)] = float(r["probability"])
chk(sorted({r["neighbour_country"] for r in rows}) == sorted(NEI + ["ANY_NEIGHBOUR"]),
    "spread neighbour set")
for n in NEI + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        for k in range(1, 4):
            chk(SP[(n, ev, k)] >= SP[(n, ev, k - 1)], "spread non-decreasing %s %s" % (n, ev))
    for k in range(4):
        chk(SP[(n, "local_transmission", k)] <= SP[(n, "imported_case", k)],
            "local <= imported %s +%d" % (n, k + 1))
        chk(SP[(n, "imported_case", k)] >= 0.001, "spread floor %s" % n)
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        mx = max(SP[(n, ev, k)] for n in NEI)
        sm = sum(SP[(n, ev, k)] for n in NEI)
        a = SP[("ANY_NEIGHBOUR", ev, k)]
        chk(mx <= a <= min(1.0, sm) + 1e-9,
            "ANY bounds %s +%d: %.3f <= %.3f <= %.3f" % (ev, k + 1, mx, a, sm))

# ============================ 3.4 underreporting ============================
hdr, rows = read("underreporting")
chk(hdr == ("forecast_date,anchor_date,country,metric,quantity," + ",".join(QN)),
    "underreporting header")
chk(len(rows) == 6, "underreporting row count %d" % len(rows))
UR = {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
        "ur frame")
    v = [float(r[q]) for q in QN]
    chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(18)), "ur ascending %s %s" % (r["metric"], r["quantity"]))
    UR[(r["metric"], r["quantity"])] = v
for metric in ("cases", "deaths"):
    rr = UR[(metric, "reporting_rate")]
    ur = UR[(metric, "underreporting_rate")]
    uf = UR[(metric, "underreporting_factor")]
    chk(all(0.0 < x <= 1.0 for x in rr), "reporting_rate in (0,1]")
    for i in range(19):
        chk(abs(ur[i] - round(1.0 - rr[18 - i], 3)) < 1e-9,
            "underreporting_rate = 1 - reporting_rate (bounds swapped) %s q%d" % (metric, i))
        chk(abs(uf[i] - round(1.0 / rr[18 - i], 2)) < 1e-9,
            "underreporting_factor = 1/reporting_rate (bounds swapped) %s q%d" % (metric, i))
chk(UR[("cases", "reporting_rate")][9] < UR[("deaths", "reporting_rate")][9],
    "case reporting rate < death reporting rate")

# ============================ 3.5 late reporting ============================
hdr, rows = read("future_underreporting")
chk(hdr == ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
            "horizon,horizon_week_ending," + ",".join(QN)), "future_underreporting header")
chk(len(rows) == 18, "future_underreporting row count %d" % len(rows))
LR = {}
for r in rows:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD
        and r["current_week_ending"] == CWE and r["country"] == "DRC", "lr frame")
    v = [float(r[q]) for q in QN]
    chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(18)), "lr ascending %s" % r["quantity"])
    chk(all(0.0 <= x <= 1.0 for x in v), "lr fractions in [0,1]")
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "lr horizon 0")
        LR[(r["metric"], r["quantity"], 0)] = v
    else:
        k = int(r["horizon"][1:]) - 1
        chk(r["horizon_week_ending"] == HOR[k], "lr horizon_week_ending = CWE + 7k")
        LR[(r["metric"], r["quantity"], k)] = v
for metric in ("cases", "deaths"):
    u0 = LR[(metric, "unreported_this_week", 0)]
    for qi in range(19):
        prev = u0[qi]
        for k in range(4):
            s = LR[(metric, "still_unreported_fraction", k)][qi]
            chk(s <= prev + 1e-12, "still_unreported non-increasing & <= u0 %s k%d q%d"
                % (metric, k, qi))
            prev = s
    # identity on the medians (approximate, as the brief allows)
    tot = sum(LR[(metric, "late_report_fraction", k)][9] for k in range(4)) \
        + LR[(metric, "still_unreported_fraction", 3)][9]
    chk(abs(tot - u0[9]) <= 0.05,
        "median identity %s: sum %.3f vs u0 %.3f" % (metric, tot, u0[9]))

# ===================== cross-deliverable coherence (Step 4) ==================
D = json.load(open(os.path.join(ROOT, "reasoning", "code",
                                "2026-10-06_all-forecast-full_draws.json")))
rc = UR[("cases", "reporting_rate")][9]
rd = UR[("deaths", "reporting_rate")][9]
chk(0.20 <= (AD_ / AC) * rc / rd <= 0.60,
    "implied true CFR %.4f in [0.20, 0.60]" % ((AD_ / AC) * rc / rd))
for metric, r_ in (("cases", rc), ("deaths", rd)):
    prev = 0.0
    for k in range(4):
        share = r_ * (1.0 - LR[(metric, "still_unreported_fraction", k)][9])
        chk(share >= prev - 1e-9, "r*(1-still) rising %s k%d" % (metric, k))
        chk(share <= r_ + 1e-9, "r*(1-still) <= r %s k%d" % (metric, k))
        prev = share

print("checks passed: %d" % n_ok)
if fails:
    print("FAILURES (%d):" % len(fails))
    for f in fails:
        print("  -", f)
else:
    print("ALL CHECKS PASS")
