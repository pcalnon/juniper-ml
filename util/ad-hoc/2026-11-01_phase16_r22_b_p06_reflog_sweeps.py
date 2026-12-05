#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_reflog_sweeps.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p06: read each primary's .git/logs/HEAD as a file (no git), for O13's sweeps.

For every repository directly under the Juniper directory, print each HEAD reflog entry on the UTC dates given
(default 2026-10-26, 2026-10-29, 2026-10-30, 2026-10-31, 2026-11-01): old and new sha (8 chars), the UTC time, and
the message's first four words. The committer identity in each entry is never printed.
"""
import datetime as dt
import os
import sys
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

ROOT = str(Path.home()) + "/Development/python/Juniper"
DATES = sys.argv[1:] or ["2026-10-26", "2026-10-29", "2026-10-30", "2026-10-31", "2026-11-01"]


def entries(repo):
    path = os.path.join(ROOT, repo, ".git", "logs", "HEAD")
    if not os.path.isfile(path):
        return
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            head, _, msg = line.rstrip("\n").partition("\t")
            parts = head.split()
            old, new = parts[0], parts[1]
            # identity is "<name> <email> <epoch> <tz>": take the last two fields only
            epoch = int(parts[-2])
            when = dt.datetime.fromtimestamp(epoch, dt.timezone.utc)
            yield old[:8], new[:8], when, " ".join(msg.split()[:4])


def main():
    repos = sorted(d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d, ".git")))
    print("repositories:", len(repos), repos)
    rows = []
    for repo in repos:
        for old, new, when, msg in entries(repo):
            if when.strftime("%Y-%m-%d") in DATES:
                rows.append((when, repo, old, new, msg))
    for when, repo, old, new, msg in sorted(rows):
        print(f"{when.strftime('%Y-%m-%dT%H:%M:%SZ')} {repo:24s} {old} -> {new}  {msg}")


if __name__ == "__main__":
    main()
