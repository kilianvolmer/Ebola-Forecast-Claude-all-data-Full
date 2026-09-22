#!/usr/bin/env python3
"""Self-check for the five CSVs of the 2026-09-22 combined BDBV forecast."""
import csv, json, os, math, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FD, AD = "2026-09-22", "2026-09-19"
CWE = "2026-09-20"
A_C, A_D, U_C, U_D = 7672, 3699, 20, 2
HOR = {"+1": ("2026-09-27", 8), "+2": ("2026-10-04", 15), "+3": ("2026-10-11", 22), "+4": ("2026-10-18", 29)}
NEIGH = ["South Sudan", "Rwanda", "Republic of the Congo", "Central African Republic",
         "Kenya", "Burundi", "Tanzania", "Zambia", "Angola"]
OK, BAD = [], []
def chk(cond, msg):
    (OK if cond else BAD).append(msg)

def load(sub):
    p = os.path.join(ROOT, "forecasts", "all", sub, "%s_full.csv" % FD)
    with open(p) as fh:
        r = list(csv.DictReader(fh))
        fh.seek(0)
        hdr = fh.readline().strip()
    return r, hdr

# ---------------------------------------------------------------- 3.1 numbers
N, hdr = load("numbers")
chk(hdr == "forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,horizon_date,median,lo50,hi50,lo90,hi90",
    "numbers header")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in N if r["country"] == c) == 16, "numbers 16 rows for %s" % c)
for r in N:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "numbers frame fields")
    hd, dd = HOR[r["horizon"]]
    chk(r["horizon_date"] == hd and int(r["days_from_anchor"]) == dd, "numbers horizon mapping")
    v = [int(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
    chk(v == sorted(v), "numbers ordering %s %s %s %s" % (r["country"], r["metric"], r["type"], r["horizon"]))
    chk(all(x >= 0 for x in v), "numbers non-negative")
for hz, (hd, dd) in HOR.items():
    chk(dt.date.fromisoformat(hd).weekday() == 6, "%s is a Sunday" % hd)
    chk((dt.date.fromisoformat(hd) - dt.date.fromisoformat(AD)).days == dd, "%s days_from_anchor" % hz)

def get(rows, **kw):
    return [r for r in rows if all(r[k] == v for k, v in kw.items())]

for cty, ac, ad_ in (("DRC", A_C, A_D), ("Uganda", U_C, U_D)):
    for metric, anchor in (("cases", ac), ("deaths", ad_)):
        run = anchor
        prevw = -1
        for hz in ("+1", "+2", "+3", "+4"):
            new = int(get(N, country=cty, metric=metric, type="new", horizon=hz)[0]["median"])
            cum = get(N, country=cty, metric=metric, type="cumulative", horizon=hz)[0]
            run += new
            chk(int(cum["median"]) == run, "%s %s cumulative = anchor + sum(new) at %s" % (cty, metric, hz))
            chk(int(cum["lo90"]) >= anchor, "%s %s cumulative lo90 >= anchor" % (cty, metric))
            chk(int(cum["hi90"]) > anchor, "%s %s cumulative hi90 not collapsed" % (cty, metric))
            w = int(cum["hi90"]) - int(cum["lo90"])
            if cty == "DRC":
                chk(w > prevw, "DRC %s cumulative 90%% width widens at %s" % (metric, hz))
            prevw = w
            nn = get(N, country=cty, metric=metric, type="new", horizon=hz)[0]
            chk(int(nn["hi90"]) >= 1, "%s %s weekly-new hi90 not collapsed to zero" % (cty, metric))

for hz in ("+1", "+2", "+3", "+4"):
    nc = int(get(N, country="DRC", metric="cases", type="new", horizon=hz)[0]["median"])
    nd = int(get(N, country="DRC", metric="deaths", type="new", horizon=hz)[0]["median"])
    chk(0.36 <= nd / nc <= 0.64, "DRC incident death:case in band at %s (%.3f)" % (hz, nd / nc))
    cc = int(get(N, country="DRC", metric="cases", type="cumulative", horizon=hz)[0]["median"])
    cd = int(get(N, country="DRC", metric="deaths", type="cumulative", horizon=hz)[0]["median"])
    chk(0.44 <= cd / cc <= 0.52, "DRC cumulative CFR in band at %s (%.4f)" % (hz, cd / cc))

# ---------------------------------------------------------------- 3.2 turning points
T, hdr = load("turning_points")
chk(hdr == "forecast_date,anchor_date,days_from_anchor,country,metric,event,horizon,horizon_date,probability",
    "turning_points header")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in T if r["country"] == c) == 40, "turning_points 40 rows for %s" % c)
