#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'pack_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R32B: simulate util/ad-hoc/2026-09-24_push_phase9_signed_groups.py's pack() on a tree's blob sizes.

Usage: python3 pack_sim.py <ls-tree -r -l output> <branch paths file> [max_bytes]
Prints the number of groups, the largest non-ledger group, the largest single non-ledger file, and the ledger's raw
and base64 sizes.
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
lstree, paths_file = sys.argv[1], sys.argv[2]
max_bytes = int(sys.argv[3]) if len(sys.argv) > 3 else 250_000
size = {}
for ln in _p16_lines(lstree, encoding="utf-8"):
    meta, path = ln.rstrip("\n").split("\t", 1)
    parts = meta.split()
    size[path] = int(parts[3])
files = [p.strip() for p in _p16_lines(paths_file, encoding="utf-8") if p.strip()]
rest = sorted(f for f in files if f != LEDGER)
groups, cur, s = [], [], 0
for f in rest:
    n = size[f]
    if cur and s + n > max_bytes:
        groups.append((cur, s))
        cur, s = [], 0
    cur.append(f)
    s += n
if cur:
    groups.append((cur, s))
big = max(rest, key=lambda f: size[f])
print(f"files {len(files)}; non-ledger groups {len(groups)}; total groups {len(groups) + (1 if LEDGER in files else 0)}")
print(f"largest non-ledger group {max(g[1] for g in groups)} bytes ({max(len(g[0]) for g in groups)} files max)")
print(f"largest single non-ledger file {size[big]} bytes: {big}")
L = size[LEDGER]
print(f"ledger {L} bytes raw, {4 * ((L + 2) // 3)} bytes base64")
