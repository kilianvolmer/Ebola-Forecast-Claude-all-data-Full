#!/usr/bin/env python3 -I
"""
Frame + fit for the 2026-12-29 DRC reported-numbers forecast
(2026 Bundibugyo virus disease outbreak).

Builds, from the repository data only:
  * the anchor and the four Sunday horizons (per the pipeline runtime contract)
  * the two reporting days after the anchor (26 and 27 Dec 2026) that the CSV
    carries with blank confirmed columns, recovered in-repo and cross-checked
  * weekly blocks cut on the anchor weekday (Friday this round)
  * seven national rate estimators and the shrunken carried rate
  * the EWMA level and its derived standard error
  * the day-of-week factor table
  * kappa (confirmed deaths per confirmed case in the same block) + walk-forward
    backtest of ten kappa estimators
  * a walk-forward backtest of rate estimators (how much trend to carry)
  * a walk-forward backtest of direct deaths projectors
  * the conditional mean-reversion check (is the EWMA biased when the newest
    block sits far from its own EWMA?)
  * NEW this round: a walk-forward regression of the next block on the pace of
    the first two days after a block end -- the estimator that decides how much
    weight the 26-27 December reporting days carry for the days still to come
  * the community-death share, the provincial weekly blocks
  * the scored record of every previous published round -> width targets

Writes reasoning/code/2026-12-29_numbers-forecast-full_frame.json

Current-outbreak counts come only from
  data/processed/DRC_numerical_data_daily.csv                (the series)
  data/processed/DRC_numerical_data_daily_metadata.json      (27 Dec fallback)
  data/spread-summaries/spread_summary.json                  (26/27 Dec sitreps)
"""
import csv, json, math, os, re, datetime, glob

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
META   = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")
SPREAD = os.path.join(ROOT, "data/spread-summaries/spread_summary.json")
OUT    = os.path.join(ROOT, "reasoning/code/2026-12-29_numbers-forecast-full_frame.json")

# ---------------------------------------------------------------- contract
FORECAST_DATE = datetime.date(2026, 12, 29)
CUTOFF        = "2026-12-29T01:14:00Z"

# ---------------------------------------------------------------- settings
LEVEL_BLOCKS  = 6      # blocks in the EWMA level
LEVEL_LAMBDA  = 0.50   # EWMA decay
RATE_SHRINK   = 0.15   # fraction of the mean estimated slope that is carried
DOW_WINDOW    = 35     # days used for the day-of-week factors
SAME_BLOCK_CENTRE_FRACTION = 0.40  # of treatment-centre deaths falling in-block
MIN_BACKTEST_HISTORY = 6   # blocks of history an estimator must have to be scored
COND_REVERSION_THRESHOLD = 0.96  # newest block / its own EWMA below this = "low"

D = datetime.date


