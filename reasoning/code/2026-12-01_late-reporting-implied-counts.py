#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Implied late case/death counts for the 2026-W48 cohort - CONTEXT ONLY.

The deliverable is fractions.  Nothing in the published CSV depends on anything in this file: the
fractions come from the delay distribution and the cut, never from a count.

This vintage is simpler than every previous one, because the cohort week is COMPLETE in the
series: the volume announced in reporting week 48 is read straight off the series as
12 366 - 11 886 = 480 cases and 6 082 - 5 832 = 250 deaths.  No partial-week completion rule has
to be estimated at all, which removes the single largest source of error in this section of the
previous vintages.

Method.  The volume ANNOUNCED in a reporting week draws on several occurrence weeks, so with a
weekly cohort C growing at log rate rho per week and the conditional weekly delay PMF f_j (the
>+4 mass placed at 5.5 weeks),  announced_W = C_W * S  with  S = sum_j f_j * exp(-rho * j),
hence C_W = announced_W / S.

It also scores, ex post, the 2026-11-24 vintage's 7-day-equivalent projection for week 47, which
that vintage had to build from a Monday-to-Friday window and a completion rule, and which is now
a complete week in the series.

Run: /usr/bin/python3 -I reasoning/code/2026-12-01_late-reporting-implied-counts.py
"""
import json
import math
import os
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
FRAME = json.load(open(os.path.join(HERE, "2026-12-01_late-reporting-frame.json"),
                       encoding="utf-8"))
DIAG = json.load(open(os.path.join(HERE, "2026-12-01_late-reporting-diagnostics.json"),
                      encoding="utf-8"))
OUT = os.path.join(HERE, "2026-12-01_late-reporting-implied-counts.json")

WEEKLY = FRAME["weekly_totals_from_series"]
CWE = FRAME["frame"]["current_week_ending"]
OBS = FRAME["cohort_week_observed"]                 # Mon..Sun of the cohort week = complete
ANNOUNCED = {m: WEEKLY[CWE][m] for m in ("cases", "deaths")}
assert ANNOUNCED == OBS, "the cohort week is not complete; this script assumes it is"

PMF = DIAG["conditional_weekly_delay_pmf_medians"]
TILT = DIAG["params"]["occurrence_tilt_r_mean"]["value"]
TILTS = FRAME["occurrence_tilt_readings"]
RHO = {
    "model_tilt": {m: 7 * TILT for m in ("cases", "deaths")},
    "metric_specific_W48_vs_W47": {"cases": 7 * TILTS["cases_per_day"],
                                   "deaths": 7 * TILTS["deaths_per_day"]},
    "flat": {"cases": 0.0, "deaths": 0.0},
}


def cohort_and_split(announced, pmf, rho):
    f = [pmf["lag0"], pmf["+1"], pmf["+2"], pmf["+3"], pmf["+4"], pmf[">+4"]]
    lags = [0, 1, 2, 3, 4, 5.5]
    S = sum(fj * math.exp(-rho * lj) for fj, lj in zip(f, lags))
    C = announced / S
    return {"deflator_S": S, "cohort": C, "rho": rho,
            "on_time": C * f[0], "+1": C * f[1], "+2": C * f[2], "+3": C * f[3],
            "+4": C * f[4], "after_+4": C * f[5],
            "late_total_1_to_4": C * (f[1] + f[2] + f[3] + f[4])}


RESULT = {"note": "context only; no CSV value depends on anything in this file",
          "window": "cohort Monday .. cohort Sunday, 7 days (COMPLETE in the series)",
          "announced_in_reporting_week_48": ANNOUNCED,
          "weekly_totals_from_series": {w: WEEKLY[w] for w in sorted(WEEKLY) if w >= "2026-10-18"},
          "splits": {}}

for name, rho_by_metric in RHO.items():
    RESULT["splits"][name] = {m: cohort_and_split(ANNOUNCED[m], PMF[m], rho_by_metric[m])
                              for m in ("cases", "deaths")}

# ---- ex-post scoring of the 2026-11-24 vintage's 7-day-equivalent projection for week 47 -------
PREV_IC = os.path.join(HERE, "2026-11-24_future-underreporting-full_implied_counts.json")
if os.path.exists(PREV_IC):
    prev = json.load(open(PREV_IC, encoding="utf-8"))
    realised = WEEKLY["2026-11-22"]
    block = {"realised_complete_week47": realised,
             "prev_vintage_observed_MonFri": prev.get("cohort_week_observed_mon_to_fri"),
             "prev_vintage_completion_rules": prev.get("completion_rules"),
             "prev_vintage_projections": prev.get("seven_day_equivalent_announced"),
             "prev_vintage_implied_cohort": {
                 m: prev["splits"]["model_tilt"][m]["cohort"] for m in ("cases", "deaths")},
             "realised_MonFri_share":
                 FRAME["expost"]["w47_completion"]["realised_MonFri_share_of_complete_week"],
             "error_pct_by_rule": {}}
    for rule, proj in (prev.get("seven_day_equivalent_announced") or {}).items():
        block["error_pct_by_rule"][rule] = {
            m: 100.0 * (proj[m] / realised[m] - 1.0) for m in ("cases", "deaths")}
    RESULT["expost_w47_announced_projection"] = block

# ---- cross-check: the confirmed deaths sitting in Ituri's postponed-burial queue ---------------
# The confirmation yield per body swabbed must have a numerator and a denominator that cover the
# same ground, so it is computed ONLY on cohort days where BOTH main provinces publish a swab
# count (the national community post-mortem confirmations of that day against the two provinces'
# swabs).  Ituri's own postponement count is then converted at that yield.
IQ = FRAME["burial_queue_summary"]["ituri_only"]["cohort_depths"]
BOTH_DAYS = sorted(d for d, v in FRAME["swab_throughput"].items()
                   if d >= FRAME["frame"]["cohort_monday"]
                   and {"Ituri", "North Kivu"} <= set(v["by_province"]))
if IQ and BOTH_DAYS:
    line = FRAME["insp_daily_line"]["cohort_week"]
    pm = sum(line[d].get("community_pm_deaths", 0) for d in BOTH_DAYS if d in line)
    swabs = sum(FRAME["swab_throughput"][d]["total"] for d in BOTH_DAYS)
    yield_per_swab = pm / swabs if swabs else None
    rows = {r["date"]: r for r in FRAME["burial_numbers"]
            if r["province"] == "Ituri" and r["date"] in IQ}
    last_q = sorted(IQ)[-1]
    postponed = rows[last_q]["postponed"]
    mean_postponed = sum(rows[d]["postponed"] for d in rows) / len(rows)
    RESULT["queue_cross_check"] = {
        "yield_measured_on_days_where_both_provinces_publish": BOTH_DAYS,
        "community_pm_confirmations_those_days": pm,
        "bodies_swabbed_those_days_ituri_plus_north_kivu": swabs,
        "confirmation_yield_per_body_swabbed": yield_per_swab,
        "ituri_queue_days": {d: {"postponed": rows[d]["postponed"],
                                 "swabbed": rows[d]["swabbed"],
                                 "depth_days": IQ[d]} for d in sorted(rows)},
        "ituri_mean_postponed_per_day": mean_postponed,
        "last_day": last_q, "ituri_postponed_last_day": postponed,
        "expected_confirmed_deaths_in_ituri_queue_last_day":
            (postponed * yield_per_swab) if yield_per_swab else None,
        "expected_confirmed_deaths_in_ituri_queue_mean_day":
            (mean_postponed * yield_per_swab) if yield_per_swab else None,
        "mean_day_as_share_of_cohort_week_deaths":
            ((mean_postponed * yield_per_swab) / OBS["deaths"]) if yield_per_swab else None,
        "caveat": ("Ituri only, and one day's visible queue; North Kivu publishes a postponement "
                   "count on a single cohort day (28 carried over on 27 November), so the "
                   "national queue is larger than this."),
    }

# ---- order-of-magnitude check on the >+4 death mass ---------------------------------------------
anchor_deaths = FRAME["frame"]["anchor"]["deaths"]
weeks_elapsed = (date.fromisoformat(FRAME["frame"]["anchor_date"]) - date(2026, 5, 14)).days / 7.0
RESULT["still_plus4_order_of_magnitude"] = {
    "still_plus4_median_deaths": DIAG["headline"]["deaths"]["still_plus4_median"],
    "anchor_cumulative_deaths": anchor_deaths,
    "weeks_elapsed_since_first_report": weeks_elapsed,
    "implied_deaths_arriving_after_four_weeks":
        DIAG["headline"]["deaths"]["still_plus4_median"] * anchor_deaths,
    "withdrawn_ituri_exercise_size": 314,
    "comment": ("the one observed reconciliation exercise in the record would have delivered 314 "
                "deaths for Ituri alone, about 69% of the national burden"),
}

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(RESULT, fh, indent=1, ensure_ascii=False)

print("implied counts ->", os.path.relpath(OUT, REPO))
print("announced in reporting week 48 (complete, straight off the series):", ANNOUNCED)
for name, blk in RESULT["splits"].items():
    for m in ("cases", "deaths"):
        b = blk[m]
        print("  %-26s %-6s rho=%+.4f cohort %.0f | on time %.0f  +1 %.0f  +2 %.0f  +3 %.0f  "
              "+4 %.0f  >+4 %.0f  late(+1..+4) %.0f"
              % (name, m, b["rho"], b["cohort"], b["on_time"], b["+1"], b["+2"], b["+3"],
                 b["+4"], b["after_+4"], b["late_total_1_to_4"]))
if "expost_w47_announced_projection" in RESULT:
    e = RESULT["expost_w47_announced_projection"]
    print("ex-post W47 realised:", e["realised_complete_week47"])
    print("   prev projections:", {k: {m: round(v, 1) for m, v in p.items()}
                                   for k, p in (e["prev_vintage_projections"] or {}).items()})
    print("   error %:", {k: {m: round(v, 2) for m, v in p.items()}
                          for k, p in e["error_pct_by_rule"].items()})
    print("   realised Mon-Fri share:", {m: round(v, 4) for m, v in e["realised_MonFri_share"].items()},
          " prev rule:", {m: round(v, 4) for m, v in (e["prev_vintage_completion_rules"] or {}).get("two_week_share", {}).items()})
print("queue cross-check:", json.dumps(RESULT.get("queue_cross_check", {}), default=str)[:600])
print(">+4 order of magnitude:", json.dumps(RESULT["still_plus4_order_of_magnitude"], default=str)[:400])
