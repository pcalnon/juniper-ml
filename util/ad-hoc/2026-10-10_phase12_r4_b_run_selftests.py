# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, /tmp/tmp.ejIeInSlRr/run_selftests.py
# Written by Lane 12-R4B (analysis review, adversarial, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Run the release trace's --self-test on every census v2 transcript; print each case's verdict line and the exit code."""
import os
import subprocess
import sys

S = "/tmp/tmp.ejIeInSlRr"
TOOL = os.path.join(S, "release_trace.py")
D = os.path.join(S, "census")
env = dict(os.environ, TMPDIR=S)
for name in sorted(os.listdir(D)):
    r = subprocess.run([sys.executable, "-B", "-I", TOOL, os.path.join(D, name), "--self-test"], capture_output=True, text=True, env=env, cwd=S)
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith("self-test") or "SELF-TEST" in ln or "REFUSED" in ln]
    print(f"== {name}: exit {r.returncode}")
    for ln in lines:
        print("   ", ln[:230])
    if r.stderr.strip():
        print("   STDERR:", r.stderr.strip()[-300:])