def load_series():
    cases, deaths, rec, iso = {}, {}, {}, {}
    with open(SERIES) as fh:
        for r in csv.DictReader(fh):
            d = D.fromisoformat(r["date"])
            if r["national_cumulative_confirmed_cases"]:
                cases[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"]:
                deaths[d] = int(r["national_cumulative_confirmed_deaths"])
            if r["national_cumulative_recovered_cases"]:
                rec[d] = int(r["national_cumulative_recovered_cases"])
            if r["national_suspected_cases_in_isolation"]:
                iso[d] = int(r["national_suspected_cases_in_isolation"])
    return cases, deaths, rec, iso


def national_sitrep_text():
    j = json.load(open(SPREAD))
    return [x for e in j if e.get("location") == "DRC"
            for k, x in e.items() if isinstance(x, str) and "situation report" in x][0]


def observed_days_after_anchor(cases, deaths):
    """The 26 and 27 December 2026 reporting days.  The CSV carries both rows
    with blank confirmed-case / confirmed-death cells; both are recovered from
    the INSP national sentences held in data/spread-summaries/spread_summary.json
    and cross-checked against data/.../_metadata.json (27 Dec grid parse) and
    against the provincial lines."""
    txt = national_sitrep_text()
    out = {}
    for daytxt, iso_d in (("26 December 2026", D(2026, 12, 26)),
                          ("27 December 2026", D(2026, 12, 27))):
        m = re.search(r"reporting day of " + daytxt + r".{0,80}?reports ([\d,]+) new "
                      r"confirmed cases.{0,120}?together with ([\d,]+) confirmed deaths "
                      r"\(([\d,]+) community deaths.{0,80}?and ([\d,]+) deaths in "
                      r"treatment centres\)\. Cumulatively the country has recorded "
                      r"([\d,]+) confirmed cases and ([\d,]+) confirmed deaths", txt,
                      re.S)
        g = [int(x.replace(",", "")) for x in m.groups()]
        out[iso_d] = {"new_cases_stated": g[0], "new_deaths_stated": g[1],
                      "community_deaths": g[2], "centre_deaths": g[3],
                      "cum_cases": g[4], "cum_deaths": g[5]}
    # metadata cross-check for 27 Dec (grid parse returned the DAY's values)
    meta = json.load(open(META))["insp_fallback"]
    assert meta["date"] == "2026-12-27", meta["date"]
    meta_c = int(meta["values"]["national_cumulative_confirmed_cases"])
    meta_d = int(meta["values"]["national_cumulative_confirmed_deaths"])

    a = D(2026, 12, 25)
    d26, d27 = out[D(2026, 12, 26)], out[D(2026, 12, 27)]
    checks = {
        "csv_cum_cases_1225": cases[a], "csv_cum_deaths_1225": deaths[a],
        "metadata_grid_new_cases_1227": meta_c,
        "metadata_grid_new_deaths_1227": meta_d,
        "metadata_matches_spread_new_cases": meta_c == d27["new_cases_stated"],
        "metadata_matches_spread_new_deaths": meta_d == d27["new_deaths_stated"],
        "cum_chain_cases_26_to_27":
            d26["cum_cases"] + d27["new_cases_stated"] == d27["cum_cases"],
        "cum_chain_deaths_26_to_27":
            d26["cum_deaths"] + d27["new_deaths_stated"] == d27["cum_deaths"],
        # the 26 Dec cumulative jump exceeds the stated 24h "new" -> a lump
        "lump_cases_26dec": d26["cum_cases"] - cases[a] - d26["new_cases_stated"],
        "lump_deaths_26dec": d26["cum_deaths"] - deaths[a] - d26["new_deaths_stated"],
        "observed_cases_2d": d27["cum_cases"] - cases[a],
        "observed_deaths_2d": d27["cum_deaths"] - deaths[a],
        "stated_new_cases_2d": d26["new_cases_stated"] + d27["new_cases_stated"],
        "stated_new_deaths_2d": d26["new_deaths_stated"] + d27["new_deaths_stated"],
    }
    return {"days": {str(k): v for k, v in out.items()}, "checks": checks,
            "metadata_post_url": meta["post_url"]}


def blocks_ending(cum, end, n, step=7):
    out = []
    for k in range(n):
        e = end - datetime.timedelta(days=step * k)
        s = e - datetime.timedelta(days=step)
        if e in cum and s in cum:
            out.append({"end": str(e), "start": str(s), "value": cum[e] - cum[s]})
        else:
            out.append(None)
    return out


def loglin_slope(vals):
    v = [x for x in vals if x and x > 0]
    n = len(v)
    if n < 2:
        return None
    ys = [math.log(x) for x in reversed(v)]
    xs = list(range(n))
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den else None


def ewma_weights(n, lam):
    w = [lam ** (i + 1) for i in range(n)]
    s = sum(w)
    return [x / s for x in w]


def ewma_level(vals, lam, rate):
    w = ewma_weights(len(vals), lam)
    tot, det = 0.0, []
    for j, (v, wj) in enumerate(zip(vals, w)):
        adj = math.log(v) - rate * j
        det.append({"j": j, "value": v, "ln": math.log(v), "detrended": adj,
                    "weight": wj, "contrib": adj * wj})
        tot += adj * wj
    return math.exp(tot), tot, det, w


# ------------------------------------------------------------------ main
def main():
    cases, deaths, rec, iso = load_series()
    anchor = max(d for d in cases if d <= FORECAST_DATE)
    assert anchor == D(2026, 12, 25), anchor
    aC, aD = cases[anchor], deaths[anchor]

    horizons = []
    d = FORECAST_DATE + datetime.timedelta(days=1)
    while len(horizons) < 4:
        if d.weekday() == 6:
            horizons.append(d)
            d += datetime.timedelta(days=7)
        else:
            d += datetime.timedelta(days=1)

    frame = {
        "forecast_date": str(FORECAST_DATE), "information_cutoff": CUTOFF,
        "anchor_date": str(anchor), "anchor_weekday": anchor.strftime("%A"),
        "anchor_cases": aC, "anchor_deaths": aD,
        "cumulative_cfr_at_anchor": aD / aC,
        "horizons": [{"h": "+%d" % (i + 1), "date": str(x),
                      "days_from_anchor": (x - anchor).days,
                      "block_days": (x - anchor).days if i == 0 else 7,
                      "block_start": str(anchor + datetime.timedelta(days=1)) if i == 0
                                     else str(horizons[i - 1] + datetime.timedelta(days=1)),
                      "weekday": x.strftime("%A")}
                     for i, x in enumerate(horizons)],
    }

    frame["observed_after_anchor"] = observed_days_after_anchor(cases, deaths)

    # extended series: CSV plus the two recovered reporting days.  Used ONLY for
    # (a) scoring previously published rounds and (b) the post-anchor diagnostics.
    ext_c, ext_d = dict(cases), dict(deaths)
    for k, v in frame["observed_after_anchor"]["days"].items():
        ext_c[D.fromisoformat(k)] = v["cum_cases"]
        ext_d[D.fromisoformat(k)] = v["cum_deaths"]

    # ------------------------------------------------ weekly blocks
    cb = blocks_ending(cases, anchor, 40)
    db = blocks_ending(deaths, anchor, 40)
    pairs = []
    for c, dd in zip(cb, db):
        if not (c and dd):
            break
        pairs.append((c, dd))
    frame["blocks"] = [{"end": c["end"], "start": c["start"],
                        "cases": c["value"], "deaths": dd["value"],
                        "kappa": dd["value"] / c["value"] if c["value"] else None}
                       for c, dd in pairs]
    cvals = [b["cases"] for b in frame["blocks"]]
    dvals = [b["deaths"] for b in frame["blocks"]]
    kvals = [b["kappa"] for b in frame["blocks"]]
    frame["n_blocks"] = len(cvals)

    # ------------------------------------------------ rate estimators
    def pace(days_n):
        e0 = anchor
        e1 = anchor - datetime.timedelta(days=days_n)
        e2 = anchor - datetime.timedelta(days=2 * days_n)
        if e1 in cases and e2 in cases:
            a_, b_ = cases[e0] - cases[e1], cases[e1] - cases[e2]
            if a_ > 0 and b_ > 0:
                return math.log(a_ / b_) / (days_n / 7.0), a_, b_
        return None, None, None

    ests, pace_detail = {}, {}
    for n in (3, 4, 6, 8):
        ests["loglin_%d_blocks" % n] = loglin_slope(cvals[:n])
    for n in (14, 21, 28):
        r, a_, b_ = pace(n)
        ests["pace_%dd" % n] = r
        pace_detail["pace_%dd" % n] = {"recent": a_, "previous": b_}
    vals = [v for v in ests.values() if v is not None]
    rhat = sum(vals) / len(vals)
    carried = rhat * RATE_SHRINK
    frame["rate"] = {"estimators": ests, "pace_detail": pace_detail,
                     "mean_rhat_per_week": rhat, "RATE_SHRINK": RATE_SHRINK,
                     "carried_rate_per_week": carried,
                     "estimators_negative": sum(1 for v in vals if v < 0),
                     "estimators_total": len(vals)}

    # ------------------------------------------------ level
    lvl, lnlvl, detail, w = ewma_level(cvals[:LEVEL_BLOCKS], LEVEL_LAMBDA, carried)
    resid = [math.log(v) - carried * j - lnlvl for j, v in enumerate(cvals[:LEVEL_BLOCKS])]
    sd = math.sqrt(sum(x * x for x in resid) / (len(resid) - 1))
    ess = 1.0 / sum(x * x for x in w)
    frame["level"] = {"LEVEL_BLOCKS": LEVEL_BLOCKS, "LEVEL_LAMBDA": LEVEL_LAMBDA,
                      "blocks_used": cvals[:LEVEL_BLOCKS], "detail": detail,
                      "ln_level": lnlvl, "level_raw": lvl,
                      "level_over_anchor_block": lvl / cvals[0],
                      "resid_sd": sd, "effective_n": ess,
                      "SIGMA_LEVEL": sd / math.sqrt(ess)}
    other = {"anchor_block": cvals[0]}
    for n in (3, 4, 6, 8, 10):
        if len(cvals) >= n:
            other["mean_%d_blocks" % n] = sum(cvals[:n]) / n
    for n in (14, 21, 28):
        e1 = anchor - datetime.timedelta(days=n)
        if e1 in cases:
            other["pace_%dd_weekly" % n] = (cases[anchor] - cases[e1]) * 7.0 / n
    frame["level"]["other_level_estimators"] = other

    # ------------------------------------------------ day of week
    dow_sum = {i: [] for i in range(7)}
    start = anchor - datetime.timedelta(days=DOW_WINDOW - 1)
    cur = start
    while cur <= anchor:
        p = cur - datetime.timedelta(days=1)
        if cur in cases and p in cases:
            dow_sum[cur.weekday()].append(cases[cur] - cases[p])
        cur += datetime.timedelta(days=1)
    means = {i: (sum(v) / len(v) if v else None) for i, v in dow_sum.items()}
    gm = sum(v for v in means.values() if v) / sum(1 for v in means.values() if v)
    order = [6, 0, 1, 2, 3, 4, 5]
    frame["dow"] = {"window_days": DOW_WINDOW, "window_start": str(start),
                    "window_end": str(anchor),
                    "factors_sun_first": [means[i] / gm for i in order],
                    "n_sun_first": [len(dow_sum[i]) for i in order],
                    "labels": ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]}

    # ------------------------------------------------ kappa + backtest
    def kappa_family(hist):
        out = {}
        if hist: out["last"] = hist[0]
        for n in (2, 3, 4, 6, 8):
            if len(hist) >= n: out["mean%d" % n] = sum(hist[:n]) / n
        if hist: out["all"] = sum(hist) / len(hist)
        if len(hist) >= 2:
            w_ = ewma_weights(min(len(hist), 8), 0.35)
            h = hist[:len(w_)]
            out["ewma35"] = sum(a * b for a, b in zip(h, w_)) / sum(w_)
        return out

    def kappa_pooled(ci, di, n):
        return sum(di[:n]) / sum(ci[:n]) if len(ci) >= n else None

    scores = {}
    for i in range(len(kvals)):
        hist = kvals[i + 1:]
        if len(hist) < MIN_BACKTEST_HISTORY:
            continue
        fam = kappa_family(hist)
        p6 = kappa_pooled(cvals[i + 1:], dvals[i + 1:], 6)
        if p6: fam["pooled6"] = p6
        for k, v in fam.items():
            scores.setdefault(k, []).append(math.log(kvals[i] / v))
    ktab = {}
    for k, errs in scores.items():
        ktab[k] = {"n": len(errs),
                   "rms": math.sqrt(sum(e * e for e in errs) / len(errs)),
                   "mae": sum(abs(e) for e in errs) / len(errs),
                   "bias": sum(errs) / len(errs)}
    now = kappa_family(kvals)
    p6 = kappa_pooled(cvals, dvals, 6)
    if p6: now["pooled6"] = p6
    for k in ktab:
        ktab[k]["value_now"] = now.get(k)
    best_k = min(ktab, key=lambda k: ktab[k]["rms"])
    frame["kappa"] = {"blocks_newest_first": kvals, "backtest": ktab,
                      "selected_rule": best_k, "KAPPA": now[best_k],
                      "values_now": now}

    # ------------------------------------------------ rate (trend) backtest
    def project(hist_c, shrink, h, lam=LEVEL_LAMBDA, nb_=LEVEL_BLOCKS, mode="ewma"):
        if len(hist_c) < max(nb_, 4) + 1:
            return None
        sl = loglin_slope(hist_c[:4])
        r = (sl or 0.0) * shrink
        if mode == "ewma":
            base, _, _, _ = ewma_level(hist_c[:nb_], lam, r)
        elif mode == "mean2":
            base = sum(hist_c[:2]) / 2
        elif mode == "mean3":
            base = sum(hist_c[:3]) / 3
        elif mode == "mean6":
            base = sum(hist_c[:6]) / 6
        else:
            base = hist_c[0]
        v, rr = base, r
        for _ in range(h):
            v = v * math.exp(rr)
            rr *= 0.90
        return v

    rate_tab = {}
    for name, (mode, shrink) in {
        "ewma_r0.00": ("ewma", 0.0), "ewma_r0.15": ("ewma", 0.15),
        "ewma_r0.30": ("ewma", 0.30), "ewma_r0.45": ("ewma", 0.45),
        "ewma_r1.00": ("ewma", 1.00),
        "mean2_r0.00": ("mean2", 0.0), "mean3_r0.00": ("mean3", 0.0),
        "mean6_r0.00": ("mean6", 0.0),
        "persist_r0.00": ("persist", 0.0), "persist_r1.00": ("persist", 1.00),
    }.items():
        errs = {h: [] for h in range(1, 5)}
        for i in range(len(cvals)):
            for h in range(1, 5):
                p = project(cvals[i + h:], shrink, h - 1, mode=mode)
                if p and p > 0:
                    errs[h].append(math.log(cvals[i] / p))
        alle = [e for h in errs for e in errs[h]]
        if not alle:
            continue
        rate_tab[name] = {"pooled_rms": math.sqrt(sum(e * e for e in alle) / len(alle)),
                          "n": len(alle),
                          "by_h": {h: (math.sqrt(sum(e * e for e in errs[h]) / len(errs[h]))
                                       if errs[h] else None) for h in errs}}
    frame["rate_backtest"] = {"table": rate_tab,
                              "winner": min(rate_tab, key=lambda k: rate_tab[k]["pooled_rms"])}

    def lag1(v):
        ch = [math.log(v[i] / v[i + 1]) for i in range(len(v) - 1)]
        m = sum(ch) / len(ch)
        num = sum((ch[i] - m) * (ch[i + 1] - m) for i in range(len(ch) - 1))
        den = sum((x - m) ** 2 for x in ch)
        return num / den, len(ch)
    frame["autocorr"] = {"cases_lag1": lag1(cvals), "deaths_lag1": lag1(dvals)}

    # ------------------------------------------------ direct deaths projectors
    dproj = {}
    for name, fn in {
        "persistence": lambda h: h[0],
        "mean2": lambda h: sum(h[:2]) / 2,
        "mean3": lambda h: sum(h[:3]) / 3,
        "mean4": lambda h: sum(h[:4]) / 4,
        "mean6": lambda h: sum(h[:6]) / 6,
        "ewma6_050": lambda h: sum(a * b for a, b in zip(h[:6], ewma_weights(6, 0.5))),
    }.items():
        errs = []
        for i in range(len(dvals)):
            hist = dvals[i + 1:]
            if len(hist) < MIN_BACKTEST_HISTORY:
                continue
            p = fn(hist)
            if p > 0:
                errs.append(math.log(dvals[i] / p))
        if errs:
            dproj[name] = {"rms": math.sqrt(sum(e * e for e in errs) / len(errs)),
                           "mae": sum(abs(e) for e in errs) / len(errs),
                           "bias": sum(errs) / len(errs), "n": len(errs),
                           "value_now": fn(dvals)}
    frame["deaths_projectors"] = dproj

    # ------------------------------------------------ conditional reversion check
    def conditional_check(vs):
        """For every block i (newest=0) with >=7 older blocks, compare the block
        that FOLLOWED a 'low' or 'high' newest block against the EWMA fitted on
        the six blocks before it."""
        rows = []
        for i in range(len(vs)):
            hist = vs[i + 1:]            # blocks strictly before the one predicted
            if len(hist) < LEVEL_BLOCKS + 1:
                continue
            newest = hist[0]
            prior6 = hist[1:1 + LEVEL_BLOCKS]
            ew_prior, _, _, _ = ewma_level(prior6, LEVEL_LAMBDA, 0.0)
            ew_pred, _, _, _ = ewma_level(hist[:LEVEL_BLOCKS], LEVEL_LAMBDA, 0.0)
            rows.append({"idx": i, "ratio_newest_to_own_ewma": newest / ew_prior,
                         "err_ewma": math.log(vs[i] / ew_pred),
                         "err_persist": math.log(vs[i] / newest)})
        now_hist = vs[:LEVEL_BLOCKS + 1]
        ew_now_prior, _, _, _ = ewma_level(now_hist[1:1 + LEVEL_BLOCKS], LEVEL_LAMBDA, 0.0)
        ratio_now = vs[0] / ew_now_prior
        sel = [r for r in rows if r["ratio_newest_to_own_ewma"] < COND_REVERSION_THRESHOLD]
        def stats(rs, key):
            if not rs: return None
            e = [r[key] for r in rs]
            m = sum(e) / len(e)
            sdv = math.sqrt(sum((x - m) ** 2 for x in e) / (len(e) - 1)) if len(e) > 1 else None
            return {"n": len(e), "bias": m,
                    "rms": math.sqrt(sum(x * x for x in e) / len(e)),
                    "sd": sdv, "se": (sdv / math.sqrt(len(e))) if sdv else None}
        return {"ratio_now": ratio_now, "threshold": COND_REVERSION_THRESHOLD,
                "triggered": ratio_now < COND_REVERSION_THRESHOLD,
                "all_rows": rows,
                "uncond_ewma": stats(rows, "err_ewma"),
                "uncond_persist": stats(rows, "err_persist"),
                "cond_ewma": stats(sel, "err_ewma"),
                "cond_persist": stats(sel, "err_persist")}
    frame["conditional_reversion"] = {"cases": conditional_check(cvals),
                                      "deaths": conditional_check(dvals)}

    # ------------------------------------------------ post-anchor 2-day pace
    def post_anchor_regression(cum, vs, ndays=2):
        """Walk-forward: how much does the pace of the first `ndays` days after a
        block end tell us about the NEXT full block, relative to the EWMA?
        x = ln( obs_ndays / (block/7*ndays) ) ; y = ln( next_block / ewma_pred ).
        vs newest-first; vs[i] ends at anchor - 7*i."""
        pts = []
        for i in range(len(vs)):
            hist = vs[i + 1:]
            if len(hist) < LEVEL_BLOCKS:
                continue
            end_prev = anchor - datetime.timedelta(days=7 * (i + 1))   # end of hist[0]
            p0 = cum.get(end_prev)
            p1 = cum.get(end_prev + datetime.timedelta(days=ndays))
            if p0 is None or p1 is None:
                continue
            obs = p1 - p0
            expect = hist[0] / 7.0 * ndays
            if obs <= 0 or expect <= 0:
                continue
            pred, _, _, _ = ewma_level(hist[:LEVEL_BLOCKS], LEVEL_LAMBDA, 0.0)
            # y is the pace of the REMAINING days of the block (the days still to
            # be forecast), not of the whole block: the first `ndays` days are
            # already observed when the forecast is made, so including them in y
            # would build a mechanical 2/7 correlation into the slope.
            rest = vs[i] - obs
            rest_expect = pred * (7 - ndays) / 7.0
            if rest <= 0 or rest_expect <= 0:
                continue
            pts.append({"x": math.log(obs / expect), "y": math.log(rest / rest_expect),
                        "end_prev": str(end_prev), "obs": obs, "expect": expect,
                        "rest": rest, "rest_expect": rest_expect,
                        "y_whole_block": math.log(vs[i] / pred)})
        n = len(pts)
        if n < 5:
            return {"n": n, "points": pts}
        mx = sum(p["x"] for p in pts) / n
        my = sum(p["y"] for p in pts) / n
        sxx = sum((p["x"] - mx) ** 2 for p in pts)
        sxy = sum((p["x"] - mx) * (p["y"] - my) for p in pts)
        b = sxy / sxx
        a = my - b * mx
        resid = [p["y"] - (a + b * p["x"]) for p in pts]
        s2 = sum(r * r for r in resid) / (n - 2)
        se_b = math.sqrt(s2 / sxx)
        sy = math.sqrt(sum((p["y"] - my) ** 2 for p in pts) / (n - 1))
        r2 = 1 - (sum(r * r for r in resid) / sum((p["y"] - my) ** 2 for p in pts))
        return {"n": n, "slope": b, "intercept": a, "se_slope": se_b, "r2": r2,
                "sd_y": sy, "mean_x": mx, "mean_y": my, "points": pts,
                "shrink_weight": b * b / (b * b + se_b * se_b)}

    frame["post_anchor_regression"] = {
        "cases": post_anchor_regression(cases, cvals, 2),
        "deaths": post_anchor_regression(deaths, dvals, 2)}

    # the current x value, computed two ways (stated 24h "new" vs cumulative delta)
    ck = frame["observed_after_anchor"]["checks"]
    frame["post_anchor_now"] = {
        "cases": {
            "expect_2d": cvals[0] / 7.0 * 2,
            "obs_2d_cumulative": ck["observed_cases_2d"],
            "obs_2d_stated_new": ck["stated_new_cases_2d"],
            "lump": ck["lump_cases_26dec"],
            "x_cumulative": math.log(ck["observed_cases_2d"] / (cvals[0] / 7.0 * 2)),
            "x_stated_new": math.log(ck["stated_new_cases_2d"] / (cvals[0] / 7.0 * 2))},
        "deaths": {
            "expect_2d": dvals[0] / 7.0 * 2,
            "obs_2d_cumulative": ck["observed_deaths_2d"],
            "obs_2d_stated_new": ck["stated_new_deaths_2d"],
            "lump": ck["lump_deaths_26dec"],
            "x_cumulative": math.log(ck["observed_deaths_2d"] / (dvals[0] / 7.0 * 2)),
            "x_stated_new": math.log(ck["stated_new_deaths_2d"] / (dvals[0] / 7.0 * 2))}}

    # ------------------------------------------------ community share, provinces
    frame["community_share"] = community_share(anchor)
    frame["provincial"] = provincial_weekly(anchor)

    # ------------------------------------------------ isolation pool
    def weekly_mean(series, end, k):
        out = []
        for j in range(k):
            e = end - datetime.timedelta(days=7 * j)
            vals_ = [series[e - datetime.timedelta(days=i)] for i in range(7)
                     if (e - datetime.timedelta(days=i)) in series]
            out.append({"week_end": str(e),
                        "mean": sum(vals_) / len(vals_) if vals_ else None,
                        "n": len(vals_)})
        return out
    frame["isolation_pool"] = weekly_mean(iso, D(2026, 12, 27), 6)
    frame["recovered_recent"] = {str(k): rec[k] for k in sorted(rec)[-12:]}

    # ------------------------------------------------ score the published record
    frame["scored_record"] = score_record(ext_c, ext_d)

    # daily increments of the anchor week + the two observed days
    inc = []
    cur = anchor - datetime.timedelta(days=6)
    while cur <= D(2026, 12, 27):
        p = cur - datetime.timedelta(days=1)
        if cur in ext_c and p in ext_c:
            inc.append({"date": str(cur), "weekday": cur.strftime("%a"),
                        "cases": ext_c[cur] - ext_c[p],
                        "deaths": ext_d[cur] - ext_d[p]})
        cur += datetime.timedelta(days=1)
    frame["daily_increments_recent"] = inc

    json.dump(frame, open(OUT, "w"), indent=1, default=str)
    print("wrote", OUT)
    return frame


