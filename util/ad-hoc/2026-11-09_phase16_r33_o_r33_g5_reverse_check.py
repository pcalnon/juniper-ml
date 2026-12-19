# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_g5_reverse_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (orchestrator): for each probe the G5 tool rewrote (the copies in ``tmp/phase16-round33/g5_before/`` name
them), run ``util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py --reverse <archived file>`` (it takes one
file) and compare its output byte for byte with the pre-rewrite copy; writes each reverse output to
``tmp/phase16-round33/g5_reverse/`` and prints one line per file and a total. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_g5_reverse_check.py
"""

import subprocess  # nosec B404 - runs a repository script with fixed argv
import sys
from pathlib import Path

BEFORE = Path("tmp/phase16-round33/g5_before")
OUT = Path("tmp/phase16-round33/g5_reverse")
OUT.mkdir(exist_ok=True)
same = 0
names = sorted(p.name for p in BEFORE.glob("*.py"))
for name in names:
    r = subprocess.run([sys.executable, "util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py", "--reverse", f"util/ad-hoc/{name}"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    (OUT / (name + ".txt")).write_text(r.stdout, encoding="utf-8")
    ok = r.returncode == 0 and r.stdout == (BEFORE / name).read_text(encoding="utf-8")
    same += ok
    print(f"{'SAME' if ok else 'DIFF'}  {name}  exit={r.returncode}")
print(f"TOTAL {same} of {len(names)} reverse to their pre-rewrite copies")
