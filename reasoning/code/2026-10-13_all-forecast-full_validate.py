#!/usr/bin/env python3
"""
STAGE 4 of 4: validates the five written CSVs against the brief's self-check list and the
Step-4 coherence relations.  Re-derives the shared frame and the anchor from the repository
rather than trusting the model output.

Run with:  /usr/bin/python3.13 reasoning/code/2026-10-13_all-forecast-full_validate.py
"""
import csv, json, math, os, sys, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FD = "2026-10-13"
Q = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
     "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
checks = [0, 0]
fails = []


def ck(cond, msg):
    checks[0] += 1
    if cond:
        checks[1] += 1
    else:
        fails.append(msg)


def load(sub):
    p = os.path.join(ROOT, "forecasts", "all", sub, "%s_full.csv" % FD)
    with open(p) as f:
        rd = csv.reader(f)
        hdr = next(rd)
        rows = [r for r in rd]
    return hdr, rows


# ---------- shared frame, re-derived from the repository ----------------------------
fdate = dt.date(*map(int, FD.split("-")))
series = {}
with open(os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")) as f:
    for r in csv.DictReader(f):
        day = dt.date(*map(int, r["date"].split("-")))
        c, k = r["national_cumulative_confirmed_cases"].strip(), r["national_cumulative_confirmed_deaths"].strip()
        if c and k and day <= fdate:
            series[day] = (int(c), int(k))
anchor = max(series)
A_C, A_D = series[anchor]
hz = []
x = fdate + dt.timedelta(days=1)
while len(hz) < 4:
    if x.weekday() == 6:
        hz.append(x)
    x += dt.timedelta(days=1)
cwe = fdate
while cwe.weekday() != 6:
    cwe -= dt.timedelta(days=1)
dfa = [(h - anchor).days for h in hz]

ck(str(anchor) == "2026-10-10", "anchor date")
ck((A_C, A_D) == (8978, 4336), "anchor values")
ck([str(h) for h in hz] == ["2026-10-18", "2026-10-25", "2026-11-01", "2026-11-08"], "horizon dates")
ck(dfa == [8, 15, 22, 29], "days_from_anchor")
ck(str(cwe) == "2026-10-11", "current_week_ending")

# ---------- headers -----------------------------------------------------------------
EXP = {
    "numbers": "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date," + ",".join(Q),
    "turning_points": "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability",
    "spread": "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability",
    "underreporting": "forecast_date,anchor_date,country,metric,quantity," + ",".join(Q),
    "future_underreporting": "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending," + ",".join(Q),
}
NROWS = {"numbers": 16, "turning_points": 40, "spread": 80, "underreporting": 6,
         "future_underreporting": 18}
DATA = {}
for sub, h in EXP.items():
    hdr, rows = load(sub)
    DATA[sub] = (hdr, rows)
    ck(",".join(hdr) == h, "header %s" % sub)
    ck(len(rows) == NROWS[sub], "row count %s (%d)" % (sub, len(rows)))

# ---------- shared-frame columns identical everywhere --------------------------------
for sub, (hdr, rows) in DATA.items():
    i = {c: j for j, c in enumerate(hdr)}
    for r in rows:
        ck(r[i["forecast_date"]] == FD, "forecast_date %s" % sub)
        ck(r[i["anchor_date"]] == str(anchor), "anchor_date %s" % sub)
        if "days_from_anchor" in i:
            k = ["+1", "+2", "+3", "+4"].index(r[i["horizon"]])
            ck(int(r[i["days_from_anchor"]]) == dfa[k], "days_from_anchor %s" % sub)
            ck(r[i["horizon_date"]] == str(hz[k]), "horizon_date %s" % sub)
        if "current_week_ending" in i:
            ck(r[i["current_week_ending"]] == str(cwe), "current_week_ending %s" % sub)
        if "country" in i:
            ck(r[i["country"]] == "DRC", "country %s" % sub)
        if "source_countries" in i:
            ck(r[i["source_countries"]] == "DRC", "source_countries")

# ---------- interval ordering everywhere ---------------------------------------------
for sub in ("numbers", "underreporting", "future_underreporting"):
    hdr, rows = DATA[sub]
    i = {c: j for j, c in enumerate(hdr)}
    for r in rows:
        v = [float(r[i[c]]) for c in Q]
        asc = all(v[j] <= v[j + 1] + 1e-12 for j in range(18))
        ck(asc, "ascending %s %s" % (sub, r[:7]))

# ---------- numbers ------------------------------------------------------------------
hdr, rows = DATA["numbers"]
i = {c: j for j, c in enumerate(hdr)}
N = {}
for r in rows:
    N[(r[i["metric"]], r[i["type"]], r[i["horizon"]])] = [float(r[i[c]]) for c in Q]
for key, v in N.items():
    ck(all(x >= 0 and abs(x - round(x)) < 1e-9 for x in v), "non-negative integers %s" % str(key))
for metric, a in (("cases", A_C), ("deaths", A_D)):
    ck(all(abs(N[(metric, "cumulative", "+1")][j] - (a + N[(metric, "new", "+1")][j])) < 1e-9
           for j in range(19)), "+1 cumulative = anchor + new at all 19 quantiles (%s)" % metric)
    for h in range(4):
        ck(all(N[(metric, "cumulative", "+%d" % (h + 1))][j] >= a for j in range(19)),
           "cumulative >= anchor %s +%d" % (metric, h + 1))
    for h in range(1, 4):
        ck(all(N[(metric, "cumulative", "+%d" % (h + 1))][j] >= N[(metric, "cumulative", "+%d" % h)][j]
               for j in range(19)), "cumulative non-decreasing %s +%d" % (metric, h + 1))
    w = [N[(metric, "cumulative", "+%d" % h)][18] - N[(metric, "cumulative", "+%d" % h)][0]
         for h in range(1, 5)]
    ck(all(w[j] < w[j + 1] for j in range(3)), "cumulative 90%% width widens %s" % metric)
    # medians: cumulative step vs the 7-day new median
    for h in range(2, 5):
        step = N[(metric, "cumulative", "+%d" % h)][9] - N[(metric, "cumulative", "+%d" % (h - 1))][9]
        nw = N[(metric, "new", "+%d" % h)][9]
        ck(abs(step - nw) <= 0.06 * nw, "median cumulative step ~ new median %s +%d (%.0f vs %.0f)"
           % (metric, h, step, nw))
for h in range(1, 5):
    ratio = N[("deaths", "new", "+%d" % h)][9] / N[("cases", "new", "+%d" % h)][9]
    ck(0.30 <= ratio <= 0.70, "incident death:case in range at +%d (%.3f)" % (h, ratio))
    cfr = N[("deaths", "cumulative", "+%d" % h)][9] / N[("cases", "cumulative", "+%d" % h)][9]
    ck(0.44 <= cfr <= 0.53, "cumulative CFR in range at +%d (%.4f)" % (h, cfr))

# ---------- turning points ------------------------------------------------------------
hdr, rows = DATA["turning_points"]
i = {c: j for j, c in enumerate(hdr)}
T = {}
for r in rows:
    T[(r[i["metric"]], r[i["event"]], r[i["horizon"]])] = float(r[i["probability"]])
    ck(len(r[i["probability"]].split(".")[1]) == 2, "2 dp probability")
    ck(0.0 <= float(r[i["probability"]]) <= 1.0, "probability in [0,1]")
for metric in ("cases", "deaths"):
    for h in ("+1", "+2", "+3", "+4"):
        ck(abs(T[(metric, "continued_trend", h)] + T[(metric, "any_substantial_change", h)] - 1.0) < 1e-9,
           "continued + any = 1 %s %s" % (metric, h))
        ck(abs(T[(metric, "any_substantial_change", h)]
               - (T[(metric, "plateau", h)] + T[(metric, "peak_decline", h)]
                  + T[(metric, "reacceleration", h)])) < 1e-9,
           "any = plateau + peak + reac %s %s" % (metric, h))
ck(len(set((m, e) for (m, e, h) in T)) == 10, "2 metrics x 5 events")

# ---------- spillover -------------------------------------------------------------------
hdr, rows = DATA["spread"]
i = {c: j for j, c in enumerate(hdr)}
S = {}
for r in rows:
    S[(r[i["neighbour_country"]], r[i["event"]], r[i["horizon"]])] = float(r[i["probability"]])
    ck(len(r[i["probability"]].split(".")[1]) == 3, "3 dp probability")
NB = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo", "Rwanda",
      "South Sudan", "Tanzania", "Uganda", "Zambia"]
