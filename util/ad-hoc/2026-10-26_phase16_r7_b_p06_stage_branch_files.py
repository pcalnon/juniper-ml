#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7B (adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p06_stage_branch_files.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R7B probe p06: copy the branch's 577 changed paths (from the extracted 9c285e55 tree) into a staging
directory, so a secret scanner can be run over exactly what the PR adds, with main's config.

Usage: p06_stage_branch_files.py <name-status file> <extracted tree> <staging dir>"""
import shutil
import sys
from pathlib import Path


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


ns, tree, stage = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
n = 0
for line in _p16_lines(ns, encoding="utf-8"):
    if not line.strip():
        continue
    st, p = line.rstrip("\n").split("\t")
    src = tree / p
    dst = stage / p
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    n += 1
print("staged", n)
