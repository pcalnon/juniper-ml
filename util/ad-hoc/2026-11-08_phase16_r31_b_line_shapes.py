#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'line_shapes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Report odd-backtick lines, lines over a width, and chosen lines' lengths in the given files.

Lane 16P-R31B probe. Usage: line_shapes.py <width> <file>[:<line>,<line>...] ...
"""

import sys
from pathlib import Path


def main():
    width = int(sys.argv[1])
    for arg in sys.argv[2:]:
        path, _, picks = arg.partition(":")
        lines = Path(path).read_text(encoding="utf-8").split("\n")
        name = Path(path).name
        for k, ln in enumerate(lines, 1):
            if ln.count("`") % 2:
                print(f"{name}:{k}: odd backticks ({ln.count('`')})")
            if len(ln) > width:
                print(f"{name}:{k}: over {width} ({len(ln)})")
        for p in filter(None, picks.split(",")):
            k = int(p)
            print(f"{name}:{k}: length {len(lines[k - 1])}")


if __name__ == "__main__":
    main()
