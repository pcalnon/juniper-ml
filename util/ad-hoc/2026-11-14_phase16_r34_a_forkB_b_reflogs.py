#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkB/b_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A fork B: read `.git/logs/HEAD` (or another ref's reflog) of each repository directly under
~/Development/python/Juniper as a FILE (no git is run), and print, for entries on the given UTC dates, only: the
repository, the entry's old and new sha (8 characters), its time (UTC) and its message's first words (at most 5).
No name and no email address is printed (the identity field between the shas and the time is never output).

usage: b_reflogs.py [--ref refs/remotes/origin/main] [--only <repo>] <YYYY-MM-DD> [<YYYY-MM-DD> ...]
"""
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
ENTRY = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")

args = sys.argv[1:]
ref, only = "HEAD", None
if "--ref" in args:
    k = args.index("--ref")
    ref = args[k + 1]
    del args[k : k + 2]
if "--only" in args:
    k = args.index("--only")
    only = args[k + 1]
    del args[k : k + 2]
dates = set(args)
repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
print(f"{len(repos)} repositories with a .git directory under {ROOT.name}/: {', '.join(repos)}")
rows = []
for repo in repos:
    if only and repo != only:
        continue
    log = ROOT / repo / ".git" / "logs" / ref
    if not log.exists():
        print(f"  {repo}: no {ref} reflog")
        continue
    first = None
    for line in log.read_text(encoding="utf-8", errors="replace").split("\n"):
        m = ENTRY.match(line)
        if not m:
            continue
        when = datetime.fromtimestamp(int(m.group(3)), tz=timezone.utc)
        if first is None:
            first = when
            if only or repo == "juniper-harcot":
                print(f"  {repo}: first {ref} entry {when:%Y-%m-%d %H:%M:%S}Z {' '.join(m.group(5).split()[:2])}")
        if when.strftime("%Y-%m-%d") in dates:
            rows.append((when, repo, m.group(1)[:8], m.group(2)[:8], " ".join(m.group(5).split()[:5])))
for when, repo, old, new, msg in sorted(rows):
    print(f"{when:%Y-%m-%d %H:%M:%S}Z {repo:22s} {old} -> {new} {msg}")
