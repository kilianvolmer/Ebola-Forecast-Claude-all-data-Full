#!/usr/bin/env python3
"""2026-09-01 combined forecast -- STEP 4: automated self-check of the five CSVs."""
import csv, os, json, math
from datetime import date

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FD = "2026-09-01"
AD = "2026-08-30"
CWE = "2026-08-30"
HD = ["2026-09-06", "2026-09-13", "2026-09-20", "2026-09-27"]
DAYS = ["7", "14", "21", "28"]
ANCH = dict(DRC=dict(cases=6100, deaths=2950), Uganda=dict(cases=20, deaths=2))
NB = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
      "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

FAIL = []
NCHK = 0


def chk(cond, msg):
    global NCHK
    NCHK += 1
    if not cond:
        FAIL.append(msg)


def load(sub):
    p = os.path.join(ROOT, "forecasts/all", sub, f"{FD}_full.csv")
    with open(p) as fh:
        r = list(csv.DictReader(fh))
        fh.seek(0)
        hdr = fh.readline().strip()
    return r, hdr, p


# ------------------------------------------------------------------ headers
EXP = {
 "numbers": "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90",
 "turning_points": "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability",
 "spread": "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability",
 "underreporting": "forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90",
 "future_underreporting": "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90",
}
DATA = {}
for k, h in EXP.items():
    rows, hdr, p = load(k)
    DATA[k] = rows
    chk(hdr == h, f"{k}: header mismatch\n  got {hdr}\n  exp {h}")

# --------------------------------------------------- shared frame identical
for k, rows in DATA.items():
    for r in rows:
        chk(r["forecast_date"] == FD, f"{k}: forecast_date {r['forecast_date']}")
        chk(r["anchor_date"] == AD, f"{k}: anchor_date {r['anchor_date']}")
        if "days_from_anchor" in r:
            i = int(r["horizon"][1:]) - 1
            chk(r["days_from_anchor"] == DAYS[i], f"{k}: days_from_anchor {r}")
        if "horizon_date" in r:
            i = int(r["horizon"][1:]) - 1
            chk(r["horizon_date"] == HD[i], f"{k}: horizon_date {r}")
        if "current_week_ending" in r:
            chk(r["current_week_ending"] == CWE, f"{k}: current_week_ending")
# reporting week ends Sunday
for d in [AD] + HD:
    chk(date.fromisoformat(d).weekday() == 6, f"{d} is not a Sunday")
for i, d in enumerate(HD):
    chk((date.fromisoformat(d) - date.fromisoformat(AD)).days == int(DAYS[i]),
        f"days_from_anchor mismatch at {d}")

# ================================================================== NUMBERS
N = DATA["numbers"]
for c in ("DRC", "Uganda"):
    sub = [r for r in N if r["country"] == c]
    chk(len(sub) == 16, f"numbers: {c} has {len(sub)} rows, expected 16")
    for metric in ("cases", "deaths"):
        a = ANCH[c][metric]
        run = a
        for i in range(4):
            nw = [r for r in sub if r["metric"] == metric and r["type"] == "new"
                  and r["horizon"] == f"+{i+1}"][0]
            cu = [r for r in sub if r["metric"] == metric and r["type"] == "cumulative"
                  and r["horizon"] == f"+{i+1}"][0]
            for r in (nw, cu):
                v = [int(r[x]) for x in ("lo90", "lo50", "median", "hi50", "hi90")]
                chk(v == sorted(v), f"numbers: order {c} {metric} {r['type']} +{i+1}: {v}")
                chk(all(x >= 0 for x in v), f"numbers: negative {c} {metric} {r['type']}")
            run += int(nw["median"])
            chk(run == int(cu["median"]),
                f"numbers: cumulative != anchor + sum(new) {c} {metric} +{i+1}: {run} vs {cu['median']}")
            chk(int(cu["lo90"]) >= a, f"numbers: cumulative lo90 < anchor {c} {metric} +{i+1}")
        # intervals widen with horizon (cumulative 90% width)
        w = []
        for i in range(4):
            cu = [r for r in sub if r["metric"] == metric and r["type"] == "cumulative"
                  and r["horizon"] == f"+{i+1}"][0]
            w.append(int(cu["hi90"]) - int(cu["lo90"]))
        chk(all(w[i] <= w[i + 1] for i in range(3)),
            f"numbers: 90% width not widening {c} {metric}: {w}")
        # non-collapse of a ~0 median upper bound
        cu4 = [r for r in sub if r["metric"] == metric and r["type"] == "cumulative"
               and r["horizon"] == "+4"][0]
        chk(int(cu4["hi90"]) > a, f"numbers: {c} {metric} +4 cumulative hi90 collapsed to anchor")
