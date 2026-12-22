#!/usr/bin/env python3 -I
"""
Three checks that could have overturned this round's level judgement, plus the
day-of-week completion of the 2026-12-15 round's +1 horizon (2026-12-20), which
the series does not yet cover.

Writes reasoning/code/2026-12-22_numbers-forecast-full_ratecheck.json
"""
import csv, json, math, os, datetime, statistics

ROOT  = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FRAME = os.path.join(ROOT, "reasoning/code/2026-12-22_numbers-forecast-full_frame.json")
OUT   = os.path.join(ROOT, "reasoning/code/2026-12-22_numbers-forecast-full_ratecheck.json")
D = datetime.date

LEVEL_LAMBDA = 0.50
LEVEL_BLOCKS = 6
REVERSION_THRESHOLD = 0.96   # "the last block is well below the fitted level"


def ewma(vals, lam=LEVEL_LAMBDA):
    w = [lam ** (i + 1) for i in range(len(vals))]
    s = sum(w)
    return math.exp(sum(math.log(v) * wi / s for v, wi in zip(vals, w)))


def main():
    f = json.load(open(FRAME))
    out = {}

    cv = [b["cases"] for b in f["blocks"]]
    dv = [b["deaths"] for b in f["blocks"]]

    # ---- 1. conditional mean reversion ------------------------------------
    # Over the whole record: when the newest block sits well BELOW the EWMA of
    # the six blocks before it, does the next block come back up to the EWMA or
    # stay at the newest block?  The anchor block of this round is 0.878 of its
    # own EWMA, so this conditional sub-sample is the relevant one.
    def conditional(vals):
        rows = []
        for i in range(len(vals)):
            hist = vals[i + 1:]                 # strictly older than block i
            if len(hist) < LEVEL_BLOCKS + 1:
                continue
            lvl_before = ewma(hist[1:1 + LEVEL_BLOCKS])
            last = hist[0]
            rows.append({"block_end": f["blocks"][i]["end"], "last": last,
                         "ewma_before": lvl_before, "last_over_ewma": last / lvl_before,
                         "observed_next": vals[i],
                         "err_ewma": math.log(vals[i] / ewma(hist[:LEVEL_BLOCKS])),
                         "err_persist": math.log(vals[i] / last)})
        low = [r for r in rows if r["last_over_ewma"] < REVERSION_THRESHOLD]
        def rms(rs, k):
            return math.sqrt(sum(r[k] ** 2 for r in rs) / len(rs)) if rs else None
        def bias(rs, k):
            return sum(r[k] for r in rs) / len(rs) if rs else None
        b = bias(low, "err_ewma")
        n = len(low)
        sd = (statistics.pstdev([r["err_ewma"] for r in low]) * math.sqrt(n / (n - 1))
              if n > 1 else None)
        se = sd / math.sqrt(n) if sd else None
        # shrinkage weight: how much of the measured conditional bias survives
        # once its own sampling error is priced in.  w = b^2 / (b^2 + se^2).
        w = (b * b) / (b * b + se * se) if (b is not None and se) else 0.0
        return {"n_all": len(rows), "n_low": n,
                "all_rms_ewma": rms(rows, "err_ewma"),
                "all_rms_persist": rms(rows, "err_persist"),
                "low_rms_ewma": rms(low, "err_ewma"),
                "low_rms_persist": rms(low, "err_persist"),
                "low_bias_ewma": b, "low_bias_persist": bias(low, "err_persist"),
                "low_sd_ewma": sd, "low_se_ewma": se,
                "shrink_weight": w, "adjust_factor": math.exp(w * b) if b else 1.0,
                "current_last_over_ewma": vals[0] / ewma(vals[1:1 + LEVEL_BLOCKS]),
                "low_rows": low}
    out["conditional_reversion"] = conditional(cv)
    out["conditional_reversion_deaths"] = conditional(dv)

    # ---- 2. the +1 block under simple alternatives ------------------------
    anchor = D.fromisoformat(f["anchor_date"])
    d1 = f["day1_observation"]
    days_total = f["horizons"][0]["days_from_anchor"]
    modelled_days = days_total - 1
    paces = {}
    cumc = {}
    with open(os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")) as fh:
        for r in csv.DictReader(fh):
            if r["national_cumulative_confirmed_cases"]:
                cumc[D.fromisoformat(r["date"])] = (
                    int(r["national_cumulative_confirmed_cases"]),
                    int(r["national_cumulative_confirmed_deaths"]))
    for n in (7, 14, 21, 28):
        s = anchor - datetime.timedelta(days=n)
        if s in cumc:
            paces["pace_%dd" % n] = {
                "cases_per_day": (cumc[anchor][0] - cumc[s][0]) / n,
                "deaths_per_day": (cumc[anchor][1] - cumc[s][1]) / n}
    # include the 19 December day in an 8/15/22/29-day pace
    for n in (8, 15, 22, 29):
        s = anchor - datetime.timedelta(days=n - 1)
        if s in cumc:
            paces["pace_%dd_incl_19dec" % n] = {
                "cases_per_day": (d1["cum_cases"] - cumc[s][0]) / n,
                "deaths_per_day": (d1["cum_deaths"] - cumc[s][1]) / n}
    lvl = f["level"]["level"]
    alt = {k: {"plus1_cases": d1["new_cases"] + v["cases_per_day"] * modelled_days,
               "plus1_deaths": d1["new_deaths"] + v["deaths_per_day"] * modelled_days}
           for k, v in paces.items()}
    alt["ewma_level"] = {"plus1_cases": d1["new_cases"] + lvl / 7 * modelled_days,
                         "plus1_deaths": None}
    out["plus1_alternatives"] = {"paces": paces, "implied_plus1": alt,
                                 "modelled_days": modelled_days,
                                 "total_days": days_total}

    # ---- 3. the 2026-12-15 round's +1 horizon, day-of-week completed -------
    prev = os.path.join(ROOT, "forecasts/numbers/2026-12-15_full.csv")
    pub = {}
    for r in csv.DictReader(open(prev)):
        if r["type"] == "new" and r["horizon"] == "+1":
            pub[r["metric"]] = r
    a = D(2026, 12, 12)
    obs_to_19 = {"cases": d1["cum_cases"] - cumc[a][0],
                 "deaths": d1["cum_deaths"] - cumc[a][1]}
    # the missing day is Sunday 20 December
    fac = f["dow"]["factors_sun_first"][0]
    dow_d = deaths_dow_sunday(cumc, anchor, f["dow"]["window_days"])
    est = {"cases": obs_to_19["cases"] + obs_to_19["cases"] / 7.0 * fac,
           "deaths": obs_to_19["deaths"] + obs_to_19["deaths"] / 7.0 * dow_d}
    scored = {}
    for m in ("cases", "deaths"):
        r = pub[m]
        qs = [("lo90", 5), ("lo80", 10), ("lo70", 15), ("lo60", 20), ("lo50", 25),
              ("lo40", 30), ("lo30", 35), ("lo20", 40), ("lo10", 45), ("median", 50),
              ("hi10", 55), ("hi20", 60), ("hi30", 65), ("hi40", 70), ("hi50", 75),
              ("hi60", 80), ("hi70", 85), ("hi80", 90), ("hi90", 95)]
        vals = [(float(r[k]), p) for k, p in qs]
        x = est[m]
        pit = 95.0 if x >= vals[-1][0] else (5.0 if x <= vals[0][0] else None)
        if pit is None:
            for i in range(len(vals) - 1):
                if vals[i][0] <= x <= vals[i + 1][0]:
                    lo, hi = vals[i], vals[i + 1]
                    pit = lo[1] + (x - lo[0]) / (hi[0] - lo[0]) * (hi[1] - lo[1])
                    break
        scored[m] = {"observed_13_to_19_dec": obs_to_19[m],
                     "sunday_factor": fac if m == "cases" else dow_d,
                     "completed_8day_block": x,
                     "published_median": float(r["median"]),
                     "log_ratio": math.log(x / float(r["median"])),
                     "pit": pit,
                     "in50": float(r["lo50"]) <= x <= float(r["hi50"]),
                     "in70": float(r["lo70"]) <= x <= float(r["hi70"]),
                     "in90": float(r["lo90"]) <= x <= float(r["hi90"])}
    out["prior_round_plus1_completed"] = scored

    # ---- 4. kappa: does the raise of the 2026-12-15 round survive? --------
    out["kappa_history"] = {
        "last_12_blocks": f["kappa"]["blocks_newest_first"][:12],
        "kappa_used_2026_12_15": 0.60788,
        "kappa_used_now": f["kappa"]["KAPPA"],
        "rule_now": f["kappa"]["selected_rule"],
        "ratio": f["kappa"]["KAPPA"] / 0.60788,
    }

    json.dump(out, open(OUT, "w"), indent=1, default=str)
    for k in ("conditional_reversion", "conditional_reversion_deaths"):
        c = out[k]
        print(k, "n_low=%d last/ewma=%.4f bias_ewma=%+.4f se=%.4f w=%.3f adj=%.4f "
                 "| rms ewma %.4f persist %.4f (all: %.4f / %.4f)" % (
              c["n_low"], c["current_last_over_ewma"], c["low_bias_ewma"],
              c["low_se_ewma"], c["shrink_weight"], c["adjust_factor"],
              c["low_rms_ewma"], c["low_rms_persist"],
              c["all_rms_ewma"], c["all_rms_persist"]))
    print()
    print("plus1 alternatives:")
    for k, v in out["plus1_alternatives"]["implied_plus1"].items():
        print("  %-24s cases %s deaths %s" % (
            k, round(v["plus1_cases"], 1),
            round(v["plus1_deaths"], 1) if v["plus1_deaths"] else "-"))
    print()
    print("prior round +1 completed:", json.dumps(scored, indent=1))
    print("kappa:", out["kappa_history"])


def deaths_dow_sunday(cumc, anchor, window):
    """Sunday factor for the DEATHS series over the same window."""
    vals = {i: [] for i in range(7)}
    cur = anchor - datetime.timedelta(days=window - 1)
    while cur <= anchor:
        p = cur - datetime.timedelta(days=1)
        if cur in cumc and p in cumc:
            vals[cur.weekday()].append(cumc[cur][1] - cumc[p][1])
        cur += datetime.timedelta(days=1)
    means = {i: statistics.mean(v) for i, v in vals.items() if v}
    gm = sum(means.values()) / len(means)
    return means[6] / gm


if __name__ == "__main__":
    main()
