# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R2A.LFK2b7/bin/cmp_dirs.py
# Written by Lane 12-R2A (measurement re-creation, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Compare files matching a glob in two directories byte for byte; print differing names and a short diff."""
import difflib
import sys
from pathlib import Path

a, b, pat = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
na = {p.name for p in a.glob(pat)}
nb = {p.name for p in b.glob(pat)}
print(f"{len(na)} in {a}, {len(nb)} in {b}; only in first {sorted(na - nb)}; only in second {sorted(nb - na)}")
same = diff = 0
for n in sorted(na & nb):
    x, y = (a / n).read_bytes(), (b / n).read_bytes()
    if x == y:
        same += 1
    else:
        diff += 1
        print("DIFFERS:", n)
        for line in list(difflib.unified_diff(x.decode().splitlines(), y.decode().splitlines(), lineterm="", n=0))[:12]:
            print("   ", line[:200])
print(f"identical {same}, differing {diff}")
