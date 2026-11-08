#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'classify_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Classify the branch's 1,725 paths (pr_status_36f4.txt) into the PR body draft's Files categories.

Lane 16P-R31B probe. Prints counts per category and any path no category claims.
"""

import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent

RULES = [
    ("ledger", r"^notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE\.md$"),
    ("handoff h1025", r"^prompts/.*/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks"),
    ("round handoffs", r"^prompts/.*/HANDOFF_2026-1[01]-\d\d_canopy-phase16-round"),
    ("2026-10-10 handoffs", r"^prompts/.*/HANDOFF_2026-10-10_canopy-phase12-round"),
    ("h1021 / parent / INDEX", r"^prompts/.*/HANDOFF_2026-10-(21|03)_"),
    ("pacer-merged-live", r"^reports/e2e-canopy-2026-09-02/pacer-merged-live/"),
    ("phase16-port", r"^reports/e2e-canopy-2026-09-02/phase16-port/"),
    ("drafts", r"^reports/e2e-canopy-2026-09-02/drafts/"),
    ("consensus reports", r"^reports/e2e-canopy-2026-09-02/consensus/"),
    ("2026-10-10 util/ad-hoc", r"^util/ad-hoc/2026-10-10_"),
    ("census repairs", r"^util/ad-hoc/2026-10-0[45]_f058_"),
    ("phase16 tools", r"^util/ad-hoc/2026-10-2[34]_(phase16_canopy_line_relocator|phase16_home_path_literal_rewrite|archive_phase16_lane_probes|phase16_probes_codeql_fixes)\.py$"),
    ("orchestrator gate helpers", r"^util/ad-hoc/2026-10-26_phase16_orchestrator_.*\.py$"),
    ("round passes", r"^util/ad-hoc/20\d\d-\d\d-\d\d_phase16_ledger_round\d+_corrections\.py$"),
    ("gate scripts (.bash)", r"^util/ad-hoc/20\d\d-\d\d-\d\d_phase16_r\d+_o_.*\.bash$"),
    ("lane o scripts", r"^util/ad-hoc/20\d\d-\d\d-\d\d_phase16_r\d+_o_.*\.py$"),
    ("lane a/b/c probes", r"^util/ad-hoc/20\d\d-\d\d-\d\d_phase16_r\d+_[abc]_.*\.py$"),
]


def main():
    status = [ln.split("\t") for ln in (HERE / "pr_status_36f4.txt").read_text(encoding="utf-8").splitlines() if ln]
    counts = Counter()
    unclaimed = []
    for st, path in status:
        for name, rx in RULES:
            if re.search(rx, path):
                counts[name] += 1
                break
        else:
            unclaimed.append((st, path))
    for name, _ in RULES:
        print(f"{counts[name]:5d}  {name}")
    print(f"total {sum(counts.values())} + unclaimed {len(unclaimed)}")
    for st, p in unclaimed:
        print("  UNCLAIMED", st, p)


if __name__ == "__main__":
    main()
