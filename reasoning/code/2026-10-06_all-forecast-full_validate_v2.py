#!/usr/bin/env python3
"""2026-10-06 combined forecast -- STAGE 4: automated self-check on the five CSVs."""
import csv, json, math, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.path.join(ROOT, "reasoning", "code")
FR = json.load(open(os.path.join(CODE, "2026-10-06_all-forecast-full_frame.json")))
FD, AD, CWE = FR["forecast_date"], FR["anchor_date"], FR["current_week_ending"]
HZ, DFA = FR["horizons"], FR["days_from_anchor"]
A_C, A_D = FR["anchor_cases"], FR["anchor_deaths"]
NEI = FR["neighbours"]
Q = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
     "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
N, F = 0, []
def chk(c, msg):
    global N
    N += 1
    if not c: F.append(msg)

def load(sub):
    p = os.path.join(ROOT, "forecasts", "all", sub, FD + "_full.csv")
    with open(p, newline="") as fh:
        rd = list(csv.reader(fh))
    return rd[0], rd[1:]

# ---- headers -------------------------------------------------------------
EXP = {
 "numbers": "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,"+",".join(Q),
 "turning_points": "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability",
 "spread": "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability",
 "underreporting": "forecast_date,anchor_date,country,metric,quantity,"+",".join(Q),
 "future_underreporting": "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,"+",".join(Q),
}
D = {}
for sub, exp in EXP.items():
    h, r = load(sub)
    D[sub] = r
    chk(",".join(h) == exp, "header mismatch " + sub)
chk(len(D["numbers"]) == 16, "numbers rows")
chk(len(D["turning_points"]) == 40, "tp rows")
chk(len(D["spread"]) == 80, "spread rows")
chk(len(D["underreporting"]) == 6, "under rows")
chk(len(D["future_underreporting"]) == 18, "late rows")

# ---- shared frame identical ---------------------------------------------
for sub in ("numbers", "turning_points", "spread"):
    for r in D[sub]:
        chk(r[0] == FD, sub + " forecast_date"); chk(r[1] == AD, sub + " anchor_date")
        i = HZ.index(r[7])
        chk(int(r[2]) == DFA[i], sub + " days_from_anchor " + r[7])
        chk(r[6] == "+%d" % (i + 1), sub + " horizon label")
for r in D["underreporting"]:
    chk(r[0] == FD and r[1] == AD, "under frame")
for r in D["future_underreporting"]:
    chk(r[0] == FD and r[1] == AD and r[2] == CWE, "late frame")
    if r[6] != "0":
        i = int(r[6][1:]) - 1
        chk(r[7] == HZ[i], "late horizon_week_ending")
# horizons are Sundays, correct spacing
for i, h in enumerate(HZ):
    d = dt.date.fromisoformat(h)
    chk(d.weekday() == 6, "horizon not Sunday " + h)
    chk((d - dt.date.fromisoformat(AD)).days == DFA[i], "days_from_anchor " + h)
    chk(d > dt.date.fromisoformat(FD), "horizon not after forecast_date")
cwe = dt.date.fromisoformat(CWE)
chk(cwe.weekday() == 6 and cwe <= dt.date.fromisoformat(FD), "current_week_ending")
for i, h in enumerate(HZ):
    chk(dt.date.fromisoformat(h) == cwe + dt.timedelta(days=7 * (i + 1)), "cwe+7k")

