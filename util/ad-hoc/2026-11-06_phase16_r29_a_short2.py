#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'short2.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For the given Markdown files (2c433c1b copies), outside code fences: every line that is not its paragraph's last but
could take the next line's first token within the paragraph's width (118, 135 for the parent, 117 for '> ' lines),
and every line over 118 (135/140 for the parent). Only lines in the given line ranges (all if none) are reported.

    python3 short2.py <file> <width> [first-last ...]
"""
import re
import sys
from pathlib import Path

OPEN = re.compile(r"^\s*([-*+] |\d+[.)] |#{1,6}( |$)|\||>|```|~~~|<[A-Za-z!/?])")
path, width = Path(sys.argv[1]), int(sys.argv[2])
ranges = [tuple(int(x) for x in r.split("-")) for r in sys.argv[3:]]
lines = path.read_text(encoding="utf-8").split("\n")


def tok0(s):
    cur, span = "", False
    for ch in s.strip():
        if ch == "`":
            span = not span
        if ch == " " and not span:
            return cur
        cur += ch
    return cur


def wanted(n):
    return not ranges or any(a <= n <= b for a, b in ranges)


fence = False
for j, ln in enumerate(lines):
    n = j + 1
    if ln.lstrip().startswith(("```", "~~~")):
        fence = not fence
        continue
    if fence or not wanted(n):
        continue
    if len(ln) > width:
        print(f"WIDE  :{n} ({len(ln)})")
    if j + 1 >= len(lines) or not ln.strip():
        continue
    nxt = lines[j + 1]
    if not nxt.strip() or nxt.lstrip().startswith(("```", "~~~")):
        continue
    if ln.startswith(">") and nxt.startswith(">"):
        body, w = nxt[1:].strip(), width - 1
        if OPEN.match(nxt[1:].lstrip()) and not nxt[1:].lstrip().startswith(">"):
            continue
    else:
        if OPEN.match(nxt):
            continue
        body, w = nxt.strip(), width
        if re.match(r"^\*\*[A-Z][^*]*\*\*:", body):
            continue  # a handoff header field line
    t = tok0(body)
    if t and len(ln) + 1 + len(t) <= w:
        print(f"SHORT :{n} ({len(ln)}) could take {t[:40]!r} ({len(t)})")
