# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_ft_changed_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's tools fork (session 5c37c94e): for each of the seven moved tools, diff its pre-move copy
(``tmp/phase16-round36/orch/pre_move/``) with the moved tool (``tmp/phase16-round36/o/``) and print, per tool, how many
lines were removed and added and every added line over 118 characters (a docstring or comment line must be at most
118). Read-only. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_tools/ft_changed_widths.py
"""

import difflib
from pathlib import Path

PRE = Path("tmp/phase16-round36/orch/pre_move")
O = Path("tmp/phase16-round36/o")


def main():
    total_over = 0
    for pre in sorted(PRE.iterdir()):
        a = pre.read_text(encoding="utf-8").splitlines()
        b = (O / pre.name).read_text(encoding="utf-8").splitlines()
        diff = list(difflib.unified_diff(a, b, lineterm="", n=0))
        added = [d[1:] for d in diff if d.startswith("+") and not d.startswith("+++")]
        removed = [d for d in diff if d.startswith("-") and not d.startswith("---")]
        over = [ln for ln in added if len(ln) > 118]
        total_over += len(over)
        print(f"{pre.name}: -{len(removed)} +{len(added)}, added over 118: {len(over)}")
        for ln in over:
            print(f"   {len(ln)}: {ln[:100]!r}")
    print(f"TOTAL added lines over 118: {total_over}")


if __name__ == "__main__":
    main()
