#!/usr/bin/env python3
"""
2026-12-01 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 1d: EVIDENCE
ARITHMETIC.

Every derived indicator quoted in the reasoning file is computed here from the frame, the
kappa check and the prior-round score, so no figure in that file is typed by hand.

THE QUESTION THIS ROUND.  The anchor week printed 480 confirmed cases against 454 and 442
in the two weeks before it -- the first back-to-back weekly rise since early October.  Is
that a real rise in confirmable disease, or is it bought by a wider testing net / a
reporting artefact?  Five tests:

 (1) LIKE-FOR-LIKE LABORATORY TEST.  The anchor week's parsed laboratory days are
     Tue..Sun.  The only other week in the parsed record with EXACTLY the same weekday
     composition is the week ending 2026-11-15, two weeks earlier.  Comparing those two
     removes the day-subset selection that made the 2026-11-24 round's positivity
     comparison uninterpretable.  A rise in positivity on FALLING throughput cannot be a
     testing-expansion artefact.
 (2) The naive adjacent-week comparison, kept so the reasoning file can show how much of
     the apparent move is subset selection.
 (3) PROVINCIAL ATTRIBUTION of the +26-case move from the week ending 2026-11-22.
 (4) The suspected-in-isolation pool and the national contact-follow-up rate.
 (5) The 2026-11-24 round scored against what has since been observed (exactly, not
     completed -- the +1 block closed on the anchor date).

Inputs : reasoning/code/2026-12-01_numbers-forecast-full_frame.json
         reasoning/code/2026-12-01_numbers-forecast-full_kappacheck.json
         reasoning/code/2026-12-01_numbers-forecast-full_scoreprior.json
Output : reasoning/code/2026-12-01_numbers-forecast-full_evidence.json

Run: /usr/bin/python3 -I reasoning/code/2026-12-01_numbers-forecast-full_evidence.py
"""
import json, math, os
import datetime as dt

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-12-01_numbers-forecast-full_frame.json")
KCHK  = os.path.join(ROOT, "reasoning/code/2026-12-01_numbers-forecast-full_kappacheck.json")
SCORE = os.path.join(ROOT, "reasoning/code/2026-12-01_numbers-forecast-full_scoreprior.json")
OUT   = os.path.join(ROOT, "reasoning/code/2026-12-01_numbers-forecast-full_evidence.json")

F = json.load(open(FRAME))
K = json.load(open(KCHK))
S = json.load(open(SCORE))
PROVS = ["Ituri", "North Kivu", "Haut-Uele", "Tshopo", "Other"]

# ====================================================================== 1. laboratory
LW = F["lab_weeks"]
def wd_profile(w):
    return tuple(sorted((dt.date.fromisoformat(d).weekday() + 1) % 7 for d in w["days_parsed"]))

cur = LW[-1]
cur_prof = wd_profile(cur)
# the most recent EARLIER week whose parsed days are exactly the same weekdays
match = None
for w in reversed(LW[:-1]):
    if wd_profile(w) == cur_prof:
        match = w
        break

def lab_pair(a, b):
    """b = later week, a = earlier week."""
    return {
        "earlier_week": a["week_ending"], "later_week": b["week_ending"],
        "earlier_days": a["days_parsed"], "later_days": b["days_parsed"],
        "samples_per_day": [a["samples_per_day"], b["samples_per_day"]],
        "effort_ratio": b["samples_per_day"] / a["samples_per_day"],
        "positivity": [a["positivity"], b["positivity"]],
        "positivity_ratio": b["positivity"] / a["positivity"],
        "positives_per_day": [a["positivity"] * a["samples_per_day"],
                              b["positivity"] * b["samples_per_day"]],
        "positives_per_day_ratio": (b["positivity"] * b["samples_per_day"]) /
                                   (a["positivity"] * a["samples_per_day"]),
        # if confirmable disease were UNCHANGED and the throughput move were pure
        # dilution/concentration of a fixed suspect pool, positivity would move exactly
        # inversely with effort:
        "positivity_if_pure_dilution": a["positivity"] / (b["samples_per_day"] / a["samples_per_day"]),
    }

LIKE = lab_pair(match, cur) if match else None
NAIVE = lab_pair(LW[-2], cur)

