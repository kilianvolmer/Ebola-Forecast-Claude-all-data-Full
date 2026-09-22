#!/usr/bin/env python3
"""
2026 BDBV - combined five-deliverable forecast, forecast_date 2026-09-22.
STEP 3/3: write the five CSVs, with the coherence identities and orderings enforced.
"""
import csv, json, math, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
D = json.load(open(os.path.join(ROOT, "reasoning", "2026-09-22_all-forecast-full_draws.json")))
F = json.load(open(os.path.join(ROOT, "reasoning", "2026-09-22_all-forecast-full_frame.json")))

FD = F["forecast_date"]
AD = F["anchor_date"]
HZ = F["horizons"]                      # +1..+4 with horizon_date and days_from_anchor
DAYS = [h["days_from_anchor"] for h in HZ]
CWE = F["current_week_ending"]
A_C, A_D = F["anchors"]["DRC"]["cases"], F["anchors"]["DRC"]["deaths"]
U_C, U_D = F["anchors"]["Uganda"]["cases"], F["anchors"]["Uganda"]["deaths"]
NEIGH = F["neighbours"]
SRC = ";".join(F["affected"])

def mk(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path

# =============================================================== 3.1 numbers
rows = []
HDR_N = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
         "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]

def band(q):                      # draws store [p5, p25, p50, p75, p95]
    return {"lo90": q[0], "lo50": q[1], "median": q[2], "hi50": q[3], "hi90": q[4]}

cum_med = {"cases": [], "deaths": []}
for metric, key in (("cases", "cases_cum"), ("deaths", "deaths_cum")):
    for d in DAYS:
        cum_med[metric].append(round(D["DRC"][key][str(d)][2]))

for metric, ckey, nkey, anchor in (("cases", "cases_cum", "cases_new", A_C),
                                   ("deaths", "deaths_cum", "deaths_new", A_D)):
    prev_w90 = -1
    for i, h in enumerate(HZ):
        d = h["days_from_anchor"]
        b = band(D["DRC"][ckey][str(d)])
        vals = {k: max(int(round(v)), anchor) for k, v in b.items()}
        vals["median"] = cum_med[metric][i]
        # ordering + monotone-in-horizon + widening 90% width
        lo90 = min(vals["lo90"], vals["lo50"], vals["median"])
        hi90 = max(vals["hi90"], vals["hi50"], vals["median"])
        lo50 = min(max(vals["lo50"], lo90), vals["median"])
        hi50 = max(min(vals["hi50"], hi90), vals["median"])
        if hi90 - lo90 <= prev_w90:
            hi90 = lo90 + prev_w90 + 1
        prev_w90 = hi90 - lo90
        rows.append([FD, AD, d, "DRC", metric, "cumulative", h["horizon"], h["horizon_date"],
                     vals["median"], lo50, hi50, lo90, hi90])

for metric, nkey, anchor in (("cases", "cases_new", A_C), ("deaths", "deaths_new", A_D)):
    prev = anchor
    prev_w90 = -1
    for i, h in enumerate(HZ):
        d = h["days_from_anchor"]
        med = cum_med[metric][i] - prev
        prev = cum_med[metric][i]
        b = band(D["DRC"][nkey][str(d)])
        lo90 = max(int(round(min(b["lo90"], med))), 0)
        hi90 = max(int(round(max(b["hi90"], med))), med)
        lo50 = min(max(int(round(b["lo50"])), lo90), med)
        hi50 = max(min(int(round(b["hi50"])), hi90), med)
        if hi90 - lo90 <= prev_w90:
            hi90 = lo90 + prev_w90 + 1
        prev_w90 = hi90 - lo90
        rows.append([FD, AD, d, "DRC", metric, "new", h["horizon"], h["horizon_date"],
                     med, lo50, hi50, lo90, hi90])

# ---- Uganda: exceedance quantiles of a rare re-importation, not a count model.
# P(>=1 new case by +k) = 0.055 / 0.097 / 0.133 / 0.165 -> the 95th percentile of the
# cumulative is anchor+1 at every horizon; P(>=2 by +4) = 0.039 < 0.05, so it is not
# anchor+2. A non-collapse floor keeps every upper bound strictly above the anchor.
for i, h in enumerate(HZ):
    d = h["days_from_anchor"]
    rows.append([FD, AD, d, "Uganda", "cases", "cumulative", h["horizon"], h["horizon_date"],
                 U_C, U_C, U_C, U_C, U_C + 1])
    rows.append([FD, AD, d, "Uganda", "deaths", "cumulative", h["horizon"], h["horizon_date"],
                 U_D, U_D, U_D, U_D, U_D + 1])
for i, h in enumerate(HZ):
    d = h["days_from_anchor"]
    rows.append([FD, AD, d, "Uganda", "cases", "new", h["horizon"], h["horizon_date"], 0, 0, 0, 0, 1])
    rows.append([FD, AD, d, "Uganda", "deaths", "new", h["horizon"], h["horizon_date"], 0, 0, 0, 0, 1])

p = mk(os.path.join(ROOT, "forecasts", "all", "numbers", "%s_full.csv" % FD))
with open(p, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(HDR_N); w.writerows(rows)
print("wrote", p, len(rows), "rows")

# =============================================================== 3.2 turning points
HDR_T = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
         "horizon", "horizon_date", "probability"]
FLOOR = 0.01

def norm(r):
    r = {k: max(v, FLOOR) for k, v in r.items()}
    s = sum(r.values())
    return {k: v / s for k, v in r.items()}

def to2(r):
    """round to 2 dp keeping the four regimes summing to exactly 1.00"""
    r = norm(r)
    keys = list(r)
    v = {k: max(round(r[k], 2), FLOOR) for k in keys}
    diff = round(1.0 - sum(v.values()), 2)
    while abs(diff) >= 0.005:
        k = max(keys, key=lambda k: v[k]) if diff > 0 else max(keys, key=lambda k: v[k])
        v[k] = round(v[k] + (0.01 if diff > 0 else -0.01), 2)
        diff = round(1.0 - sum(v.values()), 2)
    return v

tp = {}
for metric in ("cases", "deaths"):
    tp[metric] = {}
    for d in DAYS:
        tp[metric][d] = to2(D["turning_points"][metric][str(d)])

# a death regime change must not exceed the case one at the same horizon
for d in DAYS:
    c = tp["cases"][d]; k = tp["deaths"][d]
    chg_c = round(c["plateau"] + c["peak_decline"] + c["reacceleration"], 2)
    chg_k = round(k["plateau"] + k["peak_decline"] + k["reacceleration"], 2)
    guard = 0
    while chg_k > chg_c + 1e-9 and guard < 20:
        big = max(("plateau", "peak_decline", "reacceleration"), key=lambda e: k[e])
        k[big] = round(k[big] - 0.01, 2)
        k["continued_trend"] = round(k["continued_trend"] + 0.01, 2)
        chg_k = round(k["plateau"] + k["peak_decline"] + k["reacceleration"], 2)
        guard += 1

rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for i, h in enumerate(HZ):
            d = h["days_from_anchor"]
            if country == "DRC":
                r = tp[metric][d]
            else:
                # Uganda: zero current incidence. reacceleration = a confirmed case falls inside
                # the 14-day (one generation interval) window ending at +k; plateau = a cluster
                # appeared and had ended by +k (the spec's up-then-down rule); peak_decline is
                # definitionally unreachable from zero and sits at the interior floor.
                r = to2(dict(D["Uganda"]["regimes_" + metric][i]))
            chg = round(r["plateau"] + r["peak_decline"] + r["reacceleration"], 2)
            for event, val in (("continued_trend", r["continued_trend"]),
                               ("any_substantial_change", chg),
                               ("plateau", r["plateau"]),
                               ("peak_decline", r["peak_decline"]),
                               ("reacceleration", r["reacceleration"])):
                rows.append([FD, AD, d, country, metric, event, h["horizon"], h["horizon_date"],
                             "%.2f" % val])
    if country == "Uganda":
        pass

# Uganda: enforce death change <= case change at each horizon
def fetch(country, metric, d, event):
    for r in rows:
        if r[3] == country and r[4] == metric and r[2] == d and r[5] == event:
            return r
for d in DAYS:
    rc = float(fetch("Uganda", "cases", d, "any_substantial_change")[8])
    rk = fetch("Uganda", "deaths", d, "any_substantial_change")
    if float(rk[8]) > rc:
        excess = round(float(rk[8]) - rc, 2)
        big = max(("plateau", "peak_decline", "reacceleration"),
                  key=lambda e: float(fetch("Uganda", "deaths", d, e)[8]))
        rb = fetch("Uganda", "deaths", d, big)
        rb[8] = "%.2f" % (float(rb[8]) - excess)
        rct = fetch("Uganda", "deaths", d, "continued_trend")
        rct[8] = "%.2f" % (float(rct[8]) + excess)
        rk[8] = "%.2f" % rc

p = mk(os.path.join(ROOT, "forecasts", "all", "turning_points", "%s_full.csv" % FD))
with open(p, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(HDR_T); w.writerows(rows)
print("wrote", p, len(rows), "rows")

# =============================================================== 3.3 spillover
HDR_S = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
         "neighbour_country", "event", "horizon", "horizon_date", "probability"]
rows = []
vals = {}
for n in NEIGH:
    s = D["spillover"][n]
    imp = [max(round(x, 4), 0.0005) for x in s["imported"]]
    loc = [max(round(x, 4), 0.0002) for x in s["local"]]
    for i in range(1, 4):                     # cumulative -> non-decreasing
        imp[i] = max(imp[i], imp[i - 1])
        loc[i] = max(loc[i], loc[i - 1])
    loc = [min(l, i_) for l, i_ in zip(loc, imp)]
    vals[n] = (imp, loc)

any_imp, any_loc = [], []
for i in range(4):
    pi = 1.0
    pl = 1.0
    for n in NEIGH:
        pi *= (1 - vals[n][0][i])
        pl *= (1 - vals[n][1][i])
    any_imp.append(round(1 - pi, 4))
    any_loc.append(round(1 - pl, 4))

for n in NEIGH + ["ANY_NEIGHBOUR"]:
    imp, loc = (any_imp, any_loc) if n == "ANY_NEIGHBOUR" else vals[n]
    for event, series in (("imported_case", imp), ("local_transmission", loc)):
        for i, h in enumerate(HZ):
            rows.append([FD, AD, h["days_from_anchor"], SRC, n, event,
                         h["horizon"], h["horizon_date"], "%.4f" % series[i]])

p = mk(os.path.join(ROOT, "forecasts", "all", "spread", "%s_full.csv" % FD))
with open(p, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(HDR_S); w.writerows(rows)
print("wrote", p, len(rows), "rows")

# =============================================================== 3.4 underreporting
HDR_U = ["forecast_date", "anchor_date", "country", "metric", "quantity",
         "median", "lo50", "hi50", "lo90", "hi90"]
rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        q = D["underreporting"][country][metric]            # [p5, p25, p50, p75, p95]
        lo90, lo50, med, hi50, hi90 = q
        hi90 = min(hi90, 0.985)
        rows.append([FD, AD, country, metric, "reporting_rate",
                     "%.3f" % med, "%.3f" % lo50, "%.3f" % hi50, "%.3f" % lo90, "%.3f" % hi90])
        rows.append([FD, AD, country, metric, "underreporting_rate",
                     "%.3f" % (1 - med), "%.3f" % (1 - hi50), "%.3f" % (1 - lo50),
                     "%.3f" % (1 - hi90), "%.3f" % (1 - lo90)])
        rows.append([FD, AD, country, metric, "underreporting_factor",
                     "%.2f" % (1 / med), "%.2f" % (1 / hi50), "%.2f" % (1 / lo50),
                     "%.2f" % (1 / hi90), "%.2f" % (1 / lo90)])

p = mk(os.path.join(ROOT, "forecasts", "all", "underreporting", "%s_full.csv" % FD))
with open(p, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(HDR_U); w.writerows(rows)
print("wrote", p, len(rows), "rows")

# =============================================================== 3.5 late reporting
HDR_L = ["forecast_date", "anchor_date", "current_week_ending", "country", "metric", "quantity",
         "horizon", "horizon_week_ending", "median", "lo50", "hi50", "lo90", "hi90"]
rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        L = D["late"][country][metric]
        u = L["unreported_this_week"]
        late = [L["late_report"][str(i + 1)] for i in range(4)]
        still = [L["still_unreported"][str(i + 1)] for i in range(4)]
        # identities enforced EXACTLY on the medians
        um = round(u[2], 3)
        lm = [round(x[2], 3) for x in late]
        sm, run = [], um
        for i in range(4):
            run = round(max(run - lm[i], 0.0), 3)
            sm.append(run)
        # residual: sum(late) + still_+4 == unreported_this_week by construction
        def fmt(v):
            return "%.3f" % min(max(v, 0.0), 1.0)

        def fmtl(v):                # late-report fractions stay strictly interior
            return "%.3f" % min(max(v, 0.001), 1.0)
        rows.append([FD, AD, CWE, country, metric, "unreported_this_week", "0", CWE,
                     fmt(um), fmt(u[1]), fmt(u[3]), fmt(u[0]), fmt(u[4])])
        for i, h in enumerate(HZ):
            q = late[i]
            med = lm[i]
            lo90, lo50, hi50, hi90 = q[0], q[1], q[3], q[4]
            lo90 = min(lo90, med); lo50 = min(max(lo50, lo90), med)
            hi50 = max(min(hi50, max(hi90, med)), med); hi90 = max(hi90, hi50)
            rows.append([FD, AD, CWE, country, metric, "late_report_fraction", h["horizon"],
                         F["horizon_week_endings"][i],
                         fmtl(med), fmtl(lo50), fmtl(hi50), fmtl(lo90), fmtl(hi90)])
        for i, h in enumerate(HZ):
            q = still[i]
            med = sm[i]
            lo90, lo50, hi50, hi90 = q[0], q[1], q[3], q[4]
            lo90 = min(lo90, med); lo50 = min(max(lo50, lo90), med)
            hi50 = max(min(hi50, max(hi90, med)), med); hi90 = max(hi90, hi50)
            rows.append([FD, AD, CWE, country, metric, "still_unreported_fraction", h["horizon"],
                         F["horizon_week_endings"][i],
                         fmt(med), fmt(lo50), fmt(hi50), fmt(lo90), fmt(hi90)])

p = mk(os.path.join(ROOT, "forecasts", "all", "future_underreporting", "%s_full.csv" % FD))
with open(p, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(HDR_L); w.writerows(rows)
print("wrote", p, len(rows), "rows")
