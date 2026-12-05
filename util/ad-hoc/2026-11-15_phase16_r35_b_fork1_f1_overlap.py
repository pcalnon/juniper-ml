#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): the branch's paths against main's since the base.

Reads ``ns_9645.txt`` (the branch's name-status since ``f694a450``) and ``main_paths_since_base.txt``
(``git diff --name-only f694a450 origin/main``) beside this script and prints the counts and any shared path.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
branch = {ln.split("\t")[1] for ln in (HERE / "ns_9645.txt").read_text().splitlines() if ln}
main = {ln for ln in (HERE / "main_paths_since_base.txt").read_text().splitlines() if ln}
shared = sorted(branch & main)
print(f"branch paths {len(branch)}; main paths since f694a450 {len(main)}; shared {len(shared)}")
for p in shared[:20]:
    print("  shared", p)
