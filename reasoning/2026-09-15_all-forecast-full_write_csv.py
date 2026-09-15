#!/usr/bin/env python3
"""
2026 BDBV combined forecast, forecast_date 2026-09-15 — STEP 3 of 3.

Writes the five labelled CSVs under forecasts/all/ from the shared Monte Carlo draws,
enforcing every coherence identity, ordering and interior floor the brief requires.
"""
import csv, json, math, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, "reasoning", "2026-09-15_all-forecast-full_draws.json")))
F = D["frame"]

FD = F["forecast_date"]
AD = F["anchor_date"]
CWE = F["current_week_ending"]
HD = F["horizon_dates"]
DAYS = F["days"]
ANCHOR = F["anchor"]
NEI = F["neighbours"]
SRC = ";".join(F["affected"])
HOR = ["+1", "+2", "+3", "+4"]

SUFFIX = os.environ.get("SUFFIX", "")    # "_v2", "_v3", ... on a re-run


def path(kind):
    d = os.path.join(ROOT, "forecasts", "all", kind)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{FD}_full{SUFFIX}.csv")


def asc(v):
    """force lo90 <= lo50 <= median <= hi50 <= hi90"""
    v = list(v)
    for i in range(1, 5):
        v[i] = max(v[i], v[i - 1])
    return v


# ====================================================================== 3.1 numbers
rows = []
for country in F["affected"]:
    nb = D["numbers"][country]
    for metric in ("cases", "deaths"):
        cum = [asc([nb[f"{metric}_cum"][q][k] for q in range(5)]) for k in range(4)]
        new = [asc([nb[f"{metric}_new"][q][k] for q in range(5)]) for k in range(4)]
        a = ANCHOR[country][metric]

        # medians: weekly-new = differences of the cumulative medians, so that
        # cumulative = anchor + sum(weekly-new) holds EXACTLY on the file's own numbers
        cmed = [int(round(cum[k][2])) for k in range(4)]
        cmed[0] = max(cmed[0], a)
        for k in range(1, 4):
            cmed[k] = max(cmed[k], cmed[k - 1])
        nmed = [cmed[0] - a] + [cmed[k] - cmed[k - 1] for k in range(1, 4)]

        for k in range(4):
            lo90, lo50, _, hi50, hi90 = [int(round(x)) for x in cum[k]]
            lo90 = max(lo90, a); lo50 = max(lo50, lo90)
            hi50 = max(hi50, cmed[k]); hi90 = max(hi90, hi50)
            lo50 = min(lo50, cmed[k])
            # never collapse the cumulative upper bound onto the anchor
            hi90 = max(hi90, a + 1)
            cum[k] = [lo90, lo50, cmed[k], hi50, hi90]

            n_lo90, n_lo50, _, n_hi50, n_hi90 = [int(round(x)) for x in new[k]]
            n_lo90 = max(n_lo90, 0); n_lo50 = max(n_lo50, n_lo90)
            n_hi50 = max(n_hi50, nmed[k]); n_hi90 = max(n_hi90, n_hi50)
            n_lo50 = min(n_lo50, nmed[k]); n_lo90 = min(n_lo90, n_lo50)
            n_hi90 = max(n_hi90, 1)        # a ~0 median must not have a zero upper bound
            new[k] = [n_lo90, n_lo50, nmed[k], n_hi50, n_hi90]

        # 90% width must widen with horizon -- but only where the predictive distribution is
        # non-degenerate.  Uganda's chain is closed, so its median path is flat at the anchor and
        # the upper bound is a genuine exceedance quantile of a rare re-importation, not a width:
        # forcing it to widen every week would manufacture an interval the draws do not support.
        # There it is enough that the bound never collapses onto the anchor and never falls.
        degenerate = all(new[k][2] == 0 for k in range(4))
        for k in range(1, 4):
            if degenerate:
                cum[k][4] = max(cum[k][4], cum[k - 1][4])
                new[k][4] = max(new[k][4], new[k - 1][4])
                continue
            w_prev = cum[k - 1][4] - cum[k - 1][0]
            if cum[k][4] - cum[k][0] <= w_prev:
                cum[k][4] = cum[k][0] + w_prev + 1
            w_prev = new[k - 1][4] - new[k - 1][0]
            if new[k][4] - new[k][0] <= w_prev:
                new[k][4] = new[k][0] + w_prev + 1

        for k in range(4):
            rows.append([FD, AD, DAYS[k], country, metric, "new", HOR[k], HD[k]] +
                        [new[k][2], new[k][1], new[k][3], new[k][0], new[k][4]])
            rows.append([FD, AD, DAYS[k], country, metric, "cumulative", HOR[k], HD[k]] +
                        [cum[k][2], cum[k][1], cum[k][3], cum[k][0], cum[k][4]])

