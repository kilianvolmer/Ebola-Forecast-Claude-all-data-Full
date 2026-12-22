#!/usr/bin/env python3 -I
"""
Frame + fit for the 2026-12-22 DRC reported-numbers forecast
(2026 Bundibugyo virus disease outbreak).

Builds, from the repository data only:
  * the anchor and the four Sunday horizons (per the pipeline runtime contract)
  * weekly blocks cut on the anchor weekday (Friday this round)
  * seven national rate estimators and the shrunken carried rate
  * the EWMA level and its derived standard error
  * the day-of-week factor table
  * kappa (confirmed deaths per confirmed case in the same block) and a
    walk-forward backtest of ten kappa estimators
  * a walk-forward backtest of rate estimators (how much trend to carry)
  * a walk-forward backtest of direct deaths projectors
  * the scored record of every previous published round -> width targets
Writes reasoning/code/2026-12-22_numbers-forecast-full_frame.json

Current-outbreak counts come only from
  data/processed/DRC_numerical_data_daily.csv                 (the series)
  data/processed/DRC_numerical_data_daily_metadata.json       (19 Dec fallback)
  data/spread-summaries/spread_summary.json                   (19 Dec sitrep line)
"""
import csv, json, math, os, re, datetime, glob

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
META   = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily_metadata.json")
SPREAD = os.path.join(ROOT, "data/spread-summaries/spread_summary.json")
OUT    = os.path.join(ROOT, "reasoning/code/2026-12-22_numbers-forecast-full_frame.json")

# ---------------------------------------------------------------- contract
FORECAST_DATE = datetime.date(2026, 12, 22)
CUTOFF        = "2026-12-22T00:58:00Z"

# ---------------------------------------------------------------- settings
LEVEL_BLOCKS  = 6      # blocks in the EWMA level
LEVEL_LAMBDA  = 0.50   # EWMA decay
RATE_SHRINK   = 0.15   # fraction of the mean estimated slope that is carried
DOW_WINDOW    = 35     # days used for the day-of-week factors
SAME_BLOCK_CENTRE_FRACTION = 0.40  # of treatment-centre deaths falling in-block
MIN_BACKTEST_HISTORY = 6   # blocks of history an estimator must have to be scored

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


def day1_observation(cases, deaths):
    """The 19 Dec 2026 reporting day, which the CSV carries with blank
    confirmed columns.  Recovered twice, in-repo, and checked for consistency."""
    # (a) the metadata fallback record for the 19 Dec sitrep
    meta = json.load(open(META))
    fb = meta["insp_fallback"]
    assert fb["date"] == "2026-12-19"
    meta_c = int(fb["values"]["national_cumulative_confirmed_cases"])
    meta_d = int(fb["values"]["national_cumulative_confirmed_deaths"])
    # (b) the INSP national sentence carried in the spread summary
    j = json.load(open(SPREAD))
    txt = [x for e in j if e.get("location") == "DRC"
           for k, x in e.items() if isinstance(x, str) and "situation report" in x][0]
    m = re.search(r"reporting day of 19 December 2026 records ([\d,]+) new confirmed "
                  r"cases nationally in the past 24 hours and ([\d,]+) confirmed deaths "
                  r"\(([\d,]+) community deaths[^)]*?and ([\d,]+) deaths in treatment "
                  r"centres\)[^.]*?cumulative national total to ([\d,]+) confirmed cases "
                  r"and ([\d,]+) confirmed deaths", txt)
    g = [int(x.replace(",", "")) for x in m.groups()]
    newC, newD, comm, etc, cumC, cumD = g
    a = D(2026, 12, 18)
    # consistency: the two in-repo routes and the CSV must agree
    checks = {
        "spread_new_cases": newC, "spread_new_deaths": newD,
        "spread_cum_cases": cumC, "spread_cum_deaths": cumD,
        "metadata_grid_cases": meta_c, "metadata_grid_deaths": meta_d,
        "csv_cum_cases_1218": cases[a], "csv_cum_deaths_1218": deaths[a],
        "agree_cases": cumC - cases[a] == newC == meta_c,
        "agree_deaths": cumD - deaths[a] == newD == meta_d,
    }
    return dict(date="2026-12-19", new_cases=newC, new_deaths=newD,
                community_deaths=comm, centre_deaths=etc,
                cum_cases=cumC, cum_deaths=cumD, checks=checks)


