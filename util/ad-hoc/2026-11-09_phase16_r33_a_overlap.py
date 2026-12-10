# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A: intersect two path lists (one path per line).

Usage: python3 -B overlap.py <list a> <list b>
"""

import sys
from pathlib import Path


def main():
    a = set(Path(sys.argv[1]).read_text(encoding="utf-8").split())
    b = set(Path(sys.argv[2]).read_text(encoding="utf-8").split())
    both = sorted(a & b)
    print(f"{len(a)} and {len(b)} paths; {len(both)} shared")
    for p in both:
        print(" ", p)


if __name__ == "__main__":
    main()
