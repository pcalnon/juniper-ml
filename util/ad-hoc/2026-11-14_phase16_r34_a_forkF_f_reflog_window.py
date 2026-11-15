#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_reflog_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F (Lane 16P-R34A): read, as files (no git), the HEAD and origin/main reflogs of every repository directly
under Juniper/ and print each entry in a UTC time window as: time, repo, ref, old sha, new sha, and the message's
first words. No name or email address is read out (the regex skips the identity field).

usage: f_reflog_window.py <from ISO, UTC> <to ISO, UTC>
"""
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
ENTRY = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")
lo = datetime.fromisoformat(sys.argv[1]).replace(tzinfo=timezone.utc)
hi = datetime.fromisoformat(sys.argv[2]).replace(tzinfo=timezone.utc)
repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
print(f"{len(repos)} repositories with a .git directory under Juniper/")
rows = []
for repo in repos:
    for ref in ("HEAD", "refs/remotes/origin/main"):
        log = ROOT / repo / ".git" / "logs" / ref
        if not log.exists():
            continue
        for line in log.read_text(encoding="utf-8", errors="replace").split("\n"):
            m = ENTRY.match(line)
            if not m:
                continue
            when = datetime.fromtimestamp(int(m.group(3)), tz=timezone.utc)
            if lo <= when <= hi:
                words = " ".join(m.group(5).split()[:9])[:80]
                rows.append((when, repo, "HEAD" if ref == "HEAD" else "origin/main", m.group(1)[:8], m.group(2)[:8], words))
for when, repo, ref, old, new, words in sorted(rows):
    print(f"{when:%Y-%m-%d %H:%M:%S}Z {repo:22s} {ref:11s} {old} -> {new} {words}")
print(f"{len(rows)} entries in the window")
