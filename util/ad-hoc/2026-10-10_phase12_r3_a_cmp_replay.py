# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R3A.LICwzA/bin/cmp_replay.py
# Written by Lane 12-R3A (measurement re-creation, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
import ast
import hashlib
import sys
from pathlib import Path

S = Path(sys.argv[1])
pairs = [
    ("notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",),
    ("reports/e2e-canopy-2026-09-02/pacer-merged-live/README.md",),
]
for (p,) in pairs:
    a = (S / "replay" / p).read_bytes()
    b = (S / "at3a" / p).read_bytes()
    print(p, "IDENTICAL" if a == b else "DIFFER", hashlib.sha256(a).hexdigest()[:16], hashlib.sha256(b).hexdigest()[:16], len(a), len(b))

src = (S / "pass_r2.py").read_text()
t = ast.parse(src)
for n in ast.walk(t):
    if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "SUBS":
        L = [e.elts[0].id for e in n.value.elts]
        print("subs", len(L), "LEDGER", L.count("LEDGER"), "README", L.count("README"))
