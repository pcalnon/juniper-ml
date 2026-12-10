# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_window_heads.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): print the first 110 characters of the first line of each given line range of a file (a
copy extracted with ``git show``), so that the lane brief can name round 29's windows by what they hold. Usage:
    python3 -B tmp/phase16-round34/o/r34_window_heads.py <file> <a-b> [<a-b> ...]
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