# CFR in band
for i in range(4):
    cc = int([r for r in N if r["country"] == "DRC" and r["metric"] == "cases"
              and r["type"] == "cumulative" and r["horizon"] == f"+{i+1}"][0]["median"])
    cd = int([r for r in N if r["country"] == "DRC" and r["metric"] == "deaths"
              and r["type"] == "cumulative" and r["horizon"] == f"+{i+1}"][0]["median"])
    nc = int([r for r in N if r["country"] == "DRC" and r["metric"] == "cases"
              and r["type"] == "new" and r["horizon"] == f"+{i+1}"][0]["median"])
    nd = int([r for r in N if r["country"] == "DRC" and r["metric"] == "deaths"
              and r["type"] == "new" and r["horizon"] == f"+{i+1}"][0]["median"])
    chk(0.42 <= cd / cc <= 0.58, f"numbers: cumulative CFR out of band at +{i+1}: {cd/cc:.3f}")
    chk(0.42 <= nd / nc <= 0.66, f"numbers: incident CFR out of band at +{i+1}: {nd/nc:.3f}")

# =========================================================== TURNING POINTS
T = DATA["turning_points"]
for c in ("DRC", "Uganda"):
    sub = [r for r in T if r["country"] == c]
    chk(len(sub) == 40, f"turning: {c} has {len(sub)} rows, expected 40")
    for metric in ("cases", "deaths"):
        for i in range(4):
            g = {r["event"]: float(r["probability"]) for r in sub
                 if r["metric"] == metric and r["horizon"] == f"+{i+1}"}
            chk(len(g) == 5, f"turning: {c} {metric} +{i+1} has {len(g)} events")
            s = g["continued_trend"] + g["plateau"] + g["peak_decline"] + g["reacceleration"]
            chk(abs(s - 1.0) < 1e-9, f"turning: regimes sum {s} for {c} {metric} +{i+1}")
            chk(abs(g["continued_trend"] + g["any_substantial_change"] - 1.0) < 1e-9,
                f"turning: ct+asc != 1 for {c} {metric} +{i+1}")
            chk(abs(g["any_substantial_change"]
                    - (g["plateau"] + g["peak_decline"] + g["reacceleration"])) < 1e-9,
                f"turning: asc != sum of three for {c} {metric} +{i+1}")
            for e, v in g.items():
                chk(0.0 < v < 1.0, f"turning: non-interior {e}={v} for {c} {metric} +{i+1}")
    for i in range(4):
        ac = float([r for r in sub if r["metric"] == "cases" and r["horizon"] == f"+{i+1}"
                    and r["event"] == "any_substantial_change"][0]["probability"])
        ad = float([r for r in sub if r["metric"] == "deaths" and r["horizon"] == f"+{i+1}"
                    and r["event"] == "any_substantial_change"][0]["probability"])
        chk(ad <= ac + 1e-9, f"turning: death change {ad} > case change {ac} for {c} +{i+1}")

# ================================================================== SPREAD
S = DATA["spread"]
for r in S:
    chk(r["source_countries"] == "DRC;Uganda", "spread: source_countries")
