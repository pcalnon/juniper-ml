#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p16_shared_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 16: paths both `main` (since the base) and the branch change.

Usage: p16_shared_paths.py <main_files.txt> <branch_name_status.txt>
"""
import sys
from pathlib import Path


def main() -> int:
    m = {ln.strip() for ln in Path(sys.argv[1]).read_text().splitlines() if ln.strip()}
    b = set()
    for ln in Path(sys.argv[2]).read_text().splitlines():
        if ln.strip():
            b.add(ln.split("\t")[-1])
    shared = sorted(m & b)
    print(f"main={len(m)} branch={len(b)} shared={len(shared)}")
    for p in shared:
        print("  " + p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
