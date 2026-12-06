# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: read the eleven primaries' .git/logs/HEAD and .git/logs/refs/remotes/origin/main as files
(no git run in them) and print, for entries on or after a given UTC date, only each entry's old and new sha (8),
its UTC time and its message's first words. Never prints the committer name or email.

Usage: python3 p05_reflogs.py <since YYYY-MM-DD> [<repo> ...]
"""

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
REPOS = [
    "juniper-canopy", "juniper-cascor", "juniper-cascor-client", "juniper-cascor-worker", "juniper-data",
    "juniper-data-client", "juniper-deploy", "juniper-k8s", "juniper-ml", "juniper-recurrence", "juniper-slacker",
]


def entries(path):
    out = []
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head, _, msg = line.partition("\t")
        parts = head.split(" ")
        if len(parts) < 4:
            continue
        old, new, ts, tz = parts[0], parts[1], parts[-2], parts[-1]
        try:
            t = datetime.fromtimestamp(int(ts), timezone.utc)
        except ValueError:
            continue
        words = " ".join(msg.split()[:6])
        out.append((t, old[:8], new[:8], tz, words))
    return out


def main():
    since = datetime.strptime(sys.argv[1], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    repos = sys.argv[2:] or REPOS
    for repo in repos:
        for ref in ("HEAD", "refs/remotes/origin/main"):
            p = ROOT / repo / ".git/logs" / ref
            es = [e for e in entries(p) if e[0] >= since]
            print(f"== {repo} {ref}: {len(es)} entries since {sys.argv[1]}")
            for t, old, new, tz, words in es:
                print(f"   {t:%Y-%m-%d %H:%M:%S}Z {old} -> {new} ({tz}) {words}")


if __name__ == "__main__":
    main()
