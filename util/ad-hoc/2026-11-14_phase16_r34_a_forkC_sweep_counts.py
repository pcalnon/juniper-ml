#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkC/sweep_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A fork C: count the calls ("=== <time> session <id> ..." lines), the questions ("  Q[...]" lines) and
the calls with no answer ("  A: none found") in kept ask-sweep outputs, and list, for consecutive files, the calls
only one of them holds. Prints times, session ids (8 characters), line numbers and question labels only.

usage: sweep_counts.py <file> [<file> ...]
"""
import re
import sys
from pathlib import Path

HEAD = re.compile(r"^=== (\S+) session (\w+) .* line (\d+)")
prev = None
for name in sys.argv[1:]:
    calls, cur = {}, None
    for line in Path(name).read_text(encoding="utf-8", errors="replace").split("\n"):
        m = HEAD.match(line)
        if m:
            cur = (m.group(1), m.group(2), m.group(3))
            calls[cur] = {"q": [], "noans": False}
        elif cur and line.startswith("  Q["):
            calls[cur]["q"].append(line[4 : line.index("]")])
        elif cur and line.startswith("  A: none found"):
            calls[cur]["noans"] = True
    nq = sum(len(c["q"]) for c in calls.values())
    noans = [k for k, c in calls.items() if c["noans"]]
    print(f"{Path(name).name}: {len(calls)} calls, {nq} questions, {len(noans)} with no answer found")
    for k in noans:
        print(f"    no answer: {k[0]} session {k[1]} line {k[2]} labels {calls[k]['q']}")
    if prev is not None:
        for k in sorted(set(calls) - set(prev)):
            print(f"    new vs previous file: {k[0]} session {k[1]} line {k[2]} ({len(calls[k]['q'])} questions) labels {calls[k]['q']}")
        for k in sorted(set(prev) - set(calls)):
            print(f"    gone vs previous file: {k[0]} session {k[1]} line {k[2]}")
    prev = calls
