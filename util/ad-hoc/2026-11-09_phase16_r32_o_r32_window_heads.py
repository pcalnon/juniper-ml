# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_window_heads.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): print the first 110 characters of the first line of each given line range of a file (a
copy extracted with ``git show``), so that the lane brief can name round 29's windows by what they hold. Usage:
    python3 -B tmp/phase16-round32/o/r32_window_heads.py <file> <a-b> [<a-b> ...]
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
