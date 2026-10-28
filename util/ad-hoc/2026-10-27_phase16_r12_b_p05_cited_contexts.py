#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_cited_contexts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 05: print the context of each citation p04 matched against a file main changed.

Reads the freeze's extracted texts (Phase 16's ledger section, the parent, h1021, h1025) from the directory given.
"""

import sys
from pathlib import Path

D = Path(sys.argv[1])
ledger = (D / "ledger.md").read_text(encoding="utf-8").splitlines()
start = next(i for i, l in enumerate(ledger) if l.startswith("## Phase 16"))
srcs = {
    "ledger": (ledger, start),
    "parent": ((D / "parent_h1003.md").read_text(encoding="utf-8").splitlines(), 0),
    "h1021": ((D / "h1021.md").read_text(encoding="utf-8").splitlines(), 0),
    "h1025": ((D / "h1025.md").read_text(encoding="utf-8").splitlines(), 0),
}
pats = ["`AGENTS.md`", "`CHANGELOG.md`", "`pyproject.toml`", "requirements_ci.txt`", "replay_redrive.py`", "`README.md`",
        "test_claude_agent_guard.py`"]
for name, (lines, s) in srcs.items():
    for i in range(s, len(lines)):
        for p in pats:
            if p in lines[i]:
                j = lines[i].index(p)
                print(f"{name}:{i + 1}: ...{lines[i][max(0, j - 110):j + 70]}")
