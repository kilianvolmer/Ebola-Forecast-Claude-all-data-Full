#!/usr/bin/env python3
"""Read-only inventory of the qualitative summary JSONs: structure + newest records."""
import json
import os
import sys

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
FILES = [
    "data/context-summaries/context_summary.json",
    "data/context-summaries/screened_reports.json",
    "data/spread-summaries/spread_summary.json",
    "data/npi-summaries/npi_summary.json",
    "data/pharma-summaries/pharma_summary.json",
]


def walk_keys(o, prefix="", depth=0, out=None):
    if out is None:
        out = []
    if depth > 2:
        return out
    if isinstance(o, dict):
        for k, v in list(o.items())[:40]:
            out.append(f"{prefix}.{k} <{type(v).__name__}>")
            walk_keys(v, prefix + "." + k, depth + 1, out)
    elif isinstance(o, list):
        out.append(f"{prefix}[] len={len(o)}")
        if o:
            walk_keys(o[0], prefix + "[0]", depth + 1, out)
    return out


for f in FILES:
    p = os.path.join(REPO, f)
    d = json.load(open(p))
    print("=" * 78)
    print(f, f"({os.path.getsize(p)/1e3:.0f} kB)")
    for line in walk_keys(d)[:60]:
        print("   ", line)
