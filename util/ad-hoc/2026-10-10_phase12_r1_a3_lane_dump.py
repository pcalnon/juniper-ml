# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/lane_dump.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
import json, sys
with open(sys.argv[1]) as fh:
    d = json.load(fh)
raw = d["raw"]
print("t0", raw.get("t0"), "dispatches", raw.get("dispatches"), "errors", raw.get("errors")[:3] if raw.get("errors") else raw.get("errors"))
print("lane records", len(raw["lane"]))
for r in raw["lane"]:
    print("  LANE", r)
print("gate records", len(raw["gate"]))
for g in raw["gate"]:
    print("  GATE", g)
print("fires", raw["fires"])
for t in d.get("triggers", []):
    print("TRIG", {k: v for k, v in t.items() if k not in ("stats",)})
print("windows", d.get("baseline_window_ms"), d.get("idle_window_ms"))
