#!/usr/bin/env python3
"""
2026-12-15 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 1e: THE
LABORATORY ROUTE, an estimate of the direction of the weekly level that does NOT use the
case series' weekly total.

WHY IT HAD TO BE REBUILT AGAIN THIS ROUND.  The previous round already had to recover the
national testing denominator because INSP stopped printing it on 1 December 2026, and
published a run of dated national positivity percentages instead:

  "national positivity among the samples analysed by the laboratories that transmitted
   their data was 10.7% on 1 December 2026, 11.6% on 2 December, 13.6% on 3 December,
   8.1% on 4 December and 20.3% on 5 December"
  (data/context-summaries/context_summary.json)

THAT RUN STOPS ON 5 DECEMBER.  For the anchor week (6-12 December) the in-repo record
carries NO national positivity figure at all.  What it does carry is PROVINCIAL
new-sample counts and positives for Ituri and North Kivu -- the two provinces that print
97.7% of the anchor week's confirmations -- on four of the seven days.  So the route is
rebuilt around the EPICENTRE NEW-SAMPLE PAIR (count of new samples from living suspects,
count of those that were positive), which is the quantity that separates "more testing"
from "a higher share of tests returning positive".

THE HONEST HEADLINE, STATED UP FRONT: four days in the anchor week and three or four in
the comparison weeks, on sentence forms that differ from day to day, is NOT enough to
pin a weekly level to the half-per-cent the previous two rounds managed.  This round the
laboratory route is reported as a DIRECTION CHECK ONLY and NO number from it enters the
model's level, rate or kappa.  See the reasoning file, "where the data were too thin".

Reads : data/context-summaries/context_summary.json   (INSP narrative, in repo)
        data/processed/DRC_numerical_data_daily.csv   (CSV daily increments)
        reasoning/code/2026-12-15_numbers-forecast-full_frame.json
Writes: reasoning/code/2026-12-15_numbers-forecast-full_evidence.json

Run: /usr/bin/python3 -I reasoning/code/2026-12-15_numbers-forecast-full_evidence.py
"""
import csv, json, math, os, re
import datetime as dt

ROOT    = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES  = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
CONTEXT = os.path.join(ROOT, "data/context-summaries/context_summary.json")
FRAME   = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_frame.json")
OUT     = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_evidence.json")

ANCHOR = dt.date(2026, 12, 12)
MON = {m: i + 1 for i, m in enumerate(
    ["January","February","March","April","May","June","July","August","September",
     "October","November","December"])}

C = {}
for r in csv.DictReader(open(SERIES)):
    if r["nom"] == "DRC" and r["national_cumulative_confirmed_cases"]:
        C[dt.date.fromisoformat(r["date"])] = int(r["national_cumulative_confirmed_cases"])
daily = {d: C[d] - C[d - dt.timedelta(days=1)] for d in C if d - dt.timedelta(days=1) in C}

SENT = []
for rec in json.load(open(CONTEXT)):
    for s in re.split(r"(?<=[.;])\s+", rec.get("context_description") or ""):
        SENT.append(s)

def sent_date(s):
    """The reporting day a sentence is about: the first '<d> <Month> 2026' it carries."""
    m = re.search(r"\b(\d{1,2}) (January|February|March|April|May|June|July|August|"
                  r"September|October|November|December)(?: 2026)?\b", s)
    if not m:
        return None
    return dt.date(2026, MON[m.group(2)], int(m.group(1)))

# ----------------------------------------------------------------------------------
# (1) THE NATIONAL ROUTE, where it still exists: the dated positivity run, with the
#     denominator RECOVERED as (CSV daily increment / published positivity).  Validated
#     on every day where a published denominator also exists (see frame.json lab_daily).
# ----------------------------------------------------------------------------------
RUN_HEAD = re.compile(r"national positivity[^.;:]{0,160}?\bwas\b")
RUN_ITEM = re.compile(r"([\d.]+)% on (\d{1,2}) (\w+)(?: 2026)?")
nat_pos = {}
for s in SENT:
    m = RUN_HEAD.search(s)
    if not m:
        continue
    for it in RUN_ITEM.finditer(s[m.end():]):
        if MON.get(it.group(3)):
            nat_pos[dt.date(2026, MON[it.group(3)], int(it.group(2)))] = float(it.group(1)) / 100.0

