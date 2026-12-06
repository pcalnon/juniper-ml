#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD2/tools_run_after_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Fork D2 of Lane 16P-R34A: apply round 33's tools-run counter's own pattern (o/r33_tools_run.py's `pat`) to the
Bash commands of session 4d06bd18 up to round 33's freeze's commit, and print which lane-`o` tools the kept count
(orch/r33_r33_tools_run.txt, taken at 15:07:39Z) calls NEVER but a command ran before the freeze, with the line and
time of that first run. Reads the bounded command list tx_bash_cmds.py wrote (line, timestamp, command repr), so
nothing after 2026-11-09T15:19:43Z is read. Prints no command text.

usage: tools_run_after_count.py <bounded command list> <kept count file>
"""
import ast
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


pat = re.compile(r"(?<![\w./-])(?:python3?(?: -B| -I)*|bash) +(?:\S*/)?tmp/phase16-round33/o/(r33_[A-Za-z0-9_]+\.(?:py|bash))")
never = set()
ran = {}
for ln in _p16_lines(sys.argv[2], encoding="utf-8"):
    p = ln.split()
    if p and p[0] == "NEVER":
        never.add(p[1])
    elif p and p[0] == "RAN":
        ran[p[1]] = " ".join(p[2:])
first = {}
for ln in _p16_lines(sys.argv[1], encoding="utf-8"):
    if ln.startswith("#"):
        continue
    line, ts, rep = ln.rstrip("\n").split("\t", 2)
    try:
        cmd = ast.literal_eval(rep)
    except (SyntaxError, ValueError):
        cmd = rep
    for m in pat.finditer(cmd):
        first.setdefault(m.group(1), (line, ts))
print(f"kept count: {len(ran)} RAN, {len(never)} NEVER")
late = sorted(s for s in first if s in never)
for s in late:
    print(f"NEVER in the kept count, but run by name before the freeze: {s} first at line {first[s][0]} {first[s][1]}")
print(f"tools matched in this session's commands up to the freeze: {len(first)}; of the kept NEVER list: {len(late)}")
