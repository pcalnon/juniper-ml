#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_cmd_grep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork F (Lane 16P-R34A): from a commands listing written by f_session_bash.py, print the header (line, time) and the
first N characters of each command whose text matches a regular expression.

usage: f_cmd_grep.py <listing.txt> <regex> [<chars, default 400>] [<from time prefix>]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


listing, rx = sys.argv[1], re.compile(sys.argv[2])
chars = int(sys.argv[3]) if len(sys.argv) > 3 else 400
lo = sys.argv[4] if len(sys.argv) > 4 else ""
blocks = _p16_read(listing, encoding="utf-8").split("=== line ")[1:]
for b in blocks:
    head, _, cmd = b.partition("\n")
    ts = head.split()[1]
    if ts < lo:
        continue
    if rx.search(cmd):
        print(f"--- line {head}")
        print(cmd.strip()[:chars])
