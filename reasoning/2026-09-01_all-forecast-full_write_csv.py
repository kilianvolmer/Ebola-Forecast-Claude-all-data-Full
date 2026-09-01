#!/usr/bin/env python3
"""
2026-09-01 combined five-deliverable BDBV forecast -- STEP 3: write the five CSVs.

Reads  reasoning/2026-09-01_all-forecast-full_draws.json
Writes forecasts/all/{numbers,turning_points,spread,underreporting,future_underreporting}/
       2026-09-01_full.csv
"""
import json, os, csv, math

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
D = json.load(open(os.path.join(ROOT, "reasoning/2026-09-01_all-forecast-full_draws.json")))
F = D["frame"]
FD, AD, CWE = F["forecast_date"], F["anchor_date"], F["current_week_ending"]
HD, DAYS = F["horizon_dates"], F["days"]
COUNTRIES = ["DRC", "Uganda"]
NB = F["neighbours"]
ANCHOR = F["anchor"]
KEYS = ["lo90", "lo50", "median", "hi50", "hi90"]


def outp(sub):
    p = os.path.join(ROOT, "forecasts", "all", sub)
    os.makedirs(p, exist_ok=True)
    return os.path.join(p, f"{FD}_full.csv")


def asc(v):
    """force lo90 <= lo50 <= median <= hi50 <= hi90"""
    v = list(v)
    for i in range(1, 5):
        v[i] = max(v[i], v[i - 1])
    return v


# ===================================================================== 3.1 NUMBERS
rows = []
for c in COUNTRIES:
    n = D["numbers"][c]
    for metric, kn, kc in (("cases", "cases_new", "cases_cum"),
                           ("deaths", "deaths_new", "deaths_cum")):
        a = ANCHOR[c][metric]
        # ---- cumulative: band the increment, then add the anchor
        cum = []
        for k in range(4):
            q = n[kc][k]
            v = asc([int(round(q[x])) for x in KEYS])
            v = [max(x, a) for x in v]                     # cumulative >= anchor
            cum.append(v)
        for k in range(1, 4):                              # cumulative medians non-decreasing
            for i in range(5):
                cum[k][i] = max(cum[k][i], cum[k - 1][i])
        # ---- Uganda non-collapse floors (see reasoning note S5): the simulated
        # exceedance probabilities are materially non-zero (cases 3.5-17.6%,
        # deaths 0.1-3.8% by +4) so a strictly degenerate upper bound would
        # understate the re-importation tail.
        if c == "Uganda":
            for k in range(4):
                cum[k][4] = max(cum[k][4], a + 1)
        # ---- weekly-new medians are the differences of the cumulative medians, so
        # cumulative = anchor + running sum of weekly-new holds exactly
        new = []
        prev_med = a
        for k in range(4):
            q = n[kn][k]
            v = asc([int(round(q[x])) for x in KEYS])
            med = cum[k][2] - prev_med
            prev_med = cum[k][2]
            shift = med - v[2]
            v = [max(0, x + shift) for x in v]
            v = asc(v)
            v[2] = med
            v = asc(v)
            if c == "Uganda":
                v[4] = max(v[4], 1)
            new.append(v)
        for k in range(4):
            for typ, v in (("new", new[k]), ("cumulative", cum[k])):
                rows.append(dict(forecast_date=FD, anchor_date=AD, days_from_anchor=DAYS[k],
                                 country=c, metric=metric, type=typ, horizon=f"+{k+1}",
                                 horizon_date=HD[k], median=v[2], lo50=v[1], hi50=v[3],
                                 lo90=v[0], hi90=v[4]))
HDR_N = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
         "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]
with open(outp("numbers"), "w", newline="") as fh:
    w = csv.DictWriter(fh, HDR_N); w.writeheader(); w.writerows(rows)
NUMBERS = rows

# ============================================================== 3.2 TURNING POINTS
EV = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
tp = []
store = {}
for c in COUNTRIES:
    for metric in ("cases", "deaths"):
        r = D["turning"][c][metric]
        for k in range(4):
            p = {e: float(r[e][k]) for e in ("reacceleration", "peak_decline", "plateau")}
            p = {e: min(max(round(v, 2), 0.01), 0.90) for e, v in p.items()}
            ct = round(1.0 - sum(p.values()), 2)
            ct = min(max(ct, 0.01), 0.98)
            # repair rounding so the four regimes sum to exactly 1
            gap = round(1.0 - (ct + sum(p.values())), 2)
            if abs(gap) >= 0.005:
                big = max(p, key=lambda e: p[e])
                p[big] = round(p[big] + gap, 2)
            store[(c, metric, k)] = dict(continued_trend=ct, **p)