F = json.load(open(FRAME))
lab_daily = {dt.date.fromisoformat(k): v for k, v in F["lab_daily"].items()}

NATIONAL_ROUTE = {
    "published_denominator_days": sorted(d.isoformat() for d in lab_daily),
    "last_published_denominator_day": max(lab_daily).isoformat() if lab_daily else None,
    "positivity_run_days": {d.isoformat(): v for d, v in sorted(nat_pos.items())},
    "last_positivity_day": max(nat_pos).isoformat() if nat_pos else None,
    "days_of_anchor_week_covered": sorted(
        d.isoformat() for d in set(list(lab_daily) + list(nat_pos))
        if ANCHOR - dt.timedelta(days=6) <= d <= ANCHOR),
}

# ----------------------------------------------------------------------------------
# (2) THE EPICENTRE NEW-SAMPLE ROUTE.  Every sentence form INSP has used for a
#     PROVINCIAL new-sample pair (denominator + positives) in the last six weeks.  Each
#     pattern is written so it can only match when BOTH numbers are present; a bare
#     percentage with no denominator is deliberately NOT matched, because a positivity
#     without a denominator cannot separate throughput from share.
# ----------------------------------------------------------------------------------
PROV_RE = [
    # "19 positives among Ituri's 107 new samples (17.8%)"
    (re.compile(r"(\d+) positives? among (Ituri|North Kivu|Nord-Kivu)'s ([\d ]+) new samples"),
     lambda m: (m.group(2), int(m.group(1)), int(m.group(3).replace(" ", "")))),
    # "26 positives among North Kivu's 134 new samples (19.4%)"  -- same form, both provs
    # "16 positives among 169 new samples (9.5%)"  (province set by the clause before it)
    (re.compile(r"in (North Kivu|Nord-Kivu) (\d+) positives? among ([\d ]+) new samples"),
     lambda m: (m.group(1), int(m.group(2)), int(m.group(3).replace(" ", "")))),
    # "in North Kivu 15% positivity on the new samples (15 of 98)"
    (re.compile(r"in (North Kivu|Nord-Kivu) [\d.]+% positivity on the new samples \((\d+) of ([\d ]+)\)"),
     lambda m: (m.group(1), int(m.group(2)), int(m.group(3).replace(" ", "")))),
    # "Ituri recorded 12.7% positivity on its new samples (13 of 102)"
    (re.compile(r"(Ituri|North Kivu|Nord-Kivu) recorded [\d.]+% positivity on its new samples "
                r"\((\d+) of ([\d ]+)\)"),
     lambda m: (m.group(1), int(m.group(2)), int(m.group(3).replace(" ", "")))),
    # "North Kivu recorded 6.7% on 194 new samples"   (percentage x denominator)
    (re.compile(r"(North Kivu|Nord-Kivu|Ituri) recorded ([\d.]+)% on ([\d ]+) new samples"),
     lambda m: (m.group(1), None, int(m.group(3).replace(" ", "")), float(m.group(2)) / 100.0)),
    # "Ituri at 18.1% for new samples (23 of 127)" / "at 17.9% on new samples (15 of 84 tested)"
    (re.compile(r"(Ituri|North Kivu|Nord-Kivu) at [\d.]+% (?:for|on) new samples \((\d+) of ([\d ]+)"),
     lambda m: (m.group(1), int(m.group(2)), int(m.group(3).replace(" ", "")))),
    # "North Kivu at 14.3% on 217 new samples"  /  "at 10% positivity on 139 new samples"
    (re.compile(r"(Ituri|North Kivu|Nord-Kivu) at(?:[^.;]{0,40}?)?([\d.]+)%(?: positivity)? on ([\d ]+) new samples"),
     lambda m: (m.group(1), None, int(m.group(3).replace(" ", "")), float(m.group(2)) / 100.0)),
    # "a positivity of ... against 10% on 139 new samples"  (North Kivu clause)
    (re.compile(r"(North Kivu|Nord-Kivu)'s laboratory data show[^.;]{0,160}?against ([\d.]+)% on ([\d ]+) new samples"),
     lambda m: (m.group(1), None, int(m.group(3).replace(" ", "")), float(m.group(2)) / 100.0)),
    # "Ituri alone returned 26.9% positivity on 108 new samples"
    (re.compile(r"(Ituri|North Kivu|Nord-Kivu) alone returned ([\d.]+)% positivity on ([\d ]+) new samples"),
     lambda m: (m.group(1), None, int(m.group(3).replace(" ", "")), float(m.group(2)) / 100.0)),
    # "North Kivu at 2.7% among new samples (three of 113)"
    (re.compile(r"(Ituri|North Kivu|Nord-Kivu) at ([\d.]+)% among new samples \((?:\w+) of ([\d ]+)\)"),
     lambda m: (m.group(1), None, int(m.group(3).replace(" ", "")), float(m.group(2)) / 100.0)),
]
NAME = {"Ituri": "Ituri", "North Kivu": "North Kivu", "Nord-Kivu": "North Kivu"}

