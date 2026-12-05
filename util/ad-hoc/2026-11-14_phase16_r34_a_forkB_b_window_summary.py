#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkB/b_window_summary.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R34A fork B: summarise a kept r34_window_activity output: per transcript (short name), the count and the
first and last tool-call time in the window; then the overall first and last, and the largest gap between
consecutive first/last marks cannot be had from this file (it holds only first and last per transcript), so print the
sorted list of all firsts and lasts.

usage: b_window_summary.py <kept output>
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


rows = []
for line in _p16_lines(sys.argv[1], encoding="utf-8"):
    m = re.match(r"(\S+): tool calls in window (\d+) .* first (\S+) last (\S+)", line)
    if not m:
        print(line.rstrip()[:160])
        continue
    name, n, first, last = m.groups()
    short = name.split("/")[0][-28:] + "/" + name.split("/")[-1][:22]
    rows.append((short, int(n), first, last))
for r in rows:
    print(f"{r[1]:5d} first {r[2]} last {r[3]}  {r[0]}")
lasts = sorted(r[3] for r in rows if r[3] != "None")
firsts = sorted(r[2] for r in rows if r[2] != "None")
print("earliest first:", firsts[0] if firsts else None, "| latest last:", lasts[-1] if lasts else None)