# ---- anchors re-read from the repository --------------------------------
with open(os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    rr = [x for x in csv.DictReader(fh)]
ac = {x["date"]: x["national_cumulative_confirmed_cases"] for x in rr
      if x["national_cumulative_confirmed_cases"].strip()}
ad = {x["date"]: x["national_cumulative_confirmed_deaths"] for x in rr
      if x["national_cumulative_confirmed_deaths"].strip()}
chk(int(ac[AD]) == A_C, "anchor cases mismatch")
chk(int(ad[AD]) == A_D, "anchor deaths mismatch")
chk(max(d for d in ac if d <= FD) == AD, "anchor is not the latest reporting day")

# ---- numbers -------------------------------------------------------------
numq = {}
for r in D["numbers"]:
    v = [int(x) for x in r[8:]]
    numq[(r[4], r[5], r[6])] = v
    chk(all(x >= 0 for x in v), "negative " + str(r[:8]))
    chk(all(v[i] <= v[i + 1] for i in range(18)), "not ascending " + str(r[4:7]))
for met, anc in (("cases", A_C), ("deaths", A_D)):
    for k in range(4):
        hk = "+%d" % (k + 1)
        cum = numq[(met, "cumulative", hk)]
        chk(all(x >= anc for x in cum), "cumulative below anchor " + met + hk)
        if k:
            prev = numq[(met, "cumulative", "+%d" % k)]
            chk(all(cum[i] >= prev[i] for i in range(19)), "cumulative decreasing " + met + hk)
    chk(all(numq[(met, "cumulative", "+1")][i] == anc + numq[(met, "new", "+1")][i]
            for i in range(19)), "+1 identity " + met)
    # 90% width behaviour
    wn = [numq[(met, "new", "+%d" % (k + 1))][18] - numq[(met, "new", "+%d" % (k + 1))][0]
          for k in range(4)]
    wc = [numq[(met, "cumulative", "+%d" % (k + 1))][18] - numq[(met, "cumulative", "+%d" % (k + 1))][0]
          for k in range(4)]
    chk(all(wc[k] <= wc[k + 1] for k in range(3)), "cumulative width not widening " + met)
# death:case plausibility
for k in range(4):
    hk = "+%d" % (k + 1)
    rr_ = numq[("deaths", "new", hk)][9] / numq[("cases", "new", hk)][9]
    chk(0.36 <= rr_ <= 0.64, "incident d:c out of range " + hk)
    cc = numq[("deaths", "cumulative", hk)][9] / numq[("cases", "cumulative", hk)][9]
    chk(0.44 <= cc <= 0.52, "cumulative CFR out of range " + hk)

# ---- turning points ------------------------------------------------------
tp = {}
for r in D["turning_points"]:
    tp[(r[4], r[5], r[6])] = float(r[8])
    chk(0.0 <= float(r[8]) <= 1.0, "prob range tp")
    chk(len(r[8].split(".")[1]) == 2, "tp not 2dp")
for met in ("cases", "deaths"):
    for k in range(4):
        hk = "+%d" % (k + 1)
        ct, an = tp[(met, "continued_trend", hk)], tp[(met, "any_substantial_change", hk)]
        pl, pk, re_ = (tp[(met, "plateau", hk)], tp[(met, "peak_decline", hk)],
                       tp[(met, "reacceleration", hk)])
        chk(abs(ct + an - 1.0) < 1e-9, "ct+any != 1 " + met + hk)
        chk(abs(an - (pl + pk + re_)) < 1e-9, "any != sum parts " + met + hk)
        chk(min(ct, pl, pk, re_) >= 0.0, "negative regime")

# ---- spillover -----------------------------------------------------------
sp = {}
for r in D["spread"]:
    chk(r[3] == "DRC", "source_countries")
    sp[(r[4], r[5], r[6])] = float(r[8])
    chk(len(r[8].split(".")[1]) == 3, "spread not 3dp")
    chk(0.0 <= float(r[8]) <= 1.0, "spread prob range")
allc = NEI + ["ANY_NEIGHBOUR"]
chk(sorted(set(r[4] for r in D["spread"])) == sorted(allc), "neighbour set")
for c in allc:
    for ev in ("imported_case", "local_transmission"):
        v = [sp[(c, ev, "+%d" % (k + 1))] for k in range(4)]
        chk(all(v[k] <= v[k + 1] for k in range(3)), "spread not non-decreasing " + c + ev)
    for k in range(4):
        hk = "+%d" % (k + 1)
        chk(sp[(c, "local_transmission", hk)] <= sp[(c, "imported_case", hk)],
            "local>imported " + c + hk)
for ev in ("imported_case", "local_transmission"):
    for k in range(4):
        hk = "+%d" % (k + 1)
        mx = max(sp[(c, ev, hk)] for c in NEI)
        sm = min(1.0, sum(sp[(c, ev, hk)] for c in NEI))
        a = sp[("ANY_NEIGHBOUR", ev, hk)]
        chk(mx - 1e-12 <= a <= sm + 1e-12, "ANY bounds %s %s: %f %f %f" % (ev, hk, mx, a, sm))

# ---- underreporting ------------------------------------------------------
u = {}
for r in D["underreporting"]:
    u[(r[3], r[4])] = [float(x) for x in r[5:]]
    chk(all(float(r[5:][i]) <= float(r[5:][i + 1]) for i in range(18)),
        "under not ascending " + r[3] + r[4])
for met in ("cases", "deaths"):
    rr_ = u[(met, "reporting_rate")]
    ur = u[(met, "underreporting_rate")]
    uf = u[(met, "underreporting_factor")]
    chk(all(0.0 < x <= 1.0 for x in rr_), "reporting_rate range " + met)
    for i in range(19):
        chk(abs(ur[i] - round(1.0 - rr_[18 - i], 3)) < 1e-9, "ur transform %s %d" % (met, i))
        chk(abs(uf[i] - round(1.0 / rr_[18 - i], 2)) < 1e-9, "uf transform %s %d" % (met, i))
chk(u[("cases", "reporting_rate")][9] < u[("deaths", "reporting_rate")][9],
    "case reporting should be below death reporting")
tcfr = (A_D / A_C) * u[("cases", "reporting_rate")][9] / u[("deaths", "reporting_rate")][9]
chk(0.20 < tcfr < 0.60, "implied true CFR out of range")

# ---- late reporting ------------------------------------------------------
lt = {}
for r in D["future_underreporting"]:
    lt[(r[4], r[5], r[6])] = [float(x) for x in r[8:]]
    chk(all(0.0 <= float(x) <= 1.0 for x in r[8:]), "late range")
    chk(all(float(r[8:][i]) <= float(r[8:][i + 1]) for i in range(18)),
        "late not ascending " + str(r[4:7]))
for met in ("cases", "deaths"):
    u0 = lt[(met, "unreported_this_week", "0")]
    for k in range(4):
        st = lt[(met, "still_unreported_fraction", "+%d" % (k + 1))]
        chk(all(st[i] <= u0[i] + 1e-9 for i in range(19)), "still>u0 " + met)
        if k:
            pv = lt[(met, "still_unreported_fraction", "+%d" % k)]
            chk(all(st[i] <= pv[i] + 1e-9 for i in range(19)), "still increasing " + met)
    s = sum(lt[(met, "late_report_fraction", "+%d" % (k + 1))][9] for k in range(4)) \
        + lt[(met, "still_unreported_fraction", "+4")][9]
    chk(abs(s - u0[9]) < 0.04, "late identity on medians %s: %.3f vs %.3f" % (met, s, u0[9]))
    # Step-4 coherence: r x (1 - still_k) rises to just below r
    r_ = u[(met, "reporting_rate")][9]
    seq = [r_ * (1 - u0[9])] + [r_ * (1 - lt[(met, "still_unreported_fraction", "+%d" % (k + 1))][9])
                                for k in range(4)]
    chk(all(seq[i] <= seq[i + 1] + 1e-12 for i in range(4)), "implied true share not rising " + met)
    chk(seq[-1] <= r_ + 1e-12, "implied true share exceeds reporting rate " + met)

print("checks: %d, failures: %d" % (N, len(F)))
for f in F[:40]:
    print("  FAIL", f)
