#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: tz -> _tz.
"""Lane 16P-R24B p01: read the eleven primaries' HEAD (and origin/main) reflogs as files.

Prints, per entry, only the old and new sha (8 chars), the UTC time, and the first words of the message.
Never prints an author name or email address. Filters to entries on or after a given date (argv[1], default
2026-10-25). Writes nothing.
"""

import datetime as dt
import sys
from pathlib import Path

ROOT = Path.home() / "Development" / "python" / "Juniper"
REPOS = [
    "juniper-canopy",
    "juniper-cascor",
    "juniper-cascor-client",
    "juniper-cascor-worker",
    "juniper-data",
    "juniper-data-client",
    "juniper-deploy",
    "juniper-k8s",
    "juniper-ml",
    "juniper-recurrence",
    "juniper-slacker",
]


def parse(line):
    head, _, msg = line.rstrip("\n").partition("\t")
    toks = head.split(" ")
    old, new = toks[0], toks[1]
    ts, tz = toks[-2], toks[-1]
    when = dt.datetime.fromtimestamp(int(ts), dt.timezone.utc)
    words = " ".join(msg.split()[:6])
    return old[:8], new[:8], when, tz, words


def main():
    since = dt.datetime.fromisoformat(sys.argv[1] if len(sys.argv) > 1 else "2026-10-25").replace(tzinfo=dt.timezone.utc)
    which = sys.argv[2] if len(sys.argv) > 2 else "HEAD"
    rel = Path(".git/logs/HEAD") if which == "HEAD" else Path(".git/logs/refs/remotes/origin/main")
    rows = []
    for repo in REPOS:
        f = ROOT / repo / rel
        if not f.exists():
            print(f"{repo}: no {rel}")
            continue
        for line in f.read_text(errors="replace").splitlines():
            if not line.strip():
                continue
            old, new, when, _tz, words = parse(line)
            if when >= since:
                rows.append((when, repo, old, new, words))
    rows.sort()
    for when, repo, old, new, words in rows:
        print(f"{when.strftime('%Y-%m-%d %H:%M:%SZ')}  {repo:24s} {old} -> {new}  {words}")


if __name__ == "__main__":
    main()
