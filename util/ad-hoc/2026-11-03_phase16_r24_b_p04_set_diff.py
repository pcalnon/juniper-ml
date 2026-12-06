#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_set_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p04: set differences of line files (base, side1, side2): what each side adds and removes."""

import sys
from pathlib import Path


def load(p):
    return {ln.strip() for ln in Path(p).read_text().splitlines() if ln.strip()}


def main():
    base, a, b = (load(p) for p in sys.argv[1:4])
    print(f"base={len(base)} a={len(a)} b={len(b)}")
    print("A adds:", sorted(a - base))
    print("A removes:", sorted(base - a))
    print("B adds:", sorted(b - base))
    print("B removes:", sorted(base - b))
    print("union size:", len(a | b))


if __name__ == "__main__":
    main()
