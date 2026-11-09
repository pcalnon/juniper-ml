#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: read the HEAD and refs/remotes/origin/main reflogs of each repository directly under Juniper/,
as files, and print only each entry's old and new sha (8 chars), its UTC time and its message's first words.

The identity field (name and email) of each entry is never printed.

Usage: python3 reflogs.py <out_file> <which: HEAD|origin> <from YYYY-MM-DD> <to YYYY-MM-DD>
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

out, which, d0, d1 = sys.argv[1:5]
root = Path.home() / "Development" / "python" / "Juniper"
rel = "HEAD" if which == "HEAD" else "refs/remotes/origin/main"
rows = []
repos = sorted(p.parent.name for p in root.glob("*/.git") if p.is_dir())
for repo in repos:
    f = root / repo / ".git" / "logs" / rel
    if not f.exists():
        continue
    for raw in f.read_text(encoding="utf-8", errors="replace").splitlines():
        if "\t" not in raw:
            continue
        head, msg = raw.split("\t", 1)
        parts = head.split(" ")
        old, new = parts[0], parts[1]
        # identity sits between; the last two tokens are epoch seconds and tz offset
        try:
            epoch = int(parts[-2])
        except ValueError:
            continue
        t = datetime.fromtimestamp(epoch, tz=timezone.utc)
        day = t.strftime("%Y-%m-%d")
        if not (d0 <= day <= d1):
            continue
        words = " ".join(msg.split()[:14])
        rows.append((t, repo, old[:8], new[:8], words))
rows.sort()
lines = [f"{len(repos)} repositories with a .git directory under Juniper/: {', '.join(repos)}"]
for t, repo, old, new, words in rows:
    lines.append(f"{t.strftime('%Y-%m-%d %H:%M:%SZ')} {repo:22s} {old} -> {new} {words}")
Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
