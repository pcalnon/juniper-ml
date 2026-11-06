# Archived 2026-11-06: Phase 16 review, round 28, The orchestrator of round 28 (its round-28 common brief and lane launches, its report and lane archives with their excludes, its re-derivation of round 28's findings, of other sessions' transcripts, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, its building of the round-28 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r28_grep_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Grep a regular expression in each file a path list names, printing ``path:line[width]: text`` (cut to 220
characters), skipping paths that match an exclusion pattern, so a phrase's every place in the PR's files can be found
without a shell loop. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round28/o/r28_grep_paths.py <path list> <regex> [exclude regex]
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
