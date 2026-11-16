# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_none_diffs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36 (orchestrator, session 5c37c94e): for each lane file the byte comparison (``r36_unrecognised_cmp.py``)
calls NONE, diff it against the file it was made from, and print one line per file: its path, the original's path,
and the counts of lines added and removed (``difflib``), then the diff itself, capped, so that a control's mutation or
a build's difference can be read. Read-only. Rewritten whole for round 36 by the Write tool (its copied form, round
35's with its paths and names moved, is ``tmp/phase16-round36/orch/pre_hand/r36_none_diffs.py.copied.txt``). Round 36's
lane A has two NONE files, so this form names each outright: its fork F2's copy of round 35's move tool's first-run
form (``f2/mv/tools/r35_move_tools_run1.py``) against the kept form (a ``.txt`` file, which the byte comparison's search
for ``*.py`` files does not read); and the lane's own G5 control (``p1/fig/g5root/…``), which its report names as a
deliberate control holding a home-path literal, to be left out of any archive: it has no original, and this tool
prints its path only, never its text. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_none_diffs.py <r36_unrecognised_cmp_a.txt> <lane a dir> > <out>
"""

import difflib
import sys
from pathlib import Path

# Each NONE file: (the original it was made from, the number of the original's first lines to drop before the diff).
ORIGINALS = {
    "f2/mv/tools/r35_move_tools_run1.py": ("tmp/phase16-round35/orch/move_run1/r35_move_tools_run1.py.txt", 0),
}
# The lane's own controls, which have no original (named by the lane's report).
CONTROLS = {
    "p1/fig/g5root/util/ad-hoc/2026-11-15_lane_r36a_g5_control.py": "Lane 16P-R36A's deliberate G5 control (its report's Housekeeping: never archive)",
}


def main():
    cmp_out, lane = Path(sys.argv[1]), Path(sys.argv[2])
    for line in cmp_out.read_text(encoding="utf-8").splitlines():
        if not line.startswith("NONE  "):
            continue
        rel = line[len("NONE  "):].split(" (tried", 1)[0]
        if rel in CONTROLS:
            print(f"CONTROL  {rel}: {CONTROLS[rel]}")
            continue
        orig, skip = ORIGINALS.get(rel, (None, 0))
        if orig is None or not Path(orig).is_file():
            print(f"NO ORIGINAL  {rel} ({orig})")
            continue
        a = Path(orig).read_text(encoding="utf-8").splitlines()[skip:]
        b = (lane / rel).read_text(encoding="utf-8").splitlines()
        diff = list(difflib.unified_diff(a, b, orig, rel, lineterm="", n=0))
        plus = sum(1 for d in diff if d.startswith("+") and not d.startswith("+++"))
        minus = sum(1 for d in diff if d.startswith("-") and not d.startswith("---"))
        print(f"DIFF  {rel} vs {orig}{f' below its first {skip} lines' if skip else ''}: +{plus} -{minus}")
        for d in diff[2:14]:
            print("      " + d[:160])


if __name__ == "__main__":
    main()
