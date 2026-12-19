# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R3A.LICwzA/bin/cmp_archive.py
# Written by Lane 12-R3A (measurement re-creation, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Compare rebuilt archived probes (scratch) with the committed ones at a commit, read via git show from cwd."""
import difflib
import subprocess
import sys
from pathlib import Path

commit = sys.argv[1]
mine = Path(sys.argv[2])
names = subprocess.run(["git", "ls-tree", "--name-only", commit, "util/ad-hoc/"], capture_output=True, text=True, check=True).stdout.split()
committed = sorted(n for n in names if Path(n).name.startswith("2026-10-10_phase12_r2_"))
print("committed r2 probes:", len(committed))
same = diff = 0
for n in committed:
    theirs = subprocess.run(["git", "show", f"{commit}:{n}"], capture_output=True, check=True).stdout
    p = mine / Path(n).name
    if not p.exists():
        print("MISSING in rebuild:", n)
        diff += 1
        continue
    ours = p.read_bytes()
    if ours == theirs:
        same += 1
    else:
        diff += 1
        print("DIFFER:", n)
        for line in list(difflib.unified_diff(theirs.decode().splitlines(), ours.decode().splitlines(), lineterm="", n=0))[:20]:
            print("   ", line)
extra = sorted(p.name for p in mine.glob("2026-10-10_phase12_r2_*.py") if f"util/ad-hoc/{p.name}" not in committed)
print("identical", same, "differ", diff, "extra in rebuild", extra)
