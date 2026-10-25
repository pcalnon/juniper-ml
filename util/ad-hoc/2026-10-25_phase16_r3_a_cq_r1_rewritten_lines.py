#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'cq/r1_rewritten_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Every line the fixer rewrote in round 1's 26 fixed probes: rebuilt original (-) against the freeze (+), minus the
helper block and the fixer's header line.

Usage: r1_rewritten_lines.py <freeze_adhoc> <rebuilt_dir>
"""
import difflib
import sys
from pathlib import Path

adhoc, rebuilt = Path(sys.argv[1]), Path(sys.argv[2])
SKIP = ("# CodeQL fixes by", "# Helpers added by", "def _p16_", "    with open(*args, **kwargs) as fh:", "        return fh.")
for f in sorted(rebuilt.glob("2026-10-24_phase16_r1_*.py")):
    a = f.read_text(encoding="utf-8").splitlines()
    b = (adhoc / f.name).read_text(encoding="utf-8").splitlines()
    out = []
    for x in difflib.unified_diff(a, b, lineterm="", n=0):
        if x.startswith(("---", "+++", "@@")):
            continue
        body = x[1:]
        if body.startswith(SKIP) or body.strip() == "":
            continue
        out.append(x)
    print("==", f.name[len("2026-10-24_phase16_"):])
    for x in out:
        print("   ", x[:210])
