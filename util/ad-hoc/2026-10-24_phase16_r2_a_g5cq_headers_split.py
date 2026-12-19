#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5cq/headers_split.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (fork g5cq): split the 70 probes' header claims by whether the rewrite added its marked import line."""
from collections import Counter
from pathlib import Path

BASE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/lane16PR2A/g5cq")
ADDED = "from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py\n"
seventy = [line.split("\t", 1)[1] for line in (BASE / "namestatus.txt").read_text().splitlines() if "2026-10-10_phase12_r" in line]
c = Counter()
for rel in seventy:
    t = (BASE / "t486" / rel).read_text(encoding="utf-8")
    marked = ADDED in t
    kind = "unmodified" if "# Everything below this block is the lane's file, unmodified." in t else "only-for-CodeQL"
    c[(marked, kind)] += 1
for k, v in sorted(c.items()):
    print("import-marker" if k[0] else "no-marker   ", k[1], v)
