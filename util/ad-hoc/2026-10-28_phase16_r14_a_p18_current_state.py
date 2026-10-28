#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p18_current_state.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p18: lines in c5bb0300's h1025, PR body draft and parent handoff that state a current head, open PR
or Dependabot bump, so each can be judged against what GitHub says now (2026-10-28 ~21:15Z)."""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "ext" / "c5bb0300"
FILES = [
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
]
PAT = re.compile(r"Dependabot|#235[567]|#2271|c77b7be5|a9a2db52|ccca5e98|9b1f4db7|`main` (?:is|was)|main is |3f0fb949|987ce3c1|open PR")


def main():
    for rel in FILES:
        for i, ln in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
            if PAT.search(ln):
                print(f"{rel.rsplit('/', 1)[-1][:40]}:{i}: {ln.strip()[:170]}")


if __name__ == "__main__":
    main()
