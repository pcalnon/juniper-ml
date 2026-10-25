# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p21_run_known_answers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 21: run util/ad-hoc/2026-10-10_push_order_repair_known_answers.py from the extracted freeze tree
(fz/), whose util/ad-hoc and reports/ are the freeze's, on the default transcript and on the parent control."""
import os
import subprocess
import sys
from pathlib import Path

FZ = Path(sys.argv[1])
SCR = Path(sys.argv[2])
env = dict(os.environ, TMPDIR=str(SCR))
for extra in ([], ["reports/e2e-canopy-2026-09-02/pacer-merged-live/f058-census-4f69524b-control.json"]):
    p = subprocess.run([sys.executable, "-I", "-B", "util/ad-hoc/2026-10-10_push_order_repair_known_answers.py", *extra], cwd=FZ, env=env, capture_output=True, text=True)
    print("=== args", extra, "exit", p.returncode)
    print(p.stdout[-2500:])
    if p.stderr.strip():
        print("STDERR:", p.stderr[-1500:])
