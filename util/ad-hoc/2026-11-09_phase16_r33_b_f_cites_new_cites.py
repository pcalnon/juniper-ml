#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/new_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B fork f_cites: list every line cite (`:NNN` or `:NNN-MMM` inside backticks) in a file's line range,
joining the range into one text so a cite's context crosses line wraps; print each cite with its line number in the
file and up to 160 characters of preceding context.

Usage: python3 new_cites.py <file> <first_line> <last_line>
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


L = _p16_read(sys.argv[1], encoding="utf-8").splitlines()
a, b = int(sys.argv[2]), int(sys.argv[3])
offs = []
txt = ""
for i in range(a - 1, min(b, len(L))):
    offs.append((len(txt), i + 1))
    txt += L[i].strip() + " "


def line_of(pos):
    ln = offs[0][1]
    for o, n in offs:
        if o <= pos:
            ln = n
        else:
            break
    return ln


for m in re.finditer(r"`(?:[^`\s]*?)?:([0-9]+)(?:-([0-9]+))?`", txt):
    ctx = txt[max(0, m.start() - 160):m.end() + 40]
    print(f":{line_of(m.start())}: {m.group(0)}  <<{ctx}>>")
