# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'sweep_headers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: compare ask-sweep outputs by their '=== ' call headers (and any answer line under each).

Prints, for two sweep files A and B, the headers in B not in A and in A not in B, and for each header in B the
first line under it that starts with 'answer' or 'ANSWER' or holds 'answered' (its first 140 characters), so that a
header present in both whose answer changed shows. Prints no line holding '@'.
Usage: python3 -B sweep_headers.py <A> <B>
"""

import sys
from pathlib import Path


def calls(path):
    out, cur = {}, None
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        if ln.startswith("=== "):
            cur = ln
            out[cur] = []
        elif cur is not None:
            out[cur].append(ln)
    return out


a, b = calls(sys.argv[1]), calls(sys.argv[2])
print(f"A {len(a)} calls, B {len(b)} calls")
for h in b:
    if h not in a and "@" not in h:
        print("only in B:", h[:200])
for h in a:
    if h not in b and "@" not in h:
        print("only in A:", h[:200])
for h in b:
    if h in a and a[h] != b[h] and "@" not in h:
        print("changed body:", h[:200])
        for ln in b[h]:
            if ("answer" in ln.lower()) and "@" not in ln:
                print("    B:", ln[:160])
        for ln in a[h]:
            if ("answer" in ln.lower()) and "@" not in ln:
                print("    A:", ln[:160])
