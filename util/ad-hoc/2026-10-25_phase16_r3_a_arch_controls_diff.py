#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'arch/controls_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Diff R2B's two control files against the repository files they copy (from the freeze's util/ad-hoc).

Usage: controls_diff.py <scratch_root> <freeze_adhoc_dir>
"""
import difflib
import sys
from pathlib import Path

scratch, adhoc = Path(sys.argv[1]), Path(sys.argv[2])
pairs = [
    (scratch / "lane16PR2B/plant_root/util/ad-hoc/2026-10-10_phase12_r1_a1_deps_diff.py", adhoc / "2026-10-10_phase12_r1_a1_deps_diff.py"),
    (scratch / "lane16PR2B/prescreen_canary/canary_2026-10-04_f058_census_v2_live.py", adhoc / "2026-10-04_f058_census_v2_live.py"),
]
needle = "/home/" + "pcalnon"
for lane_file, repo_file in pairs:
    a = repo_file.read_text(encoding="utf-8").splitlines()
    b = lane_file.read_text(encoding="utf-8").splitlines()
    d = [x for x in difflib.unified_diff(a, b, "repo", "lane", lineterm="", n=0)]
    print("==", lane_file.name, "vs", repo_file.name, "| lines", len(a), len(b))
    for x in d[:20]:
        print("   ", x.replace(needle, "<HOME>")[:160])
