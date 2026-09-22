#!/usr/bin/env python3
"""
Implied late case / death counts for DRC week 38 (context only - the deliverable
is fractions).  Every input traces to an in-repo file.

  announced in the cut_0 window (Mon 2026-09-14 .. Sat 2026-09-19, SitReps
  N.123-N.128):                     414 cases, 189 deaths
        = 7672 - 7258 and 3699 - 3510
        cumulative 7672/3699 from data/spread-summaries/spread_summary.json
        (INSP SitRep N.128, reporting day 19 Sep 2026); 7614/3676 at 2026-09-18
        in data/processed/DRC_numerical_data_daily.csv reconciles with N.127.

  Sunday share of a full week, mean of the five clean weeks W33-W37 of
  data/processed/DRC_numerical_data_daily.csv: cases 0.11975, deaths 0.14454
  -> 7-day-equivalent announced volume 470.3 cases, 220.9 deaths.

  alpha (permanent ascertainment) from forecasts/underreporting/2026-09-15_full.csv.

Run: python3 reasoning/2026-09-22_future-underreporting-full_implied_counts.py
"""

import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

SIX_DAY = {"cases": 414.0, "deaths": 189.0}
SUNDAY_SHARE = {"cases": 0.1197512, "deaths": 0.1445416}
ALPHA = {"cases": 0.420, "deaths": 0.631}
# mean routine delay ~1.7 weeks; announced-in-week volume therefore reflects a
# slightly EARLIER (larger) cohort when incidence declines.  WHO 13 Sep 2026:
# 21-day cases -6.1%, deaths -14.7%.  Deflator exp(-r*1.7 weeks) with r as in the
# frame (-0.008/day = -5.5%/week) -> 0.91; reported as a sensitivity, not applied
# to the headline implied counts.
DECLINE_DEFLATOR = 0.91

rows = list(csv.DictReader(open(os.path.join(
    ROOT, "forecasts", "future_underreporting", "2026-09-22_full.csv"))))


def get(metric, quantity, horizon):
    for r in rows:
        if (r["country"] == "DRC" and r["metric"] == metric
                and r["quantity"] == quantity and r["horizon"] == horizon):
            return float(r["median"])
    raise KeyError((metric, quantity, horizon))


out = {"six_day_cut0": SIX_DAY, "sunday_share": SUNDAY_SHARE,
       "alpha": ALPHA, "decline_deflator_sensitivity": DECLINE_DEFLATOR,
       "seven_day": {}, "implied": {}}

for metric in ("cases", "deaths"):
    seven = SIX_DAY[metric] / (1.0 - SUNDAY_SHARE[metric])
    out["seven_day"][metric] = round(seven, 1)
    a = ALPHA[metric]
    true = seven / a                      # stationary approximation
    unrep = get(metric, "unreported_this_week", "0")
    late = [get(metric, "late_report_fraction", f"+{k}") for k in (1, 2, 3, 4)]
    still4 = get(metric, "still_unreported_fraction", "+4")
    out["implied"][metric] = {
        "true_cohort_stationary": round(true, 1),
        "true_cohort_decline_adjusted": round(true * DECLINE_DEFLATOR, 1),
        "on_time_reported": round(true * (1.0 - unrep), 1),
        "late_by_horizon": [round(true * x, 1) for x in late],
        "recoverable_total_plus1_to_plus4": round(true * sum(late), 1),
        "still_missing_at_plus4": round(true * still4, 1),
        "permanent_undercount_component": round(true * (1.0 - a), 1),
        "residual_delay_beyond_plus4": round(true * (still4 - (1.0 - a)), 1),
    }

print(json.dumps(out, indent=1))
with open(os.path.join(HERE, "2026-09-22_future-underreporting-full_implied_counts.json"), "w") as fh:
    json.dump(out, fh, indent=1)
