#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_gtmp_branch_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36 (orchestrator): count the lines gate G-TMP would hold against this branch's own files, by main's checker.

juniper-ml#2360 merged on 2026-11-12 at 02:18:03Z, before Phase 16, so Phase 16's PR meets its gate once it is updated
with main. This runs a COPY of main's ``util/tmp_path_literal_check.py`` on the paths the branch adds or changes since
its base, against a copy of main's baseline, and prints the files the gate fails and their literal lines.

Usage, from the worktree root:
    python3 -B tmp/phase16-round36/o/r36_gtmp_branch_count.py <checker copy> <baseline copy> <branch path list>

The checker is given ``--root .`` (a copy under tmp/ would otherwise take its own grandparent as the root and scan
nothing) and the branch's paths as FILE arguments, so no file of the base's that main has since cleaned is counted.
It prints the checker's exit status and summary line, the count of FAIL files and of their literal lines, and the same
split by kind: the round passes (``*_ledger_round*_corrections.py``, a pre-launch pass's
``*_ledger_round*_prelaunch_corrections.py`` among them), the archived lane probes and orchestrator scripts of Phase
16's review (``*_phase16_r<N>_*``), and the rest. Scope: the one path list named; nothing is searched.

Round 34's ``r34_gtmp_branch_count.py``, its round words moved to round 35 by round 35's move tool and to round 36
by round 36's. Round 35's and round 36's pre-launch passes each ran it as the copy tool copied it: round 35's form
is ``tmp/phase16-round35/orch/pre_move/r35_gtmp_branch_count.py`` and round 36's
``tmp/phase16-round36/orch/pre_move/r36_gtmp_branch_count.py`` (the copy tool had moved this sentence's path to
round 35's form to that round-36 file before round 36 made it: Lane 16P-R36A's MINOR 5). Round 34's session had
edited it: its first form's pass pattern missed round 34's pre-launch pass's file,
``2026-11-13_phase16_ledger_round34_prelaunch_corrections.py``, which it counted under the rest (Lane 16P-R34A's NIT
9); its totals are unchanged, that file only moving from the rest to the passes. That form is
``tmp/phase16-round34/orch/pre_hand/r34_gtmp_branch_count.py.txt``.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(__doc__)
        return 2
    checker, baseline, listing = argv[1], argv[2], argv[3]
    paths = [line for line in Path(listing).read_text(encoding="utf-8").splitlines() if line]
    present = [p for p in paths if Path(p).is_file()]
    proc = subprocess.run([sys.executable, "-B", checker, "--root", ".", "--baseline", baseline, *present], capture_output=True, text=True, check=False)
    fails: dict[str, int] = {}
    for line in proc.stdout.splitlines():
        m = re.match(r"FAIL  (\S+)  (\d+) literal lines; the baseline allows (\d+)", line)
        if m:
            fails[m.group(1)] = int(m.group(2))
    kinds = {"passes": 0, "review scripts": 0, "rest": 0}
    kind_lines = dict.fromkeys(kinds, 0)
    for rel, count in fails.items():
        name = rel.rsplit("/", 1)[-1]
        if re.search(r"_ledger_round\d+(?:_prelaunch)?_corrections\.py$", name):
            kind = "passes"
        elif re.search(r"_phase16_r\d+_", name):
            kind = "review scripts"
        else:
            kind = "rest"
        kinds[kind] += 1
        kind_lines[kind] += count
    print(f"paths listed {len(paths)}, present {len(present)}")
    print(f"checker exit {proc.returncode}: {[ln for ln in proc.stdout.splitlines() if ln.startswith('summary')]}")
    print(f"FAIL files {len(fails)}, their literal lines {sum(fails.values())}")
    for kind in kinds:
        print(f"  {kind}: {kinds[kind]} files, {kind_lines[kind]} lines")
    for rel in sorted(fails):
        print(f"    {fails[rel]:4d}  {rel}")
    if proc.stderr.strip():
        print("stderr:", proc.stderr.strip()[:400])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
