#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q14_pack_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Simulate the landing script's pack() on the freeze's blob sizes: argv[1] = `git ls-tree -r -l` output,
argv[2] = the branch's changed paths, argv[3] = max bytes. Uses blob sizes (equal to HEAD's file sizes in a clean
tree). Prints group count, the largest group, files over the cap and the last group."""
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
sizes = {}
for ln in Path(sys.argv[1]).read_text().split("\n"):
    if not ln:
        continue
    meta, path = ln.split("\t", 1)
    parts = meta.split()
    sizes[path] = int(parts[3])
sizes[LEDGER] = int(sys.argv[4]) if len(sys.argv) > 4 else 0
files = [p for p in Path(sys.argv[2]).read_text().split("\n") if p]
cap = int(sys.argv[3])
missing = [f for f in files if f not in sizes]
rest = sorted(f for f in files if f != LEDGER)
groups, cur, size = [], [], 0
for f in rest:
    n = sizes.get(f, 0)
    if cur and size + n > cap:
        groups.append((cur, size))
        cur, size = [], 0
    cur.append(f)
    size += n
if cur:
    groups.append((cur, size))
if LEDGER in files:
    groups.append(([LEDGER], sizes[LEDGER]))
print("files", len(files), "missing sizes", len(missing), missing[:3])
print("groups", len(groups), "largest non-ledger group bytes", max(s for g, s in groups[:-1]))
print("over cap (non-ledger):", [(f, sizes[f]) for f in rest if sizes.get(f, 0) > cap])
print("last group:", groups[-1][0], groups[-1][1])
print("total bytes", sum(sizes.get(f, 0) for f in files))
