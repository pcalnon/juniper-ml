#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p12_path_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p12: classify the branch's paths (f694a450..da8a682d) into the classes h1025's Changed list and the
PR body draft's Files name, and print any path no class covers, with counts per class."""

import re
import sys
from collections import Counter
from pathlib import Path

CLASSES = [
    ("ledger", re.compile(r"^notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE\.md$")),
    ("handoffs", re.compile(r"^prompts/thread-handoff_automated-prompts/HANDOFF_.*\.md$")),
    ("pacer-merged-live", re.compile(r"^reports/e2e-canopy-2026-09-02/pacer-merged-live/")),
    ("phase16-port", re.compile(r"^reports/e2e-canopy-2026-09-02/phase16-port/")),
    ("drafts", re.compile(r"^reports/e2e-canopy-2026-09-02/drafts/")),
    ("consensus", re.compile(r"^reports/e2e-canopy-2026-09-02/consensus/")),
    ("phase16 passes", re.compile(r"^util/ad-hoc/2026-1[01]-\d\d_phase16_ledger_round\d+_corrections\.py$")),
    ("phase16 lane probes", re.compile(r"^util/ad-hoc/2026-1[01]-\d\d_phase16_r\d+_[ab]_.*\.py$")),
    ("phase16 lane o", re.compile(r"^util/ad-hoc/2026-1[01]-\d\d_phase16_r\d+_o_.*\.py$")),
    ("phase16 orchestrator helpers", re.compile(r"^util/ad-hoc/2026-10-26_phase16_orchestrator_.*\.py$")),
    ("phase16 tools", re.compile(r"^util/ad-hoc/2026-10-2[34]_(phase16_|archive_phase16_).*\.py$")),
    ("2026-10-10 files", re.compile(r"^util/ad-hoc/2026-10-10_.*")),
    ("f058 repairs", re.compile(r"^util/ad-hoc/2026-10-0[45]_f058_.*")),
]


def main():
    paths = [p.strip() for p in Path(sys.argv[1]).read_text().splitlines() if p.strip()]
    counts = Counter()
    other = []
    for p in paths:
        for name, rx in CLASSES:
            if rx.search(p):
                counts[name] += 1
                break
        else:
            other.append(p)
    for name, _ in CLASSES:
        print(f"{name}: {counts[name]}")
    print(f"unclassified: {len(other)}")
    for p in other:
        print("   ", p)


if __name__ == "__main__":
    main()
