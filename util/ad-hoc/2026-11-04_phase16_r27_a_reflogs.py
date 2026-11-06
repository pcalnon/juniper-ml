# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: read the HEAD and origin/main reflogs of every repository directly under Juniper/ as files.

Prints, for each entry on or after a given UTC date (default 2026-10-26), the repository, the log, old and new
short shas, the entry's time in UTC and its message's first five words. Prints no identity field.
Usage: python3 reflogs.py [YYYY-MM-DD] [--all-days]
"""
import datetime as dt
import sys
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"


def entries(path):
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head, _, msg = line.partition("\t")
        parts = head.split(" ")
        old, new = parts[0], parts[1]
        # identity sits between new sha and the timestamp; the last two fields are epoch and tz
        epoch, tz = int(parts[-2]), parts[-1]
        yield old, new, epoch, tz, msg


def main():
    since = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "2026-10-26"
    t0 = dt.datetime.fromisoformat(since).replace(tzinfo=dt.timezone.utc).timestamp()
    repos = sorted(p for p in ROOT.iterdir() if (p / ".git").is_dir())
    print(f"repositories with a .git directory directly under Juniper/: {len(repos)}: {', '.join(p.name for p in repos)}")
    for repo in repos:
        for log in ("HEAD", "refs/remotes/origin/main"):
            f = repo / ".git/logs" / log
            if not f.exists():
                print(f"{repo.name:24s} {log}: no log")
                continue
            for old, new, epoch, tz, msg in entries(f):
                if epoch < t0:
                    continue
                t = dt.datetime.fromtimestamp(epoch, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
                words = " ".join(msg.split()[:5])
                print(f"{repo.name:24s} {('HEAD' if log == 'HEAD' else 'origin/main'):11s} {old[:8]} -> {new[:8]} {t} {words}")


if __name__ == "__main__":
    main()
