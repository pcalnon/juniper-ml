#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_make_specs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p01: write `git cat-file --batch` spec lines for a set of paths at a revision.

Usage: p01_make_specs.py <listing.txt> <rev> <regex> <out_specs.txt>
Reads a `git ls-tree --name-only` listing, keeps paths matching <regex>, writes "<rev>:<path>" lines.
"""
import re
import sys


def main():
    listing, rev, pattern, out = sys.argv[1:5]
    rx = re.compile(pattern)
    with open(listing, encoding="utf-8") as fh:
        paths = [ln.strip() for ln in fh if ln.strip()]
    keep = [p for p in paths if rx.search(p)]
    with open(out, "w", encoding="utf-8") as fh:
        for p in keep:
            fh.write(f"{rev}:{p}\n")
    print(f"{len(keep)} specs written to {out}")


if __name__ == "__main__":
    main()
