# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R2A.LFK2b7/bin/find_census.py
# Written by Lane 12-R2A (measurement re-creation, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""List every JSON under a tree that is a census v2 transcript (has raw.req / raw.lane / raw.fires), with its fires' 3rd field."""
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
n = 0
for p in sorted(root.rglob("*.json")):
    try:
        d = json.loads(p.read_text())
    except Exception:
        continue
    if not isinstance(d, dict):
        continue
    raw = d.get("raw")
    if not (isinstance(raw, dict) and "req" in raw and "lane" in raw and "fires" in raw):
        continue
    n += 1
    fires = raw["fires"]
    third = sorted({repr(f[2]) for f in fires}) if fires else []
    print(f"{p.relative_to(root)}  probe={d.get('probe')} sha={str(d.get('served_sha'))[:8]} req={len(raw['req'])} lane={len(raw['lane'])} fires={len(fires)} fire3rd={third} gate={len(raw.get('gate', []))}")
print("census v2 transcripts:", n)
