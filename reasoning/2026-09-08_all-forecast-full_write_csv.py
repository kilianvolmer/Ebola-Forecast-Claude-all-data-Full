#!/usr/bin/env python3
"""
2026 BDBV outbreak - combined five-deliverable forecast, forecast_date 2026-09-08.
STAGE 3: write the five labelled CSVs under forecasts/all/ with the coherence
enforcement (identities, orderings, interior floors, non-collapse floors).
"""
import json, math, os
from datetime import date

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
D = json.load(open(os.path.join(ROOT, "reasoning/2026-09-08_all-forecast-full_draws.json")))
F = D["frame"]

FD = F["forecast_date"]
AD = F["anchor_date"]
CWE = F["current_week_ending"]
HD = F["horizon_dates"]
DAYS = F["days"]
NEIGH = F["neighbours"]
SRC = ";".join(F["affected"])
A = F["anchor"]


def w(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(header + "\n")
        for r in rows:
            fh.write(",".join(str(x) for x in r) + "\n")
    print("wrote %-72s %d rows" % (path, len(rows)))


def order(v):
    """force lo90 <= lo50 <= median <= hi50 <= hi90 given [p5,p25,p50,p75,p95]."""
    return sorted(v)


# ============================================================== 3.1  numbers
NUM_H = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,"
         "horizon,horizon_date,median,lo50,hi50,lo90,hi90")
num_rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        key = "%s_%s" % (country, metric)
        anchor = A[country][metric]
        recs = D["numbers"][key]
        cum = [[float(x) for x in order(r["cum"])] for r in recs]      # p5,p25,p50,p75,p95
        new = [[float(x) for x in order(r["new"])] for r in recs]

        # integers, cumulative floored at the anchor
        cum = [[max(anchor, int(round(x))) for x in c] for c in cum]
        new = [[max(0, int(round(x))) for x in n] for n in new]

        # non-collapse floors for the near-zero Uganda paths: an interval that ends at
        # the anchor would overstate confidence.  P(>=1 re-imported case by +4) = 0.205,
        # P(>=1 death by +4) = 0.070 - both above the 5% that hi90 answers to at +4, and
        # the model draws importation times uniformly whereas a traveller already several
        # days into infection at crossing could die well inside +1.
        if country == "Uganda":
            for i in range(4):
                cum[i][4] = max(cum[i][4], anchor + 1)
                new[i][4] = max(new[i][4], 1)

        # enforce cumulative(k) = anchor + sum of weekly-new medians
        med_new = []
        prev = anchor
        for i in range(4):
            m = cum[i][2] - prev
            m = max(m, 0)
            med_new.append(m)
            prev = cum[i][2]
        for i in range(4):
            shift = med_new[i] - new[i][2]
            new[i] = [max(0, x + shift) for x in new[i]]
            new[i][2] = med_new[i]
            new[i] = sorted(new[i])
            new[i][2] = med_new[i]
            new[i] = sorted(new[i])
            if country == "Uganda":
                new[i][4] = max(new[i][4], 1)

        # 90% widths must widen with horizon (cumulative)
        for i in range(1, 4):
            if cum[i][4] - cum[i][0] < cum[i - 1][4] - cum[i - 1][0]:
                cum[i][4] = cum[i][2] + (cum[i - 1][4] - cum[i - 1][2])
                cum[i][0] = max(anchor, cum[i][2] - (cum[i - 1][2] - cum[i - 1][0]))

        for i in range(4):
            num_rows.append([FD, AD, DAYS[i], country, metric, "new", "+%d" % (i + 1),
                             HD[i], new[i][2], new[i][1], new[i][3], new[i][0], new[i][4]])
            num_rows.append([FD, AD, DAYS[i], country, metric, "cumulative", "+%d" % (i + 1),
                             HD[i], cum[i][2], cum[i][1], cum[i][3], cum[i][0], cum[i][4]])

w(os.path.join(ROOT, "forecasts/all/numbers/%s_full.csv" % FD), NUM_H, num_rows)

# ======================================================= 3.2  turning points
TP_H = ("forecast_date,anchor_date,days_from_anchor,country,metric,event,"
        "horizon,horizon_date,probability")
FLOOR = 0.01


