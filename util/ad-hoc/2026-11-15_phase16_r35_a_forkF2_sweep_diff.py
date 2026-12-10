# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/sweep_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Compare two ask-sweep outputs by their call headers ('=== <time> session <id> ... line N') and each call's answer
markers ('A (line N, <time>)'), printing calls and answers present in B and not in A, and vice versa.  No text."""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()



def read(path):
    calls, cur = {}, None
    for line in _p16_lines(path, encoding="utf-8"):
        m = re.match(r"^=== (\S+) session (\S+) .*line (\d+)", line)
        if m:
            cur = (m.group(2), int(m.group(3)), m.group(1))
            calls[cur] = []
            continue
        a = re.match(r"^\s+A \(line (\d+), (\S+?)\)", line)
        if a and cur:
            calls[cur].append((int(a.group(1)), a.group(2)))
    return calls


A, B = read(sys.argv[1]), read(sys.argv[2])
print(f"A {len(A)} calls, {sum(len(v) for v in A.values())} answers; B {len(B)} calls, {sum(len(v) for v in B.values())} answers")
for k in sorted(set(B) - set(A), key=lambda x: x[2]):
    print("call only in B:", k, "answers", B[k])
for k in sorted(set(A) - set(B), key=lambda x: x[2]):
    print("call only in A:", k)
for k in sorted(set(A) & set(B), key=lambda x: x[2]):
    if A[k] != B[k]:
        print("answers differ:", k, "A", A[k], "B", B[k])