def _sitrep_segments():
    j = json.load(open(SPREAD))
    provs = {"Ituri", "North Kivu", "Haut-Uele", "Tshopo", "South Kivu",
             "Bas Uele", "Bas-Uele", "Sud Ubangi", "Nord Ubangi"}
    for e in j:
        loc = e.get("location")
        if loc not in provs:
            continue
        for k, v in e.items():
            if not isinstance(v, str) or "situation report" not in v:
                continue
            for p in re.split(r"(?=INSP's situation report N°\d+ for the reporting day of )", v):
                m = re.match(r"INSP's situation report N°(\d+) for the reporting day of "
                             r"(\d{1,2} \w+ 20\d\d)", p)
                if not m:
                    continue
                d = datetime.datetime.strptime(m.group(2), "%d %B %Y").date()
                yield loc, d, p[:1300]


def provincial_daily():
    per = {}
    for loc, d, seg in _sitrep_segments():
        mc = re.search(r"records ([\d,]+) new confirmed cases? in " + re.escape(loc), seg)
        if not mc:
            mc = re.search(r"records ([\d,]+) new confirmed cases? in ", seg)
        if mc:
            per.setdefault(d, {})[loc] = int(mc.group(1).replace(",", ""))
        elif ("notified no new confirmed case" in seg
              or "records no new confirmed case" in seg):
            per.setdefault(d, {})[loc] = 0
    return per


