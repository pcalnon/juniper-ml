# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R4A.B86lgL/bin/run_selftests.py
# Written by Lane 12-R4A (measurement re-creation, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Run the release trace's --self-test on each census v2 transcript; print each case line and the exit code.

usage (cwd = juniper-ml worktree): python3 -B run_selftests.py
"""
import glob
import os
import subprocess
import sys

TRACE = "util/ad-hoc/2026-10-05_f058_census_v2_release_trace.py"
R = "reports/e2e-canopy-2026-09-02"
files = [
    f"{R}/f058-census-v2/2026-10-05_census_live.json",
    *sorted(glob.glob(f"{R}/f058-census-v2/run2/*.json")),
    f"{R}/pacer-merged-live/f058-census-demo-training-parent-4f69524b.json",
    f"{R}/pacer-merged-live/f058-census-4f69524b-control.json",
    f"{R}/pacer-live/f058-census-run1.json",
    f"{R}/pacer-live/f058-census-run2.json",
    f"{R}/pacer-live/f058-census-run3-v2.json",
    f"{R}/pacer-live/f058-census-run4-final.json",
    f"{R}/pacer-merged-live/f058-census-25c5c887-run1.json",
    f"{R}/pacer-merged-live/f058-census-25c5c887-run2.json",
    f"{R}/pacer-merged-live/f058-census-demo-training-merge-25c5c887.json",
]
env = dict(os.environ)
env["PYTHONDONTWRITEBYTECODE"] = "1"
for f in files:
    p = subprocess.run([sys.executable, "-B", TRACE, f, "--self-test"], capture_output=True, text=True, env=env)
    print(f"#### {f}  exit={p.returncode}")
    for line in p.stdout.splitlines():
        if line.startswith("self-test") or line.startswith("SELF-TEST"):
            print("   ", line[:260])
    if p.stderr.strip():
        print("   STDERR:", p.stderr.strip()[-600:])
