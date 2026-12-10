# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, tmp.ARbJPNm0rf/bin/inj.py
# Written by Lane 12-R3B (analysis review, adversarial, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Re-derive each injection's gap to the next request, by leg, lane and kind (round-3 lane, read-only)."""
import json
import sys

for path in sys.argv[1:]:
    with open(path) as fh:
        d = json.load(fh)
    for leg in d["legs"]:
        for inj in leg["injections"]:
            after = inj.get("after") or []
            nxt = after[0] if after else {}
            tick = next((a for a in after if a.get("reason") == "tick" or "n_intervals" in a), None)
            print(path, leg["label"], inj["lane"], inj["kind"], "bound_before", round(3 * (inj.get("max_rtt_ms_before") or 0) / 1000, 2) if inj.get("max_rtt_ms_before") else None,
                  "next", nxt.get("reason"), nxt.get("dt_s"), "first_tick", (tick or {}).get("dt_s"))
