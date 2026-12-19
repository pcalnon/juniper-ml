# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10B.BoAldf/bin/phase9_samples.py
# Written by Lane 12-R10B (analysis review, adversarial, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Print Phase 9 demo-drive samples per leg: allow and deny arms, first N samples, every key."""
import json
import sys

with open(sys.argv[1], encoding="utf-8") as fh:
    data = json.load(fh)
n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
for leg in data["legs"]:
    print("== leg", leg["label"], leg["serving"]["git_sha"][:8])
    print("  flag_on", json.dumps(leg["flag_on"])[:200])
    print("  stop", json.dumps(leg["stop"])[:200])
    print("  flag_off", json.dumps(leg["flag_off"])[:200])
    print("  verdicts", json.dumps(leg["verdicts"], ensure_ascii=False)[:600])
    for arm in ("allow_samples", "deny_samples"):
        print("  --", arm, len(leg[arm]))
        for s in leg[arm][:n]:
            print("    ", json.dumps(s, ensure_ascii=False)[:400])
        print("     ...")
        for s in leg[arm][-2:]:
            print("    ", json.dumps(s, ensure_ascii=False)[:400])
