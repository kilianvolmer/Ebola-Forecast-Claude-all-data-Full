#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Implied late case/death counts for the 2026-W46 cohort - CONTEXT ONLY.

The deliverable is fractions.  Nothing in the published CSV depends on anything in this file: the
fractions come from the delay distribution and the cut, never from a count.

Method.  The volume ANNOUNCED in a reporting week draws on several occurrence weeks, so with a
weekly cohort C growing at log rate rho per week and the conditional weekly delay PMF f_j (the
>+4 mass placed at 5.5 weeks),  announced_W = C_W * S  with  S = sum_j f_j * exp(-rho * j),
hence C_W = announced_W / S.  The 7-day-equivalent announced total is recovered from the observed
Mon-Sat total with a completion share, and the previous vintage's completion rule is scored.

Run: /usr/bin/python3.13 -I reasoning/code/2026-11-17_future-underreporting-full_implied_counts.py
"""
import json
import math
import os
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
FRAME = json.load(open(os.path.join(HERE, "2026-11-17_future-underreporting-full_frame.json"),
                       encoding="utf-8"))
DIAG = json.load(open(os.path.join(HERE, "2026-11-17_future-underreporting-full_diagnostics.json"),
                      encoding="utf-8"))
OUT = os.path.join(HERE, "2026-11-17_future-underreporting-full_implied_counts.json")

WEEKLY = FRAME["weekly_totals_from_series"]
OBS = FRAME["cohort_week_observed"]          # Mon..anchor(Sat) of the cohort week


def monsat_share(week_ending):
    """realised Mon-Sat share of a COMPLETE week, from the series"""
    we = date.fromisoformat(week_ending)
    sat = we - timedelta(days=1)
    prev = we - timedelta(days=7)
    s = {}
    for metric in ("cases", "deaths"):
        full = WEEKLY[week_ending][metric]
        # Mon..Sat = cum(Sat) - cum(prev Sunday); both read back out of the frame's series echo
        s[metric] = None if full is None else None
    return s


# the frame does not echo the raw series, so recompute Mon-Sat shares from the processed CSV
import csv  # noqa: E402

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
SHARES = {}
for w in COMPLETE_WEEKS:
    we = date.fromisoformat(w)
    sat, prev = (we - timedelta(days=1)).isoformat(), (we - timedelta(days=7)).isoformat()
    row = {}
    for m in ("cases", "deaths"):
        if cum(sat, m) is None or cum(prev, m) is None or WEEKLY[w][m] in (None, 0):
            row[m] = None
        else:
            row[m] = (cum(sat, m) - cum(prev, m)) / WEEKLY[w][m]
    SHARES[w] = row


def pooled(weeks, m):
    numer = denom = 0
    for w in weeks:
        we = date.fromisoformat(w)
        sat, prev = (we - timedelta(days=1)).isoformat(), (we - timedelta(days=7)).isoformat()
        if cum(sat, m) is None or cum(prev, m) is None:
            continue
        numer += cum(sat, m) - cum(prev, m)
        denom += WEEKLY[w][m]
    return numer / denom if denom else None


last_two = sorted(COMPLETE_WEEKS)[-2:]
last_six = sorted(COMPLETE_WEEKS)[-6:]
RULES = {
    "two_week_share": {m: pooled(last_two, m) for m in ("cases", "deaths")},
    "six_week_share": {m: pooled(last_six, m) for m in ("cases", "deaths")},
    "flat_sunday_6_over_7": {"cases": 6 / 7, "deaths": 6 / 7},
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
          "cohort_week_observed_mon_to_sat": OBS,
          "realised_monsat_shares_by_week": SHARES,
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

# ---- ex-post scoring of the PREVIOUS vintage's completion rule on the now-complete week 44
RESULT["expost_completion_rule"] = FRAME["completion_rule_expost"]

# ---- cross-checks against directly measured quantities
q = FRAME["burial_queue"]
last_q = sorted(q)[-1] if q else None
if last_q:
    # expected confirmed community deaths sitting in the postponed-burial queue at that day,
    # at the cohort week's own confirmation yield per body swabbed
    # numerator and denominator must cover the SAME days: swab counts are published for only
    # part of the cohort week, so the yield is computed on the matched days only.
    swab_days = sorted({v["date"] for v in FRAME["burial_numbers"]
                        if v["date"] >= FRAME["frame"]["cohort_monday"] and "swabbed" in v})
    pm = sum(FRAME["insp_daily_line"]["cohort_week"][d].get("community_pm_deaths", 0)
             for d in swab_days if d in FRAME["insp_daily_line"]["cohort_week"])
    swabs = sum(v["swabbed"] for v in FRAME["burial_numbers"]
                if v["date"] in swab_days and "swabbed" in v)
    yield_per_swab = pm / swabs if swabs else None
    RESULT["queue_cross_check"] = {
        "matched_days": swab_days, "day": last_q, "postponed": q[last_q]["postponed"], "swabbed_that_day": q[last_q]["swabbed"],
        "queue_depth_days": q[last_q]["depth_days"],
        "cohort_week_pm_confirmations": pm, "cohort_week_bodies_swabbed_counted": swabs,
        "confirmation_yield_per_body_swabbed": yield_per_swab,
        "expected_confirmed_deaths_in_queue": (q[last_q]["postponed"] * yield_per_swab
                                               if yield_per_swab else None),
        "as_share_of_cohort_observed_deaths": ((q[last_q]["postponed"] * yield_per_swab)
                                               / OBS["deaths"] if yield_per_swab else None),
    }

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(RESULT, fh, indent=1, ensure_ascii=False)

print("implied counts ->", os.path.relpath(OUT, REPO))
print("realised Mon-Sat shares:", {w: {m: (round(v, 4) if v else None) for m, v in s.items()}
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
print("ex-post completion rule:", json.dumps(RESULT["expost_completion_rule"]["prev_projection_error_pct"]))
print("queue cross-check:", json.dumps(RESULT.get("queue_cross_check", {}), default=str)[:400])
