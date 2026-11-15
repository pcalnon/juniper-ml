#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE1/reflogs_r33.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork E1 of Lane 16P-R34A: read, as files (no git), the HEAD and refs/remotes/origin/main reflogs of the
repositories directly under Juniper/ (juniper-harcot left out: it did not exist before 2026-11-10 and is private),
and print for a UTC range only: repository, ref, old sha, new sha, time, and the message's first words.

usage: reflogs_r33.py <from UTC iso> <to UTC iso> [<words, default 7>]
"""
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
ENTRY = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")

lo = dt.datetime.fromisoformat(sys.argv[1]).replace(tzinfo=dt.timezone.utc)
hi = dt.datetime.fromisoformat(sys.argv[2]).replace(tzinfo=dt.timezone.utc)
words = int(sys.argv[3]) if len(sys.argv) > 3 else 7
repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir() and p.parent.name != "juniper-harcot")
print(f"# {len(repos)} repositories read (juniper-harcot left out): {', '.join(repos)}")
rows = []
for repo in repos:
    for ref, label in (("HEAD", "HEAD"), ("refs/remotes/origin/main", "origin/main")):
        log = ROOT / repo / ".git" / "logs" / ref
        if not log.exists():
            print(f"# {repo}: no {label} reflog")
            continue
        for line in log.read_text(encoding="utf-8", errors="replace").split("\n"):
            m = ENTRY.match(line)
            if not m:
                continue
            when = dt.datetime.fromtimestamp(int(m.group(3)), tz=dt.timezone.utc)
            if lo <= when <= hi:
                rows.append((when, repo, label, m.group(1)[:8], m.group(2)[:8], " ".join(m.group(5).split()[:words])))
for when, repo, label, old, new, msg in sorted(rows):
    print(f"{when.strftime('%Y-%m-%dT%H:%M:%SZ')} {repo:22s} {label:11s} {old} {new} {msg}")
print(f"# {len(rows)} entries")
