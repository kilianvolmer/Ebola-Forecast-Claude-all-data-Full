#!/usr/bin/env python3
"""
Independent validator for forecasts/numbers/2026-09-01_full.csv.

Re-reads the written CSV and re-derives both anchors and the horizon dates
straight from the repository WITHOUT importing the fit or model scripts, then
checks every rule in the task's self-check list. Prints VALIDATION PASS/FAIL.
"""
import csv
import datetime as dt
import json
import os
import re

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSVP = os.path.join(ROOT, "forecasts/numbers/2026-09-01_full.csv")
FORECAST_DATE = dt.date(2026, 9, 1)
HDR = ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric",
       "type", "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"]

fail = []


def check(cond, msg):
    if not cond:
        fail.append(msg)


# ---------------------------------------------------------------- anchors ---
# DRC: the last INSP situation report quoted in spread_summary.json.
spread = json.load(open(os.path.join(ROOT, "data/spread-summaries/spread_summary.json")))
drc_txt = next(str(r["spread_description"]) for r in spread
               if str(r.get("location")) == "DRC" and str(r.get("country")) == "DRC")
m = re.findall(r"situation report N°(\d+) for the reporting day of (\d{1,2}) August 2026"
               r".{0,700}?cumulative reaches ([\d, ]+) confirmed cases and ([\d, ]+) confirmed deaths",
               drc_txt, re.S)
sitrep, day, cases, deaths = m[-1]
DRC_ANCHOR = dt.date(2026, 8, int(day)).isoformat()
DRC_C = int(re.sub(r"[ ,]", "", cases))
DRC_D = int(re.sub(r"[ ,]", "", deaths))
print("DRC anchor re-derived from INSP SitRep n°%s : %s  %d cases / %d deaths"
      % (sitrep, DRC_ANCHOR, DRC_C, DRC_D))

