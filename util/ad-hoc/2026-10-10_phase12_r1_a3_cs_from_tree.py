# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/cs_from_tree.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Build canopy's DashboardManager from <src> and compare its pacers' clientside sha256 names with a capture's."""
import json, sys

src, capture = sys.argv[1], sys.argv[2]
sys.path.insert(0, src)
from frontend.dashboard_manager import DashboardManager  # noqa: E402

dm = DashboardManager({"title": "t", "update_interval": 1000, "server": {"host": "localhost", "port": 8050}})
tree = {str(e["output"]): (e.get("clientside_function") or {}).get("function_name") for e in dm.app._callback_list}
with open(capture) as fh:
    cap = {str(e["output"]): (e.get("clientside_function") or {}).get("function_name") for e in json.load(fh)}
for out in ("status-bar-request.data", "metrics-store-request.data"):
    print(out, "tree", (tree.get(out) or "")[:16], "capture", (cap.get(out) or "")[:16], "SAME" if tree.get(out) == cap.get(out) else "DIFFERENT")
n_cs = sum(1 for o in tree if tree[o])
n_diff = sum(1 for o in tree if tree[o] and cap.get(o) != tree[o])
print(f"clientside callbacks in tree {n_cs}; whose sha256 name differs from the capture's: {n_diff}")
