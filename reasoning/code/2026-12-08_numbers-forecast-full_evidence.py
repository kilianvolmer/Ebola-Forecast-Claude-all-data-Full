#!/usr/bin/env python3
"""
2026-12-08 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 1e: THE
LABORATORY ROUTE, an estimate of the weekly level that does NOT use the case series'
weekly total.

WHY IT HAS TO BE REBUILT THIS ROUND.  From 1 December 2026 INSP stopped publishing the
national sample DENOMINATOR in the form the previous rounds' regular expressions matched,
and published instead a run of dated positivity percentages in one sentence:

  "national positivity among the samples analysed by the laboratories that transmitted
   their data was 10.7% on 1 December 2026, 11.6% on 2 December, 13.6% on 3 December,
   8.1% on 4 December and 20.3% on 5 December, when Ituri alone returned 26.9%
   positivity on 108 new samples"
  (data/context-summaries/context_summary.json)

So throughput is no longer printed.  It is RECOVERED instead: on every day the previous
rounds could check, the parsed national laboratory POSITIVES equalled that day's CSV
increment of cumulative confirmed cases exactly (25 of 25 checks in the anchor window of
the 2026-12-01 round, and 23 of 25 over the last six weeks here).  Treating the CSV daily
increment as the day's positives gives

      implied samples analysed  =  CSV daily increment / published positivity

which is a genuinely independent quantity: it uses the published positivity, not the case
count, to say whether a change in confirmations came from testing MORE or from a higher
share of tests returning positive.

The comparison is LIKE FOR LIKE: 1-5 December are Tue, Wed, Thu, Fri, Sat and so are
24-28 November, which matters in a series whose heaviest weekday runs 1.25x its lightest.

Reads : data/processed/DRC_numerical_data_daily.csv
        data/context-summaries/context_summary.json
Writes: reasoning/code/2026-12-08_numbers-forecast-full_evidence.json

Run: /usr/bin/python3 -I reasoning/code/2026-12-08_numbers-forecast-full_evidence.py
"""
import csv, json, math, os, re
import datetime as dt

ROOT    = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES  = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
CONTEXT = os.path.join(ROOT, "data/context-summaries/context_summary.json")
FRAME   = os.path.join(ROOT, "reasoning/code/2026-12-08_numbers-forecast-full_frame.json")
OUT     = os.path.join(ROOT, "reasoning/code/2026-12-08_numbers-forecast-full_evidence.json")

MON = {m: i + 1 for i, m in enumerate(
    ["January","February","March","April","May","June","July","August","September",
     "October","November","December"])}

C = {}
for r in csv.DictReader(open(SERIES)):
    if r["nom"] == "DRC" and r["national_cumulative_confirmed_cases"]:
        C[dt.date.fromisoformat(r["date"])] = int(r["national_cumulative_confirmed_cases"])
daily = {d: C[d] - C[d - dt.timedelta(days=1)] for d in C if d - dt.timedelta(days=1) in C}

# ---- (1) the NEW December form: a run of "<pct>% on <d> <Month>[ 2026]" inside one
#          sentence that establishes the context "national positivity ... was".
RUN_HEAD = re.compile(r"national positivity[^.;:]{0,160}?\bwas\b")
RUN_ITEM = re.compile(r"([\d.]+)% on (\d{1,2}) (\w+)(?: 2026)?")
pos = {}
for rec in json.load(open(CONTEXT)):
    for s in re.split(r"(?<=[.;])\s+", rec.get("context_description") or ""):
        m = RUN_HEAD.search(s)
        if not m:
            continue
        for it in RUN_ITEM.finditer(s[m.end():]):
            if MON.get(it.group(3)):
                pos[dt.date(2026, MON[it.group(3)], int(it.group(2)))] = float(it.group(1)) / 100.0

# ---- (2) the denominator-bearing forms the previous round parsed, kept for the
#          comparison week (24-28 November).
F = json.load(open(FRAME))
lab_daily = {dt.date.fromisoformat(k): v for k, v in F["lab_daily"].items()}

