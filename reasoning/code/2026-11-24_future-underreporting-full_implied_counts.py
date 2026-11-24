#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Implied late case/death counts for the 2026-W47 cohort - CONTEXT ONLY.

The deliverable is fractions.  Nothing in the published CSV depends on anything in this file: the
fractions come from the delay distribution and the cut, never from a count.

Method.  The volume ANNOUNCED in a reporting week draws on several occurrence weeks, so with a
weekly cohort C growing at log rate rho per week and the conditional weekly delay PMF f_j (the
>+4 mass placed at 5.5 weeks),  announced_W = C_W * S  with  S = sum_j f_j * exp(-rho * j),
hence C_W = announced_W / S.  The 7-day-equivalent announced total is recovered from the observed
Mon-FRI total (the anchor is a Friday this vintage) with a completion share estimated from the
realised Mon-Fri shares of the complete weeks in the series.

It also scores, ex post, the 2026-11-17 vintage's own 7-day-equivalent projection for week 46,
which is now a complete week in the series.

Run: /usr/bin/python3 -I reasoning/code/2026-11-24_future-underreporting-full_implied_counts.py
"""
import csv
import json
import math
import os
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
FRAME = json.load(open(os.path.join(HERE, "2026-11-24_future-underreporting-full_frame.json"),
                       encoding="utf-8"))
DIAG = json.load(open(os.path.join(HERE, "2026-11-24_future-underreporting-full_diagnostics.json"),
                      encoding="utf-8"))
OUT = os.path.join(HERE, "2026-11-24_future-underreporting-full_implied_counts.json")

WEEKLY = FRAME["weekly_totals_from_series"]
OBS = FRAME["cohort_week_observed"]          # Mon..anchor(Fri) of the cohort week
ANCHOR_OFFSET = FRAME["frame"]["anchor_offset_days"]          # 4 = Friday

SER = {}
with open(os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv"),
          newline="", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        if r["nom"] != "DRC":
            continue
        SER[r["date"]] = {
            "cases": int(r["national_cumulative_confirmed_cases"]) if r["national_cumulative_confirmed_cases"] else None,
            "deaths": int(r["national_cumulative_confirmed_deaths"]) if r["national_cumulative_confirmed_deaths"] else None}


def cum(d, m):
    return SER.get(d, {}).get(m)


COMPLETE_WEEKS = [w for w, v in WEEKLY.items() if v["complete"]]


def partial_end(week_ending, offset):
    """the data day `offset` days after that week's Monday"""
    return (date.fromisoformat(week_ending) - timedelta(days=6) + timedelta(days=offset)).isoformat()


SHARES = {}
for w in COMPLETE_WEEKS:
    prev = (date.fromisoformat(w) - timedelta(days=7)).isoformat()
    end = partial_end(w, ANCHOR_OFFSET)
    row = {}
    for m in ("cases", "deaths"):
        if cum(end, m) is None or cum(prev, m) is None or WEEKLY[w][m] in (None, 0):
            row[m] = None
        else:
            row[m] = (cum(end, m) - cum(prev, m)) / WEEKLY[w][m]
    SHARES[w] = row


def pooled(weeks, m):
    numer = denom = 0
    for w in weeks:
        prev = (date.fromisoformat(w) - timedelta(days=7)).isoformat()
        end = partial_end(w, ANCHOR_OFFSET)
        if cum(end, m) is None or cum(prev, m) is None:
            continue
        numer += cum(end, m) - cum(prev, m)
        denom += WEEKLY[w][m]
    return numer / denom if denom else None


last_two = sorted(COMPLETE_WEEKS)[-2:]
last_six = sorted(COMPLETE_WEEKS)[-6:]
RULES = {
    "two_week_share": {m: pooled(last_two, m) for m in ("cases", "deaths")},
    "six_week_share": {m: pooled(last_six, m) for m in ("cases", "deaths")},
    "flat_5_over_7": {"cases": 5 / 7, "deaths": 5 / 7},
}

ANNOUNCED = {rule: {m: OBS[m] / s[m] for m in ("cases", "deaths")} for rule, s in RULES.items()}

PMF = DIAG["conditional_weekly_delay_pmf_medians"]
TILT = DIAG["params"]["occurrence_tilt_r_mean"]["value"]
RHO = {"model_tilt": 7 * TILT,
       "metric_specific": {"cases": 7 * FRAME["occurrence_tilt_readings"]["cases_per_day"],
                           "deaths": 7 * FRAME["occurrence_tilt_readings"]["deaths_per_day"]},
       "flat": 0.0}


def cohort_and_split(announced, pmf, rho):
    f = [pmf["lag0"], pmf["+1"], pmf["+2"], pmf["+3"], pmf["+4"], pmf[">+4"]]
    lags = [0, 1, 2, 3, 4, 5.5]
    S = sum(fj * math.exp(-rho * lj) for fj, lj in zip(f, lags))
    C = announced / S
    return {"deflator_S": S, "cohort": C,
            "on_time": C * f[0], "+1": C * f[1], "+2": C * f[2], "+3": C * f[3],
            "+4": C * f[4], "after_+4": C * f[5],
            "late_total_1_to_4": C * (f[1] + f[2] + f[3] + f[4])}


