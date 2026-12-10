# Archived 2026-10-28: Phase 16 review, round 15, The orchestrator of round 15 (its line display, its generator of the round-15 pass from a spec and a template, and its word-level diff of the files that pass changes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'show.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print a file's lines in a range with their numbers, leading spaces made visible as a count, and their widths.

Usage: python3 show.py <file> <first>-<last> [<first>-<last> ...]
"""

import sys
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
for spec in sys.argv[2:]:
    a, b = (int(x) for x in spec.split("-"))
    for n in range(a, b + 1):
        s = lines[n - 1]
        ind = len(s) - len(s.lstrip(" "))
        print(f"{n:6d} [{ind:2d}] ({len(s):3d}) {s.lstrip(' ')}")
    print("------")
