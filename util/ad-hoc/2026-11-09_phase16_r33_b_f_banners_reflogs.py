#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_banners/reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33B (banners fork) probe: read the primaries' reflogs AS FILES (no git), printing for each entry at or
after a UTC start only the old and new sha (8 chars), the UTC time and the message's first words. Never prints the
identity part of a reflog line.

Usage: python3 reflogs.py <start ISO UTC, e.g. 2026-11-08T01:49:23> [end ISO UTC]
"""
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path.home() / "Development" / "python" / "Juniper"
start = dt.datetime.fromisoformat(sys.argv[1]).replace(tzinfo=dt.timezone.utc)
end = dt.datetime.fromisoformat(sys.argv[2]).replace(tzinfo=dt.timezone.utc) if len(sys.argv) > 2 else None
LINE = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")
for repo in sorted(p for p in ROOT.iterdir() if (p / ".git").is_dir()):
    for rel in ("logs/HEAD", "logs/refs/remotes/origin/main"):
        f = repo / ".git" / rel
        if not f.is_file():
            continue
        out = []
        for raw in f.read_text(encoding="utf-8", errors="replace").splitlines():
            m = LINE.match(raw)
            if not m:
                continue
            t = dt.datetime.fromtimestamp(int(m.group(3)), dt.timezone.utc)
            if t < start or (end and t > end):
                continue
            words = " ".join(m.group(5).split()[:6])
            out.append(f"  {m.group(1)[:8]} -> {m.group(2)[:8]}  {t:%Y-%m-%dT%H:%M:%SZ}  {words}")
        if out:
            print(f"{repo.name} {rel}")
            print("\n".join(out))
