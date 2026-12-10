#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33B probe: read the primaries' reflogs AS FILES (no git run in them) and print, for entries from a
start date, only each entry's old and new sha (8 chars), its UTC time and the first words of its message. The
committer identity (name and email) between the shas and the time is never printed.

Usage: python3 reflogs.py <which: HEAD|origin> <since YYYY-MM-DD> [<until YYYY-MM-DD>]
"""
import datetime as dt
import os
import re
import sys
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

ROOT = str(Path.home()) + "/Development/python/Juniper"
which = sys.argv[1]
since = dt.datetime.fromisoformat(sys.argv[2]).replace(tzinfo=dt.timezone.utc)
until = dt.datetime.fromisoformat(sys.argv[3]).replace(tzinfo=dt.timezone.utc) if len(sys.argv) > 3 else None
rel = ".git/logs/HEAD" if which == "HEAD" else ".git/logs/refs/remotes/origin/main"
LINE = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")
for name in sorted(os.listdir(ROOT)):
    p = os.path.join(ROOT, name, rel)
    if not os.path.isfile(p):
        continue
    rows = []
    with open(p, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            m = LINE.match(raw.rstrip("\n"))
            if not m:
                continue
            t = dt.datetime.fromtimestamp(int(m.group(3)), tz=dt.timezone.utc)
            if t < since or (until and t >= until):
                continue
            words = " ".join(m.group(5).split()[:6])
            rows.append(f"  {m.group(1)[:8]} -> {m.group(2)[:8]} {t:%Y-%m-%dT%H:%M:%SZ} {words}")
    if rows:
        print(name)
        print("\n".join(rows))
