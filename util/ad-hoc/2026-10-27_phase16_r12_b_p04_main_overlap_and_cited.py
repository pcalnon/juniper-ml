#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_main_overlap_and_cited.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 04: does anything main gained since f694a450 touch a path this branch changes or cites?

Inputs (all in this lane's scratch): gh/main_since_f694a450_files.txt (status, filename, previous filename; from
`gh api .../compare/f694a450...main`), branch_name_status.txt (`git diff --name-status f694a450 4dcd0cd7`), and the
freeze's text files under freeze/ (Phase 16's ledger section, h1025, the parent, h1021, the round-10 handoff and the
PR body draft). Prints the shared paths, and every repo path the artifact cites that main changed.
"""

import re
import sys
from pathlib import Path

D = Path(sys.argv[1])
main_files = {}
for line in (D / "gh" / "main_since_f694a450_files.txt").read_text(encoding="utf-8").splitlines():
    parts = line.split("\t")
    main_files[parts[1]] = (parts[0], parts[2] if len(parts) > 2 else "")
branch = {l.split("\t")[1] for l in (D / "branch_name_status.txt").read_text(encoding="utf-8").splitlines()}
print(f"main since f694a450: {len(main_files)} files; branch: {len(branch)} paths")
shared = sorted(branch & set(main_files))
renamed_from = sorted(p for p, (_s, prev) in main_files.items() if prev and prev in branch)
print(f"shared paths: {len(shared)} {shared}")
print(f"main renames from a branch path: {renamed_from}")

ledger = (D / "freeze" / "ledger.md").read_text(encoding="utf-8").splitlines()
start = next(i for i, l in enumerate(ledger) if l.startswith("## Phase 16"))
texts = {"ledger Phase 16": "\n".join(ledger[start:])}
for name in ("h1025.md", "parent_h1003.md", "h1021.md", "h1026_round10.md", "pr_body_draft.md"):
    texts[name] = (D / "freeze" / name).read_text(encoding="utf-8")

token = re.compile(r"`([A-Za-z0-9_./~$-]+\.(?:bash|sh|py|md|yaml|yml|json|toml|cfg|txt))(?::[0-9,-]+)?`")
cited = {}
for name, text in texts.items():
    for m in token.finditer(text):
        cited.setdefault(m.group(1), set()).add(name)
hits = []
for path, where in sorted(cited.items()):
    for mf, (status, _prev) in main_files.items():
        if mf == path or mf.endswith("/" + path):
            hits.append((mf, status, sorted(where)))
print(f"cited repo paths (backticked, with an extension): {len(cited)}; changed on main: {len(hits)}")
for mf, status, where in hits:
    print(f"  {status:9s} {mf}  <- cited in {where}")
