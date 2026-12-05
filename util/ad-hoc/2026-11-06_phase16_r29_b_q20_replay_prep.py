#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q20_replay_prep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Prepare a replay tree for round 28's pass: write c5e1a1bb's version of each of the nine files the pass changes
under argv[1] (a scratch directory), at the same relative paths, and 2c433c1b's versions under argv[2], by
`git show` run with cwd at the worktree (argv[3]). Then the pass is run separately with cwd argv[1]."""
import subprocess
import sys
from pathlib import Path

FILES = [
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",
]
before, after, wt = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
for rev, root in (("c5e1a1bb", before), ("2c433c1b", after)):
    for f in FILES:
        out = subprocess.run(["git", "show", f"{rev}:{f}"], cwd=wt, capture_output=True, check=True).stdout
        p = root / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(out)
print("prepared", len(FILES), "files in each tree")
