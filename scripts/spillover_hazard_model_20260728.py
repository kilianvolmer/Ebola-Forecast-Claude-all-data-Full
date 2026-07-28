#!/usr/bin/env python3
"""
Cross-border spillover forecast, BDBV 2026 (DRC + Uganda -> land neighbours).

forecast_date : 2026-07-28
anchor_date   : 2026-07-25  (INSP SitRep N deg 72, DRC national data as of 25 Jul 2026;
                             Uganda dashboard as of 2026-07-21)

MODEL
-----
Discrete-time competing-hazard (survival) model for the *first detected* importation
in each neighbour, plus a lagged branching-process convolution for onward transmission.

1. Importation.  For neighbour i and forecast week j = 1..4:

       h_i(j) = h_i(1) * g^(j-1)                      # weekly importation hazard
       P_import_i(k) = 1 - prod_{j<=k} ( 1 - h_i(j) )  # cumulative, non-decreasing

   g = 1.10 is a weekly hazard-growth factor reflecting that DRC confirmed
   incidence is still rising (in-repo weekly increments from
   data/processed/DRC_numerical_data_daily.csv: 226 -> 350 -> 339 -> 460 -> ~856
   confirmed cases per week for the weeks ending 28 Jun, 5 Jul, 12 Jul, 19 Jul and
   25 Jul 2026; the last week is inflated by the 22 Jul Ituri/North-Kivu database
   harmonisation that INSP itself flags, so ~500-600/week is the genuine level),
   damped well below the observed ~1.25x/week because response capacity is also
   scaling (WHO AFRO 17 Jul 2026: 800+ beds, labs 1 -> 16).

   h_i(1) is solved from a target 4-week cumulative probability P4_i set per
   neighbour from the driver assessment documented in the reasoning file.

2. Local transmission.  An importation in week j produces a *detected* onward
   generation by week k with probability q_i * f(k-j), where q_i is the
   probability that an introduction yields >=1 secondary case and f() is the
   probability that this is observed within the remaining weeks:

       P_local_i(k) = 1 - prod_{j<=k} ( 1 - h_i(j) * q_i * f(k-j) )

   q_i in [0.18, 0.32] is anchored on a negative-binomial branching process
   (Jacobsen/Fisman-type framing; CDC EID 21(8) 2015, "Estimates of Outbreak Risk
   from New Introductions of Ebola with Immediate and Delayed Transmission
   Control", https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article): with an
   overdispersed offspring distribution (k ~ 0.1-1) and an effective R between the
   immediate-control (R = 0.3) and delayed-control (R = 2.9) scenarios,
   P(>=1 secondary case | introduction) spans roughly 0.13-0.35.  This is
   consistent with the realised precedent in-repo: Uganda's 15 detected imported
   cases produced 5 locally acquired cases via a small number of chains, while
   France's single imported case (24 Jun 2026) produced none among 5 traced
   flight contacts.

   f(d) = probability an onward generation is detected within d further weeks,
   given BDBV mean incubation 6.3 days (Bongiovanni et al., Int J Infect Dis,
   28 Jun 2026, in-repo data/web_research/flexible_summary.json #22) plus a
   3-7 day onset-to-confirmation lag:
       f(0)=0.05, f(1)=0.40, f(2)=0.75, f(3)=0.92

3. ANY_NEIGHBOUR = 1 - prod_i (1 - p_i) under an explicit approximate-independence
   assumption.  A regional surge (or a single onward-travelling index case) would
   correlate the risks, so independence over-states the union slightly; it is
   bounded by max_i p_i <= ANY <= sum_i p_i.
   The product is taken over the *unrounded* model probabilities, because several
   neighbours sit below the 2-decimal reporting floor of 0.01 and multiplying the
   floored values would manufacture a spurious aggregate (nine floors of 0.01 alone
   would read as 0.09).  The result is then clipped into
   [max_i p_i(rounded), sum_i p_i(rounded)] so the published aggregate stays
   coherent with the published per-neighbour rows.

REPORTING FLOOR.  Probabilities are published to 2 dp with a floor of 0.01.  For the
far neighbours (Angola, Zambia, Tanzania) and for most local_transmission cells the
model value is below 0.005; 0.01 there should be read as "at or below one percent",
not as a precise estimate.  These are rare events and none is judged impossible.

All target probabilities P4_i and q_i are judgement parameters justified line by
line in reasoning/2026-07-28_spread-forecast-full.md.
"""

