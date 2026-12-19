# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_reflog_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count each primary's HEAD reflog entries after given instants, from dumps made with
``git -C <primary> log -g --date=unix --format='%H %gd %gs'``; list the entries near the boundaries, and the kinds.

Usage: python3 p07_reflog_counts.py <dir holding reflog_{canopy,cascor,data}.txt>
"""

import sys
from datetime import datetime, timezone
from pathlib import Path

d = Path(sys.argv[1])


def ts(*a):
    return datetime(*a, tzinfo=timezone.utc).timestamp()


MARKS = {
    "data start 09-22 19:37:41Z": ts(2026, 9, 22, 19, 37, 41),
    "canopy start 09-22 19:38:00Z": ts(2026, 9, 22, 19, 38, 0),
    "C6 window start 10-02 23:31:00Z": ts(2026, 10, 2, 23, 31, 0),
    "C6 window end 10-02 23:32:59Z": ts(2026, 10, 2, 23, 32, 59),
    "a2c5572e freeze 10-29 21:06:05Z": ts(2026, 10, 29, 21, 6, 5),
}
for name in ("canopy", "cascor", "data"):
    rows = []
    for line in (d / f"reflog_{name}.txt").read_text(encoding="utf-8").splitlines():
        sha, sel, msg = line.split(" ", 2)
        t = int(sel[sel.index("{") + 1: sel.index("}")])
        rows.append((t, sha, sel.split("@")[0], msg))
    rows.sort()
    print(f"== {name}: {len(rows)} entries; refs {sorted({r[2] for r in rows})}")
    for label, m in MARKS.items():
        after = [r for r in rows if r[0] > m]
        print(f"   after {label}: {len(after)}; kinds {sorted({r[3].split(':')[0] for r in after})}")
    # entries from 2026-09-20 to 2026-09-23 and 2026-10-02 23:00 to 2026-10-03 01:00
    for lo, hi in ((ts(2026, 9, 22, 0, 0, 0), ts(2026, 9, 23, 0, 0, 0)), (ts(2026, 10, 2, 22, 0, 0), ts(2026, 10, 3, 2, 0, 0))):
        for t, sha, ref, msg in rows:
            if lo <= t <= hi:
                print(f"   near: {datetime.fromtimestamp(t, timezone.utc):%Y-%m-%d %H:%M:%SZ} {sha[:8]} {msg}")
    after_c6 = [r for r in rows if r[0] > MARKS["C6 window end 10-02 23:32:59Z"]]
    for t, sha, ref, msg in after_c6:
        print(f"   after C6: {datetime.fromtimestamp(t, timezone.utc):%Y-%m-%d %H:%M:%SZ} {sha[:8]} {msg}")
