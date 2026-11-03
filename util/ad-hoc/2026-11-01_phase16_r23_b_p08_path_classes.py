#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23B (adversarial on round 22's changes: O13's pulls, the relaunch bar, the trio-stop copies' retention and who cites them, the legs' control stream, the outputs rule's new drivers, the banners, the demo copies, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_path_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23B probe 08: classify a branch's changed paths (one per line) into the classes h1025's Changed list and
the PR body draft's Files name, and print each class's count and any path in no class.

Usage: python3 p08_path_classes.py <branch_paths.txt>
"""

import re
import sys
from collections import Counter, defaultdict

CLASSES = [
    ("ledger", re.compile(r"^notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE\.md$")),
    ("prompts", re.compile(r"^prompts/thread-handoff_automated-prompts/HANDOFF_[^/]+\.md$")),
    ("pacer-merged-live", re.compile(r"^reports/e2e-canopy-2026-09-02/pacer-merged-live/")),
    ("phase16-port", re.compile(r"^reports/e2e-canopy-2026-09-02/phase16-port/")),
    ("drafts-1010-briefs", re.compile(r"^reports/e2e-canopy-2026-09-02/drafts/lane12")),
    ("drafts-1010-prbody", re.compile(r"^reports/e2e-canopy-2026-09-02/drafts/phase12_pr_body_draft\.md$")),
    ("drafts-p16-prbody", re.compile(r"^reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft\.md$")),
    ("drafts-p16-briefs", re.compile(r"^reports/e2e-canopy-2026-09-02/drafts/lane16P")),
    ("consensus-1010", re.compile(r"^reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_")),
    ("consensus-p16", re.compile(r"^reports/e2e-canopy-2026-09-02/consensus/2026-1[01]-\d\d_validator_reports_phase16_")),
    ("adhoc-1010-phase12-passes", re.compile(r"^util/ad-hoc/2026-10-10_phase12_ledger_round\d+_corrections\.py$")),
    ("adhoc-1010-phase12-probes", re.compile(r"^util/ad-hoc/2026-10-10_phase12_r\d+_")),
    ("adhoc-1010-other", re.compile(r"^util/ad-hoc/2026-10-10_")),
    ("adhoc-p16-passes", re.compile(r"^util/ad-hoc/2026-1[01]-\d\d_phase16_ledger_round\d+_corrections\.py$")),
    ("adhoc-p16-lane-o", re.compile(r"^util/ad-hoc/2026-1[01]-\d\d_phase16_r\d+_o_")),
    ("adhoc-p16-lane-ab", re.compile(r"^util/ad-hoc/2026-1[01]-\d\d_phase16_r\d+_[a-c]_")),
    ("adhoc-p16-r1", re.compile(r"^util/ad-hoc/2026-10-2[3-4]_phase16_")),
    ("adhoc-p16-orch", re.compile(r"^util/ad-hoc/2026-10-26_phase16_orchestrator_")),
    ("adhoc-p16-other", re.compile(r"^util/ad-hoc/2026-1[01]-\d\d_(phase16|archive_phase16)")),
    ("adhoc-census-repairs", re.compile(r"^util/ad-hoc/2026-10-0[45]_f058_")),
]


def main():
    with open(sys.argv[1]) as fh:
        paths = [ln.strip() for ln in fh if ln.strip()]
    cnt = Counter()
    members = defaultdict(list)
    unclassed = []
    for p in paths:
        for name, rx in CLASSES:
            if rx.search(p):
                cnt[name] += 1
                members[name].append(p)
                break
        else:
            unclassed.append(p)
    print("TOTAL", len(paths))
    for name, _ in CLASSES:
        print(f"{name:28s} {cnt[name]}")
    print("UNCLASSED", len(unclassed))
    for p in unclassed:
        print("  ", p)
    for name in ("adhoc-p16-other", "adhoc-p16-r1", "adhoc-census-repairs", "adhoc-1010-other", "phase16-port"):
        print(f"--- {name}")
        for p in members[name][:40]:
            print("  ", p)


if __name__ == "__main__":
    main()
