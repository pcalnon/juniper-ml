#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p03_main_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 03: main's paths since f694a450 (gh compare) against the branch's paths (git diff --name-only).

Inputs: freeze/gh_main_files.txt ("status<TAB>path" from the compare API), branch_names.txt.
Prints the shared paths (exact), main's paths grouped by top directory, and any main path in a directory the
branch also writes to (shared directories, where a later merge or a whole-file upload could interact).
"""
import sys
from collections import Counter
from pathlib import Path

D = Path(sys.argv[1])
main = [ln.split("\t", 1) for ln in (D / "freeze/gh_main_files.txt").read_text(encoding="utf-8").splitlines() if ln]
branch = set((D / "branch_names.txt").read_text(encoding="utf-8").split())
mp = [p for _s, p in main]
print("main paths:", len(mp), " branch paths:", len(branch))
print("shared exactly:", sorted(set(mp) & branch))
print("main statuses:", Counter(s for s, _p in main))
bdirs = {str(Path(p).parent) for p in branch}
for s, p in main:
    tag = "  SAME-DIR" if str(Path(p).parent) in bdirs else ""
    print(f"  {s:9s} {p}{tag}")
