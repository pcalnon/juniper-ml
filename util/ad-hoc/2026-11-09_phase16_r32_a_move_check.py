# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'move_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Replay round 31's archived move tool on the pre-move copies and compare (Lane 16P-R32A item 2).

Usage (from the lane's scratch directory):
    python3 -B move_check.py setup <moveroot>        # copy orch/pre_move/* to <moveroot>/tmp/phase16-round31/o/
    python3 -B move_check.py compare <moveroot> <arch_dir>

compare: for each of the six tools, compares the replayed result with (a) round 31's orch/move_replay/ copy,
(b) the working-tree o/ copy, and (c) 1067347f's archived copy below the archiver's header lines (3 for .py,
4 for the hand-archived .bash, which keeps its shebang above the header), printing a unified diff where they differ.
"""

import difflib
import shutil
import sys
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
R31 = WT / "tmp/phase16-round31"
SIX = [
    "r31_archive_o.py",
    "r31_build_pass.py",
    "r31_fill_facts.py",
    "r31_rebuild_and_gate.bash",
    "r31_spec_build.py",
    "r31_test_builder.py",
]


def body_of_archived(path):
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    if path.suffix == ".bash":
        # shebang, then the three header lines, then the source from its line 2 (the source's shebang kept on top)
        return lines[0] + "".join(lines[4:])
    return "".join(lines[3:])


def show(a, b, an, bn):
    if a == b:
        print(f"    IDENTICAL {an} == {bn}")
        return
    print(f"    DIFFERENT {an} vs {bn}")
    for ln in difflib.unified_diff(a.splitlines(), b.splitlines(), an, bn, lineterm="", n=0):
        print("      " + ln[:400])


def main():
    mode, root = sys.argv[1], Path(sys.argv[2])
    o = root / "tmp/phase16-round31/o"
    if mode == "setup":
        if root.exists():
            shutil.rmtree(root)
        o.mkdir(parents=True)
        for n in SIX:
            shutil.copy2(R31 / "orch/pre_move" / n, o / n)
        print("copied", len(SIX), "pre-move copies to", o)
        return
    arch = Path(sys.argv[3])
    for n in SIX:
        print(n)
        got = (o / n).read_text(encoding="utf-8")
        mr = (R31 / "orch/move_replay/tmp/phase16-round31/o" / n).read_text(encoding="utf-8")
        wt = (R31 / "o" / n).read_text(encoding="utf-8")
        show(got, mr, "replayed", "orch/move_replay")
        show(got, wt, "replayed", "working-tree o/")
        ap = arch / ("arch_" + n)
        if ap.exists():
            show(body_of_archived(ap), wt, "1067347f archived (body)", "working-tree o/")


if __name__ == "__main__":
    main()
