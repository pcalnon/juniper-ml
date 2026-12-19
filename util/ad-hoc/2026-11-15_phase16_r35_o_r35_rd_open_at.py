# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rd_open_at.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's pass (drafting fork of session 74ae8526): count the juniper-ml PRs open at given UTC times from a listing of
``<number> <state> <createdAt> <closedAt or ->`` lines (Lane 16P-R35B's fork F3 kept one, ``fork3/f3_prs_all.txt``, of
the last 400 PRs), so that h1115's "30 open PRs" can be checked against GitHub's own open and close times (Lane
16P-R35A's MINOR 4, Lane 16P-R35B's MINOR 4). A PR counts as open at T when it was created at or before T and is
still open or was closed after T. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_rd/rd_open_at.py <listing> <ISO time> [<ISO time> ...]
"""

import sys

rows = []
with open(sys.argv[1], encoding="utf-8") as fh:
    for line in fh:
        parts = line.split()
        if len(parts) == 4:
            rows.append((parts[2], parts[3]))
oldest = min(c for c, _ in rows)
for t in sys.argv[2:]:
    n = sum(1 for created, closed in rows if created <= t and (closed == "-" or closed > t))
    print(f"{t}: {n} open (listing of {len(rows)} PRs, the oldest created {oldest})")
