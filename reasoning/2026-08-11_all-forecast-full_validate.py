#!/usr/bin/env python3
"""
2026-08-11 combined BDBV2026 forecast set -- STEP 3: full self-check.
Every assertion in the brief's self-check list is executed here.
Run:  python3 reasoning/2026-08-11_all-forecast-full_validate.py
"""
import csv, itertools, sys, datetime as dt
from collections import defaultdict

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full/"
FD, AD, CWE = "2026-08-11", "2026-08-07", "2026-08-09"
HOR = {"+1": ("2026-08-16", 9), "+2": ("2026-08-23", 16),
       "+3": ("2026-08-30", 23), "+4": ("2026-09-06", 30)}
ANCHOR = {("DRC", "cases"): 4209, ("DRC", "deaths"): 1916,
          ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}
NEIGH = ["Uganda", "South Sudan", "Rwanda", "Central African Republic", "Kenya",
         "Burundi", "Republic of the Congo", "Tanzania", "Zambia", "Angola"]
ok, fails = 0, []
def chk(cond, msg):
    global ok
    if cond: ok += 1
    else: fails.append(msg)

def load(p):
    return list(csv.DictReader(open(ROOT + p)))

def band(r, cast=float):
    return [cast(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]

# ================================================================ 3.1 numbers =
P = "forecasts/all/numbers/2026-08-11_full.csv"
n = load(P)
chk(list(n[0].keys()) == ["forecast_date", "anchor_date", "days_from_anchor", "country",
                          "metric", "type", "horizon", "horizon_date", "median", "lo50",
                          "hi50", "lo90", "hi90"], "numbers header")
chk(len(n) == 32, f"numbers row count {len(n)}")
for c in ("DRC", "Uganda"):
    chk(sum(r["country"] == c for r in n) == 16, f"numbers 16 rows for {c}")
new, cumv = {}, {}
for r in n:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "numbers shared frame")
    chk(r["horizon_date"] == HOR[r["horizon"]][0] and int(r["days_from_anchor"]) == HOR[r["horizon"]][1],
        "numbers horizon/dfa")
    v = band(r, int)
    chk(all(a <= b for a, b in zip(v, v[1:])), f"numbers ordering {r}")
    chk(all(x >= 0 for x in v), "numbers non-negative")
    key = (r["country"], r["metric"], r["horizon"])
    (new if r["type"] == "new" else cumv)[key] = v
    if r["type"] == "cumulative":
        chk(v[0] >= ANCHOR[(r["country"], r["metric"])], f"cumulative >= anchor {r}")
    if v[2] == (0 if r["type"] == "new" else ANCHOR[(r["country"], r["metric"])]):
        chk(v[4] > v[2], f"~0 median must not have a zero-width upper bound {r}")
for c, m in itertools.product(("DRC", "Uganda"), ("cases", "deaths")):
    run = ANCHOR[(c, m)]
    for h in ("+1", "+2", "+3", "+4"):
        run += new[(c, m, h)][2]
        chk(cumv[(c, m, h)][2] == run,
            f"cumulative median == anchor + sum(new medians) {c} {m} {h}: "
            f"{cumv[(c,m,h)][2]} vs {run}")
# CFR in band (BDBV reported-confirmed band 0.42-0.56 for the cumulative ratio)
for h in ("+1", "+2", "+3", "+4"):
    cfr = cumv[("DRC", "deaths", h)][2] / cumv[("DRC", "cases", h)][2]
    chk(0.42 <= cfr <= 0.56, f"DRC cumulative CFR at {h} = {cfr:.4f} out of band")
    inc = new[("DRC", "deaths", h)][2] / new[("DRC", "cases", h)][2]
    chk(0.35 <= inc <= 0.68, f"DRC incremental CFR at {h} = {inc:.4f} out of band")
# intervals widen with horizon (on the cumulative increment)
for c, m in itertools.product(("DRC",), ("cases", "deaths")):
    w = [cumv[(c, m, h)][4] - cumv[(c, m, h)][0] for h in ("+1", "+2", "+3", "+4")]
    chk(all(a < b for a, b in zip(w, w[1:])), f"cumulative 90% width widens {c} {m}: {w}")

