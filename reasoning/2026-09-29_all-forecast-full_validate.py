#!/usr/bin/env python3
"""2026-09-29 combined BDBV forecast - STAGE 4: automated self-check of the five CSVs."""
import csv, json, math, datetime as dt
from pathlib import Path
ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
FD, AD, CWE = "2026-09-29", "2026-09-26", "2026-09-27"
HZ = ["2026-10-04", "2026-10-11", "2026-10-18", "2026-10-25"]
DFA = ["8", "15", "22", "29"]
NB = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo", "Rwanda",
      "South Sudan", "Tanzania", "Uganda", "Zambia"]
BANDS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
         "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
n = [0]; bad = []
def ck(cond, msg):
    n[0] += 1
    if not cond: bad.append(msg)

# anchors re-read from the repository series
C = D = None
with open(ROOT / "data/processed/DRC_numerical_data_daily.csv") as f:
    rows = list(csv.DictReader(f))
last = [r for r in rows if r["national_cumulative_confirmed_cases"] and r["national_cumulative_confirmed_deaths"]][-1]
ck(last["date"] == AD, "anchor_date != series last dual-reported day")
A_C, A_D = int(last["national_cumulative_confirmed_cases"]), int(last["national_cumulative_confirmed_deaths"])
ck((A_C, A_D) == (8067, 3901), "anchors != 8067/3901")
for h, d in zip(HZ, DFA):
    ck(dt.date.fromisoformat(h).weekday() == 6, h + " not a Sunday")
    ck((dt.date.fromisoformat(h) - dt.date.fromisoformat(AD)).days == int(d), h + " days_from_anchor")
ck(dt.date.fromisoformat(CWE).weekday() == 6, "current_week_ending not Sunday")
ck(dt.date.fromisoformat(CWE) <= dt.date.fromisoformat(FD), "current_week_ending after forecast_date")

def rd(p):
    with open(ROOT / p) as f:
        r = csv.reader(f); return next(r), list(r)

# ---------------- numbers
h, R = rd("forecasts/all/numbers/2026-09-29_full.csv")
ck(h == ["forecast_date","anchor_date","days_from_anchor","country","metric","type","horizon","horizon_date"]+BANDS, "numbers header")
ck(len(R) == 16, "numbers rows %d" % len(R))
NUM = {}
for r in R:
    ck(r[0] == FD and r[1] == AD and r[3] == "DRC", "numbers frame " + str(r[:4]))
    k = int(r[6][1:]) - 1
    ck(r[7] == HZ[k] and r[2] == DFA[k], "numbers horizon " + str(r[:8]))
    v = [int(x) for x in r[8:]]
    ck(all(str(int(x)) == x0 for x, x0 in zip(v, r[8:])), "numbers non-integer")
    ck(all(x >= 0 for x in v), "numbers negative")
    ck(all(a <= b for a, b in zip(v, v[1:])), "numbers interval order " + str(r[4:8]))
    NUM[(r[4], r[5], k)] = v
for m, anc in (("cases", A_C), ("deaths", A_D)):
    for k in range(4):
        ck(all(x >= anc for x in NUM[(m, "cumulative", k)]), "cumulative < anchor %s +%d" % (m, k+1))
        if k: ck(all(a >= b for a, b in zip(NUM[(m,"cumulative",k)], NUM[(m,"cumulative",k-1)])),
                 "cumulative not non-decreasing %s +%d" % (m, k+1))
    ck(NUM[(m,"cumulative",0)] == [anc + x for x in NUM[(m,"new",0)]], "+1 cumulative != anchor + +1 new " + m)
    # medians of cumulative consistent with anchor + sum of new medians (approx; quantiles do not add)
    ck(NUM[(m,"cumulative",3)][9] >= NUM[(m,"cumulative",0)][9], "cum medians order " + m)
# widths widen with horizon (90% band) for both metric/type
for m in ("cases","deaths"):
    for t in ("new","cumulative"):
        w = [NUM[(m,t,k)][18]-NUM[(m,t,k)][0] for k in range(4)]
        if t == "cumulative":
            ck(all(a <= b for a, b in zip(w, w[1:])), "cumulative width not widening %s %s" % (m, w))
        else:
            ck(all(a <= b for a, b in zip(w, w[1:])), "new width not widening %s %s" % (m, w))
# death:case coherence
for k in range(4):
    r_inc = NUM[("deaths","new",k)][9] / NUM[("cases","new",k)][9]
    ck(0.36 <= r_inc <= 0.64, "incident death:case ratio %.3f at +%d" % (r_inc, k+1))
    cfr = NUM[("deaths","cumulative",k)][9] / NUM[("cases","cumulative",k)][9]
    ck(0.44 <= cfr <= 0.52, "cumulative CFR %.4f at +%d" % (cfr, k+1))

