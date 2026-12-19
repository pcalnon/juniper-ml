# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 8 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R8B.h5n4yT/bin/lines.py
# Written by Lane 12-R8B (analysis review, adversarial, on round 7's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round8.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Print given 1-based line numbers (with +/- context) of a file in the scratch tree (read only)."""
import sys
from pathlib import Path

path = Path(sys.argv[1])
ctx = int(sys.argv[2])
lines = path.read_text(encoding="utf-8").splitlines()
for a in sys.argv[3:]:
    n = int(a)
    print(f"== {n}")
    for k in range(max(1, n - ctx), min(len(lines), n + ctx) + 1):
        print(f"{k}: {lines[k - 1][:420]}")
