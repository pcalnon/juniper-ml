# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read every Juniper primary's .git/logs/HEAD and .git/logs/refs/remotes/origin/main as FILES (no git), and print,
for entries in a UTC date window, only: repo, ref, old sha (8), new sha (8), UTC time, and the message's first words
(at most six, the message cut at its first colon-separated part). No author name or email is printed.

Usage: python3 -B reflogs.py <from YYYY-MM-DD> <to YYYY-MM-DD inclusive> [words]
"""

import datetime as dt
import sys
from pathlib import Path

BASE = Path.home() / "Development/python/Juniper"


def entries(path):
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if "\t" not in line:
            continue
        head, msg = line.split("\t", 1)
        parts = head.split(" ")
        old, new = parts[0], parts[1]
        # the tail of head is "<name> <email> <epoch> <tz>"; take the last two fields only
        epoch, tz = parts[-2], parts[-1]
        try:
            t = dt.datetime.fromtimestamp(int(epoch), dt.timezone.utc)
        except ValueError:
            continue
        yield old, new, t, tz, msg


def main():
    lo = dt.datetime.fromisoformat(sys.argv[1]).replace(tzinfo=dt.timezone.utc)
    hi = dt.datetime.fromisoformat(sys.argv[2]).replace(tzinfo=dt.timezone.utc) + dt.timedelta(days=1)
    nwords = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    for repo in sorted(p for p in BASE.iterdir() if (p / ".git").is_dir()):
        for ref in ("HEAD", "refs/remotes/origin/main"):
            f = repo / ".git/logs" / ref
            if not f.is_file():
                print(f"{repo.name:24s} {ref:26s} (no reflog file)")
                continue
            for old, new, t, tz, msg in entries(f):
                if lo <= t < hi:
                    words = " ".join(msg.split()[:nwords])
                    print(f"{repo.name:24s} {('HEAD' if ref == 'HEAD' else 'origin/main'):11s} {old[:8]} {new[:8]} {t.strftime('%Y-%m-%dT%H:%M:%SZ')} {tz} {words}")


if __name__ == "__main__":
    main()
