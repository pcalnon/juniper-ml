# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_ft_new_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's tools fork (session 5c37c94e): print every line over 118 characters in the move tool's own text and in
each move's NEW text (docstring and comment lines must be at most 118; a code line over it is shown so it can be
judged), with the move's index and file. Read-only. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_tools/ft_new_widths.py
"""

import importlib.util
from pathlib import Path

TOOL = Path("tmp/phase16-round36/o/r36_move_tools.py")


def main():
    spec = importlib.util.spec_from_file_location("mt36", TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    over = 0
    for n, line in enumerate(TOOL.read_text(encoding="utf-8").splitlines(), 1):
        if len(line) > 118 and not line.lstrip().startswith(("(", '"', "'")):
            print(f"TOOL  :{n} {len(line)}")
    for k, (name, _old, new) in enumerate(mod.MOVES):
        for i, line in enumerate(new.split("\n"), 1):
            if len(line) > 118:
                over += 1
                print(f"MOVE {k} {name} new line {i}: {len(line)}: {line[:70]!r}")
    print(f"TOTAL new lines over 118: {over} in {len(mod.MOVES)} moves")


if __name__ == "__main__":
    main()
