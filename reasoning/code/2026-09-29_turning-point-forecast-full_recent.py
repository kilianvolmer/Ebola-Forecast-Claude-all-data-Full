#!/usr/bin/env python3
"""Pull the most recent narrative records out of the qualitative summaries.

Read-only. Prints, per summary file, records whose newest report_history entry is
dated on/after FROM, together with the record's description text.

usage: recent.py <context|spread|npi|pharma> [maxchars] [substring filter]
"""
import json
import sys

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FROM = "2026-09-21"
TO = "2026-09-29"

FILES = {
    "context": ("data/context-summaries/context_summary.json", "context_description"),
    "spread": ("data/spread-summaries/spread_summary.json", "spread_description"),
    "npi": ("data/npi-summaries/npi_summary.json", "npi_description"),
    "pharma": ("data/pharma-summaries/pharma_summary.json", "pharma_description"),
}

which = sys.argv[1] if len(sys.argv) > 1 else "context"
maxchars = int(sys.argv[2]) if len(sys.argv) > 2 else 1200
key_filter = sys.argv[3].lower() if len(sys.argv) > 3 else None

path, desc = FILES[which]
recs = json.load(open(f"{REPO}/{path}"))
print(f"# {which}: {len(recs)} records, filter={key_filter}")

for r in recs:
    hist = r.get("report_history") or []
    dates = [str(h.get("date_report", ""))[:10] for h in hist if isinstance(h, dict)]
    dates = [d for d in dates if d]
    newest = max(dates) if dates else ""
    if not (FROM <= newest <= TO):
        continue
    text = r.get(desc) or ""
    hay = (text + " " + str(r.get("location", "")) + " " + str(r.get("category", ""))).lower()
    if key_filter and key_filter not in hay:
        continue
    print("=" * 78)
    print(
        f"[newest={newest}] loc={r.get('location')} cat={r.get('category', '')} "
        f"status={r.get('status', '')} last_conf={r.get('last_confirmed_case_date', '')} "
        f"start={r.get('starting_date', '')} n_hist={len(hist)}"
    )
    print(text[-maxchars:] if len(text) > maxchars else text)
