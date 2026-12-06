# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_brief_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): list the lines of the given Markdown files that are wider than a width in characters (not
bytes), past the title line, with an odd count of backticks marked, so that the briefs can be checked by the builder's
width. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_brief_widths.py <width> <file> [<file> ...]
"""

import sys
from pathlib import Path


def main():
    width = int(sys.argv[1])
    for name in sys.argv[2:]:
        for n, line in enumerate(Path(name).read_text(encoding="utf-8").split("\n"), 1):
            odd = line.count("`") % 2 == 1
            if n > 1 and (len(line) > width or odd):
                print(f"{Path(name).name}:{n}: {len(line)}{' ODD' if odd else ''}: {line[:70]}")


if __name__ == "__main__":
    main()
