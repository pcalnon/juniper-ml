# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 9 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R9A.qrbWIB/bin/outputs_census.py
# Written by Lane 12-R9A (measurement re-creation, on round 8's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round9.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R9A: census every dash Output(...) in a canopy src tree; report n_intervals Outputs and Outputs on named ids.

Usage: python3 -I -B outputs_census.py <src-root> [id ...]
Resolves an Output's first argument when it is a string literal, a module-level Name bound to a string, or a
DashboardConstants-like attribute it cannot resolve (printed raw). Read-only.
"""
import ast
import sys
from pathlib import Path

root = Path(sys.argv[1])
want_ids = set(sys.argv[2:])
n_files = n_outputs = 0
hits_nint = []
hits_ids = []
setprops = []
for p in sorted(root.rglob("*.py")):
    if "/tests/" in str(p):
        continue
    src = p.read_text(encoding="utf-8")
    n_files += 1
    tree = ast.parse(src)
    consts = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            val = node.value
            if isinstance(val, ast.Constant) and isinstance(val.value, str):
                for t in targets:
                    if isinstance(t, ast.Name):
                        consts[t.id] = val.value
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func
            name = fn.attr if isinstance(fn, ast.Attribute) else (fn.id if isinstance(fn, ast.Name) else None)
            if name == "Output" and len(node.args) >= 2:
                n_outputs += 1
                a0, a1 = node.args[0], node.args[1]
                cid = a0.value if isinstance(a0, ast.Constant) else consts.get(a0.id, "?" + a0.id) if isinstance(a0, ast.Name) else ast.unparse(a0)
                prop = a1.value if isinstance(a1, ast.Constant) else ast.unparse(a1)
                if prop == "n_intervals":
                    hits_nint.append((str(p.relative_to(root)), node.lineno, cid, prop))
                if cid in want_ids:
                    hits_ids.append((str(p.relative_to(root)), node.lineno, cid, prop))
    for i, line in enumerate(src.splitlines(), 1):
        if "set_props" in line and ("n_intervals" in line or any(w in line for w in want_ids)):
            setprops.append((str(p.relative_to(root)), i, line.strip()[:160]))
print(f"files {n_files}, Output calls {n_outputs}")
print(f"Outputs of n_intervals: {len(hits_nint)}")
for h in hits_nint:
    print("  ", h)
print(f"Outputs on {sorted(want_ids)}: {len(hits_ids)}")
for h in hits_ids:
    print("  ", h)
print(f"set_props lines naming n_intervals or those ids: {len(setprops)}")
for h in setprops:
    print("  ", h)