def blocks_ending(cum, end, n, step=7):
    """n consecutive `step`-day increments ending at `end` (newest first)."""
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
    """OLS slope of ln(value) on block index (per block), vals newest-first."""
    v = [x for x in vals if x and x > 0]
    n = len(v)
    if n < 2:
        return None
    xs = list(range(n - 1, -1, -1))          # oldest = 0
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
    """vals newest-first; older blocks detrended FORWARD at `rate` per block."""
    w = ewma_weights(len(vals), lam)
    tot, det = 0.0, []
    for j, (v, wj) in enumerate(zip(vals, w)):
        adj = math.log(v) - rate * j
        det.append({"j": j, "value": v, "ln": math.log(v), "detrended": adj, "weight": wj,
                    "contrib": adj * wj})
        tot += adj * wj
    return math.exp(tot), tot, det, w


def main():
    cases, deaths, rec, iso = load_series()
    days = sorted(cases)
    anchor = max(d for d in days if d <= FORECAST_DATE)
    assert anchor == D(2026, 12, 18), anchor
    aC, aD = cases[anchor], deaths[anchor]

    horizons = []
    d = FORECAST_DATE + datetime.timedelta(days=1)
    while len(horizons) < 4:
        if d.weekday() == 6:           # Sunday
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

    frame["day1_observation"] = day1_observation(cases, deaths)

    # ------------------------------------------------ weekly blocks, both metrics
    nb = 40
    cb = blocks_ending(cases, anchor, nb)
    db = blocks_ending(deaths, anchor, nb)
    # keep only the CONTIGUOUS run of blocks back from the anchor: a block whose
    # endpoints are not both reported breaks the weekly cut, and every estimator
    # below assumes evenly spaced blocks.
    pairs = []
    for c, d in zip(cb, db):
        if not (c and d):
            break
        pairs.append((c, d))
    frame["blocks"] = [{"end": c["end"], "start": c["start"],
                        "cases": c["value"], "deaths": d["value"],
                        "kappa": d["value"] / c["value"] if c["value"] else None}
                       for c, d in pairs]
    cvals = [b["cases"] for b in frame["blocks"]]
    dvals = [b["deaths"] for b in frame["blocks"]]
    kvals = [b["kappa"] for b in frame["blocks"]]
    frame["n_blocks"] = len(cvals)

    # ------------------------------------------------ rate estimators
    def pace(days_n):
        e0, e1, e2 = anchor, anchor - datetime.timedelta(days=days_n), \
                     anchor - datetime.timedelta(days=2 * days_n)
        if e1 in cases and e2 in cases:
            a_, b_ = cases[e0] - cases[e1], cases[e1] - cases[e2]
            if a_ > 0 and b_ > 0:
                return math.log(a_ / b_) / (days_n / 7.0), a_, b_
        return None, None, None

    ests = {}
    for n in (3, 4, 6, 8):
        ests["loglin_%d_blocks" % n] = loglin_slope(cvals[:n])
    pace_detail = {}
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
                      "ln_level": lnlvl, "level": lvl,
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
    # index 0 = Sunday for readability
    order = [6, 0, 1, 2, 3, 4, 5]
    frame["dow"] = {"window_days": DOW_WINDOW,
                    "window_start": str(start), "window_end": str(anchor),
                    "factors_sun_first": [means[i] / gm for i in order],
                    "n_sun_first": [len(dow_sum[i]) for i in order],
                    "labels": ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]}

    # ------------------------------------------------ kappa estimators + backtest
    def kappa_family(hist):
        """hist = kappas newest-first, strictly before the block predicted."""
        out = {}
        if len(hist) >= 1: out["last"] = hist[0]
        for n in (2, 3, 4, 6, 8):
            if len(hist) >= n: out["mean%d" % n] = sum(hist[:n]) / n
        if len(hist) >= 1: out["all"] = sum(hist) / len(hist)
        if len(hist) >= 2:
            w_ = ewma_weights(min(len(hist), 8), 0.35)
            h = hist[:len(w_)]
            out["ewma35"] = sum(a * b for a, b in zip(h, w_)) / sum(w_)
        return out

    def kappa_pooled(ci, di, n):
        if len(ci) >= n:
            return sum(di[:n]) / sum(ci[:n])
        return None

    scores = {}
    for i in range(len(kvals)):              # i = block being predicted (newest = 0)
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
    for k in ktab: ktab[k]["value_now"] = now.get(k)
    best_k = min(ktab, key=lambda k: ktab[k]["rms"])
    frame["kappa"] = {"blocks_newest_first": kvals, "backtest": ktab,
                      "selected_rule": best_k, "KAPPA": now[best_k],
                      "values_now": now}

    # ------------------------------------------------ rate backtest (trend carry)
    def project(hist_c, shrink, h, lam=LEVEL_LAMBDA, nb_=LEVEL_BLOCKS, mode="ewma"):
        """hist_c newest-first, strictly before the predicted block."""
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
        # damped growth over h blocks
        tot, rr = base, r
        v = base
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
                hist = cvals[i + h:]
                p = project(hist, shrink, h - 1, mode=mode)
                if p and p > 0:
                    errs[h].append(math.log(cvals[i] / p))
        allе = [e for h in errs for e in errs[h]]
        if not allе:
            continue
        rate_tab[name] = {"pooled_rms": math.sqrt(sum(e * e for e in allе) / len(allе)),
                          "n": len(allе),
                          "by_h": {h: (math.sqrt(sum(e * e for e in errs[h]) / len(errs[h]))
                                       if errs[h] else None) for h in errs}}
    frame["rate_backtest"] = {"table": rate_tab,
                              "winner": min(rate_tab, key=lambda k: rate_tab[k]["pooled_rms"])}

    # lag-1 autocorrelation of weekly log changes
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
        "ewma6_050": lambda h: sum(a * b for a, b in
                                   zip(h[:6], ewma_weights(6, 0.5))),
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

    # ------------------------------------------------ community-death share
    frame["community_share"] = community_share()

    # ------------------------------------------------ provincial weekly blocks
    frame["provincial"] = provincial_weekly(anchor)

    # ------------------------------------------------ isolation / recovered context
    def weekly_mean(series, end, k):
        out = []
        for j in range(k):
            e = end - datetime.timedelta(days=7 * j)
            vals_ = [series[e - datetime.timedelta(days=i)] for i in range(7)
                     if (e - datetime.timedelta(days=i)) in series]
            out.append({"week_end": str(e), "mean": sum(vals_) / len(vals_) if vals_ else None,
                        "n": len(vals_)})
        return out
    frame["isolation_pool"] = weekly_mean(iso, D(2026, 12, 19), 5)

    # ------------------------------------------------ score the published record
    frame["scored_record"] = score_record(cases, deaths)

    json.dump(frame, open(OUT, "w"), indent=1, default=str)
    print("wrote", OUT)
    return frame


