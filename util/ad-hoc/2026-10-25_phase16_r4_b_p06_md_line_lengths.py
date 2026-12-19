#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p06_md_line_lengths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 06: the longest lines of the branch's markdown files at 45f3281f (markdownlint MD013 is 512).

Input: a directory of extracted files named by their repo path with '/' replaced by '__' (made by p06 extraction
commands), or the freeze/ copies. Prints per file: the max line length in characters, and any line over 512 with a
leading markdownlint-disable (which exempts the file).
"""
import sys
from pathlib import Path

for p in sys.argv[1:]:
    t = Path(p).read_text(encoding="utf-8")
    lines = t.splitlines()
    disabled = "markdownlint-disable" in "\n".join(lines[:5])
    mx = max((len(ln), i) for i, ln in enumerate(lines, 1))
    over = [(i, len(ln)) for i, ln in enumerate(lines, 1) if len(ln) > 512]
    print(f"{Path(p).name}: max {mx[0]} chars at line {mx[1]}; over 512: {len(over)}{' (file disables markdownlint)' if disabled else ''} {over[:6]}")
