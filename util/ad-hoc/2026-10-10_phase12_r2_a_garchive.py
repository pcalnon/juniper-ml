# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R2A.LFK2b7/bin/garchive.py
# Written by Lane 12-R2A (measurement re-creation, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract a tree of paths at a commit into outdir via `git archive` (read-only on the repo).

usage: python3 -B garchive.py <repo> <commit> <outdir> <path> [<path> ...]
"""
import io
import subprocess
import sys
import tarfile
from pathlib import Path

repo, commit, outdir, *paths = sys.argv[1:]
data = subprocess.run(["git", "-C", repo, "archive", "--format=tar", commit, "--", *paths], check=True, capture_output=True).stdout
Path(outdir).mkdir(parents=True, exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(data)) as tf:
    members = [m for m in tf.getmembers() if not m.name.startswith("/") and ".." not in Path(m.name).parts]
    tf.extractall(outdir, members=members, filter="data")
    print(f"extracted {len(members)} members from {commit} into {outdir}")
