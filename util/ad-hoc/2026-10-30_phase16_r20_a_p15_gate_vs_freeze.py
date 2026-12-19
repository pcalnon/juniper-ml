# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_gate_vs_freeze.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p15: did round 19's width gate see every added line as frozen? Compare the multiset of added
lines per path in ``git diff -U0 7b300397 bc31fc3c`` with the gate's diffs (r19_diff_118/parent/other.txt), and list the
changed paths no gate diff covers, with their widest added line. Also counts lines over 512 in given report archives.

Usage: python3 p15_gate_vs_freeze.py <freeze diff -U0> <gate diff> [<gate diff> ...] -- <report archive> [...]
"""

import re
import sys
from collections import Counter
from pathlib import Path

args = sys.argv[1:]
sep = args.index("--")
freeze, gates, archives = Path(args[0]), [Path(a) for a in args[1:sep]], [Path(a) for a in args[sep + 1:]]


def added(diff):
    out, cur = {}, None
    for ln in diff.read_text(encoding="utf-8").split("\n"):
        if ln.startswith("+++ "):
            cur = ln[6:] if ln.startswith("+++ b/") else None
            out.setdefault(cur, Counter())
            continue
        if cur and ln.startswith("+") and not re.match(r"^\+\+\+ ", ln):
            out[cur][ln[1:]] += 1
    return out


f = added(freeze)
g = {}
for gd in gates:
    for p, c in added(gd).items():
        g.setdefault(p, Counter()).update(c)
for p in sorted(f):
    if p in g:
        same = f[p] == g[p]
        print(f"{'SAME' if same else 'DIFF'} {p.split('/')[-1][:70]} ({sum(f[p].values())} lines)")
        if not same:
            print("   only in the freeze:", [x[:60] for x in (f[p] - g[p])][:4], " only in the gate:", [x[:60] for x in (g[p] - f[p])][:4])
    else:
        widest = max((len(x) for x in f[p]), default=0)
        print(f"NOT GATED {p.split('/')[-1][:70]} ({sum(f[p].values())} lines, widest {widest})")
for a in archives:
    n = sum(1 for ln in a.read_text(encoding="utf-8").split("\n") if len(ln) > 512)
    print(f"lines over 512 in {a.name}: {n}")
