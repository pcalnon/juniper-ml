#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p10_ctx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p10: print each occurrence of a literal in files, with N characters of context either side.

Usage: p10_ctx.py <literal> <width> <file> [<file> ...]"""
import sys
from pathlib import Path


def main(argv):
    lit, width = argv[1], int(argv[2])
    for f in argv[3:]:
        text = Path(f).read_text(encoding="utf-8")
        lines = text.split("\n")
        starts = [0]
        for ln in lines:
            starts.append(starts[-1] + len(ln) + 1)
        i = text.find(lit)
        while i != -1:
            # line number of i
            lo, hi = 0, len(starts) - 1
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if starts[mid] <= i:
                    lo = mid
                else:
                    hi = mid - 1
            ctx = text[max(0, i - width): i + len(lit) + width].replace("\n", " ")
            print(f"{Path(f).name}:{lo + 1}: …{ctx}…")
            i = text.find(lit, i + 1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
