#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'line_lens.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B probe: for each file, list lines longer than a limit (line number and length), and with --short,
list "short" lines of a wrapped paragraph: a line under a width that is followed by a non-blank line that does not
start a new list item, heading, table row, fence or blockquote marker (a hand break), as a rough screen.

Usage: python3 line_lens.py <limit> [--short <width>] <file> [<file> ...]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


args = sys.argv[1:]
limit = int(args.pop(0))
short = None
if args and args[0] == "--short":
    args.pop(0)
    short = int(args.pop(0))
for path in args:
    lines = _p16_read(path, encoding="utf-8").split("\n")
    over = [(i + 1, len(l)) for i, l in enumerate(lines) if len(l) > limit]
    print(f"{path}: {len(lines)} lines; over {limit}: {len(over)} {over[:40]}")
    if short:
        hb = []
        for i in range(len(lines) - 1):
            cur, nxt = lines[i], lines[i + 1]
            if not cur.strip() or not nxt.strip():
                continue
            if re.match(r"^\s*([-*+]|\d+[.)]|#|\||```|>)", nxt):
                continue
            if cur.rstrip().endswith("  ") or cur.lstrip().startswith("|") or cur.lstrip().startswith("```"):
                continue
            if len(cur) < short:
                hb.append((i + 1, len(cur)))
        print(f"   short lines (< {short}) followed by a continuation: {len(hb)} {hb[:60]}")
