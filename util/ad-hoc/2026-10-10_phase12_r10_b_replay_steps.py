# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10B.BoAldf/bin/replay_steps.py
# Written by Lane 12-R10B (analysis review, adversarial, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Print each step of a replay-block verify transcript: before/after state, position, and the replay-state responses."""
import json
import sys

with open(sys.argv[1], encoding="utf-8") as fh:
    data = json.load(fh)
print("serving", data.get("serving", {}).get("git_sha"))
print("initial", json.dumps(data.get("initial"), ensure_ascii=False))
for st in data["steps"]:
    print("==", st["label"], "| expect:", st.get("expect"))
    for side in ("before", "after"):
        s = st[side]
        print("  ", side, "pos", s["position"], "| play", s["play_text"], "| int_dis", s["interval_disabled"], "| ms", s["interval_ms"], "| slider", s["slider_value"], "| state", json.dumps(s["replay_state"]))
    print("   requests", st.get("requests"), "naming replay", st.get("requests_naming_replay"))
    for r in st.get("replay_state_responses", []):
        print("     resp", json.dumps(r, ensure_ascii=False)[:300])
print("verdicts", data.get("verdicts"))
print("final", json.dumps(data.get("final"), ensure_ascii=False))