def provincial_daily():
    """Daily new confirmed cases and deaths by province, parsed from the INSP
    provincial lines carried in data/spread-summaries/spread_summary.json."""
    j = json.load(open(SPREAD))
    provs = {"Ituri", "North Kivu", "Haut-Uele", "Tshopo", "South Kivu",
             "Bas Uele", "Bas-Uele", "Sud Ubangi", "Nord Ubangi"}
    per = {}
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
                seg = p[:1200]
                mc = re.search(r"records ([\d,]+) new confirmed cases? in " + re.escape(loc), seg)
                if not mc:
                    mc = re.search(r"records ([\d,]+) new confirmed cases? in ", seg)
                if mc:
                    per.setdefault(d, {})[loc] = int(mc.group(1).replace(",", ""))
                elif "notified no new confirmed case in the past 24 hours" in seg:
                    per.setdefault(d, {})[loc] = 0
    return per


def provincial_weekly(anchor, n_weeks=4):
    per = provincial_daily()
    weeks = []
    for k in range(n_weeks):
        e = anchor - datetime.timedelta(days=7 * k)
        tot = {}
        days = 0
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
    return {"weeks": weeks,
            "anchor_week_shares": weeks[0]["shares"],
            "day_2026_12_19": per.get(datetime.date(2026, 12, 19), {})}


