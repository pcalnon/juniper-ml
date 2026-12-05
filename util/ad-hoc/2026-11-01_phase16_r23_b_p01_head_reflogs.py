#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23B (adversarial on round 22's changes: O13's pulls, the relaunch bar, the trio-stop copies' retention and who cites them, the legs' control stream, the outputs rule's new drivers, the banners, the demo copies, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_head_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23B probe 01: read the HEAD (and origin/main) reflogs of every repository directly under Juniper/
as files, and print, for chosen UTC dates, each entry's old and new sha, its UTC time and its message's first words.

Prints no name or email (the reflog's identity field is dropped). Usage:
    python3 p01_head_reflogs.py <juniper_dir> <date>[,<date>...] [HEAD|origin]
"""

import datetime as dt
import os
import sys


def entries(path):
    out = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.rstrip("\n")
                if "\t" in line:
                    head, msg = line.split("\t", 1)
                else:
                    head, msg = line, ""
                parts = head.split(" ")
                old, new = parts[0], parts[1]
                # identity is between; epoch and tz are the last two fields
                epoch = int(parts[-2])
                tz = parts[-1]
                t = dt.datetime.fromtimestamp(epoch, dt.timezone.utc)
                out.append((t, old[:8], new[:8], tz, " ".join(msg.split()[:6])))
    except FileNotFoundError:
        return None
    return out


def main():
    root = sys.argv[1]
    dates = sys.argv[2].split(",")
    which = sys.argv[3] if len(sys.argv) > 3 else "HEAD"
    repos = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d, ".git")))
    print("REPOS", len(repos), " ".join(repos))
    rel = "logs/HEAD" if which == "HEAD" else "logs/refs/remotes/origin/main"
    allrows = []
    for r in repos:
        e = entries(os.path.join(root, r, ".git", rel))
        if e is None:
            print("NOFILE", r, rel)
            continue
        for t, old, new, tz, msg in e:
            if t.strftime("%Y-%m-%d") in dates:
                allrows.append((t, r, old, new, tz, msg))
    for t, r, old, new, tz, msg in sorted(allrows):
        print(t.strftime("%Y-%m-%d %H:%M:%SZ"), r, old, "->", new, tz, "|", msg)


if __name__ == "__main__":
    main()
