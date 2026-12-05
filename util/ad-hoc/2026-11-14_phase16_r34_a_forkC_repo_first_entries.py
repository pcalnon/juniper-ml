#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkC/repo_first_entries.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A fork C: for each repository directly under Juniper/ (a directory holding a .git directory), the time
and first word of its HEAD reflog's first and last entries, read as files, and the count of entries. Also lists the
directories under Juniper/ whose .git is a FILE (linked worktrees) or absent, by count only."""
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
ENTRY = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")
repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
print(len(repos), "repositories with a .git directory")
for repo in repos:
    rows = [m for m in (ENTRY.match(ln) for ln in (ROOT / repo / ".git/logs/HEAD").read_text(encoding="utf-8", errors="replace").split("\n")) if m]
    t = lambda m: datetime.fromtimestamp(int(m.group(3)), tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    print(f"{repo:22s} entries {len(rows):5d}  first {t(rows[0])} {rows[0].group(5).split()[0]:10s} last {t(rows[-1])} {rows[-1].group(5).split()[0]}")
gitfile = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_file())
print("directories whose .git is a file:", len(gitfile))
