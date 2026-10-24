# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9B.Bc7AbP/bin/replay.py
# Written by Lane 12-R9B (analysis review, adversarial, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Replay round 8's pass on 2df398ec's two files in a scratch tree; compare with 2c7fdd57's (read only on the repo)."""
import filecmp
import os
import shutil
import subprocess
import sys

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(S, "replay_tree")
L = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
R = "reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md"

if os.path.isdir(T):
    shutil.rmtree(T)
os.makedirs(os.path.join(T, os.path.dirname(L)))
os.makedirs(os.path.join(T, os.path.dirname(R)))
shutil.copyfile(os.path.join(S, "L7.md"), os.path.join(T, L))
shutil.copyfile(os.path.join(S, "R7.md"), os.path.join(T, R))
env = dict(os.environ)
env["TMPDIR"] = S
for args in (["--check"], []):
    r = subprocess.run([sys.executable, "-B", "-I", os.path.join(S, "pass8.py")] + args, cwd=T, capture_output=True, text=True, env=env)
    print("exit", r.returncode, "args", args)
    print(r.stdout[-1500:])
    print(r.stderr[-1500:])
print("ledger identical:", filecmp.cmp(os.path.join(T, L), os.path.join(S, "L8.md"), shallow=False))
print("readme identical:", filecmp.cmp(os.path.join(T, R), os.path.join(S, "R8.md"), shallow=False))
