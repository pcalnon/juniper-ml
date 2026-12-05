# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7B.YMiD9P/replay.py
# Written by Lane 12-R7B (analysis review, adversarial, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R7B: replay round 6's pass on 3e755469's two files in a scratch tree; compare with edf8984a's."""
import hashlib
import os
import shutil
import subprocess
import sys

SCR = os.path.dirname(os.path.abspath(__file__))
os.environ["TMPDIR"] = SCR
TREE = os.path.join(SCR, "replay_tree")
if os.path.exists(TREE):
    shutil.rmtree(TREE)
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
README = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
os.makedirs(os.path.join(TREE, os.path.dirname(LEDGER)))
os.makedirs(os.path.join(TREE, os.path.dirname(README)))
shutil.copy(os.path.join(SCR, "ledger_r5.md"), os.path.join(TREE, LEDGER))
shutil.copy(os.path.join(SCR, "readme_r5.md"), os.path.join(TREE, README))
for args in (["--check"], []):
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(SCR, "pass6.py")] + args, cwd=TREE, capture_output=True, text=True)
    print("rc", r.returncode, r.stdout.strip(), r.stderr.strip()[:300])


def h(p):
    with open(p, "rb") as f:
        b = f.read()
    return hashlib.sha256(b).hexdigest()[:16], len(b)


print("ledger replay", h(os.path.join(TREE, LEDGER)), "edf8984a", h(os.path.join(SCR, "ledger_r6.md")))
print("readme replay", h(os.path.join(TREE, README)), "edf8984a", h(os.path.join(SCR, "readme_r6.md")))
