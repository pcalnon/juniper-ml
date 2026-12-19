# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_grep_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Grep a regular expression in each file a path list names, printing ``path:line[width]: text`` (cut to 220
characters), skipping paths that match an exclusion pattern, so a phrase's every place in the PR's files can be found
without a shell loop. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round33/o/r33_grep_paths.py <path list> <regex> [exclude regex]
"""

import re
import sys
from pathlib import Path


def main():
    paths = Path(sys.argv[1]).read_text(encoding="utf-8").split()
    pat = re.compile(sys.argv[2], re.I)
    excl = re.compile(sys.argv[3]) if len(sys.argv) > 3 else None
    for p in paths:
        if excl and excl.search(p):
            continue
        try:
            lines = Path(p).read_text(encoding="utf-8").split("\n")
        except (OSError, UnicodeDecodeError):
            continue
        for k, ln in enumerate(lines, 1):
            if pat.search(ln):
                print(f"{p}:{k}[{len(ln)}]: {ln[:220]}")


if __name__ == "__main__":
    main()
