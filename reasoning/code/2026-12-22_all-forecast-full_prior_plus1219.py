"""Re-score the three most recent rounds' open windows with the 2026-12-19 day included.

The 2026-12-19 increment (71 confirmed cases, 43 confirmed deaths) is an in-repo datum from
data/processed/DRC_numerical_data_daily_metadata.json; the combined CSV leaves the two
cumulative cells blank because the fallback parser read the sitrep's "new of the day" cell.
Day-of-week exposure comes from the frame.
"""
import csv, json, datetime as dt, os
ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
CODE = os.path.join(ROOT, "reasoning", "code")
FR = json.load(open(os.path.join(CODE, "2026-12-22_all-forecast-full_frame.json")))
DOW = {"cases": FR["dow_factors_cases"], "deaths": FR["dow_factors_deaths"]}
PA = FR["post_anchor_obs"]

rows = list(csv.DictReader(open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv"))))
S = {"cases": {}, "deaths": {}}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        S["cases"][d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        S["deaths"][d] = int(r["national_cumulative_confirmed_deaths"])
D19 = dt.date.fromisoformat(PA["date"])
S["cases"][D19] = S["cases"][dt.date(2026, 12, 18)] + PA["new_cases"]
S["deaths"][D19] = S["deaths"][dt.date(2026, 12, 18)] + PA["new_deaths"]
LAST = D19

def exposure(d0, d1, dow):
    e, x = 0.0, d0 + dt.timedelta(days=1)
    while x <= d1:
        e += dow[x.weekday()]; x += dt.timedelta(days=1)
    return e

QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

def pct_of(obs, q):
    if obs <= q[0]:
        return 5.0 * obs / q[0]
    if obs >= q[-1]:
        return 95.0
    for i in range(len(q) - 1):
        if q[i] <= obs <= q[i + 1]:
            if q[i + 1] == q[i]:
                return QP[i]
            return QP[i] + (QP[i + 1] - QP[i]) * (obs - q[i]) / (q[i + 1] - q[i])
    return 50.0

out = []
for rnd in ("2026-12-01", "2026-12-08", "2026-12-15"):
    p = os.path.join(ROOT, "forecasts/all/numbers", rnd + "_full.csv")
    for r in csv.DictReader(open(p)):
        if r["type"] != "new":
            continue
        a = dt.date.fromisoformat(r["anchor_date"])
        h = dt.date.fromisoformat(r["horizon_date"])
        k = int(r["horizon"])
        w0 = a if k == 1 else h - dt.timedelta(days=7)
        if w0 >= LAST or h <= LAST:
            continue                      # fully elapsed windows are already in _score_prior
        m = r["metric"]
        dow = DOW[m]
        share = exposure(w0, LAST, dow) / exposure(w0, h, dow)
        obs = (S[m][LAST] - S[m][w0]) / share
        q = [float(r[c]) for c in QL]
        out.append({"round": rnd, "metric": m, "horizon": k,
                    "window": [w0.isoformat(), h.isoformat()],
                    "elapsed_share": round(share, 3), "observed_scaled": round(obs, 1),
                    "median": q[9], "ratio": round(obs / q[9], 3),
                    "pct": round(pct_of(obs, q), 1), "in90": q[0] <= obs <= q[-1]})

json.dump(out, open(os.path.join(CODE, "2026-12-22_all-forecast-full_prior_plus1219.json"), "w"), indent=1)
for o in out:
    print("%s %-6s +%d %s elapsed %.3f  obs %7.1f  med %6.0f  ratio %.3f  pct %4.1f"
          % (o["round"], o["metric"], o["horizon"], o["window"], o["elapsed_share"],
             o["observed_scaled"], o["median"], o["ratio"], o["pct"]))
