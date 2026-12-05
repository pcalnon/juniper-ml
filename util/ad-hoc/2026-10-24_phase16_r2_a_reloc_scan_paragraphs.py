#!/usr/bin/env python
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'reloc/scan_paragraphs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (reloc fork): split the port source exactly as the relocator does, and report, per paragraph,
line references that fall OUTSIDE the relocator's backtick spans (so it never sees them), double backticks and odd
backtick counts (which shift its span pairing)."""
import re
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text(encoding="utf-8")
SPAN = re.compile(r"`([^`]+)`")
REF = re.compile(r"(?:[\w./-]+\.(?:py|md|js|yaml|yml|toml|txt|lock|cfg|ini))?(?<![\w.]):\d+(?:[-–]\d+)?|[\w./-]+\.(?:py|md|js):\d+(?:[-–]\d+)?")
TIME = re.compile(r"\b\d{1,2}:\d{2}(?::\d{2})?\b")

pos = 0
paras = []
for chunk in re.split(r"(\n\s*\n|\n(?=- ))", text):
    paras.append((pos, chunk))
    pos += len(chunk)

missed = []
for start, para in paras:
    if not para.strip() or re.fullmatch(r"\n\s*\n|\n", para):
        continue
    ticks = para.count("`")
    dbl = "``" in para
    spans = [(m.start(), m.end()) for m in SPAN.finditer(para)]
    # strip time-of-day tokens (06:01, 08:32) before looking for references
    for m in REF.finditer(para):
        tok = m.group(0)
        if TIME.fullmatch(tok.lstrip(":")) or re.search(r"\d:\d{2}$", para[max(0, m.start() - 3):m.end()]) and not tok.startswith(":"):
            pass
        inside = any(s < m.start() < e for s, e in spans)
        if inside:
            continue
        # skip clock times like 06:12:20 or 08:32 (a digit right before the colon)
        if m.start() > 0 and para[m.start() - 1].isdigit():
            continue
        line = text.count("\n", 0, start + m.start()) + 1
        missed.append((line, tok, ticks, dbl))
    if ticks % 2 or dbl:
        line = text.count("\n", 0, start) + 1
        print(f"paragraph at line {line}: backticks={ticks} double={dbl}")
print("== references outside the relocator's spans ==")
for line, tok, ticks, dbl in missed:
    print(f"  line {line}: {tok}  (paragraph backticks={ticks}, double={dbl})")
