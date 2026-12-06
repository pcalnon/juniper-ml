# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 4: the overlap of two path lists (one path per line), printed with its size.

Usage: python3 p04_overlap.py <list a> <list b> [<list c> ...]
"""

import sys
from pathlib import Path

sets = [set(x for x in Path(p).read_text(encoding="utf-8").split("\n") if x) for p in sys.argv[1:]]
a = sets[0]
for p, s in zip(sys.argv[2:], sets[1:]):
    both = sorted(a & s)
    print(f"{Path(sys.argv[1]).name} ({len(a)}) & {Path(p).name} ({len(s)}): {len(both)}")
    for x in both:
        print("   ", x)
