# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rewrap_briefs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 33's two lane briefs at 118 by the spec builder's rule: each brief's entry-point paragraph
(continuation indent 0), every numbered item (continuation indent 3) and every sub-bullet of Lane A's item 2 (indent
3, continuation 5), through ``r33_rewrap_item.py``. Lane A's item 2 itself cannot go through the item tool, which would
take its sub-bullets into its paragraph (it stops only at a list marker no deeper than the item's own), so its lines up
to its first sub-bullet (now "The fork's drafts and the orchestrator's edits") are wrapped here by the builder's own
``wrap()`` (continuation indent 3). Lane B has eight items. Each brief's first paragraph, with its two long paths, is
wrapped by hand. Round 32's tool with its paths, prefixes and labels moved to round 33, written whole by the session
that runs round 33 (its copied form is ``tmp/phase16-round33/orch/pre_hand/r33_rewrap_briefs.py.txt``). Run from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_rewrap_briefs.py
"""

import importlib.util
import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys
from pathlib import Path

D = "reports/e2e-canopy-2026-09-02/drafts"
TOOL = "tmp/phase16-round33/o/r33_rewrap_item.py"
A = f"{D}/lane16PR33A_phase16_port_brief.md"
B = f"{D}/lane16PR33B_phase16_port_brief.md"
JOBS = [(A, "Your entry point is **round 32's pass", "0"), (B, "Your entry point is **round 32's findings", "0")]
JOBS += [(A, p, "3") for p in ("1. **Replay", "3. **The banners", "4. **Re-derive", "5. **The G5", "6. **Round 32", "7. **Shape", "8. **The counts")]
JOBS += [(A, p, None) for p in ("   - **The fork's drafts and the orchestrator's edits.**", "   - **The fill.**", "   - **The builder and its test.**", "   - **The windows**", "   - **The appends.**", "   - **The in-place changes**")]
JOBS += [(B, f"{n}. **", "3") for n in range(1, 9)]

for path, prefix, rest in JOBS:
    argv = [sys.executable, "-B", TOOL, path, prefix, "118"] + ([rest] if rest else [])
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{path.rsplit('/', 1)[1][:10]} {prefix!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)

spec = importlib.util.spec_from_file_location("b33", Path(TOOL).with_name("r33_spec_build.py"))
b33 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b33)
p = Path(A)
lines = p.read_text(encoding="utf-8").split("\n")
starts = [i for i, ln in enumerate(lines) if ln.startswith("2. **The spec builder")]
ends = [i for i, ln in enumerate(lines) if ln.startswith("   - **The fork's drafts and the orchestrator's edits.**")]
if len(starts) != 1 or len(ends) != 1 or ends[0] <= starts[0]:
    sys.exit("Lane A's item 2 or its first sub-bullet not found once")
i, j = starts[0], ends[0]
new = b33.wrap(" ".join(ln.strip() for ln in lines[i:j]), 118, b33.prefix("0"), b33.prefix("3"))
lines[i:j] = new
p.write_text("\n".join(lines), encoding="utf-8")
print(f"lane16PR33 '2. **The spec builder': {j - i} -> {len(new)} lines, widest {max(map(len, new))}")
