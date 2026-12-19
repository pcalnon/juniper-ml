#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p10_raw_vs_listing.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 10: compare a `git diff --raw --no-abbrev -r <empty-tree> <rev>` output with an ls-tree listing.

Usage: p10_raw_vs_listing.py <raw.txt> <listing.txt>
raw lines: ":000000 <mode> <zero> <blob> A\t<path>"; listing lines: "<blob> <path>". Compares the (blob, path) sets.
"""
import sys
from pathlib import Path


def main() -> int:
    raw = set()
    for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        if not ln.startswith(":"):
            continue
        meta, path = ln.split("\t", 1)
        parts = meta.split()
        raw.add((parts[3], path))
    lst = set()
    for ln in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines():
        if ln.strip():
            sha, path = ln.split(" ", 1)
            lst.add((sha, path))
    print(f"{Path(sys.argv[2]).name}: raw={len(raw)} listing={len(lst)} only_raw={len(raw - lst)} only_listing={len(lst - raw)} "
          f"blob-sets-equal={ {s for s, _ in raw} == {s for s, _ in lst} }")
    return 0


if __name__ == "__main__":
    sys.exit(main())