RESULT = {"note": "context only; no CSV value depends on anything in this file",
          "partial_window": "cohort Monday .. anchor (Friday), %d days" % (ANCHOR_OFFSET + 1),
          "cohort_week_observed_mon_to_fri": OBS,
          "realised_mon_fri_shares_by_week": SHARES,
          "completion_rules": RULES,
          "seven_day_equivalent_announced": ANNOUNCED,
          "splits": {}}

for rho_name in ("model_tilt", "metric_specific", "flat"):
    blk = {}
    for m in ("cases", "deaths"):
        rho = (RHO["metric_specific"][m] if rho_name == "metric_specific"
               else (RHO["model_tilt"] if rho_name == "model_tilt" else 0.0))
        blk[m] = dict(cohort_and_split(ANNOUNCED["two_week_share"][m], PMF[m], rho), rho=rho)
    RESULT["splits"][rho_name] = blk

# ---- ex-post scoring of the 2026-11-17 vintage's 7-day-equivalent projection for week 46 -------
PREV_IC = os.path.join(HERE, "2026-11-17_future-underreporting-full_implied_counts.json")
if os.path.exists(PREV_IC):
    prev = json.load(open(PREV_IC, encoding="utf-8"))
    proj = prev["seven_day_equivalent_announced"]["two_week_share"]
    realised = WEEKLY["2026-11-15"]
    RESULT["expost_w46_announced_projection"] = {
        "prev_vintage_projection_two_week_rule": proj,
        "prev_vintage_projection_six_week_rule":
            prev["seven_day_equivalent_announced"]["six_week_share"],
        "prev_vintage_observed_MonSat": prev["cohort_week_observed_mon_to_sat"],
        "prev_vintage_implied_cohort": {m: prev["splits"]["model_tilt"][m]["cohort"]
                                        for m in ("cases", "deaths")},
        "realised_complete_week46": realised,
        "error_pct_two_week_rule": {m: 100.0 * (proj[m] / realised[m] - 1.0)
                                    for m in ("cases", "deaths")},
        "realised_MonSat_share": FRAME["expost"]["w46_completion"]["realised_MonSat_share"],
        "prev_vintage_MonSat_rule": prev["completion_rules"]["two_week_share"],
    }

# ---- cross-checks against directly measured quantities -----------------------------------------
q = FRAME["burial_queue"]
last_q = sorted(q)[-1] if q else None
if last_q:
    # expected confirmed community deaths sitting in the postponed-burial queue at that day, at
    # the cohort week's own confirmation yield per body swabbed.  Numerator and denominator cover
    # the SAME days (only the days on which both provinces publish a swab count).
    swab_days = sorted({v["date"] for v in FRAME["burial_numbers"]
                        if v["date"] >= FRAME["frame"]["cohort_monday"] and "swabbed" in v
                        and v["province"] in ("Ituri", "North Kivu")})
    pm = sum(FRAME["insp_daily_line"]["cohort_week"][d].get("community_pm_deaths", 0)
             for d in swab_days if d in FRAME["insp_daily_line"]["cohort_week"])
    swabs = sum(v["swabbed"] for v in FRAME["burial_numbers"]
                if v["date"] in swab_days and "swabbed" in v
                and v["province"] in ("Ituri", "North Kivu"))
    yield_per_swab = pm / swabs if swabs else None
    RESULT["queue_cross_check"] = {
        "matched_days": swab_days, "day": last_q,
        "postponed": q[last_q]["postponed"], "swabbed_that_day": q[last_q]["swabbed"],
        "queue_depth_days": q[last_q]["depth_days"],
        "cohort_week_pm_confirmations": pm, "cohort_week_bodies_swabbed_counted": swabs,
        "confirmation_yield_per_body_swabbed": yield_per_swab,
        "expected_confirmed_deaths_in_queue": (q[last_q]["postponed"] * yield_per_swab
                                               if yield_per_swab else None),
        "as_share_of_cohort_observed_deaths": ((q[last_q]["postponed"] * yield_per_swab)
                                               / OBS["deaths"] if yield_per_swab else None),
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
print("realised Mon-Fri shares (last 4 complete weeks):",
      {w: {m: (round(v, 4) if v else None) for m, v in s.items()}
       for w, s in sorted(SHARES.items())[-4:]})
print("completion rules:", {k: {m: round(v, 4) for m, v in s.items()} for k, s in RULES.items()})
print("7-day-equivalent announced (two-week rule):",
      {m: round(v, 1) for m, v in ANNOUNCED["two_week_share"].items()})
for rho_name, blk in RESULT["splits"].items():
    for m in ("cases", "deaths"):
        b = blk[m]
        print("  %-16s %-6s rho=%+.4f cohort %.0f | on time %.0f  +1 %.0f  +2 %.0f  +3 %.0f  +4 %.0f  >+4 %.0f"
              % (rho_name, m, b["rho"], b["cohort"], b["on_time"], b["+1"], b["+2"], b["+3"],
                 b["+4"], b["after_+4"]))
if "expost_w46_announced_projection" in RESULT:
    e = RESULT["expost_w46_announced_projection"]
    print("ex-post W46: projected", {m: round(v, 1) for m, v in e["prev_vintage_projection_two_week_rule"].items()},
          "realised", e["realised_complete_week46"],
          "error%", {m: round(v, 2) for m, v in e["error_pct_two_week_rule"].items()})
print("queue cross-check:", json.dumps(RESULT.get("queue_cross_check", {}), default=str)[:500])
print(">+4 order of magnitude:", json.dumps(RESULT["still_plus4_order_of_magnitude"], default=str)[:400])
