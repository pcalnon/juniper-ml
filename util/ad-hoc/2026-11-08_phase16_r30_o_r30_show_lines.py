# Archived 2026-11-08: Phase 16 review, round 30, The orchestrator of round 30 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 30's findings and of which round-29 tools ran, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on with the banner tool's fix, its citation sweep, its short-line check, its building of the round-30 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r30_show_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print cited line ranges of files, each line with its number and width, for the orchestrator's re-derivation of
round 24's findings at source. Each argument is ``PATH:A-B`` (or ``PATH:A``). Run from the juniper-ml worktree root:
    python3 tmp/phase16-round30/o/r30_show_lines.py notes/X.md:10-20 prompts/Y.md:5 ...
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