def provincial_weekly(anchor, n_weeks=5):
    per = provincial_daily()
    weeks = []
    for k in range(n_weeks):
        e = anchor - datetime.timedelta(days=7 * k)
        tot, days = {}, 0
        for i in range(7):
            dd = e - datetime.timedelta(days=i)
            if dd in per:
                days += 1
                for loc, v in per[dd].items():
                    tot[loc] = tot.get(loc, 0) + v
        s = sum(tot.values())
        weeks.append({"week_end": str(e), "days_parsed": days, "by_province": tot,
                      "parsed_total": s,
                      "shares": {k2: v / s for k2, v in tot.items()} if s else {}})
    return {"weeks": weeks, "anchor_week_shares": weeks[0]["shares"],
            "days_26_27_dec": {str(d): per.get(d, {})
                               for d in (datetime.date(2026, 12, 26),
                                         datetime.date(2026, 12, 27))}}


def community_share(anchor):
    per = {}
    n = lambda s: int(s.replace(",", ""))
    for loc, d, seg in _sitrep_segments():
        md = re.search(r"with ([\d,]+) confirmed deaths? on the day \(([\d,]+) "
                       r"community deaths[^)]*?(?:and ([\d,]+) deaths? in "
                       r"(?:a )?treatment centres?)?\)", seg)
        md3 = re.search(r"\(([\d,]+) confirmed deaths? on the day[:,] ([\d,]+) "
                        r"community deaths[^)]*?and ([\d,]+) deaths? in "
                        r"(?:a )?treatment centres?\)", seg)
        md4 = re.search(r"with ([\d,]+) confirmed deaths? on the day \(all \d+ "
                        r"community deaths", seg)
        md2 = re.search(r"with ([\d,]+) confirmed deaths? on the day \(([\d,]+) "
                        r"deaths? in (?:a )?treatment centres?\)", seg)
        e_ = per.setdefault(d, {}).setdefault(loc, {})
        if md4:
            e_["d"] = n(md4.group(1)); e_["c"] = n(md4.group(1)); e_["t"] = 0
        elif md:
            e_["d"] = n(md.group(1)); e_["c"] = n(md.group(2))
            e_["t"] = n(md.group(3)) if md.group(3) else 0
        elif md3:
            e_["d"] = n(md3.group(1)); e_["c"] = n(md3.group(2)); e_["t"] = n(md3.group(3))
        elif md2:
            e_["d"] = n(md2.group(1)); e_["c"] = 0; e_["t"] = n(md2.group(1))
        elif "no confirmed death reported on the day" in seg:
            e_["d"] = 0; e_["c"] = 0; e_["t"] = 0
    weeks = []
    for k in range(6):
        e = anchor - datetime.timedelta(days=7 * k)
        tot = com = nd = 0
        for i in range(7):
            dd = e - datetime.timedelta(days=i)
            if dd in per:
                day_d = sum(x.get("d", 0) for x in per[dd].values())
                day_c = sum(x.get("c", 0) for x in per[dd].values())
                if day_d:
                    tot += day_d; com += day_c; nd += 1
        weeks.append({"week_end": str(e), "days_parsed": nd, "deaths": tot,
                      "community": com, "share": com / tot if tot else None})
    post = {}
    for dd in (datetime.date(2026, 12, 26), datetime.date(2026, 12, 27)):
        if dd in per:
            post[str(dd)] = {"deaths": sum(x.get("d", 0) for x in per[dd].values()),
                             "community": sum(x.get("c", 0) for x in per[dd].values())}
    return {"weeks": weeks, "post_anchor_days": post}