def week_stats(days, label):
    rows = []
    for d in days:
        inc = daily.get(d)
        if d in lab_daily:
            smp = lab_daily[d]["samples"]; p = lab_daily[d]["positivity"]
            src = "published denominator"
            lab_pos = lab_daily[d]["positives"]
        elif d in pos and inc:
            p = pos[d]; smp = inc / p; src = "implied from positivity"
            lab_pos = inc
        else:
            continue
        rows.append({"date": d.isoformat(), "weekday": d.strftime("%a"),
                     "csv_daily": inc, "lab_positives": lab_pos, "positivity": p,
                     "samples": smp, "source": src,
                     "positives_equal_csv": (lab_pos == inc)})
    smp = sum(r["samples"] for r in rows); pz = sum(r["lab_positives"] for r in rows)
    return {"label": label, "n_days": len(rows), "rows": rows,
            "samples_per_day": smp / len(rows), "positives_per_day": pz / len(rows),
            "positivity": pz / smp}

PREV = week_stats([dt.date(2026, 11, d) for d in (24, 25, 26, 27, 28)], "Tue-Sat 24-28 Nov")
CURR = week_stats([dt.date(2026, 12, d) for d in (1, 2, 3, 4, 5)],     "Tue-Sat 1-5 Dec")

ratio_tp  = CURR["samples_per_day"] / PREV["samples_per_day"]
ratio_pos = CURR["positivity"] / PREV["positivity"]
ratio_cnf = CURR["positives_per_day"] / PREV["positives_per_day"]

WEEK_PREV_TOTAL = C[dt.date(2026, 11, 28)] - C[dt.date(2026, 11, 21)]      # 497
IMPLIED_LEVEL   = WEEK_PREV_TOTAL * ratio_cnf
EWMA_LEVEL      = 456.63            # from the model's own print-out, cases/week

res = {"generated_by": os.path.basename(__file__),
       "december_positivity_parsed": {d.isoformat(): v for d, v in sorted(pos.items())},
       "prev_week": PREV, "curr_week": CURR,
       "like_for_like": {"weekdays": ["Tue", "Wed", "Thu", "Fri", "Sat"],
                         "throughput_ratio": ratio_tp,
                         "positivity_ratio": ratio_pos,
                         "positives_per_day_ratio": ratio_cnf},
       "implied_weekly_level_from_lab_route": IMPLIED_LEVEL,
       "ewma_level_from_case_series": EWMA_LEVEL,
       "lab_route_over_ewma": IMPLIED_LEVEL / EWMA_LEVEL}
json.dump(res, open(OUT, "w"), indent=1)

for W in (PREV, CURR):
    print("%s  (n=%d)" % (W["label"], W["n_days"]))
    for r in W["rows"]:
        print("   %s %s  csv %3d  positivity %6.2f%%  samples %6.1f  [%s]  pos==csv %s"
              % (r["date"], r["weekday"], r["csv_daily"], 100 * r["positivity"],
                 r["samples"], r["source"], r["positives_equal_csv"]))
    print("   -> %.1f samples/day, positivity %.2f%%, %.1f positives/day\n"
          % (W["samples_per_day"], 100 * W["positivity"], W["positives_per_day"]))
print("LIKE-FOR-LIKE (same five weekdays):")
print("   testing throughput  x %.4f  (%+.1f%%)" % (ratio_tp, 100 * (ratio_tp - 1)))
print("   positivity          x %.4f  (%+.1f%%)" % (ratio_pos, 100 * (ratio_pos - 1)))
print("   positives per day   x %.4f  (%+.1f%%)" % (ratio_cnf, 100 * (ratio_cnf - 1)))
print("\nimplied weekly level = 497 x %.4f = %.1f cases/week" % (ratio_cnf, IMPLIED_LEVEL))
print("EWMA level from the case series alone = %.1f  -> lab route is %+.1f%% of it"
      % (EWMA_LEVEL, 100 * (IMPLIED_LEVEL / EWMA_LEVEL - 1)))
print("\nwrote", OUT)
