"""Score every previous round's `new` rows for the 2026-12-29 combined BDBV forecast.

The reference is the in-repo DRC series extended by the two post-anchor DAILY observations
of 2026-12-26 and 2026-12-27 recorded in the pipeline metadata (see _frame.py), so the
cumulative series used for scoring runs to 2026-12-27 (14 107 cases / 7 126 deaths).

`+1` rows are the anchor->horizon bridging interval; `+k >= 2` the 7 days ending horizon_date.
Partial windows are scaled by their elapsed day-of-week exposure share and scored only at
>= 0.80 elapsed.

Writes _score_prior.json.  Run with /usr/local/bin/python3.13
"""
import csv, json, math, datetime as dt, glob
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
FRAME = json.load(open(ROOT / "reasoning/code/2026-12-29_all-forecast-full_frame.json"))
OUT = ROOT / "reasoning/code/2026-12-29_all-forecast-full_score_prior.json"

# ------------------------------------------------- the reference series (extended)
rows = list(csv.DictReader(open(ROOT / "data/processed/DRC_numerical_data_daily.csv")))
cases, deaths = {}, {}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        cases[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        deaths[d] = int(r["national_cumulative_confirmed_deaths"])
run_c, run_d = cases[max(cases)], deaths[max(deaths)]
for p in FRAME["post_anchor_obs"]:
    d = dt.date.fromisoformat(p["date"])
    run_c += p["new_cases"]; run_d += p["new_deaths"]
    cases[d], deaths[d] = run_c, run_d
LAST = max(cases)

dowc = FRAME["dow_factors_cases"]
dowd = FRAME["dow_factors_deaths"]

def exposure(d0, d1, dow):
    e, x = 0.0, d0 + dt.timedelta(days=1)
    while x <= d1:
        e += dow[x.weekday()]
        x += dt.timedelta(days=1)
    return e

def observed(series, d0, d1):
    """Observed increment over (d0, d1], using the nearest available bounds."""
    def val(d):
        ks = [k for k in series if k <= d]
        return series[max(ks)] if ks else None
    if d0 >= LAST:
        return None
    a, b = val(d0), val(min(d1, LAST))
    if a is None or b is None:
        return None
    return b - a

QCOLS = ["lo90", "lo80", "lo70", "lo60", "lo50", "lo40", "lo30", "lo20", "lo10", "median",
         "hi10", "hi20", "hi30", "hi40", "hi50", "hi60", "hi70", "hi80", "hi90"]
QLEV = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]

def percentile_of(obs, qs):
    """Interpolated percentile position of obs in the published quantile ladder."""
    if obs <= qs[0]:
        return 5.0 * obs / max(qs[0], 1e-9) if qs[0] > 0 else 0.0
    if obs >= qs[-1]:
        return 95.0 + 5.0 * min(1.0, (obs - qs[-1]) / max(qs[-1], 1e-9))
    for i in range(len(qs) - 1):
        if qs[i] <= obs <= qs[i + 1]:
            if qs[i + 1] == qs[i]:
                return (QLEV[i] + QLEV[i + 1]) / 2
            f = (obs - qs[i]) / (qs[i + 1] - qs[i])
            return QLEV[i] + f * (QLEV[i + 1] - QLEV[i])
    return 50.0

records = []
for path in sorted(glob.glob(str(ROOT / "forecasts/all/numbers/*_full.csv"))):
    fname = Path(path).name
    rdr = csv.DictReader(open(path))
    if not set(QCOLS).issubset(set(rdr.fieldnames or [])):
        continue                      # rounds before 2026-09-29 carry only 5 quantile columns
    for r in rdr:
        if r["type"] != "new":
            continue
        fd = dt.date.fromisoformat(r["forecast_date"])
        ad = dt.date.fromisoformat(r["anchor_date"])
        hd = dt.date.fromisoformat(r["horizon_date"])
        k = int(r["horizon"])
        d0 = ad if k == 1 else hd - dt.timedelta(days=7)
        dow = dowc if r["metric"] == "cases" else dowd
        full_exp = exposure(d0, hd, dow)
        elapsed_exp = exposure(d0, min(hd, LAST), dow) if LAST > d0 else 0.0
        share = elapsed_exp / full_exp if full_exp else 0.0
        if share < 0.80:
            continue
        obs = observed(cases if r["metric"] == "cases" else deaths, d0, hd)
        if obs is None:
            continue
        obs_scaled = obs / share
        qs = [float(r[c]) for c in QCOLS]
        records.append({
            "file": fname, "forecast_date": r["forecast_date"], "metric": r["metric"],
            "horizon": r["horizon"], "window": f"{d0}->{hd}", "elapsed_share": round(share, 3),
            "observed_raw": obs, "observed_scaled": round(obs_scaled, 1),
            "median": qs[9], "ratio": round(obs_scaled / qs[9], 4),
            "pct": round(percentile_of(obs_scaled, qs), 1),
            "in90": qs[0] <= obs_scaled <= qs[-1],
            "in50": qs[4] <= obs_scaled <= qs[14],
        })

