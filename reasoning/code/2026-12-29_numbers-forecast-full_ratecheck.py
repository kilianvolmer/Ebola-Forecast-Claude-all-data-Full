#!/usr/bin/env python3 -I
"""
Checks that could overturn the level / post-anchor judgement of the
2026-12-29 DRC reported-numbers round.

 1. Reconciliation lumps: for every reporting day in the series, compare the
    INSP national "new confirmed cases/deaths in the past 24 hours" sentence
    (data/spread-summaries/spread_summary.json) with the day-on-day change in
    the cumulative series.  How often, and how large, are the divergences?
    This both sizes artefact A2 and decides whether the 26 December +34 / +14
    jump should be stripped out of the post-anchor pace signal.
 2. The +1 block under simple pace alternatives.
 3. The 2026-12-22 round's +1 horizon, now fully observed, re-scored.
 4. Level estimator cluster.

Writes reasoning/code/2026-12-29_numbers-forecast-full_ratecheck.json
"""
import csv, json, math, os, re, datetime

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
SPREAD = os.path.join(ROOT, "data/spread-summaries/spread_summary.json")
FRAME  = os.path.join(ROOT, "reasoning/code/2026-12-29_numbers-forecast-full_frame.json")
OUT    = os.path.join(ROOT, "reasoning/code/2026-12-29_numbers-forecast-full_ratecheck.json")
D = datetime.date


def load_series():
    cases, deaths = {}, {}
    with open(SERIES) as fh:
        for r in csv.DictReader(fh):
            d = D.fromisoformat(r["date"])
            if r["national_cumulative_confirmed_cases"]:
                cases[d] = int(r["national_cumulative_confirmed_cases"])
            if r["national_cumulative_confirmed_deaths"]:
                deaths[d] = int(r["national_cumulative_confirmed_deaths"])
    return cases, deaths


def national_daily_stated():
    """The INSP national 'X new confirmed cases ... Y confirmed deaths' sentence
    for each reporting day, from the in-repo spread summary."""
    j = json.load(open(SPREAD))
    txt = [x for e in j if e.get("location") == "DRC"
           for k, x in e.items() if isinstance(x, str) and "situation report" in x][0]
    out = {}
    for seg in re.split(r"(?=INSP's situation report N°\d+ for the reporting day of )", txt):
        m = re.match(r"INSP's situation report N°(\d+) for the reporting day of "
                     r"(\d{1,2} \w+ 20\d\d)", seg)
        if not m:
            continue
        d = datetime.datetime.strptime(m.group(2), "%d %B %Y").date()
        body = seg[:1400]
        mc = re.search(r"(?:records|reports) ([\d,]+) new confirmed cases", body)
        md = re.search(r"([\d,]+) confirmed deaths? \(", body)
        mcum = re.search(r"(?:bringing the national cumulative total to|Cumulatively the "
                         r"country has recorded) ([\d,]+) confirmed cases and "
                         r"([\d,]+) confirmed deaths", body)
        if not mc:
            continue
        rec = {"new_cases": int(mc.group(1).replace(",", ""))}
        if md:
            rec["new_deaths"] = int(md.group(1).replace(",", ""))
        if mcum:
            rec["cum_cases"] = int(mcum.group(1).replace(",", ""))
            rec["cum_deaths"] = int(mcum.group(2).replace(",", ""))
        out[d] = rec
    return out


