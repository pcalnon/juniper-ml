# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10A.q2NCDN/src/phase9_read.py
# Written by Lane 12-R10A (measurement re-creation, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R10A: read Phase 9's demo drive transcript: per leg, label/base, deny samples' first few status texts."""

import json
import sys
from pathlib import Path


def main():
    d = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print("top keys:", sorted(d))
    for leg in d["legs"]:
        keys = sorted(leg)
        print("== leg", leg.get("label"), leg.get("base"), "keys:", keys)
        print("   verdicts:", leg.get("verdicts"))
        st = leg.get("stop")
        print("   stop:", (st[0] if isinstance(st, (list, tuple)) else st) if st is not None else None)
        allow = leg.get("allow_samples") or []
        print("   allow n:", len(allow), "running:", sum(1 for s in allow if s.get("is_running")))
        for s in (leg.get("deny_samples") or [])[:6]:
            print("   deny", {k: s.get(k) for k in ("t_s", "status_text", "is_running", "step", "phase", "button_disabled") if k in s})
        dl = leg.get("deny_samples") or []
        if dl:
            print("   deny last", {k: dl[-1].get(k) for k in ("t_s", "status_text", "is_running", "step") if k in dl[-1]}, "n", len(dl))
            print("   deny texts", sorted({str(s.get("status_text")) for s in dl}))


if __name__ == "__main__":
    main()
