#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read, as files (no git), the HEAD and origin/main reflogs of every repository directly under the Juniper directory,
and print each entry since a UTC time: repository, which log, old and new sha (8), UTC time and the message's first
words (never the author or email fields).

    python3 reflogs.py <since, epoch seconds or YYYY-MM-DDTHH:MM:SS (UTC)> [<until>]
"""
import calendar
import sys
import time
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"


def epoch(s):
    return int(s) if s.isdigit() else calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%S"))


since = epoch(sys.argv[1])
until = epoch(sys.argv[2]) if len(sys.argv) > 2 else 2**40
repos = sorted(p.parent for p in ROOT.glob("*/.git") if p.is_dir())
print("repositories with a .git directory:", len(repos), [r.name for r in repos])
rows = []
for repo in repos:
    for which, rel in (("HEAD", "logs/HEAD"), ("origin/main", "logs/refs/remotes/origin/main")):
        f = repo / ".git" / rel
        if not f.exists():
            continue
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            head, _, msg = line.partition("\t")
            parts = head.split(" ")
            if len(parts) < 4:
                continue
            old, new = parts[0], parts[1]
            # "<old> <new> <name...> <email> <epoch> <tz>": epoch is the second-to-last field
            try:
                t = int(parts[-2])
            except ValueError:
                continue
            if since <= t <= until:
                words = " ".join(msg.split()[:7])
                rows.append((t, repo.name, which, old[:8], new[:8], words))
for t, name, which, old, new, words in sorted(rows):
    print(f"{time.strftime('%Y-%m-%d %H:%M:%SZ', time.gmtime(t))} {name:24s} {which:11s} {old} -> {new} {words}")
