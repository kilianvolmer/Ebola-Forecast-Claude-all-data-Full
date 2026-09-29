#!/usr/bin/env python3
"""Anchor-regime fit for the DRC BDBV-2026 turning-point forecast (forecast_date 2026-09-29).

Computes, from the in-repo national series only:
  * anchor date / values
  * non-overlapping 7-day windows of NEW confirmed cases and deaths ending at the anchor
  * week-over-week ratios, log-linear growth rates over 2/3/4/6-week windows
  * an exponentially-weighted log-linear fit -> the anchor growth rate r0 and level B0
  * weekly log-residual sd around that fit -> observation noise for the simulation
  * a simple change-point scan (single break in the weekly log-incidence slope)
  * Rt proxies under a gamma generation interval (mean 15.3 d, sd 9.3 d)

Writes reasoning/code/2026-09-29_turning-point-forecast-full_fit.json
Source: data/processed/DRC_numerical_data_daily.csv (INSP national sitrep series).
"""
import csv
import datetime as dt
import json
import math

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = f"{REPO}/data/processed/DRC_numerical_data_daily.csv"
OUT = f"{REPO}/reasoning/code/2026-09-29_turning-point-forecast-full_fit.json"

CUTOFF = dt.date(2026, 9, 29)
FORECAST_DATE = dt.date(2026, 9, 29)
HORIZONS = [dt.date(2026, 10, 4), dt.date(2026, 10, 11),
            dt.date(2026, 10, 18), dt.date(2026, 10, 25)]

# --- named judgement parameters used by the fit -----------------------------
N_WEEKS = 7               # weekly windows entering the anchor-rate fit
HALFLIFE_WEEKS = 2.0      # EWMA half-life: recency weight on the anchor-rate fit
GI_MEAN = 15.3            # generation interval mean, days (Fujiwara & Nishiura 2026;
GI_SD = 9.3               #   Nash et al. 2024 pooled SI 15.4 d) -> gamma shape k
COLS = {"cases": "national_cumulative_confirmed_cases",
        "deaths": "national_cumulative_confirmed_deaths"}


def load(col):
    out = {}
    with open(SERIES) as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            if d > CUTOFF:
                continue
            v = r[col].strip()
            if v:
                out[d] = int(v)
    return out


def cum_at(series, d):
    """Cumulative value on date d; linear interpolation across reporting gaps."""
    if d in series:
        return float(series[d])
    ks = sorted(series)
    prev = [k for k in ks if k < d]
    nxt = [k for k in ks if k > d]
    if not prev or not nxt:
        return None
    a, b = prev[-1], nxt[0]
    f = (d - a).days / (b - a).days
    return series[a] + f * (series[b] - series[a])


def wls_loglin(y, w):
    """Weighted log-linear fit of y (levels) on index; returns (slope/step, intercept)."""
    x = list(range(len(y)))
    ly = [math.log(v) for v in y]
    sw = sum(w)
    mx = sum(wi * xi for wi, xi in zip(w, x)) / sw
    my = sum(wi * yi for wi, yi in zip(w, ly)) / sw
    sxy = sum(wi * (xi - mx) * (yi - my) for wi, xi, yi in zip(w, x, ly))
    sxx = sum(wi * (xi - mx) ** 2 for wi, xi in zip(w, x))
    b = sxy / sxx
    a = my - b * mx
    return b, a, [a + b * xi for xi in x]


def rt_proxy(r, mean=GI_MEAN, sd=GI_SD):
    """Wallinga-Lipsitch with a gamma generation interval: Rt = (1 + r*mean/k)^k."""
    k = (mean / sd) ** 2
    base = 1.0 + r * mean / k
    if base <= 0:
        return float("nan")
    return base ** k


res = {"forecast_date": FORECAST_DATE.isoformat(), "source": SERIES, "metrics": {}}

series = {m: load(c) for m, c in COLS.items()}
anchor_date = max(max(series["cases"]), max(series["deaths"]))
res["anchor_date"] = anchor_date.isoformat()
res["anchor"] = {m: series[m][max(k for k in series[m] if k <= anchor_date)]
                 for m in COLS}
res["anchor_report_dates"] = {m: max(k for k in series[m] if k <= anchor_date).isoformat()
                              for m in COLS}
res["horizons"] = [{"horizon": f"+{i+1}", "horizon_date": h.isoformat(),
                    "days_from_anchor": (h - anchor_date).days}
                   for i, h in enumerate(HORIZONS)]

