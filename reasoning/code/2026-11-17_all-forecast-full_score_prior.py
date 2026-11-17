#!/usr/bin/env python3
"""
2026-11-17 combined forecast — Step 0: score the previous rounds against the series
as it now stands (DRC daily series to 2026-11-14).

Every published `type = new` row of the rounds under forecasts/all/numbers/ is compared
with the realised increment.

  * `+1` rows are an anchor -> horizon_date BRIDGING interval (days_from_anchor days).
  * `+k >= 2` rows are the 7 days ending horizon_date.

Windows that run past the last observation are scaled by the day-of-week-neutral elapsed
share and scored only when >= 80% of the window's exposure has elapsed.

Output: reasoning/code/2026-11-17_all-forecast-full_score_prior.json
"""
import csv, json, math, os, datetime as dt
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
FCDIR = os.path.join(ROOT, "forecasts", "all", "numbers")
OUT = os.path.join(ROOT, "reasoning", "code", "2026-11-17_all-forecast-full_score_prior.json")

QLEVELS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10",
           "median","hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]

# ----------------------------------------------------------------------------- data
def load_series():
    cases, deaths = {}, {}
    with open(SERIES) as f:
        for r in csv.DictReader(f):
            d = dt.date.fromisoformat(r["date"])
            if r["national_cumulative_confirmed_cases"]:
                cases[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"]:
                deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths

CASES, DEATHS = load_series()
LAST = max(CASES)

def cum_at(series, d):
    """Cumulative on date d; if d is not reported, linearly interpolate between the
    bracketing reported dates (never extrapolate past the last observation)."""
    if d in series:
        return float(series[d])
    before = [x for x in series if x < d]
    after = [x for x in series if x > d]
    if not before or not after:
        return None
    b, a = max(before), min(after)
    f = (d - b).days / (a - b).days
    return series[b] + f * (series[a] - series[b])

# day-of-week neutral exposure: every day counts 1 (no DOW weighting needed for an
# elapsed-share calculation that spans whole weeks or near-whole weeks)
def window_obs(series, start_excl, end_incl):
    """Realised increment over (start_excl, end_incl]; returns (obs, elapsed_share)."""
    n_days = (end_incl - start_excl).days
    eff_end = min(end_incl, LAST)
    if eff_end <= start_excl:
        return None, 0.0
    c0 = cum_at(series, start_excl)
    c1 = cum_at(series, eff_end)
    if c0 is None or c1 is None:
        return None, 0.0
    elapsed = (eff_end - start_excl).days / n_days
    return (c1 - c0), elapsed

def percentile_of(obs, qs):
    """Interpolated percentile of obs within the published quantile ladder."""
    xs = [qs[k] for k in QLEVELS]
    if obs <= xs[0]:
        return 5.0 * obs / max(xs[0], 1e-9) if obs < xs[0] else 5.0
    if obs >= xs[-1]:
        return 95.0
    for i in range(len(xs) - 1):
        if xs[i] <= obs <= xs[i + 1]:
            if xs[i + 1] == xs[i]:
                return QP[i]
            f = (obs - xs[i]) / (xs[i + 1] - xs[i])
            return QP[i] + f * (QP[i + 1] - QP[i])
    return 50.0

# ----------------------------------------------------------------------------- score
rounds = sorted(x for x in os.listdir(FCDIR) if x.endswith("_full.csv") or x.endswith("_v2.csv"))
recs = []
for fn in rounds:
    fd = fn.split("_")[0]
    if fd >= "2026-11-17":
        continue
    with open(os.path.join(FCDIR, fn)) as f:
        for r in csv.DictReader(f):
            if r["type"] != "new":
                continue
            anchor = dt.date.fromisoformat(r["anchor_date"])
            hd = dt.date.fromisoformat(r["horizon_date"])
            h = r["horizon"]
            metric = r["metric"]
            series = CASES if metric == "cases" else DEATHS
            start = anchor if h == "+1" else hd - dt.timedelta(days=7)
            obs, elapsed = window_obs(series, start, hd)
            if obs is None or elapsed < 0.80:
                continue
            if not all(k in r and r[k] != "" for k in QLEVELS):
                continue              # pre-2026-09-29 rounds published 5 quantiles only
            qs = {k: float(r[k]) for k in QLEVELS}
            scaled = obs / elapsed
            recs.append(dict(
                round=fd, file=fn, metric=metric, horizon=h, anchor=str(anchor),
                horizon_date=str(hd), n_days=(hd - start).days, elapsed=round(elapsed, 4),
                obs_raw=round(obs, 1), obs_scaled=round(scaled, 1),
                median=qs["median"], lo90=qs["lo90"], hi90=qs["hi90"],
                ratio=round(scaled / qs["median"], 4),
                pct=round(percentile_of(scaled, qs), 1),
                in90=bool(qs["lo90"] <= scaled <= qs["hi90"]),
            ))

def summarize(sel, label):
    if not sel:
        return None
    pcts = [x["pct"] for x in sel]
    ratios = sorted(x["ratio"] for x in sel)
    cov = sum(1 for x in sel if x["in90"]) / len(sel)
    med = ratios[len(ratios)//2] if len(ratios) % 2 else 0.5*(ratios[len(ratios)//2-1]+ratios[len(ratios)//2])
    return dict(label=label, n=len(sel), mean_pct=round(sum(pcts)/len(pcts), 1),
                median_pct=round(sorted(pcts)[len(pcts)//2], 1),
                cov90=round(cov, 3), median_ratio=round(med, 4))

summary = {"all": summarize(recs, "all")}
for m in ("cases", "deaths"):
    summary[m] = summarize([x for x in recs if x["metric"] == m], m)
for h in ("+1", "+2", "+3", "+4"):
    summary[h] = summarize([x for x in recs if x["horizon"] == h], h)
for rd in sorted(set(x["round"] for x in recs)):
    summary["round_" + rd] = summarize([x for x in recs if x["round"] == rd], rd)

# ------------------------------------------------- recalibration regression
# log(obs/median) ~ a_round + b * weeks_from_anchor_to_window_centre, per metric.
def within_round_slope(sel):
    """Slope with round fixed effects (de-meaned within round)."""
    by = defaultdict(list)
    for x in sel:
        anchor = dt.date.fromisoformat(x["anchor"])
        hd = dt.date.fromisoformat(x["horizon_date"])
        start = hd - dt.timedelta(days=x["n_days"])
        centre = start + dt.timedelta(days=x["n_days"] / 2.0)
        wk = (centre - anchor).days / 7.0
        by[x["round"]].append((wk, math.log(x["ratio"])))
    num = den = 0.0
    used = 0
    for rd, pts in by.items():
        if len(pts) < 2:
            continue
        mx = sum(p[0] for p in pts)/len(pts); my = sum(p[1] for p in pts)/len(pts)
        for wk, y in pts:
            num += (wk-mx)*(y-my); den += (wk-mx)**2
        used += len(pts)
    return (num/den if den > 0 else 0.0), used

def pooled_fit(sel):
    pts = []
    for x in sel:
        anchor = dt.date.fromisoformat(x["anchor"])
        hd = dt.date.fromisoformat(x["horizon_date"])
        start = hd - dt.timedelta(days=x["n_days"])
        centre = start + dt.timedelta(days=x["n_days"] / 2.0)
        pts.append(((centre - anchor).days/7.0, math.log(x["ratio"])))
    n = len(pts)
    mx = sum(p[0] for p in pts)/n; my = sum(p[1] for p in pts)/n
    sxy = sum((p[0]-mx)*(p[1]-my) for p in pts); sxx = sum((p[0]-mx)**2 for p in pts)
    b = sxy/sxx if sxx > 0 else 0.0
    a = my - b*mx
    return a, b, n

calib = {}
for m in ("cases", "deaths"):
    sel = [x for x in recs if x["metric"] == m]
    a, b, n = pooled_fit(sel)
    wb, used = within_round_slope(sel)
    # round intercepts (mean log ratio per round, after removing the within-round slope)
    inter = {}
    for rd in sorted(set(x["round"] for x in sel)):
        pts = []
        for x in sel:
            if x["round"] != rd:
                continue
            anchor = dt.date.fromisoformat(x["anchor"]); hd = dt.date.fromisoformat(x["horizon_date"])
            start = hd - dt.timedelta(days=x["n_days"])
            centre = start + dt.timedelta(days=x["n_days"]/2.0)
            pts.append(math.log(x["ratio"]) - wb*((centre-anchor).days/7.0))
        inter[rd] = round(sum(pts)/len(pts), 4)
    # blocks: rounds before 2026-10-27 carried no (or an upward) growth recalibration;
    # 2026-10-27 onward carried a downward-corrected one.
    pre = [x for x in sel if x["round"] < "2026-10-27"]
    post = [x for x in sel if x["round"] >= "2026-10-27"]
    pre_b, pre_n = within_round_slope(pre)
    post_b, post_n = within_round_slope(post)
    calib[m] = dict(pooled_a=round(a, 4), pooled_b=round(b, 4), within_b=round(wb, 4), n=n,
                    round_intercepts=inter,
                    pre_block=dict(b=round(pre_b, 4), n=pre_n, n_windows=len(pre)),
                    post_block=dict(b=round(post_b, 4), n=post_n, n_windows=len(post)))

out = dict(generated=str(dt.date.today()), series_last=str(LAST),
           n_scored=len(recs), summary=summary, calibration=calib, records=recs)
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)

print("scored", len(recs), "horizons; last obs", LAST)
for k in ("all", "cases", "deaths", "+1", "+2", "+3", "+4"):
    print(" ", summary[k])
print()
for rd in sorted(set(x["round"] for x in recs)):
    print(" ", summary["round_" + rd])
print()
for m in calib:
    print(m, json.dumps(calib[m]))
print()
print("recent rounds detail:")
for x in recs:
    if x["round"] >= "2026-10-27":
        print("  ", x["round"], x["horizon"], x["metric"], "n_days", x["n_days"],
              "elapsed", x["elapsed"], "obs_scaled", x["obs_scaled"],
              "median", x["median"], "ratio", x["ratio"], "pct", x["pct"])
