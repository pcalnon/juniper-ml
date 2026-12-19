# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7B.YMiD9P/f055_values.py
# Written by Lane 12-R7B (analysis review, adversarial, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R7B: which status-bar fields changed on :8052 during F-055's census, and to which values."""
import json
import os
from collections import Counter

SCR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(SCR, "ev", "2026-10-10_status_bar_apply_census_merge_25c5c887.json"), encoding="utf-8") as f:
    d = json.load(f)
ch = d["store_changes"]
print("n changes", len(ch))
by = Counter((c[1], c[2]) for c in ch)
for (field, val), n in sorted(by.items()):
    print(f"  {field}: {val} x{n}")
print("server_status", d["server_status"])
