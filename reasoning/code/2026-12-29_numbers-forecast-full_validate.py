#!/usr/bin/env python3 -I
"""
Self-check of forecasts/numbers/2026-12-29_full.csv, re-derived from the raw
series (and the in-repo recovery of the 26/27 December reporting days) rather
than from the model's own objects.

Writes reasoning/code/2026-12-29_numbers-forecast-full_validate.json
"""
import csv, json, math, os, re, datetime

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
META   = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")
SPREAD = os.path.join(ROOT, "data/spread-summaries/spread_summary.json")
CSVP   = os.path.join(ROOT, "forecasts/numbers/2026-12-29_full.csv")
OUT    = os.path.join(ROOT, "reasoning/code/2026-12-29_numbers-forecast-full_validate.json")
D = datetime.date
FORECAST_DATE = D(2026, 12, 29)

HEADER = ("forecast_date,anchor_date,days_from_anchor,country,metric,type,horizon,"
          "horizon_date,lo90,lo80,lo70,lo60,lo50,lo40,lo30,lo20,lo10,median,hi10,"
          "hi20,hi30,hi40,hi50,hi60,hi70,hi80,hi90")
QCOLS = HEADER.split(",")[8:]

checks = {}


def add(name, ok, detail=None):
    checks[name] = {"pass": bool(ok), "detail": detail}


# ---- anchor, re-derived from the raw CSV
cases, deaths = {}, {}
for r in csv.DictReader(open(SERIES)):
    d = D.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
anchor = max(d for d in set(cases) | set(deaths) if d <= FORECAST_DATE)
add("anchor_date = 2026-12-25", anchor == D(2026, 12, 25), str(anchor))
add("anchor cases = 14001", cases[anchor] == 14001, cases[anchor])
add("anchor deaths = 7066", deaths[anchor] == 7066, deaths[anchor])

# ---- horizons
hz = []
d = FORECAST_DATE + datetime.timedelta(days=1)
while len(hz) < 4:
    if d.weekday() == 6:
        hz.append(d); d += datetime.timedelta(days=7)
    else:
        d += datetime.timedelta(days=1)
add("horizons = first four Sundays after 2026-12-29",
    [str(x) for x in hz] == ["2027-01-03", "2027-01-10", "2027-01-17", "2027-01-24"],
    [str(x) for x in hz])
dfa = [(x - anchor).days for x in hz]
add("days_from_anchor = 9,16,23,30", dfa == [9, 16, 23, 30], dfa)

# ---- the two recovered reporting days, re-parsed independently
txt = [x for e in json.load(open(SPREAD)) if e.get("location") == "DRC"
       for k, x in e.items() if isinstance(x, str) and "situation report" in x][0]
m26 = re.search(r"reporting day of 26 December 2026.{0,400}?Cumulatively the country "
                r"has recorded ([\d,]+) confirmed cases and ([\d,]+) confirmed deaths",
                txt, re.S)
m27 = re.search(r"reporting day of 27 December 2026.{0,400}?Cumulatively the country "
                r"has recorded ([\d,]+) confirmed cases and ([\d,]+) confirmed deaths",
                txt, re.S)
c26, d26 = [int(x.replace(",", "")) for x in m26.groups()]
c27, d27 = [int(x.replace(",", "")) for x in m27.groups()]
meta = json.load(open(META))["insp_fallback"]
add("26 Dec cumulative recovered = 14082 / 7114", (c26, d26) == (14082, 7114), (c26, d26))
add("27 Dec cumulative recovered = 14141 / 7139", (c27, d27) == (14141, 7139), (c27, d27))
add("metadata grid for 27 Dec = 59 / 26 (the day's NEW values)",
    (meta["date"], meta["values"]["national_cumulative_confirmed_cases"],
     meta["values"]["national_cumulative_confirmed_deaths"]) == ("2026-12-27", "59", "26"),
    meta["values"])
add("observed 2-day contribution to +1 = 140 cases / 73 deaths",
    (c27 - cases[anchor], d27 - deaths[anchor]) == (140, 73),
    (c27 - cases[anchor], d27 - deaths[anchor]))

# ---- the CSV
raw = open(CSVP).read().strip().splitlines()
add("header matches the specification exactly", raw[0] == HEADER, raw[0])
rows = list(csv.DictReader(open(CSVP)))
add("16 rows", len(rows) == 16, len(rows))
keys = {(r["metric"], r["type"], r["horizon"]) for r in rows}
add("16 distinct metric x type x horizon keys", len(keys) == 16, len(keys))
add("country = DRC on every row", all(r["country"] == "DRC" for r in rows))
add("forecast_date = 2026-12-29 on every row",
    all(r["forecast_date"] == "2026-12-29" for r in rows))
add("anchor_date = 2026-12-25 on every row",
    all(r["anchor_date"] == "2026-12-25" for r in rows))
add("horizon_date / days_from_anchor consistent on every row",
    all(r["horizon_date"] == str(hz[int(r["horizon"][1:]) - 1]) and
        int(r["days_from_anchor"]) == dfa[int(r["horizon"][1:]) - 1] for r in rows))

ok_int = ok_asc = True
for r in rows:
    vals = []
    for c in QCOLS:
        v = r[c]
        if not re.fullmatch(r"\d+", v):
            ok_int = False
        vals.append(int(v))
    if any(vals[i] > vals[i + 1] for i in range(len(vals) - 1)):
        ok_asc = False
add("all 19 quantiles are non-negative integers", ok_int)
add("quantiles ascending lo90 <= ... <= median <= ... <= hi90 on all rows", ok_asc)

idx = {(r["metric"], r["type"], r["horizon"]): r for r in rows}
anch = {"cases": cases[anchor], "deaths": deaths[anchor]}
ok_id = True
for mname in ("cases", "deaths"):
    for c in QCOLS:
        if int(idx[(mname, "cumulative", "+1")][c]) != anch[mname] + int(idx[(mname, "new", "+1")][c]):
            ok_id = False
add("+1 cumulative = anchor + +1 new at all 19 levels, both metrics", ok_id)

ok_mono = True
for mname in ("cases", "deaths"):
    for c in QCOLS:
        seq = [int(idx[(mname, "cumulative", "+%d" % h)][c]) for h in range(1, 5)]
        if any(seq[i] > seq[i + 1] for i in range(3)) or seq[0] < anch[mname]:
            ok_mono = False
add("cumulative >= anchor and non-decreasing across horizons at every quantile", ok_mono)

# ---- the +1 block really is the 9-day bridging interval
add("+1 new covers 26 Dec - 3 Jan (9 days); +2..+4 cover 7 days each",
    dfa[0] == 9 and all(dfa[i] - dfa[i - 1] == 7 for i in (1, 2, 3)))

# ---- implied CFR path is plausible
cfr = [int(idx[("deaths", "cumulative", "+%d" % h)]["median"]) /
       int(idx[("cases", "cumulative", "+%d" % h)]["median"]) for h in range(1, 5)]
add("implied cumulative CFR stays in 0.45-0.55",
    all(0.45 <= x <= 0.55 for x in cfr), [round(x, 4) for x in cfr])

json.dump({"checks": checks,
           "anchor": {"date": str(anchor), "cases": cases[anchor],
                      "deaths": deaths[anchor]},
           "implied_cumulative_cfr": cfr,
           "all_pass": all(v["pass"] for v in checks.values())},
          open(OUT, "w"), indent=1)
print("wrote", OUT)
for k, v in checks.items():
    print(("PASS " if v["pass"] else "FAIL ") + k, "" if v["detail"] is None else v["detail"])
print("ALL PASS:", all(v["pass"] for v in checks.values()))