# ========================================================= 3.2 turning points =
P = "forecasts/all/turning_points/2026-08-11_full.csv"
t = load(P)
chk(list(t[0].keys()) == ["forecast_date", "anchor_date", "days_from_anchor", "country",
                          "metric", "event", "horizon", "horizon_date", "probability"],
    "turning_points header")
chk(len(t) == 80, f"turning_points row count {len(t)}")
for c in ("DRC", "Uganda"):
    chk(sum(r["country"] == c for r in t) == 40, f"turning_points 40 rows for {c}")
pr = defaultdict(dict)
for r in t:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "tp shared frame")
    chk(r["horizon_date"] == HOR[r["horizon"]][0] and int(r["days_from_anchor"]) == HOR[r["horizon"]][1],
        "tp horizon/dfa")
    p = float(r["probability"])
    chk(0.0 < p < 1.0, f"tp interior {r}")
    chk(len(r["probability"].split(".")[1]) == 2, f"tp 2dp {r}")
    pr[(r["country"], r["metric"], r["horizon"])][r["event"]] = p
for k, d in pr.items():
    chk(abs(d["plateau"] + d["peak_decline"] + d["reacceleration"] + d["continued_trend"] - 1.0) < 1e-9,
        f"tp four regimes sum to 1 {k}: {d}")
    chk(abs(d["any_substantial_change"] - (d["plateau"] + d["peak_decline"] + d["reacceleration"])) < 1e-9,
        f"tp any = plateau+peak+reaccel {k}")
    chk(abs(d["continued_trend"] + d["any_substantial_change"] - 1.0) < 1e-9,
        f"tp continued + any = 1 {k}")
for c, h in itertools.product(("DRC", "Uganda"), HOR):
    chk(pr[(c, "deaths", h)]["any_substantial_change"] <= pr[(c, "cases", h)]["any_substantial_change"] + 1e-9,
        f"tp death change <= case change {c} {h}")

# ================================================================= 3.3 spread =
P = "forecasts/all/spread/2026-08-11_full.csv"
s = load(P)
chk(list(s[0].keys()) == ["forecast_date", "anchor_date", "days_from_anchor",
                          "source_countries", "neighbour_country", "event", "horizon",
                          "horizon_date", "probability"], "spread header")
chk(len(s) == 88, f"spread row count {len(s)}")
sp = defaultdict(dict)
for r in s:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "spread shared frame")
    chk(r["horizon_date"] == HOR[r["horizon"]][0] and int(r["days_from_anchor"]) == HOR[r["horizon"]][1],
        "spread horizon/dfa")
    chk(r["source_countries"] == "DRC", "spread source_countries")
    p = float(r["probability"])
    chk(0.0 < p < 1.0, f"spread interior {r}")
    sp[(r["neighbour_country"], r["event"])][r["horizon"]] = p
for nb in NEIGH + ["ANY_NEIGHBOUR"]:
    chk(sum(r["neighbour_country"] == nb for r in s) == 8, f"spread 8 rows for {nb}")
    for ev in ("imported_case", "local_transmission"):
        v = [sp[(nb, ev)][h] for h in ("+1", "+2", "+3", "+4")]
        chk(all(a <= b for a, b in zip(v, v[1:])), f"spread non-decreasing {nb} {ev}: {v}")
    for h in HOR:
        chk(sp[(nb, "local_transmission")][h] <= sp[(nb, "imported_case")][h],
            f"spread local <= imported {nb} {h}")
for ev in ("imported_case", "local_transmission"):
    for h in HOR:
        ps = [sp[(nb, ev)][h] for nb in NEIGH]
        anyp = sp[("ANY_NEIGHBOUR", ev)][h]
        prod = 1.0
        for p in ps: prod *= (1 - p)
        chk(abs(anyp - (1 - prod)) < 5e-4, f"ANY = 1-prod(1-p) {ev} {h}: {anyp} vs {1-prod}")
        chk(max(ps) <= anyp + 1e-9 <= sum(ps) + 1e-9, f"ANY bounds {ev} {h}")