epi = {}          # date -> {province -> (positives, samples, source_form)}
for s in SENT:
    d = sent_date(s)
    if d is None or not (ANCHOR - dt.timedelta(days=41) <= d <= ANCHOR):
        continue
    for i, (pat, fn) in enumerate(PROV_RE):
        for m in pat.finditer(s):
            out = fn(m)
            prov = NAME.get(out[0])
            if prov is None:
                continue
            smp = out[2]
            posn = out[1] if out[1] is not None else out[3] * smp
            if smp <= 0:
                continue
            epi.setdefault(d, {}).setdefault(prov, (posn, smp, "form%d" % i))

EPI_DAILY = {d.isoformat(): {p: {"positives": round(v[0], 1), "new_samples": v[1],
                                 "positivity": v[0] / v[1], "source_form": v[2]}
                             for p, v in sorted(ps.items())}
             for d, ps in sorted(epi.items())}

def epi_week(end):
    s = end - dt.timedelta(days=6)
    rows = []
    for d in sorted(epi):
        if s <= d <= end and set(epi[d]) == {"Ituri", "North Kivu"}:
            pos = sum(epi[d][p][0] for p in epi[d])
            smp = sum(epi[d][p][1] for p in epi[d])
            rows.append({"date": d.isoformat(), "weekday": d.strftime("%a"),
                         "new_samples": smp, "positives": round(pos, 1),
                         "positivity": pos / smp, "csv_daily": daily.get(d)})
    if not rows:
        return {"week_ending": end.isoformat(), "n_days_both_provinces": 0, "rows": []}
    smp = sum(r["new_samples"] for r in rows); pos = sum(r["positives"] for r in rows)
    return {"week_ending": end.isoformat(), "n_days_both_provinces": len(rows),
            "rows": rows, "new_samples_per_day": smp / len(rows),
            "positives_per_day": pos / len(rows), "positivity": pos / smp,
            "weekdays": [r["weekday"] for r in rows]}

EPI_WEEKS = [epi_week(ANCHOR - dt.timedelta(days=7 * i)) for i in range(5, -1, -1)]

# North Kivu alone has the longest usable run of new-sample denominators, so it is
# reported separately: it is the one province with enough days to see a direction.
def nk_week(end):
    s = end - dt.timedelta(days=6)
    rows = [(d, epi[d]["North Kivu"]) for d in sorted(epi)
            if s <= d <= end and "North Kivu" in epi[d]]
    if not rows:
        return {"week_ending": end.isoformat(), "n_days": 0}
    smp = sum(v[1] for _, v in rows); pos = sum(v[0] for _, v in rows)
    return {"week_ending": end.isoformat(), "n_days": len(rows),
            "days": [d.isoformat() for d, _ in rows],
            "new_samples_per_day": smp / len(rows), "positives_per_day": pos / len(rows),
            "positivity": pos / smp}

NK_WEEKS = [nk_week(ANCHOR - dt.timedelta(days=7 * i)) for i in range(5, -1, -1)]