# INDEPENDENT LEVEL ESTIMATE FROM THE LABORATORY.  The like-for-like pair compares the
# SAME six weekdays two weeks apart, so the ratio of positives per parsed day is a
# day-composition-free estimate of how much the weekly confirmed-case total moved over
# those two weeks.  Applying it to the EARLIER week's full seven-day CSV total gives a
# weekly level that never passes through the anchor week's printed total -- a cross-check
# on the EWMA level that uses the laboratory denominators rather than the case series.
WB = {b["end"]: b["cases"] for b in F["weekly_blocks"]}
LAB_IMPLIED_LEVEL = None
if LIKE:
    base = WB.get(LIKE["earlier_week"])
    if base:
        LAB_IMPLIED_LEVEL = {
            "base_week": LIKE["earlier_week"], "base_week_cases": base,
            "like_for_like_ratio": LIKE["positives_per_day_ratio"],
            "implied_weekly_level": base * LIKE["positives_per_day_ratio"],
            "anchor_week_printed": WB.get(cur["week_ending"]),
            "implied_over_printed": (base * LIKE["positives_per_day_ratio"]) /
                                    WB.get(cur["week_ending"], 1),
        }

# how complete is each week's parsed laboratory record, and do the parsed positives equal
# the CSV daily increments on those days?
LVC = F["lab_vs_csv"]
cur_days = cur["days_parsed"]
LAB_AGREE = {d: LVC[d] for d in cur_days if d in LVC}
LAB_ALL_AGREE = all(v["agree"] for v in LAB_AGREE.values())

# ====================================================================== 2. provincial
PB = [b for b in F["prov_blocks"] if b.get("components")]
pa, pb_ = PB[-2], PB[-1]
PROV_MOVE = {}
for p in PROVS:
    x, y = pa["components"][p], pb_["components"][p]
    PROV_MOVE[p] = {"prev": x, "now": y, "delta": y - x,
                    "log_change": math.log(max(y, 0.5) / max(x, 0.5)),
                    "share_now": y / pb_["national_block"]}
NAT_MOVE = pb_["national_block"] - pa["national_block"]
PROV_SHARE_OF_MOVE = {p: (PROV_MOVE[p]["delta"] / NAT_MOVE if NAT_MOVE else None)
                      for p in PROVS}

# three-week provincial trajectory, for the reasoning file
PROV_3W = {p: [b["components"][p] for b in PB[-3:]] for p in PROVS}
PROV_3W_ENDS = [b["end"] for b in PB[-3:]]

# ====================================================================== 3. pool / contacts
ISO = F["isolation_weeks"]
CFU = F["contact_followup_weeks"]
ISO_MOVE = {"weeks": [(w["week_ending"], w["mean_in_isolation"]) for w in ISO[-4:]],
            "ratio_last_over_prev": ISO[-1]["mean_in_isolation"] / ISO[-2]["mean_in_isolation"]}
CFU_MOVE = {"weeks": [(w["week_ending"], w["mean_rate"], w["mean_under_followup"]) for w in CFU],
            "delta_rate_last": CFU[-1]["mean_rate"] - CFU[-2]["mean_rate"],
            "ratio_pool_last_over_prev": CFU[-1]["mean_under_followup"] / CFU[-2]["mean_under_followup"]}

# ====================================================================== 4. kappa context
KB = K["blocks"]
KAPPA_12 = [(b["end"], round(b["kappa"], 4)) for b in KB[-12:]]
CD = K["community_death_weeks"]
COMMUNITY = [(w["week_ending"], w["days"], w["community"], w["centre"],
              round(w["community_share"], 4)) for w in CD[-5:]]

# ====================================================================== 5. prior round
PRIOR = [r for r in S["rows"] if r["forecast_date"] == "2026-11-24"]
PRIOR_SUMMARY = S["summary"].get("round_2026-11-24")

# ====================================================================== 6. daily shape
DI = F["daily_increments"]
last14 = sorted(DI)[-14:]
DAILY_LAST14 = [(d, DI[d], dt.date.fromisoformat(d).strftime("%a")) for d in last14]
# is there a single-day lump (an A2 candidate) inside the anchor week?
anchor_week_days = sorted(DI)[-7:]
aw = [DI[d] for d in anchor_week_days]
LUMP = {"days": anchor_week_days, "values": aw, "max": max(aw), "min": min(aw),
        "max_over_mean": max(aw) / (sum(aw) / len(aw))}

json.dump({
    "generated_by": "reasoning/code/2026-12-01_numbers-forecast-full_evidence.py",
    "lab_like_for_like": LIKE, "lab_naive_adjacent": NAIVE,
    "lab_implied_level": LAB_IMPLIED_LEVEL,
    "lab_weeks": LW, "lab_positives_vs_csv_anchor_week": LAB_AGREE,
    "lab_all_agree_anchor_week": LAB_ALL_AGREE,
    "prov_move": PROV_MOVE, "national_move": NAT_MOVE,
    "prov_share_of_move": PROV_SHARE_OF_MOVE,
    "prov_3w": PROV_3W, "prov_3w_ends": PROV_3W_ENDS,
    "isolation": ISO_MOVE, "contact_followup": CFU_MOVE,
    "kappa_last12": KAPPA_12, "community_share": COMMUNITY,
    "prior_round_rows": PRIOR, "prior_round_summary": PRIOR_SUMMARY,
    "daily_last14": DAILY_LAST14, "anchor_week_lump_check": LUMP,
}, open(OUT, "w"), indent=1)

