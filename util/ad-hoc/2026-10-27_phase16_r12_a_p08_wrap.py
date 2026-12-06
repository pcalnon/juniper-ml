#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p08_wrap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p08: lines over the 120-character wrap in h1025 and the ledger's Phase 16, before and after round 11.

Counts prose lines (not code, table or heading lines) over 120 characters at 6a098df8 (orig6a/) and 4dcd0cd7 (want/).

Usage: python3 p08_wrap.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODEISH = ("`", "|", "#", "http", "CANOPY", "grep", "ss ")
SETS = [
    ("h1025 at 6a098df8", "orig6a/h1025.md", 0),
    ("h1025 at 4dcd0cd7", "want/prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md", 0),
    ("ledger Phase 16 at 6a098df8", "orig6a/ledger.md", 13367),
    ("ledger Phase 16 at 4dcd0cd7", "want/notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md", 13367),
]


def main():
    for name, path, start in SETS:
        lines = (HERE / path).read_text(encoding="utf-8").split("\n")[start:]
        prose = [(i + start + 1, len(ln)) for i, ln in enumerate(lines) if len(ln) > 120 and not ln.lstrip().startswith(CODEISH)]
        big = [p for p in prose if p[1] > 150]
        print(f"{name}: prose lines over 120: {len(prose)}; max {max((n for _, n in prose), default=0)}; over 150: {big[:10]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
