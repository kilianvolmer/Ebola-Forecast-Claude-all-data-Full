#!/usr/bin/env python3
"""
2026-11-17 numbers forecast (DRC, Bundibugyo virus disease 2026) -- STEP 1b: SCORE THE
PRIOR ROUNDS.

The generic scorer inside ..._fit.py projects a PARTIALLY observed block linearly onto
its full length.  For the 2026-11-03 round that is biased: the 2026-11-10 round's +1 block (Sun 8 Nov ->
Sun 15 Nov, 8 days, TWO Sundays) is observed only to Sat 14 Nov, the missing day
being 8 November -- a SUNDAY, much the heaviest reporting day in this series.  A linear
projection therefore understates the realised block.  This script re-scores the +1
horizon of every round with a day-of-week-aware completion, so the calibration lesson
taken into the 2026-11-17 round is not an artefact of the completion rule.

Reads  : data/processed/DRC_numerical_data_daily.csv
         reasoning/code/2026-12-15_numbers-forecast-full_frame.json   (dow factors)
         forecasts/numbers/*_full*.csv
Writes : reasoning/code/2026-12-15_numbers-forecast-full_scoreprior.json

Run: /usr/bin/python3 -I reasoning/code/2026-12-15_numbers-forecast-full_scoreprior.py
"""
import csv, json, math, os, glob
import datetime as dt

ROOT   = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")
FRAME  = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_frame.json")
OUT    = os.path.join(ROOT, "reasoning/code/2026-12-15_numbers-forecast-full_scoreprior.json")
CUTOFF = dt.date(2026, 12, 15)  # information cutoff; the series itself stops 2026-12-12

C, D = {}, {}
for r in csv.DictReader(open(SERIES)):
    if r["nom"] != "DRC":
        continue
    d = dt.date.fromisoformat(r["date"])
    if d > CUTOFF:
        continue
    if r["national_cumulative_confirmed_cases"]:
        C[d] = int(r["national_cumulative_confirmed_cases"])
    if r["national_cumulative_confirmed_deaths"]:
        D[d] = int(r["national_cumulative_confirmed_deaths"])

F = json.load(open(FRAME))
DOWF = F["dow_factor"]                     # index 0 = Sunday, mean ~1 over the 7 weekdays
_m = sum(DOWF) / 7.0
DOWF = [x / _m for x in DOWF]

QL = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]
QP = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]


def dow_complete(S, start_excl, end_incl):
    """Observed increment over (start_excl, end_incl], completed day-of-week-aware.

    Returns (value, observed_fraction_of_dow_weight, exact?).  `exact` is True when
    every day of the block is observed, in which case no completion is applied.
    """
    if start_excl not in S:
        return None, None, False
    if end_incl in S:
        return S[end_incl] - S[start_excl], 1.0, True
    last = max([k for k in S if start_excl < k < end_incl], default=None)
    if last is None:
        return None, None, False
    days = [start_excl + dt.timedelta(days=k + 1)
            for k in range((end_incl - start_excl).days)]
    w_all = sum(DOWF[(d.weekday() + 1) % 7] for d in days)
    w_obs = sum(DOWF[(d.weekday() + 1) % 7] for d in days if d <= last)
    if w_obs / w_all < 0.5:
        return None, None, False
    return (S[last] - S[start_excl]) * w_all / w_obs, w_obs / w_all, False


rows = []
for path in sorted(glob.glob(os.path.join(ROOT, "forecasts/numbers/*_full*.csv"))):
    for r in csv.DictReader(open(path)):
        if r["country"] != "DRC" or r["type"] != "new":
            continue
        S = C if r["metric"] == "cases" else D
        h = dt.date.fromisoformat(r["horizon_date"])
        prev = (dt.date.fromisoformat(r["anchor_date"]) if r["horizon"] == "+1"
                else h - dt.timedelta(days=7))
        obs, frac, exact = dow_complete(S, prev, h)
        if obs is None:
            continue
        # Rounds before 2026-09-29 published only median / lo50 / hi50 / lo90 / hi90;
        # the ladder is then built from the five columns that exist.
        if all(q in r for q in QL):
            qs, qp = [float(r[q]) for q in QL], QP
        else:
            qs = [float(r[q]) for q in ("lo90","lo50","median","hi50","hi90")]
            qp = [5, 25, 50, 75, 95]
        # percentile of the observation inside the published quantile ladder
        if obs <= qs[0]:
            pit = 0.0
        elif obs >= qs[-1]:
            pit = 100.0
        else:
            pit = 100.0
            for i in range(len(qs) - 1):
                if qs[i] <= obs <= qs[i + 1]:
                    span = qs[i + 1] - qs[i]
                    f = 0.0 if span <= 0 else (obs - qs[i]) / span
                    pit = qp[i] + f * (qp[i + 1] - qp[i])
                    break
        rows.append({"forecast_date": r["forecast_date"], "metric": r["metric"],
                     "horizon": r["horizon"], "horizon_date": r["horizon_date"],
                     "observed_dow_completed": round(obs, 1), "exact": exact,
                     "obs_weight_fraction": None if frac is None else round(frac, 4),
                     "median": float(r["median"]), "pit_percentile": round(pit, 1),
                     "log_ratio": math.log(obs / float(r["median"])),
                     "in50": float(r["lo50"]) <= obs <= float(r["hi50"]),
                     "in90": float(r["lo90"]) <= obs <= float(r["hi90"])})


