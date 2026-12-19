#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'g5/cq1010_vs_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Cross-check the 70 rewritten probes' headers against the 2026-10-10 CodeQL fixer's EDITS keys.

Usage: cq1010_vs_headers.py <adhoc_dir_5b6f>
"""
import glob
import os
import re
import sys
from pathlib import Path

d = sys.argv[1]
fixer = Path(d, "2026-10-10_phase12_probes_codeql_fixes.py").read_text(encoding="utf-8")
keys = set(re.findall(r'^\s*"(r\d+_[^"]+\.py)":', fixer, re.M))
print("2026-10-10 fixer EDITS keys:", len(keys))
marker = "# Rewritten 2026-10-24 for gate G5"
both, cq_hdr_not_in_edits, in_edits_unmod_hdr = [], [], []
cq = unmod = 0
for f in sorted(glob.glob(os.path.join(d, "2026-10-10_phase12_r[0-9]*_*.py"))):
    t = Path(f).read_text(encoding="utf-8")
    if marker not in t:
        continue
    suffix = os.path.basename(f)[len("2026-10-10_phase12_"):]
    hdr_cq = "modified 2026-10-10 only for CodeQL" in t[:3000]
    if hdr_cq:
        cq += 1
        if suffix not in keys:
            cq_hdr_not_in_edits.append(suffix)
    else:
        unmod += 1
        if suffix in keys:
            in_edits_unmod_hdr.append(suffix)
print("marker files with a CodeQL header:", cq, "with an unmodified header:", unmod)
print("CodeQL header but not in EDITS:", cq_hdr_not_in_edits)
print("in EDITS but header unmodified:", in_edits_unmod_hdr)
