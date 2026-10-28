#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p11_parent_agents_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 11: does the artifact cite the unversioned parent `Juniper/AGENTS.md` or `~/.claude/CLAUDE.md`
by line, or by a section name, which the 2026-10-27 edit could move? Prints each mention, trimmed.
"""

import re
import sys
from pathlib import Path

D = Path(sys.argv[1])
ledger = (D / "ledger.md").read_text(encoding="utf-8").splitlines()
start = next(i for i, l in enumerate(ledger) if l.startswith("## Phase 16"))
srcs = {"ledger": (ledger, start)}
for name in ("h1025.md", "parent_h1003.md", "h1021.md", "pr_body_draft.md", "h1026_round10.md"):
    srcs[name] = ((D / name).read_text(encoding="utf-8").splitlines(), 0)
pat = re.compile(r"Juniper/AGENTS\.md|parent `AGENTS\.md`|\.claude/CLAUDE\.md|Temporary [Ff]iles")
for name, (lines, s) in srcs.items():
    for i in range(s, len(lines)):
        m = pat.search(lines[i])
        if m:
            j = m.start()
            print(f"{name}:{i + 1}: ...{lines[i][max(0, j - 80):j + 120]}")
