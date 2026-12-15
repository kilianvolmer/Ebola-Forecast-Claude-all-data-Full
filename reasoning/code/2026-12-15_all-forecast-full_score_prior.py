"""Score every previous round's `new` rows against the series as it now stands.

Windows are scaled to the elapsed share using day-of-week exposure, and scored
only when >= 0.80 of the window has elapsed (a 0.75-elapsed window is reported
separately as provisional).
"""
import csv, json, math, datetime as dt, glob
from pathlib import Path

ROOT = Path("/home/user/Ebola-Forecast-Claude-all-data-Full")
frame = json.loads((ROOT / "reasoning/code/2026-12-15_all-forecast-full_frame.json").read_text())
ANCHOR = dt.date.fromisoformat(frame["anchor_date"])
DOW = {"cases": frame["dow_factors_cases"], "deaths": frame["dow_factors_deaths"]}

rows = list(csv.DictReader(open(ROOT / "data/processed/DRC_numerical_data_daily.csv")))
S = {"cases": {}, "deaths": {}}
for r in rows:
    d = dt.date.fromisoformat(r["date"])
    if r["national_cumulative_confirmed_cases"]:
        S["cases"][d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        S["deaths"][d] = int(r["national_cumulative_confirmed_deaths"])

def interp(series, d):
    if d in series:
        return float(series[d])
    ks = sorted(series)
    if d < ks[0] or d > ks[-1]:
        return None
    lo = max(k for k in ks if k < d); hi = min(k for k in ks if k > d)
    return series[lo] + (d - lo).days / (hi - lo).days * (series[hi] - series[lo])

def exposure(d0, d1, dow):
    e, x = 0.0, d0 + dt.timedelta(days=1)
    while x <= d1:
        e += dow[x.weekday()]; x += dt.timedelta(days=1)
    return e

QL19 = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
        "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP19 = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
QL5  = ["lo90","lo50","median","hi50","hi90"]
QP5  = [5,25,50,75,95]
QP = QP19

def percentile_of(obs, q, QP):
    """linear interpolation of the published quantile grid"""
    if obs <= q[0]:
        return 5.0 * obs / q[0] if q[0] > 0 else 0.0
    if obs >= q[-1]:
        return 95.0 + 5.0 * min(1.0, (obs - q[-1]) / max(q[-1] * 0.25, 1.0))
    for i in range(len(q) - 1):
        if q[i] <= obs <= q[i + 1]:
            if q[i + 1] == q[i]:
                return QP[i]
            return QP[i] + (QP[i + 1] - QP[i]) * (obs - q[i]) / (q[i + 1] - q[i])
    return 50.0

scored, provisional = [], []
for path in sorted(glob.glob(str(ROOT / "forecasts/all/numbers/*_full*.csv"))):
    fd = Path(path).name.split("_")[0]
    if fd < "2026-09-29":        # earlier rounds use a 5-quantile schema and a far smaller outbreak
        continue
    for r in csv.DictReader(open(path)):
        if r["type"] != "new":
            continue
        a = dt.date.fromisoformat(r["anchor_date"])
        h = dt.date.fromisoformat(r["horizon_date"])
        k = int(r["horizon"])
        w0 = a if k == 1 else h - dt.timedelta(days=7)
        metric = r["metric"]
        dow = DOW[metric]
        full_E = exposure(w0, h, dow)
        end = min(h, ANCHOR)
        if end <= w0:
            continue
        elapsed_E = exposure(w0, end, dow)
        share = elapsed_E / full_E
        v0, v1 = interp(S[metric], w0), interp(S[metric], end)
        if v0 is None or v1 is None:
            continue
        obs_scaled = (v1 - v0) / share
        if "lo80" in r:
            q = [float(r[c]) for c in QL19]; QPl = QP19
        else:
            q = [float(r[c]) for c in QL5]; QPl = QP5
        med = float(r["median"])
        if med <= 0:
            continue
        rec = {"round": fd, "metric": metric, "horizon": k, "window": [w0.isoformat(), h.isoformat()],
               "elapsed_share": round(share, 3), "observed_raw": v1 - v0,
               "anchor_date": a.isoformat(),
               "observed_scaled": round(obs_scaled, 1), "median": med,
               "ratio": round(obs_scaled / med, 3), "pct": round(percentile_of(obs_scaled, q, QPl), 1),
               "in90": q[0] <= obs_scaled <= q[-1]}
        (scored if share >= 0.80 else provisional).append(rec)

def summarise(rs, label):
    if not rs:
        return {}
    n = len(rs)
    out = {"label": label, "n": n,
           "mean_pct": round(sum(x["pct"] for x in rs) / n, 1),
           "median_pct": round(sorted(x["pct"] for x in rs)[n // 2], 1),
           "cov90": round(sum(x["in90"] for x in rs) / n, 3),
           "median_ratio": round(sorted(x["ratio"] for x in rs)[n // 2], 3)}
    return out

summary = [summarise(scored, "all")]
for m in ("cases", "deaths"):
    summary.append(summarise([x for x in scored if x["metric"] == m], m))
for k in (1, 2, 3, 4):
    summary.append(summarise([x for x in scored if x["horizon"] == k], f"+{k}"))
by_round = [summarise([x for x in scored if x["round"] == r], r)
            for r in sorted({x["round"] for x in scored})]

# ---- calibration regression: log(obs / median) on weeks from anchor to window centre, round FE
def regress(rs):
    if len(rs) < 4:
        return None
    rounds = sorted({x["round"] for x in rs})
    idx = {r: i for i, r in enumerate(rounds)}
    X, y = [], []
    for x in rs:
        a = dt.date.fromisoformat(x["anchor_date"])
        w0 = dt.date.fromisoformat(x["window"][0]); w1 = dt.date.fromisoformat(x["window"][1])
        centre = w0 + dt.timedelta(days=(w1 - w0).days / 2)
        row = [0.0] * len(rounds) + [(centre - a).days / 7.0]
        row[idx[x["round"]]] = 1.0
        X.append(row); y.append(math.log(x["observed_scaled"] / x["median"]))
    p = len(X[0])
    XtX = [[sum(X[i][a] * X[i][b] for i in range(len(X))) for b in range(p)] for a in range(p)]
    Xty = [sum(X[i][a] * y[i] for i in range(len(X))) for a in range(p)]
    M = [XtX[i] + [Xty[i]] for i in range(p)]
    for c in range(p):
        pr = max(range(c, p), key=lambda r2: abs(M[r2][c]))
        if abs(M[pr][c]) < 1e-10:
            return None
        M[c], M[pr] = M[pr], M[c]
        for r2 in range(p):
            if r2 != c:
                f = M[r2][c] / M[c][c]
                for cc in range(c, p + 1):
                    M[r2][cc] -= f * M[c][cc]
    beta = [M[i][p] / M[i][i] for i in range(p)]
    return {"rounds": rounds, "intercepts": [round(b, 4) for b in beta[:-1]],
            "b_per_week": round(beta[-1], 5)}

calib = {m: regress([x for x in scored if x["metric"] == m]) for m in ("cases", "deaths")}
recent = {m: regress([x for x in scored if x["metric"] == m and x["round"] >= "2026-10-27"])
          for m in ("cases", "deaths")}

out = {"anchor": ANCHOR.isoformat(), "n_scored": len(scored), "summary": summary,
       "by_round": by_round, "calibration_all": calib, "calibration_post_1027": recent,
       "scored": scored, "provisional": provisional}
(ROOT / "reasoning/code/2026-12-15_all-forecast-full_score_prior.json").write_text(json.dumps(out, indent=1))

for s in summary + [{}] + by_round:
    if s:
        print(s)
print("\ncalibration (all scored):", json.dumps(calib))
print("calibration (rounds >= 2026-10-27):", json.dumps(recent))
print("\nprovisional (<80% elapsed):")
for p in provisional:
    print("  ", p["round"], p["metric"], "+%d" % p["horizon"], p["window"], "elapsed", p["elapsed_share"],
          "obs_scaled", p["observed_scaled"], "median", p["median"], "ratio", p["ratio"], "pct", p["pct"])
print("\nlast two rounds, scored rows:")
for x in scored:
    if x["round"] >= "2026-11-10":
        print("  ", x["round"], x["metric"], "+%d" % x["horizon"], x["window"], "elapsed", x["elapsed_share"],
              "obs", x["observed_scaled"], "med", x["median"], "ratio", x["ratio"], "pct", x["pct"])
