#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'edges.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print, for each window's final range in 2c433c1b's file, the line before it and the line after it, with indent and
width, so that each stop and each seam can be judged by eye.

    python3 edges.py <2c43 tree> CONST:first-last [...]
"""
import sys
from pathlib import Path

FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "H_PARENT": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_R25RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md",
    "H_R25F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "H_R26RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md",
    "H_R27RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",
}
root = Path(sys.argv[1])
cache = {}
for arg in sys.argv[2:]:
    const, rng = arg.split(":")
    a, b = (int(x) for x in rng.split("-"))
    lines = cache.setdefault(const, (root / FILES[const]).read_text(encoding="utf-8").split("\n"))
    for n in (a - 1, a, b, b + 1):
        s = lines[n - 1] if 0 < n <= len(lines) else "<none>"
        ind = len(s) - len(s.lstrip(" "))
        mark = "before" if n == a - 1 else "first " if n == a else "last  " if n == b else "after "
        print(f"{const:12s} {mark} {n:6d} [{ind:2d}] ({len(s):3d}) {s.lstrip(' ')[:120]}")
    print("-")
