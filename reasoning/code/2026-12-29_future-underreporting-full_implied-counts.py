#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Implied late case/death counts for the 2026-W52 cohort - CONTEXT ONLY.

The deliverable is FRACTIONS.  Nothing in the published CSV depends on anything in this file: the
fractions come from the delay distribution and the cut, never from a count.

NEW THIS VINTAGE: the cohort week is announced on ALL SEVEN data days (SitReps N°221-N°227), so
the completion rule every previous vintage needed is not used.  The announced volume is observed:
398 new confirmed cases and 243 confirmed deaths.  Two readings of "announced in the week" are
carried, because they differ this week for the first time:
  * ANNOUNCED-NEW   - the sum of INSP's stated daily new cases / deaths  (398 / 243)
  * CUMULATIVE DELTA- the move in INSP's stated cumulative totals        (432 / 260)
The difference (+34 cases, +17 deaths) is mass added outside the daily line, 33 cases and 14
deaths of it the Kayna / Alimbongo harmonisation of 26 December.  The routine-channel volume is
the announced-new reading; the cumulative-delta reading is reported as an upper variant.

Method.  The volume ANNOUNCED in a reporting week draws on several occurrence weeks, so with a
weekly cohort C growing at log rate rho per week and the conditional weekly delay PMF f_j (the
>+4 mass placed at 5.5 weeks),  announced_W = C_W * S  with  S = sum_j f_j * exp(-rho * j),
hence C_W = announced_W / S.

Run: /usr/bin/python3 -I reasoning/code/2026-12-29_future-underreporting-full_implied-counts.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
FRAME = json.load(open(os.path.join(HERE, "2026-12-29_future-underreporting-full_frame.json"),
                       encoding="utf-8"))
DIAG = json.load(open(os.path.join(HERE, "2026-12-29_future-underreporting-full_diagnostics.json"),
                      encoding="utf-8"))
OUT = os.path.join(HERE, "2026-12-29_future-underreporting-full_implied-counts.json")

W = FRAME["weeks"]
W52 = W["W52_cohort"]
ANNOUNCED = {"announced_new": {"cases": W52["cases_announced_new"],
                               "deaths": W52["deaths_announced_new"]},
             "cumulative_delta": {"cases": W52["cases_cumulative_delta"],
                                  "deaths": W52["deaths_cumulative_delta"]}}

PMF = DIAG["conditional_weekly_delay_pmf_medians"]
TILT = DIAG["params"]["occurrence_tilt_r_mean"]["value"]
T = FRAME["occurrence_tilt"]
RHO = {
    "model_tilt": {m: 7 * TILT for m in ("cases", "deaths")},
    "metric_specific_W52_vs_W51_announced": {
        "cases": 7 * T["W52_vs_W51_announced_new_cases"],
        "deaths": 7 * T["W52_vs_W51_announced_new_deaths"]},
    "mean_in_repo_readings": {"cases": 7 * T["mean_cases_three_readings"],
                              "deaths": 7 * T["mean_deaths_three_readings"]},
    "flat": {"cases": 0.0, "deaths": 0.0},
}


def cohort_and_split(announced, pmf, rho):
    # the six entries are MARGINAL medians of the per-draw PMF, so they do not sum to exactly 1.
    # They are renormalised here, explicitly, because a count split has to exhaust the cohort;
    # the renormalisation factor is reported alongside.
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
    "window": "cohort Mon 2026-12-21 .. Sun 2026-12-27; ALL SEVEN data days announced "
              "(SitReps N°221-N°227), so no completion rule is applied",
    "announced": ANNOUNCED,
    "gap_between_the_two_readings": {
        "cases": ANNOUNCED["cumulative_delta"]["cases"] - ANNOUNCED["announced_new"]["cases"],
        "deaths": ANNOUNCED["cumulative_delta"]["deaths"] - ANNOUNCED["announced_new"]["deaths"],
        "attributable_to_kayna_alimbongo_harmonisation":
            {"cases": FRAME["delivered_batch"]["cases_added"],
             "deaths": FRAME["delivered_batch"]["deaths_added"]}},
    "weekly_totals_for_context": {
        lbl: {"cases": W[lbl]["cases"], "deaths": W[lbl]["deaths"]}
        for lbl in ("W48", "W49", "W50", "W51")},
    "observed_cohort_sunday_share": FRAME["sunday_share"]["W52_cohort_observed"],
    "mean_sunday_share_W48_W51": FRAME["sunday_share"]["mean_W48_W51"],
    "conditional_weekly_delay_pmf_medians": PMF,
    "splits": {},
}
for name, rho_by_metric in RHO.items():
    RESULT["splits"][name] = {
        m: cohort_and_split(ANNOUNCED["announced_new"][m], PMF[m], rho_by_metric[m])
        for m in ("cases", "deaths")}
RESULT["splits"]["model_tilt_on_cumulative_delta"] = {
    m: cohort_and_split(ANNOUNCED["cumulative_delta"][m], PMF[m], 7 * TILT)
    for m in ("cases", "deaths")}

