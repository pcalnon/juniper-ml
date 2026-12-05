#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'reflogs_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A: read the HEAD reflog (and, with --origin, refs/remotes/origin/main's) of every repository directly
under Juniper/, as files (no git is run), and print for entries in a UTC range only: the repository's directory
name, the old and new sha (8 characters), the time (UTC) and the message's first words.

usage: reflogs_all.py [--origin] <from UTC> <to UTC> [<words, default 4>]
The name and address in a reflog line are never printed. For juniper-harcot (private) the same four fields only.
"""
import datetime as dt
import re
import sys
from pathlib import Path

args = sys.argv[1:]
origin = False
if args and args[0] == "--origin":
    origin = True
    args = args[1:]
lo, hi = args[0], args[1]
words = int(args[2]) if len(args) > 2 else 4
lo_t = dt.datetime.fromisoformat(lo).replace(tzinfo=dt.timezone.utc).timestamp()
hi_t = dt.datetime.fromisoformat(hi).replace(tzinfo=dt.timezone.utc).timestamp()
root = Path.home() / "Development/python/Juniper"
repos = sorted(p.parent.name for p in root.glob("*/.git") if p.is_dir())
print(f"# {len(repos)} repositories: {' '.join(repos)}")
rows = []
for r in repos:
    f = root / r / ".git" / "logs" / ("refs/remotes/origin/main" if origin else "HEAD")
    if not f.exists():
        print(f"# {r}: no {f.name} reflog")
        continue
    for raw in f.read_text(encoding="utf-8", errors="replace").split("\n"):
        head, _, msg = raw.partition("\t")
        m = re.match(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .* (\d{9,11}) [+-]\d{4}$", head)
        if not m:
            continue
        t = int(m.group(3))
        if lo_t <= t <= hi_t:
            rows.append((t, r, m.group(1)[:8], m.group(2)[:8], " ".join(msg.split()[:words])))
for t, r, a, b, first in sorted(rows):
    stamp = dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"{stamp} {r:22s} {a} {b} {first}")
print(f"# {len(rows)} entries")