def community_share():
    """National community vs treatment-centre confirmed deaths, by week, parsed
    from the provincial INSP lines carried in data/spread-summaries/."""
    j = json.load(open(SPREAD))
    provs = {"Ituri", "North Kivu", "Haut-Uele", "Tshopo", "South Kivu",
             "Bas Uele", "Bas-Uele", "Sud Ubangi", "Nord Ubangi"}
    per = {}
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
                seg = p[:1200]
                md = re.search(r"with ([\d,]+) confirmed deaths? on the day \(([\d,]+) "
                               r"community deaths[^)]*?(?:and ([\d,]+) deaths? in "
                               r"(?:a )?treatment centres?)?\)", seg)
                md2 = re.search(r"with ([\d,]+) confirmed deaths? on the day \(([\d,]+) "
                                r"deaths? in (?:a )?treatment centres?\)", seg)
                e_ = per.setdefault(d, {}).setdefault(loc, {})
                n = lambda s: int(s.replace(",", ""))
                if md:
                    e_["d"] = n(md.group(1)); e_["c"] = n(md.group(2))
                    e_["t"] = n(md.group(3)) if md.group(3) else 0
                elif md2:
                    e_["d"] = n(md2.group(1)); e_["c"] = 0; e_["t"] = n(md2.group(1))
                elif "no confirmed death reported on the day" in seg:
                    e_["d"] = 0; e_["c"] = 0; e_["t"] = 0
    weeks = []
    end = D(2026, 12, 18)
    for k in range(6):
        e = end - datetime.timedelta(days=7 * k)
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
    return weeks


def score_record(cases, deaths):
    """Every previously published round, scored against the realised series."""
    rows = []
    for path in sorted(glob.glob(os.path.join(ROOT, "forecasts/numbers/*_full*.csv"))):
        name = os.path.basename(path)
        for r in csv.DictReader(open(path)):
            if r["type"] != "new":
                continue
            a = D.fromisoformat(r["anchor_date"])
            hd = D.fromisoformat(r["horizon_date"])
            src = cases if r["metric"] == "cases" else deaths
            # `new` at +1 is the bridging interval from the anchor; at +2..+4 it
            # is the 7 days ending on the horizon date.
            base = a if r["horizon"] == "+1" else hd - datetime.timedelta(days=7)
            if base not in src or hd not in src:
                continue
            obs = src[hd] - src[base]
            med = float(r["median"])
            full = [("lo90", 5), ("lo80", 10), ("lo70", 15), ("lo60", 20), ("lo50", 25),
                    ("lo40", 30), ("lo30", 35), ("lo20", 40), ("lo10", 45), ("median", 50),
                    ("hi10", 55), ("hi20", 60), ("hi30", 65), ("hi40", 70), ("hi50", 75),
                    ("hi60", 80), ("hi70", 85), ("hi80", 90), ("hi90", 95)]
            # the first eight rounds published only median/lo50/hi50/lo90/hi90
            qs = [(k, p) for k, p in full if k in r and r[k] != ""]
            pit = None
            vals = [(float(r[k]), p) for k, p in qs]
            if obs <= vals[0][0]:
                pit = 5.0
            elif obs >= vals[-1][0]:
                pit = 95.0
            else:
                for i in range(len(vals) - 1):
                    if vals[i][0] <= obs <= vals[i + 1][0]:
                        lo, hi = vals[i], vals[i + 1]
                        f = 0 if hi[0] == lo[0] else (obs - lo[0]) / (hi[0] - lo[0])
                        pit = lo[1] + f * (hi[1] - lo[1])
                        break
            rows.append({"file": name, "forecast_date": r["forecast_date"],
                         "metric": r["metric"], "horizon": r["horizon"],
                         "horizon_date": r["horizon_date"], "observed": obs,
                         "median": med, "log_ratio": (math.log(obs / med) if (obs > 0 and med > 0) else None),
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
                "cover90": sum(1 for x in sel if x["in90"]) / len(sel),
            }
    return {"rows": rows, "summary": summ,
            "cover50_overall": sum(1 for x in rows if x["in50"]) / len(rows),
            "cover90_overall": sum(1 for x in rows if x["in90"]) / len(rows),
            "n_rows": len(rows)}


if __name__ == "__main__":
    f = main()
    print("anchor", f["anchor_date"], f["anchor_cases"], f["anchor_deaths"])
    print("blocks (cases, newest first)", [b["cases"] for b in f["blocks"]][:10])
    print("blocks (deaths)", [b["deaths"] for b in f["blocks"]][:10])
    print("kappa", [round(k, 4) for k in f["kappa"]["blocks_newest_first"][:10]])
    print("rate", f["rate"]["mean_rhat_per_week"], "->", f["rate"]["carried_rate_per_week"])
    print("level", f["level"]["level"], "sigma", f["level"]["SIGMA_LEVEL"])
    print("kappa rule", f["kappa"]["selected_rule"], f["kappa"]["KAPPA"])
    print("rate backtest winner", f["rate_backtest"]["winner"])
