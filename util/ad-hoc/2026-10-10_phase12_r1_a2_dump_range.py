# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12a2.a3XwwV/bin/dump_range.py
# Written by Lane 12-A2 (measurement re-creation, raw-evidence-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Dump raw.req, raw.lane, raw.gate, raw.fires records of a census transcript in [lo, hi] ms, merged by time."""
import json
import sys

path, lo, hi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
with open(path) as fh:
    d = json.load(fh)
raw = d["raw"]
rows = []
for i, r in enumerate(raw["req"]):
    if lo <= r[0] <= hi:
        rows.append((r[0], 0, i, "req", r))
for i, r in enumerate(raw["lane"]):
    if lo <= r[0] <= hi:
        rows.append((r[0], 1, i, "lane", r))
for i, r in enumerate(raw["gate"]):
    if lo <= r[0] <= hi:
        rows.append((r[0], 2, i, "gate", r))
for i, r in enumerate(raw["fires"]):
    if lo <= r[0] <= hi:
        rows.append((r[0], 3, i, "fire", r))
# keep original order within the same list; merge by time then list order index
rows.sort(key=lambda x: (x[0], x[1], x[2]))
for t, _, i, kind, r in rows:
    print(f"{t:>9} {kind:5s} #{i:<5d} {json.dumps(r)}")