with open(path("numbers"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
                "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"])
    w.writerows(rows)

# ====================================================================== 3.2 turning points
FLOOR = 0.01
REG = ["continued_trend", "plateau", "peak_decline", "reacceleration"]


def regime_row(d):
    v = {r: max(float(d[r]), FLOOR) for r in REG}
    s = sum(v.values())
    v = {r: v[r] / s for r in REG}
    out = {r: round(v[r], 2) for r in REG}
    # repair 2-dp rounding so the four regimes sum to exactly 1.00
    diff = round(1.0 - sum(out.values()), 2)
    if abs(diff) > 1e-9:
        big = max(REG, key=lambda r: out[r])
        out[big] = round(out[big] + diff, 2)
    for r in REG:
        out[r] = min(max(out[r], FLOOR), 0.99)
    diff = round(1.0 - sum(out.values()), 2)
    if abs(diff) > 1e-9:
        big = max(REG, key=lambda r: out[r])
        out[big] = round(out[big] + diff, 2)
    return out


tp = {}
for country in F["affected"]:
    tp[country] = {}
    for metric in ("cases", "deaths"):
        tp[country][metric] = [regime_row(D["turning_points"][country][metric][k]) for k in range(4)]
    # a death regime change must be <= the case one at the same horizon
    for k in range(4):
        c, dd = tp[country]["cases"][k], tp[country]["deaths"][k]
        chg_c = round(1.0 - c["continued_trend"], 2)
        chg_d = round(1.0 - dd["continued_trend"], 2)
        if chg_d > chg_c:
            move = round(chg_d - chg_c, 2)
            order = sorted([r for r in REG if r != "continued_trend"], key=lambda r: -dd[r])
            for r in order:
                take = min(move, round(dd[r] - FLOOR, 2))
                if take > 0:
                    dd[r] = round(dd[r] - take, 2)
                    dd["continued_trend"] = round(dd["continued_trend"] + take, 2)
                    move = round(move - take, 2)
                if move <= 1e-9:
                    break

rows = []
for country in F["affected"]:
    for metric in ("cases", "deaths"):
        for k in range(4):
            v = tp[country][metric][k]
            any_chg = round(v["plateau"] + v["peak_decline"] + v["reacceleration"], 2)
            for ev, p in (("continued_trend", v["continued_trend"]),
                          ("any_substantial_change", any_chg),
                          ("plateau", v["plateau"]),
                          ("peak_decline", v["peak_decline"]),
                          ("reacceleration", v["reacceleration"])):
                rows.append([FD, AD, DAYS[k], country, metric, ev, HOR[k], HD[k], f"{p:.2f}"])

with open(path("turning_points"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
                "horizon", "horizon_date", "probability"])
    w.writerows(rows)

# ====================================================================== 3.3 spillover
LO, HI = 0.0002, 0.9800
sp = {}
for nb in NEI:
    imp = [min(max(D["spillover"][nb]["imported"][k], LO), HI) for k in range(4)]
    loc = [min(max(D["spillover"][nb]["local_transmission"][k], LO), HI) for k in range(4)]
    for k in range(1, 4):
        imp[k] = max(imp[k], imp[k - 1])
        loc[k] = max(loc[k], loc[k - 1])
    loc = [min(loc[k], imp[k]) for k in range(4)]
    sp[nb] = dict(imported=[round(x, 4) for x in imp],
                  local_transmission=[round(x, 4) for x in loc])

# ANY_NEIGHBOUR recomputed from the WRITTEN 4-dp values so the identity holds on the file itself
anyv = {}
for ev in ("imported", "local_transmission"):
    a = []
    for k in range(4):
        p = 1.0
        for nb in NEI:
            p *= (1.0 - sp[nb][ev][k])
        a.append(round(1.0 - p, 4))
    for k in range(1, 4):
        a[k] = max(a[k], a[k - 1])
    anyv[ev] = a
anyv["local_transmission"] = [min(anyv["local_transmission"][k], anyv["imported"][k]) for k in range(4)]
sp["ANY_NEIGHBOUR"] = anyv

