# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A1.zSMUqG/pacer_hash.py
# Written by Lane 12-A1 (measurement re-creation, source-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Hash poll_pacer_js's output as Dash names an inline clientside function (read-only).

Usage: python3 -B -I pacer_hash.py <dashboard_manager.py> <stale_ms>
Extracts poll_pacer_js and the two PACER_* constants by AST, execs only them, and prints
sha256(js) for the metrics pacer (extra_input=True) and the status-bar pacer (extra_input=False).
"""
import ast
import hashlib
import json
import sys

with open(sys.argv[1], encoding="utf-8") as fh:
    src = fh.read()
stale_ms = int(sys.argv[2])
tree = ast.parse(src)
ns = {"json": json}
wanted_consts = {"PACER_STALE_RTT_FACTOR", "PACER_STALE_CAP_MS"}
for node in tree.body:
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id in wanted_consts:
        ns[node.target.id] = ast.literal_eval(node.value)
    if isinstance(node, ast.FunctionDef) and node.name == "poll_pacer_js":
        fn = ast.Module(body=[node], type_ignores=[])
        for arg in node.args.args:
            arg.annotation = None
        node.returns = None
        exec(compile(fn, "poll_pacer_js", "exec"), ns)
print("constants:", {k: ns[k] for k in sorted(wanted_consts)})
for key, extra in (("metrics-store-request", True), ("status-bar-request", False)):
    js = ns["poll_pacer_js"](key, stale_ms, extra_input=extra)
    print(key, hashlib.sha256(js.encode("utf-8")).hexdigest())