for r in T:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "tp frame fields")
    hd, dd = HOR[r["horizon"]]
    chk(r["horizon_date"] == hd and int(r["days_from_anchor"]) == dd, "tp horizon mapping")
    p = float(r["probability"])
    chk(0.0 < p < 1.0, "tp interior %s %s %s %s (%.2f)" % (r["country"], r["metric"], r["event"], r["horizon"], p))
    chk(len(r["probability"].split(".")[1]) == 2, "tp 2 dp")
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for hz in HOR:
            g = {r["event"]: float(r["probability"]) for r in get(T, country=c, metric=m, horizon=hz)}
            s = g["continued_trend"] + g["plateau"] + g["peak_decline"] + g["reacceleration"]
            chk(abs(s - 1.0) < 1e-9, "tp regimes sum to 1 (%s %s %s: %.4f)" % (c, m, hz, s))
            chk(abs(g["continued_trend"] + g["any_substantial_change"] - 1.0) < 1e-9,
                "tp continued + any = 1 (%s %s %s)" % (c, m, hz))
            chk(abs(g["any_substantial_change"] - (g["plateau"] + g["peak_decline"] + g["reacceleration"])) < 1e-9,
                "tp any = plateau+peak+reaccel (%s %s %s)" % (c, m, hz))
    for hz in HOR:
        pc = float(get(T, country=c, metric="cases", event="any_substantial_change", horizon=hz)[0]["probability"])
        pd_ = float(get(T, country=c, metric="deaths", event="any_substantial_change", horizon=hz)[0]["probability"])
        chk(pd_ <= pc + 1e-9, "tp death change <= case change (%s %s: %.2f vs %.2f)" % (c, hz, pd_, pc))

# ---------------------------------------------------------------- 3.3 spillover
S, hdr = load("spread")
chk(hdr == "forecast_date,anchor_date,days_from_anchor,source_countries,neighbour_country,event,horizon,horizon_date,probability",
    "spread header")
for n in NEIGH:
    chk(sum(1 for r in S if r["neighbour_country"] == n) == 8, "spread 8 rows for %s" % n)
chk(sum(1 for r in S if r["neighbour_country"] == "ANY_NEIGHBOUR") == 8, "spread 8 ANY_NEIGHBOUR rows")
chk(all(r["source_countries"] == "DRC;Uganda" for r in S), "spread source_countries")
for r in S:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "spread frame fields")
    hd, dd = HOR[r["horizon"]]
    chk(r["horizon_date"] == hd and int(r["days_from_anchor"]) == dd, "spread horizon mapping")
    p = float(r["probability"])
    chk(0.0 < p < 1.0, "spread interior")
for n in NEIGH + ["ANY_NEIGHBOUR"]:
    for ev in ("imported_case", "local_transmission"):
        seq = [float(get(S, neighbour_country=n, event=ev, horizon=h)[0]["probability"]) for h in ("+1", "+2", "+3", "+4")]
        chk(all(b >= a for a, b in zip(seq, seq[1:])), "spread non-decreasing %s %s" % (n, ev))
    for h in HOR:
        i = float(get(S, neighbour_country=n, event="imported_case", horizon=h)[0]["probability"])
        l = float(get(S, neighbour_country=n, event="local_transmission", horizon=h)[0]["probability"])
        chk(l <= i, "spread local <= imported %s %s" % (n, h))
for ev in ("imported_case", "local_transmission"):
    for h in HOR:
        ps = [float(get(S, neighbour_country=n, event=ev, horizon=h)[0]["probability"]) for n in NEIGH]
        anyp = float(get(S, neighbour_country="ANY_NEIGHBOUR", event=ev, horizon=h)[0]["probability"])
        prod = 1.0
        for p in ps:
            prod *= (1 - p)
        chk(abs(anyp - round(1 - prod, 4)) < 1e-9, "spread ANY = 1-prod(1-p) %s %s" % (ev, h))
        chk(max(ps) <= anyp <= sum(ps) + 1e-12, "spread max <= ANY <= sum %s %s" % (ev, h))

# ---------------------------------------------------------------- 3.4 underreporting
Uq, hdr = load("underreporting")
chk(hdr == "forecast_date,anchor_date,country,metric,quantity,median,lo50,hi50,lo90,hi90", "underreporting header")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in Uq if r["country"] == c) == 6, "underreporting 6 rows for %s" % c)
for r in Uq:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, "underreporting frame fields")
    v = [float(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
    chk(v == sorted(v), "underreporting ordering %s %s %s" % (r["country"], r["metric"], r["quantity"]))
COLS = ("median", "lo50", "hi50", "lo90", "hi90")
MIR = {"median": "median", "lo50": "hi50", "hi50": "lo50", "lo90": "hi90", "hi90": "lo90"}
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        rate = get(Uq, country=c, metric=m, quantity="reporting_rate")[0]
        ur = get(Uq, country=c, metric=m, quantity="underreporting_rate")[0]
        fa = get(Uq, country=c, metric=m, quantity="underreporting_factor")[0]
        for col in COLS:
            chk(abs(float(ur[col]) - round(1 - float(rate[MIR[col]]), 3)) < 1.1e-3,
                "underreporting 1-rate coherence %s %s %s" % (c, m, col))
            chk(abs(float(fa[col]) - round(1 / float(rate[MIR[col]]), 2)) < 1.1e-2,
                "underreporting 1/rate coherence %s %s %s" % (c, m, col))
        chk(float(rate["hi90"]) < 1.0, "reporting_rate hi90 < 1 (%s %s)" % (c, m))
for m in ("cases", "deaths"):
    du = get(Uq, country="DRC", metric=m, quantity="underreporting_rate")[0]
    uu = get(Uq, country="Uganda", metric=m, quantity="underreporting_rate")[0]
    for col in COLS:
        chk(float(uu[col]) <= float(du[col]), "Uganda underreporting <= DRC (%s %s)" % (m, col))

# ---------------------------------------------------------------- 3.5 late reporting
L, hdr = load("future_underreporting")
chk(hdr == "forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,horizon_week_ending,median,lo50,hi50,lo90,hi90",
    "future_underreporting header")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in L if r["country"] == c) == 18, "late 18 rows for %s" % c)
