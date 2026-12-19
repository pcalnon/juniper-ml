#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14B (adversarial on round 13's changes: the G-TMP step's signed path through a DIRTY #2360, the log copies, the trio's run directory per command and 8211, canopy#776) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_union_listing.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14B probe p06: the tree #2360 would hold once main carries Phase 16's freeze, as an ls-tree listing.

Usage: p06_union_listing.py <merged listing> <c5bb0300 listing> <branch paths file> <out listing>
Takes the merge of #2360's head with main (merge-tree's result, ``ee6a2286``, whose in-scope files equal the
three-commit path's final tree), and replaces or adds every path the branch changes since ``f694a450`` by its
``c5bb0300`` entry (the branch shares no path with main's or #2360's changes, so nothing else moves). Paths the
branch deleted are dropped. Prints how many entries were replaced, added and dropped.
"""

import sys
from pathlib import Path


def load(path):
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        mode, sha, p = line.split(" ", 2)
        out[p] = (mode, sha)
    return out


def main():
    merged, c5, branch_file, out = sys.argv[1:5]
    m = load(merged)
    c = load(c5)
    branch = Path(branch_file).read_text(encoding="utf-8").split("\n")
    branch = [b for b in branch if b]
    rep = add = drop = 0
    for p in branch:
        if p in c:
            if p in m:
                rep += 1
            else:
                add += 1
            m[p] = c[p]
        elif p in m:
            del m[p]
            drop += 1
    Path(out).write_text("".join(f"{mode} {sha} {p}\n" for p, (mode, sha) in sorted(m.items())), encoding="utf-8")
    print(f"replaced {rep}, added {add}, dropped {drop}; {len(m)} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
