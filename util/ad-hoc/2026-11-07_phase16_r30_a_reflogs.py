# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read the HEAD and origin/main reflogs of every repository directly under Juniper/ as files (no git), and print, for
the dates given, each entry's time (UTC), repository, old and new sha (8) and its message's first words. Never prints
the committer's name or email address.

Usage: python3 -I reflogs.py [--ref origin] [--words N] <YYYY-MM-DD> [<YYYY-MM-DD> ...]
"""

import datetime as dt
import sys
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"


def entries(path):
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head, _, msg = line.partition("\t")
        parts = head.split(" ")
        if len(parts) < 4:
            continue
        old, new = parts[0], parts[1]
        try:
            ts = int(parts[-2])
        except ValueError:
            continue
        yield dt.datetime.fromtimestamp(ts, dt.timezone.utc), old, new, msg


def main():
    args = sys.argv[1:]
    ref = "HEAD"
    words = 6
    if "--ref" in args:
        i = args.index("--ref")
        ref = "refs/remotes/origin/main" if args[i + 1] == "origin" else args[i + 1]
        del args[i:i + 2]
    if "--words" in args:
        i = args.index("--words")
        words = int(args[i + 1])
        del args[i:i + 2]
    dates = set(args)
    repos = sorted(p for p in ROOT.iterdir() if (p / ".git").is_dir())
    print(f"repositories directly under Juniper/ with a .git directory: {len(repos)}: {[p.name for p in repos]}")
    rows = []
    for repo in repos:
        log = repo / ".git" / "logs" / ref
        if not log.exists():
            continue
        for when, old, new, msg in entries(log):
            if when.strftime("%Y-%m-%d") in dates:
                rows.append((when, repo.name, old[:8], new[:8], " ".join(msg.split()[:words])))
    for when, name, old, new, msg in sorted(rows):
        print(f"{when.strftime('%Y-%m-%d %H:%M:%SZ')} {name:24s} {old} -> {new} {msg}")
    print(f"{len(rows)} entries")


if __name__ == "__main__":
    main()
