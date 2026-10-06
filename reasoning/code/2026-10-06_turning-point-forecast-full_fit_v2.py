#!/usr/bin/env python3
"""
Turning-point / regime-probability forecast - DRC, 2026 Bundibugyo virus disease outbreak
STAGE 1 of 3: FIT.  forecast_date = 2026-10-06, information cutoff 2026-10-06T01:00Z.

Reads ONLY the in-repo national daily series for current-outbreak counts:
    data/processed/DRC_numerical_data_daily.csv
and writes every quantity the simulator needs to
    reasoning/code/2026-10-06_turning-point-forecast-full_fit.json

Nothing here is a forecast; this stage only measures the anchor state:
anchor, weekly windows, growth-rate estimators, Rt proxy, change-point scan,
observation noise, and the provincial (bloc) decomposition that the
simulator uses.  Provincial weekly counts are reconstructed from the in-repo
qualitative spread summaries (which quote INSP per-province cumulative totals)
and are cross-checked against the national series.
"""
import csv, json, math, os, re, datetime as dt

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
SPREAD = os.path.join(ROOT, "data/spread-summaries/spread_summary.json")
OUT = os.path.join(ROOT, "reasoning/code/2026-10-06_turning-point-forecast-full_fit.json")

FORECAST_DATE = dt.date(2026, 10, 6)
CUTOFF = dt.date(2026, 10, 6)            # information cutoff 2026-10-06T01:00Z
HORIZONS = [dt.date(2026, 10, 11), dt.date(2026, 10, 18),
            dt.date(2026, 10, 25), dt.date(2026, 11, 1)]

# ---------------------------------------------------------------- named choices
# Generation interval for the Rt proxy.  Gamma, mean 15.3 d, sd 9.3 d: the Ebola
# serial-interval proxy used BOTH by this outbreak's own Rt preprint
# (Verheyden & Nzanzu Mudogo, medRxiv 10.64898/2026.08.19.26360792v2, 11 Sep 2026)
# and by its R0 paper (Fujiwara & Nishiura, New Microbes New Infect, 7 Jul 2026),
# so the proxy here is directly comparable with published values for this outbreak.
GI_MEAN, GI_SD = 15.3, 9.3
# Case -> death lag: onset-to-death ~9.3 d (Nash et al., Lancet Infect Dis 2024,
# recorded in-repo in data/web_research/flexible_summary.json).
DEATH_LAG_DAYS = 9
# Known confirmation-backlog dump: the +369 single-day step on 2026-07-22 and the
# week it falls in are excluded from every trend fit and from the change-point scan.
BACKLOG_WEEK_END = dt.date(2026, 7, 24)
# Weights on the growth-rate estimators that form the blended anchor rate r0.
# Recency-preferring but deliberately NOT concentrated on the 2-week estimator,
# because the 2026-09-29 round concentrated there and over-read a 2-week excursion.
R0_WEIGHTS = {"w2": 0.20, "w3": 0.17, "w4": 0.15, "w6": 0.10,
              "block21": 0.20, "glm28": 0.18}
# B0 (smoothed "now" weekly level): last three weekly windows carried forward to
# the anchor week at r0 and averaged oldest->newest with these weights.
B0_WEIGHTS = (0.20, 0.30, 0.50)


# ------------------------------------------------------------------- utilities
def read_series():
    rows = []
    with open(SERIES) as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            if d > CUTOFF:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            iso = r["national_suspected_cases_in_isolation"].strip()
            rows.append({"date": d,
                         "cases": int(c) if c else None,
                         "deaths": int(k) if k else None,
                         "iso": int(iso) if iso else None})
    rows.sort(key=lambda x: x["date"])
    return rows


def cum_map(rows, key):
    """date -> cumulative value, linearly interpolated across reporting gaps."""
    pts = [(r["date"], r[key]) for r in rows if r[key] is not None]
    out = {}
    for i, (d, v) in enumerate(pts):
        out[d] = float(v)
        if i + 1 < len(pts):
            d2, v2 = pts[i + 1]
            gap = (d2 - d).days
            for j in range(1, gap):
                out[d + dt.timedelta(days=j)] = v + (v2 - v) * j / gap
    return out, pts[0][0], pts[-1][0]


def weekly(cm, end, n):
    """n non-overlapping 7-day windows of NEW counts, newest last."""
    out = []
    for i in range(n - 1, -1, -1):
        hi = end - dt.timedelta(days=7 * i)
        lo = hi - dt.timedelta(days=7)
        if lo not in cm or hi not in cm:
            out.append(None)
        else:
            out.append(cm[hi] - cm[lo])
    return out


