# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read the primaries' HEAD and origin/main reflogs as files (Lane 16P-R33A, facts fork).

Prints, for each repository directly under Juniper/ that has a .git directory, each reflog entry in the
given UTC date range: its time (UTC), the repository, old and new sha (8), and the message's first words.
Never prints the identity part of an entry (name and email).

Usage: python3 -B reflogs.py <from YYYY-MM-DD> <to YYYY-MM-DD> [HEAD|origin|both]
"""

import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"
LINE = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*> (\d+) ([+-]\d{4})\t(.*)$")


def entries(path):
    out = []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return out
    for ln in text.splitlines():
        m = LINE.match(ln)
        if not m:
            continue
        old, new, ts, _tz, msg = m.groups()
        t = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        out.append((t, old[:8], new[:8], " ".join(msg.split()[:14])[:110]))
    return out


def main():
    lo, hi = sys.argv[1], sys.argv[2]
    which = sys.argv[3] if len(sys.argv) > 3 else "both"
    repos = sorted(p.name for p in ROOT.iterdir() if (p / ".git").is_dir())
    print(f"{len(repos)} repositories with a .git directory: {', '.join(repos)}")
    rows = []
    for r in repos:
        files = []
        if which in ("HEAD", "both"):
            files.append(("HEAD", ROOT / r / ".git/logs/HEAD"))
        if which in ("origin", "both"):
            files.append(("origin/main", ROOT / r / ".git/logs/refs/remotes/origin/main"))
        for kind, f in files:
            for t, old, new, msg in entries(f):
                d = t.strftime("%Y-%m-%d")
                if lo <= d <= hi:
                    rows.append((t, r, kind, old, new, msg))
    rows.sort()
    for t, r, kind, old, new, msg in rows:
        print(f"{t.strftime('%Y-%m-%d %H:%M:%SZ')} {r:22s} {kind:11s} {old} -> {new} {msg}")


if __name__ == "__main__":
    main()
