# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10A.q2NCDN/src/inj_read.py
# Written by Lane 12-R10A (measurement re-creation, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R10A: per run, per leg, per injection: lane, kind, gap_s (from the transcript's own field)."""

import json
import sys
from pathlib import Path


def walk_injections(leg):
    for key in ("injections", "results", "runs"):
        if isinstance(leg.get(key), list):
            return leg[key]
    return []


def main():
    for f in sys.argv[1:]:
        d = json.loads(Path(f).read_text(encoding="utf-8"))
        print("==", Path(f).name)
        for leg in d["legs"]:
            print("  leg keys:", sorted(leg)[:30])
            label = leg.get("label") or leg.get("leg") or leg.get("name")
            print("  leg:", label, leg.get("base") or leg.get("url"), leg.get("serving") or "")
            for inj in walk_injections(leg):
                lane = inj.get("lane")
                kind = inj.get("kind") or inj.get("mode")
                print(f"    {lane:<8} {kind:<6} gap_s={inj.get('gap_s')} verdict={inj.get('verdict')} next_tick_gap={inj.get('tick_gap_s', inj.get('next_tick_gap_s'))}")


if __name__ == "__main__":
    main()
