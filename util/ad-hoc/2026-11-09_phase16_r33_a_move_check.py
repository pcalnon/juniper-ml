# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'move_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A item 2: replay round 32's move tool on its pre-move copies and compare the five moved tools.

Usage (from the lane's scratch directory):
    python3 -B move_check.py <moveroot> <arch dir>

Copies tmp/phase16-round32/orch/pre_move/* into <moveroot>/tmp/phase16-round32/o/, copies the archived move tool there
(header and all; it is comments), runs it from <moveroot>, and compares each moved file with (a) the file now in
tmp/phase16-round32/o/ and (b) the archived copy at 36ef1019 below its header lines (the .bash below its four).
"""

import shutil
import subprocess  # nosec B404 - runs the archived move tool with a fixed argv
import sys
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
R32 = WT / "tmp/phase16-round32"
ARCH_NAMES = {
    "r32_build_pass.py": "build_pass.py",
    "r32_spec_build.py": "spec_build.py",
    "r32_test_builder.py": "test_builder.py",
    "r32_fill_facts.py": "fill_facts.py",
    "r32_rebuild_and_gate.bash": "rebuild_and_gate.bash",
}


def main():
    root, arch = Path(sys.argv[1]), Path(sys.argv[2])
    if root.exists():
        shutil.rmtree(root)
    o = root / "tmp/phase16-round32/o"
    o.mkdir(parents=True)
    for p in sorted((R32 / "orch/pre_move").iterdir()):
        shutil.copy2(p, o / p.name)
    shutil.copy2(arch / "move_tools.py", o / "r32_move_tools.py")
    for args in (["--check"], []):
        r = subprocess.run([sys.executable, "-B", "tmp/phase16-round32/o/r32_move_tools.py", *args], cwd=root, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
        print("move tool", args, "exit", r.returncode, (r.stdout + r.stderr).strip())
    kept = (R32 / "orch/r32_move_tools_stdout.txt").read_text(encoding="utf-8").strip()
    print("kept stdout:", kept)
    for name, an in ARCH_NAMES.items():
        moved = (o / name).read_bytes()
        now = (R32 / "o" / name).read_bytes()
        a = (arch / an).read_bytes()
        nhead = 3
        alines = a.split(b"\n")
        if name.endswith(".bash"):
            # the shebang stays first; the archiver's header lines follow it
            below = b"\n".join([alines[0]] + alines[1 + nhead:])
        else:
            below = b"\n".join(alines[nhead:])
        print(f"{name}: moved==o/ now {moved == now}; moved==archived-below-header {moved == below}; sizes {len(moved)} {len(now)} {len(below)}")
    # the source of the move tool itself vs the archived one below its header
    src = (R32 / "o/r32_move_tools.py").read_bytes()
    a = b"\n".join((arch / "move_tools.py").read_bytes().split(b"\n")[3:])
    print("move tool source == archived below header:", src == a)


if __name__ == "__main__":
    main()
