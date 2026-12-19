# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_sweep_classes_eq.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35 (orchestrator, session 74ae8526): check that ``o/r36_sweep_classes.py``'s ``CLASSES`` equal, by ``ast``, the
drafting fork's ``orch/fork_rd/rd_sweep.py``'s, key for key and pattern for pattern, and that both files parse. Read-only;
prints the class count and EQUAL or the first difference. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_sweep_classes_eq.py
"""

import ast
import sys
from pathlib import Path


def classes(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CLASSES" for t in node.targets):
            return ast.literal_eval(node.value)
    sys.exit(f"no CLASSES in {path}")


mine = classes("tmp/phase16-round36/o/r36_sweep_classes.py")
fork = classes("tmp/phase16-round36/orch/fork_rd/rd_sweep.py")
print(f"o/r36_sweep_classes.py {len(mine)} classes; fork_rd/rd_sweep.py {len(fork)} classes")
if list(mine.items()) == list(fork.items()):
    print("EQUAL, in order")
else:
    diff = [k for k in sorted(set(mine) | set(fork)) if mine.get(k) != fork.get(k)]
    print("DIFFER:", diff[:5])
    sys.exit(1)
