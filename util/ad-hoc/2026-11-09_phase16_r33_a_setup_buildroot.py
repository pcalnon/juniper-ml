# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'setup_buildroot.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Set up a scratch build root for round 32's build replay (Lane 16P-R33A item 2).

Usage (from the lane's scratch directory):
    python3 -B setup_buildroot.py <root> <tar of 1067347f's 9 files> <arch dir>

Copies into <root>: the 9 files (untarred), round 32's orch inputs at their relative paths, round 19's two wrap tools,
and 36ef1019's archived generator, spec builder, wrap_q and build_pass (extracted to <arch dir> by plain ``git show``
redirects) at the paths build_pass expects.
"""

import shutil
import sys
import tarfile
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
R32 = WT / "tmp/phase16-round32"
R19 = WT / "tmp/phase16-round19/o"
ORCH_INPUTS = [
    "r32_src_h1025.txt",
    "r32_src_ledger.txt",
    "r32_src_rest.txt",
    "r32_record_src.txt",
    "r32_archive_src.txt",
    "template_head.txt",
    "template_tail.txt",
    "template_doc_src.txt",
    "template_mid_consts.txt",
]


def main():
    root, tar, arch = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    with tarfile.open(tar) as t:
        t.extractall(root, filter="data")
    orch = root / "tmp/phase16-round32/orch"
    orch.mkdir(parents=True)
    for n in ORCH_INPUTS:
        shutil.copy2(R32 / "orch" / n, orch / n)
    o19 = root / "tmp/phase16-round19/o"
    o19.mkdir(parents=True)
    for n in ("r19_wrap_items.py", "r19_wrap_spans.py"):
        shutil.copy2(R19 / n, o19 / n)
    o32 = root / "tmp/phase16-round32/o"
    o32.mkdir(parents=True)
    shutil.copy2(arch / "spec_build.py", o32 / "r32_spec_build.py")
    shutil.copy2(arch / "wrap_q.py", o32 / "r32_wrap_q.py")
    shutil.copy2(arch / "build_pass.py", o32 / "r32_build_pass.py")
    ua = root / "util/ad-hoc"
    ua.mkdir(parents=True)
    shutil.copy2(arch / "gen.py", ua / "2026-10-28_phase16_r15_o_gen_pass_r15.py")
    print("set up", root)
    for p in sorted(root.rglob("*")):
        if p.is_file():
            print(" ", p.relative_to(root))


if __name__ == "__main__":
    main()
