#!/usr/bin/env python
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'reloc/show_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (reloc fork): print numbered lines of a file. Usage: show_lines.py FILE A[-B] [A[-B] ...] [--pad N]."""
import sys
from pathlib import Path

args = sys.argv[1:]
pad = 0
if "--pad" in args:
    i = args.index("--pad")
    pad = int(args[i + 1])
    del args[i:i + 2]
path = Path(args[0])
lines = path.read_text(encoding="utf-8").splitlines()
for spec in args[1:]:
    a, _, b = spec.partition("-")
    a = int(a)
    b = int(b) if b else a
    print(f"== {path.name} {spec} (pad {pad}) ==")
    for n in range(max(1, a - pad), min(len(lines), b + pad) + 1):
        mark = ">" if a <= n <= b else " "
        print(f"{mark}{n:6d}: {lines[n - 1][:200]}")
