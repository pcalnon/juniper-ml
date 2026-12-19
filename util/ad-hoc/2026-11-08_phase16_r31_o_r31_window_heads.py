# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_window_heads.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): print the first 110 characters of the first line of each given line range of a file (a
copy extracted with ``git show``), so that the lane brief can name round 29's windows by what they hold. Usage:
    python3 -B tmp/phase16-round31/o/r31_window_heads.py <file> <a-b> [<a-b> ...]
"""

import sys
from pathlib import Path


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    for rng in sys.argv[2:]:
        a, _, b = rng.partition("-")
        a = int(a)
        b = int(b or a)
        print(f":{a}-{b}: {lines[a - 1][:110]!r}")


if __name__ == "__main__":
    main()