def score_record(cases, deaths):
    rows = []
    for path in sorted(glob.glob(os.path.join(ROOT, "forecasts/numbers/*_full*.csv"))):
        name = os.path.basename(path)
        for r in csv.DictReader(open(path)):
            if r["type"] != "new":
                continue
            a = D.fromisoformat(r["anchor_date"])
            hd = D.fromisoformat(r["horizon_date"])
            src = cases if r["metric"] == "cases" else deaths
            base = a if r["horizon"] == "+1" else hd - datetime.timedelta(days=7)
            if base not in src or hd not in src:
                continue
            obs = src[hd] - src[base]
            med = float(r["median"])
            full = [("lo90", 5), ("lo80", 10), ("lo70", 15), ("lo60", 20), ("lo50", 25),
                    ("lo40", 30), ("lo30", 35), ("lo20", 40), ("lo10", 45), ("median", 50),
                    ("hi10", 55), ("hi20", 60), ("hi30", 65), ("hi40", 70), ("hi50", 75),
                    ("hi60", 80), ("hi70", 85), ("hi80", 90), ("hi90", 95)]
            qs = [(k, p) for k, p in full if k in r and r[k] != ""]
            vals = [(float(r[k]), p) for k, p in qs]
            if obs <= vals[0][0]:
                pit = 5.0
            elif obs >= vals[-1][0]:
                pit = 95.0
            else:
                pit = None
                for i in range(len(vals) - 1):
                    if vals[i][0] <= obs <= vals[i + 1][0]:
                        lo, hi = vals[i], vals[i + 1]
                        f = 0 if hi[0] == lo[0] else (obs - lo[0]) / (hi[0] - lo[0])
                        pit = lo[1] + f * (hi[1] - lo[1])
                        break
            rows.append({"file": name, "forecast_date": r["forecast_date"],
                         "metric": r["metric"], "horizon": r["horizon"],
                         "horizon_date": r["horizon_date"], "observed": obs,
                         "median": med,
                         "log_ratio": (math.log(obs / med) if (obs > 0 and med > 0) else None),
                         "pit": pit,
                         "in50": float(r["lo50"]) <= obs <= float(r["hi50"]),
                         "in90": float(r["lo90"]) <= obs <= float(r["hi90"])})
    summ = {}
    for m in ("cases", "deaths"):
        for h in ("+1", "+2", "+3", "+4"):
            sel = [x for x in rows if x["metric"] == m and x["horizon"] == h
                   and x["log_ratio"] is not None]
            if not sel:
                continue
            e = [x["log_ratio"] for x in sel]
            rec = e[-8:] if h == "+1" else e[-5:]
            summ["%s%s" % (m, h)] = {
                "n": len(e),
                "rms_all": math.sqrt(sum(x * x for x in e) / len(e)),
                "rms_recent": math.sqrt(sum(x * x for x in rec) / len(rec)),
                "n_recent": len(rec),
                "bias_all": sum(e) / len(e), "bias_recent": sum(rec) / len(rec),
                "cover50": sum(1 for x in sel if x["in50"]) / len(sel),
                "cover90": sum(1 for x in sel if x["in90"]) / len(sel)}
    return {"rows": rows, "summary": summ,
            "cover50_overall": sum(1 for x in rows if x["in50"]) / len(rows),
            "cover90_overall": sum(1 for x in rows if x["in90"]) / len(rows),
            "n_rows": len(rows)}


