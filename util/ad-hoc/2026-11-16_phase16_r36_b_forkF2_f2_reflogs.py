#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF2/f2_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 (Lane 16P-R36B): read the HEAD (or --ref) reflog of every repository directly under Juniper/ as a file
(no git), and print each entry at or after --since (UTC ISO) as ``time repo old new first-words``, the message cut to
its first three words (two for juniper-harcot, a private repository), with no name or email address.

Usage: f2_reflogs.py --since 2026-11-13T00:00:00 [--ref refs/remotes/origin/main]
"""
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
ENTRY = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")


def main():
    args = sys.argv[1:]
    ref = "HEAD"
    if "--ref" in args:
        ref = args[args.index("--ref") + 1]
    since = datetime.fromisoformat(args[args.index("--since") + 1]).replace(tzinfo=timezone.utc)
    repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
    print(f"{len(repos)} repositories: {', '.join(repos)}")
    rows = []
    for repo in repos:
        log = ROOT / repo / ".git" / "logs" / ref
        if not log.exists():
            continue
        for line in log.read_text(encoding="utf-8", errors="replace").split("\n"):
            m = ENTRY.match(line)
            if not m:
                continue
            when = datetime.fromtimestamp(int(m.group(3)), tz=timezone.utc)
            if when < since:
                continue
            n = 2 if repo == "juniper-harcot" else 3
            words = " ".join(m.group(5).replace("@", "<at>").split()[:n])
            rows.append((when, repo, m.group(1)[:8], m.group(2)[:8], words))
    for when, repo, old, new, words in sorted(rows):
        print(f"{when:%Y-%m-%d %H:%M:%S}Z {repo:22s} {old} -> {new} {words}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
