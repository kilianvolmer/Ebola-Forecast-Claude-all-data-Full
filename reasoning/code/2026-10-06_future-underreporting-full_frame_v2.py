#!/usr/bin/env python3
"""Frame builder for the 2026-10-06 DRC reporting-delay (backfill) nowcast.

Reads ONLY in-repo files. Emits the observed numbers quoted in the reasoning note.
"""
import csv
import datetime as dt
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
OUT = os.path.join(ROOT, "reasoning", "code",
                   "2026-10-06_future-underreporting-full_frame.json")

FORECAST_DATE = dt.date(2026, 10, 6)
CUTOFF = "2026-10-06T01:00Z"


# ---------------------------------------------------------------------------
# Per-SitRep national daily split, transcribed from the DRC country narrative of
# data/spread-summaries/spread_summary.json (INSP situation reports N°136-N°141).
# Only the three published national numbers are transcribed; the script then
# CHECKS them against DRC_numerical_data_daily.csv, so nothing here is taken on
# trust.  pm = community deaths confirmed by post-mortem swab (these are a
# SUBSET of the new confirmations); cte = confirmed deaths inside a treatment
# centre; pm + cte = "confirmed deaths of the day" = the daily rise of the
# national cumulative confirmed-death column.
SITREP_SPLIT = {
    # data day      sitrep  new_cases  pm   cte
    "2026-09-27": {"sitrep": 136, "cases": 49, "pm": 18, "cte": 5},
    "2026-09-28": {"sitrep": 137, "cases": 55, "pm": 17, "cte": 13},
    "2026-09-29": {"sitrep": 138, "cases": 53, "pm": 22, "cte": 6},
    "2026-09-30": {"sitrep": 139, "cases": 76, "pm": 28, "cte": 8},
    "2026-10-01": {"sitrep": 140, "cases": 76, "pm": 19, "cte": 5},
    "2026-10-02": {"sitrep": 141, "cases": 66, "pm": 22, "cte": 16},
}

# National samples analysed / positives, transcribed from the
# surveillance_data_quality record of data/context-summaries/context_summary.json
# (Africa CDC executive briefs + INSP situation reports).  Used for the
# laboratory-identity check (does the daily rise in confirmed cases EQUAL the
# number of samples testing positive that day?) and for the throughput /
# positivity trend that sets the harmonisation share q.
LAB_DAILY = {
    "2026-09-25": {"samples": 474, "positives": 43},
    "2026-09-26": {"samples": 422, "positives": 78},
    "2026-09-27": {"samples": 270, "positives": 49},
    "2026-09-28": {"samples": 380, "positives": 55},
    "2026-09-29": {"samples": 328, "positives": 53},
    "2026-09-30": {"samples": 474, "positives": 76},
    "2026-10-01": {"samples": 452, "positives": 76},
    "2026-10-02": {"samples": 323, "positives": 66},
}


def load():
    rows = []
    with open(SERIES) as fh:
        for r in csv.DictReader(fh):
            if r["nom"] != "DRC" or not r["date"]:
                continue
            if not r["national_cumulative_confirmed_cases"]:
                continue
            rows.append({
                "date": dt.date.fromisoformat(r["date"]),
                "cases": int(r["national_cumulative_confirmed_cases"]),
                "deaths": int(r["national_cumulative_confirmed_deaths"] or 0),
                "recovered": int(r["national_cumulative_recovered_cases"] or 0)
                if r["national_cumulative_recovered_cases"] else None,
            })
    rows.sort(key=lambda x: x["date"])
    return rows


