#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6B.kagHIq/extract.py
# Written by Lane 12-R6B (analysis review, adversarial, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Extract files from git objects into the scratch dir (read-only on the repos).

Usage: python3 -B extract.py <repo> <rev> <outdir> <path> [<path> ...]
"""
import os
import subprocess
import sys

repo, rev, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
paths = sys.argv[4:]
os.makedirs(outdir, exist_ok=True)
for p in paths:
    out = os.path.join(outdir, p.replace("/", "__"))
    r = subprocess.run(["git", "-C", repo, "show", f"{rev}:{p}"], capture_output=True)
    if r.returncode != 0:
        print(f"FAIL {rev}:{p}: {r.stderr.decode(errors='replace').strip()}")
        continue
    with open(out, "wb") as fh:
        fh.write(r.stdout)
    print(f"OK {rev}:{p} -> {out} ({len(r.stdout)} bytes)")
