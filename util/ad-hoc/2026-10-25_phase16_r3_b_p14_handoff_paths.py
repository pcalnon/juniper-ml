#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p14_handoff_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: every repository path the new handoff names must exist at 5b6fdb57 (blob or directory)."""
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
tree = {ln.split(" ", 1)[1] for ln in (OUT / "lstree_5b6f.txt").read_text().splitlines()}
dirs = set()
for p in tree:
    parts = p.split("/")
    for k in range(1, len(parts)):
        dirs.add("/".join(parts[:k]))
text = (OUT / "h1025_5b6f.md").read_text()
cands = set(re.findall(r"`([^`\s]+)`", text))
H = "prompts/thread-handoff_automated-prompts/"
missing, found = [], 0
for c in sorted(cands):
    c2 = c.rstrip("/")
    if c2.startswith("HANDOFF_"):
        c2 = H + c2
    if c2.startswith("2026-") and (c2.endswith(".py") or c2.endswith(".bash")):
        c2 = "util/ad-hoc/" + c2
    if not re.search(r"[./]", c2) or c2.startswith(("~", "/", ":", "http")) or " " in c2:
        continue
    if "…" in c2 or "<" in c2 or "*" in c2:
        continue
    if c2 in tree or c2 in dirs:
        found += 1
    else:
        missing.append(c)
print("found:", found)
print("not found as given:", missing)
