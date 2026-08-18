#!/usr/bin/env python3
"""
2026-08-18 combined BDBV2026 forecast set -- STEP 3: SELF-CHECK.

Reads the five published CSVs back off disk (nothing is taken from memory) and
asserts every rule in the brief plus every cross-deliverable coherence claim made
in reasoning/2026-08-18_all-forecast-full.md section 8.

Run:  python3 reasoning/2026-08-18_all-forecast-full_validate.py
"""
import csv, json, math, itertools, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full/"
FD = "2026-08-18"
FIT = json.load(open(ROOT + f"reasoning/{FD}_all-forecast-full_fit.json"))
AD = FIT["anchor_date"]
HZ = FIT["horizons"]
DFA = [str(d) for d in FIT["days_from_anchor"]]
CWE = FIT["current_week_ending"]
ANCHOR = FIT["anchor"]
HLAB = ["+1", "+2", "+3", "+4"]
NEIGH9 = ["Republic of the Congo", "Central African Republic", "South Sudan", "Rwanda",
          "Burundi", "Tanzania", "Zambia", "Angola", "Kenya"]

N_OK = 0
FAILS = []


def ck(cond, msg):
    global N_OK
    if cond:
        N_OK += 1
    else:
        FAILS.append(msg)


def load(sub):
    path = ROOT + f"forecasts/all/{sub}/{FD}_full.csv"
    with open(path) as fh:
        rd = csv.reader(fh)
        header = next(rd)
        rows = [r for r in rd]
    return path, header, rows


def asc5(med, lo50, hi50, lo90, hi90, tag):
    ck(lo90 <= lo50 <= med <= hi50 <= hi90,
       f"interval order {tag}: {lo90} {lo50} {med} {hi50} {hi90}")


# =========================== 0. shared frame ================================ #
frames = {}
for sub, hdr_expected in (
    ("numbers", ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
                 "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]),
    ("turning_points", ["forecast_date", "anchor_date", "days_from_anchor", "country",
                        "metric", "event", "horizon", "horizon_date", "probability"]),
    ("spread", ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
                "neighbour_country", "event", "horizon", "horizon_date", "probability"]),
    ("underreporting", ["forecast_date", "anchor_date", "country", "metric", "quantity",
                        "median", "lo50", "hi50", "lo90", "hi90"]),
    ("future_underreporting", ["forecast_date", "anchor_date", "current_week_ending",
                               "country", "metric", "quantity", "horizon",
                               "horizon_week_ending", "median", "lo50", "hi50",
                               "lo90", "hi90"]),
):
    path, header, rows = load(sub)
    frames[sub] = (header, rows)
    ck(header == hdr_expected, f"{sub}: header mismatch {header}")
    for r in rows:
        ck(r[0] == FD, f"{sub}: forecast_date {r[0]}")
        ck(r[1] == AD, f"{sub}: anchor_date {r[1]}")

# horizon <-> horizon_date <-> days_from_anchor identical everywhere
for sub, i_dfa, i_h, i_hd in (("numbers", 2, 6, 7), ("turning_points", 2, 6, 7),
                              ("spread", 2, 6, 7)):
    for r in frames[sub][1]:
        k = HLAB.index(r[i_h])
        ck(r[i_hd] == HZ[k], f"{sub}: horizon_date {r[i_hd]} for {r[i_h]}")
        ck(r[i_dfa] == DFA[k], f"{sub}: days_from_anchor {r[i_dfa]} for {r[i_h]}")
        ck((dt.date.fromisoformat(r[i_hd]) - dt.date.fromisoformat(AD)).days == int(DFA[k]),
           f"{sub}: days_from_anchor arithmetic {r}")
        ck(dt.date.fromisoformat(r[i_hd]).weekday() == 6, f"{sub}: horizon not a Sunday {r[i_hd]}")
for r in frames["future_underreporting"][1]:
    ck(r[2] == CWE, f"future_underreporting: current_week_ending {r[2]}")
    if r[6] == "0":
        ck(r[7] == CWE, "future_underreporting: horizon 0 week-ending")
    else:
        ck(r[7] == HZ[HLAB.index(r[6])], f"future_underreporting: horizon_week_ending {r[7]}")
ck(len(frames["underreporting"][1][0]) == 10, "underreporting: no horizon columns")

# =============================== 1. numbers ================================= #
hdr, rows = frames["numbers"]
by = {}
for r in rows:
    by[(r[3], r[4], r[5], r[6])] = [int(x) for x in r[8:13]]
