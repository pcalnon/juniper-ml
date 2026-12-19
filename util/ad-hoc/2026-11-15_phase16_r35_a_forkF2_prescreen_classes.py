# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/prescreen_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Classify a CodeQL prescreen output's alert lines by kind and count distinct files."""
import collections
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


kinds, files = collections.Counter(), set()
for line in _p16_lines(sys.argv[1], encoding="utf-8"):
    m = re.match(r"^(\S+?\.py):(\d+): ([a-z-]+):", line)
    if m:
        kinds[m.group(3)] += 1
        files.add(m.group(1))
print(dict(kinds), "total", sum(kinds.values()), "files", len(files))
