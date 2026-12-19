#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_probe_ids.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 09: list Phase 16's archived lane probes in a commit's ls-tree listing, by round, and write
their blob ids (one per line) for `git cat-file --batch`, plus an id -> path map.

usage: p09_probe_ids.py <ls-tree listing> <out ids file> <out map file>
"""

import re
import sys
from collections import Counter

PAT = re.compile(r"^util/ad-hoc/2026-10-2\d_phase16_r(\d+)_[a-z]_.+\.py$")  # round 1 had three lanes, a to c


def main():
    by_round = Counter()
    rows = []
    with open(sys.argv[1], encoding="utf-8") as fh:
        for line in fh:
            meta, name = line.rstrip("\n").split("\t", 1)
            _mode, kind, sha = meta.split()
            m = PAT.match(name)
            if kind == "blob" and m:
                by_round[int(m.group(1))] += 1
                rows.append((sha, name))
    print("by round:", dict(sorted(by_round.items())), "total", sum(by_round.values()))
    print("rounds 1-6:", sum(v for k, v in by_round.items() if k <= 6), "round 7:", by_round.get(7, 0))
    with open(sys.argv[2], "w", encoding="utf-8") as fh:
        fh.write("".join(f"{sha}\n" for sha, _ in rows))
    with open(sys.argv[3], "w", encoding="utf-8") as fh:
        fh.write("".join(f"{sha} {name}\n" for sha, name in rows))


if __name__ == "__main__":
    sys.exit(main())
