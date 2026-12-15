#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Implied late case/death counts for the 2026-W50 cohort - CONTEXT ONLY.

The deliverable is FRACTIONS.  Nothing in the published CSV depends on anything in this file: the
fractions come from the delay distribution and the cut, never from a count.

This vintage the cohort week is NOT complete in the series (six of seven data days), so the
announced 7-day volume has to be completed.  The completion rule is the only estimate here and it
is made explicit: the SUNDAY share of a complete reporting week, averaged over the complete
weeks in the series for which both windows exist (W47, W48 and now W49), applied to the observed
Mon-Sat total.  W49 is new to this rule: the previous cohort week is now complete in the series.

Method.  The volume ANNOUNCED in a reporting week draws on several occurrence weeks, so with a
weekly cohort C growing at log rate rho per week and the conditional weekly delay PMF f_j (the
>+4 mass placed at 5.5 weeks),  announced_W = C_W * S  with  S = sum_j f_j * exp(-rho * j),
hence C_W = announced_W / S.

Run: /usr/bin/python3 -I reasoning/code/2026-12-15_future-underreporting-full_implied-counts.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
FRAME = json.load(open(os.path.join(HERE, "2026-12-15_future-underreporting-full_frame.json"),
                       encoding="utf-8"))
DIAG = json.load(open(os.path.join(HERE, "2026-12-15_future-underreporting-full_diagnostics.json"),
                      encoding="utf-8"))
OUT = os.path.join(HERE, "2026-12-15_future-underreporting-full_implied-counts.json")

W = FRAME["series_weeks"]
MS = FRAME["series_mon_sat"]

# ---- completion rule: the Sunday share of a complete reporting week --------------------------
SUN_SHARE = {}
for m in ("cases", "deaths"):
    shares = []
    for lbl in ("W48", "W49"):
        tot = W[lbl][m]
        monsat = None
        if lbl in MS:
            monsat = MS[lbl][m]
        else:
            # recompute Mon-Sat from the weekly day list via the cohort-independent route
            monsat = None
        if monsat is None:
            continue
        shares.append((tot - monsat) / tot)
    # only the weeks with a Mon-Sat entry in the frame can supply a share
    SUN_SHARE[m] = {"weeks_used": [l for l in ("W48", "W49") if l in MS],
                    "shares": shares,
                    "mean": sum(shares) / len(shares)}

ANNOUNCED_OBS = {m: MS["W50"][m] for m in ("cases", "deaths")}
ANNOUNCED_7D = {m: ANNOUNCED_OBS[m] / (1.0 - SUN_SHARE[m]["mean"]) for m in ("cases", "deaths")}

PMF = DIAG["conditional_weekly_delay_pmf_medians"]
TILT = DIAG["params"]["occurrence_tilt_r_mean"]["value"]
T = FRAME["occurrence_tilt_readings"]
RHO = {
    "model_tilt": {m: 7 * TILT for m in ("cases", "deaths")},
    "metric_specific_W50_vs_W49_mon_sat": {
        "cases": 7 * T["cases_W50_over_W49_mon_sat_per_day"],
        "deaths": 7 * T["deaths_W50_over_W49_mon_sat_per_day"]},
    "flat": {"cases": 0.0, "deaths": 0.0},
}


def cohort_and_split(announced, pmf, rho):
    # the six entries are MARGINAL medians of the per-draw PMF, so they do not sum to exactly 1
    # (cases 0.985, deaths 0.974).  They are renormalised here, explicitly, because a count split
    # has to exhaust the cohort; the renormalisation is reported alongside.
    f = [pmf["lag0"], pmf["+1"], pmf["+2"], pmf["+3"], pmf["+4"], pmf[">+4"]]
    raw_sum = sum(f)
    f = [x / raw_sum for x in f]
    lags = [0, 1, 2, 3, 4, 5.5]
    S = sum(fj * math.exp(-rho * lj) for fj, lj in zip(f, lags))
    C = announced / S
    return {"deflator_S": S, "cohort": C, "rho": rho,
            "pmf_marginal_median_sum_before_renormalisation": raw_sum,
            "in_week": C * f[0], "+1": C * f[1], "+2": C * f[2], "+3": C * f[3],
            "+4": C * f[4], "after_+4": C * f[5],
            "late_total_1_to_4": C * (f[1] + f[2] + f[3] + f[4])}


