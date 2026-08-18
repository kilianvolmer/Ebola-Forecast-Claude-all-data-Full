#!/usr/bin/env python3
"""
Emit forecasts/turning_points/2026-08-18_full.csv and run the coherence self-check.

Probabilities are the Monte-Carlo output of ..._sim.py with the documented judgement
adjustments applied (see reasoning/2026-08-18_turning-point-forecast-full.md sections 4.7-4.9
and 5.2-5.4).  `continued_trend` is derived as 1 - any_substantial_change and
`any_substantial_change` as plateau + peak_decline + reacceleration, so both coherence
identities hold by construction.
"""
import csv, datetime as dt, os

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FORECAST_DATE = "2026-08-18"
HORIZON_DATES = ["2026-08-23", "2026-08-30", "2026-09-06", "2026-09-13"]  # Sundays
ANCHORS = {"DRC": "2026-08-15", "Uganda": "2026-07-28"}

# plateau, peak_decline, reacceleration by horizon (+1..+4)
P = {
    ("DRC", "cases"): {
        "plateau":        [0.24, 0.29, 0.31, 0.32],
        "peak_decline":   [0.04, 0.10, 0.16, 0.20],
        "reacceleration": [0.20, 0.21, 0.22, 0.22],
    },
    ("DRC", "deaths"): {
        "plateau":        [0.21, 0.28, 0.33, 0.37],
        "peak_decline":   [0.02, 0.05, 0.09, 0.13],
        "reacceleration": [0.11, 0.13, 0.14, 0.15],
    },
    ("Uganda", "cases"): {
        "plateau":        [0.02, 0.02, 0.03, 0.03],
        "peak_decline":   [0.01, 0.01, 0.01, 0.01],
        "reacceleration": [0.02, 0.03, 0.05, 0.07],
    },
    ("Uganda", "deaths"): {
        "plateau":        [0.01, 0.01, 0.01, 0.01],
        "peak_decline":   [0.01, 0.01, 0.01, 0.01],
        "reacceleration": [0.01, 0.02, 0.03, 0.04],
    },
}

EVENTS = ["continued_trend", "any_substantial_change", "plateau", "peak_decline", "reacceleration"]
D = dt.date.fromisoformat

rows = []
for country in ("DRC", "Uganda"):
    a = D(ANCHORS[country])
    for metric in ("cases", "deaths"):
        p = P[(country, metric)]
        for k, hd in enumerate(HORIZON_DATES):
            anyc = round(p["plateau"][k] + p["peak_decline"][k] + p["reacceleration"][k], 10)
            vals = {
                "continued_trend": round(1.0 - anyc, 2),
                "any_substantial_change": round(anyc, 2),
                "plateau": p["plateau"][k],
                "peak_decline": p["peak_decline"][k],
                "reacceleration": p["reacceleration"][k],
            }
            for ev in EVENTS:
                rows.append({
                    "forecast_date": FORECAST_DATE,
                    "anchor_date": ANCHORS[country],
                    "days_from_anchor": (D(hd) - a).days,
                    "country": country,
                    "metric": metric,
                    "event": ev,
                    "horizon": f"+{k+1}",
                    "horizon_date": hd,
                    "probability": f"{vals[ev]:.2f}",
                })

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
          "event", "horizon", "horizon_date", "probability"]
out = f"{ROOT}/forecasts/turning_points/{FORECAST_DATE}_full.csv"
n = 2
while os.path.exists(out):
    out = f"{ROOT}/forecasts/turning_points/{FORECAST_DATE}_full_v{n}.csv"
    n += 1
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=HEADER)
    w.writeheader()
    w.writerows(rows)

# ------------------------------------------------------------------ self-check
ok = True
def chk(cond, msg):
    global ok
    if not cond:
        ok = False
        print("FAIL:", msg)

idx = {}
for r in rows:
    idx[(r["country"], r["metric"], r["horizon"], r["event"])] = float(r["probability"])

for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        for k in range(4):
            h = f"+{k+1}"
            ct = idx[(country, metric, h, "continued_trend")]
            an = idx[(country, metric, h, "any_substantial_change")]
            pl = idx[(country, metric, h, "plateau")]
            pk = idx[(country, metric, h, "peak_decline")]
            re_ = idx[(country, metric, h, "reacceleration")]
            chk(abs(ct + an - 1.0) <= 0.01, f"{country}/{metric}/{h}: cont+any={ct+an}")
            chk(abs(an - (pl + pk + re_)) <= 0.01,
                f"{country}/{metric}/{h}: any={an} vs sum={pl+pk+re_}")
            for v in (ct, an, pl, pk, re_):
                chk(0.0 <= v <= 1.0, f"{country}/{metric}/{h}: {v} out of [0,1]")
                chk(v not in (0.0, 1.0), f"{country}/{metric}/{h}: degenerate probability {v}")
    for k in range(4):
        h = f"+{k+1}"
        chk(idx[(country, "deaths", h, "any_substantial_change")]
            <= idx[(country, "cases", h, "any_substantial_change")] + 1e-9,
            f"{country}/{h}: death any > case any")
        chk(idx[(country, "deaths", h, "peak_decline")]
            <= idx[(country, "cases", h, "peak_decline")] + 1e-9,
            f"{country}/{h}: death peak_decline > case peak_decline")

for country in ("DRC", "Uganda"):
    nrow = sum(1 for r in rows if r["country"] == country)
    chk(nrow == 40, f"{country}: {nrow} rows, expected 40")
chk(len(rows) == 80, f"{len(rows)} rows total, expected 80")

print(f"\nwrote {out}  ({len(rows)} rows)")
print("SELF-CHECK: " + ("PASS" if ok else "FAIL"))
print()
for country in ("DRC", "Uganda"):
    for metric in ("cases", "deaths"):
        line = f"  {country:<7} {metric:<7} any_substantial_change "
        line += " ".join(f"{idx[(country, metric, f'+{k+1}', 'any_substantial_change')]:.2f}"
                         for k in range(4))
        print(line)