# ---------------- turning points
h, R = rd("forecasts/all/turning_points/2026-09-29_full.csv")
ck(h == ["forecast_date","anchor_date","days_from_anchor","country","metric","event","horizon","horizon_date","probability"], "tp header")
ck(len(R) == 40, "tp rows %d" % len(R))
TP = {}
for r in R:
    ck(r[0]==FD and r[1]==AD and r[3]=="DRC", "tp frame")
    k = int(r[6][1:])-1
    ck(r[7]==HZ[k] and r[2]==DFA[k], "tp horizon")
    ck(len(r[8].split(".")[1]) == 2, "tp not 2dp " + r[8])
    p = float(r[8]); ck(0 <= p <= 1, "tp prob range")
    TP[(r[4], r[5], k)] = p
for m in ("cases","deaths"):
    for k in range(4):
        ct, an = TP[(m,"continued_trend",k)], TP[(m,"any_substantial_change",k)]
        pl, pd_, re_ = TP[(m,"plateau",k)], TP[(m,"peak_decline",k)], TP[(m,"reacceleration",k)]
        ck(abs(ct+an-1) < 1e-9, "tp ct+any != 1 %s +%d (%.2f,%.2f)" % (m,k+1,ct,an))
        ck(abs(an-(pl+pd_+re_)) < 1e-9, "tp any != sum %s +%d" % (m,k+1))
        ck(min(ct,pl,pd_,re_) >= 0.01, "tp regime not interior %s +%d" % (m,k+1))

# ---------------- spillover
h, R = rd("forecasts/all/spread/2026-09-29_full.csv")
ck(h == ["forecast_date","anchor_date","days_from_anchor","source_countries","neighbour_country","event","horizon","horizon_date","probability"], "sp header")
ck(len(R) == 80, "sp rows %d" % len(R))
SP = {}
for r in R:
    ck(r[0]==FD and r[1]==AD and r[3]=="DRC", "sp frame")
    k = int(r[6][1:])-1
    ck(r[7]==HZ[k] and r[2]==DFA[k], "sp horizon")
    ck(len(r[8].split(".")[1]) == 3, "sp not 3dp " + r[8])
    SP[(r[4], r[5], k)] = float(r[8])
ck(sorted({k[0] for k in SP}) == sorted(NB+["ANY_NEIGHBOUR"]), "sp country set")
for c in NB+["ANY_NEIGHBOUR"]:
    for ev in ("imported_case","local_transmission"):
        v = [SP[(c,ev,k)] for k in range(4)]
        ck(all(a <= b for a,b in zip(v,v[1:])), "sp not non-decreasing %s %s %s" % (c,ev,v))
        ck(all(0 <= x <= 1 for x in v), "sp range")
    ck(all(SP[(c,"local_transmission",k)] <= SP[(c,"imported_case",k)] for k in range(4)), "sp local>imported "+c)
for ev in ("imported_case","local_transmission"):
    for k in range(4):
        ps = [SP[(c,ev,k)] for c in NB]; a = SP[("ANY_NEIGHBOUR",ev,k)]
        ck(max(ps) <= a + 1e-12, "sp ANY < max %s +%d" % (ev,k+1))
        ck(a <= min(1.0, sum(ps)) + 1e-12, "sp ANY > sum %s +%d" % (ev,k+1))

# ---------------- underreporting
h, R = rd("forecasts/all/underreporting/2026-09-29_full.csv")
ck(h == ["forecast_date","anchor_date","country","metric","quantity"]+BANDS, "ur header")
ck(len(R) == 6, "ur rows %d" % len(R))
UR = {}
for r in R:
    ck(r[0]==FD and r[1]==AD and r[2]=="DRC", "ur frame")
    v = [float(x) for x in r[5:]]
    ck(all(a <= b for a,b in zip(v,v[1:])), "ur interval order " + str(r[3:5]))
    dp = 2 if r[4]=="underreporting_factor" else 3
    ck(all(len(x.split(".")[1])==dp for x in r[5:]), "ur dp " + str(r[3:5]))
    UR[(r[3], r[4])] = v
for m in ("cases","deaths"):
    rr, ur, uf = UR[(m,"reporting_rate")], UR[(m,"underreporting_rate")], UR[(m,"underreporting_factor")]
    ck(all(0 < x <= 1 for x in rr), "rr range")
    for i in range(19):
        j = 18 - i
        ck(abs(ur[i] - round(1-rr[j],3)) <= 0.0011, "ur transform %s %d (%.3f vs %.3f)" % (m,i,ur[i],1-rr[j]))
        ck(abs(uf[i] - round(1/rr[j],2)) <= 0.011, "uf transform %s %d" % (m,i))
