# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: read the HEAD and refs/remotes/origin/main reflogs of every repository directly under Juniper/ as
files, printing only each entry's old and new sha (8), its UTC time and its message's first words, from a given UTC
time on. No git is run, and no author or email is printed.
Usage: python3 reflogs.py <since, epoch seconds>
"""

import datetime as dt
import sys
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
since = int(sys.argv[1])
for repo in sorted(p.parent for p in ROOT.glob("*/.git") if p.is_dir()):
    for log in ("HEAD", "refs/remotes/origin/main"):
        f = repo / ".git" / "logs" / log
        if not f.exists():
            print(f"{repo.name} {log}: no reflog file")
            continue
        n = 0
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            head, _, msg = line.partition("\t")
            parts = head.split()
            if len(parts) < 4:
                continue
            old, new = parts[0][:8], parts[1][:8]
            # the identity sits between the shas and the time; the time is the second-to-last field
            ts, tz = int(parts[-2]), parts[-1]
            if ts < since:
                continue
            n += 1
            when = dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
            words = " ".join(msg.split()[:8])
            print(f"{repo.name:24s} {log:26s} {when} {old} -> {new}  {words}")
        if not n:
            print(f"{repo.name:24s} {log:26s} (no entry since)")
