#!/usr/bin/env python3 -I
"""
Does the pace of the first two days after a block end carry information about
blocks further out, or only about the next one?

Walk-forward, on the Friday-ending blocks of the in-repo series:
   x = ln( (cum[e+2]-cum[e]) / (block_e / 7 * 2) )
   y_h = ln( target_h / ewma_pred_h ),  h = 1..4
where for h = 1 the target is the REMAINING five days of the next block (the
first two are already observed), and for h >= 2 the target is the whole block,
and ewma_pred_h is the damped EWMA projection made from blocks up to e.

Writes reasoning/code/2026-12-29_numbers-forecast-full_postanchor.json
"""
import csv, json, math, os, datetime

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
FRAME  = os.path.join(ROOT, "reasoning/code/2026-12-29_numbers-forecast-full_frame.json")
OUT    = os.path.join(ROOT, "reasoning/code/2026-12-29_numbers-forecast-full_postanchor.json")
D = datetime.date
LEVEL_BLOCKS, LEVEL_LAMBDA, NDAYS = 6, 0.50, 2


def load():
    cases, deaths = {}, {}
    with open(SERIES) as fh:
        for r in csv.DictReader(fh):
            d = D.fromisoformat(r["date"])
            if r["national_cumulative_confirmed_cases"]:
                cases[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"]:
                deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths


def ewma_weights(n, lam):
    w = [lam ** (i + 1) for i in range(n)]
    s = sum(w)
    return [x / s for x in w]


def ewma_level(vals, lam):
    w = ewma_weights(len(vals), lam)
    return math.exp(sum(math.log(v) * wi for v, wi in zip(vals, w)))


def ols(pts):
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    sxy = sum((p[0] - mx) * (p[1] - my) for p in pts)
    b = sxy / sxx
    a = my - b * mx
    resid = [p[1] - (a + b * p[0]) for p in pts]
    s2 = sum(r * r for r in resid) / (n - 2)
    se = math.sqrt(s2 / sxx)
    sstot = sum((p[1] - my) ** 2 for p in pts)
    return {"n": n, "slope": b, "intercept": a, "se_slope": se,
            "r2": 1 - sum(r * r for r in resid) / sstot,
            "t": b / se, "shrink_weight": b * b / (b * b + se * se)}


def main():
    cases, deaths = load()
    frame = json.load(open(FRAME))
    anchor = D.fromisoformat(frame["anchor_date"])
    out = {}
    for metric, cum in (("cases", cases), ("deaths", deaths)):
        vs = [b[metric] for b in frame["blocks"]]          # newest first
        per_h = {}
        for h in range(1, 5):
            pts, rows = [], []
            # i indexes the block being predicted; the information set ends at
            # the end of block i+h, plus NDAYS days.
            for i in range(len(vs)):
                hist = vs[i + h:]
                if len(hist) < LEVEL_BLOCKS:
                    continue
                e = anchor - datetime.timedelta(days=7 * (i + h))   # end of hist[0]
                p0, p1 = cum.get(e), cum.get(e + datetime.timedelta(days=NDAYS))
                if p0 is None or p1 is None:
                    continue
                obs = p1 - p0
                expect = hist[0] / 7.0 * NDAYS
                if obs <= 0 or expect <= 0:
                    continue
                pred = ewma_level(hist[:LEVEL_BLOCKS], LEVEL_LAMBDA)
                if h == 1:
                    target = vs[i] - obs            # the days still to be forecast
                    tpred = pred * (7 - NDAYS) / 7.0
                else:
                    target = vs[i]
                    tpred = pred
                if target <= 0:
                    continue
                pts.append((math.log(obs / expect), math.log(target / tpred)))
                rows.append({"block_end": str(anchor - datetime.timedelta(days=7 * i)),
                             "x": pts[-1][0], "y": pts[-1][1]})
            if len(pts) >= 6:
                r = ols(pts)
                r["rows"] = rows
                per_h[h] = r
        out[metric] = per_h
    json.dump(out, open(OUT, "w"), indent=1)
    print("wrote", OUT)
    for metric in out:
        print("==", metric)
        for h, r in out[metric].items():
            print("  h=%s n=%2d slope %+.4f se %.4f t %+.2f r2 %.3f shrink_w %.3f"
                  % (h, r["n"], r["slope"], r["se_slope"], r["t"], r["r2"], r["shrink_weight"]))
    return out


if __name__ == "__main__":
    main()
