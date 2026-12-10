# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_ft_compile.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Tools fork of session 74ae8526 (round 35's pass): compile each named Python file in memory (``compile()`` of its
text, so no ``.pyc`` is written, as ``python3 -m py_compile`` would) and print one line per file and a total. Usage,
from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_tools/ft_compile.py FILE [FILE ...]
"""

import sys
from pathlib import Path

ok = 0
for name in sys.argv[1:]:
    try:
        compile(Path(name).read_text(encoding="utf-8"), name, "exec")
        ok += 1
        print(f"OK    {name}")
    except SyntaxError as exc:
        print(f"FAIL  {name}: {exc}")
print(f"{ok} of {len(sys.argv) - 1} compiled")
sys.exit(0 if ok == len(sys.argv) - 1 else 1)
