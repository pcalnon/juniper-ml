#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_ask_sweep_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork F (Lane 16P-R34A): count the calls and questions in kept ask-sweep outputs and list, for the calls present in
the second file but not the first, only: time, session prefix, line, number of questions, whether an answer line
follows, and the answer's time. No question or answer text is printed.

usage: f_ask_sweep_counts.py <earlier sweep> <later sweep> [<more files to count> ...]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


HEAD = re.compile(r"^=== (\S+) session (\S+) .* line (\d+)")


def parse(path):
    calls, cur = [], None
    for ln in _p16_lines(path, encoding="utf-8"):
        m = HEAD.match(ln)
        if m:
            cur = {"t": m.group(1), "s": m.group(2), "line": m.group(3), "q": 0, "a": None}
            calls.append(cur)
        elif cur is not None and ln.startswith("  Q["):
            cur["q"] += 1
        elif cur is not None and ln.startswith("  A "):
            ma = re.match(r"  A \(line (\d+), (\S+)\)", ln)
            cur["a"] = ma.group(2) if ma else "answer line"
    return calls


for p in sys.argv[1:]:
    c = parse(p)
    print(f"{p.split('/')[-1]}: {len(c)} calls, {sum(x['q'] for x in c)} questions, {sum(x['a'] is None for x in c)} with no answer line")
a, b = parse(sys.argv[1]), parse(sys.argv[2])
seen = {(x["t"], x["s"]) for x in a}
for x in b:
    if (x["t"], x["s"]) not in seen:
        print(f"  new: {x['t']} session {x['s']} line {x['line']}: {x['q']} question(s); answered: {x['a']}")
for x in b:
    if x["a"] is None:
        print(f"  no answer: {x['t']} session {x['s']} line {x['line']}: {x['q']} question(s)")
