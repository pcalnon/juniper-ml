# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9A.qrbWIB/bin/pair_r8.py
# Written by Lane 12-R9A (measurement re-creation, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R9A: run each read-only CodeQL-edited round-8 probe verbatim and fixed on identical inputs; compare.

Compares exit code, stdout and stderr (each script's own directory normalised to <DIR>). Never runs r8_a_pair_r7
(it rmtree()s and rewrites Lane 12-R8A's pairs/ directory) or r8_b_extract (its only edit drops an unused import).
"""
import os
import subprocess
import sys
from pathlib import Path

S = Path(__file__).resolve().parent.parent
V, F = S / "verbatim_r8", S / "rebuild" / "util" / "ad-hoc"
EV = S / "pairs_ev"
P = "2026-10-10_phase12_r8_"
CASES = {
    "a_census_props": [str(EV / "f058-census-25c5c887-run1.json"), str(EV / "f058-census-4f69524b-control.json")],
    "a_inj_reader": [str(EV / "2026-10-10_failure_injection.json"), str(EV / "2026-10-10_failure_injection_run2_shim.json")],
    "a_own_counts": [str(S / "after" / "notes" / "JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md")],
    "a_cmp_reports": [str(S / "rep" / "r7.md"), str(S / "rep" / "r8.md")],
    "a_lane_census": [],
}
env = dict(os.environ, TMPDIR=str(S), PYTHONDONTWRITEBYTECODE="1")
bad = 0
for name, args in CASES.items():
    res = []
    for d in (V, F):
        r = subprocess.run([sys.executable, "-B", str(d / f"{P}{name}.py"), *args], capture_output=True, text=True, env=env, cwd=str(S), timeout=900)
        norm = lambda s, d=d: s.replace(str(d), "<DIR>")
        res.append((r.returncode, norm(r.stdout), norm(r.stderr)))
    same = res[0] == res[1]
    bad += not same
    print(f"{name}: exit {res[0][0]}/{res[1][0]}, stdout {len(res[0][1])}/{len(res[1][1])} chars, stderr {len(res[0][2])}/{len(res[1][2])} chars -> {'IDENTICAL' if same else 'DIFFERENT'}")
print("ALL IDENTICAL" if not bad else f"{bad} DIFFERENT")
