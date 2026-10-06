#!/usr/bin/env python3
"""
Turning-point / regime-probability forecast - DRC, 2026 Bundibugyo virus disease outbreak
STAGE 3 of 3: WRITE THE CSV.  forecast_date = 2026-10-06.

Reads the stage-1 fit and the stage-2 simulation output and writes
    forecasts/turning_points/2026-10-06_full.csv        (40 rows)

The only post-processing applied to the simulated fractions is the
`W_DEATH_LAGSHIFT` blend documented below, then rounding to 2 dp with a
coherence repair so that, at every (metric, horizon),
    continued_trend + any_substantial_change = 1
    any_substantial_change = plateau + peak_decline + reacceleration
hold exactly.  No probability is typed in by hand.
"""
import csv, json, os, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FIT = os.path.join(ROOT, "reasoning/code/2026-10-06_turning-point-forecast-full_fit.json")
SIM = os.path.join(ROOT, "reasoning/code/2026-10-06_turning-point-forecast-full_sim.json")
OUTDIR = os.path.join(ROOT, "forecasts/turning_points")

# With a ~9-day onset-to-death lag, the reported death curve at +1 (9 days past
# the anchor) is already largely written by case dynamics observed on or before
# 2026-10-02, so the near-term death regime is MORE predictable than the raw
# death-series simulation (whose own anchor rate is less well determined: its
# 2-week estimator is -0.0034/day against -0.0175/day on the 28-day GLM).
# The raw death distribution is therefore blended, with this weight, toward the
# case distribution evaluated at the lag-shifted lead t - 9 days (i.e. leads of
# 0, 7, 14 and 21 days), linearly interpolated across the simulated case
# horizons, with a lead-0 anchor of ANY_AT_LEAD0 split over the change classes
# in the proportions the case simulation itself produces at +1.
W_DEATH_LAGSHIFT = 0.35
ANY_AT_LEAD0 = 0.05
EVENTS = ("continued_trend", "any_substantial_change",
          "plateau", "peak_decline", "reacceleration")
CHANGE = ("plateau", "peak_decline", "reacceleration")


def interp_case_dist(case, leads, lead):
    """Linear interpolation of the case regime distribution in lead-time."""
    if lead <= 0:
        base = case["+1"]
        s = sum(base[k] for k in CHANGE)
        share = {k: (base[k] / s if s else 1 / 3) for k in CHANGE}
        d = {k: ANY_AT_LEAD0 * share[k] for k in CHANGE}
        d["any_substantial_change"] = ANY_AT_LEAD0
        d["continued_trend"] = 1 - ANY_AT_LEAD0
        return d
    pts = [(0.0, interp_case_dist(case, leads, 0))] + \
          [(float(leads[h]), case[h]) for h in ("+1", "+2", "+3", "+4")]
    for i in range(len(pts) - 1):
        x0, d0 = pts[i]
        x1, d1 = pts[i + 1]
        if x0 <= lead <= x1:
            w = (lead - x0) / (x1 - x0) if x1 > x0 else 0.0
            out = {k: (1 - w) * d0[k] + w * d1[k] for k in EVENTS}
            return out
    return dict(pts[-1][1])


def round_coherent(d):
    """Round to 2 dp keeping the two identities exact."""
    ch = {k: round(d[k], 2) for k in CHANGE}
    # put the rounding residual of the change classes on the largest one
    anyv = round(sum(d[k] for k in CHANGE), 2)
    diff = round(anyv - sum(ch.values()), 2)
    if abs(diff) >= 0.005:
        big = max(ch, key=lambda k: ch[k])
        ch[big] = round(ch[big] + diff, 2)
    anyv = round(sum(ch.values()), 2)
    out = {k: max(0.0, ch[k]) for k in CHANGE}
    out["any_substantial_change"] = round(sum(out.values()), 2)
    out["continued_trend"] = round(1.0 - out["any_substantial_change"], 2)
    return out


def main():
    fit = json.load(open(FIT))
    sim = json.load(open(SIM))
    base = sim["base"]
    fdate = fit["forecast_date"]
    anchor = fit["anchor_date"]
    leads = {h["h"]: h["days_from_anchor"] for h in fit["horizons"]}
    hdates = {h["h"]: h["date"] for h in fit["horizons"]}
    lag = fit["death_lag_days"]

    final = {"cases": {}, "deaths": {}}
    for h in ("+1", "+2", "+3", "+4"):
        final["cases"][h] = round_coherent(base["cases"][h])
        raw = base["deaths"][h]
        shifted = interp_case_dist(base["cases"], leads, leads[h] - lag)
        mixed = {k: (1 - W_DEATH_LAGSHIFT) * raw[k] + W_DEATH_LAGSHIFT * shifted[k]
                 for k in EVENTS}
        final["deaths"][h] = round_coherent(mixed)

    os.makedirs(OUTDIR, exist_ok=True)
    path = os.path.join(OUTDIR, f"{fdate}_full.csv")
    n = 2
    while os.path.exists(path):
        path = os.path.join(OUTDIR, f"{fdate}_full_v{n}.csv")
        n += 1

    rows = []
    for metric in ("cases", "deaths"):
        for h in ("+1", "+2", "+3", "+4"):
            for ev in EVENTS:
                rows.append({
                    "forecast_date": fdate,
                    "anchor_date": anchor,
                    "days_from_anchor": leads[h],
                    "country": "DRC",
                    "metric": metric,
                    "event": ev,
                    "horizon": h,
                    "horizon_date": hdates[h],
                    "probability": f"{final[metric][h][ev]:.2f}",
                })
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=[
            "forecast_date", "anchor_date", "days_from_anchor", "country",
            "metric", "event", "horizon", "horizon_date", "probability"])
        w.writeheader()
        w.writerows(rows)

    # ---------------------------------------------------------------- selfcheck
    ok = True
    assert len(rows) == 40, len(rows)
    for metric in ("cases", "deaths"):
        for h in ("+1", "+2", "+3", "+4"):
            d = final[metric][h]
            s1 = d["continued_trend"] + d["any_substantial_change"]
            s2 = sum(d[k] for k in CHANGE)
            if abs(s1 - 1.0) > 0.0101:
                ok = False
                print("FAIL sum1", metric, h, s1)
            if abs(s2 - d["any_substantial_change"]) > 0.0101:
                ok = False
                print("FAIL sum2", metric, h, s2, d["any_substantial_change"])
            for k, v in d.items():
                if not (0.0 <= v <= 1.0):
                    ok = False
                    print("FAIL range", metric, h, k, v)
    print(f"self-check {'PASSED' if ok else 'FAILED'};  40 rows -> {path}")
    print("\nmetric h  date        cont   any    plat   peak   reacc")
    for metric in ("cases", "deaths"):
        for h in ("+1", "+2", "+3", "+4"):
            d = final[metric][h]
            print(f"{metric:6s} {h} {hdates[h]}  "
                  f"{d['continued_trend']:.2f}   {d['any_substantial_change']:.2f}   "
                  f"{d['plateau']:.2f}   {d['peak_decline']:.2f}   "
                  f"{d['reacceleration']:.2f}")
    json.dump({"csv": path, "final": final},
              open(os.path.join(ROOT,
                   "reasoning/code/2026-10-06_turning-point-forecast-full_final.json"),
                   "w"), indent=1)


if __name__ == "__main__":
    main()