# deaths: regime change must be <= the case regime change at the same horizon
for c in COUNTRIES:
    for k in range(4):
        pc, pd_ = store[(c, "cases", k)], store[(c, "deaths", k)]
        asc_c = round(1.0 - pc["continued_trend"], 2)
        asc_d = round(1.0 - pd_["continued_trend"], 2)
        if asc_d > asc_c:
            target = max(asc_c - 0.01, 0.03)
            sc = target / asc_d
            for e in ("reacceleration", "peak_decline", "plateau"):
                pd_[e] = max(round(pd_[e] * sc, 2), 0.01)
            pd_["continued_trend"] = round(1.0 - sum(pd_[e] for e in
                                                     ("reacceleration", "peak_decline", "plateau")), 2)

for c in COUNTRIES:
    for metric in ("cases", "deaths"):
        for k in range(4):
            p = store[(c, metric, k)]
            vals = dict(p)
            vals["any_substantial_change"] = round(1.0 - p["continued_trend"], 2)
            for e in EV:
                tp.append(dict(forecast_date=FD, anchor_date=AD, days_from_anchor=DAYS[k],
                               country=c, metric=metric, event=e, horizon=f"+{k+1}",
                               horizon_date=HD[k], probability=f"{vals[e]:.2f}"))
HDR_T = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
         "horizon", "horizon_date", "probability"]
with open(outp("turning_points"), "w", newline="") as fh:
    w = csv.DictWriter(fh, HDR_T); w.writeheader(); w.writerows(tp)

# ==================================================================== 3.3 SPREAD
SRC = ";".join(F["affected"])
sp = []
per = {}
for nb in NB:
    imp = [round(x, 4) for x in D["spread"]["per_neighbour"][nb]["imported"]]
    loc = [round(x, 4) for x in D["spread"]["per_neighbour"][nb]["local"]]
    imp = [max(v, 0.0005) for v in imp]
    loc = [max(v, 0.0002) for v in loc]
    for k in range(1, 4):                       # cumulative -> non-decreasing
        imp[k] = max(imp[k], imp[k - 1]); loc[k] = max(loc[k], loc[k - 1])
    loc = [min(loc[k], imp[k]) for k in range(4)]   # local <= imported
    per[nb] = (imp, loc)
# ANY recomputed from the WRITTEN per-neighbour values so 1 - prod(1-p) holds exactly
any_imp, any_loc = [], []
for k in range(4):
    pi = 1.0
    pl = 1.0
    for nb in NB:
        pi *= (1 - per[nb][0][k]); pl *= (1 - per[nb][1][k])
    any_imp.append(round(1 - pi, 4)); any_loc.append(round(1 - pl, 4))
for k in range(1, 4):
    any_imp[k] = max(any_imp[k], any_imp[k - 1]); any_loc[k] = max(any_loc[k], any_loc[k - 1])
per["ANY_NEIGHBOUR"] = (any_imp, any_loc)
for nb in NB + ["ANY_NEIGHBOUR"]:
    imp, loc = per[nb]
    for ev, arr in (("imported_case", imp), ("local_transmission", loc)):
        for k in range(4):
            sp.append(dict(forecast_date=FD, anchor_date=AD, days_from_anchor=DAYS[k],
                           source_countries=SRC, neighbour_country=nb, event=ev,
                           horizon=f"+{k+1}", horizon_date=HD[k],
                           probability=f"{arr[k]:.4f}"))
HDR_S = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
         "neighbour_country", "event", "horizon", "horizon_date", "probability"]
with open(outp("spread"), "w", newline="") as fh:
    w = csv.DictWriter(fh, HDR_S); w.writeheader(); w.writerows(sp)

# ============================================================= 3.4 UNDERREPORTING
ur = []
UR = {}
for c in COUNTRIES:
    for metric in ("cases", "deaths"):
        r = D["underreporting"][c][metric]["rate"]
        rate = asc([r[x] for x in KEYS])
        rate = [min(max(v, 0.02), 0.985) for v in rate]
        UR[(c, metric)] = rate
