#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p09_g5_totals.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 09: every statement in the artifact of how many probes gate G5's rewrite covers.

Prints each line (file:line, trimmed) of Phase 16's ledger text, h1025, the parent and the PR body draft that
mentions G5 together with a count, or the rewrite tool's or a hand edit's coverage.
"""

import re
import sys
from pathlib import Path

D = Path(sys.argv[1])
ledger = (D / "ledger.md").read_text(encoding="utf-8").splitlines()
start = next(i for i, l in enumerate(ledger) if l.startswith("## Phase 16"))
srcs = {"ledger": (ledger, start)}
for name in ("h1025.md", "parent_h1003.md", "pr_body_draft.md", "probe_archive_runs.md"):
    srcs[name] = ((D / name).read_text(encoding="utf-8").splitlines(), 0)
pat = re.compile(r"(G5|home_path_literal_rewrite|by hand|--reverse|Path\.home\(\))")
num = re.compile(r"\b(6|7|13|70|8[0-9]|one|two|six|seven)\b")
for name, (lines, s) in srcs.items():
    for i in range(s, len(lines)):
        if pat.search(lines[i]) and num.search(lines[i]):
            print(f"{name}:{i + 1}: {lines[i][:230]}")