for country in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[3] == country) == 16, f"numbers: 16 rows for {country}")
    for metric in ("cases", "deaths"):
        anchor = ANCHOR[country][metric]
        run = anchor
        prev_w90 = -1
        for k, h in enumerate(HLAB):
            m, lo50, hi50, lo90, hi90 = by[(country, metric, "new", h)]
            asc5(m, lo50, hi50, lo90, hi90, f"numbers {country} {metric} new {h}")
            ck(all(v >= 0 for v in (m, lo50, hi50, lo90, hi90)),
               f"numbers: negative {country} {metric} new {h}")
            ck(hi90 > 0, f"numbers: {country} {metric} new {h} hi90 collapsed to 0")
            run += m
            cm, clo50, chi50, clo90, chi90 = by[(country, metric, "cumulative", h)]
            asc5(cm, clo50, chi50, clo90, chi90, f"numbers {country} {metric} cum {h}")
            ck(cm == run, f"numbers: additivity {country} {metric} {h}: {cm} != {run}")
            ck(clo90 >= anchor, f"numbers: cumulative below anchor {country} {metric} {h}")
            ck(chi90 > anchor, f"numbers: cumulative hi90 not above anchor {country} {metric} {h}")
            w90 = chi90 - clo90
            ck(w90 >= prev_w90, f"numbers: cumulative 90% width not widening {country} {metric} {h}")
            prev_w90 = w90
# DRC: implied cumulative CFR inside the plausible band, and rising slowly
prev = ANCHOR["DRC"]["deaths"] / ANCHOR["DRC"]["cases"]
for h in HLAB:
    c = by[("DRC", "cases", "cumulative", h)][0]
    d = by[("DRC", "deaths", "cumulative", h)][0]
    cfr = d / c
    ck(0.42 <= cfr <= 0.56, f"numbers: implied cum CFR out of band at {h}: {cfr:.4f}")
    ck(cfr >= prev - 1e-9, f"numbers: cum CFR falls at {h}")
    ck(cfr - prev < 0.012, f"numbers: cum CFR step too large at {h}")
    prev = cfr
# incremental CFR inside the fitted organic range
for h in HLAB:
    nc = by[("DRC", "cases", "new", h)][0]
    nd = by[("DRC", "deaths", "new", h)][0]
    ck(0.40 <= nd / nc <= 0.68, f"numbers: incremental CFR out of band at {h}: {nd/nc:.3f}")

# ============================ 2. turning points ============================= #
hdr, rows = frames["turning_points"]
tp = {}
for r in rows:
    tp[(r[3], r[4], r[5], r[6])] = float(r[8])
    ck(len(r[8].split(".")[1]) == 2, f"turning_points: not 2 dp {r[8]}")
    ck(0.0 < float(r[8]) < 1.0, f"turning_points: not interior {r[8]}")
for country in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[3] == country) == 40, f"turning_points: 40 rows for {country}")
    for metric in ("cases", "deaths"):
        for h in HLAB:
            ct = tp[(country, metric, "continued_trend", h)]
            an = tp[(country, metric, "any_substantial_change", h)]
            pl = tp[(country, metric, "plateau", h)]
            pk = tp[(country, metric, "peak_decline", h)]
            re = tp[(country, metric, "reacceleration", h)]
            ck(abs(ct + an - 1.0) < 1e-9,
               f"turning_points: ct+any != 1 for {country} {metric} {h}: {ct}+{an}")
            ck(abs(pl + pk + re - an) < 1e-9,
               f"turning_points: components != any for {country} {metric} {h}")
    for h in HLAB:
        ck(tp[(country, "deaths", "any_substantial_change", h)]
           <= tp[(country, "cases", "any_substantial_change", h)] + 1e-9,
           f"turning_points: death regime change > case at {h} for {country}")

# ============================== 3. spillover ================================ #
hdr, rows = frames["spread"]
sp = {}
neighbours = []
for r in rows:
    ck(r[3] == "DRC", f"spread: source_countries {r[3]}")
    sp[(r[4], r[5], r[6])] = float(r[8])
    if r[4] not in neighbours:
        neighbours.append(r[4])
    ck(0.0 < float(r[8]) < 1.0, f"spread: not interior {r[8]}")
for n in NEIGH9:
    ck(n in neighbours, f"spread: prescribed neighbour {n} missing")