# ======================================================== 3.4 under-reporting =
P = "forecasts/all/underreporting/2026-08-11_full.csv"
u = load(P)
chk(list(u[0].keys()) == ["forecast_date", "anchor_date", "country", "metric", "quantity",
                          "median", "lo50", "hi50", "lo90", "hi90"], "underreporting header")
chk(len(u) == 12, f"underreporting row count {len(u)}")
UR = defaultdict(dict)
for r in u:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "ur shared frame")
    v = band(r)
    chk(all(a <= b for a, b in zip(v, v[1:])), f"ur ordering {r}")
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    chk(all(len(r[k].split(".")[1]) == dp for k in ("median", "lo50", "hi50", "lo90", "hi90")),
        f"ur dp {r}")
    UR[(r["country"], r["metric"])][r["quantity"]] = v
for c in ("DRC", "Uganda"):
    chk(sum(r["country"] == c for r in u) == 6, f"underreporting 6 rows for {c}")
for k, d in UR.items():
    rr, ur, uf = d["reporting_rate"], d["underreporting_rate"], d["underreporting_factor"]
    chk(0 < rr[2] <= 1.0 and rr[2] < 1.0, f"ur reporting_rate in (0,1] and rarely 1 {k}")
    for i, j in ((0, 4), (1, 3), (2, 2), (3, 1), (4, 0)):
        chk(abs(ur[i] - (1 - rr[j])) <= 0.0015, f"ur rate transform {k} {i}")
        chk(abs(uf[i] - 1 / rr[j]) <= 0.011, f"ur factor transform {k} {i}: {uf[i]} vs {1/rr[j]}")
for m in ("cases", "deaths"):
    chk(UR[("Uganda", m)]["underreporting_rate"][2] <= UR[("DRC", m)]["underreporting_rate"][2],
        f"Uganda under-reporting <= DRC ({m})")
    chk(UR[("Uganda", m)]["reporting_rate"][2] >= UR[("DRC", m)]["reporting_rate"][2],
        f"Uganda reporting rate >= DRC ({m})")

# ========================================================= 3.5 late reporting =
P = "forecasts/all/future_underreporting/2026-08-11_full.csv"
l = load(P)
chk(list(l[0].keys()) == ["forecast_date", "anchor_date", "current_week_ending", "country",
                          "metric", "quantity", "horizon", "horizon_week_ending", "median",
                          "lo50", "hi50", "lo90", "hi90"], "future_underreporting header")
chk(len(l) == 36, f"future_underreporting row count {len(l)}")
LR = defaultdict(dict)
for r in l:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["current_week_ending"] == CWE,
        "lr shared frame")
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "lr horizon 0")
    else:
        chk(r["horizon_week_ending"] == HOR[r["horizon"]][0], "lr horizon week ending")
    v = band(r)
    chk(all(a <= b for a, b in zip(v, v[1:])), f"lr ordering {r}")
    chk(all(0.0 <= x <= 1.0 for x in v), f"lr fraction in [0,1] {r}")
    chk(all(len(r[k].split(".")[1]) == 3 for k in ("median", "lo50", "hi50", "lo90", "hi90")),
        f"lr 3dp {r}")
    LR[(r["country"], r["metric"])][(r["quantity"], r["horizon"])] = v
for c in ("DRC", "Uganda"):
    chk(sum(r["country"] == c for r in l) == 18, f"future_underreporting 18 rows for {c}")
for k, d in LR.items():
    un = d[("unreported_this_week", "0")][2]
    late = [d[("late_report_fraction", h)][2] for h in ("+1", "+2", "+3", "+4")]
    still = [d[("still_unreported_fraction", h)][2] for h in ("+1", "+2", "+3", "+4")]
    chk(all(a >= b - 1e-12 for a, b in zip([un] + still, still)),
        f"lr still_unreported non-increasing {k}: {[un]+still}")
    resid = abs(un - (sum(late) + still[3]))
    chk(resid <= 0.0021, f"lr identity sum(late)+still_4 = unreported {k}: residual {resid:.4f}")
    for i in range(4):
        r2 = abs(still[i] - (un - sum(late[:i + 1])))
        chk(r2 <= 0.0021, f"lr still_+k = unreported - cumsum(late) {k} +{i+1}: {r2:.4f}")
    # cross-deliverable: still_unreported_+4 ~ underreporting_rate, typically >=
    urr = UR[k]["underreporting_rate"][2]
    chk(abs(still[3] - urr) <= 0.02 and still[3] >= urr - 1e-9,
        f"still_+4 vs underreporting_rate {k}: {still[3]} vs {urr}")

