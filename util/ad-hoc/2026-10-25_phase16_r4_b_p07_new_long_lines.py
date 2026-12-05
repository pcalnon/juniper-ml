#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p07_new_long_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 07: lines over 512 characters that the branch ADDS, per file (the base copy vs the freeze copy).

markdownlint's MD013 here is line_length 512 with no tables/headings exemption, so a long line is legal only as a
markdownlint-disabled file or ... not at all; this reports the long lines that are new on the branch.
Pairs: base copy, freeze copy (both extracted with git show).
"""
import sys
from pathlib import Path

pairs = [sys.argv[i:i + 2] for i in range(1, len(sys.argv), 2)]
for base, new in pairs:
    b = set(Path(base).read_text(encoding="utf-8").splitlines())
    n = Path(new).read_text(encoding="utf-8").splitlines()
    added_long = [(i, len(ln), ln[:90]) for i, ln in enumerate(n, 1) if len(ln) > 512 and ln not in b]
    print(f"{Path(new).name}: {len(added_long)} new lines over 512")
    for x in added_long:
        print("   ", x)
