# Archived 2026-11-08: Phase 16 review, round 30, The orchestrator of round 30 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 30's findings and of which round-29 tools ran, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on with the banner tool's fix, its citation sweep, its short-line check, its building of the round-30 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r30_rewrap_briefs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap round 30's two lane briefs' list items at 118 by the spec builder's rule, through ``r30_rewrap_item.py``:
every numbered item (continuation indent 3) and every sub-bullet of Lane A's item 2 (indent 3, continuation 5). Lane
A's item 2 itself is left out, since the item tool would take its sub-bullets into its paragraph (it stops only at a
list marker no deeper than the item's own). Lane B has seven items. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round30/o/r30_rewrap_briefs.py
"""

import subprocess  # nosec B404 - runs the round's own tool with fixed argv
import sys

D = "reports/e2e-canopy-2026-09-02/drafts"
TOOL = "tmp/phase16-round30/o/r30_rewrap_item.py"
A = f"{D}/lane16PR30A_phase16_port_brief.md"
B = f"{D}/lane16PR30B_phase16_port_brief.md"
JOBS = [(A, p, "3") for p in ("1. **Replay", "3. **The banners", "4. **Re-derive", "5. **The G5", "6. **Round 29", "7. **Shape", "8. **The counts")]
JOBS += [(A, p, None) for p in ("   - **The fill.**", "   - **The builder and its test.**", "   - **The windows**", "   - **The appends.**", "   - **The in-place changes**")]
JOBS += [(B, f"{n}. **", "3") for n in range(1, 8)]

for path, prefix, rest in JOBS:
    argv = [sys.executable, "-B", TOOL, path, prefix, "118"] + ([rest] if rest else [])
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    print(f"{path.rsplit('/', 1)[1][:10]} {prefix!r}: {(r.stdout or r.stderr).strip()}")
    if r.returncode:
        sys.exit(1)
