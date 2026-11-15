# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_none_diffs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35 (orchestrator, session 74ae8526): for each lane file the byte comparison (``r35_unrecognised_cmp.py``)
calls NONE, diff it against the file it was made from, and print one line per file: its path, the original's path,
and the counts of lines added and removed (``difflib``), then the diff itself, capped, so that a control's mutation or
a build's difference can be read. Read-only. Round 34's tool, copied with its paths and names moved to round 35, found
each original by a root prefix in the lane file's path; round 35's lane A has eight such files under roots that name
no repository path, so this form, rewritten whole by the Write tool (its copied form is
``tmp/phase16-round35/orch/pre_hand/r35_none_diffs.py.copied.txt``), names each original outright: fork F1's four
builds of round 34's pass from its trial and final values (``root10_*``) against the frozen pass, its two one-line
mutants of round 34's spec builder (``root10_mut``, ``root_tb_mut``) against that builder, its copy of the move tool's
first-run form (``root_mv1/move_run1.py``) against the kept form (a ``.txt`` file, which the byte comparison's
search for ``*.py`` files does not read), and fork F2's body of an archived G-TMP count tool (``x/arch_gtmp_body.py``)
against that archived file below its three header lines (a first run, with two, showed the third as the one line
removed). Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/o/r35_none_diffs.py <r35_unrecognised_cmp_a.txt> <lane a dir> > <out>
"""

import difflib
import sys
from pathlib import Path

PASS34 = "util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py"
SPEC34 = "tmp/phase16-round34/o/r34_spec_build.py"
# Each NONE file: (the original it was made from, the number of the original's first lines to drop before the diff).
ORIGINALS = {
    "forkF1/root10_trial/util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py": (PASS34, 0),
    "forkF1/root10_trial2/util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py": (PASS34, 0),
    "forkF1/root10_final1/util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py": (PASS34, 0),
    "forkF1/root10_final2/util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py": (PASS34, 0),
    "forkF1/root10_mut/tmp/phase16-round34/o/r34_spec_build.py": (SPEC34, 0),
    "forkF1/root_tb_mut/tmp/phase16-round34/o/r34_spec_build.py": (SPEC34, 0),
    "forkF1/root_mv1/move_run1.py": ("tmp/phase16-round34/orch/move_run1/r34_move_tools_run1.py.txt", 0),
    "forkF2/x/arch_gtmp_body.py": ("util/ad-hoc/2026-11-15_phase16_r34_o_r34_gtmp_branch_count.py", 3),
}


def main():
    cmp_out, lane = Path(sys.argv[1]), Path(sys.argv[2])
    for line in cmp_out.read_text(encoding="utf-8").splitlines():
        if not line.startswith("NONE  "):
            continue
        rel = line[len("NONE  "):].split(" (tried", 1)[0]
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
