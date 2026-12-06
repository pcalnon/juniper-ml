# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'b_reflogs_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35B: read .git/logs/HEAD (and, with --origin, .git/logs/refs/remotes/origin/main) of every repository
directly under the Juniper directory, as files (no git), and print each entry at or after a UTC time: the repository,
the time, old and new sha (8 chars) and the message's first five words. Prints no identity field.

Usage: python3 -B b_reflogs_all.py <YYYY-MM-DDTHH:MM:SS> [--origin]
"""

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
t0 = datetime.strptime(sys.argv[1], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
rel = "logs/refs/remotes/origin/main" if "--origin" in sys.argv else "logs/HEAD"
repos = sorted(p.parent.name for p in ROOT.glob("*/.git") if p.is_dir())
print(f"{len(repos)} repositories: {', '.join(repos)}")
n = 0
for r in repos:
    f = ROOT / r / ".git" / rel
    if not f.exists():
        continue
    for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
        head, _, msg = line.partition("\t")
        parts = head.split()
        try:
            ts = int(parts[-2])
        except (ValueError, IndexError):
            continue
        if ts < t0:
            continue
        when = datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
        print(f"{when} {r:<22} {parts[0][:8]} -> {parts[1][:8]} {' '.join(msg.split()[:5])}")
        n += 1
print(f"{n} entries")
