# Archived 2026-10-28: Phase 16 review, round 13, The orchestrator of round 13 (its reads: which of main's commits touch #2360's files, the stack's line moves at #2360's head, and the G5 tool on the shapes of Lane 16P-R13A's MINOR 7) (lane 'o').
# Its own probe, copied from the lane's scratch path 'line_map.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Map line ranges of one file version onto another by difflib (read-only; the orchestrator's re-derivation)."""

import difflib
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def line_map(a, b):
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    m = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                m[i1 + k + 1] = j1 + k + 1
    return m


def main():
    a = _p16_read(sys.argv[1], encoding="utf-8").splitlines()
    b = _p16_read(sys.argv[2], encoding="utf-8").splitlines()
    m = line_map(a, b)
    for spec in sys.argv[3:]:
        lo, _, hi = spec.partition("-")
        lo, hi = int(lo), int(hi or lo)
        got = [m.get(n) for n in range(lo, hi + 1)]
        print(f":{spec} -> " + ",".join("x" if g is None else str(g) for g in got))


if __name__ == "__main__":
    main()
