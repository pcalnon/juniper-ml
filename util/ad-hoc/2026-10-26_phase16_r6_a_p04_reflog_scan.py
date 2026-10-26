#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p04_reflog_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 04: every reflog entry naming given sha prefixes, identity stripped.

Usage: p04_reflog_scan.py <logs-root> [<logs-root> ...] -- <prefix> [<prefix> ...]
Walks each root for reflog files (a .git/logs tree, or a .git/worktrees tree whose */logs/HEAD files are read).
A reflog line is "<old> <new> <name> <email> <unix-ts> <tz>\t<message>"; the name and email are never printed.
Prints file (relative to its root), old[:8], new[:8], the UTC and local-offset time, and the message.
"""
import datetime as dt
import re
import sys
from pathlib import Path

LINE = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*? (\d{9,11}) ([+-]\d{4})\t(.*)$")


def main() -> int:
    argv = sys.argv[1:]
    cut = argv.index("--")
    roots = [Path(a) for a in argv[:cut]]
    prefixes = argv[cut + 1:]
    found = 0
    for root in roots:
        for f in sorted(p for p in root.rglob("*") if p.is_file()):
            rel = f.relative_to(root)
            if root.name == "worktrees" and not (len(rel.parts) == 3 and rel.parts[1] == "logs" and rel.parts[2] == "HEAD"):
                continue
            try:
                text = f.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for ln in text.splitlines():
                m = LINE.match(ln)
                if not m:
                    continue
                old, new, ts, tz, msg = m.groups()
                if not any(old.startswith(p) or new.startswith(p) for p in prefixes):
                    continue
                t = dt.datetime.fromtimestamp(int(ts), tz=dt.timezone.utc)
                sign = 1 if tz[0] == "+" else -1
                off = dt.timedelta(hours=int(tz[1:3]), minutes=int(tz[3:5])) * sign
                loc = (t + off).strftime("%Y-%m-%d %H:%M:%S") + tz
                print(f"{root.name}/{rel}: old={old[:8]} new={new[:8]} utc={t:%Y-%m-%d %H:%M:%SZ} local={loc} msg={msg[:90]}")
                found += 1
    print(f"entries={found}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
