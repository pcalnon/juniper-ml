# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R3A.LICwzA/bin/census_peek.py
# Written by Lane 12-R3A (measurement re-creation, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Peek into an F-058 census v2 JSON: triggers, req record format, lane and gate records."""
import json
import sys

with open(sys.argv[1]) as fh:
    d = json.load(fh)
print("triggers:")
for t in d["triggers"]:
    print("  ", json.dumps(t)[:600])
raw = d["raw"]
print("req[0:12]:", raw["req"][:12])
print("req kinds:", sorted({r[1] for r in raw["req"]}))
print("lane:", raw["lane"])
print("gate:", raw["gate"])
print("baseline_window_ms", d["baseline_window_ms"], "idle_window_ms", d["idle_window_ms"])
