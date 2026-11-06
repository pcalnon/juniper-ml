#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q01_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: read the primaries' HEAD and origin/main reflogs as files.

Prints only each entry's old and new sha (8 chars), its UTC time and its message's
first words. Never prints the author line (it carries an email address).
Usage: q01_reflogs.py <repo-name> [<repo-name> ...] [--since YYYY-MM-DD] [--grep word]
"""
import datetime
import sys
from pathlib import Path

ROOT = Path.home() / "Development/python/Juniper"


def parse(path):
    out = []
    if not path.is_file():
        return out
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if "\t" not in line:
                continue
            head, msg = line.split("\t", 1)
            parts = head.split(" ")
            old, new = parts[0], parts[1]
            # timestamp and tz are the last two fields of head
            try:
                ts = int(parts[-2])
            except ValueError:
                continue
            t = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)
            words = " ".join(msg.split()[:6])
            out.append((t, old[:8], new[:8], words))
    return out


def main(argv):
    since = None
    grep = None
    names = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--since":
            since = datetime.datetime.fromisoformat(argv[i + 1]).replace(tzinfo=datetime.timezone.utc)
            i += 2
            continue
        if a == "--grep":
            grep = argv[i + 1]
            i += 2
            continue
        names.append(a)
        i += 1
    for name in names:
        for kind, rel in (("HEAD", ".git/logs/HEAD"), ("origin/main", ".git/logs/refs/remotes/origin/main")):
            entries = parse(ROOT / name / rel)
            print(f"== {name} {kind} ({len(entries)} entries)")
            for t, old, new, words in entries:
                if since and t < since:
                    continue
                if grep and grep not in words:
                    continue
                print(f"{t.strftime('%Y-%m-%dT%H:%M:%SZ')} {old} -> {new} {words}")


if __name__ == "__main__":
    main(sys.argv[1:])
