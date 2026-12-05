# Archived 2026-10-30: Phase 16 review, round 20, The orchestrator of round 20 (its assembly of the round-20 common brief, its runs of the report and lane archives with their excludes, the prescreen and one hook on a path list, its re-derivation of #2360's conflicts with main, the branch's overlap with main and the primaries' reflogs, and its building of the round-20 pass from a span-safe spec) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r20_hook_on_list.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run one pre-commit hook on every path a list file names, at once. Run from the juniper-ml worktree root:
TMPDIR=<repo>/tmp python3 r20_hook_on_list.py <hook id> <list file> [<pre-commit binary>]"""

import subprocess  # nosec B404 - runs pre-commit with fixed argv
import sys
from pathlib import Path

hook, listing = sys.argv[1], sys.argv[2]
binary = sys.argv[3] if len(sys.argv) > 3 else "/opt/miniforge3/bin/pre-commit"
paths = [p for p in Path(listing).read_text(encoding="utf-8").split("\n") if p.strip()]
if not paths:
    sys.exit("the list names no path")
print(f"{hook} on {len(paths)} path(s)", flush=True)
sys.exit(subprocess.run([binary, "run", hook, "--files", *paths], check=False).returncode)  # nosec B603
