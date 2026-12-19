# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R3A.LICwzA/bin/prescreen_all.py
# Written by Lane 12-R3A (measurement re-creation, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract every .py the diff base..head lists (from cwd's git) into dest, then run the prescreen copy on all of them."""
import subprocess
import sys
from pathlib import Path

base, head, dest, prescreen = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4]
names = subprocess.run(["git", "diff", "--name-only", "--diff-filter=d", base, head, "--", "*.py"], capture_output=True, text=True, check=True).stdout.split()
paths = []
for n in names:
    data = subprocess.run(["git", "show", f"{head}:{n}"], capture_output=True, check=True).stdout
    out = dest / n
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    paths.append(str(out))
print("files", len(paths))
r = subprocess.run([sys.executable, "-B", prescreen] + paths, capture_output=True, text=True)
print(r.stdout[-3000:])
print("exit", r.returncode, r.stderr[-1000:])
