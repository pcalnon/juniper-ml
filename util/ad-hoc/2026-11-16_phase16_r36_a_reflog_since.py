# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'reflog_since.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: entries of each primary's HEAD and origin/main reflog after a UTC time, read as files.

Usage: python3 -B reflog_since.py <ISO UTC, e.g. 2026-11-15T22:00:00>
For each directory directly under the Juniper root with a .git directory, prints each entry of .git/logs/HEAD and
.git/logs/refs/remotes/origin/main newer than the time: its UTC time, old and new sha (8), and the message's first
four words. The committer's name and email are never printed. Runs no git; writes nothing.
"""

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"


def main():
    since = datetime.fromisoformat(sys.argv[1]).replace(tzinfo=timezone.utc).timestamp()
    repos = sorted(p for p in ROOT.iterdir() if (p / ".git").is_dir())
    print(f"{len(repos)} repositories: {', '.join(p.name for p in repos)}")
    n = 0
    for repo in repos:
        for rel in ("HEAD", "refs/remotes/origin/main"):
            f = repo / ".git/logs" / rel
            if not f.is_file():
                continue
            for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
                head, _, msg = line.partition("\t")
                parts = head.split()
                if len(parts) < 4:
                    continue
                try:
                    ts = int(parts[-2])
                except ValueError:
                    continue
                if ts <= since:
                    continue
                when = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
                print(f"{when} {repo.name:24s} {rel:26s} {parts[0][:8]} -> {parts[1][:8]} {' '.join(msg.split()[:4])}")
                n += 1
    print(f"{n} entries")


if __name__ == "__main__":
    main()