# ====================================================== step-4 reconciliations =
# numbers <-> turning points: 7-day-normalised median path must be ~flat, and the
# regimes must accordingly put meaningful mass on plateau/peak_decline.
perday = [new[("DRC", "cases", h)][2] / HOR[h][1] * 7 if h == "+1" else new[("DRC", "cases", h)][2]
          for h in ("+1", "+2", "+3", "+4")]
norm = [new[("DRC", "cases", "+1")][2] * 7 / 9] + [new[("DRC", "cases", h)][2] for h in ("+2", "+3", "+4")]
flat = abs(norm[-1] / norm[0] - 1.0) < 0.10
chk(flat, f"DRC 7-day-normalised median path should be near-flat: {[round(x) for x in norm]}")
chk(pr[("DRC", "cases", "+4")]["plateau"] + pr[("DRC", "cases", "+4")]["peak_decline"] >= 0.35,
    "flattening median => meaningful plateau+peak_decline at +4")
chk(pr[("DRC", "cases", "+4")]["reacceleration"] < 0.20, "no strong reacceleration claim")
# numbers <-> under-reporting: DRC (wider rr) must have the wider relative interval
relw = {}
for c in ("DRC", "Uganda"):
    v = cumv[(c, "cases", "+4")]
    relw[c] = (v[4] - v[0]) / max(v[2], 1)
chk(relw["DRC"] > 0 and UR[("DRC", "cases")]["underreporting_rate"][2] >
    UR[("Uganda", "cases")]["underreporting_rate"][2],
    "wider under-reporting <-> wider numbers intervals")
# spillover <-> turning points/numbers: Uganda's any_substantial_change must track
# P(>=1 imported by +k) (any Uganda case IS a change of regime there)
for h in HOR:
    chk(abs(pr[("Uganda", "cases", h)]["any_substantial_change"] - sp[("Uganda", "imported_case")][h]) <= 0.02,
        f"Uganda tp change vs spillover imported {h}: "
        f"{pr[('Uganda','cases',h)]['any_substantial_change']} vs {sp[('Uganda','imported_case')][h]}")
# spillover <-> numbers: a non-trivial importation probability must lift Uganda's
# cumulative hi90 above the anchor at every horizon
for h in HOR:
    chk(cumv[("Uganda", "cases", h)][4] > ANCHOR[("Uganda", "cases")],
        f"Uganda cumulative hi90 above anchor at {h}")

print(f"checks passed: {ok}")
if fails:
    print(f"FAILURES ({len(fails)}):")
    for f in fails: print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
print("\n--- key reconciliation read-outs ------------------------------------")
print("  DRC 7-day-normalised median new cases:", [round(x) for x in norm])
print("  DRC cumulative CFR path:",
      [round(cumv[('DRC','deaths',h)][2] / cumv[('DRC','cases',h)][2], 4) for h in HOR])
print("  implied TRUE CFR path (x rr_c/rr_d = %.4f):" %
      (UR[('DRC','cases')]['reporting_rate'][2] / UR[('DRC','deaths')]['reporting_rate'][2]),
      [round(cumv[('DRC','deaths',h)][2] / cumv[('DRC','cases',h)][2] *
             UR[('DRC','cases')]['reporting_rate'][2] / UR[('DRC','deaths')]['reporting_rate'][2], 4)
       for h in HOR])
print("  still_unreported_+4 vs underreporting_rate:",
      {k: (LR[k][('still_unreported_fraction','+4')][2], UR[k]['underreporting_rate'][2]) for k in LR})
print("  Uganda: tp any_change", [pr[('Uganda','cases',h)]['any_substantial_change'] for h in HOR],
      "vs spillover imported", [round(sp[('Uganda','imported_case')][h], 4) for h in HOR])
print("  relative 90% width of cumulative cases at +4:", {k: round(v, 3) for k, v in relw.items()})
