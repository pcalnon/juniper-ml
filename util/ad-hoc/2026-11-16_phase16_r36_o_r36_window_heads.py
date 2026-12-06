# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_window_heads.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): print the first 110 characters of the first line of each given line range of a file (a
copy extracted with ``git show``), so that the lane brief can name round 29's windows by what they hold. Usage:
    python3 -B tmp/phase16-round36/o/r36_window_heads.py <file> <a-b> [<a-b> ...]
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
