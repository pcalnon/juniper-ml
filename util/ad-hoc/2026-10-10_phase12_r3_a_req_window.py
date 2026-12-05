# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R3A.LICwzA/bin/req_window.py
# Written by Lane 12-R3A (measurement re-creation, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Print raw.req, raw.lane, raw.gate and raw.fires records of a census v2 JSON within a time window (ms)."""
import json
import sys

with open(sys.argv[1]) as fh:
    d = json.load(fh)
lo, hi = float(sys.argv[2]), float(sys.argv[3])
raw = d["raw"]
print("req kinds:", sorted({r[1] for r in raw["req"]}))
for name in ("req", "lane", "gate", "fires"):
    recs = raw.get(name) or []
    sel = [r for r in recs if isinstance(r, (list, tuple)) and isinstance(r[0], (int, float)) and lo <= r[0] <= hi]
    print(name, sel)