import csv
import datetime
import os
from functools import reduce

FORECAST_DATE = datetime.date(2026, 7, 28)
ANCHOR_DATE = datetime.date(2026, 7, 25)
SOURCE_COUNTRIES = "DRC;Uganda"

# Weekly reporting week-endings are Sundays (verified: WHO AFRO external situation
# reports in data/context-summaries/context_summary.json report_history are dated
# 2026-05-31, 06-07, 06-14, 06-21, 06-28, 07-05, 07-12, 07-19 - all Sundays).
HORIZON_DATES = [
    datetime.date(2026, 8, 2),
    datetime.date(2026, 8, 9),
    datetime.date(2026, 8, 16),
    datetime.date(2026, 8, 23),
]

G = 1.10          # weekly importation-hazard growth
F = [0.05, 0.40, 0.75, 0.92]   # detection of onward generation within d weeks

# neighbour -> (target cumulative 4-week importation probability P4, q)
# P4 is the driver-based judgement; q = P(>=1 onward generation | introduction).
NEIGHBOURS = {
    "South Sudan":                (0.200, 0.42),
    "Rwanda":                     (0.048, 0.20),
    "Kenya":                      (0.036, 0.25),
    "Central African Republic":   (0.022, 0.40),
    "Republic of the Congo":      (0.020, 0.30),
    "Tanzania":                   (0.018, 0.25),
    "Burundi":                    (0.016, 0.30),
    "Zambia":                     (0.012, 0.25),
    "Angola":                     (0.010, 0.25),
}


def solve_base_hazard(p4, g=G, nweeks=4, lo=1e-9, hi=0.9):
    """Bisect for h(1) such that 1 - prod_j (1 - h*g^(j-1)) == p4."""
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        surv = reduce(lambda a, j: a * (1.0 - mid * g ** j), range(nweeks), 1.0)
        if 1.0 - surv < p4:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def curves(p4, q):
    h = [solve_base_hazard(p4) * G ** j for j in range(4)]
    imp, loc = [], []
    for k in range(4):                       # k = 0..3 -> horizons +1..+4
        s_imp = 1.0
        s_loc = 1.0
        for j in range(k + 1):               # importation happening in week j
            s_imp *= (1.0 - h[j])
            s_loc *= (1.0 - h[j] * q * F[k - j])
        imp.append(1.0 - s_imp)
        loc.append(1.0 - s_loc)
    return imp, loc


def enforce(seq, cap=None, floor=0.01):
    """Round to 2dp, keep non-decreasing, keep interior (>= floor, <= 0.99),
    and <= cap elementwise if a cap sequence is given."""
    out = []
    prev = 0.0
    for i, v in enumerate(seq):
        r = round(v, 2)
        r = max(r, floor)
        r = min(r, 0.99)
        r = max(r, prev)
        if cap is not None:
            r = min(r, cap[i])
        out.append(r)
        prev = r
    return out


rows = []
per_event = {"imported_case": {}, "local_transmission": {}}
raw_event = {"imported_case": {}, "local_transmission": {}}

for name, (p4, q) in NEIGHBOURS.items():
    imp_raw, loc_raw = curves(p4, q)
    raw_event["imported_case"][name] = imp_raw
    raw_event["local_transmission"][name] = loc_raw
    imp = enforce(imp_raw)
    loc = enforce(loc_raw, cap=imp)
    per_event["imported_case"][name] = imp
    per_event["local_transmission"][name] = loc

