# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_g5_reverse_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (orchestrator): for each probe the G5 tool rewrote (the copies in ``tmp/phase16-round34/g5_before/`` name
them), run ``util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py --reverse <archived file>`` (it takes one
file) and compare its output byte for byte with the pre-rewrite copy; writes each reverse output to
``tmp/phase16-round34/g5_reverse/`` and prints one line per file and a total. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_g5_reverse_check.py
"""

import subprocess  # nosec B404 - runs a repository script with fixed argv
import sys
from pathlib import Path

BEFORE = Path("tmp/phase16-round34/g5_before")
OUT = Path("tmp/phase16-round34/g5_reverse")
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