def summarise(rs):
    if not rs:
        return None
    n = len(rs)
    return {"n": n,
            "mean_pct": round(sum(r["pct"] for r in rs) / n, 1),
            "median_pct": round(sorted(r["pct"] for r in rs)[n // 2], 1),
            "cov90": round(sum(r["in90"] for r in rs) / n, 3),
            "cov50": round(sum(r["in50"] for r in rs) / n, 3),
            "median_ratio": round(sorted(r["ratio"] for r in rs)[n // 2], 3),
            "mean_log_ratio": round(sum(math.log(r["ratio"]) for r in rs) / n, 4)}

summary = {"all": summarise(records)}
for m in ("cases", "deaths"):
    summary[m] = summarise([r for r in records if r["metric"] == m])
for h in ("+1", "+2", "+3", "+4"):
    summary[h] = summarise([r for r in records if r["horizon"] == h])
by_round = {}
for r in records:
    by_round.setdefault(r["forecast_date"], []).append(r)
summary["by_round"] = {k: summarise(v) for k, v in sorted(by_round.items())}

# ---------------- calibration regression: log(obs/median) on weeks from anchor to window centre
def regress(rs):
    """Slope of log-ratio on horizon distance, with round fixed effects."""
    rounds = sorted({r["forecast_date"] for r in rs})
    idx = {f: i for i, f in enumerate(rounds)}
    xs, ys, grp = [], [], []
    for r in rs:
        d0, hd = r["window"].split("->")
        d0, hd = dt.date.fromisoformat(d0), dt.date.fromisoformat(hd)
        centre = d0 + (hd - d0) / 2
        ad = dt.date.fromisoformat(r["window"].split("->")[0])
        wk = (centre - dt.date.fromisoformat(r["forecast_date"])).days / 7.0
        xs.append(wk); ys.append(math.log(r["ratio"])); grp.append(idx[r["forecast_date"]])
    # demean within round
    for g in range(len(rounds)):
        ix = [i for i, q in enumerate(grp) if q == g]
        mx = sum(xs[i] for i in ix) / len(ix)
        my = sum(ys[i] for i in ix) / len(ix)
        for i in ix:
            xs[i] -= mx; ys[i] -= my
    den = sum(x * x for x in xs)
    b = sum(x * y for x, y in zip(xs, ys)) / den if den > 1e-9 else 0.0
    # round intercepts = within-round mean log ratio
    inter = {}
    for g, f in enumerate(rounds):
        ix = [i for i, q in enumerate(grp) if q == g]
        inter[f] = round(sum(math.log(rs[i]["ratio"]) for i in ix) / len(ix), 4)
    return {"slope_per_week": round(b, 5), "n": len(xs), "round_intercepts": inter}

POST_BLOCK = "2026-10-27"
calib = {}
for m in ("cases", "deaths"):
    rs = [r for r in records if r["metric"] == m]
    calib[m] = {"pooled": regress(rs),
                "post_block": regress([r for r in rs if r["forecast_date"] >= POST_BLOCK])}

out = {"last_observed_date": LAST.isoformat(), "last_cases": cases[LAST],
       "last_deaths": deaths[LAST], "n_records": len(records),
       "summary": summary, "calibration": calib, "records": records}
OUT.write_text(json.dumps(out, indent=1))

print("reference series extended to", LAST, cases[LAST], "/", deaths[LAST])
print("scored", len(records), "windows")
for k in ("all", "cases", "deaths", "+1", "+2", "+3", "+4"):
    print("  %-7s %s" % (k, summary[k]))
print("\nby round:")
for k, v in summary["by_round"].items():
    print("   %s n=%2d mean_pct %5.1f cov90 %.2f cov50 %.2f median_ratio %.3f"
          % (k, v["n"], v["mean_pct"], v["cov90"], v["cov50"], v["median_ratio"]))
print("\ncalibration slope per week (log obs/median):")
for m in ("cases", "deaths"):
    print("  %-6s pooled %+0.5f (n=%d)   post-block %+0.5f (n=%d)"
          % (m, calib[m]["pooled"]["slope_per_week"], calib[m]["pooled"]["n"],
             calib[m]["post_block"]["slope_per_week"], calib[m]["post_block"]["n"]))
print("\nmost recent rounds, window by window:")
for r in records:
    if r["forecast_date"] >= "2026-12-08":
        print("   %s %-6s %s %s elapsed %.2f obs %7.1f med %7.1f ratio %.3f pct %5.1f"
              % (r["forecast_date"], r["metric"], r["horizon"], r["window"],
                 r["elapsed_share"], r["observed_scaled"], r["median"], r["ratio"], r["pct"]))