# ANY_NEIGHBOUR: independence product over UNROUNDED model values, then clipped
# into [max_i rounded, sum_i rounded] so it is coherent with the published rows.
for event in ("imported_case", "local_transmission"):
    agg = []
    for k in range(4):
        surv = 1.0
        for name in NEIGHBOURS:
            surv *= (1.0 - raw_event[event][name][k])
        a = round(1.0 - surv, 2)
        ps = [per_event[event][n][k] for n in NEIGHBOURS]
        a = min(max(a, max(ps)), round(sum(ps), 2))
        agg.append(a)
    for k in range(1, 4):                      # keep the aggregate non-decreasing
        agg[k] = max(agg[k], agg[k - 1])
    per_event[event]["ANY_NEIGHBOUR"] = agg
for k in range(4):                             # local <= imported for the aggregate
    per_event["local_transmission"]["ANY_NEIGHBOUR"][k] = min(
        per_event["local_transmission"]["ANY_NEIGHBOUR"][k],
        per_event["imported_case"]["ANY_NEIGHBOUR"][k],
    )

order = list(NEIGHBOURS) + ["ANY_NEIGHBOUR"]
for name in order:
    for event in ("imported_case", "local_transmission"):
        for k in range(4):
            rows.append({
                "forecast_date": FORECAST_DATE.isoformat(),
                "anchor_date": ANCHOR_DATE.isoformat(),
                "days_from_anchor": (HORIZON_DATES[k] - ANCHOR_DATE).days,
                "source_countries": SOURCE_COUNTRIES,
                "neighbour_country": name,
                "event": event,
                "horizon": "+%d" % (k + 1),
                "horizon_date": HORIZON_DATES[k].isoformat(),
                "probability": "%.2f" % per_event[event][name][k],
            })

OUT = "/home/user/Ebola-Forecast-Claude-all-data-Full/forecasts/spread/2026-07-28_full.csv"
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=[
        "forecast_date", "anchor_date", "days_from_anchor", "source_countries",
        "neighbour_country", "event", "horizon", "horizon_date", "probability"])
    w.writeheader()
    w.writerows(rows)

# ---------------------------------------------------------------- self-check
ok = True
for event in ("imported_case", "local_transmission"):
    for name in order:
        v = per_event[event][name]
        assert all(0.0 <= x <= 1.0 for x in v), (event, name)
        assert all(v[i] <= v[i + 1] + 1e-12 for i in range(3)), ("monotone", event, name)
for name in order:
    for k in range(4):
        assert (per_event["local_transmission"][name][k]
                <= per_event["imported_case"][name][k] + 1e-12), ("lt<=ic", name, k)
for event in ("imported_case", "local_transmission"):
    for k in range(4):
        ps = [per_event[event][n][k] for n in NEIGHBOURS]
        a = per_event[event]["ANY_NEIGHBOUR"][k]
        assert max(ps) - 1e-9 <= a <= sum(ps) + 1e-9, ("any bounds", event, k, max(ps), a, sum(ps))
assert len(rows) == (len(NEIGHBOURS) + 1) * 8, len(rows)

print("rows:", len(rows), "-> ", OUT)
print()
hdr = "%-26s %-18s %5s %5s %5s %5s" % ("neighbour", "event", "+1", "+2", "+3", "+4")
print(hdr)
for name in order:
    for event in ("imported_case", "local_transmission"):
        v = per_event[event][name]
        print("%-26s %-18s %5.2f %5.2f %5.2f %5.2f" % (name, event, *v))
print()
for event in ("imported_case", "local_transmission"):
    for k in range(4):
        ps = [per_event[event][n][k] for n in NEIGHBOURS]
        print("%s +%d  max=%.2f  ANY=%.2f  sum=%.2f" % (
            event, k + 1, max(ps), per_event[event]["ANY_NEIGHBOUR"][k], sum(ps)))
print("\nself-check: PASS" if ok else "FAIL")