# corroboration: the INSP PDF fallback recorded in the processed-data metadata
meta = json.load(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")))
fb = meta["insp_fallback"]
check(fb["date"] == DRC_ANCHOR, "insp_fallback date != anchor date")
check(int(fb["values"]["national_cumulative_recovered_cases"]) == DRC_C,
      "insp_fallback grid value does not corroborate the anchor case total")
print("  corroborated by %s (report %s); the grid parser filed %d under "
      "'recovered_cases' and the day's %s new deaths under 'confirmed_cases'"
      % (fb["post_url"], fb["report_number"], DRC_C, fb["values"]["national_cumulative_confirmed_cases"]))
prev = re.search(r"situation report N°107 for the reporting day of 29 August 2026"
                 r".{0,700}?cumulative reaches ([\d, ]+) confirmed cases and ([\d, ]+) confirmed deaths",
                 drc_txt, re.S)
prev_d = int(re.sub(r"[ ,]", "", prev.group(2)))
check(DRC_D - prev_d == int(fb["values"]["national_cumulative_confirmed_cases"]),
      "anchor death total not consistent with the fallback's stray new-death figure")

# Uganda: the dashboard snapshot in the processed folder.
with open(os.path.join(ROOT, "data/processed/uganda/numerical_data_uganda_numerical_values.csv")) as fh:
    ug = list(csv.DictReader(fh))[-1]
UG_ANCHOR = ug["date"]
UG_C, UG_D = int(ug["cumulative_confirmed_cases"]), int(ug["cumulative_deaths"])
print("Uganda anchor re-derived from the MoH dashboard snapshot : %s  %d cases / %d deaths"
      % (UG_ANCHOR, UG_C, UG_D))

# ---------------------------------------------------------------- horizons --
d = FORECAST_DATE
while d.weekday() != 6:                      # Sunday week-endings
    d += dt.timedelta(days=1)
HORIZONS = [(d + dt.timedelta(days=7 * k)).isoformat() for k in range(4)]
print("horizons:", HORIZONS)

# ---------------------------------------------------------------- CSV -------
with open(CSVP) as fh:
    rdr = csv.reader(fh)
    hdr = next(rdr)
    rows = [dict(zip(hdr, r)) for r in rdr]
check(hdr == HDR, "header mismatch: %s" % hdr)
check(len(rows) == 32, "expected 32 rows, got %d" % len(rows))

anchors = {"DRC": (DRC_ANCHOR, DRC_C, DRC_D), "Uganda": (UG_ANCHOR, UG_C, UG_D)}
groups = {}
for r in rows:
    check(r["forecast_date"] == FORECAST_DATE.isoformat(), "bad forecast_date")
    c = r["country"]
    check(c in anchors, "unexpected country %s" % c)
    check(r["anchor_date"] == anchors[c][0], "bad anchor_date for %s" % c)
    k = int(r["horizon"][1:]) - 1
    check(r["horizon_date"] == HORIZONS[k], "bad horizon_date %s" % r["horizon_date"])
    check(int(r["days_from_anchor"]) ==
          (dt.date.fromisoformat(HORIZONS[k]) - dt.date.fromisoformat(anchors[c][0])).days,
          "bad days_from_anchor for %s %s" % (c, r["horizon"]))
    groups.setdefault((c, r["metric"], r["type"]), {})[k] = r

check(len(groups) == 8, "expected 8 country x metric x type groups")
for key, g in groups.items():
    check(sorted(g) == [0, 1, 2, 3], "missing horizons in %s" % (key,))
    pw50 = pw90 = -1
    for k in range(4):
        v = {f: int(g[k][f]) for f in ("median", "lo50", "hi50", "lo90", "hi90")}
        check(min(v.values()) >= 0, "negative value in %s %s" % (key, k))
        check(v["lo90"] <= v["lo50"] <= v["median"] <= v["hi50"] <= v["hi90"],
              "ordering violated in %s +%d: %s" % (key, k + 1, v))
        w50, w90 = v["hi50"] - v["lo50"], v["hi90"] - v["lo90"]
        check(w50 >= pw50 and w90 >= pw90, "intervals narrow with horizon in %s +%d" % (key, k + 1))
        pw50, pw90 = w50, w90

for country, (_, ac, ad) in anchors.items():
    for metric, base in (("cases", ac), ("deaths", ad)):
        new = groups[(country, metric, "new")]
        cum = groups[(country, metric, "cumulative")]
        run = base
        for k in range(4):
            run += int(new[k]["median"])
            check(int(cum[k]["median"]) == run,
                  "%s %s cumulative median != anchor + summed new (%s vs %s)"
                  % (country, metric, cum[k]["median"], run))
            for f in ("median", "lo50", "hi50", "lo90", "hi90"):
                check(int(cum[k][f]) >= base,
                      "%s %s cumulative %s below anchor at +%d" % (country, metric, f, k + 1))

# implied CFR must stay inside a data-supported band
print("\nimplied cumulative CFR on the median path:")
for country in ("DRC", "Uganda"):
    cc = groups[(country, "cases", "cumulative")]
    cd = groups[(country, "deaths", "cumulative")]
    for k in range(4):
        cfr = int(cd[k]["median"]) / int(cc[k]["median"])
        print("  %-7s +%d  %5s / %5s = %.1f%%"
              % (country, k + 1, cd[k]["median"], cc[k]["median"], 100 * cfr))
        if country == "DRC":
            check(0.44 <= cfr <= 0.56, "DRC implied CFR out of band at +%d: %.3f" % (k + 1, cfr))
        # marginal kappa
        km = int(groups[(country, "deaths", "new")][k]["median"]) / \
            max(1, int(groups[(country, "cases", "new")][k]["median"]))
        if country == "DRC":
            check(0.40 <= km <= 0.70, "DRC marginal deaths/case out of band at +%d: %.3f" % (k + 1, km))

print("\n%s" % ("VALIDATION PASS" if not fail else "VALIDATION FAIL"))
for f in fail:
    print("  -", f)
raise SystemExit(1 if fail else 0)
