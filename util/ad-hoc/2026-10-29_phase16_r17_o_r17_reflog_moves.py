# Archived 2026-10-29: Phase 16 review, round 17, The orchestrator of round 17 (its assembly of the round-17 common brief and pass template, its run of the lane archive with its excludes, its count of the primaries' reflog entries, and its diagnosis of a pass window's wrap) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r17_reflog_moves.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count each primary's HEAD reflog entries after the trio started (2026-09-22 19:38:00Z) and after the parent's C6
last named pull (2026-10-02 23:32Z), and list those since 2026-10-26, from reflog dumps made with
``git -C <primary> log -g --date=unix --format='%H %gd %gs'``. Usage: python3 r17_reflog_moves.py <orch dir>"""

import sys
from datetime import datetime, timezone
from pathlib import Path

orch = Path(sys.argv[1])
TRIO = datetime(2026, 9, 22, 19, 38, 0, tzinfo=timezone.utc).timestamp()
C6 = datetime(2026, 10, 2, 23, 32, 59, tzinfo=timezone.utc).timestamp()
RECENT = datetime(2026, 10, 26, tzinfo=timezone.utc).timestamp()
for name in ("canopy", "cascor", "data"):
    rows = []
    for line in (orch / f"reflog_{name}.txt").read_text(encoding="utf-8").splitlines():
        sha, sel, msg = line.split(" ", 2)
        t = int(sel[sel.index("{") + 1 : sel.index("}")])
        rows.append((t, sha, msg))
    after_trio = [r for r in rows if r[0] > TRIO]
    after_c6 = [r for r in rows if r[0] > C6]
    kinds = sorted({r[2].split(":")[0] for r in after_trio})
    print(f"{name}: {len(after_trio)} entries after the trio's start, {len(after_c6)} after C6's last named pull; kinds {kinds}")
    for t, sha, msg in sorted(r for r in rows if r[0] > RECENT):
        print(f"   {datetime.fromtimestamp(t, timezone.utc):%Y-%m-%d %H:%M:%SZ} {sha[:8]} {msg}")
