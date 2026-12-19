# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_show.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): print lines a..b of a file with their numbers, each cut to an optional width,
so that a cite can be read at its line without an awk program the worktree guard refuses. Reads one file; writes
nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_show.py <file> <first> <last> [cut]
"""

import sys
from pathlib import Path


def main():
    path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    cut = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    for n in range(max(a, 1), min(b, len(lines)) + 1):
        text = lines[n - 1]
        print(f"{n}: {text[:cut] if cut else text}")


if __name__ == "__main__":
    main()