print("LABORATORY -- like-for-like (same weekday composition):")
if LIKE:
    print("  %s (%s)  ->  %s (%s)" % (LIKE["earlier_week"], ",".join(
        dt.date.fromisoformat(d).strftime("%a") for d in LIKE["earlier_days"]),
        LIKE["later_week"], ",".join(
        dt.date.fromisoformat(d).strftime("%a") for d in LIKE["later_days"])))
    print("  samples/day  %.1f -> %.1f   (effort ratio %.4f)" % (
        LIKE["samples_per_day"][0], LIKE["samples_per_day"][1], LIKE["effort_ratio"]))
    print("  positivity   %.4f -> %.4f  (ratio %.4f ; pure-dilution prediction %.4f)" % (
        LIKE["positivity"][0], LIKE["positivity"][1], LIKE["positivity_ratio"],
        LIKE["positivity_if_pure_dilution"]))
    print("  positives/d  %.2f -> %.2f   (ratio %.4f)" % (
        LIKE["positives_per_day"][0], LIKE["positives_per_day"][1],
        LIKE["positives_per_day_ratio"]))
else:
    print("  no earlier week with the same weekday composition")
if LAB_IMPLIED_LEVEL:
    L_ = LAB_IMPLIED_LEVEL
    print("  IMPLIED WEEKLY LEVEL (laboratory route, independent of the anchor week's")
    print("  printed total): %d x %.4f = %.1f cases/week, against the anchor week's"
          % (L_["base_week_cases"], L_["like_for_like_ratio"], L_["implied_weekly_level"]))
    print("  printed %d  (ratio %.4f)" % (L_["anchor_week_printed"], L_["implied_over_printed"]))
print("\nLABORATORY -- naive adjacent-week comparison (NOT like-for-like):")
print("  %s -> %s  effort %.4f  positivity %.4f -> %.4f (ratio %.4f)" % (
    NAIVE["earlier_week"], NAIVE["later_week"], NAIVE["effort_ratio"],
    NAIVE["positivity"][0], NAIVE["positivity"][1], NAIVE["positivity_ratio"]))
print("  anchor-week parsed positives equal the CSV daily increments on every day:",
      LAB_ALL_AGREE)

print("\nPROVINCIAL attribution of the national move %+d (%s -> %s):" % (
    NAT_MOVE, pa["end"], pb_["end"]))
for p in PROVS:
    m = PROV_MOVE[p]
    print("  %-11s %6.1f -> %6.1f  delta %+6.1f  (%.0f%% of the move)  share now %.3f" % (
        p, m["prev"], m["now"], m["delta"],
        100 * (PROV_SHARE_OF_MOVE[p] or 0), m["share_now"]))
print("  three-week trajectory (%s):" % ", ".join(PROV_3W_ENDS))
for p in PROVS:
    print("    %-11s %s" % (p, [round(x, 1) for x in PROV_3W[p]]))

print("\nISOLATION pool (weekly mean):", [(a, round(b, 1)) for a, b in ISO_MOVE["weeks"]],
      " ratio %.3f" % ISO_MOVE["ratio_last_over_prev"])
print("CONTACT follow-up:", [(a, round(b, 4), round(c)) for a, b, c in CFU_MOVE["weeks"]])
print("  change in rate %+.4f ; contact pool ratio %.3f" % (
    CFU_MOVE["delta_rate_last"], CFU_MOVE["ratio_pool_last_over_prev"]))

print("\nKAPPA last 12 blocks:", KAPPA_12)
print("COMMUNITY-death share:", COMMUNITY)

print("\nDAILY increments, last 14 days:")
print("  " + "  ".join("%s %s=%d" % (d[5:], w, v) for d, v, w in DAILY_LAST14))
print("  anchor week max/mean = %.3f (no single-day lump if < ~1.5)" % LUMP["max_over_mean"])

print("\nPRIOR ROUND 2026-11-24, scored:")
for r in PRIOR:
    print("  %-6s %s %s  observed %7.1f  median %7.1f  PIT %5.1f  in50 %s" % (
        r["metric"], r["horizon"], r["horizon_date"], r["observed_dow_completed"],
        r["median"], r["pit_percentile"], r["in50"]))
print("  summary:", PRIOR_SUMMARY)
print("\nwrote", OUT)
