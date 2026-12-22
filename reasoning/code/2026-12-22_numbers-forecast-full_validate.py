#!/usr/bin/env python3 -I
"""Self-check of forecasts/numbers/2026-12-22_full.csv, re-derived from the raw
series rather than from the model's own objects."""
import csv, json, os, datetime, sys

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CSVP = os.path.join(ROOT, "forecasts/numbers/2026-12-22_full.csv")
SER  = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
OUT  = os.path.join(ROOT, "reasoning/code/2026-12-22_numbers-forecast-full_validate.json")
D = datetime.date

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
          "horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,"
          "hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = HEADER.split(",")[8:]
FORECAST_DATE = D(2026, 12, 22)

res, ok = {}, True
def chk(name, cond, detail=""):
    global ok
    res[name] = {"pass": bool(cond), "detail": detail}
    ok = ok and bool(cond)

# ---- the series: anchor re-derived
cases, deaths = {}, {}
for r in csv.DictReader(open(SER)):
    if r["national_cumulative_confirmed_cases"]:
        cases[D.fromisoformat(r["date"])] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        deaths[D.fromisoformat(r["date"])] = int(r["national_cumulative_confirmed_deaths"])
anchor = max(d for d in set(cases) | set(deaths) if d <= FORECAST_DATE)
anchor_vals = {"cases": cases[anchor], "deaths": deaths[anchor]}
chk("anchor re-derived from the series", anchor == D(2026, 12, 18),
    "%s cases=%d deaths=%d" % (anchor, anchor_vals["cases"], anchor_vals["deaths"]))

raw = open(CSVP).read().strip().split("\n")
chk("header matches the specification exactly", raw[0] == HEADER, raw[0])
rows = list(csv.DictReader(open(CSVP)))
chk("16 rows", len(rows) == 16, str(len(rows)))

sundays, d = [], FORECAST_DATE + datetime.timedelta(days=1)
while len(sundays) < 4:
    if d.weekday() == 6:
        sundays.append(d)
    d += datetime.timedelta(days=1)
chk("horizon dates are the first four Sundays after forecast_date",
    sundays == [D(2026, 12, 27), D(2027, 1, 3), D(2027, 1, 10), D(2027, 1, 17)],
    str(sundays))

combos = set()
problems = []
new_q, cum_q = {}, {}
for r in rows:
    combos.add((r["metric"], r["type"], r["horizon"]))
    if r["forecast_date"] != "2026-12-22": problems.append("forecast_date " + r["forecast_date"])
    if r["anchor_date"] != str(anchor): problems.append("anchor_date " + r["anchor_date"])
    if r["country"] != "DRC": problems.append("country " + r["country"])
    i = int(r["horizon"][1:]) - 1
    if r["horizon_date"] != str(sundays[i]): problems.append("horizon_date " + r["horizon_date"])
    if int(r["days_from_anchor"]) != (sundays[i] - anchor).days:
        problems.append("days_from_anchor " + r["days_from_anchor"])
    v = []
    for c in QCOLS:
        s = r[c]
        if not s.lstrip("-").isdigit(): problems.append("non-integer %s=%s" % (c, s))
        x = int(s)
        if x < 0: problems.append("negative %s=%d" % (c, x))
        v.append(x)
    if v != sorted(v): problems.append("not ascending: %s %s %s" % (r["metric"], r["type"], r["horizon"]))
    (new_q if r["type"] == "new" else cum_q)[(r["metric"], r["horizon"])] = v

chk("row key set is metric x type x horizon (16 distinct)", len(combos) == 16, str(len(combos)))
chk("field values, integrality, non-negativity and ascending order",
    not problems, "; ".join(sorted(set(problems))[:8]))
chk("days_from_anchor = 9, 16, 23, 30",
    sorted({int(r["days_from_anchor"]) for r in rows}) == [9, 16, 23, 30],
    str(sorted({int(r["days_from_anchor"]) for r in rows})))

bad = []
for m in ("cases", "deaths"):
    a = anchor_vals[m]
    for k in range(len(QCOLS)):
        if cum_q[(m, "+1")][k] != a + new_q[(m, "+1")][k]:
            bad.append("%s +1 %s" % (m, QCOLS[k]))
    for h in range(1, 5):
        for k in range(len(QCOLS)):
            if cum_q[(m, "+%d" % h)][k] < a:
                bad.append("%s +%d %s below anchor" % (m, h, QCOLS[k]))
            if h > 1 and cum_q[(m, "+%d" % h)][k] < cum_q[(m, "+%d" % (h - 1))][k]:
                bad.append("%s +%d %s decreasing" % (m, h, QCOLS[k]))
chk("+1 cumulative = anchor + +1 new at all 19 levels; cumulative >= anchor and "
    "non-decreasing across horizons", not bad, "; ".join(bad[:8]))

# medians vs the independent block arithmetic
summary = {"anchor_date": str(anchor), "anchor": anchor_vals,
           "medians": {("%s_%s" % (m, t)): [(new_q if t == "new" else cum_q)[(m, "+%d" % h)]
                                            [QCOLS.index("median")] for h in range(1, 5)]
                       for m in ("cases", "deaths") for t in ("new", "cumulative")}}
summary["implied_weekly_equivalent_cases"] = [
    round(summary["medians"]["cases_new"][0] * 7 / 9, 1)] + summary["medians"]["cases_new"][1:]
summary["implied_weekly_equivalent_deaths"] = [
    round(summary["medians"]["deaths_new"][0] * 7 / 9, 1)] + summary["medians"]["deaths_new"][1:]
summary["implied_cumulative_cfr"] = [
    round(summary["medians"]["deaths_cumulative"][h] /
          summary["medians"]["cases_cumulative"][h], 4) for h in range(4)]
summary["anchor_cumulative_cfr"] = round(anchor_vals["deaths"] / anchor_vals["cases"], 4)

json.dump({"all_pass": ok, "checks": res, "summary": summary}, open(OUT, "w"), indent=1)
for k, v in res.items():
    print(("PASS " if v["pass"] else "FAIL ") + k + ((" :: " + v["detail"]) if v["detail"] else ""))
print(json.dumps(summary, indent=1))
sys.exit(0 if ok else 1)
