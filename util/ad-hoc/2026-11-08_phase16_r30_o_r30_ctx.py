# Archived 2026-11-08: Phase 16 review, round 30, The orchestrator of round 30 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 30's findings and of which round-29 tools ran, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on with the banner tool's fix, its citation sweep, its short-line check, its building of the round-30 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r30_ctx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Print every match of a regex in the given files with its line number and up to N characters either side, the
line's text joined with its neighbours so that a phrase wrapped across two lines is still found (ugrep's ``-o`` with
a wide context exceeds its complexity limit). Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round30/o/r30_ctx.py <regex> <width> <file> [...]
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    pat, width = re.compile(sys.argv[1]), int(sys.argv[2])
    for path in sys.argv[3:]:
        lines = _p16_read(path, encoding="utf-8").split("\n")
        starts, text, pos = [], [], 0
        for line in lines:
            starts.append(pos)
            text.append(line)
            pos += len(line) + 1
        joined = "\n".join(text)
        flat = joined.replace("\n", " ")
        for m in pat.finditer(flat):
            n = sum(1 for s in starts if s <= m.start())
            a, b = max(0, m.start() - width), min(len(flat), m.end() + width)
            print(f"{path}:{n}: …{flat[a:b]}…")


if __name__ == "__main__":
    main()
