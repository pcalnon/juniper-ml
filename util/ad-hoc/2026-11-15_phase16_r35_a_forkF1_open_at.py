#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/open_at.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Count PRs open at given instants from `number createdAt closedAt` listings (closedAt 'null' = still open).

Usage: open_at.py <listing> [<listing> ...] -- <ISO instant Z> [...]
A PR is open at T when createdAt <= T and (closedAt is null or closedAt > T). Listings are merged by number.
Also prints, per instant, the oldest createdAt among the PRs open then (to show the listings reach far enough back).
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()



def main():
    i = sys.argv.index("--")
    rows = {}
    for p in sys.argv[1:i]:
        for line in _p16_lines(p, encoding="utf-8"):
            parts = line.split()
            if len(parts) == 3:
                rows[parts[0]] = (parts[1], None if parts[2] == "null" else parts[2])
    print(f"{len(rows)} distinct PRs in the listings; oldest created {min(c for c, _ in rows.values())}")
    for t in sys.argv[i + 1:]:
        open_ = [n for n, (c, cl) in rows.items() if c <= t and (cl is None or cl > t)]
        oldest = min((rows[n][0] for n in open_), default="-")
        print(f"open at {t}: {len(open_)} (oldest of them created {oldest})")


if __name__ == "__main__":
    main()
