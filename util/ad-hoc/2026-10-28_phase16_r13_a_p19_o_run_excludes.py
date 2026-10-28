#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13A (replay and re-derivation of round 12's pass, records, probes, the G5 tool's ast change and p06's fix) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p19_o_run_excludes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13A probe 19: the orchestrator's round-12 archive run (tmp/phase16-round12/o/r12_archive_run.txt): its
EXCLUDED entries by top-level component, against the record's list; and round 12's blob listing of 4dcd0cd7 against a
fresh ``git ls-tree`` output (ls_tree_4d.txt, made by a plain git command)."""

import collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
R12 = HERE.parent.parent / "phase16-round12"
c = collections.Counter()
for ln in (R12 / "o" / "r12_archive_run.txt").read_text(encoding="utf-8").splitlines():
    if ln.startswith("EXCLUDED"):
        rel = ln.split(": ", 1)[1]
        c[rel.split("/")[0] if "/" in rel else rel] += 1
print("o run EXCLUDED by top entry:", dict(c))
mine = (HERE / "ls_tree_4d.txt").read_text(encoding="utf-8")
theirs = (R12 / "blobs" / "blobs_ml_4dcd0cd7.txt").read_text(encoding="utf-8")
print("blobs_ml_4dcd0cd7.txt == git ls-tree -r 4dcd0cd7:", mine == theirs, len(mine.splitlines()), len(theirs.splitlines()))
