#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'cmp_trees.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the files under two trees byte for byte (paths taken from the first tree, util/ skipped)."""
import hashlib
import sys
from pathlib import Path

a, b = Path(sys.argv[1]), Path(sys.argv[2])
skip = sys.argv[3:] if len(sys.argv) > 3 else ["util"]
n_same = n_diff = 0
for p in sorted(a.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(a)
    if rel.parts and rel.parts[0] in skip:
        continue
    q = b / rel
    if not q.exists():
        print(f"MISSING in b: {rel}")
        n_diff += 1
        continue
    da, db = p.read_bytes(), q.read_bytes()
    same = da == db
    n_same += same
    n_diff += not same
    print(f"{'IDENTICAL' if same else 'DIFFER'} {len(da):>8} {hashlib.sha256(da).hexdigest()[:12]} {rel}")
print(f"identical={n_same} differ={n_diff}")