def loglin(vals, dates):
    """OLS slope of ln(value) on day index.  Returns rate per day."""
    pts = [(d.toordinal(), math.log(v)) for d, v in zip(dates, vals)
           if v is not None and v > 0]
    n = len(pts)
    if n < 2:
        return None
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    num = sum((x - mx) * (y - my) for x, y in pts)
    den = sum((x - mx) ** 2 for x, _ in pts)
    return num / den if den else None


def rt_proxy(r, mu=GI_MEAN, sd=GI_SD):
    """Wallinga-Lipsitch with a gamma generation interval: Rt = (1 + r*mu/k)^k."""
    k = (mu / sd) ** 2
    base = 1.0 + r * mu / k
    return base ** k if base > 0 else float("nan")


def nb_glm_rate(daily, days, disp_init=5.0):
    """
    Quasi-Poisson / NB log-linear rate from DAILY counts (IRLS, log link,
    linear time trend).  Robust to the weekly-window phase choice.
    Returns (rate per day, se).
    """
    xs = [i for i in range(len(daily))]
    ys = list(daily)
    b0, b1 = math.log(max(sum(ys) / len(ys), 0.5)), 0.0
    for _ in range(60):
        eta = [b0 + b1 * x for x in xs]
        mu = [math.exp(min(e, 20)) for e in eta]
        # weights for Poisson IRLS
        W = mu
        z = [eta[i] + (ys[i] - mu[i]) / max(mu[i], 1e-9) for i in range(len(xs))]
        sw = sum(W)
        swx = sum(W[i] * xs[i] for i in range(len(xs)))
        swxx = sum(W[i] * xs[i] ** 2 for i in range(len(xs)))
        swz = sum(W[i] * z[i] for i in range(len(xs)))
        swxz = sum(W[i] * xs[i] * z[i] for i in range(len(xs)))
        det = sw * swxx - swx * swx
        if abs(det) < 1e-12:
            break
        nb0 = (swxx * swz - swx * swxz) / det
        nb1 = (sw * swxz - swx * swz) / det
        if abs(nb0 - b0) < 1e-10 and abs(nb1 - b1) < 1e-10:
            b0, b1 = nb0, nb1
            break
        b0, b1 = nb0, nb1
    eta = [b0 + b1 * x for x in xs]
    mu = [math.exp(min(e, 20)) for e in eta]
    # overdispersion (Pearson)
    phi = sum((ys[i] - mu[i]) ** 2 / max(mu[i], 1e-9) for i in range(len(xs)))
    phi /= max(len(xs) - 2, 1)
    sw = sum(mu)
    swx = sum(mu[i] * xs[i] for i in range(len(xs)))
    swxx = sum(mu[i] * xs[i] ** 2 for i in range(len(xs)))
    det = sw * swxx - swx * swx
    se = math.sqrt(phi * sw / det) if det > 0 else float("nan")
    return b1, se, phi


def changepoint(wk_vals, wk_dates):
    """Single break in the weekly log-incidence slope.  Returns best break + SSEs."""
    pts = [(d.toordinal(), math.log(v)) for d, v in zip(wk_dates, wk_vals)
           if v is not None and v > 0]

    def sse(sub):
        n = len(sub)
        if n < 2:
            return 0.0, None
        mx = sum(p[0] for p in sub) / n
        my = sum(p[1] for p in sub) / n
        num = sum((x - mx) * (y - my) for x, y in sub)
        den = sum((x - mx) ** 2 for x, _ in sub)
        b = num / den if den else 0.0
        a = my - b * mx
        return sum((y - (a + b * x)) ** 2 for x, y in sub), b

    full, slope_full = sse(pts)
    best = None
    for i in range(3, len(pts) - 2):   # >=3 weekly points each side
        s1, b1 = sse(pts[:i])
        s2, b2 = sse(pts[i:])
        tot = s1 + s2
        if best is None or tot < best[0]:
            best = (tot, dt.date.fromordinal(pts[i][0]), b1, b2)
    return {"sse_nobreak": full, "slope_nobreak": slope_full,
            "sse_break": best[0], "break_week_end": best[1].isoformat(),
            "slope_before": best[2], "slope_after": best[3]}