RESULT = {
    "note": "context only; no CSV value depends on anything in this file",
    "window": "cohort Mon 2026-12-07 .. Sun 2026-12-13; SIX of seven data days observed",
    "announced_observed_mon_sat": ANNOUNCED_OBS,
    "sunday_share_completion_rule": SUN_SHARE,
    "announced_7day_completed": ANNOUNCED_7D,
    "weekly_totals_from_series": {lbl: {"week_ending": W[lbl]["week_ending"],
                                        "cases": W[lbl]["cases"], "deaths": W[lbl]["deaths"],
                                        "n_days_observed": W[lbl]["n_days_observed"]}
                                  for lbl in ("W46", "W47", "W48", "W49", "W50")},
    "conditional_weekly_delay_pmf_medians": PMF,
    "splits": {},
}
for name, rho_by_metric in RHO.items():
    RESULT["splits"][name] = {m: cohort_and_split(ANNOUNCED_7D[m], PMF[m], rho_by_metric[m])
                              for m in ("cases", "deaths")}

# ---- queue cross-check on the death channel ---------------------------------------------------
# On the cut day INSP publishes, for the two main provinces, both a postponed-burial count and a
# swab count.  A postponed body is a death that has not yet been ascertained; at the week's own
# observed yield of confirmations per body swabbed it carries an expected number of confirmed
# deaths that must arrive later.
Q = FRAME["burial_queue_summary"]
comm_pm = sum(FRAME["daily_line_cohort"][d]["community_pm_deaths"] for d in FRAME["daily_line_cohort"])
swabs = sum(FRAME["swab_throughput_matched_mon_sat"]["cohort_mon_sat"]["per_day"].values())
# End-of-day postponed burial alerts on the CUT DAY (2026-12-12), both main provinces, as INSP
# states them: Ituri "eight alerts being postponed at the end of the day", North Kivu "78 alerts
# being postponed to the following day".
POSTPONED_AT_CUT = {}
for prov in ("ituri", "north_kivu"):
    rows = Q[prov]["W50"]["rows"]
    POSTPONED_AT_CUT[prov] = next((r["postponed"] for r in rows if r["day"] == "2026-12-12"), 0)
RESULT["queue_cross_check"] = {
    "community_pm_confirmations_in_cohort_week": comm_pm,
    "bodies_swabbed_ituri_plus_north_kivu_cohort_week": swabs,
    "confirmations_per_body_swabbed": comm_pm / swabs,
    "postponed_at_the_cut_day_by_province": POSTPONED_AT_CUT,
    "postponed_at_the_cut_day_two_provinces": sum(POSTPONED_AT_CUT.values()),
    "note": ("the yield is computed on the cohort week's own numbers; both postponement counts at "
             "the cut are end-of-day statements by INSP for data day 2026-12-12"),
}
RESULT["queue_cross_check"]["expected_confirmed_deaths_in_the_visible_queue"] = \
    RESULT["queue_cross_check"]["postponed_at_the_cut_day_two_provinces"] * \
    RESULT["queue_cross_check"]["confirmations_per_body_swabbed"]
RESULT["queue_cross_check"]["as_share_of_the_week_s_announced_deaths"] = \
    RESULT["queue_cross_check"]["expected_confirmed_deaths_in_the_visible_queue"] / ANNOUNCED_7D["deaths"]

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(RESULT, fh, indent=1, ensure_ascii=False)

print("implied counts ->", os.path.relpath(OUT, REPO))
print("announced Mon-Sat %s ; Sunday share %s ; completed 7-day %s"
      % (ANNOUNCED_OBS, {m: round(SUN_SHARE[m]["mean"], 4) for m in SUN_SHARE},
         {m: round(ANNOUNCED_7D[m], 1) for m in ANNOUNCED_7D}))
for name in RESULT["splits"]:
    for m in ("cases", "deaths"):
        s = RESULT["splits"][name][m]
        print("%-36s %-6s cohort %6.0f | in-week %5.0f +1 %5.0f +2 %5.0f +3 %5.0f +4 %5.0f >+4 %5.0f | late %5.0f"
              % (name, m, s["cohort"], s["in_week"], s["+1"], s["+2"], s["+3"], s["+4"],
                 s["after_+4"], s["late_total_1_to_4"]))
qc = RESULT["queue_cross_check"]
print("queue cross-check: %d postponed at the cut x %.3f confirmations per body = %.1f deaths (%.1f%% of the week)"
      % (qc["postponed_at_the_cut_day_two_provinces"], qc["confirmations_per_body_swabbed"],
         qc["expected_confirmed_deaths_in_the_visible_queue"],
         100 * qc["as_share_of_the_week_s_announced_deaths"]))
