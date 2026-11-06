#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q16_pack.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: replay the push script's pack() on bec1f529's blob sizes (from a saved
`git ls-tree -r -l bec1f529` listing) for the branch's paths (a saved name list), with its default
--max-bytes 250,000. Prints the group count, the largest group, the ledger's place and size, and
any single file over the cap.
Usage: q16_pack.py <ls-tree-l.txt> <branch_paths.txt>
"""
import sys
from pathlib import Path

LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
MAX = 250_000


def main():
    sizes = {}
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        meta, path = line.split("\t", 1)
        parts = meta.split()
        sizes[path] = int(parts[3])
    files = [p for p in Path(sys.argv[2]).read_text(encoding="utf-8").split("\n") if p]
    rest = sorted(f for f in files if f != LEDGER)
    groups, cur, size = [], [], 0
    for f in rest:
        n = sizes[f]
        if cur and size + n > MAX:
            groups.append((cur, size))
            cur, size = [], 0
        cur.append(f)
        size += n
    if cur:
        groups.append((cur, size))
    if LEDGER in files:
        groups.append(([LEDGER], sizes[LEDGER]))
    print(f"files {len(files)}; groups {len(groups)}; last group {groups[-1][0][0]} {groups[-1][1]} bytes")
    big = max(groups[:-1], key=lambda g: g[1])
    print(f"largest non-ledger group: {big[1]} bytes, {len(big[0])} files")
    over = [(f, sizes[f]) for f in rest if sizes[f] > MAX]
    print(f"single files over the cap: {over}")
    print(f"total bytes {sum(sizes[f] for f in files)}")


if __name__ == "__main__":
    main()
