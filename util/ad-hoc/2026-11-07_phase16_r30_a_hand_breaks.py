# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'hand_breaks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List a Markdown file's hand breaks: a line followed by a line of the same paragraph whose first token would fit on
it within the width (default 118). The next line continues the paragraph when it is non-blank and opens no list item,
heading, table row, fence, quote or HTML block; fenced code is skipped. Also lists lines over the width and lines with
an odd number of backticks (fences aside).

Usage: python3 -I hand_breaks.py [--width N] <file> [<file> ...]
"""

import re
import sys
from pathlib import Path

OPEN = re.compile(r"^\s*([-*+] |\d+[.)] |#{1,6}( |$)|\||```|~~~|>|<[a-zA-Z/!])")


def main():
    args = sys.argv[1:]
    width = 118
    if args[0] == "--width":
        width = int(args[1])
        args = args[2:]
    for f in args:
        lines = Path(f).read_text(encoding="utf-8").split("\n")
        fence = False
        breaks, over, odd = [], [], []
        for i, ln in enumerate(lines):
            s = ln.strip()
            if s.startswith(("```", "~~~")):
                fence = not fence
                continue
            if fence:
                continue
            if len(ln) > width:
                over.append((i + 1, len(ln)))
            if ln.count("`") % 2:
                odd.append(i + 1)
            if not s or s.startswith("|") or re.match(r"^#{1,6}( |$)", s):
                continue
            if i + 1 >= len(lines):
                continue
            nxt = lines[i + 1]
            if not nxt.strip() or OPEN.match(nxt):
                continue
            body = nxt.lstrip()
            m = re.match(r"^[^\s`]*`[^`]*`\S*", body)  # a code span (with whatever touches it) is one token
            tok = m.group(0) if m else body.split()[0]
            if len(ln) + 1 + len(tok) <= width:
                breaks.append(i + 1)
        print(f"{Path(f).name}: hand breaks at {width}: {len(breaks)} {['`:%d`' % b for b in breaks]}")
        print(f"   over {width}: {over}")
        print(f"   odd backticks: {odd}")


if __name__ == "__main__":
    main()
