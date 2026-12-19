# Archived 2026-10-28: Phase 16 review, round 12, The orchestrator of round 12 (its check that every probe carrying the G5 tool's marker rebuilds exactly; archived in round 13, Lane 16P-R13A's MINOR 6) (lane 'o').
# Its own probe, copied from the lane's scratch path 'g5_ast_rebuild_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 12 orchestrator check (read-only on the repo): after the G5 tool's switch to an ast-based insertion point,
does ``rewrite(reverse(f)) == f`` hold for every archived file carrying the tool's marker, and does round 11's
``p06`` now run its module-level statements through ``BASE`` without ``NameError``?

Run from the juniper-ml worktree root: python3 -B tmp/phase16-round12/orch/g5_ast_rebuild_check.py
"""

import importlib.util
import sys
from pathlib import Path

TOOL = Path("util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py")
spec = importlib.util.spec_from_file_location("g5tool", TOOL)
g5 = importlib.util.module_from_spec(spec)
sys.modules["g5tool"] = g5
spec.loader.exec_module(g5)

files = sorted(p for p in Path("util/ad-hoc").glob("*.py") if p != TOOL and g5.MARKER in p.read_text(encoding="utf-8"))
same, differ = [], []
for p in files:
    text = p.read_text(encoding="utf-8")
    rebuilt, _changes = g5.rewrite(g5.reverse(text))
    (same if rebuilt == text else differ).append(p.name)
added = [p.name for p in files if g5.ADDED in p.read_text(encoding="utf-8")]
print(f"files with the tool's marker (the tool excluded): {len(files)}")
print(f"  rewrite(reverse(f)) == f: {len(same)}")
print(f"  differ: {len(differ)}")
for n in differ:
    print(f"    {n}")
print(f"files carrying the tool's import line: {len(added)}")

p06 = Path("util/ad-hoc/2026-10-26_phase16_r11_a_p06_af_unix_bound.py")
lines = p06.read_text(encoding="utf-8").splitlines(keepends=True)
upto = next(i for i, ln in enumerate(lines) if ln.startswith("SYS_TMP = "))
ns = {}
exec(compile("".join(lines[: upto + 1]), str(p06), "exec"), ns)  # nosec B102 - the repo's own archived probe, imports and two assignments only
print(f"p06 through line {upto + 1}: BASE ends {ns['BASE'][-28:]!r}; Path bound: {'Path' in ns}")
