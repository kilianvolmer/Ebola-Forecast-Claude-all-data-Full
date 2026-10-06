#!/usr/bin/env python3
"""Print the TAIL (most recent narrative) of in-repo qualitative summary records whose
newest underlying report is on/after a cut date.  Read-only."""
import json, re, os, sys
ROOT = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FILES = [("data/context-summaries/context_summary.json", "context_description"),
         ("data/npi-summaries/npi_summary.json", "npi_description"),
         ("data/pharma-summaries/pharma_summary.json", "pharma_description"),
         ("data/spread-summaries/spread_summary.json", "spread_description")]

def newest(rec):
    t = re.findall(r"20\d\d-\d\d-\d\d", json.dumps(rec, ensure_ascii=False))
    return max(t) if t else ""

def main():
    cut = sys.argv[1] if len(sys.argv) > 1 else "2026-09-29"
    tail = int(sys.argv[2]) if len(sys.argv) > 2 else 2600
    only = sys.argv[3] if len(sys.argv) > 3 else None
    for f, kf in FILES:
        if only and only not in f:
            continue
        recs = json.load(open(os.path.join(ROOT, f)))
        fresh = [r for r in recs if newest(r) >= cut]
        print(f"\n########## {f}  fresh={len(fresh)}/{len(recs)}")
        for r in fresh:
            print("=" * 100)
            print("LOC:", r.get("location"), "| CAT:", r.get("category"),
                  "| STATUS:", r.get("status"), "| newest:", newest(r))
            txt = r.get(kf, "") or ""
            print(("...<<TAIL>>..." + txt[-tail:]) if len(txt) > tail else txt)

if __name__ == "__main__":
    main()
