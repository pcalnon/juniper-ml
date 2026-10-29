# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16A (replay and re-derivation of round 15's generated pass, records, probes, the CodeQL fixer's empty-except rule and the G5 tool's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_line_starts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R16A p09: the first token of every line in each substitution's new text that is not its first line, to
spot a continuation line that a Markdown renderer would read as a block opener (list item, heading, quote, HTML,
setext underline, thematic break, fenced code).

Usage: python3 p09_line_starts.py <pass.py>
"""

import importlib.util
import re
import sys

spec = importlib.util.spec_from_file_location("passmod", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
risky = re.compile(r"^(?:[-*+](?:\s|$)|\d{1,9}[.)](?:\s|$)|#{1,6}(?:\s|$)|>|<[A-Za-z/!?]|=+\s*$|-{3,}\s*$|\*{3,}\s*$|_{3,}\s*$|```|~~~|\|)")
n = 0
for k, (path, old, new) in enumerate(mod.SUBS):
    nl = new.split("\n")
    ol = set(old.split("\n"))
    for i, ln in enumerate(nl):
        if ln in ol:
            continue
        body = ln[2:] if ln.startswith("> ") else ln
        s = body.lstrip(" ")
        if risky.match(s):
            prev = nl[i - 1] if i else ""
            pind = len((prev[2:] if prev.startswith("> ") else prev)) - len((prev[2:] if prev.startswith("> ") else prev).lstrip(" "))
            ind = len(body) - len(s)
            print(f"sub {k:2d} line {i}: ind {ind} (prev ind {pind}) {s[:70]!r}")
            n += 1
print("risky starts:", n)
