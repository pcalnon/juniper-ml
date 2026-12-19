# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 11: set overlaps between path lists (one path per line).

Usage: python3 p11_overlap.py <list A> <list B> [<list C> ...]   -- prints |A|, |B|, |A & B| and the common paths,
for A against each later list.
"""

import sys
from pathlib import Path


def read(p):
    return {x.strip() for x in Path(p).read_text(encoding="utf-8").split("\n") if x.strip()}


def main():
    a = read(sys.argv[1])
    for other in sys.argv[2:]:
        b = read(other)
        common = sorted(a & b)
        print(f"{Path(sys.argv[1]).name} ({len(a)}) & {Path(other).name} ({len(b)}): {len(common)} common; only in second: {len(b - a)}")
        for c in common[:20]:
            print(f"   {c}")


if __name__ == "__main__":
    main()
