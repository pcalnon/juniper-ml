#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_scripts/fs_reflog.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_scripts: print a reflog file's entries from a UTC date on.

Reads the file as a file (no git). Prints, per entry, only: line number, UTC time,
old sha (8), new sha (8) and the message's first words (up to N characters).
Never prints the identity fields.

usage: fs_reflog.py <reflog file> <since YYYY-MM-DD[THH:MM:SS]> [<max message chars>]
"""
import datetime
import sys


def main() -> int:
    path = sys.argv[1]
    since = sys.argv[2]
    width = int(sys.argv[3]) if len(sys.argv) > 3 else 110
    if "T" in since:
        since_dt = datetime.datetime.strptime(since, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)
    else:
        since_dt = datetime.datetime.strptime(since, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc)
    n = 0
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.rstrip("\n")
            head, _, msg = line.partition("\t")
            parts = head.split(" ")
            if len(parts) < 5:
                continue
            old, new = parts[0], parts[1]
            try:
                ts = int(parts[-2])
            except ValueError:
                continue
            when = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)
            if when < since_dt:
                continue
            n += 1
            print(f"{lineno:6d} {when.strftime('%Y-%m-%dT%H:%M:%SZ')} {old[:8]} {new[:8]} {msg[:width]}")
    print(f"# entries printed: {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
