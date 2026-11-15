# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_ft_code_same.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Tools fork of session 74ae8526 (round 35's pass): for each pair ``A=B`` of Python files, say whether their code is
the same once each module's docstring is dropped (``ast.dump`` of the module body after its first statement, when that
is the docstring; comments are not in the tree). Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_tools/ft_code_same.py A=B [A=B ...]
"""

import ast
import sys
from pathlib import Path


def code(path):
    mod = ast.parse(Path(path).read_text(encoding="utf-8"))
    body = mod.body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
        body = body[1:]
    mod.body = body
    return ast.dump(mod)


bad = 0
for pair in sys.argv[1:]:
    a, b = pair.split("=", 1)
    same = code(a) == code(b)
    bad += not same
    print(f"{'SAME' if same else 'DIFF'}  {a} vs {b}")
sys.exit(1 if bad else 0)