def main():
    cases, deaths = load_series()
    frame = json.load(open(FRAME))
    anchor = D.fromisoformat(frame["anchor_date"])
    res = {}

    # augment with the two recovered reporting days
    for k, v in frame["observed_after_anchor"]["days"].items():
        cases[D.fromisoformat(k)] = v["cum_cases"]
        deaths[D.fromisoformat(k)] = v["cum_deaths"]

    # ---------------------------------------------- 1. reconciliation lumps
    stated = national_daily_stated()
    rows = []
    for d in sorted(stated):
        p = d - datetime.timedelta(days=1)
        if d in cases and p in cases and "new_cases" in stated[d]:
            dc = cases[d] - cases[p]
            lump_c = dc - stated[d]["new_cases"]
            rec = {"date": str(d), "cum_delta_cases": dc,
                   "stated_new_cases": stated[d]["new_cases"], "lump_cases": lump_c}
            if d in deaths and p in deaths and "new_deaths" in stated[d]:
                dd = deaths[d] - deaths[p]
                rec.update({"cum_delta_deaths": dd,
                            "stated_new_deaths": stated[d]["new_deaths"],
                            "lump_deaths": dd - stated[d]["new_deaths"]})
            rows.append(rec)
    lumps = [r for r in rows if r["lump_cases"] != 0]
    big = [r for r in rows if abs(r["lump_cases"]) >= 10]
    recent = [r for r in rows if r["date"] >= "2026-10-01"]
    recent_lumps = [r for r in recent if r["lump_cases"] != 0]
    res["reconciliation_lumps"] = {
        "n_days_checked": len(rows),
        "n_nonzero": len(lumps),
        "n_abs_ge_10": len(big),
        "share_nonzero": len(lumps) / len(rows) if rows else None,
        "big_rows": big,
        "n_recent_days": len(recent), "n_recent_nonzero": len(recent_lumps),
        "recent_nonzero_rows": recent_lumps,
        "mean_abs_lump_cases": (sum(abs(r["lump_cases"]) for r in rows) / len(rows)
                                if rows else None),
        "sum_lump_cases_last_60d": sum(r["lump_cases"] for r in rows
                                       if r["date"] >= "2026-10-28"),
    }

    # ---------------------------------------------- 2. the +1 block alternatives
    aC, aD = frame["anchor_cases"], frame["anchor_deaths"]
    obs2_c = frame["observed_after_anchor"]["checks"]["observed_cases_2d"]
    obs2_d = frame["observed_after_anchor"]["checks"]["observed_deaths_2d"]
    blk_c = [b["cases"] for b in frame["blocks"]]
    blk_d = [b["deaths"] for b in frame["blocks"]]
    alts = {}
    def nine_day(weekly_c, weekly_d):
        return {"cases": obs2_c + weekly_c, "deaths": obs2_d + weekly_d}
    alts["anchor_block_pace"]  = nine_day(blk_c[0], blk_d[0])
    alts["ewma_level_raw"]     = nine_day(frame["level"]["level_raw"],
                                          frame["level"]["level_raw"] * frame["kappa"]["KAPPA"])
    alts["mean3_blocks"]       = nine_day(sum(blk_c[:3]) / 3, sum(blk_d[:3]) / 3)
    alts["mean6_blocks"]       = nine_day(sum(blk_c[:6]) / 6, sum(blk_d[:6]) / 6)
    alts["pace_14d"]           = nine_day(frame["level"]["other_level_estimators"]["pace_14d_weekly"],
                                          None if False else
                                          (deaths[anchor] - deaths[anchor - datetime.timedelta(days=14)]) * 0.5)
    alts["last9d_scaled"]      = nine_day((cases[D(2026,12,27)] - cases[D(2026,12,18)]) / 9 * 7,
                                          (deaths[D(2026,12,27)] - deaths[D(2026,12,18)]) / 9 * 7)
    alts["stated_new_pace_2d"] = nine_day(
        frame["observed_after_anchor"]["checks"]["stated_new_cases_2d"] / 2 * 7,
        frame["observed_after_anchor"]["checks"]["stated_new_deaths_2d"] / 2 * 7)
    res["plus1_alternatives"] = {k: {kk: round(vv, 1) for kk, vv in v.items()}
                                 for k, v in alts.items()}

    # ---------------------------------------------- 3. last round's +1, observed
    prev = os.path.join(ROOT, "forecasts/numbers/2026-12-22_full.csv")
    sc = []
    for r in csv.DictReader(open(prev)):
        if r["type"] != "new" or r["horizon"] != "+1":
            continue
        a = D.fromisoformat(r["anchor_date"]); hd = D.fromisoformat(r["horizon_date"])
        src = cases if r["metric"] == "cases" else deaths
        obs = src[hd] - src[a]
        sc.append({"metric": r["metric"], "observed": obs, "median": float(r["median"]),
                   "log_ratio": math.log(obs / float(r["median"])),
                   "lo50": float(r["lo50"]), "hi50": float(r["hi50"]),
                   "lo90": float(r["lo90"]), "hi90": float(r["hi90"]),
                   "in50": float(r["lo50"]) <= obs <= float(r["hi50"]),
                   "in90": float(r["lo90"]) <= obs <= float(r["hi90"])})
    # and the same block with the 26 Dec reconciliation lump removed
    lump_c = frame["observed_after_anchor"]["checks"]["lump_cases_26dec"]
    lump_d = frame["observed_after_anchor"]["checks"]["lump_deaths_26dec"]
    for s in sc:
        lu = lump_c if s["metric"] == "cases" else lump_d
        s["observed_ex_lump"] = s["observed"] - lu
        s["log_ratio_ex_lump"] = math.log(s["observed_ex_lump"] / s["median"])
    res["previous_round_plus1"] = sc

    # ---------------------------------------------- 4. level cluster
    res["level_cluster"] = frame["level"]["other_level_estimators"]
    res["level_raw"] = frame["level"]["level_raw"]

    # ---------------------------------------------- 5. post-anchor adjustment
    pr = frame["post_anchor_regression"]["cases"]
    prd = frame["post_anchor_regression"]["deaths"]
    pn = frame["post_anchor_now"]
    def adj(reg, x):
        w = reg["shrink_weight"]
        return math.exp(w * reg["slope"] * x)
    res["post_anchor_adjustment"] = {
        "cases_slope": pr["slope"], "cases_se": pr["se_slope"], "cases_r2": pr["r2"],
        "cases_shrink_w": pr["shrink_weight"], "n": pr["n"],
        "deaths_slope": prd["slope"], "deaths_se": prd["se_slope"],
        "deaths_r2": prd["r2"], "deaths_shrink_w": prd["shrink_weight"],
        "adj_cases_from_stated_new": adj(pr, pn["cases"]["x_stated_new"]),
        "adj_cases_from_cumulative": adj(pr, pn["cases"]["x_cumulative"]),
        "adj_deaths_from_stated_new": adj(prd, pn["deaths"]["x_stated_new"]),
        "adj_deaths_from_cumulative": adj(prd, pn["deaths"]["x_cumulative"]),
    }

    json.dump(res, open(OUT, "w"), indent=1, default=str)
    print("wrote", OUT)
    return res


if __name__ == "__main__":
    r = main()
    rl = r["reconciliation_lumps"]
    print("lump days: %d of %d nonzero (%.1f%%), %d with |lump|>=10"
          % (rl["n_nonzero"], rl["n_days_checked"], 100 * rl["share_nonzero"], rl["n_abs_ge_10"]))
    print("recent (since 1 Oct): %d of %d nonzero" % (rl["n_recent_nonzero"], rl["n_recent_days"]))
    for row in rl["big_rows"]:
        print("   ", row)
    print()
    print("plus1 alternatives:", json.dumps(r["plus1_alternatives"], indent=1))
    print("prev round +1:", json.dumps(r["previous_round_plus1"], indent=1))
    print("post-anchor adj:", json.dumps(r["post_anchor_adjustment"], indent=1))
