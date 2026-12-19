#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9B (adversarial on round 8's changes: the guard check, O13 and the /tmp writes, item 35's guards, A9 and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_pr2360_patches.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9B probe 05: print the patches of juniper-ml#2360 for the files this artifact cites.

Reads the saved `gh api repos/pcalnon/juniper-ml/pulls/2360/files` output (a JSON list, or several lists
concatenated by --paginate) and prints the patch of each named file. Writes nothing.
"""
import json
import sys
from pathlib import Path

D = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round9/lane16PR9B"
raw = (D / "pr2360_files.json").read_text(encoding="utf-8")
dec = json.JSONDecoder()
items, i = [], 0
while i < len(raw):
    while i < len(raw) and raw[i].isspace():
        i += 1
    if i >= len(raw):
        break
    obj, i = dec.raw_decode(raw, i)
    items.extend(obj if isinstance(obj, list) else [obj])
want = sys.argv[1:]
for it in items:
    if not want or it["filename"] in want:
        print(f"===== {it['filename']} (+{it['additions']} -{it['deletions']})")
        print(it.get("patch", "<no patch>"))
