# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the size of each path list and of the intersection of the first with each other (Lane 16P-R32A, f_facts).

Usage: python3 -B overlap.py <list A> <list B> [<list C> ...]
"""

import sys
from pathlib import Path


def load(p):
    return {ln for ln in Path(p).read_text(encoding="utf-8").splitlines() if ln.strip()}


def main():
    a = load(sys.argv[1])
    print(f"{sys.argv[1]}: {len(a)}")
    for p in sys.argv[2:]:
        b = load(p)
        inter = sorted(a & b)
        print(f"{p}: {len(b)}; shared with first: {len(inter)}")
        for x in inter[:50]:
            print("   ", x)


if __name__ == "__main__":
    main()
