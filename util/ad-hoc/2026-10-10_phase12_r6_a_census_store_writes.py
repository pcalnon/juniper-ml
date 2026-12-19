# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6A.EYWGbA/scripts/census_store_writes.py
# Written by Lane 12-R6A (measurement re-creation, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R6A's own reader: per census transcript, the raw `req` records by kind, and the answers by their
fourth field (outputs carried). Merge feeder: 2 outputs (store + ack); parent feeder: 1 (store)."""
import collections
import json
import sys
from pathlib import Path

EV = Path(sys.argv[1])
for name, n_out in (("run1.json", 2), ("run2.json", 2), ("demo_merge.json", 2), ("control.json", 1), ("demo_parent.json", 1)):
    d = json.loads((EV / name).read_text())
    req = d["raw"]["req"]
    kinds = collections.Counter(r[1] for r in req)
    answers = [r for r in req if r[1] == "A"]
    by4 = collections.Counter(r[3] for r in answers)
    wrote = [r for r in answers if r[3] == n_out]
    ids = [r[2] for r in wrote]
    times = [round(r[0] / 1000, 1) for r in wrote]
    print(f"{name}: served {d.get('served_sha', '')[:8]} kinds={dict(kinds)} answers={len(answers)} fourth-field={dict(sorted(by4.items()))} "
          f"store-writing answers (fourth=={n_out}): {len(wrote)} ids={ids} t_s={times}")
    other = sorted({r[1] for r in req} - {"A", "W"})
    if other:
        print("   other kinds:", other, [r for r in req if r[1] in other][:5])