# Uganda underreporting <= DRC underreporting, quantile by quantile
for metric in ("cases", "deaths"):
    for i in range(5):
        if UR[("Uganda", metric)][i] < UR[("DRC", metric)][i]:
            UR[("Uganda", metric)][i] = UR[("DRC", metric)][i] + 0.002
    UR[("Uganda", metric)] = asc(UR[("Uganda", metric)])
for c in COUNTRIES:
    for metric in ("cases", "deaths"):
        rate = UR[(c, metric)]
        under = [1 - rate[4], 1 - rate[3], 1 - rate[2], 1 - rate[1], 1 - rate[0]]
        fac = [1 / rate[4], 1 / rate[3], 1 / rate[2], 1 / rate[1], 1 / rate[0]]
        for qty, v, nd in (("reporting_rate", rate, 3), ("underreporting_rate", under, 3),
                           ("underreporting_factor", fac, 2)):
            v = asc([round(x, nd) for x in v])
            ur.append(dict(forecast_date=FD, anchor_date=AD, country=c, metric=metric,
                           quantity=qty, median=f"%.{nd}f" % v[2], lo50=f"%.{nd}f" % v[1],
                           hi50=f"%.{nd}f" % v[3], lo90=f"%.{nd}f" % v[0],
                           hi90=f"%.{nd}f" % v[4]))
HDR_U = ["forecast_date", "anchor_date", "country", "metric", "quantity",
         "median", "lo50", "hi50", "lo90", "hi90"]
with open(outp("underreporting"), "w", newline="") as fh:
    w = csv.DictWriter(fh, HDR_U); w.writeheader(); w.writerows(ur)

# ========================================================== 3.5 LATE REPORTING
lr = []
for c in COUNTRIES:
    for metric in ("cases", "deaths"):
        b = D["late"][c][metric]
        un = asc([b["unreported_this_week"][x] for x in KEYS])
        lates = [asc([b["late"][k][x] for x in KEYS]) for k in range(4)]
        # enforce the identity on the medians: still_+k = unrep - sum_{j<=k} late_+j
        med_un = round(un[2], 3)
        un[2] = med_un
        med_l = [round(lates[k][2], 3) for k in range(4)]
        for k in range(4):
            lates[k][2] = med_l[k]
        med_still = []
        run = med_un
        for k in range(4):
            run = round(run - med_l[k], 3)
            med_still.append(max(run, 0.0))
        stills = []
        for k in range(4):
            s = asc([b["still"][k][x] for x in KEYS])
            shift = med_still[k] - s[2]
            s = [min(max(x + shift, 0.0), 1.0) for x in s]
            s = asc(s); s[2] = med_still[k]; s = asc(s)
            stills.append(s)
        for k in range(1, 4):                       # still_unreported non-increasing
            for i in range(5):
                stills[k][i] = min(stills[k][i], stills[k - 1][i])
        def emit(qty, hz, hw, v):
            v = asc([round(min(max(x, 0.0), 1.0), 3) for x in v])
            lr.append(dict(forecast_date=FD, anchor_date=AD, current_week_ending=CWE,
                           country=c, metric=metric, quantity=qty, horizon=hz,
                           horizon_week_ending=hw,
                           median="%.3f" % v[2], lo50="%.3f" % v[1], hi50="%.3f" % v[3],
                           lo90="%.3f" % v[0], hi90="%.3f" % v[4]))
        emit("unreported_this_week", "0", CWE, un)
        for k in range(4):
            emit("late_report_fraction", f"+{k+1}", HD[k], lates[k])
        for k in range(4):
            emit("still_unreported_fraction", f"+{k+1}", HD[k], stills[k])
HDR_L = ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
         "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
         "lo90", "hi90"]
with open(outp("future_underreporting"), "w", newline="") as fh:
    w = csv.DictWriter(fh, HDR_L); w.writeheader(); w.writerows(lr)

print("numbers              ", outp("numbers"), len(NUMBERS), "rows")
print("turning_points       ", outp("turning_points"), len(tp), "rows")
print("spread               ", outp("spread"), len(sp), "rows")
print("underreporting       ", outp("underreporting"), len(ur), "rows")
print("future_underreporting", outp("future_underreporting"), len(lr), "rows")