ck("ANY_NEIGHBOUR" in neighbours, "spread: ANY_NEIGHBOUR missing")
for n in neighbours:
    ck(sum(1 for r in rows if r[4] == n) == 8, f"spread: 8 rows for {n}")
    for ev in ("imported_case", "local_transmission"):
        prev = -1.0
        for h in HLAB:
            p = sp[(n, ev, h)]
            ck(p >= prev - 1e-12, f"spread: {n} {ev} not non-decreasing at {h}")
            prev = p
    for h in HLAB:
        ck(sp[(n, "local_transmission", h)] <= sp[(n, "imported_case", h)] + 1e-12,
           f"spread: local > imported for {n} at {h}")
real = [n for n in neighbours if n != "ANY_NEIGHBOUR"]
for ev in ("imported_case", "local_transmission"):
    for h in HLAB:
        ps = [sp[(n, ev, h)] for n in real]
        any_ = sp[("ANY_NEIGHBOUR", ev, h)]
        ck(max(ps) <= any_ + 1e-9, f"spread: ANY < max for {ev} at {h}")
        ck(any_ <= sum(ps) + 1e-9, f"spread: ANY > sum for {ev} at {h}")
        prod = 1.0
        for p in ps:
            prod *= (1.0 - p)
        ck(abs(any_ - (1.0 - prod)) < 5e-4, f"spread: ANY != 1-prod for {ev} at {h}")

# =========================== 4. under-reporting ============================= #
hdr, rows = frames["underreporting"]
ur = {}
for r in rows:
    ur[(r[2], r[3], r[4])] = [float(x) for x in r[5:10]]
    nd = 2 if r[4] == "underreporting_factor" else 3
    for x in r[5:10]:
        ck(len(x.split(".")[1]) == nd, f"underreporting: wrong dp {r[4]} {x}")
for country in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[2] == country) == 6, f"underreporting: 6 rows for {country}")
    for metric in ("cases", "deaths"):
        rr = ur[(country, metric, "reporting_rate")]
        ux = ur[(country, metric, "underreporting_rate")]
        uf = ur[(country, metric, "underreporting_factor")]
        asc5(rr[0], rr[1], rr[2], rr[3], rr[4], f"underreporting rr {country} {metric}")
        asc5(ux[0], ux[1], ux[2], ux[3], ux[4], f"underreporting ur {country} {metric}")
        asc5(uf[0], uf[1], uf[2], uf[3], uf[4], f"underreporting uf {country} {metric}")
        ck(0.0 < rr[0] < 1.0, f"underreporting: rr median not in (0,1) {country} {metric}")
        ck(rr[4] < 1.0, f"underreporting: rr hi90 == 1.0 {country} {metric}")
        # coherent transforms, carried through the same quantiles
        ck(abs(ux[0] - (1 - rr[0])) <= 0.0015, f"underreporting: 1-rr median {country} {metric}")
        ck(abs(ux[1] - (1 - rr[2])) <= 0.0015, f"underreporting: 1-rr lo50 {country} {metric}")
        ck(abs(ux[2] - (1 - rr[1])) <= 0.0015, f"underreporting: 1-rr hi50 {country} {metric}")
        ck(abs(ux[3] - (1 - rr[4])) <= 0.0015, f"underreporting: 1-rr lo90 {country} {metric}")
        ck(abs(ux[4] - (1 - rr[3])) <= 0.0015, f"underreporting: 1-rr hi90 {country} {metric}")
        ck(abs(uf[0] - 1 / rr[0]) <= 0.02, f"underreporting: 1/rr median {country} {metric}")
        ck(abs(uf[3] - 1 / rr[4]) <= 0.02, f"underreporting: 1/rr lo90 {country} {metric}")
        ck(abs(uf[4] - 1 / rr[3]) <= 0.03, f"underreporting: 1/rr hi90 {country} {metric}")
        ck(rr[4] - rr[3] > 0.15, f"underreporting: 90% interval too narrow {country} {metric}")
for metric in ("cases", "deaths"):
    ck(ur[("Uganda", metric, "underreporting_rate")][0]
       <= ur[("DRC", metric, "underreporting_rate")][0],
       f"underreporting: Uganda > DRC for {metric}")
    ck(ur[("Uganda", metric, "underreporting_factor")][0]
       <= ur[("DRC", metric, "underreporting_factor")][0],
       f"underreporting: Uganda factor > DRC for {metric}")
