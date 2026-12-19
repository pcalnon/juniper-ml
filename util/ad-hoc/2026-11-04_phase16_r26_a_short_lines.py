# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'short_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: in a handoff, list prose lines (outside fences, not table rows, not header fields) that the next
line of the same paragraph could have taken a token from at a width, i.e. hand-wrapped short lines.

Usage: python3 short_lines.py <width> <file> ...
"""

import re
import sys
from pathlib import Path

OPENS = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")
FIELD = re.compile(r"^\*\*[A-Z][A-Za-z ]+\*\*:")


def tokens(text):
    out, cur, in_span = [], "", False
    for ch in text:
        if ch == "`":
            in_span = not in_span
        if ch == " " and not in_span:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


width = int(sys.argv[1])
for path in sys.argv[2:]:
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    fence = False
    found = []
    for i, t in enumerate(lines[:-1]):
        if t.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        if fence or not t.strip() or t.lstrip().startswith("|"):
            continue
        nxt = lines[i + 1]
        if t.startswith(">"):
            pre = "> "
        else:
            m = re.match(r"^( *)(?:[-*+]|\d+[.)]) ", t)
            pre = " " * len(m.group(0)) if m else " " * (len(t) - len(t.lstrip(" ")))
        body = nxt[len(pre):] if nxt.startswith(pre) else None
        if body is None or not body.strip() or body[:1] == " " or OPENS.match(body) or FIELD.match(body):
            continue
        if nxt.lstrip().startswith(("```", "~~~")):
            continue
        tok = tokens(body.strip())[0]
        if len(t) + 1 + len(tok) <= width:
            found.append(f":{i + 1} ({len(t)}) could take {tok[:30]!r}")
    print(f"{Path(path).name}: {len(found)}")
    for f in found:
        print(f"   {f}")
