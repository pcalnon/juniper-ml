#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25B (adversarial on round 24's changes: the demo copies' records, a restarted leg's copy and the restart recipe, item 35, the bar on the trio's ports, O13, the banners, #2360's new head, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25B probe: read the eleven primaries' HEAD and origin/main reflogs as files (no git), and print only
each entry's old and new sha (8 chars), its UTC time and its message's first words. No name, no email.

Usage: p03_reflogs.py <since YYYY-MM-DD> [--pulls] [--repo NAME]
  --pulls  only HEAD entries whose message starts with 'pull'
"""
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
REPOS = [
    "juniper-canopy", "juniper-cascor", "juniper-cascor-client", "juniper-cascor-worker", "juniper-data",
    "juniper-data-client", "juniper-deploy", "juniper-k8s", "juniper-ml", "juniper-recurrence", "juniper-slacker",
]
LINE = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")


def entries(path):
    if not path.exists():
        return []
    out = []
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LINE.match(ln)
        if not m:
            continue
        old, new, ts, _tz, msg = m.groups()
        t = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        words = " ".join(msg.split()[:7])
        out.append((t, old[:8], new[:8], words))
    return out


def main():
    since = datetime.fromisoformat(sys.argv[1]).replace(tzinfo=timezone.utc)
    pulls = "--pulls" in sys.argv
    only = None
    if "--repo" in sys.argv:
        only = sys.argv[sys.argv.index("--repo") + 1]
    rows = []
    for r in REPOS:
        if only and r != only:
            continue
        for kind, rel in (("HEAD", ".git/logs/HEAD"), ("origin/main", ".git/logs/refs/remotes/origin/main")):
            for t, o, n, w in entries(ROOT / r / rel):
                if t < since:
                    continue
                if pulls and (kind != "HEAD" or not w.startswith("pull")):
                    continue
                rows.append((t, r, kind, o, n, w))
    rows.sort()
    for t, r, kind, o, n, w in rows:
        print(f"{t:%Y-%m-%d %H:%M:%SZ}  {r:22s} {kind:11s} {o} -> {n}  {w}")


if __name__ == "__main__":
    main()
