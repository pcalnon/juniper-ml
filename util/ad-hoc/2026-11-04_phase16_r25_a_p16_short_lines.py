#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_short_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 16: in a Markdown file wrapped at a width, list each line (outside fences) whose next line
continues the same paragraph or list item (same indent, or the item's content indent; not a new item, heading, table
row, quote change or blank) and whose next line's first token (code spans one token, as the spec builder splits them)
would fit after it within the width; and every line over the width.
Usage: python3 p16_short_lines.py <builder.py> <file.md> <width>"""
import importlib.util
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b24", sys.argv[1])
b24 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b24)
lines = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
width = int(sys.argv[3])
OPEN = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~|\*\*[A-Z][^*]*\*\*:)")
fence = False
shorts, over = [], []
for i, ln in enumerate(lines[:-1]):
    if re.match(r"^\s*(```|~~~)", ln):
        fence = not fence
        continue
    if fence:
        continue
    if len(ln) > width:
        over.append((i + 1, len(ln)))
    nx = lines[i + 1]
    if not ln.strip() or not nx.strip() or re.match(r"^\s*(```|~~~)", nx):
        continue
    q1, q2 = ln.startswith(">"), nx.startswith(">")
    if q1 != q2:
        continue
    body = nx[2:] if q2 else nx.lstrip(" ")
    if OPEN.match(body):
        continue
    ind_ln = len(ln) - len(ln.lstrip(" "))
    ind_nx = len(nx) - len(nx.lstrip(" "))
    m = re.match(r"^( *)([-*+] |\d+[.)] )", ln)
    if not q2 and ind_nx not in ({ind_ln} | ({len(m.group(0))} if m else set())):
        continue
    t0 = b24.tokens(body.strip())[0]
    if len(ln) + 1 + len(t0) <= width:
        shorts.append((i + 1, len(ln), t0[:30]))
print(f"{Path(sys.argv[2]).name}: lines over {width}: {over}")
print(f"short lines (next token fits within {width}): {len(shorts)}")
for s in shorts:
    print("  ", s)
