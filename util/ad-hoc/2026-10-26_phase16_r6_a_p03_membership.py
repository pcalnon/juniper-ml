#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p03_membership.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 03: membership of given full shas in several rev-list outputs.

Usage: p03_membership.py <sha>[,<sha>...] <label>=<file> [<label>=<file> ...]
"""
import sys
from pathlib import Path


def main() -> int:
    shas = sys.argv[1].split(",")
    sets = []
    for arg in sys.argv[2:]:
        label, f = arg.split("=", 1)
        sets.append((label, set(Path(f).read_text(encoding="utf-8").split())))
    for label, s in sets:
        print(f"{label}: {len(s)} commits")
    for sha in shas:
        print(sha[:8] + " " + " ".join(f"{label}={'Y' if sha in s else 'n'}" for label, s in sets))
    return 0


if __name__ == "__main__":
    sys.exit(main())