def finish(p4):
    """floor every regime at 0.01, renormalise, round to 2 dp keeping the sum at 1."""
    p = [max(x, FLOOR) for x in p4]
    s = sum(p)
    p = [x / s for x in p]
    r = [round(x, 2) for x in p]
    r = [min(max(x, FLOOR), 0.97) for x in r]
    d = round(1.0 - sum(r), 2)
    if abs(d) > 1e-9:                       # put the residual on the largest regime
        j = max(range(4), key=lambda i: r[i])
        r[j] = round(r[j] + d, 2)
    return r                                 # ct, reaccel, plateau, peak_decline


tp_rows = []
for country in ("DRC", "Uganda"):
    per = {}
    for metric in ("cases", "deaths"):
        per[metric] = [finish(D["turning_points"][country][metric][i]) for i in range(4)]
    # a death regime change must be <= the case one at the same horizon
    for i in range(4):
        c_any = round(1 - per["cases"][i][0], 2)
        d_any = round(1 - per["deaths"][i][0], 2)
        if d_any > c_any:
            excess = round(d_any - c_any, 2)
            dd = per["deaths"][i]
            for j in (3, 1, 2):             # shrink peak_decline, then reaccel, plateau
                take = min(excess, round(dd[j] - FLOOR, 2))
                if take > 0:
                    dd[j] = round(dd[j] - take, 2)
                    dd[0] = round(dd[0] + take, 2)
                    excess = round(excess - take, 2)
                if excess <= 1e-9:
                    break
            per["deaths"][i] = dd
    for metric in ("cases", "deaths"):
        for i in range(4):
            ct, re_, pl, pd_ = per[metric][i]
            anyc = round(re_ + pl + pd_, 2)
            for ev, p in (("continued_trend", ct), ("any_substantial_change", anyc),
                          ("plateau", pl), ("peak_decline", pd_),
                          ("reacceleration", re_)):
                tp_rows.append([FD, AD, DAYS[i], country, metric, ev, "+%d" % (i + 1),
                                HD[i], "%.2f" % p])

w(os.path.join(ROOT, "forecasts/all/turning_points/%s_full.csv" % FD), TP_H, tp_rows)

# ============================================================= 3.3  spillover
SP_H = ("forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,"
        "event,horizon,horizon_date,probability")
sp = {n: {e: [float(x) for x in D["spread"][n][e]] for e in ("imported", "local")}
      for n in NEIGH}
for n in NEIGH:                                    # non-decreasing, local <= imported
    for e in ("imported", "local"):
        for i in range(1, 4):
            sp[n][e][i] = max(sp[n][e][i], sp[n][e][i - 1])
    for i in range(4):
        sp[n]["local"][i] = min(sp[n]["local"][i], sp[n]["imported"][i])
# round first, then recompute ANY from the written values so the identity holds on
# the file's own numbers
for n in NEIGH:
    for e in ("imported", "local"):
        sp[n][e] = [max(0.0001, min(0.9995, round(x, 4))) for x in sp[n][e]]
        for i in range(1, 4):
            sp[n][e][i] = max(sp[n][e][i], sp[n][e][i - 1])
    for i in range(4):
        sp[n]["local"][i] = min(sp[n]["local"][i], sp[n]["imported"][i])
sp["ANY_NEIGHBOUR"] = {}
for e in ("imported", "local"):
    vals = []
    for i in range(4):
        prod = 1.0
        for n in NEIGH:
            prod *= (1 - sp[n][e][i])
        vals.append(round(1 - prod, 4))
    sp["ANY_NEIGHBOUR"][e] = vals
for i in range(4):
    sp["ANY_NEIGHBOUR"]["local"][i] = min(sp["ANY_NEIGHBOUR"]["local"][i],
                                          sp["ANY_NEIGHBOUR"]["imported"][i])

sp_rows = []
for n in NEIGH + ["ANY_NEIGHBOUR"]:
    for e in ("imported_case", "local_transmission"):
        k = "imported" if e == "imported_case" else "local"
        for i in range(4):
            sp_rows.append([FD, AD, DAYS[i], SRC, n, e, "+%d" % (i + 1), HD[i],
                            "%.4f" % sp[n][k][i]])
w(os.path.join(ROOT, "forecasts/all/spread/%s_full.csv" % FD), SP_H, sp_rows)

# ========================================================= 3.4  underreporting
UR_H = "forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90"
ur_rows = []
UR = D["underreporting"]
store = {}
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        v = sorted(float(x) for x in UR["%s_%s" % (country, metric)])   # p5..p95
        store[(country, metric)] = v
# Uganda underreporting must be <= DRC underreporting, i.e. Uganda reporting rate >= DRC's
for metric in ("cases", "deaths"):
    dr, ug = store[("DRC", metric)], store[("Uganda", metric)]
    store[("Uganda", metric)] = [max(u, d + 0.002) for u, d in zip(ug, dr)]

