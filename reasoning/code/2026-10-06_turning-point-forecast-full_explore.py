#!/usr/bin/env python3
"""Read-only exploration of the in-repo evidence for the 2026-10-06 turning-point round.

Prints (a) the DRC national daily series with per-report increments and 7-day rolling
sums, (b) an inventory of the qualitative summary JSONs restricted to records whose
newest underlying report is on/after a cut date.  No outputs are written.
"""
import csv, json, datetime as dt, re, sys, os

ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
SERIES = os.path.join(ROOT, "data/processed/DRC_numerical_data_daily.csv")


def load_series():
    rows = list(csv.DictReader(open(SERIES)))
    out = {}
    for r in rows:
        d = dt.date.fromisoformat(r["date"])
        out[d] = {k: (int(v) if v not in ("", None) else None) for k, v in r.items()
                  if k not in ("nom", "date")}
    return out


def newest_report_date(rec):
    """Max ISO date token found anywhere in a summary record (report_history etc.)."""
    toks = re.findall(r"20\d\d-\d\d-\d\d", json.dumps(rec, ensure_ascii=False))
    return max(toks) if toks else ""


def main():
    cut = sys.argv[1] if len(sys.argv) > 1 else "2026-09-27"
    S = load_series()
    ks = sorted(S)
    print(f"series rows={len(ks)}  {ks[0]} -> {ks[-1]}")
    print("\ndate        dow  cumC  cumD  newC newD  roll7C roll7D  isol")
    for i, d in enumerate(ks):
        if d < dt.date(2026, 8, 1):
            continue
        c, de = S[d]["national_cumulative_confirmed_cases"], S[d]["national_cumulative_confirmed_deaths"]
        p = ks[i - 1]
        nc = (c - S[p]["national_cumulative_confirmed_cases"]) if c and S[p]["national_cumulative_confirmed_cases"] else None
        nd = (de - S[p]["national_cumulative_confirmed_deaths"]) if de and S[p]["national_cumulative_confirmed_deaths"] else None
        d7 = d - dt.timedelta(days=7)
        r7c = r7d = None
        if d7 in S and c and S[d7]["national_cumulative_confirmed_cases"]:
            r7c = c - S[d7]["national_cumulative_confirmed_cases"]
            r7d = de - S[d7]["national_cumulative_confirmed_deaths"]
        iso = S[d]["national_suspected_cases_in_isolation"]
        print(f"{d} {d.strftime('%a')}  {c}  {de}  {nc}  {nd}   {r7c}  {r7d}   {iso}")

    for f, keyfield in [("data/context-summaries/context_summary.json", "context_description"),
                        ("data/spread-summaries/spread_summary.json", "spread_description"),
                        ("data/npi-summaries/npi_summary.json", "npi_description"),
                        ("data/pharma-summaries/pharma_summary.json", "pharma_description")]:
        recs = json.load(open(os.path.join(ROOT, f)))
        fresh = [r for r in recs if newest_report_date(r) >= cut]
        print(f"\n\n########## {f}  n={len(recs)}  fresh(>= {cut})={len(fresh)}")
        for r in fresh:
            print("-" * 100)
            print("LOC:", r.get("location"), "| CAT:", r.get("category"),
                  "| newest:", newest_report_date(r))
            print(r.get(keyfield, "")[:4000])


if __name__ == "__main__":
    main()