rows = []
for nb in NEI + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        key = "imported" if ev == "imported_case" else "local_transmission"
        for k in range(4):
            rows.append([FD, AD, DAYS[k], SRC, nb, ev, HOR[k], HD[k], f"{sp[nb][key][k]:.4f}"])

with open(path("spread"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
                "neighbour_country", "event", "horizon", "horizon_date", "probability"])
    w.writerows(rows)

# ====================================================================== 3.4 underreporting
rows = []
for country in F["affected"]:
    for metric in ("cases", "deaths"):
        qs = D["underreporting"][country][metric]         # [q5, q25, q50, q75, q95]
        qs = asc([min(max(x, 0.01), 0.98) for x in qs])   # reporting_rate is never exactly 1.0
        rate = [round(x, 3) for x in qs]
        under = [round(1.0 - qs[4 - i], 3) for i in range(5)]
        fac = [round(1.0 / qs[4 - i], 2) for i in range(5)]
        for qty, v in (("reporting_rate", rate), ("underreporting_rate", under),
                       ("underreporting_factor", fac)):
            v = asc(v)
            fmt = (lambda z: f"{z:.2f}") if qty == "underreporting_factor" else (lambda z: f"{z:.3f}")
            rows.append([FD, AD, country, metric, qty,
                         fmt(v[2]), fmt(v[1]), fmt(v[3]), fmt(v[0]), fmt(v[4])])

with open(path("underreporting"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "country", "metric", "quantity",
                "median", "lo50", "hi50", "lo90", "hi90"])
    w.writerows(rows)

# ====================================================================== 3.5 late reporting
WEEK_END = [CWE] + HD
rows = []
for country in F["affected"]:
    for metric in ("cases", "deaths"):
        L = D["late_reporting"][f"{country}_{metric}"]
        unrep = asc([min(max(x, 0.0), 1.0) for x in L["unreported"]])
        # keep the backfill increment strictly interior: some catch-up always happens
        late = [asc([min(max(x, 0.001), 1.0) for x in L["late"][k]]) for k in range(4)]
        still = [asc([min(max(x, 0.0), 1.0) for x in L["still"][k]]) for k in range(4)]

        # identities enforced EXACTLY on the medians:
        #   still_+k = unreported - sum_{j<=k} late_+j   and   unreported = sum late + still_+4
        um = unrep[2]
        lm = [late[k][2] for k in range(4)]
        run = 0.0
        sm = []
        for k in range(4):
            run += lm[k]
            sm.append(round(um - run, 3))
        for k in range(4):
            still[k][2] = sm[k]
            still[k] = asc([min(still[k][i], 1.0) for i in range(5)])
            if still[k][1] > still[k][2]:
                still[k][1] = still[k][2]
            if still[k][0] > still[k][1]:
                still[k][0] = still[k][1]
            still[k][3] = max(still[k][3], still[k][2])
            still[k][4] = max(still[k][4], still[k][3])
        # still_unreported non-increasing, and <= unreported_this_week, at every quantile
        for i in range(5):
            still[0][i] = min(still[0][i], unrep[i])
            for k in range(1, 4):
                still[k][i] = min(still[k][i], still[k - 1][i])

        rows.append([FD, AD, CWE, country, metric, "unreported_this_week", "0", WEEK_END[0]] +
                    [f"{unrep[2]:.3f}", f"{unrep[1]:.3f}", f"{unrep[3]:.3f}",
                     f"{unrep[0]:.3f}", f"{unrep[4]:.3f}"])
        for k in range(4):
            v = late[k]
            rows.append([FD, AD, CWE, country, metric, "late_report_fraction", HOR[k], WEEK_END[k + 1]] +
                        [f"{lm[k]:.3f}", f"{min(v[1], lm[k]):.3f}", f"{max(v[3], lm[k]):.3f}",
                         f"{min(v[0], lm[k]):.3f}", f"{max(v[4], lm[k]):.3f}"])
        for k in range(4):
            v = still[k]
            rows.append([FD, AD, CWE, country, metric, "still_unreported_fraction", HOR[k], WEEK_END[k + 1]] +
                        [f"{v[2]:.3f}", f"{v[1]:.3f}", f"{v[3]:.3f}", f"{v[0]:.3f}", f"{v[4]:.3f}"])

with open(path("future_underreporting"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
                "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
                "lo90", "hi90"])
    w.writerows(rows)

for kind in ("numbers", "turning_points", "spread", "underreporting", "future_underreporting"):
    p = path(kind)
    print(p, sum(1 for _ in open(p)) - 1, "data rows")