for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        p5, p25, p50, p75, p95 = store[(country, metric)]
        p95 = min(p95, 0.985)                       # reporting_rate is rarely 1.0
        p5 = max(p5, 0.02)
        rr = dict(median=p50, lo50=p25, hi50=p75, lo90=p5, hi90=p95)
        ur = dict(median=1 - p50, lo50=1 - p75, hi50=1 - p25, lo90=1 - p95, hi90=1 - p5)
        uf = dict(median=1 / p50, lo50=1 / p75, hi50=1 / p25, lo90=1 / p95, hi90=1 / p5)
        for qty, vals, dp in (("reporting_rate", rr, 3),
                              ("underreporting_rate", ur, 3),
                              ("underreporting_factor", uf, 2)):
            fmt = "%%.%df" % dp
            ur_rows.append([FD, AD, country, metric, qty,
                            fmt % vals["median"], fmt % vals["lo50"], fmt % vals["hi50"],
                            fmt % vals["lo90"], fmt % vals["hi90"]])
w(os.path.join(ROOT, "forecasts/all/underreporting/%s_full.csv" % FD), UR_H, ur_rows)

# ======================================================= 3.5  late reporting
FU_H = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,"
        "horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90")
fu_rows = []
FU = D["future_underreporting"]
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        v = FU["%s_%s" % (country, metric)]
        unrep = sorted(float(x) for x in v["unreported_this_week"])
        still = [sorted(float(x) for x in s) for s in v["still"]]
        late = [sorted(float(x) for x in s) for s in v["late"]]
        # still_unreported must be non-increasing in k inside every quantile column,
        # and can never exceed unreported_this_week
        prev = unrep
        for k in range(4):
            still[k] = [min(s, p) for s, p in zip(still[k], prev)]
            prev = still[k]

        # The two coherence identities are enforced EXACTLY on the medians:
        #   late_+k(median) = still_{k-1}(median) - still_k(median), still_0 = unrep
        # so that  unrep = sum(late) + still_+4  and  still_+k = unrep - sum_{j<=k} late_j.
        # They cannot also hold column-by-column at the other quantiles while every row
        # stays ascending: late_report_fraction is NEGATIVELY rank-correlated with the two
        # residual quantities (a path with a high reporting rate has less permanently
        # unreported but MORE to backfill), so the q-th quantile of the residuals pairs
        # with the (1-q)-th quantile of the increment.  The lo/hi columns are therefore the
        # honest marginal quantiles of each quantity, shifted onto the identity-consistent
        # median.
        med_prev = unrep[2]
        for k in range(4):
            m = max(med_prev - still[k][2], 0.0)
            shift = m - late[k][2]
            late[k] = sorted(max(0.0, x + shift) for x in late[k])
            late[k][2] = m
            late[k] = sorted(late[k])
            late[k][2] = m
            med_prev = still[k][2]

        def rnd(x):
            return [round(min(max(y, 0.0), 1.0), 3) for y in x]

        unrep_r = rnd(unrep)
        still_r = [rnd(s) for s in still]
        late_r = [rnd(s) for s in late]
        # re-impose the median identity after rounding to 3 dp
        med_prev = unrep_r[2]
        for k in range(4):
            m = round(max(med_prev - still_r[k][2], 0.0), 3)
            b = sorted(late_r[k])
            b[2] = m
            b[0] = min(b[0], m)
            b[1] = min(max(b[1], b[0]), m)
            b[3] = max(b[3], m)
            b[4] = max(b[4], b[3])
            late_r[k] = b
            med_prev = still_r[k][2]

        def row(qty, hz, wk, vals):
            return [FD, AD, CWE, country, metric, qty, hz, wk,
                    "%.3f" % vals[2], "%.3f" % vals[1], "%.3f" % vals[3],
                    "%.3f" % vals[0], "%.3f" % vals[4]]

        fu_rows.append(row("unreported_this_week", 0, CWE, unrep_r))
        for k in range(4):
            fu_rows.append(row("late_report_fraction", "+%d" % (k + 1), HD[k], late_r[k]))
        for k in range(4):
            fu_rows.append(row("still_unreported_fraction", "+%d" % (k + 1), HD[k],
                               still_r[k]))
w(os.path.join(ROOT, "forecasts/all/future_underreporting/%s_full.csv" % FD), FU_H, fu_rows)
print("done")