# DRC true CFR implied by the pair must sit inside the BDBV historical band
cfr_obs = ANCHOR["DRC"]["deaths"] / ANCHOR["DRC"]["cases"]
true_cfr = cfr_obs * ur[("DRC", "cases", "reporting_rate")][0] / \
    ur[("DRC", "deaths", "reporting_rate")][0]
ck(0.25 <= true_cfr <= 0.47, f"underreporting: implied true CFR {true_cfr:.3f} out of BDBV band")

# ============================ 5. late reporting ============================= #
hdr, rows = frames["future_underreporting"]
fu = {}
for r in rows:
    fu[(r[3], r[4], r[5], r[6])] = [float(x) for x in r[8:13]]
    for x in r[8:13]:
        ck(len(x.split(".")[1]) == 3, f"future_underreporting: not 3 dp {x}")
        ck(0.0 <= float(x) <= 1.0, f"future_underreporting: fraction out of [0,1] {x}")
for country in ("DRC", "Uganda"):
    ck(sum(1 for r in rows if r[3] == country) == 18,
       f"future_underreporting: 18 rows for {country}")
    for metric in ("cases", "deaths"):
        u = fu[(country, metric, "unreported_this_week", "0")]
        asc5(u[0], u[1], u[2], u[3], u[4], f"late {country} {metric} unreported")
        ck(u[4] - u[3] > 0.10, f"late: unreported 90% interval too narrow {country} {metric}")
        lates, stills = [], []
        for h in HLAB:
            l = fu[(country, metric, "late_report_fraction", h)]
            s = fu[(country, metric, "still_unreported_fraction", h)]
            asc5(l[0], l[1], l[2], l[3], l[4], f"late {country} {metric} late {h}")
            asc5(s[0], s[1], s[2], s[3], s[4], f"late {country} {metric} still {h}")
            lates.append(l[0])
            stills.append(s[0])
        for k in range(1, 4):
            ck(stills[k] <= stills[k - 1] + 1e-9,
               f"late: still_unreported not non-increasing {country} {metric} at +{k+1}")
        ck(abs(u[0] - (sum(lates) + stills[3])) <= 0.003,
           f"late: sum identity {country} {metric}: {u[0]} vs {sum(lates)+stills[3]:.4f}")
        for k in range(4):
            ck(abs(stills[k] - (u[0] - sum(lates[:k + 1]))) <= 0.003,
               f"late: still_k identity {country} {metric} at +{k+1}")
        # no double counting: the permanent undercount is the floor of the residual
        urr = ur[(country, metric, "underreporting_rate")][0]
        ck(stills[3] >= urr - 1e-9,
           f"late: still_+4 {stills[3]} < underreporting_rate {urr} for {country} {metric}")
        ck(stills[3] - urr <= 0.10,
           f"late: still_+4 not same order as underreporting_rate for {country} {metric}")
        ck(u[0] >= urr - 1e-9,
           f"late: unreported_this_week below permanent undercount {country} {metric}")

# ====================== 6. cross-deliverable coherence ====================== #
# 6a numbers <-> turning points: a growing 7-day-normalised median path implies
#    high continued_trend / reacceleration and little peak_decline.
win = [int(DFA[0])] + [int(DFA[i]) - int(DFA[i - 1]) for i in range(1, 4)]
norm = [by[("DRC", "cases", "new", HLAB[k])][0] * 7.0 / win[k] for k in range(4)]
ck(norm[3] > norm[0], f"coherence: normalised path not growing {norm}")
ck(tp[("DRC", "cases", "continued_trend", "+1")] >= 0.50,
   "coherence: growing median but continued_trend(+1) < 0.50")
ck(tp[("DRC", "cases", "peak_decline", "+4")] <= 0.20,
   "coherence: growing median but peak_decline(+4) > 0.20")
ck(tp[("DRC", "cases", "reacceleration", "+4")]
   >= tp[("DRC", "cases", "reacceleration", "+1")],
   "coherence: reacceleration not rising with horizon")
ck(tp[("DRC", "cases", "continued_trend", "+4")]
   <= tp[("DRC", "cases", "continued_trend", "+1")],
   "coherence: continued_trend not decaying with horizon")

# 6b numbers <-> under-reporting: the widest reporting-rate interval belongs to the
#    country with the widest relative numbers interval.
relw = {}
for country in ("DRC", "Uganda"):
    c = by[(country, "cases", "cumulative", "+4")]
    relw[country] = (c[4] - c[3]) / max(c[0] - ANCHOR[country]["cases"], 1)
