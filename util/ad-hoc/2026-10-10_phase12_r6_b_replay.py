#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6B.kagHIq/replay.py
# Written by Lane 12-R6B (analysis review, adversarial, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Replay round 5's pass on copies of 7942895d's two files, in scratch only, and compare to 3e755469's."""
import hashlib
import os
import shutil
import subprocess
import sys

S = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(S, "replay_tree")
if os.path.exists(root):
    shutil.rmtree(root)
os.makedirs(os.path.join(root, "notes"))
os.makedirs(os.path.join(root, "reports/e2e-canopy-2026-09-02/pacer-merged-live"))
L = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
R = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"
shutil.copy(os.path.join(S, "r4", L.replace("/", "__")), os.path.join(root, L))
shutil.copy(os.path.join(S, "r4", R.replace("/", "__")), os.path.join(root, R))
pas = os.path.join(S, "r5", "util__ad-hoc__2026-10-10_phase12_ledger_round5_corrections.py")
env = dict(os.environ)
env["TMPDIR"] = S
for args in (["--check"], []):
    r = subprocess.run([sys.executable, "-B", "-I", pas] + args, cwd=root, capture_output=True, text=True, env=env)
    print("rc", r.returncode, r.stdout.strip(), r.stderr.strip())
for p in (L, R):
    with open(os.path.join(root, p), "rb") as fh:
        a = fh.read()
    with open(os.path.join(S, "r5", p.replace("/", "__")), "rb") as fh:
        b = fh.read()
    print(p, "IDENTICAL" if a == b else "DIFFERENT", hashlib.sha256(a).hexdigest()[:12], hashlib.sha256(b).hexdigest()[:12])