# ---- queue cross-check on the death channel ---------------------------------------------------
# On the cut day INSP publishes, for both main provinces, an end-of-day postponed-burial count and
# a swab count.  A postponed body is a death not yet ascertained; at the week's own observed yield
# of confirmations per body swabbed it carries an expected number of confirmed deaths that cannot
# have been reported by the cut.
comm_pm = FRAME["composition"]["cohort_complete"]["community_deaths"]
swabs = (FRAME["swab_throughput"]["cohort_W52"]["Ituri"]["total"]
         + FRAME["swab_throughput"]["cohort_W52"]["North Kivu"]["total"])
CUT = FRAME["cut"]["publication_reading_data_day"]
POSTPONED_AT_CUT = {}
for r in FRAME["burial_queue"]["two_province_augmented"]["cohort"]["rows"]:
    if r["day"] == CUT:
        POSTPONED_AT_CUT[r["province"]] = r["postponed"]
RESULT["queue_cross_check"] = {
    "cut_day": CUT,
    "community_pm_confirmations_in_cohort_week": comm_pm,
    "bodies_swabbed_ituri_plus_north_kivu_cohort_week": swabs,
    "confirmations_per_body_swabbed": comm_pm / swabs,
    "postponed_at_the_cut_day_by_province": POSTPONED_AT_CUT,
    "postponed_at_the_cut_day_two_provinces": sum(POSTPONED_AT_CUT.values()),
    "note": ("the yield is computed on the cohort week's own numbers; the Ituri reading at the "
             "cut is the augmented one (read from the next day's 'including 11 postponed from "
             "the previous day'), the North Kivu reading is INSP's explicit end-of-day count"),
}
qc = RESULT["queue_cross_check"]
qc["expected_confirmed_deaths_in_the_visible_queue"] = (
    qc["postponed_at_the_cut_day_two_provinces"] * qc["confirmations_per_body_swabbed"])
qc["as_share_of_the_week_s_announced_deaths"] = (
    qc["expected_confirmed_deaths_in_the_visible_queue"]
    / ANNOUNCED["announced_new"]["deaths"])
# Tshopo is OUTSIDE the two-province channel and publishes its own deferred stock
qc["tshopo_deferred_alerts_26_dec_outside_this_channel"] = 73

# ---- order-of-magnitude check on the >+4 mass against the observed batch deliveries ----------
EPI_WEEKS = (0 - 0)  # placeholder, filled below
start = "2026-05-14"
from datetime import date  # noqa: E402
weeks_elapsed = (date.fromisoformat(FRAME["meta"]["current_week_ending"])
                 - date.fromisoformat(start)).days / 7.0
RESULT[">plus4_order_of_magnitude_check"] = {
    "deaths_pmf_beyond_plus4": PMF["deaths"][">+4"],
    "cumulative_confirmed_deaths_at_the_cohort_sunday":
        FRAME["daily_national_line"]["2026-12-27"]["stated_cum_deaths"],
    "epidemic_weeks_since_2026_05_14": weeks_elapsed,
    "implied_deaths_arriving_after_four_weeks_nationally":
        PMF["deaths"][">+4"] * FRAME["daily_national_line"]["2026-12-27"]["stated_cum_deaths"],
    "benchmarks": {"withdrawn_29_october_ituri_exercise_deaths": 314,
                   "unattributed_ituri_deaths_still_carried": 493,
                   "kayna_alimbongo_delivery_26_december_deaths":
                       FRAME["delivered_batch"]["deaths_added"],
                   "kisanga_island_community_deaths_announced_not_in_the_figures": 30},
}

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(RESULT, fh, indent=1, ensure_ascii=False)

print("implied counts ->", os.path.relpath(OUT, REPO))
print("announced new %s ; cumulative delta %s"
      % (ANNOUNCED["announced_new"], ANNOUNCED["cumulative_delta"]))
for name in RESULT["splits"]:
    for m in ("cases", "deaths"):
        s = RESULT["splits"][name][m]
        print("%-40s %-6s cohort %6.0f | in-week %5.0f +1 %5.0f +2 %5.0f +3 %5.0f +4 %5.0f "
              ">+4 %5.0f | late %5.0f"
              % (name, m, s["cohort"], s["in_week"], s["+1"], s["+2"], s["+3"], s["+4"],
                 s["after_+4"], s["late_total_1_to_4"]))
print("queue cross-check: %d postponed at the cut x %.3f confirmations per body = %.1f deaths "
      "(%.1f%% of the week)"
      % (qc["postponed_at_the_cut_day_two_provinces"], qc["confirmations_per_body_swabbed"],
         qc["expected_confirmed_deaths_in_the_visible_queue"],
         100 * qc["as_share_of_the_week_s_announced_deaths"]))
print(">+4 order of magnitude:",
      RESULT[">plus4_order_of_magnitude_check"]["implied_deaths_arriving_after_four_weeks_nationally"])
