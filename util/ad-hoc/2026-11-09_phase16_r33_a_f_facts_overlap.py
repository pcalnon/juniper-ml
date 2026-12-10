# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Intersect path lists (Lane 16P-R33A facts fork). Usage: python3 -B overlap.py <a.txt> <b.txt> [<c.txt> ...]

Prints each file's count and the size of each later file's intersection with the first, with up to 10 shared paths.
"""

import sys
from pathlib import Path


def load(p):
    return {ln.strip() for ln in Path(p).read_text(encoding="utf-8").splitlines() if ln.strip()}


def main():
    first = load(sys.argv[1])
    print(f"{sys.argv[1]}: {len(first)}")
    for p in sys.argv[2:]:
        other = load(p)
        shared = sorted(first & other)
        print(f"{p}: {len(other)}; shared with first: {len(shared)} {shared[:10]}")


if __name__ == "__main__":
    main()
