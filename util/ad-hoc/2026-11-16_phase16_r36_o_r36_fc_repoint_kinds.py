# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_repoint_kinds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 36 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 36's lane-o archive had run.
"""Round 36's check fork (session 5c37c94e): for each line ``o/r36_repoint_paths.py`` changed (the tools whose pre-edit
copies are in ``tmp/phase16-round36/orch/pre_repoint/``), say whether the line lies in the module docstring, is a
comment, or is code (by ``ast``: the module docstring's line span; a line whose stripped text starts with ``#``), so
that the repoint's own docstring ("in the docstrings and comments") can be checked. Read-only. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_check/fc_repoint_kinds.py
"""

import ast
from pathlib import Path

O = Path("tmp/phase16-round36/o")
KEEP = Path("tmp/phase16-round36/orch/pre_repoint")


def main():
    kinds = {}
    for keep in sorted(KEEP.glob("*.txt")):
        tool = O / keep.name[:-4]
        old = keep.read_text(encoding="utf-8").split("\n")
        new = tool.read_text(encoding="utf-8").split("\n")
        tree = ast.parse("\n".join(new))
        doc = None
        if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(getattr(tree.body[0], "value", None), ast.Constant):
            doc = (tree.body[0].lineno, tree.body[0].end_lineno)
        for i, (a, b) in enumerate(zip(old, new), 1):
            if a == b:
                continue
            if doc and doc[0] <= i <= doc[1]:
                kind = "docstring"
            elif b.lstrip().startswith("#"):
                kind = "comment"
            else:
                kind = "CODE"
            kinds[kind] = kinds.get(kind, 0) + 1
            print(f"{kind:9} {tool.name}:{i}  {b.strip()[:150]}")
    print("TOTAL " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) + " (lines)")


if __name__ == "__main__":
    main()
