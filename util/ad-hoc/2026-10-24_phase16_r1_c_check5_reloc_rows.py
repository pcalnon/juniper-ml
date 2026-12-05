#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check5_reloc_rows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print every relocation row compactly, numbered, for a by-hand attribution review."""
import json
import sys

path = sys.argv[1]
width = int(sys.argv[2]) if len(sys.argv) > 2 else 150
with open(path, encoding="utf-8") as fh:
    for i, line in enumerate(fh, 1):
        r = json.loads(line)
        old = "-".join(str(x) for x in r["old"]) if r["old"][0] != r["old"][1] else str(r["old"][0])
        new = r.get("new")
        new = ("-".join(str(x) for x in new) if new and new[0] != new[1] else (str(new[0]) if new else "")) if new else ""
        ctx = r["context"]
        print(f"{i:3d} {r['status']:<9} {r['file']:<28} {old:>11} -> {new:<11} rev={r['rev']:<9} | {ctx[:width]}")