for m, col in COLS.items():
    s = series[m]
    # non-overlapping 7-day windows of NEW counts, ending at the anchor date
    weeks = []
    for i in range(N_WEEKS + 3):
        end = anchor_date - dt.timedelta(days=7 * i)
        start = end - dt.timedelta(days=7)
        a, b = cum_at(s, start), cum_at(s, end)
        if a is None or b is None:
            break
        weeks.append({"week_end": end.isoformat(), "new": round(b - a, 1)})
    weeks.reverse()
    y = [w["new"] for w in weeks]
    for i in range(1, len(weeks)):
        weeks[i]["wow"] = round(y[i] / y[i - 1], 3)
        weeks[i]["r_per_day"] = round(math.log(y[i] / y[i - 1]) / 7, 5)

    fit_y = y[-N_WEEKS:]
    w = [0.5 ** ((len(fit_y) - 1 - i) / HALFLIFE_WEEKS) for i in range(len(fit_y))]
    b, a, yhat = wls_loglin(fit_y, w)
    r0 = b / 7.0
    B0 = math.exp(yhat[-1])
    resid = [math.log(v) - lh for v, lh in zip(fit_y, yhat)]
    sw = sum(w)
    var = sum(wi * e * e for wi, e in zip(w, resid)) / sw
    logsd = math.sqrt(var * len(fit_y) / max(1, len(fit_y) - 2))

    # plain log-linear rates over trailing windows
    plain = {}
    for nw in (2, 3, 4, 6):
        yy = y[-nw:]
        bb, _, _ = wls_loglin(yy, [1.0] * len(yy))
        plain[f"{nw}wk"] = {"r_per_day": round(bb / 7, 5),
                            "weekly_ratio": round(math.exp(bb), 3),
                            "halving_days": round(math.log(2) / (bb / 7), 1) if bb else None,
                            "Rt_proxy": round(rt_proxy(bb / 7), 3)}

    # Blended anchor growth rate r0: weighted mean of the trailing log-linear fits with
    # weights proportional to 1/window-length (recency-preferring, documented rule).
    ws = {k: 1.0 / int(k.replace("wk", "")) for k in plain}
    tot = sum(ws.values())
    r0_blend = sum(ws[k] / tot * plain[k]["r_per_day"] for k in plain)
    r0_var = sum(ws[k] / tot * (plain[k]["r_per_day"] - r0_blend) ** 2 for k in plain)
    r0_blend_sd = math.sqrt(r0_var)

    # Blended anchor LEVEL B0: last three weekly points carried forward to the anchor
    # week at rate r0_blend, weighted 0.5 / 0.3 / 0.2 (most recent first).
    lvl_w = [0.2, 0.3, 0.5]          # k = 2, 1, 0 weeks before the anchor week
    last3 = y[-3:]
    lb0 = sum(wi * (math.log(v) + r0_blend * 7 * k)
              for wi, v, k in zip(lvl_w, last3, [2, 1, 0]))
    B0_blend = math.exp(lb0)

    # single-break change-point scan on weekly log incidence
    # (post-backlog weeks only: the 7-day window ending 2026-07-25 is a known
    #  confirmation-backlog dump and is excluded from all trend inference)
    yy = [wk["new"] for wk in weeks if wk["week_end"] >= "2026-08-01"]
    best = None
    for kbrk in range(2, len(yy) - 1):
        left, right = yy[:kbrk], yy[kbrk - 1:]
        bl, al, yl = wls_loglin(left, [1.0] * len(left))
        br, ar, yr = wls_loglin(right, [1.0] * len(right))
        sse = (sum((math.log(v) - h) ** 2 for v, h in zip(left, yl))
               + sum((math.log(v) - h) ** 2 for v, h in zip(right, yr)))
        if best is None or sse < best["sse"]:
            best = {"break_index": kbrk, "sse": sse,
                    "r_before": bl / 7, "r_after": br / 7,
                    "break_week_end": weeks[len(y) - len(yy) + kbrk - 1]["week_end"]}
    b_all, _, yall = wls_loglin(yy, [1.0] * len(yy))
    sse0 = sum((math.log(v) - h) ** 2 for v, h in zip(yy, yall))
    best["sse_no_break"] = sse0
    best["r_before"] = round(best["r_before"], 5)
    best["r_after"] = round(best["r_after"], 5)
    best["sse"] = round(best["sse"], 4)
    best["sse_no_break"] = round(sse0, 4)

    res["metrics"][m] = {
        "weeks": weeks,
        "r0_blend_per_day": round(r0_blend, 5),
        "r0_blend_sd": round(r0_blend_sd, 5),
        "B0_blend_level": round(B0_blend, 1),
        "Rt_proxy_r0_blend": round(rt_proxy(r0_blend), 3),
        "halving_days_r0_blend": round(math.log(2) / r0_blend, 1),
        "r0_ewma_per_day": round(r0, 5),
        "B0_fitted_level": round(B0, 1),
        "B0_raw_last_week": y[-1],
        "obs_log_sd": round(logsd, 4),
        "Rt_proxy_r0": round(rt_proxy(r0), 3),
        "halving_days_r0": round(math.log(2) / r0, 1) if r0 else None,
        "trailing_fits": plain,
        "changepoint": best,
    }

with open(OUT, "w") as fh:
    json.dump(res, fh, indent=2)

print(json.dumps(res, indent=2))
