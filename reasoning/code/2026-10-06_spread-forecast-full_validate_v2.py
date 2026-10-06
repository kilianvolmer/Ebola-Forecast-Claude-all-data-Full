#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Self-check for forecasts/spread/2026-10-06_full.csv.

Checks, in order:
  1. header matches the contract exactly
  2. 80 data rows = (9 neighbours + ANY_NEIGHBOUR) x 2 events x 4 horizons
  3. DRC never appears as a neighbour_country
  4. every probability is in [0,1] and written to exactly 3 decimals
  5. probabilities are NON-DECREASING across +1 -> +4 for every country/event
  6. local_transmission <= imported_case at every country/horizon
  7. max_i p_i <= ANY_NEIGHBOUR <= min(1, sum_i p_i) per event/horizon
  8. forecast_date / anchor_date / horizon_date / days_from_anchor are consistent
  9. anchor_date is the latest date <= cutoff on which the DRC series reports
     cumulative confirmed cases or deaths

Also re-derives the 80 probabilities from the model module and compares them to
the file, so a failure here means the CSV and the model have drifted apart.

Usage:  python3 reasoning/code/2026-10-06_spread-forecast-full_validate.py
Exit status 0 = all checks passed.
"""

import csv
import importlib.util
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir))
CSV_PATH = os.path.join(REPO, "forecasts", "spread", "2026-10-06_full.csv")
MODEL_PATH = os.path.join(HERE, "2026-10-06_spread-forecast-full_model.py")
DRC_CSV = os.path.join(REPO, "data", "processed", "DRC_numerical_data_daily.csv")

HEADER = ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
          "neighbour_country", "event", "horizon", "horizon_date", "probability"]
EVENTS = ["imported_case", "local_transmission"]
HORIZONS = ["+1", "+2", "+3", "+4"]
FORECAST_DATE = "2026-10-06"
CUTOFF = date(2026, 10, 6)
HORIZON_DATES = ["2026-10-11", "2026-10-18", "2026-10-25", "2026-11-01"]

failures = []


def check(cond, msg):
    if cond:
        print("  ok   %s" % msg)
    else:
        print("  FAIL %s" % msg)
        failures.append(msg)


def load_model():
    spec = importlib.util.spec_from_file_location("spread_model", MODEL_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.argv = [MODEL_PATH]            # keep argparse out of the way
    spec.loader.exec_module(mod)
    return mod


def main():
    with open(CSV_PATH, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader)
        rows = [r for r in reader]

    print("1-4. shape, membership and value range")
    check(header == HEADER, "header matches the contract")
    check(len(rows) == 80, "80 data rows (got %d)" % len(rows))

    rec = {}
    for r in rows:
        fd, ad, dfa, src, country, event, hz, hd, p = r
        rec[(country, event, hz)] = (float(p), p, ad, dfa, hd, fd, src)

    countries = sorted({r[4] for r in rows})
    check("DRC" not in countries, "DRC is not a neighbour_country row")
    check(len(countries) == 10, "10 distinct countries (got %d)" % len(countries))
    check("ANY_NEIGHBOUR" in countries, "ANY_NEIGHBOUR present")
    neighbours = [c for c in countries if c != "ANY_NEIGHBOUR"]

    ok_range = all(0.0 <= v[0] <= 1.0 for v in rec.values())
    ok_fmt = all(len(v[1].split(".")[1]) == 3 for v in rec.values())
    check(ok_range, "every probability in [0,1]")
    check(ok_fmt, "every probability written to 3 decimals")

    print("5. non-decreasing across +1 -> +4")
    mono = True
    for c in countries:
        for e in EVENTS:
            seq = [rec[(c, e, h)][0] for h in HORIZONS]
            if any(seq[i] > seq[i + 1] for i in range(3)):
                mono = False
                print("       %s / %s : %s" % (c, e, seq))
    check(mono, "cumulative probabilities never decrease")

    print("6. local_transmission <= imported_case")
    le = True
    for c in countries:
        for h in HORIZONS:
            if rec[(c, "local_transmission", h)][0] > rec[(c, "imported_case", h)][0]:
                le = False
                print("       %s / %s" % (c, h))
    check(le, "local <= imported at every country/horizon")

    print("7. ANY_NEIGHBOUR bounds")
    bounds = True
    for e in EVENTS:
        for h in HORIZONS:
            ps = [rec[(c, e, h)][0] for c in neighbours]
            any_p = rec[("ANY_NEIGHBOUR", e, h)][0]
            lo, hi = max(ps), min(1.0, sum(ps))
            if not (lo - 1e-12 <= any_p <= hi + 1e-12):
                bounds = False
                print("       %s %s: %.3f <= %.3f <= %.3f violated"
                      % (e, h, lo, any_p, hi))
    check(bounds, "max_i p_i <= ANY <= min(1, sum_i p_i) everywhere")

    print("8. dates and day offsets")
    anchor = {v[2] for v in rec.values()}
    check(anchor == {"2026-10-02"}, "anchor_date is 2026-10-02 on every row")
    check({v[5] for v in rec.values()} == {FORECAST_DATE},
          "forecast_date is %s on every row" % FORECAST_DATE)
    check({v[6] for v in rec.values()} == {"DRC"},
          "source_countries is DRC on every row")
    ad = date.fromisoformat("2026-10-02")
    offs = True
    for (c, e, h), v in rec.items():
        i = HORIZONS.index(h)
        if v[4] != HORIZON_DATES[i]:
            offs = False
        if int(v[3]) != (date.fromisoformat(HORIZON_DATES[i]) - ad).days:
            offs = False
    check(offs, "horizon_date and days_from_anchor consistent with the anchor")

    print("9. anchor is the latest reporting date <= cutoff in the DRC series")
    last = None
    with open(DRC_CSV, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = date.fromisoformat(r["date"])
            if d <= CUTOFF and (r["national_cumulative_confirmed_cases"].strip()
                                or r["national_cumulative_confirmed_deaths"].strip()):
                last = (d, r["national_cumulative_confirmed_cases"],
                        r["national_cumulative_confirmed_deaths"])
    check(last[0] == ad, "series anchor %s == CSV anchor %s" % (last[0], ad))
    print("       anchor values: %s cases / %s deaths" % (last[1], last[2]))

    print("10. CSV reproduces the model")
    try:
        mod = load_model()
        pi, pl, _ = mod.build()
        same = True
        for i, h in enumerate(HORIZONS):
            for c in countries:
                for e, tab in (("imported_case", pi), ("local_transmission", pl)):
                    want = "%.3f" % mod.round_floor(tab[c][i])
                    got = rec[(c, e, h)][1]
                    if want != got:
                        same = False
                        print("       %s %s %s: model %s, csv %s"
                              % (c, e, h, want, got))
        check(same, "every CSV value equals the model output")
    except Exception as exc:                      # noqa: BLE001
        check(False, "model re-run failed: %r" % (exc,))

    print()
    if failures:
        print("FAILED: %d check(s)" % len(failures))
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
