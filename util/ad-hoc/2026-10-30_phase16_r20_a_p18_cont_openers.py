# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p18_cont_openers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p18: added lines in the nine files that continue a paragraph or list item (indented at least as
far as the line before, not blank) yet begin, after their indentation, with something that can open a Markdown block:
a list marker, an ordered marker, an ATX heading ('#' then a space), a quote, a table pipe, or a bare '#' (the
generator's own stricter rule).

Usage: python3 p18_cont_openers.py <frozen tree> <diff -U0>
"""

import re
import sys
from pathlib import Path

root, diff = Path(sys.argv[1]), Path(sys.argv[2])
STRICT = re.compile(r"([-*+] |\d+[.)] |#{1,6} |\|)")
LOOSE = re.compile(r"#")
cur, newno, rows = None, 0, []
for ln in diff.read_text(encoding="utf-8").split("\n"):
    if ln.startswith("+++ b/"):
        cur = ln[6:]
        continue
    m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", ln)
    if m:
        newno = int(m.group(1))
        continue
    if cur and ln.startswith("+") and not ln.startswith("+++"):
        rows.append((cur, newno))
        newno += 1
cache = {}
for path, no in rows:
    if path not in cache:
        cache[path] = (root / path).read_text(encoding="utf-8").split("\n")
    lines = cache[path]
    s, prev = lines[no - 1], lines[no - 2] if no >= 2 else ""
    if not s.strip() or not prev.strip():
        continue
    q = s.startswith("> ") and prev.startswith("> ")
    body = s[2:] if q else s
    pbody = prev[2:] if q else prev
    ind, pind = len(body) - len(body.lstrip(" ")), len(pbody) - len(pbody.lstrip(" "))
    content = body.lstrip(" ")
    if ind < pind or re.match(r"[-*+] |\d+[.)] ", pbody.lstrip(" ")) and ind <= pind:
        continue
    if STRICT.match(content):
        print(f"STRICT {path.split('/')[-1][:50]}:{no} [{ind}] {content[:60]!r}")
    elif LOOSE.match(content):
        print(f"bare-#  {path.split('/')[-1][:50]}:{no} [{ind}] {content[:60]!r}")
print("done")