for r in L:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["current_week_ending"] == CWE,
        "late frame fields")
    v = [float(r[k]) for k in ("lo90", "lo50", "median", "hi50", "hi90")]
    chk(v == sorted(v), "late ordering %s %s %s %s" % (r["country"], r["metric"], r["quantity"], r["horizon"]))
    chk(all(0.0 <= x <= 1.0 for x in v), "late fractions in [0,1]")
    if r["quantity"] != "unreported_this_week":
        chk(r["horizon_week_ending"] == HOR[r["horizon"]][0], "late horizon_week_ending")
    else:
        chk(r["horizon"] == "0" and r["horizon_week_ending"] == CWE, "late horizon 0")
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        u = float(get(L, country=c, metric=m, quantity="unreported_this_week")[0]["median"])
        late = [float(get(L, country=c, metric=m, quantity="late_report_fraction", horizon=h)[0]["median"])
                for h in ("+1", "+2", "+3", "+4")]
        still = [float(get(L, country=c, metric=m, quantity="still_unreported_fraction", horizon=h)[0]["median"])
                 for h in ("+1", "+2", "+3", "+4")]
        chk(abs(sum(late) + still[3] - u) < 1e-9, "late identity sum(late)+still4 = unrep (%s %s)" % (c, m))
        run = u
        for i in range(4):
            run = round(run - late[i], 3)
            chk(abs(still[i] - run) < 1e-9, "late still_k = unrep - cumsum(late) (%s %s +%d)" % (c, m, i + 1))
        chk(all(b <= a for a, b in zip(still, still[1:])), "late still non-increasing (%s %s)" % (c, m))
        chk(all(s <= u for s in still), "late still <= unreported (%s %s)" % (c, m))
        chk(all(b <= a for a, b in zip(late, late[1:])), "late increments decay (%s %s)" % (c, m))
        # Step-4: still_unreported_+4 same order as and >= underreporting_rate, every quantile
        ur = get(Uq, country=c, metric=m, quantity="underreporting_rate")[0]
        s4 = get(L, country=c, metric=m, quantity="still_unreported_fraction", horizon="+4")[0]
        for col in COLS:
            chk(float(s4[col]) >= float(ur[col]) - 1e-9,
                "still_+4 >= underreporting_rate (%s %s %s: %.3f vs %.3f)" % (c, m, col, float(s4[col]), float(ur[col])))

# ---------------------------------------------------------------- shared-frame identity
frames = {}
for sub, cols in (("numbers", ("forecast_date", "anchor_date", "days_from_anchor", "horizon", "horizon_date")),
                  ("turning_points", ("forecast_date", "anchor_date", "days_from_anchor", "horizon", "horizon_date")),
                  ("spread", ("forecast_date", "anchor_date", "days_from_anchor", "horizon", "horizon_date"))):
    rows, _ = load(sub)
    frames[sub] = sorted({tuple(r[c] for c in cols) for r in rows})
chk(frames["numbers"] == frames["turning_points"] == frames["spread"],
    "shared-frame columns identical across numbers / turning_points / spread")

# ---------------------------------------------------------------- anchors trace to repo
import csv as _csv
last = None
with open(os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")) as fh:
    for r in _csv.DictReader(fh):
        if r["national_cumulative_confirmed_cases"]:
            last = r
chk(last["date"] == "2026-09-18" and int(last["national_cumulative_confirmed_cases"]) == 7614
    and int(last["national_cumulative_confirmed_deaths"]) == 3676, "DRC CSV last day 2026-09-18 7614/3676")
sp = json.load(open(os.path.join(ROOT, "data", "spread-summaries", "spread_summary.json")))
drc = [x for x in sp if x.get("location") == "DRC" and x.get("location_level") == "country"][0]
chk("7,672 confirmed cases and 3,699 confirmed deaths" in drc["spread_description"],
    "anchor 7,672 / 3,699 traces to INSP SitRep N.128 in spread_summary.json")
ug = None
with open(os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")) as fh:
    for r in _csv.DictReader(fh):
        ug = r
chk(int(ug["cumulative_confirmed_cases"]) == 20 and int(ug["cumulative_deaths"]) == 2,
    "Uganda anchor 20 / 2 traces to the MoH dashboard snapshot")

print("PASS %d   FAIL %d" % (len(OK), len(BAD)))
for m in BAD:
    print("  FAIL:", m)
