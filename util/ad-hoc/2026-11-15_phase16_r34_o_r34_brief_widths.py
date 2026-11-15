# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_brief_widths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): list the lines of the given Markdown files that are wider than a width in characters (not
bytes), past the title line, with an odd count of backticks marked, so that the briefs can be checked by the builder's
width. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_brief_widths.py <width> <file> [<file> ...]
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
