# Archived 2026-10-30: Phase 16 review, round 20, The orchestrator of round 20 (its assembly of the round-20 common brief, its runs of the report and lane archives with their excludes, the prescreen and one hook on a path list, its re-derivation of #2360's conflicts with main, the branch's overlap with main and the primaries' reflogs, and its building of the round-20 pass from a span-safe spec) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r20_prescreen_list.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run the CodeQL prescreen on every path a list file names, one per line. Round 20's probes are dated 2026-10-30, which
the Phase 16 CodeQL fixer's ``2026-10-2[0-9]_`` glob does not match, so they are screened by path. Run from the
juniper-ml worktree root: python3 r20_prescreen_list.py <list file>"""

import subprocess  # nosec B404 - runs a repository script
import sys
from pathlib import Path

paths = [p for p in Path(sys.argv[1]).read_text(encoding="utf-8").split("\n") if p.strip()]
if not paths:
    sys.exit("the list names no path")
for p in paths:
    if not Path(p).is_file():
        sys.exit(f"not a file: {p}")
print(f"screening {len(paths)} file(s)", flush=True)
cmd = [sys.executable, "util/ad-hoc/2026-10-05_codeql_python_prescreen.py", *paths]
sys.exit(subprocess.run(cmd, check=False).returncode)  # nosec B603 - fixed argv, no shell