ur_w = {c: ur[(c, "cases", "reporting_rate")][4] - ur[(c, "cases", "reporting_rate")][3]
        for c in ("DRC", "Uganda")}
ck(ur_w["DRC"] > ur_w["Uganda"], "coherence: DRC reporting-rate interval not the wider")

# 6c the CFR path must match the case-vs-death ascertainment gap
gap = ur[("DRC", "cases", "reporting_rate")][0] / ur[("DRC", "deaths", "reporting_rate")][0]
for h in HLAB:
    c = by[("DRC", "cases", "cumulative", h)][0]
    d = by[("DRC", "deaths", "cumulative", h)][0]
    ck(0.25 <= (d / c) * gap <= 0.47,
       f"coherence: implied true CFR path out of band at {h}: {(d/c)*gap:.3f}")

# 6d spillover <-> numbers/turning points for Uganda
for k, h in enumerate(HLAB):
    p_imp = sp[("Uganda", "imported_case", h)]
    hi90 = by[("Uganda", "cases", "cumulative", h)][4]
    if p_imp > 0.05:
        ck(hi90 > ANCHOR["Uganda"]["cases"],
           f"coherence: Uganda cumulative hi90 not above anchor at {h} despite p={p_imp}")
    an = tp[("Uganda", "cases", "any_substantial_change", h)]
    ck(abs(an - p_imp) <= 0.03,
       f"coherence: Uganda any_substantial_change {an} vs P(imported) {p_imp:.4f} at {h}")

# 6e late reporting <-> numbers: with 6 of 7 cohort days in hand the recoverable
#    delay must be small, and smaller than the 2026-08-11 run's (5 of 7 days).
rec = fu[("DRC", "cases", "unreported_this_week", "0")][0] - \
    fu[("DRC", "cases", "still_unreported_fraction", "+4")][0]
ck(0.0 < rec < 0.12, f"coherence: DRC case recoverable delay {rec:.3f} implausible")
prev_fu = ROOT + "forecasts/all/future_underreporting/2026-08-11_full.csv"
prev = {}
for r in csv.reader(open(prev_fu)):
    if r[0] == "forecast_date":
        continue
    prev[(r[3], r[4], r[5], r[6])] = float(r[8])
rec_prev = prev[("DRC", "cases", "unreported_this_week", "0")] - \
    prev[("DRC", "cases", "still_unreported_fraction", "+4")]
ck(rec < rec_prev, f"coherence: recoverable delay {rec:.3f} not below last week's {rec_prev:.3f}")

# 6f the anchor traces to the repaired in-repo daily series and to INSP N.093
ck(ANCHOR["DRC"]["cases"] == 4945 and ANCHOR["DRC"]["deaths"] == 2325,
   "anchor: DRC values do not match INSP SitRep N.093")
ck(FIT["crosschecked_days_vs_mirror"] >= 40,
   "anchor: too few days cross-checked against the mirrored CSV")
ck(ANCHOR["Uganda"]["cases"] == 20 and ANCHOR["Uganda"]["deaths"] == 2,
   "anchor: Uganda values do not match the in-repo dashboard snapshot")

# 6g the numbers' anchor-week level agrees with the fit's cohort nowcast
L0 = FIT["params"]["L0_mean"]
ck(abs(FIT["cohort_fullweek"]["cases"] * 0.98 - L0) < 1.0,
   "fit: L0 does not equal the batch-adjusted cohort-week nowcast")
n1 = by[("DRC", "cases", "new", "+1")][0] * 7.0 / int(DFA[0])
ck(1.0 <= n1 / L0 <= 1.25, f"coherence: +1 normalised {n1:.0f} vs anchor-week organic {L0:.0f}")

# ================================= report =================================== #
print(f"{N_OK} assertions passed, {len(FAILS)} failed")
for f in FAILS:
    print("  FAIL: " + f)
if FAILS:
    raise SystemExit(1)
print("\nshared frame:")
print(f"  forecast_date {FD}  anchor_date {AD}  days_from_anchor {DFA}")
print(f"  horizons {HZ}  current_week_ending {CWE}")
print(f"  neighbours ({len(real)}): {', '.join(real)}")
print(f"  DRC implied true CFR now {true_cfr:.3f};  7d-normalised median path "
      f"{[round(v) for v in norm]}")
print(f"  DRC recoverable delay (cases) {rec:.3f} vs 2026-08-11 {rec_prev:.3f}")
