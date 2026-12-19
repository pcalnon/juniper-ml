# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'setup_testroot.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Set up a scratch root for rerunning round 31's archived builder test (Lane 16P-R32A item 2).

Usage (from the lane's scratch directory):
    python3 -B setup_testroot.py <root> <archived test> <archived r31 builder>

Copies, read-only from the worktree's tmp/, every input the test reads, at the same relative paths, so the test's
outputs (tmp/phase16-round31/orch/r31_test_t{1,2,2b}_spec.txt) land inside <root> and never in round 31's kept files.
"""

import shutil
import sys
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
FILES = [
    "tmp/phase16-round22/o/r22_spec_build.py",
    "tmp/phase16-round25/orch/r25_spec_src.txt",
    "tmp/phase16-round25/orch/r25_spec.txt",
    "tmp/phase16-round29/orch/r29_spec_src.txt",
    "tmp/phase16-round29/orch/r29_spec.txt",
    "tmp/phase16-round29/orch/r29_build_stdout.txt",
    "tmp/phase16-round30/orch/r30_spec_src.txt",
    "tmp/phase16-round30/orch/r30_spec.txt",
    "tmp/phase16-round30/orch/r30_build_stdout.txt",
    "tmp/phase16-round30/o/r30_spec_build.py",
]
TREES = [
    "tmp/phase16-round26/orch/tree_c356",
    "tmp/phase16-round30/orch/tree_2c43",
    "tmp/phase16-round31/orch/tree_6312",
]


def main():
    root, test, builder = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    for f in FILES:
        (root / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(WT / f, root / f)
    for t in TREES:
        shutil.copytree(WT / t, root / t)
    o = root / "tmp/phase16-round31/o"
    o.mkdir(parents=True, exist_ok=True)
    shutil.copy2(test, o / "r31_test_builder.py")
    shutil.copy2(builder, o / "r31_spec_build.py")
    n = sum(1 for p in root.rglob("*") if p.is_file())
    print("set up", root, "with", n, "files")


if __name__ == "__main__":
    main()