ck(UR[("cases","reporting_rate")][9] < UR[("deaths","reporting_rate")][9], "cases rr >= deaths rr")

# ---------------- late reporting
h, R = rd("forecasts/all/future_underreporting/2026-09-29_full.csv")
ck(h == ["forecast_date","anchor_date","current_week_ending","country","metric","quantity","horizon","horizon_week_ending"]+BANDS, "lr header")
ck(len(R) == 18, "lr rows %d" % len(R))
LR = {}
for r in R:
    ck(r[0]==FD and r[1]==AD and r[2]==CWE and r[3]=="DRC", "lr frame")
    if r[5]=="unreported_this_week":
        ck(r[6]=="0" and r[7]==CWE, "lr horizon0")
        k = -1
    else:
        k = int(r[6][1:])-1
        ck(r[7]==HZ[k], "lr horizon week ending")
    v = [float(x) for x in r[8:]]
    ck(all(a <= b for a,b in zip(v,v[1:])), "lr interval order " + str(r[4:7]))
    ck(all(0 <= x <= 1 for x in v), "lr range")
    ck(all(len(x.split(".")[1])==3 for x in r[8:]), "lr dp")
    LR[(r[4], r[5], k)] = v
for m in ("cases","deaths"):
    un = LR[(m,"unreported_this_week",-1)]
    for k in range(4):
        st = LR[(m,"still_unreported_fraction",k)]
        ck(all(a <= b for a,b in zip(st,un)), "lr still > unrep %s +%d" % (m,k+1))
        if k:
            ck(all(a <= b for a,b in zip(st, LR[(m,"still_unreported_fraction",k-1)])),
               "lr still not non-increasing %s +%d" % (m,k+1))
    # scenario identity on the medians (approximate, as the brief allows)
    s = sum(LR[(m,"late_report_fraction",k)][9] for k in range(4)) + LR[(m,"still_unreported_fraction",3)][9]
    ck(abs(s - un[9]) <= 0.03, "lr median identity %s: %.3f vs %.3f" % (m, s, un[9]))
    for k in range(4):
        lhs = LR[(m,"still_unreported_fraction",k)][9]
        rhs = un[9] - sum(LR[(m,"late_report_fraction",j)][9] for j in range(k+1))
        ck(abs(lhs-rhs) <= 0.035, "lr still identity %s +%d: %.3f vs %.3f" % (m,k+1,lhs,rhs))

# ---------------- cross-CSV frame identity
files = ["numbers","turning_points","spread","underreporting","future_underreporting"]
frames = []
for f in files:
    hh, RR = rd("forecasts/all/%s/2026-09-29_full.csv" % f)
    idx = {c: i for i, c in enumerate(hh)}
    for r in RR:
        frames.append((r[idx["forecast_date"]], r[idx["anchor_date"]],
                       r[idx["days_from_anchor"]] if "days_from_anchor" in idx else None,
                       r[idx["horizon_date"]] if "horizon_date" in idx else None))
ck(len({x[0] for x in frames}) == 1 and frames[0][0] == FD, "forecast_date differs across CSVs")
ck(len({x[1] for x in frames}) == 1 and frames[0][1] == AD, "anchor_date differs across CSVs")
ck({x[2] for x in frames if x[2]} == set(DFA), "days_from_anchor set")
ck({x[3] for x in frames if x[3]} <= set(HZ), "horizon_date set")

# ---------------- cross-deliverable coherence
DRj = json.loads((ROOT/"reasoning/2026-09-29_all-forecast-full_draws.json").read_text())
rc = UR[("cases","reporting_rate")][9]; rdd = UR[("deaths","reporting_rate")][9]
ck(abs((A_D/A_C)*rc/rdd - 0.309) < 0.02, "implied true CFR off")
for m, r0 in (("cases", rc), ("deaths", rdd)):
    for k in range(4):
        share = r0*(1-LR[(m,"still_unreported_fraction",k)][9])
        ck(0 < share <= r0 + 1e-9, "implied true-cohort share > reporting rate %s +%d" % (m,k+1))
    ck(r0*(1-LR[(m,"still_unreported_fraction",3)][9]) > 0.9*r0, "+4 cohort share far below reporting rate " + m)

print("checks run:", n[0], " failures:", len(bad))
for b in bad: print("  FAIL:", b)