if __name__ == "__main__":
    f = main()
    print("anchor", f["anchor_date"], f["anchor_cases"], f["anchor_deaths"])
    print("obs checks", json.dumps(f["observed_after_anchor"]["checks"], indent=1))
    print("blocks cases", [b["cases"] for b in f["blocks"]][:10])
    print("blocks deaths", [b["deaths"] for b in f["blocks"]][:10])
    print("kappa", [round(k, 4) for k in f["kappa"]["blocks_newest_first"][:10]])
    print("rate", f["rate"]["mean_rhat_per_week"], "->", f["rate"]["carried_rate_per_week"])
    print("level_raw", f["level"]["level_raw"], "sigma", f["level"]["SIGMA_LEVEL"])
    print("kappa rule", f["kappa"]["selected_rule"], f["kappa"]["KAPPA"])
    print("rate backtest winner", f["rate_backtest"]["winner"])
    print("cond reversion ratio_now", f["conditional_reversion"]["cases"]["ratio_now"],
          "triggered", f["conditional_reversion"]["cases"]["triggered"])
    print("post-anchor reg cases", {k: f["post_anchor_regression"]["cases"][k]
                                    for k in ("n", "slope", "se_slope", "r2", "shrink_weight")})
    print("post-anchor reg deaths", {k: f["post_anchor_regression"]["deaths"][k]
                                     for k in ("n", "slope", "se_slope", "r2", "shrink_weight")})
    print("post_anchor_now", json.dumps(f["post_anchor_now"], indent=1))
