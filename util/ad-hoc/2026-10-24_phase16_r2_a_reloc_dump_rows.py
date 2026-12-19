#!/usr/bin/env python
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'reloc/dump_rows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (reloc fork): dump the relocation JSONL rows with index, tallies by status and by file."""
import json
import sys
from collections import Counter
from pathlib import Path

path = Path(sys.argv[1])
rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
print("rows:", len(rows))
print("by status:", dict(sorted(Counter(r["status"] for r in rows).items())))
print("by file:", dict(sorted(Counter(str(r.get("file")) for r in rows).items())))
print("by rev:", dict(sorted(Counter(str(r.get("rev")) for r in rows).items())))
print("by (file,status):")
for k, v in sorted(Counter((str(r.get("file")), r["status"]) for r in rows).items()):
    print("   ", k, v)
mode = sys.argv[2] if len(sys.argv) > 2 else "all"
for i, r in enumerate(rows):
    if mode != "all" and r["status"] != mode:
        continue
    print(f"[{i:3d}] {r['status']:9s} {str(r.get('file')):40s} old={r['old']} rev={r.get('rev')} new={r.get('new')} path={r.get('path')}")
    print(f"       ctx: {r['context']}")
