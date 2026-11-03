#!/usr/bin/env python3
"""Self-check for the 2026-11-03 reporting-delay / backfill nowcast.

Re-derives everything it can INDEPENDENTLY of the frame and the model (the
anchor, the week, the cohort totals, the identities) and then asserts every
requirement of the deliverable.  Prints a count of checks and fails loudly.
"""
import csv
import datetime as dt
import json
import math
import os

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
TAG = "2026-11-03_future-underreporting-full"
CSVP = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-11-03_full.csv")

N = 0
FAIL = []


def ck(cond, msg):
    global N
    N += 1
    if not cond:
        FAIL.append(msg)


HEADER = ("forecast_date,anchor_date,current_week_ending,country,metric,quantity,horizon,"
          "horizon_week_ending,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,"
          "hi10,hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]

# ---------------------------------------------------------------- 1. independent frame
rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
S = {}
for r in rows:
    if r["nom"] != "DRC":
        continue
    S[r["date"]] = (int(r["national_cumulative_confirmed_cases"]) if r["national_cumulative_confirmed_cases"] else None,
                    int(r["national_cumulative_confirmed_deaths"]) if r["national_cumulative_confirmed_deaths"] else None)
FD = dt.date(2026, 11, 3)
anchor = max(d for d in S if dt.date.fromisoformat(d) <= FD and (S[d][0] is not None or S[d][1] is not None))
ck(anchor == "2026-10-31", f"anchor_date recomputed as {anchor}")
ck(S[anchor] == (10467, 5103), f"anchor values recomputed as {S[anchor]}")
CWE = FD - dt.timedelta(days=(FD.weekday() + 1) % 7)
ck(CWE == dt.date(2026, 11, 1), f"current_week_ending recomputed as {CWE}")
ck(CWE.weekday() == 6, "current_week_ending is not a Sunday")
MON = CWE - dt.timedelta(days=6)
ck(MON == dt.date(2026, 10, 26), "cohort Monday")
ck((dt.date.fromisoformat(anchor) - MON).days == 5, "cut_0 offset is not 5")


def last_on_or_before(i, day):
    cand = [d for d in S if d <= day and S[d][i] is not None]
    return S[max(cand)][i]


ck(last_on_or_before(0, "2026-10-31") - last_on_or_before(0, "2026-10-25") == 407, "cohort Mon-Sat cases")
ck(last_on_or_before(1, "2026-10-31") - last_on_or_before(1, "2026-10-25") == 216, "cohort Mon-Sat deaths")
ck(last_on_or_before(0, "2026-10-24") - last_on_or_before(0, "2026-10-18") == 412, "prev week Mon-Sat cases")
ck(last_on_or_before(1, "2026-10-24") - last_on_or_before(1, "2026-10-18") == 239, "prev week Mon-Sat deaths")
ck(last_on_or_before(0, "2026-10-25") - last_on_or_before(0, "2026-10-18") == 508, "W43 complete cases")
ck(last_on_or_before(1, "2026-10-25") - last_on_or_before(1, "2026-10-18") == 285, "W43 complete deaths")
ck(S["2026-10-24"] == (9964, 4841), "2026-10-27 vintage anchor restated")
ck(S["2026-10-18"] == (9552, 4602), "2026-10-20 vintage anchor restated")
ck(S["2026-10-11"] == (9066, 4381), "2026-10-11 restated")
ck(S["2026-09-27"] == (8116, 3924), "2026-09-27 restated (GOV.UK cross-check)")
ck(S["2026-10-30"][1] is None, "the 2026-10-30 death cell should be blank in the processed series")
ck(S["2026-10-30"][0] == 10414, "2026-10-30 case cell")
ck(S["2026-10-31"][1] - S["2026-10-29"][1] == 77, "two-day death increment across the blank cell")
ck(77 == 32 + 45, "stated day deaths 30+31 October close against the series")
# the cohort report week is six of seven days
ck("2026-11-01" not in S, "2026-11-01 should not be in the series")
ck(all((MON + dt.timedelta(days=i)).isoformat() in S for i in range(6)), "six cohort report-days present")
# monotone, no backward revision in the processed series
for i, name in ((0, "cases"), (1, "deaths")):
    prev = None
    ok = True
    for d in sorted(S):
        v = S[d][i]
        if v is None:
            continue
        if prev is not None and v < prev:
            ok = False
        prev = v
    ck(ok, f"processed series not monotone for {name}")

# ---------------------------------------------------------------- 2. frame agreement
frame = json.load(open(os.path.join(CODE, f"{TAG}_frame.json")))
con, anc = frame["contract"], frame["anchor"]
ck(anc["anchor_date"] == anchor, "frame anchor_date")
ck(anc["cumulative_confirmed_cases"] == 10467 and anc["cumulative_confirmed_deaths"] == 5103, "frame anchor values")
ck(con["current_week_ending"] == CWE.isoformat(), "frame current_week_ending")
ck(con["cohort_monday"] == MON.isoformat(), "frame cohort_monday")
ck(con["iso_week"] == "2026-W44", "frame ISO week")
ck(con["cut0_data_day_is_anchor"], "cut_0 data day is the anchor")
ck(frame["insp_publication_lag"]["anchor_data_day_published"] == "2026-11-01",
   "anchor SitRep publication date")
ck(frame["insp_publication_lag"]["anchor_data_day_published"] <= con["current_week_ending"],
   "anchor SitRep published after current_week_ending")
ck(frame["insp_publication_lag"]["cohort_sunday_published"] is None,
   "a SitRep for the cohort Sunday should not exist in the repository")
for k in range(1, 5):
    ck(con["days_from_anchor"][str(k)] == 1 + 7 * k, f"days_from_anchor at +{k}")
ck([con["days_from_anchor"][str(k)] for k in range(1, 5)] == [8, 15, 22, 29],
   "days_from_anchor +1..+4 must be 8/15/22/29")
ck(con["horizon_week_endings"] == {"0": "2026-11-01", "1": "2026-11-08", "2": "2026-11-15",
                                   "3": "2026-11-22", "4": "2026-11-29"}, "horizon week endings")
ck(frame["cohort_week_partial_from_series"] == {"cases": 407, "deaths": 216,
                                                "window": ["2026-10-26", "2026-10-31"]},
   "frame cohort partial")
ck(frame["lab_identity_summary"]["holds_on"] == 5 and frame["lab_identity_summary"]["days"] == 6,
   "laboratory identity holds on 5 of 6")
ck(frame["lab_identity_summary"]["breaks"] == {"2026-10-28": 3},
   "the single identity break is +3 on 28 October (backfill direction)")
ck(frame["yakoma_retrospective_addition"]["cases"] == 3, "Yakoma retrospective addition")
for d, rec in frame["narrative_vs_series"].items():
    if rec.get("deaths_agree") is not None:
        ck(rec["deaths_agree"], f"death reconciliation fails on {d}")
for d, rec in frame["insp_daily_line"].items():
    ck(rec["community_pm_deaths"] + rec["intra_cte_deaths"] == rec["stated_day_deaths"],
       f"death split does not close on {d}")
ck(frame["backlog_dump_screen"]["cases"]["exceedances"] == {}, "case backlog-dump exceedance")
ck(frame["backlog_dump_screen"]["deaths"]["exceedances"] == {}, "death backlog-dump exceedance")
h = frame["harmonisation"]
ck(h["added_deaths"] == 314 and h["ituri_cumulative_deaths_before"] == 3436
   and h["ituri_cumulative_deaths_after"] == 3750, "Ituri harmonisation figures")
ck(h["national_total_after"] == 5372 and h["withdrawn_next_sitrep"],
   "harmonisation withdrawal")
ck(frame["harmonisation_record_in_metadata"]["insp_sitrep_cumulative_deaths"] == 5372,
   "metadata records the 5 372 SitRep value")
ck(frame["testing"]["cohort_week_samples_per_day"] == 439.2, "cohort samples per day")
ck(frame["testing"]["throughput_change_vs_prev_week"] < 0, "throughput should have fallen")
ck(frame["testing"]["positivity_change_pts"] > 0, "positivity should have risen")
ck(abs(frame["burial_queue"]["littles_law_days_swab_weighted"] - 0.556) < 1e-3, "burial queue Little's law")
ck(frame["prior_forecasts_mount"] == {k: False for k in frame["prior_forecasts_mount"]},
   "a prior_forecasts mount was found and should have been used")

# ---------------------------------------------------------------- 3. the CSV
lines = open(CSVP).read().strip().split("\n")
ck(lines[0] == HEADER, "CSV header does not match exactly")
ck(len(lines) == 19, f"CSV has {len(lines) - 1} data rows, expected 18")
recs = list(csv.DictReader(open(CSVP)))
ck(len(recs) == 18, "18 rows")
want = set()
for m in ("cases", "deaths"):
    want.add((m, "unreported_this_week", "0"))
    for k in range(1, 5):
        want.add((m, "late_report_fraction", f"+{k}"))
        want.add((m, "still_unreported_fraction", f"+{k}"))
got = [(r["metric"], r["quantity"], r["horizon"]) for r in recs]
ck(set(got) == want, "wrong set of (metric, quantity, horizon) keys")
ck(len(set(got)) == len(got), "duplicate rows")
# row ordering identical to the previous vintage
prev_csv = os.path.join(ROOT, "forecasts", "future_underreporting", "2026-10-27_full.csv")
prev = [(r["metric"], r["quantity"], r["horizon"]) for r in csv.DictReader(open(prev_csv))]
ck(got == prev, "row ordering differs from the 2026-10-27 vintage")

for r in recs:
    tag = f"{r['metric']}/{r['quantity']}/{r['horizon']}"
    ck(r["forecast_date"] == "2026-11-03", f"{tag}: forecast_date")
    ck(r["anchor_date"] == "2026-10-31", f"{tag}: anchor_date")
    ck(r["current_week_ending"] == "2026-11-01", f"{tag}: current_week_ending")
    ck(r["country"] == "DRC", f"{tag}: country")
    k = 0 if r["quantity"] == "unreported_this_week" else int(r["horizon"])
    ck(r["horizon"] == ("0" if r["quantity"] == "unreported_this_week" else f"+{k}"),
       f"{tag}: horizon code")
    ck(r["horizon_week_ending"] == (CWE + dt.timedelta(days=7 * k)).isoformat(),
       f"{tag}: horizon_week_ending")
    dfa = (dt.date.fromisoformat(r["horizon_week_ending"]) - dt.date.fromisoformat(anchor)).days
    if k > 0:
        ck(dfa == 1 + 7 * k, f"{tag}: days_from_anchor {dfa}")
    vals = []
    for c in QCOLS:
        s = r[c]
        ck(len(s.split(".")[-1]) == 3, f"{tag}/{c}: not 3 decimal places ({s})")
        v = float(s)
        ck(0.0 <= v <= 1.0, f"{tag}/{c}: {v} outside [0,1]")
        vals.append(v)
    for a, b in zip(vals, vals[1:]):
        ck(a <= b + 1e-12, f"{tag}: quantiles not ascending")

V = {(r["metric"], r["quantity"], r["horizon"]): {c: float(r[c]) for c in QCOLS} for r in recs}
for m in ("cases", "deaths"):
    u = V[(m, "unreported_this_week", "0")]
    for c in QCOLS:
        prev_v = None
        for k in range(1, 5):
            s = V[(m, "still_unreported_fraction", f"+{k}")][c]
            ck(s <= u[c] + 1e-9, f"{m}/{c}: still_+{k} ({s}) > unreported_this_week ({u[c]})")
            if prev_v is not None:
                ck(s <= prev_v + 1e-9, f"{m}/{c}: still_unreported not non-increasing at +{k}")
            prev_v = s
    # medians satisfy the identities approximately
    lm = sum(V[(m, "late_report_fraction", f"+{k}")]["median"] for k in range(1, 5))
    s4 = V[(m, "still_unreported_fraction", "+4")]["median"]
    resid = lm + s4 - u["median"]
    ck(abs(resid) < 0.04, f"{m}: median identity residual {resid:.4f} too large")
    print(f"median identity residual, {m}: {resid:+.4f} "
          f"(sum late +1..+4 = {lm:.3f}, still_+4 = {s4:.3f}, unreported = {u['median']:.3f})")
    for k in range(1, 5):
        imp = u["median"] - sum(V[(m, "late_report_fraction", f"+{j}")]["median"] for j in range(1, k + 1))
        ck(abs(imp - V[(m, "still_unreported_fraction", f"+{k}")]["median"]) < 0.04,
           f"{m}: still_+{k} median inconsistent with the cumulative late sum")

# ---------------------------------------------------------------- 4. model diagnostics
diag = json.load(open(os.path.join(CODE, f"{TAG}_diagnostics.json")))
ck(diag["frame_echo"]["anchor_date"] == "2026-10-31", "diagnostics anchor echo")
ck(diag["cuts_days_after_cohort_monday"] == {"0": 5, "1": 12, "2": 19, "3": 26, "4": 33}
   or diag["cuts_days_after_cohort_monday"] == {0: 5, 1: 12, 2: 19, 3: 26, 4: 33}, "cuts")
for m in ("cases", "deaths"):
    pk = diag["p_k_median"][m]
    for a, b in zip(pk, pk[1:]):
        ck(a <= b + 1e-9, f"{m}: p_k not non-decreasing")
    ck(abs((1 - pk[0]) - V[(m, "unreported_this_week", "0")]["median"]) < 0.002,
       f"{m}: diagnostics p_0 and CSV median disagree")
for k, v in diag["params"].items():
    ck("why" in v and len(v["why"]) > 20, f"parameter {k} has no justification string")
    ck("prev_vintage" in v, f"parameter {k} has no 2026-10-27 value")
ck(abs(diag["median_identity_residuals"]["cases"]) < 0.04, "case median residual")
ck(abs(diag["median_identity_residuals"]["deaths"]) < 0.04, "death median residual")
# calibration against the only direct onset->report measurement for this outbreak
eb = diag["ebengo_onset_to_report_calibration"]
ck(abs(eb["anchor_mean_days"] - 8.605) < 0.01, "Ebengo gamma mean")
ck(abs(eb["anchor_median_days"] - 8.074) < 0.01, "Ebengo gamma median")
ck(abs(eb["model_case_marginal_median_days"] - eb["anchor_median_days"]) < 1.0,
   "model case marginal median is more than a day from the Ebengo median")
# special-function check: the NumPy normal CDF against closed-form values
import importlib.util
spec = importlib.util.spec_from_file_location("model", os.path.join(CODE, f"{TAG}_model.py"))
MM = importlib.util.module_from_spec(spec)
spec.loader.exec_module(MM)
for x, ref in ((0.0, 0.5), (1.0, 0.8413447460685429), (-1.0, 0.15865525393145707),
               (1.959963984540054, 0.975), (-3.0, 0.0013498980316300946),
               (8.0, 0.9999999999999994)):
    ck(abs(float(MM.ncdf(x)) - ref) < 1e-12, f"ncdf({x}) wrong")
for a, x, ref in ((1.0, 1.0, 1 - math.exp(-1.0)), (2.0, 2.0, 1 - 3 * math.exp(-2.0)),
                  (5.335, 8.074 * 0.620, 0.5)):
    ck(abs(MM.gammainc_lower(a, x) - ref) < 2e-4, f"gammainc_lower({a},{x}) wrong")

# ---------------------------------------------------------------- 5. hand-check and sensitivity
hc = json.load(open(os.path.join(CODE, f"{TAG}_handcheck.json")))
ck(hc["max_abs_diff"] < 0.02, f"hand-check max |diff| {hc['max_abs_diff']:.4f}")
ck(hc["cut0"] == 5, "hand-check cut")
for m in ("cases", "deaths"):
    ck(len(hc["p_k"][m]) == 5, "hand-check p_k length")
sens = json.load(open(os.path.join(CODE, f"{TAG}_sensitivity.json")))
pub = sens["_prev_vintage_published_2026_10_27"]
for m in ("cases", "deaths"):
    ck(abs(sens["ALL_as_prev"][m]["unreported_this_week"] - pub[m]["unreported_this_week"]) < 0.005,
       f"architecture check fails for {m} headline")
    ck(abs(sens["ALL_as_prev"][m]["still_plus4"] - pub[m]["still_plus4"]) < 0.005,
       f"architecture check fails for {m} still_+4")
ck(abs(sens["base"]["cases"]["unreported_this_week"]
       - V[("cases", "unreported_this_week", "0")]["median"]) < 0.004, "base scenario vs CSV, cases")
ck(abs(sens["base"]["deaths"]["unreported_this_week"]
       - V[("deaths", "unreported_this_week", "0")]["median"]) < 0.004, "base scenario vs CSV, deaths")

# ---------------------------------------------------------------- 6. reasoning note exists
note = os.path.join(ROOT, "reasoning", "2026-11-03_future-underreporting-full.md")
ck(os.path.exists(note), "reasoning note missing")
if os.path.exists(note):
    txt = open(note).read()
    for needle in ("2026-10-31", "2026-11-01", "10 467", "5 103", "0.902", "0.620",
                   "harmonisation", "Ebengo", "unreported_this_week"):
        ck(needle in txt, f"reasoning note does not mention {needle!r}")

print()
print(f"{N} checks, {'PASSED (0 failures)' if not FAIL else 'FAILED'}")
for f in FAIL:
    print("  FAIL:", f)
raise SystemExit(1 if FAIL else 0)
