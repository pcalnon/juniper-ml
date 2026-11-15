#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkC/reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A fork C: read the reflog of every repository directly under Juniper/ as a FILE (no git is run in any
of them) and print, for each entry in a UTC time span, only: time, repository, old sha (8), new sha (8) and the first
words of its message (default 5 words, capped at 70 characters). No name, no email address.

usage: reflogs.py <since ISO UTC> <until ISO UTC> [--ref refs/remotes/origin/main] [--words N] [--repo NAME ...]
"""
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
ENTRY = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")


def main():
    args = sys.argv[1:]
    ref, words, only = "HEAD", 5, []
    while "--ref" in args:
        k = args.index("--ref")
        ref = args[k + 1]
        del args[k : k + 2]
    while "--words" in args:
        k = args.index("--words")
        words = int(args[k + 1])
        del args[k : k + 2]
    while "--repo" in args:
        k = args.index("--repo")
        only.append(args[k + 1])
        del args[k : k + 2]
    since = datetime.fromisoformat(args[0]).replace(tzinfo=timezone.utc)
    until = datetime.fromisoformat(args[1]).replace(tzinfo=timezone.utc)
    repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
    print(f"{len(repos)} repositories with a .git directory under {ROOT.name}/: {', '.join(repos)}")
    rows = []
    for repo in repos:
        if only and repo not in only:
            continue
        log = ROOT / repo / ".git" / "logs" / ref
        if not log.exists():
            print(f"  {repo}: no {ref} reflog")
            continue
        n = 0
        for line in log.read_text(encoding="utf-8", errors="replace").split("\n"):
            m = ENTRY.match(line)
            if not m:
                continue
            n += 1
            when = datetime.fromtimestamp(int(m.group(3)), tz=timezone.utc)
            if since <= when <= until:
                msg = " ".join(m.group(5).split()[:words])[:70]
                rows.append((when, repo, m.group(1)[:8], m.group(2)[:8], msg))
    for when, repo, old, new, msg in sorted(rows):
        print(f"{when:%Y-%m-%d %H:%M:%S}Z {repo:22s} {old} -> {new} {msg}")
    print(f"{len(rows)} entries of {ref} from {since:%Y-%m-%d %H:%M:%S}Z to {until:%Y-%m-%d %H:%M:%S}Z")


if __name__ == "__main__":
    main()
