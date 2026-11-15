# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'reflog_read.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: read the primaries' HEAD and origin/main reflogs as files, printing only each entry's old and new
sha (8 characters), its UTC time and its message's first four words. Never prints the identity fields.

Usage: python3 -B reflog_read.py <since YYYY-MM-DD HH:MM:SS UTC> [HEAD|origin]
"""

import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
since = dt.datetime.strptime(sys.argv[1], "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.timezone.utc)
which = sys.argv[2] if len(sys.argv) > 2 else "HEAD"
LINE = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")
repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
print(f"{len(repos)} repositories: {', '.join(repos)}")
rows = []
for r in repos:
    f = ROOT / r / ".git/logs" / ("HEAD" if which == "HEAD" else "refs/remotes/origin/main")
    if not f.is_file():
        continue
    for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LINE.match(ln)
        if not m:
            continue
        t = dt.datetime.fromtimestamp(int(m.group(3)), dt.timezone.utc)
        if t >= since:
            words = " ".join(m.group(5).split()[:4])
            rows.append((t, r, m.group(1)[:8], m.group(2)[:8], words))
for t, r, o, n, w in sorted(rows):
    print(f"{t:%Y-%m-%d %H:%M:%S}Z {r:22s} {o} -> {n} {w}")