for nb in NB + ["ANY_NEIGHBOUR"]:
    sub = [r for r in S if r["neighbour_country"] == nb]
    chk(len(sub) == 8, f"spread: {nb} has {len(sub)} rows, expected 8")
    for ev in ("imported_case", "local_transmission"):
        v = [float([r for r in sub if r["event"] == ev
                    and r["horizon"] == f"+{i+1}"][0]["probability"]) for i in range(4)]
        chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(3)),
            f"spread: {nb} {ev} not non-decreasing: {v}")
        chk(all(0.0 < x < 1.0 for x in v), f"spread: {nb} {ev} non-interior: {v}")
    imp = [float([r for r in sub if r["event"] == "imported_case"
                  and r["horizon"] == f"+{i+1}"][0]["probability"]) for i in range(4)]
    loc = [float([r for r in sub if r["event"] == "local_transmission"
                  and r["horizon"] == f"+{i+1}"][0]["probability"]) for i in range(4)]
    chk(all(loc[i] <= imp[i] + 1e-12 for i in range(4)),
        f"spread: {nb} local > imported: {loc} {imp}")
for ev in ("imported_case", "local_transmission"):
    for i in range(4):
        ps = [float([r for r in S if r["neighbour_country"] == nb and r["event"] == ev
                     and r["horizon"] == f"+{i+1}"][0]["probability"]) for nb in NB]
        any_ = float([r for r in S if r["neighbour_country"] == "ANY_NEIGHBOUR"
                      and r["event"] == ev and r["horizon"] == f"+{i+1}"][0]["probability"])
        prod = 1.0
        for p in ps:
            prod *= (1 - p)
        chk(abs(any_ - (1 - prod)) < 5e-4,
            f"spread: ANY != 1-prod for {ev} +{i+1}: {any_} vs {1-prod}")
        chk(max(ps) <= any_ + 1e-9, f"spread: max > ANY for {ev} +{i+1}")
        chk(any_ <= sum(ps) + 1e-9, f"spread: ANY > sum for {ev} +{i+1}")

# ========================================================== UNDERREPORTING
U = DATA["underreporting"]
UR = {}
for c in ("DRC", "Uganda"):
    sub = [r for r in U if r["country"] == c]
    chk(len(sub) == 6, f"underreporting: {c} has {len(sub)} rows, expected 6")
    for metric in ("cases", "deaths"):
        g = {r["quantity"]: r for r in sub if r["metric"] == metric}
        chk(set(g) == {"reporting_rate", "underreporting_rate", "underreporting_factor"},
            f"underreporting: quantities {c} {metric}")
        for qn, r in g.items():
            v = [float(r[x]) for x in ("lo90", "lo50", "median", "hi50", "hi90")]
            chk(v == sorted(v), f"underreporting: order {c} {metric} {qn}: {v}")
        rate = [float(g["reporting_rate"][x]) for x in ("lo90", "lo50", "median", "hi50", "hi90")]
        und = [float(g["underreporting_rate"][x]) for x in ("lo90", "lo50", "median", "hi50", "hi90")]
        fac = [float(g["underreporting_factor"][x]) for x in ("lo90", "lo50", "median", "hi50", "hi90")]
        chk(all(0 < x <= 1 for x in rate), f"underreporting: rate range {c} {metric}")
        chk(rate[4] < 1.0, f"underreporting: reporting_rate hi90 == 1.0 for {c} {metric}")
        for i in range(5):
            chk(abs(und[i] - (1 - rate[4 - i])) <= 0.0015,
                f"underreporting: 1-rate transform {c} {metric} q{i}: {und[i]} vs {1-rate[4-i]}")
            chk(abs(fac[i] - 1.0 / rate[4 - i]) <= 0.02,
                f"underreporting: 1/rate transform {c} {metric} q{i}: {fac[i]} vs {1/rate[4-i]}")
        UR[(c, metric)] = (rate, und)
for metric in ("cases", "deaths"):
    for i in range(5):
        chk(UR[("Uganda", metric)][1][i] <= UR[("DRC", metric)][1][i] + 1e-9,
            f"underreporting: Uganda underreporting > DRC at q{i} for {metric}")

