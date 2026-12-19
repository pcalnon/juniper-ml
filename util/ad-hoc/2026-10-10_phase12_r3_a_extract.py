# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R3A.LICwzA/bin/extract.py
# Written by Lane 12-R3A (measurement re-creation, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract files at a commit from the CURRENT worktree (cwd) into a destination directory, keeping layout."""
import subprocess
import sys
from pathlib import Path

commit = sys.argv[1]
dest = Path(sys.argv[2])
paths = sys.argv[3:]
for p in paths:
    if p.endswith("/"):
        names = subprocess.run(["git", "ls-tree", "--name-only", commit, p], capture_output=True, text=True, check=True).stdout.split()
    else:
        names = [p]
    for n in names:
        data = subprocess.run(["git", "show", f"{commit}:{n}"], capture_output=True, check=True).stdout
        out = dest / n
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        print(len(data), n)
