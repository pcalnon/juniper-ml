# Archived 2026-10-28: Phase 16 review, round 14, The orchestrator of round 14 (its indent check on a round pass's old strings, its re-indent of the round-14 pass's h1025 texts, and its CodeQL prescreen of the PR's Python files; archived in round 15, as the round-14 handoff owes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r14_prescreen_pr_py.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run the CodeQL prescreen on every .py path listed in a file (the PR's Python files), and its known-answer test
first, printing the prescreen's summary and any predicted alert.

Usage: python3 r14_prescreen_pr_py.py <file of .py paths>
"""

import subprocess  # nosec B404 - runs a repository script with fixed argv
import sys
from pathlib import Path

PRESCREEN = "util/ad-hoc/2026-10-05_codeql_python_prescreen.py"
paths = [p for p in Path(sys.argv[1]).read_text(encoding="utf-8").split() if p.endswith(".py")]
ka = subprocess.run([sys.executable, "-B", PRESCREEN, "--known-answer"], capture_output=True, text=True)  # nosec B603
print("known answer:", ka.returncode, (ka.stdout + ka.stderr).strip().splitlines()[-1:])
r = subprocess.run([sys.executable, "-B", PRESCREEN, *paths], capture_output=True, text=True)  # nosec B603
out = (r.stdout + r.stderr).strip().splitlines()
print("exit", r.returncode)
for line in out[-15:]:
    print("  ", line[:200])
