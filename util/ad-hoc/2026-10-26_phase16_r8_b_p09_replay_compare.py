#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8B (adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p09_replay_compare.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8B probe p09: compare round 7's pass output (replay/, the ten files of 9c285e55 after the pass) with the
same ten files at 33d3605e (from ext_tar/branch_33d.tar, a `git archive` of the freeze). Prints one line per file."""
import hashlib
import sys
import tarfile
from pathlib import Path

D = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round8/lane16PR8B"
names = [p.relative_to(D / "replay").as_posix() for p in sorted((D / "replay").rglob("*")) if p.is_file()]
with tarfile.open(D / "ext_tar" / "branch_33d.tar") as tf:
    frozen = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.name in set(names) and m.isfile()}
bad = 0
for n in names:
    mine = (D / "replay" / n).read_bytes()
    theirs = frozen.get(n)
    same = theirs is not None and mine == theirs
    bad += 0 if same else 1
    print(f"{'EQUAL' if same else 'DIFFERS'} {hashlib.sha256(mine).hexdigest()[:12]} {n}")
print(f"{len(names)} files, {bad} differ")
sys.exit(1 if bad else 0)
