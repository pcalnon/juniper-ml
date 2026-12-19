# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/list_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Compare two name lists (one per line, or names found by a HANDOFF_ pattern): counts, set equality, order equality,
and the first positions where the orders differ."""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


NAME = re.compile(r"HANDOFF_[0-9-]+_[A-Za-z0-9_.-]+\.md")


def names(p):
    out = []
    for line in _p16_lines(p, encoding="utf-8"):
        out += NAME.findall(line)
    return out


a, b = names(sys.argv[1]), names(sys.argv[2])
print(f"A {len(a)} ({len(set(a))} distinct), B {len(b)} ({len(set(b))} distinct); same set {set(a) == set(b)}; same order {a == b}")
for i, (x, y) in enumerate(zip(a, b)):
    if x != y:
        print(f"  first difference at {i + 1}: A {x} / B {y}")
        break
