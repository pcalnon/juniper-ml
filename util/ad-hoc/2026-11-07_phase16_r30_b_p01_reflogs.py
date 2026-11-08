#!/usr/bin/env python3
# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30B (adversarial on round 29's changes: O13 and h1025's step 7 with v1.15.13 merged, canopy#788 and the pulls, item 37, the records as corrected, the one-off and the archive record, the banners and r29f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read the primaries' HEAD and origin/main reflogs as files (no git).

Prints, for each entry since a cutoff: repo, which log, old sha (8), new sha (8),
UTC time, and the message's first words. Never prints the committer name or email.
"""
import datetime as dt
import os
import re
import sys
from pathlib import Path

ROOT = str(Path.home() / "Development" / "python" / "Juniper")
CUTOFF = sys.argv[1] if len(sys.argv) > 1 else "2026-10-20"
cut = dt.datetime.fromisoformat(CUTOFF).replace(tzinfo=dt.timezone.utc)
LINE = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*> (\d+) ([+-]\d{4})\t?(.*)$")

repos = []
for name in sorted(os.listdir(ROOT)):
    p = os.path.join(ROOT, name, ".git")
    if os.path.isdir(p):
        repos.append(name)
print("repos with .git dir:", len(repos), repos)

rows = []
for name in repos:
    for which, rel in (("HEAD", "logs/HEAD"), ("origin/main", "logs/refs/remotes/origin/main")):
        path = os.path.join(ROOT, name, ".git", rel)
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh, 1):
                m = LINE.match(line.rstrip("\n"))
                if not m:
                    continue
                old, new, ts, tz, msg = m.groups()
                t = dt.datetime.fromtimestamp(int(ts), dt.timezone.utc)
                if t < cut:
                    continue
                words = " ".join(msg.split()[:6])
                rows.append((t, name, which, n, old[:8], new[:8], words))

rows.sort()
for t, name, which, n, old, new, words in rows:
    print(f"{t:%Y-%m-%d %H:%M:%SZ}  {name:24s} {which:11s} L{n:<5d} {old} -> {new}  {words}")
