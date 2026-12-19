# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17B (adversarial on round 16's changes: #2360's figures from the baseline it writes, the re-arm's commands, the f008 prohibition, the owner's menu with O13, the kill rule's pid stops, and the primaries pulled under the trio) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_heads_at_trio_start.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17B probe 4: each primary's HEAD when the trio started, and the pulls since.

Reads reflog listings saved with
    git -C <primary> log -g -40 --date=iso-strict --format='%h %gd %gs' HEAD > <file>
(canopy, cascor, data) and the trio's start times as `ps -o lstart=` printed them (local time, -05:00 on
2026-09-22), and prints, per primary: the HEAD in force at the process's start, every later move with its UTC
time, how many of them came after 2026-10-02 23:32Z (the last pull the parent's C6 names), and whether each
move came before round 16's freeze a2c5572e (committed 2026-10-29T16:06:05-05:00). Reads files only.
"""
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

LINE = re.compile(r"^(\S+) HEAD@\{([^}]+)\} (.*)$")
FREEZE = datetime.fromisoformat("2026-10-29T16:06:05-05:00")
C6_LAST = datetime.fromisoformat("2026-10-02T23:32:59+00:00")
STARTS = {  # ps -o lstart= for the trio's pids, local time on the host (-05:00)
    "canopy": ("2858037", datetime.fromisoformat("2026-09-22T14:38:00-05:00")),
    "cascor": ("2857489", datetime.fromisoformat("2026-09-22T14:37:52-05:00")),
    "data": ("2856834", datetime.fromisoformat("2026-09-22T14:37:41-05:00")),
}

for name, path in zip(("canopy", "cascor", "data"), sys.argv[1:4]):
    moves = []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        m = LINE.match(raw)
        if m:
            moves.append((datetime.fromisoformat(m.group(2)), m.group(1), m.group(3)))
    moves.sort()
    pid, start = STARTS[name]
    before = [mv for mv in moves if mv[0] <= start]
    after = [mv for mv in moves if mv[0] > start]
    head = before[-1][1] if before else "(older than the listing)"
    print(f"{name}: pid {pid} started {start.astimezone(timezone.utc):%Y-%m-%d %H:%M:%SZ}; HEAD then {head}")
    print(f"  moves after the start: {len(after)}; after C6's last named pull: {sum(1 for mv in after if mv[0] > C6_LAST)}")
    for when, sha, subject in after[-3:]:
        side = "before" if when < FREEZE else "after"
        print(f"    {when.astimezone(timezone.utc):%Y-%m-%d %H:%M:%SZ}  {sha}  {subject}  ({side} the freeze a2c5572e)")