# ----------------------------------------------------------------------------------
# (3) The direction read, with its own coverage stated.
# ----------------------------------------------------------------------------------
cur = EPI_WEEKS[-1]
prv = [w for w in EPI_WEEKS[:-1] if w["n_days_both_provinces"] >= 2]
prev = prv[-1] if prv else None
DIRECTION = {"usable": bool(prev) and cur["n_days_both_provinces"] >= 2}
if DIRECTION["usable"]:
    DIRECTION.update({
        "current_week": cur["week_ending"], "current_days": cur["n_days_both_provinces"],
        "previous_week": prev["week_ending"], "previous_days": prev["n_days_both_provinces"],
        "throughput_ratio": cur["new_samples_per_day"] / prev["new_samples_per_day"],
        "positivity_ratio": cur["positivity"] / prev["positivity"],
        "positives_per_day_ratio": cur["positives_per_day"] / prev["positives_per_day"]})

NK_cur = NK_WEEKS[-1]
NK_prev = [w for w in NK_WEEKS[:-1] if w.get("n_days", 0) >= 2]
NK_DIRECTION = {"usable": bool(NK_prev) and NK_cur.get("n_days", 0) >= 2}
if NK_DIRECTION["usable"]:
    p = NK_prev[-1]
    NK_DIRECTION.update({
        "current_week": NK_cur["week_ending"], "current_days": NK_cur["n_days"],
        "previous_week": p["week_ending"], "previous_days": p["n_days"],
        "throughput_ratio": NK_cur["new_samples_per_day"] / p["new_samples_per_day"],
        "positivity_ratio": NK_cur["positivity"] / p["positivity"],
        "positives_per_day_ratio": NK_cur["positives_per_day"] / p["positives_per_day"]})

VERDICT = ("DIRECTION CHECK ONLY. The national positivity run stops on 5 December 2026 and "
           "no national denominator has been published since 30 November, so the anchor "
           "week cannot be measured the way the two previous rounds measured theirs. The "
           "epicentre new-sample route covers only %d of the anchor week's seven days with "
           "BOTH provinces present, on heterogeneous sentence forms. NO NUMBER FROM THIS "
           "SCRIPT ENTERS THE MODEL." % cur["n_days_both_provinces"])

json.dump({"generated_by": os.path.basename(__file__),
           "anchor": ANCHOR.isoformat(),
           "national_route": NATIONAL_ROUTE,
           "epicentre_daily": EPI_DAILY,
           "epicentre_weeks": EPI_WEEKS,
           "north_kivu_weeks": NK_WEEKS,
           "direction_epicentre": DIRECTION,
           "direction_north_kivu": NK_DIRECTION,
           "verdict": VERDICT}, open(OUT, "w"), indent=1)

print("NATIONAL ROUTE")
print("   last published denominator day :", NATIONAL_ROUTE["last_published_denominator_day"])
print("   last national positivity day   :", NATIONAL_ROUTE["last_positivity_day"])
print("   anchor-week days covered       :", NATIONAL_ROUTE["days_of_anchor_week_covered"])
print("\nEPICENTRE NEW-SAMPLE PAIRS parsed (Ituri / North Kivu), last six weeks:")
for d, ps in EPI_DAILY.items():
    print("  ", d, {p: "%d/%d = %.1f%%" % (round(v["positives"]), v["new_samples"],
                                           100 * v["positivity"]) for p, v in ps.items()})
print("\nEPICENTRE WEEKS (days with BOTH provinces):")
for w in EPI_WEEKS:
    if w["n_days_both_provinces"]:
        print("   %s n=%d %s  new samples/day %6.1f  positivity %5.2f%%  positives/day %5.1f"
              % (w["week_ending"], w["n_days_both_provinces"], w["weekdays"],
                 w["new_samples_per_day"], 100 * w["positivity"], w["positives_per_day"]))
    else:
        print("   %s n=0" % w["week_ending"])
print("\nNORTH KIVU ALONE:")
for w in NK_WEEKS:
    if w.get("n_days"):
        print("   %s n=%d  new samples/day %6.1f  positivity %5.2f%%  positives/day %5.1f  %s"
              % (w["week_ending"], w["n_days"], w["new_samples_per_day"],
                 100 * w["positivity"], w["positives_per_day"], w["days"]))
print("\ndirection (epicentre) :", {k: (round(v, 4) if isinstance(v, float) else v)
                                    for k, v in DIRECTION.items()})
print("direction (North Kivu):", {k: (round(v, 4) if isinstance(v, float) else v)
                                  for k, v in NK_DIRECTION.items()})
print("\n" + VERDICT)
print("\nwrote", OUT)