# ========================================================== LATE REPORTING
L = DATA["future_underreporting"]
for c in ("DRC", "Uganda"):
    sub = [r for r in L if r["country"] == c]
    chk(len(sub) == 18, f"late: {c} has {len(sub)} rows, expected 18")
    for metric in ("cases", "deaths"):
        m = [r for r in sub if r["metric"] == metric]
        un = [r for r in m if r["quantity"] == "unreported_this_week"]
        chk(len(un) == 1 and un[0]["horizon"] == "0", f"late: unreported_this_week {c} {metric}")
        chk(un[0]["horizon_week_ending"] == CWE, f"late: horizon_week_ending h0 {c} {metric}")
        lat = [[r for r in m if r["quantity"] == "late_report_fraction"
                and r["horizon"] == f"+{i+1}"][0] for i in range(4)]
        sti = [[r for r in m if r["quantity"] == "still_unreported_fraction"
                and r["horizon"] == f"+{i+1}"][0] for i in range(4)]
        for r in [un[0]] + lat + sti:
            v = [float(r[x]) for x in ("lo90", "lo50", "median", "hi50", "hi90")]
            chk(v == sorted(v), f"late: order {c} {metric} {r['quantity']} {r['horizon']}: {v}")
            chk(all(0.0 <= x <= 1.0 for x in v), f"late: range {c} {metric} {r['quantity']}")
        u = float(un[0]["median"])
        lv = [float(r["median"]) for r in lat]
        sv = [float(r["median"]) for r in sti]
        for i in range(4):
            chk(abs(sv[i] - (u - sum(lv[:i + 1]))) < 1e-9,
                f"late: still_+{i+1} identity {c} {metric}: {sv[i]} vs {u - sum(lv[:i+1])}")
        chk(abs(u - (sum(lv) + sv[3])) < 1e-9, f"late: sum identity {c} {metric}")
        chk(all(sv[i] >= sv[i + 1] - 1e-12 for i in range(3)),
            f"late: still_unreported not non-increasing {c} {metric}: {sv}")
        # cross-deliverable: still_+4 same order as, and >=, underreporting_rate
        ur_med = UR[(c, metric)][1][2]
        chk(sv[3] >= ur_med - 1e-9,
            f"late: still_+4 {sv[3]} < underreporting_rate {ur_med} for {c} {metric}")
        chk(sv[3] <= 3 * ur_med, f"late: still_+4 not same order as underreporting_rate {c} {metric}")

# ============================ Step-4 cross-deliverable coherence, numerically
def num(c, metric, typ, i):
    return int([r for r in N if r["country"] == c and r["metric"] == metric
                and r["type"] == typ and r["horizon"] == f"+{i+1}"][0]["median"])
new_c = [num("DRC", "cases", "new", i) for i in range(4)]
chk(new_c[3] < new_c[0], "coherence: DRC weekly-new median is not declining")
pd4 = float([r for r in T if r["country"] == "DRC" and r["metric"] == "cases"
             and r["event"] == "peak_decline" and r["horizon"] == "+4"][0]["probability"])
re4 = float([r for r in T if r["country"] == "DRC" and r["metric"] == "cases"
             and r["event"] == "reacceleration" and r["horizon"] == "+4"][0]["probability"])
chk(pd4 > re4, "coherence: declining median but peak_decline <= reacceleration at +4")
ct1 = float([r for r in T if r["country"] == "DRC" and r["metric"] == "cases"
             and r["event"] == "continued_trend" and r["horizon"] == "+1"][0]["probability"])
chk(ct1 > 0.8, "coherence: continued_trend at +1 should dominate (<1 generation elapsed)")
uga_re = float([r for r in T if r["country"] == "Uganda" and r["metric"] == "cases"
                and r["event"] == "reacceleration" and r["horizon"] == "+4"][0]["probability"])
uga_hi = int([r for r in N if r["country"] == "Uganda" and r["metric"] == "cases"
              and r["type"] == "cumulative" and r["horizon"] == "+4"][0]["hi90"])
chk(uga_re > 0.0 and uga_hi > 20,
    "coherence: Uganda reacceleration probability not reflected in the numbers upside")
ss = float([r for r in S if r["neighbour_country"] == "South Sudan"
            and r["event"] == "imported_case" and r["horizon"] == "+4"][0]["probability"])
others = max(float([r for r in S if r["neighbour_country"] == nb
                    and r["event"] == "imported_case" and r["horizon"] == "+4"][0]["probability"])
             for nb in NB if nb != "South Sudan")
chk(ss > others, "coherence: South Sudan should carry the highest importation risk")

print(f"{NCHK} checks run, {len(FAIL)} failures")
for f in FAIL:
    print("  FAIL:", f)
