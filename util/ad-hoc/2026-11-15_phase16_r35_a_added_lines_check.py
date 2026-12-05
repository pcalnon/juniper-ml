# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'added_lines_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R35A: for a unified diff, per file: the added lines' count, the widest, those over a width, and those
with an odd count of backticks (outside fences), plus any added line ending in whitespace or holding a tab.
Usage: python3 -B added_lines_check.py <diff file> <width>
"""

import sys
from collections import defaultdict


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


path, width = sys.argv[1], int(sys.argv[2])
cur, fence = None, False
stats = defaultdict(lambda: {"n": 0, "widest": 0, "over": [], "odd": [], "ws": []})
for ln in _p16_lines(path, encoding="utf-8"):
    ln = ln.rstrip("\n")
    if ln.startswith("+++ b/"):
        cur, fence = ln[6:], False
        continue
    if ln.startswith("+") and not ln.startswith("+++") and cur:
        body = ln[1:]
        s = stats[cur]
        s["n"] += 1
        s["widest"] = max(s["widest"], len(body))
        if body.strip().startswith("```") or body.strip().startswith("~~~"):
            fence = not fence
            continue
        if len(body) > width:
            s["over"].append(len(body))
        if not fence and body.count("`") % 2:
            s["odd"].append(body[:70])
        if body != body.rstrip() or "\t" in body:
            s["ws"].append(body[:50])
for f, s in stats.items():
    print(f"{f}: added {s['n']}, widest {s['widest']}, over {width}: {s['over'][:10]}, odd backticks: {len(s['odd'])}, trailing ws/tab: {len(s['ws'])}")
    for o in s["odd"][:5]:
        print("   odd:", repr(o))
