#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkN/reflogs_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork N (Lane 16P-R34A): read the HEAD (or origin/main) reflog FILES of the repositories directly under
Juniper/ (no git is run) and print, for entries in a UTC range, only each entry's repository, old and new sha (8
characters), time (UTC) and its message's first words. Names and addresses are never printed.

usage: reflogs_all.py <HEAD|origin> <from ISO UTC> <to ISO UTC> [<words>] [<repo> ...]
"""
import datetime as dt
import re
import sys
from pathlib import Path


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


ROOT = Path.home() / "Development/python/Juniper"
which, lo, hi = sys.argv[1], sys.argv[2], sys.argv[3]
words = int(sys.argv[4]) if len(sys.argv) > 4 else 5
only = sys.argv[5:]
rel = "logs/HEAD" if which == "HEAD" else "logs/refs/remotes/origin/main"
lo_t = dt.datetime.fromisoformat(lo).replace(tzinfo=dt.timezone.utc).timestamp()
hi_t = dt.datetime.fromisoformat(hi).replace(tzinfo=dt.timezone.utc).timestamp()
rows = []
repos = sorted(p.name for p in ROOT.iterdir() if (p / ".git" / rel).is_file())
for repo in repos:
    if only and repo not in only:
        continue
    for raw in _p16_lines(ROOT / repo / ".git" / rel, encoding="utf-8", errors="replace"):
        head, _, msg = raw.rstrip("\n").partition("\t")
        m = re.match(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .* (\d{9,11}) [+-]\d{4}$", head)
        if not m:
            continue
        t = int(m.group(3))
        if lo_t <= t <= hi_t:
            rows.append((t, repo, m.group(1)[:8], m.group(2)[:8], " ".join(msg.split()[:words])))
rows.sort()
print(f"# {which} reflogs of {len(repos)} repositories: {', '.join(repos)}")
for t, repo, old, new, first in rows:
    stamp = dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"{stamp} {repo:22s} {old} {new} {first}")
print(f"# {len(rows)} entries in range")
