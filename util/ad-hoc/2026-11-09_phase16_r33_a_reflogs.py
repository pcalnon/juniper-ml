# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-09 by hand for gate G5 (decision D12): line 9's docstring path reads "~/" and line 18's ROOT derives from Path.home() (the rewrite tool refuses a needle inside the module docstring); as archived they read "<home>/Development/python/Juniper/" and Path("<home>/Development/python/Juniper").
"""Lane 16P-R33A: the primaries' HEAD and origin/main reflogs, read as files, from a given UTC time on.

Usage: python3 -B reflogs.py <since, e.g. 2026-11-08T14:00:00Z>

For each repository directly under ~/Development/python/Juniper/ that has .git/logs/HEAD (or
.git/logs/refs/remotes/origin/main), prints each entry at or after the time: old and new sha (8), the time in UTC,
and the message's first five words. Prints no committer name or email.
"""

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"


def entries(path, since):
    out = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head, _, msg = raw.partition("\t")
        parts = head.split()
        if len(parts) < 4:
            continue
        old, new, ts = parts[0], parts[1], int(parts[-2])
        if ts >= since:
            when = datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            out.append(f"{old[:8]} {new[:8]} {when} {' '.join(msg.split()[:5])}")
    return out


def main():
    since = int(datetime.strptime(sys.argv[1], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())
    for repo in sorted(p for p in ROOT.iterdir() if (p / ".git").is_dir()):
        for rel in ("logs/HEAD", "logs/refs/remotes/origin/main"):
            f = repo / ".git" / rel
            if f.exists():
                rows = entries(f, since)
                if rows:
                    print(f"{repo.name} {rel}:")
                    for r in rows:
                        print("   ", r)


if __name__ == "__main__":
    main()
