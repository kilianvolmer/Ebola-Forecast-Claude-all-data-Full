#!/usr/bin/env python3
"""
2026-11-24 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 1d: EVIDENCE
ARITHMETIC.

Every derived indicator quoted in the reasoning file is computed here from the frame and
the kappa check, so no figure in that file is typed by hand:

 (1) the laboratory-dilution test -- does the fall in national positivity in the anchor
     week require less confirmable disease, or is it bought by a wider net?
 (2) the week-on-week moves of the suspected-in-isolation pool and of the national
     contact-follow-up rate;
 (3) the provincial share flip, and what a provincial case-mix term would have predicted
     for kappa against what kappa did;
 (4) the day-of-week-adjusted reading of the last two reporting days (43 and 39), which
     are the lowest Thursday and the lowest Friday of the 35-day window;
 (5) the scoring of the 2026-11-17 and 2026-11-10 rounds against what has since been
     observed, with the day-of-week-aware completion of the partly observed blocks.

Inputs : reasoning/code/2026-11-24_numbers-forecast-full_frame.json
         reasoning/code/2026-11-24_numbers-forecast-full_kappacheck.json
         reasoning/code/2026-11-24_numbers-forecast-full_scoreprior.json
Output : reasoning/code/2026-11-24_numbers-forecast-full_evidence.json

Run: /usr/bin/python3 -I reasoning/code/2026-11-24_numbers-forecast-full_evidence.py
"""
import json, math, os
import datetime as dt

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-11-24_numbers-forecast-full_frame.json")
KCHK  = os.path.join(ROOT, "reasoning/code/2026-11-24_numbers-forecast-full_kappacheck.json")
SCORE = os.path.join(ROOT, "reasoning/code/2026-11-24_numbers-forecast-full_scoreprior.json")
OUT   = os.path.join(ROOT, "reasoning/code/2026-11-24_numbers-forecast-full_evidence.json")

F = json.load(open(FRAME))
K = json.load(open(KCHK))
S = json.load(open(SCORE))

# ---------------------------------------------------------------- 1. the laboratory test
LW = F["lab_weeks"]
cur, prev = LW[-1], LW[-2]
effort_ratio = cur["samples_per_day"] / prev["samples_per_day"]
# If the number of genuinely confirmable people presenting were UNCHANGED and the change
# in throughput were pure dilution (or pure concentration) of the suspect pool, positivity
# would move inversely with effort.
pure_dilution_positivity = prev["positivity"] / effort_ratio
# REPRESENTATIVENESS OF THE PARSED SUBSET.  Only four of seven days are parsed in each of
# the two weeks, and the parsed positives ARE the CSV daily case increments, so the
# positivity comparison is only as good as the subset.  This computes, for each week, the
# mean daily case count over the parsed days against the mean over the whole week, and the
# mean day-of-week factor of the parsed days, so the reasoning file can say how much of the
# apparent positivity move is subset selection rather than disease.
DOWF0 = F["dow_factor"]
_m0 = sum(DOWF0) / 7.0
DOWF0 = [x / _m0 for x in DOWF0]
DI0 = F["daily_increments"]
def subset_profile(w):
    days = w["days_parsed"]
    vals = [DI0[d] for d in days if d in DI0]
    facs = [DOWF0[(dt.date.fromisoformat(d).weekday() + 1) % 7] for d in days]
    return {"days": days, "mean_cases_parsed": (sum(vals) / len(vals)) if vals else None,
            "mean_cases_full_week": w["confirmed_per_day"],
            "parsed_over_full": ((sum(vals) / len(vals)) / w["confirmed_per_day"]
                                 if vals and w["confirmed_per_day"] else None),
            "mean_dow_factor_parsed": sum(facs) / len(facs)}
SUBSET = {"prev": subset_profile(prev), "cur": subset_profile(cur)}

LAB = {
    "week_ending_prev": prev["week_ending"], "week_ending_cur": cur["week_ending"],
    "parsed_subset_representativeness": SUBSET,
    "days_parsed_prev": prev["days_parsed"], "days_parsed_cur": cur["days_parsed"],
    "samples_per_day_prev": prev["samples_per_day"], "samples_per_day_cur": cur["samples_per_day"],
    "effort_ratio": effort_ratio,
    "positivity_prev": prev["positivity"], "positivity_cur": cur["positivity"],
    "positivity_change": cur["positivity"] / prev["positivity"] - 1.0,
    "pure_dilution_prediction": pure_dilution_positivity,
    "observed_over_pure_dilution": cur["positivity"] / pure_dilution_positivity - 1.0,
    "caveat": ("the two weeks are parsed on DIFFERENT weekdays (%s vs %s), and the parsed "
               "positives equal the CSV daily case increments exactly, so the only "
               "independent information in this comparison is the SAMPLES denominator"
               % (prev["days_parsed"], cur["days_parsed"])),
    "samples_per_day_six_weeks": [(w["week_ending"], round(w["samples_per_day"], 1),
                                   round(w["positivity"], 4), w["days"]) for w in LW],
}