ck(sorted(set(r[i["neighbour_country"]] for r in rows)) == sorted(NB + ["ANY_NEIGHBOUR"]),
   "neighbour set")
for nb in NB + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        seq = [S[(nb, ev, "+%d" % h)] for h in range(1, 5)]
        ck(all(seq[j] <= seq[j + 1] + 1e-12 for j in range(3)), "non-decreasing %s %s" % (nb, ev))
        ck(all(0.0 <= v <= 1.0 for v in seq), "prob in [0,1] %s %s" % (nb, ev))
        ck(all(v >= 0.001 - 1e-12 for v in seq), "floor 0.001 %s %s" % (nb, ev))
    for h in range(1, 5):
        ck(S[(nb, "local_transmission", "+%d" % h)] <= S[(nb, "imported_case", "+%d" % h)] + 1e-12,
           "local <= imported %s +%d" % (nb, h))
for ev in ("imported_case", "local_transmission"):
    for h in range(1, 5):
        ps = [S[(nb, ev, "+%d" % h)] for nb in NB]
        a = S[("ANY_NEIGHBOUR", ev, "+%d" % h)]
        ck(max(ps) <= a + 1e-12, "ANY >= max %s +%d (%.3f vs %.3f)" % (ev, h, a, max(ps)))
        ck(a <= min(1.0, sum(ps)) + 1e-12, "ANY <= sum %s +%d (%.3f vs %.3f)" % (ev, h, a, sum(ps)))

