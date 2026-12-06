#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read the primaries' HEAD and origin/main reflogs as files (no git), printing old/new sha, UTC time, first words.

Lane 16P-R31B probe. Prints no name and no email address: the identity field of each entry is skipped.
Usage: reflogs.py <since YYYY-MM-DD> [<until YYYY-MM-DD>]
"""

import sys
from datetime import datetime, timezone
from pathlib import Path

JUNIPER = Path.home() / "Development" / "python" / "Juniper"


def parse(line):
    # "<old> <new> <identity> <epoch> <tz>\t<message>"
    head, _, msg = line.partition("\t")
    parts = head.split(" ")
    old, new = parts[0], parts[1]
    epoch = int(parts[-2])
    when = datetime.fromtimestamp(epoch, tz=timezone.utc)
    words = " ".join(msg.split()[:6])
    return old, new, when, words


def main():
    since = datetime.strptime(sys.argv[1], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    until = None
    if len(sys.argv) > 2:
        until = datetime.strptime(sys.argv[2], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    for repo in sorted(p for p in JUNIPER.iterdir() if (p / ".git" / "logs" / "HEAD").is_file()):
        for rel in ("HEAD", "refs/remotes/origin/main"):
            f = repo / ".git" / "logs" / rel
            if not f.is_file():
                continue
            rows = []
            for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
                if not line.strip():
                    continue
                try:
                    old, new, when, words = parse(line)
                except (ValueError, IndexError):
                    continue
                if when < since or (until and when >= until):
                    continue
                rows.append((old, new, when, words))
            for old, new, when, words in rows:
                print(f"{repo.name}\t{rel}\t{old[:8]}\t{new[:8]}\t{when:%Y-%m-%dT%H:%M:%SZ}\t{words}")


if __name__ == "__main__":
    main()
