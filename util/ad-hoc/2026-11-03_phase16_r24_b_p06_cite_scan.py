#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_cite_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p06: in the given living documents, find every mention of each path in a list (by basename and full
path), so a statement citing a path an open PR or main changes can be checked. Prints doc:line and a snippet."""

import sys
from pathlib import Path


def main():
    paths = [p.strip() for p in Path(sys.argv[1]).read_text().splitlines() if p.strip()]
    docs = sys.argv[2:]
    for doc in docs:
        lines = Path(doc).read_text(errors="replace").splitlines()
        for p in paths:
            base = p.rsplit("/", 1)[-1]
            for i, ln in enumerate(lines, 1):
                if base in ln:
                    j = ln.find(base)
                    print(f"{Path(doc).name}:{i}: [{p}] ...{ln[max(0, j - 60): j + 90]}...")


if __name__ == "__main__":
    main()