def summ(sel):
    if not sel:
        return None
    n = len(sel); lr = [s["log_ratio"] for s in sel]
    return {"n": n,
            "cov50": round(sum(s["in50"] for s in sel) / n, 3),
            "cov90": round(sum(s["in90"] for s in sel) / n, 3),
            "mean_log_ratio": round(sum(lr) / n, 4),
            "rms_log_ratio": round(math.sqrt(sum(x * x for x in lr) / n), 4),
            "mean_pit": round(sum(s["pit_percentile"] for s in sel) / n, 1)}

fds = sorted({s["forecast_date"] for s in rows})
SUMMARY = {
    "h1_all":        summ([s for s in rows if s["horizon"] == "+1"]),
    "h1_exact_only": summ([s for s in rows if s["horizon"] == "+1" and s["exact"]]),
    "h1_last8":      summ([s for s in rows if s["horizon"] == "+1"
                           and s["forecast_date"] in fds[-8:]]),
    "h1_last4":      summ([s for s in rows if s["horizon"] == "+1"
                           and s["forecast_date"] in fds[-4:]]),
    "h1_cases_last8": summ([s for s in rows if s["horizon"] == "+1" and s["metric"] == "cases"
                            and s["forecast_date"] in fds[-8:]]),
    "h1_deaths_last8": summ([s for s in rows if s["horizon"] == "+1" and s["metric"] == "deaths"
                             and s["forecast_date"] in fds[-8:]]),
    "h2_last6":      summ([s for s in rows if s["horizon"] == "+2"
                           and s["forecast_date"] in fds[-6:]]),
    "h3_last6":      summ([s for s in rows if s["horizon"] == "+3"
                           and s["forecast_date"] in fds[-6:]]),
    "h4_last6":      summ([s for s in rows if s["horizon"] == "+4"
                           and s["forecast_date"] in fds[-6:]]),
    "round_2026-12-08": summ([s for s in rows if s["forecast_date"] == "2026-12-08"]),
    "round_2026-12-01": summ([s for s in rows if s["forecast_date"] == "2026-12-01"]),
    "round_2026-11-24": summ([s for s in rows if s["forecast_date"] == "2026-11-24"]),
    "round_2026-11-17": summ([s for s in rows if s["forecast_date"] == "2026-11-17"]),
    # ADDED THIS ROUND: the recent record split BY METRIC at every horizon.  kappa printed
    # its highest block of the whole series in the anchor week (0.6273) and its derived
    # random-walk sd more than doubled on the Saturday cut, so the deaths fan can no
    # longer be left to fall out of the case fan unchecked -- it is compared against the
    # deaths-only scored record in the model (WIDTH_DEATHS_CHECK).
    **{"%s_%s_last6" % (h, m): summ([s for s in rows if s["horizon"] == "+%s" % h[1]
                                     and s["metric"] == m
                                     and s["forecast_date"] in fds[-(8 if h == "h1" else 6):]])
       for h in ("h1", "h2", "h3", "h4") for m in ("cases", "deaths")},
}
json.dump({"generated_by": os.path.basename(__file__),
           "dow_factor_sun_first": [round(x, 4) for x in DOWF],
           "rows": rows, "summary": SUMMARY}, open(OUT, "w"), indent=1)

print("per-round +1 (day-of-week-completed):")
for fd in fds:
    sel = [s for s in rows if s["horizon"] == "+1" and s["forecast_date"] == fd]
    if not sel:
        continue
    print("  %s  %s" % (fd, "  ".join(
        "%s obs %7.1f med %7.1f pit %5.1f%s" % (s["metric"][:5], s["observed_dow_completed"],
                                                s["median"], s["pit_percentile"],
                                                "" if s["exact"] else "*")
        for s in sorted(sel, key=lambda x: x["metric"]))))
print("\n(* = block not fully observed; completed with day-of-week weights)")
print("\nsummary:")
for k, v in SUMMARY.items():
    if v:
        print("  %-18s n=%3d cov50 %.2f cov90 %.2f meanlog %+.4f rms %.4f meanPIT %.1f"
              % (k, v["n"], v["cov50"], v["cov90"], v["mean_log_ratio"],
                 v["rms_log_ratio"], v["mean_pit"]))
print("\nwrote", OUT)
