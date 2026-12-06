#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD1/replay_move.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-14 by hand for gate G5 (decision D12): line 29's TMPDIR value derives from Path.home() (the rewrite tool refuses the needle as a keyword argument of a call); as archived it read TMPDIR="<home>/Development/python/Juniper/juniper-ml/tmp".
"""Fork D1 (Lane 16P-R34A): replay round 33's move tool on the pre-move copies, in scratch roots.

Root A (forkD1/moveroot_final): tmp/phase16-round33/o/ holds orch/pre_move/'s five tools and the ARCHIVED move tool
(4963cb52's util/ad-hoc/2026-11-09_phase16_r33_o_r33_move_tools.py, as archived, header and all, saved as
r33_move_tools.py). Runs `--check`, then the move, from the root, and compares each of the five results with
(1) tmp/phase16-round33/o/'s kept tool, (2) the archived tool at 4963cb52 below its three header lines (for the
.bash, the archived file with its header lines removed wherever they sit).
Root B (forkD1/moveroot_run1): the same with the move tool's FIRST form, orch/move_run1/r33_move_tools_run1.py.txt,
compared with orch/move_run1/'s five kept tools.
Then: which of the five tools are byte-identical between the first run's and the last run's results.
Nothing outside forkD1/ is written; no git is run.
"""
import os
import shutil
import subprocess  # nosec B404 - fixed argv, a scratch copy of the move tool
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
WT = LANE.parent.parent.parent
R33 = WT / "tmp" / "phase16-round33"
TOOLS = ["r33_build_pass.py", "r33_fill_facts.py", "r33_rebuild_and_gate.bash", "r33_spec_build.py", "r33_test_builder.py"]
ARCH = LANE / "ref_4963" / "util" / "ad-hoc"
ENV = dict(os.environ, TMPDIR=str(Path.home() / "Development/python/Juniper/juniper-ml/tmp"))


def below_header(path: Path) -> str:
    lines = path.read_text(encoding="utf-8").split("\n")
    # the archiver's three header lines: "# Archived ...", "# Its own probe, ...", "# Paths and ports ..."
    idx = [i for i, ln in enumerate(lines[:6]) if ln.startswith(("# Archived ", "# Its own probe", "# Paths and ports", "# Its own script", "# Copied by hand"))]
    return "\n".join(ln for i, ln in enumerate(lines) if i not in idx), [lines[i][:110] for i in idx]


def setup(root: Path, mover: Path):
    o = root / "tmp" / "phase16-round33" / "o"
    if root.exists():
        shutil.rmtree(root)
    o.mkdir(parents=True)
    for t in TOOLS:
        shutil.copyfile(R33 / "orch" / "pre_move" / t, o / t)
    shutil.copyfile(mover, o / "r33_move_tools.py")
    return o


def run(root: Path, *args):
    r = subprocess.run([sys.executable, "-B", "tmp/phase16-round33/o/r33_move_tools.py", *args], cwd=root, env=ENV, capture_output=True, text=True, check=False)  # nosec B603
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    # Root A: the archived move tool
    a = HERE / "moveroot_final"
    oa = setup(a, ARCH / "2026-11-09_phase16_r33_o_r33_move_tools.py")
    print("A --check:", run(a, "--check"))
    same_before = all((oa / t).read_bytes() == (R33 / "orch" / "pre_move" / t).read_bytes() for t in TOOLS)
    print("A after --check, the five still equal the pre-move copies:", same_before)
    print("A move   :", run(a))
    print("   kept stdout (orch/r33_move_tools_stdout.txt):", (R33 / "orch" / "r33_move_tools_stdout.txt").read_text(encoding="utf-8").strip())
    for t in TOOLS:
        mine = (oa / t).read_text(encoding="utf-8")
        kept = (R33 / "o" / t).read_text(encoding="utf-8")
        arch_name = "2026-11-09_phase16_r33_o_" + t
        body, head = below_header(ARCH / arch_name)
        print(f"  {t}: == o/ kept {mine == kept}; == archived below header {mine == body}; changed by the move {mine != (R33 / 'orch' / 'pre_move' / t).read_text(encoding='utf-8')}; header lines {len(head)}")
    print("A second run:", run(a))
    # Root B: the first form
    b = HERE / "moveroot_run1"
    ob = setup(b, R33 / "orch" / "move_run1" / "r33_move_tools_run1.py.txt")
    print("B --check:", run(b, "--check"))
    print("B move   :", run(b))
    print("   kept stdout (orch/r33_move_tools_stdout_run1.txt):", (R33 / "orch" / "r33_move_tools_stdout_run1.txt").read_text(encoding="utf-8").strip())
    for t in TOOLS:
        mine = (ob / t).read_bytes()
        kept1 = (R33 / "orch" / "move_run1" / t).read_bytes()
        final = (oa / t).read_bytes()
        print(f"  {t}: == move_run1/ kept {mine == kept1}; first run == last run {mine == final}")


if __name__ == "__main__":
    main()
