#!/usr/bin/env python3
"""
2026-11-10 combined forecast -- independent benchmarks for the +4 week
(2026-11-30 .. 2026-12-06), so the Numbers median can be read against simple
alternatives rather than only against itself.

All counts come from data/processed/DRC_numerical_data_daily.csv.
The phylodynamic R benchmark is an EXTERNAL method input, cited in the write-up:
Virological.org, INRB Kinshasa / Africa CDC / Gates Foundation and partners,
"Reproduction number of the 2026 Bundibugyo virus disease outbreak over time",
update posted 25 October 2026 on 838 genomes collected 2 May - 5 October 2026;
established-response period R = 0.86 (95% HPD 0.73-0.99), generation time
gamma with mean 15.3 d and SD 9.3 d.

Writes reasoning/code/2026-11-10_all-forecast-full_benchmarks.json
"""
import csv, json, math, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SER  = f"{ROOT}/data/processed/DRC_numerical_data_daily.csv"
NUM  = f"{ROOT}/forecasts/all/numbers/2026-11-10_full.csv"
FIT  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_fit.json"
OUT  = f"{ROOT}/reasoning/code/2026-11-10_all-forecast-full_benchmarks.json"

R_PHYLO, R_PHYLO_LO, R_PHYLO_HI = 0.86, 0.73, 0.99
GEN_TIME_DAYS = 15.3
# weeks from the centre of the anchor week to the centre of the +4 week
CENTRE_WEEKS_PLUS4 = 4.143

fit = json.load(open(FIT))
wk_c = [v for _, v in fit["weekly_cases"]]
wk_d = [v for _, v in fit["weekly_deaths"]]

num = {(r["metric"], r["type"], r["horizon"]): r
       for r in csv.DictReader(open(NUM))}

def slope(y, n):
    ys = [math.log(v) for v in y[-n:]]
    xs = list(range(n)); mx = sum(xs) / n; my = sum(ys) / n
    return (sum((a - mx) * (b - my) for a, b in zip(xs, ys))
            / sum((a - mx) ** 2 for a in xs))

res = {"centre_weeks_plus4": CENTRE_WEEKS_PLUS4}
for name, wk in (("cases", wk_c), ("deaths", wk_d)):
    last = wk[-1]
    b = {
        "last week persists": last,
        "mean of the last three weeks": sum(wk[-3:]) / 3.0,
        "3-week trend extrapolated": last * math.exp(slope(wk, 3) * CENTRE_WEEKS_PLUS4),
        "4-week trend extrapolated": last * math.exp(slope(wk, 4) * CENTRE_WEEKS_PLUS4),
        "8-week trend extrapolated": last * math.exp(slope(wk, 8) * CENTRE_WEEKS_PLUS4),
    }
    for tag, R in (("phylodynamic R 0.86", R_PHYLO),
                   ("phylodynamic R 0.73 (HPD low)", R_PHYLO_LO),
                   ("phylodynamic R 0.99 (HPD high)", R_PHYLO_HI)):
        r_day = math.log(R) / GEN_TIME_DAYS
        b[tag] = last * math.exp(r_day * 7.0 * CENTRE_WEEKS_PLUS4)
    b["THIS FORECAST (+4 median)"] = int(num[(name, "new", "+4")]["median"])
    b["THIS FORECAST (+4 90% band)"] = [int(num[(name, "new", "+4")]["lo90"]),
                                        int(num[(name, "new", "+4")]["hi90"])]
    res[name] = {k: (v if isinstance(v, list) else round(float(v), 1)) for k, v in b.items()}

json.dump(res, open(OUT, "w"), indent=1)
print("weekly cases ", wk_c)
print("weekly deaths", wk_d)
for name in ("cases", "deaths"):
    print(f"\n--- benchmark for the week to 2026-12-06, {name} ---")
    for k, v in res[name].items():
        print(f"  {k:<34} {v}")
print("\nwrote", OUT)