def main():
    rows = load()
    anchor = rows[-1]
    anchor_date = anchor["date"]

    # current_week_ending = latest Sunday on or before forecast_date
    cwe = FORECAST_DATE - dt.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)

    by_date = {r["date"]: r for r in rows}

    def cum(d):
        """Cumulative value on data day d (carry last observation backwards is NOT used;
        returns None when the day is absent)."""
        return by_date.get(d)

    def inc(d0, d1, key):
        """Increment strictly after data day d0 up to and including d1."""
        a, b = by_date.get(d0), by_date.get(d1)
        if a is None or b is None:
            return None
        return b[key] - a[key]

    # ---- weekly totals by ISO week (Mon..Sun), on data-day index -------------
    weeks = []
    w = cwe
    while w >= dt.date(2026, 8, 2):
        start = w - dt.timedelta(days=6)
        prev = start - dt.timedelta(days=1)
        rec = {
            "week_ending": w.isoformat(),
            "iso_week": w.isocalendar()[1],
            "cases": inc(prev, w, "cases"),
            "deaths": inc(prev, w, "deaths"),
            "cases_mon_fri": inc(prev, w - dt.timedelta(days=2), "cases"),
            "deaths_mon_fri": inc(prev, w - dt.timedelta(days=2), "deaths"),
            "cases_mon_sat": inc(prev, w - dt.timedelta(days=1), "cases"),
            "deaths_mon_sat": inc(prev, w - dt.timedelta(days=1), "deaths"),
            "complete": (w in by_date),
        }
        weeks.append(rec)
        w -= dt.timedelta(days=7)
    weeks.reverse()

    # ---- daily increments ---------------------------------------------------
    daily = []
    for i in range(1, len(rows)):
        d0, d1 = rows[i - 1], rows[i]
        gap = (d1["date"] - d0["date"]).days
        daily.append({
            "date": d1["date"].isoformat(),
            "dow": d1["date"].strftime("%a"),
            "gap_days": gap,
            "d_cases": d1["cases"] - d0["cases"],
            "d_deaths": d1["deaths"] - d0["deaths"],
        })

    # ---- day-of-week shares over complete weeks (for truncation completion) --
    # share of the week's total announced on each weekday, over the last N complete weeks
    complete = [x for x in weeks if x["complete"] and x["cases"] is not None]
    dow_rows = []
    for rec in complete:
        we = dt.date.fromisoformat(rec["week_ending"])
        start = we - dt.timedelta(days=6)
        prev = start - dt.timedelta(days=1)
        ok = all((start + dt.timedelta(days=k)) in by_date for k in range(7)) and prev in by_date
        if not ok:
            continue
        day_c, day_d = [], []
        for k in range(7):
            d = start + dt.timedelta(days=k)
            p = d - dt.timedelta(days=1)
            day_c.append(by_date[d]["cases"] - by_date[p]["cases"])
            day_d.append(by_date[d]["deaths"] - by_date[p]["deaths"])
        dow_rows.append({
            "week_ending": rec["week_ending"],
            "cases_by_dow": day_c, "deaths_by_dow": day_d,
            "cases_tot": sum(day_c), "deaths_tot": sum(day_d),
        })

    # tail shares: fraction of a full week announced on Sat+Sun, and on Sun alone
    tail = {"sat_sun_cases": [], "sat_sun_deaths": [],
            "sun_cases": [], "sun_deaths": [],
            "mon_fri_cases": [], "mon_fri_deaths": []}
    for r in dow_rows:
        if r["cases_tot"]:
            tail["sat_sun_cases"].append((r["cases_by_dow"][5] + r["cases_by_dow"][6]) / r["cases_tot"])
            tail["sun_cases"].append(r["cases_by_dow"][6] / r["cases_tot"])
            tail["mon_fri_cases"].append(sum(r["cases_by_dow"][:5]) / r["cases_tot"])
        if r["deaths_tot"]:
            tail["sat_sun_deaths"].append((r["deaths_by_dow"][5] + r["deaths_by_dow"][6]) / r["deaths_tot"])
            tail["sun_deaths"].append(r["deaths_by_dow"][6] / r["deaths_tot"])
            tail["mon_fri_deaths"].append(sum(r["deaths_by_dow"][:5]) / r["deaths_tot"])

    def mean(xs):
        return sum(xs) / len(xs) if xs else None

    # ---- ex-post check of the 2026-09-29 vintage's W39 completion -----------
    w39_end = dt.date(2026, 9, 27)
    w39_prev = dt.date(2026, 9, 20)
    w39 = {
        "cases_actual_full_week": inc(w39_prev, w39_end, "cases"),
        "deaths_actual_full_week": inc(w39_prev, w39_end, "deaths"),
        "cases_mon_sat_known_at_0929": inc(w39_prev, dt.date(2026, 9, 26), "cases"),
        "deaths_mon_sat_known_at_0929": inc(w39_prev, dt.date(2026, 9, 26), "deaths"),
        "cases_projected_0929_vintage": 380.1,
        "deaths_projected_0929_vintage": 197.7,
    }

    # ---- backlog-dump screen -----------------------------------------------
    recent = [d for d in daily
              if dt.date.fromisoformat(d["date"]) >= dt.date(2026, 8, 1) and d["gap_days"] == 1]
    cs = [d["d_cases"] for d in recent]
    ds = [d["d_deaths"] for d in recent]

    def sd(xs):
        m = mean(xs)
        return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5

    # ---- SitRep split: reconcile against the processed series ---------------
    split_check = []
    for ds, rec in sorted(SITREP_SPLIT.items()):
        d = dt.date.fromisoformat(ds)
        p = d - dt.timedelta(days=1)
        if d not in by_date or p not in by_date:
            split_check.append({"date": ds, "status": "absent from series"})
            continue
        dc = by_date[d]["cases"] - by_date[p]["cases"]
        dd = by_date[d]["deaths"] - by_date[p]["deaths"]
        split_check.append({
            "date": ds, "sitrep": rec["sitrep"],
            "cases_narrative": rec["cases"], "cases_series": dc,
            "cases_match": rec["cases"] == dc,
            "deaths_narrative": rec["pm"] + rec["cte"], "deaths_series": dd,
            "deaths_match": rec["pm"] + rec["cte"] == dd,
            "pm": rec["pm"], "cte": rec["cte"],
        })
    assert all(x.get("cases_match", True) and x.get("deaths_match", True)
               for x in split_check), split_check

    # ---- laboratory-identity check: new confirmations == positives that day --
    lab_check = []
    for ds, rec in sorted(LAB_DAILY.items()):
        d = dt.date.fromisoformat(ds)
        p = d - dt.timedelta(days=1)
        if d not in by_date or p not in by_date:
            continue
        dc = by_date[d]["cases"] - by_date[p]["cases"]
        lab_check.append({"date": ds, "d_cases": dc, "positives": rec["positives"],
                          "samples": rec["samples"],
                          "positivity": round(rec["positives"] / rec["samples"], 4),
                          "match": dc == rec["positives"]})
    lab_identity = {"n": len(lab_check), "n_match": sum(x["match"] for x in lab_check)}

    # ---- cohort-week composition (the two mixture weights) ------------------
    cohort_start = cwe - dt.timedelta(days=6)
    coh = [r for ds, r in sorted(SITREP_SPLIT.items())
           if cohort_start <= dt.date.fromisoformat(ds) <= cwe]
    prev = [r for ds, r in sorted(SITREP_SPLIT.items())
            if dt.date.fromisoformat(ds) < cohort_start]
    def comp(recs):
        if not recs:
            return None
        c = sum(x["cases"] for x in recs)
        pm = sum(x["pm"] for x in recs)
        cte = sum(x["cte"] for x in recs)
        return {"cases": c, "pm": pm, "cte": cte, "deaths": pm + cte,
                "pm_share_of_confirmations": round(pm / c, 4) if c else None,
                "cte_share_of_deaths": round(cte / (pm + cte), 4) if pm + cte else None}

    composition = {
        "cohort_week_observed_days": comp(coh),
        "prior_days_observed": comp(prev),
    }

    frame = {
        "forecast_date": FORECAST_DATE.isoformat(),
        "information_cutoff": CUTOFF,
        "country": "DRC",
        "anchor_date": anchor_date.isoformat(),
        "anchor_cases": anchor["cases"],
        "anchor_deaths": anchor["deaths"],
        "anchor": {"cases": anchor["cases"], "deaths": anchor["deaths"]},
        "current_week_ending": cwe.isoformat(),
        "cohort_week_start": (cwe - dt.timedelta(days=6)).isoformat(),
        "iso_week": cwe.isocalendar()[1],
        "cohort_iso_week": cwe.isocalendar()[1],
        "horizon_week_endings": [(cwe + dt.timedelta(days=7 * k)).isoformat()
                                 for k in range(5)],
        "series_first_date": rows[0]["date"].isoformat(),
        "series_last_date": anchor_date.isoformat(),
        "n_rows": len(rows),
        "weeks": weeks,
        "daily_last_30": daily[-30:],
        "dow_rows": dow_rows[-8:],
        "tail_shares": {k: {"values": [round(x, 4) for x in v], "mean": mean(v)}
                        for k, v in tail.items()},
        "w39_expost": w39,
        "dump_screen": {
            "window": "2026-08-01..%s" % anchor_date.isoformat(),
            "cases_mean": mean(cs), "cases_sd": sd(cs),
            "cases_thresh_mean_plus_2sd": mean(cs) + 2 * sd(cs),
            "cases_max": max(cs),
            "deaths_mean": mean(ds), "deaths_sd": sd(ds),
            "deaths_thresh_mean_plus_2sd": mean(ds) + 2 * sd(ds),
            "deaths_max": max(ds),
        },
        "sitrep_split_check": split_check,
        "lab_identity_check": lab_check,
        "lab_identity": lab_identity,
        "composition": composition,
        "cohort_observed": {
            "days_present": [d.isoformat() for d in
                             [(cwe - dt.timedelta(days=6) + dt.timedelta(days=k))
                              for k in range(7)] if d in by_date],
            "cases_to_anchor": inc(cwe - dt.timedelta(days=7), anchor_date, "cases"),
            "deaths_to_anchor": inc(cwe - dt.timedelta(days=7), anchor_date, "deaths"),
            "anchor_offset_days_from_week_end": (cwe - anchor_date).days,
        },
    }

    with open(OUT, "w") as fh:
        json.dump(frame, fh, indent=2)

    print("anchor_date        :", frame["anchor_date"], frame["anchor_cases"], "/", frame["anchor_deaths"])
    print("current_week_ending:", frame["current_week_ending"], "ISO W%d" % frame["cohort_iso_week"])
    print("cohort window      :", frame["cohort_week_start"], "->", frame["current_week_ending"])
    print("anchor is", frame["cohort_observed"]["anchor_offset_days_from_week_end"],
          "days before current_week_ending")
    print()
    print("weekly totals (data-day index):")
    for w in frame["weeks"]:
        print("  W%-2d ending %s  cases %-5s deaths %-5s  Mon-Fri %-5s/%-5s  complete=%s"
              % (w["iso_week"], w["week_ending"], w["cases"], w["deaths"],
                 w["cases_mon_fri"], w["deaths_mon_fri"], w["complete"]))
    print()
    print("cohort-to-anchor   : cases", frame["cohort_observed"]["cases_to_anchor"],
          " deaths", frame["cohort_observed"]["deaths_to_anchor"])
    print()
    print("tail shares of a full week (complete weeks):")
    for k, v in frame["tail_shares"].items():
        print("  %-16s mean %.5f  %s" % (k, v["mean"], v["values"]))
    print()
    print("lab identity (new confirmations == positives that day): %d/%d"
          % (lab_identity["n_match"], lab_identity["n"]))
    for x in lab_check:
        print("   %s  dC %-4d positives %-4d samples %-4d positivity %.3f  %s"
              % (x["date"], x["d_cases"], x["positives"], x["samples"],
                 x["positivity"], "OK" if x["match"] else "MISMATCH"))
    print()
    print("composition:", json.dumps(composition, indent=1))
    print()
    print("W39 ex-post:", json.dumps(frame["w39_expost"]))
    print()
    print("dump screen:", json.dumps(frame["dump_screen"]))
    print()
    print("last 14 daily increments:")
    for d in frame["daily_last_30"][-14:]:
        print("  %s %s gap=%d  dC %-4d dD %-4d" % (d["date"], d["dow"], d["gap_days"],
                                                   d["d_cases"], d["d_deaths"]))
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
