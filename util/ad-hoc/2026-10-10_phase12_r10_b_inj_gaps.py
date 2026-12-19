# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10B.BoAldf/bin/inj_gaps.py
# Written by Lane 12-R10B (analysis review, adversarial, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Print each injection's lane, kind, gap and verdict for every leg of a failure-injection transcript."""
import json
import sys

for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    print("##", path.rsplit("/", 1)[-1])
    for leg in data["legs"]:
        print(" leg", leg["label"], leg["served"]["git_sha"][:8])
        for inj in leg["injections"]:
            print("   ", inj["lane"], inj["kind"], "gap_s", inj.get("gap_s"), inj.get("verdict"), "|", inj.get("why"))
