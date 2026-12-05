#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_siblings_and_2360_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 06: #2360's files against the branch's paths, and every statement the artifact makes about
the `/tmp` PRs, merge order and #2360's state (printed with its file and line, trimmed).
"""

import re
import sys
from pathlib import Path

D = Path(sys.argv[1])
pr = {l.split("\t")[1] for l in (D / "gh" / "pr2360_files.txt").read_text(encoding="utf-8").splitlines() if l}
br = {l.split("\t")[1] for l in (D / "branch_name_status.txt").read_text(encoding="utf-8").splitlines() if l}
print(f"#2360 files {len(pr)}; branch paths {len(br)}; shared {sorted(pr & br)}")

pat = re.compile(r"sibling|#774|#494|#244|#217|slacker|deploy#263|cascor#728|k8s#14|recurrence#225|cascor-client#187|"
                 r"eleven `/tmp`|ten `/tmp`|`/tmp` PRs|merges last|#2360 (?:merges|after|last)|DIRTY|auto-merge|auto_merge")
ledger = (D / "freeze" / "ledger.md").read_text(encoding="utf-8").splitlines()
start = next(i for i, l in enumerate(ledger) if l.startswith("## Phase 16"))
srcs = {"ledger": (ledger, start)}
for name in ("h1025.md", "parent_h1003.md", "h1021.md", "pr_body_draft.md", "h1026_round10.md"):
    srcs[name] = ((D / "freeze" / name).read_text(encoding="utf-8").splitlines(), 0)
for name, (lines, s) in srcs.items():
    for i in range(s, len(lines)):
        m = pat.search(lines[i])
        if m:
            j = m.start()
            print(f"{name}:{i + 1}: ...{lines[i][max(0, j - 100):j + 110]}")
