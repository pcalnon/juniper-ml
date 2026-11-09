# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_indent.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): for a file and a line range, print each line's number, its leading-space count,
its length and its first 60 characters after the indent, so that a window's ``indent`` and ``rest`` are read, not
guessed. Reads one file; writes nothing. Usage:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_indent.py <file> <first> <last>
"""

import sys
from pathlib import Path


def main():
    path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    for n in range(a, min(b, len(lines)) + 1):
        text = lines[n - 1]
        body = text.lstrip(" ")
        print(f"{n}: indent {len(text) - len(body)} len {len(text)} | {body[:60]}")


if __name__ == "__main__":
    main()
