#!/usr/bin/env python3
"""
STEP 3 of 3 — emit forecasts/turning_points/2026-09-15_full.csv with the coherence
self-check built in.

Probabilities are the simulation output of _sim.py (base run) with the documented
judgement adjustments of section 3.8 / 4.2 of the accompanying reasoning file applied.
Uganda's numbers are the re-introduction-hazard construction of section 4.2, not a
simulation of an epidemic curve.
"""
import csv, json, os
from datetime import date, timedelta

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FORECAST_DATE = date(2026, 9, 15)
OUTDIR = os.path.join(REPO, "forecasts", "turning_points")
ANCHOR = {"DRC": date(2026, 9, 12), "Uganda": date(2026, 7, 28)}
HORIZ = [date(2026, 9, 20), date(2026, 9, 27), date(2026, 10, 4), date(2026, 10, 11)]

# plateau, peak_decline, reacceleration  (continued_trend and any_substantial_change derived)
P = {
    ("DRC", "cases"):     [(0.18, 0.09, 0.21), (0.20, 0.11, 0.29), (0.22, 0.13, 0.35), (0.23, 0.15, 0.39)],
    ("DRC", "deaths"):    [(0.17, 0.09, 0.14), (0.17, 0.11, 0.23), (0.18, 0.13, 0.30), (0.18, 0.15, 0.35)],
    ("Uganda", "cases"):  [(0.02, 0.01, 0.02), (0.03, 0.01, 0.04), (0.03, 0.01, 0.06), (0.03, 0.01, 0.09)],
    ("Uganda", "deaths"): [(0.01, 0.01, 0.01), (0.01, 0.01, 0.02), (0.02, 0.01, 0.03), (0.02, 0.01, 0.05)],
}

rows = []
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for k, (pl, pk, re_) in enumerate(P[(country, metric)], 1):
            any_ = round(pl + pk + re_, 2)
            ct = round(1.0 - any_, 2)
            h = HORIZ[k - 1]
            dfa = (h - ANCHOR[country]).days
            for event, prob in (("continued_trend", ct), ("any_substantial_change", any_),
                                ("plateau", pl), ("peak_decline", pk), ("reacceleration", re_)):
                rows.append(dict(forecast_date=FORECAST_DATE.isoformat(),
                                 anchor_date=ANCHOR[country].isoformat(),
                                 days_from_anchor=dfa, country=country, metric=metric,
                                 event=event, horizon=f"+{k}", horizon_date=h.isoformat(),
                                 probability=f"{prob:.2f}"))

# ------------------------------------------------------------------ self-check
def check(rows):
    ok = True
    idx = {}
    for r in rows:
        idx[(r["country"], r["metric"], r["horizon"], r["event"])] = float(r["probability"])
    cells = sorted({(r["country"], r["metric"], r["horizon"]) for r in rows})
    assert len(cells) == 16, f"expected 16 cells, got {len(cells)}"
    for c, m, h in cells:
        ct = idx[(c, m, h, "continued_trend")]
        an = idx[(c, m, h, "any_substantial_change")]
        pl = idx[(c, m, h, "plateau")]
        pk = idx[(c, m, h, "peak_decline")]
        re_ = idx[(c, m, h, "reacceleration")]
        if abs(ct + an - 1.0) > 0.011:
            print(f"  FAIL sum-to-1 {c}/{m}/{h}: {ct}+{an}"); ok = False
        if abs(an - (pl + pk + re_)) > 0.011:
            print(f"  FAIL decomposition {c}/{m}/{h}: {an} vs {pl+pk+re_:.2f}"); ok = False
    for r in rows:
        p = float(r["probability"])
        if not (0.0 <= p <= 1.0):
            print(f"  FAIL range {r}"); ok = False
        if p in (0.0, 1.0):
            print(f"  FAIL interior (0.00/1.00 not allowed) {r}"); ok = False
    for c in ("DRC", "Uganda"):
        for h in ("+1", "+2", "+3", "+4"):
            if idx[(c, "deaths", h, "any_substantial_change")] > idx[(c, "cases", h, "any_substantial_change")] + 1e-9:
                print(f"  FAIL death<=case {c}/{h}"); ok = False
        n = sum(1 for r in rows if r["country"] == c)
        if n != 40:
            print(f"  FAIL row count {c}: {n}"); ok = False
    for r in rows:
        if (date.fromisoformat(r["horizon_date"]) - date.fromisoformat(r["anchor_date"])).days != r["days_from_anchor"]:
            print(f"  FAIL days_from_anchor {r}"); ok = False
        hd = date.fromisoformat(r["horizon_date"])
        if hd.weekday() != 6 or hd < FORECAST_DATE:
            print(f"  FAIL horizon_date {r}"); ok = False
    return ok

print(f"rows={len(rows)}  (expected 80)")
print("SELF-CHECK:", "PASS" if check(rows) else "FAIL")

path = os.path.join(OUTDIR, f"{FORECAST_DATE.isoformat()}_full.csv")
n = 2
while os.path.exists(path):
    path = os.path.join(OUTDIR, f"{FORECAST_DATE.isoformat()}_full_v{n}.csv")
    n += 1
os.makedirs(OUTDIR, exist_ok=True)
with open(path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["forecast_date", "anchor_date", "days_from_anchor", "country",
                                      "metric", "event", "horizon", "horizon_date", "probability"])
    w.writeheader()
    w.writerows(rows)
print("wrote", path)

print("\nsummary (any_substantial_change):")
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        v = [r["probability"] for r in rows
             if r["country"] == c and r["metric"] == m and r["event"] == "any_substantial_change"]
        print(f"  {c:<7}{m:<7}" + "  ".join(v))
