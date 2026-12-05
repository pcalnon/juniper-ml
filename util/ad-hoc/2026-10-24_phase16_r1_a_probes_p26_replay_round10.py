# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p26_replay_round10.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 26: replay the 10-10 review's round-10 corrections pass (archived at the freeze) on a scratch
tree holding 80b059b7's ledger and evidence README, then compare the result with a0c731e2's two files
(Phase 16's "each pass is replayable from the previous freeze", sampled on its last round)."""
import filecmp
import os
import subprocess
import sys
from pathlib import Path

RP = Path(sys.argv[1])        # scratch tree with notes/ and reports/ at 80b059b7
PASS = Path(sys.argv[2])      # the archived pass script
A0_LEDGER = Path(sys.argv[3])  # a0c731e2's ledger
A0_README = Path(sys.argv[4])  # a0c731e2's README
env = dict(os.environ, TMPDIR=str(RP.parent))
p = subprocess.run([sys.executable, "-I", "-B", str(PASS), "--check"], cwd=RP, env=env, capture_output=True, text=True)
print("check exit", p.returncode, p.stdout[-600:], p.stderr[-600:])
p = subprocess.run([sys.executable, "-I", "-B", str(PASS)], cwd=RP, env=env, capture_output=True, text=True)
print("apply exit", p.returncode, p.stdout[-600:], p.stderr[-600:])
led = RP / "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
rd = RP / "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
print("ledger equals a0c731e2:", filecmp.cmp(led, A0_LEDGER, shallow=False))
print("README equals a0c731e2:", filecmp.cmp(rd, A0_README, shallow=False))
