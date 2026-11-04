# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: read the HEAD and origin/main reflogs of each repository directly under Juniper/ as files, and print
for each entry on or after a given UTC date its old and new sha (8), its UTC time and its message's first words. The
identity field (which holds an email address) is never printed.

Usage: python3 reflogs.py <Juniper dir> <YYYY-MM-DD>
"""

import datetime as dt
import sys
from pathlib import Path

root, since = Path(sys.argv[1]), sys.argv[2]
for repo in sorted(p.parent for p in root.glob("*/.git")):
    for rel in ("logs/HEAD", "logs/refs/remotes/origin/main"):
        f = repo / ".git" / rel
        if not f.is_file():
            print(f"{repo.name} {rel}: none")
            continue
        rows = []
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            head, _, msg = line.partition("\t")
            parts = head.split(" ")
            if len(parts) < 4:
                continue
            old, new = parts[0][:8], parts[1][:8]
            try:
                stamp = int(parts[-2])
            except ValueError:
                continue
            when = dt.datetime.fromtimestamp(stamp, dt.timezone.utc)
            if when.strftime("%Y-%m-%d") >= since:
                rows.append(f"    {when:%Y-%m-%dT%H:%M:%SZ} {old} -> {new} | {' '.join(msg.split()[:8])[:90]}")
        print(f"{repo.name} {rel}: {len(rows)} since {since}")
        for r in rows:
            print(r)