# --------------------------------------------------- provincial reconstruction
MONTHS = {m: i + 1 for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"])}


def parse_dmy(s):
    d, m, y = s.split()
    return dt.date(int(y), MONTHS[m], int(d))


def provincial_daily():
    """
    Reconstruct per-province daily new confirmed cases from the in-repo spread
    summaries, which quote INSP's per-province daily figures verbatim.  Where a
    quoted cumulative total is available it is used to anchor the running sum.
    """
    data = json.load(open(SPREAD))
    out = {}
    pat_new = re.compile(
        r"reporting day of (\d{1,2} \w+ 2026) records (\d+) new confirmed cases? in")
    pat_cum = re.compile(
        r"reporting day of (\d{1,2} \w+ 2026) records (\d+) new confirmed cases?"
        r"[^.]{0,400}?([\d,]{3,6}) cumulative confirmed cases")
    for e in data:
        if e.get("location_level") != "province" or e.get("country") != "DRC":
            continue
        name = e["location"]
        desc = e.get("spread_description") or ""
        daily, cums = {}, {}
        for m in pat_new.finditer(desc):
            d = parse_dmy(m.group(1))
            if d <= CUTOFF:
                daily[d] = int(m.group(2))
        for m in pat_cum.finditer(desc):
            d = parse_dmy(m.group(1))
            if d <= CUTOFF:
                cums[d] = int(m.group(3).replace(",", ""))
        if daily:
            out[name] = {"daily": {d.isoformat(): v for d, v in sorted(daily.items())},
                         "cum": {d.isoformat(): v for d, v in sorted(cums.items())}}
    return out


def province_weekly(prov, anchor, n=5):
    """
    Weekly new confirmed cases for a province, windows ending on `anchor`.

    The province's cumulative curve is rebuilt from the cumulative totals INSP
    quotes verbatim in the spread summaries.  Between two quoted cumulative
    points the quoted DAILY increments are used when they cover every day of
    the span and reconcile with the endpoints (tolerance 2 cases); otherwise the
    span is linearly interpolated.  This keeps every provincial figure traceable
    to an in-repo file while tolerating the gaps in INSP's daily reporting.
    """
    daily = {dt.date.fromisoformat(k): v for k, v in prov["daily"].items()}
    cums = {dt.date.fromisoformat(k): v for k, v in prov["cum"].items()}
    if len(cums) < 2:
        return None, {}, {}
    pts = sorted(cums.items())
    cm = {}
    notes = {"daily_filled": 0, "interpolated": 0}
    for i, (d0, v0) in enumerate(pts):
        cm[d0] = float(v0)
        if i + 1 >= len(pts):
            continue
        d1, v1 = pts[i + 1]
        span = (d1 - d0).days
        if span == 1:
            continue
        days = [d0 + dt.timedelta(days=j) for j in range(1, span)]
        have = all((d in daily) for d in days) and (d1 in daily)
        if have and abs(v0 + sum(daily[d] for d in days) + daily[d1] - v1) <= 2:
            run = float(v0)
            for d in days:
                run += daily[d]
                cm[d] = run
            notes["daily_filled"] += len(days)
        else:
            for j, d in enumerate(days, start=1):
                cm[d] = v0 + (v1 - v0) * j / span
            notes["interpolated"] += len(days)
    # extend past the last quoted cumulative with quoted dailies, if any
    last = pts[-1][0]
    run = cm[last]
    d = last + dt.timedelta(days=1)
    while d in daily and d <= anchor:
        run += daily[d]
        cm[d] = run
        d += dt.timedelta(days=1)
    out = []
    for i in range(n - 1, -1, -1):
        hi = anchor - dt.timedelta(days=7 * i)
        lo = hi - dt.timedelta(days=7)
        out.append(cm[hi] - cm[lo] if (hi in cm and lo in cm) else None)
    return out, {k.isoformat(): v for k, v in sorted(cm.items())}, notes


# ------------------------------------------------------------------------ main
def main():
    rows = read_series()
    cm_c, _, last_c = cum_map(rows, "cases")
    cm_d, _, last_d = cum_map(rows, "deaths")
    anchor = max(last_c, last_d)
    anchor_cases = cm_c[anchor]
    anchor_deaths = cm_d[anchor]

    res = {
        "forecast_date": FORECAST_DATE.isoformat(),
        "cutoff": "2026-10-06T01:00Z",
        "anchor_date": anchor.isoformat(),
        "anchor": {"cases": anchor_cases, "deaths": anchor_deaths},
        "horizons": [{"h": f"+{i+1}", "date": h.isoformat(),
                      "days_from_anchor": (h - anchor).days}
                     for i, h in enumerate(HORIZONS)],
        "gi": {"mean": GI_MEAN, "sd": GI_SD, "k": (GI_MEAN / GI_SD) ** 2},
        "death_lag_days": DEATH_LAG_DAYS,
    }

    NW = 10
    wk_dates = [anchor - dt.timedelta(days=7 * i) for i in range(NW - 1, -1, -1)]
    series = {}
    for key, cm in (("cases", cm_c), ("deaths", cm_d)):
        vals = weekly(cm, anchor, NW)
        clean_v, clean_d = [], []
        for v, d in zip(vals, wk_dates):
            if d == BACKLOG_WEEK_END:
                continue
            clean_v.append(v)
            clean_d.append(d)
        ratios = [None] + [(vals[i] / vals[i - 1]) if vals[i - 1] else None
                           for i in range(1, NW)]
        series[key] = {
            "window_end": [d.isoformat() for d in wk_dates],
            "new": vals,
            "wow_ratio": ratios,
            "clean_new": clean_v,
            "clean_end": [d.isoformat() for d in clean_d],
        }

        # --- growth-rate estimators -------------------------------------------
        est = {}
        for nm, nwk in (("w2", 3), ("w3", 4), ("w4", 5), ("w6", 7)):
            sub_v = vals[-nwk:]
            sub_d = wk_dates[-nwk:]
            # two-point endpoint rate (the headline arithmetic quoted in the md)
            a, b = sub_v[0], sub_v[-1]
            est[nm] = {
                "endpoint_rate": math.log(b / a) / (7 * (nwk - 1)),
                "ols_rate": loglin(sub_v, sub_d),
                "from": sub_d[0].isoformat(), "to": sub_d[-1].isoformat(),
                "from_val": a, "to_val": b,
            }
        # non-overlapping 21-day blocks (noise-robust, phase-free)
        b_now = cm[anchor] - cm[anchor - dt.timedelta(days=21)]
        b_prev = (cm[anchor - dt.timedelta(days=21)]
                  - cm[anchor - dt.timedelta(days=42)])
        est["block21"] = {"now": b_now, "prev": b_prev,
                          "rate": math.log(b_now / b_prev) / 21.0}
        # NB/quasi-Poisson GLM on the last 28 daily increments
        dly = []
        for i in range(28, 0, -1):
            d = anchor - dt.timedelta(days=i - 1)
            dly.append(max(cm[d] - cm[d - dt.timedelta(days=1)], 0.0))
        g_rate, g_se, phi = nb_glm_rate(dly, 28)
        est["glm28"] = {"rate": g_rate, "se": g_se, "overdispersion": phi,
                        "daily": dly}

        # --- blended anchor rate ----------------------------------------------
        comp = {"w2": est["w2"]["endpoint_rate"], "w3": est["w3"]["endpoint_rate"],
                "w4": est["w4"]["endpoint_rate"], "w6": est["w6"]["endpoint_rate"],
                "block21": est["block21"]["rate"], "glm28": est["glm28"]["rate"]}
        r0 = sum(R0_WEIGHTS[k] * v for k, v in comp.items())
        var = sum(R0_WEIGHTS[k] * (v - r0) ** 2 for k, v in comp.items())
        sd_r0 = math.sqrt(var / (1 - sum(w * w for w in R0_WEIGHTS.values())))

        # --- smoothed anchor level B0 -----------------------------------------
        last3 = vals[-3:]
        b0 = (B0_WEIGHTS[0] * last3[0] * math.exp(r0 * 14)
              + B0_WEIGHTS[1] * last3[1] * math.exp(r0 * 7)
              + B0_WEIGHTS[2] * last3[2])

        # --- observation noise: residual log-sd around the fitted trend --------
        fit_v = [v for v in clean_v[-7:]]
        fit_d = [dt.date.fromisoformat(s) for s in series[key]["clean_end"][-7:]]
        sl = loglin(fit_v, fit_d)
        mx = sum(d.toordinal() for d in fit_d) / len(fit_d)
        my = sum(math.log(v) for v in fit_v) / len(fit_v)
        resid = [math.log(v) - (my + sl * (d.toordinal() - mx))
                 for v, d in zip(fit_v, fit_d)]
        obs_sd = math.sqrt(sum(x * x for x in resid) / (len(resid) - 2))

        series[key].update({
            "estimators": est,
            "r0_components": comp,
            "r0_weights": R0_WEIGHTS,
            "r0": r0, "sd_r0": sd_r0,
            "halving_days": (math.log(2) / -r0) if r0 < 0 else None,
            "doubling_days": (math.log(2) / r0) if r0 > 0 else None,
            "rt_proxy": rt_proxy(r0),
            "rt_proxy_components": {k: rt_proxy(v) for k, v in comp.items()},
            "B0": b0,
            "weekly_obs_log_sd": obs_sd,
            "changepoint": changepoint(clean_v, clean_d),
        })

    res["series"] = series

    # deaths/cases weekly ratio (stability check for the lag model)
    dc = []
    for a, b in zip(series["deaths"]["new"], series["cases"]["new"]):
        dc.append(a / b if (a and b) else None)
    res["deaths_over_cases_weekly"] = dc

    # --------------------------------------------------- provincial bloc inputs
    prov = provincial_daily()
    bloc = {}
    for name in prov:
        wk, cmp_, notes = province_weekly(prov[name], anchor, n=5)
        if wk and wk[-1]:
            dates = [anchor - dt.timedelta(days=7 * i) for i in range(4, -1, -1)]
            bloc[name] = {
                "weekly": wk,
                "window_end": [d.isoformat() for d in dates],
                "ols_rate_5wk": loglin(wk, dates),
                "ols_rate_3wk": loglin(wk[-3:], dates[-3:]),
                "endpoint_rate_2wk": (math.log(wk[-1] / wk[-3]) / 14
                                      if wk[-3] else None),
                "cum_reconstructed_tail": dict(list(cmp_.items())[-8:]),
                "reconstruction_notes": notes,
            }
    res["provinces"] = bloc

    nk = bloc.get("North Kivu", {}).get("weekly")
    it = bloc.get("Ituri", {}).get("weekly")
    hu = bloc.get("Haut-Uélé", {}).get("weekly")
    nat = series["cases"]["new"][-5:]
    if nk and it:
        res["bloc"] = {
            "share_B_latest_week": nk[-1] / nat[-1],
            "share_B_prev_week": (nk[-2] / nat[-2]) if (nk[-2] and nat[-2]) else None,
            "share_A_latest_week": (it[-1] + (hu[-1] if hu and hu[-1] else 0)) / nat[-1],
            "residual_share_latest": 1 - (nk[-1] + it[-1] + (hu[-1] if hu and hu[-1] else 0)) / nat[-1],
            "coverage_check": {"sum_provinces": nk[-1] + it[-1] + (hu[-1] if hu and hu[-1] else 0),
                               "national": nat[-1]},
            "delta_observed_2wk": (((math.log(nk[-1] / nk[-3]) / 14)
                                    - (math.log(it[-1] / it[-3]) / 14))
                                   if (nk[-3] and it[-3]) else None),
        }

    with open(OUT, "w") as fh:
        json.dump(res, fh, indent=1, default=str)

    # ------------------------------------------------------------------ report
    print(f"anchor_date {anchor}  cases {anchor_cases:.0f}  deaths {anchor_deaths:.0f}")
    for k in ("cases", "deaths"):
        s = series[k]
        print(f"\n== {k} ==")
        print("  weekly windows:",
              " ".join(f"{e[5:]}:{v:.0f}" for e, v in
                       zip(s["window_end"], s["new"]) if v is not None))
        print("  wow ratios   :",
              " ".join(f"{r:.3f}" for r in s["wow_ratio"] if r))
        for nm, v in s["r0_components"].items():
            print(f"    {nm:8s} r={v:+.5f}/d  weekly x{math.exp(v*7):.3f}  "
                  f"Rt={rt_proxy(v):.2f}")
        print(f"  r0 = {s['r0']:+.5f}/d  sd {s['sd_r0']:.5f}  "
              f"weekly x{math.exp(s['r0']*7):.3f}  Rt~{s['rt_proxy']:.2f}  "
              f"half {s['halving_days']:.0f}d" if s["r0"] < 0 else "")
        print(f"  B0 = {s['B0']:.1f}/wk   weekly obs log-sd {s['weekly_obs_log_sd']:.4f}")
        print(f"  changepoint: {s['changepoint']}")
    print("\n deaths/cases weekly:",
          " ".join(f"{x:.3f}" for x in dc if x))
    print("\n provinces (weekly, windows ending anchor):")
    for n, b in bloc.items():
        print(f"   {n:12s} {b['weekly']}  ols5wk={b['ols_rate_5wk']}")
    if "bloc" in res:
        print(" bloc:", json.dumps(res["bloc"], indent=1, default=str))
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
