#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'reloc/dump_rows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print each relocation row: index, status, file, old, rev, new, and its context (trimmed)."""
import json
import sys
from pathlib import Path

rows = [json.loads(x) for x in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if x.strip()]
for i, r in enumerate(rows, 1):
    old = "-".join(str(x) for x in r["old"]) if r["old"][0] != r["old"][1] else str(r["old"][0])
    new = r.get("new")
    new = ("-".join(str(x) for x in new) if new[0] != new[1] else str(new[0])) if new else ""
    print(f"{i:3d} {r['status']:<9} {str(r.get('file')):<28} {old:<11} rev={r['rev']:<9} new={new:<11} | {r['context'][:230]}")
