# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6A.EYWGbA/scripts/replay_driver.py
# Written by Lane 12-R6A (measurement re-creation, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R6A: replay round 5's pass on 7942895d's two files and compare byte for byte with 3e755469's."""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

S = Path(__file__).resolve().parent.parent
os.environ["TMPDIR"] = str(S)
REPLAY = S / "replay"
PASS = S / "scripts" / "round5_pass.py"
FILES = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": S / "at3e" / "ledger.md",
    "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md": S / "at3e" / "README.md",
}
for args in (["--check"], []):
    r = subprocess.run([sys.executable, "-B", str(PASS), *args], cwd=REPLAY, capture_output=True, text=True, env=os.environ)
    print("pass", args, "rc", r.returncode, r.stdout.strip(), r.stderr.strip())
for rel, ref in FILES.items():
    a = (REPLAY / rel).read_bytes()
    b = ref.read_bytes()
    print(rel, "IDENTICAL" if a == b else "DIFFERENT", hashlib.sha256(a).hexdigest()[:16], hashlib.sha256(b).hexdigest()[:16], len(a), len(b))
