# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R2A.LFK2b7/bin/gx.py
# Written by Lane 12-R2A (measurement re-creation, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract files from a git object store at a commit into a target dir, keeping repo layout.

usage: python3 -B gx.py <repo> <commit> <outdir> <path> [<path> ...]
Read-only: only runs `git -C <repo> show <commit>:<path>` and `git -C <repo> ls-tree`.
"""
import subprocess
import sys
from pathlib import Path

repo, commit, outdir, *paths = sys.argv[1:]
for p in paths:
    data = subprocess.run(["git", "-C", repo, "show", f"{commit}:{p}"], check=True, capture_output=True).stdout
    out = Path(outdir) / p
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"{commit} {p} -> {out} ({len(data)} bytes)")