# ---------- underreporting ---------------------------------------------------------------
hdr, rows = DATA["underreporting"]
i = {c: j for j, c in enumerate(hdr)}
U = {}
for r in rows:
    U[(r[i["metric"]], r[i["quantity"]])] = [float(r[i[c]]) for c in Q]
for metric in ("cases", "deaths"):
    rr = U[(metric, "reporting_rate")]
    ur = U[(metric, "underreporting_rate")]
    uf = U[(metric, "underreporting_factor")]
    ck(all(0.0 < v <= 1.0 for v in rr), "reporting_rate in (0,1] %s" % metric)
    for j in range(19):
        ck(abs(ur[j] - round(1.0 - rr[18 - j], 3)) < 1e-9,
           "underreporting_rate transform %s q%d" % (metric, j))
        ck(abs(uf[j] - round(1.0 / rr[18 - j], 2)) < 1e-9,
           "underreporting_factor transform %s q%d" % (metric, j))
ck(U[("cases", "reporting_rate")][9] < U[("deaths", "reporting_rate")][9],
   "case reporting < death reporting")
true_cfr = (A_D / A_C) * U[("cases", "reporting_rate")][9] / U[("deaths", "reporting_rate")][9]
ck(0.20 <= true_cfr <= 0.60, "implied true CFR in [0.20,0.60] (%.3f)" % true_cfr)

# ---------- late reporting ----------------------------------------------------------------
hdr, rows = DATA["future_underreporting"]
i = {c: j for j, c in enumerate(hdr)}
L = {}
for r in rows:
    L[(r[i["metric"]], r[i["quantity"]], r[i["horizon"]])] = [float(r[i[c]]) for c in Q]
    ck(all(0.0 <= float(r[i[c]]) <= 1.0 for c in Q), "fraction in [0,1]")
    if r[i["quantity"]] == "unreported_this_week":
        ck(r[i["horizon"]] == "0" and r[i["horizon_week_ending"]] == str(cwe), "horizon 0 week ending")
    else:
        k = int(r[i["horizon"]])
        ck(r[i["horizon_week_ending"]] == str(cwe + dt.timedelta(days=7 * k)),
           "horizon_week_ending +%d" % k)
for metric in ("cases", "deaths"):
    unrep = L[(metric, "unreported_this_week", "0")]
    prev = unrep
    for k in range(1, 5):
        su = L[(metric, "still_unreported_fraction", "+%d" % k)]
        ck(all(su[j] <= prev[j] + 1e-12 for j in range(19)),
           "still_unreported non-increasing %s +%d" % (metric, k))
        ck(all(su[j] <= unrep[j] + 1e-12 for j in range(19)),
           "still_unreported <= unreported_this_week %s +%d" % (metric, k))
        prev = su
    gap = (unrep[9] - sum(L[(metric, "late_report_fraction", "+%d" % k)][9] for k in range(1, 5))
           - L[(metric, "still_unreported_fraction", "+4")][9])
    ck(abs(gap) <= 0.05, "scenario identity on medians %s (gap %.4f)" % (metric, gap))

# ---------- Step-4 cross-deliverable relations ----------------------------------------------
# late reporting x underreporting: r * (1 - still_+k) rises to just below r
for metric in ("cases", "deaths"):
    r = U[(metric, "reporting_rate")][9]
    vals = [r * (1 - L[(metric, "still_unreported_fraction", "+%d" % k)][9]) for k in range(1, 5)]
    ck(all(vals[j] <= vals[j + 1] + 1e-12 for j in range(3)), "r*(1-still) rising %s" % metric)
    ck(vals[-1] <= r + 1e-12 and vals[-1] > 0.9 * r, "r*(1-still) asymptotes to r %s" % metric)
# numbers x underreporting: reported CFR / true CFR == r_D / r_C
rD_rC = U[("deaths", "reporting_rate")][9] / U[("cases", "reporting_rate")][9]
ck(abs((A_D / A_C) / true_cfr - rD_rC) < 1e-6, "reported CFR = true CFR x rD/rC")
# numbers x turning points: the median weekly path must sit in the modal / stated band
D = json.load(open(os.path.join(ROOT, "reasoning", "code", "2026-10-13_all-forecast-full_draws.json")))
for metric in ("cases", "deaths"):
    for h in range(4):
        r = D["turning_points"][metric][str(h)]
        mw = r["median_W"]
        ck(r["thr_peak"] <= mw <= r["thr_plateau"], "median weekly path inside the stated bands %s +%d" % (metric, h + 1))

print("checks: %d / %d passed" % (checks[1], checks[0]))
if fails:
    print("FAILURES (%d):" % len(fails))
    for m in fails[:50]:
        print("  -", m)
    sys.exit(1)
print("ALL PASS")
