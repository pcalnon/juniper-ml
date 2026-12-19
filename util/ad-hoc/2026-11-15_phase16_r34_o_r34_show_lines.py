# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_show_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print cited line ranges of files, each line with its number and width, for the orchestrator's re-derivation of
round 24's findings at source. Each argument is ``PATH:A-B`` (or ``PATH:A``). Run from the juniper-ml worktree root:
    python3 tmp/phase16-round34/o/r34_show_lines.py notes/X.md:10-20 prompts/Y.md:5 ...
"""

import sys
from pathlib import Path


def main():
    for arg in sys.argv[1:]:
        path, _, rng = arg.rpartition(":")
        a, _, b = rng.partition("-")
        a, b = int(a), int(b or a)
        lines = Path(path).read_text(encoding="utf-8").split("\n")
        print(f"=== {path} {a}-{b}")
        for k in range(a, min(b, len(lines)) + 1):
            print(f"{k}[{len(lines[k - 1])}]: {lines[k - 1]}")


if __name__ == "__main__":
    main()
