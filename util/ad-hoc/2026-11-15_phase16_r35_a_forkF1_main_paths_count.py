#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/main_paths_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Count distinct paths in a `git log --format=%h --name-only` listing, cumulatively by commit (newest first in the
file), and print the count at the oldest-N boundaries asked for.

Usage: main_paths_count.py <listing> <stop-sha-prefix> [...]
For each stop sha, prints the distinct paths of that commit and every older one in the listing.
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    lines = _p16_read(sys.argv[1], encoding="utf-8").splitlines()
    commits = []  # newest first
    cur = None
    for l in lines:
        if re.fullmatch(r"[0-9a-f]{7,12}", l.strip()):
            cur = [l.strip(), []]
            commits.append(cur)
        elif l.strip() and cur is not None:
            cur[1].append(l.strip())
    print(f"{len(commits)} commits in listing")
    for stop in sys.argv[2:]:
        idx = next(i for i, c in enumerate(commits) if c[0].startswith(stop) or stop.startswith(c[0]))
        paths = set()
        for c in commits[idx:]:
            paths.update(c[1])
        print(f"at {stop}: {len(commits) - idx} commits, {len(paths)} distinct paths; its own paths {len(commits[idx][1])}")


if __name__ == "__main__":
    main()
