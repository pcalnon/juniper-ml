#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_qg5/sweep_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork probe: count AskUserQuestion calls and questions in kept ask-sweep outputs.

A call is a line beginning '=== ' (the sweep's header: timestamp, session, project, line); a question is a line
beginning '  Q[' under it; an answer is a line beginning '  A ('. Any other non-blank line is reported as 'other'
so a format change is seen. Prints, per file: calls, questions, answers, others, the first line, and per call its
timestamp, session and question count. With --calls-only, prints just the per-file totals.

Usage: python3 sweep_counts.py [--calls-only] <file> [<file> ...]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


args = sys.argv[1:]
calls_only = False
if args and args[0] == "--calls-only":
    calls_only = True
    args = args[1:]
for path in args:
    calls = []
    others = []
    answers = 0
    first = None
    for raw in _p16_lines(path, encoding="utf-8", errors="replace"):
        line = raw.rstrip("\n")
        if first is None and line.strip():
            first = line[:160]
        if line.startswith("=== "):
            m = re.match(r"=== (\S+) session (\S+)", line)
            calls.append([m.group(1) if m else line[4:40], m.group(2) if m else "?", 0, 0])
        elif line.startswith("  Q["):
            if calls:
                calls[-1][2] += 1
            else:
                others.append("Q before header")
        elif line.startswith("  A ("):
            answers += 1
            if calls:
                calls[-1][3] += 1
        elif line.strip():
            others.append(line[:120])
    nq = sum(c[2] for c in calls)
    print(f"## {path}: calls {len(calls)}, questions {nq}, answers {answers}, other lines {len(others)}")
    if calls_only:
        continue
    print(f"   first: {first}")
    for o in others[:6]:
        print(f"   other: {o}")
    for c in calls:
        print(f"   {c[0]} {c[1]} q={c[2]} a={c[3]}")
