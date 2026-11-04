#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p07: the HEAD and origin/main reflogs of each repository directly under Juniper/, read as files.

Prints, for entries at or after a given UTC epoch (default: the freeze 1956d8d9, 2026-11-04 14:48:42Z, minus 12 h),
each entry's old and new sha (8 chars), its UTC time and its message's first words. Never prints the identity part."""
import datetime as dt
import sys
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def entries(path):
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head, _, msg = line.partition("\t")
        parts = head.split()
        if len(parts) < 4:
            continue
        old, new = parts[0], parts[1]
        # identity sits between the shas and "<epoch> <tz>": take the last two fields as the time
        try:
            ts = int(parts[-2])
        except ValueError:
            continue
        yield old, new, ts, " ".join(msg.split()[:6])


def main(argv):
    since = int(argv[1]) if len(argv) > 1 else int(dt.datetime(2026, 11, 4, 2, 48, 42, tzinfo=dt.timezone.utc).timestamp())
    for repo in sorted(p for p in ROOT.iterdir() if (p / ".git").is_dir()):
        for rel in ("HEAD", "refs/remotes/origin/main"):
            f = repo / ".git" / "logs" / rel
            if not f.exists():
                continue
            rows = [e for e in entries(f) if e[2] >= since]
            for old, new, ts, msg in rows:
                print(f"{repo.name:24s} {rel:26s} {utc(ts)} {old[:8]} -> {new[:8]} | {msg}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
