# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10A.q2NCDN/src/lines.py
# Written by Lane 12-R10A (measurement re-creation, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Print numbered lines from a file. Usage: python3 -B lines.py <file> <spec> [<spec> ...]; spec is N or A-B."""

import sys
from pathlib import Path


def main():
    path = sys.argv[1]
    lines = Path(path).read_text(encoding="utf-8", errors="replace").split("\n")
    for spec in sys.argv[2:]:
        if "-" in spec:
            a, b = (int(x) for x in spec.split("-"))
        else:
            a = b = int(spec)
        for n in range(a, b + 1):
            if 1 <= n <= len(lines):
                print(f"{n}: {lines[n - 1]}")
        print("--")


if __name__ == "__main__":
    main()