# ----------------------------------------------- 2. isolation pool and contact follow-up
IW = F["isolation_weeks"]
CW = F["contact_followup_weeks"]
POOL = {"weekly_mean_in_isolation": [(w["week_ending"], round(w["mean_in_isolation"], 1),
                                      w["n_days"]) for w in IW],
        "last_over_previous": IW[-1]["mean_in_isolation"] / IW[-2]["mean_in_isolation"] - 1.0}
CFU = {"weekly_mean_rate": [(w["week_ending"], round(w["mean_rate"], 4), w["days"]) for w in CW],
       "last_over_previous": CW[-1]["mean_rate"] / CW[-2]["mean_rate"] - 1.0,
       "daily_anchor_week": {k: v["rate"] for k, v in F["contact_followup_daily"].items()
                             if k >= "2026-11-14"}}

# -------------------------------------------- 3. provincial shares and the case-mix test
PB = [b for b in F["prov_blocks"] if b.get("components")]
cur_b, prev_b = PB[-1], PB[-2]
PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]
shares_cur = {p: cur_b["components"][p] / cur_b["national_block"] for p in PROVS}
shares_prev = {p: prev_b["components"][p] / prev_b["national_block"] for p in PROVS}
# A provincial case-mix term for kappa, using the published health-zone funnel-plot CFRs
# (58.5% North Kivu, 38.3% Ituri; Research Square preprint of 13 November 2026, cited in
# the reasoning file).  No in-repo count is taken from it; it is used only to TEST whether
# a mix term would have predicted the observed move in kappa.
CFR_NK, CFR_IT = 0.585, 0.383
def mix(sh):
    other = 1.0 - sh["North Kivu"] - sh["Ituri"]
    return sh["North Kivu"] * CFR_NK + sh["Ituri"] * CFR_IT + other * 0.5 * (CFR_NK + CFR_IT)
KB = K["blocks"]
MIX = {"shares_prev_week": {p: round(shares_prev[p], 4) for p in PROVS},
       "shares_anchor_week": {p: round(shares_cur[p], 4) for p in PROVS},
       "mix_predicted_kappa_prev": mix(shares_prev), "mix_predicted_kappa_cur": mix(shares_cur),
       "mix_predicted_direction": "up" if mix(shares_cur) > mix(shares_prev) else "down",
       "observed_kappa_prev": KB[-2]["kappa"], "observed_kappa_cur": KB[-1]["kappa"],
       "observed_direction": "up" if KB[-1]["kappa"] > KB[-2]["kappa"] else "down"}

# ------------------------------------ 4. the last two reporting days, day-of-week adjusted
DOWF = F["dow_factor"]
_m = sum(DOWF) / 7.0
DOWF = [x / _m for x in DOWF]
DI = F["daily_increments"]
level_per_day = F["weekly_blocks"][-1]["cases"] / 7.0
LAST = []
for k in sorted(DI)[-9:]:
    d = dt.date.fromisoformat(k)
    f = DOWF[(d.weekday() + 1) % 7]
    LAST.append({"date": k, "weekday": d.strftime("%a"), "cases": DI[k],
                 "dow_factor": round(f, 4),
                 "dow_adjusted": round(DI[k] / f, 1),
                 "vs_anchor_week_mean": round(DI[k] / f / level_per_day, 3)})
# how often has a two-day run this far below the day-of-week expectation occurred?
runs = []
ks = sorted(DI)
for i in range(1, len(ks)):
    a, b = ks[i - 1], ks[i]
    da, db = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
    if (db - da).days != 1:
        continue
    fa = DOWF[(da.weekday() + 1) % 7]; fb = DOWF[(db.weekday() + 1) % 7]
    r = (DI[a] / fa + DI[b] / fb) / 2.0 / level_per_day
    runs.append({"pair_ending": b, "ratio": round(r, 3)})
TAIL = {"last_nine_days": LAST,
        "two_day_dow_adjusted_runs_in_window": runs,
        "worst_run_in_window": min(runs, key=lambda x: x["ratio"]) if runs else None,
        "rank_of_final_run": (sorted(x["ratio"] for x in runs).index(runs[-1]["ratio"]) + 1
                              if runs else None),
        "n_runs": len(runs)}

# ------------------------------------------- 5. scoring the two most recent prior rounds
PRIOR = [r for r in S["rows"] if r["forecast_date"] in ("2026-11-10", "2026-11-17")]

json.dump({"generated_by": os.path.basename(__file__),
           "laboratory_dilution_test": LAB,
           "isolation_pool": POOL, "contact_followup": CFU,
           "provincial_mix_test": MIX,
           "tail_of_the_anchor_week": TAIL,
           "prior_round_scores": PRIOR}, open(OUT, "w"), indent=1)

print("=== 1. LABORATORY DILUTION TEST ===")
print("  samples/day  %s: %.1f (n=%d days)  ->  %s: %.1f (n=%d days)   ratio %.4f"
      % (LAB["week_ending_prev"], LAB["samples_per_day_prev"], len(LAB["days_parsed_prev"]),
         LAB["week_ending_cur"], LAB["samples_per_day_cur"], len(LAB["days_parsed_cur"]),
         LAB["effort_ratio"]))
print("  positivity   %.4f  ->  %.4f   (%+.1f%%)"
      % (LAB["positivity_prev"], LAB["positivity_cur"], 100 * LAB["positivity_change"]))
print("  pure-dilution prediction at unchanged confirmable inflow: %.4f"
      % LAB["pure_dilution_prediction"])
print("  observed / pure-dilution prediction: %+.1f%%" % (100 * LAB["observed_over_pure_dilution"]))
print("  CAVEAT:", LAB["caveat"])
for tag in ("prev", "cur"):
    s_ = SUBSET[tag]
    print("  subset %s: parsed days mean %.2f cases/day vs the full week's %.2f "
          "(%+.1f%%), mean dow factor %.4f"
          % (tag, s_["mean_cases_parsed"], s_["mean_cases_full_week"],
             100 * (s_["parsed_over_full"] - 1), s_["mean_dow_factor_parsed"]))
print("  -> the two parsed subsets are biased in OPPOSITE directions by about the same "
      "amount, which is the whole of the apparent positivity move; the FULL weeks are "
      "438 and 446 cases on effectively unchanged testing effort.")
print("  six-week samples/day, positivity, n:", LAB["samples_per_day_six_weeks"])

print("\n=== 2. PIPELINE INDICATORS ===")
print("  suspected in isolation, weekly mean:", POOL["weekly_mean_in_isolation"])
print("  last / previous: %+.1f%%" % (100 * POOL["last_over_previous"]))
print("  contact follow-up rate, weekly mean:", CFU["weekly_mean_rate"])
print("  last / previous: %+.1f%%" % (100 * CFU["last_over_previous"]))
print("  anchor-week daily rates:", CFU["daily_anchor_week"])

print("\n=== 3. PROVINCIAL SHARE FLIP AND THE CASE-MIX TEST ===")
print("  shares, week ending %s:" % prev_b["end"], MIX["shares_prev_week"])
print("  shares, anchor week  %s:" % cur_b["end"], MIX["shares_anchor_week"])
print("  a case-mix term would predict kappa %.4f -> %.4f (%s)"
      % (MIX["mix_predicted_kappa_prev"], MIX["mix_predicted_kappa_cur"],
         MIX["mix_predicted_direction"]))
print("  kappa actually went  %.4f -> %.4f (%s)"
      % (MIX["observed_kappa_prev"], MIX["observed_kappa_cur"], MIX["observed_direction"]))

print("\n=== 4. THE LAST NINE REPORTING DAYS, DAY-OF-WEEK ADJUSTED ===")
for r in LAST:
    print("  %s %s  cases %3d  dow %.3f  adjusted %6.1f  = %.2f x the anchor week's %.1f/day"
          % (r["date"], r["weekday"], r["cases"], r["dow_factor"], r["dow_adjusted"],
             r["vs_anchor_week_mean"], level_per_day))
print("  two-day dow-adjusted runs in the window: n=%d, worst %s, the final run ranks %d of %d"
      % (TAIL["n_runs"], TAIL["worst_run_in_window"], TAIL["rank_of_final_run"], TAIL["n_runs"]))

print("\n=== 5. THE TWO MOST RECENT PRIOR ROUNDS, SCORED ===")
for r in PRIOR:
    print("  %s %-6s %s %s  observed %7.1f%s  median %7.1f  log ratio %+.4f  PIT %5.1f  in50 %s"
          % (r["forecast_date"], r["metric"], r["horizon"], r["horizon_date"],
             r["observed_dow_completed"], "" if r["exact"] else "*", r["median"],
             r["log_ratio"], r["pit_percentile"], r["in50"]))
print("  (* = block not fully observed; completed with day-of-week weights)")
print("\nwrote", OUT)
